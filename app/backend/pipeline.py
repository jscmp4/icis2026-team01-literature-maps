"""Scholar finder pipeline: project text -> RunResult (see app/CONTRACT.md).

    from app.backend.pipeline import split_aspects, run
    result = run("We study how ...")                       # split, search, score, all views
    result = run(text, before_year=2024, exclude_work_ids={"W123"}, why_lines=False)  # eval

Steps
1. Split the project into 3-6 aspects with the LLM (prompts/aspect_split.md; app/backend/llm.py).
2. OpenAlex semantic search on the whole project text and on each aspect: the 50 closest
   works in the recent window. Their authors, ranked by summed relevance_score, are the
   candidate pool: the top 25 of the whole-text search and the top
   min(POOL_PER_ASPECT, MAX_POOL // n_aspects) per aspect, plus anyone tied with the last
   one kept (co-authors of the same papers tie). Papers with more than 12 authors
   credit only the first 3 and the last 2, so consortium papers do not flood the pool.
3. Fetch each candidate's own works in the recent window and embed title + the start of the
   abstract with a local model (app/backend/embed.py). The searches run in a background
   thread; each aspect's new candidates are fetched and embedded while the next search runs.
   A person's raw score on an aspect is the weighted mean (0.5, 0.3, 0.2) of the cosine
   similarities of their 3 closest works to the aspect query; raw scores map linearly to 0-1
   (FIT_LO -> 0, FIT_HI -> 1) so fits compare across runs. "Close" = fit >= CLOSE_CUTOFF.
4. Views: top 10 per aspect by fit; top 20 overall by reciprocal rank fusion (k=60) of the
   whole-text author ranking and each aspect's ranking of close people; a covering team per
   role that starts from the best-ranked eligible person; seniority band from public
   signals; conflicts with the submitting authors; co-author circles (Louvain); paths
   through the chair's co-authors.
5. One "why" line per shown person, written by the LLM from their 3 evidence papers only
   (prompts/why_line.md). These calls start as soon as the scores exist.
Citations never enter the order; bands and conflicts only filter.
"""
from __future__ import annotations

import json
import logging
import queue
import re
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from . import config
from .embed import MAX_TOKENS as EMBED_MAX_TOKENS
from .embed import MODEL_NAME as EMBED_MODEL
from .embed import Embedder
from .llm import LLM, LLMError, default_llm, load_prompt
from .openalex import OpenAlex, abstract_text, short_id
from .orcid import job_title, title_clash

log = logging.getLogger("scholar.pipeline")
_debug: dict = {}   # last run's raw scores, for calibration scripts

PIPELINE_VERSION = "2026-12-12.7"   # bump when scoring changes, so eval runs can be told apart

# ---- settings (recorded in every RunResult and in notes/shichao/reproducibility_card.md) ----
RECENT_YEARS = 5            # recent window = the last 5 publication years, current year included
PAPERS_PER_ASPECT = 50      # semantic search results per aspect (OpenAlex maximum)
POOL_PER_ASPECT = 25        # candidate authors kept per aspect, by summed relevance_score...
MAX_POOL = 120              # ...but at most 120 // n_aspects per aspect (5 aspects: 24)
WHOLE_TEXT_POOL = 25        # authors of the whole-project search added to the pool (plus ties)
RRF_K = 60                  # reciprocal rank fusion constant, the standard value (Cormack et al. 2009)
WHOLE_SELECT = "id,display_name,publication_year,authorships,relevance_score"
WORKS_PER_PERSON = 30       # most recent works per person that are scored
TEXT_WORDS = 80             # embedded text = title + the first 80 words of the abstract
FIT_WEIGHTS = (0.5, 0.3, 0.2)  # fit = weighted mean of the person's 3 closest works
FIT_LO, FIT_HI = 0.63, 0.88  # raw score (bge-small cosine) mapped linearly to 0..1, clipped
CLOSE_CUTOFF = 0.40         # scaled fit >= 0.40 (raw >= 0.73) = "close". Set by reading the
                            # ranked people of the demo run: above raw ~0.75 the closest papers
                            # were on the aspect's topic, 0.70-0.75 was mixed.
EVIDENCE_PER_PERSON = 3
TOP_PER_ASPECT = 10
TOP_OVERALL = 20
BAND_EARLY_BELOW, BAND_SENIOR_FROM = 8, 15   # years since first paper
MERGED_GAP_YEARS = 6        # first papers followed by a gap this long -> likely merged profile
CONFLICT_YEARS = 5          # co-authorship with a submitting author in the last 5 years
CHAIR_YEARS = 10            # the chair's co-authors over the last 10 years
EARLY_FIRST_AUTHOR_MAX_WORKS = 20   # "supervises": first authors with at most 20 works
WHY_BATCH = 8               # people per LLM call for the why lines (calls run in parallel)
BIG_PAPER_AUTHORS = 12

WORK_SELECT = ("id,doi,display_name,publication_year,type,authorships,primary_location,"
               "abstract_inverted_index")
LIGHT_WORK_SELECT = "id,publication_year,authorships"
AUTHOR_SELECT = "id,display_name,orcid,works_count,last_known_institutions,counts_by_year"
SKIP_TYPES = {"erratum", "paratext", "retraction"}


def settings_dict(llm: LLM | None) -> dict:
    info = llm.info() if llm else {"llm_model": None}
    return {
        "pipeline_version": PIPELINE_VERSION,
        **info,
        "temperature_note": "not sent: current Claude models reject sampling parameters; "
                            "answers are cached by input so reruns repeat exactly",
        "embedding_model": f"{EMBED_MODEL} (fastembed, ONNX, CPU, max {EMBED_MAX_TOKENS} tokens)",
        "embedded_text": f"title + first {TEXT_WORDS} words of the abstract",
        "recent_years": RECENT_YEARS,
        "papers_per_aspect": PAPERS_PER_ASPECT,
        "pool_per_aspect": POOL_PER_ASPECT,
        "max_pool": MAX_POOL,
        "works_per_person": WORKS_PER_PERSON,
        "fit": f"weighted mean (weights {list(FIT_WEIGHTS)}) of the cosine similarity of the "
               f"person's 3 closest recent works to the aspect query, scaled linearly "
               f"{FIT_LO}->0 and {FIT_HI}->1, clipped",
        "fit_scale": {"lo": FIT_LO, "hi": FIT_HI},
        "close_cutoff": CLOSE_CUTOFF,
        "evidence_per_person": EVIDENCE_PER_PERSON,
        "whole_text_search": f"one extra semantic search on the whole project text (cut to 1,500 "
                             f"characters); its top {WHOLE_TEXT_POOL} authors by summed "
                             f"relevance_score (plus ties) join the candidate pool",
        "top_overall_rule": f"reciprocal rank fusion (k={RRF_K}) of the whole-text author ranking "
                            f"and each aspect's ranking of close people by fit; only people close "
                            f"on at least one aspect are listed; ties by summed close fit",
        "rrf_k": RRF_K,
        "whole_text_pool": WHOLE_TEXT_POOL,
        "team_rule": "start from the best-ranked person in top_overall who is eligible for the "
                     "role; then greedy set cover: a person covers an aspect if among the 10 "
                     "closest eligible people for it; add the person with the largest sum of "
                     "fit on still-uncovered aspects until all are covered",
        "band_cutoffs": {"early_below_years": BAND_EARLY_BELOW,
                         "senior_from_years": BAND_SENIOR_FROM},
        "orcid_titles": "role title of the current employment in the public ORCID record, "
                        "for the people shown; evidence only, a clash with the band adds a note",
        "conflict_years": CONFLICT_YEARS,
        "chair_years": CHAIR_YEARS,
        "circles": "Louvain communities (networkx, seed 0) on joint papers in the fetched works; "
                   "label = the aspect with the largest summed fit among members",
    }


# ---------------------------------------------------------------------------------------
# 1. Aspects
# ---------------------------------------------------------------------------------------
def split_aspects(project: str, llm: LLM | None = None) -> list[dict]:
    """[{"id": "a1", "label", "query"}], 3 to 6, from the LLM (prompts/aspect_split.md)."""
    llm = llm or default_llm()
    d = llm.complete_json(load_prompt("aspect_split"), project.strip()[:4000], max_tokens=2000)
    raw = d.get("aspects") if isinstance(d, dict) else d
    if not raw:
        raise LLMError("aspect split returned no aspects")
    return normalize_aspects(raw[:6])


def normalize_aspects(aspects: Iterable[dict]) -> list[dict]:
    out, used = [], set()
    for i, a in enumerate(aspects, 1):
        label = str(a.get("label") or "").strip() or f"Aspect {i}"
        query = str(a.get("query") or "").strip() or label
        aid = str(a.get("id") or "").strip()
        if not aid or aid in used:
            aid = f"a{i}"
            while aid in used:
                aid += "_"
        used.add(aid)
        out.append({"id": aid, "label": label, "query": query})
    return out


# ---------------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------------
def _aid(authorship: dict) -> str | None:
    return short_id((authorship.get("author") or {}).get("id"))


def _authors(work: dict) -> list[str]:
    return [a for a in (_aid(x) for x in work.get("authorships") or []) if a]


def _venue(work: dict) -> str | None:
    src = ((work.get("primary_location") or {}).get("source") or {})
    return src.get("display_name")


def _work_text(work: dict) -> str:
    title = (work.get("display_name") or "").strip()
    abstract = abstract_text(work)
    words = abstract.split()
    if len(words) > TEXT_WORDS:
        abstract = " ".join(words[:TEXT_WORDS])
    return f"{title}. {abstract}".strip() if abstract else title


def _norm_title(work: dict) -> str:
    """Lower-case letters and digits only, so two records of one paper compare equal."""
    return " ".join(re.findall(r"[a-z0-9]+", (work.get("display_name") or "").lower()))


def _evidence_institution(pid: str, evidence: list[dict], works: dict[str, dict],
                          last_known: list[str]) -> str | None:
    """The institution shown beside a person. OpenAlex's last-known institution can come from
    a namesake merged into the profile (Youngjin Yoo: Kangwon National University), so it is
    checked against the institutions printed for the person on their evidence papers:
    - last-known, if any evidence paper lists it;
    - else the institution listed on the most evidence papers, if at least 2 agree (a single
      paper's list is noisy: OpenAlex adds NBER or IEEE as affiliations);
    - else last-known; with no last-known, the most recent evidence paper's first institution."""
    per_paper: list[tuple[int, list[str]]] = []
    for ev in evidence:
        for x in (works.get(ev["work_id"]) or {}).get("authorships") or []:
            if _aid(x) == pid:
                names = [i.get("display_name") for i in x.get("institutions") or []
                         if i.get("display_name")]
                if names:
                    per_paper.append((int(ev.get("year") or 0), list(dict.fromkeys(names))))
                break
    if not per_paper:
        return last_known[0] if last_known else None
    seen = {n for _, names in per_paper for n in names}
    for n in last_known:
        if n in seen:
            return n
    count: Counter = Counter(n for _, names in per_paper for n in names)
    newest = sorted(per_paper, key=lambda t: -t[0])
    order: dict[str, tuple[int, int]] = {}     # first place each name appears, newest first
    for i, (_, names) in enumerate(newest):
        for j, n in enumerate(names):
            order.setdefault(n, (i, j))
    best = min(count, key=lambda n: (-count[n], order.get(n, (99, 99)), n))
    if count[best] >= 2:
        return best
    if last_known:
        return last_known[0]
    return newest[0][1][0]


def _institution(entity: dict | None) -> tuple[str | None, list[str]]:
    insts = (entity or {}).get("last_known_institutions") or []
    names = [i.get("display_name") for i in insts if i.get("display_name")]
    ids = [short_id(i.get("id")) for i in insts if i.get("id")]
    return (names[0] if names else None), ids


def _parallel(fn, items: list, workers: int = 4) -> list:
    if not items:
        return []
    if len(items) == 1:
        return [fn(items[0])]
    with ThreadPoolExecutor(max_workers=min(workers, len(items))) as ex:
        return list(ex.map(fn, items))


def _chunks(xs: list, n: int) -> list[list]:
    return [xs[i:i + n] for i in range(0, len(xs), n)]


def _flat_works(by_author: dict[str, list[dict]]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for a in sorted(by_author):
        for w in by_author[a]:
            out.setdefault(short_id(w["id"]), w)
    return out


def _fetch_works(oa: OpenAlex, author_ids: list[str], from_year: int, before_year: int | None,
                 select: str = WORK_SELECT, chunk: int = 25) -> dict[str, dict]:
    """Works by any of these authors from `from_year` on (cached per author, so any mix of
    authors seen before is served from the cache), fetched in parallel chunks."""
    def one(ids: list[str]) -> dict[str, list[dict]]:
        return oa.works_by_author_each(ids, from_year=from_year, before_year=before_year,
                                       select=select, max_pages=10, batch=chunk)
    out: dict[str, dict] = {}
    for part in _parallel(one, _chunks(sorted(set(author_ids)), chunk)):
        for wid, w in _flat_works(part).items():
            out.setdefault(wid, w)
    return out


def _fetch_entities(oa: OpenAlex, ids: Iterable[str], select: str = AUTHOR_SELECT) -> dict[str, dict]:
    """Author records, cached per author."""
    ids = sorted({i for i in ids if i})
    out: dict[str, dict] = {}
    for part in _parallel(lambda ch: oa.authors_each(ch, select=select), _chunks(ids, 50)):
        out.update({a: e for a, e in part.items() if e})
    return out


def person_score(sims: np.ndarray) -> float:
    """Raw score of one person on one aspect: weighted mean of the cosine similarities of
    their closest works (weights FIT_WEIGHTS, renormalised when they have fewer works)."""
    top = np.sort(np.asarray(sims, dtype=np.float32))[::-1][:len(FIT_WEIGHTS)]
    if len(top) == 0:
        return 0.0
    w = np.array(FIT_WEIGHTS[:len(top)], dtype=np.float32)
    return float((top * w).sum() / w.sum())


def scale_fit(raw: float) -> float:
    return float(np.clip((raw - FIT_LO) / (FIT_HI - FIT_LO), 0, 1))


# ---------------------------------------------------------------------------------------
# seniority
# ---------------------------------------------------------------------------------------
def _career_start(year_counts: list[tuple[int, int]], total: int) -> tuple[int | None, str | None]:
    """First publication year, skipping a few stray early papers that are followed by a long
    gap (a sign that two people were merged into one profile)."""
    yc = sorted((y, n) for y, n in year_counts if n > 0 and y)
    if not yc:
        return None, None
    start, note, cum = 0, None, 0
    for i in range(len(yc) - 1):
        cum += yc[i][1]
        gap = yc[i + 1][0] - yc[i][0]
        if gap >= MERGED_GAP_YEARS and cum <= max(2, 0.1 * max(total, 1)):
            start = i + 1
            note = (f"possible merged profile: {cum} paper(s) in {yc[0][0]}"
                    f"{'-' + str(yc[i][0]) if yc[i][0] != yc[0][0] else ''}, then none until "
                    f"{yc[i + 1][0]}; career counted from {yc[i + 1][0]}")
    return yc[start][0], note


def _seniority(oa: OpenAlex, pid: str, entity: dict | None, works: list[dict], ref_year: int,
               first_author_works: dict[str, int]) -> tuple[dict | None, str | None]:
    if not entity:
        return None, None
    total = int(entity.get("works_count") or 0)
    cby = [(int(c["year"]), int(c.get("works_count") or 0))
           for c in entity.get("counts_by_year") or [] if c.get("year")]
    listed = sum(n for _, n in cby)
    year_counts = cby
    if listed < total:
        # counts_by_year does not reach back to the first paper: ask for the earliest works
        early = oa.list("works", f"author.id:{pid}", select="id,publication_year",
                        sort="publication_year", per_page=10, max_pages=1)
        extra = Counter(int(w["publication_year"]) for w in early if w.get("publication_year"))
        merged = Counter(dict(cby))
        for y, n in extra.items():
            merged[y] = max(merged[y], n)
        year_counts = list(merged.items())
    year_counts = [(y, n) for y, n in year_counts if y <= ref_year]
    first_year, note = _career_start(year_counts, total)

    recent3 = [w for w in works if (w.get("publication_year") or 0) >= ref_year - 2]
    multi = [w for w in works if len(w.get("authorships") or []) >= 2]
    last = []
    for w in multi:
        auths = w.get("authorships") or []
        if _aid(auths[-1]) == pid or any(_aid(a) == pid and a.get("author_position") == "last"
                                         for a in auths):
            last.append(w)
    students = set()
    for w in last:
        fa = _aid((w.get("authorships") or [{}])[0])
        if fa and fa != pid and first_author_works.get(fa, 10 ** 6) <= EARLY_FIRST_AUTHOR_MAX_WORKS:
            students.add(fa)
    notes = [note] if note else []
    if not recent3:
        notes.append(f"no papers {ref_year - 2}-{ref_year}")
    career = (ref_year - first_year) if first_year else None
    sen = {
        "first_year": first_year,
        "career_years": career,
        "recent_papers": len(recent3),
        "last_author_share": round(len(last) / len(multi), 2) if multi else None,
        "supervises": len(students),
        "orcid_title": None,
        "note": "; ".join(notes) or None,
    }
    if career is None:
        band = None
    elif career < BAND_EARLY_BELOW:
        band = "early"
    elif career >= BAND_SENIOR_FROM:
        band = "senior"
    else:
        band = "mid"
    return sen, band


# ---------------------------------------------------------------------------------------
# teams
# ---------------------------------------------------------------------------------------
def _cover_fit(cands: list[str], aspect_ids: list[str], fit) -> dict[str, dict[str, float]]:
    """A person can cover an aspect only if they are among the TOP_PER_ASPECT closest of the
    eligible people for it, so a team never covers an aspect with a weak match."""
    out: dict[str, dict[str, float]] = {p: {} for p in cands}
    for a in aspect_ids:
        best = sorted((p for p in cands if fit[p].get(a)), key=lambda p: (-fit[p][a], p))
        for p in best[:TOP_PER_ASPECT]:
            out[p][a] = fit[p][a]
    return out


def _greedy_cover(cands: list[str], aspect_ids: list[str], fit: dict[str, dict[str, float]],
                  max_size: int | None = None, seed: str | None = None
                  ) -> tuple[list[str], dict[str, str], list[str]]:
    """Greedy set cover. With `seed`, the team starts from that person."""
    cands = sorted(cands)
    cf = _cover_fit(cands, aspect_ids, fit)
    uncovered = [a for a in aspect_ids if any(cf[p].get(a) for p in cands)]
    members: list[str] = []
    if seed is not None and seed in cf:
        members.append(seed)
        uncovered = [a for a in uncovered if not cf[seed].get(a)]
    while uncovered and (max_size is None or len(members) < max_size):
        pool = [p for p in cands if p not in members]
        if not pool:
            break
        best = max(pool, key=lambda p: (sum(cf[p].get(a, 0.0) for a in uncovered),
                                        max(fit[p].values(), default=0.0)))
        if sum(cf[best].get(a, 0.0) for a in uncovered) <= 0:
            break
        members.append(best)
        uncovered = [a for a in uncovered if not cf[best].get(a)]
    covers = _covers(members, aspect_ids, cf)
    missing = [a for a in aspect_ids if a not in covers]
    return members, covers, missing


def _covers(members: list[str], aspect_ids: list[str], cf) -> dict[str, str]:
    covers = {}
    for a in aspect_ids:
        having = [m for m in members if cf.get(m, {}).get(a)]
        if having:
            covers[a] = max(having, key=lambda m: cf[m][a])
    return covers


def _teams(team_pool: list[str], aspect_ids: list[str], fit, band: dict[str, str | None],
           conflict: dict[str, str | None], exclude: set[str],
           order: list[str] | None = None) -> dict:
    """Covering team per role. With `order` (the overall ranking), each team starts from the
    best-ranked person eligible for that role."""
    def first(eligible: list[str]) -> str | None:
        ok = set(eligible)
        return next((p for p in order or [] if p in ok), None)

    base = [p for p in team_pool if p not in exclude]
    teams = {}
    sup = [p for p in base if band.get(p) != "early"]
    m, c, miss = _greedy_cover(sup, aspect_ids, fit, seed=first(sup))
    teams["supervisor"] = {"members": m, "covers": c, "missing": miss}

    col = list(base)
    m, c, miss = _greedy_cover(col, aspect_ids, fit, seed=first(col))
    teams["collaborator"] = {"members": m, "covers": c, "missing": miss}

    rev = [p for p in base if not conflict.get(p)]
    m, c, miss = _greedy_cover(rev, aspect_ids, fit, max_size=5, seed=first(rev))

    def total_fit(p):
        return (sum(fit[p].values()), max(fit[p].values(), default=0.0))
    for p in sorted(sorted(rev), key=total_fit, reverse=True):   # top up to 3 by fit
        if len(m) >= 3:
            break
        if p not in m:
            m.append(p)
    early = [p for p in sorted(sorted(rev), key=total_fit, reverse=True) if band.get(p) == "early"]
    early_pick = next((p for p in m if band.get(p) == "early"), None)
    if early_pick is None and early:
        early_pick = early[0]
        if len(m) >= 5:
            m = m[:4]
        m.append(early_pick)
    c = _covers(m, aspect_ids, _cover_fit(sorted(rev), aspect_ids, fit))
    miss = [a for a in aspect_ids if a not in c]
    teams["reviewer"] = {"members": m, "covers": c, "missing": miss, "early_pick": early_pick}
    return {"supervisor": teams["supervisor"], "reviewer": teams["reviewer"],
            "collaborator": teams["collaborator"]}


# ---------------------------------------------------------------------------------------
# why lines
# ---------------------------------------------------------------------------------------
def write_why_lines(items: list[dict], llm: LLM | None = None) -> dict[str, str]:
    """items: [{"id", "aspects": [labels], "papers": [{"title","year","venue","abstract"}]}]
    -> {id: line}. One LLM call per WHY_BATCH people, calls in parallel."""
    if not items:
        return {}
    llm = llm or default_llm()
    system = load_prompt("why_line")

    def one(batch: list[dict]) -> dict[str, str]:
        try:
            d = llm.complete_json(system, json.dumps({"people": batch}, ensure_ascii=False),
                                  max_tokens=4000)
            lines = d.get("lines") or {}
            return {k: str(v).strip() for k, v in lines.items() if v}
        except Exception as e:                     # a missing why line must not sink the run
            log.warning("why lines failed for a batch: %s", e)
            return {}
    out: dict[str, str] = {}
    for part in _parallel(one, _chunks(items, WHY_BATCH), workers=6):
        out.update(part)
    return out


# ---------------------------------------------------------------------------------------
# run
# ---------------------------------------------------------------------------------------
def _rank_authors(hits: list[dict], names: dict[str, str], keep: int | None = None
                  ) -> list[str]:
    """Authors of the search hits, best first by summed relevance_score. Papers with more
    than BIG_PAPER_AUTHORS authors credit only the first 3 and the last 2. With `keep`, cut
    to the first `keep` authors but also keep everyone tied with the last one kept (at most
    BIG_PAPER_AUTHORS extra), so co-authors of the same papers are never split by id order."""
    return [p for p, _ in _scored_authors(hits, names, keep)]


def _tie_ranks(items: list[tuple[str, float]]) -> dict[str, int]:
    """[(id, score)] best first -> {id: rank}; equal scores share the better rank (1, 2, 2, 4)."""
    ranks: dict[str, int] = {}
    for i, (p, sc) in enumerate(items):
        if i and abs(sc - items[i - 1][1]) <= 1e-9 * max(1.0, abs(sc)):
            ranks[p] = ranks[items[i - 1][0]]
        else:
            ranks[p] = i + 1
    return ranks


def _rrf(rankings: list[dict[str, int]], k: int = 60) -> dict[str, float]:
    """Reciprocal rank fusion (Cormack, Clarke and Buettcher, SIGIR 2009): the sum over the
    rankings a person appears in of 1 / (k + rank)."""
    out: dict[str, float] = defaultdict(float)
    for ranking in rankings:
        for p, r in ranking.items():
            out[p] += 1.0 / (k + r)
    return dict(out)


def _scored_authors(hits: list[dict], names: dict[str, str], keep: int | None = None
                    ) -> list[tuple[str, float]]:
    score: Counter = Counter()
    for rank, w in enumerate(hits):
        rel = float(w.get("relevance_score") or 1.0 / (rank + 1))
        auths = [x for x in w.get("authorships") or [] if _aid(x)]
        if len(auths) > BIG_PAPER_AUTHORS:
            auths = auths[:3] + auths[-2:]
        for x in auths:
            pid = _aid(x)
            score[pid] += rel
            names.setdefault(pid, (x.get("author") or {}).get("display_name") or pid)
    ranked = sorted(score.items(), key=lambda kv: (-kv[1], kv[0]))
    if keep is None or len(ranked) <= keep:
        return ranked
    last = ranked[keep - 1][1]
    cut = keep
    while (cut < len(ranked) and cut < keep + BIG_PAPER_AUTHORS
           and abs(ranked[cut][1] - last) <= 1e-9 * max(1.0, last)):
        cut += 1
    return ranked[:cut]


def run(project: str,
        aspects: list[dict] | None = None,
        submitting_authors: Iterable[str] = (),
        chair: str | None = None,
        before_year: int | None = None,
        exclude_work_ids: Iterable[str] = frozenset(),
        why_lines: bool = True,
        oa: OpenAlex | None = None,
        name: str | None = None,
        llm: LLM | None = None) -> dict:
    """Project text -> RunResult (app/CONTRACT.md). `before_year` uses only work published
    before that year; `exclude_work_ids` hides works everywhere (search, scoring, evidence)."""
    t0 = time.monotonic()
    timing: dict[str, float] = {}
    mark = [t0]

    def lap(label: str) -> None:
        now = time.monotonic()
        timing[label] = round(now - mark[0], 2)
        mark[0] = now

    own_oa = oa is None
    oa = oa or OpenAlex()
    led0 = (oa.ledger.cost_usd, oa.ledger.network_calls, oa.ledger.cache_hits)
    llm = llm or default_llm()
    llm0 = (llm.calls, llm.cache_hits)
    backends0 = Counter(llm.backends_used)
    exclude = {short_id(w) for w in exclude_work_ids if w}
    submitting = list(dict.fromkeys(short_id(a) for a in submitting_authors if a))
    sub_set = set(submitting)
    chair = short_id(chair) if chair else None

    # 1. aspects ----------------------------------------------------------------------------
    aspects = normalize_aspects(aspects) if aspects else split_aspects(project, llm)
    aspect_ids = [a["id"] for a in aspects]
    label_of = {a["id"]: a["label"] for a in aspects}
    lap("aspects")

    ref_year = (before_year - 1) if before_year else datetime.now(timezone.utc).year
    y0 = ref_year - RECENT_YEARS + 1
    year_filter = f"publication_year:{y0}-{ref_year}"
    per_aspect = max(1, min(POOL_PER_ASPECT, MAX_POOL // len(aspects)))

    # 2-3. search each aspect (background thread); each aspect's new candidates are fetched
    #      and embedded while the next search runs; side lookups start early -------------------
    emb = Embedder(text_tag=f"w{TEXT_WORDS}")
    hits: dict[str, list[dict]] = {}
    whole_text = (project or "").strip()
    whole_hits: list[dict] = []
    whole_scores: list[tuple[str, float]] = []      # whole-text authors kept, best first
    names: dict[str, str] = {}
    pool: list[str] = []
    pool_set: set[str] = set()
    works: dict[str, dict] = {}
    all_by_person: dict[str, list[str]] = defaultdict(list)
    by_person: dict[str, list[str]] = {}
    vecs: dict[str, np.ndarray] = {}
    side: dict[str, Any] = {}
    done_q: queue.Queue = queue.Queue()
    state = {"submitted": 0}
    ex = ThreadPoolExecutor(max_workers=8)
    try:
        if submitting:
            side["sub"] = ex.submit(_fetch_works, oa, submitting, ref_year - CONFLICT_YEARS + 1,
                                    before_year, LIGHT_WORK_SELECT)
        if chair:
            side["chair"] = ex.submit(_fetch_works, oa, [chair], ref_year - CHAIR_YEARS + 1,
                                      before_year, LIGHT_WORK_SELECT)

        def fetch_chunk(ids: list[str]) -> list[dict]:
            # cached per author: an edited aspect only fetches the authors not seen before
            by_a = oa.works_by_author_each(ids, from_year=y0, before_year=before_year,
                                           select=WORK_SELECT, max_pages=10, batch=10)
            return list(_flat_works(by_a).values())

        def add_to_pool(ranked: list[str]) -> None:
            new = [p for p in ranked if p not in pool_set]
            pool.extend(new)
            pool_set.update(new)
            for ch in _chunks(new, 10):
                f = ex.submit(fetch_chunk, ch)
                state["submitted"] += 1
                f.add_done_callback(lambda fut, ch=ch: done_q.put(("chunk", ch, fut)))

        def searcher() -> None:
            try:
                # the whole project text, cut to 1,500 characters (OpenAlex's limit)
                if whole_text:
                    res = oa.semantic_search(whole_text, per_page=PAPERS_PER_ASPECT,
                                             filter=year_filter, select=WHOLE_SELECT)
                    whole_hits.extend(w for w in res if short_id(w["id"]) not in exclude)
                    whole_scores.extend(_scored_authors(whole_hits, names, keep=WHOLE_TEXT_POOL))
                    add_to_pool([p for p, _ in whole_scores])
                for a in aspects:
                    res = oa.semantic_search(a["query"], per_page=PAPERS_PER_ASPECT,
                                             filter=year_filter)
                    hits[a["id"]] = [w for w in res if short_id(w["id"]) not in exclude]
                    add_to_pool(_rank_authors(hits[a["id"]], names, keep=per_aspect))
                side["ent"] = ex.submit(_fetch_entities, oa, pool_set | sub_set |
                                        ({chair} if chair else set()))
                done_q.put(("searched", None, None))
            except BaseException as e:                       # hand the error to the caller
                done_q.put(("error", None, e))

        threading.Thread(target=searcher, daemon=True, name="scholar-search").start()
        qv = emb.queries([a["query"] for a in aspects])
        processed, searched, t_embed = 0, False, 0.0
        while not (searched and processed == state["submitted"]):
            kind, ch, payload = done_q.get()
            if kind == "error":
                raise payload
            if kind == "searched":
                searched = True
                timing["search_done_at"] = round(time.monotonic() - t0, 2)
                continue
            processed += 1
            for w in payload.result():
                wid = short_id(w["id"])
                if wid in works:
                    continue
                works[wid] = w
                if wid in exclude or w.get("type") in SKIP_TYPES or not w.get("display_name"):
                    continue
                for x in w.get("authorships") or []:
                    pid = _aid(x)
                    if not pid:
                        continue
                    if pid in pool_set and wid not in all_by_person[pid]:
                        all_by_person[pid].append(wid)
                    if names.get(pid, pid) == pid:
                        names[pid] = (x.get("author") or {}).get("display_name") or pid
            todo = {}
            for pid in ch:                  # a chunk holds all works of its own authors
                lst = sorted(all_by_person.get(pid, []),
                             key=lambda wid: (-(works[wid].get("publication_year") or 0), wid))
                by_person[pid] = lst[:WORKS_PER_PERSON]
                todo.update({wid: _work_text(works[wid]) for wid in by_person[pid]
                             if wid not in vecs})
            te = time.monotonic()
            vecs.update(emb.passages(todo))
            t_embed += time.monotonic() - te
        by_person = {p: ws for p, ws in by_person.items() if ws}
        timing["embedding_only"] = round(t_embed, 2)
        lap("search_works_embed")

        # 4. fit ----------------------------------------------------------------------------
        scored_ids = sorted({wid for ws in by_person.values() for wid in ws})
        idx = {wid: i for i, wid in enumerate(scored_ids)}
        W = np.stack([vecs[w] for w in scored_ids]) if scored_ids else np.zeros((0, qv.shape[1]))
        S = W @ qv.T                                   # works x aspects cosine
        raw: dict[str, dict[str, float]] = {}
        fit_all: dict[str, dict[str, float]] = {}
        for pid, wids in by_person.items():
            rows = S[[idx[w] for w in wids]]
            raw[pid], fit_all[pid] = {}, {}
            for j, a in enumerate(aspect_ids):
                r = person_score(rows[:, j])
                raw[pid][a] = r
                fit_all[pid][a] = scale_fit(r)
        _debug.clear()
        _debug.update(raw=raw, by_person=dict(by_person), hits=hits, pool=list(pool), works=works,
                      whole_hits=whole_hits, whole_scores=list(whole_scores))
        fit = {pid: {a: round(f, 3) for a, f in fs.items() if f >= CLOSE_CUTOFF}
               for pid, fs in fit_all.items()}
        close = sorted(p for p, fs in fit.items() if fs)
        fit_best = {p: max(fit[p].values(), default=0.0) for p in fit}
        top = {a: sorted((p for p in close if a in fit[p]), key=lambda p: (-fit[p][a], p))
               for a in aspect_ids}
        # overall order: reciprocal rank fusion of the whole-text author ranking and each
        # aspect's ranking of close people; only close people are listed
        whole_rank = _tie_ranks(whole_scores)
        aspect_rank = {a: _tie_ranks([(p, fit[p][a]) for p in top[a]]) for a in aspect_ids}
        fused = _rrf([whole_rank] + [aspect_rank[a] for a in aspect_ids], k=RRF_K)
        overall = sorted(close, key=lambda p: (-fused.get(p, 0.0), -sum(fit[p].values()),
                                              -fit_best[p], p))

        # evidence: round-robin over the person's close aspects, best paper first
        evidence: dict[str, list[dict]] = {}
        for p in close:
            order = sorted(fit[p], key=lambda a: (-fit[p][a], a))
            per = {a: sorted(by_person[p], key=lambda w, j=aspect_ids.index(a): (-S[idx[w], j], w))
                   for a in order}
            picked, used = [], set()       # used: work ids and normalised titles
            while len(picked) < EVIDENCE_PER_PERSON and any(per.values()):
                for a in order:
                    lst = per[a]
                    while lst and (lst[0] in used or _norm_title(works[lst[0]]) in used):
                        lst.pop(0)
                    if lst and len(picked) < EVIDENCE_PER_PERSON:
                        w = lst.pop(0)
                        used.add(w)
                        used.add(_norm_title(works[w]))
                        picked.append((a, w))
            evidence[p] = [{
                "aspect": a, "work_id": w, "title": works[w].get("display_name"),
                "year": works[w].get("publication_year"), "venue": _venue(works[w]),
                "doi": works[w].get("doi"),
                "sim": round(float(S[idx[w], aspect_ids.index(a)]), 3),
            } for a, w in picked]
        lap("score")

        def why_items(ps: Iterable[str]) -> list[dict]:
            items = []
            for p in ps:
                papers = []
                for ev in evidence.get(p, []):
                    ab = abstract_text(works[ev["work_id"]]).split()
                    papers.append({"title": ev["title"], "year": ev["year"], "venue": ev["venue"],
                                   "abstract": " ".join(ab[:70]) + (" ..." if len(ab) > 70 else "")})
                items.append({"id": p, "aspects": [label_of[a] for a in fit[p]], "papers": papers})
            return items

        shown = sorted({p for a in aspect_ids for p in top[a][:TOP_PER_ASPECT]}
                       | set(overall[:TOP_OVERALL]))
        why_fut = ex.submit(write_why_lines, why_items(shown), llm) if why_lines else None

        # 5. seniority inputs, entities, conflicts (network calls run in parallel) -----------
        first_authors = set()
        for p in close:
            for wid in all_by_person[p]:
                auths = works[wid].get("authorships") or []
                if len(auths) >= 2 and _aid(auths[-1]) == p:
                    fa = _aid(auths[0])
                    if fa and fa != p:
                        first_authors.add(fa)
        fa_fut = ex.submit(_fetch_entities, oa, first_authors, "id,works_count")
        ents = side["ent"].result()
        sub_works = side["sub"].result() if "sub" in side else {}
        chair_works = side["chair"].result() if "chair" in side else {}
        fa_works = {k: int(v.get("works_count") or 0) for k, v in fa_fut.result().items()}
        offline = bool(getattr(oa, "offline", False))

        def title_one(p):
            return p, job_title((ents.get(p) or {}).get("orcid"), offline=offline)
        title_fut = {p: ex.submit(title_one, p) for p in shown if (ents.get(p) or {}).get("orcid")}
        lap("entities")

        def sen_one(p):
            return p, _seniority(oa, p, ents.get(p), [works[w] for w in all_by_person[p]],
                                 ref_year, fa_works)
        seniority, band = {}, {}
        for p, (s, b) in ex.map(sen_one, close):
            seniority[p], band[p] = s, b
        lap("seniority")

        def learn_names(src: dict[str, dict]) -> None:
            for w in src.values():
                for x in w.get("authorships") or []:
                    pid = _aid(x)
                    if pid and names.get(pid, pid) == pid:
                        names[pid] = (x.get("author") or {}).get("display_name") or pid
        learn_names(sub_works)
        learn_names(chair_works)

        # conflicts: co-authors of the submitting authors, same institution
        co_sub: dict[str, list[int]] = defaultdict(list)
        for wid, w in sub_works.items():
            if wid in exclude:
                continue
            auths = set(_authors(w))
            if auths & sub_set:
                for p in auths - sub_set:
                    co_sub[p].append(int(w.get("publication_year") or 0))
        sub_inst: dict[str, str] = {}
        for s in submitting:
            for inst in (ents.get(s) or {}).get("last_known_institutions") or []:
                if inst.get("id"):
                    sub_inst[short_id(inst["id"])] = inst.get("display_name") or inst["id"]
        conflict: dict[str, str | None] = {}
        for p in close:
            if p in sub_set:
                conflict[p] = "is a submitting author"
            elif p in co_sub:
                ys = co_sub[p]
                conflict[p] = (f"co-author of a submitting author ({len(ys)} joint paper"
                               f"{'s' if len(ys) != 1 else ''}, latest {max(ys)})")
            else:
                _, ids = _institution(ents.get(p))
                shared = [sub_inst[i] for i in ids if i in sub_inst]
                conflict[p] = (f"same institution as a submitting author ({shared[0]})"
                               if shared else None)

        # 6. teams ----------------------------------------------------------------------------
        teams = _teams(close, aspect_ids, fit, band, conflict,
                       exclude=sub_set | ({chair} if chair else set()), order=overall)
        team_members = sorted({m for t in teams.values() for m in t["members"]})
        _debug.update(fit=fit, close=close, fused=fused, overall=overall, band=band,
                      conflict=conflict, aspect_ids=aspect_ids, teams=teams,
                      team_exclude=sub_set | ({chair} if chair else set()))

        # ORCID job titles (fifth seniority signal): evidence only, never changes the band
        for p in team_members:
            if p not in title_fut and (ents.get(p) or {}).get("orcid"):
                title_fut[p] = ex.submit(title_one, p)
        for p, fut in title_fut.items():
            _, title = fut.result()
            if seniority.get(p):
                seniority[p]["orcid_title"] = title
                clash = title_clash(title, band.get(p))
                if clash:
                    seniority[p]["note"] = "; ".join(x for x in (seniority[p]["note"], clash) if x)

        # 7. network: co-authors, chair paths, circles, alternates -----------------------------
        coauth: dict[str, Counter] = defaultdict(Counter)
        for wid, w in works.items():
            if wid in exclude:
                continue
            auths = sorted(set(_authors(w)))
            for p in auths:
                if p in pool_set:
                    for q in auths:
                        if q != p:
                            coauth[p][q] += 1
        paths: dict[str, dict] = {}
        chair_ctx = None
        contacts: list[str] = []
        if chair:
            chair_co: Counter = Counter()
            for wid, w in chair_works.items():
                auths = set(_authors(w))
                if wid not in exclude and chair in auths:
                    for q in auths - {chair}:
                        chair_co[q] += 1
            for m in team_members:
                via = [{"id": q, "name": names.get(q, q), "joint_papers": n_mq,
                        "joint_with_chair": chair_co[q]}
                       for q, n_mq in coauth[m].items() if q in chair_co and q != chair]
                via.sort(key=lambda v: (-v["joint_papers"], -v["joint_with_chair"], v["id"]))
                paths[m] = {"via": via[:5], "direct": chair_co.get(m, 0)}
                contacts.extend(v["id"] for v in via[:5])
            contacts = sorted(set(contacts))
            chair_ctx = {"id": chair, "name": (ents.get(chair) or {}).get("display_name")
                         or names.get(chair, chair), "contacts": contacts}
        if contacts:
            ents.update(_fetch_entities(oa, set(contacts) - set(ents)))

        node_set = set(close) | sub_set | set(contacts)
        edge_count: Counter = Counter()
        seen_works: set[str] = set()
        for src in (works, sub_works, chair_works):
            for wid, w in src.items():
                if wid in seen_works or wid in exclude:
                    continue
                seen_works.add(wid)
                auths = sorted(set(_authors(w)) & node_set)
                for i in range(len(auths)):
                    for j in range(i + 1, len(auths)):
                        edge_count[(auths[i], auths[j])] += 1
        import networkx as nx
        G = nx.Graph()
        G.add_nodes_from(sorted(node_set))
        for (u, v), n in sorted(edge_count.items()):
            G.add_edge(u, v, weight=n)
        comms = nx.community.louvain_communities(G, weight="weight", seed=0) if len(G) else []
        comms = sorted((sorted(c) for c in comms),
                       key=lambda c: (-len(c), -max((fit_best.get(p, 0) for p in c), default=0),
                                      c[0]))
        circle_of: dict[str, int] = {}
        circles = []
        for k, members in enumerate(comms, 1):
            for p in members:
                circle_of[p] = k
            # label: the aspect the circle's members are closest to (summed fit)
            weight: Counter = Counter()
            for p in members:
                for a, f in fit.get(p, {}).items():
                    weight[a] += f
            label = label_of[max(sorted(weight), key=lambda a: weight[a])] if weight else None
            circles.append({"id": k, "members": members, "label": label})
        coauthor_edges = [[u, v, n] for (u, v), n in sorted(edge_count.items())]

        if chair:      # alternates, reported only with a chair (contract)
            for m in team_members:
                asp = sorted({a for t in teams.values() for a, who in t["covers"].items()
                              if who == m} or set(fit[m]))
                cands = [p for p in close if p not in team_members and p != m and p != chair
                         and not conflict.get(p) and any(a in fit[p] for a in asp)]
                cands.sort(key=lambda p: (-max(fit[p].get(a, 0) for a in asp), p))
                paths[m]["alternates_same_circle"] = [
                    p for p in cands if circle_of.get(p) == circle_of.get(m)][:3]
                paths[m]["alternates_other_circle"] = [
                    p for p in cands if circle_of.get(p) != circle_of.get(m)][:3]
                paths[m]["aspects"] = asp
        lap("network")

        # 8. why lines (started after scoring; add any team member not yet covered) -----------
        why: dict[str, str] = {}
        if why_fut is not None:
            why = why_fut.result()
            extra = [m for m in team_members if m not in why]
            if extra:
                why.update(write_why_lines(why_items(extra), llm))
        lap("why_wait")
    finally:
        ex.shutdown(wait=True, cancel_futures=True)

    # 9. assemble ---------------------------------------------------------------------------
    def person(p: str, kind: str) -> dict:
        e = ents.get(p) or {}
        inst = _evidence_institution(p, evidence.get(p, []), works,
                                     [i.get("display_name") for i in e.get("last_known_institutions")
                                      or [] if i.get("display_name")])
        orcid = e.get("orcid")
        fs = fit.get(p, {}) if kind == "candidate" else {}
        return {
            "id": p,
            "name": e.get("display_name") or names.get(p, p),
            "orcid": orcid.rsplit("/", 1)[-1] if orcid else None,
            "institution": inst,
            "openalex_url": f"https://openalex.org/{p}",
            "fit": fs,
            "fit_best": max(fs.values()) if fs else None,
            "aspects_covered": sorted(fs, key=lambda a: (-fs[a], a)),
            "band": band.get(p),
            "seniority": seniority.get(p),
            "circle": circle_of.get(p),
            "conflict": conflict.get(p) if kind == "candidate" else (
                "is a submitting author" if p in sub_set else None),
            "why": why.get(p),
            "evidence": evidence.get(p, []),
            "kind": kind,
            "whole_rank": whole_rank.get(p),
        }

    people = [person(p, "candidate") for p in close]
    listed = set(close)
    for p in submitting:
        if p not in listed:
            people.append(person(p, "submitting_author"))
            listed.add(p)
    for p in contacts:
        if p not in listed:
            people.append(person(p, "contact"))
            listed.add(p)
    people.sort(key=lambda x: (x["kind"] != "candidate", -(x["fit_best"] or 0), x["id"]))

    top_overall = overall[:TOP_OVERALL]
    aspects_out = []
    for a in aspects:
        n = len(top[a["id"]])
        found = len(hits.get(a["id"], []))
        aspects_out.append({
            **a,
            "papers_found": found,
            "n_close": n,
            "thin": n < 3,
            "searched": (f"OpenAlex semantic search on the text above, {found} closest works, "
                         f"{y0}-{ref_year}; their top {per_aspect} authors scored on their own "
                         f"{y0}-{ref_year} papers; {n} close (fit >= {CLOSE_CUTOFF})"),
        })

    led = oa.ledger
    stats = {
        "searches": len(aspects) + (1 if whole_text else 0),
        "whole_text_papers": len(whole_hits),
        "papers_read": len(scored_ids),
        "people_scored": len(by_person),
        "cost_usd": round(led.cost_usd - led0[0], 5),
        "seconds": round(time.monotonic() - t0, 1),
        "openalex_date": datetime.now(timezone.utc).date().isoformat(),
        "from_cache": led.network_calls == led0[1],
        "network_calls": led.network_calls - led0[1],
        "cache_hits": led.cache_hits - led0[2],
        "openalex_budget_left_usd": led.remaining_usd,
        "papers_embedded_now": emb.embedded,
        "llm_calls": llm.calls - llm0[0],
        "llm_cache_hits": llm.cache_hits - llm0[1],
        "timing": timing,
    }
    if before_year:
        stats["before_year"] = before_year
    settings = settings_dict(llm)
    settings["pool_per_aspect"] = per_aspect
    used = Counter(llm.backends_used)
    used.subtract(backends0)
    used = {b: n for b, n in sorted(used.items()) if n > 0}
    if used:     # the backend(s) that actually produced this run's answers (cache included)
        settings["llm_backend"] = ", ".join(used)
    stats["llm_answers_by_backend"] = used
    result = {
        "schema": "runresult/1",
        "sample": False,
        "name": name or "run",
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "project": project,
        "settings": settings,
        "stats": stats,
        "aspects": aspects_out,
        "people": people,
        "top": {a: top[a][:TOP_PER_ASPECT] for a in aspect_ids},
        "top_overall": top_overall,
        "teams": teams,
        "circles": circles,
        "coauthor_edges": coauthor_edges,
        "context": {
            "submitting_authors": [{"id": s, "name": (ents.get(s) or {}).get("display_name")
                                    or names.get(s, s), "circle": circle_of.get(s)}
                                   for s in submitting],
            "chair": chair_ctx,
        },
        "paths": paths,
    }
    if own_oa:
        oa.close()
    return result


# ---------------------------------------------------------------------------------------
# saved runs
# ---------------------------------------------------------------------------------------
def _safe_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", name).strip("-.") or "run"


def save_run(result: dict, name: str | None = None) -> Path:
    name = _safe_name(name or result.get("name") or "run")
    result["name"] = name
    path = config.RUNS_DIR / f"{name}.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    return path


def list_runs() -> list[dict]:
    out = []
    for p in sorted(config.RUNS_DIR.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        out.append({"name": p.stem, "project": (d.get("project") or "")[:200],
                    "created": d.get("created")})
    return out


def load_run(name: str) -> dict | None:
    path = config.RUNS_DIR / f"{_safe_name(name)}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))

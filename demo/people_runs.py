"""Showcase runs built around the people at the event (rule: demo/README.md, "Second set").

    python -m demo.people_runs select                  # apply the paper rule -> demo/people_papers.json
    python -m demo.people_runs hidden [--only yoo]     # run every selected paper (no why lines), score
    python -m demo.people_runs save-hidden W123 --slug abbasi_hidden   # rerun one with why lines, save
    python -m demo.people_runs area abbasi [--save]    # project in demo/projects/abbasi.txt, no chair
    python -m demo.people_runs chair abbasi [--save]   # same project, the person as chair

Results of `hidden` go to demo/people_results.json (one entry per paper, misses included).
Saved runs go to app/runs/showcase_<slug>.json only. Never writes to eval/ or app/backend/.
"""
from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from pathlib import Path

from app.backend import pipeline
from app.backend.openalex import OpenAlex, abstract_text, short_id
from app.backend.validate import check_run
from demo.pick_cases import BASKET
from eval.baselines import semantic as semantic_baseline
from eval.common import title_sim

logging.getLogger("httpx").setLevel(logging.WARNING)

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "demo"
PAPERS = DEMO / "people_papers.json"
RESULTS = DEMO / "people_results.json"
PROJECTS = DEMO / "projects"

# slug -> (name, main id, other ids that are the same person; see demo/people.md)
PEOPLE = {
    "abbasi": ("Ahmed Abbasi", "A5016943900", []),
    "siau": ("Keng Leng Siau", "A5013335372", ["A5142282930", "A5148314569", "A5161198345", "A5133004078"]),
    "yoo": ("Youngjin Yoo", "A5017579509", ["A5122281037", "A5103797351"]),
    "lindberg": ("Aron Lindberg", "A5069474434", []),
    "islind": ("Anna Sigríður Islind", "A5065150090",
               ["A5159722466", "A5168111194", "A5159842990", "A5163632693", "A5159960247"]),
    "huang": ("Ke-Wei Huang", "A5061690540", ["A5133608680", "A5137867388"]),
    "nickerson": ("Jeffrey V. Nickerson", "A5084449778", ["A5154824809"]),
}
# works on those ids that belong to a namesake (demo/people.md, identity checks)
NAMESAKE_WORKS = {"W7247605076", "W7247776374", "W4411607524", "W4404548466", "W7154332640"}

YEARS = (2024, 2026)
MIN_WORDS = 100
TYPES = {"article", "conference-paper", "review"}
MAX_AUTHORS = 8
PER_PERSON = 3
SKIP_TITLE = re.compile(r"^\s*(introduction to the minitrack|introduction to the track|call for papers|"
                        r"preface|guest editorial|editorial)", re.I)
IS_NAME_PARTS = ["information systems", "information management", "information & management",
                 "mis quarterly", "ais electronic library", "association for information systems",
                 "system sciences", "global information management", "database management",
                 "decision support systems", "internet research", "electronic markets",
                 "journal of information technology"]
SELECT = ("id,display_name,publication_year,publication_date,type,primary_location,authorships,"
          "abstract_inverted_index,doi")
WINDOW = 5          # eval/run_eval.py DEFAULT_WINDOW
ON_SCREEN = 5       # first N of an aspect list (README rule 3)


def source(w: dict) -> dict:
    return ((w.get("primary_location") or {}).get("source") or {})


def is_venue(w: dict) -> bool:
    s = source(w)
    name = (s.get("display_name") or "").lower()
    return s.get("issn_l") in BASKET or any(p in name for p in IS_NAME_PARTS)


def ids_of(slug: str) -> list[str]:
    _, main, other = PEOPLE[slug]
    return [main, *other]


def authors_of(w: dict) -> list[tuple[str, str]]:
    out = []
    for a in w.get("authorships") or []:
        aid = short_id((a.get("author") or {}).get("id"))
        if aid:
            out.append((aid, (a.get("author") or {}).get("display_name") or aid))
    return out


# --- 1. paper rule --------------------------------------------------------------------------
def select(oa: OpenAlex) -> dict:
    out = {}
    for slug in PEOPLE:
        ids = ids_of(slug)
        ws = oa.list("works", f"author.id:{'|'.join(ids)},publication_year:{YEARS[0]}-{YEARS[1]}",
                     select=SELECT, per_page=200, max_pages=3)
        seen_titles = set()
        keep = []
        for w in ws:
            wid = short_id(w["id"])
            title = w.get("display_name") or ""
            ab = abstract_text(w)
            reason = None
            if wid in NAMESAKE_WORKS:
                reason = "namesake"
            elif w.get("type") not in TYPES:
                reason = f"type {w.get('type')}"
            elif len(ab.split()) < MIN_WORDS:
                reason = f"abstract {len(ab.split())} words"
            elif len(w.get("authorships") or []) > MAX_AUTHORS:
                reason = f"{len(w.get('authorships') or [])} authors"
            elif SKIP_TITLE.search(title):
                reason = "track introduction / editorial title"
            if reason:
                continue
            keep.append(w)
        keep.sort(key=lambda w: (not is_venue(w), _neg_date(w.get("publication_date")), w["id"]))
        chosen = []
        for w in keep:
            key = re.sub(r"\W+", " ", (w.get("display_name") or "").lower()).strip()
            if key in seen_titles:           # same paper twice on one profile (two records)
                continue
            seen_titles.add(key)
            chosen.append(w)
            if len(chosen) == PER_PERSON:
                break
        out[slug] = [paper_entry(oa, slug, w) for w in chosen]
        print(f"{slug}: {len(ws)} works {YEARS[0]}-{YEARS[1]}, {len(keep)} qualify, chosen:")
        for p in out[slug]:
            print(f"   {p['work_id']} {p['publication_date']} IS={p['is_venue']} {p['venue'][:35]!r} "
                  f"au={len(p['author_ids'])} excl={len(p['exclude_work_ids'])} | {p['title'][:70]}")
    PAPERS.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def _neg_date(d: str | None) -> str:
    """Sort key so later dates come first."""
    d = d or "0000-00-00"
    return "".join(chr(ord("9") - int(c) + ord("0")) if c.isdigit() else c for c in d)


def paper_entry(oa: OpenAlex, slug: str, w: dict) -> dict:
    y = w["publication_year"]
    au = authors_of(w)
    author_ids = [a for a, _ in au]
    # earlier versions, the evaluation's own rule (eval/build_testset.py), over all authors
    prior = oa.works_by_authors(author_ids, from_year=y - WINDOW, before_year=y,
                                select="id,display_name,publication_year,authorships", max_pages=3)
    earlier = []
    own = set(author_ids)
    for pw in prior:
        pids = {a for a, _ in authors_of(pw)}
        sim = title_sim(pw.get("display_name") or "", w.get("display_name") or "")
        shared = len(pids & own)
        if sim >= 0.5 or (sim >= 0.34 and shared >= 2):
            earlier.append({"work_id": short_id(pw["id"]), "year": pw.get("publication_year"),
                            "title": pw.get("display_name"), "title_sim": round(sim, 2),
                            "shared_authors": shared})
    return {
        "person": slug, "person_ids": ids_of(slug), "work_id": short_id(w["id"]),
        "title": w.get("display_name"), "year": y, "publication_date": w.get("publication_date"),
        "type": w.get("type"), "venue": source(w).get("display_name") or "?", "is_venue": is_venue(w),
        "doi": w.get("doi"), "author_ids": author_ids, "author_names": [n for _, n in au],
        "abstract": abstract_text(w), "earlier_versions": earlier,
        "exclude_work_ids": [short_id(w["id"])] + [e["work_id"] for e in earlier],
    }


# --- 2. scoring a run -----------------------------------------------------------------------
def where(run: dict, ids: list[str]) -> dict:
    ids = set(ids)
    pos_overall = next((i + 1 for i, p in enumerate(run["top_overall"]) if p in ids), None)
    aspect_pos = {}
    for a, lst in run["top"].items():
        r = next((i + 1 for i, p in enumerate(lst) if p in ids), None)
        if r:
            aspect_pos[a] = r
    people = {p["id"]: p for p in run["people"]}
    hit = next((people[p] for p in ids if p in people), None)
    in_pool = any(p in set(pipeline._debug.get("pool") or []) for p in ids)
    return {
        "overall": pos_overall, "aspects": aspect_pos,
        "best_aspect_rank": min(aspect_pos.values()) if aspect_pos else None,
        "strict": bool(pos_overall and pos_overall <= 10),
        "on_screen": bool((pos_overall and pos_overall <= 10) or
                          any(r <= ON_SCREEN for r in aspect_pos.values())),
        "in_pool": in_pool,
        "fit": (hit or {}).get("fit"),
        "evidence": [(e.get("work_id"), e.get("year"), e.get("title")) for e in (hit or {}).get("evidence", [])],
        "id_found": hit["id"] if hit else None,
    }


def semantic_rank(oa: OpenAlex, p: dict) -> int | None:
    paper = {"work_id": p["work_id"], "year": p["year"], "abstract": p["abstract"],
             "exclude_work_ids": p["exclude_work_ids"], "eligible_ids": p["person_ids"]}
    res = semantic_baseline(oa, paper, WINDOW)
    ranks = [r for r in res["truth_ranks"].values() if r]
    return min(ranks) if ranks else None


def hidden(oa: OpenAlex, only: str | None, redo: bool = False) -> None:
    papers = json.loads(PAPERS.read_text(encoding="utf-8"))
    results = json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {}
    for slug, plist in papers.items():
        if only and slug != only:
            continue
        for p in plist:
            if p["work_id"] in results and not redo:
                continue
            try:
                run = pipeline.run(p["abstract"], before_year=p["year"],
                                   exclude_work_ids=set(p["exclude_work_ids"]), why_lines=False, oa=oa)
                me = where(run, p["person_ids"])
                others = {a: where(run, [a]) for a in p["author_ids"] if a not in p["person_ids"]}
                sem = semantic_rank(oa, p)
            except Exception as e:                 # one failure must not stop the batch
                print(f"{slug:9s} {p['work_id']} ERROR {type(e).__name__}: {e}", flush=True)
                continue
            results[p["work_id"]] = {
                "person": slug, "title": p["title"], "year": p["year"], "venue": p["venue"],
                "aspects": [(a["id"], a["label"]) for a in run["aspects"]],
                "person_result": me, "semantic_rank": sem,
                "coauthors_found": {a: {"name": n, "on_screen": others[a]["on_screen"],
                                        "overall": others[a]["overall"],
                                        "best_aspect_rank": others[a]["best_aspect_rank"]}
                                    for a, n in zip(p["author_ids"], p["author_names"]) if a in others},
                "pipeline": run["stats"].get("pipeline_version"),
                "cost_usd": run["stats"].get("cost_usd"),
            }
            RESULTS.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
            flag = "FOUND" if me["on_screen"] else ("pool" if me["in_pool"] else "miss")
            print(f"{slug:9s} {p['work_id']} {flag:5s} overall={me['overall']} aspects={me['aspects']} "
                  f"semantic={sem} | {p['title'][:60]}", flush=True)


# --- 3. saving showcase runs ----------------------------------------------------------------
def holdout_block(p: dict) -> dict:
    return {
        "work_id": p["work_id"], "title": p["title"], "journal": p["venue"], "year": p["year"],
        "doi": p.get("doi"),
        "authors": [{"id": a, "name": n} for a, n in zip(p["author_ids"], p["author_names"])],
        "before_year": p["year"], "excluded_work_ids": p["exclude_work_ids"],
        "note": (f"Held-out paper by {PEOPLE[p['person']][0]}: the tool searched only work published "
                 f"before {p['year']}, with this paper and its earlier versions hidden. "
                 "The authors were not given to it."),
        "mode": "collaborator",
    }


def save(run: dict, slug: str) -> Path:
    assert slug.startswith("showcase_"), slug
    problems = check_run(run)
    if problems:
        print("VALIDATION:", problems)
    return pipeline.save_run(run, slug)


def save_hidden(oa: OpenAlex, work_id: str, slug: str) -> None:
    papers = json.loads(PAPERS.read_text(encoding="utf-8"))
    p = next(x for pl in papers.values() for x in pl if x["work_id"] == work_id)
    run = pipeline.run(p["abstract"], before_year=p["year"], exclude_work_ids=set(p["exclude_work_ids"]),
                       why_lines=True, oa=oa)
    run["holdout"] = holdout_block(p)
    me = where(run, p["person_ids"])
    print(json.dumps(me, ensure_ascii=False, indent=1))
    print("saved", save(run, f"showcase_{slug}"))


def project_of(slug: str) -> str:
    return (PROJECTS / f"{slug}.txt").read_text(encoding="utf-8").strip()


def area(oa: OpenAlex, slug: str, with_chair: bool, do_save: bool) -> None:
    name, main, _ = PEOPLE[slug]
    run = pipeline.run(project_of(slug), chair=main if with_chair else None, why_lines=True, oa=oa)
    me = where(run, ids_of(slug))
    print(f"{name}: overall={me['overall']} aspects={me['aspects']} fit={me['fit']}")
    for a in run["aspects"]:
        print(f"  {a['id']} {a['label']}: " + ", ".join(
            next(p['name'] for p in run['people'] if p['id'] == q) for q in run["top"][a["id"]][:5]))
    if with_chair:
        ch = run["context"]["chair"]
        print(f"chair {ch['name']}: {len(ch.get('contacts') or [])} contacts")
        names = {p["id"]: p["name"] for p in run["people"]}
        for t, team in run["teams"].items():
            for m in team["members"]:
                pt = run["paths"].get(m) or {}
                via = ", ".join(f"{v.get('name')} ({v.get('joint_papers')}/{v.get('joint_with_chair')})"
                                for v in pt.get("via") or [])
                print(f"  {t}: {names.get(m, m)} direct={pt.get('direct')} via: {via or 'none'}")
    if do_save:
        print("saved", save(run, f"showcase_{slug}_{'chair' if with_chair else 'area'}"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["select", "hidden", "save-hidden", "area", "chair"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--only")
    ap.add_argument("--slug")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--redo", action="store_true", help="hidden: rerun papers already scored")
    a = ap.parse_args()
    oa = OpenAlex()
    if a.cmd == "select":
        select(oa)
    elif a.cmd == "hidden":
        hidden(oa, a.only, a.redo)
    elif a.cmd == "save-hidden":
        save_hidden(oa, a.arg, a.slug)
    elif a.cmd in ("area", "chair"):
        area(oa, a.arg, a.cmd == "chair", a.save)
    led = oa.ledger.as_dict()
    print("ledger:", {k: led.get(k) for k in ("cost_usd", "network_calls", "cache_hits",
                                               "remaining_usd", "prepaid_remaining_usd")})


if __name__ == "__main__":
    sys.exit(main())

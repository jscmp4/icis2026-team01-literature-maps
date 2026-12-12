"""Score the evaluation's test papers as demo cases, by the rule in demo/README.md.

    python -m demo.pick_cases          # table to stdout, demo/candidates.json
    python -m demo.pick_cases --md     # also demo/candidates_auto.md

Reads eval/testset.json and eval/out/{ours,semantic,keyword,citation}/<work_id>.json; never
writes to eval/. The IS share is counted from cached OpenAlex /works responses (no network).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVAL_OUT = ROOT / "eval" / "out"
TESTSET = ROOT / "eval" / "testset.json"
CACHE = ROOT / "data" / "cache" / "openalex"
PIPELINE = ROOT / "app" / "backend" / "pipeline.py"
DEFAULT_INDEX = Path(os.environ.get("TEMP", "/tmp")) / "scholar_demo_is_index.json"

JOURNAL_ORDER = ["MISQ", "ISR", "JMIS", "JAIS", "ISJ", "EJIS", "JSIS"]
# AIS Senior Scholars' Basket of 8, by ISSN-L, plus ICIS proceedings by source id / name.
BASKET = {"0276-7783": "MISQ", "1047-7047": "ISR", "0742-1222": "JMIS", "1536-9323": "JAIS",
          "1350-1917": "ISJ", "0960-085X": "EJIS", "0963-8687": "JSIS", "0268-3962": "JIT"}
ICIS_SOURCE_IDS = {"S4306419566"}
ICIS_NAMES = {"international conference on information systems"}

# Judges and teammates: (ASCII-folded surname(s), given-name stem)
INSIDERS = {
    "judge": [("abbasi", "ahmed"), ("siau", "keng"), ("yoo", "youngjin")],
    "teammate": [("jia", "shichao"), ("nickerson", "jeff"), ("bolling", "luke"),
                 ("boelling", "luke"), ("srivastava", "kinjalk")],
}
INSIDER_IDS = {"A5017579509": "judge Youngjin Yoo", "A5122281037": "judge Youngjin Yoo (LSE fragment)"}

TOP_N = 10          # strict: top_overall top 10 (Recall@10 list)
FACES = 5           # on screen: closest 5 on an aspect
WEIGHTS = {"S1": 3, "S2": 2, "S3": 1, "S4": 1, "S5": 2, "S6": 1}


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z ]+", " ", s.lower()).strip()


def insider(name: str, pid: str | None = None) -> str | None:
    if pid and pid in INSIDER_IDS:
        return INSIDER_IDS[pid]
    parts = fold(name).split()
    if len(parts) < 2:
        return None
    first, last = parts[0], parts[-1]
    for kind, people in INSIDERS.items():
        for sur, given in people:
            if last == sur and first.startswith(given):
                return f"{kind} {name}"
            # "Keng Leng Siau" style: surname anywhere after the first token
            if sur in parts[1:] and first.startswith(given):
                return f"{kind} {name}"
    return None


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def pipeline_sha() -> str:
    return hashlib.sha1(PIPELINE.read_bytes()).hexdigest()[:10]


# ---- IS venue index from the cache ------------------------------------------------------------
def venue_code(work: dict) -> str | None:
    src = ((work.get("primary_location") or {}).get("source") or {})
    if not src:
        return None
    issn = src.get("issn_l")
    if issn in BASKET:
        return BASKET[issn]
    for i in src.get("issn") or []:
        if i in BASKET:
            return BASKET[i]
    sid = (src.get("id") or "").rsplit("/", 1)[-1]
    if sid in ICIS_SOURCE_IDS or fold(src.get("display_name") or "") in ICIS_NAMES:
        return "ICIS"
    return None


def build_index(index_path: Path, rebuild: bool = False, reuse: bool = False) -> dict:
    """{"authors": author id -> [[year, venue_code, work_id], ...] for cached works in an IS venue,
        "works": work id -> [author ids] for every cached work (for the G4 earlier-version check)}."""
    if reuse and index_path.exists() and not rebuild:
        # Keep the last index even though the cache grew (a rebuild reads ~13 GB). Works cached
        # since then, including the per-author cache records (path "#each/..."), are not in it.
        idx = read(index_path)
        return {"authors": idx["authors"], "works": idx["works"]}
    files = sorted(CACHE.glob("*/*.json"))
    stamp = [len(files), max((f.stat().st_mtime for f in files), default=0)]
    if index_path.exists() and not rebuild:
        idx = read(index_path)
        if idx.get("stamp") == stamp and "works" in idx:
            return {"authors": idx["authors"], "works": idx["works"]}
    authors: dict[str, dict[str, list]] = defaultdict(dict)
    work_authors: dict[str, list[str]] = {}
    for f in files:
        try:
            rec = read(f)
        except (OSError, json.JSONDecodeError):
            continue
        if rec.get("path") != "/works":
            continue
        for w in (rec.get("body") or {}).get("results") or []:
            wid = (w.get("id") or "").rsplit("/", 1)[-1]
            aids = [((a.get("author") or {}).get("id") or "").rsplit("/", 1)[-1]
                    for a in w.get("authorships") or []]
            aids = [a for a in aids if a]
            if aids and wid not in work_authors:
                work_authors[wid] = aids
            code = venue_code(w)
            if not code:
                continue
            for aid in aids:
                authors[aid][wid] = [w.get("publication_year"), code, wid]
    out = {a: list(ws.values()) for a, ws in authors.items()}
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps({"stamp": stamp, "authors": out, "works": work_authors}),
                          encoding="utf-8")
    return {"authors": out, "works": work_authors}


def is_works(index: dict, pid: str, y0: int, y1: int) -> list[list]:
    return [w for w in index["authors"].get(pid, []) if w[0] and y0 <= w[0] <= y1]


VERDICTS = Path(__file__).resolve().parent / "g4_verdicts.json"


def g4_check(paper: dict, person: dict | None, index: dict, verdicts: dict) -> dict:
    """G4: does this find rest only on suspected earlier versions of the held-out paper?
    Suspect = an evidence paper with 2+ of the held-out paper's authors (or unknown authors)."""
    held = set(paper["author_ids"])
    ev = (person or {}).get("evidence") or []
    suspect, clean = [], []
    for e in ev:
        auths = index["works"].get(e["work_id"])
        (suspect if auths is None or len(held & set(auths)) >= 2 else clean).append(e["work_id"])
    v = (verdicts.get(paper["work_id"]) or {}).get((person or {}).get("id"), {}).get("verdict")
    if clean:
        status = "counts"
    elif v == "different study":
        status = "counts (hand check: different study)"
    elif v == "same study":
        status = "does not count (hand check: same study)"
    else:
        status = "needs hand check"
    return {"suspect": suspect, "clean": clean, "verdict": v, "status": status,
            "counts": status.startswith("counts")}


# ---- scoring ----------------------------------------------------------------------------------
def rank_in(lst: list[str], pid: str) -> int | None:
    return lst.index(pid) + 1 if pid in lst else None


def score_paper(paper: dict, ours: dict, sem: dict | None, others: dict, index: dict,
                current_sha: str, verdicts: dict) -> dict:
    wid = paper["work_id"]
    name_of = dict(zip(paper["author_ids"], paper["author_names"]))
    eligible = paper["eligible_ids"]
    year = paper["year"]
    y0, y1 = year - 5, year - 1
    people = {p["id"]: p for p in ours.get("people", [])}
    aspects = ours.get("aspects", [])
    aspect_ids = [a["id"] for a in aspects]
    label = {a["id"]: a["label"] for a in aspects}
    top_overall = ours.get("top_overall", [])
    top = ours.get("top", {})
    sem_top = (sem or {}).get("top_overall", [])
    sem_ranks = (sem or {}).get("truth_ranks", {})

    # G1: insiders among the authors
    insider_authors = [x for x in (insider(n, i) for i, n in name_of.items()) if x]

    authors = []
    for a in eligible:
        strict = rank_in(top_overall[:TOP_N], a)
        asp_ranks = {x: rank_in(top.get(x, []), a) for x in aspect_ids}
        asp_ranks = {x: r for x, r in asp_ranks.items() if r}
        best_aspect = min(asp_ranks, key=lambda x: (asp_ranks[x], -people.get(a, {}).get("fit", {}).get(x, 0))) \
            if asp_ranks else None
        on_screen = bool(strict) or any(r <= FACES for r in asp_ranks.values())
        sem_rank = sem_ranks.get(a)
        sem_found = a in sem_top[:TOP_N]
        authors.append({
            "id": a, "name": name_of.get(a, a),
            "ours_overall_rank": ours.get("truth_ranks", {}).get(a),
            "ours_strict": bool(strict), "ours_on_screen": on_screen,
            "aspect_ranks": {label[x]: r for x, r in asp_ranks.items()},
            "best_aspect": label.get(best_aspect) if best_aspect else None,
            "close_on": [label[x] for x in (people.get(a, {}).get("fit") or {}) if x in label],
            "semantic_rank": sem_rank, "semantic_top10": sem_found,
            "others": {m: (o.get("truth_ranks") or {}).get(a) for m, o in others.items()},
            "merged_note": (people.get(a, {}).get("seniority") or {}).get("note"),
        })

    win_strict_all = [x for x in authors if x["ours_strict"] and not x["semantic_top10"]]
    win_screen_all = [x for x in authors if x["ours_on_screen"] and not x["semantic_top10"]]
    sem_only = [x for x in authors if x["semantic_top10"] and not x["ours_on_screen"]]
    for x in win_screen_all:
        x["g4"] = g4_check(paper, people.get(x["id"]), index, verdicts)
    win_screen = [x for x in win_screen_all if x["g4"]["counts"]]
    win_strict = [x for x in win_strict_all if x in win_screen]

    ok_run = len(aspect_ids) >= 3 and bool(top_overall)
    gates = {"G1": not insider_authors, "G2": bool(win_screen_all), "G3": ok_run,
             "G4": bool(win_screen)}

    # S1
    s1 = len(win_screen) / len(eligible) if eligible else 0.0
    # S2
    best = {x["best_aspect"] for x in win_screen if x["best_aspect"]}
    if len(best) >= 2:
        s2 = 1.0
    elif len(win_screen) == 1 and len(win_screen[0]["close_on"]) >= 2:
        s2 = 0.5
    else:
        s2 = 0.0
    # S3
    teams = ours.get("teams", {})
    roles = ["supervisor", "reviewer", "collaborator"]
    s3 = sum(1 for r in roles if r in teams and not teams[r].get("missing")) / len(roles)
    # S4
    early_pick = (teams.get("reviewer") or {}).get("early_pick")
    s4 = 1.0 if early_pick else 0.0
    # S5
    top10 = top_overall[:TOP_N]
    is_hits = {p: is_works(index, p, y0, y1) for p in top10}
    s5 = sum(1 for p in top10 if is_hits[p]) / len(top10) if top10 else 0.0
    # S6
    shown = set(top10) | {x["id"] for x in win_screen}
    for r in roles:
        shown |= set((teams.get(r) or {}).get("members") or [])
    merged = sorted(p for p in shown
                    if "merged" in ((people.get(p, {}).get("seniority") or {}).get("note") or ""))
    s6 = 1 - len(merged) / len(shown) if shown else 1.0

    parts = {"S1": s1, "S2": s2, "S3": s3, "S4": s4, "S5": s5, "S6": s6}
    total = sum(WEIGHTS[k] * v for k, v in parts.items())

    flags = []
    insiders_in_run = sorted({x for x in (insider(p.get("name", ""), p["id"])
                                          for p in ours.get("people", [])) if x})
    if insiders_in_run:
        flags.append("insider in results: " + "; ".join(insiders_in_run))
    for x in win_screen_all:
        if not x["g4"]["counts"]:
            flags.append(f"G4: {x['name']} {x['g4']['status']} (evidence {x['g4']['suspect']})")
    for x in win_screen:
        if x["merged_note"]:
            flags.append(f"found author {x['name']}: {x['merged_note']}")
    if merged:
        flags.append(f"{len(merged)} shown people flagged as possible merged profiles")
    sha = (ours.get("stats") or {}).get("pipeline_sha1")
    if sha and sha != current_sha:
        flags.append(f"run made by older pipeline {sha} (current {current_sha})")
    if s5 < 0.5:
        flags.append(f"IS share {s5:.0%}: audience may not know the names")
    if sem_only:
        flags.append("semantic found what we missed: " + ", ".join(
            f"{x['name']} (semantic #{x['semantic_rank']})" for x in sem_only))

    return {
        "work_id": wid, "journal": paper["journal"], "year": year, "title": paper["title"],
        "n_authors": len(paper["author_ids"]), "n_eligible": len(eligible),
        "insider_authors": insider_authors, "gates": gates, "eligible": all(gates.values()),
        "win_strict": [x["name"] for x in win_strict], "win_on_screen": [x["name"] for x in win_screen],
        "win_before_g4": [x["name"] for x in win_screen_all],
        "parts": {k: round(v, 3) for k, v in parts.items()}, "score": round(total, 2),
        "aspects": [a["label"] for a in aspects],
        "team_sizes": {r: len((teams.get(r) or {}).get("members") or []) for r in roles},
        "early_pick": early_pick,
        "top10_is": [{"id": p, "name": people.get(p, {}).get("name", p),
                      "is_venues": sorted({w[1] for w in is_hits[p]}), "n_is": len(is_hits[p])}
                     for p in top10],
        "authors": authors, "flags": flags, "pipeline_sha1": sha,
    }


def overall(scored: list[dict], papers: dict) -> dict:
    """Paper-level counts across every finished paper (not just eligible ones)."""
    n = len(scored)

    def share(key_fn):
        return sum(1 for s in scored if key_fn(s)) / n if n else 0.0

    return {
        "papers_finished": n,
        "papers_in_testset": len(papers),
        "any_real_author_ours_strict": share(lambda s: any(a["ours_strict"] for a in s["authors"])),
        "any_real_author_ours_on_screen": share(lambda s: any(a["ours_on_screen"] for a in s["authors"])),
        "any_real_author_semantic_top10": share(lambda s: any(a["semantic_top10"] for a in s["authors"])),
        "wins_on_screen_vs_semantic": sum(1 for s in scored if s["gates"]["G2"]),
        "wins_after_g4": sum(1 for s in scored if s["gates"]["G2"] and s["gates"]["G4"]),
        "losses_semantic_only": sum(1 for s in scored
                                    if any(a["semantic_top10"] and not a["ours_on_screen"]
                                           for a in s["authors"])),
        "eligible": sum(1 for s in scored if s["eligible"]),
        "author_recall_ours_strict": _recall(scored, "ours_strict"),
        "author_recall_ours_on_screen": _recall(scored, "ours_on_screen"),
        "author_recall_semantic_top10": _recall(scored, "semantic_top10"),
    }


def _recall(scored: list[dict], key: str) -> float:
    per = [sum(1 for a in s["authors"] if a[key]) / len(s["authors"]) for s in scored if s["authors"]]
    return sum(per) / len(per) if per else 0.0


def write_md(path: Path, scored: list[dict], summary: dict, current_sha: str) -> None:
    lines = ["# Demo candidates: automatic table", "",
             f"Generated by `python -m demo.pick_cases --md` (pipeline.py sha1 now `{current_sha}`). "
             "Do not edit by hand; the reading is in `candidates.md`. Rule: `README.md`.", "",
             f"Papers finished: {summary['papers_finished']} of {summary['papers_in_testset']}.", "",
             "| Across finished papers | Value |", "|---|---|",
             f"| Papers with a real author in our top 10 overall (strict) | {summary['any_real_author_ours_strict']:.0%} |",
             f"| Papers with a real author on our screen (top 10 overall or 5 closest on an aspect) | {summary['any_real_author_ours_on_screen']:.0%} |",
             f"| Papers with a real author in semantic top 10 | {summary['any_real_author_semantic_top10']:.0%} |",
             f"| Mean share of real authors, ours strict / ours on screen / semantic top 10 | "
             f"{summary['author_recall_ours_strict']:.0%} / {summary['author_recall_ours_on_screen']:.0%} / "
             f"{summary['author_recall_semantic_top10']:.0%} |",
             f"| Papers where we find a real author semantic misses (G2) | {summary['wins_on_screen_vs_semantic']} |",
             f"| ... of which the find is not only through an earlier version (G4) | {summary['wins_after_g4']} |",
             f"| Papers where semantic finds a real author we do not show | {summary['losses_semantic_only']} |",
             f"| Papers passing all gates | {summary['eligible']} |", "",
             "| # | Paper | Gates | Score | S1 S2 S3 S4 S5 S6 | Found by us, missed by semantic | Flags |",
             "|---|---|---|---|---|---|---|"]
    for i, s in enumerate(scored, 1):
        g = "".join(k[-1] if v else "-" for k, v in s["gates"].items())
        p = " ".join(f"{v:.2f}".rstrip("0").rstrip(".") for v in s["parts"].values())
        found = "; ".join(f"{a['name']} (ours: overall #{a['ours_overall_rank']}, aspect "
                          f"{a['aspect_ranks']}; semantic #{a['semantic_rank']}; G4 {a['g4']['status']})"
                          for a in s["authors"] if a["ours_on_screen"] and not a["semantic_top10"])
        lines.append(f"| {i} | `{s['work_id']}` {s['journal']} {s['year']}: {s['title'][:70]} | {g} | "
                     f"{s['score']:.2f} | {p} | {found or '-'} | {'; '.join(s['flags']) or '-'} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", action="store_true", help="write demo/candidates_auto.md")
    ap.add_argument("--index", type=Path, default=DEFAULT_INDEX, help="IS venue index cache file")
    ap.add_argument("--rebuild-index", action="store_true")
    ap.add_argument("--reuse-index", action="store_true",
                    help="use the saved index even if the cache changed (fast; misses newer works)")
    args = ap.parse_args()

    papers = {p["work_id"]: p for p in read(TESTSET)["papers"]}
    index = build_index(args.index, args.rebuild_index, args.reuse_index)
    current = pipeline_sha()
    verdicts = read(VERDICTS) if VERDICTS.exists() else {}
    scored = []
    for f in sorted((EVAL_OUT / "ours").glob("*.json")):
        wid = f.stem
        if wid not in papers:
            continue
        ours = read(f)
        sem_path = EVAL_OUT / "semantic" / f"{wid}.json"
        sem = read(sem_path) if sem_path.exists() else None
        others = {m: read(EVAL_OUT / m / f"{wid}.json") for m in ("keyword", "citation")
                  if (EVAL_OUT / m / f"{wid}.json").exists()}
        scored.append(score_paper(papers[wid], ours, sem, others, index, current, verdicts))

    jorder = {j: i for i, j in enumerate(JOURNAL_ORDER)}
    scored.sort(key=lambda s: (not s["eligible"], -s["score"], -len(s["win_strict"]),
                               jorder.get(s["journal"], 99), s["work_id"]))
    summary = overall(scored, papers)
    (ROOT / "demo" / "candidates.json").write_text(
        json.dumps({"summary": summary, "pipeline_sha1_now": current, "papers": scored},
                   indent=1, ensure_ascii=False), encoding="utf-8")
    if args.md:
        write_md(ROOT / "demo" / "candidates_auto.md", scored, summary, current)

    print(json.dumps(summary, indent=1))
    for s in scored[:12]:
        print(f"{'OK ' if s['eligible'] else '-- '}{s['score']:5.2f} {s['work_id']} {s['journal']} "
              f"{s['year']} gates={s['gates']} win={s['win_on_screen']} strict={s['win_strict']} "
              f"flags={s['flags']}")


if __name__ == "__main__":
    main()

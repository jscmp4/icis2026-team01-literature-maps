"""List every name a showcase run puts on screen, with the signals needed to hand-check it.

    python -m demo.check_run app/runs/showcase_proof.json [more runs] [--faces 5] [--out-dir demo/checks_raw]

On screen = the closest FACES people per aspect, every team member, the submitting authors and
the chair. For each: band and seniority evidence, the merged-profile note, the 3 evidence papers
(with the author name exactly as printed on each paper, from the cached OpenAlex works), the
"why" line, IS venues in the recent window, and any judge or teammate match.
Reads only app/runs/ and data/cache/; no network.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from demo.pick_cases import BASKET, DEFAULT_INDEX, ICIS_NAMES, ICIS_SOURCE_IDS, fold, insider, read
NAMESAKE_WORKS = {"W7247605076", "W7247776374", "W4411607524", "W4404548466", "W7154332640"}  # demo/people.md


def scan(work_ids: set[str], people_ids: set[str], y0: int, y1: int, before_year: int | None = None):
    """(work id, author id) -> printed author name for the evidence works, and author id ->
    {work id: [institution names]} for the shown people's works published y0..y1 (to spot merged
    profiles: many unrelated institutions). Asks the cached client for each person's works with
    the pipeline's own parameters (works_by_author_each), so this is a cache read for every
    scored person; people only on a chair path may cost one small list request each."""
    from app.backend import pipeline
    from app.backend.openalex import OpenAlex
    oa = _client()
    names: dict[tuple[str, str], str] = {}
    insts: dict[str, dict[str, list[str]]] = {p: {} for p in people_ids}
    works = oa.works_by_author_each(sorted(people_ids), from_year=y0, before_year=before_year,
                                    select=pipeline.WORK_SELECT)
    isv: dict[str, set[str]] = {p: set() for p in people_ids}
    flat = [w for wl in works.values() for w in wl] if isinstance(works, dict) else works
    for w in flat:
        src = ((w.get("primary_location") or {}).get("source") or {})
        code = BASKET.get(src.get("issn_l")) or ("ICIS" if src.get("id", "").rsplit("/", 1)[-1] in ICIS_SOURCE_IDS
                                                  or (src.get("display_name") or "").lower() in ICIS_NAMES else None)
        wid = (w.get("id") or "").rsplit("/", 1)[-1]
        yr = w.get("publication_year") or 0
        for a in w.get("authorships") or []:
            aid = ((a.get("author") or {}).get("id") or "").rsplit("/", 1)[-1]
            if wid in work_ids:
                names[(wid, aid)] = a.get("raw_author_name") or (a.get("author") or {}).get("display_name")
            if aid in insts and y0 <= yr <= y1:
                insts[aid][wid] = [i.get("display_name") for i in a.get("institutions") or []
                                   if i.get("display_name")]
                if code:
                    isv[aid].add(code)
    return names, insts, isv


_OA = []


def _client():
    if not _OA:
        import logging
        from app.backend.openalex import OpenAlex
        logging.getLogger("httpx").setLevel(logging.WARNING)
        _OA.append(OpenAlex())
    return _OA[0]


def surname_ok(display: str, raw: str | None) -> bool:
    if not raw:
        return True
    d, r = fold(display).split(), fold(raw).split()
    return bool(d and r and (d[-1] in r or r[-1] in d))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", type=Path, nargs="+")
    ap.add_argument("--faces", type=int, default=5)
    ap.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    ap.add_argument("--out-dir", type=Path, help="write <out-dir>/<run name minus showcase_>.md per run")
    args = ap.parse_args()
    index = None                             # IS venues now come from the scanned works
    for path in args.runs:
        if args.out_dir:
            out = args.out_dir / (path.stem.replace("showcase_", "") + ".md")
            with open(out, "w", encoding="utf-8") as fh:
                old, sys.stdout = sys.stdout, fh
                try:
                    check(path, args.faces, index)
                finally:
                    sys.stdout = old
            print("wrote", out)
        else:
            check(path, args.faces, index)


def check(run_path: Path, faces: int, index: dict) -> None:
    run = read(run_path)
    people = {p["id"]: p for p in run["people"]}
    lab = {a["id"]: a["label"] for a in run["aspects"]}
    by = run["stats"].get("before_year")
    year = int(by) - 1 if by else int(run["created"][:4])
    y0 = year - run["settings"].get("recent_years", 5) + 1

    shown: dict[str, list[str]] = {}
    for a, ids in run["top"].items():
        for i, p in enumerate(ids[:faces], 1):
            shown.setdefault(p, []).append(f"{lab[a]} #{i}")
    for role, t in run["teams"].items():
        for m in t["members"]:
            shown.setdefault(m, []).append(f"{role} team")
        if t.get("early_pick"):
            shown.setdefault(t["early_pick"], []).append("reviewer early pick")
    ctx = run.get("context") or {}
    for s in ctx.get("submitting_authors") or []:
        shown.setdefault(s["id"], []).append("submitting author")
    if ctx.get("chair"):
        shown.setdefault(ctx["chair"]["id"], []).append("chair")
    for pid, path in (run.get("paths") or {}).items():
        for v in path.get("via") or []:
            shown.setdefault(v["id"], []).append(f"path via for {people.get(pid, {}).get('name', pid)}")

    ev_ids = {e["work_id"] for p in shown if p in people for e in people[p].get("evidence") or []}
    raw, insts, isv = scan(ev_ids, set(shown), y0, year, by)
    truth = {a["id"]: a["name"] for a in (run.get("holdout") or {}).get("authors", [])}

    print(f"# {run_path.name}: {len(shown)} names on screen (window {y0}-{year}), pipeline "
          f"{run['settings'].get('pipeline_version')}\n")
    by_name: dict[str, list[str]] = {}
    for pid in shown:
        by_name.setdefault(fold(people.get(pid, {}).get("name", pid)), []).append(pid)
    dups = {n: ids for n, ids in by_name.items() if len(ids) > 1}
    if dups:
        print(f"SPLIT PROFILES ON SCREEN (same name, different ids): {dups}\n")
    for pid, where in shown.items():
        p = people.get(pid, {"name": pid})
        s = p.get("seniority") or {}
        flags = []
        if pid in truth:
            flags.append("REAL AUTHOR of the held-out paper")
        ins = insider(p.get("name", ""), pid)
        if ins:
            flags.append("INSIDER: " + ins)
        if s.get("note"):
            flags.append("note: " + s["note"])
        if p.get("conflict"):
            flags.append("conflict: " + p["conflict"])
        bad_raw = [(e["work_id"], raw.get((e["work_id"], pid))) for e in p.get("evidence") or []
                   if not surname_ok(p.get("name", ""), raw.get((e["work_id"], pid)))]
        if bad_raw:
            flags.append(f"printed name differs on {bad_raw}")
        all_inst = {i for ws in insts.get(pid, {}).values() for i in ws}
        ev_inst = {i for e in p.get("evidence") or [] for i in insts.get(pid, {}).get(e["work_id"], [])}
        if len(all_inst) >= 6:
            flags.append(f"{len(all_inst)} institutions on {len(insts[pid])} cached works {y0}-{year}: "
                         "check for a merged profile")
        nam = [e["work_id"] for e in p.get("evidence") or [] if e["work_id"] in NAMESAKE_WORKS]
        if nam:
            flags.append(f"NAMESAKE WORK as evidence: {nam}")
        chair_id = ((run.get("context") or {}).get("chair") or {}).get("id")
        pa = (run.get("paths") or {}).get(pid) or {}
        if chair_id and chair_id in (pa.get("alternates_same_circle") or []) + (pa.get("alternates_other_circle") or []):
            flags.append("CHAIR LISTED AS AN ALTERNATE for this person: do not click Declined here")
        if ev_inst and p.get("institution") and p["institution"] not in ev_inst:
            flags.append(f"profile institution {p['institution']!r} not on any evidence paper "
                         f"(evidence: {sorted(ev_inst)[:3]})")
        print(f"## {p.get('name')} ({pid}), {p.get('institution')}")
        print(f"- shown as: {'; '.join(where)}")
        print(f"- band {p.get('band')}: first {s.get('first_year')}, career {s.get('career_years')}y, "
              f"recent {s.get('recent_papers')}, last-author {s.get('last_author_share')}, "
              f"supervises {s.get('supervises')}")
        print(f"- fit: { {lab.get(k, k): v for k, v in (p.get('fit') or {}).items()} }")
        print(f"- IS venues {y0}-{year}: {sorted(isv.get(pid, ())) or 'none'}; works in window: {len(insts.get(pid, {}))}")
        for e in p.get("evidence") or []:
            print(f"  - [{lab.get(e['aspect'], e['aspect'])}] {e['title']} ({e['year']}, {e.get('venue')}), "
                  f"sim {e.get('sim')}; printed as: {raw.get((e['work_id'], pid))}")
        print(f"- why: {p.get('why')}")
        if pid in (run.get("paths") or {}):
            pa = run["paths"][pid]
            print(f"- path: via {[v['name'] for v in pa.get('via') or []]}, direct {pa.get('direct')}, "
                  f"alternates same circle {[people.get(x, {}).get('name', x) for x in pa.get('alternates_same_circle') or []]}, "
                  f"other {[people.get(x, {}).get('name', x) for x in pa.get('alternates_other_circle') or []]}")
        print(f"- FLAGS: {'; '.join(flags) if flags else 'none'}\n")


if __name__ == "__main__":
    main()

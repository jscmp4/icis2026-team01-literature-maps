"""Make a showcase run with the real pipeline and save it as app/runs/showcase_<slug>.json.

    python -m demo.make_showcase proof    W4410080405 --slug proof
    python -m demo.make_showcase reviewer W4410080405 --slug reviewer --chair A5084449778
    python -m demo.make_showcase story    --project-file demo/story_project.txt --slug story
    python -m demo.make_showcase edit     W4410080405 --slug proof_edit --aspect a4 \
        --label "..." --query "..."

proof / reviewer / edit use the evaluation's own hold-out: before_year = the paper's year and
exclude_work_ids = the paper plus its earlier versions (eval/testset.json). Only names starting
with "showcase_" are written; app/runs/demo.json is never touched.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path

logging.getLogger("httpx").setLevel(logging.WARNING)   # request URLs carry api_key=

from app.backend import pipeline                     # noqa: E402
from app.backend.openalex import OpenAlex            # noqa: E402
from app.backend.validate import check_run           # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TESTSET = ROOT / "eval" / "testset.json"
RUNS = ROOT / "app" / "runs"


def paper_of(work_id: str) -> dict:
    papers = {p["work_id"]: p for p in json.loads(TESTSET.read_text(encoding="utf-8"))["papers"]}
    return papers[work_id]


def holdout_block(p: dict) -> dict:
    """Proposed optional RunResult field (see app/CONTRACT.md, Changes): what was hidden."""
    names = dict(zip(p["author_ids"], p["author_names"]))
    return {
        "work_id": p["work_id"], "title": p["title"], "journal": p["journal"], "year": p["year"],
        "doi": p.get("doi"),
        "authors": [{"id": a, "name": names[a], "has_earlier_work": a in p["eligible_ids"]}
                    for a in p["author_ids"]],
        "before_year": p["year"],
        "excluded_work_ids": p["exclude_work_ids"],
        "note": (f"Held-out test paper: the tool searched only work published before {p['year']}, "
                 "with this paper and its earlier versions hidden. The authors were not given to it."),
    }


def summary(run: dict, p: dict | None) -> str:
    people = {x["id"]: x for x in run["people"]}
    lab = {a["id"]: a["label"] for a in run["aspects"]}
    out = [f"aspects: {[(a['id'], a['label'], a['n_close']) for a in run['aspects']]}",
           f"people: {len(people)}; seconds {run['stats'].get('seconds')}; "
           f"cost ${run['stats'].get('cost_usd')}"]
    if p:
        for a, n in zip(p["author_ids"], p["author_names"]):
            if a not in p["eligible_ids"]:
                continue
            ov = run["top_overall"].index(a) + 1 if a in run["top_overall"] else None
            asp = {lab[k]: v.index(a) + 1 for k, v in run["top"].items() if a in v}
            c = people.get(a, {}).get("conflict")
            out.append(f"real author {n}: overall #{ov}, aspects {asp}, conflict {c}")
    for role, t in run["teams"].items():
        out.append(f"team {role}: {[people.get(m, {}).get('name', m) for m in t['members']]} "
                   f"missing {t['missing']} early {t.get('early_pick')}")
    for k, v in run["top"].items():
        out.append(f"top {lab[k]}: {[people.get(m, {}).get('name', m) for m in v[:5]]}")
    if run.get("context", {}).get("chair"):
        ch = run["context"]["chair"]
        out.append(f"chair {ch['name']}: {len(ch.get('contacts') or [])} contacts; paths with via: "
                   f"{sum(1 for v in run['paths'].values() if v.get('via'))}/{len(run['paths'])}")
    return "\n".join(out)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["proof", "reviewer", "story", "edit"])
    ap.add_argument("work_id", nargs="?")
    ap.add_argument("--slug", required=True)
    ap.add_argument("--chair")
    ap.add_argument("--project-file", type=Path)
    ap.add_argument("--aspect"), ap.add_argument("--label"), ap.add_argument("--query")
    ap.add_argument("--no-why", action="store_true")
    ap.add_argument("--dry", action="store_true", help="do not save")
    args = ap.parse_args()

    p = paper_of(args.work_id) if args.work_id else None
    kw: dict = {"why_lines": not args.no_why}
    if p:
        project = p["abstract"]
        kw.update(before_year=p["year"], exclude_work_ids=set(p["exclude_work_ids"]))
    else:
        project = args.project_file.read_text(encoding="utf-8").strip()
    if args.kind == "reviewer":
        kw["submitting_authors"] = list(p["author_ids"])
    if args.chair:
        kw["chair"] = args.chair
    if args.kind == "edit":
        aspects = pipeline.split_aspects(project)          # cached: same split as the proof run
        for a in aspects:
            if a["id"] == args.aspect:
                a["label"], a["query"] = args.label or a["label"], args.query or a["query"]
        kw["aspects"] = aspects

    oa = OpenAlex()
    t0 = time.monotonic()
    run = pipeline.run(project, oa=oa, name=f"showcase_{args.slug}", **kw)
    if p:
        run["holdout"] = holdout_block(p)
        run["holdout"]["mode"] = args.kind
    problems = check_run(run)
    print(summary(run, p))
    print("validate:", problems or "ok", "| wall", round(time.monotonic() - t0, 1), "s |",
          oa.ledger.as_dict())
    if not args.dry:
        path = pipeline.save_run(run, f"showcase_{args.slug}")
        assert path.name.startswith("showcase_") and path.parent == RUNS
        print("saved", path)


if __name__ == "__main__":
    main()

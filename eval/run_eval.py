"""Expert-recovery experiment: can each method find the real authors of a recent IS paper,
searching only work published before it?

    python -m eval.run_eval                  # all methods; reuses saved runs and the cache
    python -m eval.run_eval --offline        # cache only (no network); repeats the numbers
    python -m eval.run_eval --methods keyword,citation,semantic --limit 5
    python -m eval.run_eval --stub           # pipeline missing: semantic baseline stands in

Methods
  ours         app.backend.pipeline.run(abstract, before_year=year, exclude_work_ids=..., why_lines=False)
  ours_single  the same pipeline with one aspect = the whole abstract (ablation: no aspect split)
  semantic     OpenAlex semantic search on the whole abstract, authors ranked by votes
  keyword      OpenAlex keyword search on 10 key terms, authors ranked by votes
  citation     authors of the keyword results, ranked by citations before the test year

Outputs: eval/out/<method>/<work_id>.json (rankings; our RunResults trimmed), eval/out/metrics.json,
eval/out/per_paper.csv, and eval/results.md (generated; hand-written notes come from
eval/interpretation.md if it exists).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

from app.backend.openalex import OpenAlex

from . import baselines as B
from . import funnel as F
from . import metrics as M
from .common import (EVAL_DIR, clip, OUT_DIR, PRICE_LIST, PRICE_SEARCH, author_profiles,
                     cached, check_budget, guard, load_testset, read_json, write_json)

ALL_METHODS = ["ours", "ours_single", "semantic", "keyword", "citation"]
LABELS = {
    "ours": "Scholar finder (LLM aspects)",
    "ours_single": "Scholar finder, one aspect (ablation)",
    "semantic": "Semantic search, whole abstract",
    "keyword": "Keyword baseline (votes)",
    "citation": "Citation baseline (most cited)",
}
EST_OURS = 0.011          # $ per uncached pipeline run (OpenAlex price list, 12 Dec)
EST_OURS_SINGLE = 0.004
DAILY_FLOOR = 0.10        # stop when the daily budget left falls below this (leave some for the demo)
DEFAULT_WINDOW = 5        # years before the test paper; same as the tool's recent_years


def out_path(method: str, work_id: str):
    return OUT_DIR / method / f"{work_id}.json"


def truth_funnel(pipeline, truth: list[str]) -> dict | None:
    """Retrieved / pool stage of each real author, read from the pipeline's _debug record of the
    run that just finished (exact, including the whole-text search added in 2026-12-12.6)."""
    from app.backend.openalex import short_id
    dbg = getattr(pipeline, "_debug", None) or {}
    if dbg.get("pool") is None:
        return None
    retrieved = set()
    lists = list((dbg.get("hits") or {}).values()) + [dbg.get("whole_hits") or []]
    for hits in lists:
        for w in hits:
            for x in w.get("authorships") or []:
                retrieved.add(short_id((x.get("author") or {}).get("id")))
    pool = set(dbg["pool"])
    whole = {a for a, _ in dbg.get("whole_scores") or []}
    return {a: {"retrieved": a in retrieved, "pool": a in pool, "whole_text_pool": a in whole}
            for a in truth}


def truth_ranks(run: dict, truth: list[str]) -> dict:
    """Where the real authors sit in the full ordering of close people (top_overall rule: sum of
    close fits, ties by best fit). None = not close on any aspect, or never retrieved."""
    people = {p["id"]: p for p in run.get("people") or []}
    scored = [p for p in people.values() if p.get("fit")]
    order = sorted(scored, key=lambda p: (-sum(p["fit"].values()), -(p.get("fit_best") or 0), p["id"]))
    pos = {p["id"]: i + 1 for i, p in enumerate(order)}
    return {a: pos.get(a) for a in truth}


def trim_run(run: dict, truth: list[str] = ()) -> dict:
    """Keep what the metrics and examples need; drop people nobody points to."""
    keep_ids = set(run.get("top_overall") or []) | set(truth)
    for ids in (run.get("top") or {}).values():
        keep_ids.update(ids)
    for t in (run.get("teams") or {}).values():
        keep_ids.update(t.get("members") or [])
    slim_people = []
    for p in run.get("people") or []:
        if p.get("id") in keep_ids:
            q = {k: p.get(k) for k in ("id", "name", "institution", "fit", "fit_best", "whole_rank",
                                        "aspects_covered", "band", "seniority", "circle", "conflict")}
            q["evidence"] = [{k: e.get(k) for k in ("aspect", "work_id", "title", "year", "sim")}
                             for e in (p.get("evidence") or [])]
            slim_people.append(q)
    out = {k: run.get(k) for k in ("schema", "created", "settings", "stats", "aspects", "top",
                                   "top_overall", "teams", "circles", "coauthor_edges", "paths")}
    out["people"] = slim_people
    out["truth_ranks"] = truth_ranks(run, list(truth))
    out["n_close"] = len([p for p in run.get("people") or [] if p.get("fit")])
    return out


def load_pipeline():
    try:
        from app.backend import pipeline  # noqa: WPS433
        return pipeline if hasattr(pipeline, "run") else None
    except Exception as e:  # not written yet, or broken
        print(f"pipeline not available: {type(e).__name__}: {e}")
        return None


def estimate(oa: OpenAlex, papers: list[dict], methods: list[str], window: int, rerun_ours: bool) -> float:
    usd = 0.0
    for p in papers:
        kw_req = B.keyword_request(p, window)
        if ("keyword" in methods or "citation" in methods) and not cached(oa, *kw_req):
            usd += PRICE_SEARCH
            if "citation" in methods:
                usd += 11 * PRICE_LIST        # author profiles for about 500 authors
        if "semantic" in methods and not cached(oa, *B.semantic_request(p, window)):
            usd += PRICE_SEARCH
        if "ours" in methods and (rerun_ours or not out_path("ours", p["work_id"]).exists()):
            usd += EST_OURS
        if "ours_single" in methods and (rerun_ours or not out_path("ours_single", p["work_id"]).exists()):
            usd += EST_OURS_SINGLE
        usd += PRICE_LIST                     # profiles of the top 10s (early-career share)
    return usd


def run_methods(oa, paper, methods, window, pipeline, stub, rerun_ours) -> dict[str, dict]:
    res: dict[str, dict] = {}
    t0 = time.monotonic()
    if "keyword" in methods or "citation" in methods:
        kw, works = B.keyword(oa, paper, window)
        kw["seconds"] = round(time.monotonic() - t0, 2)
        res["keyword"] = kw
        if "citation" in methods:
            t1 = time.monotonic()
            res["citation"] = B.citation(oa, paper, works)
            res["citation"]["seconds"] = round(time.monotonic() - t1, 2)
    if "semantic" in methods or stub:
        t1 = time.monotonic()
        res["semantic"] = B.semantic(oa, paper, window)
        res["semantic"]["seconds"] = round(time.monotonic() - t1, 2)
    for m in ("ours", "ours_single"):
        if m not in methods:
            continue
        path = out_path(m, paper["work_id"])
        if path.exists() and not rerun_ours:
            res[m] = read_json(path)
            continue
        if pipeline is None:
            if stub:
                res[m] = B.as_stub_runresult(res["semantic"])
            continue
        kwargs = dict(before_year=paper["year"], exclude_work_ids=set(paper["exclude_work_ids"]),
                      why_lines=False, oa=oa)
        if m == "ours_single":
            kwargs["aspects"] = [{"id": "a1", "label": "Whole abstract", "query": clip(paper["abstract"])}]
        t1 = time.monotonic()
        try:
            run = pipeline.run(paper["abstract"], **kwargs)
        except Exception as e:
            msg = re.sub(r"api_key=[^&\s']+", "api_key=REDACTED", f"{type(e).__name__}: {e}")
            print(f"  {m} failed on {paper['work_id']}: {msg[:300]}")
            if path.exists():           # keep the saved run rather than drop the paper
                print(f"  {m}: using the saved run for {paper['work_id']}")
                res[m] = read_json(path)
            continue
        tf = truth_funnel(pipeline, paper["eligible_ids"])
        overall = list((getattr(pipeline, "_debug", None) or {}).get("overall") or [])
        run = trim_run(run, paper["eligible_ids"])
        if tf is not None:
            run["truth_funnel"] = tf
        if overall:                     # the pipeline's full order (2026-12-12.6: fused ranks)
            pos = {a: i + 1 for i, a in enumerate(overall)}
            run["truth_ranks"] = {a: pos.get(a) for a in paper["eligible_ids"]}
        run.setdefault("stats", {})["eval_seconds"] = round(time.monotonic() - t1, 2)
        run["stats"]["pipeline_sha1"] = hashlib.sha1(Path(pipeline.__file__).read_bytes()).hexdigest()[:10]
        write_json(path, run)
        res[m] = run
    for m in ("keyword", "citation", "semantic"):
        if m in res and m in methods:
            write_json(out_path(m, paper["work_id"]), res[m])
    return res


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Expert-recovery evaluation")
    ap.add_argument("--methods", default=",".join(ALL_METHODS))
    ap.add_argument("--limit", type=int, default=None, help="first N test papers only")
    ap.add_argument("--offline", action="store_true", help="cache and saved runs only")
    ap.add_argument("--stub", action="store_true", help="semantic baseline stands in for a missing pipeline")
    ap.add_argument("--rerun-ours", action="store_true", help="call the pipeline even if a saved run exists")
    ap.add_argument("--window", type=int, default=DEFAULT_WINDOW)
    ap.add_argument("--yes", action="store_true", help="allow a run estimated above $0.25")
    ap.add_argument("--use-prepaid", action="store_true", help="keep going when the daily budget is spent")
    ap.add_argument("--no-report", action="store_true", help="skip writing results.md")
    ap.add_argument("--shard", default=None, help="i/n: only papers with index %% n == i (parallel runs)")
    args = ap.parse_args()

    methods = [m.strip() for m in args.methods.split(",") if m.strip()]
    ts = load_testset()
    papers = ts["papers"][: args.limit] if args.limit else ts["papers"]
    if args.shard:
        i, n = (int(x) for x in args.shard.split("/"))
        papers = [p for k, p in enumerate(papers) if k % n == i]
    oa = OpenAlex(offline=args.offline)
    pipeline = None if args.offline and not args.rerun_ours else load_pipeline()
    if any(m in methods for m in ("ours", "ours_single")) and pipeline is None and not args.stub:
        missing = [p for p in papers if not out_path("ours", p["work_id"]).exists()]
        if missing:
            print(f"note: no pipeline and {len(missing)} papers have no saved run; 'ours' is skipped "
                  "for them (use --stub to exercise the metric code)")

    if not args.offline:
        usd = estimate(oa, papers, methods, args.window, args.rerun_ours)
        guard(usd, f"evaluation on {len(papers)} papers ({', '.join(methods)})", yes=args.yes,
              use_prepaid=args.use_prepaid)

    started = datetime.now(timezone.utc)
    per_paper: dict[str, dict[str, dict]] = {}
    for i, p in enumerate(papers, 1):
        print(f"[{i}/{len(papers)}] {p['work_id']} {p['journal']} {p['year']} {p['title'][:60]}")
        per_paper[p["work_id"]] = run_methods(oa, p, methods, args.window, pipeline, args.stub,
                                              args.rerun_ours)
        left = oa.ledger.remaining_usd
        if left is not None and left < DAILY_FLOOR and not args.use_prepaid and oa.ledger.network_calls:
            print(f"STOP: daily OpenAlex budget left ${left:.3f} < ${DAILY_FLOOR}; saved runs so far "
                  "are kept. Rerun tomorrow or with --use-prepaid.")
            papers = papers[:i]
            break

    # profiles of every top-10 person, for the early-career share
    profiles: dict[str, dict] = {}
    for p in papers:
        ids = {a for r in per_paper[p["work_id"]].values() for a in (r.get("top_overall") or [])[:M.K]}
        try:
            profiles.update(author_profiles(oa, ids))
        except Exception as e:  # offline cache miss
            print(f"  profiles missing for {p['work_id']}: {e}")

    report = compute(papers, per_paper, profiles, methods, args)
    report["coverage"] = load_coverage(per_paper)
    report["ledger"] = oa.ledger.as_dict()
    report["started"] = started.isoformat(timespec="seconds")
    report["budget_after"] = None if args.offline else check_budget()
    cov = report.get("coverage")
    write_json(OUT_DIR / "metrics.json", {**{k: v for k, v in report.items() if k != "coverage"},
                                          "coverage_summary": cov and {"summary": cov["summary"],
                                                                       "judge": cov["judge"],
                                                                       "stale": cov.get("stale")}})
    write_csv(papers, report)
    if not args.no_report:
        (EVAL_DIR / "results.md").write_text(render(report, ts, papers, per_paper), encoding="utf-8")
        print(f"wrote {EVAL_DIR / 'results.md'}")
    print_summary(report)


def compute(papers, per_paper, profiles, methods, args) -> dict:
    oa_off = OpenAlex(offline=True)
    rows = []
    for p in papers:
        res = per_paper[p["work_id"]]
        row = {"work_id": p["work_id"], "methods": {}}
        for m, r in res.items():
            if m not in methods and not (args.stub and m == "semantic"):
                continue
            d = M.recovery(p, r)
            d["early"] = M.early_share(r.get("top_overall") or [], profiles, p["year"])
            if m.startswith("ours"):
                d["pipeline_band"] = M.pipeline_band_share(r)
                cmp = {"ours": r.get("top_overall"), "keyword": (res.get("keyword") or {}).get("top_overall")}
                d["team"] = M.team_recovery(p, r, compare=cmp, role="collaborator")
                d["team_reviewer"] = M.team_recovery(p, r, compare=cmp, role="reviewer")
                d["alternates"] = M.alternates(r)
                d["funnel"] = None if r.get("stub") else F.funnel(oa_off, p, r)
                d["stub"] = bool(r.get("stub"))
                d["aspects"] = [a.get("label") for a in r.get("aspects") or []]
                d["stats"] = r.get("stats")
            row["methods"][m] = d
        rows.append(row)

    summary = {}
    present = [m for m in ALL_METHODS if any(m in r["methods"] for r in rows)]
    for m in present:
        ds = [r["methods"][m] for r in rows if m in r["methods"]]
        rec = [d["recall"] for d in ds]
        s = {
            "n": len(ds),
            "recall_at_10": M.mean(rec), "recall_ci": M.boot_ci(rec),
            "hit_at_10": M.mean([float(d["hit"]) for d in ds]),
            "recall_at_20": M.mean([d["recall_at_20"] for d in ds]),
            "recall_all_authors": M.mean([d["recall_all_authors"] for d in ds]),
            "ceiling": M.mean([d["ceiling"] for d in ds]),
            "coauthor_hit": M.mean([float(d["coauthor_hit"]) for d in ds]),
            "found_or_coauthor": M.mean([float(d["found_or_coauthor"]) for d in ds]),
            "mean_coauthors_in_top10": M.mean([len(d["coauthors_in_topk"]) for d in ds]),
            "name_only_matches": sum(len(d["name_only_matches"]) for d in ds),
            "early_share": M.mean([d["early"]["share"] for d in ds]),
            "early_any": M.mean([float(d["early"]["early"] > 0) for d in ds]),
            "early_known": sum(d["early"]["known"] for d in ds),
            "stub": any(d.get("stub") for d in ds),
        }
        if m.startswith("ours"):
            alts = [d["alternates"] for d in ds if d.get("alternates")]
            s["funnel"] = F.summarize([d.get("funnel") for d in ds])
            s["pipeline_early_share"] = M.mean([d["pipeline_band"]["share"] for d in ds])
            for key in ("team", "team_reviewer"):
                teams = [d[key] for d in ds if d.get(key)]
                s[key] = {
                    "n": len(teams),
                    "mean_size": M.mean([t["size"] for t in teams]),
                    "hit": M.mean([float(t["hit"]) for t in teams]),
                    "two_real_on_aspects": M.mean([float(t["two_real_on_aspects"]) for t in teams]),
                    "recall": M.mean([t["recall"] for t in teams]),
                    "circle_member_share": M.mean([len(t["circle_members"]) / t["size"] for t in teams if t["size"]]),
                    "ours_topsize_recall": M.mean([t.get("ours_topsize_recall") for t in teams]),
                    "keyword_topsize_recall": M.mean([t.get("keyword_topsize_recall") for t in teams]),
                }
            s["alternates"] = {
                "n": len(alts),
                "has_3": M.mean([float(a["has_3"]) for a in alts]),
                "mean_n": M.mean([a["n_alternates"] for a in alts]),
                "top3_fit_ratio": M.mean([a["top3_fit_ratio"] for a in alts]),
                "with_coauthor_alternate": M.mean([float(a["coauthor_alternates"] > 0) for a in alts]),
                "with_same_circle_alternate": M.mean([float(a["same_circle"] > 0) for a in alts]),
            }
            secs = [((d.get("stats") or {}).get("eval_seconds") or (d.get("stats") or {}).get("seconds")) for d in ds]
            s["seconds_per_run"] = M.mean(secs)
            s["cost_per_run"] = M.mean([(d.get("stats") or {}).get("cost_usd") for d in ds])
        summary[m] = s

    comparisons = {}
    for a in ("ours", "ours_single"):
        if a not in present:
            continue
        for b in present:
            if b == a or (a == "ours_single" and b == "ours"):
                continue
            common = [r for r in rows if a in r["methods"] and b in r["methods"]]
            comparisons[f"{a} vs {b}"] = M.paired([r["methods"][a]["recall"] for r in common],
                                                   [r["methods"][b]["recall"] for r in common])
    return {"measured": date.today().isoformat(), "n_papers": len(papers), "methods": present,
            "window_years": args.window, "summary": summary, "comparisons": comparisons, "rows": rows}


def write_csv(papers, report) -> None:
    pmap = {p["work_id"]: p for p in papers}
    path = OUT_DIR / "per_paper.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        cols = ["work_id", "journal", "year", "n_authors", "n_eligible"]
        for m in report["methods"]:
            cols += [f"{m}_recall10", f"{m}_hit10", f"{m}_coauthor_hit", f"{m}_first_rank", f"{m}_early_share"]
        w.writerow(cols)
        for r in report["rows"]:
            p = pmap[r["work_id"]]
            line = [p["work_id"], p["journal"], p["year"], p["n_authors"], len(p["eligible_ids"])]
            for m in report["methods"]:
                d = r["methods"].get(m)
                line += ([round(d["recall"], 3), int(d["hit"]), int(d["coauthor_hit"]), d["first_rank"],
                          None if d["early"]["share"] is None else round(d["early"]["share"], 3)]
                         if d else [None] * 5)
            w.writerow(line)


# ---- report -----------------------------------------------------------------------------------
def pct(x, digits=0):
    return "n/a" if x is None else f"{100 * x:.{digits}f}%"


def num(x, digits=2):
    return "n/a" if x is None else f"{x:.{digits}f}"


def render(report, ts, papers, per_paper) -> str:
    S, C = report["summary"], report["comparisons"]
    sel = ts["selection"]
    L = []
    L.append("# Evaluation results: does Scholar finder find the right people?\n")
    L.append(f"Measured {report['measured']} (OpenAlex API, responses cached under `data/cache/`). "
             f"Generated by `python -m eval.run_eval`; do not edit by hand (notes go in "
             f"`eval/interpretation.md`).\n")
    if any(S[m].get("stub") for m in S):
        L.append("> **STUB RUN.** At least one 'ours' row is the semantic baseline standing in for the "
                 "pipeline. These numbers test the harness, not our tool.\n")
    L += brief_lines(report)
    L.append("## Set-up\n")
    L.append(f"- **Test set:** {report['n_papers']} papers published {sel['years'][0]}–{sel['years'][1]} in "
             f"{', '.join(j['short'] for j in sel['journals'])} (seed {sel['seed']}, journal-stratified; "
             f"rule in `eval/build_testset.py`). Each has ≥ 2 authors with earlier OpenAlex work.")
    n_auth = sum(len(p['eligible_ids']) for p in papers)
    L.append(f"- **Task:** enter the abstract as a new project; every method searches only work published "
             f"in the {report['window_years']} years before the paper's year, with the paper and "
             f"{sum(1 for p in papers if p['earlier_versions'])} earlier versions of it hidden. "
             f"Ground truth: the paper's {n_auth} authors who have earlier work.")
    L.append("- **Recall@10:** share of a paper's real authors in a method's top 10 (strict: same OpenAlex "
             "author id), averaged over papers. 95% CI by bootstrap over papers. "
             "**Hit@10:** share of papers with at least one real author in the top 10. "
             "**Co-author in top 10:** a past co-author of a real author (not the author) is in the top 10, "
             "reported separately from hits.")
    L += pipeline_lines(per_paper)
    L.append("- **Early-career share:** share of the top 10 whose first OpenAlex work is fewer than 8 years "
             "before the last year searched (same public rule for every method; the pipeline's band rule "
             "without its merged-profile correction).\n")

    L.append("## Main table (for the brief)\n")
    L.append("| Method | Recall@10 [95% CI] | Hit@10 | Real author or co-author in top 10 | Early-career share of top 10 |")
    L.append("|---|---|---|---|---|")
    for m in report["methods"]:
        s = S[m]
        ci = s["recall_ci"]
        ci_s = f" [{pct(ci[0])}, {pct(ci[1])}]" if ci else ""
        L.append(f"| {LABELS[m]} | **{pct(s['recall_at_10'], 1)}**{ci_s} | {pct(s['hit_at_10'])} | "
                 f"{pct(s['found_or_coauthor'])} | {pct(s['early_share'])} |")
    L.append(f"\n{report['n_papers']} papers. Recall@20: " + ", ".join(
        f"{LABELS[m]} {pct(S[m]['recall_at_20'])}" for m in report["methods"]) + ".")
    L.append("Retrieval ceiling (share of real authors anywhere in the method's candidate list; for our "
             "tool, close on at least one aspect): " + ", ".join(
        f"{LABELS[m]} {pct(S[m]['ceiling'])}" for m in report["methods"]) + ".\n")

    if "ours" in S and S["ours"].get("funnel", {}).get("n_authors"):
        f = S["ours"]["funnel"]
        L.append("## Where our tool loses the real authors\n")
        L.append(f"Each of the {f['n_authors']} real authors (with earlier work), followed through the pipeline; "
                 "rebuilt from the cached searches with the pipeline's own pool rule.\n")
        L.append("| Stage | Our tool | Semantic, whole abstract | Keyword |")
        L.append("|---|---|---|---|")
        sem, kw = S.get("semantic", {}), S.get("keyword", {})
        L.append(f"| Author of a retrieved work | {pct(f['retrieved'])} | {pct(sem.get('ceiling'))} | {pct(kw.get('ceiling'))} |")
        L.append(f"| Kept in the candidate pool | {pct(f['pool'])} | (all retrieved are ranked) | (all retrieved are ranked) |")
        L.append(f"| Close on at least one aspect | {pct(f['close'])} | | |")
        L.append(f"| In the top 10 | {pct(f['top10'])} | {pct(sem.get('recall_at_10'))} | {pct(kw.get('recall_at_10'))} |")
        L.append("")

    if C:
        L.append("## Paired comparisons (same papers)\n")
        L.append("| Comparison | Recall@10 difference [95% CI] | Papers better / same / worse |")
        L.append("|---|---|---|")
        for k, c in C.items():
            a, b = k.split(" vs ")
            ci = c["ci"]
            ci_s = f" [{round(100 * ci[0]) + 0:+d}, {round(100 * ci[1]) + 0:+d}] pts" if ci else ""
            L.append(f"| {LABELS[a]} vs {LABELS[b]} | {round(100 * (c['diff'] or 0)) + 0:+d} pts{ci_s} | "
                     f"{c['wins']} / {c['ties']} / {c['losses']} |")
        L.append("")

    L += coverage_lines(report, per_paper)

    for m in ("ours", "ours_single"):
        if m not in S:
            continue
        s = S[m]
        a = s["alternates"]
        L.append(f"## {LABELS[m]}: teams, backups, cost\n")
        for key, role in (("team", "collaborator team (smallest covering set, no filter)"),
                          ("team_reviewer", "reviewer team (3-5 people, one early-career pick)")):
            t = s[key]
            L.append(f"- **Team recovery, {role}** ({t['n']} papers with 3+ authors; mean size "
                     f"{num(t['mean_size'], 1)}): includes a real author in {pct(t['hit'], 1)}; two real authors, "
                     f"each covering an aspect, in {pct(t['two_real_on_aspects'])}; mean share of real authors in the "
                     f"team {pct(t['recall'])} (the same number of names from our top list: "
                     f"{pct(t['ours_topsize_recall'])}; from the keyword list: {pct(t['keyword_topsize_recall'])}). "
                     f"Members who are a real author or a past co-author of one: {pct(t['circle_member_share'])}.")
        L.append(f"- **Backups (DP3)** ({a['n']} papers): after removing the top person, 3 or more fitting people "
                 f"remain on that person's best aspect in {pct(a['has_3'])} (mean {num(a['mean_n'], 1)}); "
                 f"the next three have on average {pct(a['top3_fit_ratio'])} of the removed person's fit on that aspect. "
                 f"A co-author of the removed person is among them in {pct(a['with_coauthor_alternate'])}.")
        L.append(f"- **Bands:** early-career share of the top 10 by the pipeline's own bands: "
                 f"{pct(s['pipeline_early_share'])}.")
        when = "rerun from the cache" if not s["cost_per_run"] else "first run, before caching"
        L.append(f"- **Cost and time:** {num(s['cost_per_run'], 4)} USD and {num(s['seconds_per_run'], 1)} s "
                 f"per run ({when}).\n")

    L += band_lines()
    L += examples(report, papers, per_paper)

    interp = EVAL_DIR / "interpretation.md"
    if interp.exists():
        L.append(interp.read_text(encoding="utf-8").strip() + "\n")

    L.append("## Repeat\n")
    L.append("```\npython -m eval.run_eval --offline   # from the cache and saved runs, no network\n```\n")
    L.append(f"OpenAlex this run: {report['ledger']['network_calls']} calls, "
             f"{report['ledger']['cache_hits']} cache hits, ${report['ledger']['cost_usd']:.4f}.\n")
    return "\n".join(L)


def load_coverage(per_paper) -> dict | None:
    """eval/out/coverage.json, if it was computed on the same top 10s as this report."""
    path = OUT_DIR / "coverage.json"
    if not path.exists():
        return None
    cov = read_json(path)
    stale = 0
    for w, r in cov["papers"].items():
        for m, top in r["tops"].items():
            cur = (per_paper.get(w, {}).get(m) or {}).get("top_overall")
            if cur is not None and list(cur)[:10] != top:
                stale += 1
    cov["stale"] = stale
    return cov


def coverage_lines(report, per_paper) -> list[str]:
    cov = report.get("coverage")
    if not cov:
        return []
    S = cov["summary"]
    L = ["## Aspect coverage@10 (added after the first results)\n",
         "Added on 12 Dec after the recovery results above, because recovery rewards whole-text search "
         "(the authors wrote that exact text) while our claim is that every part of a project has "
         "someone close. The definition was written into `eval/README.md` before any coverage result "
         "was computed. Judge: the pipeline's LLM "
         f"({cov['judge'].get('llm_model')}, {cov['judge'].get('llm_backend')}), blind to names and "
         f"methods, from each person's 12 most recent titles in the search window. "
         f"Computed on {cov['n_papers']} papers.\n"]
    if cov.get("stale"):
        L.append(f"> **Stale:** {cov['stale']} method lists changed since coverage was judged; rerun "
                 "`python -m eval.coverage`.\n")
    rt, ra, pl = S["control_real_team"], S["control_real_per_author"], S["control_placebo"]
    ok = (ra["share_of_aspects"] or 0) > (pl["coverage"] or 0) / 2 and (rt["coverage"] or 0) > (pl["coverage"] or 0)
    L.append(f"**Controls.** Real authors as a team cover {pct(rt['coverage'])} of their own paper's aspects "
             f"(each real author alone: {pct(ra['share_of_aspects'])} of aspects, {ra['n']} authors). "
             f"Placebo, our top 10 for a different paper: {pct(pl['coverage'])}. "
             + ("The judge separates the right people from the wrong ones, so the metric is usable."
                if ok else "**The controls do not separate well enough; treat the numbers below with caution.**")
             + "\n")
    L.append("| Method | Aspects covered by the top 10 [95% CI] | Papers with every aspect covered | Close people per aspect |")
    L.append("|---|---|---|---|")
    for m in ALL_METHODS:
        if m in S:
            x = S[m]
            ci = x["ci"]
            ci_s = f" [{pct(ci[0])}, {pct(ci[1])}]" if ci else ""
            L.append(f"| {LABELS[m]} | **{pct(x['coverage'])}**{ci_s} | {pct(x['full'])} | {num(x['depth'], 1)} |")
    L.append(f"| Placebo (our top 10 for another paper) | {pct(pl['coverage'])} | | |")
    L.append("")
    comps = [(k, v) for k, v in S.items() if k.startswith("ours vs ")]
    if comps:
        L.append("| Comparison | Coverage difference [95% CI] | Papers better / same / worse |")
        L.append("|---|---|---|")
        for k, c in comps:
            b = k.split(" vs ")[1]
            ci = c["ci"]
            ci_s = f" [{round(100 * ci[0]) + 0:+d}, {round(100 * ci[1]) + 0:+d}] pts" if ci else ""
            L.append(f"| {LABELS['ours']} vs {LABELS[b]} | {round(100 * (c['diff'] or 0)) + 0:+d} pts{ci_s} | "
                     f"{c['wins']} / {c['ties']} / {c['losses']} |")
        L.append("")
    # which aspects go uncovered by our tool
    flat, n_aspects = [], 0
    for w, r in cov["papers"].items():
        o = r["methods"].get("ours")
        n_aspects += len(r["aspects"])
        if o and o["uncovered"]:
            lab = {a["id"]: a["label"] for a in r["aspects"]}
            flat += [lab.get(a, a) for a in o["uncovered"]]
    if flat:
        L.append(f"Aspects our top 10 left uncovered: {len(flat)} of {n_aspects}, for example "
                 + "; ".join(flat[:12]) + ".\n")
    return L


def band_lines() -> list[str]:
    """Band accuracy (DP2) from eval/out/band_check.json, if python -m eval.band_check has run."""
    path = OUT_DIR / "band_check.json"
    if not path.exists():
        return []
    b = read_json(path)
    rows = b["rows"]
    L = ["## Band accuracy (DP2)\n",
         f"{b['n']} scholars whose rank is stated on an official university page or in our judge notes "
         f"(`eval/band_truth.csv`, sources listed there; measured {b['measured']}, bands from "
         f"{b['band_source']}). Expected band from rank: assistant -> early, associate/senior lecturer -> mid, "
         f"full professor -> senior. **{sum(r['match'] for r in rows)} of {len(rows)} match "
         f"({pct(b['accuracy'])}).**\n",
         "| Scholar | Rank (source) | Expected | Our band | Years since first paper | Years since PhD |",
         "|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['name']} | {r['rank']} | {r['expected']} | {r['band'] or 'n/a'}{'' if r['match'] else ' (miss)'} | "
                 f"{r['career_years'] if r['career_years'] is not None else 'n/a'} | "
                 f"{r['years_since_phd'] if r['years_since_phd'] is not None else ''} |")
    def acc(early, senior):
        ok = 0
        for r in rows:
            c = r["career_years"]
            if c is None:
                continue
            band = "early" if c < early else "senior" if c >= senior else "mid"
            ok += band == r["expected"]
        return ok
    L.append(f"\nPost hoc, on these {len(rows)} people only (not a tuning result): with the early cut-off at "
             f"10 years instead of 8, {acc(10, 15)} of {len(rows)} would match; with senior from 12 years "
             f"instead of 15, {acc(8, 12)}; both, {acc(10, 12)}. Assistant professors often published "
             "during the PhD, so years since the first paper run 2-3 years ahead of years since the PhD; "
             "fast promotions make some full professors look mid-career.\n")
    return L


def brief_lines(report) -> list[str]:
    """Five lines for the 2-page brief, filled from this run's numbers."""
    S = report["summary"]
    if "ours" not in S:
        return []
    o, sem, kw, ci = S["ours"], S.get("semantic", {}), S.get("keyword", {}), S.get("citation", {})
    C = report["comparisons"]
    cov = (report.get("coverage") or {}).get("summary") or {}
    L = ["## Five lines for the brief\n"]
    def clear(key):
        c = C.get(key) or {}
        lo, hi = (c.get("ci") or (None, None))
        if lo is None:
            return ""
        return "clearly higher" if lo > 0 else "clearly lower" if hi < 0 else "no clear difference"
    L.append(f"1. Test: {report['n_papers']} recent IS papers (MISQ, ISR, JMIS, JAIS, ISJ, EJIS, JSIS), each "
             "entered as a new project with its authors hidden; every method searches only work published "
             "before it.")
    L.append(f"2. Real authors in the top 10 (Recall@10): our tool {pct(o['recall_at_10'], 1)}, keyword search "
             f"{pct(kw.get('recall_at_10'), 1)}, citation ranking {pct(ci.get('recall_at_10'), 1)} "
             f"(ours {clear('ours vs keyword')} / {clear('ours vs citation')}); a plain semantic search on the "
             f"whole abstract {pct(sem.get('recall_at_10'), 1)} ({clear('ours vs semantic')}).")
    if cov.get("ours"):
        L.append(f"3. Every part covered: our top 10 has someone close on {pct(cov['ours']['coverage'])} of a "
                 f"paper's aspects (whole-abstract search {pct((cov.get('semantic') or {}).get('coverage'))}, "
                 f"keyword {pct((cov.get('keyword') or {}).get('coverage'))}, citation "
                 f"{pct((cov.get('citation') or {}).get('coverage'))}; blind LLM judge, placebo "
                 f"{pct(cov['control_placebo']['coverage'])}; {report['coverage']['n_papers']} papers)"
                 + (f"; splitting into aspects adds {round(100 * cov['ours vs ours_single']['diff']):+d} points "
                    f"over the same tool without the split." if cov.get("ours vs ours_single") else "."))
    else:
        L.append("3. Aspect coverage: not computed yet.")
    L.append(f"4. Experience mix: early-career people fill {pct(o['early_share'])} of our top-10 places, "
             f"against {pct(ci.get('early_share'), 1)} when ranking by citations.")
    a = o.get("alternates") or {}
    L.append(f"5. Backups: when the top person declines, {pct(a.get('has_3'))} of cases still have 3 or more "
             f"people who fit (on average {num(a.get('mean_n'), 1)}), and in {pct(a.get('with_coauthor_alternate'))} "
             f"one of them is a co-author of the person who declined.\n")
    return L


def pipeline_lines(per_paper) -> list[str]:
    """Which pipeline, LLM and embedding produced our runs (distinct values across saved runs)."""
    seen: dict[str, set] = {}
    for res in per_paper.values():
        for m in ("ours",):      # the ablation is given its one aspect, so it makes no LLM call
            r = res.get(m)
            if not r or r.get("stub"):
                continue
            st, se = r.get("stats") or {}, r.get("settings") or {}
            for k, v in (("pipeline version", se.get("pipeline_version")),
                         ("LLM backend", se.get("llm_backend")), ("LLM model", se.get("llm_model")),
                         ("LLM effort", se.get("llm_effort")), ("embedding", se.get("embedding_model")),
                         ("fit scale", json_s(se.get("fit_scale"))), ("close cut-off", se.get("close_cutoff")),
                         ("pipeline.py sha1", st.get("pipeline_sha1"))):
                if v is not None:
                    seen.setdefault(k, set()).add(str(v))
    if not seen:
        return []
    parts = [f"{k}: {', '.join(sorted(v))}" + (" (**mixed versions**)" if len(v) > 1 else "")
             for k, v in seen.items()]
    return ["- **Pipeline version for our runs:** " + "; ".join(parts) + ". Candidate pool: up to "
            "min(25, 120 / number of aspects) authors per aspect plus the top 25 of the whole-text search. "
            "The ablation runs the same pipeline with the whole abstract (clipped to 1,500 characters) as "
            "its only aspect, so it makes no LLM call. Aspect splits and every OpenAlex response are cached, "
            "so a rerun repeats the same aspects."]


def json_s(v):
    import json
    return None if v is None else json.dumps(v, sort_keys=True)


def _names(res, ids):
    nm = M.names_of(res)
    return ", ".join(nm.get(a) or a for a in ids)


def examples(report, papers, per_paper) -> list[str]:
    main = "ours" if "ours" in report["methods"] else ("semantic" if "semantic" in report["methods"] else None)
    if not main:
        return []
    pmap = {p["work_id"]: p for p in papers}
    rows = [r for r in report["rows"] if main in r["methods"]]
    hits = sorted([r for r in rows if r["methods"][main]["recall"] > 0],
                  key=lambda r: (-r["methods"][main]["recall"],
                                 (r["methods"].get("keyword") or {}).get("recall", 0)))[:3]
    zero = [r for r in rows if r["methods"][main]["recall"] == 0]
    def kind(r):
        d = r["methods"][main]
        if any(o["recall"] > 0 for m, o in r["methods"].items() if m != main):
            return 0                     # a baseline found someone we missed
        if any(v for v in (d.get("truth_ranks") or {}).values()):
            return 1                     # retrieved, ranked too low
        if d["coauthor_hit"]:
            return 2                     # found the circle, not the person
        return 3                         # never retrieved
    misses, seen = [], set()
    for r in sorted(zero, key=kind):
        if kind(r) not in seen or len(misses) >= 3:
            misses.append(r)
            seen.add(kind(r))
        if len(misses) >= 4:
            break
    L = [f"## Examples: {LABELS[main]}\n", "### Hits\n"]
    if not hits:
        L.append("No paper with a real author in the top 10.\n")
    for r in hits:
        L += _example(pmap[r["work_id"]], r, per_paper[r["work_id"]], main)
    L.append("### Misses\n")
    if not misses:
        L.append("No paper with zero real authors in the top 10.\n")
    for r in misses:
        L += _example(pmap[r["work_id"]], r, per_paper[r["work_id"]], main)
    return L


def _example(p, row, res, main) -> list[str]:
    d = row["methods"][main]
    truth = dict(zip(p["author_ids"], p["author_names"]))
    L = [f"**{p['title']}** ({p['journal']} {p['year']}, `{p['work_id']}`). "
         f"Real authors with earlier work: {', '.join(truth[a] for a in p['eligible_ids'])}."]
    if d.get("aspects"):
        L.append(f"- Aspects: {'; '.join(a or '' for a in d['aspects'])}.")
    L.append(f"- Found in top 10: {', '.join(truth[a] for a in d['found']) or 'none'}"
             + (f" (first at rank {d['first_rank']})" if d["first_rank"] else "") + ".")
    if d["missed"]:
        why = []
        for a in d["missed"]:
            note = []
            if a not in p.get("window_ids", []):
                note.append("no work in the search window")
            else:
                note.append(f"{p['prior_works'].get(a, '?')} earlier works")
            rank = (d.get("truth_ranks") or {}).get(a)
            if rank:
                note.append(f"ranked {rank}")
            elif d.get("truth_ranks") is not None:
                note.append("not among the candidates")
            if a in d["name_only_matches"]:
                note.append("same name found under another OpenAlex profile")
            why.append(f"{truth[a]} ({', '.join(note)})")
        L.append(f"- Missed: {'; '.join(why)}.")
    if d["coauthors_in_topk"]:
        L.append(f"- Past co-authors in the top 10 instead: {_names(res[main], d['coauthors_in_topk'])}.")
    L.append(f"- Top 3: {_names(res[main], (res[main].get('top_overall') or [])[:3])}.")
    others = []
    for m in ("keyword", "citation", "semantic", "ours_single"):
        if m != main and m in row["methods"]:
            others.append(f"{m} {pct(row['methods'][m]['recall'])}")
    if others:
        L.append(f"- Recall@10 here: {main} {pct(d['recall'])}; " + ", ".join(others) + ".")
    L.append("")
    return L


def print_summary(report) -> None:
    print(f"\n{report['n_papers']} papers, measured {report['measured']}")
    for m in report["methods"]:
        s = report["summary"][m]
        print(f"  {m:12s} Recall@10 {pct(s['recall_at_10'], 1):>6}  Hit@10 {pct(s['hit_at_10']):>5}  "
              f"author-or-coauthor {pct(s['found_or_coauthor']):>5}  early {pct(s['early_share']):>5}"
              + ("  (STUB)" if s.get("stub") else ""))
    for k, c in report["comparisons"].items():
        print(f"  {k}: {100 * (c['diff'] or 0):+.1f} pts, {c['wins']}/{c['ties']}/{c['losses']}")
    print("  ledger:", report.get("ledger"))


if __name__ == "__main__":
    main()

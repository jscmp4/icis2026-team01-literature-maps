"""Aspect coverage@10 (DP1): does a method's top 10 have someone close on every aspect?

    python -m eval.coverage                  # judge all papers (LLM + OpenAlex, cached), write eval/out/coverage.json
    python -m eval.coverage --limit 2        # try it on two papers first

Definition (written into eval/README.md before any result was computed):
  - aspects: our tool's saved split for the paper (eval/out/ours/<id>.json), the same for every method
  - people: each method's top 10
  - evidence: each person's 12 most recent works in the 5-year search window ("year: title"),
    hidden works removed, chosen the same way whatever method proposed the person
  - judge: the pipeline's LLM, blind (anonymous labels, shuffled, no names, no method, no scores);
    a person is close to an aspect if at least one listed paper is directly about it
  - controls: real authors vs their own paper's aspects (should be high); placebo = our top 10 for
    the next test paper vs this paper's aspects (should be low)
"""
from __future__ import annotations

import argparse
import random
import sys
from concurrent.futures import ThreadPoolExecutor

from app.backend.llm import LLM, LLMError
from app.backend.openalex import OpenAlex, short_id

from . import metrics as M
from .common import OUT_DIR, content_tokens, load_testset, read_json, write_json

METHODS = ["ours", "ours_single", "semantic", "keyword", "citation"]
N_TITLES = 12
SEED = 20261213
COVERAGE_PATH = OUT_DIR / "coverage.json"

JUDGE_SYSTEM = """You judge whether researchers have published on specific parts of a research project.

You get the parts ("aspects") of one project, each with an id, a short label and a description,
and a list of anonymous researchers, each with the titles of their recent papers.

For each researcher, list the ids of the aspects that at least one of their listed papers is
directly about: the aspect's specific topic, phenomenon, setting or method. Sharing only a broad
field (for example "information systems", "machine learning", "social media", "management") is
not enough. Judge only from the titles shown. Listing no aspects for a researcher is fine.

Answer with JSON only, one key per researcher, every researcher included, for example:
{"P01": ["a2"], "P02": [], "P03": ["a1", "a4"]}"""


def top10(method: str, work_id: str) -> list[str] | None:
    path = OUT_DIR / method / f"{work_id}.json"
    if not path.exists():
        return None
    r = read_json(path)
    if r.get("stub"):
        return None
    return list(r.get("top_overall") or [])[:10]


def evidence(oa: OpenAlex, paper: dict, ids: list[str]) -> dict[str, list[tuple[int, str]]]:
    """Each person's 12 most recent works in the window, as (year, title)."""
    y = paper["year"]
    hide = set(paper["exclude_work_ids"])
    want = set(ids)
    got: dict[str, dict[str, tuple[int, str, str]]] = {a: {} for a in ids}
    ids = sorted(want)
    for i in range(0, len(ids), 10):
        f = f"author.id:{'|'.join(ids[i:i + 10])},publication_year:{y - 5}-{y - 1}"
        for w in oa.list("works", f, select="id,display_name,publication_year,authorships",
                         sort="publication_year:desc", per_page=200, max_pages=5):
            wid = short_id(w["id"])
            title = (w.get("display_name") or "").strip()
            if wid in hide or not title:
                continue
            key = " ".join(content_tokens(title))          # one entry per title (duplicate records)
            for x in w.get("authorships") or []:
                a = short_id((x.get("author") or {}).get("id"))
                if a in want and key not in got[a]:
                    got[a][key] = (w.get("publication_year") or 0, wid, title)
    out = {}
    for a, d in got.items():
        rows = sorted(d.values(), key=lambda t: (-t[0], t[1]))[:N_TITLES]
        out[a] = [(yr, title) for yr, _, title in rows]
    return out


def judge(llm: LLM, paper: dict, aspects: list[dict], ev: dict[str, list]) -> dict[str, list[str]]:
    people = sorted(a for a in ev if ev[a])
    random.Random(f"{SEED}-{paper['work_id']}").shuffle(people)
    label = {a: f"P{i + 1:02d}" for i, a in enumerate(people)}
    lines = ["Aspects:"]
    for a in aspects:
        lines.append(f"{a['id']}: {a.get('label') or ''}. {a.get('query') or ''}".strip())
    lines.append("\nResearchers:")
    for a in people:
        lines.append(f"{label[a]}:")
        lines += [f"  {yr}: {t}" for yr, t in ev[a]]
    user = "\n".join(lines)
    try:
        ans = llm.complete_json(JUDGE_SYSTEM, user, max_tokens=8000)
    except LLMError:
        ans = llm.complete_json(JUDGE_SYSTEM, user + "\n\nAnswer with valid JSON only.", max_tokens=8000)
    valid = {a["id"] for a in aspects}
    back = {v: k for k, v in label.items()}
    out = {a: [] for a in ev}                       # people with no works in the window: no aspects
    missing = 0
    for lab, a in back.items():
        got = ans.get(lab)
        if got is None:
            missing += 1
            continue
        out[a] = sorted({x for x in got if x in valid})
    if missing:
        print(f"  {paper['work_id']}: judge left out {missing} of {len(back)} people")
    return out


def coverage_of(top: list[str], close: dict[str, list[str]], aspect_ids: list[str]) -> dict:
    covered = [a for a in aspect_ids if any(a in close.get(p, []) for p in top)]
    depth = [sum(1 for p in top if a in close.get(p, [])) for a in aspect_ids]
    return {"coverage": len(covered) / len(aspect_ids), "full": len(covered) == len(aspect_ids),
            "depth": sum(depth) / len(depth), "uncovered": [a for a in aspect_ids if a not in covered]}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Aspect coverage@10")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--offline", action="store_true", help="cache only (OpenAlex)")
    ap.add_argument("--backend", default="claude-cli",
                    help="LLM transport for the judge (same model id); default: local claude CLI")
    args = ap.parse_args()

    ts = load_testset()
    papers = ts["papers"]
    oa = OpenAlex(offline=args.offline)
    llm = LLM(backend=args.backend)
    jobs = []
    for i, p in enumerate(papers[: args.limit] if args.limit else papers):
        ours_path = OUT_DIR / "ours" / f"{p['work_id']}.json"
        if not ours_path.exists():
            continue
        run = read_json(ours_path)
        aspects = [{"id": a["id"], "label": a.get("label"), "query": a.get("query")}
                   for a in run.get("aspects") or []]
        tops = {m: t for m in METHODS if (t := top10(m, p["work_id"])) is not None}
        nxt = papers[(i + 1) % len(papers)]
        placebo = top10("ours", nxt["work_id"]) or []
        real = [a for a in p["eligible_ids"] if a in p.get("window_ids", [])]
        people = sorted({a for t in tops.values() for a in t} | set(real) | set(placebo))
        ev = evidence(oa, p, people)
        jobs.append((p, aspects, tops, placebo, real, ev, run.get("stats", {}).get("pipeline_sha1")))

    def work(job):
        p, aspects, tops, placebo, real, ev, sha = job
        close = judge(llm, p, aspects, ev)
        ids = [a["id"] for a in aspects]
        res = {m: coverage_of(t, close, ids) for m, t in tops.items()}
        real_rows = {a: len(close.get(a, [])) / len(ids) for a in real}
        return p["work_id"], {
            "aspects": aspects, "pipeline_sha1": sha, "tops": tops, "close": close,
            "methods": res,
            "control_real_team": coverage_of(real, close, ids) if real else None,
            "control_real_per_author": real_rows,
            "control_placebo": coverage_of(placebo, close, ids) if placebo else None,
            "n_people": len(ev), "n_without_works": sum(1 for a in ev if not ev[a]),
        }

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        results = dict(ex.map(work, jobs))

    summary = summarize(results)
    write_json(COVERAGE_PATH, {"definition": "eval/README.md, 'Aspect coverage@10'", "judge": llm.info(),
                               "n_papers": len(results), "summary": summary, "papers": results})
    print(f"wrote {COVERAGE_PATH}: {len(results)} papers; LLM calls {llm.calls}, cached {llm.cache_hits}; "
          f"OpenAlex ${oa.ledger.cost_usd:.4f}")
    for k, v in summary.items():
        print(f"  {k}: {v}")


def summarize(results: dict) -> dict:
    out = {}
    for m in METHODS:
        rows = [r["methods"][m] for r in results.values() if m in r["methods"]]
        if not rows:
            continue
        cov = [x["coverage"] for x in rows]
        out[m] = {"n": len(rows), "coverage": M.mean(cov), "ci": M.boot_ci(cov),
                  "full": M.mean([float(x["full"]) for x in rows]), "depth": M.mean([x["depth"] for x in rows])}
    real_team = [r["control_real_team"]["coverage"] for r in results.values() if r.get("control_real_team")]
    real_each = [v for r in results.values() for v in (r.get("control_real_per_author") or {}).values()]
    placebo = [r["control_placebo"]["coverage"] for r in results.values() if r.get("control_placebo")]
    out["control_real_team"] = {"n": len(real_team), "coverage": M.mean(real_team)}
    out["control_real_per_author"] = {"n": len(real_each), "share_of_aspects": M.mean(real_each)}
    out["control_placebo"] = {"n": len(placebo), "coverage": M.mean(placebo), "ci": M.boot_ci(placebo)}
    for m in METHODS[1:]:
        common = [r for r in results.values() if "ours" in r["methods"] and m in r["methods"]]
        if common:
            out[f"ours vs {m}"] = M.paired([r["methods"]["ours"]["coverage"] for r in common],
                                           [r["methods"][m]["coverage"] for r in common])
    return out


if __name__ == "__main__":
    main()

"""Where does our tool lose the real authors? A funnel per real author, rebuilt from the cache.

  retrieved  an author of at least one of the 50 works an aspect search returned
  pool       kept in the candidate pool (top min(pool_per_aspect, max_pool // n_aspects) authors
             per aspect by summed relevance, the pipeline's own _rank_authors)
  close      scaled fit >= the close cut-off on at least one aspect (in the RunResult)
  top10      in top_overall[:10]

Runs made by the harness since pipeline 2026-12-12.6 carry `truth_funnel`, read from the
pipeline's own record of the run (pool includes the whole-text search authors); for older runs the
pool is rebuilt from cached responses (OpenAlex(offline=True)), costing nothing.
"""
from __future__ import annotations

from app.backend.openalex import CacheMiss, OpenAlex, short_id

STAGES = ("retrieved", "pool", "close", "top10")


def funnel(oa_offline: OpenAlex, paper: dict, run: dict) -> dict | None:
    ranks = run.get("truth_ranks") or {}
    top10 = set((run.get("top_overall") or [])[:10])
    if run.get("truth_funnel"):                     # recorded from the pipeline's own run (exact)
        return {a: {"retrieved": st["retrieved"], "pool": st["pool"],
                    "close": bool(ranks.get(a)) or a in top10, "top10": a in top10}
                for a, st in run["truth_funnel"].items()}
    try:
        from app.backend.pipeline import _rank_authors  # noqa: WPS433 (pipeline's own rule)
    except Exception:
        return None
    aspects = run.get("aspects") or []
    if not aspects:
        return None
    se = run.get("settings") or {}
    y = paper["year"]
    year_filter = f"publication_year:{y - 5}-{y - 1}"
    per_aspect = se.get("pool_per_aspect") or 25
    if se.get("max_pool"):
        per_aspect = max(1, min(per_aspect, se["max_pool"] // len(aspects)))
    hide = set(paper["exclude_work_ids"])
    retrieved, pool = set(), set()
    try:
        for a in aspects:
            res = oa_offline.semantic_search(a["query"], per_page=se.get("papers_per_aspect") or 50,
                                             filter=year_filter)
            hits = [w for w in res if short_id(w["id"]) not in hide]
            for w in hits:
                retrieved.update(short_id((x.get("author") or {}).get("id"))
                                 for x in w.get("authorships") or [])
            pool.update(_rank_authors(hits, {}, keep=per_aspect))
    except CacheMiss:
        return None
    ranks = run.get("truth_ranks") or {}
    top10 = set((run.get("top_overall") or [])[:10])
    out = {}
    for a in paper["eligible_ids"]:
        out[a] = {"retrieved": a in retrieved, "pool": a in pool,
                  "close": bool(ranks.get(a)) or a in top10, "top10": a in top10}
    return out


def summarize(funnels: list[dict]) -> dict:
    """Share of real authors reaching each stage (over authors with a known funnel)."""
    authors = [st for f in funnels if f for st in f.values()]
    n = len(authors)
    return {"n_authors": n, **{s: (sum(1 for a in authors if a[s]) / n if n else None) for s in STAGES}}

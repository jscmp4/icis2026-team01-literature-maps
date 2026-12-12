"""Baselines and a stand-in ranker, all searching only work published before the test year.

keyword   BM25-style keyword retrieval, then the "Votes" rule of expert finding (Macdonald &
          Ounis, 2006): OpenAlex title_and_abstract.search with the paper's 10 key terms joined
          by OR, the 200 most relevant works in the window, authors ranked by how many of those
          works they wrote (ties: summed relevance).
citation  The same 200 works; authors ranked by the citations their whole body of work had
          received before the test year (author cited_by_count minus citations from the test
          year on). A "fame" ranking: what you get by asking for the best-known people in the
          area.
semantic  Retrieval-only semantic search: OpenAlex search.semantic on the whole abstract (cut
          at 1,500 characters, OpenAlex's limit), the
          50 closest works in the window, authors ranked by the Votes rule. Same retrieval
          engine as our tool, but no aspects and no person-level scoring. Also used as the stub
          ranker while the pipeline is not ready.

Each returns a MethodResult dict: {"method", "work_id", "top_overall": [author ids, best
first, at most 20], "people": {id: {...}}, "query", "n_works"}.
"""
from __future__ import annotations

from collections import defaultdict

from app.backend.openalex import OpenAlex, short_id

from .common import author_profiles, clip

WORK_SELECT = "id,display_name,publication_year,authorships,relevance_score,cited_by_count"
KEYWORD_PER_PAGE = 200
SEMANTIC_PER_PAGE = 50
TOP_N = 20


def window_filter(year: int, window: int) -> str:
    return f"publication_year:{year - window}-{year - 1}"


def keyword_request(paper: dict, window: int) -> tuple[str, dict]:
    q = " OR ".join(paper["key_terms"])
    return "/works", {"filter": f"title_and_abstract.search:{q},{window_filter(paper['year'], window)}",
                      "per_page": KEYWORD_PER_PAGE, "sort": "relevance_score:desc",
                      "select": WORK_SELECT}


def semantic_request(paper: dict, window: int) -> tuple[str, dict]:
    return "/works", {"search.semantic": clip(paper["abstract"]), "per_page": SEMANTIC_PER_PAGE,
                      "filter": window_filter(paper["year"], window), "select": WORK_SELECT}


def _retrieve(oa: OpenAlex, paper: dict, req: tuple[str, dict], kind: str) -> list[dict]:
    path, params = req
    works = oa.get(path, params, kind=kind).get("results", [])
    hide = set(paper["exclude_work_ids"])
    return [w for w in works if short_id(w["id"]) not in hide]


def _votes(works: list[dict]) -> dict[str, dict]:
    people: dict[str, dict] = defaultdict(lambda: {"n": 0, "rel": 0.0, "papers": [], "name": None})
    for rank, w in enumerate(works):
        rel = w.get("relevance_score")
        rel = float(rel) if rel is not None else 1.0 / (1 + rank)
        for a in w.get("authorships") or []:
            aid = short_id((a.get("author") or {}).get("id"))
            if not aid:
                continue
            p = people[aid]
            p["n"] += 1
            p["rel"] += rel
            p["name"] = p["name"] or a["author"].get("display_name")
            if len(p["papers"]) < 3:
                p["papers"].append({"work_id": short_id(w["id"]), "title": w.get("display_name"),
                                    "year": w.get("publication_year"), "rel": round(rel, 3)})
    return people


def _result(method: str, paper: dict, people: dict, order: list[str], query: str, n_works: int,
            extra_keys=()) -> dict:
    top = order[:TOP_N]
    pos = {a: i + 1 for i, a in enumerate(order)}
    return {"method": method, "work_id": paper["work_id"], "year": paper["year"], "query": query,
            "n_works": n_works, "n_people": len(people), "top_overall": top,
            "truth_ranks": {a: pos.get(a) for a in paper["eligible_ids"]},
            "people": {a: {k: people[a][k] for k in ("name", "n", "rel", "papers", *extra_keys)
                           if k in people[a]} for a in top}}


def keyword(oa: OpenAlex, paper: dict, window: int) -> tuple[dict, list[dict]]:
    """Returns (MethodResult, retrieved works) so the citation baseline can reuse the works."""
    req = keyword_request(paper, window)
    works = _retrieve(oa, paper, req, kind="other")
    people = _votes(works)
    order = sorted(people, key=lambda a: (-people[a]["n"], -people[a]["rel"], a))
    return _result("keyword", paper, people, order, " OR ".join(paper["key_terms"]), len(works)), works


def cites_before(profile: dict, year: int) -> int:
    total = profile.get("cited_by_count") or 0
    later = sum(c.get("cited_by_count", 0) for c in profile.get("counts_by_year") or []
                if c["year"] >= year)
    return max(0, total - later)


def citation(oa: OpenAlex, paper: dict, works: list[dict]) -> dict:
    people = _votes(works)
    profiles = author_profiles(oa, people)
    for a, p in people.items():
        p["cites_before"] = cites_before(profiles.get(a, {}), paper["year"])
    order = sorted(people, key=lambda a: (-people[a]["cites_before"], -people[a]["n"], a))
    return _result("citation", paper, people, order, "same works as keyword", len(works),
                   extra_keys=("cites_before",))


def semantic(oa: OpenAlex, paper: dict, window: int) -> dict:
    works = _retrieve(oa, paper, semantic_request(paper, window), kind="semantic")
    people = _votes(works)
    order = sorted(people, key=lambda a: (-people[a]["n"], -people[a]["rel"], a))
    return _result("semantic", paper, people, order, "whole abstract (semantic)", len(works))


def as_stub_runresult(res: dict) -> dict:
    """Wrap a MethodResult in the RunResult shape (one aspect) so the metric code for teams and
    alternates can be exercised before the pipeline exists. Not a result of our tool."""
    top = res["top_overall"]
    fit = {a: round(1.0 - i / 40, 3) for i, a in enumerate(top)}
    return {
        "schema": "runresult/1", "sample": True, "stub": res["method"],
        "settings": {"recent_years": None},
        "aspects": [{"id": "a1", "label": "whole abstract", "query": res["query"]}],
        "people": [{"id": a, "name": res["people"][a]["name"], "fit": {"a1": fit[a]},
                    "fit_best": fit[a], "aspects_covered": ["a1"], "band": None, "circle": None,
                    "conflict": None} for a in top],
        "top": {"a1": top[:10]}, "top_overall": top,
        "teams": {"collaborator": {"members": top[:1], "covers": {"a1": top[0]} if top else {},
                                   "missing": []}},
        "circles": [], "coauthor_edges": [], "paths": {},
    }

"""Metric code. Pure functions over a test paper and a ranking (no network).

A ranking is either a MethodResult (baselines) or a RunResult (our tool); both have
`top_overall`. Names come from `people` (a dict for MethodResult, a list for RunResult).
"""
from __future__ import annotations

import random
import statistics
from typing import Iterable

from .common import is_early, norm_name

K = 10


def names_of(res: dict) -> dict[str, str]:
    people = res.get("people") or {}
    if isinstance(people, dict):
        return {a: (p or {}).get("name") or "" for a, p in people.items()}
    return {p["id"]: p.get("name") or "" for p in people}


def people_by_id(run: dict) -> dict[str, dict]:
    people = run.get("people") or []
    if isinstance(people, dict):
        return {a: dict(p, id=a) for a, p in people.items()}
    return {p["id"]: p for p in people}


# ---- DP1: expert recovery ------------------------------------------------------------------
def recovery(paper: dict, res: dict, k: int = K) -> dict:
    """Recall@k of the real authors (strict: same OpenAlex id), plus diagnostics."""
    top = list(res.get("top_overall") or [])
    topk = top[:k]
    truth = list(paper["eligible_ids"])
    found = [a for a in truth if a in topk]
    coauthors = set(paper.get("coauthor_ids") or []) - set(paper["author_ids"])
    co_in = [a for a in topk if a in coauthors]
    # split profiles: a real author missed by id but a top-k person has the same full name
    names = names_of(res)
    truth_names = dict(zip(paper["author_ids"], paper["author_names"]))
    top_names = {norm_name(names.get(a, "")): a for a in topk if names.get(a)}
    by_name = [a for a in truth if a not in found and norm_name(truth_names.get(a, "")) in top_names]
    ranks = [top.index(a) + 1 for a in truth if a in top]
    return {
        "recall": len(found) / len(truth) if truth else 0.0,
        "recall_all_authors": len(found) / len(paper["author_ids"]),
        "hit": bool(found),
        "found": found,
        "missed": [a for a in truth if a not in found],
        "coauthors_in_topk": co_in,
        "coauthor_hit": bool(co_in),
        "found_or_coauthor": bool(found or co_in),
        "name_only_matches": by_name,
        "first_rank": min(ranks) if ranks else None,
        "recall_at_20": len([a for a in truth if a in top[:20]]) / len(truth) if truth else 0.0,
        "truth_ranks": res.get("truth_ranks"),
        # retrieval ceiling: real authors anywhere in the candidate list (needs truth_ranks)
        "ceiling": (len([a for a in truth if (res.get("truth_ranks") or {}).get(a) or a in top]) / len(truth))
                   if truth else 0.0,
        "n_ranked": len(top),
    }


# ---- DP1: team recovery --------------------------------------------------------------------
def team_recovery(paper: dict, run: dict, compare: dict[str, list[str]] | None = None,
                  role: str = "collaborator") -> dict | None:
    """For papers with 3+ authors: does the covering team include real co-authors, each on an
    aspect? `compare` maps a name to another ranked list; its top-|team| is scored the same
    way, so the team is compared with simply taking the first few names."""
    if paper["n_authors"] < 3:
        return None
    team = ((run.get("teams") or {}).get(role)) or {}
    members = list(team.get("members") or [])
    covers = team.get("covers") or {}
    truth = set(paper["eligible_ids"])
    circle = truth | set(paper.get("coauthor_ids") or [])
    real = [m for m in members if m in truth]
    real_covering = {m for a, m in covers.items() if m in truth}
    out = {
        "size": len(members),
        "real_in_team": real,
        "hit": bool(real),
        "two_real_on_aspects": len(real_covering) >= 2,
        "recall": len(real) / len(truth) if truth else 0.0,
        "circle_members": [m for m in members if m in circle],
        "aspects_covered_by_real": sorted(a for a, m in covers.items() if m in truth),
        "missing_aspects": team.get("missing") or [],
    }
    for name, ranked in (compare or {}).items():
        firsts = list(ranked or [])[:max(1, len(members))]
        out[f"{name}_topsize_recall"] = len([m for m in firsts if m in truth]) / len(truth)
        out[f"{name}_topsize_hit"] = any(m in truth for m in firsts)
    return out


# ---- DP2: experience mix -------------------------------------------------------------------
def early_share(top: Iterable[str], profiles: dict[str, dict], year: int, k: int = K) -> dict:
    """Share of early-career people in the top k, by the same public rule for every method:
    first OpenAlex work fewer than 8 years before the last year searched (year - 1), which is
    how the pipeline counts career years (ref_year = before_year - 1)."""
    flags = [is_early(profiles.get(a), year - 1) for a in list(top)[:k]]
    known = [f for f in flags if f is not None]
    return {"early": sum(1 for f in known if f), "known": len(known),
            "share": (sum(1 for f in known if f) / len(known)) if known else None}


def pipeline_band_share(run: dict, k: int = K) -> dict:
    """Share of band == 'early' in our top k, using the pipeline's own bands."""
    pid = people_by_id(run)
    bands = [(pid.get(a) or {}).get("band") for a in (run.get("top_overall") or [])[:k]]
    known = [b for b in bands if b]
    return {"early": sum(1 for b in known if b == "early"), "known": len(known),
            "share": (sum(1 for b in known if b == "early") / len(known)) if known else None,
            "bands": bands}


# ---- DP3: backups --------------------------------------------------------------------------
def alternates(run: dict) -> dict | None:
    """Remove the top person; how many fitting people remain on that person's best aspect?
    Fitting = listed in top[aspect] (fit above the pipeline's 'close' cut-off), no conflict."""
    top_overall = run.get("top_overall") or []
    if not top_overall:
        return None
    pid = people_by_id(run)
    p = top_overall[0]
    fit = (pid.get(p) or {}).get("fit") or {}
    if not fit:
        return None
    asp = max(fit, key=fit.get)
    p_fit = fit[asp]
    cands = [q for q in (run.get("top") or {}).get(asp, [])
             if q != p and not (pid.get(q) or {}).get("conflict")]
    cand_fits = [((pid.get(q) or {}).get("fit") or {}).get(asp) for q in cands]
    cand_fits = [f for f in cand_fits if f is not None]
    p_circle = (pid.get(p) or {}).get("circle")
    same_circle = [q for q in cands if p_circle is not None and (pid.get(q) or {}).get("circle") == p_circle]
    neighbours = {b if a == p else a for a, b, *_ in (run.get("coauthor_edges") or []) if p in (a, b)}
    paths = (run.get("paths") or {}).get(p) or {}
    return {
        "removed": p, "aspect": asp, "removed_fit": p_fit,
        "n_alternates": len(cands),
        "has_3": len(cands) >= 3,
        "top3_fit_ratio": (statistics.mean(cand_fits[:3]) / p_fit) if cand_fits and p_fit else None,
        "same_circle": len(same_circle),
        "coauthor_alternates": len([q for q in cands if q in neighbours]),
        "paths_same_circle": len(paths.get("alternates_same_circle") or []),
        "paths_other_circle": len(paths.get("alternates_other_circle") or []),
    }


# ---- statistics ----------------------------------------------------------------------------
def mean(xs: list[float]) -> float | None:
    xs = [x for x in xs if x is not None]
    return statistics.mean(xs) if xs else None


def boot_ci(xs: list[float], n: int = 4000, seed: int = 7) -> tuple[float, float] | None:
    xs = [x for x in xs if x is not None]
    if len(xs) < 2:
        return None
    rng = random.Random(seed)
    ms = sorted(statistics.mean(rng.choices(xs, k=len(xs))) for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]


def paired(xs: list[float], ys: list[float], n: int = 4000, seed: int = 7) -> dict:
    """Paired comparison over the same papers: mean difference x - y, bootstrap 95% CI,
    and papers where x is higher / equal / lower."""
    pairs = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    d = [x - y for x, y in pairs]
    return {"n": len(pairs), "diff": mean(d), "ci": boot_ci(d, n, seed),
            "wins": sum(1 for v in d if v > 0), "ties": sum(1 for v in d if v == 0),
            "losses": sum(1 for v in d if v < 0)}

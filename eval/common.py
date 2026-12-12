"""Shared helpers for the evaluation: paths, budget guard, text utilities, author profiles.

Everything that talks to OpenAlex goes through app.backend.openalex.OpenAlex, so every
response is cached under data/cache/ and a rerun costs nothing.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterable

import httpx

from app.backend import config
from app.backend.openalex import BASE, OpenAlex, short_id

EVAL_DIR = Path(__file__).resolve().parent
TESTSET_PATH = EVAL_DIR / "testset.json"
OUT_DIR = EVAL_DIR / "out"

# Band cut-off, same as the contract's settings.band_cutoffs.early_below_years
EARLY_BELOW_YEARS = 8

# Budget policy for runs without a key: small calls are fine, anything above this stops.
NO_KEY_MAX_USD = 0.02

# Prices from OpenAlex's price list (checked 12 Dec 2026)
PRICE_SEARCH = 0.001      # search= or search.semantic=
PRICE_LIST = 0.0001       # filtered list page
PRICE_ENTITY = 0.0        # single entity


# ---- budget ------------------------------------------------------------------------------
def check_budget(api_key: str | None = None) -> dict:
    """Ask OpenAlex how much budget is left, using a free single-entity call (no cache)."""
    key = api_key if api_key is not None else config.OPENALEX_API_KEY
    params = {"select": "id"}
    if key:
        params["api_key"] = key
    try:
        r = httpx.get(f"{BASE}/sources/S57293258", params=params, timeout=30,
                      headers={"User-Agent": "icis2026-team01-scholar-finder-eval"})
    except httpx.TransportError as e:
        return {"key": bool(key), "remaining_usd": None, "error": str(e)}
    def num(name):
        v = r.headers.get(name)
        try:
            return float(v) if v is not None else None
        except ValueError:
            return None
    return {"key": bool(key), "remaining_usd": num("X-RateLimit-Remaining-USD"),
            "prepaid_remaining_usd": num("X-RateLimit-Prepaid-Remaining-USD"),
            "status": r.status_code}


def guard(estimate_usd: float, what: str, yes: bool = False, use_prepaid: bool = False) -> None:
    """Stop before a run that the budget would not cover. Raises SystemExit with a message.
    Counts only today's free budget unless use_prepaid (prepaid credit is someone's money)."""
    if estimate_usd <= 0:
        return
    b = check_budget()
    left = (b.get("remaining_usd") or 0) + ((b.get("prepaid_remaining_usd") or 0) if use_prepaid else 0)
    msg = (f"{what}: estimated OpenAlex cost ${estimate_usd:.4f}; "
           f"key: {'yes' if b['key'] else 'NO'}; daily budget left: ${b.get('remaining_usd')}; "
           f"prepaid: ${b.get('prepaid_remaining_usd')} ({'may use' if use_prepaid else 'not used'})")
    print(msg)
    if not b["key"] and estimate_usd > NO_KEY_MAX_USD:
        raise SystemExit(
            "STOP: no OPENALEX_API_KEY in .env. Without a key the budget is $0.10/day shared by "
            "everyone on this IP. Add a free key (https://openalex.org/settings/api) to .env, "
            f"or run with --offline to use the cache only. ({msg})")
    if b.get("remaining_usd") is not None and estimate_usd > 0.9 * left:
        raise SystemExit(f"STOP: the budget left would not cover this run. ({msg})")
    if estimate_usd > 0.25 and not yes:
        raise SystemExit(f"STOP: large run. Re-run with --yes to spend it. ({msg})")


def cached(oa: OpenAlex, path: str, params: dict) -> bool:
    params = {k: v for k, v in params.items() if v is not None}
    return oa._cache_path(oa._key(path, params)).exists()


# ---- io ------------------------------------------------------------------------------------
def load_testset() -> dict:
    return json.loads(TESTSET_PATH.read_text(encoding="utf-8"))


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


# ---- text ------------------------------------------------------------------------------------
STOPWORDS = set("""
a about above across after again against all almost along also although always am among an and
another any are around as at be because been before being below between both but by can cannot
could did do does doing done down during each either else enough especially even ever every few
for from further had has have having he her here hers herself him himself his how however i if in
into is it its itself just least less many may me might more most much must my myself neither no
nor not now of off often on once one only onto or other others otherwise our ours ourselves out
over own per perhaps rather same several shall she should since so some such than that the their
theirs them themselves then there therefore these they this those though three through thus to
together too two under until up upon us very via was we well were what whatever when where whereas
whether which while who whom whose why will with within without would yet you your yours yourself
""".split())

# Words that say "this is a paper" rather than what it is about
BOILERPLATE = set("""
study studies research paper article findings finding results result show shows shown showed
suggest suggests suggested propose proposes proposed provide provides provided based using use
used uses approach approaches analysis analyses examine examines examined investigate investigates
investigated explore explores explored develop develops developed implications implication
contribute contributes contribution contributions literature theory theoretical practical
practice insights insight extant prior existing new novel important however further
understanding understand understood framework model models data empirical empirically evidence
effect effects impact impacts role roles relationship relationships significant significantly
level levels whether find finds found discuss discussed also identify identified identifies
within across first second third one two three paper's article's address addresses addressed
outcome outcomes various key specifically particular particularly enable enables demonstrate
demonstrates high higher low lower increase increases increased decrease positive negative
information systems system management scholars researchers managers
""".split())

SEMANTIC_MAX_CHARS = 1500   # OpenAlex search.semantic refuses longer text (400, measured 12 Dec 2026)


def clip(text: str, n: int = SEMANTIC_MAX_CHARS) -> str:
    """Cut text to at most n characters at a word boundary."""
    text = (text or "").strip()
    if len(text) <= n:
        return text
    cut = text[:n]
    return cut[: cut.rfind(" ")] if " " in cut else cut


TOKEN_RE = re.compile(r"[a-z][a-z\-]+[a-z]")


def tokens(text: str) -> list[str]:
    return TOKEN_RE.findall((text or "").lower())


def content_tokens(text: str) -> list[str]:
    return [t for t in tokens(text) if t not in STOPWORDS and len(t) >= 3]


def title_sim(a: str, b: str) -> float:
    """Jaccard similarity of content words in two titles."""
    ta, tb = set(content_tokens(a)), set(content_tokens(b))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def norm_name(name: str) -> str:
    """'Jane  A. Doe-Smith' -> 'jane doe smith' (initials dropped) for split-profile checks."""
    parts = re.findall(r"[a-z]+", (name or "").lower())
    return " ".join(p for p in parts if len(p) > 1)


# ---- author profiles -------------------------------------------------------------------------
PROFILE_SELECT = "id,display_name,works_count,cited_by_count,counts_by_year,last_known_institutions"


def author_profiles(oa: OpenAlex, ids: Iterable[str]) -> dict[str, dict]:
    """Author records by short id, 50 per request ($0.0001 each, cached)."""
    ids = sorted({short_id(i) for i in ids if i})
    out: dict[str, dict] = {}
    for a in oa.authors(ids, select=PROFILE_SELECT):
        out[short_id(a["id"])] = a
    return out


def works_before(profile: dict, year: int, since: int | None = None) -> int:
    """Number of the author's works published before `year` (and from `since`, if given).

    Uses works_count and counts_by_year, which lists every recent year; works older than the
    earliest listed year are counted as works_count minus the listed total."""
    cby = {c["year"]: c.get("works_count", 0) for c in profile.get("counts_by_year") or []}
    total = profile.get("works_count") or 0
    if since is None:
        return max(0, total - sum(n for y, n in cby.items() if y >= year))
    return sum(n for y, n in cby.items() if since <= y < year)


def first_year(profile: dict) -> tuple[int | None, bool]:
    """(first year with a work, exact?). Not exact when works predate counts_by_year:
    then the year returned is an upper bound (the earliest year listed)."""
    cby = [c for c in profile.get("counts_by_year") or [] if c.get("works_count")]
    if not cby:
        return None, False
    listed = sum(c["works_count"] for c in cby)
    first = min(c["year"] for c in cby)
    return first, listed >= (profile.get("works_count") or 0)


def is_early(profile: dict | None, year: int, cutoff: int = EARLY_BELOW_YEARS) -> bool | None:
    """Early career at `year`: first work fewer than `cutoff` years before `year`."""
    if not profile:
        return None
    fy, exact = first_year(profile)
    if fy is None:
        return None
    if not exact:
        # Some works are older than the earliest listed year, so the first work is at the
        # latest fy - 1 and the career at least year - fy + 1 long.
        return False if year - fy + 1 >= cutoff else None
    return (year - fy) < cutoff

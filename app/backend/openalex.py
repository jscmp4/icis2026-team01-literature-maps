"""Cached OpenAlex client shared by the pipeline, the server and the evaluation.

Every response is stored as one JSON file under data/cache/openalex/, keyed by the request
(path + sorted params, without the API key). A repeated request costs nothing and works
offline, so scoring code can be changed and rerun for free.

    from app.backend.openalex import OpenAlex
    oa = OpenAlex()                         # key from .env; OpenAlex(offline=True) = cache only
    works = oa.semantic_search("trust in chatbot advice", per_page=50,
                               filter="publication_year:2021-2026")
    oa.ledger                               # calls, cache hits, dollars spent, budget left
"""
from __future__ import annotations

import hashlib
import json
import re
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import httpx

from . import config

BASE = "https://api.openalex.org"
SEMANTIC_INTERVAL_S = 1.05  # semantic search: 1 request per second (measured 12 Dec 2026)
SEMANTIC_MAX_CHARS = 1500   # search.semantic refuses longer text with HTTP 400 (eval session, 12 Dec)
OTHER_INTERVAL_S = 0.12


class CacheMiss(RuntimeError):
    """Raised in offline mode when a request is not in the cache."""


class BudgetError(RuntimeError):
    """OpenAlex refused the request because the daily budget is spent."""


class OpenAlexError(RuntimeError):
    """OpenAlex answered with an error. The message never contains the API key."""


_KEY_RE = re.compile(r"(api_key=)[^&\s'\"]+")


def scrub(text: str) -> str:
    """Remove api_key values from a URL or an error message, and any configured key verbatim."""
    out = _KEY_RE.sub(r"\1***", str(text))
    for secret in (config.OPENALEX_API_KEY, config.env("OPENROUTER_API_KEY"),
                   config.ANTHROPIC_API_KEY):
        if secret and len(secret) >= 8:
            out = out.replace(secret, "***")
    return out


def cut_text(text: str, limit: int) -> str:
    """Cut to at most `limit` characters, on a word boundary when one is near."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    space = cut.rfind(" ")
    return cut[:space] if space > limit * 0.8 else cut


@dataclass
class Ledger:
    network_calls: int = 0
    cache_hits: int = 0
    cost_usd: float = 0.0
    remaining_usd: float | None = None          # daily budget left, from the last response
    prepaid_remaining_usd: float | None = None
    seconds_waiting: float = 0.0
    by_kind: dict[str, int] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "network_calls": self.network_calls,
            "cache_hits": self.cache_hits,
            "cost_usd": round(self.cost_usd, 5),
            "remaining_usd": self.remaining_usd,
            "prepaid_remaining_usd": self.prepaid_remaining_usd,
            "by_kind": dict(self.by_kind),
        }


def short_id(openalex_id: str | None) -> str | None:
    """'https://openalex.org/A123' -> 'A123'."""
    if not openalex_id:
        return None
    return openalex_id.rstrip("/").rsplit("/", 1)[-1]


def abstract_text(work: dict) -> str:
    """Rebuild the abstract from OpenAlex's inverted index ('' when there is none)."""
    inv = work.get("abstract_inverted_index") or {}
    if not inv:
        return ""
    slots: dict[int, str] = {}
    for word, positions in inv.items():
        for pos in positions:
            slots[pos] = word
    return " ".join(slots[i] for i in sorted(slots))


class OpenAlex:
    def __init__(self, api_key: str | None = None, cache_dir: Path | None = None,
                 offline: bool = False, timeout: float = 60.0):
        self.api_key = api_key if api_key is not None else config.OPENALEX_API_KEY
        self.cache_dir = Path(cache_dir or config.CACHE_DIR / "openalex")
        self.offline = offline
        self.ledger = Ledger()
        self._client = httpx.Client(base_url=BASE, timeout=timeout,
                                    headers={"User-Agent": "icis2026-team01-scholar-finder"})
        self._last_call = {"semantic": 0.0, "other": 0.0}
        self._pace_lock = threading.Lock()   # lets several threads share one client

    # ---- low level -------------------------------------------------------------------
    @staticmethod
    def _key(path: str, params: dict[str, Any]) -> str:
        clean = {k: str(v) for k, v in sorted(params.items()) if k != "api_key" and v is not None}
        raw = path + "?" + json.dumps(clean, sort_keys=True)
        return hashlib.sha1(raw.encode("utf-8")).hexdigest()

    def _cache_path(self, key: str) -> Path:
        return self.cache_dir / key[:2] / f"{key}.json"

    def get(self, path: str, params: dict[str, Any] | None = None, kind: str = "other") -> dict:
        """GET with the file cache. `kind` is 'semantic' or 'other' (sets the pacing)."""
        params = {k: v for k, v in (params or {}).items() if v is not None}
        key = self._key(path, params)
        cp = self._cache_path(key)
        if cp.exists():
            self.ledger.cache_hits += 1
            return json.loads(cp.read_text(encoding="utf-8"))["body"]
        if self.offline:
            raise CacheMiss(f"not cached: {path} {params}")

        send = dict(params)
        if self.api_key:
            send["api_key"] = self.api_key
        body, cost = self._fetch(path, send, kind)

        cp.parent.mkdir(parents=True, exist_ok=True)
        record = {"path": path, "params": {k: v for k, v in params.items()},
                  "fetched": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  "cost_usd": cost, "body": body}
        tmp = cp.with_suffix(f".{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        tmp.replace(cp)
        return body

    def _fetch(self, path: str, params: dict[str, Any], kind: str) -> tuple[dict, float]:
        interval = SEMANTIC_INTERVAL_S if kind == "semantic" else OTHER_INTERVAL_S
        for attempt in range(6):
            with self._pace_lock:   # reserve the next start slot; requests may then overlap
                wait = self._last_call[kind] + interval - time.monotonic()
                if wait > 0:
                    time.sleep(wait)
                    self.ledger.seconds_waiting += wait
                self._last_call[kind] = time.monotonic()
            try:
                r = self._client.get(path, params=params)
            except httpx.TransportError:
                time.sleep(2 ** attempt)
                continue
            self.ledger.network_calls += 1
            self.ledger.by_kind[kind] = self.ledger.by_kind.get(kind, 0) + 1
            self._read_budget(r.headers)
            if r.status_code == 429:
                if self.ledger.remaining_usd is not None and self.ledger.remaining_usd <= 0 \
                        and not (self.ledger.prepaid_remaining_usd or 0) > 0:
                    raise BudgetError("OpenAlex daily budget is spent: " + r.text[:300])
                time.sleep(float(r.headers.get("Retry-After") or 2 ** attempt))
                continue
            if r.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            if r.status_code >= 400:   # not raise_for_status(): its message holds the key
                raise OpenAlexError(f"OpenAlex HTTP {r.status_code} on {path}: "
                                    f"{scrub(r.text[:300])}")
            cost = float(r.headers.get("X-RateLimit-Cost-USD") or 0)
            self.ledger.cost_usd += cost
            return r.json(), cost
        raise RuntimeError(f"OpenAlex kept failing: {path}")

    def _read_budget(self, headers: httpx.Headers) -> None:
        for attr, name in (("remaining_usd", "X-RateLimit-Remaining-USD"),
                           ("prepaid_remaining_usd", "X-RateLimit-Prepaid-Remaining-USD")):
            if headers.get(name) is not None:
                try:
                    setattr(self.ledger, attr, float(headers[name]))
                except ValueError:
                    pass

    # ---- endpoints -------------------------------------------------------------------
    def semantic_search(self, text: str, per_page: int = 50, filter: str | None = None,
                        select: str | None = None) -> list[dict]:
        """Closest works to `text` (embedding search, at most 50 out, text cut to 1,500 chars).
        Each work carries `relevance_score`. Costs $0.001 per uncached call."""
        body = self.get("/works", {"search.semantic": cut_text(text, SEMANTIC_MAX_CHARS), "per_page": min(per_page, 50),
                                   "filter": filter, "select": select}, kind="semantic")
        return body.get("results", [])

    def list(self, entity: str, filter: str, select: str | None = None, sort: str | None = None,
             per_page: int = 200, max_pages: int = 5) -> list[dict]:
        """Filtered list (works, authors, ...), page by page. $0.0001 per uncached page."""
        out: list[dict] = []
        for page in range(1, max_pages + 1):
            body = self.get(f"/{entity}", {"filter": filter, "select": select, "sort": sort,
                                           "per_page": per_page, "page": page})
            results = body.get("results", [])
            out.extend(results)
            count = (body.get("meta") or {}).get("count") or 0
            if len(results) < per_page or len(out) >= count:
                break
        return out

    def works_by_authors(self, author_ids: Iterable[str], from_year: int | None = None,
                         before_year: int | None = None, select: str | None = None,
                         max_pages: int = 10) -> list[dict]:
        """Works by any of these authors (batched 50 ids per request, OR filter).
        `before_year` keeps only works published before that year (evaluation hold-out)."""
        ids = [short_id(a) for a in author_ids if a]
        out: dict[str, dict] = {}
        for i in range(0, len(ids), 50):
            f = "author.id:" + "|".join(ids[i:i + 50])
            if from_year:
                f += f",publication_year:>{from_year - 1}"
            if before_year:
                f += f",publication_year:<{before_year}"
            for w in self.list("works", f, select=select, max_pages=max_pages):
                out[w["id"]] = w
        return list(out.values())

    # ---- batched requests cached per id -------------------------------------------------
    # A batched request (author.id:A1|A2|...) is cached under its exact id list, so a new mix
    # of ids (one edited aspect changes the candidate pool) misses the cache for every batch.
    # These methods cache each id's share of a batch on its own, and fetch only the ids not
    # seen before. A cache-only client (offline=True) serves any mix of ids it has seen.
    def _each_path(self, what: str, ident: str, params: dict[str, Any]) -> Path:
        return self._cache_path(self._key(f"#each/{what}/{ident}", params))

    def _each_get(self, what: str, ident: str, params: dict[str, Any]) -> dict | None:
        cp = self._each_path(what, ident, params)
        if not cp.exists():
            return None
        self.ledger.cache_hits += 1
        return json.loads(cp.read_text(encoding="utf-8"))["body"]

    def _each_put(self, what: str, ident: str, params: dict[str, Any], body: dict) -> None:
        cp = self._each_path(what, ident, params)
        cp.parent.mkdir(parents=True, exist_ok=True)
        record = {"path": f"#each/{what}/{ident}", "params": params,
                  "fetched": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  "cost_usd": 0.0, "body": body}
        tmp = cp.with_suffix(f".{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        tmp.replace(cp)

    def works_by_author_each(self, author_ids: Iterable[str], from_year: int | None = None,
                             before_year: int | None = None, select: str | None = None,
                             max_pages: int = 10, batch: int = 10) -> dict[str, list[dict]]:
        """{author id: that author's works} (same window rules as works_by_authors), cached per
        author. Uncached authors are fetched `batch` ids per request; a batch that hits the
        page limit is fetched again one author at a time. `select` must include authorships."""
        if select and "authorships" not in select.split(","):
            raise ValueError("works_by_author_each needs authorships in select")
        ids = sorted({short_id(a) for a in author_ids if a})
        params = {"from_year": from_year, "before_year": before_year, "select": select,
                  "max_pages": max_pages}
        params = {k: v for k, v in params.items() if v is not None}
        out: dict[str, list[dict]] = {}
        todo = []
        for a in ids:
            body = self._each_get("works_by_author", a, params)
            if body is None:
                todo.append(a)
            else:
                out[a] = body["results"]
        if todo and self.offline:
            raise CacheMiss(f"not cached: works of {len(todo)} authors ({', '.join(todo[:5])} ...)")
        for i in range(0, len(todo), batch):
            ch = todo[i:i + batch]
            works = self.works_by_authors(ch, from_year=from_year, before_year=before_year,
                                          select=select, max_pages=max_pages)
            if len(works) >= max_pages * 200 and len(ch) > 1:     # page limit: maybe cut off
                out.update(self.works_by_author_each(ch, from_year, before_year, select,
                                                     max_pages, batch=1))
                continue
            for a in ch:
                mine = [w for w in works
                        if any(short_id((x.get("author") or {}).get("id")) == a
                               for x in w.get("authorships") or [])]
                self._each_put("works_by_author", a, params, {"results": mine})
                out[a] = mine
        return out

    def authors_each(self, author_ids: Iterable[str], select: str | None = None
                     ) -> dict[str, dict | None]:
        """{author id: author record, or None if OpenAlex returned none}, cached per author;
        uncached ids are fetched 50 per request. `select` must include id."""
        ids = sorted({short_id(a) for a in author_ids if a})
        params = {"select": select} if select else {}
        out: dict[str, dict | None] = {}
        todo = []
        for a in ids:
            body = self._each_get("author", a, params)
            if body is None:
                todo.append(a)
            else:
                out[a] = body.get("entity")
        if todo and self.offline:
            raise CacheMiss(f"not cached: {len(todo)} author records ({', '.join(todo[:5])} ...)")
        for i in range(0, len(todo), 50):
            ch = todo[i:i + 50]
            got = {short_id(e["id"]): e for e in self.authors(ch, select=select)}
            for a in ch:
                self._each_put("author", a, params, {"entity": got.get(a)})
                out[a] = got.get(a)
        return out

    def entity(self, entity: str, openalex_id: str) -> dict:
        """One author / work / institution by id. Free."""
        return self.get(f"/{entity}/{short_id(openalex_id)}")

    def author(self, author_id: str) -> dict:
        return self.entity("authors", author_id)

    def authors(self, author_ids: Iterable[str], select: str | None = None) -> list[dict]:
        ids = [short_id(a) for a in author_ids if a]
        out: list[dict] = []
        for i in range(0, len(ids), 50):
            out.extend(self.list("authors", "id:" + "|".join(ids[i:i + 50]), select=select,
                                 per_page=50, max_pages=1))
        return out

    def find_author(self, query: str, per_page: int = 10) -> list[dict]:
        """Author lookup by name or ORCID, for picking submitting authors or the chair."""
        q = query.strip()
        if q.replace("-", "").replace("X", "").isdigit() and len(q) >= 16:
            body = self.get("/authors", {"filter": f"orcid:{q}"})
        else:
            body = self.get("/authors", {"search": q, "per_page": per_page})
        return body.get("results", [])

    def close(self) -> None:
        self._client.close()


if __name__ == "__main__":
    # Smoke test: python -m app.backend.openalex "some text"
    import sys

    oa = OpenAlex()
    text = " ".join(sys.argv[1:]) or "trust in advice from AI chatbots in online health communities"
    print("key:", "yes" if oa.api_key else "NO (shared $0.10/day per IP)")
    hits = oa.semantic_search(text, per_page=5)
    for w in hits:
        print(f"{w.get('relevance_score', 0):.3f} {w.get('publication_year')} {w.get('display_name', '')[:90]}")
    print(oa.ledger.as_dict())

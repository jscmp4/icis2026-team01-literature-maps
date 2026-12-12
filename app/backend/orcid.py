"""Current job title from a person's public ORCID record (the fifth seniority signal).

    from app.backend.orcid import job_title
    job_title("0000-0002-1825-0097")       # -> "Professor" or None

Reads https://pub.orcid.org/v3.0/<orcid>/employments (public API, no key). Every answer is
cached as a file under data/cache/orcid/, so reruns are free and work offline. The title is
the role of the current employment (no end date) that started most recently; None when the
record has no employment or no role title (common). Only the job title is kept: no contact
details, no addresses.
"""
from __future__ import annotations

import json
import re
import threading
from datetime import datetime, timezone
from pathlib import Path

import httpx

from . import config

API = "https://pub.orcid.org/v3.0/{}/employments"
CACHE = config.CACHE_DIR / "orcid"
ORCID_RE = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")

_client: httpx.Client | None = None
_lock = threading.Lock()


def _http() -> httpx.Client:
    global _client
    with _lock:
        if _client is None:
            _client = httpx.Client(timeout=10, headers={
                "Accept": "application/json", "User-Agent": "icis2026-team01-scholar-finder"})
        return _client


def _fetch(orcid: str, offline: bool) -> dict | None:
    cp = CACHE / f"{orcid}.json"
    if cp.exists():
        return json.loads(cp.read_text(encoding="utf-8")).get("body")
    if offline:
        return None
    try:
        r = _http().get(API.format(orcid))
    except httpx.TransportError:
        return None                       # not cached: try again next run
    body = r.json() if r.status_code == 200 else None
    if r.status_code in (200, 404):       # cache answers, not outages
        cp.parent.mkdir(parents=True, exist_ok=True)
        tmp = cp.with_suffix(f".{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps({"fetched": datetime.now(timezone.utc).isoformat(
            timespec="seconds"), "status": r.status_code, "body": body}), encoding="utf-8")
        tmp.replace(cp)
    return body


def _year(d: dict | None) -> int:
    try:
        return int(((d or {}).get("year") or {}).get("value") or 0)
    except (TypeError, ValueError):
        return 0


def job_title(orcid: str | None, offline: bool = False) -> str | None:
    if not orcid:
        return None
    orcid = orcid.rsplit("/", 1)[-1].strip()
    if not ORCID_RE.match(orcid):
        return None
    body = _fetch(orcid, offline)
    if not body:
        return None
    current = []
    for group in body.get("affiliation-group") or []:
        for summ in group.get("summaries") or []:
            e = summ.get("employment-summary") or {}
            title = (e.get("role-title") or "").strip()
            if title and not e.get("end-date"):
                current.append((_year(e.get("start-date")), title))
    if not current:
        return None
    return max(current)[1][:120]


_EARLY_TITLES = re.compile(r"student|candidate|doctoral|postdoc|post-doc|research assistant|"
                           r"research associate|fellow", re.I)
_SENIOR_TITLES = re.compile(r"professor|reader|chair|dean|director", re.I)


def title_clash(title: str | None, band: str | None) -> str | None:
    """A short note when the ORCID title does not fit the band from career age."""
    if not title or not band:
        return None
    t = title.lower()
    if band == "early" and _SENIOR_TITLES.search(t) and "assistant" not in t \
            and "associate" not in t:
        return f"ORCID title '{title}' does not fit an early-career band; check the profile"
    if band == "senior" and (("assistant professor" in t) or
                             (_EARLY_TITLES.search(t) and not _SENIOR_TITLES.search(t))):
        return (f"ORCID title '{title}' does not fit a senior band; the profile may merge "
                f"two people")
    return None

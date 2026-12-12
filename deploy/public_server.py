"""Public server for Scholar finder (the Fly.io copy). Stdlib only until live runs are on.

Three ways to run it, same file:
  - front (WORKER_URL and WORKER_TOKEN set, PUBLIC_MODE=1): the Fly app. Serves the web app and
    the examples, applies every limit below, and forwards live calls to the worker with the
    token and the client's network key. It holds no API keys and imports no pipeline. While the
    worker cannot be reached (checked every 20 s), /api/health says live: false and the page
    shows examples only.
  - worker (WORKER_TOKEN set, no WORKER_URL, PUBLIC_MODE=1, keys in .env): runs the pipeline
    (the gpubox). Every request except GET /api/health needs the X-Worker-Token header; with
    it, the X-Client-Key header names the visitor's network for the limits.
  - standalone (neither set): the pipeline runs in this process (the Fly image in Dockerfile).

It always serves the web app (app/web/), the example runs named in deploy/public_runs.txt
(at /runs/<name>.json and through GET /api/runs[/<name>]) and the made-up sample at
/fixtures/sample_run.json. Nothing else from the repo is reachable.

Live runs (POST /api/aspects, POST /api/run, GET /api/author) are on only when all of these hold:
  - PUBLIC_MODE=1 (the Dockerfiles set it);
  - LIVE_RUNS is not 0 (an off switch: `fly secrets set LIVE_RUNS=0`);
  - OPENROUTER_API_KEY and OPENALEX_API_KEY are set (Fly secrets; locally, .env);
  - the pipeline imports and its LLM backend resolves to OpenRouter (LLM_BACKEND is forced to
    openrouter here, so the local `claude` CLI is never used).
Otherwise the API answers 503 with a plain "browse the examples" message, and the example runs
keep working. The app.backend code is imported only when live runs are on, so the examples-only
image needs no pip packages.

Guards on live runs (all settable by environment variable, defaults below):
  - project text at most MAX_PROJECT_CHARS; at most 6 aspects, short labels and queries;
  - per client network (the Fly-Client-IP header, set by Fly's proxy; IPv6 grouped by /64):
    IP_RUNS_PER_HOUR and IP_RUNS_PER_DAY; aspect splits and author searches have their own caps;
  - global caps per UTC day: DAILY_RUNS, DAILY_ASPECTS, DAILY_AUTHOR_SEARCHES;
  - OpenAlex: runs stop when the key's daily budget left drops below OPENALEX_FLOOR_USD, so the
    public copy never draws on prepaid credit (OPENALEX_ALLOW_PREPAID=1 lifts this). The budget
    left is read with a free single-entity request, at most every 30 s and after every run;
  - OpenRouter: live calls stop once DAILY_LLM_USD is spent in the UTC day. Spent = the larger of
    (a) this server's own LLM cost (LLM.cost_usd; counts BYOK only with the llm.py fix of 12 Dec)
    and (b) the key's spend since this server's first reading of the day (usage_daily +
    byok_usage_daily from GET /api/v1/key, free, read at most every 30 s). With a key used only
    by this app both agree; with a shared key, the team's own use counts too (conservative).
    A spend limit on the key (and, for BYOK, on the Anthropic key) is the real backstop;
  - one run at a time in arrival order, at most MAX_WAITING waiting; the shared OpenAlex client
    keeps the 1 request/second pacing. An admitted run answers 200 at once and sends a space every
    HEARTBEAT_S seconds until its JSON is ready, so Fly's proxy never sees an idle connection;
    a visitor who leaves while queued costs nothing;
  - errors are plain sentences: no exception text, no URLs, no keys.
Counters live in memory: a restart or a deploy resets them.

    python deploy/public_server.py --port 8810                        # examples only
    PUBLIC_MODE=1 python deploy/public_server.py --port 8810          # live, keys from .env
    PUBLIC_MODE=1 WORKER_TOKEN=... python deploy/public_server.py --port 8811     # worker
    PUBLIC_MODE=1 WORKER_URL=https://host:8443 WORKER_TOKEN=... \
        python deploy/public_server.py --port 8810                    # front
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import hmac
import ipaddress
import json
import logging
import mimetypes
import os
import re
import sys
import threading
import time
from collections import deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import urllib.error
import urllib.request
from urllib.parse import parse_qs, quote, unquote, urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                                   # repo root locally, /srv in the image
WEB_DIR = ROOT / "app" / "web"
RUNS_DIR = ROOT / "app" / "runs"
SAMPLE = ROOT / "app" / "fixtures" / "sample_run.json"
ALLOWLIST = HERE / "public_runs.txt"

log = logging.getLogger("scholar.public")


def env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, "").strip() or default)
    except ValueError:
        return default


def env_float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, "").strip() or default)
    except ValueError:
        return default


MAX_PROJECT_CHARS = env_int("MAX_PROJECT_CHARS", 2000)
MAX_ASPECT_LABEL = 80
MAX_ASPECT_QUERY = 400
MAX_SUBMITTING = 5
MAX_BODY = 20_000
IP_RUNS_PER_HOUR = env_int("IP_RUNS_PER_HOUR", 6)
IP_RUNS_PER_DAY = env_int("IP_RUNS_PER_DAY", 15)
DAILY_RUNS = env_int("DAILY_RUNS", 30)
IP_ASPECTS_PER_HOUR = env_int("IP_ASPECTS_PER_HOUR", 20)
DAILY_ASPECTS = env_int("DAILY_ASPECTS", 150)
IP_AUTHOR_PER_HOUR = env_int("IP_AUTHOR_PER_HOUR", 40)
DAILY_AUTHOR_SEARCHES = env_int("DAILY_AUTHOR_SEARCHES", 200)
MAX_WAITING = env_int("MAX_WAITING", 4)
MAX_ASPECT_CALLS = env_int("MAX_ASPECT_CALLS", 3)       # LLM splits running at once
HEARTBEAT_S = env_float("HEARTBEAT_S", 15.0)          # a space this often while a run works
OPENALEX_FLOOR_USD = env_float("OPENALEX_FLOOR_USD", 0.05)
ALLOW_PREPAID = os.environ.get("OPENALEX_ALLOW_PREPAID", "").strip() == "1"
DAILY_LLM_USD = env_float("DAILY_LLM_USD", 8.0)       # LLM spend per UTC day (about $0.23 a new run)

EXAMPLES_NOTE = "The example runs in the menu still work."
PRIVACY_NOTE = ("What you paste is sent to OpenRouter (the language model that splits it into "
                "aspects and writes the one-line reasons) and to OpenAlex (the paper search). "
                "The team's server keeps it only in a cache for this event and logs no text. "
                "Do not paste anything confidential.")
OFF_MESSAGE = ("This public copy shows saved example runs. Live search is off: "
               "pick an example from the menu.")
DOWN_MESSAGE = ("This public copy shows saved example runs. Live search is offline right now: "
                "pick an example from the menu.")
UNREACHABLE = ("Live search is offline right now (the search server cannot be reached). "
               "The example runs in the menu still work.")

_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")
_SECRET_PATTERNS = [
    re.compile(r"(api_key=)[^&\s\"']+", re.I),
    re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]+", re.I),
    re.compile(r"sk-(?:or|ant)-[A-Za-z0-9_\-]{8,}"),
]


def scrub(text: str) -> str:
    """Remove key-like strings and every configured key value from a message."""
    out = str(text)
    for pat in _SECRET_PATTERNS:
        out = pat.sub(lambda m: (m.group(1) if m.groups() else "") + "***", out)
    for name in ("OPENALEX_API_KEY", "OPENROUTER_API_KEY", "ANTHROPIC_API_KEY"):
        secret = (os.environ.get(name) or "").strip()
        if len(secret) >= 8:
            out = out.replace(secret, "***")
    return out


# ---- example runs -------------------------------------------------------------------------
def allowed_runs() -> list[str]:
    """Run names in deploy/public_runs.txt that exist on disk, in file order."""
    if not ALLOWLIST.exists():
        return []
    names = []
    for line in ALLOWLIST.read_text(encoding="utf-8").splitlines():
        name = line.split("#", 1)[0].strip()
        if name and _NAME_RE.match(name) and (RUNS_DIR / f"{name}.json").is_file():
            names.append(name)
    return names


_run_index: list[dict] | None = None


def run_index() -> list[dict]:
    global _run_index
    if _run_index is None:
        out = []
        for name in allowed_runs():
            try:
                d = json.loads((RUNS_DIR / f"{name}.json").read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            out.append({"name": name, "project": (d.get("project") or "")[:200],
                        "created": d.get("created")})
        _run_index = out
    return _run_index


# ---- limits -------------------------------------------------------------------------------
def token_ok(handler: BaseHTTPRequestHandler) -> bool:
    got = (handler.headers.get("X-Worker-Token") or "").encode()
    return bool(Worker.token) and hmac.compare_digest(got, Worker.token.encode())


def client_key(handler: BaseHTTPRequestHandler) -> str:
    """Fly-Client-IP (set by Fly's proxy) or, locally, the socket peer. IPv6 grouped by /64.
    On a worker, the front's X-Client-Key (only with a valid token)."""
    if Worker.token and token_ok(handler):
        fwd = (handler.headers.get("X-Client-Key") or "").strip()
        if fwd:
            return fwd[:64]
    raw = (handler.headers.get("Fly-Client-IP") or "").strip() or handler.client_address[0]
    try:
        ip = ipaddress.ip_address(raw)
    except ValueError:
        return "unknown"
    if ip.version == 6 and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    if ip.version == 6:
        return str(ipaddress.ip_network(f"{ip}/64", strict=False))
    return str(ip)


def utc_day() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


class Refused(Exception):
    def __init__(self, status: int, message: str, retry_after: int | None = None):
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after


class Limiter:
    """Sliding hour and UTC-day counts per client, plus a global count per UTC day."""

    def __init__(self, what: str, per_hour: int, per_day_ip: int | None, per_day: int):
        self.what, self.per_hour, self.per_day_ip, self.per_day = what, per_hour, per_day_ip, per_day
        self._lock = threading.Lock()
        self._hour: dict[str, deque] = {}
        self._day = utc_day()
        self._day_ip: dict[str, int] = {}
        self._day_total = 0

    def _roll(self) -> None:
        today = utc_day()
        if today != self._day:
            self._day, self._day_ip, self._day_total = today, {}, 0

    def take(self, key: str) -> None:
        now = time.time()
        with self._lock:
            self._roll()
            if self.per_hour <= 0 or self.per_day <= 0 or self.per_day_ip == 0:
                raise Refused(503, f"{self.what.capitalize()} are paused on this public copy "
                                   f"right now. {EXAMPLES_NOTE}", retry_after=3600)
            if self._day_total >= self.per_day:
                raise Refused(429, f"This public copy has used its {self.per_day} {self.what} "
                                   f"for today (resets at 00:00 UTC). {EXAMPLES_NOTE}",
                              retry_after=3600)
            q = self._hour.setdefault(key, deque())
            while q and q[0] <= now - 3600:
                q.popleft()
            if len(q) >= self.per_hour:
                wait = int(q[0] + 3600 - now) + 1 if q else 3600     # per_hour 0 = off
                raise Refused(429, f"Your network has used its {self.per_hour} {self.what} for "
                                   f"this hour; try again in {max(1, wait // 60)} min. "
                                   f"{EXAMPLES_NOTE}", retry_after=wait)
            if self.per_day_ip is not None and self._day_ip.get(key, 0) >= self.per_day_ip:
                raise Refused(429, f"Your network has used its {self.per_day_ip} {self.what} for "
                                   f"today (resets at 00:00 UTC). {EXAMPLES_NOTE}",
                              retry_after=3600)
            q.append(now)
            self._day_ip[key] = self._day_ip.get(key, 0) + 1
            self._day_total += 1
            if len(self._hour) > 5000:                 # forget idle clients
                for k in [k for k, v in self._hour.items() if not v or v[-1] <= now - 3600]:
                    del self._hour[k]

    def left_today(self) -> int:
        with self._lock:
            self._roll()
            return max(0, self.per_day - self._day_total)


class RunQueue:
    """One run at a time, first come first served, at most `max_waiting` waiting."""

    def __init__(self, max_waiting: int):
        self.max_waiting = max_waiting
        self._cv = threading.Condition()
        self._next = 0          # next ticket to hand out
        self._serving = 0       # ticket now allowed to run

    def _refuse_if_full(self) -> int:
        in_system = self._next - self._serving
        if in_system > self.max_waiting:               # one running + max_waiting waiting
            busy = ("Another search is running right now." if in_system == 1 else
                    f"{in_system} searches are already running or waiting.")
            raise Refused(503, f"{busy} A new project takes a few minutes; try again then. "
                               f"{EXAMPLES_NOTE}", retry_after=120)
        return in_system

    def check(self) -> None:
        with self._cv:
            self._refuse_if_full()

    def enter(self) -> int:
        with self._cv:
            in_system = self._refuse_if_full()
            ticket = self._next
            self._next += 1
            while self._serving != ticket:
                self._cv.wait()
            return in_system

    def leave(self) -> None:
        with self._cv:
            self._serving += 1
            self._cv.notify_all()

    def length(self) -> int:
        with self._cv:
            return self._next - self._serving


RUNS = Limiter("live searches", IP_RUNS_PER_HOUR, IP_RUNS_PER_DAY, DAILY_RUNS)
ASPECTS = Limiter("aspect splits", IP_ASPECTS_PER_HOUR, None, DAILY_ASPECTS)
AUTHORS = Limiter("author searches", IP_AUTHOR_PER_HOUR, None, DAILY_AUTHOR_SEARCHES)
QUEUE = RunQueue(MAX_WAITING)
_aspect_slots = threading.BoundedSemaphore(MAX_ASPECT_CALLS)


# ---- live mode ----------------------------------------------------------------------------
class Live:
    on = False
    reason = "not checked"
    backend = None          # app.backend.server, once imported
    llm = None              # the pipeline's default LLM (forced to OpenRouter)
    openalex_key = None
    openrouter_key = None
    errors: tuple = ()      # (BudgetError, CacheMiss, LLMError, OpenAlexError)


def enable_live() -> None:
    """Turn live runs on if every condition holds; otherwise say why (in the log only)."""
    if os.environ.get("PUBLIC_MODE", "").strip() != "1":
        Live.reason = "PUBLIC_MODE is not 1"
        return
    if os.environ.get("LIVE_RUNS", "").strip() == "0":
        Live.reason = "LIVE_RUNS=0"
        return
    os.environ["LLM_BACKEND"] = "openrouter"           # never the local claude CLI
    sys.path.insert(0, str(ROOT))
    try:
        from app.backend import config                 # also reads .env when run locally
        from app.backend import server as backend
        from app.backend.llm import LLMError, default_llm
        from app.backend.openalex import BudgetError, CacheMiss, OpenAlexError
    except Exception as e:                             # examples-only image: no pipeline
        Live.reason = f"pipeline not importable ({type(e).__name__})"
        return
    missing = [k for k in ("OPENROUTER_API_KEY", "OPENALEX_API_KEY") if not config.env(k)]
    if missing:
        Live.reason = "missing " + ", ".join(missing)
        return
    llm = default_llm()
    if llm.backend != "openrouter":
        Live.reason = f"LLM backend is {llm.backend!r}, not openrouter"
        return
    Live.backend = backend
    Live.llm = llm
    Live.openalex_key = config.OPENALEX_API_KEY
    Live.openrouter_key = config.env("OPENROUTER_API_KEY")
    Live.errors = (BudgetError, CacheMiss, LLMError, OpenAlexError)
    Live.on = True
    Live.reason = f"live: {llm.info().get('llm_backend')}"

    def warm():                                        # load the embedding model before the first run
        try:
            from app.backend.embed import _get_model
            _get_model()
            log.info("embedding model loaded")
        except Exception as e:
            log.warning("embedding model not loaded yet: %s", type(e).__name__)
    threading.Thread(target=warm, daemon=True).start()


class Worker:
    token = ""              # set on a worker: every request but GET /api/health needs it


class Proxy:
    """Front: forwards live calls to the worker (WORKER_URL), which holds the keys."""
    url = ""
    token = ""
    up = False
    checked = 0.0           # time of the last health check
    _lock = threading.Lock()

    @classmethod
    def on(cls) -> bool:
        return bool(cls.url)

    @classmethod
    def refresh(cls) -> bool:
        try:
            d = cls.call("GET", "/api/health", timeout=6, quiet=True)
            up = isinstance(d, dict) and bool(d.get("live"))
        except Refused:
            up = False
        with cls._lock:
            if up != cls.up:
                log.info("worker is %s", "up" if up else "down")
            cls.up, cls.checked = up, time.time()
        return up

    @classmethod
    def watch(cls) -> None:                            # keeps /api/health instant
        while True:
            cls.refresh()
            time.sleep(20)

    @classmethod
    def call(cls, method: str, path: str, body=None, client: str = "", timeout: float = 600.0,
             quiet: bool = False):
        req = urllib.request.Request(
            cls.url + path, method=method,
            data=json.dumps(body).encode("utf-8") if body is not None else None,
            headers={"X-Worker-Token": cls.token, "X-Client-Key": client,
                     "Content-Type": "application/json", "User-Agent": "scholar-finder-front"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw, status = r.read(), r.status
        except urllib.error.HTTPError as e:
            raw, status = e.read(), e.code
        except (urllib.error.URLError, OSError) as e:
            if not quiet:
                log.warning("worker unreachable: %s", type(e).__name__)
            with cls._lock:
                cls.up = False
            raise Refused(503, UNREACHABLE, retry_after=60)
        if status in (401, 403):
            log.error("worker refused the token (HTTP %s)", status)
            raise Refused(503, UNREACHABLE, retry_after=60)
        try:
            d = json.loads(raw.decode("utf-8").strip() or "null")
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise Refused(502, f"The search server sent a broken answer. Try again in a minute. {EXAMPLES_NOTE}")
        if status >= 400 or (isinstance(d, dict) and isinstance(d.get("error"), str) and "schema" not in d):
            code = status if status >= 400 else int(d.get("status") or 502)
            msg = d.get("error") if isinstance(d, dict) else None
            raise Refused(code, scrub(msg or f"The search failed. {EXAMPLES_NOTE}"))
        return d


def require_live() -> None:
    if Proxy.on():                                     # recheck before counting anything
        fresh = time.time() - Proxy.checked < 10
        if not (Proxy.up and fresh) and not Proxy.refresh():
            raise Refused(503, UNREACHABLE, retry_after=60)
        return
    if not Live.on:
        raise Refused(503, OFF_MESSAGE)


class Budget:
    """OpenAlex daily budget left (USD), read from a free request's headers; OpenRouter spend today."""
    _lock = threading.Lock()
    left: float | None = None
    prepaid: float | None = None
    checked = 0.0
    llm_checked = 0.0
    llm_total: float | None = None     # the key's spend today (credits + BYOK), USD
    llm_day = ""
    llm_base = 0.0                     # llm_total at this server's first reading of the day
    own_day = ""
    own_base = 0.0                     # Live.llm.cost_usd at the start of the day

    @classmethod
    def probe(cls, max_age: float = 30.0) -> float | None:
        with cls._lock:
            if time.time() - cls.checked < max_age:
                return cls.left
            cls.checked = time.time()
            try:
                import httpx
                r = httpx.get("https://api.openalex.org/works/W2741809807",
                              params={"select": "id", "api_key": Live.openalex_key}, timeout=10,
                              headers={"User-Agent": "icis2026-team01-scholar-finder-public"})
                h = r.headers
                if h.get("X-RateLimit-Remaining-USD") is not None:
                    cls.left = float(h["X-RateLimit-Remaining-USD"])
                if h.get("X-RateLimit-Prepaid-Remaining-USD") is not None:
                    cls.prepaid = float(h["X-RateLimit-Prepaid-Remaining-USD"])
            except Exception as e:                     # keep the last known value
                log.warning("budget probe failed: %s", type(e).__name__)
            return cls.left

    @classmethod
    def stale(cls) -> None:
        with cls._lock:
            cls.checked = 0.0

    @classmethod
    def llm_spent_today(cls, max_age: float = 30.0) -> float | None:
        with cls._lock:
            if time.time() - cls.llm_checked >= max_age:
                cls.llm_checked = time.time()
                try:
                    import httpx
                    r = httpx.get("https://openrouter.ai/api/v1/key", timeout=10,
                                  headers={"Authorization": f"Bearer {Live.openrouter_key}"})
                    d = r.json().get("data") or {}
                    cls.llm_total = (float(d.get("usage_daily") or 0)
                                     + float(d.get("byok_usage_daily") or 0))
                except Exception as e:                 # keep the last known value
                    log.warning("OpenRouter usage check failed: %s", type(e).__name__)
            if cls.own_day != utc_day():
                cls.own_day, cls.own_base = utc_day(), Live.llm.cost_usd
            own = Live.llm.cost_usd - cls.own_base
            if cls.llm_total is None:
                return own
            if cls.llm_day != utc_day() or cls.llm_total < cls.llm_base:
                cls.llm_day, cls.llm_base = utc_day(), cls.llm_total
            return max(own, cls.llm_total - cls.llm_base)

    @classmethod
    def llm_stale(cls) -> None:
        with cls._lock:
            cls.llm_checked = 0.0


def check_openalex_budget() -> None:
    if Proxy.on() or ALLOW_PREPAID:
        return                                         # the client still stops when both are 0
    left = Budget.probe()
    if left is not None and left < OPENALEX_FLOOR_USD:
        raise Refused(429, "Today's paper-search budget for this public copy is used up "
                           f"(it resets at 00:00 UTC). {EXAMPLES_NOTE}", retry_after=3600)


def check_llm_budget() -> None:
    if Proxy.on():
        return
    spent = Budget.llm_spent_today()
    if spent is not None and spent >= DAILY_LLM_USD:
        raise Refused(429, "Today's language-model budget for this public copy is used up "
                           f"(it resets at 00:00 UTC). {EXAMPLES_NOTE}", retry_after=3600)


def clean_text(value, limit: int, what: str) -> str:
    text = str(value or "").strip()
    if len(text) > limit:
        raise Refused(413, f"The {what} is {len(text):,} characters; this public copy takes "
                           f"at most {limit:,}. Shorten it and try again.")
    return text


def clean_run_body(body: dict) -> dict:
    """Only the fields a public run may use, within the caps."""
    out = {"project": clean_text(body.get("project"), MAX_PROJECT_CHARS, "project text")}
    aspects = body.get("aspects")
    if aspects is not None:
        if not isinstance(aspects, list) or not 1 <= len(aspects) <= 6:
            raise Refused(400, "Send 1 to 6 aspects.")
        clean = []
        for i, a in enumerate(aspects):
            if not isinstance(a, dict):
                raise Refused(400, "Each aspect needs a label and a search text.")
            clean.append({"id": str(a.get("id") or f"a{i + 1}")[:8],
                          "label": clean_text(a.get("label"), MAX_ASPECT_LABEL, "aspect name"),
                          "query": clean_text(a.get("query"), MAX_ASPECT_QUERY, "aspect search text")})
        out["aspects"] = clean
    subs = body.get("submitting_authors") or []
    if not isinstance(subs, list) or len(subs) > MAX_SUBMITTING:
        raise Refused(400, f"Add at most {MAX_SUBMITTING} submitting authors.")
    out["submitting_authors"] = [str(s)[:60] for s in subs if s]
    if body.get("chair"):
        out["chair"] = str(body["chair"])[:60]
    if body.get("use_cache_only"):
        out["use_cache_only"] = True
    return out                                         # "save" is dropped: no writes to app/runs


def public_error(e: Exception) -> tuple[int, str]:
    """A plain sentence for the browser; details only in the (scrubbed) server log."""
    BudgetError, CacheMiss, LLMError, OpenAlexError = Live.errors or (None,) * 4
    if isinstance(e, Live.backend.ApiError):
        return e.status, scrub(str(e))
    if BudgetError and isinstance(e, BudgetError):
        return 429, f"Today's paper-search budget is used up (it resets at 00:00 UTC). {EXAMPLES_NOTE}"
    if CacheMiss and isinstance(e, CacheMiss):
        return 409, "This search is not in the cache, and cache-only mode is on."
    if LLMError and isinstance(e, LLMError):
        return 502, f"The language model (via OpenRouter) did not answer properly. Try again in a minute. {EXAMPLES_NOTE}"
    if OpenAlexError and isinstance(e, OpenAlexError):
        return 502, f"The paper search (OpenAlex) did not answer properly. Try again in a minute. {EXAMPLES_NOTE}"
    return 500, f"The search failed ({type(e).__name__}). Try again in a minute. {EXAMPLES_NOTE}"


def live_call(fn):
    try:
        return fn()
    except Refused:
        raise
    except Exception as e:
        log.error("live call failed: %s: %s", type(e).__name__, scrub(str(e))[:500])
        status, msg = public_error(e)
        raise Refused(status, msg)


def do_aspects(body: dict, who: str) -> dict:
    require_live()
    project = clean_text(body.get("project"), MAX_PROJECT_CHARS, "project text")
    if not project:
        raise Refused(400, "Describe your project first: a few sentences are enough.")
    if not _aspect_slots.acquire(blocking=False):
        raise Refused(503, f"Several projects are being split right now. Try again in a few seconds. {EXAMPLES_NOTE}",
                      retry_after=10)
    try:
        check_llm_budget()
        ASPECTS.take(who)
        t0 = time.time()
        if Proxy.on():
            out = Proxy.call("POST", "/api/aspects", {"project": project}, client=who, timeout=150)
        else:
            out = live_call(lambda: Live.backend.api_aspects({"project": project}))
        log.info("aspects ok in %.1f s", time.time() - t0)
        Budget.llm_stale()
        return out
    finally:
        _aspect_slots.release()


def admit_run(body: dict, who: str) -> dict:
    """Every check that can refuse a run before it is queued; counts the run. Returns the body."""
    require_live()
    clean = clean_run_body(body)
    if not clean["project"] and not clean.get("aspects"):
        raise Refused(400, "Describe your project first: a few sentences are enough.")
    if not clean.get("use_cache_only"):
        check_openalex_budget()
    check_llm_budget()
    QUEUE.check()                                      # refuse a full queue before counting
    RUNS.take(who)
    return clean


def execute_run(clean: dict, gone: threading.Event | None = None, who: str = "") -> dict:
    """Wait for our turn, then run. Skips the run if the client left while it waited."""
    ahead = QUEUE.enter()
    t0 = time.time()
    try:
        if gone is not None and gone.is_set():
            raise Refused(499, "The client left before the run started.")
        if not clean.get("use_cache_only"):
            check_openalex_budget()                    # may have changed while waiting
        if Proxy.on():
            result = Proxy.call("POST", "/api/run", clean, client=who, timeout=600)
        else:
            result = live_call(lambda: Live.backend.api_run(clean))
    finally:
        QUEUE.leave()
        Budget.stale()
        Budget.llm_stale()
    st = result.get("stats") or {}
    log.info("run ok in %.1f s (waited behind %d), OpenAlex $%.4f in %s calls, %s LLM calls, "
             "OpenAlex daily budget left %s", time.time() - t0, ahead, st.get("cost_usd") or 0,
             st.get("network_calls"), st.get("llm_calls"), st.get("openalex_budget_left_usd"))
    return result


def do_author(q: str, who: str) -> list:
    require_live()
    q = clean_text(q, 120, "name")
    if len(q) < 2:
        raise Refused(400, "Type at least two letters.")
    check_openalex_budget()
    AUTHORS.take(who)
    if Proxy.on():
        return Proxy.call("GET", "/api/author?q=" + quote(q), client=who, timeout=40)
    return live_call(lambda: Live.backend.api_author(q))


def health() -> dict:
    live = Proxy.up if Proxy.on() else Live.on
    out = {"ok": True, "public": True, "live": live,
           "max_project_chars": MAX_PROJECT_CHARS,
           "runs": [r["name"] for r in run_index()]}
    if Proxy.on():
        if live:
            out["privacy_note"] = PRIVACY_NOTE
            out["limits"] = {"runs_per_hour_per_network": IP_RUNS_PER_HOUR,
                             "runs_per_day_per_network": IP_RUNS_PER_DAY,
                             "runs_per_day": DAILY_RUNS,
                             "runs_left_today": RUNS.left_today(),
                             "queue": QUEUE.length()}
        else:
            out["message"] = DOWN_MESSAGE
        return out
    if Live.on:
        out["privacy_note"] = PRIVACY_NOTE
        out["limits"] = {"runs_per_hour_per_network": IP_RUNS_PER_HOUR,
                         "runs_per_day_per_network": IP_RUNS_PER_DAY,
                         "runs_per_day": DAILY_RUNS,
                         "runs_left_today": RUNS.left_today(),
                         "queue": QUEUE.length()}
        out["llm_model"] = Live.llm.model
        left = None if ALLOW_PREPAID else Budget.left
        out["search_budget_ok"] = left is None or left >= OPENALEX_FLOOR_USD
    else:
        out["message"] = OFF_MESSAGE
    return out


# ---- HTTP -----------------------------------------------------------------------------------
_gz_cache: dict[tuple, bytes] = {}


class Handler(BaseHTTPRequestHandler):
    server_version = "ScholarFinder"
    sys_version = ""
    timeout = 60                                       # idle or slow clients do not hold a thread

    def log_message(self, fmt, *args):                 # path only: no query strings, no bodies
        pass

    def _log(self, status: int) -> None:
        who = hashlib.sha256(client_key(self).encode()).hexdigest()[:8]
        log.info("%s %s %s %s", self.command, urlparse(self.path).path[:120], status, who)

    def _send(self, status: int, data: bytes, ctype: str, extra: dict | None = None,
              cache: str = "no-store", gz_key: tuple | None = None) -> None:
        if len(data) > 1024 and "gzip" in (self.headers.get("Accept-Encoding") or ""):
            if gz_key and gz_key in _gz_cache:
                data = _gz_cache[gz_key]
            else:
                data = gzip.compress(data, 6)
                if gz_key:
                    _gz_cache[gz_key] = data
            extra = {**(extra or {}), "Content-Encoding": "gzip", "Vary": "Accept-Encoding"}
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)
        self._log(status)

    def _json(self, status: int, obj, extra: dict | None = None) -> None:
        self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8", extra)

    def _api(self, fn) -> None:
        try:
            self._json(200, fn())
        except Refused as e:
            extra = {"Retry-After": str(e.retry_after)} if e.retry_after else None
            self._json(e.status, {"error": scrub(str(e))}, extra)
        except Exception as e:                         # never echo exception text
            log.error("API error: %s: %s", type(e).__name__, scrub(str(e))[:500])
            self._json(500, {"error": "Something went wrong on the server. " + EXAMPLES_NOTE})

    def _body(self) -> dict:
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            raise Refused(400, "Bad Content-Length.")
        if n > MAX_BODY:
            raise Refused(413, "The request is too large.")
        raw = self.rfile.read(n) if n else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise Refused(400, "The request is not JSON.")
        if not isinstance(body, dict):
            raise Refused(400, "The request must be a JSON object.")
        return body

    def _run_streamed(self, who: str) -> None:
        """POST /api/run. Refusals answer at once with their status. An admitted run answers 200
        at once and then sends a space every HEARTBEAT_S seconds until the RunResult is ready
        (JSON allows leading whitespace), so no proxy closes the connection as idle while the
        run waits in the queue or works. A failure after that point arrives as
        {"error": ..., "status": ...} with HTTP 200."""
        try:
            clean = admit_run(self._body(), who)
        except Refused as e:
            extra = {"Retry-After": str(e.retry_after)} if e.retry_after else None
            self._json(e.status, {"error": scrub(str(e))}, extra)
            return
        except Exception as e:
            log.error("API error: %s: %s", type(e).__name__, scrub(str(e))[:500])
            self._json(500, {"error": "Something went wrong on the server. " + EXAMPLES_NOTE})
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Accel-Buffering", "no")
        self.send_header("Connection", "close")
        self.end_headers()
        stop, gone = threading.Event(), threading.Event()

        def beat():
            while not stop.wait(HEARTBEAT_S):
                try:
                    self.wfile.write(b" ")
                    self.wfile.flush()
                except OSError:
                    gone.set()
                    return
        t = threading.Thread(target=beat, daemon=True)
        t.start()
        try:
            payload = execute_run(clean, gone, who)
            status = 200
        except Refused as e:
            payload, status = {"error": scrub(str(e)), "status": e.status}, e.status
        except Exception as e:
            log.error("API error: %s: %s", type(e).__name__, scrub(str(e))[:500])
            payload, status = {"error": "Something went wrong on the server. " + EXAMPLES_NOTE,
                               "status": 500}, 500
        finally:
            stop.set()
            t.join()
        try:
            self.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
            self.wfile.flush()
        except OSError:
            gone.set()
        self.close_connection = True
        self._log(status if not gone.is_set() else 499)

    # ---- routes ----------------------------------------------------------------------------
    def _gate(self) -> bool:
        """On a worker, only the front (with the token) gets in; health says only "ok"."""
        if not Worker.token or token_ok(self):
            return True
        if urlparse(self.path).path.rstrip("/") == "/api/health" and self.command in ("GET", "HEAD"):
            self._json(200, {"ok": True})
        else:
            self._json(403, {"error": "forbidden"})
        return False

    def do_OPTIONS(self):                              # same-origin only: no CORS headers
        if not self._gate():
            return
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()
        self._log(204)

    def do_POST(self):
        if not self._gate():
            return
        path = urlparse(self.path).path.rstrip("/")
        who = client_key(self)
        if path == "/api/aspects":
            self._api(lambda: do_aspects(self._body(), who))
        elif path == "/api/run":
            self._run_streamed(who)
        else:
            self._json(404, {"error": "not found"})

    def do_GET(self):
        if not self._gate():
            return
        url = urlparse(self.path)
        path = url.path
        if path.startswith("/api/"):
            p = path.rstrip("/")
            if p == "/api/runs":
                self._api(run_index)
            elif p.startswith("/api/runs/"):
                name = unquote(p[len("/api/runs/"):]).removesuffix(".json")
                self._run_file(name)
            elif p == "/api/health":
                self._api(health)
            elif p == "/api/author":
                q = (parse_qs(url.query).get("q") or [""])[0]
                self._api(lambda: do_author(q, client_key(self)))
            else:
                self._json(404, {"error": "not found"})
            return
        if path.startswith("/runs/"):
            self._run_file(unquote(path[len("/runs/"):]).removesuffix(".json"))
        elif path == "/fixtures/sample_run.json":
            self._file(SAMPLE)
        else:
            self._static(path)

    do_HEAD = do_GET

    def _run_file(self, name: str) -> None:
        if name not in allowed_runs():
            self._json(404, {"error": f"no example run named {name[:80]!r}"})
            return
        self._file(RUNS_DIR / f"{name}.json")

    def _file(self, target: Path) -> None:
        try:
            data = target.read_bytes()
            mtime = target.stat().st_mtime
        except OSError:
            self._json(404, {"error": "not found"})
            return
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json",
                                                  "image/svg+xml"):
            ctype += "; charset=utf-8"
        self._send(200, data, ctype, cache="no-cache", gz_key=(str(target), mtime))

    def _static(self, path: str) -> None:
        rel = unquote(path).lstrip("/") or "index.html"
        root = WEB_DIR.resolve()
        target = (root / rel).resolve()
        try:
            target.relative_to(root)
        except ValueError:
            self._json(404, {"error": "not found"})
            return
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file() or any(part.startswith(".") for part in target.relative_to(root).parts):
            self._json(404, {"error": "not found"})
            return
        self._file(target)


def main() -> None:
    ap = argparse.ArgumentParser(description="Scholar finder, public copy")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT") or 8810))
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)   # httpx logs URLs, which carry keys
    mimetypes.add_type("application/javascript", ".js")
    mimetypes.add_type("text/css", ".css")
    worker_url = os.environ.get("WORKER_URL", "").strip().rstrip("/")
    if worker_url:                                     # front: forward live calls, hold no keys
        token = os.environ.get("WORKER_TOKEN", "").strip()
        if os.environ.get("PUBLIC_MODE", "").strip() != "1":
            Live.reason = "PUBLIC_MODE is not 1"
        elif os.environ.get("LIVE_RUNS", "").strip() == "0":
            Live.reason = "LIVE_RUNS=0"
        elif not token:
            Live.reason = "WORKER_URL is set but WORKER_TOKEN is not"
        else:
            Proxy.url, Proxy.token = worker_url, token
            Live.reason = f"front: live calls go to the worker at {urlparse(worker_url).netloc}"
            threading.Thread(target=Proxy.watch, daemon=True).start()
    else:
        enable_live()                                  # loads .env when the pipeline is here
        Worker.token = os.environ.get("WORKER_TOKEN", "").strip()
        if Worker.token:
            Live.reason += "; worker: every request needs the front's token"
    runs = run_index()
    log.info("examples: %s", ", ".join(r["name"] for r in runs) or "none")
    log.info("live runs: %s", "via the worker" if Proxy.on() else "on" if Live.on else "off")
    log.info("mode: %s", Live.reason)
    if Proxy.on():
        log.info("limits: project %d chars; per network %d/h and %d/day; %d runs/day; "
                 "%d waiting at most", MAX_PROJECT_CHARS, IP_RUNS_PER_HOUR, IP_RUNS_PER_DAY,
                 DAILY_RUNS, MAX_WAITING)
    if Live.on:
        log.info("limits: project %d chars; per network %d/h and %d/day; %d runs/day; "
                 "%d waiting at most; OpenAlex floor $%.2f%s; OpenRouter $%.2f/day",
                 MAX_PROJECT_CHARS, IP_RUNS_PER_HOUR, IP_RUNS_PER_DAY, DAILY_RUNS, MAX_WAITING,
                 OPENALEX_FLOOR_USD, " (prepaid allowed)" if ALLOW_PREPAID else "", DAILY_LLM_USD)
        left = Budget.probe(0)
        log.info("OpenAlex daily budget left: %s; prepaid left: %s", left, Budget.prepaid)
        Budget.llm_spent_today(0)
        log.info("OpenRouter key spend today so far: $%.2f (the cap counts from here)",
                 Budget.llm_total or 0)
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    srv.daemon_threads = True
    print(f"Scholar finder (public copy) on http://{args.host}:{args.port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()

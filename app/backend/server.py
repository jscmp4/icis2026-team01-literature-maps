"""HTTP server for Scholar finder: the web app plus the JSON API in app/CONTRACT.md.

    python -m app.backend.server                 # http://127.0.0.1:8800
    python -m app.backend.server --port 8800 --host 127.0.0.1

Static files: / -> app/web/, /runs/ -> app/runs/, /fixtures/ -> app/fixtures/ (so the web
app's `?run=../runs/demo.json` works the same from disk and from the server).

API (all JSON):
    POST /api/aspects      {"project"}                      -> {"aspects": [...]}
    POST /api/run          RunRequest (+ optional "save": name) -> RunResult
    GET  /api/runs                                          -> [{"name","project","created"}]
    GET  /api/runs/<name>                                   -> RunResult
    GET  /api/author?q=<name or ORCID>                      -> [{"id","name","institution","works_count"}]
    GET  /api/health                                        -> backend status (no keys)
Runs are served one at a time (a lock), so OpenAlex pacing and the embedder stay simple.
"""
from __future__ import annotations

import argparse
import json
import logging
import mimetypes
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from . import config
from . import pipeline as P
from .llm import default_llm
from .openalex import BudgetError, CacheMiss, OpenAlex, scrub, short_id

log = logging.getLogger("scholar.server")
# httpx logs full request URLs at INFO, and those carry the OpenAlex api_key: keep it quiet.
logging.getLogger("httpx").setLevel(logging.WARNING)

STATIC_ROOTS = {"/runs/": config.RUNS_DIR, "/fixtures/": config.REPO_ROOT / "app" / "fixtures"}
MAX_BODY = 200_000

_run_lock = threading.Lock()
_oa: OpenAlex | None = None
_oa_lock = threading.Lock()


def shared_oa() -> OpenAlex:
    global _oa
    with _oa_lock:
        if _oa is None:
            _oa = OpenAlex()
        return _oa


class ApiError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def api_aspects(body: dict) -> dict:
    project = str(body.get("project") or "").strip()
    if not project:
        raise ApiError(400, "project text is empty")
    return {"aspects": P.split_aspects(project)}


def api_run(body: dict) -> dict:
    project = str(body.get("project") or "").strip()
    aspects = body.get("aspects") or None
    if not project and not aspects:
        raise ApiError(400, "send a project text or a list of aspects")
    if aspects is not None and (not isinstance(aspects, list) or not all(
            isinstance(a, dict) and (a.get("query") or a.get("label")) for a in aspects)):
        raise ApiError(400, "aspects must be a list of {id, label, query}")
    if aspects is not None and not 1 <= len(aspects) <= 6:
        raise ApiError(400, "send 1 to 6 aspects")
    subs = [short_id(a) for a in (body.get("submitting_authors") or []) if a]
    chair = short_id(body["chair"]) if body.get("chair") else None
    oa = OpenAlex(offline=True) if body.get("use_cache_only") else shared_oa()
    with _run_lock:
        try:
            result = P.run(project, aspects=aspects, submitting_authors=subs, chair=chair, oa=oa,
                           name=body.get("save") or "run")
        except CacheMiss as e:
            raise ApiError(409, f"use_cache_only: this run needs data that is not cached ({e})")
        except BudgetError as e:
            raise ApiError(429, str(e))
        finally:
            if oa is not _oa:
                oa.close()
    if body.get("save"):
        P.save_run(result, str(body["save"]))
    return result


def api_author(q: str) -> list[dict]:
    q = (q or "").strip()
    if len(q) < 2:
        raise ApiError(400, "q is too short")
    out = []
    for a in shared_oa().find_author(q):
        insts = a.get("last_known_institutions") or []
        out.append({"id": short_id(a.get("id")), "name": a.get("display_name"),
                    "institution": insts[0].get("display_name") if insts else None,
                    "works_count": a.get("works_count")})
    return out


def api_health() -> dict:
    llm = default_llm()
    return {"ok": True, **llm.info(), "openalex_key": bool(config.OPENALEX_API_KEY),
            "anthropic_key": bool(config.ANTHROPIC_API_KEY),
            "runs": [r["name"] for r in P.list_runs()]}


class Handler(BaseHTTPRequestHandler):
    server_version = "ScholarFinder/1"

    # ---- plumbing ------------------------------------------------------------------------
    def log_message(self, fmt, *args):            # no query strings in the log
        log.info("%s %s", self.command, urlparse(self.path).path)

    def _send(self, status: int, data: bytes, ctype: str, cache: bool = False) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache" if cache else "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _json(self, status: int, obj) -> None:
        self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8")

    def _body(self) -> dict:
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_BODY:
            raise ApiError(413, "request body too large")
        raw = self.rfile.read(n) if n else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ApiError(400, "body is not JSON")
        if not isinstance(body, dict):
            raise ApiError(400, "body must be a JSON object")
        return body

    def _api(self, fn) -> None:
        try:
            self._json(200, fn())
        except ApiError as e:
            self._json(e.status, {"error": scrub(str(e))})
        except Exception as e:                      # keep the server up; say what failed
            log.error("API error: %s\n%s", scrub(str(e)), scrub(traceback.format_exc()))
            self._json(500, {"error": scrub(f"{type(e).__name__}: {e}")})

    # ---- routes --------------------------------------------------------------------------
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")
        if path == "/api/aspects":
            self._api(lambda: api_aspects(self._body()))
        elif path == "/api/run":
            self._api(lambda: api_run(self._body()))
        else:
            self._json(404, {"error": "not found"})

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path
        if path.startswith("/api/"):
            qs = parse_qs(url.query)
            if path.rstrip("/") == "/api/runs":
                self._api(P.list_runs)
            elif path.startswith("/api/runs/"):
                name = unquote(path[len("/api/runs/"):]).removesuffix(".json")

                def get():
                    r = P.load_run(name)
                    if r is None:
                        raise ApiError(404, f"no saved run {name!r}")
                    return r
                self._api(get)
            elif path.rstrip("/") == "/api/author":
                self._api(lambda: api_author((qs.get("q") or [""])[0]))
            elif path.rstrip("/") == "/api/health":
                self._api(api_health)
            else:
                self._json(404, {"error": "not found"})
            return
        self._static(path)

    do_HEAD = do_GET

    def _static(self, path: str) -> None:
        root, rel = config.WEB_DIR, unquote(path)
        for prefix, folder in STATIC_ROOTS.items():
            if rel.startswith(prefix):
                root, rel = folder, rel[len(prefix):]
                break
        rel = rel.lstrip("/") or "index.html"
        target = (root / rel).resolve()
        try:
            target.relative_to(root.resolve())
        except ValueError:
            self._json(403, {"error": "forbidden"})
            return
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            self._json(404, {"error": f"not found: {path}"})
            return
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"
        self._send(200, target.read_bytes(), ctype, cache=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Scholar finder server")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8800)
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    mimetypes.add_type("application/javascript", ".js")
    mimetypes.add_type("application/javascript", ".mjs")
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Scholar finder on http://{args.host}:{args.port}  (web: {config.WEB_DIR})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()

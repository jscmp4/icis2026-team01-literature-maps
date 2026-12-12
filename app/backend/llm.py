"""Swappable LLM backend for the aspect split and the "why" lines.

Three backends, same model (claude-opus-5-5 unless SCHOLAR_LLM_MODEL says otherwise):
- "anthropic": the Anthropic Python SDK. Used when ANTHROPIC_API_KEY is set.
- "openrouter": OpenRouter's chat-completions API (model slug anthropic/claude-opus-5.5).
  Used when OPENROUTER_API_KEY is set and there is no Anthropic key.
- "claude-cli": the `claude` command in print mode (Claude Code), when no key is set. Runs
  with no tools, no MCP servers and no settings, from an empty folder, so the only context is
  our system prompt and input.
Force one with LLM_BACKEND=anthropic|openrouter|claude-cli. SCHOLAR_LLM_MODEL takes an
Anthropic model id (claude-sonnet-5-5) or an OpenRouter slug (anthropic/claude-sonnet-5.5).

Temperature: the current Claude models reject sampling parameters (temperature, top_p,
top_k), so none is sent. Reruns are made repeatable instead by caching every answer as a file
under data/cache/llm/, keyed by model + system prompt + input: the same project always gets
the same aspects, and a rerun costs nothing. The key uses the canonical model id, so an answer
cached through one backend is reused by the others.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import httpx

from . import config

DEFAULT_MODEL = "claude-opus-5-5"
DEFAULT_EFFORT = "low"   # short structured outputs; low effort keeps latency down
PROMPTS_DIR = config.REPO_ROOT / "prompts"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def canonical_model(model: str) -> str:
    """'anthropic/claude-opus-5.5' -> 'claude-opus-5-5'; Anthropic ids pass through."""
    m = model.split("/", 1)[1] if "/" in model else model
    return m.split(":", 1)[0].replace(".", "-")


def openrouter_slug(model: str) -> str:
    """'claude-opus-5-5' -> 'anthropic/claude-opus-5.5'; slugs pass through."""
    if "/" in model:
        return model
    return "anthropic/" + re.sub(r"-(\d+)-(\d+)$", r"-\1.\2", model)


class LLMError(RuntimeError):
    pass


def openrouter_cost(usage: dict) -> float:
    """USD one OpenRouter call cost, from its `usage` block. With BYOK (the request runs on the
    user's own Anthropic key) `cost` is only OpenRouter's fee, often 0, and the model's price is
    billed by the provider: it is in cost_details.upstream_inference_cost (measured 12 Dec)."""
    cost = float(usage.get("cost") or 0)
    if usage.get("is_byok"):
        cost += float((usage.get("cost_details") or {}).get("upstream_inference_cost") or 0)
    return cost


def load_prompt(name: str) -> str:
    """System prompt text between the <!-- SYSTEM --> markers of prompts/<name>.md."""
    text = (PROMPTS_DIR / f"{name}.md").read_text(encoding="utf-8")
    m = re.search(r"<!-- SYSTEM -->\s*(.*?)\s*<!-- /SYSTEM -->", text, re.S)
    if not m:
        raise LLMError(f"prompts/{name}.md has no SYSTEM block")
    return m.group(1).strip()


def parse_json(text: str) -> dict:
    """First JSON object in the reply (tolerates code fences or stray words around it)."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start >= 0 and end > start:
            return json.loads(text[start:end + 1])
        raise


class LLM:
    def __init__(self, model: str | None = None, backend: str | None = None,
                 effort: str = DEFAULT_EFFORT, cache_dir: Path | None = None,
                 use_cache: bool = True):
        requested = model or os.environ.get("SCHOLAR_LLM_MODEL") or DEFAULT_MODEL
        self.model = canonical_model(requested)      # recorded in settings.llm_model
        self._requested = requested
        self.backend = backend or os.environ.get("LLM_BACKEND") or (
            "anthropic" if config.env("ANTHROPIC_API_KEY") else
            "openrouter" if config.env("OPENROUTER_API_KEY") else "claude-cli")
        self.effort = effort
        self.cache_dir = Path(cache_dir or config.CACHE_DIR / "llm")
        self.use_cache = use_cache
        self.calls = 0
        self.cache_hits = 0
        self.cost_usd = 0.0          # only what the backend reports (CLI: list price)
        self.backends_used: Counter = Counter()   # backend that produced each answer used
        self._lock = threading.Lock()
        self._client = None

    def info(self) -> dict:
        backend = self.backend
        if backend == "openrouter":
            backend = f"openrouter ({openrouter_slug(self._requested)})"
        return {"llm_model": self.model, "llm_backend": backend, "llm_effort": self.effort,
                "temperature": None}

    # ---- public ----------------------------------------------------------------------
    def complete(self, system: str, user: str, max_tokens: int = 4000) -> str:
        key = hashlib.sha1(json.dumps([self.model, self.effort, system, user, max_tokens],
                                      ensure_ascii=False).encode("utf-8")).hexdigest()
        cp = self.cache_dir / key[:2] / f"{key}.json"
        if self.use_cache and cp.exists():
            rec = json.loads(cp.read_text(encoding="utf-8"))
            with self._lock:
                self.cache_hits += 1
                self.backends_used[rec.get("backend") or "unknown"] += 1
            return rec["text"]
        if self.backend == "anthropic":
            text, cost = self._anthropic(system, user, max_tokens)
        elif self.backend == "openrouter":
            text, cost = self._openrouter(system, user, max_tokens)
        elif self.backend == "claude-cli":
            text, cost = self._claude_cli(system, user)
        else:
            raise LLMError(f"unknown LLM backend {self.backend!r}")
        with self._lock:
            self.calls += 1
            self.cost_usd += cost
            self.backends_used[self.backend] += 1
        cp.parent.mkdir(parents=True, exist_ok=True)
        tmp = cp.with_suffix(f".{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps({
            "model": self.model, "backend": self.backend, "effort": self.effort,
            "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "system": system, "user": user, "text": text}, ensure_ascii=False), encoding="utf-8")
        tmp.replace(cp)
        return text

    def complete_json(self, system: str, user: str, max_tokens: int = 4000) -> dict:
        text = self.complete(system, user, max_tokens)
        try:
            return parse_json(text)
        except (json.JSONDecodeError, ValueError) as e:
            raise LLMError(f"LLM did not return JSON: {text[:300]!r}") from e

    # ---- backends --------------------------------------------------------------------
    def _anthropic(self, system: str, user: str, max_tokens: int) -> tuple[str, float]:
        import anthropic
        if self._client is None:
            self._client = anthropic.Anthropic()
        # Server-side fallback: if a safety classifier declines, the API retries on a
        # fallback model it picks by refusal category (beta).
        resp = self._client.beta.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
            output_config={"effort": self.effort},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        if resp.stop_reason == "refusal":
            raise LLMError(f"model declined the request: {getattr(resp, 'stop_details', None)}")
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        if resp.stop_reason == "max_tokens":
            raise LLMError("LLM answer was cut off at max_tokens")
        return text, 0.0

    def _openrouter(self, system: str, user: str, max_tokens: int) -> tuple[str, float]:
        key = config.env("OPENROUTER_API_KEY")
        if not key:
            raise LLMError("LLM_BACKEND=openrouter but OPENROUTER_API_KEY is not set")
        body = {
            "model": openrouter_slug(self._requested),
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "max_tokens": max_tokens,
            "reasoning": {"effort": self.effort},
            "usage": {"include": True},
        }
        for attempt in range(3):
            try:
                r = httpx.post(OPENROUTER_URL, json=body, timeout=180,
                               headers={"Authorization": f"Bearer {key}",
                                        "X-Title": "ICIS 2026 Scholar finder"})
            except httpx.TransportError as e:
                if attempt == 2:
                    raise LLMError(f"OpenRouter not reachable: {type(e).__name__}") from None
                continue
            if r.status_code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            if r.status_code != 200:
                raise LLMError(f"OpenRouter HTTP {r.status_code}: {r.text[:300]}")
            d = r.json()
            if d.get("error"):
                raise LLMError(f"OpenRouter error: {str(d['error'])[:300]}")
            choice = (d.get("choices") or [{}])[0]
            if choice.get("finish_reason") == "length":
                raise LLMError("LLM answer was cut off at max_tokens")
            text = (choice.get("message") or {}).get("content") or ""
            return text, openrouter_cost(d.get("usage") or {})
        raise LLMError("OpenRouter kept failing")

    def _claude_cli(self, system: str, user: str) -> tuple[str, float]:
        exe = shutil.which("claude")
        if not exe:
            raise LLMError("no ANTHROPIC_API_KEY and no `claude` CLI on PATH")
        cmd = [exe, "-p", "--model", self.model, "--output-format", "json",
               "--no-session-persistence", "--system-prompt", system, "--tools", "",
               "--effort", self.effort, "--strict-mcp-config", "--mcp-config",
               '{"mcpServers":{}}', "--setting-sources", "",
               "--exclude-dynamic-system-prompt-sections"]
        with tempfile.TemporaryDirectory(prefix="scholar-llm-") as cwd:
            r = subprocess.run(cmd, input=user, capture_output=True, text=True,
                               encoding="utf-8", cwd=cwd, timeout=300)
        if r.returncode != 0 and not r.stdout.strip():
            raise LLMError(f"claude CLI failed ({r.returncode}): {r.stderr[:500]}")
        try:
            d = json.loads(r.stdout)
        except json.JSONDecodeError as e:
            raise LLMError(f"claude CLI gave no JSON: {r.stdout[:300]!r}") from e
        if d.get("is_error"):
            raise LLMError(f"claude CLI error: {str(d.get('result'))[:500]}")
        used = list((d.get("modelUsage") or {}).keys())
        if used and self.model not in used:
            raise LLMError(f"claude CLI used {used}, not {self.model}")
        return d.get("result") or "", float(d.get("total_cost_usd") or 0)


_default: LLM | None = None


def default_llm() -> LLM:
    global _default
    if _default is None:
        _default = LLM()
    return _default

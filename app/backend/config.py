"""Paths and keys. Keys come from the environment or from `.env` at the repo root, never from code."""
from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = REPO_ROOT / "data" / "cache"
RUNS_DIR = REPO_ROOT / "app" / "runs"
WEB_DIR = REPO_ROOT / "app" / "web"


def _load_dotenv(path: Path) -> None:
    """Minimal .env reader: KEY=value lines; the real environment wins."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key and value and not os.environ.get(key):
            os.environ[key] = value


_load_dotenv(REPO_ROOT / ".env")


def env(name: str) -> str | None:
    value = os.environ.get(name, "").strip()
    return value or None


OPENALEX_API_KEY = env("OPENALEX_API_KEY")
ANTHROPIC_API_KEY = env("ANTHROPIC_API_KEY")

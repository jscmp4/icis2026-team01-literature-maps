"""Does the live demo step replay from the cache, and does it match the saved runs?

    python -m demo.replay_check

Calls the server's own handlers (app/backend/server.py: api_aspects, api_run) the way the web
page does, with use_cache_only, so no network call and no LLM call can happen. Step 1: paste the
story project (demo/story_project.txt) -> aspects -> run; compare with app/runs/showcase_story.json.
Step 2: edit aspect a4 as in demo/script.md -> run again; compare with showcase_story_edit.json.
"""
from __future__ import annotations

import json
import logging
import sys
import time
from pathlib import Path

from app.backend import server

logging.getLogger("httpx").setLevel(logging.WARNING)

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "app" / "runs"
PROJECT = (ROOT / "demo" / "story_project.txt").read_text(encoding="utf-8").strip()
EDIT = {"id": "a4", "label": "Human-AI Collaboration at Work",
        "query": ("We study how employees and managers work with AI advisors in organizations, and how "
                  "AI augmentation changes their professional judgment, expertise and decision quality.")}


def as_sent(aspects: list[dict]) -> list[dict]:
    """What the page sends: ids a1.., label and query trimmed."""
    return [{"id": f"a{i + 1}", "label": (a.get("label") or "").strip(), "query": (a.get("query") or "").strip()}
            for i, a in enumerate(aspects)]


def compare(run: dict, saved: dict) -> list[str]:
    diffs = []
    if [a["label"] for a in run["aspects"]] != [a["label"] for a in saved["aspects"]]:
        diffs.append("aspect labels differ")
    for a in saved["top"]:
        if run["top"].get(a) != saved["top"][a]:
            diffs.append(f"top[{a}] differs")
    if run["top_overall"] != saved["top_overall"]:
        diffs.append("top_overall differs")
    for t in saved["teams"]:
        if run["teams"].get(t, {}).get("members") != saved["teams"][t].get("members"):
            diffs.append(f"team {t} differs")
    why_run = {p["id"]: p.get("why") for p in run["people"]}
    why_saved = {p["id"]: p.get("why") for p in saved["people"]}
    if why_run != why_saved:
        diffs.append(f"why lines differ for {sum(1 for k in why_saved if why_run.get(k) != why_saved[k])} people")
    return diffs


def step(label: str, body: dict, saved_name: str) -> bool:
    t = time.monotonic()
    try:
        run = server.api_run(dict(body, use_cache_only=True))
    except Exception as e:
        print(f"{label}: FAILED ({type(e).__name__}: {str(e)[:200]})")
        return False
    secs = time.monotonic() - t
    saved = json.loads((RUNS / saved_name).read_text(encoding="utf-8"))
    diffs = compare(run, saved)
    st = run["stats"]
    print(f"{label}: {secs:.1f} s, network calls {st.get('network_calls')}, LLM calls {st.get('llm_calls')}, "
          f"saved run's pipeline {saved['settings'].get('pipeline_version')}, live {run['settings'].get('pipeline_version')}"
          f" -> {'identical to ' + saved_name if not diffs else 'DIFFERS from ' + saved_name + ': ' + '; '.join(diffs)}")
    return not diffs


def main() -> int:
    try:
        aspects = server.api_aspects({"project": PROJECT})["aspects"]
    except Exception as e:
        print(f"aspects: FAILED ({type(e).__name__}: {str(e)[:200]})")
        return 1
    sent = as_sent(aspects)
    ok1 = step("1 paste and run", {"project": PROJECT, "aspects": sent}, "showcase_story.json")
    edited = [dict(a, **EDIT) if a["id"] == "a4" else a for a in sent]
    ok2 = step("2 edit a4, run again", {"project": PROJECT, "aspects": edited}, "showcase_story_edit.json")
    return 0 if ok1 and ok2 else 1


if __name__ == "__main__":
    sys.exit(main())

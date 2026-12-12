"""Remake every showcase run on the current pipeline, in one go, then check the live replay.

    python -m demo.remake_all [--chair A5084449778] [--skip-hidden]

Order: the four first-set runs (proof, reviewer, story, story_edit), the 21 hidden-author runs of
the second set (scored again into demo/people_results.json), the area and chair runs for all seven
people, then demo.replay_check. Stops if app/backend/pipeline.py changes while it runs, because the
runs would then mix two versions. Hidden-author finds still need the G4 and identity check by hand
before `python -m demo.people_runs save-hidden <work_id> --slug <person>_hidden`.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIPELINE = ROOT / "app" / "backend" / "pipeline.py"
STORY = "demo/story_project.txt"
EDIT_Q = ("We study how employees and managers work with AI advisors in organizations, and how AI "
          "augmentation changes their professional judgment, expertise and decision quality.")
PEOPLE = ["abbasi", "siau", "yoo", "lindberg", "islind", "huang", "nickerson"]


def sha() -> str:
    return hashlib.sha1(PIPELINE.read_bytes()).hexdigest()[:10]


def version() -> str:
    for line in PIPELINE.read_text(encoding="utf-8").splitlines():
        if line.startswith("PIPELINE_VERSION"):
            return line.split("=", 1)[1].split("#")[0].strip().strip('"')
    return "?"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chair", default="A5084449778", help="chair for the reviewer case (default Jeff Nickerson)")
    ap.add_argument("--skip-hidden", action="store_true")
    a = ap.parse_args()
    start = sha()
    print(f"pipeline {version()} sha {start}", flush=True)
    steps = [
        ["demo.make_showcase", "proof", "W4413478137", "--slug", "proof"],
        ["demo.make_showcase", "reviewer", "W4413478137", "--slug", "reviewer", "--chair", a.chair],
        ["demo.make_showcase", "story", "--project-file", STORY, "--slug", "story"],
        ["demo.make_showcase", "edit", "--project-file", STORY, "--slug", "story_edit", "--aspect", "a4",
         "--label", "Human-AI Collaboration at Work", "--query", EDIT_Q],
    ]
    if not a.skip_hidden:
        steps.append(["demo.people_runs", "hidden", "--redo"])
    for p in PEOPLE:
        steps.append(["demo.people_runs", "area", p, "--save"])
        steps.append(["demo.people_runs", "chair", p, "--save"])
    steps.append(["demo.replay_check"])
    failed = []
    for s in steps:
        if sha() != start:
            print(f"STOP: pipeline.py changed during the remake ({start} -> {sha()})")
            return 2
        t = time.monotonic()
        print(f"\n##### {' '.join(s)}", flush=True)
        r = subprocess.run([sys.executable, "-m", *s], cwd=ROOT)
        print(f"##### exit {r.returncode}, {time.monotonic() - t:.0f} s", flush=True)
        if r.returncode:
            failed.append(" ".join(s))
    print(f"\npipeline {version()} sha {sha()}; failed steps: {failed or 'none'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

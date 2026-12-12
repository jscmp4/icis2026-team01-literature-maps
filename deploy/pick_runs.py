"""Build step: copy only the runs named in public_runs.txt into the image, and check them.

    python pick_runs.py public_runs.txt <runs folder> <out folder>
Fails the build if a listed run is missing, is not a RunResult, or has a bad name.
"""
import json
import re
import shutil
import sys
from pathlib import Path

allow, src, dst = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
dst.mkdir(parents=True, exist_ok=True)
names = [l.split("#", 1)[0].strip() for l in allow.read_text(encoding="utf-8").splitlines()]
names = [n for n in names if n]
if not names:
    sys.exit("public_runs.txt lists no runs")
for name in names:
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", name):
        sys.exit(f"bad run name: {name!r}")
    f = src / f"{name}.json"
    if not f.is_file():
        sys.exit(f"listed run not found: {f}")
    d = json.loads(f.read_text(encoding="utf-8"))
    if d.get("schema") != "runresult/1" or not isinstance(d.get("people"), list):
        sys.exit(f"not a RunResult: {f}")
    shutil.copyfile(f, dst / f.name)
    print(f"public run: {name} ({len(d['people'])} people, created {d.get('created')})")

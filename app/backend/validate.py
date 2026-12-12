"""Check a RunResult against app/CONTRACT.md.

    python -m app.backend.validate app/runs/demo.json      # prints problems, exit 1 if any
    from app.backend.validate import check_run; problems = check_run(result)
"""
from __future__ import annotations

import json
import re
import sys

ID_A = re.compile(r"^A\d+$")
ID_W = re.compile(r"^W\d+$")
TOP_KEYS = ["schema", "sample", "name", "created", "project", "settings", "stats", "aspects",
            "people", "top", "top_overall", "teams", "circles", "coauthor_edges", "context",
            "paths"]
PERSON_KEYS = ["id", "name", "orcid", "institution", "openalex_url", "fit", "fit_best",
               "aspects_covered", "band", "seniority", "circle", "conflict", "why", "evidence"]
FORBIDDEN = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")   # e-mail addresses must never appear


def check_run(r: dict) -> list[str]:
    bad: list[str] = []
    for k in TOP_KEYS:
        if k not in r:
            bad.append(f"missing top-level key {k!r}")
    if bad:
        return bad
    if r["schema"] != "runresult/1":
        bad.append("schema is not runresult/1")
    for k in ("recent_years", "papers_per_aspect", "evidence_per_person", "band_cutoffs",
              "llm_model"):
        if k not in r["settings"]:
            bad.append(f"settings.{k} missing")
    for k in ("searches", "papers_read", "people_scored", "cost_usd", "seconds",
              "openalex_date", "from_cache"):
        if k not in r["stats"]:
            bad.append(f"stats.{k} missing")

    aspect_ids = [a.get("id") for a in r["aspects"]]
    if not 1 <= len(aspect_ids) <= 6:
        bad.append(f"{len(aspect_ids)} aspects (contract: 3 to 6)")
    for a in r["aspects"]:
        for k in ("id", "label", "query", "papers_found", "n_close", "thin", "searched"):
            if k not in a:
                bad.append(f"aspect {a.get('id')} missing {k}")
    people = {p.get("id"): p for p in r["people"]}
    if len(people) != len(r["people"]):
        bad.append("duplicate ids in people")
    for pid, p in people.items():
        if not ID_A.match(str(pid)):
            bad.append(f"person id {pid!r} is not a short A-id")
        for k in PERSON_KEYS:
            if k not in p:
                bad.append(f"person {pid} missing {k}")
        for a, f in (p.get("fit") or {}).items():
            if a not in aspect_ids:
                bad.append(f"person {pid} fit on unknown aspect {a}")
            if not (isinstance(f, (int, float)) and 0 <= f <= 1):
                bad.append(f"person {pid} fit {a}={f} not in 0..1")
        if p.get("band") not in (None, "early", "mid", "senior"):
            bad.append(f"person {pid} band {p.get('band')!r}")
        if p.get("band") is not None and not p.get("seniority"):
            bad.append(f"person {pid} has a band but no seniority evidence")
        ev = p.get("evidence") or []
        if len(ev) > 3:
            bad.append(f"person {pid} has {len(ev)} evidence papers (max 3)")
        for e in ev:
            if e.get("aspect") not in aspect_ids:
                bad.append(f"person {pid} evidence tagged with unknown aspect {e.get('aspect')}")
            if e.get("work_id") and not ID_W.match(str(e["work_id"])):
                bad.append(f"person {pid} evidence work id {e.get('work_id')!r}")
        if p.get("fit") and not ev:
            bad.append(f"person {pid} is close on an aspect but has no evidence")

    def known(pid, where):
        if pid not in people:
            bad.append(f"{where} mentions {pid}, who is not in people")

    for a, ids in r["top"].items():
        if a not in aspect_ids:
            bad.append(f"top has unknown aspect {a}")
            continue
        if len(ids) > 10:
            bad.append(f"top[{a}] has {len(ids)} people (max 10)")
        fits = []
        for pid in ids:
            known(pid, f"top[{a}]")
            fits.append((people.get(pid) or {}).get("fit", {}).get(a, -1))
        if fits != sorted(fits, reverse=True):
            bad.append(f"top[{a}] is not ordered by fit")
    if len(r["top_overall"]) > 20:
        bad.append("top_overall has more than 20 people")
    for pid in r["top_overall"]:
        known(pid, "top_overall")

    for role in ("supervisor", "reviewer", "collaborator"):
        t = r["teams"].get(role)
        if not t:
            bad.append(f"teams.{role} missing")
            continue
        for pid in t["members"]:
            known(pid, f"teams.{role}")
            p = people.get(pid) or {}
            if role == "supervisor" and p.get("band") == "early":
                bad.append(f"supervisor team has early-career {pid}")
            if role == "reviewer" and p.get("conflict"):
                bad.append(f"reviewer team has {pid} with a conflict")
        for a, pid in t["covers"].items():
            if pid not in t["members"]:
                bad.append(f"teams.{role}.covers[{a}] is not a member")
        for a in aspect_ids:
            if a not in t["covers"] and a not in t["missing"]:
                bad.append(f"teams.{role}: aspect {a} neither covered nor missing")
        if role == "reviewer":
            if not 3 <= len(t["members"]) <= 5 and len(people) >= 3:
                bad.append(f"reviewer team has {len(t['members'])} members (3 to 5)")
            if "early_pick" not in t:
                bad.append("reviewer team has no early_pick key")
            elif t["early_pick"] and t["early_pick"] not in t["members"]:
                bad.append("reviewer early_pick is not a member")

    for c in r["circles"]:
        for pid in c["members"]:
            known(pid, f"circle {c['id']}")
    for e in r["coauthor_edges"]:
        if len(e) != 3:
            bad.append(f"coauthor edge {e} is not [a, b, n]")
    for pid, path in r["paths"].items():
        known(pid, "paths")
        for v in path.get("via", []):
            known(v["id"], f"paths[{pid}].via")
        for k in ("alternates_same_circle", "alternates_other_circle"):
            for q in path.get(k, []):
                known(q, f"paths[{pid}].{k}")
    if FORBIDDEN.search(json.dumps(r, ensure_ascii=False)):
        bad.append("something that looks like an e-mail address is in the result")
    return bad


if __name__ == "__main__":
    problems = []
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            ps = check_run(json.load(f))
        print(f"{path}: {'OK' if not ps else str(len(ps)) + ' problem(s)'}")
        for p in ps:
            print("  -", p)
        problems += ps
    sys.exit(1 if problems else 0)

"""Resolve the people at the event to OpenAlex author ids, and show what each candidate id holds.

    python -m demo.people_check                 # all people, writes demo/people_raw.json
    python -m demo.people_check --only Abbasi

For every name we search OpenAlex authors (a few spellings), keep candidates whose name matches,
and list each candidate's works since 2015: count, years, venues, institutions printed on those
works, and which of the titles we already know (from the profile file, 03_SOTA.../02_...md)
appear. The choice of id is made by hand from this output and recorded in demo/people.md.
Costs about $0.001 per name search plus $0.0001 per works page; everything is cached.
"""
from __future__ import annotations

import argparse
import json
import logging
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

from app.backend.openalex import OpenAlex, short_id

logging.getLogger("httpx").setLevel(logging.WARNING)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "demo" / "people_raw.json"

# name, search strings, expected institution words, titles known from the profile file
PEOPLE = [
    ("Ahmed Abbasi", ["Ahmed Abbasi"], ["notre dame", "virginia", "arizona"],
     ["From Lexicons to Large Language Models", "Pathways for Design Research on Artificial Intelligence",
      "Should Fairness be a Metric or a Model", "Getting Personal: A Deep Learning Artifact",
      "Constructing a Psychometric Testbed for Fair Natural Language Processing"]),
    ("Keng Leng Siau", ["Keng Siau", "Keng Leng Siau", "Keng L. Siau"],
     ["singapore management", "city university of hong kong", "missouri"],
     ["Generative Artificial Intelligence in Business Higher Education",
      "Human-Centered Interaction in Virtual Worlds", "Societal Impacts of AI",
      "Generative AI and ChatGPT: Applications, Challenges, and AI-Human Collaboration",
      "Artificial Intelligence (AI) Ethics: Ethics of AI and Ethical AI",
      "Seven HCI Grand Challenges Revisited"]),
    ("Youngjin Yoo", ["Youngjin Yoo"], ["london school of economics", "case western", "temple", "warwick"],
     ["The Next Frontiers of Digital Innovation Research",
      "Orchestrating Human-Machine Designer Ensembles",
      "The Unknowability of Autonomous Tools",
      "The New Organizing Logic of Digital Innovation"]),
    ("Aron Lindberg", ["Aron Lindberg"], ["stevens", "case western", "umeå", "new york university"],
     ["Discursive Modulation in Open Source Software",
      "The Entrainment of Task Allocation and Release Cycles",
      "How Information Contributed After an Idea Shapes New High-Quality Ideas",
      "Developing Theory Through Human and Machine Pattern Recognition",
      "The Perils and Promises of Big Data Research in Information Systems",
      "The Unknowability of Autonomous Tools"]),
    ("Anna Sigridur Islind", ["Anna Sigríður Islind", "Anna Sigridur Islind", "Anna Islind"],
     ["reykjavik", "university west", "chalmers", "gothenburg"],
     ["Data Work in Healthcare", "Shift in translations",
      "Changing Categorical Work in Healthcare", "Wearables for Good",
      "Data-Local Autonomous LLM-Guided Neural Architecture Search",
      "A Taxonomy of the Invisible Work Involved in the Production of Personal Data"]),
    ("Ke-Wei Huang", ["Ke-Wei Huang", "Kewei Huang", "Ke Wei Huang"], ["national university of singapore"],
     ["Correcting Measurement Error in Regression Models",
      "Correcting the Unobserved Textual Confounding Factors",
      "Detecting and Correcting Estimation Bias Caused by Content Deletion",
      "Handling Missing Values in Information Systems Research",
      "The Proxy Presumption", "FAITH: A Framework for Assessing Intrinsic Tabular Hallucinations",
      "FinDeepForecast", "DelistBench"]),
    ("Jeffrey V. Nickerson", ["Jeffrey V. Nickerson", "Jeffrey Nickerson", "Jeff Nickerson"],
     ["stevens"], []),
]

WORK_SELECT = ("id,display_name,publication_year,type,primary_location,authorships,"
               "abstract_inverted_index,cited_by_count")


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z ]+", " ", s.replace("-", " ")).strip()


def name_matches(person: str, display: str) -> bool:
    p, d = fold(person).split(), fold(display).split()
    if not d or p[-1] not in d:
        return False
    return fold(person).split()[0][:3] in " ".join(d)


def tokens(t: str) -> set[str]:
    return {w for w in fold(t).split() if len(w) > 3}


def title_hit(title: str, known: list[str]) -> str | None:
    tt = tokens(title)
    for k in known:
        kt = tokens(k)
        if kt and len(tt & kt) / len(kt) >= 0.8:
            return k
    return None


def venue(w: dict) -> str:
    src = ((w.get("primary_location") or {}).get("source") or {})
    return src.get("display_name") or "?"


def inst_of(w: dict, aid: str) -> list[str]:
    for a in w.get("authorships") or []:
        if short_id((a.get("author") or {}).get("id")) == aid:
            return [i.get("display_name") or "?" for i in a.get("institutions") or []] or \
                   [r for r in a.get("raw_affiliation_strings") or []][:1]
    return []


def check(oa: OpenAlex, name: str, queries: list[str], insts: list[str], known: list[str]) -> dict:
    cands: dict[str, dict] = {}
    for q in queries:
        for r in oa.find_author(q, per_page=25):
            if name_matches(name, r.get("display_name") or ""):
                cands[short_id(r["id"])] = r
    out = {"name": name, "candidates": []}
    for aid, r in sorted(cands.items(), key=lambda kv: -(kv[1].get("works_count") or 0)):
        works = oa.list("works", f"author.id:{aid},publication_year:>2014", select=WORK_SELECT,
                        per_page=200, max_pages=3)
        years = Counter(w.get("publication_year") for w in works)
        ven = Counter(venue(w) for w in works)
        ins = Counter(i for w in works for i in inst_of(w, aid))
        hits = sorted({h for w in works if (h := title_hit(w.get("display_name") or "", known))})
        lki = [i.get("display_name") for i in r.get("last_known_institutions") or []]
        inst_ok = any(any(k in fold(i) for k in insts) for i in list(ins) + lki)
        recent = sorted((w for w in works if (w.get("publication_year") or 0) >= 2024),
                        key=lambda w: (-(w.get("publication_year") or 0), w["id"]))
        out["candidates"].append({
            "id": aid, "display_name": r.get("display_name"), "orcid": r.get("orcid"),
            "works_count": r.get("works_count"), "cited_by_count": r.get("cited_by_count"),
            "last_known_institutions": lki,
            "topics": [t.get("display_name") for t in (r.get("topics") or [])[:5]],
            "n_works_since_2015": len(works),
            "years": dict(sorted(years.items(), key=lambda kv: kv[0] or 0)),
            "top_venues": ven.most_common(8), "institutions_on_works": ins.most_common(10),
            "known_titles_found": hits, "institution_matches": inst_ok,
            "recent": [{"id": short_id(w["id"]), "year": w.get("publication_year"), "type": w.get("type"),
                        "title": w.get("display_name"), "venue": venue(w),
                        "n_authors": len(w.get("authorships") or []),
                        "has_abstract": bool(w.get("abstract_inverted_index"))} for w in recent],
        })
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="surname to check")
    args = ap.parse_args()
    oa = OpenAlex()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for name, qs, insts, known in PEOPLE:
        if args.only and args.only.lower() not in name.lower():
            continue
        res[name] = check(oa, name, qs, insts, known)
        print(f"\n=== {name}")
        for c in res[name]["candidates"]:
            mark = "*" if c["known_titles_found"] or c["institution_matches"] else " "
            print(f" {mark} {c['id']} {c['display_name']!r} works={c['works_count']} since2015={c['n_works_since_2015']} "
                  f"orcid={c['orcid']} lki={c['last_known_institutions']}")
            if mark == "*":
                print(f"     known titles: {c['known_titles_found']}")
                print(f"     insts: {c['institutions_on_works'][:6]}")
                print(f"     venues: {c['top_venues'][:6]}")
                print(f"     topics: {c['topics']}")
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    led = oa.ledger.as_dict()
    print("\nledger:", {k: led.get(k) for k in ("cost_usd", "network_calls", "cache_hits",
                                                  "remaining_usd", "prepaid_remaining_usd")})


if __name__ == "__main__":
    sys.exit(main())

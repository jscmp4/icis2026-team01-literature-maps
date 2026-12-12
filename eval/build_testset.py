"""Build eval/testset.json: about 50 recent IS papers whose authors we try to recover.

    python -m eval.build_testset            # uses the cache; spends about $0.01 the first time

Selection rule (also written into testset.json under "selection"):
  1. Journals: MISQ, ISR, JMIS, JAIS, ISJ, EJIS, JSIS (OpenAlex sources looked up by ISSN).
  2. OpenAlex works with type:article, publication_year 2025-2026, has_abstract:true.
  3. Drop editorials, errata, corrections and special-issue introductions (title pattern),
     abstracts under 100 words, and duplicate titles.
  4. Keep papers with 2+ authors of whom at least 2 have a work in OpenAlex published before
     the test paper's year ("eligible" authors; the others cannot be found by any method).
  5. Order: within each journal, sort by work id and shuffle with seed 20261212; then take
     papers round-robin across journals (in the order above) until 50 pass rule 4.
For each paper we also record, from the eligible authors' works in the 5 years before:
  - their co-authors (reported separately from strict hits), and
  - earlier versions of the same paper (conference papers, preprints: title similarity), which
    every method must hide along with the paper itself, or it would find the authors through
    their own earlier copy.
"""
from __future__ import annotations

import argparse
import math
import random
import re
from collections import Counter, defaultdict
from datetime import date

from app.backend.openalex import OpenAlex, abstract_text, short_id

from .common import (BOILERPLATE, STOPWORDS, TESTSET_PATH, author_profiles,
                     content_tokens, guard, title_sim, tokens, works_before, write_json)

JOURNALS = [  # short name, ISSN (print)
    ("MISQ", "0276-7783"), ("ISR", "1047-7047"), ("JMIS", "0742-1222"), ("JAIS", "1536-9323"),
    ("ISJ", "1350-1917"), ("EJIS", "0960-085X"), ("JSIS", "0963-8687"),
]
YEARS = (2025, 2026)
N_PAPERS = 50
SEED = 20261212
MIN_ABSTRACT_WORDS = 100
WINDOW_YEARS = 5          # co-authors and earlier versions: works in the 5 years before
N_KEY_TERMS = 10
SKIP_TITLE = re.compile(
    r"^(editorial|editor'?s? (comments?|note|introduction)|erratum|corrigendum|correction|"
    r"retraction|introduction to the|call for papers|in memoriam|thank)|special issue|"
    r"issues? and opinions?", re.I)
WORK_SELECT = ("id,doi,display_name,publication_year,type,authorships,abstract_inverted_index,"
               "primary_location,cited_by_count")


def key_terms(text: str, df: Counter, n_docs: int, k: int = N_KEY_TERMS) -> list[str]:
    """Top-k content words of the title + abstract by TF-IDF against the candidate pool."""
    toks = [t for t in tokens(text) if t not in STOPWORDS and t not in BOILERPLATE and len(t) >= 3]
    tf = Counter(toks)
    first = {}
    for i, t in enumerate(toks):
        first.setdefault(t, i)
    score = {t: c * math.log(n_docs / (1 + df[t])) for t, c in tf.items()}
    return sorted(score, key=lambda t: (-score[t], first[t]))[:k]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--offline", action="store_true", help="cache only, no network")
    ap.add_argument("--n", type=int, default=N_PAPERS)
    args = ap.parse_args()

    oa = OpenAlex(offline=args.offline)
    if not args.offline:
        guard(0.012, "build test set (works list, author profiles, co-author lists)")

    # 1. sources (free single-entity lookups)
    sources = {}
    for name, issn in JOURNALS:
        s = oa.get(f"/sources/issn:{issn}")
        sources[short_id(s["id"])] = {"short": name, "name": s["display_name"], "issn": issn}

    # 2. candidate works
    f = (f"primary_location.source.id:{'|'.join(sources)},"
         f"publication_year:{YEARS[0]}-{YEARS[1]},type:article,has_abstract:true")
    raw = oa.list("works", f, select=WORK_SELECT, per_page=200, max_pages=10)
    steps = {"from_openalex": len(raw)}

    # document frequencies for key terms, over every candidate abstract
    df: Counter = Counter()
    for w in raw:
        df.update(set(tokens((w.get("display_name") or "") + " " + abstract_text(w))))

    # 3. filters
    pool, seen_titles = [], set()
    drop = Counter()
    for w in raw:
        title = (w.get("display_name") or "").strip()
        abstract = re.sub(r"^\s*abstract[:.\s]*", "", abstract_text(w), flags=re.I).strip()
        authors = [a for a in w.get("authorships") or [] if (a.get("author") or {}).get("id")]
        tkey = " ".join(content_tokens(title))
        if SKIP_TITLE.search(title):
            drop["editorial or correction"] += 1
        elif len(abstract.split()) < MIN_ABSTRACT_WORDS:
            drop[f"abstract under {MIN_ABSTRACT_WORDS} words"] += 1
        elif len(authors) < 2:
            drop["fewer than 2 authors"] += 1
        elif tkey in seen_titles:
            drop["duplicate title"] += 1
        else:
            seen_titles.add(tkey)
            src = short_id(((w.get("primary_location") or {}).get("source") or {}).get("id"))
            pool.append({
                "work_id": short_id(w["id"]),
                "year": w["publication_year"],
                "title": title,
                "journal": sources.get(src, {}).get("short", src),
                "doi": w.get("doi"),
                "abstract": abstract,
                "author_ids": [short_id(a["author"]["id"]) for a in authors],
                "author_names": [a["author"].get("display_name") for a in authors],
                "n_authors": len(w.get("authorships") or []),
                "key_terms": key_terms(title + " " + abstract, df, len(raw)),
            })
    steps.update({f"dropped: {k}": v for k, v in drop.items()})
    steps["pool_after_filters"] = len(pool)

    # 4-5. seeded, journal-stratified order; check authors' earlier work in batches
    rng = random.Random(SEED)
    by_j = defaultdict(list)
    for p in pool:
        by_j[p["journal"]].append(p)
    queues = []
    for name, _ in JOURNALS:
        q = sorted(by_j.get(name, []), key=lambda p: p["work_id"])
        rng.shuffle(q)
        queues.append(q)
    order = []
    while any(queues):
        for q in queues:
            if q:
                order.append(q.pop(0))

    chosen, checked, not_eligible = [], 0, 0
    i = 0
    while len(chosen) < args.n and i < len(order):
        batch = order[i:i + 15]
        i += len(batch)
        profiles = author_profiles(oa, [a for p in batch for a in p["author_ids"]])
        for p in batch:
            if len(chosen) >= args.n:
                break
            checked += 1
            y = p["year"]
            prior = {a: works_before(profiles.get(a, {}), y) for a in p["author_ids"]}
            window = {a: works_before(profiles.get(a, {}), y, since=y - WINDOW_YEARS)
                      for a in p["author_ids"]}
            p["eligible_ids"] = [a for a in p["author_ids"] if prior[a] > 0]
            p["window_ids"] = [a for a in p["author_ids"] if window[a] > 0]
            p["prior_works"] = prior
            if len(p["eligible_ids"]) >= 2:
                chosen.append(p)
            else:
                not_eligible += 1
    steps["checked_in_order"] = checked
    steps["dropped: fewer than 2 authors with earlier work"] = not_eligible
    steps["chosen"] = len(chosen)

    # context: co-authors and earlier versions, from the eligible authors' recent works
    for p in chosen:
        y = p["year"]
        ws = oa.works_by_authors(p["eligible_ids"], from_year=y - WINDOW_YEARS, before_year=y,
                                 select="id,display_name,publication_year,authorships",
                                 max_pages=3)
        own = set(p["author_ids"])
        co = Counter()
        earlier = []
        for w in ws:
            ids = {short_id((a.get("author") or {}).get("id")) for a in w.get("authorships") or []}
            ids.discard(None)
            for a in ids - own:
                co[a] += 1
            sim = title_sim(w.get("display_name") or "", p["title"])
            shared = len(ids & own)
            if sim >= 0.5 or (sim >= 0.34 and shared >= 2):
                earlier.append({"work_id": short_id(w["id"]), "year": w.get("publication_year"),
                                "title": w.get("display_name"), "title_sim": round(sim, 2),
                                "shared_authors": shared})
        p["coauthor_ids"] = sorted(co)
        p["earlier_versions"] = earlier
        p["exclude_work_ids"] = [p["work_id"]] + [e["work_id"] for e in earlier]
        p["n_prior_window_works"] = len(ws)

    out = {
        "schema": "testset/1",
        "built": date.today().isoformat(),
        "selection": {
            "journals": [{"short": v["short"], "name": v["name"], "issn": v["issn"], "source_id": k}
                         for k, v in sources.items()],
            "filter": f,
            "years": list(YEARS),
            "n": args.n,
            "seed": SEED,
            "min_abstract_words": MIN_ABSTRACT_WORDS,
            "eligible_author": "has at least one OpenAlex work published before the test paper's year",
            "min_eligible_authors": 2,
            "order": "within each journal: sort by work id, shuffle with the seed; then round-robin "
                     "across journals in the order listed",
            "window_years": WINDOW_YEARS,
            "earlier_version_rule": "eligible authors' works in the window whose title Jaccard "
                                    "similarity (content words) is >= 0.5, or >= 0.34 with 2+ "
                                    "shared authors",
            "key_terms": f"top {N_KEY_TERMS} title+abstract words by TF-IDF over the "
                         f"{len(raw)} candidate abstracts, stopwords and paper boilerplate removed",
            "steps": steps,
        },
        "papers": chosen,
    }
    write_json(TESTSET_PATH, out)
    by_journal = Counter(p["journal"] for p in chosen)
    print(f"wrote {TESTSET_PATH} with {len(chosen)} papers: {dict(by_journal)}")
    print("steps:", steps)
    print("papers with earlier versions hidden:", sum(1 for p in chosen if p["earlier_versions"]))
    print("ledger:", oa.ledger.as_dict())


if __name__ == "__main__":
    main()

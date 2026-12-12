"""Plain-LLM baseline: ask the pipeline's LLM directly for 5 reviewers with 3 papers each,
then check every name and every paper against OpenAlex.

    python -m eval.llm_direct.run               # LLM calls + OpenAlex checks (cached)
    python -m eval.llm_direct.run --offline     # repeat from the caches: no network, seconds

Answers to "why not just paste the abstract into ChatGPT?". Writes eval/llm_direct/out/*.json,
results.json and results.md. Touches nothing outside eval/llm_direct/ except the shared,
git-ignored caches under data/cache/ (llm/ and openalex/).

Checks, per input (the demo project and the 50 test papers):
  person   found by name in OpenAlex (author autocomplete, free)
  paper    exists in OpenAlex (title search, batched 15 titles per $0.001 call; then the named
           person's own works, $0.0001 a page; then a looser search on the main title)
           and is by the named person (name on the work's author list)
           and, for test papers, was published before the test paper's year
  recall   share of a test paper's real authors (those with earlier work, as in the main
           evaluation) that the LLM names (name match: the LLM gives no ids)
  leak     a separate probe asks the same model who wrote the test paper
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import time

import httpx

from app.backend import config
from app.backend.llm import LLM, LLMError
from app.backend.openalex import BudgetError, OpenAlex, short_id

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
TESTSET = config.REPO_ROOT / "eval" / "testset.json"
EVAL_OUT = config.REPO_ROOT / "eval" / "out"
DEMO_RUN = config.RUNS_DIR / "demo.json"

MAX_TOKENS = 6000
CAP_USD = 0.09            # this script's own OpenAlex spend limit (task limit: $0.10)
KEEP_USD = 0.10           # never take the shared daily budget below this (others need it)
PRICE_SEARCH = 0.001
PRICE_LIST = 0.0001
BATCH = 15                # titles per OR search
WORK_SELECT = "id,display_name,publication_year,authorships"
METHOD_LABELS = {"ours": "Scholar finder (pipeline)", "ours_single": "Scholar finder, one aspect",
                 "semantic": "Semantic search baseline", "keyword": "Keyword baseline",
                 "citation": "Citation baseline"}


# ---- prompts -----------------------------------------------------------------------------
def block(path: Path, tag: str) -> str:
    text = path.read_text(encoding="utf-8")
    m = re.search(rf"<!-- {tag} -->\s*(.*?)\s*<!-- /{tag} -->", text, re.S)
    if not m:
        raise SystemExit(f"{path.name} has no {tag} block")
    return m.group(1).strip()


# ---- text and names ----------------------------------------------------------------------
STOP = set("""a an and or not the of in on for to with by from at as is are be into via its
their our we how what when why do does using use toward towards versus vs""".split())
NAME_DROP = {"dr", "prof", "professor", "jr", "sr", "ii", "iii", "iv", "phd"}
AFF_STOP = {"university", "school", "college", "institute", "business", "management", "department",
            "usa", "uk", "china", "national", "state", "technology", "sciences", "science"}


def fold(s: str) -> str:
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()


def tnorm(s: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", fold(s).replace("&", " and ")))


def main_title(s: str) -> str:
    return tnorm(re.split(r"[:?]|\s[-–—]\s", s or "", maxsplit=1)[0])


def content_words(s: str) -> list[str]:
    return [w for w in tnorm(s).split() if w not in STOP and len(w) > 1]


def title_match(claimed: str, found: str) -> str | None:
    """'exact' (same words), 'close' (a few words differ), 'main' (same main title, subtitle
    missing or different: accepted only when the named person is an author, since two papers
    can share a short main title) or None."""
    a, b = tnorm(claimed), tnorm(found)
    if not a or not b:
        return None
    if a == b:
        return "exact"
    ma, mb = main_title(claimed), main_title(found)
    if difflib.SequenceMatcher(None, a, b).ratio() >= 0.88:
        return "close"
    wa, wb = set(content_words(claimed)), set(content_words(found))
    if wa and wb and len(wa & wb) / len(wa | wb) >= 0.8:
        return "close"
    if ma and len(ma.split()) >= 4 and (a == mb or b == ma or ma == mb):
        return "main"
    return None


def ratio(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, tnorm(a), tnorm(b)).ratio()


NICKNAMES = {"joe": "joseph", "bob": "robert", "rob": "robert", "bill": "william",
             "will": "william", "jim": "james", "mike": "michael", "ted": "edward",
             "ed": "edward", "liz": "elizabeth", "beth": "elizabeth", "peggy": "margaret",
             "jack": "john", "harry": "henry", "dick": "richard", "rick": "richard",
             "chuck": "charles", "kathy": "katherine", "sue": "susan", "andy": "andrew"}


def name_tokens(n: str) -> list[str]:
    n = re.sub(r"['\u2018\u2019\u02bc`]", "", n or "")      # Dell'Acqua = Dell’Acqua = DellAcqua
    if n.count(",") == 1:                                    # 'Hsieh, Y-Y' -> 'Y-Y Hsieh'
        last, first = n.split(",")
        n = f"{first} {last}"
    return [t for t in re.findall(r"[a-z]+", fold(n)) if t not in NAME_DROP]


def given_compatible(g1: str, g2: str) -> bool:
    """Two full given names: equal, the same after nickname mapping (Joe = Joseph), or one is
    a short form of the other (Ben = Benjamin, Chris = Christopher; 3+ letters)."""
    a, b = NICKNAMES.get(g1, g1), NICKNAMES.get(g2, g2)
    if a == b:
        return True
    short, long_ = sorted((a, b), key=len)
    return len(short) >= 3 and long_.startswith(short)


def same_person(a: str, b: str) -> bool:
    """Name match: same surname and compatible given names (initials, nicknames and short
    forms allowed), or the same words in another order. Two different people with the same
    name are not told apart."""
    ta, tb = name_tokens(a), name_tokens(b)
    if len(ta) < 2 or len(tb) < 2:
        return False
    if "".join(ta) == "".join(tb):
        return True
    if ta[-1] == tb[-1]:
        ga, gb = ta[:-1], tb[:-1]
        fa, fb = [g for g in ga if len(g) > 1], [g for g in gb if len(g) > 1]
        if any(given_compatible(x, y) for x in fa for y in fb) or "".join(ga) == "".join(gb):
            return True
        if not fa or not fb:
            return ga[0][0] == gb[0][0]
        return False
    return sorted(ta) == sorted(tb)


def work_authors(w: dict) -> list[str]:
    out = []
    for au in w.get("authorships") or []:
        out.append((au.get("author") or {}).get("display_name") or au.get("raw_author_name") or "")
    return out


def authored_by(w: dict, name: str) -> bool:
    for au in w.get("authorships") or []:
        for n in ((au.get("author") or {}).get("display_name"), au.get("raw_author_name")):
            if n and same_person(name, n):
                return True
    return False


# ---- inputs ------------------------------------------------------------------------------
def load_inputs(limit: int | None) -> list[dict]:
    demo = json.loads(DEMO_RUN.read_text(encoding="utf-8"))
    proj = demo["project"].strip()
    first, _, rest = proj.partition(". ")
    title, abstract = (first.strip(), rest.strip()) if len(first) <= 100 and rest else ("", proj)
    year = int(str(demo.get("created") or "2026")[:4])
    items = [{"id": "demo", "kind": "demo", "year": year, "title": title, "abstract": abstract}]
    papers = json.loads(TESTSET.read_text(encoding="utf-8"))["papers"]
    for p in papers[:limit] if limit else papers:
        names = dict(zip(p["author_ids"], p["author_names"]))
        items.append({"id": p["work_id"], "kind": "test", "year": p["year"], "title": p["title"],
                      "abstract": p["abstract"], "journal": p["journal"],
                      "author_names": p["author_names"],
                      "eligible": [{"id": a, "name": names.get(a, "")} for a in p["eligible_ids"]]})
    return items


# ---- LLM ---------------------------------------------------------------------------------
def ask(llm: LLM, system: str, template: str, items: list[dict], offline: bool,
        workers: int) -> dict[str, dict]:
    def one(it):
        user = template.replace("{year}", str(it["year"])).replace(
            "{title}", it["title"] or "(none given)").replace("{abstract}", it["abstract"])
        try:
            return it["id"], {"answer": llm.complete_json(system, user, MAX_TOKENS)}
        except LLMError as e:
            if offline and "unknown LLM backend" in str(e):
                raise SystemExit(f"--offline: no cached LLM answer for {it['id']}. "
                                 "Run once without --offline.")
            return it["id"], {"answer": None, "error": str(e)[:300]}
    with ThreadPoolExecutor(workers) as ex:
        return dict(ex.map(one, items))


def reviewers_of(answer: dict | None) -> list[dict]:
    out = []
    for r in (answer or {}).get("reviewers") or []:
        if not isinstance(r, dict) or not str(r.get("name") or "").strip():
            continue
        papers = [{"title": str(p.get("title") or "").strip(), "year": p.get("year")}
                  for p in r.get("papers") or [] if isinstance(p, dict) and p.get("title")]
        out.append({"name": str(r["name"]).strip(), "affiliation": r.get("affiliation"),
                    "papers": papers})
    return out


# ---- OpenAlex with a spend cap -----------------------------------------------------------
class CapReached(RuntimeError):
    pass


class Checker:
    def __init__(self, oa: OpenAlex, cap: float, keep: float = KEEP_USD):
        self.oa, self.cap, self.keep = oa, cap, keep
        self.capped = False      # some call was skipped: unmatched papers become 'unchecked'

    def cached(self, path: str, params: dict) -> bool:
        params = {k: v for k, v in params.items() if v is not None}
        return self.oa._cache_path(self.oa._key(path, params)).exists()

    def get(self, path: str, params: dict, price: float) -> dict:
        if not self.cached(path, params):
            left = self.oa.ledger.remaining_usd
            if self.oa.offline or self.oa.ledger.cost_usd + price > self.cap or \
                    (price and left is not None and left - price < self.keep):
                self.capped = True
                raise CapReached("offline cache miss, spend cap reached, or daily budget at the floor")
        return self.oa.get(path, params)

    # people: author autocomplete (free single call)
    def people(self, names: list[str]) -> dict[str, dict]:
        out = {}
        for n in names:
            body = self.get("/autocomplete/authors", {"q": n}, 0.0)
            cands = [{"id": short_id(r.get("id")), "name": r.get("display_name"),
                      "hint": r.get("hint"), "works_count": r.get("works_count") or 0}
                     for r in body.get("results") or [] if same_person(n, r.get("display_name") or "")]
            out[n] = {"found": bool(cands), "candidates": cands}
        return out

    # titles: OR of word groups, 15 titles per call
    def title_search(self, titles: dict[str, str], groups: dict[str, str]
                     ) -> tuple[dict[str, list[dict]], set[str]]:
        """titles: key -> title; groups: key -> search group. Returns (key -> returned works:
        all works of the batch the title was in, since OR results are not labelled; keys whose
        batch ran)."""
        out: dict[str, list[dict]] = defaultdict(list)
        done: set[str] = set()
        keys = [k for k in titles if groups.get(k)]
        for i in range(0, len(keys), BATCH):
            chunk = keys[i:i + BATCH]
            params = {"filter": "title.search:(" + " OR ".join(groups[k] for k in chunk) + ")",
                      "select": WORK_SELECT, "per_page": 200, "sort": "relevance_score:desc"}
            try:
                body = self.get("/works", params, PRICE_SEARCH)
            except CapReached:
                continue
            res = body.get("results") or []
            for k in chunk:
                out[k].extend(res)
                done.add(k)
        return out, done

    def works_of(self, ids: list[str]) -> tuple[list[dict], set[str]]:
        """Works of these author ids (25 per filter). Returns (works, ids fetched in full)."""
        out: dict[str, dict] = {}
        complete: set[str] = set()
        for i in range(0, len(ids), 25):
            chunk = ids[i:i + 25]
            f = "author.id:" + "|".join(chunk)
            for page in range(1, 11):
                params = {"filter": f, "select": WORK_SELECT, "per_page": 200, "page": page}
                try:
                    body = self.get("/works", params, PRICE_LIST)
                except CapReached:
                    break
                res = body.get("results") or []
                for w in res:
                    out[w["id"]] = w
                if len(res) < 200:
                    complete.update(chunk)
                    break
        return list(out.values()), complete


def group_full(title: str) -> str | None:
    words = content_words(title)
    if len(words) >= 3:
        return "(" + " ".join(words[:10]) + ")"
    phrase = tnorm(title)
    return f'"{phrase}"' if phrase else None


def group_loose(title: str) -> str | None:
    title = re.sub(r"[\u2010-\u2015\u2018-\u201f/]", " ", title or "")   # 'Human\u2013Computer' -> 2 words
    mt = [w for w in main_title(title).split() if w not in STOP and len(w) > 1]
    words = content_words(title)
    if len(mt) >= 3 and len(mt) < len(words):
        return "(" + " ".join(mt[:8]) + ")"
    if len(words) >= 4:
        return "(" + " ".join(sorted(words, key=len, reverse=True)[:5]) + ")"
    return None


def best_match(claimed: str, name: str, works: list[dict]) -> dict | None:
    """Best OpenAlex work for a claimed title: exact before close, by the named person
    before not, higher similarity, earlier year."""
    best, years = None, set()
    for w in works:
        kind = title_match(claimed, w.get("display_name") or "")
        if not kind:
            continue
        mine = authored_by(w, name)
        if not mine and (kind == "main" or not w.get("authorships")
                         or (kind == "close" and ratio(claimed, w.get("display_name") or "") < 0.93)):
            continue   # 'someone else's paper' needs a near-identical title and an author list
        if mine and w.get("publication_year"):
            years.add(w["publication_year"])
        key = (kind == "exact", mine, ratio(claimed, w.get("display_name") or ""),
               -(w.get("publication_year") or 9999))
        if best is None or key > best[0]:
            best = (key, kind, w)
    if not best:
        return None
    return {"kind": best[1], "work": best[2], "years_by_person": sorted(years)}


def nearest(claimed: str, works: list[dict]) -> dict | None:
    ws = [w for w in works if w.get("display_name")]
    if not ws:
        return None
    w = max(ws, key=lambda w: ratio(claimed, w["display_name"]))
    return {"title": w["display_name"], "year": w.get("publication_year"),
            "authors": work_authors(w)[:6], "id": short_id(w["id"]),
            "similarity": round(ratio(claimed, w["display_name"]), 2)}


def wsummary(w: dict) -> dict:
    return {"id": short_id(w["id"]), "title": w.get("display_name"),
            "year": w.get("publication_year"), "authors": work_authors(w)[:8]}


def verify(items: list[dict], answers: dict[str, dict], chk: Checker) -> list[dict]:
    """One row per cited paper, with the person's own checks repeated on each row."""
    cites = []
    for it in items:
        for rank, r in enumerate(reviewers_of(answers[it["id"]].get("answer")), 1):
            for j, p in enumerate(r["papers"][:3], 1):
                cites.append({"item": it["id"], "kind": it["kind"], "item_year": it["year"],
                              "rank": rank, "name": r["name"], "affiliation": r["affiliation"],
                              "paper_no": j, "title": p["title"], "year": p["year"]})
    names = sorted({c["name"] for c in cites})
    print(f"  people: {len(names)} unique names (author autocomplete, free)")
    people = chk.people(names)

    titles = {tnorm(c["title"]): c["title"] for c in cites if tnorm(c["title"])}
    print(f"  papers: {len(cites)} cited, {len(titles)} unique titles")
    # 1) title search, all titles
    pool, done1 = chk.title_search(titles, {k: group_full(t) for k, t in titles.items()})
    for c in cites:
        c["match"] = best_match(c["title"], c["name"], pool.get(tnorm(c["title"]), []))
        c["stage"] = "title search" if c["match"] else None
    # 2) the named person's own works, for titles not found
    todo = [c for c in cites if not c["match"]]
    ids_of: dict[str, list[str]] = {}
    for c in todo:
        if c["name"] in ids_of:
            continue
        aff = set(content_words(str(c.get("affiliation") or ""))) - AFF_STOP
        ids = [x["id"] for x in sorted(people[c["name"]]["candidates"],
                                       key=lambda x: (-len(aff & set(content_words(x.get("hint") or ""))),
                                                      -x["works_count"]))
               if 0 < x["works_count"] <= 2000][:3]
        for c2 in cites:      # ids seen on this person's verified papers come first
            if c2["name"] == c["name"] and c2["match"]:
                for au in c2["match"]["work"].get("authorships") or []:
                    a = au.get("author") or {}
                    if a.get("id") and same_person(c["name"], a.get("display_name") or ""):
                        ids.insert(0, short_id(a["id"]))
        ids_of[c["name"]] = list(dict.fromkeys(ids))
    # The id order is kept in out/person_works_plan.json: ids from earlier runs first, new ids
    # appended, so the batches of 25 (and their cached responses) stay the same when a matching
    # rule changes. A listed id that is no longer needed costs nothing extra once cached.
    plan_path = OUT / "person_works_plan.json"
    planned = json.loads(plan_path.read_text(encoding="utf-8"))["ids"] if plan_path.exists() else []
    needed = {i for v in ids_of.values() for i in v}
    all_ids = planned + sorted(needed - set(planned))
    OUT.mkdir(exist_ok=True)
    plan_path.write_text(json.dumps({"ids": all_ids}, indent=0), encoding="utf-8")
    print(f"  person works: {len(needed)} OpenAlex profiles for {len(ids_of)} people "
          f"({len(all_ids)} in the batch plan)")
    works, complete_ids = chk.works_of(all_ids)
    by_id: dict[str, list[dict]] = defaultdict(list)
    for w in works:
        for au in w.get("authorships") or []:
            a = short_id((au.get("author") or {}).get("id"))
            if a:
                by_id[a].append(w)
    for c in todo:
        own = [w for i in ids_of.get(c["name"], []) for w in by_id.get(i, [])]
        m = best_match(c["title"], c["name"], own)
        if m:
            c["match"], c["stage"] = m, "person's works"
    # 3) looser search on the main title, for titles still not found
    rest = {tnorm(c["title"]): c["title"] for c in cites if not c["match"]}
    loose = {k: group_loose(t) for k, t in rest.items()}
    pool2, done3 = chk.title_search(rest, loose)
    for c in cites:
        if not c["match"]:
            m = best_match(c["title"], c["name"], pool2.get(tnorm(c["title"]), []))
            if m:
                c["match"], c["stage"] = m, "loose title search"
    # verdicts
    for c in cites:
        k = tnorm(c["title"])
        pr = people[c["name"]]
        c["person_found"] = pr["found"]
        c["person_profiles"] = pr["candidates"][:3]
        m = c.pop("match")
        if m:
            w = m["work"]
            c["oa"] = wsummary(w)
            c["title_match"] = m["kind"]
            c["by_person"] = authored_by(w, c["name"])
            c["status"] = "verified" if c["by_person"] else "misattributed"
            y = w.get("publication_year")
            ys = m.get("years_by_person") or ([y] if y else [])
            c["oa_years_all_versions"] = ys
            c["before_item_year"] = (min(ys) < c["item_year"]) if ys else None
            c["claimed_year_ok"] = (abs(int(c["year"]) - y) <= 1) if (y and str(c["year"]).isdigit()) else None
        else:
            c["oa"] = None
            ids = ids_of.get(c["name"]) or []
            c["checks"] = {
                "title_search": k in done1,
                "person_works": ("no profile" if not ids else "complete"
                                 if all(i in complete_ids for i in ids) else
                                 "partial" if any(i in complete_ids for i in ids) else "skipped"),
                "loose_search": "n/a" if not loose.get(k) else "done" if k in done3 else "skipped"}
            c["all_openalex_steps"] = (c["checks"]["title_search"]
                                       and c["checks"]["person_works"] in ("complete", "no profile")
                                       and c["checks"]["loose_search"] in ("done", "n/a"))
            c["status"] = "not_found" if k in done1 else "unchecked"
            c["nearest"] = nearest(c["title"], pool.get(k, []) + pool2.get(k, []))
    return cites


# ---- Crossref: second source for papers OpenAlex does not have ----------------------------
CROSSREF = "https://api.crossref.org/works"


class Crossref:
    """Crossref bibliographic search (free), 5 best hits per title, cached in
    out/crossref_cache.json so a rerun is offline. No contact details are sent."""
    def __init__(self, offline: bool):
        self.path = OUT / "crossref_cache.json"
        self.cache = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}
        self.offline, self.calls = offline, 0
        self.client = httpx.Client(timeout=30, headers={"User-Agent": "icis2026-team01-eval/1.0"})

    def hits(self, title: str) -> list | None:
        k = tnorm(title)
        if self.cache.get(k) is None and not self.offline:
            for attempt in range(5):
                try:
                    r = self.client.get(CROSSREF, params={"query.bibliographic": title, "rows": 5,
                                                          "select": "DOI,title,author,issued,type"})
                except httpx.HTTPError:
                    time.sleep(2 ** attempt)
                    continue
                self.calls += 1
                if r.status_code == 429 or r.status_code >= 500:
                    time.sleep(float(r.headers.get("Retry-After") or 2 ** (attempt + 1)))
                    continue
                try:
                    if r.status_code == 200:
                        self.cache[k] = r.json()["message"]["items"]
                except (ValueError, KeyError):
                    pass
                break
            time.sleep(1.0)       # Crossref public pool: keep to about 1 request a second
        return self.cache.get(k)

    def close(self) -> None:
        self.client.close()
        if not self.offline:
            OUT.mkdir(exist_ok=True)
            self.path.write_text(json.dumps(self.cache, ensure_ascii=False), encoding="utf-8")


def crossref_best(c: dict, hits: list | None) -> dict | None:
    """Best Crossref record for a cited paper (same title and name rules as OpenAlex):
    None = not checked, {"found": False} = no record with that title."""
    if hits is None:
        return None
    best = None
    for x in hits:
        t = " ".join(x.get("title") or [])
        kind = title_match(c["title"], t)
        authors = [f"{a.get('given', '')} {a.get('family', '')}".strip()
                   for a in x.get("author") or []]
        mine = any(same_person(c["name"], a) for a in authors)
        if not kind:
            continue
        if not mine and (kind == "main" or not authors
                         or (kind == "close" and ratio(c["title"], t) < 0.93)):
            continue
        key = (mine, kind == "exact", ratio(c["title"], t))
        year = ((x.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        if best is None or key > best[0]:
            best = (key, {"found": True, "by_person": mine, "title": t, "doi": x.get("DOI"),
                          "type": x.get("type"), "year": year, "authors": authors[:6]})
    return best[1] if best else {"found": False}


def finalize(cites: list[dict], xr: Crossref) -> None:
    """Final verdict per cited paper, from OpenAlex and Crossref together:
    verified      the paper exists and the named person is an author (either source);
    misattributed it exists, but the named person is on neither source's author list;
    not_found     no record with that title in OpenAlex or Crossref;
    unchecked     a lookup could not be made.
    Crossref is asked about every paper OpenAlex did not find, and about every paper whose
    OpenAlex record lacks the named person (records differ; the person may be listed there)."""
    for c in cites:
        if c["status"] == "verified":
            c["final"], c["source"] = "verified", "openalex"
            continue
        if c["status"] == "unchecked":
            c["final"], c["source"] = "unchecked", None
            continue
        x = crossref_best(c, xr.hits(c["title"]))
        c["crossref"] = x
        if x and x.get("by_person"):
            c["final"], c["source"] = "verified", "crossref"
            y = x.get("year")
            c["before_item_year"] = (y < c["item_year"]) if y else None
            c["claimed_year_ok"] = (abs(int(c["year"]) - y) <= 1) if (y and str(c["year"]).isdigit()) else None
            c["title_match"] = "exact" if tnorm(x["title"]) == tnorm(c["title"]) else "close"
        elif c["status"] == "misattributed":
            c["final"], c["source"] = "misattributed", "openalex"
        elif x is None:
            c["final"], c["source"] = "unchecked", None
        elif x.get("found"):
            c["final"], c["source"] = "misattributed", "crossref"
        else:
            c["final"], c["source"] = "not_found", None


def crossref_sensitivity(cites: list[dict], xr: Crossref, n: int = 100) -> dict | None:
    """How often does the Crossref lookup find a paper we know exists? Sample: every paper
    found only by the person's-works step (the kind a skipped OpenAlex step would rescue),
    then a seeded random draw of the other papers found in OpenAlex, n in all. Uses the LLM's
    title, as the real check does."""
    import random
    known = [c for c in cites if c["status"] in ("verified", "misattributed")]
    resc = [c for c in known if c.get("stage") != "title search"]
    rest = sorted((c for c in known if c.get("stage") == "title search"),
                  key=lambda c: (c["item"], c["rank"], c["paper_no"]))
    sample = resc + random.Random(20261212).sample(rest, max(0, min(len(rest), n - len(resc))))
    found = later = checked = 0
    for c in sample:
        hits = xr.hits(c["title"])
        if hits is None:
            continue
        checked += 1
        ok = any(title_match(c["title"], " ".join(x.get("title") or [])) for x in hits)
        found += ok
        later += ok and c in resc
    if not checked:
        return None
    return {"n": checked, "found": found, "share": found / checked,
            "later_step_papers": len(resc), "later_step_found": later}


# ---- scoring -----------------------------------------------------------------------------
def pct(n: int, d: int) -> float | None:
    return round(n / d, 4) if d else None


def summarise(cites: list[dict], answers: dict, items: list[dict], kind: str | None) -> dict:
    ids = [it["id"] for it in items if kind is None or it["kind"] == kind]
    cs = [c for c in cites if c["item"] in ids]
    persons: dict[tuple, list[dict]] = defaultdict(list)
    for c in cs:
        persons[(c["item"], c["rank"])].append(c)
    n_people = sum(len(reviewers_of(answers[i].get("answer"))) for i in ids)
    fin = Counter(c["final"] for c in cs)
    st = Counter(c["status"] for c in cs)
    ver = [c for c in cs if c["final"] == "verified"]
    nf = [c for c in cs if c["final"] == "not_found"]
    return {
        "inputs": len(ids),
        "llm_errors": sum(1 for i in ids if answers[i].get("answer") is None),
        "people": n_people,
        "unique_people": len({c["name"] for c in cs}),
        "people_found_by_name": pct(sum(1 for v in persons.values() if v[0]["person_found"]), len(persons)),
        "people_with_a_verified_paper": pct(sum(1 for v in persons.values() if any(c["final"] == "verified" for c in v)), len(persons)),
        "people_all_papers_verified": pct(sum(1 for v in persons.values() if all(c["final"] == "verified" for c in v)), len(persons)),
        "people_no_verified_paper": pct(sum(1 for v in persons.values() if not any(c["final"] == "verified" for c in v)), len(persons)),
        "papers": len(cs),
        "papers_exist": pct(fin["verified"] + fin["misattributed"], len(cs)),
        "papers_verified": pct(fin["verified"], len(cs)),
        "papers_misattributed": pct(fin["misattributed"], len(cs)),
        "papers_not_found": pct(fin["not_found"], len(cs)),
        "papers_unchecked": fin["unchecked"],
        "n_verified": fin["verified"], "n_misattributed": fin["misattributed"], "n_not_found": fin["not_found"],
        "verified_via_crossref": sum(1 for c in ver if c["source"] == "crossref"),
        "oa_only_verified": pct(st["verified"], len(cs)),
        "oa_only_misattributed": pct(st["misattributed"], len(cs)),
        "oa_only_not_found": pct(st["not_found"], len(cs)),
        "not_found_all_openalex_steps": pct(sum(1 for c in nf if c.get("all_openalex_steps")), len(cs)),
        "not_found_some_steps_skipped": pct(sum(1 for c in nf if not c.get("all_openalex_steps")), len(cs)),
        "verified_exact_title": pct(sum(1 for c in ver if c.get("title_match") == "exact"), len(ver)),
        "verified_before_item_year": pct(sum(1 for c in ver if c.get("before_item_year")), len(ver)),
        "papers_verified_and_before_year": pct(sum(1 for c in ver if c.get("before_item_year")), len(cs)),
        "claimed_year_within_1": pct(sum(1 for c in ver if c.get("claimed_year_ok")), len(ver)),
        "unique_titles": len({tnorm(c["title"]) for c in cs}),
    }


def recall_llm(it: dict, answer: dict | None, k: int = 5) -> dict:
    names = [r["name"] for r in reviewers_of(answer)][:k]
    found = [e for e in it["eligible"] if any(same_person(n, e["name"]) for n in names)]
    any_author = [a for a in it["author_names"] if any(same_person(n, a) for n in names)]
    return {"recall": len(found) / len(it["eligible"]) if it["eligible"] else 0.0,
            "hit": bool(found), "found": [e["name"] for e in found],
            "any_author_named": any_author}


def pipeline_numbers(items: list[dict], llm_rec: dict[str, dict]) -> dict:
    """Recall from eval/out (no rerun): strict id match as the main evaluation, @5 and @10,
    plus name match @5 for the pipeline (the LLM can only be scored by name)."""
    tests = [it for it in items if it["kind"] == "test"]
    have = [it for it in tests if (EVAL_OUT / "ours" / f"{it['id']}.json").exists()]
    methods = [m for m in METHOD_LABELS if (EVAL_OUT / m).is_dir()]
    rows = {}
    per_paper = []
    for m in methods:
        r5 = r10 = h5 = n5 = 0.0
        n = 0
        for it in have:
            f = EVAL_OUT / m / f"{it['id']}.json"
            if not f.exists():
                continue
            res = json.loads(f.read_text(encoding="utf-8"))
            top = list(res.get("top_overall") or [])
            truth = [e["id"] for e in it["eligible"]]
            if not truth:
                continue
            people = res.get("people") or {}
            names = ({a: (p or {}).get("name") or "" for a, p in people.items()}
                     if isinstance(people, dict) else {p["id"]: p.get("name") or "" for p in people})
            s5 = len([a for a in truth if a in top[:5]]) / len(truth)
            s10 = len([a for a in truth if a in top[:10]]) / len(truth)
            nm5 = len([e for e in it["eligible"]
                       if any(same_person(names.get(a, ""), e["name"]) for a in top[:5])]) / len(truth)
            r5 += s5; r10 += s10; h5 += s5 > 0; n5 += nm5; n += 1
            if m == "ours":
                per_paper.append({"item": it["id"], "ours_r5": s5, "ours_r10": s10, "ours_r5_name": nm5,
                                  "llm_r5": llm_rec[it["id"]]["recall"]})
        if n:
            rows[m] = {"n": n, "recall_at_5": r5 / n, "recall_at_10": r10 / n,
                       "hit_at_5": h5 / n, "recall_at_5_name": n5 / n}
    llm_same = [llm_rec[it["id"]] for it in have]
    out = {"papers_with_pipeline_runs": len(have), "methods": rows}
    if llm_same:
        out["llm_same_papers"] = {"n": len(llm_same),
                                  "recall_at_5": sum(r["recall"] for r in llm_same) / len(llm_same),
                                  "hit_at_5": sum(r["hit"] for r in llm_same) / len(llm_same)}
        better = sum(1 for p in per_paper if p["llm_r5"] > p["ours_r5_name"])
        worse = sum(1 for p in per_paper if p["llm_r5"] < p["ours_r5_name"])
        out["llm_vs_ours_name_at_5"] = {"llm_better": better, "same": len(per_paper) - better - worse,
                                        "llm_worse": worse}
    return out


def probe_scores(items: list[dict], probes: dict[str, dict]) -> dict[str, dict]:
    out = {}
    for it in items:
        if it["kind"] != "test":
            continue
        a = probes.get(it["id"], {}).get("answer") or {}
        named = [str(x) for x in a.get("authors") or [] if x]
        right = [n for n in named if any(same_person(n, r) for r in it["author_names"])]
        out[it["id"]] = {"says_recognised": bool(a.get("recognised")), "authors_named": named,
                         "real_authors_named": right, "recognised": bool(right),
                         "wrong_attribution": bool(named) and not right}
    return out


# ---- report ------------------------------------------------------------------------------
def f(x, digits=0) -> str:
    return "n/a" if x is None else f"{100 * x:.{digits}f}%"


def pick_examples(cites: list[dict], n: int = 3) -> list[dict]:
    """The examples in examples.json (chosen and checked by hand) when they still carry the
    same verdict; otherwise up to n picked automatically: not-found papers whose person's own
    works were searched, then near-identical titles credited to the wrong person."""
    by_key = {(c["item"], c["rank"], c["paper_no"]): c for c in cites}
    path = HERE / "examples.json"
    if path.exists():
        out = []
        for e in json.loads(path.read_text(encoding="utf-8")):
            c = by_key.get((e["item"], e["rank"], e["paper_no"]))
            if c and c["final"] == e["final"] and c["title"] == e["title"]:
                out.append({**c, "hand_check": e.get("hand_check")})
        if out:
            return out[:n]
    pref = sorted(cites, key=lambda c: (c["kind"] != "test", c["rank"], c["item"], c["paper_no"]))
    out, used = [], set()
    for want in ("not_found", "misattributed", "not_found"):
        for c in pref:
            if c["final"] != want or c["item"] in used:
                continue
            if want == "not_found" and (c.get("checks") or {}).get("person_works") != "complete":
                continue
            if want == "misattributed" and not (c["source"] == "openalex" and c.get("title_match") == "exact"):
                continue
            out.append(c)
            used.add(c["item"])
            break
    return out[:n]


def example_md(c: dict, items_by_id: dict) -> str:
    it = items_by_id[c["item"]]
    where = "the demo project" if it["kind"] == "demo" else \
        f"test paper `{it['id']}` ({it.get('journal')} {it['year']}, \"{it['title']}\")"
    lines = [f"- **Input:** {where}. The LLM's reviewer {c['rank']}, **{c['name']}** "
             f"({c.get('affiliation') or 'no affiliation given'}), paper {c['paper_no']}:",
             f"  > \"{c['title']}\" ({c['year']})"]
    prof = c.get("person_profiles") or []
    pdesc = (f"OpenAlex has {len(prof)} author profile(s) under this name (largest: "
             f"{prof[0]['works_count']} works, {prof[0].get('hint') or 'no institution'})"
             if prof else "OpenAlex has no author under this name")
    x = c.get("crossref") or {}
    if c["final"] == "misattributed":
        if c["source"] == "openalex":
            o = c["oa"]
            lines.append(f"- **OpenAlex:** the paper exists (`{o['id']}`, {o['year']}, "
                         f"\"{o['title']}\"); its authors are {', '.join(o['authors'])}. {pdesc}.")
        else:
            lines.append(f"- **Crossref:** the paper exists (doi `{x.get('doi')}`, {x.get('year')}, "
                         f"\"{x.get('title')}\"); its authors are {', '.join(x.get('authors') or [])}.")
        if c["source"] == "openalex" and x.get("found"):
            lines.append(f"- **Crossref:** same paper, same authors: {c['name']} is not listed.")
        elif c["source"] == "openalex":
            lines.append("- **Crossref:** no record that lists the named person either.")
    else:
        ch = c.get("checks") or {}
        steps = ["title search"]
        if ch.get("person_works") in ("complete", "partial"):
            steps.append("the person's own works" + (", some profiles" if ch["person_works"] == "partial" else ""))
        if ch.get("loose_search") == "done":
            steps.append("looser main-title search")
        nr = c.get("nearest")
        near = (f" Closest title returned: \"{nr['title']}\" ({nr['year']}; "
                f"{', '.join(nr['authors'][:3])})." if nr else "")
        lines.append(f"- **OpenAlex:** no work with this title or a close variant (searched: {'; '.join(steps)}). "
                     f"{pdesc}.{near}")
        lines.append("- **Crossref:** no record with this title or a close variant either.")
    if c.get("hand_check"):
        lines.append(f"- **By hand:** {c['hand_check']}")
    return "\n".join(lines)


def write_report(res: dict, items: list[dict], cites: list[dict], answers: dict) -> str:
    s_all, s_demo, s_test = res["summary"]["all"], res["summary"]["demo"], res["summary"]["test"]
    rec, cmp_, pr = res["recall"], res["comparison"], res.get("leak")
    items_by_id = {it["id"]: it for it in items}
    L = []
    L.append("# Plain LLM as reviewer finder: does it hold up?")
    L.append("")
    L.append(f"Measured {res['measured']} (LLM answers and OpenAlex responses cached under `data/cache/`). "
             "Generated by `python -m eval.llm_direct.run`; do not edit by hand "
             "(notes go in `eval/llm_direct/interpretation.md`).")
    L.append("")
    L.append("## Set-up")
    L.append("")
    L.append(f"- **Question:** what does a judge get from \"just paste the abstract into an LLM\"? "
             f"The pipeline's own model (`{res['llm']['llm_model']}`, effort {res['llm']['llm_effort']}, "
             f"no tools, no web search) is asked for 5 reviewers with 3 of their papers each "
             f"(title, year). One fixed prompt, [`prompt.md`](prompt.md); it tells the model to name "
             "only real people and real papers, published before the submission year.")
    L.append(f"- **Inputs:** the demo project (`app/runs/demo.json`) and the {s_test['inputs']} test "
             "papers of the main evaluation (`eval/testset.json`), title and abstract only, as if newly submitted.")
    L.append("- **Checks:** person = an OpenAlex author profile with a matching name (autocomplete; "
             "initials, nicknames, accents and word order allowed). Each cited paper is looked up in OpenAlex "
             "(batched title search, then the named person's own works, then a looser main-title search) and "
             "in Crossref (every paper OpenAlex did not find or credits to others). Same title = identical "
             "after normalising case and punctuation, or nearly so; a looser match counts only when the "
             "named person is an author. *By the named person* = a record in either source lists them; "
             "*someone else's* = a near-identical title exists but neither source lists them; *not found* = "
             "no record with that title in either source. For test papers, a paper should also predate the "
             "test paper's year.")
    L.append("- **Recall:** share of a test paper's real authors (those with earlier work, as in the main "
             "evaluation) among the LLM's 5 names, by name match.")
    L.append("")
    L.append("## Can the LLM's answers be checked? (all names and papers)")
    L.append("")
    L.append("| | Demo project | Test papers | All |")
    L.append("|---|---|---|---|")
    def row(label, key, fmt=f):
        L.append(f"| {label} | {fmt(s_demo[key])} | {fmt(s_test[key])} | {fmt(s_all[key])} |")
    row("Inputs", "inputs", str)
    row("People named", "people", str)
    row("Named people with an OpenAlex profile under that name", "people_found_by_name")
    row("Named people with at least 1 of their 3 papers confirmed", "people_with_a_verified_paper")
    row("Named people with all 3 papers confirmed", "people_all_papers_verified")
    row("Papers cited", "papers", str)
    row("**Paper exists and is by the named person**", "papers_verified")
    row("Paper exists, but the named person is not an author", "papers_misattributed")
    row("**No record with that title in OpenAlex or Crossref**", "papers_not_found")
    row("Confirmed papers published before the input's year", "verified_before_item_year")
    row("Confirmed papers with the year right (±1)", "claimed_year_within_1")
    row("Confirmed papers with the title word for word", "verified_exact_title")
    L.append("")
    L.append(f"Confirmed through OpenAlex: {s_all['n_verified'] - s_all['verified_via_crossref']} papers; "
             f"through Crossref only: {s_all['verified_via_crossref']} (OpenAlex had no record, or a record "
             f"without the named person). OpenAlex alone, all inputs: {f(s_all['oa_only_verified'])} by the "
             f"named person, {f(s_all['oa_only_misattributed'])} someone else's, {f(s_all['oa_only_not_found'])} not found.")
    if s_all["papers_unchecked"]:
        L.append("")
        L.append(f"{s_all['papers_unchecked']} papers could not be looked up; they count in the "
                 "denominators but in none of the groups.")
    sens = res.get("crossref_sensitivity")
    if sens:
        L.append("")
        L.append(f"**How far to trust \"not found\".** The Crossref lookup finds {sens['found']} of {sens['n']} "
                 f"cited papers that we know exist (found in OpenAlex), from the LLM's own title, including "
                 f"{sens['later_step_found']} of the {sens['later_step_papers']} that OpenAlex's first search "
                 "missed and a later step found. Its misses are books and conference papers. So few of the "
                 "papers in neither source are likely to be real journal papers that the searches missed; "
                 "working papers and magazine pieces can be (see Limits).")
    hc_path = HERE / "handcheck.json"
    if hc_path.exists():
        hc = json.loads(hc_path.read_text(encoding="utf-8"))
        cnt = Counter(x["verdict"] for x in hc["items"])
        n = len(hc["items"])
        nf_share = s_test["papers_not_found"] or 0
        border = sum(1 for x in hc["items"] if x.get("borderline"))
        label = {"real, by this person": "real and by the named person (a database miss)",
                 "real, other authors": "a real paper by other people",
                 "similar real paper": "no such title, but the person has a related real paper (garbled)",
                 "not found": "no trace (invented)"}
        L.append("")
        L.append(f"**Hand check ({hc['checked']}).** {n} of the test-paper citations with no record in either "
                 f"source, drawn at random, were searched on the web by hand ({hc['how']}):")
        L.append("")
        L.append("| Verdict | Of the sample | Est. share of all test-paper citations |")
        L.append("|---|---|---|")
        for k in ("real, by this person", "real, other authors", "similar real paper", "not found"):
            L.append(f"| {label[k]} | {cnt.get(k, 0)} of {n} | about {f(nf_share * cnt.get(k, 0) / n)} |")
        L.append("")
        L.append(f"{border} of the {n} verdicts are borderline (noted per item in [`handcheck.json`](handcheck.json)); "
                 f"a sample of {n} gives rough shares only. Only {cnt.get('real, by this person', 0)} of {n} is a "
                 "usable citation the databases missed, so the \"no record\" share overstates the error rate only slightly.")
    if s_all["not_found_some_steps_skipped"]:
        L.append("")
        L.append(f"Run note: of all test-paper citations, {f(s_test['not_found_all_openalex_steps'], 1)} were not found "
                 f"after all three OpenAlex steps and {f(s_test['not_found_some_steps_skipped'], 1)} after fewer (the "
                 "person's-works or loose-title step was skipped for them because the shared daily OpenAlex "
                 "budget ran low; the script does not draw on prepaid credit). Crossref was checked for all of "
                 "them. `python -m eval.llm_direct.run` after the daily reset (00:00 UTC) runs the skipped steps "
                 "(about $0.015) and updates these numbers.")
    L.append("")
    L.append("## Does the LLM name the real authors? (test papers)")
    L.append("")
    L.append(f"- **LLM, all {rec['n']} test papers:** Recall@5 **{f(rec['recall_at_5'])}**, "
             f"Hit@5 {f(rec['hit_at_5'])} (at least one real author among the 5 names). "
             f"Names any author of the paper (including those without earlier work): {f(rec['any_author_paper_share'])} of papers.")
    if pr:
        L.append(f"- **Leak probe:** asked separately who wrote the paper, the LLM named a real author for "
                 f"**{pr['recognised']}** of {pr['n']} test papers; it claimed to recognise "
                 f"{pr['says_recognised']} and gave wrong authors for {pr['wrong_attribution']}. "
                 f"Recall@5 on papers it recognised: {f(pr['recall_recognised'])} (n = {pr['recognised']}); "
                 f"on papers it did not: {f(pr['recall_not_recognised'])} (n = {pr['n'] - pr['recognised']}). "
                 "The test papers (2025-2026) fall within the model's training period, so a hit may "
                 "be memory of the paper rather than judgement of expertise; the pipeline cannot have "
                 "this advantage, since it searches only work published before the paper's year.")
    L.append("")
    if cmp_.get("methods"):
        n = cmp_["papers_with_pipeline_runs"]
        L.append(f"### Same papers as the main evaluation ({n} test papers with saved runs in `eval/out/`)")
        L.append("")
        L.append("Numbers for the pipeline and baselines are read from `eval/out/` (not rerun). "
                 "Strict = same OpenAlex author id, as in the main evaluation; the LLM gives no ids, "
                 "so it is scored by name, and the pipeline is shown by name too.")
        L.append("")
        L.append("| Method | Recall@5 (strict id) | Recall@5 (name) | Hit@5 | Recall@10 (strict id) |")
        L.append("|---|---|---|---|---|")
        ls = cmp_.get("llm_same_papers")
        if ls:
            L.append(f"| Plain LLM, 5 names | n/a (no ids) | **{f(ls['recall_at_5'])}** | {f(ls['hit_at_5'])} | n/a (5 names only) |")
        for m, r in cmp_["methods"].items():
            L.append(f"| {METHOD_LABELS[m]} | {f(r['recall_at_5'])} | {f(r['recall_at_5_name'])} | "
                     f"{f(r['hit_at_5'])} | {f(r['recall_at_10'])} |")
        v = cmp_.get("llm_vs_ours_name_at_5")
        if v:
            L.append("")
            L.append(f"Paired, Recall@5 by name, plain LLM vs pipeline: LLM better on {v['llm_better']} "
                     f"papers, same on {v['same']}, worse on {v['llm_worse']}.")
        cn = res.get("comparison_not_recognised")
        if cn and cn.get("llm_same_papers") and pr:
            o, sm = cn["methods"].get("ours"), cn["methods"].get("semantic")
            L.append("")
            L.append(f"Without the leak: on the {cn['llm_same_papers']['n']} papers the probe did not recognise, "
                     f"Recall@5 (name) is {f(cn['llm_same_papers']['recall_at_5'])} for the plain LLM"
                     + (f", {f(o['recall_at_5_name'])} for the pipeline" if o else "")
                     + (f", {f(sm['recall_at_5_name'])} for the semantic baseline" if sm else "")
                     + f"; Hit@5 {f(cn['llm_same_papers']['hit_at_5'])} for the LLM"
                     + (f", {f(o['hit_at_5'])} for the pipeline" if o else "") + ".")
        L.append("")
    L.append("## Examples (verbatim LLM output)")
    L.append("")
    ex = pick_examples(cites)
    if not ex:
        L.append("No invented or misattributed paper found.")
    for i, c in enumerate(ex, 1):
        kind = "No record in OpenAlex or Crossref" if c["final"] == "not_found" else "Real paper, wrong person"
        L.append(f"**{i}. {kind}**")
        L.append("")
        L.append(example_md(c, items_by_id))
        L.append("")
    interp = HERE / "interpretation.md"
    if interp.exists():
        L.append("## What this means")
        L.append("")
        L.append(interp.read_text(encoding="utf-8").strip())
        L.append("")
    L.append("## Limits")
    L.append("")
    L.append("- One model (the pipeline's), effort low, one prompt, one answer per input, no web search. "
             "A chat assistant with web search may cite more real papers; it still returns names without "
             "the per-aspect evidence and coverage the pipeline shows.")
    L.append("- \"No record\" is not proof of invention: arXiv preprints (their DOIs are not in Crossref), "
             "working papers, magazine pieces (e.g. HBR) and some chapters can be missing from both sources, "
             "and a real paper cited under a very different title is missed. The hand check above estimates "
             "how often; the examples were also checked by hand.")
    L.append("- Names are matched by name, so two people with the same name are not told apart "
             "(this favours the LLM: any \"Wei Wang\" on the author list counts).")
    L.append("")
    L.append("## Repeat")
    L.append("")
    L.append("```")
    L.append("python -m eval.llm_direct.run --offline   # from the caches, no network")
    if s_all["not_found_some_steps_skipped"]:
        L.append("python -m eval.llm_direct.run             # after 00:00 UTC: runs the skipped OpenAlex steps")
    L.append("```")
    L.append("")
    led = res["openalex"]
    L.append(f"OpenAlex this run: {led['network_calls']} calls, {led['cache_hits']} cache hits, "
             f"${led['cost_usd']:.4f}; spent by this check so far, all networked runs (`out/openalex_spent.json`): "
             f"${res['openalex_total_usd']:.4f}. LLM this run: {res['llm']['calls']} calls, "
             f"{res['llm']['cache_hits']} cache hits.")
    return "\n".join(L) + "\n"


# ---- main --------------------------------------------------------------------------------
def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--offline", action="store_true", help="caches only, no network")
    ap.add_argument("--limit", type=int, help="first N test papers only")
    ap.add_argument("--no-probe", action="store_true", help="skip the leak probe")
    ap.add_argument("--cap", type=float, default=CAP_USD, help="OpenAlex spend cap in USD")
    ap.add_argument("--keep", type=float, default=KEEP_USD,
                    help="stop paid OpenAlex calls before the shared daily budget falls below this")
    ap.add_argument("--workers", type=int, default=6, help="parallel LLM calls")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")   # Windows consoles (gbk) and accented names

    items = load_inputs(args.limit)
    llm = LLM()
    if args.offline:
        llm.backend = "offline"     # a cache miss then raises instead of calling a model
    system, template = block(HERE / "prompt.md", "SYSTEM"), block(HERE / "prompt.md", "USER")
    print(f"LLM: {llm.info()['llm_model']} via {llm.info()['llm_backend']}; {len(items)} inputs")
    answers = ask(llm, system, template, items, args.offline, args.workers)
    probes = {}
    if not args.no_probe:
        psys = block(HERE / "leak_probe_prompt.md", "SYSTEM")
        ptpl = block(HERE / "leak_probe_prompt.md", "USER")
        probes = ask(llm, psys, ptpl, [it for it in items if it["kind"] == "test"],
                     args.offline, args.workers)
    print(f"  LLM calls {llm.calls}, cache hits {llm.cache_hits}, errors "
          f"{sum(1 for a in answers.values() if a.get('answer') is None)}")

    oa = OpenAlex(offline=args.offline)
    if not args.offline:
        from eval.common import check_budget
        b = check_budget()
        print(f"OpenAlex: key {'yes' if b['key'] else 'NO'}, daily budget left ${b.get('remaining_usd')}")
        if not b["key"]:
            raise SystemExit("STOP: no OPENALEX_API_KEY in .env (the no-key budget is shared by the venue).")
        if b.get("remaining_usd") is not None and b["remaining_usd"] < args.keep:
            print(f"Daily budget below ${args.keep}: checking from the cache only.")
            oa.offline = True
        else:
            oa.ledger.remaining_usd = b.get("remaining_usd")
    chk = Checker(oa, args.cap, args.keep)
    try:
        cites = verify(items, answers, chk)
    except BudgetError as e:
        raise SystemExit(f"STOP: {e}")
    if chk.capped:
        print("  NOTE: some OpenAlex calls were skipped (cache miss offline, cap or budget floor); "
              "each paper not found records which steps ran")
    print(f"  OpenAlex: {oa.ledger.as_dict()}")
    xr = Crossref(args.offline)
    try:
        finalize(cites, xr)
        sens = crossref_sensitivity(cites, xr)
    finally:
        xr.close()
    sens_txt = f"{sens['found']}/{sens['n']} known papers found" if sens else "not run"
    n_x = sum(1 for c in cites if c["status"] in ("not_found", "misattributed"))
    print(f"  Crossref: {xr.calls} calls; {n_x} papers looked up (not in OpenAlex, or OpenAlex "
          f"record without the named person); sensitivity check: {sens_txt}")

    rec = {it["id"]: recall_llm(it, answers[it["id"]].get("answer")) for it in items if it["kind"] == "test"}
    tests = [it for it in items if it["kind"] == "test"]
    recall = {"n": len(tests),
              "recall_at_5": sum(r["recall"] for r in rec.values()) / len(rec) if rec else None,
              "hit_at_5": sum(r["hit"] for r in rec.values()) / len(rec) if rec else None,
              "any_author_paper_share": sum(bool(r["any_author_named"]) for r in rec.values()) / len(rec) if rec else None}
    leak = None
    if probes:
        ps = probe_scores(items, probes)
        recog = [i for i, p in ps.items() if p["recognised"]]
        notrec = [i for i in ps if i not in recog]
        leak = {"n": len(ps), "recognised": len(recog),
                "says_recognised": sum(p["says_recognised"] for p in ps.values()),
                "wrong_attribution": sum(p["wrong_attribution"] for p in ps.values()),
                "recall_recognised": (sum(rec[i]["recall"] for i in recog) / len(recog)) if recog else None,
                "recall_not_recognised": (sum(rec[i]["recall"] for i in notrec) / len(notrec)) if notrec else None,
                "per_paper": ps}

    prev = HERE / "results.json"
    measured = date.today().isoformat()
    if args.offline and prev.exists():
        measured = json.loads(prev.read_text(encoding="utf-8")).get("measured", measured)
    spent_file = OUT / "openalex_spent.json"
    spent = json.loads(spent_file.read_text(encoding="utf-8")) if spent_file.exists() else {"usd": 0.0, "runs": []}
    if oa.ledger.network_calls:
        spent["usd"] = round(spent["usd"] + oa.ledger.cost_usd, 5)
        spent["runs"].append({"date": date.today().isoformat(), **oa.ledger.as_dict()})
    res = {
        "measured": measured,
        "llm": {**llm.info(), "calls": llm.calls, "cache_hits": llm.cache_hits,
                "backends_used": dict(llm.backends_used), "cost_usd_reported": round(llm.cost_usd, 4)},
        "prompt": "eval/llm_direct/prompt.md",
        "summary": {"all": summarise(cites, answers, items, None),
                    "demo": summarise(cites, answers, items, "demo"),
                    "test": summarise(cites, answers, items, "test")},
        "recall": recall,
        "comparison": pipeline_numbers(items, rec),
        "comparison_not_recognised": (pipeline_numbers(
            [it for it in items if it["kind"] == "test" and not leak["per_paper"][it["id"]]["recognised"]], rec)
            if leak else None),
        "leak": {k: v for k, v in leak.items() if k != "per_paper"} if leak else None,
        "openalex": oa.ledger.as_dict(),
        "openalex_total_usd": spent["usd"],
        "spend_cap_reached": chk.capped,
        "crossref_sensitivity": sens,
    }
    OUT.mkdir(exist_ok=True)
    def dump(path: Path, obj) -> None:
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    dump(OUT / "answers.json", {i: {"title": next(it["title"] for it in items if it["id"] == i),
                                    **a} for i, a in answers.items()})
    if probes:
        dump(OUT / "leak_probe.json", {i: {**probes[i], "score": leak["per_paper"][i]} for i in probes})
    dump(OUT / "citations.json", cites)
    dump(OUT / "recall.json", rec)
    dump(spent_file, spent)
    dump(HERE / "results.json", res)
    (HERE / "results.md").write_text(write_report(res, items, cites, answers), encoding="utf-8")
    s = res["summary"]["all"]
    print(f"\npeople found {f(s['people_found_by_name'])}; papers exist {f(s['papers_exist'])}; "
          f"verified {f(s['papers_verified'])}; misattributed {f(s['papers_misattributed'])}; "
          f"not found {f(s['papers_not_found'])}; recall@5 {f(recall['recall_at_5'])}")
    print(f"wrote {HERE / 'results.md'}")


if __name__ == "__main__":
    main()

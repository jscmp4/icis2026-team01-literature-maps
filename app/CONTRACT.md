# Build contract: Scholar finder (working name)

Sat 12 Dec 2026, evening. Written by Shichao with Claude. This file is the one thing every
part of the build agrees on: the folder layout, who owns which folder, the HTTP API and the
shape of a run result (`RunResult`). Change it only on purpose, and tell everyone who builds
against it.

The UI is the mock in `notes/shichao/mock_ui.html` (also published as an artifact). The
mock's numbers are made up; `app/fixtures/sample_run.json` re-states the mock's sample data
in the contract shape so the web app can be built before the pipeline exists.

## Folders and owners

Each part writes only inside its own folders. Everything else is read-only to it.

| Folder | What | Owner |
|---|---|---|
| `app/CONTRACT.md`, `app/fixtures/` | This contract and the sample run | coordination (main session) |
| `app/backend/openalex.py`, `app/backend/config.py` | Cached OpenAlex client, `.env` loading | coordination; pipeline may extend |
| `app/backend/` (rest), `prompts/` | Pipeline (aspects, search, scoring, team, seniority, conflicts, circles, paths, why lines) and the HTTP server | pipeline |
| `app/runs/` | Saved `RunResult` files for the demo (committed, so the demo runs offline) | pipeline |
| `app/web/` | The web app (static HTML/JS/CSS, no build step) | web |
| `eval/` | Evaluation: test set, baselines, metrics, results | evaluation |
| `demo/`, `app/runs/showcase_*.json` | Demo cases: how they were picked, hand checks, the demo script, saved showcase runs | demo cases |
| `data/cache/` | Raw OpenAlex responses, one file each (git-ignored) | shared, written only through `openalex.py` |

## Running it

```
pip install -r app/backend/requirements.txt
python -m app.backend.server          # serves app/web/ and the API on http://127.0.0.1:8800
```

The web app must also work with no server: opened as `app/web/index.html?run=../runs/demo.json`
(or with a file picker) it renders a saved run. That is the offline fallback for the live demo.

Keys live in `.env` at the repo root (`OPENALEX_API_KEY`; for the LLM `OPENROUTER_API_KEY` or
`ANTHROPIC_API_KEY`, else the local `claude` CLI), never in code
or git. Without a key the OpenAlex budget is $0.10/day shared by everyone on the same IP.

## HTTP API

All JSON. The server is a thin layer over the pipeline functions; the evaluation imports the
same functions directly.

| Method, path | Body | Returns |
|---|---|---|
| `POST /api/aspects` | `{"project": str}` | `{"aspects": [Aspect, ...]}` (LLM split only, no search) |
| `POST /api/run` | `RunRequest` | `RunResult` |
| `GET /api/runs` | none | `[{"name": str, "project": str, "created": str}]` saved runs |
| `GET /api/runs/<name>` | none | `RunResult` |
| `GET /api/author?q=<name or ORCID>` | none | `[{"id", "name", "institution", "works_count"}]` for picking submitting authors or the chair |

`RunRequest`:

```json
{
  "project": "free text, up to ~2,000 characters",
  "aspects": [{"id": "a1", "label": "Chatbots", "query": "search text"}],
  "submitting_authors": ["A5023888391"],
  "chair": "A5000000001",
  "use_cache_only": false
}
```

`aspects` is optional: when missing, the server splits the project first. When the user edits
an aspect, the web app sends the edited list and only the changed aspects need new searches
(cached responses make the rest free). `submitting_authors` and `chair` are optional OpenAlex
author ids; conflicts need the first, "path to yes" needs the second.

## Python interface (pipeline → server and evaluation)

```python
from app.backend.openalex import OpenAlex          # cached client, already written
from app.backend.pipeline import split_aspects, run

split_aspects(project: str) -> list[dict]           # [{"id", "label", "query"}], 3 to 6
run(project: str,
    aspects: list[dict] | None = None,              # None = split first
    submitting_authors: list[str] = (),
    chair: str | None = None,
    before_year: int | None = None,                 # evaluation: use only work published before
    exclude_work_ids: set[str] = frozenset(),       # evaluation: hide the test paper itself
    why_lines: bool = True,                         # False = skip the LLM "why" (cheaper eval)
    oa: OpenAlex | None = None) -> dict             # RunResult
```

## RunResult

One run returns everything every view needs, for all three roles at once. Switching role in
the UI never calls the server.

```json
{
  "schema": "runresult/1",
  "sample": false,
  "name": "demo",
  "created": "2026-12-12T21:30:00Z",
  "project": "We study how AI chatbots ...",
  "settings": {
    "llm_model": "exact model id string",
    "recent_years": 5,
    "papers_per_aspect": 50,
    "evidence_per_person": 3,
    "band_cutoffs": {"early_below_years": 8, "senior_from_years": 15}
  },
  "stats": {"searches": 4, "papers_read": 200, "people_scored": 31,
            "cost_usd": 0.011, "seconds": 9.4, "openalex_date": "2026-12-12", "from_cache": false},

  "aspects": [
    {"id": "a1", "label": "Chatbots", "query": "LLM chatbots that give advice to users",
     "papers_found": 50, "n_close": 3, "thin": false,
     "searched": "OpenAlex semantic search on the text above, 50 closest works, 2021-2026"}
  ],

  "people": [
    {
      "id": "A5023888391",
      "name": "Jane Doe",
      "orcid": "0000-0000-0000-0000",
      "institution": "Some University",
      "openalex_url": "https://openalex.org/A5023888391",
      "fit": {"a1": 0.92, "a3": 0.61},
      "fit_best": 0.92,
      "aspects_covered": ["a1", "a3"],
      "band": "senior",
      "seniority": {
        "first_year": 2006, "career_years": 20,
        "recent_papers": 9, "last_author_share": 0.70,
        "supervises": 6, "orcid_title": null,
        "note": "possible merged profile: first paper 40 years before the next"
      },
      "circle": 1,
      "conflict": null,
      "why": "Studies when people follow advice from LLM chatbots.",
      "evidence": [
        {"aspect": "a1", "work_id": "W4390000000", "title": "...", "year": 2025,
         "venue": "MIS Quarterly", "doi": "https://doi.org/...", "sim": 0.81}
      ]
    }
  ],

  "top": {"a1": ["A5023888391", "..."], "a2": ["..."]},
  "top_overall": ["A5023888391", "..."],

  "teams": {
    "supervisor":   {"members": ["..."], "covers": {"a1": "A...", "a2": "A..."}, "missing": []},
    "reviewer":     {"members": ["..."], "covers": {}, "missing": [], "early_pick": "A..."},
    "collaborator": {"members": ["..."], "covers": {}, "missing": []}
  },

  "circles": [{"id": 1, "members": ["A...", "A..."], "label": "optional short name"}],
  "coauthor_edges": [["A...", "A...", 3]],

  "context": {
    "submitting_authors": [{"id": "A...", "name": "...", "circle": 6}],
    "chair": {"id": "A...", "name": "...", "contacts": ["A...", "A..."]}
  },

  "paths": {
    "A5023888391": {
      "via": [{"id": "A...", "name": "...", "joint_papers": 3}],
      "alternates_same_circle": ["A...", "A..."],
      "alternates_other_circle": ["A..."]
    }
  }
}
```

### Field rules

- Ids are OpenAlex short ids (`A…`, `W…`), no URL prefix. Aspect ids are `a1`…`a6` in the
  order the user sees them; the web app colours them in that order.
- `fit` holds 0–1 scores, only for aspects where the person scores above the "close" cut-off.
  A person is in `people` if they are close on at least one aspect, or if a team, a circle, a
  path or a conflict mentions them (then `fit` may be empty).
- `top[aspect]` is the order by fit for that aspect, best first, at most 10. It includes people
  with conflicts; the web app strikes them through in reviewer mode. Fit decides the order;
  citations do not enter it. `top_overall` is one list across aspects, at most 20, used by the
  evaluation (Recall@10); the pipeline documents how it combines aspects (e.g. sum of fits).
- `band` is `"early"`, `"mid"`, `"senior"` or `null` (not enough data). Every band shows its
  `seniority` evidence. Bands filter; they never change the order.
- `conflict` is `null` or a short plain reason, e.g. `"co-author of a submitting author
  (2 joint papers, 2022)"` or `"same institution as a submitting author"`.
- `evidence`: the papers behind the person, up to 3, best first, each tagged with the aspect it
  supports. The `why` line is written by the LLM from these papers only.
- `aspects[].thin` is true when fewer than 3 people are close after filters; `searched` then
  says, in plain words, what was searched, so the UI can say "nobody close" honestly.
- `teams`: the smallest set that covers every aspect, picked greedily by fit. Role rules:
  - supervisor: drop `band == "early"`;
  - reviewer: drop anyone with a `conflict`; size 3 to 5; at least one early-career person
    (`early_pick`);
  - collaborator: no filter.
  `covers` maps each aspect to the member who covers it; `missing` lists aspects nobody covers.
- `circles`: co-author communities among the people in the result (plus submitting authors
  and the chair's contacts). `coauthor_edges` holds `[a, b, joint_papers]` within that set.
- `paths` only when `chair` is given: for each team member, the chair's co-authors who have
  also written with that member (`via`), and alternates to offer if the member declines:
  fitting people from the same circle, then from another circle on the same aspect.
- Never put contact details, emails or any score of a person's quality in a RunResult.

## Layout is the web app's job

The pipeline returns no coordinates. The web app places aspect hubs on a ring, each person at
the fit-weighted average of the hubs they cover (then spreads overlaps), and packs circles for
the "Inner circles" view. Vendor any JS library into `app/web/vendor/` so the demo runs
offline.

## Changes

All backwards compatible: new optional fields and endpoints only.

**Sat 12 Dec, pipeline session**

- `RunRequest` takes an optional `"save": "<name>"`: the server also saves the result as
  `app/runs/<name>.json`.
- New `GET /api/health`: LLM model and backend, whether keys are set (never their values),
  saved runs. The server also serves `/runs/` (app/runs) and `/fixtures/` (app/fixtures), so
  `?run=../runs/demo.json` works the same from disk and through the server.
- `people[].kind`: `"candidate"` (scored; has `fit`), `"submitting_author"`, or `"contact"`
  (a chair's co-author named on a path; empty `fit`).
- `paths[id]` extra fields: `direct` (joint papers between the chair and this member),
  `aspects` (the aspects the alternates were picked for), `via[].joint_with_chair`.
  `via[].joint_papers` counts the papers the contact wrote with the member.
- `circles[].label`: the label of the aspect with the largest summed fit among the circle's
  members (null when no member has a fit).
- `settings` extra fields: `pipeline_version`, `llm_backend`, `llm_effort`, `temperature`
  (null: the model takes none), `embedding_model`, `embedded_text`, `pool_per_aspect`,
  `max_pool`, `works_per_person`, `fit`, `fit_scale`, `close_cutoff`, `top_overall_rule`,
  `team_rule`, `conflict_years`, `chair_years`, `circles`.
- `stats` extra fields: `network_calls`, `cache_hits`, `openalex_budget_left_usd`,
  `papers_embedded_now`, `llm_calls`, `llm_cache_hits`, `timing` (seconds per stage), and
  `before_year` when given.
- Python: `run()` takes two more optional keyword arguments at the end, `name=` and `llm=`.
  New helpers `pipeline.save_run`, `list_runs`, `load_run`; `python -m app.backend.validate
  <file>` checks a RunResult against this contract.
- Fields the contract left open, as implemented: `seniority.recent_papers` = papers in the
  last 3 publication years; `supervises` = distinct first authors with at most 20 works on the
  person's last-author papers in the recent window; the co-authorship conflict window is 5
  years; `context.chair.contacts` lists only the chair's co-authors (last 10 years) who are
  named on a path; `aspects[].thin` = fewer than 3 close people before role filters (the web
  app applies role filters itself); `top_overall` = sum of a person's close fits (until
  pipeline 2026-12-12.5; see the next block for the rule from 2026-12-12.6).
- `seniority.orcid_title` is filled from the public ORCID record (current employment) for the
  people shown; a clash with the band adds a `note`. New module `app/backend/orcid.py`.
- LLM backends (`app/backend/llm.py`): Anthropic API, OpenRouter, or the `claude` CLI, in that
  order of preference by which key is set; `LLM_BACKEND` forces one. Same model
  (`claude-opus-5-5`) on all three; answers are cached by model + prompt + input.
- `openalex.py`: semantic search text is cut to 1,500 characters (OpenAlex now refuses longer
  text); HTTP errors raise `OpenAlexError` with the API key removed (httpx's own error message
  contains it); request pacing is thread-safe, so one client can be shared across threads.

**Sat 12 Dec, evening, pipeline session (pipeline `2026-12-12.6`, display fixes in `.7`)**

- Each run makes one extra semantic search on the whole project text (cut to 1,500 characters).
  Its top 25 authors by summed relevance (plus ties) join the candidate pool.
- `top_overall` is now reciprocal rank fusion (RRF, k = 60) of the whole-text author ranking and
  each aspect's ranking of close people by fit. Only people close on at least one aspect are
  listed, so every name still has fit and evidence. `top[aspect]` is unchanged.
- Teams: each role's team starts from the best-ranked person in `top_overall` eligible for
  that role, then the greedy cover adds people (`settings.team_rule`). Shape unchanged.
- `people[].whole_rank`: the person's rank among the whole-text search's authors (equal scores
  share a rank), or null.
- `settings` extra fields: `whole_text_search`, `whole_text_pool`, `rrf_k`; `top_overall_rule`
  describes the fusion. `stats.searches` counts the whole-text search; new
  `stats.whole_text_papers`.
- The people shown (`top` lists and `top_overall`) all get why lines and ORCID titles.
- `.7` (rankings identical to `.6`): `people[].institution` is checked against the person's
  evidence papers (OpenAlex's last-known institution, if an evidence paper lists it; else an
  institution at least 2 evidence papers agree on; else last-known), because merged profiles
  bring a namesake's institution. Evidence holds one record per paper (two OpenAlex records
  with the same normalised title count once). The chair is never offered as an alternate.
- `openalex.py`: `works_by_author_each` and `authors_each` cache each author's share of a batched
  request on its own, so an edited aspect fetches only authors not seen before, and a
  cache-only server serves any mix of authors it has seen. A project run before this version
  needs one online run before it works cache-only again.

**Sat 12 Dec, demo-cases session (proposal; the web app does not need it for the demo to work)**

- Optional top-level `holdout`, written only into showcase runs made from a held-out test paper
  (`demo/make_showcase.py`); the pipeline never writes it and the page may ignore it:

  ```json
  "holdout": {
    "work_id": "W4410080405", "title": "...", "journal": "JSIS", "year": 2025, "doi": "https://doi.org/...",
    "authors": [{"id": "A5030180114", "name": "Pascal C. Kunz", "has_earlier_work": true}],
    "before_year": 2025, "excluded_work_ids": ["W4410080405"],
    "mode": "proof",
    "note": "Held-out test paper: the tool searched only work published before 2025 ..."
  }
  ```

  If the web session wants a "Reveal" step: a button shown only when `holdout` exists, which
  rings `holdout.authors` ids that are in `people` (say "real author") and lists the others as
  "not found". Without it the presenter reveals the authors from a slide.

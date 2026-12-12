# Backend: pipeline and server

The pipeline behind Scholar finder. The interface (HTTP API, `run()`, the `RunResult` JSON) is
in `app/CONTRACT.md`; the settings and why they are set so are in
`notes/shichao/reproducibility_card.md`. Every run also records its settings in `settings`.

## Run it

```
pip install -r app/backend/requirements.txt
python -m app.backend.server                    # http://127.0.0.1:8800 (web app + API)
python -m app.backend.validate app/runs/demo.json
```

```python
from app.backend.pipeline import run, save_run
r = run("We study how ...", submitting_authors=["A5023154530"], chair="A5100462673")
save_run(r, "my_project")                       # -> app/runs/my_project.json
```

Keys go in `.env` at the repo root (see `.env.example`). OpenAlex: `OPENALEX_API_KEY`. LLM: an
Anthropic or OpenRouter key; with neither, the local `claude` CLI (Claude Code) is used.

## Files

| File | What |
|---|---|
| `pipeline.py` | `split_aspects`, `run`: search, pool, fit, teams, seniority, conflicts, circles, paths, why lines; `save_run`, `list_runs`, `load_run` |
| `llm.py` | LLM backends (Anthropic API, OpenRouter, `claude` CLI), same model, answers cached in `data/cache/llm/` |
| `embed.py` | Local embeddings (BAAI/bge-small-en-v1.5 via fastembed); vectors cached in `data/cache/embed/` |
| `openalex.py` | Cached OpenAlex client (`data/cache/openalex/`), budget ledger, key never in errors |
| `orcid.py` | Current job title from public ORCID records (`data/cache/orcid/`) |
| `server.py` | HTTP server: static web app, `/runs/`, `/fixtures/`, the API |
| `validate.py` | Checks a RunResult against the contract |
| `../../prompts/` | The LLM prompts, loaded from the files at run time |

## How people are ranked (pipeline 2026-12-12.6; `.7` changes display only)

- **Per aspect (`top`)**: close people (fit >= 0.40) by fit, best first, 10 shown. Unchanged.
- **Overall (`top_overall`, used for Recall@10)**: reciprocal rank fusion (RRF, Cormack, Clarke
  and Buettcher 2009) with the standard k = 60:
  `score(p) = sum over rankings r that list p of 1 / (60 + rank_r(p))`. The rankings are
  (1) the authors of the 50 works closest to the whole project text, by summed
  relevance_score, top 25 plus ties, and (2) for each aspect, the close people by fit. Equal
  scores share a rank. Only people close on at least one aspect are listed (every name keeps
  its fit and evidence); ties go to the larger sum of close fits. Citations never enter.
- **Candidate pool**: the whole-text search's top 25 authors (plus ties) join the per-aspect
  pools.
- **Teams**: each role's team starts from the best-ranked person in `top_overall` who is
  eligible for that role, then the greedy cover adds people until every aspect is covered.

Why: on the 50 evaluation papers, plain semantic search on the whole abstract found more real
authors (Recall@10 0.125) than our aspect-only ranking (0.091). The main session asked for
standard RRF as the main method, with no tuning on the test set.

Every variant tried, on the same 50 papers (eval/testset.json, same `before_year` and
exclusions as `eval/run_eval.py`, metrics from `eval.metrics`, run in a scratch script; the
variants were fixed before the run and nothing was picked by its number):

| Overall rule | Recall@10 (95% CI) | Hit@10 | Recall@20 |
|---|---|---|---|
| Sum of close fits, old pool (pipeline .5) | 0.091 | 0.14 | 0.112 |
| Sum of close fits, pool with whole-text authors | 0.112 (0.047-0.185) | 0.20 | 0.158 |
| **RRF k=60, whole text + aspects (adopted)** | **0.135 (0.067-0.209)** | **0.26** | **0.187** |
| RRF k=60, whole-text list weighted by the number of aspects | 0.153 (0.082-0.228) | 0.30 | 0.194 |
| Pool of 40 per aspect, sum of close fits, no whole text | 0.098 | 0.16 | 0.126 |

The weighted variant scored higher but was not adopted: it is a tuned choice, and with 50
papers its edge over standard RRF (0.018) is well inside the noise. Paired against the
second row, standard RRF won on 5 papers, lost on 1, tied on 44.

| Team rule (40 papers with 3+ authors) | Collaborator hit | Reviewer hit | Supervisor hit | Mean size (collaborator) |
|---|---|---|---|---|
| Greedy cover only | 0.050 | 0.050 | 0.025 | 3.38 |
| **Start from the best-ranked eligible person (adopted)** | **0.125** | **0.125** | **0.075** | 3.73 |

"Hit" = at least one real author in the team. No team had two real authors covering aspects.

## Known limits of the scoring (not changed after the freeze)

- Each person is scored on their 30 newest works in the 5-year window. Prolific people whose
  newest papers are in another field lose their older on-topic papers: Anna Sigridur Islind's
  IS papers drop out behind her 2026 sleep-medicine papers. Scoring all works in the window
  (or a higher cap) would fix this but changes rankings, so it waits until after the hackathon.
- Two OpenAlex records of one paper (e.g. a conference and a repository copy) both count when
  the 3 closest works are averaged; evidence shows each paper once (from `.7`).
- The institution beside a name comes from OpenAlex and is checked against the evidence papers
  (from `.7`); it can still be odd when OpenAlex lists a society as an affiliation (IEEE).

## What a run costs and how long it takes

- OpenAlex: about $0.012 per new project (6–7 semantic searches, ~60–90 filtered lists).
  Works lists and author records are cached per author, so editing one aspect fetches only
  its search and the authors not seen before (measured: 11 calls, $0.002); a fully cached
  run costs nothing.
- Time (measured 12 Dec, 12-core CPU, nothing else heavy running): about 27 s for a new
  project, of which about 12 s is embedding candidates' own papers on the CPU (~110 papers/s
  at batch 8; batch 64 was half as fast). A fully cached rerun takes a few seconds. Several
  processes embedding at once slow each other down a lot (10–30 papers/s each).
- Offline: `use_cache_only: true` in `POST /api/run` (or `OpenAlex(offline=True)`) never
  touches the network and answers 409 if something is not cached.

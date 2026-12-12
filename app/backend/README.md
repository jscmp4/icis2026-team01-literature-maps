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

## What a run costs and how long it takes

- OpenAlex: about $0.012 per new project (5–6 semantic searches, ~60–90 filtered lists).
  Reruns and edits to one aspect reuse the cache; a fully cached run costs nothing.
- Time (measured 12 Dec, 12-core CPU, nothing else heavy running): about 27 s for a new
  project, of which about 12 s is embedding candidates' own papers on the CPU (~110 papers/s
  at batch 8; batch 64 was half as fast). A fully cached rerun takes a few seconds. Several
  processes embedding at once slow each other down a lot (10–30 papers/s each).
- Offline: `use_cache_only: true` in `POST /api/run` (or `OpenAlex(offline=True)`) never
  touches the network and answers 409 if something is not cached.

# Plain-LLM baseline: "why not just paste the abstract into an LLM?"

Asks the pipeline's own LLM directly for 5 reviewers, each with 3 of their papers, and checks
every name and paper against OpenAlex (and Crossref for papers OpenAlex lacks). Same inputs as the
main evaluation: the demo project and the 50 test papers in `eval/testset.json`, title and
abstract only. Results: [`results.md`](results.md).

This folder is separate from the main evaluation (`eval/run_eval.py`). It reads `eval/testset.json`,
`app/runs/demo.json` and, for the comparison table, the saved rankings in `eval/out/`. It does not
rerun the pipeline.

## Run

From the repo root:

```
python -m eval.llm_direct.run --offline     # repeat from the caches: no network, a few seconds
python -m eval.llm_direct.run               # first run, or after changing a prompt
```

`--offline` needs the caches from a first run on this machine: LLM answers in `data/cache/llm/`,
OpenAlex responses in `data/cache/openalex/` (both git-ignored) and Crossref hits in
`out/crossref_cache.json`. A missing answer stops the run with a message instead of calling out.

First run (12 Dec 2026): 101 LLM calls (51 reviewer questions, 50 leak probes) through
`app/backend/llm.py`, which picks its backend from `.env` (`ANTHROPIC_API_KEY`, else
`OPENROUTER_API_KEY`, else the `claude` CLI; this run used OpenRouter); OpenAlex $0.056 so far
(author lookups are free; the rest is batched title searches and person work lists); about 330
free Crossref calls. Keys are read by `app/backend/config.py` and never printed or written.

**Not finished on 12 Dec.** The shared daily OpenAlex budget ran low during the run (other
sessions use the same key), so for most papers OpenAlex did not find, the person's-works and
loose-title steps were skipped. Crossref was checked for all of them, and the report says which
steps ran. After the daily reset (00:00 UTC), `python -m eval.llm_direct.run` runs the skipped
steps (about $0.015) and rewrites the report; the LLM answers come from the cache.

Flags: `--limit N` (first N test papers), `--no-probe` (skip the leak probe), `--cap 0.09`
(this script's OpenAlex spend limit in USD), `--keep 0.10` (never take the shared daily budget
below this), `--workers 6` (parallel LLM calls).

**Budget guard.** Before any network check the script asks OpenAlex (free call) how much of the
day's budget is left and checks from the cache only if less than `--keep` is left. During the run
it skips paid calls once its own spend would pass `--cap` or the shared daily budget would fall
below `--keep`, and never draws on prepaid credit. Each paper not found records which OpenAlex
steps ran for it, so a partial run is reported as partial.

## Files

| File | What |
|---|---|
| `prompt.md` | The fixed reviewer prompt (system prompt and user template) |
| `leak_probe_prompt.md` | The fixed leak probe: "do you recognise this paper, and who wrote it?" |
| `run.py` | Asks, checks, scores, writes the files below |
| `interpretation.md` | Hand-written notes, pasted into `results.md` by `run.py` |
| `handcheck.json` | Web check by hand of a seeded random sample of 20 "no record" citations, plus the examples |
| `examples.json` | The examples shown in `results.md`, chosen and checked by hand |
| `results.md`, `results.json` | Generated report and all numbers |
| `out/answers.json` | The LLM's parsed answers, per input |
| `out/citations.json` | One row per cited paper: the LLM's claim, the OpenAlex match (or nearest title), Crossref result, verdict |
| `out/recall.json` | Per test paper: which real authors the LLM named |
| `out/leak_probe.json` | Per test paper: the probe's answer and whether it named a real author |
| `out/crossref_cache.json` | Crossref responses, so the rerun is offline |
| `out/openalex_spent.json` | OpenAlex spend of each networked run of this script |
| `out/person_works_plan.json` | Order of the author ids whose works are listed, kept so cached batches stay valid |

## How each claim is checked

1. **Person.** OpenAlex author autocomplete on the name (free). Found = a profile whose name
   matches: same surname and a compatible given name (initials, nicknames and short forms
   allowed: Joe = Joseph, Ben = Benjamin; accents, hyphens and apostrophes ignored;
   "Surname, Given" read in order), or the same words in another order.
2. **Paper.** Three OpenAlex steps, cheapest first:
   - title search, 15 titles per call (`title.search` filter, OR of the content words of each
     title; $0.001 a call);
   - for titles not found, the named person's own works (up to 3 profiles with that name, the one
     whose institution matches the LLM's affiliation first; filtered list, $0.0001 a page);
   - for titles still not found, a looser search on the main title (before the colon).
   A title matches when it is the same after normalising case and punctuation, or nearly so
   (string similarity >= 0.88, or 80% of content words shared). A match on the main title alone
   (subtitle missing or different) counts only if the named person is an author, since two
   papers can share a short main title.
3. **Crossref.** Every paper OpenAlex did not find, or found without the named person on its
   author list, is looked up in Crossref (bibliographic query, 5 best hits, same rules): records
   differ between the two sources.
4. **Verdict per paper.** *Verified*: a record in either source lists the named person.
   *Misattributed*: a near-identical title exists (exact, or string similarity >= 0.93, with an
   author list) but neither source lists the named person. *Not found*: no record with that
   title in either source. A sample of the not-found ones was then checked by hand on the web
   (`handcheck.json`): some are real arXiv preprints, working papers or magazine pieces.
5. **Year.** For test papers, a verified paper should be published before the test paper's year
   (the same hold-out rule as the main evaluation). Any version by the person counts (a 2023
   preprint of a 2026 journal paper is before 2025).
6. **Recall.** Share of a test paper's real authors with earlier work (`eligible_ids`, as in the
   main evaluation) among the LLM's 5 names, by name match. The main evaluation matches by
   OpenAlex id; the LLM gives no ids, so the comparison table also scores the pipeline by name.
7. **Leak probe.** The test papers (2025-2026) fall inside the model's training period. A separate
   call asks the same model whether it recognises the paper and who wrote it; a paper counts as
   recognised if the probe names a real author. Recall is reported for recognised and
   unrecognised papers separately.

## Caveats

- One model, effort low, one answer per input, no web search. A chat assistant with web search
  could cite more real papers; it would still not show per-aspect evidence or coverage.
- "Not found in OpenAlex or Crossref" is not proof that a paper was invented: working papers,
  magazine pieces and some chapters have no record in either. The examples in `results.md` were
  also checked by hand.
- Name matching cannot tell two people with the same name apart. This favours the LLM.

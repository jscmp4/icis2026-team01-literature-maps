# Evaluation: does Scholar finder find the right people?

A technical experiment (Peffers et al., 2012) on historical data. Each test paper is entered as
if it were a new project; the method may search only work published **before** the paper's year,
with the paper itself and any earlier version of it hidden. We then check whether the paper's
real authors come back. Results: [`results.md`](results.md).

## Run

```
python -m eval.build_testset          # once; writes eval/testset.json (about $0.006 the first time)
python -m eval.run_eval               # all methods; first full run is about $0.75 and 2-3 hours (embeddings)
python -m eval.run_eval --offline     # repeat from the cache and the saved runs: no network, seconds
python -m eval.band_check             # band accuracy, once eval/band_truth.csv is filled in
```

Useful flags: `--limit N` (first N papers), `--methods keyword,citation`, `--rerun-ours` (call the
pipeline again even where a run is saved; cheap once the cache is warm), `--stub` (semantic
baseline stands in for a missing pipeline, to test the harness).

**Budget guard.** Before any network work the harness estimates the OpenAlex cost of what is not
cached and asks OpenAlex (free call) how much of today's budget is left. It stops if there is no
key and the run costs more than $0.02 (the no-key budget is $0.10/day shared by the whole venue
Wi-Fi), if the run would use more than 90% of what is left, or if it costs more than $0.25 without
`--yes`. During the run it stops once less than $0.10 of the daily budget is left, so the demo keeps
some, and it never draws on prepaid credit unless given `--use-prepaid`.

## Files

| File | What |
|---|---|
| `build_testset.py` | Test set: rule, seed, key terms, co-authors, earlier versions |
| `testset.json` | 50 papers: work id, year, journal, abstract, author ids and names, `eligible_ids` (authors with earlier work), `coauthor_ids`, `exclude_work_ids`, `key_terms` |
| `baselines.py` | Keyword (votes), citation (most cited), semantic (whole abstract, votes) |
| `metrics.py` | Recall@10, team recovery, early-career share, alternates, bootstrap CIs |
| `run_eval.py` | Harness and report writer |
| `band_check.py` | Band accuracy against scholars of known rank |
| `out/<method>/<work_id>.json` | Each method's ranking per paper (our RunResults trimmed to what the metrics use) |
| `out/metrics.json`, `out/per_paper.csv` | All numbers, per paper and overall |
| `interpretation.md` | Hand-written notes, pasted into `results.md` by the harness |

## Test set rule

Recent IS papers (2025-2026) from MISQ, ISR, JMIS, JAIS, ISJ, EJIS, JSIS, OpenAlex type `article`
with an abstract of 100+ words and 2+ authors; at least 2 authors must have an OpenAlex work
before the paper's year. Order: within each journal sort by work id and shuffle with seed
20261212, then round-robin across journals until 50 qualify. Earlier versions (an eligible author's
work in the 5 years before with a similar title: content-word Jaccard >= 0.5, or >= 0.34 with 2+
shared authors) are hidden from every method along with the paper itself.

## Methods compared

| Method | Retrieval | Ranking of people |
|---|---|---|
| `ours` | LLM splits the abstract into 3-6 aspects; OpenAlex semantic search per aspect (50 works) | Embed each candidate's recent works; fit = mean cosine of their 3 closest works per aspect; `top_overall` = sum of close fits |
| `ours_single` | Same pipeline, one aspect = the whole abstract | Same; isolates the effect of the aspect split (DP1) |
| `semantic` | OpenAlex semantic search on the whole abstract (50 works) | Votes: number of retrieved works, ties by summed relevance |
| `keyword` | OpenAlex `title_and_abstract.search` on 10 TF-IDF key terms joined by OR (200 works) | Votes (Macdonald & Ounis, 2006) |
| `citation` | Same 200 works as keyword | Author's citations received before the test year |

All methods search the same window: the 5 publication years before the test paper's year.

## Band accuracy (DP2): proposal

1. About 10 scholars of known rank: 3-4 full professors, 3 associate professors, 3-4 early-career
   (PhD students, postdocs, assistant professors within about 6 years of the PhD).
2. Truth = rank from a public faculty page or CV, plus the PhD year where it is listed. Expected band:
   PhD/postdoc/assistant -> early; associate -> mid; full -> senior.
3. Put them in `eval/band_truth.csv` (name, openalex_id, rank, phd_year, source) and run
   `python -m eval.band_check`. It uses the pipeline's own band code and reports each miss with the
   career years it computed and the years since PhD, so a miss can be traced to a merged profile,
   a late first paper or a rank/age mismatch.
4. Public truth we already have (`03_SOTA与主题调研/原始检索记录/02_评委与co-chair立场.md`):
   Abbasi, Siau, Yoo (full professors), Islind (full professor since May 2025). That is 4 senior
   cases and no early or mid ones, so the team must supply the rest: our own team members and
   colleagues whose rank and PhD year we know, with their OpenAlex ids.

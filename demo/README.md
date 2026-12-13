# Demo cases: how they are picked

Owner: demo-cases session (`demo/`, `app/runs/showcase_*.json`). Written Sat 12 Dec 2026.

The pitch must be able to say: "picked from our 50-paper test by this rule; across all 50 the
numbers are X". So the rule below was written down before the cases were chosen, and the script
`demo/pick_cases.py` applies it mechanically to whatever the evaluation has finished
(`eval/out/`). It never edits `eval/`.

**When the rule was written.** At 14 of 50 papers finished. I had seen those 14 papers' truth
ranks (which real authors each method found) before writing it, so this is not a blind
pre-registration for those 14. In particular, one of them (`W4410080405`, JSIS 2025) has a real
author at the top of one aspect list but only 13th overall, and I knew that when I chose to count
aspect lists (G2 below). The other 36 papers were unseen. Both counts, strict and on-screen, are
reported for every paper, so anyone can check what the looser one adds.

## Gates (a paper must pass all three to be a showcase case)

- **G1, no insiders.** No author of the paper is a judge (Ahmed Abbasi, Keng Siau, Youngjin Yoo)
  or a teammate (Bushra Alsulayyim, Lorenz Baum, Shichao Jia, Kinjalk Srivastava). Names are
  matched on the ASCII-folded surname plus the start of the given name. (The teammate list was
  corrected on 13 Dec; no test paper has an author with an old or a new name, so no result changes.)
- **G2, a real win over whole-abstract search.** At least one real author (an author with earlier
  OpenAlex work, as the evaluation defines it) is *found* by our tool and *missed* by the
  whole-abstract semantic baseline.
  - Found by us, strict: in our `top_overall` top 10 (the evaluation's Recall@10 list).
  - Found by us, on screen: or among the 5 closest people on one aspect (`top[aspect][:5]`).
    The web app draws these as faces on the map (4 per aspect when there are 5 or 6 aspects; we
    use 5 throughout for simplicity, so a 5th place on a 5-aspect run counts).
  - Missed by semantic: not in the semantic baseline's top 10.
  The pitch has to say which of the two it is ("top 10 overall" or "among the 5 closest on
  aspect X") and give the semantic baseline's rank for the same person.
- **G3, a clean pipeline run.** The saved run has no error and at least 3 aspects.

- **G4, not through a hidden paper's earlier version (amendment 1, added at 35 of 50 papers,
  before looking at the evidence of any eligible paper other than W4410080405).** The
  evaluation means to hide earlier versions of each test paper, but finds them only by title
  similarity. On W4410080405 it missed one: Kunz's only evidence is the ICIS 2020 paper by the
  same three authors with the same framing (`demo/checks.md`). So a find counts for G2 only if
  at least one of the person's evidence papers in our run is not an earlier version of the
  held-out paper. A paper is a suspected earlier version when 2 or more of the held-out paper's
  authors wrote it (the script flags these); a hand check then reads both abstracts and decides
  "same study" or "different study", recorded in `demo/checks.md`. This makes the rule stricter
  only. The strict and on-screen counts across all papers above do not use G4 (the evaluation
  does not either); the brief should say so.

## Score (ranks the papers that pass the gates; 0 to 10)

| Part | Weight | 0 to 1 |
|---|---|---|
| S1 win size | 3 | real authors found by us and missed by semantic, over the paper's real authors |
| S2 different aspects | 2 | 1 if the found real authors sit on 2+ different aspects (each at the aspect where they rank best), 0.5 if one found author is close on 2+ aspects, else 0 |
| S3 team covers all | 1 | share of the three role teams (supervisor, reviewer, collaborator) with nothing in `missing` |
| S4 early-career pick | 1 | 1 if the reviewer team has an `early_pick` |
| S5 IS share | 2 | share of our top 10 overall with at least one work from the recent window in the AIS Senior Scholars' Basket (MISQ, ISR, JMIS, JAIS, ISJ, EJIS, JSIS, JIT) or ICIS proceedings, counted from the cached OpenAlex works |
| S6 identity | 1 | 1 minus the share of shown people (top 10 overall, team members, found real authors) whose seniority note flags a possible merged profile |

Ties: more real authors found (strict), then journal order MISQ, ISR, JMIS, JAIS, ISJ, EJIS, JSIS,
then work id.

## Flags (reported, never used to drop a paper silently)

- A judge or teammate appears among the people in our run (any `people` entry): flagged, because
  showing a judge their own name on stage reads as flattery or as a set-up.
- A found real author or a team member carries a merged-profile note.
- The run was made by an older pipeline version than the current one (`stats.pipeline_sha1`).
- IS share below 0.5 (the audience will not recognise the names).

## Kinds of case and which paper each uses

- **Proof**: the top-scored paper that passes G1–G4. Rerun live through `pipeline.run(...)` with
  the evaluation's own `before_year` and `exclude_work_ids` and saved as
  `app/runs/showcase_proof.json`. If the rerun no longer shows the win (the pipeline has changed
  since the evaluation ran), the case is reported as such and not used.
- **Reviewer and chair**: the same paper, now as a submission: its real authors as
  `submitting_authors` (so they and their co-authors are struck through) and a real IS scholar as
  `chair` (so "Path to yes" shows). Saved as `app/runs/showcase_reviewer.json`.
- **Story**: not from the test set. A written IS project crossing computer science and psychology,
  run in supervisor mode, saved as `app/runs/showcase_story.json`. It proves nothing about
  accuracy and must not be presented as if it did.

## Second set: the people at the event

**Why a second set.** Sat 12 Dec, about 19:05 UTC, the main session relayed a user decision: make
more showcase cases, built around the people at the hackathon, and drop the rule that excluded
papers by judges and teammates. For this set G1 is gone (it stays a flag in `pick_cases.py`, which
still scores only the 50-paper test). This set is **separate from the 50-paper evaluation. Never
quote a hit rate from it**: it has 7 people and up to 21 papers, chosen because the people are in
the room.

**People.** Judges Ahmed Abbasi, Keng Leng Siau, Youngjin Yoo; co-chairs Aron Lindberg, Anna
Sigríður Islind, Ke-Wei Huang; Jeff Nickerson (Stevens professor). Mentors and other professors
at the event are added when the user names them. Each person is resolved to OpenAlex ids by
`people_check.py` and by hand; the ids and the checks are in `people.md`.

**Rule written before any run** (19:20 UTC; I had seen each person's list of 2024–26 titles,
venues and abstract lengths, but no run result):

1. **Papers.** For each person, their works on the resolved id(s) published 2024–2026 that
   (a) have an OpenAlex abstract of at least 100 words, (b) are of type article, conference paper
   or review (no preprint, conference abstract, editorial, book, chapter, dataset, report),
   (c) have at most 8 authors, (d) are not a minitrack or track introduction, call for papers
   or preface (by title), and (e) are not a namesake's work that OpenAlex filed under their id
   (the list is in `people.md`). Works on split-off fragment ids of the same person count. IS venues first, then the rest; within each, most recent publication
   date first, ties by work id. The first **3** per person are run. IS venue = the AIS Basket, or
   a source name containing "Information Systems", "Information Management", "Information &
   Management", "MIS Quarterly", "AIS Electronic Library", "Association for Information Systems",
   "System Sciences", "Global Information Management", "Database Management", "Decision Support
   Systems", "Internet Research", "Electronic Markets" or "Journal of Information Technology".
   (This lets ACM TOIS in by its name; that is accepted, not fixed by hand.)
2. **Hiding.** As in the evaluation: `before_year` = the paper's year; `exclude_work_ids` = the
   paper plus its earlier versions by the evaluation's own rule (works of any of its authors in
   the 5 years before whose title Jaccard similarity is at least 0.5, or at least 0.34 with 2+
   shared authors).
3. **Found.** Strict: the person is in `top_overall[:10]`. On screen: strict, or among the first 5
   of an aspect list. Reported for every paper, with the whole-abstract semantic baseline's rank
   for the same person (the evaluation's `semantic` method, 5-year window).
4. **Showcase.** A paper becomes a showcase run if the person is found on screen, at least one of
   the evidence papers beside them is not an earlier version of the hidden paper (G4), and every
   evidence paper beside them is theirs (identity). Everything else is listed as a miss in
   `candidates.md`, with the reason.

**Area and chair runs.** For each person, a short project written from their research areas as
the profile file states them (`03_SOTA与主题调研/原始检索记录/02_评委与co-chair立场.md`; for Jeff,
who is not in that file, from his own 2024–26 titles). Run twice: without a chair (does the person
come up as a close expert, and with which papers?) and with the person as `chair` (does "Path to
yes" show real co-author paths?). These projects were written to sit in the person's area, so
finding them there proves nothing about accuracy; they show what the screens look like.

**Rating.** These runs show fit and evidence only. Present them in collaborator or reviewer mode,
not supervisor mode, which fades early-career people and puts seniority first. The career band
(early, mid, senior, from the first paper year) is still printed on every card and list row in
every mode; never read it out for a person in the room. No ranking of the people against each
other.

**Which runs are kept** (written at about 20:15 UTC, after the `.7` runs, to state what "keep the
ones that work" meant in practice; it is not a rule written in advance). A run is kept as a showcase only if the person shows (hidden and area
runs: a face, a team member, or found through "Reveal the real authors"; chair runs: at least one
reviewer-team member reachable through a real co-author path), and every evidence paper beside
them is theirs. The others are moved to `demo/misses/` and listed in `candidates.md`.

## Files and commands

| File | What |
|---|---|
| `pick_cases.py` | Applies this rule to `eval/out/`: `python -m demo.pick_cases --md` writes `candidates.json` and `candidates_auto.md` (`--reuse-index` skips the slow index rebuild) |
| `g4_verdicts.json` | Hand verdicts for G4 (suspected earlier versions), with reasons |
| `candidates.md` | The top papers read by hand, the evaluation numbers, the cases chosen, open decisions, and the second set's results and misses |
| `make_showcase.py` | Makes a showcase run with the real pipeline (`proof`, `reviewer`, `story`, `edit`) and saves `app/runs/showcase_<slug>.json`; adds the optional `holdout` block |
| `check_run.py` | Lists every name a run puts on screen with identity signals: `python -m demo.check_run app/runs/showcase_proof.json` |
| `checks.md`, `checks_raw/` | Hand checks of every name on screen; raw listings (`--out-dir demo/checks_raw` writes one file per run) |
| `misses/` | Second-set runs that did not show the person (kept for the record, not for showing) |
| `story_project.txt` | The written project for the story case |
| `people_check.py`, `people_raw.json`, `people.md` | Second set: resolve each person to OpenAlex ids; raw listing; the ids chosen and the checks |
| `people_runs.py`, `people_papers.json`, `people_results.json`, `projects/` | Second set: the paper rule (`select`), all hidden-author runs scored (`hidden`), saving a find (`save-hidden`), area and chair runs; the written area projects |
| `remake_all.py` | Remakes every showcase run on the current pipeline in one go and stops if the pipeline changes meanwhile |
| `replay_check.py` | Replays the live step (paste, run, edit, run again) through the server's own handlers from the cache only and compares with the saved runs |
| `script.md` | The 3-minute click path, numbers to quote, fallback, how to remake the runs |

The IS share and the G4 check in `pick_cases.py` read every cached `/works` response under
`data/cache/openalex/` once (now about 13 GB, many minutes) and keep an index in the file given by
`--index` (default: the system temp folder); no network calls. `check_run.py` no longer uses that
index: it reads each shown person's works through the pipeline's per-author cache. `make_showcase.py` calls the pipeline, so it can spend OpenAlex
budget when something is not cached.

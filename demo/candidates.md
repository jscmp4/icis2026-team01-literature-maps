# Demo candidates: the top papers and the cases chosen

Sat 12 Dec 2026, redone after the pipeline freeze (`2026-12-12.7`, `pipeline.py` sha `b29216d7f5`,
about 20:10 UTC). Rule: [`README.md`](README.md) (gates G1–G4, score S1–S6). Automatic table for
all 50 papers: [`candidates_auto.md`](candidates_auto.md) (regenerate with
`python -m demo.pick_cases --md --reuse-index`; see the note at the end). Hand checks of every
name on screen: [`checks.md`](checks.md).

## First, the numbers across all 50 papers (quote these with any case)

From `eval/results.md`. The evaluation reran all 50 papers on the frozen pipeline
(`2026-12-12.7`, sha `b29216d7f5`), measured 12 Dec:

| Method | Recall@10 [95% CI] | Papers with a real author in the top 10 |
|---|---|---|
| Scholar finder (LLM aspects) | 13.5% [7%, 21%] | 26% |
| Scholar finder, one aspect (ablation) | 15.3% [8%, 23%] | 28% |
| Semantic search, whole abstract | 12.5% [6%, 19%] | 24% |
| Keyword baseline | 2.9% [0%, 7%] | 4% |
| Citation baseline | 1.3% [0%, 3%] | 4% |

- **Against whole-abstract semantic search: no clear difference.** Paired on the same papers:
  +1 point [−5, +8]; better on 4 papers, same on 41, worse on 5. Do not say "we beat semantic
  search".
- **Against keyword and citation ranking: clearly better.** +11 points [+3, +18] and +12 points
  [+5, +19].
- **Splitting into aspects does not add recall.** The same tool with the whole abstract as its one
  aspect scores 15.3%; the paired difference is −2 points [−6, +2] (1 better / 45 same / 4 worse).
  What the split adds is coverage: our top 10 has someone close on 75% of a paper's aspects, against
  62% for whole-abstract search (blind LLM judge; +6 points over the one-aspect ablation;
  `eval/results.md`, "Aspect coverage@10").
- The `.6` and `.7` pipelines fixed the old weakness: the whole-text search now feeds the candidate
  pool, so the earlier "pool cap drops half the authors we reach" is mostly gone (funnel in
  `eval/results.md`: 39% of real authors retrieved, 26% kept in the pool, 15% in the top 10).

My own count with the demo rule (`candidates_auto.md`), which also credits our "faces" (the 5
closest people on an aspect): a real author on our screen for 34% of papers (top 10 overall: 26%),
against 24% in the semantic top 10. We find a real author the whole-abstract search misses on 8
papers (6 after G4); it finds one we do not show on 6.

## Top papers by the rule

6 papers pass all gates on `.7` (4 did on the drafts). Scores in brackets.

### 1. JMIS 2025, `W4413478137`: the proof case (6.52)

"Can Correction Messages Reduce the Spread of Fake News on Social Media? The Impact of Information
Updates on the Effectiveness of Corrections", Kelvin King-Kizito and Diego Escobari.

- **Why it is good.** Both real authors are found, strictly: King-Kizito is #1 overall and #1 on
  "Misinformation Corrections"; Escobari is #3 overall and #3 on the same aspect. The whole-abstract
  search ranks them #16 and #15; keyword and citation do not find them. Same result in the
  evaluation's own `.7` run and in the saved showcase run. Evidence (`.7`, titles deduplicated):
  King-Kizito's JMIS 2021 falsehood-and-correction dynamics paper, an IJIM 2021 paper on
  misinformation during a crisis event, and a HICSS 2021 paper; Escobari's JMIS 2021 and HICSS 2021
  papers and a 2023 World Development paper on electoral fraud. G4 hand check: different studies,
  not earlier versions.
- **Risks.**
  - Both authors land on the *same* aspect (S2 = 0).
  - The screen is mostly political science, psychology and computer science (Rand, Pennycook,
    Berinsky, Bode, Vraga, Porter, Spezzano); IS share of the top 10 is 30%.
  - **Bin Wang (`A5035757377`) is a merged profile** (the UTRGV IS co-author plus unrelated Chinese
    authors: 35 institutions on 30 cached works 2020–2024). `.7` now shows him at UTRGV, the right
    place, as #2 on aspect 1 and the only senior member of the supervisor team. In reviewer mode he is
    struck out as a co-author.
  - Hans K. Klein (Georgia Tech) is #1 on "Large-Scale Twitter Analytics" and in two teams on one
    2021 paper, with nothing since.

### 2. MISQ 2026, `W7222932016` (6.25): new on `.7`, not hand-checked

"Digital Resilience as a Process of Relational Resourcing", Angelos Kostis, Jonny Holmström,
Stefan Haefliger. Holmström is #4 overall and Kostis #9, both strict; the whole-abstract search ranks
them #27 and #25. IS names on screen (Mathiassen, Leidner, Huysman, Penttinen). **G4 risk:** both
have a 2022 paper by the same three authors, "Resilient Users and Emerging Infrastructural Relations:
The Making of Digital Resilience", among their evidence. The rule passes them because each also has
other evidence, but the hand check (is the 2022 paper an earlier version, and does the find hold
without it?) has not been done. Do not use it before that check.

### 3. MISQ 2026, `W7222970592` (5.77): new on `.7`, not hand-checked

"Quo Vadis (IT) Strategy? Rethinking Strategy Within Digital Logic", Piccoli, Lyytinen, Grover.
Piccoli is #3 overall and #1 on "Digital Service Stacks"; the whole-abstract search has him at #11,
just outside its top 10, so the win is thin. Grover is found by both methods (#1 in each).

### 4. MISQ 2026, `W4400433624` (5.43)

Li Pan and Alexander Tuzhilin. Tuzhilin is #2 on "Online Platform Experiments" (on screen only,
#16 overall); the whole-abstract search ranks him #156. No recent IS-venue papers in the top 10.

### 5. JSIS 2025, `W4406063062` (5.00)

Papagiannidis, Mikalef, Conboy. Papagiannidis is #3 on "AI Governance Practices" (on screen only,
#44 overall); the whole-abstract search misses him. Mikalef and Conboy are not found.

### 6. JAIS 2025, `W4406028264` (4.72)

Øvrelid, Bygstad, Hanseth. On `.7` Bygstad is #2 overall (whole-abstract: #13) and Hanseth #3 on
"Digital Infrastructures" (#13 overall; whole-abstract: not found). Thin aspects, so every role
team misses one (S3 = 0). The Rodón split profile seen on the drafts was not rechecked on `.7`.

Dropped by G4, as before: JSIS 2025 `W4410080405` (Kunz's only evidence is the same three
authors' ICIS 2020 version of the paper).

## The cases chosen

| Case | Saved run | What it shows | Rule |
|---|---|---|---|
| a. Proof | `app/runs/showcase_proof.json` | JMIS 2025 held out (`before_year` 2025, `exclude_work_ids` from the test set); both authors in our top 3, missed by whole-abstract search | #1 by score among papers passing G1–G4, on `.7` as on the drafts |
| b. Reviewer and chair | `app/runs/showcase_reviewer.json` | Same paper as a submission: the authors and their co-author are struck out; reviewer team Rand, Spezzano, Bergan, Rath (early-career pick); chair = Jeff Nickerson (placeholder) | Same paper as the proof |
| c. Story | `app/runs/showcase_story.json`, edited: `app/runs/showcase_story_edit.json` | A written IS project crossing CS and psychology (`demo/story_project.txt`). Ming Yin (Purdue, human-AI decision making) is #1 overall and in every team; Aaron Schecter (Georgia, IS) is #1 on Algorithm Aversion and close on 5 of 6 aspects; after the live edit, Andreas Fügener joins every team | Not from the test set; proves nothing about accuracy |
| d. People at the event | `app/runs/showcase_<person>_*.json` (second set below) | Hidden-author finds for Abbasi, Siau and Lindberg; Yoo, Lindberg and Huang come up on projects in their own area; real co-author paths for five chairs | Rule in `README.md`, second set; never a hit rate |

## Open decisions for the team

1. **Chair for case b.** Jeff Nickerson (if he agrees) has no co-author among the reviewers, so
   every path card says "cold invitation"; "Declined" still shows alternates. For a chair with real
   paths, use a people-at-the-event chair run (Yoo, Lindberg, Abbasi). Shichao: OpenAlex has six
   "Shichao Jia" profiles and none at Stevens; send your ORCID or OpenAlex id if you want to be
   the chair.
2. **Which case leads.** Proposal in `script.md`: story live, then the proof from file, then reviewer
   mode; a people-at-the-event run only if that person is in the room and the team wants it.
3. **The MISQ 2026 resilience paper (#2 above)** could be a second proof with IS names on screen,
   but only after a G4 hand check.

## Second set: the people at the event (rule in `README.md`, identities in `people.md`)

**Pipeline.** All runs below were made on the frozen pipeline `2026-12-12.7` (sha `b29216d7f5`),
cache-first, between about 19:40 and 20:00 UTC. The earlier drafts (on `.5`, `cc39976a95`) are
replaced. The draft results differed (for example, Abbasi's hidden paper put him 18th overall on
the drafts; on `.7` he is not in the top 10 overall but is #3 on one aspect).

**Do not quote a hit rate from this set.** 7 people, 21 papers, chosen because the people are in
the room. The 50-paper evaluation above is the only place for rates.

### Hidden-author runs: all 21 papers

The person's paper is hidden (`before_year` = its year; the paper and its earlier versions
excluded, as in the evaluation). "On screen" = first 5 of an aspect list; "top 10 overall" =
strict. Whole-abstract = rank of the person in the evaluation's `semantic` baseline for the same
paper ("not in list" = none of their papers among the 50 closest works).

| Person | Venue | Paper | Our tool | Overall | Best aspect | Whole-abstract |
|---|---|---|---|---|---|---|
| Abbasi | ISR 2026 | `W7155189134` From Lexicons to Large Language Models: A Holistic Evalua… | **on screen** | – | 3 | not in list |
| Abbasi | MISQ 2025 | `W4411136386` Automating in High-Expertise, Low-Label Environments: Evi… | not in pool | – | – | not in list |
| Abbasi | ACM TMIS 2025 | `W4406220636` LLMs and Their Applications in Medical Artificial Intelli… | not in pool | – | – | not in list |
| Siau | ICIS 2026 (AISeL) | `W7222907833` Promoting Active User Co-Repair in Interaction Failure: U… | not in pool | – | – | not in list |
| Siau | Internet Research 2026 | `W7136037253` Medical firms' online Q&A interactions: effect of languag… | **top 10 overall** | 6 | 3 | 2 |
| Siau | JGIM 2026 | `W7118193672` A Qualitative Theory Building Research on Digital Law, Le… | not in pool | – | – | not in list |
| Yoo | ICIS 2025 (AISeL) | `W7127232659` Temporality of Organizational Knowledge in Generative AI … | not in pool | – | – | not in list |
| Yoo | CAIS 2025 | `W4413459717` Digital Transformation in the IS field: GREAT Research Op… | not in pool | – | – | not in list |
| Yoo | JAIS 2024 | `W4390491416` Evolving Epistemic Infrastructure: The Role of Scientific… | not in pool | – | – | not in list |
| Lindberg | HICSS 2026 | `W7154286186` Digital Innovation in Data-Poor and Unstructured Environm… | not in pool | – | – | not in list |
| Lindberg | ICIS 2025 (AISeL) | `W7127225279` Ripples in the Water: How Bots Shape Task Allocation in P… | **top 10 overall** | 6 | 7 | 65 |
| Lindberg | MISQ 2024 | `W4401383674` Discursive Modulation in Open Source Software: How Online… | not in pool | – | – | not in list |
| Islind | AISeL 2026 | `W7164624443` EduChain: Fostering Inclusion Through Blockchain | not in pool | – | – | not in list |
| Islind | HICSS 2026 | `W7154235325` The Foundation-Hierarchy-Boundaries Framework: Architectu… | not in pool | – | – | not in list |
| Islind | SJIS 2025 | `W7125672901` Living with Technology. Data work and smartwatch data tre… | in pool, not close enough | – | – | 58 |
| Huang | MISQ 2026 | `W7222952988` Detecting and Correcting Estimation Bias Caused by Conten… | in pool, not close enough | – | – | 26 |
| Huang | HICSS 2026 | `W7154330038` Corporate Default Prediction Through Text Mining: Integra… | not in pool | – | – | not in list |
| Huang | MISQ 2025 | `W4401384211` Correcting Measurement Error in Regression Models with Va… | not in pool | – | – | not in list |
| Nickerson | ICIS 2026 (AISeL) | `W7222909312` When AI Codes Faster Than Workers Can Verify: Epistemic D… | not in pool | – | – | not in list |
| Nickerson | ICIS 2026 (AISeL) | `W7237394864` Machinic Vision: Machine intelligence as infrastructure | not in pool | – | – | not in list |
| Nickerson | DIS 2025 | `W4412035736` The Image of the Metaverse: A Plurality of Narratives for… | in pool, not close enough | – | – | 12 |

Read plainly: the person was on screen for 3 of 21 papers (2 of them in the top 10 overall);
whole-abstract search had the person in its top 10 for 1 of 21 (Siau, #2). Most misses are "not in
pool": none of the person's own earlier papers came up among the closest papers for any aspect, so
the tool never scored them. Yoo, Islind, Huang and Nickerson were not found on any of their three
papers.

**G4 and identity for the three finds** (evidence = the papers shown beside the person in the
saved `.7` run; all printed names match):
- Abbasi, ISR 2026 (`showcase_abbasi_hidden.json`; #3 on "Psychological Text Analysis"): Textagon
  (ACL 2025), Bias A-head (TrustNLP 2025), automated text assessment in the era of GPTs (ACM TOIS
  2025). Different studies, none with the hidden paper's co-authors. All his (Notre Dame). Pass.
- Siau, Internet Research 2026 (`showcase_siau_hidden.json`; #6 overall, #3 on "Online Investor
  Engagement"): two 2025 papers by the same team (Runyu Wang, Zili Zhang, Siau) on firm–investor
  online Q&A (Electronic Markets; Information Processing & Management) and an SMU eye-tracking paper.
  Different studies by title (no abstracts in OpenAlex), so they pass G4, but the find rests on the
  team's own research stream. Whole-abstract search also finds him (#2), so this is not a win over it.
- Lindberg, ICIS 2025 (`showcase_lindberg_hidden.json`; #6 overall, #7 on one aspect): his own
  earlier work on peer production and Wikipedia routines; none shares an author with the hidden
  paper besides him. Pass. Whole-abstract search ranks him 65th.

### Area runs: a project written in each person's area, no chair

Projects in `demo/projects/<slug>.txt`, written from the profile file. They were written to sit in
the person's area, so a find here shows the screens, not accuracy.

| Person | Comes up? | Where | Kept as showcase |
|---|---|---|---|
| Yoo | yes | #1 overall; #1 on "Digital Innovation Value", #5 on "Generativity Theory"; in every team; card shows LSE | `showcase_yoo_area.json` |
| Lindberg | yes | #4 overall; #4 on "Open-Source Communities", #5 on "Computational Theory Building". Yoo (LSE) is in every team on this project | `showcase_lindberg_area.json` |
| Huang | yes | #5 overall; #7 on one aspect, #10 on another; in the reviewer and collaborator teams | `showcase_huang_area.json` |
| Abbasi | weak | #14 overall, #8 on one aspect: in the List view only, not a face, in no team | no (moved to `demo/misses/`); his chair run is kept |
| Islind | no | #13 overall, not in any aspect's top 10 | no (`demo/misses/`); her chair run is kept |
| Siau | no | not in the pool: none of his papers among the closest for any aspect | no (`demo/misses/`) |
| Nickerson | no | not in the pool on `.7` | no (`demo/misses/`); his chair run is kept |

Why Islind misses: the tool scores each person on their 30 newest works; hers are almost all 2026
sleep-medicine papers, so her data-work papers (SJIS 2025 and earlier) are not read. Documented by
the pipeline session, not fixed. Abbasi dropped from #1 (drafts) to #14 on `.7`.

### Chair runs: same project, the person as chair (reviewer mode, "Path to yes")

Every path below was checked against the cached works: the joint paper exists and lists both people.

| Chair | Contacts | Reviewer-team paths, with one joint paper each | Kept |
|---|---|---|---|
| Yoo | 5 | Ola Henfridsson: 10 joint papers with Yoo (e.g. "The Next Frontiers of Digital Innovation Research", 2024), and via Robert Wayne Gregory and Joe Nandhakumar | `showcase_yoo_chair.json` |
| Lindberg | 5 | Youngjin Yoo: 2 joint papers ("The Unknowability of Autonomous Tools…", 2021), and via Lyytinen (4 with Yoo, 10 with Lindberg), Grisold, Berente | `showcase_lindberg_chair.json` |
| Abbasi | 1 | Isabelle Comyn-Wattiau via Nicolas Prat (8 joint papers with her; 1 with Abbasi: "GALEA", 2025) | `showcase_abbasi_chair.json` |
| Nickerson | 6 | Anita Williams Woolley via Hila Lifshitz-Assaf and Laura Dabbish; Fabrizio Dell'Acqua via Lifshitz-Assaf and Deborah Mateja; Janet Rafner via Pietro Michelucci (a 2018 AAAI workshop report: thin) | `showcase_nickerson_chair.json` |
| Islind | 2 | Claus Bossen via Morten Hertzum (EHR book chapter, 2024); Marta Stelmaszak via Elena Parmiggiani (2021 workshop paper: thin) | `showcase_islind_chair.json` (weak) |
| Huang | 1 contact, none on a reviewer path | – | no (`demo/misses/`) |
| Siau | 0 | – | no (`demo/misses/`) |

The `.5` bug where the chair was offered as an alternate is fixed in `.7`: checked in all chair runs,
the chair appears in no alternate list.

## Note on regenerating `candidates_auto.md`

`pick_cases.py` reads IS venues and co-author lists from an index of cached `/works` responses.
Rebuilding it now means reading about 13 GB, so `--reuse-index` keeps the last index (built at about
20:01 UTC). Works cached since then, and the pipeline's new per-author cache records, are not in it.
That affects only the IS-share part of the score (S5) and the automatic G4 check, which only flags
cases for a hand check.

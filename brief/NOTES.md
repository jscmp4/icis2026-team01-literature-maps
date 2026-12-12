# Insight brief: numbers, sources, open questions

Draft for the team, Sat 12 Dec 2026, evening. Written with Claude. Nothing here is committed.
Numbers are from the final evaluation on the frozen pipeline 2026-12-12.7.

| File | What |
|---|---|
| `insight_brief.md` | **The source.** Edit this, then rebuild. HTML comments in it are editor notes; they do not print. |
| `brief.css` | Print style (A4, two columns; colours from `app/web/app.css`) |
| `build.py` | `python brief/build.py` writes `insight_brief.html` and `insight_brief.pdf`, prints the page count, and warns if Chrome shrank the page to fit (see Space). Needs `markdown`, `pypdf`, `pymupdf`, and Edge or Chrome. |
| `insight_brief.html`, `insight_brief.pdf` | Built files. Do not edit by hand. |

**Space.** The PDF is exactly 2 A4 pages (body 8.95 pt Cambria, tables 7.5 pt, references 6.4 pt).
About one line is free, at the end of §8. An extra line in §6–§7 pushes the §8 heading to the next
column and overflows, so cut something of the same length when you add text there. Cut order if it
goes to 3 pages: the second question under "Theory"; "Earlier versions of a paper are found by title
alone"; the "Supervisor search" sentence; the Elsevier sentence in §6 and its reference.

**Silent shrinking.** If a table is wider than the page, Chrome scales the whole PDF down without
saying so. `build.py` now reads the body font size from the PDF and prints a warning if it is smaller
than in `brief.css`. "body text 8.9 pt (CSS 8.95 pt)" is fine (rounding); anything lower is not.
The Results box tables do not wrap their number columns, so long cells there are the usual cause.

## If the numbers change again

1. Copy the new values into the Results box in `insight_brief.md`: R1–R6 from `eval/results.md`
   (main table, "Aspect coverage@10" and paired comparisons); R7, R8 from its "Band accuracy" and
   "Backups (DP3)" sections; R9, R10 from `eval/llm_direct/results.md` (see the R10 note below);
   R11 from `eval/out/metrics.json`; R12, R13 only if the demo runs are remade.
2. Re-read the DP1–DP5 verdicts in §5: who beats whom, and whether the interval crosses zero.
3. `python brief/build.py` and check it still says 2 pages with no shrink warning.

## Every number in the brief and where it comes from

### Measured (all in the Results box, all measured 12 Dec 2026)

| Row | Value in the brief | Source | Note |
|---|---|---|---|
| Box header | 50 papers, 155 real authors | `eval/results.md`, Set-up | 155 = authors with earlier OpenAlex work |
| R1 | Recall@10: 13.5% [7, 21] / 15.3% [8, 23] / 12.5% [6, 19] / 2.9% [0, 7] / 1.3% [0, 3] | `eval/results.md`, main table; `eval/interpretation.md` | ours / one aspect / whole-abstract / keyword / citation |
| R2 | Hit@10: 26% / 28% / 24% / 4% / 4% | same | |
| R3 | Recall@10 difference, ours minus: −2 [−6, +2]; +1 [−5, +8]; +11 [+3, +18]; +12 [+5, +19] | same, paired comparisons | |
| R4 | Coverage@10: 75% [70, 80] / 69% [64, 75] / 62% [56, 68] / 33% [26, 40] / 19% [14, 25] | `eval/results.md`, "Aspect coverage@10" | blind LLM judge, titles only |
| R5 | Coverage difference: +6 [+2, +10]; +13 [+8, +18]; +42 [+35, +49]; +56 [+50, +62] | same, coverage paired table | |
| Note | better / worse papers 19/6, 28/3, 43/1, 49/0; placebo 11% | same table and the placebo row | "same" counts (25, 19, 6, 1) left out for space |
| Note | 9.1% Recall@10 before rank fusion | `eval/results.md` line ~210; `eval/interpretation.md` | pipeline .2–.5, aspects only |
| R6 | Early-career share: 20% / 23% / 20% / 21% / 0.2% | `eval/results.md`, main table | 0.2% = 1 in 500 top-10 places; rule: first OpenAlex work under 8 years before the last year searched |
| R7 | 7 of 13 scholars | `eval/results.md`, Band accuracy | |
| R8 | 50 of 50 papers; mean 9.3; 114% | `eval/results.md`, "Backups (DP3)" | 114% = the next three's mean fit relative to the removed person's, on that aspect |
| R9 | 737 papers; 71% / 7% / 23% | `eval/llm_direct/results.md`, Test papers column | run 14:12, not on `.7` (it does not depend on our pipeline) |
| R10 | Recall@5 by name: 6% / 10% / 11% | plain LLM: `eval/llm_direct/results.md`; Scholar Finder and whole-abstract: recomputed from `eval/out/` with `eval/llm_direct`'s own `pipeline_numbers()` | **That file still prints 8% for Scholar Finder** (it predates `.7`). Rerun `python -m eval.llm_direct.run --offline` so the file shows 10%. The one-aspect version gets 11.6% by the same measure (not in the brief). |
| R11 | 12.5% / 12.5% (40 papers) | `eval/out/metrics.json`, `team.hit` and `team_reviewer.hit` | `eval/results.md` prints this as 12% |
| R12 | 23 of 24; conflicts all right | `demo/checks.md` | showcase_proof (24 names; one merged profile) and showcase_reviewer; only one run checked by hand |
| R13 | #1, #3 / #16, #15 | `eval/results.md`; `demo/candidates.md`, case 1 | |
| R14 | $0.012–0.014; 27–31 s | `app/backend/README.md` ($0.012, 27 s), `deploy/README.md` (live public-mode run, $0.014, 31 s) | The 37 s web live test and the 12 s one-aspect edit are only in session notes, not in the repo, so they are not quoted. 108 s (old, parallel runs) is not used. |

### From the literature (inline, each with its citation, checked 12 Dec)

| Number | Where | Source |
|---|---|---|
| four of six (ecology) journals; 13 years | §2 | Fox et al. (2017), abstract: decline 2003–2015 at 4 of 6 journals (56% to 37% of invitations producing a review) |
| 42% | §2 | Gartenberg et al. (2026), abstract: *Organization Science* submissions up 42% since ChatGPT's release |

### Settings and design (inline, not results)

| Number | Where | Source |
|---|---|---|
| two years (supervisor search) | §1 | S1, a team member's own story (`notes/shichao/design_principles_draft.md`) |
| four or five reviewers | §1 | Team discussion: journals ask for about five (`AGENTS.md`) |
| seven principles, DP1–DP7 | §3 | `notes/shichao/design_principles_draft.md` |
| three to six aspects; 50 closest works; last five years; 30 most recent papers; three closest papers (weights 0.5/0.3/0.2); three evidence papers; rank fusion (k = 60) | §3, §4 | `notes/shichao/reproducibility_card.md`; `app/backend/pipeline.py` |
| 50 papers, seven AIS Basket journals, 2025–2026, five years before each paper | §5 | `eval/results.md`, Set-up; `eval/README.md` |
| five reviewers with three papers each (plain LLM) | §5 | `eval/llm_direct/results.md`, Set-up |

## References: how each was checked (12 Dec)

Crossref by DOI (title, authors, venue, pages match): Bromham et al. 2016 (10.1038/nature18315);
Cormack et al. 2009 (10.1145/1571941.1572114); Fox et al. 2017 (10.1186/s41073-017-0027-x);
Gartenberg et al. 2026 (10.1287/orsc.2026.ed.v37.n3); Gregor et al. 2020 (10.17705/1jais.00649);
Karimzadehgan & Zhai 2012 (10.1016/j.ipm.2011.09.004); Karimzadehgan, Zhai & Belford 2008
(10.1145/1458082.1458230); Kou et al. 2015 (10.1145/2723372.2723727); Kreutz & Schenkel 2021
(10.1145/3487664.3487673); Lappas et al. 2009 (10.1145/1557019.1557074); Long et al. 2013
(10.1109/ICDM.2013.13); Merton 1968 (10.1126/science.159.3810.56); Peffers et al. 2012
(10.1007/978-3-642-29863-9_29); Schuemie & Kors 2008 (10.1093/bioinformatics/btn006); Sonnenberg &
vom Brocke 2012 (10.1007/978-3-642-29863-9_28); Wegner 1987 (10.1007/978-1-4612-4634-3_9).
arXiv API: Priem et al. 2022 (2205.01833). Charlin & Zemel 2013: the PDF at cs.toronto.edu (first
page read). Prophy and Elsevier pages: loaded (HTTP 200) on 12 Dec; their content was read by the
prior-tools session (`notes/shichao/prior_tools.md`). Abstracts read for the claims made: Fox,
Gartenberg, Kou, Kreutz & Schenkel. Not cited, though in earlier notes: Bromham was "from memory" in
`core_problem.html` and is now checked; Granovetter and Nahapiet & Ghoshal were left out for space.

## Open questions for the team

Resolved on 12 Dec evening: rank fusion is in the frozen `.7` (kept, with the caveat that it was
added after the first results on the same papers); the DP1 verdict now reads "met on coverage, not on
recovery"; the Limitations line says "a senior IS scholar"; times use measured 27–31 s; coverage (R5)
is in, stated as added after the first results with its definition fixed in `eval/README.md` before
any coverage number.

1. **Name.** The brief says "Scholar Finder" (AGENTS.md: settled Saturday). `eval/results.md` writes
   "Scholar finder". Keep it, or add the catchier acronym now?
2. **Authors.** The header lists all four alphabetically by surname. Right people, right order?
   Is the repo link in the header the submission repo?
3. **Interviews.** How many professors did we interview, and do we have their exact words? The DP
   table gives P1–P3 as paraphrases, without quotation marks, and no count.
4. **The demo case (R13).** `demo/README.md` says the selection rule was written after 14 of 50 papers
   were seen. Was this paper among them? No answer yet from the demo session, so the brief says "a
   written scoring rule, drafted partway through the first run, chose the demo case". If the paper
   was not among the 14, that can become "a rule written before it was seen".
5. **R10 file.** Rerun `python -m eval.llm_direct.run --offline` so `eval/llm_direct/results.md` shows
   the 10% the brief quotes (see the R10 note above).
6. **Seniority cut-offs.** R7 uses 8 and 15 years. A post-hoc 10/12 gives 11 of 13 on the same 13
   people, which is not a tuning result. Decide the cut-offs before quoting any band accuracy.
7. **IS-specific evidence on reviewer shortage.** The verified sources are from ecology (Fox) and
   management (Gartenberg). If someone knows an MISQ, ISR or JAIS editorial on reviewer shortage, swap
   it in. Do not cite one without checking it.
8. **Headline.** Coverage (R4–R5) is now the main evidence for DP1, and recall is a secondary,
   not-held-out number. The slides should tell the same story.

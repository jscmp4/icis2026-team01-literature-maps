## What the numbers say (hand-written; final run on pipeline 2026-12-12.7, Sat 12 Dec 2026)

If the generated tables above differ after a rerun, the tables are right and this text needs
updating.

**Two tests, two different answers.**

1. **Finding the real authors (Recall@10).** Our tool finds 13.5% of the real authors, clearly
   more than keyword search (2.9%; +10.5 points, CI +3.5 to +18) and citation ranking (1.3%;
   +12 points, CI +5 to +19). It does **no better than a plain semantic search on the whole
   abstract** (12.5%; +1 point, CI −5 to +7.5). The ablation, the same pipeline with the whole
   abstract as its only aspect, does slightly better than our tool on this test (15.3%; ours −1.8
   points, CI −6 to +2). **On recovering the authors, the aspect split adds nothing.** That is
   expected: the authors wrote that exact text, so a whole-text match finds them best.
2. **Every part of the project covered (coverage@10).** This is the claim the tool is built on.
   Our top 10 has someone close on 75% of a paper's aspects, against 69% for the ablation, 62% for
   whole-abstract search, 33% for keyword search and 19% for citation ranking. **Here the aspect
   split helps: +6 points over the same pipeline without it (CI +2 to +10; 19 papers better, 6
   worse)** and +13 points over whole-abstract search (CI +8 to +18).

**How much to trust the coverage number.** It was added after the recovery results, but its
definition was written into `README.md` before any coverage result was computed, and was not
changed. The judge is blind: anonymous labels, no names, no method, no scores, the same 12 recent
titles for everyone. The controls behave: our top 10 for a *different* paper (placebo) covers 11%
of this paper's aspects. The limits: the aspects are our tool's own, so a method that searched
exactly these aspects has an advantage by design (that is the claim under test, not a neutral
benchmark); the judge is the same model family that wrote the aspects; titles only. One control is
instructive rather than reassuring: the real authors, as a team, cover only 34% of their own
paper's aspects (19% each). New papers combine things their authors had not yet published on, which
is exactly the gap a project lead or chair needs to fill. A team of about 3 is not directly comparable
with a list of 10.

**A threat to the recovery number, stated plainly.** The whole-text search and rank fusion
(pipeline 2026-12-12.6) were added after the first recovery results on these same 50 papers.
Before them (pipeline .2-.5, aspects only), our Recall@10 was 9.1%. The pipeline session tried
several variants on these papers (`app/backend/README.md`), fixed standard reciprocal rank fusion as
the rule before testing it, and did not adopt a variant that scored higher (15.3%). Still, 13.5% is
not a clean held-out number; a fresh set of papers would give one.

**Why every recovery number is low.** Each method searches all of OpenAlex, across fields, for five
years of work. A paper on crowd-based stock prediction competes with psychologists who study the
wisdom of crowds. The real authors are one right answer among many good ones, so strict recovery is
a lower bound and a way to compare methods, not an accuracy score. Counting a past co-author of a
real author as "the right circle" raises our tool to 34% of papers.

**Where the real authors are lost.** Aspect and whole-text searches together retrieve 39% of the
real authors; 26% reach the candidate pool; 25% are scored close; 15% reach the top 10. The pipeline
session's check showed that a larger pool scores more real authors but lifts few into the top 10:
the limit is ranking, not retrieval.

**Experience mix (DP2): target met.** Ranking by citations returns almost no early-career people: 1
in 500 top-10 places (0.2%). Our top 10 is 20% early-career by the shared public rule (23% by the
pipeline's own bands); 84% of our lists include at least one early-career person. The other
fit-based methods sit at 20-23%, so the gain is from ranking by fit instead of fame, not something
only our tool does.

**Backups (DP3).** In all 50 papers, removing the top person leaves 3 or more fitting people on that
person's best aspect (mean 9.3). In 56% of papers one of them is a co-author of the person removed,
the route "path to yes" uses. This shows backups exist in the data, not that they would accept.

**Teams: a miss.** The covering team (mean 3.7 people) includes a real author in 12.5% of the 40
papers with 3+ authors, and never two real authors on different aspects. We do not claim the
covering team "looks like a real team"; the coverage test above is the better test of what the team
is for.

**Bands (DP2): 7 of 13 right, with a pattern.** Three assistant professors are banded "mid" (8-9
years since their first paper: they published during their PhDs) and three recently promoted full
professors are banded "mid" (11-12 years). All three associate professors are right. Moving the early
cut-off from 8 to 10 years would make 10 of 13 right, but that is read off these 13 people, so treat
it as a suggestion for the team, not a result. The 9 scholars from faculty pages still need the
team's confirmation (`band_truth.csv`, column `user_confirmed`).

**Hits are earned, not leaked.** For all 23 real authors found, the evidence papers are their own
earlier, distinct papers (highest title similarity to the test paper 0.24). One case is borderline:
the brand-alliance team's 2022 papers on brand information networks look like an early version of
the same project under another title. Four earlier versions were hidden by title similarity.

**Identity errors seen.** Youngjin Yoo's main OpenAlex profile lists Kangwon National University,
and a one-paper LSE profile shares his ORCID. Siau and Islind have small split profiles. OpenAlex
places Malhotra at Northwestern and Ringel at WU before their moves were recorded. Twice the
semantic baseline found a real author under a second profile with the same name; strict id matching
counts that as a miss.

**Run facts.**
- All 100 pipeline runs (ours and the ablation) are on 2026-12-12.7; rankings identical to .6.
  Rerunning them from the cache takes about 1 s per paper and no network.
- Aspects: `claude-opus-5-5`, low effort, no temperature (current models reject it), produced
  through the local `claude` CLI. Each split is cached by model, prompt and input, so every rerun
  reuses the same aspects.
- Coverage judge: the same model through the local `claude` CLI, 50 calls.
- OpenAlex spend for the evaluation: about $0.85 in all (first full run $0.65 of the daily budget;
  the ablation, the reruns and the coverage evidence about $0.15 of prepaid credit, approved by the
  user).
- Earlier versions are found by title similarity only; the citation baseline counts citations
  received before the test year.

**Not done.** DP4 hand checks (30 "why" lines; identities in 10 top-10 lists) and DP5 (missed
conflicts) from the design-principles table; a fresh held-out test set for a clean recovery number.

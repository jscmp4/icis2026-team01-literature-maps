## What the numbers say (hand-written, first full run, Sat 12 Dec 2026)

The numbers quoted here are from the first full run (12 Dec, about 13:45 machine time). If the
generated tables above differ after a rerun, the tables are right and this text needs updating.

**Headline for the brief.** On 50 recent IS papers, searching only earlier work, Scholar finder
puts at least one real author in its top 10 for 14% of papers (Recall@10 9%). The keyword baseline
and the citation baseline each manage 4% (Recall@10 3% and 1%). The difference with the citation
baseline is clear (+8 points, CI +1 to +15); the difference with the keyword baseline is just short
of it (+6 points, CI 0 to +13). **A plain semantic search on the whole abstract does better on this
test than our tool** (24% of papers, Recall@10 12%; difference −3 points, CI −10 to +4, 8 papers
worse and 2 better). We report that as it is.

**Why every number is low.** Each method searches all of OpenAlex, across fields, for five years of
work. A paper on crowd-based stock prediction competes with psychologists who study the wisdom of
crowds; a paper on GenAI delegation competes with HCI researchers at Microsoft. The real authors are
one right answer among many good ones, so strict recovery is a lower bound and a way to compare
methods, not an accuracy score. Counting a past co-author of a real author as "the right circle"
raises our tool to 20% of papers.

**Where our tool loses them.** The funnel table shows the loss is not in retrieval: the aspect
searches reach 32% of the real authors, as many as the whole-abstract search (33%). Half of those
are then cut by the candidate-pool cap (about 24 authors per aspect, by summed search relevance)
before anyone's own papers are scored. Almost everyone who reaches the pool is scored "close". The
fix to test is a larger pool, for example every author of the 50 works per aspect. It costs more
works requests and embedding time, and `python -m eval.run_eval --rerun-ours` measures it.

**Why the whole-abstract search wins this test.** The real authors are, by construction, the people
whose earlier work matches the whole combination. A whole-text query targets exactly that. Our
aspect view is built to find different people for different parts of a project (DP1), and this
test does not reward that. The ablation that separates the aspect split from our person-level
scoring (`ours_single`: the same pipeline with one aspect = the whole abstract) has not run yet; see
"Next runs".

**Experience mix (DP2): target met against the citation baseline.** Ranking by citations returns
almost no early-career people: 1 in 500 top-10 places (0.2%). Our top 10 is 16% early-career by the
shared public rule (19% by the pipeline's own bands), and 84% of our top-10 lists include at least
one early-career person. Keyword and semantic retrieval sit near 20%: our person score (mean of a
person's 3 closest recent works) slightly favours people with many papers.

**Backups (DP3).** In all 50 papers, removing the top person leaves 3 or more fitting people on that
person's best aspect (mean 9.1). Their fit on that aspect is on average as high as the removed
person's (105%), because the overall order sums fits across aspects. In 78% of papers a co-author of
the removed person is among them, which is the route "path to yes" uses. This shows that backups
exist in the data, not that they would accept.

**Teams: a miss.** The covering team rarely reproduces the real team: a real author is in the
collaborator team for 5% of the 40 papers with 3+ authors, and in the reviewer team for 8%. The
collaborator team averages 2 people because one person is often close on every aspect. We do not
claim the covering team "looks like a real team".

**Hits are earned, not leaked.** We checked the evidence papers behind every hit. They are the real
authors' earlier, distinct papers in the same stream (for example, the fake-news correction team's
2021 paper on falsehoods and corrections on social media). Four earlier versions of test papers were
hidden by title similarity. One hit is borderline: the brand-alliance team's 2022 papers on brand
information networks look like an early version of the same project under another title.

**Bands (DP2), partial.** The four scholars whose rank is public (Abbasi, Siau, Yoo: full
professors; Islind: full professor since 2025) give 3 of 4 right. Islind is banded "mid": her first
OpenAlex paper is from 2014, 12 career years by our rule, so promotion speed and career length
differ. This needs about 6 early-career and mid-career scholars with known rank (see `README.md`).

**Identity errors seen along the way.** Youngjin Yoo's main OpenAlex profile (204 works) lists
Kangwon National University as his last institution, and a one-paper LSE profile shares his ORCID.
Siau and Islind have small split profiles. Twice, the semantic baseline found a real author under a
second profile with the same name, which strict id matching counts as a miss. Evidence lists also
repeat duplicate OpenAlex records of one paper (a 2021 and a 2023 copy of the same title).

**Limits of this run.**
- The pipeline was being edited during the run: our 50 runs come from 10 versions of
  `pipeline.py`. The ranking rule (pool rule, close cut-off 0.40, sum of close fits) is the same in
  all of them; the fit scale changed once (3 papers used 0.60–0.85, the rest 0.63–0.88).
- Aspects come from `claude-opus-5-5` through the local `claude` CLI (low effort, no temperature:
  current models reject it). Each split is cached by input, so a rerun gets the same aspects.
- Earlier versions are found by title similarity only, so a renamed conference version can slip
  through (one borderline case above).
- The citation baseline counts citations received before the test year, so later fame does not leak in.
- Cost of the first full run: about $0.65 of OpenAlex budget for 50 papers and 4 methods
  ($0.009 per pipeline run, $0.003 for the three baselines together). With 3 parallel workers it
  took 35 minutes; 108 s per pipeline run on average, almost all of it embedding on the CPU.

**Next runs (after the daily OpenAlex budget resets at 00:00 UTC, which is midnight in Lisbon).**
1. When `pipeline.py` is frozen: `python -m eval.run_eval --rerun-ours --yes` (about $0.45), so all
   50 runs come from one version.
2. Ablation: `python -m eval.run_eval --methods ours,ours_single,semantic,keyword,citation --yes`
   (about $0.20 more).
3. If the pool cap is raised, rerun step 1 and compare the funnel table.

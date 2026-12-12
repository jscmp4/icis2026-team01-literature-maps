<!--
Insight brief, ICIS 2026 hackathon, Team 01. DRAFT for the team to edit.
Source of brief/insight_brief.html and brief/insight_brief.pdf: run `python brief/build.py`.

Rules for this file:
- Every measured number lives in the Results box (rows R1-R14), with its source file and date.
  The prose refers to rows, so a rerun means editing the box only.
- Numbers are from the final evaluation on the frozen pipeline 2026-12-12.7 (12 Dec 2026).
- Design parameters (3-6 aspects, 50 works, 5 years, 3 papers) are settings, not results; they
  come from notes/shichao/reproducibility_card.md and stay in the text.
-->

<header markdown="1">

# Scholar Finder: who already works on each part of your project?

<p class="sub">Insight brief · Team 01 “Literature maps” · ICIS 2026 Hackathon, Lisbon, 13 December 2026<br>
Luke Bölling, Shichao Jia, Jeff Nickerson, Kinjalk Srivastava · Code, prompts and saved runs: github.com/jscmp4/icis2026-team01-literature-maps</p>

</header>

## 1. The problem: expertise you cannot see

One of us spent two years looking for a PhD supervisor who knew both computer science and psychology. Such people existed. But every search returned one field at a time, and advice came from whoever colleagues happened to know.

The same blindness returns throughout academic work. A track chair needs reviewers; an author must suggest four or five; a project lead needs a co-author for the missing part. None can see who actually works on each part of their project. So they fall back on two proxies: people they know, and people who are famous. **Scholar Finder makes that expertise visible, part by part, with the papers to prove it.**

## 2. Why it matters to IS

**Reviewing capacity is strained.** At four of six ecology journals, the share of review invitations that produced a review fell for 13 years, and people who received more invitations agreed less often (Fox et al., 2017). Generative AI adds load: submissions to *Organization Science* rose 42% after ChatGPT (Gartenberg et al., 2026).

**Cross-field work meets judges who cover one part.** The more disciplines a proposal spans, the lower its chance of funding (Bromham et al., 2016). IS draws on many reference disciplines, so many IS projects cross fields by design.

**Fame concentrates requests.** Choosing by fame repeats the Matthew effect: attention flows to those who already have most (Merton, 1968). They are overloaded and decline, while early-career experts who fit stay unseen.

In IS terms, a field lacks a transactive memory, a shared directory of who knows what (Wegner, 1987). We build one on demand, project by project, from open data.

## 3. Design principles

We state seven principles in the form of Gregor, Kruse & Seidel (2020). DP1–DP3 answer what professors and a mentor told us at the event (P1–P3, M1) and our own story (S1); DP4–DP7 keep the tool honest and usable.

<div class="dp" markdown="1">

| Principle | Mechanism: provide… | Aim: so that… | Rationale |
|---|---|---|---|
| **DP1** Aspect-level matching | an LLM split into aspects the user edits; people ranked per aspect; the smallest covering team | users find someone for every part, not only the main topic | P1: relevance is not one topic; S1 |
| **DP2** Fit, not fame | order by fit only; career bands from public signals, with evidence, as filters only; an early-career pick per reviewer set | requests spread beyond the famous | P2: a set diverse by experience; Merton (1968) |
| **DP3** Backups | the next fitting people for anyone who declines | a shortlist survives declines | P3: extras for rejections; M1 |
| **DP4** Evidence for every name | names only from OpenAlex; three papers beside each; a one-line "why" the LLM writes from those papers only | every suggestion can be checked | LLMs alone cite papers that do not exist (R9) |
| **DP5** Conflict screening | removal of recent co-authors and same-institution people in reviewer mode, with the reason shown | reviewer lists are clean | review integrity |
| **DP6** One engine, role views | one ranking; supervisor, reviewer and collaborator views change only the filters | students, authors, chairs and project leads share one tool | same data, different tasks |
| **DP7** The human decides | a shortlist, not an assignment; public data, no contacts, no person scores; a plain message when nobody is close | users stay accountable; people suggested are treated fairly | publication data shows expertise, not review quality |

</div>

## 4. The artifact

<div class="flow"><span><b>1</b> Paste a project</span><span><b>2</b> Aspects; you edit</span><span><b>3</b> Papers per aspect</span><span><b>4</b> Score each person</span><span><b>5</b> Coverage, a team</span><span><b>6</b> Filters, backups</span></div>

A user pastes a project description, an abstract or an idea. Claude Opus 5.5 splits it into three to six aspects, each a label and a search sentence, which the user can edit. For each aspect, and once for the whole text, semantic search in OpenAlex (Priem et al., 2022) returns the 50 closest works of the last five years. Their authors become candidates, each scored on their own record: we embed their 30 most recent papers (bge-small-en-v1.5) and take a weighted average of the similarity of their three closest papers to each aspect. The overall order fuses the whole-text and per-aspect rankings by reciprocal rank fusion (Cormack et al., 2009).

The screen shows people per aspect, a coverage grid and a small team that covers every aspect. Role views filter the same ranking: career bands in supervisor mode; conflicts removed and an early-career pick in reviewer mode; the next fitting people when someone declines ("path to yes"); a swipe deck for the shortlist. The LLM does only what needs language, splitting the project and explaining each match; retrieval and ranking stay in code that can be checked. Every response is cached, so runs repeat and the demo works offline.

## 5. Evaluation

We ran a technical experiment (Peffers et al., 2012) judged on effectiveness (Sonnenberg & vom Brocke, 2012). Fifty papers from 2025–2026 issues of seven AIS Basket journals go in as new projects, authors hidden. Every method searches only the five years before each paper, with the paper and its earlier versions hidden. Do the real authors come back? They are one right answer among many, so recall is a lower bound for comparing methods. Baselines: whole-abstract semantic search (similar to JANE), keyword search with votes per author, citation ranking, and a plain LLM asked for five reviewers with three papers each.

**DP1, met on coverage, not on recovery.** Our top 10 has someone close on more of a project's aspects than any baseline, and the split itself adds coverage over the same pipeline with the whole abstract as one aspect (R4–R5). We added this measure after the first results, but fixed its definition before computing any coverage number; the LLM judge sees no names or methods. On finding the real authors we beat keyword and citation ranking, match whole-abstract search, and trail the one-aspect version slightly, within noise (R1–R3). So the split finds people for more parts of a project, not more of its authors. Rank fusion was added after the first results on these papers, so our recovery figure is not a clean held-out number. The covering team rarely held a real author (R11). A written scoring rule, drafted partway through the first run, chose the demo case (R13).

**DP2, met against citation ranking; bands are weak.** Citation ranking returns almost no early-career people; ours keeps them in view, as the other fit-based methods do, so the gain comes from ranking by fit (R6). Bands often missed the public rank (R7): papers from the PhD years and fast promotions distort career age.

**DP3, backups exist** on every test paper (R8); whether they would accept is untested.

**DP4–DP5, evidence holds.** A plain LLM named fewer real authors than our tool or whole-abstract search (R10), and many papers it cites as evidence are wrong or missing (R9). Ours are retrieved from each person's own record; the failure left is identity. Conflicts were right in the reviewer run checked by hand (R12). DP6–DP7 are shown in the demo, not tested.

<div class="box" markdown="1">

<p class="boxtitle">Results: every measured number in this brief. Final evaluation on the frozen pipeline 2026-12-12.7; all measured 12 Dec 2026.</p>

| # | 50 papers, 155 real authors | Scholar Finder | One aspect | Whole-abstract | Keyword | Citation |
|---|---|---|---|---|---|---|
| R1 | Recall@10 [95% CI] | 13.5% [7, 21] | 15.3% [8, 23] | 12.5% [6, 19] | 2.9% [0, 7] | 1.3% [0, 3] |
| R2 | Papers with a real author in the top 10 | 26% | 28% | 24% | 4% | 4% |
| R3 | Recall@10 difference [95% CI] | | −2 [−6, +2] | +1 [−5, +8] | +11 [+3, +18] | +12 [+5, +19] |
| R4 | Aspects covered by the top 10 [95% CI] | 75% [70, 80] | 69% [64, 75] | 62% [56, 68] | 33% [26, 40] | 19% [14, 25] |
| R5 | Coverage difference [95% CI] | | +6 [+2, +10] | +13 [+8, +18] | +42 [+35, +49] | +56 [+50, +62] |
| R6 | Early-career share of the top 10 | 20% | 23% | 20% | 21% | 0.2% |

Recall@10: share of a paper's real authors in the top 10 (ours before rank fusion: 9.1%). Coverage: share of its aspects with someone close in the top 10, by a blind LLM judge; placebo (another paper's top 10): 11%. One aspect: our pipeline, whole abstract as the only aspect. Differences: ours minus the method, in points; on coverage ours is better/worse on 19/6, 28/3, 43/1, 49/0 papers. Sources: `eval/results.md`, `eval/interpretation.md`, `eval/out/metrics.json`.

| # | Other checks | Result | Source |
|---|---|---|---|
| R7 | Career band matches the rank on a public faculty page | 7 of 13 scholars | `eval/results.md` |
| R8 | Top person removed: papers with 3+ fitting left; mean left; fit vs the removed | 50 of 50; 9.3; 114% | `eval/results.md` |
| R9 | A plain LLM's 737 cited papers: by the named person / by others / no record | 71% / 7% / 23% | `eval/llm_direct/results.md` |
| R10 | Recall@5 by name: plain LLM / Scholar Finder / whole-abstract search | 6% / 10% / 11% | `eval/llm_direct/`, `eval/out/` |
| R11 | Covering team holds a real author (40 papers): collaborator / reviewer | 12.5% / 12.5% | `eval/out/metrics.json` |
| R12 | Demo-case names checked by hand: identity right; conflicts right | 23 of 24; all | `demo/checks.md` |
| R13 | Demo case (JMIS 2025): its authors' ranks, ours / whole-abstract | #1, #3 / #16, #15 | `eval/results.md`, `demo/candidates.md` |
| R14 | A new project, end to end: OpenAlex cost; time | $0.012–0.014; 27–31 s | `app/backend/, deploy/ README.md` |

</div>

## 6. How it differs from existing work

Aspect-based reviewer matching is not new, and we claim no new algorithm. Prior work matches reviewers to a paper's aspects (Karimzadehgan et al., 2008), picks groups that jointly cover its topics (Karimzadehgan & Zhai, 2012; Long et al., 2013), weights those topics (Kou et al., 2015), adds authority and diversity of experience (Kreutz & Schenkel, 2021) and forms teams that cover required skills (Lappas et al., 2009). TPMS scores paper–reviewer pairs (Charlin & Zemel, 2013); JANE sums whole-abstract similarity per author (Schuemie & Kors, 2008); Prophy ranks experts per topic (Prophy, n.d.); Elsevier's Find Reviewers puts author-suggested names and past reviewers above content match (Elsevier, n.d.).

What differs is the combination and the user. Aspects are written from the project's own text and stay visible and editable; set-coverage methods draw topics from a fixed topic model. The user is whoever holds the project, from student to chair, not only an organiser optimising a conference. Coverage is a grid with papers beside every name, not a term in an objective function. It runs on open data and holds no contact details.

## 7. Limitations

**Identity.** OpenAlex merges and splits people: a senior IS scholar's main profile lists another university, and a merged profile appeared in our demo case. Evidence papers let users catch this; strict id matching undercounts hits for every method.

**A technical experiment, not a field study.** It shows that real experts can be found and that backups exist, not that invitations get accepted or that chairs decide better.

**An LLM we cannot pin down.** Claude Opus 5.5 takes no temperature setting. Answers are cached by model, prompt and input, so reruns repeat, but a fresh split of the same text may differ.

**A narrow test.** IS papers only, with wide intervals; recovery needs a fresh test set. Coverage uses our own aspects, judged by the model family that wrote them, from titles only. Earlier versions of a paper are found by title alone.

## 8. Research potential

**A field study with track chairs.** Randomise submissions between the tool and the usual search. Measure invitation acceptance, time to fill a panel, how evenly requests spread, the early-career share, and editors' ratings of the reviews. **Supervisor search** with doctoral consortium students: do they reach beyond their network?

**Theory.** Does visible expertise reduce reliance on status cues, and so weaken the Matthew effect in reviewing? Does evidence beside a name change trust in algorithmic advice?

**The next AI step.** An LLM reads each candidate paper against each aspect and quotes the supporting sentence, checked by two people.

<section class="refs" markdown="1">

## References

Bromham, L., Dinnage, R., & Hua, X. (2016). Interdisciplinary research has consistently lower funding success. *Nature, 534*(7609), 684–687.

Charlin, L., & Zemel, R. S. (2013). The Toronto Paper Matching System: An automated paper-reviewer assignment system. *ICML Workshop on Peer Reviewing and Publishing Models*.

Cormack, G. V., Clarke, C. L. A., & Buettcher, S. (2009). Reciprocal rank fusion outperforms Condorcet and individual rank learning methods. *SIGIR '09*, 758–759.

Elsevier (n.d.). Find reviewers using Scopus in Editorial Manager. elsevier.support, accessed 12 Dec 2026.

Fox, C. W., Albert, A. Y. K., & Vines, T. H. (2017). Recruitment of reviewers is becoming harder at some journals. *Research Integrity and Peer Review, 2*, 3.

Gartenberg, C., Hasan, S., Murray, A., & Pierce, L. (2026). More versus better: Artificial intelligence, incentives, and the emerging crisis in peer review. *Organization Science, 37*(3), 795–812.

Gregor, S., Kruse, L. C., & Seidel, S. (2020). Research perspectives: The anatomy of a design principle. *Journal of the Association for Information Systems, 21*(6), 1622–1652.

Karimzadehgan, M., & Zhai, C. (2012). Integer linear programming for constrained multi-aspect committee review assignment. *Information Processing & Management, 48*(4), 725–740.

Karimzadehgan, M., Zhai, C., & Belford, G. (2008). Multi-aspect expertise matching for review assignment. *CIKM '08*, 1113–1122.

Kou, N. M., U, L. H., Mamoulis, N., & Gong, Z. (2015). Weighted coverage based reviewer assignment. *SIGMOD '15*, 2031–2046.

Kreutz, C. K., & Schenkel, R. (2021). RevASIDE: Assignment of suitable reviewer sets for publications from fixed candidate pools. *iiWAS 2021*, 57–68.

Lappas, T., Liu, K., & Terzi, E. (2009). Finding a team of experts in social networks. *KDD '09*, 467–476.

Long, C., Wong, R. C.-W., Peng, Y., & Ye, L. (2013). On good and fair paper-reviewer assignment. *ICDM 2013*, 1145–1150.

Merton, R. K. (1968). The Matthew effect in science. *Science, 159*(3810), 56–63.

Peffers, K., Rothenberger, M., Tuunanen, T., & Vaezi, R. (2012). Design science research evaluation. *DESRIST 2012*, LNCS 7286, 398–410.

Priem, J., Piwowar, H., & Orr, R. (2022). OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts. arXiv:2205.01833.

Prophy (n.d.). Referee Finder. prophy.ai/referee-finder, accessed 12 Dec 2026.

Schuemie, M. J., & Kors, J. A. (2008). Jane: Suggesting journals, finding experts. *Bioinformatics, 24*(5), 727–728.

Sonnenberg, C., & vom Brocke, J. (2012). Evaluations in the science of the artificial: Reconsidering the build-evaluate pattern in design science research. *DESRIST 2012*, LNCS 7286, 381–397.

Wegner, D. M. (1987). Transactive memory: A contemporary analysis of the group mind. In B. Mullen & G. R. Goethals (Eds.), *Theories of Group Behavior* (pp. 185–208). Springer.

</section>

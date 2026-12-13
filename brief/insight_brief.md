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
Bushra Alsulayyim, Lorenz Baum, Shichao Jia, Kinjalk Srivastava · Code, prompts and saved runs: github.com/jscmp4/icis2026-team01-literature-maps</p>

</header>

## 1. The problem: expertise you cannot see

One of us spent two years as a PhD student looking for a supervisor in information systems, psychology and qualitative research. Every search returned one field at a time, and advice came from whoever colleagues happened to know. She never found one, and changed her topic.

Her project needed three fields at once, and the few people at the overlap stayed invisible. The same blindness returns throughout academic work. A track chair needs reviewers; an author must suggest four or five; a project lead needs a co-author for the missing part. None can see who actually works on each part of their project. So they fall back on two proxies: people they know, and people who are famous. **Scholar Finder makes that expertise visible, part by part, with the papers to prove it.**

## 2. Why it matters to IS

**Reviewing runs on few people.** About 20% of researchers do 69–94% of all reviews (Kovanis et al., 2016), and 75% of editors call finding reviewers who accept the hardest part of their job (Publons, 2018). Generative AI adds load: submissions to *Organization Science* rose 42% after ChatGPT (Gartenberg et al., 2026).

**Cross-field work meets judges who cover one part.** The more disciplines a proposal spans, the lower its chance of funding (Bromham et al., 2016). IS draws on many reference disciplines, so many IS projects cross fields by design.

**Fame concentrates requests.** Choosing by fame repeats the Matthew effect: attention flows to those who already have most (Merton, 1968). They are overloaded and decline, while early-career experts who fit stay unseen: 55% of early-career researchers in one survey had never been invited to review (McDowell et al., 2019).

In IS terms, a field lacks a transactive memory, a shared directory of who knows what (Wegner, 1987). We build one on demand, project by project, from open data.

## 3. Design principles

We asked the hackathon's professors and a mentor what a finder must do (P1–P3, M1), and one of us lived the problem (S1). Their feedback gave three design principles, stated in the form of Gregor, Kruse & Seidel (2020).

<div class="dp" markdown="1">

| Principle | Problem | Mechanism: provide… | Aim: so that… |
|---|---|---|---|
| **DP1** Relevance is not limited to one topic | real projects span several topics (P1, S1) | an LLM split into three to six aspects the user edits; people ranked per aspect; the smallest team that covers them all | users find someone for every part of a project, not only its main topic |
| **DP2** A pool diverse in experience | the same senior names get every request (P2; Merton, 1968) | a career band (early, mid, senior) from public signals, shown with its evidence; an early-career pick in every reviewer set | early, mid and senior scholars appear side by side |
| **DP3** A deep bench for declines | invitations get declined; chairs struggle to find reviewers (P3, M1) | for anyone who declines, the next fitting people on that aspect, from the same and from other co-author circles | a shortlist survives declines |

</div>

**Three rules keep suggestions checkable.** *Evidence for every name:* names only from OpenAlex, three papers beside each, and a "why" the LLM writes from those papers only. *Fit decides the order:* citations play no part; we never score a person's quality. *Filters, not scores:* bands, role views and conflict screening (reviewer mode drops recent co-authors and same-institution people) only filter one ranking. Public data, no contact details; the user decides.

## 4. The artifact

<div class="flow"><span><b>1</b> Paste a project</span><span><b>2</b> Aspects; you edit</span><span><b>3</b> Papers per aspect</span><span><b>4</b> Score each person</span><span><b>5</b> Coverage, a team</span><span><b>6</b> Filters, backups</span></div>

A user pastes a project description, an abstract or an idea. Claude Opus 5.5 splits it into three to six aspects, each a label and a search sentence, which the user can edit. For each aspect, and once for the whole text, semantic search in OpenAlex (Priem et al., 2022) returns the 50 closest works of the last five years. Their authors become candidates, each scored on their own record: we embed their 30 most recent papers (bge-small-en-v1.5) and take a weighted average of the similarity of their three closest papers to each aspect. The overall order fuses the whole-text and per-aspect rankings by reciprocal rank fusion (Cormack et al., 2009).

The screen shows people per aspect, a coverage grid and a small team that covers every aspect. Role views filter the same ranking: career bands in supervisor mode; conflicts removed and an early-career pick in reviewer mode; the next fitting people when someone declines, from the same and other co-author circles; a swipe deck for the shortlist. The LLM does only what needs language, splitting the project and explaining each match; retrieval and ranking stay in code that can be checked. Every response is cached, so runs repeat and the demo works offline.

## 5. Evaluation

We ran a technical experiment (Peffers et al., 2012) judged on effectiveness (Sonnenberg & vom Brocke, 2012). Fifty papers from 2025–2026 issues of seven AIS Basket journals go in as new projects, authors hidden. Every method searches only the five years before each paper, with the paper and its earlier versions hidden. Do the real authors come back? They are one right answer among many, so recall is a lower bound for comparing methods. Baselines: whole-abstract semantic search (similar to JANE), keyword search with votes per author, citation ranking, and a plain LLM asked for five reviewers with three papers each.

**DP1, met on coverage, not on recovery.** Our top 10 has someone close on more of a project's aspects than any baseline, and the split itself adds coverage over the same pipeline with the whole abstract as one aspect (R4–R5). We added this measure after the first results, but fixed its definition before computing any coverage number; the LLM judge sees no names or methods. On finding the real authors we beat keyword and citation ranking, match whole-abstract search, and trail the one-aspect version slightly, within noise (R1–R3). So the split finds people for more parts of a project, not more of its authors. Rank fusion was added after the first results on these papers, so our recovery figure is not a clean held-out number. The covering team rarely held a real author (R11). A scoring rule written before that paper was seen, not a hand pick, chose the demo case (R13).

**DP2, met against citation ranking; bands are weak.** Citation ranking returns almost no early-career people; ours keeps them in view, as the other fit-based methods do, so the gain comes from ranking by fit (R6). Bands often missed the public rank (R7): papers from the PhD years and fast promotions distort career age.

**DP3, backups exist** on every test paper (R8); whether they would accept is untested.

**The rules: evidence holds.** A plain LLM named fewer real authors than our tool or whole-abstract search (R10), and many papers it cites as evidence are wrong or missing (R9). Ours are retrieved from each person's own record; the failure left is identity. Conflicts were right in the reviewer run checked by hand (R12). Role views and the shortlist are shown in the demo, not tested.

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
| R10 | Recall@5 by name: plain LLM / Scholar Finder / whole-abstract search | 6% / 10% / 11% | `eval/llm_direct/results.md` |
| R11 | Covering team holds a real author (40 papers): collaborator / reviewer | 12.5% / 12.5% | `eval/results.md` |
| R12 | Demo-case names checked by hand: identity right; conflicts right | 23 of 24; all | `demo/checks.md` |
| R13 | Demo case (JMIS 2025): its authors' ranks, ours / whole-abstract | #1, #3 / #16, #15 | `eval/results.md`, `demo/candidates.md` |
| R14 | A new project, end to end: OpenAlex cost; time | $0.012–0.014; 27–31 s | `app/backend/, deploy/ README.md` |

</div>

## 6. How it differs from existing work

Aspect-based reviewer matching is not new, and we claim no new algorithm. Prior work matches reviewers to a paper's aspects (Karimzadehgan et al., 2008), picks groups that jointly cover its topics (Karimzadehgan & Zhai, 2012; Long et al., 2013), weights those topics (Kou et al., 2015), adds authority and diversity of experience (Kreutz & Schenkel, 2021) and forms teams that cover required skills (Lappas et al., 2009). TPMS scores paper–reviewer pairs (Charlin & Zemel, 2013); JANE sums whole-abstract similarity per author (Schuemie & Kors, 2008); Prophy ranks experts per topic (Prophy, n.d.).

What differs is the combination and the user. Aspects are written from the project's own text and stay visible and editable; set-coverage methods draw topics from a fixed topic model. The user is whoever holds the project, from student to chair, not only an organiser optimising a conference. Coverage is a grid with papers beside every name, not a term in an objective function. It runs on open data and holds no contact details.

## 7. Limitations

**Identity.** OpenAlex merges and splits people: a senior IS scholar's main profile lists another university, and a merged profile appeared in our demo case. Evidence papers let users catch this; strict id matching undercounts hits for every method.

**A technical experiment, not a field study.** It shows that real experts can be found and that backups exist, not that invitations get accepted or that chairs decide better.

**An LLM we cannot pin down.** Claude Opus 5.5 takes no temperature setting. Answers are cached by model, prompt and input, so reruns repeat, but a fresh split of the same text may differ.

**A narrow test.** IS papers only, with wide intervals; recovery needs a fresh test set. Coverage uses our own aspects, judged by the model family that wrote them, from titles only.

## 8. Research potential

**A field study with track chairs.** Randomise submissions between the tool and the usual search. Measure invitation acceptance, time to fill a panel, how evenly requests spread, the early-career share, and editors' ratings of the reviews. **Supervisor search** with doctoral consortium students: do they reach beyond their network?

**Theory.** Does visible expertise reduce reliance on status cues, and so weaken the Matthew effect in reviewing?

**The next AI step.** An LLM reads each candidate paper against each aspect and quotes the supporting sentence, checked by two people.

<section class="refs" markdown="1">

## References

Bromham, L., Dinnage, R., & Hua, X. (2016). Interdisciplinary research has consistently lower funding success. *Nature, 534*(7609), 684–687.

Charlin, L., & Zemel, R. S. (2013). The Toronto Paper Matching System: An automated paper-reviewer assignment system. *ICML Workshop on Peer Reviewing and Publishing Models*.

Cormack, G. V., Clarke, C. L. A., & Buettcher, S. (2009). Reciprocal rank fusion outperforms Condorcet and individual rank learning methods. *SIGIR '09*, 758–759.

Gartenberg, C., Hasan, S., Murray, A., & Pierce, L. (2026). More versus better: Artificial intelligence, incentives, and the emerging crisis in peer review. *Organization Science, 37*(3), 795–812.

Gregor, S., Kruse, L. C., & Seidel, S. (2020). Research perspectives: The anatomy of a design principle. *Journal of the Association for Information Systems, 21*(6), 1622–1652.

Karimzadehgan, M., & Zhai, C. (2012). Integer linear programming for constrained multi-aspect committee review assignment. *Information Processing & Management, 48*(4), 725–740.

Karimzadehgan, M., Zhai, C., & Belford, G. (2008). Multi-aspect expertise matching for review assignment. *CIKM '08*, 1113–1122.

Kovanis, M., Porcher, R., Ravaud, P., & Trinquart, L. (2016). The global burden of journal peer review in the biomedical literature: Strong imbalance in the collective enterprise. *PLOS ONE, 11*(11), e0166387.

Kou, N. M., U, L. H., Mamoulis, N., & Gong, Z. (2015). Weighted coverage based reviewer assignment. *SIGMOD '15*, 2031–2046.

Kreutz, C. K., & Schenkel, R. (2021). RevASIDE: Assignment of suitable reviewer sets for publications from fixed candidate pools. *iiWAS 2021*, 57–68.

Lappas, T., Liu, K., & Terzi, E. (2009). Finding a team of experts in social networks. *KDD '09*, 467–476.

Long, C., Wong, R. C.-W., Peng, Y., & Ye, L. (2013). On good and fair paper-reviewer assignment. *ICDM 2013*, 1145–1150.

McDowell, G. S., Knutsen, J. D., Graham, J. M., Oelker, S. K., & Lijek, R. S. (2019). Co-reviewing and ghostwriting by early-career researchers in the peer review of manuscripts. *eLife, 8*, e48425.

Merton, R. K. (1968). The Matthew effect in science. *Science, 159*(3810), 56–63.

Peffers, K., Rothenberger, M., Tuunanen, T., & Vaezi, R. (2012). Design science research evaluation. *DESRIST 2012*, LNCS 7286, 398–410.

Priem, J., Piwowar, H., & Orr, R. (2022). OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts. arXiv:2205.01833.

Publons (2018). *Global State of Peer Review 2018*. Clarivate Analytics.

Prophy (n.d.). Referee Finder. prophy.ai/referee-finder, accessed 12 Dec 2026.

Schuemie, M. J., & Kors, J. A. (2008). Jane: Suggesting journals, finding experts. *Bioinformatics, 24*(5), 727–728.

Sonnenberg, C., & vom Brocke, J. (2012). Evaluations in the science of the artificial: Reconsidering the build-evaluate pattern in design science research. *DESRIST 2012*, LNCS 7286, 381–397.

Wegner, D. M. (1987). Transactive memory: A contemporary analysis of the group mind. In B. Mullen & G. R. Goethals (Eds.), *Theories of Group Behavior* (pp. 185–208). Springer.

</section>

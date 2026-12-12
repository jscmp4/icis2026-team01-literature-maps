# Prior tools: does this already exist?

Sat 12 Dec 2026, evening. For the Q&A on Sun 13 Dec. Web reading only; I signed up for nothing and tried none of the tools by hand.

**Confidence tags.** **[H]** primary source read. **[M]** secondary source, abstract or search summary. **[L]** my inference.
**"Not stated"** means the pages I read do not say it. It does not prove the tool lacks it.

## Bottom line

- **The TPMS comparison is easy to answer.** The 2013 system gives one score per paper and reviewer. **[H]** ([Charlin & Zemel](https://www.cs.toronto.edu/~zemel/documents/tpms.pdf))
- **"Computer science already has this" is partly true, and we should say so.** Splitting a paper into topics and picking reviewers who cover them is published research from 2008 to 2015 (section 3), and Prophy sells per-topic expert ranking today ([Prophy](https://prophy.ai/referee-finder/)). **[H]**
- **Do not say "first" or "nobody does aspects".** Our difference is the combination, who it serves, and that the user can check and edit it. **[L]**

## (c) "Isn't this just TPMS?"

Say:

> "TPMS gives a conference chair one expertise score for each paper and reviewer, then assigns reviewers under workload limits; even its topic-model version boils a paper down to that one number. We split your project into parts you can edit, show who is close on each part with the papers to prove it, and suggest a small team that covers them all, for reviewers, supervisors or co-authors."

Backing: scoring by word counts or LDA topics, and an assignment objective with only per-paper and per-reviewer limits ([TPMS paper](https://www.cs.toronto.edu/~zemel/documents/tpms.pdf)) **[H]**.

If the follow-up is "but computer science has done aspects and coverage":

> "Yes: multi-aspect reviewer assignment dates to 2008 and Prophy ranks experts by topic today. We claim no new algorithm; we put the aspects, the coverage and the evidence in front of the person who has to choose, on open data."

## (b) What is new in ours, and where we overlap (five lines)

1. **Not new:** splitting into aspects and choosing people who jointly cover them ([Karimzadehgan & Zhai 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3375698)), or forming a team that has all required skills ([Lappas et al. 2009](https://research.ibm.com/publications/finding-a-team-of-experts-in-social-networks)). **[H]**
2. **Not new:** our score (closest 3 papers) is nearly Semantic Scholar's 2023 reviewer score, an average over the 3 closest papers ([v1, section 4.4](https://arxiv.org/html/2301.10140v1)); conflict flags, evidence papers and seniority filters ship already ([Prophy](https://prophy.ai/referee-finder/)). **[H]**
3. **Closest overlap:** Prophy lets users choose topics and ranks experts for each on multi-disciplinary submissions; its page does not state that it builds one team covering them all ([Prophy](https://prophy.ai/referee-finder/)). **[H]**
4. **Different:** you edit the aspects, see people against aspects, and get a covering team with 3 papers and a one-line "why" per name; among the candidates our search returns, fit alone sets the order, whereas Elsevier ranks "suggested by the author" and "reviewed for this journal" above content match ([Elsevier](https://www.elsevier.support/publishing/answer/find-reviewers-using-scopus-in-editorial-manager)). **[H]** for Elsevier; **[L]** that no tool I read offers the whole set.
5. **Different in packaging, not method:** most shipping tools serve editors, chairs or funders (table below); ours serves the person who has the project, on open OpenAlex data, for supervisor, reviewer and co-author searches. Free tools for anyone do exist ([JANE](https://jane.biosemantics.org/faq.php), [ReviewerNet](https://arxiv.org/abs/1903.08004)). **[L]**

## (a) Comparison table

Sources and confidence for each row are in section 1.

### How they match

| Tool | Input | Matching | Splits into aspects? | Builds a covering team? |
|---|---|---|---|---|
| **TPMS** (2013) | Submissions; reviewers' papers; optional self-scores | Word-count language model or LDA; regression on self-scores | No: one score per pair | No: score sum under load limits |
| **OpenReview** | Submissions; reviewers' profile papers | SPECTER2+SciNCL and other embeddings; max over a reviewer's papers | Partly: MFR model uses hidden "facets", scores the best one | No coverage rule stated |
| **Elsevier Find Reviewers** | Manuscript metadata; keywords | Scopus similar works, then ranked signals | Not stated (filters for broad papers) | Not stated |
| **WoS Reviewer Locator** | Manuscript (keywords, abstract) | Publications, citations, peer reviews | Not stated | Not stated |
| **ScholarOne / Editorial Manager** | The submission in the system | Plug-ins: WoS, Elsevier, Prophy | Depends on plug-in | Not stated |
| **Springer Nature Reviewer Finder** | Title, authors, abstract, keywords | Similar publishing profile (WoS data) | Not stated | Not stated |
| **JANE** (2008) | Title/abstract or keywords | Text similarity to 50 PubMed articles, summed per author | No | No |
| **Prophy** | Manuscript or grant proposal | Semantic vector over 170,000+ concepts | **Yes:** choose topics, experts ranked for each | Not stated |
| **Dimensions** | Abstract | Extracted concepts, editable, matched on papers and grants | No: concepts go into one query | Not stated |
| **Semantic Scholar Peer Review API** | Submissions and reviewer ids | Mean SPECTER distance to reviewer's 3 closest papers | No | No |
| **ReviewerNet** (open source) | A few seed papers chosen by the user | Citation and co-authorship graph, no text analysis | No | User picks by hand |
| **Ours** | Pasted project text | OpenAlex semantic search per aspect, then embeddings of each person's recent papers | **Yes:** 3 to 6, editable | **Yes:** greedy set cover |

### Safeguards and access

| Tool | Conflicts of interest | Seniority / diversity control | Evidence per name | Open? Who uses it |
|---|---|---|---|---|
| **TPMS** | Named as a constraint; no detection rule given | None stated | Not stated | Central service; conference organisers |
| **OpenReview** | Profile and co-authorship rules, choice of policies and years | None stated | Not stated | Code open (MIT); venues on OpenReview |
| **Elsevier** | Drops co-authors of last 3 years; highlights same country or institution | h-index filter | Profile, matching works | Closed; editors of Elsevier journals |
| **WoS Locator** | Flags co-author and organisation conflicts | Not stated | Publication and review history | Closed; "contact sales" |
| **Springer Nature** | Flags authorship, co-authorship, affiliation | Not stated | Research background on expand | Closed; editor log-in |
| **JANE** | None stated | None stated | Each author's matching articles | Free for anyone |
| **Prophy** | Co-authorship, affiliation, institutional links | Career stage, h-index, gender, country | Relevant articles and reasoning | Closed; publishers and funders |
| **Dimensions** | Same organisation; co-authored in last 3 years | Not stated | Publications, grants, match score | Closed; subscription |
| **S2 Peer Review API** | Yes/no: ever co-authored | None stated | Not stated | Not in current docs |
| **ReviewerNet** | Shown visually | Career timeline | Papers behind each choice; substitutes | Free, open source |
| **Ours** | Co-authorship (5 years) or same institution | Band with its evidence; one early-career reviewer | 3 papers and a "why" line | Prototype; public data |

"Ours" describes [app/CONTRACT.md](../../app/CONTRACT.md) and `app/backend/` as written; I did not run it.

## 1. Tool by tool, with sources

### Toronto Paper Matching System (TPMS)
Source: [Charlin & Zemel, ICML 2013](https://www.cs.toronto.edu/~zemel/documents/tpms.pdf), read in full **[H]**.
- Scores come from each reviewer's published papers: a word-count language model or LDA (30 topics). With elicited self-assessed expertise scores, supervised regression. **[H]**
- Assignment is an optimisation: each paper gets a set number of reviewers, each reviewer has a maximum load; "expertise is the sole factor". No topic-coverage constraint, no seniority or diversity rule. **[H]**
- Used by NIPS, ICML, UAI, AISTATS, CVPR, ICCV, ECCV and others as of 2013. **[H]**
- A later benchmark says the exact implementation is not public ([Stelmakh et al.](https://arxiv.org/abs/2303.16750)). **[H]**
- Useful for Q&A: in that benchmark every algorithm tested, TPMS included, ordered 12–30% of easy paper pairs and 36–43% of hard pairs wrongly ([same](https://arxiv.org/abs/2303.16750)). This is why evidence beside each name matters. **[H]** (computer-science data)

### OpenReview affinity scores
- Models include SPECTER2+SciNCL (recommended), SPECTER2 and SPECTER+MFR ([setup docs](https://docs.openreview.net/how-to-guides/paper-matching-and-assignment/how-to-do-automatic-assignments/how-to-setup-paper-matching-by-calculating-affinity-scores-and-conflicts)). **[H]**
- By default a reviewer's score is the maximum similarity over their papers. MFR represents each paper with several "facet" vectors, because one vector loses distinct key areas, and scores a reviewer against the most similar facet ([README](https://github.com/openreview/openreview-expertise), MIT licence). **[H]** So OpenReview already has a form of multi-facet matching; facets are not shown or edited by anyone. **[L]**
- Conflicts come from profile history, relations and publications, with Default, NeurIPS and Comprehensive policies ([setup docs](https://docs.openreview.net/how-to-guides/paper-matching-and-assignment/how-to-do-automatic-assignments/how-to-setup-paper-matching-by-calculating-affinity-scores-and-conflicts)). **[H]**
- The matcher sets demand, load and solver; I saw no coverage or seniority setting ([run docs](https://docs.openreview.net/how-to-guides/paper-matching-and-assignment/how-to-do-automatic-assignments/how-to-run-a-paper-matching), [matcher](https://github.com/openreview/openreview-matcher)). **[H]**

### Elsevier Find Reviewers (formerly Reviewer Recommender), in Editorial Manager
- Takes 1,000 researchers of similar papers, filters conflicts, shows the top 100 ([support page](https://www.elsevier.support/publishing/answer/find-reviewers-using-scopus-in-editorial-manager), [quick-start guide, beta, undated](https://supportcontent.elsevier.com/Support%20Hub/Journals/29385_RR_Quick_Start_Guide_for_EM_4666.pdf)). **[H]**
- Ranking signals in order of importance: suggested by the corresponding author; has reviewed for this journal; content match score; years active; h-index; citations, publication count, board membership ([support page](https://www.elsevier.support/publishing/answer/find-reviewers-using-scopus-in-editorial-manager)). **[H]**
- Drops the manuscript's authors and their co-authors of the past three years; highlights same country or institution. For broad manuscripts it advises filtering or keyword search, not splitting ([same](https://www.elsevier.support/publishing/answer/find-reviewers-using-scopus-in-editorial-manager)). **[H]**
- Also warns about pending reviews and author-opposed names ([2023 post](https://www.elsevier.com/connect/recap-and-recent-enhancements-to-find-reviewers)); Elsevier advises editors to include early-career reviewers ([2025 post](https://www.elsevier.com/connect/supporting-you-in-finding-the-best-reviewer-candidates)). **[H]**

### Clarivate Web of Science Reviewer Locator
- Searches publications, citations and peer reviews over 28 million+ authors; flags organisational and co-author conflicts; shows publication, editorial and review history; sold through "contact sales" ([Clarivate](https://clarivate.com/academia-government/scientific-and-academic-research/publisher-solutions/web-of-science-reviewer-locator/)). **[H]**
- Inside ScholarOne it searches on keywords and abstract and returns up to 30 names from the last five years ([Sage editor guide](https://www.sagepub.com/journals/information-for-editors/peer-review-sage-track-training-resources/using-sage-tracks-reviewer-locator); the page blocked my fetch, so from the search summary). **[M]**

### ScholarOne and Editorial Manager suggestions
- These are submission systems; the matching is mostly a plug-in. ScholarOne offers Reviewer Locator ([Sage](https://www.sagepub.com/journals/information-for-editors/peer-review-sage-track-training-resources/using-sage-tracks-reviewer-locator)) **[M]**; Editorial Manager offers Elsevier's tool on Elsevier titles ([Elsevier](https://www.elsevier.support/publishing/answer/find-reviewers-using-scopus-in-editorial-manager)) **[H]**; Prophy plugs into both ([Prophy](https://prophy.ai/referee-finder/)) **[H]**.
- ScholarOne also has its own "Reviewer Recommender" that uses system data such as invitation history (search summary only; its support page did not load). **[L]**
- ScholarOne is now listed as a [Silverchair](https://www.silverchair.com/) product. **[M]** The [Aries](https://www.ariessys.com/) (Editorial Manager) home page describes no matching engine of its own. **[M]**

### Springer Nature Reviewer Finder (not on the list, but relevant)
- Editors enter title, authors, abstract and keywords; it returns researchers whose publishing profile resembles the authors' work, from Web of Science data, sorted by relevance, with conflict flags ([Springer Nature](https://www.springernature.com/gp/editors/resources-tools/reviewer-finder)). **[H]**

### JANE (Journal/Author Name Estimator)
- Finds the 50 PubMed articles most similar to your title or abstract (Lucene) and sums their similarity per author ([FAQ](https://jane.biosemantics.org/faq.php)). **[H]**
- Free; lists each suggested author's matching articles ([JMLA review, 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6300233/)). No aspects, team, conflicts or seniority stated. **[H]**

### Prophy Referee Finder (closest commercial overlap)
- "Proper experts for each topic of an interdisciplinary manuscript or proposal." The FAQ says you can choose which topics to analyse and it ranks experts for each ([product page](https://prophy.ai/referee-finder/)). **[H]** (vendor claim, not tested)
- 106M+ researcher profiles; conflicts from co-authorship and affiliation; balances gender, geography, seniority and industry; each name has relevant articles and the reasoning; skips authors with no paper in two years ([same](https://prophy.ai/referee-finder/)). **[H]**
- Semantic vector over an ontology of 170,000+ concepts; says it does not boost for prestige or career stage ([blog](https://www.prophy.ai/blog/how-prophy-matches-manuscripts-to-expert-reviewers-the-core-recommendation-engine/)). **[H]** So "fit decides, not fame" is not unique to us either.

### Dimensions Reviewer Finder (not on the list, but relevant)
- Paste an abstract; extracted concepts can be edited, then experts are matched on publications and grants; conflict checks; subscription ([product page](https://dimensions.digital-science.com/products/all-products/reviewer-finder/)). **[H]**
- The API takes one weighted concept list and returns experts by relevance; conflicts are same organisation, or papers co-authored in three years ([docs](https://docs.dimensions.ai/dsl/expert-identification.html)). **[H]**

### Semantic Scholar-based tools
- **Peer Review API:** binary co-authorship conflict flag, and a match score that is the average SPECTER distance to the reviewer's three most similar papers ([paper v1, 2023](https://arxiv.org/html/2301.10140v1)). **[H]** The section is gone from [v2 (2025)](https://arxiv.org/html/2301.10140v2) and the [API page](https://www.semanticscholar.org/product/api) does not list it. **[M]**
- **ReviewerNet:** built on the Semantic Scholar corpus. You give seed papers; it shows citations, co-authorship, careers and conflicts, lists the papers behind each chosen reviewer and suggests substitutes if one declines ([paper](https://arxiv.org/abs/1903.08004)). **[H]** This overlaps with our co-author circles and backup reviewers.
- A small open-source example of paste-abstract matching over conference authors: [mott-lab/reviewer-finder](https://github.com/mott-lab/reviewer-finder) (not built on Semantic Scholar as far as its README says). **[M]**

### Supervisor finders
- [Researcher Next](https://researchernext.com/) ranks supervisors from a description of your background and explains each match; the page says its profiles are still illustrative sample data. **[H]**
- [SupervisorMatch](https://www.supervisormatch.com/) matches on your CV, goals and publications. **[H]**
- [ApplyKite](https://www.applykite.com/phd-supervisor-finder) searches professors' papers from a short interest statement (search summary; page blocked). **[M]**
- For the two pages I read, neither states aspect splitting, teams or per-person evidence papers. **[H]**

## 2. 2026 items that match on several topics at once

- **Prophy's per-topic ranking** (live product page; launch date of the feature not stated). See above. **[H]**
- **P2R** (April 2026): LLM profiles separate Topics, Methodologies and Applications, then an LLM committee scores candidates. The abstract states no covering team ([arXiv](https://arxiv.org/abs/2604.05866)). **[H]** (abstract only)
- **ResearchConnect** (2026): AI platform for forming interdisciplinary research teams, tested on 250 NSF award summaries ([Advanced Intelligent Systems](https://doi.org/10.1002/aisy.202501399)). The page blocked my fetch. **[M]** Worth knowing for the co-author use case.

I found no 2026 product that does all of: editable aspects, people per aspect with evidence, and a covering team. Search results are not exhaustive. **[L]**

## 3. The research behind "CS already has this"

| Work | What it does | Confidence |
|---|---|---|
| [Karimzadehgan, Zhai & Belford, CIKM 2008](https://doi.org/10.1145/1458082.1458230) | Matches reviewers on multiple aspects instead of the whole paper; measures aspect coverage | **[M]** abstract |
| [Karimzadehgan & Zhai, IP&M 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3375698) | Integer programme picks a committee whose combined expertise covers each paper's subtopics, with optional conflict constraint | **[H]** |
| [Kou et al., SIGMOD 2015](https://doi.org/10.1145/2723372.2723727) | Picks a reviewer group by weighted coverage of the paper's topics | **[M]** abstract |
| [Lappas, Liu & Terzi, KDD 2009](https://research.ibm.com/publications/finding-a-team-of-experts-in-social-networks) | Team that has all required skills and works well together in a social network | **[H]** abstract |

## 4. The Electronic Markets paragraph

**Most likely:** Rainer Alt, ["Electronic Markets on academic supply chains"](https://doi.org/10.1007/s12525-017-0258-1), *Electronic Markets* 27(2), 91–96, 2017. **[H]** for the content, **[L]** that it is the one our teammate saw: please ask them.

- Under "Potentials for improvement", the paragraph "Decision support for allocation tasks" says AI could add functions to review systems for allocating reviewers to submissions. It cites Price & Flach (2017), who treat this as a combinatorial allocation problem solved with score matrices from information retrieval and machine learning. **[H]**
- The aims given are less editor work and invitations that reviewers are more likely to accept. It is about editorial systems allocating reviewers, not about authors suggesting them, and it does not mention aspects or coverage. **[H]**
- Possible pitch line: "Electronic Markets was asking for this kind of help in 2017."

Also checked: [Schryen et al. 2025](https://doi.org/10.1007/s12525-025-00754-2) mentions that GenAI may streamline peer review, and I found no passage on suggesting reviewers **[H]**. [Matt et al. 2017](https://doi.org/10.1007/s12525-017-0247-4) on social peer review came up too; I could not read its full text **[M]**.

## Not checked

- TPMS as it runs today: I read only the 2013 paper.
- Closed products' internals. Vendor pages describe features; nothing here tests whether they work.
- The ScholarOne support page, Sage and Taylor & Francis editor guides, Kou et al. full text, ResearchConnect and ApplyKite pages (blocked or unreadable).
- Pages were read on 12 Dec 2026, several through a page-fetch tool that returns extracts. Re-open the Prophy page before quoting it on stage.

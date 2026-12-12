# SOTA: (G) AI for Peer Review and (H) Transparency and Governance of AI-Assisted Research (2025–2026, newest first)

Research date: 2026-12-11. Scope: public web only. About 45 search/fetch calls.
Confidence labels: **High** = primary source read in this session (arXiv abstract page, official policy page or blog fetched). **Medium** = primary URL found but read only via search-engine summary, or reputable secondary coverage. **Low** = title or snippet only, vendor marketing, or unverified.
Re-confirmation of items from the earlier session: all 7 re-confirmed (see G1). "Google Deep Review" is now identified (see G1).

---

## G1. Strongest current AI-for-peer-review systems and initiatives (capabilities + published evaluations)

### Takeaway
By late 2026 AI review is past the pilot stage at large CS venues. AAAI-26 gave one labelled AI review to ~23K papers. NeurIPS 2026, ICML 2026 and ICLR 2025 ran randomized experiments. Google (Deep Review), Stanford/Ng (Agentic Reviewer), UChicago (OpenAIReview) and several startups offer pre-submission "AI referees". The best-evidenced uses are (a) **feedback on reviews** (ICLR 2025 agent) and (b) **targeted error detection** (math, numerics, citations). Producing a full review that substitutes for a human is the weakest-evidenced use.

### Cited Findings

**Conference-scale deployments and experiments (newest first)**
- **NeurIPS 2026 AI-Assisted Reviewing Experiment.** Opt-in. Reviewers are randomly assigned to unassisted, open-ended-LLM or structured-LLM conditions. Assisted reviewers must use only the experiment's interface. ACs judge reviews blind to condition. Chairs: Joydeep Biswas and Laurent Charlin. Outside the experiment the Main Track handbook bans reviewer LLM use except via the sanctioned tool. No results found yet (as of 2026-12-11). — [NeurIPS 2026 experiment page](https://neurips.cc/Conferences/2026/ai-reviewing-experiment); [Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook) (Medium)
- NeurIPS 2026 scale context: 30,709 valid main-track submissions (up from 21,575 in 2025), 30,851 reviewers, 3,257 ACs, 7,899 accepted (25.7%). 8 individuals had >20 first-author submissions (0 in 2025). — [NeurIPS blog, 2026-12-04](https://blog.neurips.cc/2026/12/04/reflections-on-the-neurips-2026-main-track-review-process/) (High for the numbers. The post's AI sections were too long to read: 940K chars.)
- **ICML 2026 randomized policy experiment** (Kim, Vaughan, Shah, Dudík et al., arXiv 2609.19420, Sept 2026). Setting: >24,000 papers and 17,000 reviewers. Reviewers were randomized to a "conservative" policy (no LLM) or a "permissive" policy (limited LLM). Results: near-zero effect on decisions, scores and confidence; permissive-policy reviews were 5.5–7% longer. Noncompliance was substantial: 22.5% of conservative-arm reviewers used an LLM anyway, and 36.5% of permissive-arm reviewers made a disallowed use (survey N=1,486). — [arXiv 2609.19420](https://arxiv.org/abs/2609.19420) (High)
- **AAAI-26 AI Review Pilot** (Biswas et al., arXiv 2604.13940, Apr 2026). All 22,977 papers in the full review phase got one clearly labelled AI review from a custom multi-stage system. Benchmark: average recall gain of +0.21 over a single-prompt LLM baseline, significant on every criterion. Survey: AI reviews were preferred over human reviews on 6 of 9 quality metrics. Weaknesses: overemphasis on minor issues (Δ −0.38) and technical errors in the review (Δ −0.22). 53.9% found the AI reviews useful; 61.5% expect future usefulness. The authors frame AI as a complement, not a substitute. — [arXiv 2604.13940](https://arxiv.org/abs/2604.13940) (Medium: search summary of primary)
  - AAAI slides: cost <1 USD per paper, all reviews generated in <24h. Listed challenges include errors reading equations and tables. — [AAAI-26 pilot slides PDF](https://aaai.org/wp-content/uploads/2026/01/The-AAAI-2026-AI-Assisted-Peer-Review-Pilot-Program.pdf) (Medium)
- **ICLR 2025 Review Feedback Agent RCT** (Thakkar, Yuksekgonul, Zou et al., arXiv 2504.09737). A multi-LLM agent flagged vague critiques, questions already answered in the paper, and unprofessional remarks. Design: 22,467 reviews in the treatment arm vs 22,364 in control. Results: 26.6% of treated reviewers updated their reviews, incorporating 12,222 feedback items. Updated reviews were about 80 words longer. Blinded ML researchers judged the feedback to have improved review quality in 89% of cases. Code is open: github.com/zou-group/review_feedback_agent. — [arXiv 2504.09737](https://arxiv.org/abs/2504.09737); [ICLR blog 2025-04-15](https://blog.iclr.cc/2025/04/15/leveraging-llm-feedback-to-enhance-review-quality/) (Medium. The blog gives 18,946 reviews receiving feedback, versus ">20K" in the paper title.)
- **Agents4Science 2025** (Stanford, 22 Oct 2025): the first venue where AI was both author and reviewer. 315 submissions, 62 desk-rejected, 48 accepted. Three AI reviewers scored each paper (1–6), calibrated on ICLR 2022/2025 papers; their mean pairwise Pearson correlation was 0.48. Authors disclosed AI involvement across 4 stages. Submitted papers contained hallucinated references and overclaims; one AI reviewer caught a citation to a non-existent model. — [Bianchi et al., arXiv 2511.15534](https://arxiv.org/abs/2511.15534); [Science News](https://www.sciencenews.org/?p=3161586) (Medium). An informal third-party analysis says all AI reviews gave top confidence and 49% of papers had a ≥3-point gap between AI reviewers. — [sanand0 datastory](https://sanand0.github.io/datastories/ai-agents-for-science) (Low)

**Pre-submission / author-facing "AI referees"**
- **Google Deep Review** (verified). A public tool from Google Research, released 14 Oct 2026, that grew out of the **Paper Assistant Tool (PAT)**. It splits long technical documents into sections and reviews them in parallel with agents. A synthesis agent merges the findings and uses Google Search to check for hallucinations. It flags math errors, logical gaps and unsupported claims. Free quota: 2 reviews/week. Sources conflict on which file types it accepts. — [R&D World](https://www.rdworldonline.com/google-launches-deep-review-ai-tool-to-help-researchers-catch-manuscript-errors/); [GIGAZINE](https://gigazine.net/gsc_news/en/20261015-google-deep-review/) (Medium). Do not confuse it with the academic "DeepReview" model (arXiv 2503.08569).
  - PAT paper (Jayaram, Woodruff, Cortes, Matias, Mirrokni, Cohen-Addad; arXiv 2606.28277). Proposes a 4-level taxonomy of AI–human collaboration in review. Reports +34% recall over zero-shot on math errors (SPOT benchmark). Piloted as a pre-submission tool at **STOC and ICML**. — [arXiv 2606.28277](https://arxiv.org/abs/2606.28277) (High)
- **Stanford "Agentic Reviewer" (paperreview.ai)**, by Yixing Jiang and Andrew Ng. Converts arXiv PDFs and grounds its feedback by searching arXiv, so it works best in AI and similar fields. Developer-reported Spearman correlation on ICLR 2025 reviews: 0.42 AI–human vs 0.41 human–human. — [HowAIWorks summary](https://howaiworks.ai/blog/paperreview-ai-stanford-agentic-reviewer-2025); [Ng post via LinkedIn](https://kr.linkedin.com/in/sangyoonpark) (Medium/Low: no Stanford primary page found. The correlations are the developers' own claims.)
- **OpenAIReview** (Chenhao Tan's CHAI Lab, UChicago; announced 2 Apr 2026). Open source and formative only (no accept/reject). Reads the paper section by section while keeping a running summary of claims, definitions and equations, which catches cross-section inconsistencies. Reached 87% location coverage of issues flagged by comparable tools. Prompts are inspectable and field-adaptable; cost is described as "less than a coffee". — [UChicago CS news](https://cs.uchicago.edu/news/uchicago-researchers-build-a-tool-to-help-fix-peer-review/); openaireview.github.io (High for the description; the evaluation is self-reported)
- **Refine.ink** (co-founder Benjamin Golub, economist). Technical "referee" for logic, math and cross-references. Reportedly piloted by several (economics) journals, from about $49.99 per review. No published systematic comparison. — [ai-econ-wiki summary](https://velikov-mihail.github.io/ai-econ-wiki/summaries/refine-ink-golub); [RISE catalog](https://bhanneke.github.io/RISE/projects/refine-ink/) (Low/Medium)
- **Reviewer3**: platform that reviews claims and evidence, cross-checks citations against 5 reference databases, and includes AI-detection. — [The Scientist](https://www.the-scientist.com/reviewer3-an-ai-based-system-to-streamline-peer-review-74934) (Medium)
- **q.e.d**: AI system that returns "rigorous and constructive" manuscript feedback in minutes. — [The Scientist](https://www.the-scientist.com/q-e-d-an-ai-tool-for-smarter-manuscript-review-73759) (Medium). A vendor-adjacent comparison groups Refine, Reviewer3 and q.e.d as pre-submission tools that are weak on novelty and journal fit. — [Manusights](https://manusights.com/blog/ai-manuscript-review-tools-compared) (Low: vendor-adjacent)
- **Error-detection initiatives (2025)**:
  - Black Spatula Project: open LLM error-hunting. Per Nature via heise, it had analysed ~500 papers with a ~10% false-alarm rate.
  - YesNoError: o1-based agents; >37,000 papers in 2 months; crypto-funded.
  - Both are bottlenecked on expert verification. — [heise](https://heise.de/-10321469); [Black Spatula site](https://the-black-spatula-project.github.io) (Medium)
  - Academic follow-up: o3 was best at spotting the problems in withdrawn arXiv papers. — [arXiv 2505.23824](https://arxiv.org/abs/2505.23824) (Medium)

**Publisher-side tools**
- **Frontiers AIRA**: runs 40+ pre-review checks "in seconds" (language, image integrity, plagiarism, conflicts of interest).
  - **AIRA Review Guide** is an assistant inside the reviewer forum (summarize, extract claims, find gaps). Reviewers may use it only to support their own analysis, must declare its use, and editors monitor that use.
  - Frontiers reports 53% of reviewers use AI tools. — [Frontiers AIRA Review Guide](https://www.frontiersin.org/guidelines/aira-review-guide-reviewers); [Frontiers AI page](https://www.frontiersin.org/about/artificial-intelligence); [Frontiers news 2025-09-16](https://www.frontiersin.org/news/2025/09/16/getting-to-know-aira-our-digital-teammate-and-detective) (Medium)
- **Springer Nature irrelevant-reference checker** (April 2025): an in-house AI tool that checks each reference's relevance. Submissions with several irrelevant references go to the Research Integrity team for manual review. Earlier in-house tools: AI-text detection ("Geppetto", being donated to the STM Integrity Hub) and image checks. — [Springer Nature press release](https://group.springernature.com/fr/group/media/press-releases/new-research-integrity-ai-tool/27769148) (Medium)

**Research systems and benchmarks**
- **AutoSupervision** (Li, ..., Lei Bai; arXiv 2607.27845, 30 Jul 2026). A benchmark, built from 56,000 Nature Communications articles with their review records, on whether revisions actually resolve reviewer concerns. Tasks: (1) characterize the concern, (2) judge whether it was addressed, (3) cite manuscript evidence. Characterization is decent (GPT-5.5: 0.754). Evidence-based verification is "the primary bottleneck": the best model reaches 0.501. — [arXiv 2607.27845](https://arxiv.org/abs/2607.27845) (High, re-confirmed)
- **Auditing AI peer reviewers** (Zubeldia, Bolliet, Villaescusa-Navarro, Cranmer; NeurIPS 2026; arXiv 2611.17052).
  - Method: 357 errors injected into 30 real preprints (astrophysics and ML). Error types: general, math, numerics, citations. Severity: 3 levels. Clean copies measure false positives.
  - Twelve reviewer systems were audited, including Claude Code configurations and 3 public reviewers.
  - Model choice dominates: ~50 percentage-point spread between frontier LLMs with the same prompt. Agentic scaffolding (Claude Code) helped on math and numerics. Their Skepthical multi-agent reviewer led on citation detection in astrophysics. FP rates were mostly <10%, with math flags the main FP source. — [arXiv 2611.17052](https://arxiv.org/abs/2611.17052) (High)
- **Generative Reviewer Agents (GAR)**, Bougie & Watanabe, EMNLP 2025 Industry, pp. 98–116. Persona- and memory-equipped reviewer agents; 3–6 reviewers over multiple rounds, then a meta-reviewer. — [ACL Anthology 2025.emnlp-industry.8](https://aclanthology.org/2025.emnlp-industry.8/) (Medium: metadata verified, results not read)
- **Meta-review generation**:
  - An EMNLP 2026 Findings paper finds LLM meta-reviews only weakly reproduce how human ACs rework reviewers' subjective language. — [ACL 2026.findings-emnlp.1922](https://aclanthology.org/2026.findings-emnlp.1922.pdf) (Medium)
  - ReviewMap (arXiv 2611.07489) maps the "evaluative acts" in review comments and their automation boundaries. It argues ACs should see where an LLM panel itself disagrees. — [arXiv 2611.07489](https://arxiv.org/abs/2611.07489) (Medium)
  - Conflict-aware meta-review generation (2025) reports anchoring and conformity biases: the first review disproportionately shapes the output. — [arXiv 2503.13879](https://arxiv.org/abs/2503.13879) (Medium)
- **Reviewer assignment** (2026 papers) is moving from a single affinity score to rubric- and facet-level expertise:
  - P2R (IJCNN 2026): [arXiv 2604.05866](https://arxiv.org/abs/2604.05866)
  - MERIT (RL-trained assessor distilled into a retriever): [arXiv 2605.27865](https://arxiv.org/abs/2605.27865)
  - RATE / LR-Bench (1,055 paper–reviewer–score pairs): [arXiv 2601.19637](https://arxiv.org/abs/2601.19637)
  - OpenReview itself uses the multi-facet recommender (Chang & McCallum 2021). — [COLING 2025 paper](https://aclanthology.org/2025.coling-main.756.pdf) (Medium)

### Inferences
- The strongest *evaluated* interventions do one of two things. They **assist the human's artifact** (feedback on the review text, ICLR 2025) or they **detect narrow, checkable errors** (math, numerics, citations: PAT, Skepthical). Full-review generation earns mixed perceived usefulness (AAAI: 53.9% useful) and has known failure modes.
- Every major benchmark is CS, ML, physics or Nature Comms. None targets theory-building social-science or IS manuscripts.
- AE- and editor-side tooling (synthesizing reviews, judging review quality, checking revision compliance) is still mostly research prototypes. AutoSupervision's 0.50 shows revision verification is open.

### Gaps
- No post-hoc AAAI report found beyond the arXiv paper and slides, e.g., effect on decisions or author-side satisfaction after decisions.
- No NeurIPS 2026 experiment results yet; they may be released after the conference (6–13 Dec 2026).
- MARG, OpenReviewer and "ReviewerGPT" (2023–2024 prior work) were not re-verified this session.
- "Reviewer Zero": no source found. Scite Reference Check and Citely were not verified.
- Detailed Wiley AI reviewer policy: not verified.

---

## G2. Venue policies, incidents and evidence on LLM review quality and bias

### Takeaway
2025–2026 produced three things: (1) hard evidence of widespread undisclosed LLM-written reviews and policy noncompliance; (2) manipulation attacks (hidden prompts, "paper laundering"); (3) evidence that LLM reviewers are lenient, homogeneous and style-sensitive. Venues responded by moving from bans toward **governed, logged, disclosed use**, with penalties tied to reciprocal reviewing. ICLR 2027 now requires reviewers to submit their original assessment plus their LLM interaction logs.

### Cited Findings
- **ICLR 2027 reviewer policy** permits "limited and responsible use".
  - Disclosure is mandatory. If an LLM generates or edits any part of a review, the reviewer must also submit their **original self-written assessment and their LLM interactions** (all turns). The originals are not shown to authors but are available to SACs and PCs.
  - Large mismatches between the original and the final review, or using AI to write the "original", count as misrepresentation.
  - Possible penalties: desk-rejecting all of the reviewer's papers and restricting future submissions. ICLR may use AI detectors. — [ICLR 2027 AI Policy for Reviewers](https://iclr.cc/Conferences/2027/AIPolicyForReviewers) (High)
  - ICLR 2027 also runs an AI review-feedback programme visible only to authors and independent of decisions. — [ICLR blog, ICLR 2027 category](https://blog.iclr.cc/category/iclr-2027/) (Medium)
- **ICLR 2026 retrospective** (31 Mar 2026). Volume: 19,525 valid submissions, 779 desk-rejected, 5,042 withdrawn; 76,139 reviews from 18,054 reviewers; 27.4% acceptance.
  - LLM-written reviews: two detectors were run on all reviews. ACs were told about reviews flagged as fully LLM-generated by **both** detectors, as one factor in judging review quality. Repeat offenders are removed from the reviewer pool.
  - Hallucinated references: automated extraction plus checks against several bibliographic databases and web search. The checker had a "significant false positive rate". Each flagged paper was checked by ≥3 humans, and papers with confirmed hallucinations were **desk-rejected**, with an appeal channel.
  - OpenReview leak: scores were reset to pre-rebuttal, discussion was frozen, all ACs were reassigned, and offenders were banned. — [ICLR retrospective](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the) (High)
- **ICLR 2026 OpenReview identity leak** (late Nov 2025). A bug exposed author, reviewer and AC identities. ICLR learned of it on 27 Nov 2025 and it was fixed within about an hour. Roughly 10K papers' data was scraped (~45% of the conference). It may have been exploited from about 11 Nov. — [ICLR blog 2025-12-03](https://blog.iclr.cc/2025/12/03/iclr-2026-response-to-security-incident/); [Science](https://www.science.org/content/article/hack-reveals-reviewer-identities-huge-ai-conference) (Medium, verified via search summaries of both)
- **Pangram analysis of ICLR 2026**: ~21% of ~75,800 reviews classified as fully AI-generated, and over half showed some AI involvement. This is an industry estimate, not peer-reviewed.
  - In one study, 50 of 58 author-accused reviews (86.2%) were also flagged by Pangram.
  - Estimates vary by detector (EditLens 24% vs another method 5%). — [Chronicle](https://www.chronicle.com/article/the-conference-where-chatgpt-wrote-one-in-five-reviews-maybe); [ICLR 2025-11-19 response](https://blog.iclr.cc/2025/11/19/iclr-2026-response-to-llm-generated-papers-and-reviews/); [arXiv 2602.13817](https://arxiv.org/abs/2602.13817) (Medium)
- **ICML LLM-policy enforcement**: 497 papers (~2% of submissions) were desk-rejected, corresponding to the 506 reciprocal reviewers who violated the LLM-use rules. — [ICML blog "On Violations of LLM Review Policies"](https://blog.icml.cc/?p=1167) (Medium. The year is most likely 2026; not confirmed.)
- **Hidden prompts in manuscripts (2025)**: Lin (arXiv 2507.06185) documented 18 arXiv manuscripts with hidden white-text instructions to AI reviewers, and rejects the "honeypot" defence.
  - "Give a Positive Review Only" (arXiv 2511.01287): static and iteratively optimized injections often yield full scores from frontier AI reviewers.
  - Defence proposal: "inject-and-detect" trigger prompts that editors embed to expose LLM-written reviews (arXiv 2512.20405). — [arXiv 2507.06185](https://arxiv.org/abs/2507.06185); [arXiv 2511.01287](https://arxiv.org/abs/2511.01287); [arXiv 2512.20405](https://arxiv.org/abs/2512.20405) (Medium)
- **"Stop Automating Peer Review Without Rigorous Evaluation"** (Baumann, Pei, Koyejo, Hovy; ICML 2026 oral, position track). Compares ICLR 2026 human and AI reviews and finds:
  - a "hivemind" effect: excessive agreement within and across papers;
  - gameability: AI scores rise after LLM "paper laundering" (rewriting), so they track style rather than substance.
  - The authors call for a dedicated science of review automation. — [arXiv 2605.03202](https://arxiv.org/abs/2605.03202) (High)
- **Bias evidence**:
  - LLM-REVal (Oct 2025, simulation): LLM reviewers scored LLM-authored papers higher, while humans preferred the human papers 56.7% vs 33.3%. — [arXiv 2510.12367](https://arxiv.org/abs/2510.12367) (Medium)
  - Sharma, Joachims & Dean (FAccT '26, >125K ICLR/NeurIPS/ICML paper–review pairs): the apparent "LLMs favour LLMs" effect largely disappears after controlling for paper quality. LLM-assisted reviews are more lenient toward weak papers, and fully LLM-generated reviews show severe rating compression. — [arXiv 2601.20920](https://arxiv.org/abs/2601.20920) (Medium)
  - LLM reviews are sensitive to author affiliation, gender and seniority. — [ACL 2026 Findings](https://aclanthology.org/2026.findings-acl.14.pdf) (Medium)
  - In an economics study, 4 LLMs favoured authors from prestigious institutions. — [arXiv 2502.00070](https://arxiv.org/abs/2502.00070) (Medium)
- **Cross-community review quality**: across 111 AI/NLP venues and medical journals, reviewer AI policies differ substantially. LLM reviews (evaluated on ICLR 2026 and Nature Comms) are fluent but overly positive and generic, with uneven evidence grounding. Aggregate quality scores overestimate quality. — [Fichtl et al., arXiv 2608.03581](https://arxiv.org/abs/2608.03581) (High)
- **Other 2026 signals (titles only)**:
  - "Policies Permitting LLM Use for Polishing Peer Reviews Are Currently Not Enforceable": [arXiv 2603.20450](https://arxiv.org/abs/2603.20450)
  - "Twice-Told Critiques: Claim-Level Homogenization of Peer Review in the LLM Era": [arXiv 2611.26286](https://arxiv.org/abs/2611.26286)
  - "Gaming AI-Assisted Peer Reviews Poses New Risks": [arXiv 2606.10159](https://arxiv.org/abs/2606.10159)
  - (Low: titles only)
- **Publisher reviewer rules**:
  - **Elsevier**: reviewers must not upload a manuscript, any part of it, or even their own review report (for language polishing) into GenAI tools. Authors disclose AI use in a separate AI declaration. — [Elsevier GenAI policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals) (Medium, re-confirmed)
  - **INFORMS**: Management Science bans uploading manuscripts to GenAI systems that store data or train on inputs, cloud or local. IJOC bans GenAI in review and decisions altogether. INFORMS (2025) requires authors to disclose all AI assistance. — [Mgmt Sci ethics](https://pubsonline.informs.org/page/mnsc/guidelines-for-ethical-behavior-in-publishing); [MSOM AI policy](https://pubsonline.informs.org/journal/msom/aipolicy); [INFORMS ethics](https://pubsonline.informs.org/authorportal/guidelines-for-ethical-behavior-in-publishing) (Medium)
- **Commentary (Nature family, late 2026)**:
  - Nature Machine Intelligence correspondence (18 Nov 2026) proposes an **"obligation threshold"**: as AI makes criticism cheap, the scarce resource becomes judging *which* criticisms must be addressed. — [NMI s42256-026-01349-y](https://nature.com/articles/s42256-026-01349-y) via [AI Weekly](https://aiweekly.co/alerts/nature-paper-urges-obligation-threshold-for-ai-peer-review) (Medium)
  - Nature Biotechnology editorial: AI as a bounded, non-voting extra reviewer. — [Nat Biotech](https://www.nature.com/articles/s41587-026-03369-w) (Medium)
  - npj study (6 Dec 2026): AI works best as an aid to expert reviewers. — [npj Digit Med](https://www.nature.com/articles/s41746-026-03489-2) (Medium)

### Inferences
- The policy frontier is now **process logging for reviewers** (ICLR 2027), which parallels provenance logging for authors (H3). Lightweight tools that capture and package these logs are immediately useful.
- Detector-based enforcement is acknowledged to be unreliable. ICLR required both detectors to agree, and estimates range from 5% to 24% by tool. Self-report plus logs is replacing pure detection.

### Gaps
- NeurIPS 2025/2026 statistics on detected LLM-written reviews: not found.
- EMNLP 2026's reported design (AI reviews shown to authors only after rebuttal) was seen only in a third-party summary; not verified.

---

## G3. What is commonly unsolved in AI-assisted peer review

### Takeaway
The open problems are **evidence-grounded verification**, **judgment about significance** (which criticisms matter), **robustness to manipulation**, **diversity versus hivemind**, and **evaluation methodology**. Fluent text generation is no longer the bottleneck.

### Cited Findings
- Verifying that revisions address concerns with evidence: best model 0.501. — [AutoSupervision](https://arxiv.org/abs/2607.27845) (High)
- Overemphasis on minor issues and technical errors in AI reviews. — [AAAI-26 pilot](https://arxiv.org/abs/2604.13940) (Medium)
- Hivemind agreement and style-driven gameability. — [Baumann et al.](https://arxiv.org/abs/2605.03202) (High)
- Detection rates vary by ~50 pp across frontier models, and math flags drive false positives. — [Zubeldia et al.](https://arxiv.org/abs/2611.17052) (High)
- Overly positive, generic criticism with uneven grounding; aggregate quality metrics overstate quality. — [Fichtl et al.](https://arxiv.org/abs/2608.03581) (High)
- Rating compression and leniency to weak papers. — [Sharma et al.](https://arxiv.org/abs/2601.20920) (Medium)
- Prompt-injection vulnerability. — [arXiv 2511.01287](https://arxiv.org/abs/2511.01287) (Medium)
- Literature grounding works best where arXiv coverage is dense, i.e., in AI. — [Ng post](https://kr.linkedin.com/in/sangyoonpark) (Low/Medium)
- Widespread noncompliance with both restrictive and permissive policies (22.5% / 36.5%). — [ICML 2026 RCT](https://arxiv.org/abs/2609.19420) (High)
- Meta-review anchoring and conformity bias. — [arXiv 2503.13879](https://arxiv.org/abs/2503.13879) (Medium)
- Expert verification of AI-flagged errors is the bottleneck. — [heise on Black Spatula/YesNoError](https://heise.de/-10321469) (Medium)
- Prioritising criticism ("obligation threshold"). — [NMI](https://nature.com/articles/s42256-026-01349-y) (Medium)

### Inferences
- A hackathon tool should not "write the review". It should add **traceability**: every claim links to a manuscript span or source, every criticism is ranked by consequence, and disagreements are made explicit for the human AE.

### Gaps
- No public benchmark measures the *developmental* quality of reviews (constructiveness, actionability) outside CS. The ICLR 2025 agent's rubric is the closest.

---

## G4. Gaps specific to IS and social-science venues (reviewing)

### Takeaway
IS has a sanctioned author-facing AI review (AIS AI Review Service: ICIS 2026 opt-in pilot, then ECIS 2027 default opt-out). There is almost no evidence or tooling for the **AE and track-chair layer** (synthesis, review-quality coaching, revision verification) or for **theory- and qualitative-heavy manuscripts**. One IS-specific evaluation found LLMs poor at grading IS papers.

### Cited Findings
- **AIS AI Review Service** (brief): developed by AIS and piloted opt-in at ICIS 2026, where authors received it well. At ECIS 2027 it is on by default for Completed and Short papers; authors who opt out get 2 human reviews, the rest get 2 human reviews plus 1 AI review. It is tuned on prior ECIS submissions and assesses theory, method, framing, phenomenon and composition. AEs are told to weigh it less heavily than the human reviews. — [ECIS 2027 FAQ: AIS AI Reviewer](https://ecis2027.uni.lu/?p=3171) (Medium; detailed coverage is assigned to another researcher)
- **IS-specific LLM evaluation** (Li, Qin, Liu Sheng; arXiv 2508.11779). Gemini was tested on top-tier IS journal articles. Summarizing and paraphrasing were reasonably reliable. Pairwise ranking was only faintly scalable. **Grading was poor at discriminating** between papers. Reflection was consistent but not insightful. The authors "do not recommend an unchecked use of LLMs in constructing peer reviews". — [arXiv 2508.11779](https://arxiv.org/abs/2508.11779) (High)
- **Management Science (2026), Bhargava et al., "Fighting Fire with Fire"** (co-authors include USF School of Information Systems).
  - Proposes journal-specific, governed AI review in place of "shadow AI": authors get an AI review and may submit a short clarification, then human reviewers assess the manuscript, the AI assessment and the response together.
  - Commentaries in the same issue: Terwiesch, "Don't Build a Better Fax Machine"; "From Shadow AI to Governed AI Review". — [Mgmt Sci 10.1287/mnsc.2026.00184](https://pubsonline.informs.org/doi/fpi/10.1287/mnsc.2026.00184); [UC Davis summary](https://gsm.ucdavis.edu/blog/fighting-fire-fire-how-ai-can-help-sustain-future-peer-review) (Medium)
- **MIS Quarterly Executive** requires authors to declare GenAI use in the cover letter (drafting, editing, literature review, data analysis). Reviewers must declare GenAI use for drafting, summarizing, evaluating, analyzing and similar tasks. — [MISQE publication ethics](https://aisel.aisnet.org/misqe/publication_ethics.html) (Medium). The flagship MISQ policy was not found.
- Most literature grounding relies on arXiv or Semantic Scholar, which suits AI papers. — [Ng post](https://kr.linkedin.com/in/sangyoonpark) (Low/Medium)

### Inferences (IS-specific gaps)
1. **Developmental reviewing norm.** IS reviews are expected to be constructive and paths-forward-oriented. CS-centric systems optimise recall of flaws or score correlation instead. No tool coaches reviewers on developmental quality. The ICLR 2025 feedback agent is the nearest analogue, and it is open source.
2. **AE / track-chair layer.** Mini-track chairs and AEs must reconcile 2 human reviews plus an AI review weighted "less heavily". No tool helps them map agreement and conflict, weigh the AI review, or decide which criticisms clear an "obligation threshold".
3. **Theory contribution and qualitative or design-science methods.** Error-detection benchmarks cover math, numerics and citations. IS's key judgments (theoretical contribution, construct validity, interpretive rigour, DSR evaluation) have no benchmarks, and an IS study found LLM grading weak.
4. **Literature coverage.** IS literature lives in AISeL proceedings, INFORMS and Elsevier/Springer journals. Many AIS conference papers may lack DOIs or Crossref/OpenAlex completeness (not verified). arXiv-grounded "missing literature" finders are therefore likely to under-serve IS.
5. **Confidentiality constraints.** Elsevier and INFORMS bar reviewers from uploading manuscripts to GenAI. Sanctioned venue tools (AIS service) or **review-text-only** tools that never ingest the manuscript are therefore the feasible design space for reviewers. Author-side, pre-submission tools are unrestricted.
6. **Data scarcity.** IS reviews are not public, unlike OpenReview. Tools must be rubric- or zero-shot-based, or rely on author-shared review packets.

### Opportunity seeds — Reviewing (G), hackathon-sized
- **AE Review Synthesizer + Disagreement Map.** Input: 2–3 human reviews plus the AIS AI review. Output: a criticism-by-reviewer matrix, agreement and conflict, an "obligation-threshold" ranking of must-address issues, and a draft developmental meta-review with quote-level traceability. Only research prototypes exist; nothing serves IS AEs.
- **Developmental-Review Coach (review-text-only).** Adapt the open-source ICLR 2025 Review Feedback Agent rubric to IS norms (actionability, theory-contribution advice, tone, no unsupported "reject"). It never sees the manuscript, which sidesteps the Elsevier and INFORMS upload bans.
- **Revision-Response Verifier for major revisions.** Input: reviewer comments, response letter and revised manuscript. Output: a per-comment verdict (addressed / partially / claimed-but-not-found) with evidence spans. AutoSupervision shows evidence verification is the bottleneck (0.50).
- **IS-aware "Missing Literature and Theory Lineage" checker.** Queries OpenAlex, Crossref and AISeL (plus the Senior Scholars' Basket journals) to flag canonical IS theory or construct papers and recent ICIS/ECIS/HICSS work a manuscript omits. arXiv-grounded tools are weak here.
- **AI-Review Calibration Probe for chairs.** Compare the AI review with the human reviews to flag where the AI is generic, lenient or echoing (hivemind). Optionally run a "laundering" robustness check by re-scoring a paraphrased abstract.

---

## H1. AI-use disclosure frameworks and policies

### Takeaway
Several CRediT-like disclosure schemas exist: **GAIDeT** (2025/2026, with a generator and a LaTeX package), **Weaver's AID Framework** (2024, 14 headings) and **AI Usage Cards** (2023). Venue policies require disclosure but do not agree on content. Measured compliance is very low: ~0.1% of 75K papers explicitly disclosed; 46% of OUP journal authors admit incomplete disclosure. Structured, guided disclosure tools measurably improve completeness, which makes a strong hackathon target.

### Cited Findings
- **GAIDeT (Generative AI Delegation Taxonomy)**, by Suchikova, Tsybuliak, Teixeira da Silva and Nazarovets. Modeled on CRediT. Records which tasks were delegated to AI, at which research stage, under what human oversight, how outputs were used, and the tool and version.
  - Published in *Accountability in Research* 33(3), 2026 (doi 10.1080/08989621.2025.2544331). It has a free online Declaration Generator. — [Leiden Madtrics](https://www.leidenmadtrics.nl/articles/gaidet-a-practical-taxonomy-for-declaring-ai-use-in-research-and-publishing); [Scholarly Kitchen 2025-09-30](https://scholarlykitchen.sspnet.org/2025/09/30/guest-post-taxonomy-of-delegation-how-gaidet-reframes-ai-transparency-in-science-an-interview-with-yana-suchikova/) (Medium)
  - **aidisclose** LaTeX package (CTAN) extends GAIDeT and generates disclosure statements and checklists. Companion site: aidisclose.org. — [CTAN aidisclose](https://ctan.org/pkg/aidisclose) (Medium)
- **AID Framework** (Kari D. Weaver, U. Waterloo, 2024): C&RL News 85(10):407–411; arXiv 2408.01904. Starts with an "Artificial Intelligence Tool" entry followed by up to 14 stage headings adapted from CRediT. CC-BY-SA. — [arXiv 2408.01904](https://arxiv.org/abs/2408.01904); [Waterloo guide](https://subjectguides.uwaterloo.ca/AIDFramework) (Medium)
- **AI Usage Cards** (Wahle et al., 2023; arXiv 2303.03886). Covers transparency, integrity and accountability: which tools, which tasks, how outputs were verified, and what role the AI played. The Göttingen guide site adds field-specific advice, e.g., for LLM-as-judge: report judge model, prompt, rubric, sampling and aggregation. — [arXiv 2303.03886](https://arxiv.org/abs/2303.03886); [Göttingen AI Usage Cards](https://aicards.uni-goettingen.de/what-are-ai-usage-cards/) (Medium)
- **Underreporting evidence**:
  - He & Bu: only 76 of ~75,000 papers (~0.1%) explicitly disclosed AI writing tools, with no difference between journals with and without disclosure policies. Detection-inferred, and contested. — [Physics World](https://physicsworld.com/a/scientists-are-failing-to-disclose-their-use-of-ai-despite-journal-mandates-finds-study/); [THE](https://www.timeshighereducation.com/node/741568) (Medium)
  - OUP survey (Sept 2026): 46% of journal authors and 39% of book authors did not fully acknowledge AI use; 48% did not fully disclose it in grant applications. — [THE](https://www.timeshighereducation.com/news/researchers-not-fully-disclosing-ai-use-oup-survey-reveals) (Medium)
  - Disclosure statements appear in 40% of EMNLP 2025 accepted papers and 64% of ICLR 2026 submissions, and they often miss what policy expects. Venues lack consensus on disclosure content. — [EMNLP 2026 Findings 2282](https://aclanthology.org/2026.findings-emnlp.2282.pdf) (Medium)
  - **DAISY** (CHIWORK 2026): a structured disclosure form produced longer and more complete statements, which participants preferred (N=31). — [UCL Discovery PDF](https://discovery.ucl.ac.uk/10224504/1/chiwork26-9.pdf) (Medium)
- **Venue and publisher rules**:
  - Elsevier: separate AI declaration statement at submission. — [Elsevier](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals) (Medium)
  - INFORMS (2025): disclose all AI assistance, including drafting, translation and data analysis. — [INFORMS](https://pubsonline.informs.org/authorportal/guidelines-for-ethical-behavior-in-publishing) (Medium)
  - Frontiers: declare AI use in the acknowledgments and in methods where appropriate. — [Frontiers](https://www.frontiersin.org/about/artificial-intelligence) (Medium)
  - ICLR 2027: authors must disclose significant LLM use in ideation and writing. — [ICLR 2027 AC Guide](https://iclr.cc/Conferences/2027/AreaChairGuidelines) (Medium)
  - Agents4Science: stage-wise AI-involvement disclosure (hypothesis, design, analysis, writing). — [arXiv 2511.15534](https://arxiv.org/abs/2511.15534) (Medium)
  - ACM (per the Göttingen guide): describe AI use in methods when it contributes to the research. ICMJE expects journals to require disclosure at submission. — [Göttingen](https://aicards.uni-goettingen.de/ai-disclosure-for-computer-science-research-papers/) (Low/Medium: secondary)
- A faceted proposal for attributing AI-assisted text production (2026). — [arXiv 2604.25346](https://arxiv.org/abs/2604.25346) (Low: title only)

### Inferences
- The schemas (GAIDeT, AID, Usage Cards) are mature. The missing piece is **auto-populating them from actual usage logs** rather than recall, which is where underreporting happens.
- IS venues (AIS, MISQE, INFORMS) require disclosure but give no structured schema (not verified for MISQ/ISR/JAIS flagship). A GAIDeT- or AID-to-AIS mapping is low-hanging fruit.

### Gaps
- ICMJE 2024–2025 AI text, IEEE, Wiley and Springer Nature author-disclosure specifics, and the AIS-wide or flagship MISQ policy were not verified this session.

---

## H2. Citation verification and research-integrity tooling

### Takeaway
Fabricated references are now measured at scale: ~1 in 277 PubMed papers in early 2026, versus 1 in 2,828 in 2023. There were 100 hallucinated citations in ~51–53 accepted NeurIPS 2025 papers, and ICLR 2026 desk-rejected papers with confirmed hallucinations. Open checkers exist (RefChecker, HalRef, Hallucinator and others), but they are limited by **reference extraction, metadata gaps, database coverage and inconsistent verdicts**. Publishers have also started checking **relevance**, not just existence (Springer Nature).

### Cited Findings
- **Lancet letter (Topaz et al., 2026)**: 97.1M references in ~2.5M PubMed papers; 4,046 fabricated references across 2,810 papers. The rate rose from 1/2,828 (2023) to 1/458 (2025) to **1/277** (first 7 weeks of 2026). Review articles had a 57% higher rate. Causes may include LLMs, paper mills or manipulation; causation is not proven. — [Retraction Watch 2026-05-07](https://retractionwatch.com/2026/05/07/one-in-277-pubmed-indexed-papers-in-2026-shows-fabricated-references-says-analysis/); [CIDRAP](https://www.cidrap.umn.edu/anti-science/review-uncovers-rising-rate-fake-references-published-biomedical-papers) (Medium)
- **Zhao et al. (arXiv 2605.07723)**: 111M references across arXiv, bioRxiv, SSRN and PMC. Conservatively estimates 146,932 hallucinated citations in 2025, from excess unmatched citations after LLM adoption. — [arXiv 2605.07723](https://arxiv.org/abs/2605.07723) (Medium)
- **NeurIPS 2025 accepted papers (GPTZero, Jan 2026)**: 4,841 of 5,290 papers scanned; ≥100 human-verified hallucinated citations across 51–53 papers (~1%). NeurIPS said the paper content is "not necessarily invalidated". **ICLR 2026 submissions**: GPTZero found 50 reviewed submissions with at least one hallucinated citation that reviewers had missed. — [The Decoder](https://the-decoder.com/over-100-fake-citations-slip-through-peer-review-at-top-ai-conference/); [arXiv 2602.05930 taxonomy of 100 fabricated NeurIPS citations](https://arxiv.org/abs/2602.05930); [Vectara case study](https://github.com/vectara/awesome-agent-failures/blob/main/docs/case-studies/iclr-2026-hallucinated-citations.md) (Medium)
- **ICLR 2026 policy outcome**: automated checking across multiple databases plus web, a "significant false positive rate", ≥3 humans per flagged paper, and desk rejection with appeal. — [ICLR retrospective](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the) (High)
- **Tool evaluation** (Badalova & Mayr, arXiv 2607.22693, accepted in *Quantitative Science Studies*, v3 Dec 2026). Tested **CheckIfExist, HalluCiteChecker, Hallucinator, HalRef, RefChecker and BibCheck**. They give useful early warnings but are limited by reference-extraction errors, incomplete metadata, limited database coverage and inconsistent results. The authors call for transparent multi-source systems. — [arXiv 2607.22693](https://arxiv.org/abs/2607.22693) (High; no per-tool rates in the abstract)
- **LLM reference generation remains unreliable across 26 LLMs** (biomedical). — [arXiv 2609.14988](https://arxiv.org/abs/2609.14988) (Low: title only)
- **Springer Nature irrelevant-reference checker** (Apr 2025) checks relevance, not just existence. — [press release](https://group.springernature.com/fr/group/media/press-releases/new-research-integrity-ai-tool/27769148) (Medium)
- **Reviewer3** cross-checks citations against 5 databases. — [The Scientist](https://www.the-scientist.com/reviewer3-an-ai-based-system-to-streamline-peer-review-74934) (Medium)
- **Skepthical** (multi-agent reviewer) led citation-error detection in astrophysics. — [arXiv 2611.17052](https://arxiv.org/abs/2611.17052) (High)
- **Problematic Paper Screener** (Cabanac): scans ~130M papers weekly with tortured-phrase plus 8 other detectors, including ChatGPT fingerprints. It has contributed to >1,000 retractions. A 2025 extension to the humanities and social sciences found 32 problematic documents. Clear Skies is listed as a tortured-phrase screener. — [UGA / The Conversation](https://univ-grenoble-alpes.fr/news/the-conversation/the-conversation-problematic-paper-screener-trawling-for-fraud-in-the-scientific-literature--1547580.kjsp); [arXiv 2510.05844](https://arxiv.org/abs/2510.05844) (Medium)

### Inferences
- **Existence checks** are close to a commodity. **Relevance and misattribution** checks (does the cited work support the sentence?) are where the gaps are. Venue-coverage-aware checking, i.e., non-DOI conference proceedings, is also open.
- False positives are the operational pain point. ICLR needed ≥3 humans per flagged paper, so a tool that **explains why** a reference is suspicious and attaches evidence adds more value than a bare flag.

### Gaps
- Scite Reference Check, Citely, Clear Skies 2026 updates and Papermill Alarm details were not verified.
- No study found measures citation-hallucination rates in IS or management venues specifically.

---

## H3. Process provenance and reproducible AI-assisted research / agents

### Takeaway
There is no ratified standard for recording AI-assisted research runs. Candidates include W3C-PROV extensions (PROV-AGENT), hash-chained lab notebooks (K-Dense BYOK), packaged ".science" artifacts (AIPOCH) and an IETF draft for agent audit trails. The Nov 2026 **AI for Meta-Science Hackathon** made provenance notebooks and claim-to-evidence linkers official challenge tracks, and its top-3 winners give concrete blueprints. The ICLR 2027 reviewer-log rule brings the same idea to reviewing.

### Cited Findings
- **AI for Meta-Science Hackathon 2026** (Stockholm, 10–17 Nov 2026; organized by Stockholm AI, the AIM NeurIPS workshop, Sweden AI Factory and Berget AI; winner announced 24 Nov). Tracks: (1) ideation stress-test, (2) **provenance-preserving lab notebook**, (3) **claim-to-evidence linker**. Five judges scored blind on 5×20-point criteria.
  - **Onus** (91.33; Avinash Ranganath): gives each claim one of five verdicts: supported / overstated / untraced / contradicted / not checkable. An LLM finds the evidence, while code recomputes numbers and reruns code in a sandbox. Caught 70–75% of planted errors at 67% precision on small held-out tests (baseline precision 89%); one author reviewed the AI-drafted labels.
  - **The Model Proposes, Code Checks** (90.67; Arnab Barua): an LLM proposes claim–evidence links, then deterministic code checks that the evidence exists, that every number appears in a cited table cell, and that stated differences and comparison directions are correct.
  - **Provenance Notebook** (90.00; Team Forking Paths, Antonio Mangoni): records an AI-assisted task so an outside reviewer can follow the plan, what was run, what contradicted expectations, and how the plan changed.
  - Prize: trip to NeurIPS 2026 (Paris) plus an AIM workshop slot. — [ai4metascience-hackathon.stockholm.ai](https://ai4metascience-hackathon.stockholm.ai/) (High)
- **PROV-AGENT** (IEEE e-Science 2025): extends W3C PROV and uses MCP to bring agent interactions into end-to-end workflow provenance. — [arXiv 2508.02866](https://arxiv.org/abs/2508.02866) (Medium)
- **Survey of autonomous research agents (2026)**: finds a "verification gap". Agents can record provenance, but emitting the record is left to the agent, and provenance does not guarantee that the recorded graph is the graph that was run. No shared scheme exists for what an agent run should record. — [arXiv 2608.05179](https://arxiv.org/abs/2608.05179) (Medium)
- "Vibe researching" paper: treat the **interaction trace as a first-class research artifact**; the serialized conversation formats from model providers are possible building blocks. — [arXiv 2604.00945](https://arxiv.org/abs/2604.00945) (Medium)
- **K-Dense BYOK**: an open-source local research assistant with a **hash-chained lab notebook**. — [arXiv 2610.00074](https://arxiv.org/abs/2610.00074) (Low: title and snippet)
- **AIPOCH Open-Science**: workbench with reproducible ".science" packages. — [arXiv 2610.17110](https://arxiv.org/abs/2610.17110) (Low)
- **IETF draft-sharif-agent-audit-trail-05**: JSON record format for autonomous agent actions (identity, action class, outcome, trust level), aimed at EU AI Act compliance. A draft, not a standard. — [IETF draft](https://www.ietf.org/archive/id/draft-sharif-agent-audit-trail-05.txt) (Medium)
- Position: "The Age of AI Agents Demands a New Scientific Paradigm to Sustain Trustworthy Science". — [arXiv 2607.26064](https://arxiv.org/abs/2607.26064) (Low: title only)
- **Reviewer-side provenance**: ICLR 2027 requires the original assessment plus all LLM turns. — [ICLR 2027 policy](https://iclr.cc/Conferences/2027/AIPolicyForReviewers) (High)

### Inferences
- The winning hackathon pattern was **"LLM proposes, deterministic code verifies"**, with explicit verdict categories, plus a human-readable decision trail. This is a proven 7-day pattern that can be scoped to 5–7 hours by narrowing to one paper type (e.g., regression-table claims in IS empirical papers).
- Provenance tools so far target computational or ML workflows. None found targets **qualitative or interpretive analysis with LLMs** (coding, theme generation), which is common in IS.

### Gaps
- No C2PA-style text provenance being used for scholarly manuscripts was found.
- Jupyter-native AI-log extensions were not surveyed. The Claude/ChatGPT transcript-export formats were not verified as research-grade.

---

## H4. What is unsolved in transparency and governance, IS-specific gaps, and opportunity seeds

### Takeaway
Disclosure is mandated but rarely done well. Enforcement relies on unreliable detectors. Citation checkers do existence checks but not relevance, and they miss coverage of non-DOI literature. Provenance has no standard and nothing tailored to social-science methods. IS's mix of qualitative, design-science and survey/econometric work, its AISeL-centric literature, and its AIS-run review service open gaps that general tools do not cover.

### Cited Findings (unsolved, cross-cutting)
- Detection estimates vary from 5% to 24% depending on the tool; venues require multiple detectors and human checks. — [ICLR retrospective](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the) (High); [arXiv 2602.13817](https://arxiv.org/abs/2602.13817) (Medium)
- Disclosure noncompliance: ~0.1% explicit disclosure, 46% incomplete (OUP), and up to 36.5% policy violations by reviewers. — [Physics World](https://physicsworld.com/a/scientists-are-failing-to-disclose-their-use-of-ai-despite-journal-mandates-finds-study/); [THE/OUP](https://www.timeshighereducation.com/news/researchers-not-fully-disclosing-ai-use-oup-survey-reveals); [ICML 2026 RCT](https://arxiv.org/abs/2609.19420) (Medium/High)
- Citation tools are limited by extraction, metadata, coverage and inconsistency. — [Badalova & Mayr](https://arxiv.org/abs/2607.22693) (High)
- No shared provenance schema, and a "verification gap". — [arXiv 2608.05179](https://arxiv.org/abs/2608.05179) (Medium)
- Venues lack consensus on disclosure content. — [EMNLP 2026 Findings 2282](https://aclanthology.org/2026.findings-emnlp.2282.pdf) (Medium)
- Structured forms improve disclosure completeness. — [DAISY](https://discovery.ucl.ac.uk/10224504/1/chiwork26-9.pdf) (Medium)

### Inferences (IS-specific gaps)
1. AIS and IS journals ask for disclosure but give no schema. A GAIDeT- or AID-based AIS template, auto-filled from logs, does not exist (inferred from MISQE and INFORMS policies; flagship MISQ, ISR and JAIS not verified).
2. Many ICIS, ECIS, PACIS and AMCIS papers are cited from AISeL, possibly without DOIs. Crossref-centric checkers will likely produce false "not found" flags for IS references (plausible, **not verified**). An AISeL-aware verifier would fill this gap.
3. LLM-assisted qualitative coding, interview analysis and DSR artifact evaluation lack provenance conventions. Existing notebooks target code or ML runs.
4. IS empirical papers make hypothesis-to-coefficient claims (signs, significance, effect sizes). The Onus and "Model Proposes, Code Checks" patterns map directly onto them but have not been applied to social-science regression tables.

### Opportunity seeds — Transparency (H), hackathon-sized
- **Log-to-Disclosure Generator.** Parse Claude/ChatGPT/Claude Code transcripts or a project folder of prompts into a GAIDeT/AID-structured disclosure, an AIS/INFORMS-compliant statement and an appendix table (tool, version, stage, task, human verification). This targets the 0.1%/46% underreporting gap.
- **AISeL-aware Reference Verifier.** Use Crossref, OpenAlex and Semantic Scholar plus AISeL lookups to classify each reference as exists / metadata-mismatch / not-found / likely-fabricated. Add an LLM **relevance check** (does the cited work support the sentence?) and output an evidence report that a reviewer or AE can paste in.
- **Qualitative-AI Provenance Notebook.** A Claude skill that logs every LLM coding pass (prompt, model and version, codebook diff, human overrides, disagreements) into a hash-chained log. It exports a "methods transparency appendix" for IS qualitative or DSR papers, adapting the Provenance Notebook winner to social-science methods.
- **Hypothesis-to-Table Claim Checker.** For IS empirical papers, an LLM links each hypothesis or claim to a table cell, then deterministic code checks sign, significance stars, N and direction of comparison. Verdicts follow the Onus scheme: supported / overstated / contradicted / untraced.
- **Reviewer AI-Use Self-Report Companion.** A lightweight tool that captures the reviewer's original assessment and LLM turns (the ICLR 2027 model) and produces a disclosure block for ICIS/ECIS review forms. It can also flag large original-versus-final divergence before submission.

### Gaps
- No public data found on how ICIS 2026 authors and AEs actually used, or rated, the AIS AI review (beyond "well received").
- No IS-venue study found on hallucinated-citation rates or AI-review detection.

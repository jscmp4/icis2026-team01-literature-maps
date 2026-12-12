# SOTA (2025–2026) in AI for (C) Research Data Collection and (D) Data Analysis — for IS researchers

Research date: 2026-12-11. Scope: public web only. Newest first within lists where dates are known.
Confidence tags: **[High]** = I read the primary page/abstract in this session; **[Med]** = from a search-engine summary of a primary source, or a secondary news source I read; **[Low]** = vendor self-claim, secondhand, or unverified. "Not verified" = could not confirm.
Note: PNAS, SSRN and INFORMS pages returned HTTP 403 to my fetcher, so numbers from those venues come via press or mirrors (marked [Med]).

---

## C1. Data collection — strongest current tools, systems and methods (with evaluations)

### Takeaway
AI-led interviewing is the most mature and best-validated new collection method. Its academic anchor is Geiecke & Jaravel, now forthcoming in the *Review of Economic Studies*, and its industry anchors are Anthropic Interviewer (1,250 interviews, data public on Hugging Face) and well-funded vendors (Outset, Listen Labs, CloudResearch Engage). LLM-assisted pretesting and construct-validity tooling is promising but early: the leading LLM nomological-network tool, ALIGNS, was withdrawn on arXiv in May 2026. Synthetic respondents or "digital twins" have now been tested at scale, and the verdict from the 2025–26 evidence is largely negative for substituting humans.

### Cited Findings

**AI interviewers (qualitative at scale)**
- Geiecke & Jaravel, "Conversations at scale: robust AI-led interviews," is listed as forthcoming in *The Review of Economic Studies* (published online 27 Oct 2026, DOI 10.1093/restud/rdag114). The paper offers a "simple, flexible" approach to AI-led interviews, including voice, and tests robustness against human experts and several respondent-based quality metrics. It reports high performance in four applications: key factors in decision-making, political views, subjective mental states, and mental models of policy effects. The authors argue the method supports measurement, hypothesis generation, and mechanism discovery. [High] — [CEP/LSE abstract page](https://cep.lse.ac.uk/_new/publications/abstract.asp?index=12671)
  - Expert graders rated the AI interviews as high quality and "approaching" human experts. The comparison with human experts was made under the same chat-interface constraints. AI-led interviews elicited a reported 142% more words than conventional open text fields. The platform is open-source, with code on GitHub per the authors' slides. The SSRN page shows a last revision in February 2026. [Med] — [SSRN 4974382](https://papers.ssrn.com/abstract=4974382); [NBER conference paper PDF](https://conference.nber.org/conf_papers/f221279.pdf); [NBER slides](https://conference.nber.org/conf_papers/f221279/f221279.slides.pdf); [CEPR DP 19705](https://ideas.repec.org/p/cpr/ceprdp/19705.html)
- **Anthropic Interviewer (Dec 2025)** is a Claude-powered tool with three stages [High] — [Anthropic research post](https://www.anthropic.com/research/anthropic-interviewer):
  1. **Planning:** it generates an interview rubric from the research goal, and humans review and edit it.
  2. **Interviewing:** it runs real-time adaptive interviews on Claude.ai.
  3. **Analysis:** a human works with the tool, which answers the research questions with illustrative quotes. Anthropic's Clio tool clusters emergent themes and measures their prevalence.
  - **Sample:** 1,250 professionals recruited via crowdwork platforms (1,000 general workforce, 125 scientists, 125 creatives). Interviews lasted about 10–15 minutes. [High]
  - **Participant ratings:** 97.6% rated satisfaction ≥5 of 7; 96.96% said the conversation captured their thoughts well; 99.12% would recommend the format. There is no formal validity study beyond these ratings. [High]
  - **Stated limitations:** crowdworker selection bias, demand characteristics, text-only format, self-report versus actual usage, Western-skewed sample, and non-experimental design. [High]
  - **Data:** "all interview data from this initial test" was released (with consent) at huggingface.co/datasets/Anthropic/AnthropicInterviewer. The page does not say the tool is available to external researchers; a public pilot runs for eligible Claude.ai users. [High] — [Anthropic](https://www.anthropic.com/research/anthropic-interviewer); [About Anthropic Interviewer](https://www.anthropic.com/about-anthropic-interviewer)
- **Commercial AI-moderated interview vendors** (market-research oriented; no independent validation found):
  - **Outset.** Raised a $17M Series A in Jun 2025 [Med] — [GlobeNewswire](https://www.globenewswire.com/news-release/2025/06/11/3097668/0/en/Startup-Outset-Raises-17M-Series-A-to-Help-Enterprises-Scale-Accelerate-Customer-Research-with-AI-Agent-led-Interviews.html); and a $30M Series B in Dec 2025 [Med] — [GlobeNewswire](https://www.globenewswire.com/news-release/2025/12/10/3203401/0/en/p.html). An $80M Series C (total $131M) was reported on 2 Dec 2026 [Low; not cross-confirmed] — [Research Live](https://www.research-live.com/article/news/outset-raises-80m-in-funding/id/5155496); [Fortune](https://fortune.com/2026/12/02/aaron-cannon-outset-ai-interviews-customer-research/). The company self-reports "89% accuracy" for its digital-twin product [Low] — [Unite.AI via search](https://www.unite.ai/?p=546609).
  - **Listen Labs.** Sequoia-backed; runs "thousands of voice interviews simultaneously"; $27M total raised (Apr 2025). [Med] — [Fortune](https://fortune.com/article/ai-startup-listen-labs-sequoia-27-million-funding/)
  - **CloudResearch Engage.** AI-moderated interviews with generated follow-up probes, transcription, coding of open-ends and theme identification. CloudResearch claims "hundreds of interviews in under an hour", AI-based inattention and fraud detection, an IRB fact sheet stating that no PII is collected, and use with the Siena College Research Institute in 2024. [Low–Med; vendor pages] — [CloudResearch Engage](https://cloudresearch.com/products/engage); [Engage IRB guide](https://www.cloudresearch.com/resources/engage-irb-guide/)
  - **Search result:** I found no independent, peer-reviewed validation of any commercial AI interviewer against human-moderated interviews. [Med] — (search result; see Gaps)

**LLM-assisted instrument design, pretesting, and construct validity**
- **ISER (Essex) Survey Futures working paper.** Compared simulated LLM cognitive testing against expert review on 20 questions with embedded flaws. The best configuration caught about 75% of known problems with few false positives but was sensitive to prompt and model choice. The authors conclude that LLM and expert review catch *different* problem types and so complement each other. [Med] — [ISER](https://www.iser.essex.ac.uk/?p=233381)
- **arXiv 2501.05985 (ACM venue, Jul 2025).** Multi-LLM pipeline that simulates a pilot study. Human raters judged LLM-generated or LLM-pretested questions clearer. [Med] — [arXiv](https://arxiv.org/html/2501.05985v2)
- **arXiv 2507.05890.** Proposes LLM "virtual respondents" to validate generated items, with construct validity as the criterion, and argues large human samples are "not essential" for item validation. This is a strong claim from an unreviewed preprint. [Med] — [arXiv](https://arxiv.org/pdf/2507.05890.pdf)
- **LLM-Mirror (arXiv 2412.03162).** Uses LLM-generated personas for survey pretesting. It replicates PLS-SEM technology-acceptance analyses and reports that PLS-SEM estimates from LLM responses "closely track" human ones. This is the only TAM/PLS-SEM-style replication I found. [Med] — [arXiv](https://arxiv.org/pdf/2412.03162)
- **ALIGNS (Larsen, Yan, Müller, Sang, Rönkkö, Starzl, Edmondson; arXiv 2509.09723).** An LLM system for building nomological networks, with "over 550,000 indicators" across psychology, medicine and social policy. Its evaluations include PROMIS anxiety and depression collapsing to one distress dimension, and new child-temperament dimensions. It is free at nomologicalnetwork.org. **v3 (2 May 2026) was withdrawn by the author**, with the comment "Error in algorithm explanation." [High] — [arXiv abs](https://arxiv.org/abs/2509.09723)
- **Larsen, Yan & Lukyanenko, "Integrating LLMs and Psychometrics: Global Construct Validity," ICIS 2024.** This is the IS-venue precursor to ALIGNS. [Med] — [AISeL](https://aisel.aisnet.org/icis2024/adv_theory/adv_theory/2)
- **Wulff & Mata, *Nature Human Behaviour* (2025).** Fine-tuned MPNet embeddings (`dwulff/mpnet-personality`) on IPIP items and flagged 504 jingle/jangle fallacy candidates (340 jingle, 164 jangle). Relabeling into 68 clusters reportedly cut fallacies by 58%. These figures come only from secondary summaries, which disagree on some numbers (79% vs 81% structure recovery). [Low] — [aiweekly summary](https://aiweekly.co/alerts/embeddings-expose-504-jingle-jangle-fallacies-in-ipip-scales); critique of arbitrary thresholds in [arXiv 2603.10130](https://arxiv.org/pdf/2603.10130)
- **PROMs commentary (2026).** Positions LLMs as drafting and analytic aids, not "arbiters of validity." It suggests bounded uses such as generating candidate items and supporting revisions after cognitive interviews. [Med] — [PubMed 42228210](https://pubmed.ncbi.nlm.nih.gov/42228210/)

**Synthetic respondents, silicon samples, digital twins**
- **Pew Research Center (30 Sep 2026), "Can AI Stand In for Human Survey-Takers? Not Really."** Built persona-style digital twins that answer the ATP one question at a time. Benchmarks were ATP Waves 185 (N=8,512), 190 and 192. On Wave 185 [High] — [Pew methodology](https://www.pewresearch.org/data-labs/2026/09/30/methodology-silicon-samples/markdown); [Pew main report](https://www.pewresearch.org/data-labs/2026/09/30/how-well-synthetic-samples-replicate-public-opinion/):
  - Person-level match was about 55% regardless of reasoning level.
  - Average absolute error by profile richness: standard demographic profile 16.0 points; extended profile (71 political-attitude variables) 13.7; extended profile plus GPT-5.1 "expert reflection" 13.1.
  - Average absolute error by model: Claude Opus 4.6 11.4 (best); GPT-5.1 13.3; GPT-5 nano 17.4.
  - Pew notes that aggregate-estimate approaches look more accurate partly through an "averaging effect," but lack internal consistency and do not support subgroup analysis.
- **"Digital Twins as Funhouse Mirrors" (Peng, Gui, …, Toubia; arXiv 2509.19088, v5 19 Apr 2026).** 19 pre-registered studies with 164 outcomes on Twin-2K-500 twins (each built from more than 500 answers). Twins were only modestly more accurate than a homogeneous base LLM, and their answers correlated weakly with human responses (average r = 0.20). Five distortions: insufficient individuation, stereotyping, representation bias, ideological bias, hyper-rationality. The authors advise against premature deployment and release data and code. [High] — [arXiv](https://arxiv.org/abs/2509.19088)
- **Twin-2K-500 (Toubia et al. 2025).** N=2,058 US respondents across 4 waves and 500 questions, with a wave-4 retest baseline. Twins showed 72% average accuracy, or 88% relative to test-retest. The dataset is on Hugging Face. [Med] — [arXiv 2505.17479](https://arxiv.org/abs/2505.17479); [Marketing Science version](https://pubsonline.informs.org/doi/pdf/10.1287/mksc.2025.0262)
- **Park et al., "Generative Agent Simulations of 1,000 People" (arXiv Nov 2024).** Agents built from 2-hour interview transcripts replicate GSS answers "85% as accurately as participants replicate their own answers two weeks later." This is a *normalized* measure, not a raw match rate. The agents also reduce racial and ideological accuracy bias relative to demographic-only agents. [Med] — [arXiv 2411.10109](https://arxiv.org/abs/2411.10109); [Stanford HAI](https://hai.stanford.edu/news/ai-agents-simulate-1052-individuals-personalities-with-impressive-accuracy)
- **Variance compression.** A 2026 preprint finds silicon samples keep only about 24% (slow) and 23% (fast) of World Values Survey opinion dispersion. [Med; preprint] — [arXiv 2608.14079](https://arxiv.org/pdf/2608.14079). Other 2026 preprints: "Silicon sampling answers with country-level assumptions, not individual attitudes" (ESS) [Med] — [arXiv 2609.16395](https://arxiv.org/pdf/2609.16395); "Silicon Samples Match the Answers but Not the Respondents" [Med; title only] — [arXiv 2610.30900](https://arxiv.org/pdf/2610.30900); "Answering the persona, not the person" (points to RLHF-reduced diversity as a plausible cause) [Med] — [arXiv 2611.27449](https://arxiv.org/pdf/2611.27449)
- **Organizational research test (arXiv 2603.00059).** Synthetic responses from 5 GenAI platforms "cannot meaningfully model real human social beliefs within organizations" and missed counter-intuitive human findings. This is directly relevant to IS and organizational survey work. [Med] — [arXiv](https://arxiv.org/pdf/2603.00059)
- **Bisbee et al., *Political Analysis* 32 (2024).** ChatGPT persona means look "remarkably similar" to ANES respondents, but regressions on demographics "frequently" yield different inferences. The authors raise concerns about reliability and reproducibility. [Med] — [Cambridge](https://www.cambridge.org/core/product/B92267DC26195C7F36E63EA04A47D2FE)
- **Sarstedt et al., *Psychology & Marketing* (2024).** Guidance on using LLM silicon samples in consumer research. Sarstedt is a PLS-SEM methodologist, which makes this relevant to IS. [Med; existence only] — [LMU PDF](https://epub.ub.uni-muenchen.de/116232/1/Psychology_and_Marketing_-_2024_-_Sarstedt_-_Using_large_language_models_to_generate_silicon_samples_in_consumer_and.pdf)
- **Qualtrics Edge Audiences (launched Mar 2025).** Synthetic and hybrid panels from an LLM fine-tuned on "millions of respondents." Vendor claims: up to 70% cost savings and average deviation from human means of 0.07 SD (Cohen's d). PureSpectrum named Qualtrics its exclusive synthetic panel provider in Aug 2025. [Low; vendor claims] — [Qualtrics fine-tuned model claim](https://www.qualtrics.com/articles/strategy-research/qualtrics-ai-outperforms-general-use-llms/); [Qualtrics–PureSpectrum](https://www.qualtrics.com/news/qualtrics-and-purespectrum-partner-to-deliver-advanced-synthetic-research-capabilities/); [Forrester X4 review](https://www.forrester.com/blogs/qualtrics-x4-highlights-ai-powered-research-is-expanding)
- **Mixed-subjects / PPI designs** treat LLM predictions as "potentially informative observations" combined with a human gold-standard subsample. Broska, Howes & van Loon, *Sociological Methods & Research* 54(3), 2025, includes a power analysis for the human-vs-prediction budget split. The R package `mixedsubjects` implements 7 ATE estimators. [Med] — [RePEc](https://ideas.repec.org/a/sae/somere/v54y2025i3p1074-1109.html); [CRAN vignette](https://stat.ethz.ch/CRAN/web/packages/mixedsubjects/vignettes/introduction.html)

**LLM bots contaminating online panels**
- **Westwood, PNAS (2025), "The potential existential threat of large language models to online survey research"** (DOI 10.1073/pnas.2518075122). A model-agnostic autonomous respondent evaded detection 99.8% of the time, passed attention checks and "reverse shibboleth" items, answered in fluent English even when programmed in other languages, and cost about $0.05 per response versus about $1.50 paid to humans. The paper won the 2025 Cozzarelli Prize. [Med; figures via press, PNAS blocked] — [404 Media](https://www.404media.co/a-researcher-made-an-ai-that-completely-breaks-the-online-surveys-scientists-rely-on/); [Dartmouth](https://govt.dartmouth.edu/news/2025/11/ai-bots-can-pass-humans-online-political-surveys); [Dartmouth FAS prize news](https://fas.dartmouth.edu/news/2026/04/sean-westwood-wins-pnas-prize-ai-polling-study)
- **Counter-evidence (Prolific-funded PsyArXiv preprint, Gordon et al., reported Apr 2026).** Fewer than 1% of about 4,800 responses from 12 panel companies were flagged as likely non-human. One outlier, MTurk, had about 16% flagged. The checker caught 125/125 chatbot surveys with 0/124 false positives. Flagged responses looked like older scripted bots rather than modern LLM agents. Westwood criticized it: the checker is closed and Prolific has a financial stake. [Med] — [Retraction Watch](https://retractionwatch.com/2026/04/30/are-ai-chatbots-infiltrating-online-survey-data-not-yet-says-new-study/); [PsyArXiv](https://osf.io/preprints/psyarxiv/pvdjr_v2)
- **Prolific "authenticity checks."** The LLM check launched May 2025 and the bot check Feb 2026, for Qualtrics, LimeSurvey and Pavlovia. Prolific claims 98.7% precision when it flags AI text. [Low; vendor] — [Prolific](https://www.prolific.com/resources/authenticity-checks-how-we-tested-the-most-accurate-method-for-identifying-agentic-ai); [Prolific help](https://researcher-help.prolific.com/en/articles/445144-what-are-authenticity-checks)
- **Academic detection studies.**
  - A software-engineering survey study on Prolific found structural signatures of synthetic authorship (repetitive sequencing, uniform phrasing, superficial personalization) in 49 responses. [Med] — [arXiv 2512.17455](https://arxiv.org/html/2512.17455v1)
  - Another paper reports significantly more AI-generated open-ends in post-2022 survey studies than in pre-2022 studies. [Med] — [arXiv 2510.24594](https://arxiv.org/pdf/2510.24594v1)
  - Practitioner guide: [WU Vienna "Detect and Prevent AI in Online Surveys"](https://www.wu.ac.at/fileadmin/wu/d/cc/exp/PDFs/Detect_and_Prevent_AI_in_Online_Surveys_Guide.pdf) [Med; existence only]

**Digital trace data: LLM agents for collection and structuring; access regimes**
- **"Beyond BeautifulSoup" (arXiv 2601.06301, 2026).** Benchmark for non-expert LLM scraping. LLM-generated scripts beat end-to-end agents on reliability; agents "may suffer from reliability and performance issues." [Med] — [arXiv](https://arxiv.org/html/2601.06301v1)
- **WebLists (arXiv 2504.12682, Apr 2025).** 200-task benchmark. General-purpose web agents often reach the right page but have low recall. The fix is a hybrid: the LLM handles a sample of items and generates CSS selectors for the rest. [Med] — [arXiv](https://arxiv.org/html/2504.12682v1)
- **Social-science extraction pipelines.** An EMNLP 2025 Findings paper covers an LLM pipeline (query generation, retrieval, extraction, QC) with a human in the loop [Med] — [ACL Anthology](https://preview.aclanthology.org/vol-to-evt/2025.findings-emnlp.674.pdf). An agentic political-biography extraction paper (2026) finds LLM coders match or beat experts *given curated context* [Med] — [arXiv 2603.18010](https://arxiv.org/html/2603.18010v1)
- **EU DSA Art. 40 Delegated Regulation (EU) 2025/2050.** Adopted 1 Jul 2025 and in force 29 Oct 2025, with a central DSA Data Access Portal.
  - Vetted-researcher status is granted by Digital Services Coordinators. The project must concern systemic risks in the EU, and the researcher must show independence and disclose funding.
  - Public-data access under Art. 40(12) is outside the act's scope.
  - Practical barriers remain.
  [Med] — [EUR-Lex](https://eur-lex.europa.eu/eli/reg_del/2025/2050/oj/eng/pdf); [Commission](https://digital-strategy.ec.europa.eu/en/news/commission-adopts-delegated-act-data-access-under-digital-services-act); [Commission FAQ](https://algorithmic-transparency.ec.europa.eu/news/faqs-dsa-data-access-researchers-2025-07-03_en); [arXiv 2512.14223](https://arxiv.org/html/2512.14223v1)
- **Reddit.** API restricted in 2023; non-commercial research access is promised via "Reddit for Researchers" with OpenMined. As of late 2024, many applicants had heard nothing back after 6 months and historical archives remained inaccessible. [Med] — [OpenMined](https://openmined.org/blog/reddit-for-researchers-beta-program-is-growing/); [Fast Company](https://www.fastcompany.com/91014116/reddit-researchers-bad-for-business)

### Inferences
- The AI-interviewer space has split in two. Academic tools (Geiecke & Jaravel's open-source platform, Anthropic Interviewer) publish validation and data. Commercial tools (Outset, Listen Labs, Engage) publish funding and speed claims. An IS researcher who needs defensible methods is best served by open or academic tools plus their own validation layer.
- Silicon samples are converging on a position: they can serve as cheap pilots, pretests or priors, but not as substitutes. The principled bridge is mixed-subjects or PPI designs, where LLM predictions reduce variance and a human subsample keeps estimates unbiased.
- The panel-contamination evidence conflicts: Westwood shows a feasibility threat, and the Prolific study shows low prevalence so far. The shared point is that detection is closed or vendor-controlled. An open, auditable screening layer is under-served.
- For digital traces, the evidence favors "LLM writes deterministic scrapers or extractors, plus a validation sample" over autonomous browser agents.

### Gaps
- I found no independent peer-reviewed head-to-head validation of Outset, Listen Labs or CloudResearch Engage against human interviewers.
- **Not verified:**
  - Qualtrics AI interview or "conversational feedback" features beyond Edge Audiences.
  - X/Twitter API pricing or academic-access status in 2025–26; no result found.
  - Reddit for Researchers terms in 2025–26.
- I could not read the PNAS full text for Westwood; the 99.8% and $0.05 figures are via press.
- Wulff & Mata NHB figures were not read from the primary article.
- I found no peer-reviewed study that runs a full content-validity (CVI/item-sorting) plus cognitive-pretest sequence with LLM-generated items.

---

## C2–C3. Data collection — what is commonly unsolved, and gaps specific to IS researchers

### Takeaway
The unsolved core is validity, not throughput. Specifically:
- AI interviews lack established standards for probing depth, interviewer effects and demand characteristics.
- Synthetic samples compress variance and stereotype respondents.
- Bot detection is an arms race run by closed vendor tools.
- Scraping agents have low recall.

The IS-specific gaps sit where these meet IS methods: latent-construct survey design (TAM/UTAUT-style scales, PLS-SEM), case-study and grounded-theory interviewing of organizational informants, and platform-trace data from GitHub, app stores and Reddit under shifting access rules.

### Cited Findings
- **Anthropic's own listed limitations** for AI interviewing: demand characteristics (participants know it is an AI), selection bias, text-only format, and the self-report versus behavior gap. [High] — [Anthropic](https://www.anthropic.com/research/anthropic-interviewer)
- **Human-expert benchmark limits.** Geiecke & Jaravel's comparison with human experts was made under the same chat-interface constraint, so it is not a comparison with face-to-face expert interviewing. [Med] — [SSRN](https://papers.ssrn.com/abstract=4974382)
- **Twins add little beyond the base model.** Twins show "insufficient individuation," stereotyping and "hyper-rationality," and correlate only r = 0.20 with humans across 164 outcomes. [High] — [arXiv 2509.19088](https://arxiv.org/abs/2509.19088)
- **Subgroup unreliability.** Pew found match rates vary by education, age, race, gender and party. [High] — [Pew](https://www.pewresearch.org/data-labs/2026/09/30/methodology-silicon-samples/markdown)
- **Organizational beliefs are poorly modeled** by synthetic respondents. [Med] — [arXiv 2603.00059](https://arxiv.org/pdf/2603.00059)
- **Only TAM-style PLS-SEM replication found.** LLM-Mirror is the single TAM-style PLS-SEM replication with synthetic data I found, and it reports close tracking. This conflicts with the organizational-beliefs finding above. [Med] — [arXiv 2412.03162](https://arxiv.org/pdf/2412.03162)
- **Construct-validity tooling is fragile.** ALIGNS, the main LLM nomological-network tool and from an IS-adjacent author team, was withdrawn on arXiv in May 2026 over an algorithm-explanation error. [High] — [arXiv](https://arxiv.org/abs/2509.09723). Wulff & Mata's jingle-jangle work covers personality (IPIP) items, not IS constructs. [Low] — [aiweekly](https://aiweekly.co/alerts/embeddings-expose-504-jingle-jangle-fallacies-in-ipip-scales)
- **LLM pretesting** catches about 75% of seeded flaws and is sensitive to prompt and model. It complements expert review rather than replacing it. [Med] — [ISER](https://www.iser.essex.ac.uk/?p=233381)
- **Bot detection is closed.** Prolific's checker is not available to external researchers, and an outside expert says its claims can't be verified. [Med] — [Retraction Watch](https://retractionwatch.com/2026/04/30/are-ai-chatbots-infiltrating-online-survey-data-not-yet-says-new-study/)
- **Scraping agents** have low recall on interactive sites. [Med] — [WebLists](https://arxiv.org/html/2504.12682v1)
- **DSA access** is scoped to EU systemic-risk research and leaves practical barriers. [Med] — [arXiv 2512.14223](https://arxiv.org/html/2512.14223v1)
- **Reddit researcher access** has been slow. [Med] — [Fast Company](https://www.fastcompany.com/91014116/reddit-researchers-bad-for-business)

### Inferences (IS-specific gaps)
- **Latent-construct design.** IS surveys depend on validated multi-item scales, plus discriminant-validity checks (HTMT, Fornell-Larcker) after data collection. No tool found runs the *pre-data* step for IS constructs: checking new items against the existing IS construct universe for jingle-jangle overlap and discriminant-validity risk. ALIGNS was the closest, is psychology and medicine oriented, and is withdrawn.
- **Theory leakage in synthetic IS samples.** LLMs have likely read the TAM/UTAUT literature, so synthetic respondents may reproduce published path coefficients ("theory echo") rather than reveal new relationships. This would explain why LLM-Mirror replicates TAM structure while the organizational study fails on counter-intuitive findings. This is an inference, not tested in a source found.
- **Case-study and grounded-theory interviewing.** AI interviewers are built for consumer or UX research and short crowdworker sessions (Anthropic: 10–15 minutes). IS case studies need protocol fidelity, theoretical sampling, saturation tracking, key-informant role awareness and triangulation across informants. None of the tools found advertise these features.
- **Panels.** IS behavioral surveys commonly use Prolific or MTurk, and MTurk was the outlier at about 16% flagged in the Prolific-funded study. There is no open, reportable integrity pipeline that a reviewer can audit.
- **Digital-trace IS work.** Studies of GitHub, app stores and online communities need reproducible collection, ToS and DSA compliance documentation, and schema-stable extraction. Agentic scraping without a validation design threatens replicability.

### Gaps
- I found no published IS-specific evaluation (MISQ, ISR or JAIS) of AI interviewers for case-study research.
- I found no study testing whether synthetic respondents reproduce *published* IS path models because of training-data leakage. This is untested.
- No evidence was found on AI interviewing of elite or organizational informants (executives, IT managers) as opposed to crowdworkers.

---

## D1. Data analysis — strongest current tools, systems and methods (with evaluations)

### Takeaway
Three bodies of work define the state of the art:
1. **Validated LLM annotation and coding pipelines.** LLM–human agreement is "moderate to substantial": κ of about 0.6–0.7 for well-specified codes, lower for inductive work.
2. **Statistically valid use of LLM labels downstream.** DSL, PPI and mixed-subjects designs, plus the Ludwig–Mullainathan–Rambachan framework. The 2025 "LLM hacking" study showed about 31% wrong conclusions without these corrections.
3. **Agentic analysis, multiverse and replication.** AI-agent many-analyst studies (2026) show AI multiverses are cheaper but narrower. The Brodeur et al. RCT shows AI-*assisted* teams match humans, while AI-*led* teams are much worse.

QDA vendors (MAXQDA, ATLAS.ti, NVivo) now all ship AI coding, but independent evidence is thin.

### Cited Findings

**LLM-assisted qualitative coding: tools**
- **MAXQDA AI Assist:** AI Coding (documents and segments), summaries, paraphrase, AI Chat with data, AI Reports. It is opt-in and an add-on cost. MAXQDA cites a George Mason study (Ayik et al., 2026) claiming AI Assist matches human coding better than ATLAS.ti AI and ChatGPT. [Low; vendor-cited, original not verified] — [MAXQDA comparison](https://www.maxqda.com/blogpost/qda-software-comparison); [Delve independent-ish review](https://delvetool.com/blog/ai-features-in-qda-software)
- **ATLAS.ti:** AI is bundled in the subscription. Its beta "AI Coding" is marketed as "the most powerful automated inductive coding tool." [Low; vendor] — [ATLAS.ti comparison](https://atlasti.com/maxqda-vs-atlasti-comparison)
- **NVivo (Lumivero AI Assistant):** AI-assisted coding and summarization. [Low; vendor] — [Lumivero](https://lumivero.com/resources/blog/comparing-qda-software-maxqda-vs-nvivo/). University of Surrey's CAQDAS network keeps a neutral AI-tools-for-QDA list. [Med] — [Surrey CAQDAS](https://www.surrey.ac.uk/computer-assisted-qualitative-data-analysis/qual-ai/ai-tools-qda)
- **Open and academic tools:**
  - **AcademiaOS** automates grounded-theory development (coding to themes) with LLMs. [Med] — [arXiv 2403.08844](https://arxiv.org/pdf/2403.08844)
  - **QualiGPT.** [Med] — [arXiv 2407.14925](https://arxiv.org/pdf/2407.14925)
  - **HICode (EMNLP 2025)**, hierarchical inductive coding. [Med] — [ACL Anthology](https://aclanthology.org/2025.emnlp-main.1580.pdf)
  - **Geiecke & Jaravel** validated LLM coding of interview transcripts. [Med] — [NBER PDF](https://conference.nber.org/conf_papers/f221279.pdf)
  - **"Neo-Grounded Theory"** combines vector clustering with multi-agent collaboration. [Med] — [arXiv 2509.25244](https://arxiv.org/pdf/2509.25244)

**LLM vs human coders: reliability evidence**
- **Dunivin, "Scaling hermeneutics," *EPJ Data Science* (2 Apr 2025).** Humans build the codebook first, then adapt definitions for machine comprehension, then automate. The preprint found per-code prompts beat whole-codebook prompts (mean κ 0.68 vs 0.60) and that chain-of-thought matched humans on some hermeneutic tasks. Not verified whether the final paper keeps these numbers. [Med] — [EPJ DS](https://epjds.epj.org/articles/epjdata/abs/2025/01/13688_2025_Article_548/13688_2025_Article_548.html); [arXiv 2401.15170](https://arxiv.org/html/2401.15170v2)
- **Than, Fan, Law, Nelson & McCall, "Updating 'The Future of Coding'," *Sociological Methods & Research* (May 2025).** Generative LLMs perform "nearly as well as" prior supervised ML at matching hand-coding. [Med] — [CUNY Stone Center](https://stonecenter.gc.cuny.edu/publications/updating-the-future-of-coding-qualitative-coding-with-generative-large-language-models/)
- **arXiv 2512.00009.** LLM–human κ = 0.71 for *well-specified* codes. [Med] — [arXiv](https://arxiv.org/pdf/2512.00009.pdf)
- **QualiGPT.** Human–human κ 0.73 on deductive coding vs GPT-4–human 0.44–0.50. LLM run-to-run agreement was high (Fleiss κ 0.87), so the model is consistent but not necessarily correct. [Med] — [arXiv 2407.14925](https://arxiv.org/pdf/2407.14925)
- **Discord-community case study (Penn State, AHFE 2025).** GPT-4 κ 0.57 on inductive coding and Fleiss κ 0.46 on deductive coding. [Med; attribution via search summary] — [Penn State Pure](https://pure.psu.edu/en/publications/exploring-inductive-and-deductive-qualitative-coding-with-ai-inve/)
- **JMIR Formative (2026).** GPT-4o vs human inductive coding, with error audits of missed and misapplied codes. [Med] — [JMIR Formative](https://formative.jmir.org/2026/1/e85572/PDF)
- **Multi-LLM thematic analysis (arXiv 2512.20352, Dec 2025).** Proposes κ plus cosine similarity as dual reliability metrics. [Med] — [arXiv](https://arxiv.org/html/2512.20352v2)
- **Annotation precursor: Gilardi, Alizadeh & Kubli, PNAS 2023.** Zero-shot ChatGPT beat MTurk accuracy by about 25 points on average. Intercoder agreement was 91–97% versus about 56% for MTurk, at about $0.003 per annotation. Results were on tweets and news only, and memorization concerns were acknowledged. [Med] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10372638)
- **Törnberg, "Best Practices for Text Annotation with LLMs," *Sociologica* (Oct 2024).** Covers model selection (prefer open models with known training data), structured prompting, prompt-stability analysis, validation against humans, and ethics. [Med] — [Sociologica](https://sociologica.unibo.it/article/view/19461); companion prompt-stability scoring in [arXiv 2407.02039 (Barrie, Palaiologou, Törnberg)](https://arxiv.org/abs/2407.02039) [Med; via reference list]
- **Reliability is not validity.** 2026 preprints warn that high LLM–LLM or LLM–human agreement can coexist with poor construct validity, and call for journal reporting rules covering the instrument, the construct definition, and multi-lens validity evidence. [Med] — [arXiv 2606.28574 "Correct codes for the wrong reasons?"](https://arxiv.org/pdf/2606.28574); [arXiv 2609.19866 "Reproducibility is not construct validity"](https://arxiv.org/pdf/2609.19866); [arXiv 2607.07915 "Validating LLMs in social science"](https://arxiv.org/pdf/2607.07915)
- **Researcher perspectives (CHI '25).** Interviews with 20 qualitative researchers on tensions around LLM use. [Med] — [arXiv 2410.07362](https://arxiv.org/html/2410.07362v2). A framework proposes LLMs that surface counterexamples for human review as the adoption path. [Med] — [arXiv 2407.11198](https://arxiv.org/pdf/2407.11198)

**Measurement error from LLM labels in downstream regressions**
- **Baumann, Röttger, Urman, …, Hovy, "Large Language Model Hacking" (arXiv 2509.08825, v2 6 Oct 2025).** [High] — [arXiv](https://arxiv.org/abs/2509.08825)
  - Replicated 37 annotation tasks from 21 published studies, using 13M labels from 18 LLMs across 2,361 hypotheses.
  - Found incorrect conclusions in about 31% of hypotheses for state-of-the-art LLMs, and in about half for small models.
  - "With just a handful of prompt paraphrases, virtually anything can be presented as statistically significant."
  - Risk falls as effect size grows.
  - Human annotations "provide crucial protection against false positives." Regression-correction estimators "can restore valid inference but trade off Type I vs. Type II errors." 21 mitigations were analyzed.
- **Egami, Hinck, Stewart & Wei, "Using Imperfect Surrogates for Downstream Inference: Design-based Supervised Learning" (NeurIPS 2023).** Even with 90% surrogate accuracy, naive use gave about 40% coverage for nominal 95% CIs in simulation. DSL uses a doubly-robust correction with a gold-standard subsample whose sampling probabilities are known by design. [Med] — [arXiv 2306.04746](https://arxiv.org/html/2306.04746v3); [NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d862f7f5445255090de13b825b880d59-Abstract.html)
- **Ludwig, Mullainathan & Rambachan, "Large Language Models: An Applied Econometric Framework"** (NBER w33344; arXiv 2412.07031, revised Dec 2025). Splits LLM use into prediction, which requires no training leakage, and estimation, which requires a small validation sample. Without validation data, the choice of model or prompt can swing estimates. The paper includes a practical checklist. [Med] — [NBER](https://www.nber.org/papers/w33344); [arXiv](https://arxiv.org/abs/2412.07031v4)
- **Mixed subjects design / PPI** (Broska et al., SMR 2025; `mixedsubjects` R package). See C1. [Med] — [RePEc](https://ideas.repec.org/a/sae/somere/v54y2025i3p1074-1109.html)
- **LLM-Measure (arXiv 2409.12722).** Generates text-based measures with a focus on validity, consistency and reproducibility. [Med; existence only] — [arXiv](https://arxiv.org/pdf/2409.12722)

**Agentic data analysis, multiverse and robustness automation (2026 wave)**
- **Miao et al. (arXiv 2607.01507, Jul 2026).** AI agents reproduced about 72% of the human ideological gap in effect estimates from a 42-team immigration many-analyst study. Introduces the "m-value" and an "Agentic Bootstrap" to locate a reported result within the analysis space. [Med] — [arXiv](https://arxiv.org/abs/2607.01507)
- **Gao & Xiao, "When AI Analysts Disagree: Agentic Multiverse Analysis…" (arXiv 2611.25198).** 150 autonomous coding agents on one dataset disagreed on the same kinds of choices as humans but across a narrower range. Showing them top-rated exemplars collapsed the dispersion through imitation. Proposes agentic multiverse analysis as decision support. [Med] — [arXiv](https://arxiv.org/pdf/2611.25198)
- **Gao & Xiao, "Nonstandard Errors in AI Agents" (arXiv 2603.16744, Mar 2026).** About 150 Claude Code agents tested 6 hypotheses on NYSE TAQ data and showed sizable nonstandard errors. AI multiverses may be structurally narrower than human ones. [Med] — [arXiv](https://arxiv.org/html/2603.16744v1)
- **Huang, Menkveld & Yu (2026).** Reuses the #fincap many-analyst setup. The AI–human gap comes mainly from AI concentrating on a narrower set of choices at each fork. [Med] — [SMU SKBI PDF](https://skbi.smu.edu.sg/sites/skbi.smu.edu.sg/files/2026-06/Day1_1000_Shihao%20Yu%20(paper).pdf)
- **Bertran, Fogliato & Wu (arXiv 2602.18710, Feb 2026).** Autonomous LLM analysts with an AI auditor, an automated analogue of many-analyst studies. Found wide dispersion of effect sizes and p-values across 3 datasets. [Med] — [arXiv](https://arxiv.org/abs/2602.18710)
- **AI-powered multiverse of finance natural experiments.** [Med; title only] — [arXiv 2611.25184](https://arxiv.org/pdf/2611.25184)

**AI replication and reproducibility checking**
- **Brodeur, Valenta, Marcoci, …, Stafford: human vs AI-assisted vs AI-led reproducibility RCT** (IZA DP 17645, Jan 2025). 288 researchers in 103 teams. Human-only and AI-assisted teams had similar success, and both beat AI-led teams; humans exceeded AI-led teams by 57 percentage points. Human-only teams found significantly more major errors than both AI conditions. Human and AI-assisted teams beat AI-led teams on robustness checks. [High] — [IZA](https://iza.org/publications/dp/17645). Published in PNAS 2026 as "AI-assisted teams outperform AI-led teams but not human-only teams…" (DOI 10.1073/pnas.2524747123; a repository lists 28 May 2026). [Med] — [Essex repository](https://repository.essex.ac.uk/43026/1/pnas_2025-24747RR_Manuscript_File.pdf)
- **REPRO-Bench (Hu et al., Findings of ACL 2025).** 112 social-science papers with public reproduction reports. The best off-the-shelf agent (AutoGPT, CORE-Agent or SWE-Agent) scored 21.4%, below the 25% random baseline for 4-way scoring. The authors' REPRO-Agent improved on the best prior agent by 71%. [Med] — [arXiv 2507.18901](https://arxiv.org/abs/2507.18901v1); [ACL](https://aclanthology.org/2025.findings-acl.1210)
  - PaperRepro (2026) reports +21.9% score agreement, fixes REPRO-Bench annotation issues, and releases REPRO-Bench-S. [Med] — [arXiv 2603.00058](https://arxiv.org/html/2603.00058)
  - "AI Coding Agents Can Reproduce Social Science Findings" (2026). [Low; title only] — [arXiv 2606.11447](https://arxiv.org/pdf/2606.11447)

### Inferences
- The defensible pattern across 2025–26 evidence is "AI-assisted, human-anchored." This holds in coding (human codebook, LLM application, human audit), in replication (AI-assisted roughly equals human, AI-led is much worse), and in measurement (LLM labels plus a gold-standard subsample with DSL or PPI).
- The single most damaging and under-adopted finding for empirical IS work is LLM hacking (about 31% wrong conclusions). Many IS econometric papers on digital traces now use LLM-derived variables such as sentiment, innovation type, toxicity or feature mentions. Bias-correction methods already exist (DSL, PPI, mixed subjects), but no turnkey workflow bundles them for IS researchers.
- AI multiverses are narrow and imitate exemplars. A robustness tool should therefore *seed diversity* (forced alternative specifications) rather than let agents converge.

### Gaps
- I found no independent peer-reviewed head-to-head of MAXQDA, ATLAS.ti and NVivo AI coding accuracy. The GMU (Ayik et al. 2026) and Essex (Wheeler 2026) studies are cited only by MAXQDA.
- I found no evaluations of Dovetail, LLMCode, or a "Codebook LLM" tool. Not verified.
- I could not confirm DSL's R package name or availability in this session.
- I found no agentic econometrics evaluation specific to IS datasets (GitHub, app stores).

---

## D2–D3. Data analysis — what is commonly unsolved, and gaps specific to IS researchers

### Takeaway
Unsolved:
- Inductive and grounded-theory coding, where κ is only moderate and "correct" codes have no ground truth.
- Construct validity of LLM measures, beyond reliability.
- Prompt and model sensitivity ("LLM hacking").
- Reproducibility as models change.
- Narrow AI multiverses.
- Absence of reporting standards.

IS-specific gaps: IS journals have editorials and principles, but no operational reporting checklist or validated workflow for LLM-based measurement, LLM-assisted qualitative analysis in case studies, or LLM-derived variables in IS econometrics.

### Cited Findings
- **Inductive and deductive reliability.** Inductive κ is about 0.57 for GPT-4 versus human, and deductive κ about 0.44–0.50 against a human–human baseline of 0.73. [Med] — [Penn State](https://pure.psu.edu/en/publications/exploring-inductive-and-deductive-qualitative-coding-with-ai-inve/); [QualiGPT](https://arxiv.org/pdf/2407.14925)
- **Codebooks need rework.** Codebooks written for humans need adaptation for LLMs. [Med] — [Dunivin EPJ DS 2025](https://epjds.epj.org/articles/epjdata/abs/2025/01/13688_2025_Article_548/13688_2025_Article_548.html)
- **Computational grounded theory (Nelson 2020, SMR).** A three-step pattern-detection, refinement and confirmation framework. LLM extensions note Nelson's "context problem." [Med] — [RePEc SMR 49(1)](https://econpapers.repec.org/RePEc:sae:somere:v:49:y:2020:i:1:p:3-42); [Neo-Grounded Theory arXiv 2509.25244](https://arxiv.org/pdf/2509.25244)
- **Prompt paraphrase can manufacture significance**, and about 31% of hypotheses reached wrong conclusions. [High] — [arXiv 2509.08825](https://arxiv.org/abs/2509.08825)
- **Model and prompt choice swings estimates without validation data.** [Med] — [Ludwig et al.](https://www.nber.org/papers/w33344)
- **Agreement can coexist with poor construct validity**, and authors call for journal reporting guidelines. [Med] — [arXiv 2606.28574](https://arxiv.org/pdf/2606.28574); [arXiv 2609.19866](https://arxiv.org/pdf/2609.19866)
- **AI-led reproducibility checking underperforms**, and AI-assisted teams find fewer major errors than humans. [High] — [IZA DP 17645](https://iza.org/publications/dp/17645)
- **Off-the-shelf agents fall below random** on REPRO-Bench. [Med] — [arXiv 2507.18901](https://arxiv.org/abs/2507.18901v1)
- **AI multiverses are narrower** and collapse toward exemplars. [Med] — [arXiv 2611.25198](https://arxiv.org/pdf/2611.25198)
- **IS-specific LLM text analytics framework (TAISR).** Five components: research objective, data collection, text-analytics task, LLM implementation, evaluation. Recommends a feasibility check with small data and classical ML before using an LLM. [Med] — [arXiv 2312.17278](https://arxiv.org/pdf/2312.17278)
- **Computationally intensive theory construction (CITC)** is an established IS research genre combining computation with human interpretation. [Med] — [Stevens publication page](https://researchwith.stevens.edu/en/publications/computationally-intensive-theory-construction/). The 2025 *JIT* paper applies SHAP to guide CITC and proposes a stepwise, replicable theorizing approach; it does not cover LLMs. [High] — [AISeL JIT 40(2)](https://aisel.aisnet.org/jit/vol40/iss2/5)

### Inferences (IS-specific gaps)
- **No IS reporting standard for LLM measurement.** IS reviewers have no MISQ, ISR or JAIS checklist (model version, prompts, temperature, validation sample, κ, construct definition, DSL/PPI correction). A generator or linter for such a methods appendix would fill a real need, especially since ISR's editorial stresses human control but gives no operational checklist (see the next section).
- **Grounded-theory and case-study analysis.** Vendor AI coding targets thematic or descriptive codes. IS grounded theory (Glaserian or Straussian, Urquhart-style) needs constant comparison, memoing, theoretical sampling and audit trails. LLM tools rarely represent these steps, and none surface negative cases explicitly. HICode, AcademiaOS and Neo-GT are research prototypes outside IS.
- **IS econometrics with LLM-derived variables.** Common IS designs (DiD and panel models on GitHub, app-store or online-community data) increasingly use LLM labels as treatments, outcomes or controls. No IS-facing tool bundles a gold-standard sampling plan, DSL or PPI correction, and an LLM-hacking sensitivity report.
- **PLS-SEM and CB-SEM researchers** lack tooling that connects LLM-assisted item work (C) to measurement-model evaluation (D): for example, predicting HTMT or discriminant-validity risks from item semantics before data collection, then comparing against observed HTMT.

### Gaps
- I could not access MISQ's current author guidelines on generative AI. The MISQ Editor's Comments item found (vol. 47, no. 3, 2023) is older; it says authors must show how GenAI use ensures proper attribution of ideas. [Med] — [MISQ Editor's Comments](https://misq.umn.edu/misq/article/47/3/i/3416/Editor-s-CommentsEditing-Innovation-in-MIS)
- I found no 2025–26 MISQ or ISR *methods article* (as opposed to an editorial) that empirically validates LLM qualitative coding for IS.

---

## E. What IS journals and venues say (2024–2026)

### Takeaway
IS outlets have editorials and position pieces, not operational standards. Their common line is that AI can assist with mechanical tasks (initial codes, memos, summaries), while interpretive and theorizing work stays human, with disclosure and attribution required. The most active IS methods thread is computational theory construction, with an ICIS 2026 professional development workshop (PDW) on generative AI for theory construction.

### Cited Findings
- **ICIS 2026 PDW, "Generative AI and Computational Theory Construction: Challenges and Opportunities"** (Drechsler, Cologne; Grisold, WU Vienna). Argues LLMs expand computational theory construction in data generation and analysis, and flags transparency, reproducibility and validation concerns. Format: panel plus mentoring roundtables. [High] — [AISeL ICIS 2026](https://aisel.aisnet.org/icis2026/pds/pds/3/)
- **ISR editorial, "Inventing with Machines: Generative AI and the Evolving Landscape of IS Research"** (ISR 36(4), 2025). "Core interpretive work must remain under human control" while AI assists mechanical tasks. Its example has AI propose initial codes and memos that are then reconciled with human coding. [Med; INFORMS page 403, via search summary] — [INFORMS](https://pubsonline.informs.org/doi/10.1287/isre.2025.editorial.v36.n4)
- **JIT guest editorial, "Next-generation IS research methods"** (JIT 40(2) 2025, pp. 102–121, DOI 10.1177/02683962251340699). Discusses generative AI as a potential productivity enhancer across qualitative, quantitative and engaged research. [Med; full text not extracted] — [SAGE](https://journals.sagepub.com/doi/10.1177/02683962251340699)
- **MIS Quarterly Executive editorial (Sep 2025)** on GenAI and doctoral education, which discloses ChatGPT 5.0 use in its own qualitative analysis. [Med] — [AISeL MISQE](https://aisel.aisnet.org/cgi/viewcontent.cgi?article=1635&context=misqe)
- **AMCIS 2025 paper** proposes pairing grounded theory methodology with human expertise and LLMs, because current computational methods lack contextually rich explanations alongside codes. [Med] — [AISeL AMCIS 2025](https://aisel.aisnet.org/amcis2025/data_science/sig_dsa/3)
- **Adjacent management outlets.** *Organization Science* 2026 editorial, "Qualitative Research in the Age of AI: Considerations, Critiques, and Craft," describes a split between embracing and largely rejecting AI in qualitative research. [Med] — [INFORMS Org Sci](https://pubsonline.informs.org/doi/abs/10.1287/orsc.2026.ed.v37.n6). An *Organization Studies* essay focuses on AI in qualitative analysis. [Med] — [SAGE](https://journals.sagepub.com/doi/10.1177/01708406261452993)
- **Theory building with LLMs** in strategy: Tranchero et al., NBER w33033, "Theorizing with Large Language Models." [Med] — [NBER](https://nber.org/papers/w33033)

### Inferences
- IS editorial guidance is principled but non-operational. A hackathon tool that turns these principles into a checklist plus an audit trail would be timely: human-control checkpoints, a disclosure template, a validation-sample plan and a provenance log. It also fits the ICIS 2026 PDW's stated concerns (transparency, reproducibility, validation).

### Gaps
- I found no MISQ, ISR or JAIS 2025–26 *reporting guideline* specific to LLM-based measurement or coding. The search did not surface one, and the INFORMS and MISQ pages were partly inaccessible.
- I did not retrieve the full text of the JIT 2025 editorial; PDF text extraction was unavailable in this environment.
- Kai Larsen's IS-specific construct-identity work: the ICIS 2024 paper exists [Med]; no 2025–26 IS-journal publication was found, and the ALIGNS preprint was withdrawn.

---

## F. Hackathon-sized opportunity seeds (5–7 hours; not already well served)

### Takeaway
The best seeds wrap existing validated methods (DSL/PPI, per-code prompting, AI interviewing, multiverse) into IS-specific Claude skills or agents that add a validation or audit layer. That layer is consistently missing in vendor tools and is the thing reviewers will ask for. Public test corpora exist for demos:
- Anthropic Interviewer transcripts on Hugging Face [High] — [Anthropic](https://www.anthropic.com/research/anthropic-interviewer)
- Twin-2K-500 on Hugging Face [Med] — [HF dataset](https://huggingface.co/datasets/Shar999/Twin-2K-500_edit) (note: this is an edited copy; the original repository was not verified)
- REPRO-Bench on Hugging Face [Med] — [HF](https://huggingface.co/datasets/ljx529/REPRO-Bench)

### Cited Findings (evidence motivating the seeds)
- LLM hacking: about 31% wrong conclusions; human labels protect against false positives. [High] — [arXiv 2509.08825](https://arxiv.org/abs/2509.08825)
- DSL and PPI give valid inference with a designed gold-standard subsample. [Med] — [arXiv 2306.04746](https://arxiv.org/html/2306.04746v3); [mixedsubjects](https://stat.ethz.ch/CRAN/web/packages/mixedsubjects/vignettes/introduction.html)
- Per-code prompts improve κ; codebooks need machine adaptation. [Med] — [arXiv 2401.15170](https://arxiv.org/html/2401.15170v2)
- LLM pretesting catches about 75% of seeded flaws and complements expert review. [Med] — [ISER](https://www.iser.essex.ac.uk/?p=233381)
- The leading construct-validity LLM tool (ALIGNS) is withdrawn; jingle-jangle work is psychology-only. [High] — [arXiv](https://arxiv.org/abs/2509.09723)
- Bot detection is closed and vendor-run. [Med] — [Retraction Watch](https://retractionwatch.com/2026/04/30/are-ai-chatbots-infiltrating-online-survey-data-not-yet-says-new-study/)
- AI-assisted (not AI-led) replication matches humans; AI multiverses are narrow. [High] — [IZA](https://iza.org/publications/dp/17645); [Med] — [arXiv 2611.25198](https://arxiv.org/pdf/2611.25198)
- Scraping agents have low recall; selector-generation hybrids work better. [Med] — [WebLists](https://arxiv.org/html/2504.12682v1)

### Inferences — seeds (one line each)

**C: Data collection**
1. **IS Construct Clash Checker.** A Claude skill that embeds a draft scale's items and definitions against a curated library of published IS constructs (TAM, UTAUT, trust, IT identity …). It flags jingle-jangle and likely HTMT or discriminant-validity risk *before* fielding, and emits an item-sorting content-validity task.
2. **Synthetic cognitive-pretest panel.** A multi-persona Claude agent that runs think-aloud, paraphrase and probe pretests on survey items and outputs a problem-coded report. It frames itself as complementary to expert review, per the ISER finding, and explicitly does *not* produce substantive estimates.
3. **Case-study protocol to AI interviewer compiler.** Converts a semi-structured IS case-study or grounded-theory protocol into a Claude interviewer with informant-role awareness, a saturation tracker and theoretical-sampling memos. It exports transcripts plus memos in a QDA-importable format.
4. **Open survey-integrity auditor.** A transparent post-hoc pipeline that produces a reviewer-ready exclusion report, as an open alternative to the closed Prolific checker. Inputs: Qualtrics paradata (timing, paste or focus events), reverse-shibboleth and consistency items, response-style statistics, and an LLM-text likelihood score.
5. **Digital-trace collection planner.** A Claude agent that turns an IS research question (GitHub, app stores, Reddit) into an access plan covering API vs scrape, ToS and DSA Art. 40 fit, and data management. It generates *deterministic* extractors (selectors or API calls) instead of a free-roaming browser agent, plus a validation-sample spec.

**D: Data analysis**
1. **LLM-Label Inference Guard.** Takes a dataset with LLM-coded variables, designs the gold-standard subsample, collects human labels in a lightweight UI, runs DSL or PPI-corrected regressions, and reports a prompt-paraphrase "LLM-hacking" sensitivity table, i.e. the share of prompt variants that flip significance.
2. **Codebook-to-LLM coder with reliability report.** Adapts a human codebook for machines, runs per-code prompts, computes κ against a human subsample, queues disagreements for adjudication, and exports to NVivo, ATLAS.ti or MAXQDA. The point is auditable deductive coding for IS case data.
3. **Grounded-theory negative-case companion.** During human open and axial coding, the LLM retrieves counterexamples and disconfirming excerpts for each emerging category and logs memos and decisions as an audit trail. This supports constant comparison without automating interpretation.
4. **Diversity-forced robustness agent.** Given an IS replication package (R or Stata), the agent generates a specification curve and m-value while *forcing* coverage of alternative choices (fixed effects, clustering, samples, LLM-label versions) to counter the narrowness of AI multiverses. It outputs a human-review memo, per the Brodeur finding that AI-led checking underperforms.
5. **LLM-methods disclosure linter for MISQ, ISR and JAIS.** Scans a methods section or code repository and generates the missing reporting items: model and version, prompts, temperature, validation design, κ and validity evidence, bias correction, data provenance, and human-control checkpoints. It operationalizes the ISR editorial's human-control principle and the 2026 calls for reporting guidelines.

### Gaps
- Whether any 2026 hackathon or commercial tool already implements seeds D1 or C1 for IS specifically was not exhaustively checked. The searches here found no such IS-specific tool.
- Feasibility in 5–7 hours assumes existing packages: DSL or PPI implementations in R or Python, and embedding models. The DSL package name and API were not verified in this session.

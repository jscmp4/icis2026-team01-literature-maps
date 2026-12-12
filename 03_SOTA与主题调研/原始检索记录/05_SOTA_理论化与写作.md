# SOTA: AI for (E) Theorizing & Hypothesis Generation and (F) Academic Writing Assistance — research notes (as of 2026-12-11)

Confidence tags: **[H]** = primary source page read in this session; **[M]** = secondary source or search-engine summary of a primary source (not read in full); **[L]** = single thin/self-reported/aggregator source, treat as unverified. Newest-first within each list where dates are known.

## E1. Strongest current "AI scientist" / hypothesis-generation systems: capabilities and published evaluations

### Takeaway
In 2026, the flagship systems (Sakana's AI Scientist, Nature, Mar 2026; Google Co-Scientist, Nature, May 2026; Edison's Kosmos, Nov 2025) can generate hypotheses, run computational analyses and write papers. Evaluation is still mostly case studies, LLM-judge scores or one-off peer-review stunts. None of these systems targets theory in the social-science sense (constructs, mechanisms, boundary conditions). They are built for ML, biology and data-rich domains.

### Cited Findings
**Google Co-Scientist / Gemini for Science (newest first)**
- 19 May 2026: Google DeepMind published Co-Scientist in *Nature* (DOI s41586-026-10644-y). It is a Gemini multi-agent system that works in three phases. *Generate*: a generation agent plus a proximity agent that clusters hypotheses for diversity. *Debate*: a reflection agent acts as virtual peer reviewer, and a ranking agent runs an Elo "idea tournament" of pairwise debates. *Evolve*: an evolution agent and a meta-review agent produce the final proposal. A supervisor agent coordinates, and tools include web search, ChEMBL, UniProt and AlphaFold. [H] — [DeepMind blog](https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/)
- The blog reports validation only through selected case studies: a repurposed liver-fibrosis drug candidate blocked 91% of a scarring-linked response in lab tests, plus an aging/integrated-stress-response hypothesis later confirmed in the lab. It gives no systematic accuracy, novelty or Elo metrics. Google frames the tool as "a partner in research, not a replacement," with CBRN misuse testing and classifiers for unethical goals. [H] — [DeepMind blog](https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/)
- Access: Co-Scientist powers an experimental "Hypothesis Generation" tool for individual researchers (registration at labs.google/science). An enterprise preview runs with Daiichi Sankyo, Bayer Crop Science and US National Labs (DOE Genesis Mission). [H] — [DeepMind blog](https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/)
- At Google I/O 2026, "Gemini for Science" bundled Co-Scientist, AlphaEvolve, Empirical Research Assistance (ERA) and NotebookLM. MIT Technology Review reported that Co-Scientist was still not publicly available, but researchers could apply for Gemini for Science access. [M] — [Google blog, Gemini for Science](https://blog.google/innovation-and-ai/technology/research/gemini-for-science-io-2026/?linkId=61968100); [MIT Tech Review, 22 May 2026](https://www.technologyreview.com/2026/05/22/1137813/google-i-o-showed-how-the-path-for-ai-science-is-shifting/?lang=de)
- AlphaEvolve (May 2025) is a Gemini-powered evolutionary coding agent. It found a 4x4 complex-matrix multiplication algorithm that improves on Strassen (1969) in some cases, "improves the state of the art for 14 matrix multiplication algorithms," and sped a Gemini kernel by 23% (about 1% training-time reduction). Outside researchers urged caution until the results are tested more broadly. [M] — [DeepMind blog](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/); [MIT Tech Review](https://www.technologyreview.com/2025/05/14/1116438/)

**Sakana AI Scientist (v1 2024 → v2 2025 → Nature 2026)**
- 26 Mar 2026: "The AI Scientist" was published open-access in *Nature* by Sakana, UBC, Vector Institute and Oxford (Lu, Lu, Lange, Yamada, Hu, Foerster, Ha, Clune). The end-to-end pipeline covers idea generation, novelty checking, experiment code, analysis, write-up and an automated reviewer. The paper reports that paper quality, as judged by the automated reviewer, rises with stronger foundation models. [H] — [Sakana announcement](https://sakana.ai/ai-scientist-nature/); [UBC news](https://www.cs.ubc.ca/news/2026/03/ai-scientist)
- ICLR 2025 ICBINB workshop: a fully AI-generated paper from AI Scientist-v2 received scores of 6, 7 and 6 (mean 6.33), above the average acceptance threshold and higher than 55% of human papers. Sakana had the organizers' permission and withdrew the paper as pre-agreed. [H] — [Sakana](https://sakana.ai/ai-scientist-nature/). Sakana's team acknowledged the workshop bar is lower than for main-conference papers. [M] — [Scientific American](https://www.scientificamerican.com/article/ai-wrote-a-scientific-paper-that-passed-peer-review)
- The automated reviewer (an "Area Chair" that combines 5 reviews, NeurIPS guidelines) achieved 69% balanced accuracy against thousands of OpenReview decisions. Its F1 exceeded inter-human agreement in the NeurIPS 2021 consistency experiment. [H] — [Sakana](https://sakana.ai/ai-scientist-nature/)
- Self-reported limitations: naive or underdeveloped ideas, weak methodological rigor, hallucinations, inaccurate citations, duplicated figures, and a restriction to computational experiments. [H] — [Sakana](https://sakana.ai/ai-scientist-nature/)
- A later "Agentic Scientist" / AI-Scientist-v3 release is mentioned only in social media. [L, not verified] — [search summary](https://sakana.ai/ai-scientist-nature/)

**FutureHouse → Edison Scientific (Robin, Kosmos)**
- Kosmos (arXiv 2511.02824, 4 Nov 2025; 37 authors): given an objective and a dataset, it runs up to 12 h with 200 agent rollouts, reads about 1,500 papers and executes about 42,000 lines of code per run. Independent scientists rated 79.4% of report statements accurate. It reported 7 discoveries (3 reproduce unpublished or preprint findings, 4 are novel). A 20-cycle run was equated to about 6 months of collaborator time. [H] — [arXiv abstract](https://arxiv.org/abs/2511.02824)
- Edison itself calls the time-savings estimates "intrinsically suspect." [M] — [Edison news](https://edisonscientific.com/news/announcing-kosmos). An independent audit (Nusrat & Nusrat, arXiv 2511.13825) reconstructed 3 radiation-biology analyses. It argues that fluent output does not establish validity and that outputs should be treated as preliminary hypotheses. [M] — [arXiv 2511.13825](https://arxiv.org/pdf/2511.13825v1)
- Edison Scientific was spun out of FutureHouse in 2025. A deal to deploy Kosmos across Pfizer R&D was reported. [M] — [Ground News](https://ground.news/article/futurehouse-spins-out-edison-scientific-for-ai-research_c6a2ae); [R&D World](https://www.rdworldonline.com/?p=84147)
- Robin (FutureHouse, 2025) is a multi-agent system that proposed improving RPE phagocytosis for dry AMD. Ripasudil enhanced this in cell experiments, which falls well short of showing efficacy in patients. [L] — [single news-style article](https://www.techbloat.com/?p=1905550); primary FutureHouse paper not read

**Other "AI scientist" claims (mostly company-sourced)**
- Agents4Science 2025 (Stanford, 22 Oct 2025) was the first conference with AI agents as primary authors and reviewers. Science News reports 314 submissions and 48 accepted. Each paper had to document human–AI collaboration at every stage. Most papers were CS, with some in economics, psychology and biology. [H] — [Science News](https://www.sciencenews.org/?p=3161586); [organizers' arXiv 2511.15534, Bianchi, Queen, Thakkar, Sun, Zou](https://arxiv.org/abs/2511.15534v1)
- Pipeline per the organizers' paper (via search summary): 315 submissions, 62 desk-rejected, 253 reviewed by 3 LLM reviewers, top 79 got human expert review, 48 accepted. The AI reviewers were reportedly GPT-5, Gemini 2.5 and Claude Sonnet 4. SCMP quotes Zou as saying 47 papers were accepted, which conflicts with the 48 above. [M] — [arXiv PDF](https://arxiv.org/pdf/2511.15534); [SCMP](https://www.scmp.com/news/china/science/article/3331218/why-ai-scientists-fail-impress-human-experts-one-kind-online-conference)
- Reviewer Risa Wechsler judged the papers technically correct but "neither interesting nor important." She warned that technical skill can "mask poor scientific judgment." A Berkeley economist's team found the AI repeatedly gave a wrong policy date. [H] — [Science News](https://www.sciencenews.org/?p=3161586). Press also reports hallucinated references and redundant code and text. [M] — [SCMP](https://www.scmp.com/news/china/science/article/3331218/why-ai-scientists-fail-impress-human-experts-one-kind-online-conference)
- Intology's Zochi: "Tempest" (multi-turn jailbreaking) was accepted to the ACL 2025 main conference. Intology claims the AI did the direction, method, experiments and draft, with a meta-review score of 4 (top 8.2%). Researchers criticized Intology and Autoscience for submitting AI papers to ICLR workshops without prior notice, whereas Sakana had informed the organizers. [M, company-sourced] — [Intology LessWrong post](https://www.lesswrong.com/posts/LtsgfGsXpiLTSGpaW/zochi-publishes-a-paper); [Sohu](https://www.sohu.com/a/899774939_129720)
- Autoscience Carl: the company claims 3 of 4 ICLR 2025 workshop submissions were accepted, and the papers were later withdrawn. It raised a $14M seed round in March 2026. [M/L, company-sourced] — [R&D World](https://rdworldonline.com/startup-autoscience-says-its-ai-agent-carl-just-wrote-the-first-academically-peer-reviewed-paper/); [SiliconANGLE](https://siliconangle.com/2026/03/19/autoscience-builds-automated-research-lab-machine-learning-models-14m/)

**Frontier-lab science programs**
- OpenAI, Nov 2025, "Early experiments in accelerating science with GPT-5": case studies in math, physics, biology, CS, astronomy and materials science. Examples include help with an Erdős-problem proof and a proposed immune-cell mechanism. Results are framed as useful under expert oversight, and limitations are documented. [M] — [OpenAI](https://openai.com/index/accelerating-science-gpt-5/)
- Anthropic, 27 Aug 2026: a Claude Team plan for scientists (10,000 seats, free standard or $15/month premium, for PIs at academic or nonprofit institutions). AI for Science credits now extend beyond biology, up to $50k per project. The "Claude Science" workbench launched in June 2026; it integrates common research tools and produces "auditable artifacts." Biology and chemistry users are limited to Opus-class models, and some models block professional bio and drug queries for dual-use reasons. The page does not mention social sciences. [H] — [Anthropic](https://anthropic.com/news/expanding-support-for-scientists). Claude Science beta was dated 30 Jun 2026. [M] — [search summary](https://anthropic.com/news/ai-for-science-expands-foundations-research-institutions)

### Inferences
- The strongest systems are hypothesis/experiment loops for data-rich or computational domains. Their "evaluation" is a mix of LLM-judge scores (Sakana), curated wet-lab case studies (Google) and expert-rated statement accuracy (Kosmos, 79.4%). None measures theoretical contribution as IS reviewers understand it.
- The Co-Scientist architecture (generate → reflect → Elo tournament → evolve, plus a proximity/diversity agent) is the most transferable design pattern for a hackathon "competing explanations / lens tournament" tool. It is buildable with Claude subagents in a few hours.
- Big-lab science products (Gemini for Science, Claude Science, OpenAI for Science) are lab- and STEM-oriented. Social-science and IS theorizing is not an explicit target, which leaves room for niche tools.

### Gaps
- Could not read the organizers' full Agents4Science paper (arXiv HTML 404; PDF not parseable here). AI-vs-human reviewer agreement figures and the distribution of AI-involvement levels remain unverified.
- Did not verify "Claude for Life Sciences" (Oct 2025) details or any OpenAI 2026 "for Science" update beyond Prism.
- Robin primary paper not read. The Google Co-Scientist Nature paper's title and quantitative evaluation were not read; the blog gives none.

## E2. Social-science / management / IS work on AI-assisted theorizing and hypothesis generation

### Takeaway
There is a real but scattered literature. It splits into three families:
- **Data → hypotheses:** Ludwig & Mullainathan; HypoGeniC/HypoBench; ExperiGen.
- **LLM-as-simulated-subjects for theory testing:** Manning, Zhu & Horton; Tranchero et al. (GABE).
- **Conceptual IS/management essays** on human–GenAI theorizing: Jarvenpaa & Klein (JAIS 2024); ISR/ISJ 2025 editorials.

The newest IS-flavored artifact is Huang & Cao (Oct 2026), a theory-oriented agent that diagnoses which theorizing approach a gap needs. Very little operationalizes IS-specific theory notions (lenses, nomological networks, boundary conditions).

### Cited Findings
- **Huang & Cao (Binghamton), arXiv 2610.05728, 5 Oct 2026**, "From Research Gaps to Theoretical Opportunities: Theory-Oriented GenAI for Research Opportunity Evaluation." It is an agentic system in three stages:
  1. Broaden the theoretical search space and build a provisional Candidate Knowledge Graph.
  2. Reconstruct source-grounded evidence and the "theory state."
  3. Diagnose whether an unresolved configuration needs theory development, and if so, which theorizing approach.

  The demo case is human oversight of agentic AI in organizations: the transparency→trust link is routed to mechanism-based theorizing because the mechanism is underspecified. The authors argue that "literature gaps alone are insufficient for identifying theoretical opportunities." [H] — [arXiv abstract](https://arxiv.org/abs/2610.05728)
- **ExperiGen (arXiv 2602.07983, Feb 2026, Adobe/IIIT-D et al.)**: a Generator proposes hypotheses and an Experimenter tests them, in a two-phase Bayesian-optimization-inspired search. It reports 2–4x more statistically significant hypotheses and hypotheses 7–17% more predictive than prior methods. Senior faculty rated 25 hypotheses: 88% moderately or strongly novel, 70% impactful. An A/B test reported p < 1e-6 and a "344% effect size." [H] — [arXiv](https://arxiv.org/abs/2602.07983)
- **HypoGeniC / HypoBench (U Chicago; arXiv 2504.11524, rev. Feb 2026)**: HypoBench covers 7 real-world plus 5 synthetic tasks, 194 datasets, 4 LLMs and 6 methods. Data-driven methods beat zero-shot and few-shot prompting, and literature+data combined performed best. The best setups recover only 38.8% of ground-truth hypotheses on synthetic tasks. Code is available on PyPI as `hypogenic`. [M] — [arXiv](https://arxiv.org/abs/2504.11524); [PyPI](https://pypi.org/project/hypogenic/)
- **Ludwig & Mullainathan, QJE 139(2), 2024, pp. 751–827**: a semi-automated ML + human-interpretation procedure that produces interpretable hypotheses from high-dimensional data. In the mugshots → judge-detention application, the model captures up to half of the predictable variation and surfaces "well-groomed" and "heavy-faced" as new candidate traits; 54 participants rated morphed image pairs. [M] — [NBER w31017](https://www.nber.org/papers/w31017); [QJE PDF](https://voices.uchicago.edu/jensludwig/files/2024/02/QJE-machine-learning-for-hypothesis-generation-202461-8f8c19422434d44d.pdf)
- **Manning, Zhu & Horton, "Automated Social Science" (NBER w32381 / arXiv 2404.11794, 2024)**: structural causal models serve as the hypothesis language, the agent blueprint and the analysis plan. LLMs as simulated subjects get effect signs right but not magnitudes, and predictions improve when conditioned on the fitted SCM. [M] — [arXiv](https://arxiv.org/abs/2404.11794); [NBER](https://www.nber.org/papers/w32381)
- **Tranchero, Brenninkmeijer, Murugan & Nagaraj, "Theorizing with LLMs" (NBER w33033, Oct 2024)**: GABE (Generative AI-Based Experimentation) runs in-silico multi-agent experiments to develop, validate and extend strategy theory, including boundary conditions and mechanisms (agents can be asked to explain their decisions). It is presented as a complement to existing theorizing methods. The authors disclose OpenAI credits and research support. [H] — [NBER](https://nber.org/papers/w33033)
- **Project APE (U Zurich Social Catalyst Lab, 2026)**: a fully automated pipeline producing empirical economics policy papers from public-API data, with an 11-model / 7-provider ensemble for review and code audit and an LLM-judge tournament against human papers. Human papers substantially outperform AI papers on average. None are peer-reviewed, and the judge may be biased toward familiar topics. [M] — [VoxEU/CEPR column](https://cepr.org/index%2Ephp/voxeu/columns/literature-support-and-capabilities-autonomous-research-agents); [Zampa 2026 WP](https://repec.graduateinstitute.ch/pdfs/Working_papers/HEIDWP14-2026.pdf); [project summary](https://velikov-mihail.github.io/ai-econ-wiki/summaries/project-ape)
- **Psychology and social science hypothesis studies**:
  - LLM + causal-graph well-being hypotheses matched "novice experts" (doctoral students) and beat LLM-only hypotheses on novelty (Tong et al., arXiv 2402.14424).
  - MOOSE (arXiv 2309.02726): 3 social-science PhD experts rated 400 hypotheses. Novelty rose from 2.483 to 3.390 with feedback loops, and GPT-4 ratings were consistent with the experts. The paper warns that pushing for novelty alone yields incorrect or vague hypotheses.
  - [M] — [Tong et al.](https://arxiv.org/pdf/2402.14424v3.pdf); [MOOSE](https://arxiv.org/html/2309.02726)
- **IS / management conceptual work**:
  - Jarvenpaa & Klein, "New Frontiers in IS Theorizing: Human-gAI Collaboration," JAIS 25(1), 2024, pp. 110–121 (conceptual essay, no empirical evaluation). [M] — [AIS eLibrary](https://aisel.aisnet.org/jais/vol25/iss1/6)
  - ISR 2025 editorial "Inventing with Machines: Generative AI and the Evolving Landscape of IS Research" holds that humans keep responsibility for framing, theoretical development, interpretive judgment and contribution. [M; page 403 when fetched] — [INFORMS](https://pubsonline.informs.org/doi/abs/10.1287/isre.2025.editorial.v36.n4)
  - An ISJ editorial argues GenAI is neither "just another IT artifact" nor a "colleague." [M; not read] — search summary only
  - MISQ (Sept 2025) editorial on novelty, rigor and relevance: novelty is a dominant yet poorly specified criterion. [M] — [PDF](https://pweb.fbe.hku.hk/~mchau/papers/MISQ2025Novelty.pdf)
  - MISQ 2021 special issue on next-generation theorizing (includes the computationally intensive theory construction stream) as background. [M] — [MISQ SI intro](https://misq.umn.edu/skin/frontend/default/misq/pdf/V45I1/15434_SI_Introduction.pdf)
- **Qualitative → theory tools**:
  - AMCIS 2025 (Lomo & Salam) on human+LLM Grounded Theory Methodology in IS. [M] — [AIS eLibrary](https://aisel.aisnet.org/amcis2025/data_science/sig_dsa/3)
  - LOGOS (arXiv 2509.24294): an end-to-end grounded-theory pipeline from raw text to a hierarchical theory. [M] — [arXiv](https://arxiv.org/abs/2509.24294v2)
  - AcademiaOS (arXiv 2403.08844; user study n=19). [M] — [arXiv](https://arxiv.org/pdf/2403.08844)
- Organization Theory editorial essay (2024): weighs LLM support for conceptual work against limits in how LLMs "reason" and urges disclosure of LLM use in theorizing. [M] — [Sage](https://sage.cnpereading.com/doi/10.1177/26317877241239056)

### Inferences
- The data→hypothesis family (HypoGeniC, ExperiGen, Ludwig–Mullainathan) optimizes predictive or statistical significance. IS theory reviewers instead value explanation, mechanism, lens fit and boundary conditions. Huang & Cao (2026) is the closest to IS-style theorizing but is a fresh preprint with only a single demo case.
- The simulation family (Manning et al., GABE) fits "stress-testing propositions" but is weak on magnitudes. It suits probing boundary conditions and mechanisms rather than estimating effects.
- No tool found operationalizes canonical IS lenses (affordances, institutional theory, sociomateriality, structuration, TAM/UTAUT) as switchable "theoretical lenses" with grounding in canonical sources. This is the clearest open space for the hackathon.

### Gaps
- No AMR/AMJ/MISQ 2025–2026 article specifically on "LLMs as theorizing partners" was found by search. Absence is not confirmed; the AMR site was not searched directly.
- No empirical evaluation of any tool on IS-specific theory quality (e.g., rated by IS senior scholars) was found.
- The "Batista & Ross" reference in the brief could not be identified. The ISJ editorial's authors and title were not captured.

## E3. Quality, novelty and feasibility trade-offs and failure modes; what is commonly unsolved

### Takeaway
The strongest evidence shows LLM ideas look more novel at the ideation stage but lose that advantage once executed. AI-scientist pipelines also exhibit specific integrity failures: post-hoc selection (p-hacking), benchmark cherry-picking, hallucinated citations and fabricated details. LLM-judge evaluation is itself unreliable.

### Cited Findings
- Si, Yang & Hashimoto (Stanford; ICLR 2025): with 100+ NLP researchers, blind reviews rated LLM ideas significantly more novel than expert ideas (p<0.05) but slightly less feasible. They flagged weak LLM self-evaluation and a lack of idea diversity. [M] — [arXiv 2409.04109](https://arxiv.org/abs/2409.04109); [ICLR 2025](https://iclr.cc/virtual/2025/poster/29961)
- Si, Hashimoto & Yang, "The Ideation–Execution Gap" (arXiv 2506.20803; ICLR 2026 poster): 43 experts each spent 100+ hours executing randomly assigned human or LLM ideas. LLM ideas dropped significantly more than human ideas on novelty, excitement, effectiveness and overall score (p<0.05), and on many metrics the rankings flipped in favor of human ideas. [M] — [arXiv](https://arxiv.org/abs/2506.20803v1); [ICLR 2026](https://www.iclr.cc/virtual/2026/poster/10010564)
- Luo, Kasirzadeh & Shah, "The More You Automate, the Less You See" (NeurIPS 2025) identify four failure modes: inappropriate benchmark selection, data leakage, metric misuse, and post-hoc selection bias (an internal reward decides which experiments get reported, akin to p-hacking). In an ablation, 79.6% of runs chose the first four listed benchmarks. An LLM auditor works better with logs and code, and the authors recommend venues require trace logs plus code. [M] — [arXiv 2509.08713](https://arxiv.org/abs/2509.08713)
- Sakana's own limitations list: naive ideas, weak rigor, hallucinations, inaccurate citations, duplicated figures. [H] — [Sakana](https://sakana.ai/ai-scientist-nature/)
- Agents4Science: papers were "neither interesting nor important"; technical skill masks poor judgment; wrong facts recurred. [H] — [Science News](https://www.sciencenews.org/?p=3161586)
- APE: human papers outperform AI papers on average. LLM-judge outcomes may favor familiar, literature-supported topics. [M] — [Zampa 2026](https://repec.graduateinstitute.ch/pdfs/Working_papers/HEIDWP14-2026.pdf)
- HypoBench: best methods recover only 38.8% of ground-truth hypotheses on harder synthetic tasks. [M] — [arXiv 2504.11524](https://arxiv.org/abs/2504.11524)
- LLM-as-subject simulations get signs but not magnitudes. [M] — [Manning et al.](https://arxiv.org/abs/2404.11794)
- Kosmos: 79.4% of statements accurate, so roughly 1 in 5 is not. An independent audit cautions that outputs are preliminary. [H] — [arXiv](https://arxiv.org/abs/2511.02824); [M] — [Nusrat & Nusrat](https://arxiv.org/pdf/2511.13825v1)

### Inferences
- Commonly unsolved:
  1. Validating ideas before costly execution; novelty ratings at the ideation stage mislead.
  2. Multiplicity and forking-paths control when agents search many hypotheses. ExperiGen's "2–4x more significant hypotheses" is exactly the pattern that needs correction.
  3. Provenance and citation integrity.
  4. Importance and "interestingness" judgment.
  5. Idea diversity (homogeneous outputs).
  6. Trustworthy evaluation without LLM-judge circularity.
- For IS, the most relevant failure is unfalsifiable "theory-sounding" propositions that are novel-looking but lack a mechanism or boundary conditions. No tool checks for this.

### Gaps
- No study found that quantifies p-hacking or HARKing rates specifically in LLM-driven social-science hypothesis search. The concern is inferred from Luo et al. and multiplicity logic.

## E4. IS-specific gaps for theorizing tools and hackathon opportunity seeds

### Takeaway
IS researchers need tools that reason in IS theory's own units: constructs, relationships, mechanisms, boundary conditions, levels of analysis and named lenses. Every claim should be traceable to canonical sources or to qualitative evidence. Current AI-scientist systems target predictive hypotheses in STEM or ML.

### Cited Findings
- IS editorials keep framing, theoretical development and contribution as human responsibilities. [M] — [ISR 2025 editorial](https://pubsonline.informs.org/doi/abs/10.1287/isre.2025.editorial.v36.n4)
- AIS/MISQE require human authors and disclosure of AI use for idea generation, literature review, analysis and drafting. [M] — [MISQE publication ethics](https://aisel.aisnet.org/misqe/publication_ethics.html)
- Huang & Cao show that "gap ≠ theoretical opportunity" can be operationalized as an agent pipeline. [H] — [arXiv 2610.05728](https://arxiv.org/abs/2610.05728)
- The Co-Scientist tournament/debate architecture is a validated design pattern for generating and ranking competing hypotheses. [H] — [DeepMind](https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/)
- Venues are moving toward requiring logs and code for auditability of AI-generated science. [M] — [Luo et al.](https://arxiv.org/abs/2509.08713)

### Inferences
**Opportunity seeds for E (each buildable in 5–7 h as a Claude skill or agent):**
1. **Lens Tournament**: given a phenomenon and findings, spawn one subagent per IS lens (affordance, institutional, sociomateriality, structuration, IS success, TAM/UTAUT). Each produces a competing explanation with mechanism, boundary conditions and a discriminating observation. A judge agent then runs a Co-Scientist-style Elo/debate round.
2. **Proposition Stress-Tester ("Reviewer 2 for theory")**: input propositions or a nomological network (constructs + arrows). Check construct clarity and definitional overlap, tautology, level-of-analysis mismatches, missing boundary conditions, rival paths and confounds, and falsifiability. Output counterexamples and boundary-condition probes, optionally via a GABE-style simulation.
3. **Gap → Theorizing-Move Diagnoser**: classify a candidate contribution as gap-spotting vs problematization vs mechanism or boundary extension (after Huang & Cao 2026). Recommend which theorizing approach fits, grounded in retrieved IS literature (OpenAlex/Semantic Scholar plus AIS eLibrary metadata).
4. **Qual-to-Theory Provenance Trail**: from coded interview excerpts (Gioia-style first-order → second-order → aggregate) to propositions. Every proposition links to its supporting quotes, and the tool flags propositions with no data support (anti-fabrication) plus disconfirming evidence.
5. **Forking-Hypotheses Ledger**: wrap any LLM hypothesis-generation run (HypoGeniC-like) to log every hypothesis tried. Compute multiplicity-aware summaries and auto-draft a pre-registration or "hypotheses considered and dropped" appendix, addressing post-hoc selection risk.

### Gaps
- Not verified whether any 2026 ICIS/AMCIS/HICSS paper already ships a lens-switching or proposition-stress-testing tool. A targeted AIS eLibrary search is recommended before the hackathon.
- A machine-readable catalog of IS theories (e.g., the community "Theories used in IS research" wiki) was not checked in this session.

## F1. State of AI writing tools for academics (drafting, coherence, journal fit, practitioner translation, AI feedback)

### Takeaway
Drafting and polishing are now commodity features:
- OpenAI Prism (Jan 2026): a free LaTeX workspace with GPT-5.2.
- Overleaf AI Assist / Writefull.
- Paperpal and similar vendors.
- General chat "canvas" editors.

Argument-level feedback has moved to AI "referee" tools (Refine.ink, Stanford's paperreview.ai, AI reviewers at Agents4Science and ICLR). These are calibrated mostly on economics, ML or biomedicine, not IS. Journal-fit, coherence and practitioner-translation tools specific to IS venues are essentially absent.

### Cited Findings
- **OpenAI Prism** (launched 27 Jan 2026): a free, cloud, LaTeX-native workspace with built-in GPT-5.2. The model sees the paper's structure, equations and references and supports chat, in-place edits and voice editing. It evolved from the acquired Crixet; organization plans were not supported at launch. Heise notes OpenAI can presumably see all content. [M] — [OpenAI](https://openai.com/index/introducing-prism/); [TechCrunch](https://techcrunch.com/2026/01/27/openai-launches-prism-a-new-ai-workspace-for-scientists/); [heise](https://heise.de/-11157244)
- **Overleaf AI Assist** (Digital Science, June 2025 launch): a paid add-on merging Error Assist and Writefull Premium. It offers language suggestions, rewrite, summarize and equation/table generation, with an option to use Writefull's own model or OpenAI/Anthropic models. Overleaf says data is not used for training, and institutions can opt out. [M] — [Overleaf AI Assist docs](https://www.overleaf.com/learn/how-to/AI_Assist); [Digital Science press release](https://www.digital-science.com/blog/2025/06/digital-science-launches-new-cutting-edge-ai-writing-tools-for-20-million-overleaf-users/)
- **Paperpal** (Cactus/Editage): Word add-in with language edits, citation help, plagiarism check, and "Copilot" for outlines and titles. Thesis-generator tools (e.g., ThesisAI) raise integrity concerns and are banned by many universities. [L/M, vendor and comparison sites] — [Paperpal](https://paperpal.com/ai-writing-assistant); [Paperguide comparison](https://paperguide.ai/blog/paperpal-vs-thesisai/)
- **AI referee and feedback tools**:
  - Refine.ink, co-founded by economist Ben Golub, produces referee-style reports covering logic errors, clarity and consistency. Journals are reportedly piloting it, and its benchmark claims are self-reported. [M/L] — [AI-econ wiki summary](https://velikov-mihail.github.io/ai-econ-wiki/summaries/refine-ink-golub); [Golub slides, Dec 2025](https://bcf.princeton.edu/wp-content/uploads/2025/12/2025.12.18-MA-Ben-Golub.pdf)
  - Stanford "Agentic Reviewer" (paperreview.ai): its developers report a Spearman correlation of 0.42 with human reviewers versus 0.41 between humans (ICLR 2025 data). It grounds feedback via arXiv search, so it works best in AI fields. [L, self-reported] — [LinkedIn post](https://kr.linkedin.com/in/sangyoonpark)
- **Evidence on AI feedback quality**:
  - Liang et al., NEJM AI 2024: GPT-4 overlapped with human reviewer points about as much as humans overlap with each other (30.85% vs 28.58% in Nature journals; 39.23% vs 35.25% at ICLR). 82.4% of surveyed users found it more beneficial than at least some human reviewers. [M] — [arXiv 2310.01783](https://arxiv.org/pdf/2310.01783)
  - Kim et al. 2026 (82 Nature-family papers, 45 experts): GPT-5.2 outperformed the top human reviewer on a composite quality measure. But AI reviewers overlap heavily with each other (21.0% vs 3.1% for human pairs), reducing diversity of perspective. [M] — [arXiv 2605.20668](https://arxiv.org/pdf/2605.20668)
  - Havranek & Irsova 2026 (44 economics meta-analyses): elaborate multi-agent AI feedback gave no detectable gain over simpler feedback. [M] — [arXiv 2607.14713](https://arxiv.org/abs/2607.14713)
- **Plain-language / practitioner translation**: evaluation work is mostly biomedical. Examples include a crowdsourced study of LLM plain-language summaries (150 MTurk raters; 63k abstract–summary pairs) and CL4Health 2025 comparisons. A common finding is that readability formulas are insufficient, so faithfulness and human comprehension checks are needed. [M] — [arXiv 2505.10409](https://arxiv.org/abs/2505.10409v1); [CL4Health 2025](https://preview.aclanthology.org/fix-sig-urls/2025.cl4health-1.22.pdf)

### Inferences
- Language-level polishing and drafting is saturated. A hackathon tool should not compete there.
- Argument-coherence and "does the contribution claim follow from the results" checks exist only as generic AI referees. These are tuned to ML or economics, have homogeneous viewpoints (Kim et al.), and know nothing about IS venue norms (MISQ/ISR/JAIS contribution expectations, ICIS track formats, MISQE-style practitioner pieces).
- Practitioner translation lacks faithfulness tooling outside biomedicine. An IS "implications for practice" generator with claim-to-result tracing is unserved.

### Gaps
- No verified 2026 feature changelogs for Grammarly, Jenni, Paperpal or Thesis AI. Claude, ChatGPT and Gemini canvas features were not individually verified in this session.
- No independent evaluation of any "journal-fit" or "journal-standards" checker was found. Journal-finder tools (Elsevier, Springer) were not examined.

## F2. Evidence on AI-written text in papers and reviews, detection, homogenization, and the AI-generated paper flood

### Takeaway
Population-level estimates show rapid LLM uptake in papers: up to ~22% of CS papers (Liang et al.) and at least 13.5% of 2024 PubMed abstracts (Kobak et al.). Fully AI-generated peer reviews reached an estimated ~21% at ICLR 2026. LLM adoption boosts output but decouples polished prose from quality. Hallucinated references are now measurable at scale. Per-document detection remains unreliable, especially for AI-polished human text.

### Cited Findings
- **Liang et al., *Nature Human Behaviour* (4 Aug 2025)**: 1,121,912 papers (arXiv, bioRxiv, 15 Nature journals; Jan 2020–Sep 2024). Using word-frequency shifts, it finds steadily rising LLM-modified content, fastest in CS (press: up to ~22%) and lowest in math and Nature journals. Estimates are population-level, not per-paper. [M] — [Nature Index page](https://www.nature.com/nature-index/article/10.1038/s41562-025-02273-8); [PDF](https://nlp.stanford.edu/~manning/papers/Liang_et_al-2025-Nature_Human_Behaviour.pdf)
- **Kobak et al., *Science Advances* 11(27), 2 Jul 2025**: in 14M+ PubMed abstracts, "excess vocabulary" implies at least 13.5% of 2024 abstracts were LLM-processed, a lower bound. [M] — [arXiv 2406.07016](https://arxiv.org/abs/2406.07016v5)
- **Kusumegi et al., *Science* (18 Dec 2025)**: covers arXiv 1.2M, bioRxiv 221k and SSRN 676k preprints. LLM adopters increased output 23.7–89.3% depending on field and background, with the largest gains for authors facing language barriers. LLM use reversed the link between writing complexity and paper quality, producing linguistically complex but substantively weak manuscripts. Adopters cite more diverse literature. [M] — [Cornell Chronicle](https://www.news.cornell.edu/stories/2025/12/ai-gives-scientists-boost-cost-too-many-mediocre-papers); [arXiv 2601.13187](https://arxiv.org/abs/2601.13187v1)
- **Homogenization (Agarwal, Naaman & Vashistha, CHI 2025)**: 118 Indian and US participants used GPT-4o suggestions, which homogenized writing toward Western norms and diminished cultural nuance. Productivity gains were larger for Americans. [M] — [arXiv 2409.11360](https://arxiv.org/abs/2409.11360); [Cornell Chronicle](https://news.cornell.edu/index%2Ephp/stories/2025/04/ai-suggestions-make-writing-more-generic-western)
- **ICLR 2026 reviews**: Pangram estimated ~21% of 75,800 reviews were fully AI-generated (15,899) and more than half had some AI involvement. About 1% of the 19,490 papers were judged fully AI-generated and 9% were more than half AI. [M] — [Pangram blog](https://pangram.com/blog/pangram-predicts-21-of-iclr-reviews-are-ai-generated); [Plagiarism Today](https://www.plagiarismtoday.com/2025/12/04/ai-conference-overrun-with-ai-peer-review/)
  - A critique (arXiv 2603.20450) found detectors can misclassify mixed human–AI reviews as fully AI. Pangram caught about 98% of fully-AI reviews with no false positives on fully-human reviews, but it and GPTZero had notable false positives on AI-polished human text. [M] — [arXiv 2603.20450](https://arxiv.org/pdf/2603.20450)
- **Hallucinated references**:
  - A Nature news analysis with Grounded AI (Nature vol. 652, 2 Apr 2026) estimated tens of thousands of 2025 publications probably contain invalid AI-generated references. Grounded AI sells screening tools, a potential conflict of interest. [M] — [search summary; boingboing](https://boingboing.net/2026/04/08/science-now-with-110000-made-up-sources.html/amp)
  - A Lancet letter, reported by Retraction Watch, found fabricated references rose from about 1 in 2,828 papers (2023) to 1 in 458 (2025) to 1 in 277 in the first 7 weeks of 2026 (PubMed). [M] — [Retraction Watch, 7 May 2026](https://retractionwatch.com/2026/05/07/one-in-277-pubmed-indexed-papers-in-2026-shows-fabricated-references-says-analysis/)
  - An arXiv audit of 111M references across 2.5M papers estimated a conservative 146,932 hallucinated citations in 2025. [M] — [arXiv 2605.07723](https://arxiv.org/abs/2605.07723)
- **Paper mills and floods**:
  - Times Higher Education (13 Jan 2026): about 1,000 paper-mill submissions intercepted monthly. [M] — [THE](https://www.timeshighereducation.com/news/unseen-efforts-catch-paper-mill-outputs-bear-fruit)
  - Paper-mill output is said to double every 1.5 years (citing a PNAS study). [M] — [HSG Focus](https://hsgfocus.unisg.ch/en/magazine/2025/economies-of-crime/the-quiet-crisis-in-academic-publishing/)
  - arXiv CS (31 Oct 2025): review articles and position papers now need documentation of successful prior peer review; workshop review is generally insufficient. The stated cause was a flood of low-effort, LLM-era surveys ("little more than annotated bibliographies"), and the policy may extend to other categories. [M] — [arXiv blog](https://blog.arxiv.org/2025/10/31/attention-authors-updated-practice-for-review-articles-and-position-papers-in-arxiv-cs-category/embed); [404 Media](https://404media.co/arxiv-changes-rules-after-getting-spammed-with-ai-generated-research-papers)

### Inferences
- For IS authors, the practical risks are surface "LLM-ese" signals, homogenized voice, and fabricated or mis-attributed citations. These risks are checkable and point to useful tools: citation verification, voice preservation, and disclosure.
- Detection is not a sound basis for a tool, since per-document false positives fall on AI-polished human text. Provenance and verification are better.

### Gaps
- No IS-specific measurement of LLM-modified text in MISQ, ISR, JAIS or ICIS submissions was found.
- The "2.6% of 2025 CS conference papers with at least one hallucinated citation" figure appeared only in a search summary without a clear primary source. [L] It is not used above.

## F3. Policies on AI use in writing and reviewing (publishers, INFORMS, AIS, ML conferences)

### Takeaway
Policies have converged on four rules: AI cannot be an author, authors are fully accountable, AI use must be disclosed, and reviewers must not upload manuscripts to public AI. The details diverge, especially whether copy-editing must be declared. ML conferences now desk-reject papers with hallucinated references.

### Cited Findings
- **Springer Nature**:
  - LLMs do not meet authorship criteria, and use is documented in Methods plus an "AI Use Declaration" at the end of the paper.
  - "AI assisted copy editing" "should be declared." This conflicts with older secondary summaries that say copy-editing is exempt.
  - AI-generated images: "generally no."
  - Reviewers must not upload to unsecured or public AI; secure, approved tools are permitted.
  - [H] — [Springer Nature AI guidance](https://group.springernature.com/gp/group/ai/ai-guidance-for-our-researchers-and-communities); conflicting older reading: [Edinburgh summary](https://usher.ed.ac.uk/behavioural-research-uk/learning-resources/ai-publishers)
- **Elsevier**: disclosure of AI use in manuscript preparation is required; basic grammar, spelling and punctuation checks need no declaration (book policy; the journal policy is reportedly similar). [M] — [Elsevier GenAI policy (books)](https://www.elsevier.com/en-xs/about/policies-and-standards/publishing-ethics-books/generative-ai-policies)
- **INFORMS** (ISR, Management Science, etc.): AI tools cannot be authors, and all AI assistance (drafting, translation, data analysis) must be disclosed. Authors remain fully responsible, and reviewers must not upload manuscripts to GenAI tools. [M] — [INFORMS authorship portal](https://pubsonline.informs.org/authorportal/authorship); [MSOM AI policy](https://pubsonline.informs.org/journal/msom/aipolicy)
- **AIS / MISQE**: all authors must be human; AI use for drafting, editing, idea generation, literature review, analysis or visuals must be declared in the cover letter. The penalty for violations is a one-year submission ban for the team. An AIS "AI-for-AIS" task force is developing association-wide guidance. [M] — [MISQE publication ethics](https://aisel.aisnet.org/misqe/publication_ethics.html); [AIS policies](https://aisnet.org/?p=4962). MISQ's own policy was not verified.
- **ICLR 2026**: undisclosed heavy LLM use leads to desk rejection, and hallucinated references count as a Code of Ethics violation. Reviewers who produce hallucinated reviews risk desk rejection of their own papers. Per the March 2026 retrospective, 779 submissions were desk-rejected and 5,042 withdrawn. Every paper with confirmed hallucinated references was desk-rejected after an automated checker and at least 3 human checks. [M] — [ICLR blog: response](https://blog.iclr.cc/2025/11/19/iclr-2026-response-to-llm-generated-papers-and-reviews/); [ICLR retrospective](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the); ICML 2026 also has an [LLM policy](https://icml.cc/Conferences/2026/LLM-Policy) (not read)
- **Authorship of AI-scientist outputs**: Intology recommends acknowledging AI systems rather than listing them as co-authors. Agents4Science was the exception, allowing AI as primary authors. [M] — [Intology](https://www.lesswrong.com/posts/LtsgfGsXpiLTSGpaW/zochi-publishes-a-paper); [H] — [Science News](https://www.sciencenews.org/?p=3161586)

### Inferences
- A compliant IS writing tool should keep an AI-use log and auto-draft venue-specific disclosure text, since Springer Nature, Elsevier, INFORMS and MISQE differ. It should also verify every reference, the top desk-reject trigger at ICLR 2026. It should run locally or in an approved environment because of confidentiality rules.

### Gaps
- Not verified: the MISQ-proper AI policy, the ICIS 2026 submission AI policy, the AIS task force's final guidance, and NeurIPS 2025/2026 LLM policy details.

## F4. IS-specific gaps for writing tools and hackathon opportunity seeds

### Takeaway
Generic tools polish language and give ML-calibrated referee feedback. IS authors lack three things:
- Argument-structure checking against IS norms (hypotheses ↔ tests ↔ contribution claims).
- Venue-standard checking for MISQ, ISR, JAIS and ICIS.
- Faithful practitioner translation.

They also need integrity helpers (citation verification, disclosure drafting, voice preservation) that policies now implicitly require.

### Cited Findings
- AI referee tools are grounded in arXiv and ML/econ data (paperreview.ai works best "in fields like AI"), and AI reviewers are homogeneous (AI–AI overlap 21.0% vs human–human 3.1%). [L] — [paperreview.ai post](https://kr.linkedin.com/in/sangyoonpark); [M] — [Kim et al. 2026](https://arxiv.org/pdf/2605.20668)
- LLM adoption decouples linguistic polish from substance (Kusumegi et al.), so polishing tools can worsen the signal-to-quality problem. [M] — [Cornell Chronicle](https://www.news.cornell.edu/stories/2025/12/ai-gives-scientists-boost-cost-too-many-mediocre-papers)
- AI suggestions homogenize toward Western styles, relevant for the many non-native-English IS PhD students. [M] — [Agarwal et al.](https://arxiv.org/abs/2409.11360)
- Hallucinated references are rising sharply and trigger desk rejection. [M] — [Retraction Watch](https://retractionwatch.com/2026/05/07/one-in-277-pubmed-indexed-papers-in-2026-shows-fabricated-references-says-analysis/); [ICLR](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the)
- The MISQ 2025 editorial says novelty is the dominant but poorly specified criterion, so authors need help articulating contribution type. [M] — [MISQ 2025 novelty editorial](https://pweb.fbe.hku.hk/~mchau/papers/MISQ2025Novelty.pdf)

### Inferences
**Opportunity seeds for F (each buildable in 5–7 h):**
1. **Argument Spine Checker**: extract a claim → warrant → evidence graph across intro, hypotheses, results and discussion. Flag hypotheses never tested, results never interpreted, contribution claims unsupported by results, construct-name drift, and causal language on correlational designs.
2. **IS Venue Standards Linter**: encode MISQ, ISR, JAIS and ICIS (completed or short-paper) expectations from editorials and author guidelines: contribution statement, theory section structure, page limits, AI-disclosure statement. Output a "desk-reject risk" checklist with fixes.
3. **Practitioner Translator with Faithfulness Trace**: produce MISQE-style "lessons for executives" or ICIS "implications for practice." Each sentence is linked to a specific result, and overclaims (generalization beyond sample or boundary conditions, causal overreach) are flagged.
4. **Citation Integrity + AI-Disclosure Assistant**: verify every reference against Crossref/OpenAlex (existence, metadata, and whether the cited claim plausibly appears in the source abstract). Auto-draft a venue-specific AI-use declaration from a session log (Springer Nature, INFORMS, MISQE variants).
5. **Voice-Preserving Editor**: calibrate to the author's own prior writing. Flag "LLM-ese" excess vocabulary (the Kobak et al. word list) and homogenizing edits; propose minimal edits that keep the author's argument style.

### Gaps
- No user study of IS researchers' writing-tool needs was found. ICIS 2026 hackathon judging criteria beyond the brief were not examined here.
- Not verified whether Refine.ink or similar tools offer IS-specific modes.

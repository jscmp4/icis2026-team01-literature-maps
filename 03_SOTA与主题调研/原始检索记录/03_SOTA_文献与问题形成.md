# SOTA (2025–2026) in AI tools for (A) literature review/search/synthesis and (B) research problem formulation & novelty checking, with an IS-researcher lens

Research date: 2026-12-11. Confidence tags: **[High]** = I read the primary page/abstract myself; **[Medium]** = from a search-engine summary of the primary source or from a credible secondary source; **[Low]** = secondary-of-secondary, garbled, or unverified. Vendor numbers are vendor-reported unless stated otherwise.

---

## A1. What are the strongest current literature search/synthesis tools, and how have they been evaluated?

### Takeaway
By late 2026 the field has split into (i) **high-recall "deep search" engines** (Undermind, Consensus Deep Search, Google Scholar Labs, Ai2 Asta Paper Finder), (ii) **citation-grounded synthesis agents** (Ai2 Asta/ScholarQA, OpenScholar, Edison/FutureHouse PaperQA3, Scopus AI Deep Research, WoS Research Assistant, Elicit Reports), and (iii) **systematic-review workflow platforms** (Elicit Systematic Review with PRISMA 2020). Literature understanding is the *most mature* category in the main open benchmark (AstaBench), but even there top scores are moderate, and almost every vendor benchmark is self-run.

### Cited Findings

**Ai2 Asta / AstaBench / Semantic Scholar**
- Asta launched 26 Aug 2025 as an agentic research assistant with "Find papers" (built from Ai2 Paper Finder: reformulates queries, follows citations, explains why each paper is relevant), "Summarize literature" (built from Ai2 ScholarQA: structured summaries with clickable citations and inline excerpts), and "Analyze data" (beta). Hypothesis generation and experiment replication were listed as *planned*, not released. — [Ai2 blog: Asta](https://allenai.org/blog/asta) [High]
- Asta ships a **Scientific Corpus Tool**: an MCP extension of the Semantic Scholar API giving free agent access to an index of 200M+ papers; dense/sparse **full-text** search only over **open-access** papers. — [Ai2 blog: Asta](https://allenai.org/blog/asta) [High]
- AstaBench: ~2,400 problems across 11 benchmarks in 4 categories (literature understanding, code & execution, data analysis, end-to-end discovery); 57 agents / 22 architectures tested in Aug 2025; Asta v0 led at 53.0%; literature review was "the most mature" category, with Paper Finder and ScholarQA matching or beating rivals. — [Ai2 blog: Asta](https://allenai.org/blog/asta) [High]; [AstaBench arXiv 2510.21652](https://arxiv.org/abs/2510.21652v1) [Medium]; ICLR 2026 oral — [ICLR 2026](https://iclr.cc/virtual/2026/oral/10009972) [Medium]
- AstaBench spring-2026 update (30 Apr 2026): overall leaderboard (ReAct framework) Claude Opus 4.7 58.0% ($3.54/problem), Claude Opus 4.6 55.3%, Claude Sonnet 4.6 54.5%, Asta v0 53.0%, GPT-5.5 (xhigh) 52.9% ($1.61), Gemini 3.1 Pro Preview 49.6%. GPT-5.5 narrowly leads Literature Understanding; literature-understanding gains described as "only moderate." On E2E-Bench-Hard the best agent fully completed 3% of tasks. Elicit, SciSpace, Distyl AI, EvoScientist submitted agents but **no scores** are shown for them; commercial "deep research" products were **not** evaluated as products. UK AISI's Inspect Evals is adopting AstaBench. — [Ai2: AstaBench update spring 2026](https://allenai.org/blog/astabench-update-spring-2026) [High]

**OpenScholar (Ai2 + UW), Nature 2026**
- Published in *Nature* 4 Feb 2026 ("Synthesizing scientific literature with retrieval-augmented language models", Asai et al.). Retrieves from a 45M open-access paper datastore; introduces **ScholarQABench**; reported to beat GPT-4o and PaperQA2 on correctness by 6.1% and 5.5%; GPT-4o produced fabricated citations in 78–90% of cases in their tests; experts preferred OpenScholar answers over expert-written answers roughly 50–70% of the time; authors state LM systems "cannot fully automate" literature synthesis. Checkpoints, index, data are open. — [Ai2 blog: OpenScholar in Nature](https://allenai.org/blog/openscholar-nature) [Medium]; [Nature Asia press release](https://www.natureasia.com/en/info/press-releases/detail/9228) [Medium]; [arXiv 2411.14199](https://arxiv.org/pdf/2411.14199) [Medium]; [Times Higher Education](https://www.timeshighereducation.com/news/new-chatbot-outperforms-phds-literature-reviews) [Medium]

**FutureHouse → Edison Scientific (PaperQA2/3, Crow, Falcon)**
- FutureHouse platform launched 1 May 2025 with agents including **Crow** (formerly PaperQA) and **Falcon** (deeper literature reviews over more sources). — [MIT News, Jun 2025](https://news.mit.edu/2025/futurehouse-accelerates-scientific-discovery-with-ai-0630) [Medium]
- PaperQA2 + LitQA2 (2024) reported superhuman performance on literature QA in biology. — [PaperQA2 arXiv 2409.13740](https://arxiv.org/html/2409.13740v2) [Medium]
- Edison Scientific (FutureHouse spin-out) announced **PaperQA3** (18 Feb 2026) as the algorithm behind "Edison Literature" and Kosmos' literature search: multimodal, PDF-ingesting, provenance-focused; evaluated on LABBench2 and Humanity's Last Exam (vendor-reported). Open-source status of PaperQA3 unclear (GitHub repo still PaperQA2). — [Edison: Literature agent](https://edisonscientific.com/news/edison-literature-agent) [Medium]; [GitHub discussion #1211](https://github.com/Future-House/paper-qa/discussions/1211) [Medium]

**Elicit**
- Elicit Systematic Review "now supports PRISMA 2020": search/screen/extract "up to 40,000 papers in real-time"; abstract + full-text screening, exclusion-reason tracking, **dual review**, auto PRISMA flow diagrams, custom report templates, API; sources = PubMed, ClinicalTrials.gov, Elicit's 138M-paper corpus, **imported searches from your own databases**; keyword/MeSH/semantic search with exactly reproducible keyword searches. Self-reported: "up to 99.5% screening sensitivity" and 95% extraction accuracy on 108 Cochrane reviews. **Enterprise/Scale plans only.** Help-page date shown as 26 Aug 2026; a blog tag lists a related post on 6 May 2026 — dates conflict. — [Elicit help: PRISMA 2020](https://support.elicit.com/en/articles/15018527-elicit-systematic-review-now-supports-prisma-2020-guidelines) [High]; [Elicit blog features tag](https://elicit.com/blog/tag/features) [Medium]
- "Strict screening" mode and reports drawing on up to 80 papers (Dec 2025). — [Elicit blog](https://elicit.com/blog/introducing-strict-screening-and-80-paper-reports) [Medium]
- Elicit API + **MCP server** (Jul 2026); "Routines" that let the Elicit Research Agent monitor new evidence and update artifacts; shared library collections (Sep 2026). — [Elicit changelog](https://support.elicit.com/en/articles/14823097-changelog) [Medium]

**Undermind**
- Homepage benchmark (vendor-run, 23 research goals): Undermind deep search recall 64% @5 min / 73% @10 min, precision 60% @10 min, vs. 29–39% recall for agentic web-search configs (e.g., "GPT-6.1 Sol (medium)" 39%, "Claude Opus 5.5 (xhigh)" 29% @10 min). Gold standard built with an LLM judge (GPT-5.6 Sol) and includes papers found by the tested systems; Undermind ran with an extended budget (production searches stop ~2.5 min). Full text: "We fetch open-access PDFs, you upload the rest." Has MCP connectors for Claude/ChatGPT, alerts, shared workspaces; Free / Pro $16/mo / Team $15/person/mo. — [Undermind homepage](https://undermind.ai/) [High]
- Independent reviewers note the benchmark is vendor-run and unverified. — [wetheflywheel review](https://wetheflywheel.com/en/radar/undermind-review/) [Medium]; [Aaron Tay on Undermind](https://aarontay.substack.com/p/undermindai-different-type-of-ai-agent?open=false) [Medium]

**Google Scholar Labs**
- Launched 18 Nov 2025 as an AI search mode in Google Scholar for detailed research questions: decomposes the question into topics/relationships, runs multiple Scholar searches, evaluates results, and explains per paper how it may help; follow-up questions supported. Initially limited, logged-in, English-only; a later Google post says available to all logged-in users (language support statements conflict). Generates **no synthesized report** — a "deep search" rather than "deep research" design. — [Google blog: Scholar Labs](https://blog.google/outreach-initiatives/education/google-scholar-labs/) [Medium]; [Aaron Tay, SMU Libraries](https://library.smu.edu.sg/topics-insights/google-scholar-labs-google-notebooklm-enhancements) [Medium]

**Consensus, Scite, SciSpace, Litmaps/ResearchRabbit**
- Consensus **Deep Search**: research agent that breaks a question into a multi-step strategy, runs up to ~20 searches, reviews 1,000+ papers and writes a cited report on the top ~50, over a 200M (later "250M+") paper corpus; launched ~mid-2025 (exact date not verified). — [Consensus blog: Deep Search](https://consensus.app/home/blog/deep-search/) [Medium]; [Aaron Tay: 2025 deep dive of Consensus](https://aarontay.substack.com/p/a-2025-deep-dive-of-consensus-promises) [Medium]
- Scite: Smart Citations classify citation statements as supporting/contrasting/mentioning (reported 1.6B+ citations) plus Scite Assistant; SciSpace: "SciSpace Agent" combining 150+ tools/databases. Only third-party comparison blogs found; no 2026 primary announcements verified. — [Paperguide: SciSpace vs Consensus](https://paperguide.ai/blog/scispace-vs-consensus/) [Low]; [Rework 2026 list](https://resources.rework.com/tools/ai-tools/best-ai-tools-for-academic-research-2026) [Low]
- Litmaps acquired ResearchRabbit (announced 8 May 2025); rebuilt ResearchRabbit launched Oct 2025 (iterative citation chaining, filtering, notes, premium tier). — [ResearchRabbit release notes](https://www.researchrabbit.ai/releases/welcome-to-the-new-researchrabbit) [Medium]; [IT Brief NZ](https://itbrief.co.nz/story/litmaps-acquires-researchrabbit-raises-1-million-for-ai) [Medium]; [Aaron Tay: ResearchRabbit 2025 revamp](https://aarontay.substack.com/p/researchrabbits-2025-revamp-iterative) [Medium]

**Database-vendor assistants (index paywalled social-science journals via curated metadata)**
- Scopus AI **Deep Research** (Aug 2025): drafts a research plan, searches Scopus, adapts; report includes findings overview, suggested research questions and methods, further research areas, references, and "confidence scores". — [Elsevier Scopus AI release notes](https://www.elsevier.com/products/scopus/scopus-ai/product-release-notes) [Medium]; [Elsevier: Deep Research](https://www.elsevier.com/products/scopus/resources/accelerate-your-workflow-with-deep-research) [Medium]
- Web of Science Research Assistant: agentic guides (Literature Review 2.0, Topic Explorer, Find a Journal; late 2025), consolidated "more transparent, connected" experience announced 9 Apr 2026. No independent evaluation found. — [Clarivate blog Apr 2026](https://clarivate.com/academia-government/blog/a-more-transparent-connected-experience-in-web-of-science-research-assistant/) [Medium]; [Clarivate: Literature review with agentic AI](https://www.clarivate.com/academia-government/blog/streamlining-literature-review-with-agentic-ai-in-the-web-of-science/) [Medium]

**Related-work generation benchmark**
- DeepScholar-Bench (UC Berkeley, Aug 2025; NeurIPS 2025): live benchmark of generating related-work sections from recent arXiv papers, scoring synthesis, retrieval quality, verifiability; "no system" exceeds ~19% (v1) / geometric mean 31% (v2) across all metrics — the two versions report different headline numbers. — [DeepScholar-Bench arXiv 2508.20033](https://arxiv.org/html/2508.20033v2) [Medium]

### Inferences
- The tools that are "strongest" on benchmarks (Asta, OpenScholar, PaperQA, Undermind) are built on **open-access full text + Semantic Scholar/OpenAlex-like metadata**, and benchmarked mostly on CS/biomed. Tools with curated coverage of paywalled social-science journals (Scopus AI, WoS RA) are the least independently evaluated.
- MCP is now the common integration surface (Asta Scientific Corpus Tool, Elicit MCP, Undermind connectors). A Claude skill/agent for the hackathon can compose these rather than rebuild search — the differentiation must come from IS-specific coverage, IS-specific structure (constructs/theories/methods), or auditability.
- "Deep search" (ranked list + per-paper rationale) vs. "deep research" (synthesized report) is a useful framing; for novelty checking, deep-search outputs are more auditable.

### Gaps
- No independent head-to-head evaluation found that includes OpenAI/Gemini/Claude/Perplexity deep research **for academic literature reviews in the social sciences**; AstaBench tests models in a ReAct harness, not the consumer deep-research products.
- No primary 2026 product pages verified for Scite or SciSpace; Semantic Scholar's own 2025–2026 feature changes (beyond Asta integration) not verified.
- Google Scholar Labs' current language support and any accuracy evaluation: not verified.

---

## A2. What does the evidence and guidance say about AI in systematic reviews (screening accuracy, Cochrane/Campbell/RAISE)?

### Takeaway
Screening is the best-evidenced AI use, but sensitivity varies wildly (≈56%–98%) by model, prompt and dataset; methodological bodies (Cochrane, Campbell, JBI, CEE) now require human accountability and full reporting under the **RAISE** recommendations. Nearly all evidence is biomedical; none found for IS-style qualitative/mixed-method reviews.

### Cited Findings
- Joint position statement (Cochrane, Campbell Collaboration, JBI, Collaboration for Environmental Evidence), published late 2025 simultaneously in four journals: endorses **RAISE**; reviewers remain accountable; AI use allowed only if it does not compromise rigor; human oversight expected; any AI that makes or suggests judgments must be fully reported; developers should publish RAISE compliance. Table based on RAISE v2.1 (in development as of 22 Sep 2025). — [PMC12594113](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594113/) [Medium]; [Cochrane news](https://www.cochrane.org/about-us/news/setting-standards-responsible-ai-use-evidence-synthesis) [Medium]
- Cochrane Rapid Reviews Methods Group separate AI position (Nov 2025) asks adherence to RAISE and the joint statement. — [PMC12644243](https://pmc.ncbi.nlm.nih.gov/articles/PMC12644243) [Medium]
- **GUEST** (Kitchenham, Pizard, Madeyski, de Souza Santos, Shepperd, Budgen; arXiv Jul 2026, rev. Oct 2026): 51 recommendations for planning, conducting, reporting GenAI-assisted SLRs and validation studies; concludes GenAI "cannot yet be trusted to run an SLR without human oversight" but can cheaply assist repetitive screening and secondary validation. (Software-engineering authors.) — [arXiv 2607.24991](https://arxiv.org/abs/2607.24991) [High]
- JMIR 2025 (6 thoracic-surgery meta-analyses): LLM screening pooled sensitivity 0.73 / specificity 0.99; with revised prompts 0.98 / 0.98; ASReview 0.58 / 0.97. — [JMIR 2025 e67488](https://jmir.org/2025/1/e67488) [Medium]
- Research Synthesis Methods 2025 (1,081 articles, one biomedical review): GPT-4o-mini sensitivity 56.2% / specificity 95.1%; Llama 3 77.5% / 91.4%. — [Cambridge Core](https://www.cambridge.org/core/product/EDE7C95374C7FF6200B7280D5742D906/core-reader) [Medium]
- Prompt-engineering study (12,360 pipeline runs): mean sensitivity 83.6%, specificity 36.6% — recall-boosting prompts cut specificity; cites a 48,425-citation study with 97.7% sensitivity / 85.2% specificity. — [Cambridge Core](https://www.cambridge.org/core/product/A8EB5B6A3E472CBA91BE8BA7D9DAB623/core-reader) [Medium]
- Elicit self-reports "up to 99.5%" screening sensitivity on 108 Cochrane reviews (vendor). — [Elicit help](https://support.elicit.com/en/articles/15018527-elicit-systematic-review-now-supports-prisma-2020-guidelines) [High]
- Library guidance: none of the AI search tools are appropriate for systematic-review *searching* (needs explicit, transparent, reproducible strategies). — [Temple University guide](https://guides.temple.edu/ai-research-tools/searching) [Medium]; Elicit speeds exploratory but not systematic reviews and lacks access to the whole corpus — [LSE guide](https://lse.ac.uk/DSI/AI/AI-Research/Literature-Review) [Medium]

### Inferences
- For IS reviews (often concept-centric, qualitative, theory-building), the binding constraint is not screening speed but **search completeness across IS venues** and **transparent reporting** (RAISE/GUEST-style). A tool that auto-generates an AI-use disclosure + reproducible search log would align with where guidance is heading.

### Gaps
- No pooled meta-analysis of LLM screening accuracy found; no screening-accuracy study on IS/management literature found.
- RAISE v2.x full text not read directly.

---

## A3. Known failure modes and what is still commonly unsolved (coverage, paywalls, hallucinated citations, reproducibility)

### Takeaway
The unsolved core is **coverage + verifiability**: tools mostly read open-access full text and abstracts, publishers are withholding abstracts from open metadata, citation/URL hallucination persists even in deep-research agents, and outputs are poorly reproducible with opaque source lists. Giving an agent institutional (paywalled) access roughly doubled-to-quintupled discovery in one 2026 test.

### Cited Findings
- **Paywall access matters enormously**: in a 2026 test against a 102-article meteorology review benchmark, six AI tools collectively found 57 articles initially (best single tool 42); with institutional library access discovery rose 42→82 (Codex) and 15→79 (Claude Code); tools misclassified 40%–79% of 84 passing mentions as substantial; qualitative problems: unsupported claims, quotation errors, exaggerated consensus. — [Al Kalbani et al., arXiv 2611.05459](https://arxiv.org/abs/2611.05459) [High]
- Scholarly AI search misses important articles partly because metadata is limited to titles/abstracts/keywords; publishers withhold paywalled full text from AI; resulting **open-access bias**; abstracts misstate findings; cites Aaron Tay (Sep 2025) that **Elsevier and Springer Nature are substantially reducing abstracts supplied to open metadata repositories** (affects OpenAlex-based tools). — [Webster, Scholarly Kitchen, 29 May 2026](https://scholarlykitchen.sspnet.org/2026/05/29/guest-post-scholarly-ai-search-shortcomings-and-the-need-for-better-metadata/) [High]
- A secondary source reports Lau & Golder (2025): open-access-only AI tools ~39.5% sensitivity vs 94.5% for traditional comprehensive searches (garbled passage; verify). — [arXiv 2601.12542](https://arxiv.org/pdf/2601.12542) [Low]
- Evaluation of AI research tools (2026): Q&A tools give generally accurate overviews but are unreliable for precise extraction; "xAI accuracy" (highlighted source passages matching answers) particularly low; literature-review tools show **low reproducibility, limited transparency about sources/databases, inconsistent source quality**. — [Dathe, Hoffmann, Mangold, arXiv 2605.10125](https://arxiv.org/abs/2605.10125) [High]
- LSE study of AI-assisted reviews (280 papers): same LLM with different selections produced very different reviews; human vs LLM paper selections overlapped only **20%**; hurdles = "bias of ignorance", sycophancy, mainstreaming, weak critical perspective; time savings smaller than expected. — [Lahlou et al., arXiv 2603.20235](https://arxiv.org/abs/2603.20235) [High]
- Deep-research agents (Gemini, OpenAI) on DRBench: hallucinated URL rates 3%–13%, 5%–18% non-resolving; deep-research agents had the *highest* rates while producing more citations (URLs only). — [Rao, Wong, Callison-Burch, arXiv 2604.03173](https://arxiv.org/abs/2604.03173) [Medium]
- Closed-book citation generation across 13 LLMs: hallucination 14.23%–94.93% depending on domain. — [CiteVerifier arXiv 2602.06718](https://www.arxiv.org/pdf/2602.06718) [Medium]
- Fabricated references are now entering the published record (e.g., Lancet audit: 4,046 fabricated citations in 2,810 biomedical papers; rate rising to ~1 in 277 papers in early 2026) — via secondary summary. — [arXiv 2607.22693](https://arxiv.org/pdf/2607.22693) [Medium/Low]
- OpenScholar paper: GPT-4o fabricated citations in 78–90% of cases without retrieval. — [Nature Asia press release](https://www.natureasia.com/en/info/press-releases/detail/9228) [Medium]
- Library guides: tools struggle with paywalled, non-English, humanities/social science material; best suited to English OA papers in medicine/natural sciences. — [LSE guide](https://lse.ac.uk/DSI/AI/AI-Research/Literature-Review) [Medium]

### Inferences
- An OpenAlex-based index (the student's "Academic Atlas") inherits the abstract-withdrawal problem for some IS publishers; any tool claiming "nothing found" must report **abstract/full-text availability per venue**, or the absence claim is uninterpretable.
- "Evidence of absence" claims are exactly where current tools are weakest (recall 30–75% even on vendor benchmarks) — reinforcing the value of the student's "show exactly what was searched" framing.

### Gaps
- No study quantifying hallucination rates of Elicit/Consensus/Undermind specifically.
- No measurement of coverage of AIS eLibrary content in any of these tools (see IS section).

---

## B1. What tools/methods exist for research question generation, ideation and novelty checking?

### Takeaway
Research ideation systems (ResearchAgent, Scideator, AI Scientist pipelines, CHIMERA, hypothesis-generation agents) are mostly CS/biomed and evaluate ideas by LLM or small expert panels; novelty checking is usually retrieve-then-judge. The strongest evidence (Si et al.) shows LLM ideas look *more* novel at ideation but lose that advantage after execution; keyword-based novelty checks in autonomous pipelines mislabel known ideas as novel.

### Cited Findings
- **Si, Yang & Hashimoto (2024)**: 100+ NLP researchers; LLM-generated ideas judged more novel than expert ideas (slightly weaker feasibility). — [arXiv 2409.04109](https://arxiv.org/html/2409.04109v1) [Medium]
- **Ideation–Execution Gap (Si, Hashimoto, Yang; arXiv Jun 2025; ICLR 2026)**: 43 experts executed randomly assigned ideas; LLM ideas' scores dropped significantly more than human ideas' on all metrics after execution, flipping the ranking. — [arXiv 2506.20803](https://arxiv.org/abs/2506.20803v1) [Medium]; [ICLR 2026 poster](https://www.iclr.cc/virtual/2026/poster/10010564) [Medium]
- **ResearchAgent** (Baek, Jauhar, Cucerzan, Hwang; NAACL 2025): starts from a core paper, expands via academic graph + entity-centric knowledge store, iterates with LLM reviewing agents aligned to human criteria. — [ACL Anthology 2025.naacl-long.342](https://aclanthology.org/2025.naacl-long.342) [Medium]
- **Scideator** (Radensky et al.; CAIS 2026): extracts facets (e.g., purpose/mechanism/evaluation) from papers, retrieves analogous work, recombines facets; built-in Novelty Checker searches literature for overlaps; N=22 CS researchers — more creativity support than baseline; users lowered novelty self-ratings when the checker flagged "not novel" with verifiable related papers. — [arXiv 2409.14634v5](https://arxiv.org/abs/2409.14634v5) [Medium]; [CAIS 2026](https://caisconf.org/program/2026/papers/scideator-human-llm-compound-system-for-scientific-ideation-through-facet-recomb/) [Medium]
- **Idea Novelty Checker** (Shahid, Radensky, Fok, Siangliulue, Weld, Hope; 2025): two-stage retrieve-then-rerank RAG; ~13% higher agreement than prior approaches; expert inter-annotator agreement only κ=0.64. — [arXiv 2506.22026](https://arxiv.org/html/2506.22026v1) [Medium]
- **CHIMERA**: knowledge base of idea recombinations mined from scientific literature (for analysis and ideation). — [arXiv 2505.20779](https://arxiv.org/html/2505.20779v4) [Medium]
- **Sakana AI Scientist** independent evaluation (Beel, Kan, Baumgart, 2025): novelty checks via keyword search produced incorrect assessments, repeatedly labeling established ideas (e.g., micro-batching for SGD) as novel; 5 of 12 pipelines crashed (42%). A Sakana Nature paper appeared in 2026 (not checked whether it addresses this). — [arXiv 2502.14297](https://arxiv.org/abs/2502.14297) [Medium]; [Beel blog](https://isg.beel.org/blog/2025/08/25/nature-ai-scientist/) [Medium]
- Expert plagiarism hunt in LLM research proposals: 24.0% showed noticeable plagiarism; automated detectors missed deliberately plagiarized ideas. — [arXiv 2502.16487](https://arxiv.org/pdf/2502.16487v3) [Medium]
- Gap/limitation benchmarks: LIMITGEN (can LLMs identify paper limitations; AI papers only) — [arXiv 2507.02694](https://arxiv.org/pdf/2507.02694) [Medium]; GAPMAP (explicit vs implicit knowledge gaps in biomedical literature; claims high accuracy, recommends model ensembles) — [arXiv 2510.25055](https://arxiv.org/pdf/2510.25055) [Medium]; ResearchBench (inspiration retrieval, hypothesis ranking; ACL 2026 Findings) — [arXiv 2503.21248](https://arxiv.org/html/2503.21248v2) [Medium]; Inspire (literature search for open research problems; results not read) — [arXiv 2609.33233](https://arxiv.org/pdf/2609.33233) [Low]
- Scopus AI Deep Research reports include "suggested research questions and methods" and "areas for further research" — i.e., gap suggestions are now a commodity report feature. — [Elsevier: Deep Research](https://www.elsevier.com/products/scopus/resources/accelerate-your-workflow-with-deep-research) [Medium]
- Ai2 Asta lists hypothesis generation as a planned (not yet released at launch) skill. — [Ai2 blog: Asta](https://allenai.org/blog/asta) [High]

### Inferences
- "Generate a gap" is well served (and over-served) by commodity tools; what is *not* served is **defensible, auditable novelty claims** — showing what was compared, at which facet level, over which corpus.
- Facet-based novelty (Scideator) is the most transferable design idea for IS: IS contributions are typically positioned on facets such as phenomenon/context, theory/lens, method/data, and level of analysis.

### Gaps
- SciMON (Wang, Downey, Ji, Hope; ACL 2024) details not re-verified in this session.
- No ideation/novelty system found that was evaluated on IS, management, or econometric research.

---

## B2. Do LLM novelty judgments agree with experts?

### Takeaway
No — not reliably. 2026 evidence converges: LLM judges are prompt-sensitive, systematically over-rate LLM-generated ideas ("novelty mirage"), and agree only weakly with experts; even best-case correlations are low, and the human gold standard itself is noisy (κ≈0.64). Retrieval helps somewhat; more agentic search/compute does not necessarily help.

### Cited Findings
- **Ai2 "Old Ideas, Novel Problems"** (HF blog 27 Oct 2026; arXiv 2610.02022): ground truth from ICLR 2026 reviews (154 high-novelty human ideas vs 145 low-novelty; plus 154 LLM-generated ideas). Judges: GPT-5.1/5.2/5.4, Claude Sonnet 4.5, Opus 4.5/4.6. GPT-5.4 accuracy fell from 93.5% to 40.9% (below chance) with a prompt change; on two AI generators, ~¼–⅓ of verdicts flipped across prompts; an agentic GPT-5.6 Sol judge scored 0.78 macro-F1 vs 0.89 for Opus 4.6 with standard retrieval at ~10× cost; a simple Opus 4.6 majority-vote prompt scored 0.854 F1 ($2.59) vs Idea Novelty Checker 0.642 ($30.66) and Sakana AI Scientist evaluator 0.772 ($82.05). Expert preferred the human idea in all 30 checked pairs. Recommendations: validate judges on the idea types they'll see, measure prompt/model sensitivity, don't assume more search helps. — [HF blog: allenai/novelty-bench](https://huggingface.co/blog/allenai/novelty-bench) [High]
- **RQ-Bench** ("On the Limits of LLM-as-Judge for Scientific Novelty Assessment", Jun 2026): LLM judges consistently rate model-generated RQs as highly novel ("novelty mirage"), even more in comparative settings; domain experts prefer author-anchored questions; generated RQs are often narrow/source-bound, which judges miss. — [arXiv 2606.12071](https://arxiv.org/abs/2606.12071) [High]
- **RINoBench** (Schopf & Färber, Mar 2026): 1,381 expert-judged ideas; LLM rationales mirror human rationales but judgments "diverge significantly" from human gold standard, including for reasoning models. — [arXiv 2603.10303](https://arxiv.org/abs/2603.10303) [High]
- **"AI rarely says no in science"** (Bao … Evans, Jun–Dec 2026): 6,749 scientist participants, 25,139 rating sets on LLM hypotheses (biology, medicine, chemistry, **social science**); common novelty measures agreed only weakly with experts; LLM judges cluster at upper-moderate and strongly favor LLM hypotheses; **LLM hypotheses scored lowest in the social sciences**; models propose null hypotheses far less than humans; a Qwen3-14B reward model trained on expert preferences beat SOTA judges by up to 27%. — [arXiv 2606.08251](https://arxiv.org/abs/2606.08251) [High]; search summary of the same paper reports no model exceeded r=0.35 with experts (not confirmed on abstract page) [Low]
- Idea Novelty Checker: expert-expert κ=0.64 caps achievable agreement. — [arXiv 2506.22026](https://arxiv.org/html/2506.22026v1) [Medium]
- Analogical-reasoning paper cites an Agentic Reviewer result with human–human ρ=0.41 vs LLM–human ρ=0.42 on novelty. — [arXiv 2605.11258](https://arxiv.org/pdf/2605.11258) [Medium]

### Inferences
- A hackathon tool should **not** output a novelty verdict/score; it should output the **evidence trail** (closest prior work per facet, search log, coverage, recall checks) and let the researcher judge — consistent with the student's original framing.
- The social-science finding (LLM hypotheses rated lowest there) suggests IS researchers are a population where unaided LLM ideation is weakest, raising the value of grounding.

### Gaps
- No novelty-judgment study using IS/management reviewer data (IS review reports are not public, which itself limits benchmark construction).

---

## B3. Can gap-spotting vs. problematization, literature-based discovery (Swanson ABC), and science-of-science metrics be operationalized with AI/OpenAlex?

### Takeaway
LBD has been re-energized by LLMs (surveys in 2025), and OpenAlex-scale disruption/atypicality metrics and packages exist; but I found **no tool or study operationalizing Alvesson & Sandberg's problematization** (assumption identification and challenge) with LLMs. Gap-spotting is what tools automate; problematization is the open space.

### Cited Findings
- Alvesson & Sandberg (2011, AMR): review of 52 organization-studies articles found researchers predominantly construct RQs by gap-spotting, which under-problematizes literature; propose problematization — identifying and challenging assumptions — with a typology of five assumption types. — [Lund University record](https://lup.lub.lu.se/record/1925769) [Medium]; [Constructing Research Questions, 2nd ed.](https://www.sagepub.com/shop/buy-a-book/constructing-research-questions-2-286538) [Medium]
- Closest adjacent work: LLMs in problem finding for ill-structured problems (Sabbah & Li 2025) — [City St George's open access PDF](https://openaccess.city.ac.uk/id/eprint/35163/11/When%20humans%20and%20large%20language%20models%20collaborate%20problem-finding%20illuminates.pdf) [Low]; management review arguing GenAI can identify gaps but risks homogenizing theory — [Management Review Quarterly](https://link.springer.com/article/10.1007/s11301-024-00469-2) [Medium]
- LBD survey (Kastrin, Cestnik & Lavrač, Jun 2025) covering KG construction, deep learning, and LLMs; distinguishes open (generation) vs closed (validation) discovery. — [arXiv 2506.12385](https://arxiv.org/abs/2506.12385v1) [Medium]; hypothesis-generation surveys incl. social-science datasets — [arXiv 2504.05496](https://arxiv.org/abs/2504.05496v1) [Medium]; [arXiv 2505.04651](https://arxiv.org/abs/2505.04651v1) [Medium]
- OpenAlex-scale science-of-science: 49M OpenAlex works with Atypicality (Uzzi-style) and Disruption (CD) indices show robust negative correlation; a D-index dataset for 49M articles exists. — [arXiv 2506.15959](https://arxiv.org/pdf/2506.15959) [Medium]
- Packages: **Novelpy** (atypicality, commonness, bridging, novelty; supports OpenAlex per a review table) and **pySciSci** (atypicality, disruption). — [Novelty-measurement review, arXiv 2501.17456](https://arxiv.org/pdf/2501.17456) [Medium]
- Validity caveats: disruption index measures displacement relative to a paper's most-cited reference — [arXiv 2504.04677](https://arxiv.org/pdf/2504.04677) [Medium]; disruption-indicator variants vs peer assessments — [arXiv 1911.08775](https://arxiv.org/pdf/1911.08775) [Medium]; widely used novelty measures agree only weakly with experts — [arXiv 2606.08251](https://arxiv.org/abs/2606.08251) [High]

### Inferences
- A two-stream "have they met?" detector maps naturally to Swanson's ABC model (A=stream 1, C=stream 2, B=bridging concepts/papers) and to bibliometric coupling/co-citation across time in OpenAlex — computable within a hackathon.
- Problematization could be prototyped as: extract the shared assumptions (in-house, root metaphor, paradigm, ideology, field — Alvesson & Sandberg's types) from a stream's most-cited papers, then search for papers that explicitly contest each. No existing tool found.

### Gaps
- Exact names of Alvesson & Sandberg's five assumption types were not re-verified from the primary text in this session (I recall in-house, root metaphor, paradigm, ideology, field — verify before use).
- No evaluation found of LLM-based LBD in social science/IS.

---

## IS-specific: coverage of AIS eLibrary/ICIS, IS-specific tools, and IS methods guidance

### Takeaway
No mainstream AI literature tool documents coverage of the AIS eLibrary (ICIS/ECIS/AMCIS/PACIS proceedings), and I found no study measuring it. IS has a small set of home-grown tools (LitBaskets, CoLRev, Larsen's construct-identity detector/INN, TheoryOn, GUT-IS, RISE catalogue) and 2025–2026 methods pieces (Wagner et al. JIT 2026; Schryen et al. EM 2025) — but none combines IS-venue coverage with an auditable novelty/intersection check.

### Cited Findings
**Coverage**
- AIS eLibrary hosts ICIS, AMCIS, ECIS, PACIS proceedings (ICIS listed 1980–2025) plus AIS journals; full access for AIS members/subscribers. — [AIS eLibrary](https://aisel.aisnet.org/) [Medium]; [AIS: AISeL page](https://aisnet.org/page/AISeLibrary) [Medium]; [AISeL browse](https://aisel.aisnet.org/communities.html) [Medium]
- No study found on how OpenAlex/Semantic Scholar/Elicit/Undermind index AISeL. OpenAlex indexes conference papers as works with a conference source type; OpenAlex has fewer abstracts than WoS/Scopus. — [arXiv 2401.16359](https://arxiv.org/html/2401.16359v3) [Medium]; [arXiv 2404.17663](https://arxiv.org/pdf/2404.17663) [Medium]
- Publisher abstract withdrawal from open metadata (Elsevier, Springer Nature). — [Scholarly Kitchen, May 2026](https://scholarlykitchen.sspnet.org/2026/05/29/guest-post-scholarly-ai-search-shortcomings-and-the-need-for-better-metadata/) [High]

**IS-specific / IS-adjacent tools**
- **LitBaskets** (Boell & Wang, ACIS 2019): exploratory search across 1,042 journals drawn from 11 IS-related journal lists, tunable basket size, generates Scopus searches; later DSR article (Wang, Boell, Ciriello) in CAIS vol. 58 (in press per search). — [ACIS 2019](https://aisel.aisnet.org/acis2019/71/) [Medium]; [CAIS vol58](https://aisel.aisnet.org/cais/vol58/iss1/56) [Low — title on listing not verified]
- **Journal Basket** (Cahalane, arXiv Oct 2026): ABDC/FT50-based journal-bounded search builder for Scopus/WoS/Business Source; generates methodological descriptions and deterministic identifiers for selections; cites LitBaskets as inspiration; no evaluation. — [arXiv 2610.30544](https://arxiv.org/abs/2610.30544) [High]
- **CoLRev** (Wagner & Prester): open-source, git-based environment for the full collaborative review workflow (MIT license); built-in LLM features not confirmed; Wagner's seminar slides note LLM screening did not consistently beat random classification on recall in cited findings. — [CoLRev docs](https://colrev-environment.github.io/colrev) [Medium]; [Literature review seminar: tools](https://digital-work-lab.github.io/literature-review-seminar/output/04-tools.html) [Medium]
- **Construct Identity Detector** (Larsen & Bong, MISQ 2016): detects construct identity fallacy (same construct under different names / vice versa) using LSA and word-order-preserving algorithms, without respondent data. — [MISQ 40(3)](https://aisel.aisnet.org/misq/vol40/iss3/3) [Medium]
- **Inter-Nomological Network (INN)** (Larsen et al., HICSS 2012): LSA-based discovery of synonymous constructs across papers/disciplines. — [theorizeit.org PDF](https://theorizeit.org/assets/papers/Larsen_Developing%20Interfield%20Nomological%20Nets.pdf) [Medium]
- **TheoryOn** (Li, Larsen, Abbasi): ontology-based search engine for constructs, construct relationships and related theories. Current availability not verified. — [NSF PAR](https://par.nsf.gov/servlets/purl/10282376) [Medium]
- **GUT-IS** (Reinhardt, Scharfenberger, Funk; ECIS 2026): embeddings + clustering + loss balancing semantic purity vs parsimony to integrate SEM constructs and relations across IS studies; evaluated on two IS datasets (no numbers in abstract). — [arXiv 2605.18567](https://arxiv.org/abs/2605.18567) [High]
- **RISE** (Björn Hanneke, Goethe University Frankfurt; hobby project, not peer-reviewed): "Research Information Systems Engineering" knowledge base with 256 framing papers, 112 agentic-research projects scored on a rubric, and **657 reusable Markdown skill files** from open agentic-research projects; last updated 24 Nov 2026 (footer dates inconsistent). Useful to check what Claude-style skills already exist. — [RISE](https://bhanneke.github.io/RISE/) [High]

**IS methods guidance on AI-assisted reviews**
- Wagner, Prester, Mousavi, Lukyanenko & Paré, "Generative artificial intelligence for literature reviews", *Journal of Information Technology* 41(2):148–170 (online 20 Feb 2026): how LLM tools (ChatGPT, Gemini, Claude; specialized Consensus, Elicit) support summarizing, QA, extraction, translation; example prompts; methodologically sound strategies; risks; research directions incl. model architecture/training data and open methodological questions. Successor to Wagner, Lukyanenko & Paré (JIT 2022). — [Crossref record](https://api.crossref.org/works/10.1177/02683962261425675) [High]; [AISeL JIT 41(2)](https://aisel.aisnet.org/jit/vol41/iss2/5) [Medium]
- Schryen, Marrone & Yang, "Exploring the scope of generative AI in literature review development", *Electronic Markets* 35 (2025): six knowledge-development activities — synthesis, evidence aggregation, critique, theory building, **research gap identification**, research agenda development — analyzed for what GenAI can/cannot do; human-centered stance. — [Crossref record](https://api.crossref.org/works/10.1007/s12525-025-00754-2) [High]
- ISR editorial "Inventing with Machines: Generative AI and the Evolving Landscape of IS Research" (ISR 36(4), 2025). — [INFORMS](https://pubsonline.informs.org/doi/abs/10.1287/isre.2025.editorial.v36.n4) [Medium]; ISR call for papers includes design/evaluation of GenAI-based tools for IS research — [ISR CFPs](https://pubsonline.informs.org/page/isre/calls-for-papers) [Medium]
- Tingelhoff et al. (JIT 2024): GenAI can improve breadth/depth of structured reviews but raises methodology, quality and ethics questions. — via search snippet [Medium]
- ICIS 2026 program lists a pre-conference "Human-in-the-Loop AI Research: A Hands-on Workshop on Integrating AI into the Research Workflow" and "Computational Design in the Age of Generative AI" sessions; the hackathon page itself was not found. — [ICIS 2026 PDS](https://aisel.aisnet.org/icis2026/pds) [Medium]; [ICIS 2026 research methods track](https://aisel.aisnet.org/icis2026/res_methods) [Medium]

### Inferences
- The single clearest IS-specific gap: **no AI literature tool states or measures AISeL coverage**, yet ICIS/ECIS/AMCIS/PACIS proceedings are where much IS work (esp. emerging-topic and prior-art for novelty) first appears. HICSS proceedings are open on ScholarSpace (Hawaii), so partially accessible.
- IS's own construct-level tooling (CID/INN/TheoryOn/GUT-IS) solves "same construct, different name" — directly relevant to deciding whether two streams have "already met" under different vocabularies — but none is packaged as an agent/MCP tool.
- RISE's 657 skills catalogue should be checked before building, to avoid duplicating an existing skill.

### Gaps
- Not verified: whether OpenAlex/Semantic Scholar ingest AISeL via OAI-PMH or MAG legacy, what fraction of ICIS papers have DOIs/abstracts in OpenAlex, and whether AISeL (bepress/Digital Commons) exposes an OAI-PMH endpoint (likely but unverified).
- Not found: a MISQ/JAIS/CAIS 2025–2026 editorial specifically on LLM-assisted literature reviews; TheoryOn's current live status; any IS "theory database" beyond theorizeit.org/TheoryOn.
- Not found: the official ICIS 2026 hackathon page/rules.

---

## Hackathon opportunity seeds (A and B) — not already well served

### Takeaway
Commodity tools already "find papers", "summarize", "screen", and "suggest gaps". Under-served niches for an IS PhD in a 5–7-hour build are: IS-venue coverage auditing, construct-aware retrieval, auditable absence/intersection claims, and assumption-level (problematization) and data/identification-level novelty checks — all framed as evidence trails rather than verdicts.

### Cited Findings (evidence supporting why these are open)
- Tools lack transparency about sources/databases and have low reproducibility — [arXiv 2605.10125](https://arxiv.org/abs/2605.10125) [High]
- Paywall/OA access drives recall (42→82; 15→79 with library access) — [arXiv 2611.05459](https://arxiv.org/abs/2611.05459) [High]
- LLM novelty verdicts are prompt-sensitive and favor LLM ideas — [Ai2 novelty-bench](https://huggingface.co/blog/allenai/novelty-bench) [High]; [arXiv 2606.12071](https://arxiv.org/abs/2606.12071) [High]
- Keyword-based novelty checks mislabel established ideas as new — [arXiv 2502.14297](https://arxiv.org/abs/2502.14297) [Medium]
- Facet-based novelty with verifiable related papers changes researcher judgments — [Scideator](https://arxiv.org/abs/2409.14634v5) [Medium]
- RAISE requires full reporting of AI that suggests judgments — [PMC12594113](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594113/) [Medium]
- No AISeL coverage evidence; IS construct-identity tooling exists but is not agentized — see IS section above.

### Inferences (seeds — one line each)

**A. Literature search/synthesis**
1. **IS Coverage Receipt**: a Claude skill that, for any search (Elicit/Undermind/Asta/OpenAlex), emits a per-venue table for the Basket of 11 + ICIS/ECIS/AMCIS/PACIS/HICSS: records reachable, abstract availability, OA full-text availability, date range — turning "we searched" into an auditable coverage statement.
2. **AISeL bridge (MCP/tool)**: harvest public AISeL proceedings metadata (titles/abstracts/authors/years) and reconcile it with OpenAlex IDs in Academic Atlas so agents can query conference prior art that general tools miss (verify OAI-PMH/ToS first).
3. **Construct-aware retrieval**: expand queries via construct synonyms/relations (Larsen CID/INN/TheoryOn/GUT-IS lineage, LLM-assisted) so "stream A" and "stream B" are matched by nomological relations, not keywords.
4. **RAISE/GUEST disclosure generator**: wrap any AI-assisted search/screening run and auto-produce a PRISMA-S-style search log + AI-use methods paragraph (model, prompts, dates, human-checked sample agreement) for IS reviews.
5. **Known-item recall check**: before trusting a search, the user names 3–5 papers they know belong; the tool reports which were retrieved and estimates recall — a cheap calibration nobody surfaces.

**B. Problem formulation & novelty**
1. **Stream-intersection detector with evidence-of-absence report** (the student's idea): ABC-style bridge search (co-citation, bibliographic coupling, shared constructs, semantic overlap over time) across OpenAlex+AISeL; when nothing is found, output exact queries, corpora, coverage, and known-item recall — never a "gap" verdict.
2. **Facet positioning matrix for IS**: given a draft RQ, retrieve nearest prior work and fill a phenomenon × theory/lens × method/data × context × level-of-analysis table showing which facets are new (Scideator-style facets adapted to IS contribution norms).
3. **Problematization assistant**: extract the dominant assumptions (Alvesson & Sandberg types) shared by a stream's most-cited papers and show which have and have not been explicitly contested — no existing tool found.
4. **Data/identification collision check for econometric IS work**: find prior papers using the same dataset, platform, or natural experiment/policy shock (e.g., same platform policy change + DiD), since novelty in secondary-data IS research often hinges on data/identification rather than topic.
5. **Retro-novelty harness**: time-slice the OpenAlex index (hide post-year-T papers) to test whether a novelty checker would have found the prior art that later appeared — a validation tool for any novelty agent, IS-specific test set.

### Gaps
- Feasibility of AISeL harvesting (ToS, OAI-PMH availability) and the exact AISeL coverage in OpenAlex should be checked empirically on Academic Atlas before committing to seeds A2/B1.
- RISE's 657-skill catalogue was not searched item-by-item; some seeds (e.g., disclosure generators) may partially exist there.

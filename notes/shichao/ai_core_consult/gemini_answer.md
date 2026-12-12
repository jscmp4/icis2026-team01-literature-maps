# Gemini's answer

Gemini web app (gemini.google.com), logged out, "deeper analysis" mode requested. 12 Dec 2026, about 17:20 WET.
It saw only the question text (`question.md`, with the mock described in words), not the files.
The Antigravity CLI could not be used: the account's AI credits had run out.

---

1. Is the worry right, and how will the judges react?

Your teammate is partially right for the wrong reason. "Number of LLM calls" is a naive metric—stuffing unnecessary LLM calls into a ranking pipeline adds latency, cost, and hallucination risk without value. However, the underlying critique holds: right now, your generative AI only does cosmetic text parsing and summarization, while all real analytical work happens in deterministic code and static embeddings. In a hackathon explicitly asking for GenAI-enabled artifacts and agentic systems, you look like a standard bibliometric search engine with an LLM wrapper.

More importantly, look at how these specific judges will dismantle your current design:

Ahmed Abbasi will ask where the design-science artifact is beyond an OpenAlex API wrapper. He will immediately challenge your evaluation: testing recall@10 on hidden authors from published papers rewards network homophily (finding the authors' friends and usual suspects), not finding the best or fairest scholar. He will also ask how you audit for Matthew-effect bias toward prolific senior scholars.

Youngjin Yoo will flag a subtle risk of generative homogenization. If your tool routes PhD students, authors, and AEs to the exact same top-ranked scholars per aspect, you are building a "vacuum cleaner AI" that narrows intellectual diversity rather than "scaffolding AI" that helps researchers discover unexpected collaborators across theoretical boundaries.

Keng Siau & the Co-Chairs (Lindberg, Huang) will scrutinize trust and validity. Your rule of grounding the "why" strictly in 3 retrieved papers is smart—keep it—but Huang will point out that OpenAlex embedding similarity conflates shared topic with complementary epistemological stance or methodological fit. Two people writing about "algorithmic management" using incompatible paradigms (e.g., critical theory vs. econometrics) look identical to vector search.

2. Four ways an LLM/agent can do real work embeddings cannot

**Epistemological & Methodological Tension Mapping (Complementarity vs. Overlap)**
- What the model does: Reads the user's project description alongside the abstracts of top candidate papers to classify how each scholar approaches the aspect (e.g., positivist vs. interpretivist, econometric vs. design science, macro vs. micro) and identifies productive friction or methodological gaps.
- Why only a model can do it: Embedding cosine similarity measures topical proximity; it cannot reason about whether Scholar A's causal inference skills actually solve the empirical bottleneck in Scholar B's qualitative theory paper.
- Demo UI: On each candidate card and team view, a structured "Fit Type" badge (Methodological Complement, Theoretical Ally, Constructive Skeptic) with a 1-sentence justification grounded in specific methods extracted from their abstracts.
- Build effort: ~2.5 hours (structured JSON output prompt over the top 15–20 retrieved candidates; ~1–2 batched calls).
- Main risk: Misclassifying a scholar's paradigm from a short abstract (mitigate by citing the exact method phrase from the abstract).

**Interactive Aspect-Refinement & Boundary-Spanning Agent**
- What the model does: Acts as a pre-search Socratic agent. Instead of passively splitting text, it identifies when a user's project sits at an unbridged intersection (e.g., IS + healthcare operations) and proposes two search modes: Core Insiders (people doing this exact thing) vs. Boundary Spanners (scholars in adjacent streams solving the structural equivalent).
- Why only a model can do it: Requires analogical reasoning across domains—translating an IS construct into its equivalent in organizational behavior or computer science before querying OpenAlex.
- Demo UI: Side-by-side toggle or split-screen columns showing "Within-Stream Matches" vs. "Cross-Stream Bridges," directly addressing Yoo's generativity concern.
- Build effort: ~2 hours (prompt engineering + second OpenAlex query branch).
- Main risk: Latency (doubles API calls) and drifting too far from the user's core domain.

**Adversarial Bias & Echo-Chamber Auditor (Agentic Self-Critique)**
- What the model does: Inspects the deterministic ranking output before displaying it, auditing the candidate pool for demographic/institutional concentration, methodological monoculture, or "inner-circle capture," and dynamically injecting under-surfaced scholars from ranks 11–50 who bring distinct perspectives.
- Why only a model can do it: Rules can filter co-authors, but an LLM can semantically detect when all top 5 recommendations come from the exact same intellectual sub-clique or empirical dataset.
- Demo UI: A "Diversity & Rigor Audit" callout box at the top of results (e.g., "Warning: 4/5 top matches use archival panel data; added 2 qualitative/experimental scholars to balance coverage").
- Build effort: ~2 hours (post-ranking critique prompt over top 30 results).
- Main risk: Perceived manipulation of rankings if the audit reasoning isn't transparent.

**Role-Specific Outreach & Framing Synthesizer (Scaffolding)**
- What the model does: Drafts an evidence-backed collaboration pitch or AE reviewer invitation rationale tailored to the intersection of the user's draft and the target scholar's specific recent finding.
- Why only a model can do it: Synthesizes two distinct research agendas into a specific intellectual hook rather than a generic template.
- Demo UI: An expandable "Draft Grounded Pitch / AE Rationale" drawer inside the detail panel, hyperlinked to the exact 3 OpenAlex DOIs.
- Build effort: ~1.5 hours.
- Main risk: Impersonation or spam facilitation if users copy-paste unedited text (mitigate by framing it as structured talking points rather than a ready-to-send email).

3. If you can only build ONE tonight

Build #1: Epistemological & Methodological Tension Mapping (Methodological Complement vs. Theoretical Ally vs. Constructive Skeptic).

It directly satisfies every judge in the room:
- Abbasi gets a genuine computational design-science artifact (structured extraction of methodological/epistemological stance, benchmarkable against raw embedding similarity).
- Yoo gets scaffolding AI that helps researchers assemble complementary teams rather than homogeneous echo chambers.
- Huang & Lindberg get transparent, inspectable reasoning tied directly to observable text in real OpenAlex abstracts.

What to cut to make room: Cut the "chair-only 'path to yes' panel" and the "inner circles" graph visualization from the live prototype. Right now, your mock has four user personas and complex network visualizations that will eat hours of frontend debugging. Focus ruthlessly on two high-impact personas (PhD/Lead building a team and AE selecting balanced reviewers) and replace the node-link graph with a clean, fast Aspect × Candidate Coverage Matrix showing fit strength and methodological role.

4. How to structure the 3-minute demo and evaluation

3-Minute Live Demo Flow:
- 0:00–0:45 (The Problem with Naive Search): Paste a real, messy IS project abstract (e.g., human-AI collaboration in clinical triage). Show the editable aspects and run the live OpenAlex retrieval. Point out that standard embedding search returns 10 people who all study healthcare AI—but gives you no idea how they think or whether they duplicate each other.
- 0:45–1:45 (The GenAI Reasoning Layer): Toggle on the Complementarity & Role Classification. Show how the LLM inspects candidate abstracts to separate a Theoretical Ally (sociomateriality scholar) from a Methodological Complement (econometrician) and a Constructive Skeptic (critical AI ethics scholar). Click a scholar to show the grounded 1-line "why" and verifiable OpenAlex DOIs—zero hallucinated citations.
- 1:45–2:30 (Persona Switch & Set Cover): Switch from "Author building a co-author team" (optimizes for complementary methods across aspects) to "AE selecting reviewers" (filters conflicts, ensures at least one Constructive Skeptic per submission).
- 2:30–3:00 (Rigor & Guardrails): Briefly highlight what the system refuses to do (no quality scores, no citation-count sorting, strict abstention when OpenAlex returns weak evidence).

Evaluation & Ablation (For Your 2-Page Brief & Slides): Keep your 50-paper benchmark, but reframe it as a 3-way ablation study to satisfy Abbasi and Huang:
- Baseline 1 (Lexicon/Keyword): OpenAlex keyword match frequency.
- Baseline 2 (Embeddings Only): Your pipeline without the LLM aspect decomposition or methodological classification (pure vector similarity on the whole abstract).
- Full System (Embeddings + LLM Reasoning): Aspect decomposition + epistemological/methodological classification.

Measure two things on the 50 held-out IS papers:
- Recall@10 (does LLM aspect decomposition beat whole-abstract embeddings on multi-faceted papers?).
- Methodological Diversity & Validity: On a 15-paper stratified subset, have two teammates blind-code whether the recommended team/reviewer set covers both the theory and method of the target paper (comparing Embeddings-Only vs. Full System), plus report a 100% citation grounding check (0 fabricated DOIs/authors across all outputs) and your 10-scholar career-band accuracy.

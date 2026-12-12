# ICIS 2026 Hackathon panel (judges and co-chairs): recent positions on AI in research and scholarship

Scope: Ahmed Abbasi, Keng Leng Siau, Youngjin Yoo (judges); Aron Lindberg, Anna Sigríður Islind, Ke-Wei Huang (co-chairs). Research date: 2026-12-11. Items are listed newest first.
Confidence tags: **[High]** = I read the primary page, abstract, or CV/statement. **[Med]** = the abstract or summary reached me only through search snippets or a secondary source, or I saw the title only. **[Low]** = unverified or inferred.
Access note: INFORMS PubsOnline (ISR, Mgmt Sci) returned HTTP 403 on direct fetch. ISR abstracts below therefore come from search-indexed excerpts or repository copies.

---

## 1. Ahmed Abbasi (University of Notre Dame), judge: what has he argued recently about AI and research?

### Takeaway
Abbasi works in computational design science and text analytics, specifically psychometric NLP, fairness, and human-centered AI. His recent work and editorials make one main argument: LLMs are promising instruments for measuring constructs from text, but researchers must (a) benchmark them holistically against lexicons and fine-tuned models, (b) treat bias and fairness as something to model, and (c) frame AI artifacts so they make a design-science contribution that is publishable in IS. He will judge a tool the way an ISR senior editor judges a design artifact.

### Cited Findings
- **Current roles [High]:** Joe and Jane Giovanini Professor of IT, Analytics, and Operations (Mendoza). Co-Director of the Human-centered Analytics Lab (HAL). Academic Director of the PhD in Analytics. **Senior Editor, Information Systems Research.** AE for ACM TMIS and IEEE Intelligent Systems, and Department Editor for *Trustworthy and Responsible AI* at IEEE Intelligent Systems. Elected President of WITS, and past Chair of the INFORMS College on AI. Awards include the INFORMS Design Science Award and an IEEE Technical Achievement Award. He has more than a dozen NSF grants and industry partners (AWS, Microsoft, eBay, Deloitte, Oracle). PhD from the University of Arizona AI Lab. — [Notre Dame iNDustry Labs bio](https://industrylabs.nd.edu/about/team/ahmed-abbasi/)
- **2025/2026 – "From Lexicons to Large Language Models: A Holistic Evaluation of Psychometric Text Analysis in Social Science Research" (Mousavi, Abbasi, Oliver; ISR) [Med, abstract excerpts]:**
  - The paper presents the "first holistic comparison" of four approaches to psychometric text analysis: lexicons, custom ML, fine-tuned masked LMs, and LLMs.
  - It argues that LLMs give strong predictive performance with less need for labeled data or specialized AI skills, and that they show "promise ... to enhance measurement reliability."
  - It finds domain-specific lexicons "fundamentally constrained".
  - It offers practical guidance for choosing methods and for designing psychometric-NLP tools.
  - Source: [ISR/INFORMS DOI 10.1287/isre.2024.1143](https://pubsonline.informs.org/doi/full/10.1287/isre.2024.1143).
  - Gene Moo Lee's editor blog calls it Mousavi et al. (2026, ISR). Lee says the paper introduces a "cognitive-affective prompting strategy" — [UBC blog, Dec 2025](https://blogs.ubc.ca/genemoolee/2025/12/04/computational-design-science-and-ai-research-in-information-systems/)
- **2025 – Guest editor, INFORMS Journal on Data Science Virtual Special Issue on "Generative AI, Foundation Models, and Deep Learning with Applications to Business Analytics"** (with Ningyuan Chen, Xiaocheng Li, Xiao Liu) [Med, search snippet of CFP] — [IJDS CFP PDF](https://pubsonline.informs.org/doi/pdf/10.1287/ijds.2025.cfp.v03.n3)
- **2024 – "Pathways for Design Research on Artificial Intelligence" (Abbasi, Parsons, Pant, Sheng, Sarker; ISR 35(2):441–459, editorial) [Med, abstract excerpts]:**
  - "An expanding body of information systems research is adopting a design perspective on artificial intelligence."
  - The authors "highlight six major impediments" to AI design research and "use the explosion in the state of the art for large language models to underscore these impediments."
  - They then propose pathways for publishing different kinds of AI design artifacts.
  - Sources: [RePEc/IDEAS](https://ideas.repec.org/a/inm/orisre/v35y2024i2p441-459.html); [INFORMS ref page](https://pubsonline.informs.org/doi/ref/10.1287/isre.2024.editorial.v35.n2)
  - (I could not see the list of six impediments, so they are not reported here.)
- **2024 – Lalor, Abbasi, Oketch, Yang, Forsgren, "Should Fairness be a Metric or a Model? A Model-based Framework for Assessing Bias in Machine Learning Pipelines," ACM TOIS (listed as forthcoming)** [Med, lab listing only]. The HAL page frames fairness as a modeling problem, not just a metric to report. — [HAL: Psychometric NLP & AI Governance](https://halab.nd.edu/research-topics/psychometric-nlp-ai-governance)
- **2024 – Mao, Qiu & Abbasi, "LLMs and their Applications in Medical Artificial Intelligence," ACM TMIS (listed as forthcoming)** [Med, lab listing] — [HAL page](https://halab.nd.edu/research-topics/psychometric-nlp-ai-governance)
- **2023 – Yang, Lau & Abbasi, "Getting Personal: A Deep Learning Artifact for Text-Based Measurement of Personality," ISR 34(1)** [Med, lab listing]. This is a design-science artifact for construct measurement from text. — [HAL page](https://halab.nd.edu/research-topics/psychometric-nlp-ai-governance)
- **HAL lab framing [High, read page]:** The lab builds ML for text classification, user-centric language modeling, and NLP fairness, aiming "to better understand the human condition through machine learning". Its results feed into policy, interventions, decision-making, and AI governance. The page also lists 2026 lab papers on LLMs:
  - "Pavlov's Dog and Large Language Models: The Double-Edged Power of Context Conditioning" (Zhang et al., IEEE Intelligent Systems, forthcoming)
  - ASR and LLMs for people with language impairments (Xu et al., *Nature Communications* 2026)
  - Abbasi's authorship on these two is not confirmed.
  - Source: [HAL page](https://halab.nd.edu/research-topics/psychometric-nlp-ai-governance)
- **Background (2021):** Abbasi et al., "Constructing a Psychometric Testbed for Fair Natural Language Processing" (EMNLP 2021). It pairs survey-based psychometric measures (trust, anxiety, numeracy, literacy) with user text from 8,502 respondents plus self-reported demographics, so researchers can benchmark both fairness and measurement. [High, ACL Anthology record] — [ACL Anthology](https://aclanthology.org/2021.emnlp-main.304)

### Inferences
- He will look for a **benchmark against simpler baselines**: does the LLM component beat lexicons, embeddings, or fine-tuned models on reliability and validity, and at what cost? His flagship 2025/26 paper is exactly this kind of holistic comparison.
- He will look for **psychometric rigor**: construct definitions, ground truth, reliability (test-retest or inter-rater), and convergent or discriminant validity for any LLM-generated measure.
- **Fairness and bias auditing** should be designed into the tool, not added afterwards (HAL framing, his TOIS paper, his IEEE IS Trustworthy and Responsible AI editorship).
- **Design-science framing:** the artifact, its design principles, its evaluation, and why it is an IS contribution rather than a CS demo. His 2024 ISR "Pathways" editorial is about exactly this, and uses the fast-moving LLM SOTA as a core impediment. A likely question is **"how will your tool stay valid when the underlying model changes next quarter?"**

### Gaps
- The six impediments and the pathways in the 2024 ISR editorial could not be verified (paywall/403).
- I found no Abbasi editorial specifically on **AI in peer review** or on "AI as co-author".
- A search summary suggested Abbasi co-authored a 2025 preprint "LLMs4All: A Systematic Review of LLMs Across Academic Disciplines" (led by Yanfang Ye), but I did not confirm the URL or authorship. Treat as unverified.
- I found no evidence that he has organized hackathons. HAL is a lab, and no public tools/platforms are listed on its page.

---

## 2. Keng Leng Siau (Singapore Management University), judge: what has he argued recently about AI and research?

### Takeaway
Siau's home is **AI ethics, trust in AI, human–AI collaboration, IS/business education, and metaverse/HCI**. His GenAI output is mostly conceptual or editorial-style pieces and focus-group or mixed-method studies. These cover GenAI's applications and challenges, GenAI in higher education, ethics/legal/governance, and physician–AI collaboration and transparency. His most-cited recent piece (2023 JITCAR, cited about 1,750 times) puts **AI–human collaboration** at the center. I found no Siau publication on LLMs as research-methods tools.

### Cited Findings
- **Position and research areas [High]:**
  - Lee Kong Chian Professor of IS at SMU since July 2024. Before that he was Department Head and Chair Professor of IS at CityU Hong Kong (2021–2024), and Head of Business Programs at Missouri S&T (2012–2021). — [Siau CV, June 2024](https://computing.smu.edu.sg/sites/scis.smu.edu.sg/files/2024-07/klsiau-cv.pdf)
  - His Dec 2025 research statement lists three streams: (i) AI and robotics for an ageing population (culturally attuned AI chatbots; anthropomorphic digital-human chatbots); (ii) resilient workforce and digital transformation ("WorkFlow"/flow); (iii) "Digital Evolution: Future of Work, Education, and Society", which covers how people "trust new technologies". — [SMU Research Statement 2026 (dated 29 Dec 2025)](https://computing.smu.edu.sg/sites/scis.smu.edu.sg/files/2026-02/klsiau-Research%20Sttm-2026.pdf)
  - His faculty profile lists GenAI and metaverse, AI ethics and governance, and human–AI collaboration as focus areas. — [SMU profile](https://faculty.smu.edu.sg/profile/siau-keng-leng-7866)
- **2025 proposal (Co-PI): "Design and Evaluation of Disclosure Mechanisms for Trustworthy GenAI"** (PI Ke Ping Fan; MOE AcRF Tier 2; under internal revision) [High] — [Research Statement 2026](https://computing.smu.edu.sg/sites/scis.smu.edu.sg/files/2026-02/klsiau-Research%20Sttm-2026.pdf)
- **2025 publications [High, titles from his own statement]:**
  - Qian & Siau, "A Qualitative Theory Building Research on Digital Law, Legal AI, and LegalTech," JGIM (to appear)
  - Siau, Chen, Tan, "Design Principles for Customer-Engaging Digital Service Systems — An Action Research Study," JGIM (to appear). He also does design-principle and action research work.
  - Wang, Wang, Siau, "Human-Centered Interaction in Virtual Worlds: A New Era of Generative AI and Metaverse," IJHCI 41(2) (cited 110 times)
  - Stephanidis et al. (incl. Siau), "Seven HCI Grand Challenges Revisited: Five-Year Progress," IJHCI 41(19)
  - AMCIS 2025, "AI Governance: Legal and Regulatory Issues"
  - AMCIS 2025, "AI-Assisted Stress Management"
  - PACIS 2025, "AI's Role in Workplace Involution: A Text Mining Study"
  - Source for all: [Research Statement 2026](https://computing.smu.edu.sg/sites/scis.smu.edu.sg/files/2026-02/klsiau-Research%20Sttm-2026.pdf)
- **2024 publications [High, titles]:**
  - Huo & Siau, "Generative Artificial Intelligence in Business Higher Education: A Focus Group Study," JGIM 32(1)
  - Zhang & Siau, "Meta-Entrepreneurship: ... Integrating Generative AI, Agentic AI and Metaverse," JGIM 32(1)
  - Qian, Siau, Nah, "Societal Impacts of AI: Ethics, Legal, and Governance Issues," *Societal Impacts* 3 (cited 72 times)
  - WITS 2024, "Physician-AI Collaboration: Effect of Bias and Discrimination Information Transparency"
  - WeB 2024, "Physician-AI Collaboration: A Mixed Method Study"
  - Source: [Research Statement 2026](https://computing.smu.edu.sg/sites/scis.smu.edu.sg/files/2026-02/klsiau-Research%20Sttm-2026.pdf)
- **2023 – Nah, Zheng, Cai, Siau, Chen, "Generative AI and ChatGPT: Applications, Challenges, and AI-Human Collaboration," JITCAR 25(3):277–304 (cited 1,748 times per his statement)** [High for existence; Med for content, abstract not retrieved]. — [SMU InK record](https://ink.library.smu.edu.sg/sis_research/9528); [Research Statement 2026](https://computing.smu.edu.sg/sites/scis.smu.edu.sg/files/2026-02/klsiau-Research%20Sttm-2026.pdf)
- **2023 – PACIS, "Generative AI and ChatGPT Impact on Technostress of Teachers"**; AMCIS, "Using AI and ChatGPT in Brand Storytelling" [High, titles] — [Research Statement 2026](https://computing.smu.edu.sg/sites/scis.smu.edu.sg/files/2026-02/klsiau-Research%20Sttm-2026.pdf)
- **Earlier ethics positions [Med]:**
  - Siau & Wang (2020, JDM), "Artificial Intelligence (AI) Ethics: Ethics of AI and Ethical AI". It argues that ethical AI should behave ethically, including in interactions with other AI agents, and that "the future of humanity may depend on" developing and enforcing AI ethics. — [Missouri S&T news](https://econnection.mst.edu/2020/05/researchers-publish-new-dimension-in-ai-ethics/)
  - A CityU magazine piece by Siau links trust in AI to understanding its legal and ethical frameworks. — [CityU Business Magazine](https://www.cb.cityu.edu.hk/CityBusinessMagazine/Issue15/en/ethical-ai-our-future-may-depend-on-it)
- **Editorial role [Med]:** Editor-in-Chief of the *Journal of Database Management* (IGI Global), per a 2020 Missouri S&T news item and Wikipedia. It is not listed in the parts of his 2024 CV I scanned, so whether he still holds the role is unverified. — [Missouri S&T news](https://econnection.mst.edu/2020/05/researchers-publish-new-dimension-in-ai-ethics/); [Wikipedia: JDM](https://en.wikipedia.org/wiki/Journal_of_Database_Management)

### Inferences
- Expect **trust, transparency/disclosure, and accountability** questions. His current GenAI grant work is literally about *disclosure mechanisms for trustworthy GenAI*, and his physician–AI studies test the effect of transparency about bias.
- He frames GenAI as **AI–human collaboration**, not replacement. A demo that clearly divides labor between the AI and the researcher, and is honest about failure modes, should resonate.
- **Education and capacity-building** angle: he studies GenAI in business higher education and teacher technostress. He may ask about usability for PhD students and junior scholars, learning curves, and over-reliance.
- **Ethics/legal/governance** questions are likely: IRB/data privacy, copyright of ingested papers, and responsibility for hallucinated outputs.

### Gaps
- I found no Siau paper or editorial on **LLMs as research tools** (literature reviews, qualitative coding, peer review), and no stated position on "AI as co-author".
- I could not retrieve the abstract of the 2023 JITCAR paper, so its specific claims about AI in academic writing or research are unverified.
- I found no recent keynote or interview by Siau on AI in research, and no hackathon-type activity.

---

## 3. Youngjin Yoo (London School of Economics), judge: what has he argued recently about AI and research?

### Takeaway
Yoo is a **digital innovation and generativity** theorist (the 2010 layered modular architecture paper) and now develops a theory of the **"generative economy"**: computational value, endogenous utility, and generative externality. His 2026 public positions say GenAI creates value through **abundance, context and variation at "runtime"** rather than scarcity. He also says the real danger is AI that **does not let humans grow**: "vacuum cleaner AI" that replaces, versus "scaffolding AI" that lets people do what they previously could not. He is a sitting **ISR Senior Editor** and co-authored a 2024 ISR editorial calling the gap between digital innovation's promise and its negative consequences the IS field's grand challenge.

### Cited Findings
- **Current role and program [High]:**
  - Professor of IS and Innovation at LSE (Department of Management); leads the ISI faculty group.
  - **Senior Editor, Information Systems Research**. Formerly on the editorial teams of MISQ, JIT, JAIS, and JSIS. AIS Fellow; ICIS 2017 Program Co-Chair.
  - His current program builds theory of the "generative economy (computational value, endogenous utility, generative externality)". It uses qualitative, quantitative, and computational methods.
  - Empirical threads: WordPress codebase evolution, **AI diffusion across open-source communities**, automotive software, patents, and **decentralized AI via Halo Harbour** (a privacy-preserving AI platform he co-founded).
  - He writes the Substack *The Digital First* and teaches MG486, "Digital-first Strategy in the Generative Economy".
  - Source: [LSE profile](https://www.lse.ac.uk/management/people/academic-staff/youngjin-yoo)
- **10 June 2026 – LSE inaugural lecture, "The Runtime Revolution: How Generative AI Is Reshaping Value and Organisations" [High, event abstract]:**
  - Modern economics and organization rest on scarcity: systems are designed for identical outputs, and firms reduce exchange costs. Generative computing undermines all three.
  - GenAI "generates unique, situation specific meaningful outputs at runtime, rather than replicating a predetermined design".
  - "increased supply can generate greater value, not less"
  - "firms exist to create and capture value from abundance."
  - Source: [LSE Player event page](https://www.lse.ac.uk/lse-player/the-runtime-revolution-how-generative-ai-is-reshaping-value-and-organisations)
- **28 May 2026 – Seoul Forum 2026, "AI and Human Values Forum" [Med, AI-translated news report]:**
  - "A more serious threat than AI replacing and surveilling human jobs is technology that does not allow humans to grow."
  - He contrasts "vacuum cleaner AI" (people replaced "do not become more capable and do not grow") with "scaffolding AI" that "enables them to do things they previously could not".
  - When AI is used the second way, "one person's growth also brings utility to others", which he calls a **"generative externality"**. He also warns that AI growth which does not raise household incomes is "phantom GDP".
  - Source: [Seoul Economic Daily, 30 May 2026](https://en.sedaily.com/news/2026/05/30/ai-without-human-growth-is-meaningless-scholars-warn-at)
- **2024 – Yoo, Henfridsson, Kallinikos, Gregory, Burtch, Chatterjee, Sarker, "The Next Frontiers of Digital Innovation Research," ISR 35(4):1507–1523 (editorial/commentary) [Med, abstract excerpts]:**
  - It frames "the apparent chasm between the early vision of unbridled value creation of digital innovation and the reality 15 years later of the negative consequences" as "the grand challenge for the IS community".
  - A secondary summary says it mentions GenAI-related concerns, such as power demand and misinformation; this is unverified.
  - Its references include Burtch et al. on GenAI's consequences for online knowledge communities and the *Science Advances* finding that GenAI "enhances individual creativity but reduces the collective diversity of novel content". This is directly relevant to **homogenization**.
  - Sources: [RePEc/IDEAS](https://ideas.repec.org/a/inm/orisre/v35y2024i4p1507-1523.html); [LSE Research Online](https://researchonline.lse.ac.uk/id/eprint/137289); [INFORMS references](https://pubsonline.informs.org/doi/references/10.1287/isre.2024.editorial.v35.n4)
- **2023 – Recker, von Briel, Yoo, Nagaraj, McManus, "Orchestrating Human-Machine Designer Ensembles during Product Innovation," California Management Review 65(3):27–47 [Med, abstract]:**
  - Machine designers are "algorithmically organized software tools that autonomously collect and interpret data to make innovative design decisions".
  - Firms should orchestrate human and machine designers in tandem to produce effective *and ethical* innovations.
  - Source: [CMR](https://cmr.berkeley.edu/2023/05/65-3-orchestrating-human-machine-designer-ensembles-during-product-innovation/)
- **Link to co-chair Lindberg [High]:** Zhang, Yoo, Lyytinen & Lindberg (2021), "The Unknowability of Autonomous Tools and the Liminal Experience of their Use," ISR. — [Stevens profile of Lindberg](https://www.stevens.edu/profile/alindber)

### Inferences
- He will reward tools that **expand what researchers can do**, meaning new kinds of inquiry ("scaffolding AI"), rather than tools that speed up existing tasks or replace scholarly judgment ("vacuum cleaner AI"). Expect: **"Does your tool make the researcher better, or just faster and less necessary?"**
- **Generativity framing:** he may ask whether the tool is a platform that others can recombine or extend (open, modular, layered), and whether it creates positive spillovers ("generative externality") for the research community.
- **Homogenization and diversity of ideas** is a likely concern: his 2024 editorial cites evidence that GenAI reduces collective novelty.
- With Halo Harbour in mind, he may probe **privacy-preserving or decentralized** design and data sovereignty for sensitive research data.
- He thinks in terms of **runtime/contextual outputs**. He may appreciate tools that generate situation-specific outputs and also ask how you validate non-deterministic, varying outputs.

### Gaps
- I found no Yoo paper specifically on **GenAI as a research-methods tool**, on peer review, or on the future of IS scholarship under GenAI. The full text of the 2024 ISR editorial and of the inaugural lecture was not accessible.
- A Case Western *Think* magazine piece ("The bot's bottom line", Spring 2024) surfaced in search but was not read: [case.edu](https://case.edu/think/spring2024/the-bots-bottom-line.html) [Low].
- I found no hackathon-type activity, although his LSE profile shows he is entrepreneurial (Halo Harbour; verifiable-credentials work).

---

## 4. Aron Lindberg (Stevens Institute of Technology), co-chair: what has he argued recently about AI and research?

### Takeaway
Lindberg is the panel's methodologist for **computational theory development**. He combines qualitative interpretation with machine pattern recognition on digital trace data (open source, online ideation). In April 2025 he publicly argued that **"Achieving rigor using Generative AI is difficult"**, listing **validity, reliability, replicability**. He offered **word embedding models** as a more controllable alternative for theorizing, organized around explicit "theorizing moves" and complemented by close reading.

### Cited Findings
- **Apr 17, 2025 – SIG DITE talk, "A Conceptual Blending Approach to Qualitative Research Using Computational Tools: Using word embedding models to study cultural fields" (Lindberg, Hukal [CBS], Min [Minnesota]) [High, slide text read]:**
  - One slide is titled "Achieving rigor using Generative AI is difficult", with bullets on validity, reliability, and replicability. It is followed by "An alternative: Word Embedding Models".
  - The approach draws on Bourdieu's field theory and Fauconnier and Turner's conceptual blending, building on Kozlowski, Taddy and Evans (2019) and Aceves and Evans (2024).
  - It proposes five **"theorizing moves"**: constructing the spaces; modulating the dimensionality of spaces; interrelating multiple spaces; interpreting the positions of words; and **"leap of faith" model construction**, which is geared toward theoretical contribution.
  - It stresses that constructing the spaces "often requires 'close reading' of the data", and that "distant reading" complements traditional qualitative close reading.
  - Source: [SIG DITE 2025 slides (AIS)](https://higherlogicdownload.s3.amazonaws.com/AISNET/a01fac52-34a8-44b0-9bff-1d9e2c3b892c/UploadedImages/Theorizing_Word_Embeddings_-_SIG_DITE_2025.pdf)
- **2024 – two MISQ papers on open-source dynamics [High, titles]:**
  - Lindberg, Berente, Howison, Lyytinen, "Discursive Modulation in Open Source Software"
  - Lindberg, Schecter, Berente, Lyytinen, Hennel, "The Entrainment of Task Allocation and Release Cycles in Open Source Software Development"
  - Source: [Stevens profile](https://www.stevens.edu/profile/alindber)
- **2022 – Lindberg, Majchrzak, Malhotra, "How Information Contributed After an Idea Shapes New High-Quality Ideas in Online Ideation Contests," MISQ 46(2)** [High]. His 2025 slides cite it as an example of "leap of faith" model construction. — [Stevens profile](https://www.stevens.edu/profile/alindber); [SIG DITE slides](https://higherlogicdownload.s3.amazonaws.com/AISNET/a01fac52-34a8-44b0-9bff-1d9e2c3b892c/UploadedImages/Theorizing_Word_Embeddings_-_SIG_DITE_2025.pdf)
- **2020 – Lindberg, "Developing Theory through Human & Machine Pattern Recognition," JAIS** [High for existence; Med for content]. This is his core methodological statement: theory is built by iterating between computational (machine) pattern recognition and human interpretive pattern recognition. — [Stevens profile](https://www.stevens.edu/profile/alindber)
- **2020 – Grover, Lindberg, Benbasat, Lyytinen, "The Perils and Promises of Big Data Research in Information Systems," JAIS** [High for existence; Med for content: a critical appraisal of data-driven IS research] — [Stevens profile](https://www.stevens.edu/profile/alindber)
- **Teaching and service [High]:**
  - Teaches MSIS678 **"Realization of AI Artifacts"** (coordinator), MIS735 "Survey of Socio-Technical Theories", and MIS699 "Digital Innovation".
  - Member of the Stevens **AI Vision/Strategy Taskforce** and academic coordinator of a "Management of AI" certificate for Pfizer (2024–).
  - Visiting appointments: NYU (2023) and Umeå (2024–).
  - Research interests include "combining qualitative and computational methods to build theory".
  - Source: [Stevens profile](https://www.stevens.edu/profile/alindber)

### Inferences
- He is the most likely panelist to ask **"How is this rigorous? Show me validity, reliability, and replicability"** of LLM outputs: same input, same output across runs and model versions. He will also ask **"what is the theorizing move your tool supports?"**
- He values tools that **keep humans in the theorizing loop**: close reading plus distant reading, with transparent intermediate representations such as embedding spaces and axes that researchers can inspect and adjust. He is skeptical of black-box GenAI that "writes the theory".
- He may prefer **more controllable or interpretable computational representations**, such as embeddings, sequence analysis, and network/trace data, over free-form generation, or a hybrid where GenAI output is anchored to inspectable structures.
- His AI-artifacts course suggests he will also appreciate a well-engineered, deployable artifact.

### Gaps
- I found no 2025–2026 journal article by Lindberg specifically on LLMs or GenAI; the embedding-theorizing work appears to be a talk or working paper. His Stevens page lists no publications after 2024.
- I found no editorial roles for Lindberg in the sources I checked.
- I found no record of computational-methods workshops or hackathons he ran beyond SIG DITE. That he took his PhD at Case Western under Lyytinen and Yoo is my recollection only and unverified [Low].

---

## 5. Anna Sigríður Islind (Reykjavik University), co-chair: what has she argued recently about AI and research?

### Takeaway
Islind is a **health IS / data-work / co-design** scholar. Her work centers on patient-generated health data, the "invisible work" of producing data, data quality and governance, and digital health platforms (e.g., Sleep Revolution). She increasingly co-authors **applied ML/LLM artifacts with a strong validation and privacy emphasis**. One example is a 2026 data-local, LLM-guided neural architecture search in which raw patient data never leaves the local environment. I found no explicit public statement by her on GenAI in research methods.

### Cited Findings
- **Position and profile [High]:**
  - Promoted to **full Professor, Department of Computer Science, Reykjavik University (May 2025)**.
  - 109 peer-reviewed works; more than 3 billion ISK in grant funding as PI or co-I; strong industry and healthcare partnerships.
  - She "co-designed an innovative study track for physicians at the National University Hospital" that integrates AI into clinical practice.
  - Source: [RU news, 22 May 2025](https://www.ru.is/en/news/dr-anna-sigridur-islind-promoted-to-full-professor)
  - Her Google Scholar interests are "Information Systems, Co-Design, Digital Platforms, Data-driven Healthcare, Digital Health". — [Google Scholar](https://scholar.google.com/citations?user=BqCuAmMAAAAJ&hl=en)
- **2026 – ICIS 2026 paper, "A Taxonomy of the Invisible Work Involved in the Production of Personal Data"** [Med, title via Scholar] — [Google Scholar](https://scholar.google.com/citations?user=BqCuAmMAAAAJ&hl=en)
- **2026 – Hardarson, Biedebach, Ómarsson, Hrólfsson, Islind, Óskarsdóttir, "Data-Local Autonomous LLM-Guided Neural Architecture Search for Multiclass Multimodal Time-Series Classification," arXiv:2603.15939 [High, abstract]:**
  - An LLM controller proposes pipelines, but "the controller observes only trial-level summaries". Raw samples never leave the local environment, motivated by hospital and on-premise constraints such as patient EEG.
  - "A modular baseline is strong" and LLM-guided search improves on it.
  - It "reduces manual intervention by enabling unattended architecture search".
  - Source: [arXiv](https://arxiv.org/abs/2603.15939)
- **2026 – other titles [Med, titles only]:**
  - "Staging by the Book: Automatic Sleep Stage Classification Using Scoring Rules" (arXiv:2605.22859)
  - "Comparison Among Guidelines and Frameworks for the Validation of New Sleep Technologies" (*Sleep Medicine* 138)
  - "Discovering Similarities: A Replication Study on Model Stability for Students' Academic Success Prediction" (IEEE FIE)
  - "Two sides of persuasive system design: ... digital nudging and dark patterns ... teenage girls" (*Behaviour & IT*)
  - "Information Systems in a Volatile World: Data, Resilience, and Emergency Preparedness" (SCIS)
  - Preface to IFIP WG 8.6 TDIT 2025
  - Source: [Google Scholar](https://scholar.google.com/citations?user=BqCuAmMAAAAJ&hl=en)
- **2025 – "Data Work in Healthcare. Mediating data quality and data governance in a data-intensive world," Scandinavian Journal of IS 37(2)** (with Sveinbjarnarson, Schmitz, Arnardóttir et al.) [Med] — [AIS eLibrary](https://aisel.aisnet.org/sjis/vol37/iss2/15/)
- **2025 – ECIS, "Wearables for Good: Data-Driven Approach With and For Patients Dealing with Schizophrenia and Bipolar Disorder"** [Med, title]. This is participatory ("with and for patients") data-driven design. — [AIS eLibrary](https://aisel.aisnet.org/ecis2025/health_it/health_it/4/)
- **Earlier foundations [Med]:**
  - "Shift in translations: Data work with patient-generated health data in clinical practice" (Health Informatics Journal, 2019) — [ResearchGate](https://www.researchgate.net/publication/331733973_Shift_in_translations_Data_work_with_patient-generated_health_data_in_clinical_practice)
  - "Changing Categorical Work in Healthcare" (CSCW journal, 2020) — [Google Scholar (regional)](https://scholar.google.co.id/citations?hl=ja&user=BqCuAmMAAAAJ)
- **Institutional context [High, RU policy, not authored by Islind]:** RU's guiding principles on AI in teaching require that AI use be disclosed and that outputs be checked independently, because AI tools cannot verify their own accuracy. — [RU AI principles](https://www.ru.is/en/about-ru/rules/guiding-principles-for-the-use-of-artificial-intelligence-in-teaching-and-learning-at-reykjavik-university)

### Inferences
- She will value **data work made visible**. Her questions may include: who cleans and labels the data, what invisible labor the tool creates or hides, and how data quality and provenance are tracked.
- **Privacy and data governance by design** matter to her (data-local LLM pipelines; health data). Tools that send sensitive interview or health data to a commercial API will draw questions.
- **Validation culture:** she repeatedly co-authors validation and replication work (sleep-technology validation frameworks; a model-stability replication study). Expect: "How did you validate it, and would it replicate?"
- **Co-design and participatory approach:** "Who did you build this with? Did real IS researchers shape the requirements?"
- **Strong baselines:** her 2026 paper explicitly notes that a strong non-LLM modular baseline exists.

### Gaps
- I found no Islind editorial, talk, or paper on **GenAI in research methods** (qualitative analysis, literature reviews, peer review) or on the future of the IS discipline.
- I could not verify her editorial roles at IS journals, or any prior hackathon organization, from the sources available.

---

## 6. Ke-Wei Huang (National University of Singapore), co-chair (listed as "ICIS 2026 Hackathon Chair" on his CV): what has he argued recently about AI and research?

### Takeaway
Huang is the panel's **econometrics-meets-ML** methodologist. His explicit program is "developing methods that make AI-derived measures more scientifically valid". His recent papers attack the **measurement error, confounding, and construct validity** of text- and ML-derived variables used in IS regressions. His ACL 2026 paper names the "**Proxy Presumption**" (treating embedding geometry as a social measure without validation) and proposes a **Construct Validity Protocol**. He also builds **LLM/agent benchmarks** focused on hallucination and auditability (FAITH, DelistBench, FinDeepForecast). He served as SE at *AIS Transactions on Replication Research*.

### Cited Findings
- **Roles [High]:**
  - Associate Professor, Department of IS & Analytics, NUS School of Computing, and Executive Director of the Asian Institute of Digital Finance.
  - Research areas: AI, Digital Finance, Computational Social Science. Stated focus: "developing methods that make AI-derived measures more scientifically valid".
  - Editorial and service roles: **ICIS 2026 Hackathon Chair**; AE *Decision Sciences* (2026–); AE *CAIS* (2025–); **Senior Editor, AIS Transactions on Replication Research (2024–2025)**; ad hoc AE for MISQ special issues (2019, 2022); ICIS track chair (2021, 2025).
  - Source: [Huang homepage/CV](http://www.comp.nus.edu.sg/~huangkw/)
  - An NUS departmental page lists "AI for improving social science research methods" among his research areas [Med, search snippet] — [NUS DISA bio](https://www.comp.nus.edu.sg/disa/bio/huangkw)
- **2026 – Li, Yu, Koa, Huang, "The Proxy Presumption: From Semantic Embeddings to Valid Social Measures," ACL 2026 Main, Oral (SAC Highlight) [High, abstract]:**
  - It criticizes "the reliance on geometric properties (e.g., cosine distance) as direct measures of social concepts" such as novelty, creativity, or bias.
  - "without explicit validation, unsupervised representations remain entangled mixtures of the target construct" with topic, style, and authorship confounds.
  - It proposes a **Construct Validity Protocol** (drawing on causal representation learning and psychometrics), **Counterfactual Neutralization** (LLM-based removal of confounds in embedding space), and a **Validity Suite** covering discriminant, incremental, and predictive validity.
  - Sources: [arXiv 2605.07409](https://arxiv.org/abs/2605.07409); [ACL Anthology](https://aclanthology.org/2026.acl-long.1048/)
- **2025–2026 – IS/management journals [High, titles from CV]:**
  - Qiao & Huang, "Correcting Measurement Error in Regression Models with Variables Constructed from Aggregated Output of Data Mining Models," *MISQ* 49(1), 2025
  - Qiao & Huang, "Correcting the Unobserved Textual Confounding Factors in Regression by BERT and Partially Linear Regression," *Management Science* (accepted)
  - He, Qiao, Huang, "Detecting and Correcting Estimation Bias Caused by Content Deletion in User-generated Content Studies," *MISQ* (accepted)
  - Peng, Hahn, Huang, "Handling Missing Values in IS Research: A Review of Methods and Assumptions," *ISR* 34(1), 2023
  - Source: [Huang CV page](http://www.comp.nus.edu.sg/~huangkw/)
- **2025–2026 – LLM benchmarks and agents [High, titles from CV]:**
  - "DelistBench: Evaluating Search-Enabled LLMs for **Auditable** Corporate-Event Database Completion" (FinNLP@EMNLP 2026)
  - "FinDeepForecast: A Live Multi-Agent System for Benchmarking **Deep Research Agents** in Financial Forecasting" (EMNLP 2026 Main, Oral)
  - "QO-Bench" (EMNLP 2026 Findings)
  - "FAITH: A Framework for Assessing Intrinsic **Tabular Hallucinations** in Finance" (ICAIF 2025, Oral)
  - "Evaluating LLMs for Financial Reasoning: A CFA-Based Benchmark" (ICAIF 2025 workshop)
  - "From 10-K to Industry Multi-Labels: A Bottom-Up LLM-Driven Product Clustering with Pareto Frontier Analysis" (IEEE CAI 2026)
  - ICIS 2026 TREO, "Who Should Decide? Risk-Certified Human–AI Lending"
  - WITS 2023, "Unveiling Competition Characteristics from Annual Reports: A ChatGPT-Driven Q&A Approach for Aspect Extraction"
  - Source: [Huang CV page](http://www.comp.nus.edu.sg/~huangkw/)
- **Grants and build capacity [High]:**
  - NUS AIDF Phase 2 (2026, PI, S$7.37M)
  - NUS AI Institute "Next-Generation AI Infrastructures for Science and a Smart Nation" (2026, Co-I)
  - Industry LLM projects, e.g., "Automated LLM Financial Reporting" (Development Bank of Japan, 2026)
  - Source: [Huang CV page](http://www.comp.nus.edu.sg/~huangkw/)

### Inferences
- He is the most likely to ask: **"Your tool outputs a variable (a score, label, or code). If I put it in a regression, what is the measurement error, and how do you correct for it?"** And: **"Show discriminant validity. Is your 'construct' just picking up topic or style?"**
- He values **benchmarks, auditability, and hallucination measurement**. A tool that logs sources, makes every LLM claim traceable, and reports error rates on a gold set will score well.
- **Replication ethos** (his SE role at AIS TRR): reproducible pipelines, open code and data, versioned prompts and models.
- **Agentic "deep research" tools** are already in his lab (FinDeepForecast), so a generic "agent that does a lit review" demo will be judged against a high technical bar.
- **Human–AI decision rights** ("Who should decide?"): he may ask when the tool should defer to the researcher, and whether it gives uncertainty or risk certificates.

### Gaps
- I found no Huang editorial or talk on GenAI in peer review or on the future of the IS discipline.
- I could not find the hackathon's official page or judging rubric; only Huang's CV confirms his "Hackathon Chair" role.

---

## 7. Field context: GenAI-and-research editorials the panel will know (not authored by the six)

### Takeaway
The IS field's flagship 2025 statement on GenAI in research (ISR, Gopal et al.) frames AI as a **"research partner and not research driver"**. It calls on the IS community to **build specialized AI tools**, education, and review processes that keep humans in control. The hackathon theme echoes this. None of the six panelists is an author, but Abbasi and Yoo are senior editors at the same journal.

### Cited Findings
- **Gopal, Li, Riemer, Sarker, Singh, Susarla, Bichler, Thatcher (2025), "Inventing with Machines: Generative AI and the Evolving Landscape of IS Research," ISR 36(4):1949–1967 [Med, abstract excerpts]:**
  - GenAI is "reshaping what research can be".
  - "AI as research partner and not research driver"; humans keep responsibility for framing, theory, interpretation, and contribution, while AI may help with mechanical and exploratory tasks ("Levels I and II").
  - GenAI is "Janus faced": the same capabilities "carry equal potential to undermine" research foundations, threatening things like citation accuracy.
  - "The IS community must lead the development of specialized AI tools."
  - Sources: [INFORMS abstract](https://pubsonline.informs.org/doi/abs/10.1287/isre.2025.editorial.v36.n4); [Warwick WRAP](https://wrap.warwick.ac.uk/194801); [researchr](https://researchr.org/publication/GopalLRSSSBT25)
- An ISR call for papers on **"Generative AI and New Methods of Inquiry in Information Systems Research"** exists, with final decisions targeted for 1 May 2027 [Med, search snippet] — [ISR calls for papers](https://pubsonline.informs.org/page/isre/calls-for-papers)
- **Bhargava, Brown, Ghose, Gupta, Leidner, Wu (2025), ACM TMIS 16(2)** (from a 2024 MIS academic leadership panel): keep humans in the loop; AI should support, not substitute, human intellectual contributions; the piece covers peer review [Med] — [Arizona experts page](https://experts.arizona.edu/en/publications/exploring-generative-ais-impact-on-research-perspectives-from-sen/)
- **Gene Moo Lee (ISR/MISQ editor), Dec 2025:**
  - The IS community has "a unique advantage to lead this AI agenda" through its socio-technical lens.
  - "if we focus solely on the technical aspects, the distinction from computer science may not be clear."
  - Source: [UBC blog](https://blogs.ubc.ca/genemoolee/2025/12/04/computational-design-science-and-ai-research-in-information-systems/)

### Inferences
- A pitch that maps the tool to "partner, not driver" (what stays human, what the AI does, and where the human checkpoints are) fits the current field consensus that ISR senior editors Abbasi and Yoo operate within.
- A clear socio-technical, IS-specific contribution (rather than a generic CS tool) addresses a known concern among design-science editors.

### Gaps
- I found **no MISQ or ISR special issue on GenAI that any of the six led**. I also found no peer-review-specific position from any of the six.

---

## 8. Synthesis: what this panel will likely reward, and likely hard questions

### Takeaway
This is a **validity-and-rigor-heavy** panel:
- Three panelists' recent core work is about the measurement validity of AI-derived constructs or rigor in computational theorizing: Abbasi (psychometric NLP), Huang (Proxy Presumption, measurement error), and Lindberg (GenAI rigor problem).
- Two bring **human-centered, trust, and privacy** lenses: Siau (trust, disclosure, ethics) and Islind (data work, privacy, co-design).
- Yoo brings a **generativity and human-growth** lens.

The winning demo is probably a tool that makes researchers more capable, makes its outputs auditable and validated, and has an IS-specific design rationale.

### Cited Findings
Each point below is backed by the citations in sections 1–7.
- Validity, reliability, and replicability concerns:
  - Lindberg: "Achieving rigor using Generative AI is difficult" (validity, reliability, replicability) — [slides](https://higherlogicdownload.s3.amazonaws.com/AISNET/a01fac52-34a8-44b0-9bff-1d9e2c3b892c/UploadedImages/Theorizing_Word_Embeddings_-_SIG_DITE_2025.pdf)
  - Huang: the Construct Validity Protocol, and measurement-error correction in MISQ 2025 — [arXiv](https://arxiv.org/abs/2605.07409); [CV](http://www.comp.nus.edu.sg/~huangkw/)
  - Abbasi: holistic evaluation of lexicons vs. ML vs. MLMs vs. LLMs — [ISR](https://pubsonline.informs.org/doi/full/10.1287/isre.2024.1143)
- Human-growth and collaboration framing:
  - Yoo: "scaffolding AI" vs. "vacuum cleaner AI" — [SEDaily](https://en.sedaily.com/news/2026/05/30/ai-without-human-growth-is-meaningless-scholars-warn-at)
  - Siau: AI–human collaboration and trustworthy GenAI disclosure — [Research Statement](https://computing.smu.edu.sg/sites/scis.smu.edu.sg/files/2026-02/klsiau-Research%20Sttm-2026.pdf)
- Privacy and data locality: Islind's data-local LLM pipeline — [arXiv](https://arxiv.org/abs/2603.15939)

### Inferences
**What this panel will likely reward (8)**
1. **Built-in validation.** The tool reports reliability (run-to-run stability; agreement with human coders, e.g., Krippendorff's alpha or kappa) and validity checks (convergent, discriminant, predictive) for any LLM-generated code, score, or label. (Huang, Abbasi, Lindberg)
2. **Honest baselines.** Show the LLM against simpler methods (dictionary/lexicon, embeddings, a fine-tuned small model) and explain when the LLM is actually needed. (Abbasi, Islind)
3. **Reproducibility and auditability by design.** Pinned model versions, logged prompts, seeds, caching, exportable audit trails, and source-traceable claims (no ungrounded citations). (Huang: AIS TRR, DelistBench, FAITH; Lindberg: replicability)
4. **Human-in-the-loop theorizing, not automation.** Inspectable intermediate representations (codes, clusters, axes, embedding spaces) that researchers can adjust. The tool supports "close reading plus distant reading" and leaves the theoretical leap to the human. (Lindberg, Yoo, ISR "partner not driver")
5. **Capability expansion ("scaffolding").** The tool enables research previously infeasible for ordinary IS researchers (e.g., large-scale trace or text analysis with validity guarantees) and has positive spillovers: open source, reusable, composable. (Yoo, generativity)
6. **Responsible-AI features.** A bias/fairness check across groups, a disclosure statement generator for AI use, and clear accountability. (Abbasi fairness and the IEEE Trustworthy and Responsible AI role; Siau disclosure and trust)
7. **Privacy and data governance.** Local or open-weight model options for sensitive data (interviews, health, proprietary), and minimal data egress. (Islind, Yoo/Halo Harbour)
8. **A design-science framing with an IS contribution.** A clear problem, design principles, an evaluation plan, and why the artifact matters for the IS discipline specifically. (Abbasi's "Pathways" editorial; Siau's design-principles work)

**Likely hard questions in a 3-minute Q&A (8)**
1. "Your tool produces a measure. What is its construct validity? Could it just be picking up topic, length, or style?" (Huang, Abbasi)
2. "If I use your output as a regression variable, how big is the measurement error, and does it bias my coefficients?" (Huang)
3. "Run it again tomorrow, or after the vendor updates the model. Do I get the same result? How would a reviewer replicate this?" (Lindberg, Huang)
4. "Did you compare against a dictionary, embeddings, or a fine-tuned small model? Is the LLM necessary, and is it worth the cost?" (Abbasi, Islind)
5. "Where does the human theorizing happen? Does this help me build theory, or does it just automate coding and summarizing?" (Lindberg, Yoo)
6. "Does this make PhD students better researchers, or does it deskill them and homogenize ideas across the field?" (Yoo, Siau)
7. "What happens to sensitive data (interviews, patient or user data)? Can it run locally? What about IRB and consent?" (Islind, Siau)
8. "How do you detect hallucinations or fabricated citations, and who is accountable when the tool is wrong? How should a paper disclose its use?" (Siau, Huang, and the ISR "Janus" framing)

### Gaps
- I found no official hackathon judging rubric. The synthesis is inferred from each panelist's published work, not from stated criteria.
- None of the six has a located public statement specifically on **AI in peer review** or **AI as co-author**. Questions on those topics are inferred from field editorials (section 7), not from the panelists themselves.

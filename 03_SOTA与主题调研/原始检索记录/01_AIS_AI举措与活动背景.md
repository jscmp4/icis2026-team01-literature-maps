# AIS official AI initiatives and policies (2024–2026), plus context for the ICIS 2026 Hackathon and Paper-a-Thon

Research date: 2026-12-11. Confidence key: **High** = I read the primary source (page or PDF text). **Medium** = secondary source or search-engine summary of the primary. **Low** = unverified or inferred from metadata. Newest items come first within each list. Quotes are verbatim, each under about 40 words.

Several of the AIS/ICIS PDFs below are compressed and could not be read through WebFetch. I extracted their text locally with pdftotext. These were the ICIS 2026 author, reviewer and track-chair guides, the AIS GenAI conference policy, the AIS Statement on AI, and the AIS Council agendas. Those items are marked High.

---

## Q1. The ICIS 2026 "AIS AI Review Service" / "AI Reviewer" pilot

### Takeaway
AIS built its own AI review service in-house: an OpenAI API pipeline with RAG over past conference papers. It was piloted at ICIS 2026 as an **opt-in** extra developmental review that sat outside the decision process. Its public owners are Dorothy Leidner (AIS President when the FAQ was written) and Reza Mousavi (AIS Associate VP of AI, UVA). The most detailed public description is in the **ECIS 2027** FAQ, not on an ICIS page. No evaluation data has been published.

### Cited Findings
- **ICIS 2026 official wording (the only description on the ICIS site).** In the Submission FAQ, the answer to "What is AI Reviewer?" reads: "Generates an AI review for your paper to offer additional developmental feedback separate from the review process." **High.** [ICIS 2026 Submission FAQ](https://icis2026.aisconferences.org/submissions/submission-frequently-asked-questions/)
- **Pilot mode and how it was received (ECIS 2027 FAQ).** The service was "piloted at ICIS in 2026 as an opt-in service where it was well received by authors." No numbers back up "well received." **High** for the quote; the reception claim itself is unverified. [ECIS 2027 FAQ: AIS AI Reviewer](https://ecis2027.uni.lu/?p=3171)
- **Stated motivation.** "to manage the reviewing burden on the IS community in light of the growing number of submissions conferences receive." The ECIS Call gives the same reason: "piloted at ICIS 2026 in an opt-in mode to address the heavy workload reviewers face." **High.** [ECIS 2027 FAQ](https://ecis2027.uni.lu/?p=3171); [ECIS 2027 Call for Submissions](https://ecis2027.uni.lu/?p=3130)
- **Technology and vendor.** "an AI review pipeline built on OpenAI's API together with retrieval-augmented generation (RAG)." The FAQ says "state-of-the-art OpenAI model" but names no specific model. AIS says it "tested multiple prompts and review models on prior publications" and picked the prompt that best fit conference review standards. The prompt was "informed by an editorial on what reviewers should look for in papers"; the editorial is not named. **High.** [ECIS 2027 FAQ](https://ecis2027.uni.lu/?p=3171)
- **What it evaluates.** Five dimensions of scholarly contribution: **theory, method, framing, phenomenon, composition**. **High.** [ECIS 2027 FAQ](https://ecis2027.uni.lu/?p=3171); [ECIS 2027 Call](https://ecis2027.uni.lu/?p=3130)
- **No verdicts.** The service "does not make acceptance or rejection recommendations"; it is "specifically trained to provide developmental feedback to authors." **High.** [ECIS 2027 Call](https://ecis2027.uni.lu/?p=3130)
- **Hosting and privacy.** The service "meets all relevant privacy and security requirements and is hosted by AIS." The API provider says content sent through the API is not used for training, but "API data may nevertheless be retained temporarily for up to 30 days for security and abuse monitoring." The FAQ says AIS sets `store=false`. **High.** [ECIS 2027 Call](https://ecis2027.uni.lu/?p=3130); [ECIS 2027 FAQ](https://ecis2027.uni.lu/?p=3171)
- **Training corpus is venue-specific.** "The AIS AI review service to be used for ECIS 2027 submissions is trained exclusively on past ECIS papers." The FAQ describes this as RAG over prior ECIS submissions and ECIS-specific expectations, so "trained" probably means a retrieval corpus rather than fine-tuning. That reading is an inference. **High** for the quote. [ECIS 2027 Call](https://ecis2027.uni.lu/?p=3130)
- **What authors must do.** Make sure references are real, embed no "malicious or prompt-injection content", and keep fonts ideally no smaller than 6 pt, including in figures (presumably so the pipeline can parse the PDF). **High** (paraphrased from the FAQ). [ECIS 2027 FAQ](https://ecis2027.uni.lu/?p=3171)
- **Named owners and contacts.** Dorothy E. Leidner, "President, The Association for Information Systems (AIS)" (UVA), and Reza Mousavi, "Associate Vice President of AI, The Association for Information Systems (AIS)" (Associate Professor, UVA), handle technical questions. Amber Grace Young, "Vice President of C.O.R.E., AIS" (U. Oklahoma), handles AI Reviewer policy. **High.** [ECIS 2027 FAQ](https://ecis2027.uni.lu/?p=3171)
  - *Conflict:* the ICIS 2026 events page names **Jan vom Brocke** as AIS President, **Yulin Fang** as President-Elect and **Leidner** as Immediate Past President. The FAQ's "President" title is therefore probably out of date. **High.** [A Discussion with AIS Presidents](https://icis2026.aisconferences.org/events/a-discussion-with-ais-presidents/)
- **The same team is presenting at ICIS 2026.** PDW "Human-in-the-Loop AI Research: A Hands-on Workshop on Integrating AI into the Research Workflow", Mon Dec 14, 14:00–15:30. Organizers: Ryan Wright, Harry Wang, **Dorothy Leidner, Reza Mousavi**. The description warns: "Hallucinated citations reach submitted manuscripts, AI-generated reviews omit foundational work." A closing panel covers "what AI should not do, including peer review and citation generation without verification." **High.** [ICIS 2026 PDWs](https://icis2026.aisconferences.org/events/professional-development-workshops/)
- **Related ICIS 2026 integrity tooling.** The answer to "Does ICIS use reference checker?" is "Yes. ICIS uses a reference screening system to detect anomalies and AI fabricated references." The vendor is not named. **High.** [ICIS 2026 Submission FAQ](https://icis2026.aisconferences.org/submissions/submission-frequently-asked-questions/)
- **Earlier AIS-adjacent AI-review experiments.** The JAIS 2024 special issue "The Future Impact of AI on Academic Journals and the Editorial Process" (25(1)) includes Ron Weber, "The Other Reviewer: RoboReviewer"; Drori & Te'eni, "Human-in-the-Loop AI Reviewing: Feasibility, Opportunities, and Risks"; Kankanhalli, "Peer Review in the Age of Generative AI"; and Sarker, Susarla, Gopal & Thatcher, "Democratizing Knowledge Creation Through Human-AI Collaboration in Academic Peer Review". **High** (titles). [JAIS 25(1)](https://aisel.aisnet.org/jais/vol25/iss1)
- A search summary says an Emerald edited-volume epilogue describes editors running a "mini-experiment" that gave authors labelled AI-generated reviews, which they were free to use or ignore. This is not AIS. **Medium.** [Emerald epilogue](https://www.emerald.com/books/edited-volume/21256/chapter/109386702/Epilogue-Designing-and-Performing-the-Editorial)

### Inferences
- At ICIS 2026 the AI review was an add-on for authors only ("separate from the review process"). At ECIS 2027 it is promoted to a counted "Reviewer 3", which is a fast institutional escalation within about 6 months.
- The five-dimension rubric (theory, method, framing, phenomenon, composition) is effectively AIS's official definition of a good IS paper for machine review. A hackathon tool that reuses this vocabulary would line up with what AIS leadership has already built.
- AIS has already covered "LLM writes a developmental review" in-house. A hackathon team that rebuilds that core is likely to look redundant. Adjacent gaps are more likely to land, but this is a judgement call: auditing or evaluating the AI reviewer, reference/citation verification, prompt-injection and hidden-text detection, AE-side synthesis, author-side "pre-submission self-check" against the five dimensions, and AI-use disclosure assistants.

### Gaps
- I found no official ICIS 2026 or AIS announcement page, press release or AISWorld post that describes the pilot in detail. Searches included: "AIS AI Review" ICIS 2026; aisnet.org AI reviewer ICIS 2026 opt-in; AISWorld 2026 "AI review" ICIS; Leidner Mousavi "AI reviewer". The only ICIS page with any detail is the one-line Submission FAQ.
- I found no published evaluation, uptake rate, author-satisfaction data, cost figures or model version.
- I did not find which editorial informed the prompt.
- It is unclear whether the ICIS 2026 pilot also used a RAG corpus of past ICIS papers. This is plausible by analogy with ECIS but unverified (**Low**).

---

## Q2. ECIS 2027 makes AI review the default (opt-out); equivalents at AMCIS, PACIS and HICSS

### Takeaway
ECIS 2027 (Luxembourg, May 2027; submissions closed 30 Oct 2026) is the first AIS conference to use the AIS AI reviewer **by default** with opt-out, in a "2+1" model: two human reviews plus the AI. AEs are told to give the AI review less weight. I found no equivalent at AMCIS 2027, PACIS, or HICSS-60.

### Cited Findings
- "ECIS 2027 will leverage the AIS AI review service for the reviewing of Completed Research Papers and Short Research Papers." **High.** [ECIS 2027 Call for Submissions](https://ecis2027.uni.lu/?p=3130)
- "At ECIS 2027, submitting authors will, by default, opt-in to the use of the AI reviewer but retain full freedom to opt out" **High.** [ECIS 2027 Call](https://ecis2027.uni.lu/?p=3130)
- "If authors agree to the use of the AI reviewer, the reviewing process will convert to a 2+1 model … Otherwise, their submission will be reviewed by two human reviewers." "AE and track chair decisions will remain fully human." **High.** [ECIS 2027 Call](https://ecis2027.uni.lu/?p=3130)
- **The key line, confirmed at this URL:** "AEs will be instructed to weigh the AI feedback less heavily than human-generated reviews in paper acceptance decisions." **High.** [ECIS 2027 FAQ: AIS AI Reviewer](https://ecis2027.uni.lu/?p=3171)
- Surrounding policy text in the FAQ:
  - The service is "an optional AI-generated review as an opt-out feedback service" for Completed and Short Research Papers.
  - "only two human reviewers will be recruited for each submission," and each human reviewer must ensure the review "is not colored by any AI input."
  - Authors who opt out "will receive 2 human peer reviews."
  - AI feedback "may sometimes be incomplete, inaccurate, or less nuanced than expert human review."
  - "Acceptance decisions remain the responsibility of the human decision makers in the ECIS review process."
  
  **High** (quotes taken from the FAQ via fetch and search snippets). [ECIS 2027 FAQ](https://ecis2027.uni.lu/?p=3171)
- ECIS 2027 Program Co-Chairs: Leona Chandra Kruse, Jan Recker, Amber Grace Young. The menu also has an "AE and Reviewer Guidelines" page on responsible use of AI in peer review, which I did not retrieve. **High** (names); the guidelines content is a gap. [ECIS 2027 FAQ](https://ecis2027.uni.lu/?p=3171); [ECIS 2027 Call](https://ecis2027.uni.lu/?p=3130)
- **ECIS 2027 author rules on GenAI.** "While authors may use Generative AI (e.g., ChatGPT) for certain aspects of their work, the submissions must represent the authors' intellectual contributions." "Authors will need to disclose the use of Generative AI for any aspect of the work." There is a mandatory PCS Yes/No declaration. **High.** [ECIS 2027 Call](https://ecis2027.uni.lu/?p=3130)
- **Dates.** Paper submissions were due "30 October 2026, 11:59pm CET"; workshops are on 23 May 2027. **High.** [ECIS 2027 Call](https://ecis2027.uni.lu/?p=3130)
- **AMCIS 2027** (São Paulo, July 26–30, 2027 according to a mini-track call): I found no statement about an AI reviewer. **Medium/negative.** [search; no official AMCIS 2027 CFP retrieved]
- **AMCIS 2026** had a panel, "Artificial Intelligence (AI) in IS Research: Disrupting Journals, Conferences, and Peer Review". Panelists: Rich Klein, Lakshmi Iyer, Daniel Chen, Robert Crossler, Suprateek Sarker, Han Zhang. The abstract warns of "automated reviews that mimic but do not replicate critical scholarly judgment." **High.** [AMCIS 2026 Panel 5](https://aisel.aisnet.org/amcis2026/panels/panels/5/)
- **PACIS 2027 / HICSS-60 (Jan 5–8, 2027):** no AI-review policy found. **Negative result.**
- **Outside AIS, for context:** an AAAI-26 AI Review Pilot paper exists ([arXiv 2604.13940](https://arxiv.org/pdf/2604.13940)), and ICML and ICLR 2027 publish LLM and reviewer-AI policies ([ICML 2027 LLM Policy](https://icml.cc/Conferences/2027/LLM-Policy), [ICLR 2027 AI Policy for Reviewers](https://iclr.cc/Conferences/2027/AIPolicyForReviewers)). **Medium** (titles and URLs from search only, not read).

### Inferences
- The AIS sequence is ICIS 2026 opt-in pilot, then ECIS 2027 opt-out default, then probably AMCIS/ICIS 2027 (speculative). The community is debating this in real time, which makes "evaluation/validation of AI reviews" and "human–AI review governance" timely hackathon angles.
- "Weigh the AI feedback less heavily" shows AIS is hedging. Tools that calibrate AI-review trust, surface disagreement between AI and human reviews, or audit AI reviews for omissions would speak directly to that concern. The Leidner/Mousavi PDW flags "AI-generated reviews omit foundational work."

### Gaps
- I did not read the ECIS 2027 "AE and Reviewer Guidelines" page; the menu says it covers responsible AI in peer review.
- I found no AMCIS 2027 or ICIS 2027 call text on AI review. Searches: AMCIS 2027 call AI reviewer opt-out; PACIS 2027 OR HICSS 2027 "AI review".
- No public opt-out statistics for ECIS 2027.

---

## Q3. AIS-level and journal-level policy on GenAI use by authors and reviewers, and 2024–2026 editorials

### Takeaway
AIS now has three layers of policy:
1. The **AIS Statement on the Use of AI in Research, Version 1 (14 May 2026)**: seven principles plus a disclosure table. It is explicitly pro-responsible-use and says disclosure alone should not lead to desk rejection.
2. The **AIS conference policy on the use of generative AI (rev. 17 Feb 2026)**, which ICIS 2026 enforces through PCS declarations. Reviewers must not upload submissions to GenAI tools.
3. Journal-specific rules. MISQE has an explicit policy; I could not retrieve the MISQ main policy.

Editorials have shifted from 2024 "what will AI do to journals" pieces (JAIS SI) to 2025–2026 "how to write and theorize responsibly with GenAI" guidance (ISR, ISJ, JAIS, CAIS).

### Cited Findings — AIS association level
- **AIS Statement on the Use of AI in Research, Version 1 (May 14, 2026).** It is linked from the AIS Policies page as "AI Principles and Guidelines" and states: "This document will be updated quarterly." **High.** [AIS Statement PDF](https://aisnet.org/wp-content/uploads/2026/05/AISStatement2026v1b.pdf); [AIS Policies and Guidelines](https://aisnet.org/?p=4962)
  - It lists as acceptable uses: "using AI to brainstorm ideas, to discuss perspectives on a theory, to get feedback on research design, and to improve the quality of writing."
  - Irresponsible uses include "incorporating references used by an AI without reading the papers or even confirming their existence." **High.**
  - **P2:** scholars "should not be penalized for so doing; however, scholars must retain intellectual ownership of their scholarship and assume accountability." **High.**
  - **P3:** "AI should only be utilized in research activities where the authors possess the requisite expertise necessary to independently verify and defend the results." **High.**
  - **P5:** where AI generated original composition, authors "need to disclose upon submission of the paper the specific AI and representative prompts" and the sections composed by AI. **High.**
  - **P6:** "AI should never be the sole contributor to the originality of insight and knowledge in a paper. Substantive human intellectual contribution is required." **High.**
  - **P7:** papers "should not be desk rejected based solely on the disclosure of AI use." There are three exceptions: obvious lack of composition or verification (e.g., "many fabricated references"), undisclosed AI use, and no original human content. **High.**
  - **Table 1** maps research activities across Conceptualization, Investigation, Composition and Dissemination to "General Disclosure" (AI used, no prompts) versus "Specific Disclosure" (AI plus representative prompts plus how output was checked). Examples in the specific column include "Using AI to produce synthetic data" and having "AI identify research gaps and insights". **High.**
  - The statement itself says AIS leadership used "ChatGPT5.3" to refine it. **High.**
  - Background: "An AI-for-AIS task force was established and has been working on providing guidance to the association." **High.** [AIS Policies and Guidelines](https://aisnet.org/?p=4962)
- **AIS conference policy on the use of generative AI ("Revised February 17, 2026").** This is the PDF ICIS 2026 links to. **High.** [ICIS-2026-AIS-Generative-AI-Policy.pdf](https://icis2026.aisconferences.org/wp-content/uploads/2026/02/ICIS-2026-AIS-Generative-AI-Policy.pdf)
  - **Authors:** "may use generative AI (e.g., ChatGPT) for tasks like literature mapping, text mining, and editing, but submissions must reflect their intellectual contributions." Authors must disclose and justify use in PCS, and accepted papers need an AI-use footnote in the camera-ready version. "Under no circumstances can an AI tool be credited as an author." Violations include a paper "substantially written by ChatGPT" or "evidence of AI fabricated text/references." **High.**
  - **Reviewers:** "You must not upload any portion of author submissions into generative AI tools. Generative AI tools may be used for refining reviews but should not be used for initial drafts of reviews." Reviewers disclose and justify use in PCS; violating reviews are withdrawn and referred to AIS research-conduct procedures. **High.**
  - **Naming is inconsistent.** The ICIS FAQ says "AI Usage Policy for AIS Conferences" and the guides say "AI Usage Guidelines for AIS Conferences". These appear to be the same document. **High** (for the inconsistency).
- **ICIS 2026 implementation.**
  - The Author Guide ("Revised April 21, 2026") requires the contact author to answer "We have used Generative AI to assist in some aspects of conducting our research or writing the paper." with a "Usage Explanation". The GenAI statement "will be included in the published version of the paper." Violations "risk withdrawal from the conference and may be referred to the AIS Research Conduct Committee." **High.** [ICIS 2026 Author Guide PDF](https://icis2026.aisconferences.org/final-icis-2026_-author-guide-v2-docx-1/)
  - The Reviewer Guide ("Last updated 28-Jan-2026") says GenAI "may be used for refining reviews but should not be used to write your review", and that a reviewer's feedback "cannot be delegated to an AI tool." **High.** [ICIS 2026 Reviewer Guide PDF](https://icis2026.aisconferences.org/final-icis-2026_-reviewer-guide-docx/)
  - The Track Chair Guide has an "AI Usage Policy - Authors & Reviewers" section that links to the policy PDF. **High.** [ICIS 2026 TC Guide PDF](https://icis2026.aisconferences.org/final-icis-2026_-tc-guide-docx/)
- **Related AIS integrity documents** (dates inferred from upload paths, so **Low** for dates): AIS RCC Guidelines for Journal Editors and Conference Program Chairs (~Apr 2026); Policy 5.4.3 Scholarly Misconduct; Policy on Conference and Journal Publication; Council discussion point on COI in Research (~Aug 2026); the AIS Research Code of Conduct. **High** that they are listed. [AIS Policies and Guidelines](https://aisnet.org/?p=4962)

### Cited Findings — journals (AIS and INFORMS)
- **MISQ Executive** (AIS). "All authors must be humans." "All reviewers must be humans." Reviewers must declare GenAI use for "drafting, composing, summarizing, editing, evaluating, analyzing, or making suggestions to improve the manuscript." Unacceptable reviewer use is escalated to the EIC. The policy is undated. **High.** [MISQE publication ethics](https://aisel.aisnet.org/misqe/publication_ethics.html)
- **MIS Quarterly (main).** I could not retrieve the policy: misq.umn.edu returned 403. **Gap.**
- **JAIS.**
  - **2026:** Kane & Tarafdar, "Writing an 'A' Paper in the Age of GenAI: A Guide to Responsible Augmentation", JAIS 27(4), pp. 831–845. **High** (bibliographic; abstract not retrieved). [JAIS 27(4)/8](https://aisel.aisnet.org/jais/vol27/iss4/8)
  - **2025:** Jung & Winter, "Policy for Sociotechnical Gen AI Assessment: Leveraging End Users", a JAIS 26(2) editorial. **Medium.** [JAIS 26(2)](https://aisel.aisnet.org/jais/vol26/iss2)
  - **2024 Special Issue** "The Future Impact of AI on Academic Journals and the Editorial Process" (25(1)), with 15 editorials. Among them are **Youngjin Yoo (hackathon judge)**, "Evolving Epistemic Infrastructure: The Role of Scientific Journals in the Age of Generative AI"; Alavi, Leidner & Mousavi, "A Knowledge Management Perspective of Generative AI"; Shmueli & Ray, "Reimagining the Journal Editorial Process: An AI-Augmented Versus an AI-Driven Future"; Gregor, "Responsible AI and Journal Publishing"; Ngwenyama & Rowe on AI-assisted literature reviews; and Avital on decentralizing journals. **High.** [JAIS 25(1)](https://aisel.aisnet.org/jais/vol25/iss1)
  - **Yoo 2024**: "I foresee a future where scientific journals extend beyond their traditional gatekeeping roles." He also "call[s] for scholars—as authors, reviewers, and mentors—to utilize these technologies". His key ideas are GenAI enabling knowledge "long jumps", decentralization, and "deferred and temporary binding". **High.** [JAIS 25(1)/4](https://aisel.aisnet.org/jais/vol25/iss1/4)
  - I did not find JAIS's own author/reviewer AI policy page. **Gap.**
- **CAIS (2026, vol. 58).** Marabelli, Davison, Gatti, Srivastava & Tarafdar, "Use of Generative AI in Scholarly Research: Challenges and Opportunities". This is a report on an October 2025 panel of editors and publishers, including ISJ and JAIS editors. It flags "scholarly deskilling" and notes that "GAI is in constant flux, and this is a challenge for publisher and journal policies." **High.** [CAIS 58/36](https://aisel.aisnet.org/cais/vol58/iss1/36)
- **ISR (INFORMS).** Gopal, Li, Riemer, Sarker, Singh, Susarla, Bichler & Thatcher, "Inventing with Machines: Generative AI and the Evolving Landscape of IS Research", ISR 36(4):1949–1967 (2025). It proposes a three-level usage model and the principle "AI as research partner and not research driver." **Medium** (pubsonline returned 403; details from researchr/CU Boulder listings and search summary). [ISR editorial](https://pubsonline.informs.org/doi/abs/10.1287/isre.2025.editorial.v36.n4); [researchr](https://researchr.org/publication/GopalLRSSSBT25)
- **ISJ (Wiley).**
  - Riemer, Peter, Schwabe, Chatterjee, Adam & Davison, "Generative AI Is Neither Just Another IT Artefact nor a Colleague: Methodological Guidance for IS Scholarship", ISJ 36(2), online 25 Dec 2025. **Medium.** [CityU record](https://scholars.cityu.edu.hk/en/publications/generative-ai-is-neither-just-another-it-artefact-nor-a-colleague/)
  - Davison et al. (2024), "The ethics of using generative AI for qualitative data analysis", ISJ 34(5). **Medium.** [CityU record](https://scholars.cityu.edu.hk/en/publications/the-ethics-of-using-generative-ai-for-qualitative-data-analysis/)
  - A secondary excerpt claims ISJ guidelines say authors "must not use GAI for any intellectual task". **Low**: unverified, and the source editorial was not identified.
- **Management Science (INFORMS, IS-adjacent).** Bhargava, Bana, Zhang, Brandimarte, Choudhary, Li, Loupos & Zantedeschi, "Fighting Fire with Fire: Infusing Artificial Intelligence into Peer Review to Sustain Quality Scholarship" (2026, DOI 10.1287/mnsc.2026.00184). **Medium.** [UC Davis blog](https://gsm.ucdavis.edu/blog/fighting-fire-fire-how-ai-can-help-sustain-future-peer-review)
- **Senior-scholar commentary, not an official AIS statement.** "Exploring Generative AI's Impact on Research: Perspectives from Senior Scholars in MIS" (ACM TMIS 2025) comes from a 2024 MIS Academic Leadership Conference panel. It argues AI should support, not substitute for, human intellectual contribution. **Medium.** [U Arizona record](https://experts.arizona.edu/en/publications/exploring-generative-ais-impact-on-research-perspectives-from-sen/)

### Inferences
- The AIS line is: "Use AI, disclose it with graded detail, keep human intellectual ownership, never fabricate references, and reviewers must not feed manuscripts to GenAI." At the same time AIS itself runs a GenAI reviewer through its own hosted API pipeline. The implicit distinction is between AIS-sanctioned, privacy-controlled AI and individual reviewers' ad hoc use.
- Table 1's "general vs specific disclosure" taxonomy and P5 ("representative prompts") create a concrete compliance burden for authors. An AI-use logging and disclosure-statement generator mapped to Table 1 is a well-aligned, low-controversy hackathon tool (inference).
- Fabricated or unverifiable references come up again and again: in the AIS Statement, the conference policy, the ICIS reference screening, the ECIS FAQ and the Leidner/Mousavi PDW. This is the most consistently stated pain point.

### Gaps
- MISQ main-journal AI policy (misq.umn.edu 403); JAIS, CAIS, EJIS (Taylor & Francis) and JMIS (Taylor & Francis) author/reviewer AI policy pages were not retrieved. These are probably publisher-level policies, but unverified.
- I did not retrieve the abstract or full text of Kane & Tarafdar (JAIS 2026) or the ISR "Inventing with Machines" editorial.
- I found no MISQ "Editor's Comments" on AI in 2025–2026 (not searched exhaustively, because the site was blocked).

---

## Q4. ICIS 2026 Paper-a-Thon: what it is, rules, relation to the hackathon, and history

### Takeaway
The Paper-a-Thon is a long-running (since ICIS 2017) two-day "paper hackathon". Self-organized teams of up to five, with mentors, produce an extended abstract and a 5-minute pitch to an editor panel. Up to three teams win a research-in-progress acceptance and an ICIS slot. In 2026 it runs **on exactly the same days as the first-ever Hackathon (Dec 12–13)**, so the two are parallel "build" formats: papers versus AI tools. Recent finalists have been dominated by AI topics.

### Cited Findings
- **ICIS 2026 format.** A "paper hackathon" to form collaborations, develop ideas and speed review for the most promising projects. Application deadline: Sept 13, 2026. Workshop: Sat Dec 12 (kickoff 13:00) to Sun Dec 13 (pitches 14:00–17:00). Finalists present Wed Dec 16. "There are no restrictions on who can apply to the Paper-a-Thon except the commitment to attending." Teams are self-organized with a maximum of 5 members plus mentors, and work overnight (the room stays open) on an extended abstract plus a pitch. Up to 3 finalists get a research-in-progress acceptance in the proceedings. **High.** [ICIS 2026 Paper-a-Thon](https://icis2026.aisconferences.org/events/paper-a-thon-2/)
- **2026 people.** Co-chairs: Olivia Benfeldt, Mala Kaul, Julian Marx, Lauri Wessel. The editor/senior-scholar panel: Michael Barrett, KD Joshi, Jella Pfeiffer, Suprateek Sarker, Daniel Schlagwein, Olgerta Tona, Heng Xu. There are 12 mentors (not listed here). **High.** [ICIS 2026 Paper-a-Thon](https://icis2026.aisconferences.org/events/paper-a-thon-2/)
- **Relation to the hackathon.** The Paper-a-Thon page does not explain any link. The hackathon page mentions the Paper-a-Thon in its text but does not hyperlink it. The hackathon page names no sponsors, compute credits or provided APIs, mentions "existing open-source tools, agentic systems, and natural language 'vibe coding'", and has a $30 hackathon-only fee. Judge affiliations on the hackathon page: Notre Dame (Abbasi), Singapore Management University (Siau), LSE (Yoo). **High.** [ICIS 2026 Hackathon](https://icis2026.aisconferences.org/events/hackathon/)
- **History.** "piloted at ICIS 2017 and repeated at each ICIS since." Teams pitch to journal editors, and some papers may be fast-tracked at a top journal. **High.** [ICIS 2023 Paper-a-Thon (AISeL)](https://aisel.aisnet.org/icis2023/paperthon)
- **ICIS 2025 (Nashville).**
  - Co-chairs: Atreyi Kankanhalli, Jan Recker, Suprateek Sarker. Editor judges: Han Zhang (I&M), Kieran Conboy (EJIS), Wendy Currie (JIT), Iris Junglas (MISQE). Theme: "All topics, methods, and approaches are welcome." **High.** [ICIS 2025 Paper-a-Thon](https://icis2025.aisconferences.org/events/paper-a-thon/)
  - Presented papers (the finalists; AISeL does not label "winners"), 3 of 4 on AI: "Competitive Spillovers from AI Version Updates: Evidence from AI Platform App Reviews"; "Faster, But Not Smarter? How AI Code Assistants Reshape Learning for Software Developers"; "Security-Compliance and Accountability: How AI Coding Interface Cues Shape Developers' Security Verification"; "When Tuning Out Helps: Rethinking Habituation's Dual Role in Short-Video Warning Design". **High.** [AISeL ICIS 2025 Paper-a-Thon](https://aisel.aisnet.org/icis2025/paperathon)
- **ICIS 2024 (Bangkok).** Presented papers, 2 of 4 clearly AI: "Seeing Isn't Believing: AI Disclosure Labels and Sharing Behavior in the Era of Deepfakes"; "Detecting Bot-based Abuse and its Impacts on Open-Source Platforms"; "Should I Delegate? An Attribution Theory Perspective on How People Respond to LLM Hallucinations…"; "Unveiling Pathways of Social Media Use for Social and Environmental Sustainability Mindfulness". **High.** [AISeL ICIS 2024 Paper-a-Thon](https://aisel.aisnet.org/icis2024/paperathon)
- **ICIS 2023 (Hyderabad).** Co-chairs: Feng Juan, Ramiro Montealegre, Felix Ter Chian Tan, Manuel Wiesche. Finalists: "From Hand-On to Hand-Off: Upskilling Care Work in the Case of Virtual Nursing"; "Personalized Content Moderation and Emergent Outcomes" (incl. Necdet Gürkan, **Stevens**); "Play it Forward – Transforming Consumption into Generosity". **High.** [AISeL ICIS 2023 Paper-a-Thon](https://aisel.aisnet.org/icis2023/paperthon)
- In the inaugural 2017 event, three teams won, one including James Gaskin. **Medium.** [BYU ISNews](https://isnews.byu.edu/tag/paper-a-thon)

### Inferences
- A PhD student cannot realistically do both events because the schedules fully overlap.
- Paper-a-Thon outputs have shifted toward GenAI and AI-coding topics (2024: 2/4; 2025: 3/4), so "AI-for-research" is mainstream content. The hackathon is AIS's first attempt to reward tool-building rather than papers about AI.
- Heng Xu sits on the Paper-a-Thon panel and co-organizes the "Autonomous Scholarship" PDW, a full AI-generated research cycle. Suprateek Sarker appears in the 2025 Paper-a-Thon chairs, on the 2026 Paper-a-Thon panel, on the AMCIS 2026 AI-in-peer-review panel, in the ISR "Inventing with Machines" editorial and in JAIS 2024. These people care a lot about AI and peer review.

### Gaps
- AISeL does not label explicit "winners" (as opposed to presented finalists) for 2023–2025. I did not retrieve the ICIS 2024 co-chairs.
- No official statement explains why the Hackathon and Paper-a-Thon were co-scheduled, or whether outputs can cross over.

---

## Q5. ICIS 2026 program items on AI for research, AI in peer review, AI-generated papers and research integrity

### Takeaway
AI is everywhere in the ICIS 2026 program. It includes all four PDWs, the main keynote, 15 of 25 table talks, a Doctoral Student Corner keynote on GenAI scholarly values, and a governance panel on how AI changes knowledge evaluation. The research-process items show AIS leadership (Leidner/Mousavi) on human-in-the-loop AI research, and other senior scholars running a fully AI-led "autonomous scholarship" experiment.

### Cited Findings
- **Conference theme**: "Digital Collaboration and Coexistence". **High.** [ICIS 2026 CFP](https://icis2026.aisconferences.org/submissions/call-for-papers/)
- **Keynote** (Mon Dec 14, 10:45–12:30): Gero Decker (SAP Signavio), "AI, Arts and Academia in the Age of Transition", on how AI changes the meaning of "originality". Moderated by Elena Parmiggiani. **High.** [Keynote](https://icis2026.aisconferences.org/events/keynote-session/)
- **PDWs** (all AI). **High.** [ICIS 2026 PDWs](https://icis2026.aisconferences.org/events/professional-development-workshops/)
  1. "Human-in-the-Loop AI Research" (Mon Dec 14, 14:00–15:30; Wright, Wang, Leidner, Mousavi). It presents a five-step HITL model, a hands-on local research setup, AI-assisted versus traditional literature search, and AI critique of drafts. It names tools: "Consensus, Elicit, NotebookLM, and code-aware large language model (LLM) assistants".
  2. "Autonomous Scholarship: An AI-led Research Experience" (Mon Dec 14, 16:30–18:00; Bichler, Heng Xu, Nan Zhang, Tobias Zimmermann). "Generative AI tools are used to create the call for papers, conduct research, produce submissions, and review manuscripts". Teams present AI-generated papers. It aims at "implications for authorship, novelty, quality, legitimacy, peer review, and governance".
  3. "Generative AI and Computational Theory Construction" (Tue Dec 15, 14:00–15:30; Drechsler, Grisold).
  4. "Computational Design in the Age of Generative AI" (Tue Dec 15, 16:00–17:30; organizer Kezia Oketch; panel includes **Ahmed Abbasi** (judge), Xiao Fang, Wolfgang Maaß, Jingjing Zhang, Gemza Ademaj).
- **Panels.** **High.** [ICIS 2026 Panels](https://icis2026.aisconferences.org/events/panels/)
  - "Governance in the IS Research Community: Quo Vadis?" (Wed Dec 16, 11:00–12:30; Avital, Ågerfalk, Hsu, Karahanna, Levina, Te'eni). It covers how AI changes how IS knowledge is "produced, evaluated, and shared". One debate asks whether to "bring industry, government, and AI systems into its core processes".
  - "Reconstituting Organizations in the Age of Agentic AI…" (Mon Dec 14, 08:30).
  - "AI in Healthcare…" (Tue Dec 15, 16:00).
  - The page lists the Outer Space panel as "Tuesday, October 15", which is apparently an error.
- **Doctoral Student Corner**: "Keynote on Scholarly Values in the Use of GenAI" by Monideepa Tarafdar (Tue Dec 15, 09:45–10:30), on "scholarly values that should guide the use of generative AI in research." Also Faculty Roundtables (Mon Dec 14, 15:30) with Benlian, Berente, Elbanna, Henfridsson, Hsu, Kallinikos, Wessel, Zaza. **High.** [Doctoral Student Corner](https://icis2026.aisconferences.org/events/doctoral-student-corner/)
- **Table Talks** (15 of 25 AI-related). Directly research-process-relevant ones:
  - "When Is It Still My Work? Authorship, Disclosure and Accountability with Generative AI" (Phong Trang, Mon 10:00)
  - "Death or Rebirth? Imagining Plausible Futures for a Post-GenAI IS Community" (Alexander Herwix, Mon 15:30)
  - "Who Is Doing the Research? Generative and Agentic AI in Qualitative Inquiry" (Akhlaghpour, Faik, Tue 09:45)
  - "Beyond the Traditional Coder? Who Gets to Build in the Age of Vibe Coding?" (Elshan, Thuis, Mon 15:30)
  
  **High.** [Table Talks](https://icis2026.aisconferences.org/events/table-talks-at-icis/)
- **"A Discussion with AIS Presidents"** (Tue Dec 15, 14:00–15:30): vom Brocke (President), Yulin Fang (President-Elect), Leidner (Immediate Past President). It is an open Q&A, and topic suggestions were due **Dec 11**. **High.** [AIS Presidents](https://icis2026.aisconferences.org/events/a-discussion-with-ais-presidents/)
- **SIG AI 11th Pre-ICIS Workshop**, Sun Dec 13 (the same day as hackathon day 2), covering AI, GenAI and agents. **High.** [SIG AI ICIS 2026](https://communities.aisnet.org/sigaithrive/icis/icis2026)
- **Example accepted paper on AI for research:** Laval, Ossard & Fournier, "What Management Scholarship Brings to the IS Debate on AI-Augmented Literature Reviews" (ICIS 2026 short paper, research-methods track). It proposes four principles for what to delegate to AI: strategic inefficiency, reflective agency, instrumental triangulation, criteria-centric evaluation. **High.** [AISeL](https://aisel.aisnet.org/icis2026/res_methods/res_methods/16/)

### Inferences
- The program frames AI-for-research along a spectrum: from human-in-the-loop augmentation (the AIS leadership PDW) to fully autonomous AI scholarship (the Bichler/Xu PDW). Hackathon judges will probably value tools that make **human verification, accountability and disclosure easier** rather than tools that replace scholars. That fits AIS Statement P2, P3 and P6 and the ISR "partner not driver" line.
- The keynote's "originality" theme and Tarafdar's "scholarly values" keynote suggest that originality and provenance tooling would resonate, for example tools that show which ideas are human versus AI.

### Gaps
- The dynamic full schedule (https://icis2026.aisconferences.org/schedule-program/) was not parsed. Individual paper sessions on AI-in-research may exist beyond what is listed here.
- Senior Scholar Slam, Junior Faculty Consortium and Doctoral Consortium pages were not checked for AI content.

---

## Q6. Other AIS initiatives: governance, roles, eLibrary and statements

### Takeaway
AI in research and reviewing has been a standing AIS Council agenda item since at least December 2025. AIS created an "AI for AIS" task force and an **Associate Vice President of AI** role (Reza Mousavi). The VP of C.O.R.E. (Amber Grace Young) owns AI-reviewer policy. I found no AIS eLibrary AI features and no formal AIS Senior Scholars statement on AI.

### Cited Findings
- **AIS Council, 12–13 Dec 2025.**
  - Item 38: "AI for AIS Task Force" (D. Leidner, A. Burton-Jones, Matt Nelson; 45 min).
  - Item 39: "WITS Discussion" with guest **Ahmed Abbasi** (hackathon judge).
  - Item 31: a COI Task Force discussion with Brian Fitzgerald (AVP Ethics), Sudha Ram and Alan Dennis.
  
  **High.** [Dec 2025 Council agenda PDF](https://aisnet.org/wp-content/uploads/2026/08/2025_Dec_Agenda_Public.pdf)
- **AIS Council, 25 Mar 2026.**
  - Item 15: "AI in research & reviewing" (D. Leidner, 15 min).
  - Item 13: "Conflict of Interests Risks in Research" (A. Burton-Jones).
  - Item 14: "Blockvote: VP CORE bylaws wording changes".
  
  **High.** [Mar 2026 Council agenda PDF](https://aisnet.org/wp-content/uploads/2026/08/2026_March_Agenda_Public.pdf)
- **AI-for-AIS task force.** It "was established and has been working on providing guidance to the association." Membership is not listed. **High.** [AIS Policies and Guidelines](https://aisnet.org/?p=4962)
- **Roles.** Reza Mousavi is AIS "Associate Vice President of AI" and Amber Grace Young is "Vice President of C.O.R.E." **High** (per the ECIS FAQ). [ECIS 2027 FAQ](https://ecis2027.uni.lu/?p=3171)
- **AIS eLibrary AI features**: not found. Searches for AIS eLibrary AI search assistant 2026 returned only unrelated university library tools.
- **AIS Senior Scholars statement on AI (2024–2026)**: not found. The closest item is the ACM TMIS senior-scholar commentary in Q3, which is not AIS-official.

### Inferences
- Leidner drove the AI agenda while President (Council items Dec 2025 and Mar 2026, the AIS Statement in May 2026, the AI reviewer). With vom Brocke now President, the AI reviewer and statement are institutionalized: the statement is quarterly-updated and the AI reviewer is the ECIS default. The Presidents' Q&A on Dec 15 is a direct venue to ask about the AI reviewer's evaluation.
- Judge Ahmed Abbasi has direct AIS-leadership touchpoints: the Dec 2025 Council guest slot and the ICIS 2026 GenAI computational-design PDW. Judge Youngjin Yoo has a public stance (JAIS 2024) favouring GenAI-enabled, decentralized knowledge infrastructure beyond gatekeeping. Judge Siau Keng Leng's AI-in-research views were not researched here.

### Gaps
- AI-for-AIS task force membership and outputs beyond the Statement are unknown.
- I found no AIS-wide "Responsible AI in research" task force by that exact name. The functional equivalent is the "AI-for-AIS task force" together with the C.O.R.E. VP.
- Council minutes, as opposed to agendas, were not found, so the content of the "AI in research & reviewing" discussion is unknown.
- Searches that returned nothing relevant: "AI Usage Policy for AIS Conferences" (only the aisnet policy page); AIS Senior Scholars statement generative AI; AIS eLibrary AI search assistant; Reza Mousavi AIS Vice President AI reviewer (no AIS hit beyond the ECIS FAQ).

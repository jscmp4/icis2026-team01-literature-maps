## Round 2: the coordinator's (Claude's) analysis, for you to critique

### Extra facts gathered since round 1

- The closest precedent found is the AI for Meta-Science Hackathon (Stockholm, Nov 10–17, 2026, linked to the NeurIPS 2026 AI for Meta-Science workshop). Its three challenges were: an ideation stress-test tool; a provenance-preserving AI research notebook; and a claim-to-evidence linker. Results (out of 100):
  1. "Onus" (91.33): checks each claim in a paper against its evidence and code, with five verdicts (supported, overstated, untraced, contradicted, not checkable); reviewers can click through to the evidence. It reported its own small evaluation: 70–75% of planted errors caught, and precision of 67% against the baseline's 89%.
  2. "The Model Proposes, Code Checks" (90.67): an LLM proposes claim–evidence links and deterministic code verifies them.
  3. "Provenance Notebook" (90.00).
  Judging was blind, five criteria at 20 points each: Problem Fit & Impact, Quality & Reliability, Working Prototype, Innovation, Usability & Potential.
- At a 2025 multi-agent hackathon (OpenAgents), several generic "AI research assistant" projects (an anti-fabrication literature-review agent, an ideas agent, a mock defense panel) received only participation-level awards.
- The participant's own review material, at an abstracted level: across 4 humans and the AI review, the alternative explanation the AE called most important was raised by every one of them. A specific theoretical mechanism (no social stakes for agents: reputation, belonging, the social cost of breaking norms) came only from the human AE and one human reviewer, and it became the backbone of the revised Discussion. The AI review pointed in a nearby direction ("which assumptions from human community theory fail") but did not name the mechanism. Only the AI review flagged repetitive prose and "lean into the short-paper identity." Each human reviewer had a visible lens: one on methods and robustness, one on framing and theory, the AE on synthesis and prioritization. The participant had already built a manual "who raised what" table across all six reviews.

### Directions the coordinator proposed

- **A. Review-lens map (lens diversity).** Argument: the problem is not only volume but convergence. AI-written reviews show less topical diversity, so if reviewers increasingly lean on similar AI, a field's evaluative judgment may homogenize (this is the coordinator's extrapolation, not the editorial's finding). The tool takes a paper and its reviews and maps which lens each review uses (for example AIS's five dimensions), which lenses no one covered, and which review is generic (would fit any paper). For editors it suggests a reviewer who would cover the missing lens, inferred from their public papers. Demo: the participant's 5 human reviews plus 1 AI review of the same study; the manual table serves as ground truth; OpenReview public reviews can be used for scale. Risk: validity of the lens labels.
- **B. Transparent, person-owned "lens card"** (the participant's digital twin, reframed). An explicit, editable summary of what a scholar values, built from their public papers (and their own past reviews only if they choose, processed locally). Uses: editors matching reviewers; reviewers self-checking ("did I cover what I usually care about?"); authors anticipating reviewer questions. It never writes reviews. Demo: generate cards for teammates live and let them judge accuracy. Risk: profiling real people (consent, governance).
- **C. Verifiable submission ("CI checks for papers").** Argument: AI moved cost from writing to evaluating; shift verification back to authors. A submission carries a machine-checkable claims ledger (each key claim linked to a table, figure, number or citation, with citations verified to exist), and it does not enter review until the checks pass. Note that Onus already does claim–evidence checking.
- **D. R&R checker.** For each reviewer comment: the author's claimed response, the matching text in the revised manuscript, and a status. The participant's reaction: "just a small utility, not innovative enough."
- **The coordinator's current pick:** A, plus the reviewer-recommendation part of B.

### What I want from you now

1. Critique the coordinator's analysis: factual errors, weak arguments, blind spots, and anything that judges would see through.
2. Critique the other model's round-1 ideas (pasted below): what is stronger or weaker than the coordinator's directions?
3. Give your final recommendation for what this participant should pitch on Day 1, with the strongest argument against it.
4. Draft the participant's 45-second idea pitch (in English) for the recruiting session, aimed at attracting at least one teammate who has served as an AE or editor.

Answer in Simplified Chinese except the pitch. About 1,000 words at most.

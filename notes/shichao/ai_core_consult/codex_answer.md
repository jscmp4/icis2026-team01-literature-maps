The worry is partly right. The product already uses AI for decomposition and semantic retrieval, but the mock risks looking like a polished visualization of search results. The stronger question is **whether AI helps a researcher make a better, inspectable decision**—not how many times you call an LLM. More calls can add latency and confident errors without improving the decision.

I could read `QUESTION.md`, but the available file viewer did not open the other three files. The advice below therefore relies on the descriptions in the question; I cannot assess details that appear only in those files.

Based on the judges’ stated interests, expect challenges like these:

- **Abbasi:** “What does the model add over keyword and embedding baselines? Are the aspect matches valid and reproducible? Does coverage differ across scholar groups or fields?”
- **Siau:** “A chair may mistake a bibliographic suggestion for an endorsement. Who can challenge it, and how are missing or incorrect conflict data handled?”
- **Yoo:** “Does this expand the researcher’s view of possible collaborators, or reproduce familiar networks? Can the user discover an unexpected connection and exercise judgment?”

The map’s proximity, career bands and “inner circles” are especially vulnerable to overinterpretation. A coauthor graph is incomplete; proximity is not a validated measure of social closeness; publication history cannot establish willingness, availability or reviewer suitability.

**Four model features worth considering**

Effort estimates are approximate person-hours, assuming the basic retrieval pipeline and UI are already functional.

1. **Evidence-grounded aspect adjudication — 4–7 hours.** For a small retrieved candidate pool, have the model compare each paper’s title and abstract against each editable aspect and return *supports / uncertain / does not support*, with a short supporting excerpt and paper ID. Aggregate only supported matches into author coverage; show the verdict and excerpt beside each aspect in the detail panel. An LLM can assess contextual relationships that similarity alone does not explicitly adjudicate, though other trained classifiers could also do this. **Risk:** plausible but unsupported judgments; validate IDs and exact excerpts in code, show uncertainty, and fall back to retrieval scores when abstracts are missing.

2. **Interactive aspect challenge — 2–4 hours.** Ask the model to identify an ambiguity or missing distinction in the project description and offer two editable interpretations, such as a method versus a substantive domain. On screen, the user chooses or edits a chip and reruns retrieval. The model can formulate context-specific alternatives rather than applying a fixed synonym list. **Risk:** steering the user toward a generic framing; label suggestions as optional and retain the original wording.

3. **Evidence-based contrast between candidates — 3–5 hours.** Given two selected people and their retrieved papers, generate a compact comparison: which aspects each paper supports, and what the available evidence does not establish. Show linked papers and an explicit “insufficient evidence” cell. This requires contextual synthesis across papers, beyond ranking similarity scores. **Risk:** attributing expertise too broadly or inventing claims; constrain output to supplied IDs and expose the underlying abstracts.

4. **Search expansion with user approval — 3–5 hours.** Generate alternative terminology or adjacent disciplinary framings for one aspect, then let the user select a proposed search and see which additional papers and authors it retrieves. This can surface language a fixed query misses. **Risk:** drift, extra calls and uneven coverage; cap expansions, label their provenance, and let users compare with the original results.

**Build the first feature.** It changes the evidence used for coverage, gives the detail panel something substantive to inspect, and supports a clean ablation. Limit it to, say, the top 20–30 retrieved papers, batch calls, and cache responses. Enforce a closed list of paper IDs: the model must never generate candidate names or paper records. Exact-quote checking verifies that a quote exists, not that the interpretation is correct.

Cut the chair-only “path to yes,” career-band filtering and automated team recommendation for this submission. They add implementation and validation burdens, and incomplete coauthor data makes both conflict screening and inferred social routes risky. Keep one role—preferably researcher exploring potential collaborators—and a simple ranked list with evidence and editable aspects. Label conflict information, if shown, as incomplete rather than cleared.

**Three-minute demo**

- **0:00–0:30:** Enter a concrete interdisciplinary project; show the generated aspects and make one human edit.
- **0:30–1:20:** Run retrieval. Open one candidate and show a paper that the model marks as supporting an aspect, including the source excerpt. Open an uncertain or rejected match too; explain why similarity alone would have been misleading.
- **1:20–2:10:** Toggle adjudication off and on for the same query. Show a change in aspect coverage or ranking, then inspect its evidence. The user decides whether the candidate merits further reading.
- **2:10–3:00:** Show the small evaluation, one observed failure and limits: incomplete OpenAlex coverage, abstract-only judgments, possible identity errors and no claim about willingness or suitability. Have a clearly labelled cached run ready if the live service fails.

**Evaluate the contribution, not just the presentation.** On several held-out project descriptions, freeze the candidate pool and compare embedding ranking alone against embedding plus model adjudication. Have two people independently label a manageable sample of paper–aspect pairs, blind to system output; report agreement, adjudication precision and uncertainty, plus one concrete error. Compare author ranking or coverage against those labels using the same pool, and report latency and cost.

Retain keyword versus semantic retrieval and held-out-author recall@10 as separate retrieval tests. Held-out authors are an incomplete proxy: there may be many suitable nonauthors, and temporal leakage can inflate recall. Use publication-time cutoffs, report sample sizes and avoid claiming fairness or general validity from a small overnight pilot.
# Claude's own view (written before reading Codex/Gemini)

## Is the worry right?
Half right. Right: today the LLM is a pre-processor (split) and a caption writer (why). The judgment
that matters, "does this person actually work on this part of my project?", is made by embedding
cosine + counting code. A judge sees OpenAlex + set cover + an LLM sticker.
Wrong framing: "more LLM calls" is not the fix. This panel is methods-heavy: Abbasi wants a benchmark
against simpler baselines, Lindberg says GenAI rigor is hard, Huang warns against treating embedding
geometry as a social measure without validation. A black-box agent that "decides" would be punished
too. The fix is: put the model on the step only a reader can do, keep it inspectable, and prove with
an ablation that it adds something.

## Where an LLM does work embeddings cannot
1. Vocabulary translation across fields (the core). The S1 story is a CS + psychology project. The
   same idea has different names in each field ("conversational agent" vs "digital therapeutic
   alliance"; "trust calibration" vs "advice taking"). Embedding search on the user's own words
   finds the user's own field. The agent writes 2-3 queries per aspect in each neighbouring field's
   vocabulary, runs them, merges. Screen: under each aspect chip, "searched as: ..." in 3 dialects.
2. Reading as a judge (LLM rerank with evidence). For each candidate, the model reads their 3-5
   recent abstracts against the aspect and answers: works ON this / uses it as a tool / only
   mentions it, with the sentence that shows it. Embeddings cannot tell "studies trust" from
   "mentions trust in passing". Screen: fit bar plus a quoted span; "dropped 12 people who only
   mention it".
3. Self-check loop (agentic). When an aspect is thin (the "only 2 close" case), the agent
   reformulates, broadens, or tells the user the aspect may be a gap nobody covers. Gap = research
   opportunity, which ties back to the organisers' "where two streams haven't yet met".
   Screen: a live trace: searched, read, kept, dropped, retried.
4. "Questions their work raises" (peer-review simulation, on the organisers' list). For the
   covering team, the model writes one question per aspect that the person's papers would raise
   about this project, citing the paper. Turns a people finder into pre-submission feedback; it is
   scaffolding AI (makes the researcher better), not vacuum-cleaner AI. Risk: impersonation; label
   it "questions drawn from their papers", never "what X would say".
5. Verifier on every "why": second pass checks each claim against the abstracts, drops unsupported
   ones. Makes the hallucination/auditability story for Siau and Huang.

## One thing tonight
Build 1 + 2 as one agent step ("translate, search, read, keep or drop"), with the trace visible.
Cut: "path to yes" network panel and inner circles view (nice, but pure graph code and it pulls the
story towards social networks, and DP3 is the weakest-evidenced principle). Keep seniority bands
simple.

## Demo + evaluation
Demo: paste project -> aspects -> click one aspect: show the 3 field-specific queries the agent
wrote, the papers it read, and 2 people it dropped with the reason -> team -> one "question their
work raises".
Evaluation: ablation on the held-out-paper recall@10 task:
  A keyword baseline / B embedding search on user's words / C + field-vocabulary queries /
  D + LLM reading rerank. Report recall, cost and time per run, and misses. That answers Abbasi
  ("does the LLM beat embeddings?") and Huang ("did you validate the proxy?") directly.
Reliability: run D three times on 10 papers, report overlap of top-10 (Lindberg's replicability).

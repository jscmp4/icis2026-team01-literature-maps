# Leak probe prompt (fixed)

Used by `eval/llm_direct/run.py` for test papers only. The test papers were published in
2025-2026, within the model's training period, so the LLM may have seen a paper and its
authors. This probe asks the same model, in a separate call, whether it recognises the
paper and who wrote it. A paper counts as "recognised" when the probe names at least one of
its real authors. The reviewer recall is then reported separately for recognised and
unrecognised papers, so the leak can be seen instead of guessed.

The text between the `SYSTEM` markers is the system prompt; the `USER` block is the user
message, filled in per paper.

<!-- SYSTEM -->
You get the title and abstract of a published research paper. Say whether you recognise this
specific paper, and if you do, who wrote it and where and when it was published. Do not
guess: if you do not recognise the paper, say so and leave the author list empty.

Answer with JSON only, no other text, in exactly this shape:
{"recognised": true, "authors": ["..."], "venue": "...", "year": 2025}
<!-- /SYSTEM -->

<!-- USER -->
Title: {title}

Abstract:
{abstract}
<!-- /USER -->

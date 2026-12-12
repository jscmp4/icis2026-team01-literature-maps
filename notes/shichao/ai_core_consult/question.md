# Question for a second opinion

You are advising a team at the ICIS 2026 hackathon ("Building AI-Enabled Tools to Empower IS
Researchers", Lisbon). It is Saturday 16:45 local time. Submission is Sunday 10:00: a working
artifact, a 2-page insight brief, slides. Then a 5-minute pitch with a live demo and 3 minutes of Q&A.
The team has up to 5 people, a few of whom can code, and uses AI coding tools.

## What the organisers ask for

From the event page: teams "design and build AI-enabled artifacts to automate, accelerate, and
improve the IS research production pipeline", using "open-source tools, agentic systems, and
natural language 'vibe coding' to create agents, workflows, and services". The artifact "could be
an agent, a custom GPT or Claude skill, a pipeline, a plug-in or a workflow". Each team must also
argue "how it improves research practice, including what it does well, where it falls short, and
what it means for rigor and transparency". Example directions on the page include literature
review tools that "map theoretical conversations, or find where two streams haven't yet met", and
reviewing tools that "find missing literature and methodological gaps" or simulate peer review.

Judging criteria: technical quality, storytelling, research potential.
Judges, with what our earlier research on their recent writing suggests they care about:
- Ahmed Abbasi (Notre Dame): computational design science, psychometric NLP, fairness. Wants LLM
  components benchmarked against simpler baselines (lexicons, embeddings), reliability and validity,
  bias auditing built in, and a design-science contribution rather than a CS demo.
- Keng Siau (SMU): AI ethics, trust in AI, human-AI collaboration, governance.
- Youngjin Yoo (LSE): digital innovation and generativity. Distinguishes "scaffolding AI" that lets
  people do what they could not before from "vacuum cleaner AI" that replaces them; worried about
  GenAI homogenising ideas.
- Co-chairs in the room: Aron Lindberg (Stevens; computational theory development, has argued that
  rigor with GenAI is hard: validity, reliability, replicability; prefers inspectable
  representations such as embeddings plus close reading) and Ke-Wei Huang (NUS; validity of
  AI-derived measures, warns against treating embedding geometry as a social measure without
  validation; builds hallucination and auditability benchmarks).
At least six other teams work on literature tools (search and synthesis, multi-database search,
a literature search agent, a claim checker, theory evolution, construct alignment).

## Our product

One line: "Describe your project, and we show you who already works on each part of it, with the
papers to prove it." Users: a PhD student looking for a supervisor, an author suggesting reviewers,
a track chair or AE looking for reviewers, a project lead looking for co-authors. One engine,
role-specific filters.

Current engine:
1. An LLM splits the project description into 3-6 "aspects" (user can edit them).
2. For each aspect, OpenAlex semantic search (`works?search.semantic=`, embedding-based, max 50
   works per call, ~1.2 s, $0.001 per call) returns the closest papers.
3. Code ranks authors by how close their recent papers are to each aspect.
4. Code finds who covers several aspects and a small team that covers all of them (set cover).
5. Rules filter by role: career band (early/mid/senior from public signals), conflicts
   (co-authors, same institution).
6. An LLM writes a one-line "why" for each person, from their 3 evidence papers only.
Rules: every name shows its evidence papers; order by fit, not citations; never score a person's
quality; public bibliographic data only, no contact details.

Files in this folder (read them):
- `mock_ui.html`: the current clickable mock (sample data, nothing computed). Read the HTML and
  script to see what the screen shows: aspects as chips, a map of people around aspect hubs,
  "inner circles" (co-author groups), a detail panel (fit by aspect, career, inner circle, why,
  evidence papers), a suggested team with coverage, and a chair-only "path to yes" panel showing
  shared co-authors and alternates when someone declines.
- `product_brief.html`: the plan (draft 2).
- `design_principles_draft.md`: design principles and the planned evaluation (recall@10 of real
  authors of held-out papers vs a keyword baseline, etc.).

## The worry

A team member says: "We are not AI enough. The LLM only summarises the abstract into aspects at
the start and writes a one-line why at the end. Everything in between is search and ranking code.
Judges at a GenAI/agentic hackathon may see a database front-end with an LLM sticker on it."

## What we want from you

Be blunt and specific. Do not flatter the idea. Under 1,000 words.

1. Is the worry right? What exactly would a judge like Abbasi, Siau or Yoo say about the current
   design, and is "number of LLM calls" even the right way to think about it?
2. Propose 3 to 5 concrete ways a generative model or an agent could do real work in this product
   that embedding search plus ranking code cannot do. For each: what the model does, why only a
   model can do it, what the user sees on screen during the demo, rough build effort in hours for
   a small team tonight, and the main risk (invented people or papers, unfair treatment of
   scholars, impersonating real people, cost, latency).
3. If you could build only ONE of them tonight, which one, and what would you cut to make room?
4. How should we show it in a 3-minute live demo, and how could the evaluation measure what the
   AI part adds (for example an ablation)?

Do not create or modify any files. Do not run shell commands; only read the files listed above.
Your final answer must be the complete advice and nothing else.

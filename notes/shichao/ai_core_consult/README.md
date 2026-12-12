# Making the AI do the core work: three second opinions

Shichao, Sat 12 Dec 2026, about 17:30 WET. Written with Claude. **Status: proposal for the team.**

The worry: "We are not AI enough. The LLM only splits the project into aspects at the start and
writes a one-line why at the end. Everything in between is search and ranking code."

We asked three models the same question (`question.md`) without telling them our own view:
- **Codex** (gpt-6.1-terra): `codex_answer.md`. It could open only the question, not the mock files.
- **Gemini** (web app, logged out): `gemini_answer.md`. Saw only the question text.
- **Claude**: `claude_view.md`, written before reading the other two.

## Where all three agree

1. **The worry is half right.** Counting LLM calls is the wrong measure. The real gap: the
   judgement that matters ("does this person actually work on this part of my project?") is
   made by embedding similarity plus counting code. The LLM only prepares the input and writes
   captions. A judge sees "an OpenAlex wrapper with an LLM sticker".
2. **Adding LLM calls everywhere is not the fix.** This panel is methods-heavy (Abbasi:
   benchmark against simpler baselines; Lindberg: GenAI rigor is hard; Huang: do not treat
   embedding distance as a measure without validating it). A black-box agent that "decides"
   would be punished too.
3. **The fix is to make the model the reader.** It reads each candidate paper's abstract against
   an aspect and gives a verdict, quoting the sentence that supports it. Code only keeps the books:
   closed list of paper IDs, the quote must appear word for word, and coverage and the team are
   computed from supported matches only.
4. **Cross-field vocabulary.** All three list it in some form (Gemini: "boundary spanners";
   Codex: "search expansion"). Before searching, the model rewrites each aspect in the terms
   neighbouring fields use. This is our own origin story: a CS + psychology project goes unserved
   because each field names the same thing differently.
5. **Cut "path to yes" and the "inner circles" view from the demo.** They are graph code, not AI,
   they cost hours, and incomplete co-author data makes them easy to attack.
6. **The evaluation becomes an ablation.** Keyword vs embedding only vs embedding + LLM.
   Codex and Gemini both warn that recall@10 of the real authors of held-out papers is a weak
   proxy on its own: it rewards finding the authors' usual circle, many good people are not
   authors, and papers can leak across time. Add human labels on paper–aspect pairs.

## Where they differ

| | Their one pick for tonight | Also cuts |
|---|---|---|
| Codex | Evidence verdict per paper and aspect: supports / uncertain / does not, with a quote | Career bands, automatic team, extra roles (keep one role) |
| Gemini | A method/theory "role" badge per person: methodological complement, theoretical ally, constructive skeptic | Nothing more; keep the team and two roles |
| Claude | Query translation + reading verdict, with a visible agent trace | Nothing more |

**Caution on Gemini's badges.** Calling a real scholar a "constructive skeptic", or naming their
paradigm from one abstract, is a label on a person. Our rules say we never do that. Keep the label
on the paper ("this paper brings a field experiment"), not on the person.

Ideas only one model raised: questions each team member's papers would raise about the project, a
form of peer-review simulation (Claude); a diversity audit of the shortlist, and talking points for
an invitation (Gemini); the model asks the user to resolve an ambiguous aspect, and compares two
candidates side by side (Codex).

## Proposal for tonight

One agent step per aspect, called **translate, search, read, keep or drop**:

| Step | Who does it | What happens | Effort (guess) |
|---|---|---|---|
| Translate | LLM | Writes 2–3 queries for the aspect in neighbouring fields' vocabulary | ~1.5 h |
| Search | Code | OpenAlex semantic search per query, merge, remove duplicates | exists |
| Read | LLM | For each abstract: works **on** the aspect / **uses** it / only **mentions** it / not related; the exact sentence; what it brings (theory, method, setting). Batched and cached | ~3 h |
| Check | Code | Drop any quote not found word for word in the abstract, and any paper ID not in the pool | ~0.5 h |
| Rank and team | Code | Only "on" and "uses" verdicts count towards fit, coverage and the team | adjust existing |

**On screen.** Each aspect gets an agent trace: "searched as (3 queries), read 60 abstracts, kept 18,
dropped 42", with two dropped examples and the reason (for example "mentions trust once, in the
discussion"). Each evidence paper shows its quoted sentence and what it brings.

**Cost and speed (estimate, not measured).** About 200 abstracts per run. In batches of 10 that is
about 20 LLM calls, about 15–30 s if they run in parallel. Cache every demo run as a file.

**Demo (3 min).** Paste the project → aspects, edit one → open one aspect's trace: show the query
written in another field's terms, and one "mentions only" paper being dropped → a person with
quoted evidence → the covering team → switch the reader off and watch the list get worse.

**Evaluation.** Freeze the candidate pool and compare four arms: keyword; embedding search on the
user's own words; + translated queries; + reader.
- Recall@10 of the real authors, searching only work published before each test paper.
- Precision on about 100 paper–aspect pairs labelled blind by two teammates; report agreement.
- Cost and seconds per run; overlap of the top 10 across 3 repeated runs (replicability).
- At least one failure case, shown honestly.

**Pitch line.** "Embedding search finds papers that sound like yours. Our agent reads them and
shows you which ones actually work on your problem, quoting the sentence."

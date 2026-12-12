# Reproducibility card: draft 1

Shichao, Sat 12 Dec 2026, evening. Written with Claude. A teammate asked us to record four
things for reporting: the prompt instructions, the LLM name and version, the embedding model,
and the temperature. This card collects them plus the other settings someone would need to
rerun our results. **TBD = the team still has to decide or record it.** Fill each TBD with
the exact value used in the code, not the intended one.

## Models

| Item | Value | Notes |
|---|---|---|
| LLM, name and version | **TBD** | Record the exact model ID string sent to the API, not a family name. |
| LLM uses | 1. split the project into 3–6 aspects; 2. write the one-line "why" per person; 3. write the demo project | 3 is an input to the demo, not part of the pipeline; record it anyway. |
| Temperature | **Proposed:** 0 for aspect split and "why" lines | So reruns give the same aspects. Record the demo-project temperature too. |
| Max output tokens | **TBD** | |
| Embedding model (paper search) | OpenAlex `works?search.semantic=`: **GTE Large EN, 1,024 dimensions**, on title + abstract, nearest by cosine similarity | From the OpenAlex developer guide, checked 12 Dec 2026. A community thread (Mar 2026) said OpenAlex notebooks used OpenAI embeddings, so the guide may have changed over time. We do not control this model or its version; say so in the brief. |
| Embedding model (person × aspect score) | **TBD, open decision** | We score each person on their own recent papers. Either embed those papers ourselves (then record the model here) or rank by OpenAlex search results (then no second model). |

## Prompts

Store every prompt as a file in the repo and quote it in the appendix. Proposed files:

- `prompts/aspect_split.md`: input = project text; output = 3–6 aspects, each a short label
  plus a 1–2 sentence description used as the search text.
- `prompts/why_line.md`: input = one aspect + the person's 3 evidence papers (title, year,
  abstract); output = one sentence, using only those papers.
- `prompts/demo_project.md`: how the demo project text was written.

Status: **not written yet.**

## Data

| Item | Value |
|---|---|
| Source | OpenAlex API (works, authors). Public bibliographic data only; no contact details. |
| Snapshot | Date of the cached responses. **TBD: record the cache date.** Every demo response is cached as a file so the demo runs offline. |
| Semantic search limits | ≤ 2,000 characters in, ≤ 50 works out, 1 request/second (measured 12 Dec) |
| Cost | About $0.011 per project run (estimate from OpenAlex's price list, 12 Dec) |
| API key | Each person uses their own free key from a local `.env`; never committed |

## Pipeline settings

| Setting | Value |
|---|---|
| Aspects per project | 3–6, user-editable |
| Papers per aspect search | up to 50 |
| "Recent work" window | **TBD** (e.g. last 5 years) |
| Evidence papers per person | 3 |
| Reviewer set size | 3, covering all aspects |
| Conflicts (reviewer mode) | co-authors of the submitting authors (window **TBD**), same institution |
| Early-career pick | at least 1 per reviewer set |
| Seniority bands | proposed: under 8 years since first paper = early; 15 or more = senior. **Team to confirm.** |
| Research groups | co-author communities among candidates; method **TBD** (Louvain or connected components) |

## Evaluation framing

- **Method:** technical experiment (Peffers, Rothenberger, Tuunanen & Vaezi, 2012): we run the
  algorithm on historical data to test its technical performance, not its use by real chairs.
- **Criterion:** effectiveness (Sonnenberg & vom Brocke, 2012): does the tool reach its aim?
- **Main metric:** expert recovery. About 50 recent IS papers; search only earlier work with
  each abstract; share of papers whose real authors appear in our top 10, against a keyword
  baseline that counts matching papers per author. Report misses as well as hits.
- **Secondary:** team recovery (papers with 3+ authors); seniority band against ~10 scholars
  of known rank; efficiency (cost and seconds per run, already measured).
- **Limitation to state:** a technical experiment does not show that chairs get more
  acceptances. "Path to yes" cannot be tested tonight; propose a field study with a track
  chair as future work.

## References

- Peffers, K., Rothenberger, M., Tuunanen, T., & Vaezi, R. (2012). Design science research
  evaluation. In *DESRIST 2012*, LNCS 7286. Springer.
- Sonnenberg, C., & vom Brocke, J. (2012). Evaluations in the science of the artificial:
  Reconsidering the build-evaluate pattern in design science research. In *DESRIST 2012*,
  LNCS 7286. Springer.
- OpenAlex developer guide, semantic search: https://developers.openalex.org/guides/semantic-search
  (checked 12 Dec 2026).

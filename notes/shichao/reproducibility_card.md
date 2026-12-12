# Reproducibility card: draft 2

Shichao, Sat 12 Dec 2026, evening. Written with Claude. A teammate asked us to record four
things for reporting: the prompt instructions, the LLM name and version, the embedding model,
and the temperature. This card collects them plus the other settings someone would need to
rerun our results. **TBD = the team still has to decide or record it.** Fill each TBD with
the exact value used in the code, not the intended one.

Draft 2 (12 Dec, afternoon): the pipeline session filled the TBDs with the values in
`app/backend/` (pipeline version `2026-12-12.7`; its rankings are identical to `2026-12-12.6`). Every run also records them in its
`settings`, so a saved run shows the exact values it used.

## Models

| Item | Value | Notes |
|---|---|---|
| LLM, name and version | `claude-opus-5-5` (Claude Opus 5.5) | Recorded per run in `settings.llm_model`. Three interchangeable backends send the same model: the Anthropic API (id `claude-opus-5-5`), OpenRouter (slug `anthropic/claude-opus-5.5`), or the Claude Code CLI 2.1.318 in print mode (`--model claude-opus-5-5`, no tools, no settings). `settings.llm_backend` says which; each cached answer in `data/cache/llm/` records its backend. **The demo is frozen as `app/runs/demo.json`:** its aspects came through the Claude Code CLI (first written 12 Dec 18:26 UTC, reused from the answer cache since). It was rerun on pipeline `2026-12-12.6` for the new overall ranking; that run's why lines came through OpenRouter (`settings.llm_backend` = `claude-cli, openrouter`, `stats.llm_answers_by_backend`), same model `claude-opus-5-5`, effort `low`. Answers are cached by model id, prompt and input, not by backend, so rerunning the demo text through OpenRouter returns the same cached aspects; a different model would give new ones. Default backend: OpenRouter when `OPENROUTER_API_KEY` is set, else the CLI (`LLM_BACKEND` overrides; `SCHOLAR_LLM_MODEL` sets the model). Code: `app/backend/llm.py`. |
| LLM uses | 1. split the project into 3–6 aspects; 2. write the one-line "why" per person; 3. write the demo project | 3 is an input to the demo, not part of the pipeline; record it anyway. |
| Temperature | **Not set: the model does not accept it.** | Claude Opus 5.5 rejects sampling parameters (temperature, top_p, top_k) with an error, and OpenRouter lists none for it, so temperature 0 is not possible. Instead, every LLM answer is cached as a file keyed by model + prompt + input + max tokens, so a rerun on the same input returns the same aspects and why lines. Reasoning effort: `low`. The demo project was written in a Claude Code session with the same model, also without a temperature setting. |
| Max output tokens | 2,000 (aspect split); 4,000 per why-line call | Why lines go 8 people per call; calls run in parallel. |
| Embedding model (paper search) | OpenAlex `works?search.semantic=`: **GTE Large EN, 1,024 dimensions**, on title + abstract, nearest by cosine similarity | From the OpenAlex developer guide, checked 12 Dec 2026. A community thread (Mar 2026) said OpenAlex notebooks used OpenAI embeddings, so the guide may have changed over time. We do not control this model or its version; say so in the brief. |
| Embedding model (person × aspect score) | `BAAI/bge-small-en-v1.5` (384 dimensions) via fastembed 0.9.1 (ONNX Runtime 1.26, CPU), max 256 tokens | Decided: we embed each candidate's own recent papers ourselves. Paper text = title + the first 80 words of the abstract (passage form). Aspect text = the aspect's `query` (query form, with BGE's retrieval instruction). Cosine similarity. Vectors are cached per OpenAlex work id. Code: `app/backend/embed.py`. |

## Prompts

Store every prompt as a file in the repo and quote it in the appendix. Proposed files:

- `prompts/aspect_split.md`: input = project text; output = 3–6 aspects, each a short label
  plus a 1–2 sentence description used as the search text.
- `prompts/why_line.md`: input = one aspect + the person's 3 evidence papers (title, year,
  abstract); output = one sentence, using only those papers.
- `prompts/demo_project.md`: how the demo project text was written.

Status: **written** (12 Dec). The system prompt is the block between the `SYSTEM` markers in
each file; the pipeline loads it from there, so the files are the prompts actually used.

## Data

| Item | Value |
|---|---|
| Source | OpenAlex API (works, authors). Public bibliographic data only; no contact details. |
| Snapshot | Responses fetched 12 Dec 2026 (the demo run's cache). Each cached file in `data/cache/openalex/` records its fetch time; each run records `stats.openalex_date` and `stats.from_cache`. Every demo response is cached as a file so the demo runs offline. |
| Semantic search limits | ≤ 1,500 characters in (OpenAlex refused longer text on 12 Dec, although its guide said 2,000), ≤ 50 works out, 1 request/second (measured 12 Dec) |
| Cost | Measured 12 Dec, uncached, with a key: $0.011–0.014 of OpenAlex budget per project run (6–7 semantic searches at $0.001, the rest filtered lists at $0.0001; single entities free). Reruns cost nothing. Works lists and author records are cached per author, so an edited aspect fetches only its new search and new authors. LLM cost comes on top when the API or OpenRouter is used. |
| API key | Each person uses their own free key from a local `.env`; never committed |

## Pipeline settings

| Setting | Value |
|---|---|
| Aspects per project | 3–6, user-editable |
| Papers per aspect search | up to 50 |
| "Recent work" window | The last 5 publication years, current year included: 2022–2026 for runs on 12 Dec 2026. With `before_year` = Y (evaluation): Y−5 to Y−1. The same window limits the semantic searches. |
| Candidate pool | One extra semantic search on the whole project text (cut to 1,500 characters; from pipeline 2026-12-12.6): its top 25 authors by summed `relevance_score`, plus ties, join the pool. Per aspect: authors of the 50 search hits, ranked by summed `relevance_score` (papers with more than 12 authors credit only the first 3 and the last 2); keep min(25, 120 ÷ number of aspects) per aspect (24 for 5 aspects), plus anyone tied with the last one kept, so co-authors of the same papers are never split by id order (from pipeline 2026-12-12.5) |
| Papers scored per person | Their 30 most recent works in the window (errata, paratext and retractions dropped). Known limit: prolific people whose newest papers are in another field lose older on-topic papers (Anna Sigridur Islind's IS papers drop out behind her 2026 sleep-medicine papers); not changed after the freeze. |
| Fit (person × aspect) | Weighted mean of the cosine similarities of the person's 3 closest papers to the aspect (weights 0.5, 0.3, 0.2; renormalised when they have fewer than 3 papers), scaled linearly so 0.63 → 0 and 0.88 → 1, clipped |
| "Close" cut-off | Fit ≥ 0.40 (raw similarity ≥ 0.73). Set by reading the ranked people of the demo run: above raw ~0.75 the closest papers were on the aspect's topic; 0.70–0.75 was mixed. Only close fits are shown. |
| Ranking | Per aspect: by fit, top 10. Overall (`top_overall`, used by the evaluation), from pipeline 2026-12-12.6: reciprocal rank fusion (Cormack, Clarke and Büttcher 2009) with the standard k = 60, score = Σ 1 / (60 + rank) over the rankings that list the person: the whole-text search's authors (top 25 by summed relevance, plus ties) and, per aspect, the close people by fit. Equal scores share a rank. Only people close on at least one aspect are listed; ties by summed close fit; top 20. Citations are not used. Until 2026-12-12.5: the sum of a person's close fits. Every variant tried and its number: `app/backend/README.md` (standard RRF was fixed as the main rule before the test, not picked by its score). |
| Evidence papers per person | 3 |
| Institution shown | From pipeline 2026-12-12.7: OpenAlex's last-known institution if one of the person's evidence papers lists it; else an institution at least 2 evidence papers agree on; else last-known. Merged profiles bring a namesake's institution (Youngjin Yoo: Kangwon National University → now London School of Economics). Evidence shows each paper once (records with the same normalised title count once). Display only: rankings unchanged. |
| Covering team | From pipeline 2026-12-12.6 each team starts from the best-ranked person in `top_overall` eligible for the role (team hit rate on 40 test papers: 5% → 12.5% for collaborator and reviewer teams). Then greedy set cover: a person can cover an aspect only if they are among the 10 closest eligible people for it; add the person with the largest sum of fit on still-uncovered aspects until all are covered. Supervisor: early-career dropped. Collaborator: no filter. |
| Reviewer set size | 3 to 5, covering all aspects, people with a conflict dropped; topped up to 3 by total fit |
| Conflicts (reviewer mode) | Co-authors of the submitting authors in the last 5 publication years; same last-known institution (OpenAlex); the submitting authors themselves. Shown with the reason. |
| Early-career pick | At least 1 per reviewer set: the closest early-career person without a conflict, added if no member is early-career (replacing the last member when the set already has 5) |
| Seniority bands | Under 8 years since the first paper = early; 15 or more = senior; otherwise mid (settings `band_cutoffs`; **team to confirm the cut-offs**). First paper year from OpenAlex `counts_by_year`, or the earliest works when that does not reach back. Likely merged profile: when the first papers (at most 2, or 10% of all) are followed by a gap of 6 or more years, the career is counted from after the gap and a note says so. Other signals shown, not used for the band: papers in the last 3 years; share of last-author papers; "supervises" = distinct first authors with at most 20 works on the person's last-author papers; ORCID job title = role title of the current employment in the public ORCID record (`pub.orcid.org` v3.0, no key), fetched for the people shown, cached in `data/cache/orcid/`; often empty (20 of ~50 people shown in the demo had one). When the title clashes with the band (an early band with a full professor title, a senior band with an assistant professor or student title) a note says the profile may merge two people. |
| Research groups | Louvain communities (networkx 3.7, seed 0) on joint-paper counts within the fetched works, among the result's people + submitting authors + the chair's contacts on paths. Label = the aspect with the largest summed fit among the members. |
| Path to yes | Chair's co-authors (last 10 years) who also wrote with a team member (in the member's recent window); alternates: up to 3 close people without a conflict on the member's aspects from the same circle, then up to 3 from other circles |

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

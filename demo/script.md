# Demo script: 3 minutes

Sat 12 Dec 2026, redone on the frozen pipeline `2026-12-12.7` (sha `b29216d7f5`). Cases and why
they were chosen: [`candidates.md`](candidates.md). Name checks and what to avoid clicking:
[`checks.md`](checks.md). Every step below runs from the cache: no OpenAlex budget and no LLM call
are needed on stage (measured 19:55 UTC with `python -m demo.replay_check`).

Order (proposal; open decision): **story live → proof from file → reviewer mode from file.** The
story is the pitch's opening, so the demo picks it up; the proof answers "does it work?"; reviewer
mode ends on the feature chairs care about.

## Before going on stage

1. `python -m app.backend.server` (port 8800). Check http://127.0.0.1:8800/api/health.
2. Open three browser tabs:
   - Tab 1: http://127.0.0.1:8800/?mode=supervisor (opens `demo.json`; the project will be replaced).
   - Tab 2: http://127.0.0.1:8800/?run=../runs/showcase_proof.json&mode=collaborator
   - Tab 3: http://127.0.0.1:8800/?run=../runs/showcase_reviewer.json&mode=reviewer
3. Copy the project text (below) to the clipboard.
4. Do not change any file under `app/backend/` (pipeline `2026-12-12.7`). If it changed, run
   `python -m demo.replay_check`; if it no longer says "identical", remake the runs (last
   section), or the live steps will not come from the cache.

### Exact texts

**Project** (paste as is; it is `demo/story_project.txt`):

> AI advisors and human judgment. We design and test an LLM-based advisor that adapts how it explains its advice to the user's cognitive style. Drawing on dual-process theory from cognitive psychology and on information systems research on algorithm aversion and trust in AI, we ask when people rely on the advisor and when they override it, and whether explanations that match a person's thinking style improve their decisions. We run randomized online experiments that vary the explanation style, and we analyse the conversation logs with natural language processing to measure reliance, cognitive effort and confidence. Following design science research, we derive design principles for AI advisors that support human judgment rather than replace it.

**Live edit**: aspect 4, "Online Randomized Experiments", becomes:

- Aspect name: `Human-AI Collaboration at Work`
- Search text: `We study how employees and managers work with AI advisors in organizations, and how AI augmentation changes their professional judgment, expertise and decision quality.`

Type both exactly (copy them from this file). Any other text means a new search: about $0.01 and,
worse, 1 to 3 minutes of embedding on stage.

## Click path

| Time | Click | Say (one line) |
|---|---|---|
| 0:00 | Tab 1. Paste the project into "Your project", press **Find people**. | "This is the project one of us wanted to do: AI advice, the psychology of thinking styles, and IS design science." |
| 0:15 | Six aspect chips appear, then the map "By aspect". | "It splits the project into parts, finds the closest papers for each part, and ranks people by their own recent papers." |
| 0:30 | Click **Aaron Schecter**: the "AS" face beside the Algorithm Aversion hub, #1 there. The other "AS", near LLM Advisor Design, is Amelie Sophie Robrecht. | "Close on five of six parts, with the papers to prove it: an IS professor who knows both the psychology and the AI." |
| 0:45 | Point at the Design Science hub: Kruse, Winter, Hevner, Storey, Purao. | "And for the design part, the people this room knows." |
| 0:55 | Point at the **Online Randomized Experiments** hub: two faces "MH" (Mandy Hütter, #2 and #4). Then click its chip: the editor opens with "Aspect name" and "Search text". | "That one is a method, not a topic. And look: the same person twice. OpenAlex split her profile, and the papers show it." |
| 1:05 | Edit the name and search text (exact texts above), **Done**, **Run again** (about 1–2 s). | "The parts are mine to edit." New on that hub: Fügener, Gupta, Shao, Song, Lifshitz-Assaf. |
| 1:20 | Mode is **Supervisor**: early-career people fade. Click **Andreas Fügener**, now in every team. Show band "senior" and its evidence (first paper 2010). | "Seniority comes from public signals and only filters; fit decides the order." Do not click Emily Dinan (Meta; in the team, not a PhD supervisor). |
| 1:35 | Tab 2 (proof). | "Does it find the right people? We hid a JMIS 2025 paper on correcting fake news and gave the tool only its abstract and the literature before 2025." |
| 1:50 | Press **Reveal the real authors**, or point at the "Misinformation Corrections" hub: **Kelvin King-Kizito** #1, **Diego Escobari** #3. Click King-Kizito and show his 2021 JMIS paper. | "Its two authors come back #1 and #3, found through their own earlier, different studies. A plain search on the whole abstract ranks them 15th and 16th." |
| 2:05 | (Same tab.) | "Picked by a rule we wrote down first. Across all 50 test papers we find a real author in our top 10 for 26% of papers. Whole-abstract search finds one for 24%: no clear difference. Keyword and citation ranking find one for 4%. What the parts add is coverage: someone close on 75% of a paper's parts, against 62%." |
| 2:25 | Tab 3 (reviewer mode, chair view on). Point at the faded, crossed-out faces on "Misinformation Corrections" (King-Kizito, Bin Wang, Escobari). | "Now the same paper as a submission: the authors and their co-author drop out." |
| 2:35 | Scroll to **Suggested team**: Rand, Spezzano, Bergan, Rath (early-career pick). | "Four reviewers, every part covered, one early-career pick." |
| 2:45 | **Path to yes**: press **Declined** under **David G. Rand**. Alternates: Berinsky, Pennycook, Hemphill (same circle); Morrow, Gillespie, Stringhini (another circle). | "If he says no, here is who fits next, from his circle and from outside it." Do not decline Bergan (one of his alternates rests on one weak paper). |
| 2:55 | Stop. | "Every name with its papers. Fit decides the order. Public data only." |

The reveal panel in the proof tab names the held-out paper and its authors (the `holdout` block in
the run), so no extra slide is needed.

## Numbers to quote (from `eval/results.md`, 50 papers, rerun on `.7`, measured 12 Dec)

Say the misses with the hits.

- Recall@10 (share of a paper's real authors in the top 10): **Scholar finder 13.5%** [7%, 21%],
  whole-abstract semantic search 12.5% [6%, 19%], keyword 2.9%, citation 1.3%.
- Papers with a real author in the top 10: **26%** vs 24% (semantic), 4% (keyword), 4% (citation).
- Paired with semantic search: +1 point [−5, +8]; better on 4 papers, same on 41, worse on 5.
  **No clear difference from whole-abstract search.** Against keyword: +11 points [+3, +18];
  against citation ranking: +12 points [+5, +19].
- **The parts do not find more authors; they cover more of the project.** The same tool without the
  split (whole abstract as one aspect) scores 15.3% Recall@10. Coverage: our top 10 has someone close
  on 75% of a paper's aspects, against 62% for whole-abstract search (blind LLM judge; placebo 11%).
- Why every number is low: each method searches all of OpenAlex across fields; the real authors are
  one right answer among many good ones, so this is a lower bound used to compare methods.
- Experience mix: early-career people fill 20% of our top-10 places; ranking by citations gives
  0.2%.
- Backups: when the top person declines, every case still has 3 or more people who fit
  (9.3 on average).
- Cost: about $0.01 and 1–2 minutes per new project (first run; cached reruns take seconds).
- The proof case: the top-scoring paper under the rule in `demo/README.md` (our tool finds a real
  author the whole-abstract search misses, through work other than an earlier version of the
  paper; then IS share, team coverage, early-career pick, clean identities). 6 of 50 papers pass
  that rule on `.7`; this one scores highest, as it did on the drafts.

## People at the event (optional; only if the team decides to use them)

A showcase set, separate from the 50-paper evaluation: **never quote a hit rate from it.** Open in
**collaborator or reviewer mode**, never supervisor mode. Every card shows a career band (early,
mid, senior, counted from the first paper year); do not read it out for anyone in the room. Each
row was hand-checked (`checks.md`).

| Who is in the room | File (open as `?run=../runs/<file>&mode=…`) | Mode | Click | Line to say |
|---|---|---|---|---|
| Youngjin Yoo | `showcase_yoo_area.json` | collaborator | Yoo's face on "Digital Innovation Value" | "A project written in Professor Yoo's area: he comes up #1, with his own recent papers beside his name." |
| Youngjin Yoo | `showcase_yoo_chair.json` | reviewer | Path to yes on **Ola Henfridsson** | "If he chaired this paper: Henfridsson, ten joint papers. The chair can ask him directly." |
| Aron Lindberg | `showcase_lindberg_hidden.json` | collaborator | **Reveal the real authors** | "We hid his ICIS 2025 paper on bots in peer production. He comes back #6 overall; a whole-abstract search ranks him 65th." |
| Aron Lindberg | `showcase_lindberg_chair.json` | reviewer | Path to yes on **Youngjin Yoo** | "And as chair: Yoo, two joint papers, and Lyytinen links them both." |
| Ahmed Abbasi | `showcase_abbasi_hidden.json` | collaborator | **Reveal the real authors** | "We hid his ISR 2026 paper. He is #3 on psychological text analysis, through Textagon and his other 2025 work. A whole-abstract search does not list him at all." |
| Ahmed Abbasi | `showcase_abbasi_chair.json` | reviewer | Path to yes on **Isabelle Comyn-Wattiau** | "As chair: one path, through Nicolas Prat." |
| Keng Leng Siau | `showcase_siau_hidden.json` | collaborator | **Reveal the real authors** | "His Internet Research 2026 paper, hidden: #6 overall. A whole-abstract search finds him too, at #2." (Say it; it is not a win.) |
| Ke-Wei Huang | `showcase_huang_area.json` | reviewer | Huang in **Suggested team** | "A project on measurement error in AI-derived variables: Professor Huang is in the reviewer team." |
| Jeff Nickerson | `showcase_nickerson_chair.json` | reviewer | Path to yes on **Anita Williams Woolley** | "Jeff as chair: Woolley, through Lifshitz-Assaf and Dabbish." |
| Anna Sigríður Islind | none | – | – | Her own-area project misses her: the tool reads only each person's 30 newest papers, and hers are 2026 sleep-medicine papers. Say so if asked. |

Do not use: the area runs for Abbasi, Siau, Islind and Nickerson and the chair runs for Huang and
Siau (`demo/misses/`). Mentors are not covered yet; the names are pending from the user. Lorenz is
not to be used until confirmed.

## If the server or network fails

Everything on screen exists as a saved run:

| Step | File |
|---|---|
| Story before the edit | `app/runs/showcase_story.json` |
| Story after the edit | `app/runs/showcase_story_edit.json` |
| Proof | `app/runs/showcase_proof.json` |
| Reviewer and chair | `app/runs/showcase_reviewer.json` |

- No server: `python -m http.server 8801 --directory app`, then
  http://127.0.0.1:8801/web/index.html?run=../runs/showcase_story.json&mode=supervisor (and the
  other three files in other tabs).
- No Python at all: double-click `app/web/index.html`, press **Open run file…** (or drop the file
  on the page) and pick the file. Say: "this is the run we made an hour ago; the live one gives the
  same result from the cache."
- A live run that shows "Searching papers… 20 s" and keeps counting has missed the cache (text
  typed differently). Do not wait: open the matching saved run.

## Remaking the runs (after any pipeline change)

```
python -m demo.remake_all                 # every showcase run, the 21 hidden-author runs, then the replay check
python -m demo.people_runs save-hidden W7155189134 --slug abbasi_hidden
python -m demo.people_runs save-hidden W7136037253 --slug siau_hidden
python -m demo.people_runs save-hidden W7127225279 --slug lindberg_hidden
python -m demo.check_run app/runs/showcase_*.json --out-dir demo/checks_raw   # read every FLAGS line
python -m demo.pick_cases --md --reuse-index                                 # after the evaluation reruns
```

`remake_all` stops if `pipeline.py` changes while it runs. It also saves the area and chair runs
that did not work (see `candidates.md`); move those back to `demo/misses/` before publishing. Then
re-read the click path: names and ranks can move.

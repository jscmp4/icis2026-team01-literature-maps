# Hand checks of every name on screen

Sat 12 Dec 2026, redone at about 20:10 UTC on the frozen pipeline `2026-12-12.7` (`pipeline.py`
sha `b29216d7f5`), OpenAlex cache of 12 Dec. The draft checks on `.5` are replaced.

**How.** `python -m demo.check_run app/runs/showcase_*.json --out-dir demo/checks_raw` lists every
name a run draws as a face or a team: the 5 closest per aspect, every team member and early-career
pick, submitting authors, the chair and path contacts. For each it shows:

- the band and its evidence;
- the 3 evidence papers, with the author name *as printed on each paper*;
- the "why" line;
- the person's IS-venue papers in the window;
- automatic flags: merged-profile note, printed-name mismatch, 6+ institutions on the person's
  works in the window, a profile institution absent from all evidence papers, the same name under
  two ids, judges and teammates, namesake works, and the chair offered as an alternate.

Since `.6` it reads each person's works through the pipeline's own per-author cache (a few seconds
for all 15 runs). The listings are in [`checks_raw/`](checks_raw/). I read every entry and opened
the evidence of every flagged person. Not covered: places 6–10 of each aspect in the List view, and
alternates that appear only after "Declined" (checked by hand for the clicks the script uses).

## Runs that passed and are safe to publish

All 15 files below were made on `.7`, validate, open from file and replay offline. Every person
from the event shows only their own papers as evidence. Every chair path rests on a joint paper
that exists and lists both people.

| File | Passed | Notes |
|---|---|---|
| `showcase_proof.json` | yes | Bin Wang merged profile (below) |
| `showcase_reviewer.json` | yes | chair Jeff Nickerson is a placeholder |
| `showcase_story.json` | yes | see "Problems" |
| `showcase_story_edit.json` | yes | see "Problems" |
| `showcase_abbasi_hidden.json` | yes | Abbasi #3 on one aspect; evidence all his |
| `showcase_siau_hidden.json` | yes | Siau #6 overall; evidence from his team's own stream; whole-abstract search also finds him |
| `showcase_lindberg_hidden.json` | yes | Lindberg #6 overall, shown through "Reveal the real authors" (not a face) |
| `showcase_yoo_area.json` | yes | Yoo's card shows LSE; the Kangwon namesake's two works do not appear |
| `showcase_yoo_chair.json` | yes | Henfridsson path: 10 joint papers |
| `showcase_lindberg_area.json` | yes | Yoo (judge) in every team |
| `showcase_lindberg_chair.json` | yes | Yoo path: 2 joint papers, plus via Lyytinen |
| `showcase_huang_area.json` | yes | "The Proxy Presumption" now listed once |
| `showcase_abbasi_chair.json` | yes | one path, via Nicolas Prat |
| `showcase_nickerson_chair.json` | yes | Rafner path rests on a 2018 workshop report (thin) |
| `showcase_islind_chair.json` | yes, weak | Islind is not close on her own project (#13 overall); paths thin |

Moved to `demo/misses/` (kept, not for showing): `showcase_abbasi_area` (Abbasi #14 overall, not a
face), `showcase_siau_area` and `showcase_siau_chair` (Siau not in the pool), `showcase_islind_area`
(#13, not a face), `showcase_nickerson_area` (not in the pool), and `showcase_huang_chair` (no path
to a reviewer).

**What the pipeline fixes did, checked on these runs.**
- Chair never offered as an alternate: true in all 5 chair runs (was 5 cases on `.5`).
- Yoo shows LSE in all four runs that include him; his evidence is his own (AoM, SSRN, AISeL;
  no Kangwon work).
- Evidence deduplicated by title: Huang's "Proxy Presumption" is listed once. One near-duplicate
  is left: Arthur Charpentier (abbasi_chair, #1 on Algorithmic Fairness) shows a paper and its
  "(Student Abstract)" version.

## Problems the audience could see

| Run | Name | Problem | What to do on stage |
|---|---|---|---|
| proof, reviewer | **Bin Wang** `A5035757377` | **Merged profile**: the UTRGV co-author plus unrelated Chinese authors (35 institutions on 30 cached works 2020–2024). `.7` shows UTRGV (right). #2 on Misinformation Corrections, the senior member of the supervisor team. His evidence papers are the right ones. | Stay in collaborator or reviewer mode (struck out there as a co-author). If opened, use it as the reason evidence sits beside every name. |
| proof, reviewer | Hans K. Klein `A5108436148` | #1 on Large-Scale Twitter Analytics on one 2021 paper, nothing 2022–2024; in two teams. Georgia Tech public policy (not Heinz K. Klein). | Avoid clicking. |
| proof, reviewer | Varinder K. Randhawa `A5108562183` | #3 on Information Manipulation Theory on one paper; Schweitzer's and Bergan's alternate. | Do not decline Bergan on stage. |
| story (before the edit) | **Mandy Hütter** `A5133984379` and `A5151154799` | **Split profile**: the same Tübingen psychologist twice on "Online Randomized Experiments" (#2 and #4). | This is the aspect the live edit replaces: "a method, not a topic, and the same person twice; the evidence shows it". |
| story, edit | **Emily Dinan** `A5061347220` | In the supervisor team (#1 on Conversation Log Analysis) but works at Meta, "supervises: none". Not a PhD supervisor. | In supervisor mode click Fügener or Ming Yin, not Dinan. |
| story, edit | **Xitong Li** `A5021039761` (top 10 overall) | Likely merged: "Shenzhen MSU-BIT University", band senior, ORCID says Assistant Professor; evidence mixes a CHI paper, a medical-informatics review and an SSRN paper on banning generative AI. Not a face, in no team. | Never select him. |
| story, edit | Falk Lieder | Band "senior" though ORCID says Assistant Professor (UCLA); institution reads Max Planck before the edit and UCLA after it. In the List view only. | Do not open. |
| story, edit | Robert Winter | Career "52 years" (a 1974 paper merged in); band senior is still right. | Do not read out career years. |
| story, edit | Allyson Dennin, Kayla Furman | #4 and #5 on Dual-Process Theory with one paper each and nothing since 2023. Real people, thin signal. | Do not click. |
| edit | Yifan Song | #4 on Human-AI Collaboration at Work; 12 institutions on 40 works, possibly merged. | Avoid clicking. |
| yoo_area, yoo_chair | Businge, Agiropoulos, Galanos, Menezes | ORCID job titles disagree with the band (pipeline note shown on the card). | Do not open; stay on Yoo's card and the team. |

Smaller things, checked and acceptable: Ming Yin (6 institutions on 74 works: visiting and
co-affiliations; evidence all hers, Purdue CS), Rand (153 works in the window, all his), Hansen,
Sacher and Christensen in huang_area (econometrics co-authors of one working paper; 10–15
institutions are visiting posts and NBER/CEPR), and Kristian Lum (DeepMind now; Twitter and Chicago
on the papers). "Printed name differs" flags are hyphens and apostrophes (Lifshitz-Assaf,
Dell'Acqua, D'Ippolito, O'Neil, Arseniev-Koehler, Al-Alusi).

## showcase_proof.json and showcase_reviewer.json (JMIS 2025 held out)

24 and 26 names, all read. Identities are right except Bin Wang. King-Kizito #1 and Escobari #3 overall,
both on "Misinformation Corrections"; whole-abstract search ranks them #16 and #15. Their evidence
(dedup on `.7`): King-Kizito JMIS 2021, IJIM 2021 (crisis-event misinformation), HICSS 2021;
Escobari JMIS 2021, HICSS 2021, World Development 2023 (electoral fraud, his but off topic). G4: none
is an earlier version of the held-out paper.

Reviewer run: conflicts right (both authors "is a submitting author"; Bin Wang "co-author of a
submitting author (3 joint papers, latest 2023)"). Reviewer team on `.7`: David G. Rand (MIT),
Francesca Spezzano (Boise State), Daniel E. Bergan (Michigan State), Bhavtosh Rath (early-career
pick; Minnesota on his 2020 papers). Alternates checked:
- Rand: Berinsky, Pennycook and Hemphill (same circle); Morrow, Gillespie and Stringhini (another
  circle). All real misinformation and moderation researchers. Hemphill has no "why" line, and two
  of her three papers are on ChatGPT and toxic comments.
- Spezzano: Zhao, Bodaghi, Srivastava.
- Bergan: Carnahan; Schweitzer, Levine, Randhawa.

Chair Jeff Nickerson (placeholder): 0 contacts, so every path card says "cold invitation".

## showcase_story.json and showcase_story_edit.json (written project, no hold-out)

31 and 30 names, all read. Before the edit, the top 10 overall is Ming Yin (Purdue), Lieder,
Anderson, de Jong, Zhuoran Lu, Xitong Li, Schecter, Satzger, van Berkel and Zhuoyan Li: mostly
HCI and human-AI decision-making people.

Teams:
- Supervisor: Ming Yin, Dinan, De Neys, Kruse, Newell.
- Reviewer and collaborator: Ming Yin, Zhuoran Lu (early-career pick), Dinan, De Neys, Kruse.

IS people the room will know:
- Aaron Schecter: #1 on Algorithm Aversion, close on 5 of 6 aspects; recent ISR, JAIS and MISQ.
- Design Science Research #1–#5: Kruse, Winter, Hevner, Storey, Purao.
- Satzger: top 10, List view.

After the edit: a4 becomes "Human-AI Collaboration at Work", led by Fügener (Cologne), Gupta, Shao,
Song and Lifshitz-Assaf. Fügener joins all three teams and replaces Newell in the supervisor team.
In the reviewer team he replaces Zhuoran Lu, and Sander de Jong becomes the early-career pick. The
reviewer team then misses Design Science (a6).

**Replay check (measured 19:55 UTC, `python -m demo.replay_check`).** Through the server's own
handlers (`server.api_aspects` and `server.api_run`, cache only, the body the web app sends):
- Pasting `demo/story_project.txt` gives the same aspects and lists as `showcase_story.json` in
  1.8 s.
- The edited aspect gives the same lists, teams and "why" lines as `showcase_story_edit.json`
  in 1.1 s.

No network call, no LLM call; the saved runs and the live code are both `2026-12-12.7`.

## Pipeline issues still open (reported, not fixed here)

1. **Merged profiles of common names.** The early-gap check catches some, but not Bin Wang or
   Xitong Li. A cheap extra check: many distinct institutions on recent works, or an ORCID job
   title that disagrees with the band.
2. **Split profiles are shown twice** (Hütter).
3. **Islind's area run misses** because only each person's 30 newest works are read (documented by
   the pipeline session).
4. **Siau's and Nickerson's area runs miss** at the search stage: none of their papers is among the
   closest for any aspect, so they are never scored, even on projects written in their area.
5. Near-duplicate evidence with a suffix: "… (Student Abstract)".
6. Saved runs show the cached cost and time. The first uncached run of a new project costs about
   $0.01 and takes 1–2 minutes.

## Evaluation issue found (earlier, still true)

The earlier-version filter (title similarity) missed `W3118566864` (ICIS 2020, same three authors)
for test paper `W4410080405`. G4 in `README.md` handles it for the demo. On `.7` the same question
arises for MISQ 2026 `W7222932016` (a 2022 paper by the same three authors on digital resilience is
among two found authors' evidence); not hand-checked yet.

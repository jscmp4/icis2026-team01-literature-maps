# Design principles: draft 2

Shichao, Sat 12 Dec 2026, evening. Written with Claude. **Status: draft for the team.**
This merges three sources: a teammate's Gregor table (8 principles, with an evaluation
design), our draft 1, and the three points the professors made in our interviews.
**Still to fill:** how many professors we interviewed, and their exact words if we have them.

## The evidence

| Code | Source | What was said |
|---|---|---|
| P1 | Interviews with professors, 12 Dec | Relevance is not limited to one topic |
| P2 | Interviews with professors, 12 Dec | We need a diverse set of people by experience |
| P3 | Interviews with professors, 12 Dec | We need more reviewers or collaborators in case of rejections |
| M1 | Mentor, 12 Dec | Chairs struggle to find reviewers; people they know say yes |
| S1 | A team member's own story | Two years looking for a supervisor who knew both computer science and psychology |

## How the pieces line up

Each professor's point becomes one core principle, one feature in the demo and one test.
Four supporting principles keep the tool honest and usable.

| Professors said | Core principle | Feature in the demo | Main test |
|---|---|---|---|
| P1 Relevance is not one topic | DP1 Aspect-level matching | Aspect match | Recall@10 of real authors vs keyword baseline |
| P2 Diverse by experience | DP2 Diversity of experience | Reviewer set with career bands | Band accuracy; early-career share vs citation baseline |
| P3 Backups for rejections | DP3 Backups through the network | Path to yes | Share of cases with 3 fitting alternates |

## Table 1. Design principles (following Gregor, Kruse & Seidel, 2020)

Implementer for every principle: tool developers (us), or a venue that adopts the tool.

| DP | Aim | User | Context | Mechanism | Enactors | Rationale (evidence) |
|---|---|---|---|---|---|---|
| **DP1 Aspect-level matching** | Find people for every part of a project, not only its main topic | PhD students, authors, chairs and AEs, project leads | Projects that draw on several topics, inside one field or across fields | The LLM splits the text into 3–6 aspects the user can edit; semantic search per aspect; people ranked per aspect; the smallest team that covers every aspect | LLM (split), user (edits), OpenAlex semantic search, ranking code | Relevance is not limited to one topic (P1). Matching on the whole text returns the dominant topic, which is how a CS + psychology project goes unserved (S1) |
| **DP2 Diversity of experience** | Suggest a set that mixes career stages, without ranking anyone by fame | Chairs and AEs, authors suggesting reviewers, students choosing supervisors | Review requests concentrated on senior scholars | A career band (early, mid, senior) from public signals, shown with its evidence; order by fit only, citations barely count; every reviewer set mixes bands and includes at least one early-career person; supervisor mode filters by band | Ranking code, band rules | Professors want a set that is diverse by experience (P2). Ranking by reputation concentrates requests on the same people (Matthew effect: Merton, 1968) |
| **DP3 Backups through the network** | Always have fitting alternates when someone declines | Chairs and AEs, project leads | Invitations that are often declined | On a decline, offer 3 of the decliner's collaborators who also fit, and people from another group on the same aspect; show co-authors the AE shares with each candidate as a way to ask; the order stays by fit | Co-author network from OpenAlex; the AE makes the ask | We need more reviewers or collaborators in case of rejections (P3); people the chair knows say yes (M1). Candidate theory: weak ties (Granovetter, 1973), social capital (Nahapiet & Ghoshal, 1998) |
| DP4 Evidence-grounded recommendation | Every suggested person is real and can be checked | All users | Recommendations from public bibliographic data with occasional identity errors | Names come only from OpenAlex results; 3 evidence papers beside each name; the LLM writes the one-line "why" from those papers only | OpenAlex API, LLM (constrained) | LLMs alone can invent people and papers; users doubt AI recommendations (teammate's table) |
| DP5 Conflict screening | Suggested reviewers have no conflicts | Chairs and AEs, authors | Peer review | Remove co-authors of the submitting authors and same-institution people, with the reason shown; in author mode the network panel is off, because a personal tie is a conflict there | Co-author data, rules | Co-authors and friends undermine review integrity (teammate's table) |
| DP6 One engine, role views | Each user gets the view their task needs | Students, authors, chairs, project leads | From finding a supervisor to assigning reviewers | One ranking for everyone; a role switch changes only the filters and the view | Interface | The needs share one data set but differ in input and stage (teammate's table) |
| DP7 Human decides, public data, honest coverage | Users stay accountable and scholars are treated fairly | All users; the scholars recommended | Profiles mined from public OpenAlex data | A shortlist, never auto-assignment; public data only, no contact details; removal on request; every result says what was searched, and says so when nobody is close | Users, data pipeline | Publication data shows expertise, not review quality; mined data can feel intrusive (teammate's table). Editor notes on review quality: future work, kept out of ranking |

## What changed from the teammate's table, and why

- **Concept matching (their DP2)** became **DP1 aspect-level matching**: the professors' P1,
  and the main thing that sets us apart from teams 02, 11 and 12.
- **Fit, not fame (their DP6)** is folded into **DP2 diversity of experience** (P2). It keeps
  "no fame ranking" and adds the mix of career stages.
- **Acceptance-aware ranking (their DP5)** became **DP3 backups**. The referral idea stays.
  The acceptance score goes: OpenAlex has no reviewer records to predict it from, and it
  contradicts ordering by fit. The professors asked for backups, not for a prediction.
- **Graph database + agent (their DP1)** became **OpenAlex API + a constrained LLM**: this is
  how we actually build it.
- **Venue fit (their DP3)** is dropped: out of scope.
- **Their DP7 and DP8** are merged into DP7. Quality notes move to future work.

## Table 2. Evaluation set-up

| Element | Choice |
|---|---|
| Method | Technical experiment (Peffers et al., 2012) |
| Criterion | Effectiveness (Sonnenberg & vom Brocke, 2012): the tool reaches the aim of each principle |
| Setting | All of OpenAlex through the API, searching only work published before each test paper **[team to confirm: API or a local sample]** |
| Test data | About 50 recent IS papers, entered as if newly submitted, real authors hidden |
| Baselines | Keyword search (count of matching papers per author); citation-based ranking |

## Table 3. Evaluation of each principle

| DP | Question | Test | Metric | Target |
|---|---|---|---|---|
| DP1 | Does per-aspect matching find the right people? | Each held-out abstract, authors hidden | Recall@10 of the real authors (strict; co-authors reported separately) | Above both baselines |
| DP1 | Does the covering team look like real teams? | Held-out papers with 3+ authors | Share of real co-authors in the suggested team, each on an aspect | Report |
| DP2 | Are the career bands right? | About 10 scholars of known rank | Band accuracy | Report hits and misses |
| DP2 | Does the list mix experience? | Top 10 for each test paper | Share of early-career people, vs the citation baseline | Higher than the citation baseline |
| DP3 | Are fitting backups there when someone declines? | Remove the top person for each test paper; take their alternates | Share of cases with 3 alternates; their fit compared with the person removed | Report |
| DP4 | Are the "why" lines supported? | About 30 lines checked by hand against their 3 papers | Share fully supported | Report (aim: all) |
| DP4 | Are identities right? | Top 10 for about 10 test papers checked by hand | Share of people whose papers all belong to them | Report |
| DP5 | Does screening miss conflicts? | Top 10 for test papers checked by hand: same institution, advisor and student, split profiles | Missed conflicts per list | Report |

Why not "100% grounded" and "100% conflicts removed": both hold by construction (names come
from the database; the rule removes co-authors), so they test the code, not the principle.
The tests above look where the principle can actually fail.

**Scope and limit.** DP6 and DP7 are shown in the demo but not evaluated. A technical
experiment tests the tool in an artificial setting; whether invited reviewers accept more
often needs a later field study with editors and track chairs.

## References

- Gregor, S., Kruse, L. C., & Seidel, S. (2020). Research perspectives: The anatomy of a
  design principle. *Journal of the Association for Information Systems, 21*(6), 2.
- Granovetter, M. S. (1973). The strength of weak ties. *American Journal of Sociology, 78*(6).
- Merton, R. K. (1968). The Matthew effect in science. *Science, 159*(3810).
- Nahapiet, J., & Ghoshal, S. (1998). Social capital, intellectual capital, and the
  organizational advantage. *Academy of Management Review, 23*(2).
- Peffers, K., Rothenberger, M., Tuunanen, T., & Vaezi, R. (2012). Design science research
  evaluation. In *DESRIST 2012*, LNCS 7286 (pp. 398–410). Springer.
- Sonnenberg, C., & vom Brocke, J. (2012). Evaluations in the science of the artificial:
  Reconsidering the build-evaluate pattern in design science research. In *DESRIST 2012*,
  LNCS 7286 (pp. 381–397). Springer.

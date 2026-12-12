# People at the event: OpenAlex identities

Checked Sat 12 Dec 2026, about 19:10–19:30 UTC, with `python -m demo.people_check` (raw output:
`people_raw.json`) and by hand. Rule for this set: `README.md`, "Second set".

**How each id was checked.** For every name, OpenAlex author search with a few spellings; every
candidate whose name matches is listed with its works since 2015, the institutions printed on
those works, and which titles from the profile file
(`03_SOTA与主题调研/原始检索记录/02_评委与co-chair立场.md`) it holds. The main id is the one that
holds those titles and the right institutions. Then every 2019–26 work on the main id whose printed
institution is outside the person's known places was read, to find namesakes filed under it, and
the small same-name ids at the right institution were read, to find split-off pieces.

| Person | Role | Main id | ORCID | Titles from the profile file found | Institutions on 2019–26 works |
|---|---|---|---|---|---|
| Ahmed Abbasi | judge | `A5016943900` | 0000-0001-7698-7794 | 5 of 5 (Lexicons to LLMs, Pathways, Fairness metric or model, Getting Personal, Psychometric testbed) | Notre Dame, Virginia, Stevens (1) |
| Keng Leng Siau | judge | `A5013335372` | 0000-0001-8139-4467 | 5 of 6 | Missouri S&T, SMU, CityU Hong Kong |
| Youngjin Yoo | judge | `A5017579509` | 0000-0001-8548-3475 | 3 of 4 | Case Western, Temple, LSE, Warwick |
| Aron Lindberg | co-chair | `A5069474434` | 0000-0001-6920-6603 | 6 of 6 | Stevens, Case Western |
| Anna Sigríður Islind | co-chair | `A5065150090` | 0000-0002-4563-0001 | 3 of 6 | Reykjavík University, University West |
| Ke-Wei Huang | co-chair | `A5061690540` | 0000-0002-9932-6195 | 8 of 8 | NUS |
| Jeffrey V. Nickerson | teammate, professor | `A5084449778` | 0000-0001-8590-3898 | (not in the profile file) | Stevens |

## Problems found, per person

**Ahmed Abbasi.** Clean. Every 2019–26 work with a printed institution is at Notre Dame or
Virginia (one EMNLP 2025 paper also prints Stevens). More than 20 other "… Ahmed Abbasi" ids exist
(Fahad Ahmed Al-Abbasi, an Ahmed Abbasi at Air University `A5022987254`, …); none holds his work.

**Keng Leng Siau.** Two namesake items filed under his id: `W4411607524` "Bulletin WKU" (2025
dataset, a Kazakh school) and `W4404548466` (2022, Russian pedagogy journal). Split-off pieces at
SMU, 1–3 works each, all his: `A5142282930`, `A5148314569`, `A5161198345`, `A5133004078`
(the SMU repository and CEUR create these). 24 of his 2019–26 works print no institution; not read
one by one.

**Youngjin Yoo.** Namesakes filed under his id: `W7247605076` (2026, Korean text-mining study of
disaster volunteering, Kangwon National University) and `W7247776374` (2021, Korean study of
product lifecycle management, P&P Advisory). This is why OpenAlex lists Kangwon National
University as one of his last known institutions. Split-off pieces: `A5122281037` (same ORCID; one
2025 LSE paper on privacy-preserving decentralized learning, the Halo Harbour line) and
`A5103797351` (Temple, a 2006 proceedings). `W4402684821` prints Georgia Tech for him, but it is
his chapter with Kim and Alavi (affiliations swapped by the publisher), not a namesake. Other
"Youngjin Yoo" ids (Siemens Healthineers, Yonsei, Pai Chai, an entomologist) are different people.

**Aron Lindberg.** Clean. Only HICSS minitrack introductions print odd institutions.

**Anna Sigríður Islind.** Clean main id; most 2024–26 works are sleep research (Sleep Revolution),
which is hers. Split-off pieces, 1–2 works each: `A5159722466`, `A5168111194`, `A5159842990`,
`A5163632693`, `A5159960247` (IFIP prefaces, Halmstad repository, an OSF protocol).

**Ke-Wei Huang.** Clean main id. Split-off pieces: `A5137867388` (QO-Bench, Findings of ACL 2026,
on his CV) and `A5133608680`, which holds one of his papers (HICSS 2026, corporate default
prediction, NUS) and one namesake paper (`W7154332640`, robot task planning, Shandong Normal
University). "Kewei Huang" at Sichuan/Fudan, Sun Yat-sen and elsewhere are different people.

**Jeffrey V. Nickerson.** Clean main id. Split-off piece `A5154824809` holds his 2026 AISeL paper
"Machinic Vision" and a 1985 paper with his Hoboken address. "Jeffrey A. Nickerson" (UMass
Medical) is a different person. `A5112653215` (2026 OSF forecasts) is unclear and not counted.

## What this means on screen

- A run can only show one id per person. Split-off pieces are small, so the main id carries almost
  all of each person's work; a fragment rarely shows up on its own. If one does, the person appears
  twice: check `check_run.py`'s "SPLIT PROFILES ON SCREEN" line.
- The namesake items are old or off-topic, so they should not be chosen as evidence for an IS
  aspect. Every evidence paper shown beside these seven people in a saved run is checked by hand in
  `checks.md`.
- Chair runs use the main id only.
- **Yoo's institution.** On the `.5` drafts his card printed "Kangwon National University"
  (OpenAlex's last known institution, from the merged namesake). Pipeline `.7` takes the institution
  from the evidence papers when they agree, and every `.7` run that includes him shows **London
  School of Economics and Political Science**. His evidence papers in all four runs are his (AoM,
  SSRN, AISeL; checked by hand, `checks.md`); neither namesake work appears.

## Namesake works excluded from the paper rule

`W7247605076`, `W7247776374` (Yoo); `W4411607524`, `W4404548466` (Siau); `W7154332640` (Huang
fragment). Listed in `people_runs.py` as `NAMESAKE_WORKS`.

## Mentors and other professors

Not in the repo. To be added when the user names them.

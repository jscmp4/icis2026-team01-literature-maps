# ICIS 2026 Hackathon · Team 01 "Literature maps"

Research notes, plans and prototypes for Team 01 at the ICIS 2026 hackathon
"Building AI-Enabled Tools to Empower IS Researchers" (Lisbon, 12–13 Dec 2026).

**Team:** Bushra Alsulayyim, Lorenz Baum, Shichao Jia, Kinjalk Srivastava.

**Where we are (Sat 12 Dec):** the current plan is
[`05_团队方案/product_brief.html`](05_团队方案/product_brief.html) (product brief, draft 2):
describe a project, break it into aspects, and find the people whose recent work is closest
to each aspect, with the papers that put them there. Everything older is background.

## Use it with your own AI

The file [`AGENTS.md`](AGENTS.md) is written for AI assistants. It explains the project,
the current direction, what is decided and open, and where every file is.

- **Coding agents** (Claude Code, Codex CLI, Cursor, Copilot, Gemini CLI): clone the repo and
  open the folder. Most of them read `AGENTS.md` on their own; Claude Code reads it through
  `CLAUDE.md`. With Gemini CLI, tell it to read `AGENTS.md` first.

  ```
  git clone https://github.com/jscmp4/icis2026-team01-literature-maps.git
  ```

- **Chat assistants** (ChatGPT, Claude, Gemini on the web): give it the repo link, or upload
  `AGENTS.md` and the brief.

A good first prompt: *"Read AGENTS.md, then tell me where Team 01 stands and what is still open."*

Most of the early research notes are in Chinese. Ask your AI to translate or summarise them.
To read an `.html` page as it was designed, download it and open it in a browser.

## What's in here

| Folder | What it is | Language |
|---|---|---|
| `05_团队方案/` (team plan) | **Current.** `product_brief.html` = draft 2. `product_brief_v1.html` = draft 1. `index.html` = the older "Stream Bridge" build plan, now superseded | English |
| `06_field_cluster_map/` | Interactive map of 49,773 highly cited OpenAlex papers in 157 topic clusters, showing where fields share clusters | English |
| `03_SOTA与主题调研/` (SOTA and theme research) | Report on what the hackathon wants, the judges, and the state of AI research tools in 2025–26. `原始检索记录/` = raw search notes | Chinese; raw notes partly English |
| `04_跳出框架讨论/` (thinking outside the box) | Discussion draft on redesigning research incentives, plus a primer on three questions | Chinese |
| `02_brainstorm_20261211/` | Two brainstorm rounds with ChatGPT and Claude before the event. `00_综合.md` = synthesis | Chinese and English |
| `01_素材/` (materials) | Notes on similar hackathons | Chinese |
| `README_zh.md` | Shichao's original notes (schedule, links) | Chinese |

## Schedule (Lisbon time, WET)

Venue: Lisbon Congress Centre, Room 5A.

| When | What |
|---|---|
| Sat 12/12 13:00 | Opening, idea pitches, team formation |
| 14:15–16:45 | Sprint 1, stand-up at 16:45 |
| Sun 12/13 07:00 | Sprint 2 |
| **Sun 10:00** | **Submission: repo or link, 2-page insight brief, slides** |
| 10:15–12:15 | Team demos: 5-min pitch + 3-min live demo |
| 12:45 | Awards |
| Mon 12/14 16:30–18:00 | Showcase, selected teams only (Auditorium VI) |

## Contributing

- Teammates get write access as collaborators. Pull before you push.
- Put your own notes in `notes/<your-name>/` so nobody overwrites anyone.
- **Never commit API keys.** Copy `.env.example` to `.env` and put your OpenAlex key there;
  `.env` is ignored by git. Free keys: <https://openalex.org/settings/api>.
- This repo is public.

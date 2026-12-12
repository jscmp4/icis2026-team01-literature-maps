# Web app

Static HTML, CSS and JS, no build step and no library. It renders one `RunResult`
(see `app/CONTRACT.md`) and calls the API when a server is running.

| File | What |
|---|---|
| `index.html` | Page structure (from `notes/shichao/mock_ui.html`) |
| `app.css` | Look of the mock, plus aspect colours 5 and 6 (pink, amber) |
| `layout.js` | Hubs on a ring, people placed by fit, overlaps spread, co-author circles packed |
| `app.js` | Loading, drawing, role switch, live search |

## Opening it

- With the server: `python -m app.backend.server`, then http://127.0.0.1:8800.
- Without the API, from a static server (`.claude/launch.json` has `web-static` on port 8801):
  http://127.0.0.1:8801/web/index.html?run=../runs/demo.json
- Straight from disk (double-click `index.html`): the browser will not let the page read files,
  so drop a saved run on the page or use "Open run file…".

Without `?run=`, the page tries `/api/runs/demo`, then `../runs/demo.json`, then
`../fixtures/sample_run.json`. The "Sample data" banner shows only when the run has `"sample": true`.

## URL parameters

| Parameter | Effect |
|---|---|
| `run=<url>` | Load this RunResult file |
| `mode=supervisor\|reviewer\|collaborator` | Starting role (default reviewer) |
| `chair=1` or `chair=0` | Chair view on or off (default: on when the run has a chair) |
| `view=aspect\|circle\|list` | Starting view |
| `theme=light\|dark` | Colour scheme (the ◐ button switches it and remembers the choice) |
| `api=http://host:port` | API on another origin (the server must then allow CORS) |
| `cache=1` | Live runs send `use_cache_only: true` |

`window.ScholarFinder.load(runResult)` shows a run from the console or a test script.

## Rules the page follows

- Order is always the pipeline's order (`top`, `teams`); bands and conflicts only fade or strike.
- Big runs (more than 40 people on the map): the 4–5 closest people per aspect and every team
  member are faces; the rest are small dots. The circle view then shows only circles that
  contain one of those people, and says how many it hides.
- Aspect colours follow the order of `aspects` (a1 purple, a2 green, a3 coral, a4 blue,
  a5 pink, a6 amber). A new, unsearched aspect chip is grey until the next run.
- The thin-aspect note counts the people left in `top[aspect]` after the role's filter (conflicts
  removed in reviewer mode) and quotes `aspects[].searched`.
- Sample runs never send their made-up submitting-author or chair ids to the API, and get no
  OpenAlex links built from their ids.
- After changing a CSS or JS file, bump `?v=` in `index.html` so browsers do not keep the old one.

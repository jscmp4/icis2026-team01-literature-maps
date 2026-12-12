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
| `reveal=1` | Open a run with a `holdout` block already revealed |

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
- A different project (under half of its words shared with the loaded run's project) drops the
  loaded run's submitting authors before it runs, and says so; the chair stays. A reworded
  project keeps them.
- Runs with a `holdout` block (showcase runs made from a held-out paper) get a "Reveal the real
  authors" button. It gives the real authors a gold halo, an ink ring and a "real author" name tag on
  the map (a small dot becomes a face), marks their rows in the list, and shows a note: the paper
  (title, venue, year), "Found n of m real authors" with each found author's rank, and "Not found"
  for the rest. The best-ranked found author is selected. Real authors are never hidden in the
  circle view. If the real authors were entered as submitting authors, the note says so rather than
  claiming they were hidden. Loading another run hides the reveal again.
- Public copy (`deploy/public_server.py`): after `/api/runs` answers, the page also reads
  `/api/health` (a failure there is ignored). With `"live": false` the header pill says "examples
  only" (the server's `message` is its tooltip), Find people is off with that message beside it,
  the author pickers show the message instead of searching, and the menu reads "Examples…" when
  `"public": true`. With `"public": true, "live": true` the `privacy_note` shows under the project
  box before anyone types, and the box takes at most `max_project_chars`. The team's own server
  sends none of these fields, so nothing changes there. Refusals (429, 503) show the server's
  `error` text and leave the header as it is. The public copy streams long runs (HTTP 200 at once,
  spaces, then the JSON), so a body `{"error": …}` without `schema` that arrives with HTTP 200 is
  shown as an error too, with no fallback. Without a `demo` run, the page opens the server's
  first saved run.
- While a live run works, the results still on screen (stats, map, team, paths) are dimmed.
  If any API call finds no server, the header switches to "server: not running" at once.
- After changing a CSS or JS file, bump `?v=` in `index.html` so browsers do not keep the old one.

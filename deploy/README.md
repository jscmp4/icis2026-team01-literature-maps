# Scholar finder: the public copy on Fly.io

Public URL: **https://scholar-finder-icis.fly.dev** (Fly app `scholar-finder-icis`, region
`lhr`, one machine). It is separate from the personal site (Fly app `shichaojia`, Cloudflare
DNS), which this folder never touches.

Two modes, one server (`public_server.py`):

| Mode | Image | What visitors get |
|---|---|---|
| Examples only (milestone 1, live since Sat 12 Dec ~19:53 UTC) | `Dockerfile.static`, `fly.static.toml` | The web app and the example runs in `public_runs.txt`. The header says "examples only"; Find people is off. No pipeline, no keys, 37 MB. |
| Live (milestone 2, deployed; **live runs switched off** night of 12 Dec with `LIVE_RUNS=0`) | `Dockerfile`, `fly.toml` | The same, plus live runs: paste a project, get aspects and people. Needs the two keys as Fly secrets. A fresh run takes about 250 s (measured 12 Dec), and the page gives up at 300 s, so the public copy now shows examples only. |
| Front + gpubox worker (prepared, **not in use**) | `Dockerfile.static`, `fly.front.toml` | The same as live, but the searches run on the team's gpubox (72 s a fresh run). Needs Tailscale Funnel; see below. |

Live search for the demo runs on the gpubox and is reachable from our own devices only, over
Tailscale: see "Live search for our own devices" below.

All commands below run in PowerShell **from the repo root** (`H:\stevens\ICIS Hackathon`).

## What goes public, and what never does

- `Dockerfile.dockerignore` is an allowlist: only `app/web/`, `app/backend/`, `prompts/`,
  `app/fixtures/sample_run.json`, `app/runs/*.json` and three files from `deploy/` are sent to
  the builder (about 1.5 MB). `.env`, `data/cache/`, notes and everything else stay on this machine.
- Only the runs named in `public_runs.txt` go into the image (`pick_runs.py` checks each one
  is a RunResult). Now: `demo`. Showcase runs name real scholars: add one only after the main
  session confirms it passed its hand check, then redeploy.
- Keys are Fly secrets: never in the image, `fly.toml` or git. The examples-only image has none.
- The server logs method, path, status and an 8-character hash of the client network. It never
  logs project text, queries or keys. Error messages to the browser are plain sentences with no
  exception text. Project text sits in the run caches on the machine's disk until the next
  restart or deploy.

## One-time setup (done on 12 Dec)

```powershell
fly auth login
```
```powershell
fly apps create scholar-finder-icis --org personal
```

`fly auth whoami` shows who is logged in. The app already exists, so skip `fly apps create`.

## Milestone 1: examples only

```powershell
fly deploy . --config deploy/fly.static.toml --dockerfile deploy/Dockerfile.static --ignorefile deploy/Dockerfile.dockerignore --ha=false
```

`--ha=false` keeps it to one machine: the limits and the OpenAlex pacing live in that one process.
This is also the fallback if live runs misbehave: it replaces the live image within a minute.

## Milestone 2: live runs

1. Set the two keys as Fly secrets, read from `.env` without showing them (`--stage` saves them
   for the next deploy without restarting anything). The pipe runs in `cmd`, because a
   PowerShell 5.1 pipe puts a byte-order mark before the first name and Fly refuses it:

   ```powershell
   cmd /c "findstr /r /c:^OPENALEX_API_KEY= /c:^OPENROUTER_API_KEY= .env | fly secrets import -a scholar-finder-icis --stage"
   ```

   `fly secrets list -a scholar-finder-icis` then shows both names as Staged (digests only).

2. Tonight only, while today's free OpenAlex budget is spent (it resets 00:00 UTC), let live runs
   use the key's prepaid credit (the user chose this on 12 Dec; about $0.014 per run):

   ```powershell
   fly secrets set OPENALEX_ALLOW_PREPAID=1 -a scholar-finder-icis --stage
   ```

   Take it back once the daily budget is enough (this restarts the machine):

   ```powershell
   fly secrets unset OPENALEX_ALLOW_PREPAID -a scholar-finder-icis
   ```

3. Deploy the live image (it bakes the BAAI/bge-small-en-v1.5 model in at build time):

   ```powershell
   fly deploy . --config deploy/fly.toml --dockerfile deploy/Dockerfile --ignorefile deploy/Dockerfile.dockerignore --ha=false
   ```

4. Check:

   ```powershell
   curl.exe -s https://scholar-finder-icis.fly.dev/api/health
   ```
   ```powershell
   fly logs -a scholar-finder-icis
   ```

   `/api/health` says `"live": true`. The startup log lists the limits and the budget left. If
   live runs are off, its `mode:` line says why (for example `missing OPENROUTER_API_KEY`).

The deploy copies `app/backend/` and `prompts/` as they are in the working tree at that moment,
committed or not. Deploy after the pipeline freeze.

## Limits on live runs

Set in `fly.toml` `[env]`. Change a value there and redeploy, or override one with
`fly secrets set NAME=value -a scholar-finder-icis` (restarts the machine).

| Setting | Value | What it does |
|---|---|---|
| `MAX_PROJECT_CHARS` | 2000 | Longer project text is refused (413). Aspects: at most 6, names 80 and search texts 400 characters. At most 5 submitting authors. |
| `IP_RUNS_PER_HOUR`, `IP_RUNS_PER_DAY` | 10, 25 | Per client network, from the `Fly-Client-IP` header (set by Fly's proxy; a forged one is overwritten, checked 12 Dec). IPv6 is grouped by /64. Everyone on the venue Wi-Fi shares one network. |
| `DAILY_RUNS` | 60 | All visitors together, per UTC day (chosen by the user on 12 Dec). |
| `DAILY_LLM_USD` | 15 | Live calls stop after this much LLM spend in the UTC day (the larger of this server's own count and the OpenRouter key's daily spend). |
| `OPENALEX_FLOOR_USD` | 0.05 | Runs stop when the OpenAlex key's daily budget falls below this, so prepaid credit is never used unless `OPENALEX_ALLOW_PREPAID=1`. |
| `MAX_WAITING` | 4 | One run works at a time, in arrival order (keeps OpenAlex at 1 semantic request per second); 4 more may wait, others get "try again in a minute". |
| Aspect splits | 20 per network per hour, 150 a day, 3 at once | One LLM call each. |
| Author search | 40 per network per hour, 200 a day | About $0.001 of OpenAlex each. |

Counters live in memory, so a restart or deploy resets them. Every refusal says the example runs
still work, and they do. A run that is admitted answers HTTP 200 at once and sends a space every
15 s until its JSON is ready, so Fly's proxy never closes it as idle. A visitor who leaves while
queued costs nothing.

Measured cost of one new project (12 Dec): OpenAlex $0.014 (about 80 calls), LLM about $0.23
(Claude Opus 5.5, low effort, 1 split + about 8 why-line batches), so about $0.24 a run.
60 runs a day ≈ $14 (LLM about $14, OpenAlex about $0.85). Time: 31 s on this PC. On Fly's one dedicated core, expect about 45–70 s.
The embedding is CPU-bound, and the first runs also fill an empty cache.

## Recommended before many people use it

- **A separate OpenRouter key for this app, with a daily limit that includes BYOK.** This
  account sends Anthropic models through BYOK (your own Anthropic key), so OpenRouter reports
  $0 per call. The current key's $50 limit has "include BYOK in limit" off, so it does not cap
  anything: on 12 Dec it showed BYOK spend of $8.77 that day and credit spend of $0. On
  openrouter.ai → Keys → Create key: credit limit about $15, reset daily, include BYOK usage in
  the limit. Also set a spend limit on the Anthropic key or workspace that BYOK uses. Then put the
  new key in `deploy/.env.public` (git-ignored, never uploaded) as `OPENROUTER_API_KEY=...` and run
  (this restarts the machine with the new key):

  ```powershell
  cmd /c "type deploy\.env.public | fly secrets import -a scholar-finder-icis"
  ```

- **A separate OpenAlex key** (any teammate's free key has its own $1/day). Today the public copy
  shares the team's key, so visitors and the team's evaluation reruns draw on one daily budget.

## Day-to-day switches

| To | Run |
|---|---|
| Turn live runs off, keep the examples | `fly secrets set LIVE_RUNS=0 -a scholar-finder-icis` |
| Turn them back on | `fly secrets unset LIVE_RUNS -a scholar-finder-icis` |
| Add an example run | add its name to `deploy/public_runs.txt`, then the deploy command for the current mode |
| See what is happening | `fly logs -a scholar-finder-icis` and `fly status -a scholar-finder-icis` |

## Optional: run the searches on the gpubox (prepared, not in use)

> Port 8443 on the gpubox is now taken by the tailnet-only live search (next section). If you
> ever use this option, give Funnel port 10000 instead of 8443 in the commands below.

Measured 12 Dec with the same project: a fresh run took 250 s on the Fly machine
(performance-1x) and 72 s on the team's gpubox (Ryzen 5 5600, CPU embedding). Embedding about
2,400 papers per new project is the slow part, and the page gives up after 300 s, so on Fly a
visitor queued behind a fresh run can time out. `public_server.py` can split the work in two:

- **Worker** on the gpubox: `~/side-project/scholar-finder-worker/`. It holds the frozen pipeline
  (commit 7de5208), its own uv venv, and a `.env` (chmod 600) with the two keys and a random
  `WORKER_TOKEN`. It listens on 127.0.0.1:8811 only. Without the token it answers
  `{"ok": true}` on `GET /api/health` and 403 to everything else. Its README covers start,
  stop and cleanup.
- **Front** on Fly: `Dockerfile.static` with `fly.front.toml` (shared-cpu-1x, 256 MB). It
  serves the page and the examples, applies the limits, and forwards live calls with the
  token and the visitor's network key. It holds no API keys. It checks the worker every
  20 s and again before counting a run; while the worker is unreachable, the site shows
  examples only.

Status on 12 Dec: the worker is set up and has been tested (one fresh run, 72 s), but it is
**stopped**, because the tailnet does not allow Funnel. Port 8443 was never opened. The
front and the worker were tested together locally only: token gate, forwarding, limits,
fallback while the worker is down. The path through Funnel has not been tested.

To switch over:

1. Allow Funnel for the tailnet: in the Tailscale admin console, Access controls, add a
   `nodeAttrs` entry with `"attr": ["funnel"]` that covers the gpubox. The link that
   `tailscale funnel` prints does the same.
2. On the gpubox, start the worker and open only port 8443 to it. Port 443 (voice-lens)
   stays tailnet-only:

   ```bash
   tmux new -d -s scholar-finder ~/side-project/scholar-finder-worker/run_worker.sh
   tailscale funnel --bg --https=8443 http://127.0.0.1:8811
   tailscale funnel status          # shows the https://<machine>.<tailnet>.ts.net:8443 address
   ```

3. On this PC, in **Git Bash** (no BOM, and the token is never shown), give Fly the token
   and the address, and take the keys off Fly:

   ```bash
   ssh gpubox "grep '^WORKER_TOKEN=' ~/side-project/scholar-finder-worker/.env" | fly secrets import -a scholar-finder-icis --stage
   fly secrets set WORKER_URL=https://<machine>.<tailnet>.ts.net:8443 -a scholar-finder-icis --stage
   fly secrets unset OPENALEX_API_KEY OPENROUTER_API_KEY OPENALEX_ALLOW_PREPAID -a scholar-finder-icis --stage
   fly deploy . --config deploy/fly.front.toml --dockerfile deploy/Dockerfile.static --ignorefile deploy/Dockerfile.dockerignore --ha=false
   ```

4. Check `https://scholar-finder-icis.fly.dev/api/health` for `"live": true`, then run one
   project from the page.

To go back: run `fly secrets unset WORKER_URL WORKER_TOKEN -a scholar-finder-icis --stage`,
then do milestone 2 again. On the gpubox, run `tmux kill-session -t scholar-finder` and
`tailscale funnel --https=8443 off`.

## Live search for our own devices: gpubox over Tailscale (in use since 12 Dec night)

The public copy shows examples only. For the demo and Q&A, the full local app runs on the
gpubox, and only devices logged in to our tailnet can open it. No Funnel, nothing public, no
load on the presenting laptop.

- **What runs:** `app.backend.server` (the same web page, all 16 saved runs in `app/runs/`,
  live search) from `~/side-project/scholar-finder-worker/` on the gpubox, the frozen pipeline
  `2026-12-12.7` (commit 7de5208), keys from that folder's `.env`, LLM through OpenRouter. It
  listens on 127.0.0.1:8820 only.
- **The way in:** `tailscale serve` on https port 8443, tailnet only. Port 443 (voice-lens) is
  untouched. `tailscale serve status` on the gpubox prints the address,
  `https://<gpubox>.<tailnet>.ts.net:8443/`.
- **Speed, measured 12 Dec night:** a new project through that address took 42 s; saved runs
  open at once.

**On another device:** start Tailscale and log in to the same account, then open
`https://<gpubox>.<tailnet>.ts.net:8443/` in a browser. If it does not load, check that
Tailscale says Connected and that the gpubox shows as online in `tailscale status`.

**On the gpubox** (`ssh gpubox`):

| To | Run |
|---|---|
| Check it | `tmux ls` (session `scholar-tailnet`), `curl -s http://127.0.0.1:8820/api/health`, `tailscale serve status` |
| Start it | `tmux new -d -s scholar-tailnet ~/side-project/scholar-finder-worker/run_tailnet.sh`, then `tailscale serve --bg --https=8443 http://127.0.0.1:8820` |
| Stop it | `tmux kill-session -t scholar-tailnet` and `tailscale serve --https=8443 off` |
| Update the page or runs | from this PC, Git Bash, repo root: `git ls-files app/web app/runs app/fixtures \| tar -cf - -T - \| ssh gpubox 'cd ~/side-project/scholar-finder-worker && tar -xf -'` (the page reloads files; restart only after a backend change) |
| Read the log | `tail -f ~/side-project/scholar-finder-worker/logs/tailnet-*.log` |

After the event, stop it, and set `OPENALEX_ALLOW_PREPAID` back to 0 in `run_tailnet.sh`.

## Optional: your own domain (for example scholar.shichaojia.com)

```powershell
fly certs add scholar.shichaojia.com -a scholar-finder-icis
```

In Cloudflare (shichaojia.com → DNS → Records) add one record and leave the others alone:
type `CNAME`, name `scholar`, target `scholar-finder-icis.fly.dev`, proxy status **DNS only**
(grey cloud, so Fly can issue the certificate). Then wait for the certificate:

```powershell
fly certs check scholar.shichaojia.com -a scholar-finder-icis
```

## After the event

| To | Run |
|---|---|
| Keep the examples online, cheaply (~$2/month) | the milestone 1 deploy command |
| Remove the keys from Fly | `fly secrets unset OPENALEX_API_KEY OPENROUTER_API_KEY OPENALEX_ALLOW_PREPAID -a scholar-finder-icis` |
| Stop it (URL stops answering, nothing deleted) | `fly scale count 0 -a scholar-finder-icis --yes` |
| Start it again | `fly scale count 1 -a scholar-finder-icis` |
| Delete the app for good (cannot be undone) | `fly apps destroy scholar-finder-icis` |

Also revoke the app's own OpenRouter key on openrouter.ai once it is no longer needed. The live
machine (performance-1x, 2 GB) costs roughly $1 a day while it runs, the examples-only one a few
cents.

## Files

| File | What |
|---|---|
| `public_server.py` | The server: static files, example runs, live API with every guard above. Stdlib only until live runs are on. |
| `public_runs.txt` | Which saved runs are public |
| `pick_runs.py` | Build step: copies and checks the listed runs |
| `Dockerfile` / `fly.toml` | Live image (pipeline, model baked in) and its Fly config (performance-1x, 2 GB, limits). Deployed. |
| `Dockerfile.static` / `fly.static.toml` | Examples-only image and config (shared-cpu-1x, 256 MB) |
| `Dockerfile.static` / `fly.front.toml` | The front for the gpubox worker (shared-cpu-1x, 256 MB, limits). Not in use. |
| `Dockerfile.dockerignore` | Allowlist of what the builder receives (passed with `--ignorefile`) |

## Testing it locally

```powershell
python deploy/public_server.py --port 8810
```

That gives examples only on http://127.0.0.1:8810. For live public mode with the keys from
`.env` (the LLM backend is forced to OpenRouter, never the `claude` CLI), set `PUBLIC_MODE`:

```powershell
$env:PUBLIC_MODE = "1"; python deploy/public_server.py --port 8811
```

A front and a worker on one PC (any token works for a local test; the worker reads the keys
from `.env`):

```powershell
$env:PUBLIC_MODE = "1"; $env:WORKER_TOKEN = "local-test-token"; python deploy/public_server.py --port 8821
$env:PUBLIC_MODE = "1"; $env:WORKER_TOKEN = "local-test-token"; $env:WORKER_URL = "http://127.0.0.1:8821"; python deploy/public_server.py --port 8820
```

Run each command in its own PowerShell window, then open http://127.0.0.1:8820.

Tested on 12 Dec in public mode: one live run end to end from the page (31 s, OpenAlex $0.014);
the per-network limit (4th run in an hour refused with 429, another network still served); a
refused run with the example run still opening from the menu; over-long text (413); spent
OpenAlex budget (429); queue order, a full queue (503), a visitor leaving while queued (run
skipped) and a failing run (plain message, key scrubbed from the log) with a stand-in pipeline.

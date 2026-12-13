# Pitch and demo videos

Two pages, each rendered to MP4 frame by frame, with the voice recorded by us:

- `demo.html`: **the product demo** (about 1 minute). The real web app from `app/web`, loaded
  with a saved real run (`app/runs/showcase_story.json`), inside a browser window. A script moves
  the cursor (copy an abstract, paste it, press Find people), shows the app's own steps and
  messages, zooms the camera, and adds a caption for each feature.
- `pitch.html`: motion graphics for the story before and after the demo (intro: the story, the
  problem, the engine; outro: evaluation, rules, close). Other teammates own this part.

| File | What |
|---|---|
| `demo.html` | Product demo. `BEATS` = narration and default lengths; `CAPS` = on-screen captions; `CFG` = run, person clicked, name; `planRaw()` = every cursor, camera and app move |
| `pitch.html` | All pitch scenes. `SCRIPT` holds the narration and default beat lengths; `CFG` holds the product name, repo and evaluation numbers |
| `render.mjs` | Renders a page to MP4 frame by frame (Node 22+, Chrome or Edge, ffmpeg; no npm packages). It serves the repo root on a private port |
| `takes/` | Your voice recordings and their timings (git-ignored) |
| `out/` | Rendered videos (git-ignored) |

## The product demo

Open http://127.0.0.1:8803/video/demo.html (the `video` server in `.claude/launch.json`, or
`python -m http.server 8803 --bind 127.0.0.1` from the repo root). It must be served over http
from the repo root: the app sits in a same-origin iframe. Same keys as below, including R to
record the voice. Render:

```
node video/render.mjs --page demo.html
node video/render.mjs --page demo.html --timing video/takes/timing_demo.json --audio video/takes/voice_demo.webm
```

### AI voice-over (ElevenLabs)

`voice.mjs` has ElevenLabs read the whole narration (the `say` lines in `BEATS`) in **one take**, so
the delivery runs on without restarting at every line. It asks for character timestamps, cuts the
take halfway through the pause between lines, fits each beat to its line (the beat's cursor and
camera moves stretch or shrink with it), lays the pieces on one track and renders the MP4:

1. Put `ELEVENLABS_API_KEY=...` in the repo's `.env` (git-ignored; never commit it).
2. `node video/voice.mjs --list-voices` and pick a voice. The team chose **Eric** (smooth,
   trustworthy, American).
3. `node video/voice.mjs --voice Eric --model eleven_v4 --render` → `video/out/demo_ai.mp4`.

One take is about 880 characters; the free plan gives 10,000 a month. The take is cached in
`video/takes/tts/`; any change to the text or settings voices the whole take again. Settings:
`--stability 0.45` (lower = more expressive, higher = steadier; raise it if you hear stutters),
`--style 0.15`, `--speed 1.0`, `--min 0.8` (shortest a beat may get, as a share of its default).
`--per-line` voices each line on its own (choppier). `--provider local` uses a Windows voice instead
(no key, robotic) to check timing.

What is real and what is staged: every name, paper, aspect, number and screen comes from the app
and a real pipeline run (made from the cache in 6.1 s; the stats card says so). The click on
"Find people" does not call the server: the page shows the app's own step and message states on
a timer that matches that run (about 6 s), then loads the saved run. The source bar ("Showing …
from ../runs/…") is hidden.

## Look at the pitch

Open http://127.0.0.1:8803/video/pitch.html (same server).

Keys: Space play/pause · → next beat · ← previous · S script with timings · P prompter ·
C captions · M hold each beat until → · R record voice · Home restart.
The menu at the bottom left picks the part: all, intro or outro.

## Change the words or numbers

- Narration: edit `SCRIPT` in `pitch.html`. Each scene has beats; each beat is one line
  of narration plus the animations that go with it.
- Product name and repo: `CFG.name`, `CFG.repo`.
- Evaluation: `CFG.eval` (`n` papers, `ours` and `base` in percent). Until they are filled in,
  the screen shows a red **TBD**, so a draft cannot pass for a result.

## Record the voice

1. Open the page in Chrome or Edge, from `http://127.0.0.1` (the microphone needs it), and choose
   the part (intro or outro). A headset mic is fine; a quiet room matters more.
2. Press **R**. After 3-2-1 the animation starts and the prompter shows your line.
3. Say the line, then press **→**. Each beat waits for you, so speak at your own pace.
   Press → after the last line to finish.
4. Click **Play back** to hear it with the picture. Not good? Press R again.
5. Download `voice_<part>.webm` and `timing_<part>.json` into `video/takes/`.

## Render

```
node video/render.mjs --part intro --timing video/takes/timing_intro.json --audio video/takes/voice_intro.webm
node video/render.mjs --part outro --timing video/takes/timing_outro.json --audio video/takes/voice_outro.webm
```

Output: `video/out/intro.mp4`, `video/out/outro.mp4`, 1920×1080, 30 fps. Without `--timing`
and `--audio` it renders the default lengths, silent, to `out/<part>_default.mp4`.
`--from 50 --to 70` renders a slice; `--cap` burns in the script as captions.
Rendering takes about 4 minutes per minute of video (measured: 8 frames a second on this laptop).

## The demo in the middle

Record the real app on cached data, so nothing depends on the venue Wi-Fi: Windows
Snipping Tool (Win+Shift+R, region, microphone on) or OBS, at 1920×1080 if possible. Follow the
demo script in `05_团队方案/product_brief.html`. Speak while you click, or record silent and
add the voice later.

## Put the three together

```
ffmpeg -i video/out/intro.mp4 -i demo.mp4 -i video/out/outro.mp4 -filter_complex "[1:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0xf6f6f3,fps=30,setsar=1[d];[0:v][0:a][d][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k video/out/pitch_final.mp4
```

All three files need a sound track (render the intro and outro with `--audio`).

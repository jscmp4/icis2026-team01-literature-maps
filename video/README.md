# Pitch video

Motion graphics for the recorded pitch: an **intro** before the app demo (the story, the
problem, how the engine works) and an **outro** after it (evaluation, rules, close). The demo
in the middle is a screen recording of the real app. Everyone speaks over it; nobody animates.

| File | What |
|---|---|
| `pitch.html` | All scenes. `SCRIPT` holds the narration and default beat lengths; `CFG` holds the product name, repo and evaluation numbers |
| `render.mjs` | Renders the page to MP4 frame by frame (Node 22+, Chrome or Edge, ffmpeg; no npm packages) |
| `takes/` | Your voice recordings and their timings (git-ignored) |
| `out/` | Rendered videos (git-ignored) |

## Look at it

Start the `video` server in `.claude/launch.json`, or run
`python -m http.server 8803 --directory video` and open http://127.0.0.1:8803/pitch.html.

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

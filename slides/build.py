"""Pack the pitch deck into one HTML file that runs anywhere, offline: images and the demo video
are embedded, so the file can be sent as is (WhatsApp, email, USB stick).

    python slides/build.py                                   # video/out/demo_ai_eric.mp4
    python slides/build.py --video video/out/other_take.mp4
    -> slides/out/Scholar_Finder_pitch.html

The output is committed (slides/.gitignore keeps only it from out/), so after a rebuild commit it
too: teammates download the latest deck from GitHub.

Open it in Chrome or Edge. Keys: → next, ← back, F fullscreen, N notes, P play/pause.
"""
from __future__ import annotations

import argparse
import base64
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MIME = {".png": "image/png", ".svg": "image/svg+xml", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".webp": "image/webp"}


def data_uri(path: Path) -> str:
    mime = MIME.get(path.suffix.lower())
    if not mime:
        sys.exit(f"unknown image type: {path}")
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", default=str(ROOT / "video" / "out" / "demo_ai_eric.mp4"))
    ap.add_argument("--out", default=str(HERE / "out" / "Scholar_Finder_pitch.html"))
    args = ap.parse_args()

    html = (HERE / "index.html").read_text(encoding="utf-8")

    def inline(m: re.Match) -> str:
        p = HERE / m.group(1)
        if not p.is_file():
            sys.exit(f"missing asset: {p}")
        return f'src="{data_uri(p)}"'
    html, n_img = re.subn(r'src="(assets/[^"]+)"', inline, html)

    video = Path(args.video)
    slot = '<script id="video-b64" type="text/plain"></script>'
    if slot not in html:
        sys.exit("video slot not found in index.html")
    if video.is_file():
        b64 = base64.b64encode(video.read_bytes()).decode("ascii")
        html = html.replace(slot, f'<script id="video-b64" type="text/plain">{b64}</script>')
        vid_note = f"{video.name} ({video.stat().st_size / 1e6:.1f} MB)"
    else:
        vid_note = f"NO VIDEO: {video} not found; the demo slide will say so"

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB  ({n_img} images, video: {vid_note})")


if __name__ == "__main__":
    main()

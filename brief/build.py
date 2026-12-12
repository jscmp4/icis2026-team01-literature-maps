"""Build the insight brief: insight_brief.md -> insight_brief.html -> insight_brief.pdf (A4).

    python brief/build.py            # HTML + PDF, then report the page count (must be 2)
    python brief/build.py --html     # HTML only

Needs the `markdown` and `pypdf` packages and Microsoft Edge or Google Chrome (headless print).
HTML comments in the Markdown are editor notes; they are dropped from the HTML and the PDF.
"""
from __future__ import annotations

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import markdown

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "insight_brief.md"
CSS = HERE / "brief.css"
HTML = HERE / "insight_brief.html"
PDF = HERE / "insight_brief.pdf"

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome", "chromium", "microsoft-edge",
]


def build_html() -> None:
    text = SRC.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    body = markdown.markdown(text, extensions=["tables", "md_in_html", "smarty"],
                             output_format="html5")
    head, sep, rest = body.partition("</header>")
    body = head + sep + '\n<div class="cols">\n' + rest + "\n</div>\n"
    title = re.search(r"<h1>(.*?)</h1>", body).group(1)
    title = re.sub(r"<[^>]+>", "", title)
    html = ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            f"<title>{title}</title>\n<style>\n{CSS.read_text(encoding='utf-8')}</style>\n"
            f"</head>\n<body>\n{body}</body>\n</html>\n")
    HTML.write_text(html, encoding="utf-8")
    print(f"wrote {HTML.name}")


def find_browser() -> str:
    for b in BROWSERS:
        if pathlib.Path(b).exists() or shutil.which(b):
            return b
    sys.exit("No Edge or Chrome found: open insight_brief.html and print it to PDF (A4, no headers).")


def build_pdf() -> None:
    browser = find_browser()
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([browser, "--headless=new", "--disable-gpu", f"--user-data-dir={profile}",
                        "--no-pdf-header-footer", "--print-to-pdf-no-header",
                        f"--print-to-pdf={PDF}", HTML.as_uri()],
                       check=True, capture_output=True, timeout=120)
    from pypdf import PdfReader
    n = len(PdfReader(str(PDF)).pages)
    print(f"wrote {PDF.name}: {n} page(s)" + ("" if n == 2 else "  <-- must be 2: shorten the text"))
    check_scale()


def check_scale() -> None:
    """Chrome silently shrinks every page when something is wider than the page (a wide table).
    Warn if the body text in the PDF is smaller than the CSS asks for."""
    try:
        import fitz  # PyMuPDF, optional
    except ImportError:
        return
    sizes: dict[float, int] = {}
    for page in fitz.open(str(PDF)):
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    if "Cambria" in span["font"]:
                        size = round(span["size"], 1)
                        sizes[size] = sizes.get(size, 0) + len(span["text"])
    body = max(sizes, key=sizes.get) if sizes else 0
    want = float(re.search(r"font: ([\d.]+)pt/[\d.]+ var\(--serif\)", CSS.read_text(encoding="utf-8")).group(1))
    print(f"body text {body} pt (CSS {want} pt)" + ("" if body >= want - 0.15 else
          "  <-- page was shrunk to fit: something (usually a table) is wider than the page"))


if __name__ == "__main__":
    build_html()
    if "--html" not in sys.argv:
        build_pdf()

#!/usr/bin/env python3
"""
md_to_pdf.py — turn a Markdown file into a polished, print-ready HTML + PDF.

Pipeline:  markdown --(pandoc)--> HTML fragment --(themed wrapper)--> .html
           .html --(headless Chrome)--> .pdf --> verify (page count)

The design lives in assets/theme.css (a print-first, leadership-grade theme).
This script is the mechanical, deterministic part — it does NOT make design
choices at runtime, so every document comes out consistent. To restyle, edit
theme.css or pass --accent.

Dependencies: pandoc (md->HTML) and Google Chrome / Chromium (HTML->PDF).

Usage:
  python md_to_pdf.py REPORT.md
  python md_to_pdf.py REPORT.md --accent "#1d4ed8" --title "Q3 Review"
  python md_to_pdf.py REPORT.md --page a4 --out /tmp/report.pdf
  python md_to_pdf.py REPORT.md --html-only      # skip PDF (just the .html)
"""
from __future__ import annotations  # allow "str | None" annotations on Python 3.7+

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
THEME_CSS = SCRIPT_DIR.parent / "assets" / "theme.css"


def fail(msg: str) -> None:
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(1)


def find_chrome() -> str | None:
    """Locate a Chrome/Chromium binary across macOS, Linux, and $CHROME_PATH."""
    if os.environ.get("CHROME_PATH") and Path(os.environ["CHROME_PATH"]).exists():
        return os.environ["CHROME_PATH"]
    mac_apps = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for p in mac_apps:
        if Path(p).exists():
            return p
    for name in ("google-chrome", "google-chrome-stable", "chromium",
                 "chromium-browser", "chrome", "microsoft-edge"):
        found = shutil.which(name)
        if found:
            return found
    return None


def derive_title(md_text: str, override: str | None) -> str:
    if override:
        return override
    m = re.search(r"^#\s+(.+)$", md_text, re.MULTILINE)
    return m.group(1).strip() if m else "Document"


def md_to_html_fragment(md_path: Path) -> str:
    """Use pandoc to convert GitHub-flavored Markdown to an HTML fragment."""
    if not shutil.which("pandoc"):
        fail("pandoc not found. Install it (macOS: `brew install pandoc`) and retry.")
    try:
        out = subprocess.run(
            ["pandoc", str(md_path), "-f", "gfm", "-t", "html5",
             "--no-highlight", "--wrap=none"],
            capture_output=True, text=True, check=True,
        )
    except subprocess.CalledProcessError as e:
        fail(f"pandoc failed: {e.stderr.strip()}")
    return out.stdout


def build_html(fragment: str, title: str, accent: str | None,
               accent_deep: str | None, page: str) -> str:
    theme = THEME_CSS.read_text()
    overrides = []
    if accent:
        overrides.append(f"--accent: {accent};")
    if accent_deep:
        overrides.append(f"--accent-deep: {accent_deep};")
    elif accent:
        # Derive a darker accent for link/strong text if only --accent was given.
        overrides.append(f"--accent-deep: {accent};")
    root_override = f":root {{ {' '.join(overrides)} }}" if overrides else ""
    page_override = ""
    if page.lower() == "a4":
        page_override = "@page { size: A4; }"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{title}</title>
<style>
{theme}
{root_override}
{page_override}
</style>
</head>
<body>
<div class="doc">
{fragment}
</div>
</body>
</html>
"""


def render_pdf(html_path: Path, pdf_path: Path) -> None:
    chrome = find_chrome()
    if not chrome:
        fail("Chrome/Chromium not found. Install Chrome, or set CHROME_PATH. "
             "(HTML was still written — open it and Print to PDF manually.)")
    cmd = [
        chrome, "--headless", "--disable-gpu", "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        "--virtual-time-budget=10000",   # let webfonts load before printing
        html_path.as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not pdf_path.exists():
        fail(f"Chrome PDF render failed:\n{proc.stderr.strip()}")


def page_count(pdf_path: Path) -> str:
    """Best-effort page count for the completion message."""
    if shutil.which("pdfinfo"):
        try:
            out = subprocess.run(["pdfinfo", str(pdf_path)],
                                 capture_output=True, text=True, check=True).stdout
            m = re.search(r"Pages:\s+(\d+)", out)
            if m:
                return f"{m.group(1)} pages"
        except subprocess.CalledProcessError:
            pass
    if sys.platform == "darwin" and shutil.which("mdls"):
        try:
            out = subprocess.run(
                ["mdls", "-name", "kMDItemNumberOfPages", str(pdf_path)],
                capture_output=True, text=True, check=True).stdout
            m = re.search(r"=\s*(\d+)", out)
            if m:
                return f"{m.group(1)} pages"
        except subprocess.CalledProcessError:
            pass
    return "rendered"


def main() -> None:
    ap = argparse.ArgumentParser(description="Markdown -> polished HTML + PDF")
    ap.add_argument("input", help="path to the .md file")
    ap.add_argument("--out", help="PDF output path (default: alongside input)")
    ap.add_argument("--title", help="document <title> (default: first H1)")
    ap.add_argument("--accent", help="brand accent hex, e.g. #1d4ed8")
    ap.add_argument("--accent-deep", help="darker accent for links/strong (optional)")
    ap.add_argument("--page", default="letter", choices=["letter", "a4"])
    ap.add_argument("--html-only", action="store_true", help="write HTML, skip PDF")
    args = ap.parse_args()

    md_path = Path(args.input).resolve()
    if not md_path.exists():
        fail(f"input not found: {md_path}")

    md_text = md_path.read_text()
    title = derive_title(md_text, args.title)
    fragment = md_to_html_fragment(md_path)
    html = build_html(fragment, title, args.accent, args.accent_deep, args.page)

    html_path = md_path.with_suffix(".html")
    html_path.write_text(html)
    print(f"✓ HTML  → {html_path}")

    if args.html_only:
        return

    pdf_path = Path(args.out).resolve() if args.out else md_path.with_suffix(".pdf")
    render_pdf(html_path, pdf_path)
    size_kb = pdf_path.stat().st_size // 1024
    print(f"✓ PDF   → {pdf_path}  ({page_count(pdf_path)}, {size_kb} KB)")


if __name__ == "__main__":
    main()

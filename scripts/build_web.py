#!/usr/bin/env python3
"""Build the offline page from src/ into docs/.

docs/ is what GitHub Pages serves, and it is also what the Android build
packs into the app. Run from the repo root:  python3 scripts/build_web.py
"""
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "docs"


def main():
    body = (SRC / "shatoku.html").read_text(encoding="utf-8")
    title = re.search(r"<title>.*?</title>", body).group(0)

    # The source loads Google Fonts so it can be opened on its own.
    # The built page uses the bundled fonts instead, so it works offline.
    body = re.sub(r'<link rel="preconnect"[^>]*>\s*', "", body)
    body = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com[^>]*>\s*', "", body)
    body = re.sub(r'<meta name="claude:viewport-fit-sides"[^>]*>\s*', "", body)
    body = body.replace(title, "", 1)
    body = re.sub(r'\s*<p class="keys">.*?</p>', "", body, flags=re.S)  # keyboard tips: not useful on a phone

    faces = (SRC / "fonts" / "fonts.css").read_text(encoding="utf-8").strip()
    body = body.replace("<style>", "<style>\n" + faces + "\n", 1)
    assert "fonts.googleapis" not in body

    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
{title}
<style>html{{-webkit-tap-highlight-color:transparent}}body{{margin:0}}[hidden]{{display:none!important}}</style>
</head><body>
{body}
</body></html>
"""
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(page, encoding="utf-8")
    shutil.rmtree(OUT / "fonts", ignore_errors=True)
    (OUT / "fonts").mkdir()
    for f in (SRC / "fonts").glob("*.woff2"):
        shutil.copy(f, OUT / "fonts" / f.name)
    print(f"built {OUT / 'index.html'}")


if __name__ == "__main__":
    main()

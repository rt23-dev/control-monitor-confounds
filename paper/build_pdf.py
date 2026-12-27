# ruff: noqa: E501
"""Builds paper/paper.pdf from paper/PAPER.md with a Chromium browser.

    uv run --no-project --with markdown python paper/build_pdf.py "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
REPO = "https://github.com/rt23-dev/control-monitor-confounds/blob/main/"
CSS = """@page{size:A4;margin:22mm 24mm}body{font:10.5pt/1.45 Cambria,Georgia,serif;color:#111}
h1{font-size:18pt;line-height:1.25;text-align:center;margin:0 0 8pt}h1+p{text-align:center;margin:0 0 6pt}h1+p+p{font-size:9pt;color:#444;margin:0 12mm 12pt}
h2{font-size:13pt;margin:16pt 0 5pt}h3{font-size:11pt;margin:12pt 0 4pt}h1,h2,h3{break-after:avoid}p{margin:0 0 7pt;hyphens:auto}p,li{orphans:3;widows:3}
img{display:block;max-width:92%;max-height:82mm;margin:8pt auto 2pt}p:has(>img){break-after:avoid;break-inside:avoid}p.caption{font-size:9pt;color:#333}
table{border-collapse:collapse;width:100%;font-size:9pt;margin:8pt 0 5pt;border-top:1pt solid #111;border-bottom:1pt solid #111;break-inside:avoid;break-after:avoid}
th{border-bottom:.6pt solid #111}td:first-child{white-space:nowrap}td,th{padding:2.5pt 6pt;text-align:left;vertical-align:bottom}blockquote{margin:7pt 0;padding:0 12mm}a{color:#1c4f91;text-decoration:none}"""

md = (HERE / "PAPER.md").read_text(encoding="utf-8").replace("](../", f"]({REPO}")
body = markdown.markdown(md, extensions=["tables", "sane_lists"])
for kind in ("Figure", "Table"):
    body = body.replace(f"<p><em>{kind} ", f"<p class=caption><em>{kind} ")
page = f"<!doctype html><html lang=en><meta charset=utf-8><base href='{HERE.as_uri()}/'>"
page += f"<title>Threshold calibration and harness artifacts in AI control monitors</title><style>{CSS}</style>{body}</html>"
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    src = Path(tmp) / "paper.html"
    src.write_text(page, encoding="utf-8")
    cmd = [sys.argv[1], "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={tmp}/profile"]
    subprocess.run([*cmd, f"--print-to-pdf={HERE / 'paper.pdf'}", src.as_uri()], check=True, timeout=90)

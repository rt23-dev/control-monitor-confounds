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
CSS = """@page{size:A4;margin:20mm 19mm}body{font:10.5pt/1.5 Georgia,serif;color:#1a1a19}h1,h2,h3,th{font-family:Arial,sans-serif}
h1{font-size:20pt;line-height:1.2;margin:0 0 8pt}h2{font-size:14pt;margin:20pt 0 6pt}h3{font-size:11.5pt;margin:14pt 0 4pt}
h1,h2,h3{break-after:avoid}img{display:block;max-width:100%;max-height:92mm;margin:8pt auto 2pt}p:has(>img){break-after:avoid;break-inside:avoid}
table{border-collapse:collapse;width:100%;font-size:9.5pt;margin:8pt 0;break-inside:avoid}td,th{border-bottom:.5pt solid #ccc;padding:4pt 6pt;text-align:left;vertical-align:top}
blockquote{margin:8pt 0;padding:2pt 12pt;border-left:2pt solid #2a78d6}a{color:#1c5cab;text-decoration:none}li{margin:2pt 0}p,li{orphans:3;widows:3}"""

md = (HERE / "PAPER.md").read_text(encoding="utf-8").replace("](../", f"]({REPO}")
body = markdown.markdown(md, extensions=["tables", "sane_lists"])
page = f"<!doctype html><html lang=en><meta charset=utf-8><base href='{HERE.as_uri()}/'>"
page += f"<title>What an AI monitor's alarm depends on, besides the agent</title><style>{CSS}</style>{body}</html>"
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    src = Path(tmp) / "paper.html"
    src.write_text(page, encoding="utf-8")
    cmd = [sys.argv[1], "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={tmp}/profile"]
    subprocess.run([*cmd, f"--print-to-pdf={HERE / 'paper.pdf'}", src.as_uri()], check=True, timeout=90)

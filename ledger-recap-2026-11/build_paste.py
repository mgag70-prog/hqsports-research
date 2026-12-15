#!/usr/bin/env python3
"""Make paste-into-substack.html from draft.md, the way October's recap page was laid out: links live,
lists kept, and the calls table turned into a list (Substack's editor has no tables). Stops before
"Not for publication". The output is gitignored.
Usage: python3 ledger-recap-2026-11/build_paste.py"""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEAD = ('<!doctype html><html><head><meta charset="utf-8"><title>Paste into Substack</title><style>'
        "body{font-family:Georgia,serif;max-width:720px;margin:40px auto;line-height:1.5}</style></head><body>")


def inline(text):
    out = html.escape(text, quote=False)
    out = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: f'<a href="{m[2]}">{m[1]}</a>', out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    return re.sub(r"(?<![\w*])\*(.+?)\*(?![\w*])", r"<em>\1</em>", out)


def table(lines):
    head = [c.strip() for c in lines[0].strip().strip("|").split("|")]
    items = []
    for row in lines[2:]:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        assert len(cells) == len(head), row[:60]
        rest = "; ".join(f"<strong>{h}:</strong> {inline(c)}" for h, c in zip(head[1:], cells[1:]))
        items.append(f"<li>{inline(cells[0])}\n  {rest}</li>")
    return "<ul>\n" + "\n".join(items) + "\n</ul>"


def convert(md):
    blocks = []
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = block.strip().splitlines()
        first = lines[0]
        if first.startswith("# "):
            blocks.append(f"<h1>{inline(first[2:])}</h1>")
        elif first.startswith("## "):
            blocks.append(f"<h2>{inline(first[3:])}</h2>")
        elif first.startswith("| "):
            blocks.append(table(lines))
        elif first.startswith("- "):
            blocks.append("<ul>\n" + "\n".join(f"<li>{inline(l[2:])}</li>" for l in lines) + "\n</ul>")
        else:
            blocks.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(blocks)


public = (HERE / "draft.md").read_text().split("\n## Not for publication\n")[0]
(HERE / "paste-into-substack.html").write_text(HEAD + convert(public) + "\n</body></html>\n")
print("wrote paste-into-substack.html")

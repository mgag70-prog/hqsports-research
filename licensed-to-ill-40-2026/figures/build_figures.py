#!/usr/bin/env python3
"""Build the in-article chart for licensed-to-ill-40-2026.

fig-01-units-per-day: two horizontal bars, average units per day: the first million (release to platinum, 79 days)
                      and the next nine million (platinum to diamond, 10,257 days), with the dates under each.

Every number comes through model/recompute.py and is asserted against draft.md and captions.md before any SVG is
written. Writes SVG, a 1200px PNG and a 700px PNG.

Usage: build_figures.py [out_dir]
"""
import contextlib
import io
import re
import subprocess
import sys
from pathlib import Path

PIECE = Path(__file__).resolve().parents[1]
REPO = PIECE.parent
DRAFT, CAPTIONS = PIECE / "draft.md", PIECE / "figures/captions.md"
REF_SVG = REPO / "acc-distributions-2026/figures/fig-02-five-year-spread.svg"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = Path(args[0]) if args else Path(__file__).parent
OUT.mkdir(parents=True, exist_ok=True)

NAVY, RED, PAPER = "#16284A", "#D4553D", "#F7F5F0"
NAVY_SOFT = "rgba(22,40,74,0.45)"
MUTED, GRID = "rgba(22,40,74,0.62)", "rgba(22,40,74,0.13)"
FONT = "Libre Caslon Text, Georgia, serif"
FONT_STYLE = re.search(r"<style>.*?</style>", REF_SVG.read_text(), re.S).group(0)
KEY = "fig-01-units-per-day"

sys.path.insert(0, str(PIECE / "model"))
with contextlib.redirect_stdout(io.StringIO()):
    import recompute as R  # every data and draft check runs on import
pending = [f for f in R.fails if not f.startswith("figures/fig-01")]   # the files this script is about to write
assert not pending, pending
FIRST, TAIL_RATE, P_DAYS, TAIL, TAIL_YRS = R.FIRST_RATE, R.TAIL_RATE, R.P_DAYS, R.TAIL, R.TAIL_YRS
RATIO = round(FIRST / TAIL_RATE, 1)
assert (FIRST, TAIL_RATE, P_DAYS, TAIL, TAIL_YRS, RATIO) == (12658, 877, 79, 10257, 28.1, 14.4)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s)


draft, captions = norm(DRAFT.read_text()), norm(CAPTIONS.read_text())
for ph in (f"about {FIRST:,} a day", f"about {TAIL_RATE} a day", f"Platinum to diamond took {TAIL:,} days", f"{RATIO} times the pace",
           "February 2, 1987", "March 4, 2015", "November 15, 1986"):
    assert ph in draft, f"draft no longer says: {ph}"
for ph in (f"about {FIRST:,} a day", f"about {TAIL_RATE} a day", f"{P_DAYS} days", f"{TAIL:,} days", "shipped units", "February 1, 2016"):
    assert ph in captions, f"captions.md no longer says: {ph}"
assert f"**{KEY}**" in captions and f"captions.md, {KEY}]" in draft and f"figures/{KEY}.png" in draft
print("draft and captions match the model; the slot exists")

SOURCE = "Source: RIAA certification dates via Yahoo Music, Mar. 18, 2015; Engadget, Feb. 1, 2016 (streams rule)."


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class SVG:
    def __init__(self, w: int, h: int, title: str) -> None:
        self.w, self.h = w, h
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
                      f'font-family="{FONT}"><title>{esc(title)}</title>{FONT_STYLE}']
        self.rect(0, 0, w, h, PAPER)

    def text(self, x, y, s, size, fill=NAVY, anchor="start", weight=None) -> None:
        extra = f' text-anchor="{anchor}"' if anchor != "start" else ""
        if weight:
            extra += f' font-weight="{weight}"'
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{extra}>{esc(s)}</text>')

    def rect(self, x, y, w, h, fill) -> None:
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>')

    def line(self, x1, y1, x2, y2, stroke, sw, dash=None) -> None:
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')

    def write(self, stem: str) -> None:
        self.parts.append("</svg>")
        svg = OUT / f"{stem}.svg"
        svg.write_text("".join(self.parts))
        for width, name in ((1200, f"{stem}.png"), (700, f"{stem}-700.png")):
            subprocess.run(["rsvg-convert", "-w", str(width), str(svg), "-o", str(OUT / name)], check=True)
        print("wrote", svg.name, f"{stem}.png", f"{stem}-700.png", f"({self.w}x{self.h})")


def fig_pace(stem: str) -> None:
    title = f"The first million moved {RATIO} times faster than the next nine."
    sub = "Licensed to Ill, average RIAA-certified units per day between release, platinum and diamond."
    X0, X1, Y0, BH, GAP, VMAX = 48, 1152, 150, 70, 78, 14000
    rows = [
        (f"The first million: {P_DAYS} days", "Release, Nov. 15, 1986, to platinum, Feb. 2, 1987", FIRST, f"{FIRST:,} a day", RED),
        (f"The next nine million: {TAIL_YRS} years", f"Platinum, Feb. 2, 1987, to diamond, Mar. 4, 2015 ({TAIL:,} days)", TAIL_RATE,
         f"{TAIL_RATE} a day", NAVY),
    ]
    bottom = Y0 + len(rows) * (BH + GAP) - 14
    H = bottom + 96
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, sub, 17, MUTED)
    xs = lambda v: X0 + (X1 - X0) * v / VMAX
    for v in range(0, VMAX + 1, 2000):
        s.line(xs(v), Y0 - 8, xs(v), bottom, GRID, 1)
        s.text(xs(v), bottom + 18, f"{v:,}", 12, MUTED, anchor="middle")
    for i, (label, note, value, shown, fill) in enumerate(rows):
        y = Y0 + i * (BH + GAP)
        s.rect(X0, y, xs(value) - X0, BH, fill)
        if xs(value) - X0 > 260:
            s.text(X0 + 16, y + BH / 2 + 9, shown, 26, PAPER, weight="bold")
        else:   # the short bar: value sits to its right
            s.text(xs(value) + 12, y + BH / 2 + 9, shown, 26, NAVY, weight="bold")
        s.text(X0, y + BH + 24, label, 17, NAVY, weight="bold")
        s.text(X0, y + BH + 44, note, 13, MUTED)
    s.text(48, H - 30, "Averages across each stretch, not daily sales. RIAA certifications count shipped units; streams counted toward "
                       "album awards only from Feb. 1, 2016.", 12, MUTED)
    s.text(48, H - 12, SOURCE, 12, MUTED)
    s.write(stem)


fig_pace(KEY)
print("done ->", OUT)

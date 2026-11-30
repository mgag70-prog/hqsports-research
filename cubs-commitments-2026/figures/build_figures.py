#!/usr/bin/env python3
"""Build the in-article chart for cubs-commitments-2026.

fig-01-payroll-vs-cap: three horizontal bars, the Cubs' 2026 luxury-tax payroll and two separate 2027 estimates
                       (Spotrac's October 27 base plus Rogers and Sato; MLB Trade Rumors' November 23 base plus
                       Sato), with a solid line at the proposed 2028 cap and a dashed line at the 2026 tax threshold.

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
KEY = "fig-01-payroll-vs-cap"

sys.path.insert(0, str(PIECE / "model"))
with contextlib.redirect_stdout(io.StringIO()):
    import recompute as R  # every data and draft check runs on import
pending = [f for f in R.fails if not f.startswith("figures/fig-01")]   # the files this script is about to write
assert not pending, pending
T26, A, B, CAP, THR = R.V("cubs_2026_tax"), R.A, R.B, R.V("cap_2028"), R.V("cbt_2026")
assert (T26, A, B, CAP, THR, R.A_CAP, R.A_DOWN) == (269.22, 253.35, 214.0, 258.2, 244.0, 4.85, 15.87)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s)


draft, captions = norm(DRAFT.read_text()), norm(CAPTIONS.read_text())
for ph in ("Spotrac had their luxury-tax payroll at $269.22 million", "the Cubs sit at $253.35 million",
           "it's about $214 million", "they're $4.85 million under that line", "$258.2 million per club starting in 2028",
           "that year's $244 million threshold"):
    assert ph in draft, f"draft no longer says: {ph}"
for ph in ("$269.22 million", "$253.35 million", "about $214 million", "$258.2 million", "about $39 million"):
    assert ph in captions, f"captions.md no longer says: {ph}"
assert f"**{KEY}**" in captions and f"captions.md, {KEY}]" in draft and f"figures/{KEY}.png" in draft
print("draft and captions match the model; the slot exists")

SOURCE = ("Source: Spotrac, read Oct. 19 and Oct. 27, 2026; MLB Trade Rumors, Nov. 23 and 24, 2026; "
          "ESPN, Nov. 3, 2026 (proposed 2028 cap).")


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


def fig_payroll(stem: str) -> None:
    title = "Two big contracts, and the Cubs' tax payroll is still below 2026."
    sub = "Cubs luxury-tax payroll, 2026 and two separate estimates for 2027, $ millions."
    X0, X1, Y0, BH, GAP, VMAX = 48, 1152, 176, 62, 62, 300
    rows = [
        ("2026", "Spotrac, read Oct. 19", T26, f"${T26}M", NAVY_SOFT),
        ("2027: Spotrac + Rogers and Sato", "Spotrac's Oct. 27 projection, before option and tender decisions, plus $24M and $20M a year",
         A, f"${A}M", RED),
        ("2027: MLB Trade Rumors + Sato", "MLB Trade Rumors' Nov. 23 estimate with Rogers, plus $20M a year",
         B, f"about ${B:.0f}M", RED),
    ]
    bottom = Y0 + len(rows) * (BH + GAP) - 22
    H = bottom + 96
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, sub, 17, MUTED)
    xs = lambda v: X0 + (X1 - X0) * v / VMAX
    for v in range(0, VMAX + 1, 50):
        s.line(xs(v), Y0 - 34, xs(v), bottom, GRID, 1)
        s.text(xs(v), bottom + 18, f"${v}", 12, MUTED, anchor="middle")
    for i, (label, note, value, shown, fill) in enumerate(rows):
        y = Y0 + i * (BH + GAP)
        s.text(X0, y - 28, label, 17, NAVY, weight="bold")
        s.text(X0, y - 9, note, 13, MUTED)
        s.rect(X0, y, xs(value) - X0, BH, fill)
        s.text(X0 + 16, y + BH / 2 + 8, shown, 24, PAPER, weight="bold")   # at the left, clear of the two lines
    # the two lines: proposed 2028 cap (solid) and the 2026 tax threshold (dashed)
    s.line(xs(CAP), Y0 - 62, xs(CAP), bottom, NAVY, 2.4)
    s.line(xs(THR), Y0 - 34, xs(THR), bottom, NAVY, 1.6, dash="6 4")
    s.text(xs(CAP) - 8, Y0 - 50, f"Proposed 2028 cap, ${CAP}M", 14, NAVY, anchor="end", weight="bold")
    s.text(xs(THR) - 8, Y0 - 30, f"2026 tax threshold, ${THR:.0f}M (dashed)", 14, NAVY, anchor="end")
    s.text(48, H - 30, "The two 2027 estimates start from different trackers and are never combined. Contracts count at total divided by years; "
                       "Rogers's deferrals would lower his.", 12, MUTED)
    s.text(48, H - 12, SOURCE, 12, MUTED)
    s.write(stem)


fig_payroll(KEY)
print("done ->", OUT)

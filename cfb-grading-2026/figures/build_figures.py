#!/usr/bin/env python3
"""Build the in-article charts for cfb-grading-2026.

fig-01-budget-vs-rank: the 23 ranked teams in the budget data, budget midpoint (x) against final AP rank (y, No. 1 at
                       the top), the four bye teams in red, the bottom-20 budget range shaded.
fig-02-scorecard:      the six September calls with a Right or Wrong mark and one line of evidence each.

Every number comes through model/recompute.py. recompute.py also checks that this script's output exists, so those are
the only failures tolerated here. House style from powerfour-buyouts-2026/figures/build_figures.py. Writes SVG, a
1200px PNG and a 700px PNG.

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

NAVY, RED, PAPER, GREY = "#16284A", "#D4553D", "#F7F5F0", "#A7AEBD"
NAVY_FAINT = "rgba(22,40,74,0.08)"
MUTED, GRID = "rgba(22,40,74,0.62)", "rgba(22,40,74,0.13)"
FONT = "Libre Caslon Text, Georgia, serif"
FONT_STYLE = re.search(r"<style>.*?</style>", REF_SVG.read_text(), re.S).group(0)
KEYS = ("fig-01-budget-vs-rank", "fig-02-scorecard")

sys.path.insert(0, str(PIECE / "model"))
with contextlib.redirect_stdout(io.StringIO()):
    import recompute as R
other = [f for f in R.fails if not f.startswith(("figure file exists", "paste page is newer"))]
assert not other, other
BYES = ["Georgia", "Utah", "Notre Dame", "Wake Forest"]
assert [R.AP[t] for t in BYES] == [1, 2, 3, 4] and len(R.RANKED) == 23 and (R.N_RIGHT, R.N_WRONG) == (4, 2)
draft, captions = R.norm(DRAFT.read_text()), R.norm(CAPTIONS.read_text())
for key in KEYS:
    assert f"**{key}**" in captions and f"captions.md, {key}]" in draft and f"figures/{key}.png" in draft, key
print("draft and captions match the model; the slots exist")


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

    def circle(self, x, y, r, fill, stroke=None) -> None:
        extra = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"{extra}/>')

    def write(self, stem: str, full: int = 1200) -> None:
        self.parts.append("</svg>")
        svg = OUT / f"{stem}.svg"
        svg.write_text("".join(self.parts))
        for width, name in ((full, f"{stem}.png"), (700, f"{stem}-700.png")):
            subprocess.run(["rsvg-convert", "-w", str(width), str(svg), "-o", str(OUT / name)], check=True)
        print("wrote", svg.name, f"{stem}.png ({full}px)", f"{stem}-700.png", f"({self.w}x{self.h})")


def fig_scatter(stem: str) -> None:
    W, H = 1200, 870
    X0, X1, TOP, BOT = 110, 1140, 150, 690
    s = SVG(W, H, "Roster budget against final AP rank")
    s.text(48, 58, "Two byes came from the cheap end of the table", 34, weight="bold")
    s.text(48, 92, f"Roster budget (September estimate, midpoint) and final AP rank, the {len(R.RANKED)} ranked teams in the budget data", 18, MUTED)
    xs = lambda v: X0 + (v - 10) / (55 - 10) * (X1 - X0)
    ys = lambda r: TOP + (r - 1) / 24 * (BOT - TOP)
    cut = max(R.low20)
    s.rect(X0, TOP - 22, xs(cut + 0.25) - X0, BOT - TOP + 44, NAVY_FAINT)
    s.text(X0 + 10, BOT + 12, f"bottom-20 budgets (of {len(R.B)})", 14, MUTED)
    for v in range(10, 56, 5):
        s.line(xs(v), TOP - 22, xs(v), BOT + 22, GRID, 1)
        s.text(xs(v), BOT + 46, f"${v}M", 15, MUTED, anchor="middle")
    for r in (1, 5, 10, 15, 20, 25):
        s.line(X0, ys(r), X1, ys(r), GRID, 1)
        s.text(X0 - 14, ys(r) + 5, f"No. {r}", 15, MUTED, anchor="end")
    s.text((X0 + X1) / 2, BOT + 74, "Roster budget midpoint", 15, MUTED, anchor="middle")
    LABEL = {"Iowa": 1, "Arizona": 1, "Houston": 1, "BYU": 1, "Ohio State": -1, "Oregon": -1, "Texas": 1, "UCLA": 1, "Miami": 1}
    for t in R.RANKED:
        x, y = xs(R.B[t]), ys(R.AP[t])
        if t in BYES:
            s.circle(x, y, 11, RED, PAPER)
            s.text(x + 18, y + 7, f"{t}, ${R.B[t]:.1f}M", 19, RED, weight="bold")
        else:
            s.circle(x, y, 7, NAVY, PAPER)
            if t in LABEL:
                s.text(x + 12 * LABEL[t], y + 5, t, 14, MUTED, anchor="start" if LABEL[t] > 0 else "end")
    s.circle(60, H - 66, 8, RED); s.text(76, H - 61, "bye team (top four seeds)", 14, NAVY)
    s.circle(300, H - 66, 6, NAVY); s.text(314, H - 61, "other ranked team", 14, NAVY)
    s.text(48, H - 30, "Boise State (No. 21) and New Mexico (No. 25) are ranked but aren't in the budget data. Budgets are estimates, not audited figures.", 12, MUTED)
    s.text(48, H - 12, "Source: The Athletic's roster budget ranges, September 16, 2026 (midpoints mine); AP Top 25, December 6, 2026.", 12, MUTED)
    s.write(stem)


def fig_scorecard(stem: str) -> None:
    W, ROW, TOP = 1200, 84, 150
    H = TOP + ROW * len(R.GRADES) + 78
    s = SVG(W, H, "The six September calls, graded")
    s.text(48, 58, f"Six September calls: {R.num[R.N_RIGHT].lower()} right, {R.num[R.N_WRONG].lower()} wrong", 34, weight="bold")
    s.text(48, 92, "Graded against the final regular-season AP poll and the final Big Ten standings", 18, MUTED)
    s.line(48, TOP - 14, W - 48, TOP - 14, NAVY, 2)
    for i, (group, call, grade, why) in enumerate(R.GRADES):
        y = TOP + i * ROW
        color = NAVY if grade == "Right" else RED
        s.text(48, y + 30, group.upper(), 13, MUTED, weight="bold")
        s.text(48, y + 58, call, 21, NAVY, weight="bold")
        s.rect(W - 318, y + 16, 104, 40, color)
        s.text(W - 266, y + 44, grade, 20, PAPER, anchor="middle", weight="bold")
        s.text(W - 200, y + 42, why, 16, color)
        s.line(48, y + ROW - 6, W - 48, y + ROW - 6, GRID, 1)
    s.text(48, H - 30, "Big Ten records are conference games only. The rank correlation runs from -1 to 1; near 0 means payroll order says little about the standings.", 12, MUTED)
    s.text(48, H - 12, "Source: AP Top 25, December 6, 2026; CBS Sports standings; Ledger & Whistle's September pieces.", 12, MUTED)
    s.write(stem)


fig_scatter(KEYS[0])
fig_scorecard(KEYS[1])
print("done ->", OUT)

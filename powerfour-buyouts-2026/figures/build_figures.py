#!/usr/bin/env python3
"""Build the in-article charts for powerfour-buyouts-2026.

fig-01-offset-status:    the seven reported buyouts as horizontal bars, sorted by size and colored by offset status
                         (offset clause / no offset / not public), labeled in $ millions, with a legend.
fig-02-norvell-scenario: Florida State's remaining bill at $0, $1 million, $2 million and $3 million a year of Texas A&M
                         pay over 2027 to 2031, with Penn State's outcome (18.1% of reported) as a reference line.
                         Labeled as a scenario and as my arithmetic.

Every number comes through model/recompute.py and is asserted against draft.md and captions.md before any SVG is
written. recompute.py also checks that this script's output exists, so those are the only failures tolerated here.
House style from lockout-countdown-2026/lockout-day/figures/build_figures.py. Writes SVG, a 1200px PNG and a 700px PNG.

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
NAVY_FAINT = "rgba(22,40,74,0.16)"
MUTED, GRID = "rgba(22,40,74,0.62)", "rgba(22,40,74,0.13)"
FONT = "Libre Caslon Text, Georgia, serif"
FONT_STYLE = re.search(r"<style>.*?</style>", REF_SVG.read_text(), re.S).group(0)
KEYS = ("fig-01-offset-status", "fig-02-norvell-scenario")

sys.path.insert(0, str(PIECE / "model"))
with contextlib.redirect_stdout(io.StringIO()):
    import recompute as R
other = [f for f in R.fails if not f.startswith("figure file exists")]
assert not other, other
assert (R.T, R.Y, R.N, R.P, R.SCEN, R.MATCH, R.FR_PCT, R.SEASONS, R.USAT_PAY) == \
    (122.65, 75.1, 9.75, 37.8, {0: 50.3, 1: 45.3, 2: 40.3, 3: 35.3}, 9.1, 18.1, 5, 2.0)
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

    def write(self, stem: str, full: int = 1200) -> None:
        self.parts.append("</svg>")
        svg = OUT / f"{stem}.svg"
        svg.write_text("".join(self.parts))
        for width, name in ((full, f"{stem}.png"), (700, f"{stem}-700.png")):
            subprocess.run(["rsvg-convert", "-w", str(width), str(svg), "-o", str(OUT / name)], check=True)
        print("wrote", svg.name, f"{stem}.png ({full}px)", f"{stem}-700.png", f"({self.w}x{self.h})")


STATUS = {"yes": (NAVY, "Offset clause", R.Y), "no": (RED, "No offset", R.N), "not public": (GREY, "Not public", R.P)}
QUALIFIER = {"Sonny Dykes": "more than ", "Dave Aranda": "about ", "Scott Satterfield": "nearly "}   # as each outlet put it


def fig_offset(stem: str) -> None:
    rows = sorted(R.B, key=lambda r: -R.m(r))
    assert [r["school"] for r in rows] == ["Florida State", "TCU", "Cal", "Baylor", "NC State", "Maryland", "Cincinnati"]
    title = "Who has an offset clause."
    BH, GAP, TOP = 40, 18, 168
    H = TOP + len(rows) * (BH + GAP) + 78
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, f"Buyouts reported for the seven Power 4 head coaches fired this season, {R.TOT} together, $ millions.", 17, MUTED)
    x = 48
    for key in ("yes", "no", "not public"):
        color, label, total = STATUS[key]
        s.rect(x, 104, 18, 18, color)
        legend = f"{label}: {R.mm(total)}, {100 * total / R.T:.1f}%"
        s.text(x + 26, 119, legend, 16)
        x += 26 + 9.2 * len(legend) + 30
    X0, X1 = 330, 1010
    xs = lambda v: X0 + (X1 - X0) * v / 55
    bottom = TOP + len(rows) * (BH + GAP) - GAP
    for v in range(0, 56, 10):
        s.line(xs(v), TOP - 12, xs(v), bottom + 8, GRID, 1)
        s.text(xs(v), bottom + 26, f"${v}", 12, MUTED, anchor="middle")
    for i, r in enumerate(rows):
        y = TOP + i * (BH + GAP)
        color = STATUS[r["offset"]][0]
        s.text(X0 - 14, y + 18, r["school"], 18, NAVY, anchor="end", weight="bold")
        s.text(X0 - 14, y + 36, r["coach"], 13, MUTED, anchor="end")
        s.rect(xs(0), y, xs(R.m(r)) - xs(0), BH, color)
        s.text(xs(R.m(r)) + 10, y + BH / 2 + 7, QUALIFIER.get(r["coach"], "") + (R.mm(R.m(r)) if r["coach"] not in ("Sonny Dykes", "Dave Aranda") else f"${R.m(r):.0f} million"), 19, NAVY, weight="bold")
    s.text(48, H - 30, "Each figure is the most the school could owe, as reported at the firing. \"Not public\": TCU and Baylor are private; Cincinnati's offset terms haven't been reported.", 12, MUTED)
    s.text(48, H - 12, "Source: USA Today, ESPN, Front Office Sports, CBS Sports, OutKick, Chris Vannini of The Athletic (data file).", 12, MUTED)
    s.write(stem)


def fig_scenario(stem: str) -> None:
    title = "Florida State's bill at four levels of Texas A&M pay."
    BH, GAP, TOP = 54, 26, 150
    H = TOP + 4 * (BH + GAP) + 96
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, f"Scenario, my arithmetic: a dollar-for-dollar offset over the five seasons from 2027 through 2031, $ millions.", 17, MUTED)
    s.text(48, 100, "Norvell's Texas A&M salary hasn't been reported.", 17, MUTED)
    X0, X1 = 300, 1010
    xs = lambda v: X0 + (X1 - X0) * v / 55
    bottom = TOP + 4 * (BH + GAP) - GAP
    for v in range(0, 56, 10):
        s.line(xs(v), TOP - 12, xs(v), bottom + 8, GRID, 1)
        s.text(xs(v), bottom + 26, f"${v}", 12, MUTED, anchor="middle")
    full = R.SCEN[0]
    for i, pay in enumerate((0, 1, 2, 3)):
        y = TOP + i * (BH + GAP)
        owed = R.SCEN[pay]
        label = "No offset" if pay == 0 else f"${pay} million a year"
        s.text(X0 - 14, y + BH / 2 + (0 if pay == 2 else 7), label, 18, NAVY, anchor="end", weight="bold")
        if pay == R.USAT_PAY:
            s.text(X0 - 14, y + BH / 2 + 20, "USA Today's \"might only be about\"", 12, MUTED, anchor="end")
        s.rect(xs(0), y, xs(full) - xs(0), BH, NAVY_FAINT)
        s.rect(xs(0), y, xs(owed) - xs(0), BH, NAVY)
        text = f"{R.mm(owed)}, the reported buyout" if pay == 0 else f"about {R.mm(owed)}"
        s.text(xs(R.MATCH) + 16, y + BH / 2 + 8, text, 22, PAPER, weight="bold")   # clear of the reference line
        if pay:
            s.text(xs(full) + 10, y + BH / 2 + 6, f"offset ${R.SEASONS * pay} million", 14, MUTED)
    xr = xs(R.MATCH)
    s.line(xr, TOP - 22, xr, bottom + 8, RED, 2.5, dash="7 5")
    s.text(xr + 8, bottom + 48, f"Penn State's result with Franklin, {R.FR_PCT}% of the reported figure, would be about {R.mm(R.MATCH)} here", 15, RED, weight="bold")
    s.text(48, H - 30, "Assumes A&M employs him for all five seasons. A shorter contract, bonuses that count or a head-coaching job would change it.", 12, MUTED)
    s.text(48, H - 12, "Source: USA Today, December 1, 2026; CBS Sports, November 2025; Ledger & Whistle's Penn State piece.", 12, MUTED)
    s.write(stem)


fig_offset(KEYS[0])
fig_scenario(KEYS[1])
print("done ->", OUT)

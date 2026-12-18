#!/usr/bin/env python3
"""Build the in-article charts for the Friday piece, December 18, 2026 (bowl money).

fig-01-alabama-bowl-check: Citrus vs Gasparilla, what the school keeps and what goes to the SEC pool (two stacked bars).
fig-02-bowl-loss-parts: Action Network's five schools: Category 19 revenue beside bowl expenses plus coaching bonuses.

Every number comes through model/recompute.py. recompute.py also checks that this script's output exists, so those are
the only failures tolerated here. House style from playoff-money-2026/week-02-home-game. Writes SVG, a 1200px PNG and
a 700px PNG.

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
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT.mkdir(parents=True, exist_ok=True)

NAVY, RED, PAPER, GREY = "#16284A", "#D4553D", "#F7F5F0", "#A7AEBD"
MUTED, GRID = "rgba(22,40,74,0.62)", "rgba(22,40,74,0.13)"
FONT = "Libre Caslon Text, Georgia, serif"
FONT_STYLE = re.search(r"<style>.*?</style>", REF_SVG.read_text(), re.S).group(0)
KEYS = ("fig-01-alabama-bowl-check", "fig-02-bowl-loss-parts")
TOLERATED = ("figure file exists", "cover", "paste page", "x-thread")

sys.path.insert(0, str(PIECE / "model"))
with contextlib.redirect_stdout(io.StringIO()):
    import recompute as R
other = [f for f in R.fails if not f.startswith(TOLERATED)]
assert not other, other
draft, captions = DRAFT.read_text(), CAPTIONS.read_text()
for key in KEYS:
    assert f"**{key}**" in captions and f"captions.md, {key}]" in draft and f"figures/{key}.png" in draft, key


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class SVG:
    def __init__(self, w: int, h: int, title: str) -> None:
        self.w, self.h = w, h
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
                      f'font-family="{FONT}"><title>{esc(title)}</title>{FONT_STYLE}']
        self.rect(0, 0, w, h, PAPER)

    def text(self, x: float, y: float, s: str, size: float, fill: str = NAVY, anchor: str = "start", weight: str | None = None) -> None:
        extra = f' text-anchor="{anchor}"' if anchor != "start" else ""
        if weight:
            extra += f' font-weight="{weight}"'
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{extra}>{esc(s)}</text>')

    def rect(self, x: float, y: float, w: float, h: float, fill: str) -> None:
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>')

    def line(self, x1: float, y1: float, x2: float, y2: float, stroke: str, sw: float) -> None:
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"/>')

    def write(self, stem: str, full: int = 1200) -> None:
        self.parts.append("</svg>")
        svg = OUT / f"{stem}.svg"
        svg.write_text("".join(self.parts))
        for width, name in ((full, f"{stem}.png"), (700, f"{stem}-700.png")):
            subprocess.run(["rsvg-convert", "-w", str(width), str(svg), "-o", str(OUT / name)], check=True)
        print("wrote", svg.name, f"{stem}.png ({full}px)", f"{stem}-700.png", f"({self.w}x{self.h})")


def legend(s: SVG, x: float, y: float, items: list[tuple[str, str]]) -> None:
    for label, fill in items:
        s.rect(x, y - 13, 16, 16, fill)
        s.text(x + 24, y, label, 15, NAVY)
        x += 24 + 8.4 * len(label) + 34


def fig_check(stem: str) -> None:
    title = "Where Alabama's bowl check goes."
    H, BH, X0, X1 = 470, 84, 48, 1152
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, "What an SEC school keeps from each bowl and what goes to the conference pool. 2022-season payouts.", 17, MUTED)
    legend(s, 48, 116, [("The school keeps", RED), ("Goes to the SEC pool", NAVY)])
    xs = lambda v: X0 + (X1 - X0) * v / R.CIT
    rows = (("Citrus Bowl", R.CIT, R.K6, R.POOL_CIT, 178), ("Gasparilla Bowl", R.GAS, R.K2, R.POOL_GAS, 318))
    for name, pay, keep, pool, y in rows:
        assert abs(keep + pool - pay) < 1e-9, name
        s.text(X0, y - 14, f"{name}, ${pay:g} million", 19, NAVY, weight="bold")
        s.rect(xs(0), y, xs(keep) - xs(0) - 2, BH, RED)
        s.rect(xs(keep), y, xs(pay) - xs(keep), BH, NAVY)
        s.text(xs(0) + 14, y + BH / 2 + 8, f"${keep:.1f} million", 21, PAPER, weight="bold")
        if pool > 1:
            s.text(xs(keep) + 14, y + BH / 2 + 8, f"${pool:.1f} million", 21, PAPER, weight="bold")
        else:   # a sliver: label it beside the bar
            s.text(xs(pay) + 14, y + BH / 2 + 8, f"${pool:.3f} million to the pool", 17, NAVY)
    s.text(48, H - 30, f"The difference to the school is about ${R.K6 - R.K2:.1f} million. Travel allowances are left out; no figure for them is published. Payouts may have changed since 2022.", 12, MUTED)
    s.text(48, H - 12, "Source: AL.com, December 10, 2026, citing Business of College Sports and the SEC's bylaws; my arithmetic.", 12, MUTED)
    s.write(stem)


def fig_parts(stem: str) -> None:
    title = "What a bowl 'loss' is made of."
    order = ("lsu", "wyoming", "tennessee", "olemiss", "memphis")
    BH, PAIR, GAP, TOP = 24, 54, 26, 156
    H = TOP + len(order) * (PAIR + GAP) + 70
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, "Action Network's five schools: bowl revenue (NCAA Category 19) beside bowl costs, $ millions.", 17, MUTED)
    legend(s, 48, 116, [("Bowl revenue", NAVY), ("Bowl expenses", GREY), ("Coaching bonuses", RED)])
    X0, X1, VMAX = 190, 930, 3.0
    xs = lambda v: X0 + (X1 - X0) * v / VMAX
    bottom = TOP + len(order) * (PAIR + GAP) - GAP
    for v in range(0, 4):
        s.line(xs(v), TOP - 10, xs(v), bottom + 6, GRID, 1)
        s.text(xs(v), bottom + 24, f"${v}", 12, MUTED, anchor="middle")
    s.text(1152, TOP - 16, "Reported loss", 15, MUTED, anchor="end")
    for i, k in enumerate(order):
        rev, exp, bonus = R.AN_PARTS[k]
        y = TOP + i * (PAIR + GAP)
        s.text(X0 - 14, y + PAIR / 2 + 7, R.AN_NAMES[k], 19, NAVY, anchor="end", weight="bold")
        s.rect(xs(0), y, xs(rev) - xs(0), BH, NAVY)
        s.text(xs(rev) + 8, y + BH - 6, f"${rev:.2f}", 15, NAVY)
        y2 = y + BH + 6
        s.rect(xs(0), y2, xs(exp) - xs(0) - 1, BH, GREY)
        s.rect(xs(exp), y2, xs(exp + bonus) - xs(exp), BH, RED)
        s.text(xs(exp + bonus) + 8, y2 + BH - 6, f"${exp:.2f} + ${bonus:.2f}", 15, NAVY)
        s.text(1152, y + PAIR / 2 + 8, f"-${abs(R.AN[k]):.2f} million", 20, RED, anchor="end", weight="bold")
    s.text(48, H - 30, "Conference distributions of bowl money (Category 13A) aren't in the formula. The page names no seasons or bowls; parts are rounded.", 12, MUTED)
    s.text(48, H - 12, "Source: Action Network, from NCAA financial reports.", 12, MUTED)
    s.write(stem)


fig_check(KEYS[0])
fig_parts(KEYS[1])
print("done ->", OUT)

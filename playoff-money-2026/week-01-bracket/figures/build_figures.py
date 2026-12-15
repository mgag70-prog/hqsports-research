#!/usr/bin/env python3
"""Build the in-article charts for CFB Playoff Money, week 1.

fig-01-locked-by-conference: performance money each conference has locked in on Selection Day (dark bar) and the most
                             it could still reach (light bar), from playing out every result of the 11 games.
fig-02-same-run-three-ways:  what the school itself keeps from a bye team's run, at the quarterfinal, the semifinal and
                             the title game, under Notre Dame's rule, the SEC's bonus schedule and the Big 12's split.

Every number comes through model/recompute.py and is asserted against draft.md and captions.md before any SVG is
written. recompute.py also checks that this script's output exists, so those are the only failures tolerated here.
House style from powerfour-buyouts-2026/figures/build_figures.py. Writes SVG, a 1200px PNG and a 700px PNG.

Usage: build_figures.py [out_dir]
"""
import contextlib
import io
import re
import subprocess
import sys
from pathlib import Path

PIECE = Path(__file__).resolve().parents[1]
REPO = PIECE.parents[1]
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
KEYS = ("fig-01-locked-by-conference", "fig-02-same-run-three-ways")

sys.path.insert(0, str(PIECE / "model"))
with contextlib.redirect_stdout(io.StringIO()):
    import recompute as R
other = [f for f in R.fails if not f.startswith("figure file exists")]
assert not other, other
assert (R.POOL, R.G, R.MAXT, R.TR) == (116.0, 64.0, 20.0, 3.18)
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


ORDER = ["SEC", "Big 12", "ACC", "Big Ten", "Independent", "Pac-12"]
NAME = {"Independent": "Notre Dame", "Pac-12": "Pac-12"}
TEAMS = {k: [r["team"] for r in R.B if r["conference"] == k] for k in ORDER}


def fig_locked(stem: str) -> None:
    assert [(R.conf[k][1], R.MAXC[k]) for k in ORDER] == [(16, 54), (16, 48), (12, 40), (8, 40), (8, 20), (4, 20)]
    title = "What each conference has locked in."
    BH, GAP, TOP = 44, 22, 150
    H = TOP + len(ORDER) * (BH + GAP) + 84
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, f"Playoff performance money on Selection Day, $ millions. {R.mm(R.G)} of the {R.mm(R.POOL)} pool is settled.", 17, MUTED)
    s.rect(48, 100, 18, 18, NAVY); s.text(74, 115, "Locked in", 16)
    s.rect(190, 100, 18, 18, NAVY_FAINT); s.text(216, 115, "The most it could still reach", 16)
    X0, X1 = 330, 1010
    xs = lambda v: X0 + (X1 - X0) * v / 60
    bottom = TOP + len(ORDER) * (BH + GAP) - GAP
    for v in range(0, 61, 10):
        s.line(xs(v), TOP - 12, xs(v), bottom + 8, GRID, 1)
        s.text(xs(v), bottom + 26, f"${v}", 12, MUTED, anchor="middle")
    for i, k in enumerate(ORDER):
        y = TOP + i * (BH + GAP)
        locked, ceiling = R.conf[k][1], R.MAXC[k]
        s.text(X0 - 14, y + 19, NAME.get(k, k), 18, NAVY, anchor="end", weight="bold")
        s.text(X0 - 14, y + 37, ", ".join(t for t in TEAMS[k] if t != NAME.get(k)) or "independent, keeps its own", 13, MUTED, anchor="end")
        s.rect(xs(0), y, xs(ceiling) - xs(0), BH, NAVY_FAINT)
        s.rect(xs(0), y, xs(locked) - xs(0), BH, NAVY)
        s.text(xs(locked) + 10, y + BH / 2 + 7, R.mm(locked), 19, NAVY, weight="bold")
        s.text(xs(ceiling) + 10, y + BH / 2 + 6, f"up to {R.mm(ceiling)}", 14, MUTED)
    s.text(48, H - 30, "Ceilings come from playing out every possible result of the 11 games; they can't all happen at once. A team is worth $20 million at most.", 12, MUTED)
    s.text(48, H - 12, "Source: payment schedule from the Deseret News, December 4, 2026; bracket from the College Football Playoff; my arithmetic.", 12, MUTED)
    s.write(stem)


def fig_same_run(stem: str) -> None:
    rules = list(R.KEEP)
    assert rules == ["Notre Dame's rule", "The SEC's rule", "The Big 12's rule"]
    stages = ["Bye into the quarterfinal", "Reaches the semifinal", "Reaches the title game"]
    made = [R.Q + R.QF, R.Q + R.QF + R.SF, R.MAXT]
    color = {rules[0]: NAVY, rules[1]: RED, rules[2]: GREY}
    label = {rules[0]: "Notre Dame: keeps all of it", rules[1]: "SEC school: round bonuses (last season's schedule)", rules[2]: "Big 12 school: one-sixteenth"}
    title = "Same run, three conferences."
    BH, GAP, GROUP, TOP = 30, 6, 34, 150
    H = TOP + 3 * (3 * (BH + GAP) + GROUP) + 60
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, "What the school itself keeps of the performance money a bye team earns, by round reached, $ millions.", 17, MUTED)
    x = 48
    for r in rules:
        s.rect(x, 100, 18, 18, color[r]); s.text(x + 26, 115, label[r], 16)
        x += 26 + 8.6 * len(label[r]) + 34
    X0, X1 = 330, 1010
    xs = lambda v: X0 + (X1 - X0) * v / 22
    bottom = TOP + 3 * (3 * (BH + GAP) + GROUP) - GROUP - GAP
    for v in range(0, 21, 5):
        s.line(xs(v), TOP - 12, xs(v), bottom + 8, GRID, 1)
        s.text(xs(v), bottom + 26, f"${v}", 12, MUTED, anchor="middle")
    for g, stage in enumerate(stages):
        y0 = TOP + g * (3 * (BH + GAP) + GROUP)
        s.text(X0 - 14, y0 + 1.5 * (BH + GAP) - 6, stage, 17, NAVY, anchor="end", weight="bold")
        s.text(X0 - 14, y0 + 1.5 * (BH + GAP) + 14, f"the team has earned {R.mm(made[g])}", 13, MUTED, anchor="end")
        for i, r in enumerate(rules):
            y = y0 + i * (BH + GAP)
            v = R.KEEP[r][g]
            s.rect(xs(0), y, max(2, xs(v) - xs(0)), BH, color[r])
            s.text(xs(v) + 10, y + BH / 2 + 6, R.mm(v), 17, NAVY, weight="bold")
    s.text(48, H - 30, "Travel money is separate and not shown. The SEC schedule is FanSided's account of last season's rules.", 12, MUTED)
    s.text(48, H - 12, "Source: Deseret News, December 4, 2026; FanSided via Yahoo, January 8, 2026; my arithmetic.", 12, MUTED)
    s.write(stem)


fig_locked(KEYS[0])
fig_same_run(KEYS[1])
print("done ->", OUT)

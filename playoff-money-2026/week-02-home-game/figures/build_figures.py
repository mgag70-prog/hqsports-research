#!/usr/bin/env python3
"""Build the in-article charts for CFB Playoff Money, week 2.

fig-01-ohio-state-gate: what came in from Ohio State's 2024 playoff home game, and where it went (two stacked bars).
fig-02-estimated-gates: ESTIMATED ticket revenue for this week's four hosts, every seat sold at Ohio State's 2024 rate.

Every number comes through model/recompute.py. recompute.py also checks that this script's output exists, so those are
the only failures tolerated here. House style from week-01-bracket. Writes SVG, a 1200px PNG and a 700px PNG.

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
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT.mkdir(parents=True, exist_ok=True)

NAVY, RED, PAPER, GREY = "#16284A", "#D4553D", "#F7F5F0", "#A7AEBD"
NAVY_FAINT = "rgba(22,40,74,0.16)"
MUTED, GRID = "rgba(22,40,74,0.62)", "rgba(22,40,74,0.13)"
FONT = "Libre Caslon Text, Georgia, serif"
FONT_STYLE = re.search(r"<style>.*?</style>", REF_SVG.read_text(), re.S).group(0)
KEYS = ("fig-01-ohio-state-gate", "fig-02-estimated-gates")

sys.path.insert(0, str(PIECE / "model"))
with contextlib.redirect_stdout(io.StringIO()):
    import recompute as R
other = [f for f in R.fails if not f.startswith(("figure file exists", "cover", "paste page"))]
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


def fig_gate(stem: str) -> None:
    title = "Where Ohio State's playoff gate went."
    H, BH, X0, X1 = 584, 84, 48, 1152
    other_in = R.GROSS - R.TIX - R.CONC - R.ALLOW
    came = [("Tickets", R.TIX, "$15.0 million", NAVY, PAPER), ("Concessions, parking, merchandise", R.CONC, "$1.3 million", GREY, None),
            ("CFP expense allowance", R.ALLOW, "$3.0 million", RED, PAPER), ("Other", other_in, "$0.4 million", NAVY_FAINT, None)]
    went = [("To the CFP", R.CFP, "$13.9 million", NAVY, PAPER), ("Staff and security", R.STAFF, "$0.65 million", GREY, None),
            ("Kept: the allowance", R.ALLOW, "$3.0 million", RED, PAPER), ("Kept: the rest", R.NET - R.ALLOW, "$2.1 million", "#E39A8B", NAVY)]
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, "First-round home game against Tennessee, December 2024. Gross $19.7 million.", 17, MUTED)
    xs = lambda v: X0 + (X1 - X0) * v / R.GROSS
    for head, y, parts in (("What came in", 150, came), ("Where it went", 354, went)):
        assert abs(sum(p[1] for p in parts) - R.GROSS) < 1e-6, head
        s.text(X0, y - 16, head, 19, NAVY, weight="bold")
        at = 0.0
        for name, v, lab, fill, ink in parts:
            a, b = xs(at), xs(at + v)
            s.rect(a, y, b - a - 2, BH, fill)
            if ink and b - a > 110:
                s.text(a + (12 if b - a > 150 else 8), y + BH / 2 + 8, lab, 21 if b - a > 150 else 15.5, ink, weight="bold")
                s.text(a + 1, y + BH + 22, name, 15, NAVY)
            at += v
    # the narrow segments are labelled below the names, with a leader
    def leader(v_mid, y, txt, x, anchor):
        s.line(xs(v_mid), y + BH + 2, xs(v_mid), y + BH + 34, MUTED, 1)
        s.text(x, y + BH + 50, txt, 15, NAVY, anchor=anchor)
    leader(R.TIX + R.CONC / 2, 150, "Concessions, parking, merchandise $1.3 million", xs(R.TIX + R.CONC / 2) + 4, "end")
    leader(R.GROSS - other_in / 2, 150, "Other $0.4 million", X1, "end")
    leader(R.CFP + R.STAFF / 2, 354, "Staff and security $0.65 million", xs(R.CFP + R.STAFF / 2) + 4, "end")
    xa, xb, yb = xs(R.GROSS - R.NET), X1 - 2, 354 - 8
    s.line(xa, yb, xb, yb, RED, 2)
    s.text(xb, yb - 9, "Ohio State kept $5.1 million", 17, RED, anchor="end", weight="bold")
    s.text(48, H - 30, "The CFP's share is the gross minus the net and staff costs; the Dispatch reports it as nearly $14 million. Segments are rounded.", 12, MUTED)
    s.text(48, H - 12, "Source: The Columbus Dispatch via AOL, September 16, 2025; my arithmetic.", 12, MUTED)
    s.write(stem)


def fig_est(stem: str) -> None:
    order = sorted(R.EST, key=lambda k: -R.EST[k])
    assert order == ["Tennessee", "Texas", "Miami", "BYU"]
    title = "This week's gates, at Ohio State's rate."
    BH, GAP, TOP = 54, 26, 140
    H = TOP + 4 * (BH + GAP) + 84
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, f"Ticket revenue if every seat sells at ${R.TPA:.0f}, Ohio State's 2024 average per announced fan, $ millions.", 17, MUTED)
    s.rect(1012, 24, 140, 34, RED)
    s.text(1082, 47, "Estimate", 19, PAPER, anchor="middle", weight="bold")
    X0, X1 = 250, 1000
    xs = lambda v: X0 + (X1 - X0) * v / 16
    bottom = TOP + 4 * (BH + GAP) - GAP
    for v in range(0, 13, 4):
        s.line(xs(v), TOP - 12, xs(v), bottom + 8, GRID, 1)
        s.text(xs(v), bottom + 26, f"${v}", 12, MUTED, anchor="middle")
    for i, k in enumerate(order):
        y = TOP + i * (BH + GAP)
        s.text(X0 - 14, y + 24, k, 19, NAVY, anchor="end", weight="bold")
        s.text(X0 - 14, y + 43, f"{R.CAP[k]:,} seats", 13, MUTED, anchor="end")
        s.rect(xs(0), y, xs(R.EST[k]) - xs(0), BH, NAVY)
        s.text(xs(R.EST[k]) + 12, y + BH / 2 + 7, f"${R.EST[k]:.1f} million", 19, NAVY, weight="bold")
    s.text(48, H - 30, "An estimate: prices differ by stadium and not every seat may sell. No school or the CFP has published a gate for these games.", 12, MUTED)
    s.text(48, H - 12, "Source: capacities from Front Office Sports, BYU Athletics and the Miami Herald; The Columbus Dispatch via AOL, September 16, 2025; my arithmetic.", 12, MUTED)
    s.write(stem)


fig_gate(KEYS[0])
fig_est(KEYS[1])
print("done ->", OUT)

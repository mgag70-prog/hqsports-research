#!/usr/bin/env python3
"""Build the in-article charts for lockout-countdown-2026/week-04.

fig-01-running-total: reported free-agent dollars, running total by day from November 10 to November 24, with
                      November 2021's $1.7 billion as a line. Skubal's jump and the November 23-24 sprint are labeled.
fig-02-skubal-cap:    Tarik Skubal's $50 million average annual value against the proposed $258.2 million 2028 cap,
                      one bar, 19.4%.

Every number comes through model/recompute.py (which exits on any mismatch with the data or the draft) and is
asserted against draft.md and captions.md before any SVG is written. Writes SVG and a 1200px PNG.

Usage: build_figures.py [out_dir]
"""
import contextlib
import io
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

PIECE = Path(__file__).resolve().parents[1]
REPO = PIECE.parents[1]
DRAFT, CAPTIONS = PIECE / "draft.md", PIECE / "figures/captions.md"
REF_SVG = REPO / "acc-distributions-2026/figures/fig-02-five-year-spread.svg"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = Path(args[0]) if args else Path(__file__).parent
OUT.mkdir(parents=True, exist_ok=True)

NAVY, RED, PAPER = "#16284A", "#D4553D", "#F7F5F0"
NAVY_SOFT = "rgba(22,40,74,0.45)"
NAVY_FAINT = "rgba(22,40,74,0.16)"
MUTED, GRID = "rgba(22,40,74,0.62)", "rgba(22,40,74,0.13)"
FONT = "Libre Caslon Text, Georgia, serif"
FONT_STYLE = re.search(r"<style>.*?</style>", REF_SVG.read_text(), re.S).group(0)
KEYS = ("fig-01-running-total", "fig-02-skubal-cap")

sys.path.insert(0, str(PIECE / "model"))
with contextlib.redirect_stdout(io.StringIO()):
    import recompute as R  # exits non-zero if any check fails
assert not R.fails
RUN, T, NOV21, GAP, PCT = R.RUN, R.T, R.V("nov2021_total"), R.GAP, R.PCT
AAV, CAP, CAP_PCT, SKU, SPRINT, W3 = R.AAV, R.V("cap_2028"), R.CAP_PCT, R.SKU, R.SPRINT, R.W3
assert (RUN[0], RUN[-1], T, NOV21, GAP, PCT) == (("2026-11-10", 11.0), ("2026-11-24", 1170.8), 1170.8, 1708.6, 537.8, 68.5)
assert (AAV, CAP, CAP_PCT, SKU, SPRINT, W3, len(R.S)) == (50.0, 258.2, 19.4, 450.0, 529.75, 158.75, 20)

draft, captions = R.norm(DRAFT.read_text()), R.norm(CAPTIONS.read_text())
for ph in ("$1,170.8 million in reported terms across 20 deals through November 24, or 68.5% of November 2021's total",
           "The call fails if another $537.8 million lands before the lockout", "November 23 and 24 added $529.75 million across 11 deals",
           "Skubal averages $50 million a year, which is 19.4% of the $258.2 million cap MLB has proposed for 2028"):
    assert ph in draft, f"draft no longer says: {ph}"
for key in KEYS:
    assert f"**{key}**" in captions and f"captions.md, {key}]" in draft and f"figures/{key}.png" in draft, key
print("draft and captions match the model; two slots exist")

SOURCE1 = "Source: MLB Trade Rumors posts through November 24, 2026 (data/signings.csv); CBS Sports, Dec. 2, 2021."
SOURCE2 = "Source: MLB Trade Rumors, Nov. 22, 2026 (contract); ESPN, Nov. 3, 2026 (proposed 2028 cap)."


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class SVG:
    def __init__(self, w, h, title):
        self.w, self.h = w, h
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
                      f'font-family="{FONT}"><title>{esc(title)}</title>{FONT_STYLE}']
        self.rect(0, 0, w, h, PAPER)

    def text(self, x, y, s, size, fill=NAVY, anchor="start", weight=None):
        extra = f' text-anchor="{anchor}"' if anchor != "start" else ""
        if weight:
            extra += f' font-weight="{weight}"'
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{extra}>{esc(s)}</text>')

    def rect(self, x, y, w, h, fill):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>')

    def line(self, x1, y1, x2, y2, stroke, sw, dash=None):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')

    def path(self, d, stroke, sw, fill="none"):
        self.parts.append(f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" stroke-linejoin="round"/>')

    def circle(self, x, y, r, fill):
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"/>')

    def write(self, stem):
        self.parts.append("</svg>")
        svg = OUT / f"{stem}.svg"
        svg.write_text("".join(self.parts))
        png = OUT / f"{stem}.png"
        subprocess.run(["rsvg-convert", "-w", "1200", str(svg), "-o", str(png)], check=True)
        print("wrote", svg.name, png.name, f"({self.w}x{self.h})")


def header(s, title, *subs):
    s.text(48, 46, title, 28)
    for i, sub in enumerate(subs):
        s.text(48, 76 + i * 22, sub, 17, MUTED)


def fig_running(stem):
    title = f"Three days took the count past $1 billion. November 2021 is ${GAP} million away."
    sub = "Reported free-agent dollars, running total at the end of each day, November 10 to 24, 2026, $ millions."
    X0, X1, Y0, Y1, VMAX = 86, 1040, 138, 560, 1800
    H = Y1 + 92
    s = SVG(1200, H, title)
    header(s, title, sub)
    day0, day1 = date(2026, 11, 10), date(2026, 11, 24)
    span = (day1 - day0).days + 1                       # one column per day; the step lands at the start of its day
    xs = lambda d, end=False: X0 + (X1 - X0) * ((d - day0).days + (1 if end else 0)) / span
    ys = lambda v: Y1 - (Y1 - Y0) * v / VMAX
    for v in range(0, VMAX + 1, 300):
        s.line(X0, ys(v), X1, ys(v), GRID, 1)
        s.text(X0 - 10, ys(v) + 4, f"${v:,}", 12, MUTED, anchor="end")
    for i in range(span):
        d = date.fromordinal(day0.toordinal() + i)
        s.text((xs(d) + xs(d, True)) / 2, Y1 + 18, str(d.day), 12, MUTED, anchor="middle")
    s.text((X0 + X1) / 2, Y1 + 38, "November 2026", 12, MUTED, anchor="middle")
    s.line(X0, ys(NOV21), X1, ys(NOV21), RED, 1.6, dash="6 4")
    s.text(X0 + 6, ys(NOV21) - 8, "November 2021: $1.7 billion committed before the lockout", 14, RED)
    totals = {date.fromisoformat(d): v for d, v in RUN}
    pts, level = [(xs(day0), ys(0))], 0.0
    for i in range(span):
        d = date.fromordinal(day0.toordinal() + i)
        if d in totals:
            pts.append((xs(d), ys(level)))
            level = totals[d]
            pts.append((xs(d), ys(level)))
    pts.append((X1, ys(level)))
    line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    s.path(line + f" L{X1:.1f},{ys(0):.1f} L{X0:.1f},{ys(0):.1f} Z", "none", 0, NAVY_FAINT)
    s.path(line, NAVY, 3)
    s.circle(X1, ys(T), 5, NAVY)
    s.text(X1 + 12, ys(T) - 4, f"${T:,.1f}M", 18, NAVY, weight="bold")
    s.text(X1 + 12, ys(T) + 16, f"20 deals, {PCT}%", 13, MUTED)
    s.text(X1 + 12, ys(T) + 33, "of Nov. 2021", 13, MUTED)
    # the gap bracket at the right edge
    gx = X1 + 4
    s.line(gx, ys(NOV21) + 4, gx, ys(T) - 10, RED, 1.2)
    s.text(X1 + 12, (ys(NOV21) + ys(T)) / 2 - 2, f"${GAP}M short", 14, RED, weight="bold")
    d17, d22, d23 = date(2026, 11, 17), date(2026, 11, 22), date(2026, 11, 23)
    s.text(xs(d17, True) - 4, ys(W3) - 12, f"${W3}M through Nov. 17 (week 3)", 13, MUTED, anchor="end")
    s.text(xs(d22) - 10, ys(totals[d22] - SKU / 2) + 4, f"Nov. 22: Skubal, ${SKU:.0f}M", 14, NAVY, anchor="end", weight="bold")
    s.text(xs(d23) - 10, ys(totals[d22] + SPRINT / 2) + 14, f"Nov. 23-24: 11 deals, ${SPRINT}M", 14, NAVY, anchor="end", weight="bold")
    s.text(48, H - 30, "Reported terms only: a signing without reported terms counts as zero. Accepted qualifying offers and extensions are left out.", 12, MUTED)
    s.text(48, H - 12, SOURCE1, 12, MUTED)
    s.write(stem)


def fig_skubal(stem):
    title = f"One contract would take {CAP_PCT}% of the cap MLB has proposed."
    sub = "Tarik Skubal's average annual value against the proposed 2028 salary cap, $ millions."
    X0, X1, Y0, BH = 48, 1152, 150, 92
    H = Y0 + BH + 150
    s = SVG(1200, H, title)
    header(s, title, sub)
    xs = lambda v: X0 + (X1 - X0) * v / CAP
    s.rect(X0, Y0, X1 - X0, BH, NAVY_FAINT)
    s.rect(X0, Y0, xs(AAV) - X0, BH, RED)
    s.line(X1, Y0 - 10, X1, Y0 + BH + 10, NAVY, 2)
    s.text(X0 + 14, Y0 + BH / 2 + 12, f"{CAP_PCT}%", 34, PAPER, weight="bold")
    s.text(X0, Y0 + BH + 28, f"Skubal: ${AAV:.0f} million a year", 18, RED, weight="bold")
    s.text(X0, Y0 + BH + 50, f"${SKU:.0f} million over nine years, Mets", 14, MUTED)
    s.text(X1, Y0 + BH + 28, f"Proposed 2028 cap: ${CAP} million", 18, NAVY, anchor="end", weight="bold")
    s.text(X1, Y0 + BH + 50, "one club, whole roster", 14, MUTED, anchor="end")
    s.text(xs(AAV) + 16, Y0 + BH / 2 + 6, f"${CAP - AAV:.1f} million left for everyone else", 16, NAVY)
    s.text(48, H - 30, "The $50 million is the contract divided by its years, not a luxury-tax figure; $30 million is deferred. The cap is a proposal, not a rule.", 12, MUTED)
    s.text(48, H - 12, SOURCE2, 12, MUTED)
    s.write(stem)


fig_running(KEYS[0]); fig_skubal(KEYS[1])
print("done ->", OUT)

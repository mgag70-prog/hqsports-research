#!/usr/bin/env python3
"""Build the in-article charts for liv-liquidation-2026.

fig-01-wind-down-timeline: the wind-down by date, September 8 (Chapter 11) to January 7 (final hearing), spaced to scale.
fig-02-koepka-price:       what Brooks Koepka's return cost: the $5 million donation plus the PGA Tour's $50 million to
                           $85 million estimate of forfeited money, drawn as a bar with a range.

Every number comes through model/recompute.py (which exits on any mismatch with the data or the draft) and is
asserted against draft.md and captions.md before any SVG is written. Writes SVG and a 1200px PNG.

Usage: build_figures.py [out_dir]
"""
import contextlib
import io
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

PIECE = Path(__file__).resolve().parents[1]
REPO = PIECE.parent
DRAFT, CAPTIONS = PIECE / "draft.md", PIECE / "figures/captions.md"
REF_SVG = REPO / "acc-distributions-2026/figures/fig-02-five-year-spread.svg"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = Path(args[0]) if args else Path(__file__).parent
OUT.mkdir(parents=True, exist_ok=True)

NAVY, RED, PAPER = "#16284A", "#D4553D", "#F7F5F0"
NAVY_SOFT, RED_SOFT = "rgba(22,40,74,0.45)", "rgba(212,85,61,0.45)"
MUTED, GRID = "rgba(22,40,74,0.62)", "rgba(22,40,74,0.13)"
FONT = "Libre Caslon Text, Georgia, serif"
FONT_STYLE = re.search(r"<style>.*?</style>", REF_SVG.read_text(), re.S).group(0)

sys.path.insert(0, str(PIECE / "model"))
with contextlib.redirect_stdout(io.StringIO()):
    import recompute as R  # exits non-zero if any check fails
assert not R.fails
KEYS = R.FIG_KEYS


def when(key: str) -> date:
    return datetime.strptime(R.T(key), "%B %d, %Y").date()


BC = int(R.V("bc_partners"))
# (date, label line, detail line, side, depth, anchor); spacing on the axis is to scale
EVENTS = [
    (when("chapter11_filed"), "Chapter 11 filed", "", "up", 1, "start"),
    (date(2026, 11, 4), f"BC Partners pulls ${BC} million", "", "up", 2, "end"),
    (date(2026, 11, 5), "LIV tells the court it won't", "pursue LIV 2.0", "down", 1, "end"),
    (when("plan_filed"), "Wind-down plan filed", "", "up", 1, "start"),
    (when("hearing_conditional"), "Hearing to conditionally approve", "the disclosure statement", "down", 2, "start"),
    (when("voting_deadline"), "Proposed voting deadline", "", "up", 1, "middle"),
    (when("hearing_final"), "Final hearing", f"{R.PLAN_TO_FINAL} days after the plan was filed", "down", 1, "end"),
]
assert [e[0] for e in EVENTS] == [date(2026, 9, 8), date(2026, 11, 4), date(2026, 11, 5), date(2026, 11, 10),
                                  date(2026, 11, 24), date(2026, 12, 28), date(2027, 1, 7)]
assert (BC, R.PLAN_TO_FINAL) == (300, 58)
DON, FL, FH, LOW, HIGH = (int(x) for x in (R.V("koepka_donation"), R.V("koepka_forfeit_low"), R.V("koepka_forfeit_high"), R.LOW, R.HIGH))
assert (DON, FL, FH, LOW, HIGH) == (5, 50, 85, 55, 90)

draft, captions = R.norm(DRAFT.read_text()), R.norm(CAPTIONS.read_text())
for ph in ("LIV Golf filed for Chapter 11 on September 8", "BC Partners pulled the money on November 4", "The plan LIV filed on November 10 is a wind-down",
           "a hearing on November 24 to conditionally approve the disclosure statement", "a proposed December 28 deadline",
           "the final hearing is January 7, 58 days after the plan went in", "a $5 million charity donation",
           "is $50 million to $85 million", "his cost was $55 million to $90 million"):
    assert ph in draft, f"draft no longer says: {ph}"
for key in KEYS:
    assert f"**{key}**" in captions and f"captions.md, {key}]" in draft and f"figures/{key}.png" in draft, key
print("draft and captions match the model; two slots exist")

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

    def circle(self, x, y, r, fill, stroke=None):
        extra = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"{extra}/>')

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



def short(d: date) -> str:
    return f"{d.strftime('%B')} {d.day}"


def fig_timeline(stem):
    title = "LIV's wind-down runs from a September filing to a January hearing."
    sub = "Key dates in the Chapter 11 case, spaced to scale. The December 28 deadline is proposed."
    X0, X1, AXIS, STEP = 90, 1110, 290, 58
    s = SVG(1200, 500, title)
    header(s, title, sub)
    first, last = EVENTS[0][0], EVENTS[-1][0]
    xs = lambda d: X0 + (X1 - X0) * (d - first).days / (last - first).days
    s.line(X0, AXIS, X1, AXIS, NAVY, 2)
    for month in (date(2026, 10, 1), date(2026, 11, 1), date(2026, 12, 1), date(2027, 1, 1)):
        s.line(xs(month), AXIS - 5, xs(month), AXIS + 5, NAVY_SOFT, 1)
        s.text(xs(month), AXIS + 20, month.strftime("%b"), 11, MUTED, anchor="middle")
    for d, label, detail, side, depth, anchor in EVENTS:
        x, final = xs(d), d == last
        col = RED if final else NAVY
        sign = -1 if side == "up" else 1
        tip = AXIS + sign * (26 + (depth - 1) * STEP)
        s.line(x, AXIS, x, tip, RED_SOFT if final else NAVY_SOFT, 1.2)
        s.circle(x, AXIS, 7 if final else 6, col, stroke=PAPER)
        tx = x + {"start": -2, "end": 2, "middle": 0}[anchor]
        rows = [(short(d), 16, col, "bold"), (label, 14, NAVY, None)] + ([(detail, 14, NAVY, None)] if detail else [])
        y = tip - 8 - 18 * (len(rows) - 1) if side == "up" else tip + 20
        for i, (txt, size, fill, weight) in enumerate(rows):
            s.text(tx, y + 18 * i, txt, size, fill, anchor=anchor, weight=weight)
    s.text(48, 470, "Liquidation follows the final hearing. Dates as reported; the bankruptcy filings were not read directly.", 12, MUTED)
    s.text(48, 488, "Sources: AP, ESPN, Syracuse Law Review.", 12, MUTED)
    s.write(stem)


def fig_price(stem):
    title = f"Koepka's way back cost ${LOW} million to ${HIGH} million."
    sub = f"A ${DON} million donation plus forfeited equity and bonus money the PGA Tour estimates at ${FL} million to ${FH} million."
    X0, X1, Y, BH, VMAX = 90, 1110, 190, 70, 100
    s = SVG(1200, 430, title)
    header(s, title, sub)
    xs = lambda v: X0 + (X1 - X0) * v / VMAX
    for v in range(0, VMAX + 1, 10):
        s.line(xs(v), Y - 18, xs(v), Y + BH + 18, GRID, 1)
        s.text(xs(v), Y + BH + 36, "$0" if v == 0 else f"${v}M", 11, MUTED, anchor="middle")
    s.rect(xs(0), Y, xs(DON) - xs(0), BH, RED)
    s.rect(xs(DON), Y, xs(LOW) - xs(DON), BH, NAVY)
    s.rect(xs(LOW), Y, xs(HIGH) - xs(LOW), BH, NAVY_SOFT)
    for v in (LOW, HIGH):
        s.line(xs(v), Y - 30, xs(v), Y + BH, NAVY, 1.5, dash="4 4")
        s.text(xs(v), Y - 38, f"${v} million", 20, NAVY, anchor="middle")
    s.text(xs(DON) / 2 + X0 / 2, Y - 38, f"${DON} million", 15, RED, anchor="middle")
    s.text(xs(DON) / 2 + X0 / 2, Y - 20, "donation", 12, RED, anchor="middle")
    s.text((xs(DON) + xs(LOW)) / 2, Y + BH / 2 + 6, f"${FL} million forfeited, the low end of the estimate", 15, PAPER, anchor="middle")
    s.text((xs(LOW) + xs(HIGH)) / 2, Y + BH / 2 + 6, f"up to ${FH} million forfeited", 15, NAVY, anchor="middle")
    s.text(48, 364, "Forfeited: no equity grants for five years and no FedEx Cup bonus money in 2026.", 13, NAVY)
    s.text(48, 394, "The estimate assumes he averages a top-30 finish over those five years and holds his equity until he is 50.", 12, MUTED)
    s.text(48, 412, "Source: AP, January 12, 2026. The estimate is the PGA Tour's.", 12, MUTED)
    s.write(stem)


fig_timeline(KEYS[0]); fig_price(KEYS[1])
print("done ->", OUT)

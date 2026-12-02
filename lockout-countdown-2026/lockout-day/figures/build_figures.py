#!/usr/bin/env python3
"""Build the in-article chart for lockout-countdown-2026/lockout-day.

fig-01-running-total: reported free-agent dollars, running total by day from November 10 to December 1, each deal on
                      the day it was agreed, against November 2021's $1,708.6 million as a line. The day the count
                      passed the line (November 28) and the Padres' Sunday (November 29) are marked.

fig-02-cnbc-valuations: CNBC's 30-club table as an image, sorted by value: rank, club, value, 2025 revenue, 2025 EBITDA
                        and debt as a share of value, the nine negative-EBITDA rows shaded, CNBC's averages at the foot.
                        Rendered 1456px wide so the rows stay readable in Substack.
fig-03-ebitda-by-club:  2025 EBITDA for all 30 clubs as horizontal bars, sorted, negative bars red.

fig-04-players-case:    two panels: players' share of revenue now (55 to 56 percent, per the union) against MLB's proposed
                        50 percent, and Skubal's $450 million over nine years against about $214 million over five seasons.
fig-05-war-chests:      the union's $415 million against the clubs' about $2.25 billion in withheld distributions.

Every number comes through model/recompute.py and is asserted against draft.md and captions.md before any SVG is
written. recompute.py also checks that this script's output exists, so those are the only failures tolerated here.
Writes SVG, a full-size PNG (1200px; 1456px for the table) and a 700px PNG.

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
NAVY_FAINT = "rgba(22,40,74,0.16)"
MUTED, GRID = "rgba(22,40,74,0.62)", "rgba(22,40,74,0.13)"
FONT = "Libre Caslon Text, Georgia, serif"
FONT_STYLE = re.search(r"<style>.*?</style>", REF_SVG.read_text(), re.S).group(0)
KEY = "fig-01-running-total"

sys.path.insert(0, str(PIECE / "model"))
with contextlib.redirect_stdout(io.StringIO()):
    import recompute as R
other = [f for f in R.fails if not f.startswith("figure file exists")]
assert not other, other
RUN, T, NOV21, OVER, PCT, PAD, SAT, CROSS, WA = R.RUN, R.T, R.V("nov2021_total"), R.OVER, R.PCT, R.PAD, R.SAT, R.CROSS, R.WA
assert (RUN[0], RUN[-1][0], round(RUN[-1][1], 1), NOV21, PCT, PAD, SAT, CROSS, WA, len(R.S)) == \
    (("2026-11-10", 11.0), "2026-12-01", 2327.1, 1708.6, 136.2, 306.5, 1714.8, 6.2, 1170.8, 77)

assert (R.crossed, (date(2026, 12, 1) - date.fromisoformat(R.crossed)).days) == ("2026-11-28", 3)   # the title's "three days to spare"
draft, captions = R.norm(DRAFT.read_text()), R.norm(CAPTIONS.read_text())
for ph in (f"clubs committed {R.TOT} to free agents before the freeze, in reported terms, across 77 deals. That's {PCT}% of the {R.NOV21}",
           f"slipped past 2021's mark on Saturday, November 28, by ${CROSS} million", f"The Padres added ${PAD} million on Sunday night in five deals"):
    assert ph in draft, f"draft no longer says: {ph}"
assert f"**{KEY}**" in captions and f"captions.md, {KEY}]" in draft and f"figures/{KEY}.png" in draft
print("draft and captions match the model; the slot exists")

SOURCE = "Source: MLB Trade Rumors, ESPN, Yahoo Sports and MLB.com reports through December 1, 2026 (data files); CBS Sports, Dec. 2, 2021."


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

    def write(self, stem, full=1200):
        self.parts.append("</svg>")
        svg = OUT / f"{stem}.svg"
        svg.write_text("".join(self.parts))
        for width, name in ((full, f"{stem}.png"), (700, f"{stem}-700.png")):
            subprocess.run(["rsvg-convert", "-w", str(width), str(svg), "-o", str(OUT / name)], check=True)
        print("wrote", svg.name, f"{stem}.png ({full}px)", f"{stem}-700.png", f"({self.w}x{self.h})")


def fig_running(stem):
    title = f"Clubs passed November 2021's total with three days to spare, then kept going."
    sub = "Reported free-agent dollars, running total at the end of each day, November 10 to December 1, 2026, $ millions."
    X0, X1, Y0, Y1, VMAX = 86, 1016, 138, 580, 2400
    H = Y1 + 92
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, sub, 17, MUTED)
    day0, day1 = date(2026, 11, 10), date(2026, 12, 1)
    span = (day1 - day0).days + 1                       # one column per day; the step lands at the start of its day
    xs = lambda d, end=False: X0 + (X1 - X0) * ((d - day0).days + (1 if end else 0)) / span
    ys = lambda v: Y1 - (Y1 - Y0) * v / VMAX
    for v in range(0, VMAX + 1, 400):
        s.line(X0, ys(v), X1, ys(v), GRID, 1)
        s.text(X0 - 10, ys(v) + 4, f"${v:,}", 12, MUTED, anchor="end")
    for i in range(span):
        d = date.fromordinal(day0.toordinal() + i)
        s.text((xs(d) + xs(d, True)) / 2, Y1 + 18, str(d.day), 12, MUTED, anchor="middle")
    dec1 = date(2026, 12, 1)
    s.text((X0 + xs(dec1)) / 2, Y1 + 38, "November 2026", 12, MUTED, anchor="middle")
    s.text((xs(dec1) + X1) / 2, Y1 + 38, "Dec.", 12, MUTED, anchor="middle")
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
    s.line(X0, ys(NOV21), X1, ys(NOV21), RED, 1.6, dash="6 4")
    s.text(X0 + 6, ys(NOV21) - 8, f"November 2021: ${NOV21:,.1f}M committed before the last lockout", 14, RED)
    # end value and the margin over 2021
    s.circle(X1, ys(T), 5, NAVY)
    s.text(X1 + 12, ys(T) + 2, f"${T:,.1f}M", 18, NAVY, weight="bold")
    s.text(X1 + 12, ys(T) + 22, f"77 deals, {PCT}%", 13, MUTED)
    s.text(X1 + 12, ys(T) + 39, "of Nov. 2021", 13, MUTED)
    gx = X1 + 4
    s.line(gx, ys(T) + 8, gx, ys(NOV21) - 4, RED, 1.2)
    s.text(X1 + 12, (ys(NOV21) + ys(T)) / 2 + 34, f"${OVER:,.1f}M past", 14, RED, weight="bold")
    # the crossing and the Padres' day
    d24, d28, d29 = date(2026, 11, 24), date(2026, 11, 28), date(2026, 11, 29)
    s.circle(xs(d28), ys(SAT), 5, RED)
    s.text(xs(d28) - 12, ys(SAT) - 30, "Nov. 28: past the 2021 mark", 14, RED, anchor="end", weight="bold")
    s.text(xs(d28) - 12, ys(SAT) - 12, f"${SAT:,.1f}M, ${CROSS}M over", 13, MUTED, anchor="end")
    s.text(xs(d29) - 12, ys(totals[d29]) - 22, f"Nov. 29: Padres add ${PAD}M", 14, NAVY, anchor="end", weight="bold")
    s.text(xs(d29) - 12, ys(totals[d29]) - 4, "in five deals", 13, MUTED, anchor="end")
    s.text(xs(d24, True) + 8, ys(WA) + 20, f"${WA:,.1f}M through Nov. 24 (week 4)", 13, MUTED)
    s.text(48, H - 30, "Reported terms only: a signing without reported terms counts as zero. Each deal sits on the day it was agreed. Accepted qualifying offers and extensions are left out.", 12, MUTED)
    s.text(48, H - 12, SOURCE, 12, MUTED)
    s.write(stem)


CNBC_SOURCE = "Source: CNBC, March 13, 2026. EBITDA and values are CNBC estimates."
RED_TINT = "rgba(212,85,61,0.11)"
CN, CAVG = R.CN, R.CAVG
assert len(CN) == 30 and [n for n, _ in R.NEG] == ["Mets", "White Sox", "Phillies", "Blue Jays", "Orioles", "Nationals", "Rangers", "Angels", "Diamondbacks"]
assert (R.NEGSUM, R.OTHER8, R.LEAGUE, R.EXMETS) == (-497, -217, 203, 483)
assert (CAVG["value_b"], CAVG["revenue_2025_m"], CAVG["ebitda_2025_m"], CAVG["debt_pct"]) == ("2.95", "426", "7", "9")
for k in ("fig-02-cnbc-valuations", "fig-03-ebitda-by-club", "fig-04-players-case", "fig-05-war-chests"):
    assert f"**{k}**" in captions and f"captions.md, {k}]" in draft and f"figures/{k}.png" in draft, k
money = lambda v: f"-${-v:,}" if v < 0 else f"${v:,}"


def fig_table(stem):
    title = "What MLB clubs are worth, and what they made in 2025"
    sub = "CNBC's 2026 valuations for all 30 clubs, sorted by value. The nine shaded clubs had negative EBITDA in 2025."
    TOP, RH = 150, 27
    H = TOP + RH * 31 + 16 + 56
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, sub, 17, MUTED)
    cols = [("Rank", 96, "end"), ("Club", 124, "start"), ("Value ($B)", 560, "end"), ("2025 revenue ($M)", 780, "end"), ("2025 EBITDA ($M)", 990, "end"), ("Debt, % of value", 1152, "end")]
    for name, x, anchor in cols:
        s.text(x, TOP - 14, name, 14, MUTED, anchor=anchor, weight="bold")
    s.line(48, TOP - 4, 1152, TOP - 4, NAVY, 1.4)

    def row(i, cells, shade=False, bold=False, ebitda_red=False):
        y = TOP + RH * i
        if shade:
            s.rect(48, y, 1104, RH, RED_TINT)
        for (name, x, anchor), cell in zip(cols, cells):
            fill = RED if (ebitda_red and name.startswith("2025 EBITDA")) else NAVY
            s.text(x, y + RH - 8, cell, 16, fill, anchor=anchor, weight="bold" if bold or fill == RED else None)
        s.line(48, y + RH, 1152, y + RH, GRID, 1)

    for i, r in enumerate(CN):
        e = int(float(r["ebitda_2025_m"]))
        row(i, (r["rank"], r["team"], f"{float(r['value_b']):.2f}", f"{int(float(r['revenue_2025_m'])):,}", f"{e:,}", f"{r['debt_pct']}%"), shade=e < 0, ebitda_red=e < 0)
    y = TOP + RH * 30
    s.line(48, y + 4, 1152, y + 4, NAVY, 1.4)
    yy = y + 8
    for (name, x, anchor), cell in zip(cols, ("", "CNBC's average, 30 clubs", CAVG["value_b"], CAVG["revenue_2025_m"], CAVG["ebitda_2025_m"], CAVG["debt_pct"] + "%")):
        s.text(x, yy + RH - 8, cell, 16, NAVY, anchor=anchor, weight="bold")
    s.text(48, H - 30, "EBITDA is earnings before interest, taxes, depreciation and amortization. Negative figures are in red.", 12, MUTED)
    s.text(48, H - 12, CNBC_SOURCE, 12, MUTED)
    s.write(stem, full=1456)


def fig_ebitda(stem):
    title = "Nine clubs lost money in 2025. One lost more than the other eight combined."
    sub = "2025 EBITDA by club, CNBC estimates, $ millions."
    X0, X1, TOP, RH, VMIN, VMAX = 190, 1120, 112, 21, -300, 110
    H = TOP + RH * 30 + 70
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, sub, 17, MUTED)
    xs = lambda v: X0 + (X1 - X0) * (v - VMIN) / (VMAX - VMIN)
    for v in range(-300, 101, 100):
        s.line(xs(v), TOP - 6, xs(v), TOP + RH * 30, GRID, 1)
        s.text(xs(v), TOP - 12, money(v), 12, MUTED, anchor="middle")
    for i, (team, e) in enumerate(R.EB):
        y = TOP + RH * i
        neg = e < 0
        s.text(X0 - 14 if False else 48, y + RH - 6, team, 14, RED if neg else NAVY, weight="bold" if neg else None)
        x0, x1 = sorted((xs(0), xs(e)))
        s.rect(x0, y + 3, max(x1 - x0, 1), RH - 6, RED if neg else NAVY)
        if neg:
            s.text(x0 - 8, y + RH - 6, f"{money(e)}M", 13, RED, anchor="end", weight="bold")
        else:
            s.text(x1 + 8, y + RH - 6, f"{money(e)}M", 13, NAVY)
    s.line(xs(0), TOP - 6, xs(0), TOP + RH * 30, NAVY, 1.4)
    # the comparison the title makes, set in the empty lower left of the plot
    bx, by = xs(-285), TOP + RH * 12
    s.text(bx, by, f"Mets: {money(-280)}M", 16, RED, weight="bold")
    s.text(bx, by + 22, f"The other eight negative clubs: {money(R.OTHER8)}M combined", 14, MUTED)
    s.text(bx, by + 42, f"All 30 clubs: {money(R.LEAGUE)}M. Without the Mets: {money(R.EXMETS)}M.", 14, MUTED)
    s.text(48, H - 30, "EBITDA is earnings before interest, taxes, depreciation and amortization. The combined figures are sums of CNBC's table.", 12, MUTED)
    s.text(48, H - 12, CNBC_SOURCE, 12, MUTED)
    s.write(stem)


def fig_players(stem):
    lo, hi, prop = R.SHARE_LO, R.SHARE_HI, int(R.V("mlb_revenue_share"))
    deal, capped = 450, int(R.V("skubal_under_proposal"))
    assert (lo, hi, prop, deal, capped) == (55, 56, 50, 450, 214) and R.terms("Tarik Skubal") == ("Mets", "9", 450.0)
    title = "The players' case in two numbers."
    H = 520
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, "What players receive now against MLB's proposal, and what the proposal's limit on one free agent would do to the biggest deal.", 17, MUTED)
    BH, Y1, Y2 = 58, 176, 290
    # left panel: share of revenue, bars from zero on a 0 to 60 percent scale
    LX0, LX1 = 48, 540
    s.text(LX0, 132, "Players' share of revenue", 19, NAVY, weight="bold")
    lx = lambda v: LX0 + (LX1 - LX0) * v / 60
    for v in (0, 20, 40, 60):
        s.line(lx(v), 150, lx(v), Y2 + BH + 10, GRID, 1)
        s.text(lx(v), Y2 + BH + 26, f"{v}%", 12, MUTED, anchor="middle")
    s.rect(lx(0), Y1, lx(lo) - lx(0), BH, NAVY)
    s.rect(lx(lo), Y1, lx(hi) - lx(lo), BH, "rgba(22,40,74,0.45)")           # the 55-to-56 range
    s.text(lx(0) + 12, Y1 + BH / 2 + 7, f"{lo} to {hi}%", 22, PAPER, weight="bold")
    s.text(lx(0), Y1 - 8, "Now, per the union, under the owners' own definitions", 14, MUTED)
    s.rect(lx(0), Y2, lx(prop) - lx(0), BH, RED)
    s.text(lx(0) + 12, Y2 + BH / 2 + 7, f"{prop}%", 22, PAPER, weight="bold")
    s.text(lx(0), Y2 - 8, "MLB's proposal, from 2028", 14, MUTED)
    s.line(600, 118, 600, Y2 + BH + 30, GRID, 1.2)
    # right panel: Skubal, bars from zero on a 0 to 500 scale
    RX0, RX1 = 660, 1152
    s.text(RX0, 132, "What a cap does at the top", 19, NAVY, weight="bold")
    rx = lambda v: RX0 + (RX1 - RX0) * v / 500
    for v in range(0, 501, 100):
        s.line(rx(v), 150, rx(v), Y2 + BH + 10, GRID, 1)
        s.text(rx(v), Y2 + BH + 26, f"${v}M", 12, MUTED, anchor="middle")
    s.rect(rx(0), Y1, rx(deal) - rx(0), BH, NAVY)
    s.text(rx(0) + 12, Y1 + BH / 2 + 7, f"${deal} million", 22, PAPER, weight="bold")
    s.text(rx(0), Y1 - 8, "Tarik Skubal's deal with the Mets: nine years", 14, MUTED)
    s.rect(rx(0), Y2, rx(capped) - rx(0), BH, RED)
    s.text(rx(capped) + 12, Y2 + BH / 2 + 7, f"about ${capped} million", 22, RED, weight="bold")
    s.text(rx(0), Y2 - 8, "Under MLB's proposal, per the AP: five seasons", 14, MUTED)
    s.text(RX0, Y2 + BH + 54, "The terms differ: nine years against five seasons. The bars are totals.", 13, MUTED)
    s.text(LX0, Y2 + BH + 54, "Shares of revenue, not dollars. The lighter end of the top bar is the range.", 13, MUTED)
    s.text(48, H - 30, "The 55 to 56 percent is the union's estimate (Bruce Meyer); MLB's proposal is 50% of defined revenues.", 12, MUTED)
    s.text(48, H - 12, "Source: Boston Globe, Nov. 17, 2026 (players' share); Associated Press, Nov. 30, 2026 (proposal, Skubal).", 12, MUTED)
    s.write(stem)


def fig_chests(stem):
    union, per, clubs, times = int(R.V("union_war_chest")), int(R.V("mlb_withheld_per_club")), R.WITHHELD, R.CHESTX
    assert (union, per, clubs, times) == (415, 75, 2.25, 5.4)
    title = "Who can wait longer."
    H = 440
    s = SVG(1200, H, title)
    s.text(48, 46, title, 28)
    s.text(48, 76, "Cash each side has set aside for a stoppage, as reported by the AP, $ millions.", 17, MUTED)
    X0, X1, BH, Y1, Y2 = 48, 1010, 64, 150, 268
    xs = lambda v: X0 + (X1 - X0) * v / 2400
    for v in range(0, 2401, 400):
        s.line(xs(v), 124, xs(v), Y2 + BH + 10, GRID, 1)
        s.text(xs(v), Y2 + BH + 26, f"${v:,}", 12, MUTED, anchor="middle")
    s.text(X0, Y1 - 8, "The union's war chest, as of December 31, 2025", 14, MUTED)
    s.rect(xs(0), Y1, xs(union) - xs(0), BH, NAVY)
    s.text(xs(union) + 12, Y1 + BH / 2 + 8, f"${union} million", 24, NAVY, weight="bold")
    s.text(X0, Y2 - 8, f"The clubs' withheld central-fund distributions: about ${per} million each, 30 clubs", 14, MUTED)
    s.rect(xs(0), Y2, xs(clubs * 1000) - xs(0), BH, RED)
    s.text(xs(0) + 14, Y2 + BH / 2 + 8, f"about ${clubs} billion", 24, PAPER, weight="bold")
    s.text(xs(clubs * 1000) + 12, Y2 + BH / 2 + 8, f"{times} times", 24, RED, weight="bold")
    s.text(48, H - 30, f"The ${per} million per club comes from a person familiar with the matter; MLB hasn't announced it. The ${clubs} billion and the {times} times are my arithmetic.", 12, MUTED)
    s.text(48, H - 12, "Source: Associated Press, March 31, 2026 (the union's annual LM-2 filing; the per-club figure).", 12, MUTED)
    s.write(stem)


fig_running(KEY)
fig_table("fig-02-cnbc-valuations")
fig_players("fig-04-players-case")
fig_chests("fig-05-war-chests")
fig_ebitda("fig-03-ebitda-by-club")
print("done ->", OUT)

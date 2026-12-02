#!/usr/bin/env python3
"""lockout-day (Dec 2 2026): baseball is locked out; clubs committed more to free agents on the way in than before the
2021 lockout. Tally = week-04/data/signings.csv (through Nov 24) + data/signings-since-nov24.csv (Nov 25 on).
Rules (weeks 2-4): reported terms only; no accepted QOs, extensions, minor-league deals, or posting fees.
Dec 2: the file as saved Tuesday night held 37 new deals ($2,181.5M across 57). A sweep of MLB Trade Rumors' front page
back to Nov 24 found 20 more with reported terms ($145.6M); their rows carry SWEEP in the note. Each deal sits on the day
it was agreed. Then asserts every number and key phrase in draft.md, figures/captions.md, x-thread.md, the paste page,
figures/cover.json and start-here/draft.md. Run from anywhere."""
import csv, html, json, pathlib, re, sys
from datetime import date
ROOT = pathlib.Path(__file__).resolve().parents[1]; LC = ROOT.parent
fails = []
def check(name, got, want, tol=0.005):
    ok = (abs(got - want) <= tol) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    print(("ok   " if ok else "FAIL ") + f"{name}: {got} (want {want})")
    if not ok: fails.append(name)
c = {r["key"]: r for r in csv.DictReader(open(ROOT / "data" / "context.csv"))}
V = lambda k: float(c[k]["value"])
Q = lambda k: c[k]["value"]
A = list(csv.DictReader(open(LC / "week-04" / "data" / "signings.csv")))
B = list(csv.DictReader(open(ROOT / "data" / "signings-since-nov24.csv")))
S = A + B
check("no player counted twice", len({r["player"] for r in S}), len(S), 0)
check("every new row has a source link", all(r["url"].startswith("https://") for r in B), True)
check("no extensions or accepted QOs", [r["player"] for r in S if r["player"].split()[-1] in ("Ewing", "Benge", "Sheets", "Melton", "Bednar", "Jeffers")], [])
WA = round(sum(float(r["value_m"]) for r in A), 2); check("week 4 tally unchanged $M", WA, 1170.8)
WB = round(sum(float(r["value_m"]) for r in B), 2)
T = round(WA + WB, 2)
SWEEP = "added Dec 2 from the MLB Trade Rumors sweep"
SW = [r for r in B if SWEEP in r["note"]]; MATT = [r for r in B if SWEEP not in r["note"]]
check("rows as saved Tuesday night", (len(MATT), round(sum(float(r["value_m"]) for r in MATT), 3)), (37, 1010.725))
check("rows added by the Dec 2 sweep", (len(SW), round(sum(float(r["value_m"]) for r in SW), 3)), (20, 145.6))
check("every sweep row links an MLB Trade Rumors post", all(r["url"].startswith("https://www.mlbtraderumors.com/2026/") for r in SW), True)
check("new rows sorted by date, Nov 25 to Dec 1", ([r["date"] for r in B] == sorted(r["date"] for r in B), B[0]["date"], B[-1]["date"]), (True, "2026-11-25", "2026-12-01"))
check("no minor-league deal, extension or no-terms signing counted", [r["player"] for r in S if r["player"].split()[-1] in ("Miller", "Bradley", "Rasmussen", "Sanoja", "Payamps", "Cousins", "Hamilton", "Rajcic", "Pozo", "Banda", "Fitzgerald")], [])
check("new since Nov 24 $M", WB, 1156.33); check("new deals", len(B), 57, 0)
check("total $M", T, 2327.13); check("deals", len(S), 77, 0)
OVER = round(T - V("nov2021_total"), 2); check("past Nov 2021 $M", OVER, 618.53)
PCT = round(100 * T / V("nov2021_total"), 1); check("share of Nov 2021 %", PCT, 136.2)
check("total rounds to $2.3 billion (title and cover line)", round(T / 1000, 1), 2.3, 0)
check("Nov 2021 total rounds to $1.7 billion", round(V("nov2021_total") / 1000, 1), 1.7, 0)
LATE = round(100 * WB / T, 1); check("share of the money in the final seven days %", LATE, 49.7)
check("Nov 25 to Dec 1 is seven days", (date(2026, 12, 1) - date(2026, 11, 25)).days + 1, 7, 0)
check("still over without Chisholm's player-option deal and Takahashi", T - 20 - 3 > V("nov2021_total"), True)
pad = {r["player"]: float(r["value_m"]) for r in B if r["team"] == "Padres" and r["date"] == "2026-11-29"}
check("the three Padres deals ESPN gave terms for $M", sum(pad[k] for k in ("Seiya Suzuki", "Michael King", "Bryan Abreu")), V("padres_sunday"))
PAD = round(sum(pad.values()), 2); check("Padres Sunday, five deals $M", (len(pad), PAD), (5, 306.5))
check("... which is ESPN's 'more than $300 million' in five deals", PAD > 300 and "five new deals worth more than $300 million in about 50 minutes" == c["padres_50_minutes"]["value"], True)
crossed = None; acc = 0.0; RUN = []
for d in sorted({r["date"] for r in S}):
    acc = round(acc + sum(float(r["value_m"]) for r in S if r["date"] == d), 3); RUN.append((d, acc))
    if crossed is None and acc > V("nov2021_total"): crossed = d
check("day the tally passed $1.7086B (deals on the day agreed)", crossed, "2026-11-28")
SAT = dict(RUN)["2026-11-28"]; check("running total after Nov 28 $M", SAT, 1714.8)
CROSS = round(SAT - V("nov2021_total"), 2); check("... past the 2021 mark by $M", CROSS, 6.2)
check("... and short of it the day before", dict(RUN)["2026-11-27"] < V("nov2021_total"), True)
late_terms = sum(float(r["value_m"]) for r in S if r["player"] in ("Hiromi Itoh",))   # agreed Nov 27, terms public Dec 1
check("dated by when terms were public, Nov 28 ends $1.8M short (note in the draft)", round(V("nov2021_total") - (SAT - late_terms), 2), 1.8)
check("running total ends on Dec 1 at the total", (RUN[-1][0], abs(RUN[-1][1] - T) < 0.01), ("2026-12-01", True))
check("Nov 28 is a Saturday, Nov 29 a Sunday, Nov 30 a Monday", [date(2026, 11, d).strftime("%A") for d in (28, 29, 30)], ["Saturday", "Sunday", "Monday"])
CUBS = {r["player"]: float(r["value_m"]) for r in S if r["team"] == "Cubs"}
check("Cubs: Rogers and Sato $M", CUBS["Trevor Rogers"] + CUBS["Teruaki Sato"], 240.0)
CUBS_MORE = round(sum(CUBS.values()) - 240, 2); check("Cubs: added after week 4 $M", (len(CUBS), CUBS_MORE, sum(CUBS.values())), (4, 10.5, 250.5))
D = {r["player"]: r for r in S}
terms = lambda p: (D[p]["team"], D[p]["years"], float(D[p]["value_m"]))
check("Suzuki", terms("Seiya Suzuki"), ("Padres", "5", 110.0)); check("King", terms("Michael King"), ("Padres", "4", 108.0))
check("Abreu", terms("Bryan Abreu"), ("Padres", "3", 37.5)); check("France", terms("Ty France"), ("Padres", "", 45.0)); check("Bieber", terms("Shane Bieber"), ("Padres", "1", 6.0))
check("Skubal", terms("Tarik Skubal"), ("Mets", "9", 450.0)); check("Chisholm", terms("Jazz Chisholm Jr."), ("Blue Jays", "1", 20.0)); check("Takahashi", terms("Kona Takahashi"), ("D-backs", "1", 3.0))
check("week 4's 20 deals, 57 since", (len(A), len(B)), (20, 57))
check("the last lockout began five years ago to the day", (date(2026, 12, 2).year - date(2021, 12, 2).year, c["lockout_2021_start"]["value"]), (5, "December 2, 2021"))
check("a 99-day lockout from today ends two weeks before Opening Day", (date(2027, 3, 24) - date(2027, 3, 10)).days, 14, 0)
check("MLB sued on Wednesday, November 25", (c["lawsuit_filed"]["value"], date(2026, 11, 25).strftime("%A")), ("2026-11-25", "Wednesday"))
L = (date(2022, 3, 10) - date(2021, 12, 2)).days + 1; check("2021-22 lockout days", L, int(V("lockout_2021_days")), 0)
check("99 days from Dec 2 2026 ends", str(date.fromordinal(date(2026, 12, 2).toordinal() + L - 1)), "2027-03-10")
check("Dec 2 2026 to Feb 9 2027 spring workouts, days", (date(2027, 2, 9) - date(2026, 12, 2)).days, 69, 0)
check("Dec 2 2026 to Mar 24 2027 Opening Day, days", (date(2027, 3, 24) - date(2026, 12, 2)).days, 112, 0)
check("a 99-day lockout ends before Opening Day", date(2027, 3, 10) < date(2027, 3, 24), True)
check("Skubal $450M vs about $214M under the proposal: cut $M", 450 - V("skubal_under_proposal"), 236.0)
check("Dec 2 2026 is a Wednesday", date(2026, 12, 2).strftime("%A"), "Wednesday")
check("lockout confirmed before publishing", c["lockout_confirmed"]["value"].lower().startswith("yes"), True)

WITHHELD = V("mlb_withheld_per_club") * 30 / 1000; check("withheld distributions across 30 clubs $B (my arithmetic)", WITHHELD, 2.25)
check("Forbes context rows carry the figures the draft uses", all(x in c["forbes_avg_value"]["note"] for x in ("126%", "2016", "+308%", "+352%")) and "about 7x revenue (NFL 13.4x, NBA 13.1x" in Q("forbes_multiple"), True)
check("NFL and NBA multiples both round to 13", (round(13.4), round(13.1)), (13, 13))
check("war chest row: as of Dec 31 2025, from withheld licensing money", "as of Dec 31 2025" in c["union_war_chest"]["note"] and "licensing money" in c["union_war_chest"]["note"], True)
check("Strzelecki is not in the count", [r["player"] for r in S if "Strzelecki" in r["player"]], [])

print("\n-- owners vs. union: CNBC's table, Forbes, Spotrac --")
CN = list(csv.DictReader(open(ROOT / "data" / "cnbc-valuations-2026.csv")))
CAVG = next(r for r in CN if r["rank"] == "avg"); CN = [r for r in CN if r["rank"] != "avg"]
check("CNBC table: 30 clubs, ranks 1 to 30, no team twice", ([int(r["rank"]) for r in CN], len({r["team"] for r in CN})), (list(range(1, 31)), 30))
check("CNBC table sorted by value", [float(r["value_b"]) for r in CN] == sorted((float(r["value_b"]) for r in CN), reverse=True), True)
fv = lambda r, k: float(r[k]); col = lambda k: [fv(r, k) for r in CN]; C = {r["team"]: r for r in CN}
AVGS = {k: sum(col(k)) / 30 for k in ("value_b", "revenue_2025_m", "ebitda_2025_m", "debt_pct")}
print("30-club averages from the CSV:", {k: round(v, 3) for k, v in AVGS.items()}, "| CNBC states", dict(value_b=CAVG["value_b"], revenue=CAVG["revenue_2025_m"], ebitda=CAVG["ebitda_2025_m"], debt=CAVG["debt_pct"]))
check("CSV average value rounds to CNBC's $2.95B", round(AVGS["value_b"], 2), 2.95, 0.0001)
check("CSV average EBITDA rounds to CNBC's $7M", round(AVGS["ebitda_2025_m"]), 7, 0)
check("CSV average debt rounds to CNBC's 9%", round(AVGS["debt_pct"]), 9, 0)
# revenue: the 30 rows sum to $12,762M, an average of $425.4M, which rounds to $425M, not CNBC's stated $426M. Each row is rounded
# to the nearest $1M, so the true average lies within $0.5M of 425.4; that range reaches 425.5 and is consistent with 426, no closer.
check("CSV average revenue $M (rounds to 425; CNBC states 426)", round(AVGS["revenue_2025_m"], 1), 425.4)
check("... consistent with CNBC's $426M only within row rounding (gap to 425.5 is 0.1, tolerance 0.5)", 0 < 425.5 - AVGS["revenue_2025_m"] <= 0.5, True)
check("the avg row carries CNBC's stated averages", (CAVG["value_b"], CAVG["revenue_2025_m"], CAVG["ebitda_2025_m"], CAVG["debt_pct"]), ("2.95", "426", "7", "9"))
CMARGIN = round(100 * fv(CAVG, "ebitda_2025_m") / fv(CAVG, "revenue_2025_m"), 1); check("average margin on CNBC's stated averages %", CMARGIN, 1.6)
check("... and the same on the table's sums", round(100 * sum(col("ebitda_2025_m")) / sum(col("revenue_2025_m")), 1), 1.6)
check("CNBC's league margins as stated", Q("cnbc_margins"), "MLB under 2%; NFL 20%; NBA 21%; NHL 22.2%")
NEG = sorted([(r["team"], int(fv(r, "ebitda_2025_m"))) for r in CN if fv(r, "ebitda_2025_m") < 0], key=lambda x: x[1])
check("nine clubs with negative 2025 EBITDA, Mets first", NEG, [("Mets", -280), ("White Sox", -54), ("Phillies", -51), ("Blue Jays", -39), ("Orioles", -21), ("Nationals", -17), ("Rangers", -13), ("Angels", -11), ("Diamondbacks", -11)])
NEGSUM = sum(v for _, v in NEG); check("the nine total $M", NEGSUM, -497, 0)
OTHER8 = NEGSUM + 280; check("the other eight combined $M", OTHER8, -217, 0); check("the Mets' loss is larger than the other eight combined", 280 > -OTHER8, True)
LEAGUE = int(sum(col("ebitda_2025_m"))); check("league EBITDA, all 30 $M", LEAGUE, 203, 0)
EXMETS = LEAGUE + 280; check("the 29 clubs other than the Mets $M", EXMETS, 483, 0)
LREV = int(sum(col("revenue_2025_m"))); check("league revenue, all 30 $M", LREV, 12762, 0)
VX = round(fv(C["Dodgers"], "value_b") / fv(C["Marlins"], "value_b"), 2); RX = round(fv(C["Dodgers"], "revenue_2025_m") / fv(C["Marlins"], "revenue_2025_m"), 2)
check("Dodgers vs Marlins: value 5.71x, revenue 3.12x", (VX, RX), (5.71, 3.12))
check("Dodgers and Marlins rows", (C["Dodgers"]["value_b"], C["Dodgers"]["revenue_2025_m"], C["Marlins"]["value_b"], C["Marlins"]["revenue_2025_m"], C["Marlins"]["rank"]), ("8.00", "950", "1.40", "304", "30"))
check("Dodgers and Yankees in the black on CNBC's table $M", (C["Dodgers"]["ebitda_2025_m"], C["Yankees"]["ebitda_2025_m"]), ("92", "5"))
PADPREM = round(100 * (V("ath_padres_sale") / fv(C["Padres"], "value_b") - 1), 1); check("Padres sale over CNBC's $3.1B %", (C["Padres"]["value_b"], PADPREM), ("3.10", 25.8))
DODUP = round(100 * (fv(C["Dodgers"], "value_b") / V("dodgers_prior_value") - 1), 1); check("Dodgers $5.8B to $8.0B %", DODUP, 37.9)
FL = list(csv.DictReader(open(LC.parent / "mlb-floor-2026" / "data" / "2026-vs-cap-floor.csv")))
TAXPAY = round(sum(float(r["tax_payroll_m"]) for r in FL), 1); check("2026 luxury-tax payrolls, 30 clubs $M", (len(FL), TAXPAY), (30, 6291.2))
PERGAME = round(TAXPAY / V("games_per_season"), 1); check("... per game over 162 $M", PERGAME, 38.8)
check("Brewers and Rays: World Series, both under the proposed floor in the floor piece's data", [(r["team"], r["status"], r["postseason"]) for r in FL if r["team"] in ("MIL", "TB")], [("MIL", "under floor", "World Series"), ("TB", "under floor", "World Series")])
CHESTX = round(V("mlb_withheld_per_club") * 30 / V("union_war_chest"), 1); check("owners' withheld cash vs the union's war chest, times", CHESTX, 5.4)
check("players' share per Meyer", Q("meyer_share"), "55 to 56")
print("\n-- draft, captions, thread, paste page, cover, start-here --")
mm = lambda v: f"${v:,.1f} million"
bb = lambda v: f"${v / 1000:.2f} billion"   # Matt's edited wording: totals of $1 billion and up are written $X.XX billion
TOT, NOV21 = bb(T), bb(V("nov2021_total")); check("totals as written", (TOT, NOV21, bb(WA), bb(WB), mm(OVER), bb(LREV), bb(TAXPAY)), ("$2.33 billion", "$1.71 billion", "$1.17 billion", "$1.16 billion", "$618.5 million", "$12.76 billion", "$6.29 billion"))
COVER = "Locked out. $2.3 billion in."
W1, W2, W3, W4, CUBP = (c[k]["url"] for k in ("call11", "call13", "call16", "week4_piece", "cubs_piece"))
H1 = "# Baseball is locked out. Clubs committed $2.3 billion to free agents on the way in."
DEK = "The owners want a cap. They spent more before this lockout than before the last one, and my call that they wouldn't was wrong."
DRAFT_PHRASES = [
    H1, f"*{DEK}*",
    "Baseball's labor deal expired at 11:59 p.m. ET on Tuesday, and at 12:01 a.m. ET today, Wednesday, December 2, the owners locked out the players.",
    f'Rob Manfred had announced it Tuesday evening in a letter to fans, writing that the league remains "{Q("manfred_letter_cbs")}."',
    f'The union answered that the owners are "{Q("union_lockout_stmt")}."',
    f"It's MLB's {Q('stoppage_number')} work stoppage, by CBS Sports' count, and the second lockout in a row; the last one began on December 2, 2021, five years ago to the day.",
    "Free-agent signings and trades have stopped, and players can't use team facilities or have contact with their clubs, as ESPN's Jesse Rogers laid it out. Players on minor-league deals aren't covered.",
    f"ESPN's Jeff Passan counted {Q('passan_sessions')} sessions over six months and wrote, \"{Q('passan_no_path_full')}\"",
    f"By my count, clubs committed {TOT} to free agents before the freeze, in reported terms, across {len(S)} deals. That's {PCT}% of the {NOV21} they committed in November 2021, the month before the last lockout, and {mm(OVER)} past it.",
    f"\n{COVER}\n",
    f"[Week 4]({W4}) left the count at {bb(WA)} through November 24. The seven days after that added {bb(WB)} across {len(B)} deals.",
    f"By the dates the deals were agreed, the count slipped past 2021's mark on Saturday, November 28, by ${CROSS} million.",
    f"The Padres added ${PAD} million on Sunday night in five deals, inside about 50 minutes by ESPN's Alden Gonzalez's account: Seiya Suzuki for five years and $110 million, Michael King for four years and $108 million, a $45 million guarantee for Ty France, Bryan Abreu for three years and $37.5 million, and Shane Bieber for one year and $6 million.",
    "The biggest deal is still Tarik Skubal's, nine years and $450 million from the Mets.",
    f"MLB's proposal would hold any one free agent to {V('fa_cap_pct'):.0f}% of his team's payroll, and the AP's Ronald Blum reported that Skubal would have been limited to about ${V('skubal_under_proposal'):.0f} million over five seasons.",
    "reported terms only, and no accepted qualifying offers, extensions, minor-league deals or posting fees",
    "Jazz Chisholm Jr.'s $20 million from the Blue Jays includes a $16 million player option for 2028, as reported; take his deal out, and Kona Takahashi's $3 million with it, and the count is still far over.",
    f"The Cubs' $240 million for Trevor Rogers and Teruaki Sato, [the subject of last week's piece]({CUBP}), is in there, along with another ${CUBS_MORE} million they added before the freeze.",
    f"Call 11, in [week 1]({W1}), was no new agreement by 11:59 p.m. ET on December 1 and a lockout on December 2. Right.",
    f"Call 13, in [week 2]({W2}), was that clubs would commit less to free agents before the lockout than November 2021's $1.7 billion. Wrong, by {mm(OVER)}; I graded it in The Ledger on Monday.",
    f"I expected the market to slow as the deadline got close, and it did the opposite: {LATE}% of the money landed in the final seven days.",
    f"Call 16, in [week 3]({W3}), is that the union doesn't file a disclaimer of interest before April 1, 2027. Open",
    f"On November 25 MLB sued the union in {Q('lawsuit_court')}, asking for a declaratory judgment that a lockout doesn't violate antitrust law, the AP reported.",
    "Passan reads the suit as a move to stop the union from dissolving itself so players can sue.", f'The union called it "{Q("union_frivolous")}."',
    f"MLB wants a salary cap of ${V('cap_2028')} million and a floor of ${V('floor_2028')} million starting in 2028, with {V('mlb_revenue_share'):.0f}% of defined revenues going to players and a ${V('mlb_min_proposal'):.0f} million minimum salary, up from ${V('min_current'):,.0f}.",
    f'"{Q("manfred_cap")[:-1]}," Manfred said on November 18.',
    f'The union has proposed a competitive integrity tax on low-spending teams and a $1.5 million minimum, and Bruce Meyer, its interim executive director, has called the cap a "{Q("meyer_nuclear")}."',
    f"Only {V('ath_10_inside'):.0f} of the 30 clubs fit between the proposed cap and floor on 2026 payrolls, Jennings wrote; 8 would have to cut and 12 would have to spend more, the same split [week 1]({W1}) counted.",
    "For players on those 12 clubs, a floor is guaranteed money.",
    f"CNBC's team valuations, published in March, put the average club at ${CAVG['value_b']} billion in value, ${CAVG['revenue_2025_m']} million in 2025 revenue and ${CAVG['ebitda_2025_m']} million in EBITDA, a {CMARGIN}% margin; CNBC's comparable figures are 20% for the NFL and 21% for the NBA.",
    "Nine of the 30 clubs came out negative on CNBC's estimates: the Mets at -$280 million, then the " + ", ".join(f"{n} (-${-v} million)" for n, v in NEG[1:-1]) + f" and {NEG[-1][0]} (-${-NEG[-1][1]} million).",
    f"Forbes, estimating separately, counts {Q('forbes_losses').replace('operated', 'that operated')}.",
    f"CNBC has the Dodgers at $8 billion in value and $950 million in revenue and the Marlins at $1.4 billion and $304 million, which is {VX} times on value and {RX} times on revenue.",
    "Forbes's Hank Tucker wrote on October 29 that baseball teams sell for about 7 times revenue, against about 13 for NFL and NBA teams, and that the average MLB team's value is up 126% since 2016, against 308% for the NFL and 352% for the NBA.",
    "The owners' argument, as The Athletic has reported it, is that payroll certainty closes that gap.",
    "These owners committed more to free agents on the way into this lockout than into the last one",
    f"The Dodgers went from ${V('dodgers_prior_value')} billion to $8 billion in a year on CNBC's numbers, up {DODUP}%, and the Padres sold for ${V('ath_padres_sale')} billion, The Athletic reported, {PADPREM}% above CNBC's $3.1 billion; [the scarcity piece]({c['scarcity_piece']['url']}) found buyers paying over the published value as a pattern.",
    f"The Mets' loss is larger than the other eight combined (-${-OTHER8} million). Leave the Mets out and the other 29 clubs made ${EXMETS} million between them; all 30 together made ${LEAGUE} million of EBITDA on {bb(LREV)} of revenue. Those sums are my arithmetic on CNBC's table.",
    "CNBC has the Dodgers $92 million in the black and the Yankees $5 million, and both are on Forbes's list.",
    f"Players already receive {Q('meyer_share')} percent of revenue under the owners' own definitions, Meyer told the Boston Globe in November, so a 50% share is a cut.",
    f"when the Brewers and Rays, two clubs my [floor piece]({c['floor_piece']['url']}) found under the owners' proposed floor, played the World Series",
    f"The Athletic's analysis was that \"{Q('ath_math_supports')}\" the union, with payroll mattering more in the regular season.",
    f"Luxury-tax payrolls for 2026 totaled {bb(TAXPAY)} across the 30 clubs on Spotrac's figures, about ${PERGAME} million for each of the 162 games on the schedule.",
    "Tax payroll includes benefits, so that's an approximation of what's at stake, not a count of lost salary.",
    "The date that makes waiting expensive for the owners is roughly the end of May: lose 60 games in 2027, The Athletic reported, and the national TV deals due to expire after 2028 run a year longer; Passan puts the line at June 1 and says MLB is banking on the payday that follows.",
    "2021-22 was about issues inside the existing system, and this is the first aggressive push for a cap since 1994.",
    f"The union went into this with a ${V('union_war_chest'):.0f} million war chest as of December 31, 2025, built by withholding players' licensing money, the AP reported.",
    f"The clubs have about ${V('mlb_withheld_per_club'):.0f} million each in withheld central-fund distributions, a person familiar with the matter told the AP; MLB hasn't announced it.",
    f"Across 30 clubs that's about ${WITHHELD} billion, {CHESTX} times the union's fund. Both of those figures are my arithmetic, not reported ones.",
    "Spring workouts are scheduled to start on February 9, which is 69 days away, and Opening Day is March 24, 112 days away.",
    f"The last lockout ran {L} days. One of the same length starting today would end on March 10, 2027, two weeks before Opening Day. That's arithmetic, not a forecast.",
    "Rogers's calendar has the sides needing a deal around February 1 to start on time, with spring games canceled if camps aren't open by about February 12, and ESPN expects the lockout to last until at least early March.",
    f"My call in [week 4]({W4}) was that this one runs longer.",
    f"## What I expect\n\nCall 18 is the one I made in week 4 and never numbered, so I'm logging it late: the lockout lasts longer than the last one's {L} days, which means past March 10, 2027. Checkable against MLB and MLBPA announcements.",
    "Peter Strzelecki's deal with the Braves, late on November 30, came with no reported terms and isn't counted.",
    f"from the {len(A)} deals in week 4's file and {len(B)} more agreed from November 25 through December 1",
    f"so {TOT} is the least clubs committed", "Each deal sits on the day it was agreed, even when the terms came out later.",
    f"Disclosure: I held Cubs season tickets from 1998 to 2021. The Cubs' ${sum(CUBS.values())} million in four signings is part of the count.",
    f"with all {len(S)} signings and their links",
]
def LINKS(t): return re.findall(r"\]\((https?://\S+?)\)(?=[,.']?(?:\s|$|s\b))", t, re.M)
def norm(t): return re.sub(r"[ \t]+", " ", t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"'))
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?(?:\s?(?:million|billion|%))?")
KNOWN = set()
for ph in DRAFT_PHRASES: KNOWN |= {x.rstrip(",.") for x in NUMBER.findall(re.sub(r"\]\([^)]*\)", "]", ph))}
DATED = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:, \d{4})?\b|"
                   r"\b\d{1,2}:\d\d [ap]\.m\.|\b2021-22\b|\bfig-0[1-5]\b|\b[Ww]eeks? [1-4]\b|week-04|\bCall 1[1368]\b|\b10th work stoppage\b")
ORDINAL = re.compile(r"\b\d+(?:st|nd|rd|th)\b")
def stray_numbers(text, label, least):
    text = re.sub(r"\[[^\]]*\]\([^)]*\)", "[]", text)       # linked titles and their targets are other people's words
    body = DATED.sub("", norm("\n".join(l for l in text.splitlines() if not l.startswith("![") and "captions.md, fig-" not in l and not l.startswith("**fig-"))))
    scanned = [f.rstrip(",.") for f in NUMBER.findall(body)]
    check(f"{label}: numbers scanned", len(scanned) > least, True)
    for fig in scanned:
        if fig not in KNOWN: check(f"{label}: number not traced to the data: {fig}", False, True)
DR = ROOT / "draft.md"
raw = DR.read_text(); draft = norm(raw)
for ph in DRAFT_PHRASES: check(f"draft says: {ph.strip()[:70]}", norm(ph) in draft, True)
pub = raw.split("## Not for publication")[0]
stray_numbers(pub, "draft", 40)
check("no em dashes", "—" in raw, False)
check("no ordinals (the one allowed is CBS's count, '10th work stoppage', and its headline)", ORDINAL.findall(raw.replace("10th work stoppage", "")), [])
check("call 13 graded wrong in the draft", "Wrong, by" in pub, True)
head = raw.split("\n---\n")[0].strip().splitlines()
check("H1 first, dek last in the head", (head[0], head[-1]), (H1, f"*{DEK}*"))
print(f"dek: {len(DEK)} characters"); check("dek under 150 characters", len(DEK) < 150, True)
check("house layout: sections in order", re.findall(r"^## (.+)$", pub, re.M),
      ["What happened overnight", "The money on the way in", "Owners vs. union: each side's case", "Who can wait longer", "Grading myself", "The clock", "What I expect", "About this piece", "Sources"])
check("Not for publication comes last", raw.count("## Not for publication") == 1 and raw.index("## Sources") < raw.index("## Not for publication"), True)
check("no [MATT TO CONFIRM] tag left, in the piece or the notes", raw.count("[MATT TO CONFIRM]"), 0, 0)
check("the February 9 call is gone: February 9 appears once, as the workout date", (pub.count("February 9"), "runs past February 9" in raw, "number 17" in pub, "Call 17" in pub), (1, False, False, False))
check("The Athletic's $2.6 billion, and its NBA and NFL values, are out", [x for x in ("$2.6 billion", "$5.4 billion", "$7.1 billion") if x in pub], [])
WHO = pub.split("## Who can wait longer")[1].split("\n## ")[0]; print(f"Who can wait longer: {len(WHO.split())} words"); WHO_PROSE = re.sub(r"!\[.*?\]\(.*?\)|\*\[Caption.*?\]\*", "", WHO); check("Who can wait longer keeps only the war chests (under 100 words of prose)", len(WHO_PROSE.split()) < 100, True)
WHO = WHO_PROSE + ("\n" + f"figures/fig-05-war-chests.png" if "figures/fig-05-war-chests.png" in WHO else "")
check("Who can wait longer keeps only the war chests (under 100 words, no Forbes, no Padres)", len(WHO.split()) < 100 and not any(x in WHO for x in ("Forbes", "Padres", "126%")), True)
OVU = pub.split("## Owners vs. union: each side's case")[1].split("\n## ")[0]
OVU_WORDS = len(re.sub(r"!\[.*?\]\(.*?\)|\*\[Caption.*?\]\*|\]\([^)]*\)", "", OVU).split()); print(f"Owners vs. union: {OVU_WORDS} words")
check("Owners vs. union: four parts in order, then the TV-deadline close", [m for m in re.findall(r"^\*\*(.+?)\.\*\*", OVU, re.M)], ["The owners' case", "Where the owners' case is weak", "The players' case", "Where the players' case is weak"])
check("... the close is the last paragraph and names the end of May", "roughly the end of May" in OVU.strip().split("\n\n")[-1], True)
ONCE = ["$415 million", "$75 million", "$2.25 billion", "$3.9 billion", "$214 million", "$258.2 million", "$180.2 million", "about 7 times revenue", "126%", "308%", "352%", "12 teams", "5.71", "3.12",
        "Only 10 of the 30", "60 games", "June 1", "$5.8 billion", "25.8%", "37.9%", "$483 million", "$203 million", "$12.76 billion", "$6.29 billion", "$38.8 million", "5.4 times", "nuclear bomb", "since 1994", "55 to 56", "$280 million", "war chest"]
check("no fact appears twice: each of these is in the body exactly once", [x for x in ONCE if re.sub(r"!\[.*?\]\(.*?\)|\*\[Caption.*?\]\*", "", pub.split("## About this piece")[0]).count(x) != 1], [])
check("the folded sections are gone", [h for h in ("## Where the two sides stand",) if h in pub], [])
check("CBS piece dated December 1, 2026 in Sources", "work stoppage in league history](https://www.cbssports.com/mlb/news/mlb-lockout-owners-mlbpa-salary-cap/), December 1, 2026" in pub, True)
check("Forbes's real headline in Sources", "Forbes (Hank Tucker), [The Billion-Dollar Reason MLB Team Owners Are Willing To Risk A Lockout](" in pub and "October 29, 2026" in pub, True)
check("CNBC and NBC Chicago in Sources", f"[CNBC's official MLB team valuations 2026]({c['cnbc_piece']['url']}), March 13, 2026" in pub and f"NBC Chicago, [MLB franchise valuations 2026]({c['nbc_chicago_piece']['url']}), March 17, 2026" in pub, True)
check("cover line appears once in the published part, on its own line", (pub.count(COVER), f"\n\n{COVER}\n\n" in pub), (1, True))
check("disclosure verbatim", "I held Cubs season tickets from 1998 to 2021." in pub, True)
check("the lockout is stated as fact only because the data says it is confirmed", Q("lockout_confirmed").lower().startswith("yes") and "the owners locked out the players" in pub, True)
check("no stale outline figures", [x for x in ("$1.9 billion", "1,946.8", "113.9%", "238.2", "255.5", "2,181.5", "$2.2 billion") if x in pub], [])
check("the Globe line that could not be verified is not used", "motivate the parties" in pub, False)
check("Passan and The Athletic revenue figures not merged (neither used)", any(x in pub for x in ("$13 billion", "$12 billion")), False)
body = pub.split("## About this piece")[0]
check("weeks 1 to 4 and the Cubs piece linked in the body", all(f"]({u})" in body for u in (W1, W2, W3, W4, CUBP)), True)
src = raw.split("## Sources")[1].split("\n---\n")[0]
items = [l for l in src.splitlines() if l.strip()]
check("Sources: every line a bulleted link", all(l.startswith("- ") and "](http" in l for l in items), True)
links = LINKS(src)
check("Sources: one link per line found", len(links), len(items), 0)
check("Sources: no duplicate links", len(links), len(set(links)), 0)
known_urls = {r["url"] for r in c.values()} | {r["url"] for r in S}
house = ("ledgerandwhistle.substack.com", "github.com/mgag70-prog")
for u in links:
    if not any(h in u for h in house): check(f"source link is in the data files: {u[:70]}", u in known_urls, True)
for u in LINKS(body): check(f"body link is listed in Sources: {u[:60]}", u in links, True)
for name in ("Tarik Skubal", "Shane Bieber", "Seiya Suzuki", "Ty France", "Jazz Chisholm Jr."):
    check(f"Sources lists the source for {name}", D[name]["url"] in links, True)
WORDS = len(re.findall(r"\b[\w'.$%,-]+\b", re.sub(r"!\[.*?\]\(.*?\)|\*\[Caption.*?\]\*", "", body)))
PROSE = len(re.sub(r"!\[.*?\]\(.*?\)|\*\[Caption.*?\]\*|\]\([^)]*\)|^#+ .*$", "", body, flags=re.M).split())
print(f"draft body: {WORDS} words by week 4's counter (link targets counted), {PROSE} words of prose")
check("prose about 1,800 words at most", 1400 <= PROSE <= 1800, True)

# quotes and facts against the pages saved in raw/ (gitignored, so this block runs only where they exist)
RAWD = ROOT / "raw"
def page(stem):
    f = next(iter(RAWD.glob(stem + "*.html")), None)
    return None if f is None else norm(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", f.read_text(errors="ignore"), flags=re.S)))))
ON_PAGE = [
    ("www-espn-com-mlb-story-id-50654055", [Q("passan_no_path_full"), Q("passan_six_months"), Q("passan_banking"), "around June 1", "to prevent it from dissolving the MLBPA"]),
    ("www-espn-com-mlb-story-id-50647854", ["At 12:01 a.m., MLB locked out its players", "can't have contact with their teams or use their facilities", "players who signed minor league deals are under no lockout restrictions",
                                             "reach an agreement around Feb. 1", "aren't in camp by about Feb. 12", "lasts until at least early March", "Opening Day, which is March 24"]),
    ("www-espn-com-mlb-story-id-50523785", [Q("manfred_cap")[:-1]]),
    ("www-espn-com-mlb-story-id-50641289", [Q("padres_50_minutes")]),
    ("medicinehatnews", ['called it a "nuclear bomb."', "at most about $214 million over five seasons", "share 50% of defined revenues with players", "from $780,000 to $1 million",
                         "competitive integrity tax", "workouts on Feb. 9 and opening day on March 24", "$258.2 million for 2028, with a floor of $180.2 million", "Ronald Blum"]),
    ("sports-yahoo-com-mlb-articles-major-league", ["in federal court on Wednesday", "U.S. District Court in Manhattan", "completely frivolous", "declaratory judgment"]),
    ("www-mlb-com-news-mlb-lockout-begins", ["implemented a lockout of its players at 12:01 a.m. ET Wednesday", "on Tuesday evening in a letter to fans"]),
    ("cbs-lockout-dec1", ["remain committed to reaching an agreement without disrupting the 2027 season", Q("union_lockout_stmt"), "10th work stoppage in league history", "Dayn Perry", "three-year, $45 million deal"]),
    ("www-mlb-com-news-mlb-lockout-begins", ["remain committed to reaching an agreement without disrupting the 2027 season", Q("union_lockout_stmt")]),
    ("ap-war-chest", ["war chest to $415 million", "about $75 million per club in withheld central fund distributions, a person familiar with the action told The Associated Press", "withheld 100% of licensing money", "as of Dec. 31", "Ronald Blum"]),
    ("mlbtr-front-page-7", ["Peter Strzelecki are in agreement on a deal"]),
    ("cnbc-valuations", ["worth $2.95 billion", "margin of under 2% on average revenue of $426 million and average EBITDA of $7 million", "the comparable margin for the NFL was 20%, the NBA 21%", "Padres at $3.1 billion", "Dodgers , worth $8 billion", "Michael Ozanian"]),
    ("nbcchicago-valuations", ["after being valued at $5.8 billion last year", "Miami Marlins ($1.4B)"]),
    ("mlbtr-padres-to-sign-shane-bieber", ["one-year, $6MM contract"]), ("mlbtr-padres-close-to-agreement-with-ty-france", ["guaranteed $45MM"]),
    ("mlbtr-cubs-to-sign-hiromi-itoh", ["$8MM guarantee"]), ("mlbtr-yankees-to-sign-luis-arraez", ["$45MM guarantee"]),
]
if RAWD.exists() and any(RAWD.glob("*.html")):
    for stem, needles in ON_PAGE:
        text = page(stem)
        if text is None: check(f"saved page {stem}", False, True); continue
        for n in needles: check(f"on the saved page ({stem[:28]}): {n[:55]}", norm(n) in text, True)
else:
    print("raw/ pages not present: quote and fact checks against saved pages skipped")

captxt = (ROOT / "figures" / "captions.md").read_text(); KEY = "fig-01-running-total"
KEYS = (KEY, "fig-02-cnbc-valuations", "fig-03-ebitda-by-club", "fig-04-players-case", "fig-05-war-chests")
for k in KEYS: check(f"slot and caption for {k}", f"**{k}**" in captxt and f"captions.md, {k}]" in raw and f"figures/{k}.png" in raw, True)
slot = lambda k: raw.index(f"figures/{k}.png")
check("fig-02 sits right after the owners'-case margins paragraph", raw[:slot(KEYS[1])].rstrip().rsplit("\n\n", 1)[0].rstrip().endswith("including the Dodgers, Mets, Phillies and Yankees."), True)
check("fig-03 sits right after the paragraph with the Mets sentence", "The Mets' loss is larger than the other eight combined" in raw[:slot(KEYS[2])].rstrip().rsplit("\n\n", 2)[1] and raw[:slot(KEYS[2])].rstrip().rsplit("\n\n", 1)[0].rstrip().endswith("the Padres sale says it's there."), True)
check("figures in order in the draft", [slot(k) for k in KEYS] == sorted(slot(k) for k in KEYS), True)
check("fig-04 closes the players'-case part", raw[:slot(KEYS[3])].rstrip().rsplit("\n\n", 1)[0].rstrip().endswith("with payroll mattering more in the regular season.") and raw[slot(KEYS[3]):].split("\n\n")[2].startswith("**Where the players' case is weak.**"), True)
check("fig-05 sits in Who can wait longer, after its paragraph", f"figures/{KEYS[4]}.png" in WHO and raw[:slot(KEYS[4])].rstrip().rsplit("\n\n", 1)[0].rstrip().endswith("Both of those figures are my arithmetic, not reported ones."), True)
SHARE_LO, SHARE_HI = (int(x) for x in Q("meyer_share").split(" to ")); check("players' share now, per the union: 55 to 56 percent; proposal 50", (SHARE_LO, SHARE_HI, V("mlb_revenue_share")), (55, 56, 50.0))
check("Skubal: $450M over nine years against about $214M over five seasons", (terms("Tarik Skubal"), V("skubal_under_proposal"), "five seasons" in c["skubal_under_proposal"]["note"]), (("Mets", "9", 450.0), 214.0, True))
check("war chests: $415M, about $75M a club, about $2.25B, 5.4 times", (V("union_war_chest"), V("mlb_withheld_per_club"), WITHHELD, CHESTX), (415.0, 75.0, 2.25, 5.4))
TOPV, BOTV = C["Yankees"], C["Marlins"]; check("table runs from the Yankees (rank 1) to the Marlins (rank 30)", (CN[0]["team"], CN[-1]["team"]), ("Yankees", "Marlins"))
EB = sorted(((r["team"], int(fv(r, "ebitda_2025_m"))) for r in CN), key=lambda x: -x[1]); check("EBITDA runs from the Dodgers at $92M to the Mets at -$280M", (EB[0], EB[-1]), (("Dodgers", 92), ("Mets", -280)))
POS = [x for x in EB if x[1] > 0]; check("21 clubs positive, nine negative, none at zero", (len(POS), len(NEG), len(EB)), (21, 9, 30))
CAP_PHRASES = [
    f"CNBC's estimates for all 30 clubs, sorted by value, from the Yankees at ${fv(TOPV, 'value_b'):.2f} billion to the Marlins at ${fv(BOTV, 'value_b'):.2f} billion, with 2025 revenue, 2025 EBITDA and debt as a share of value.",
    f"The nine shaded clubs had negative EBITDA. CNBC's averages for the 30 are ${CAVG['value_b']} billion in value, ${CAVG['revenue_2025_m']} million in revenue, ${CAVG['ebitda_2025_m']} million in EBITDA and debt at {CAVG['debt_pct']}% of value.",
    f"2025 EBITDA for all 30 clubs on CNBC's estimates, from the Dodgers at ${EB[0][1]} million to the Mets at -${-EB[-1][1]} million.",
    f"Left: players receive {Q('meyer_share')} percent of revenue now, by the union's count under the owners' own definitions, against the {V('mlb_revenue_share'):.0f} percent MLB has proposed from 2028.",
    f"Right: Tarik Skubal's contract, $450 million over nine years, against the about ${V('skubal_under_proposal'):.0f} million over five seasons the AP reported MLB's proposal would have allowed.",
    "The terms differ, so the two bars are totals and not a like-for-like comparison. Source: Boston Globe, November 17, 2026; Associated Press, November 30, 2026.",
    f"The union's war chest was ${V('union_war_chest'):.0f} million as of December 31, 2025, the AP reported from its annual filing.",
    f"The clubs have about ${V('mlb_withheld_per_club'):.0f} million each in withheld central-fund distributions, a person familiar with the matter told the AP, which comes to about ${WITHHELD} billion across 30 clubs, {CHESTX} times the union's fund.",
    f"The ${WITHHELD} billion and the {CHESTX} times are my arithmetic. Source: Associated Press, March 31, 2026.",
    f"Nine clubs were negative, and the Mets' loss is larger than the other eight combined (-${-OTHER8} million). The other 29 clubs made ${EXMETS} million between them and all 30 made ${LEAGUE} million; those sums are my arithmetic on CNBC's table.",
]
for ph in CAP_PHRASES:
    check(f"captions say: {ph[:60]}", ph in norm(captxt), True)
    KNOWN |= {x.rstrip(",.") for x in NUMBER.findall(ph)}
check("both new captions carry the source line", captxt.count("Source: CNBC, March 13, 2026. EBITDA and values are CNBC estimates."), 2, 0)
for ph in (f"The count stood at {bb(WA)} through November 24, passed the {NOV21} clubs committed in November 2021 on November 28, took in the Padres' ${PAD} million on November 29, and finished at {TOT} across {len(S)} deals, {PCT}% of the 2021 figure",
           "with each deal on the day it was agreed", "Reported terms only, so the true total can't be lower."):
    check(f"captions say: {ph[:60]}", ph in norm(captxt), True)
stray_numbers("\n".join(l for l in captxt.splitlines() if l and not l.startswith("**") and not l.startswith("#")), "captions", 5)
check("captions: no em dashes, no ordinals", ("—" in captxt, ORDINAL.findall(captxt)), (False, []))
for stem in [k + ext for k in KEYS for ext in (".svg", ".png", "-700.png")]:
    check(f"figure file exists: {stem}", (ROOT / "figures" / stem).exists(), True)

thread = (ROOT / "x-thread.md").read_text()
posts = re.split(r"^## Post \d+.*$", thread, flags=re.M)[1:]
check("thread has 4 or 5 posts", len(posts) in (4, 5), True)
for i, tbody in enumerate(posts, 1):
    text = "\n".join(l for l in tbody.strip().splitlines() if not l.startswith("Attach:")).strip()
    length = len(re.sub(r"https?://\S+|\[URL\]", "x" * 23, text))
    check(f"post {i} length {length} under 280", length < 280, True)
    for fig in NUMBER.findall(re.sub(r"https?://\S+|\[URL\]", "", text)):
        if norm(fig.rstrip(",.")) not in draft: check(f"post {i} figure verbatim in draft: {fig}", False, True)
    for quote in re.findall(r'"([^"]+)"', norm(text)): check(f"post {i} quote verbatim in draft: {quote[:40]}", quote in draft, True)
check("thread ends with the cover line and the piece link", posts[-1].strip().endswith(f"{COVER}\nhttps://ledgerandwhistle.substack.com/p/baseball-is-locked-out-clubs-committed"), True)
check("thread carries the piece link once and no placeholder", (thread.split("## Post 1")[1].count("[URL]"), len(re.findall(r"https?://", thread.split("## Post 1")[1]))), (0, 1))
check("fig-01 attached to post 1", f"Attach: `figures/{KEY}.png`" in posts[0], True)
check("thread: disclosure carried", "I held Cubs season tickets from 1998 to 2021." in thread, True)
check("thread: no em dashes, ordinals or hashtags", ("—" in thread, ORDINAL.findall(thread), re.search(r"(^|\s)#\w", "\n".join(posts)) is not None), (False, [], False))

paste = ROOT / "paste-into-substack.html"
check("paste page exists (run build_paste.py)", paste.exists(), True)
if paste.exists():
    pg = paste.read_text()
    check("paste: stops above Not for publication", "Not for publication" not in pg and "READ FIRST" not in pg, True)
    check("paste: every draft link live", all(f'href="{u}"' in pg for u in LINKS(pub)), True)
    check("paste: no raw markdown links left", "](" in pg, False)
    check("paste: no em dashes", "—" in pg, False)
    check("paste: five figure slots, each with its caption", ([pg.count(f"[Insert image: figures/{k}.png]") for k in KEYS], "with each deal on the day it was agreed" in pg, pg.count("EBITDA and values are CNBC estimates."), "not a like-for-like comparison" in pg, "are my arithmetic. Source: Associated Press, March 31, 2026." in pg), ([1, 1, 1, 1, 1], True, 2, True, True))
    check("paste: cover line carried over, no tag", COVER in pg and "[MATT TO CONFIRM]" not in pg, True)
    check("paste: the new section and call 18 are in", "<h2>Who can wait longer</h2>" in pg and "Call 18 is the one I made in week 4" in pg, True)
    check("paste: title and total current", html.escape(H1[2:], quote=False) in pg and TOT in pg, True)
check(".gitignore keeps the paste page, raw pages and cover background local", all(x in (LC.parent / ".gitignore").read_text().splitlines() for x in
      ("lockout-countdown-2026/*/paste-into-substack.html", "lockout-countdown-2026/*/raw/", "lockout-countdown-2026/*/figures/raw/")), True)

cj = ROOT / "figures" / "cover.json"
check("cover.json exists", cj.exists(), True)
if cj.exists():
    cfg = json.loads(cj.read_text())
    check("cover: headline is the cover line", " ".join(cfg["headline"]), COVER)
    check("cover: option B2 installed (seed 7505), square settings recorded", (cfg.get("builder"), cfg.get("option"), cfg.get("seed"), cfg.get("square_crop_x"), cfg.get("formats")), ("cover-options", "B2", 7505, 0.84, {"square": {"headline_max_width": 0.62}}))
    opts = ROOT / "figures" / "cover-options"
    check("cover: installed files are option B2's, byte for byte", all((ROOT / "figures" / f"cover-fal-{s}.png").read_bytes() == (opts / f"option-B2-{s}.png").read_bytes() for s in ("1200x630", "1080x1080")), True)
    for f in ("cover-fal-1200x630.png", "cover-fal-1080x1080.png", "cover-prompt.md"): check(f"cover file exists: {f}", (ROOT / "figures" / f).exists(), True)

SH = LC.parent / "start-here" / "draft.md"
sh = SH.read_text()
check("start-here: the 13-days link is gone", "13-days-left" in sh or "13 days left" in sh, False)
check("start-here: links this piece by its title and live URL", f"[{H1[2:]}](https://ledgerandwhistle.substack.com/p/baseball-is-locked-out-clubs-committed)" in sh, True)
check("start-here: Wednesday line no longer promises a countdown", "Right now that's the countdown to baseball's lockout." in sh, False)
print(f"\n{len(fails)} FAILED: {fails}" if fails else "\nALL CHECKS PASS")
if fails and __name__ == "__main__": sys.exit(1)   # importers (figures/build_figures.py) read `fails` themselves

#!/usr/bin/env python3
"""CFB Playoff Money, week 1 (Wed Dec 9, 2026): what the bracket is worth. Performance payments go to conferences
($4M qualify, +$4M QF, +$6M SF, +$6M title game; bye teams are already quarterfinalists). Travel $3.18M per game to the school."""
import csv, html, itertools, json, pathlib, re, sys
from collections import defaultdict
ROOT = pathlib.Path(__file__).resolve().parents[1]
fails = []
def check(name, got, want, tol=0.005):
    ok = (abs(got - want) <= tol) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    print(("ok   " if ok else "FAIL ") + f"{name}: {got} (want {want})")
    if not ok: fails.append(name)
B = list(csv.DictReader(open(ROOT / "data" / "bracket.csv")))
c = {r["key"]: r for r in csv.DictReader(open(ROOT / "data" / "context.csv"))}
V = lambda k: float(c[k]["value"])
Q, QF, SF, F, TR = V("pay_qualify"), V("pay_qf"), V("pay_sf"), V("pay_final"), V("travel_per_round")
check("12 teams, 4 byes", (len(B), sum(r["bye"] == "yes" for r in B)), (12, 4))
check("first-round pairs sum to 17", all(int(r["seed"]) + int(r["first_round_opponent_seed"]) == 17 for r in B if r["bye"] == "no"), True)
MAXT = Q + QF + SF + F; check("max performance money per team $M", MAXT, 20.0)
POOL = 12 * Q + 8 * QF + 4 * SF + 2 * F; check("total performance pool $M", POOL, 116.0)
guar = {r["team"]: Q + (QF if r["bye"] == "yes" else 0) for r in B}
G = sum(guar.values()); check("guaranteed as of Selection Day $M", G, 64.0)
check("still to be decided on the field $M", POOL - G, 52.0)
check("guaranteed share of pool %", round(100 * G / POOL, 1), 55.2)
conf = defaultdict(lambda: [0, 0.0, 0.0])
for r in B:
    k = conf[r["conference"]]; k[0] += 1; k[1] += guar[r["team"]]
    k[2] += MAXT if True else 0
order = sorted(conf.items(), key=lambda kv: (-kv[1][1], kv[0]))
print("conference: bids, guaranteed $M")
for k, v in order: print(f"  {k}: {v[0]}, {v[1]}")
check("SEC bids, guaranteed", (conf["SEC"][0], conf["SEC"][1]), (3, 16.0))
check("Big 12 bids, guaranteed", (conf["Big 12"][0], conf["Big 12"][1]), (3, 16.0))
check("ACC bids, guaranteed", (conf["ACC"][0], conf["ACC"][1]), (2, 12.0))
check("Big Ten bids, guaranteed", (conf["Big Ten"][0], conf["Big Ten"][1]), (2, 8.0))
check("Notre Dame guaranteed (keeps all)", conf["Independent"][1], 8.0)
check("Pac-12 (Boise State) guaranteed", conf["Pac-12"][1], 4.0)
check("Big 12: Utah's guaranteed $8M split 16 ways $M per school", 8 / 16, 0.5)
check("Big 12: everything its 3 teams have locked, per school $M", conf["Big 12"][1] / 16, 1.0)
check("Big 12: title run $20M / 16 per school", 20 / 16, 1.25)
check("travel: bye team that wins it all plays 3 games $M", round(3 * TR, 2), 9.54)
check("travel: first-round team that wins it all plays 4 games $M", round(4 * TR, 2), 12.72)
check("champion from first round: performance + travel $M", round(MAXT + 4 * TR, 2), 32.72)
check("champion with a bye: performance + travel $M", round(MAXT + 3 * TR, 2), 29.54)
check("a bye is worth $4M guaranteed plus one fewer game", QF, 4.0)
check("TV deal: $1.3B/yr; performance pool share %", round(100 * POOL / 1300, 1), 8.9)
# SEC hybrid: what Georgia (bye) keeps at each stage vs what goes to the conference
SECK = {"QF": 3.5, "SF": 3.75, "F": 4.0}
check("SEC school-level bonus if Georgia reaches the title game $M (QF+SF+F, per FanSided schedule)", sum(SECK.values()), 11.25)
check("... vs performance money Georgia generates by then $M", Q + QF + SF + F, 20.0)
# --- every possible result of the 11 games: what each conference can still reach, and the Call 20 count ---
S = {int(r["seed"]): r["conference"] for r in B}
outcomes = []
for bits in itertools.product((0, 1), repeat=11):
    b = iter(bits); pick = lambda hi, lo: hi if next(b) else lo
    w89, w512, w710, w611 = pick(8, 9), pick(5, 12), pick(7, 10), pick(6, 11)
    q1, q4, q2, q3 = pick(1, w89), pick(4, w512), pick(2, w710), pick(3, w611)   # pairings: data/context.csv, bracket_official
    sa, sb = pick(q1, q4), pick(q2, q3)                                          # Orange: 1/4 side; Sugar: 2/3 side
    champ = pick(sa, sb)
    money = defaultdict(float)
    for s in S: money[S[s]] += Q
    for s in (1, 2, 3, 4, w89, w512, w710, w611): money[S[s]] += QF
    for s in (q1, q4, q2, q3): money[S[s]] += SF
    for s in (sa, sb): money[S[s]] += F
    outcomes.append((money, S[champ]))
check("every outcome pays out the whole pool", all(abs(sum(m.values()) - POOL) < 1e-9 for m, _ in outcomes), True)
MAXC = {k: max(m[k] for m, _ in outcomes) for k in conf}
check("ceilings: SEC, Big 12, ACC, Big Ten, Notre Dame, Pac-12 $M", [MAXC[k] for k in ("SEC", "Big 12", "ACC", "Big Ten", "Independent", "Pac-12")], [54.0, 48.0, 40.0, 40.0, 20.0, 20.0])
check("floors equal what is locked", all(min(m[k] for m, _ in outcomes) == conf[k][1] for k in conf), True)
lead = lambda m: [k for k in m if m[k] == max(m.values())]
C20 = (sum(lead(m) == [c] for m, c in outcomes), sum(c in lead(m) and len(lead(m)) > 1 for m, c in outcomes), sum(c not in lead(m) for m, c in outcomes))
check("Call 20, unweighted: champion's conference sole top earner, tied, not top (of 2,048)", (len(outcomes),) + C20, (2048, 947, 152, 949))
# what the school itself keeps from a bye team's run, cumulative by stage, under three rules ($M)
KEEP = {"Notre Dame's rule": [Q + QF, Q + QF + SF, MAXT],
        "The SEC's rule": [SECK["QF"], SECK["QF"] + SECK["SF"], sum(SECK.values())],
        "The Big 12's rule": [(Q + QF) / 16, (Q + QF + SF) / 16, MAXT / 16]}
check("fig-02 Notre Dame", KEEP["Notre Dame's rule"], [8.0, 14.0, 20.0])
check("fig-02 SEC", KEEP["The SEC's rule"], [3.5, 7.25, 11.25])
check("fig-02 Big 12", KEEP["The Big 12's rule"], [0.5, 0.875, 1.25])
SVB = (sum(m["SEC"] > m["Big Ten"] for m, _ in outcomes), sum(m["SEC"] == m["Big Ten"] for m, _ in outcomes), sum(m["SEC"] < m["Big Ten"] for m, _ in outcomes))
check("Call 20, unweighted: SEC ahead of the Big Ten, tied, behind (of 2,048)", SVB, (1616, 48, 384))
check("Call 20: the SEC starts ahead by $M", conf["SEC"][1] - conf["Big Ten"][1], 8.0)
check("Call 20: the last three champions are Big Ten schools", c["recent_champions"]["value"], "Michigan 2023-24, Ohio State 2024-25, Indiana 2025-26")
ASU, TRAV_LAST = V("b12_asu_premium"), V("travel_last_season")
check("Arizona State premium rounds to about $3.9M", round(ASU, 1), 3.9)
check("one $3M travel allowance is most of that gap %", round(100 * TRAV_LAST / ASU, 1), 77.8)
B12_BONUS = V("b12_participant_bonus")
check("participant bonus plus one travel allowance $M", round(B12_BONUS + TRAV_LAST, 1), 4.9)
check("neither reading fits: the gap sits between travel alone and bonus plus travel", TRAV_LAST < round(ASU, 1) < round(B12_BONUS + TRAV_LAST, 1), True)
_b12 = pathlib.Path(__file__).resolve().parents[3] / "big12-distributions-2026" / "draft.md"
if _b12.exists():
    _t = _b12.read_text()
    check("Big 12 piece carries Arizona State's premium and the participant formula", ("$3,856,336" in _t, "at least $1,900,000 plus travel" in _t), (True, True))
IND = round(V("b1g_indiana_premium") * 1e6)
check("Indiana's one-game premium vs. one $3M travel allowance: difference $", round(TRAV_LAST * 1e6) - IND, 47661)
PSU_X = round(V("b1g_psu_premium") * 1e6 / 3) - round(TRAV_LAST * 1e6)
OSU_X = round(V("b1g_osu_premium") * 1e6 / 4) - round(TRAV_LAST * 1e6)
check("Penn State (3 games) and Ohio State (4 games): $ a game above the $3M allowance", (PSU_X, OSU_X), (621201, 373631))
if _b12.exists():
    check("Big 12 piece carries Penn State's and Ohio State's premiums", ("| Penn State | 3 | $10,863,604 | $3,621,201 |" in _t, "| Ohio State | 4 | $13,494,524 | $3,373,631 |" in _t), (True, True))
    check("Big 12 piece carries the Big Ten correction (Indiana premium, travel not prize money)", ("| Indiana | 1 | $2,952,339 |" in _t, "It's travel, not prize money." in _t), (True, True))
check("Big Ten spread among full-share schools, 2024 season $M", round(V("b1g_spread"), 1), 14.0)
check("ESPN deal: $7.8B over six years is $1.3B a year", round(V("espn_deal") / 6, 1), V("tv_deal"))

norm = lambda t: t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("\xa0", " ")
def mm(v):
    if v < 1: return f"${v * 1e6:,.0f}"
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return f"${s} million"
TITLE = f"# The playoff bracket pays {mm(POOL)}. Notre Dame keeps all of its share. Utah keeps a sixteenth."
DEK = "*Where the money goes depends less on who wins than on which conference a team is in.*"
COVER = [f"{mm(POOL)}.", "Not all of it stays."]
PIECE_URL = "https://ledgerandwhistle.substack.com/p/the-playoff-bracket-pays-116-million"
FIGS = ("fig-01-locked-by-conference", "fig-02-same-run-three-ways")
G_ = lambda k: conf[k][1]
DRAFT_PHRASES = [
    "*CFB Playoff Money*",
    f"came out on Sunday, December 6, and the 12 teams in it will earn {mm(POOL)} in performance money by the time the title game ends on January 25",
    "Georgia, Utah, Notre Dame and Wake Forest are the top four seeds",
    "Indiana at BYU on Friday, December 18, then Iowa at Tennessee, Boise State at Texas and Texas Tech at Miami on Saturday, December 19",
    "Georgia took the Peach Bowl in Atlanta, Utah the Fiesta and Notre Dame the Cotton, which left Wake Forest the Rose",
    f"{mm(Q)} for each team that qualifies, another {mm(QF)} for each quarterfinalist, {mm(SF)} for each semifinalist and {mm(F)} for each team in the title game. Winning it adds nothing.",
    f"is worth {mm(MAXT)}, and across 12 teams the pool comes to {mm(POOL)}. That total is my arithmetic from the Deseret figures.",
    f"Every team has its {mm(Q)}, and the four bye teams are quarterfinalists before they play, so each of them has {mm(Q + QF)}",
    f"That's {mm(G)} locked in on Selection Day, {100 * G / POOL:.1f}% of the pool, with {mm(POOL - G)} left to decide on the field",
    f"ESPN pays ${V('tv_deal')} billion a year for the playoff, so the performance pool is about {100 * POOL / (1000 * V('tv_deal')):.1f}% of it",
    "29% each to the Big Ten and SEC, 17% to the ACC, about 15% to the Big 12, 9% to the Group of Five and 1% to the independents, as CBS Sports reported when the deal was struck in 2024",
    "The playoff grows to 24 teams next season",
    f"The SEC and the Big 12 each put three teams in the field, and each has {mm(G_('SEC'))} locked",
    f"The ACC has {mm(G_('ACC'))} from two teams, one of them with a bye",
    f"The Big Ten has {mm(G_('Big Ten'))} from Indiana and Iowa, and Notre Dame has the same {mm(G_('Independent'))} by itself. Boise State's {mm(G_('Pac-12'))} goes to the Pac-12.",
    f"the SEC could finish with {mm(MAXC['SEC'])} and the Big 12 with {mm(MAXC['Big 12'])}, while the ACC and the Big Ten top out at {mm(MAXC['ACC'])} each. Notre Dame and Boise State can't get past {mm(MAXC['Independent'])}",
    " ".join(COVER),
    f"so the {mm(G_('Independent'))} it has locked belongs to Notre Dame, and so would all {mm(MAXT)} of a run to the title game",
    "The Big 12 confirmed to the Deseret News that it divides its playoff revenue equally among all 16 members, performance payments included",
    f"Utah's locked {mm(Q + QF)} works out to {mm((Q + QF) / 16)} per school",
    f"the conference's {mm(G_('Big 12'))} is {mm(G_('Big 12') / 16)} per school",
    f"the {mm(MAXT)} it earns is worth {mm(MAXT / 16)} to Utah and the same {mm(MAXT / 16)} to each of the other 15",
    "($3 million for the first round, $3.5 million for a quarterfinal, $3.75 million for a semifinal, $4 million for the title game)",
    f"it will have generated {mm(MAXT)}, and its bonuses for those three rounds would total {mm(sum(SECK.values()))}",
    "read those as last year's numbers",
    f"full-share schools finished about ${V('b1g_spread'):.1f} million apart",
    "The Big Ten hasn't published its rule, but its tax filing points one way. FanSided says the conference distributes the money evenly.",
    "and I put that gap down to playoff prize money. That reading was mine, and I had the cause wrong. Indiana played",
    f"Indiana played one playoff game that season and finished ${IND:,.0f} above the median school that stayed home, about one ${TRAV_LAST:.0f} million travel allowance, which fits an even split of performance money with travel passed through to the school. Two deeper runs don't fit as neatly: Penn State and Ohio State finished ${PSU_X:,} and ${OSU_X:,} a game above the ${TRAV_LAST:.0f} million allowance, and I can't explain that part. That's the best reading of the filing, not a confirmed rule.",
    "the conference's 2024-25 payments",
    f"Each school gets {mm(TR)} per game for travel and expenses",
    f"plays three games, which is {mm(round(3 * TR, 2))}. A team that starts in the first round plays four, for {mm(round(4 * TR, 2))}",
    f"a finalist from the first round brings in {mm(round(MAXT + 4 * TR, 2))}, against {mm(round(MAXT + 3 * TR, 2))} for one with a bye",
    f"Utah itself would see {mm(MAXT / 16)} of the performance money and all {mm(round(3 * TR, 2))} of the travel allowance",
    "Call 20: The SEC ends this playoff with more performance money than the Big Ten, even though the Big Ten has won the last three titles. A tie counts as a miss. I'll grade it when the playoff's performance money is settled, by January 25.",
    f"The conference's last filing doesn't settle it. When I went through it, Arizona State sat about ${ASU:.1f} million above the Big 12 median for the 2024 season after one playoff game. One travel allowance of about ${TRAV_LAST:.0f} million would explain most of that under an even split, but the same piece cited reporting of a participant bonus of at least ${B12_BONUS:.1f} million plus travel per round, which would put the gap closer to ${B12_BONUS + TRAV_LAST:.1f} million. Neither fits exactly, so the filing can't say which rule the Big 12 used, and the Deseret News account is the conference's own description for this season.",
    "every possible result of the 11 games",
]
check("SEC bonus schedule in the draft matches the data row", all(x in c["sec_hybrid"]["value"] for x in ("$3M (first round)", "$3.5M (QF)", "$3.75M (SF)", "$4M (title game)")), True)
check("bowls in the draft match the data row", all(x in c["qf_bowls"]["value"] for x in ("Utah: Fiesta Bowl", "Notre Dame: Cotton Bowl", "Georgia: Peach Bowl (Atlanta", "Wake Forest: Rose Bowl")), True)
check("first-round days match the data row", all(x in c["first_round_dates"]["note"] for x in ("Indiana at BYU Fri Dec 18", "Iowa at Tennessee Sat Dec 19", "Boise State at Texas", "Texas Tech at Miami")), True)
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?%?")
toks = lambda t: {x.rstrip(",.") for x in NUMBER.findall(re.sub(r"\]\([^)]*\)", "]", t))}
DR = ROOT / "draft.md"
if DR.exists():
    full = norm(DR.read_text())
    pub = full.split("## Not for publication")[0]
    body, _, sources = pub.partition("## Sources")
    prose = body.split("## About this piece")[0]
    plines = pub.splitlines()
    check("no em dashes", "—" in pub, False)
    check("no ordinals", re.search(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:st|nd|rd|th)\b", pub) is None, True)
    check("no '$1,234 million' dollar style", re.search(r"\$\d,\d{3}(\.\d+)? million", pub) is None, True)
    check("Big Ten policy given as a reading, not a confirmed rule", "Big Ten splits" not in pub and "The Big Ten hasn't published its rule" in pub and "not a confirmed rule" in pub and "I've corrected it" not in pub, True)
    check("ACC policy not stated as fact", "The ACC hasn't published its rule either" in pub, True)
    check("base shares and performance money are never added into one total", bool(re.search(r"base share[^.]*\+|in total playoff money", prose)), False)
    check("series label, title, dek", (plines[0], plines[2], plines[4]), ("*CFB Playoff Money*", TITLE, DEK))
    for ph in DRAFT_PHRASES:
        check(f"draft says: {ph[:70]}", norm(ph) in body, True)
    KNOWN = set().union(*(toks(ph) for ph in DRAFT_PHRASES)) | toks(TITLE)
    lines = [l for l in body.splitlines() if not l.startswith(("![", "*[Caption"))]
    check("no number in the draft outside the checked phrases", sorted(toks("\n".join(lines)) - KNOWN), [])
    words = len(re.findall(r"\S+", "\n".join(l for l in prose.splitlines() if not l.startswith(("![", "*[Caption", "---")))))
    check(f"prose word count 1,000 to 1,300 (label through the call): {words}", 1000 <= words <= 1300, True)
    check("Call 20 is confirmed: no tag anywhere in the draft, and no disclosure line", ("MATT TO CONFIRM" in full, "Disclosure" in pub), (False, False))
    check("the old Call 20 is gone", "is not the conference whose team wins the title" in full, False)
    check("cover line verbatim in draft.md, on its own line", " ".join(COVER) in plines, True)
    # quotations of two or more words: on a saved page (raw/ is local) or in the data files
    RAW = ROOT / "raw"
    pages = ""
    if RAW.is_dir():
        for f in sorted(RAW.glob("*.html")):
            t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", f.read_text(errors="ignore"), flags=re.S)
            pages += " " + norm(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))))
    datatext = norm(" ".join(v or "" for r in list(c.values()) + B for v in r.values()))
    for q in re.findall(r'"([^"]+)"', prose):
        q2 = q.strip().rstrip(",.")
        if len(q2.split()) < 2: continue
        where = "saved pages" if q2 in pages else "data files" if q2 in datatext else None
        check(f"quote found ({where}): {q2[:60]}", where is not None, True)
    # paraphrased reporting: the sentence each one rests on is on the saved page
    if pages:
        for label, needle in [
            ("Deseret: payment schedule", "a conference receives $4 million for each team that qualifies for the playoff, another $4 million for each team that reaches the quarterfinals, $6 million for each semifinalist and another $6 million for a team that reaches the national championship game"),
            ("Deseret: Big 12 confirmed the equal split", "The Big 12 confirmed to the Deseret News that it divides its CFP revenue equally among all 16 members, including the performance payments"),
            ("Deseret: $3.18 million per round", "travel and expense allowance of $3.18 million per round for the 2026-27 season"),
            ("Deseret: $1.25 million for each school", "that $20 million would mean $1.25 million for each school"),
            ("Deseret: payouts fold into the base pool next season", "is expected to fold those performance payouts into a larger baseline revenue pool"),
            ("Deseret: 24 teams from 2027-28", "expand the playoff from 12 to 24 teams beginning with the 2027-28 season"),
            ("Deseret: $1.3 billion annually", "approximately $7.8 billion, or $1.3 billion annually"),
            ("CBS: 29%, 17%, 15%", "the Big Ten and SEC 29% of the upcoming contract"),
            ("CBS: Group of Five 9%, independents 1%", "The Group of Five will split 9% of the contract"),
            ("FanSided: Big Ten and Big 12 evenly", "The Big Ten and Big 12 distribute the money evenly across the conference teams"),
            ("FanSided: ACC teams keep all", "The ACC gives the CFP teams all the money, with none going to other conference teams"),
            ("FanSided: Notre Dame keeps the whole pot", "Teams like Notre Dame collect that whole pot"),
            ("FanSided: SEC quarterfinal bonus", "Quarterfinal teams receive $3.5 million"),
            ("FanSided: SEC semifinal bonus", "Semifinals teams receive $3.75 million"),
            ("CFP: quarterfinal pairings", "No. 4 Wake Forest vs. Boise State/Texas winner"),
            ("CFP: top seeds pick their bowls", "the No. 1, No. 2 and No. 3 seeds will pick their own quarterfinal bowls, in that order"),
            ("CFP: Ohio State won in 2024-25", "then No. 8 Ohio State in 2024-25"),
            ("CFP: Indiana won in 2025-26", "Michigan in 2023-24 and Indiana in 2025-26"),
            ("FanSided: $3 million travel stipend last season", "every team gets a $3 million travel stipend each round they advance to"),
            ("Yahoo: the picks", "Georgia chose the Peach Bowl and will stay in Atlanta. Utah opted for the Fiesta Bowl"),
        ]:
            check(f"on the saved page: {label}", norm(needle) in pages, True)
    data_urls = {v for r in c.values() for v in r.values() if v and v.startswith("https://")}
    extra = {"https://github.com/mgag70-prog/hqsports-research/tree/main/playoff-money-2026/week-01-bracket"}
    links = set(re.findall(r"\]\((https?://[^)\s]+)\)", pub))
    check("every link in the draft is in the data files", sorted(links - data_urls - extra), [])
    check("every source used for a number is listed under Sources", sorted(k for k in ("pay_qualify", "tv_deal", "sec_hybrid", "bracket_official", "acc_piece", "seeds_pick", "left_out") if c[k]["url"] not in sources), [])
    pubtoks = toks(pub)
    CAP = ROOT / "figures" / "captions.md"
    if CAP.exists():
        cap = norm(CAP.read_text())
        for key in FIGS:
            check(f"caption and slot for {key}", f"**{key}**" in cap and f"captions.md, {key}]" in pub and f"figures/{key}.png" in pub, True)
            for ext in (".svg", ".png", "-700.png"):
                check(f"figure file exists: {key}{ext}", (ROOT / "figures" / f"{key}{ext}").exists(), True)
        capbody = "\n".join(l for l in cap.splitlines() if not l.startswith(("**", "#")))
        check("caption numbers all appear in the draft or the model", sorted(toks(capbody) - pubtoks - {mm(x).split()[0] for v in KEEP.values() for x in v}), [])
        check("captions: no em dashes", "—" in cap, False)
    TH = ROOT / "x-thread.md"
    if TH.exists():
        posts = [p.split("\n", 1)[1].strip() for p in norm(TH.read_text()).split("## Post ")[1:]]
        posts = ["\n".join(l for l in p.splitlines() if not l.startswith("Attach:")).strip() for p in posts]
        check("thread has 4 to 5 posts", 4 <= len(posts) <= 5, True)
        xlen = lambda p: len(re.sub(r"\[URL\]|https?://\S+", "x" * 23, p))
        check("every post fits 280 characters", [xlen(p) for p in posts if xlen(p) > 280], [])
        check("thread numbers all appear in the draft", sorted(toks(" ".join(posts)) - pubtoks), [])
        check("last post ends with the cover line and the piece link", posts[-1].endswith(" ".join(COVER) + "\n" + PIECE_URL), True)
        check("thread: no em dashes or hashtags", bool(re.search(r"—|#\w", " ".join(posts))), False)
    PASTE = ROOT / "paste-into-substack.html"
    if PASTE.exists():
        pg = norm(html.unescape(PASTE.read_text()))
        check("paste page has the title, both figure slots and stops before the notes",
              (TITLE[2:] in pg, pg.count("[Insert image: figures/fig-0"), "READ FIRST" in pg), (True, 2, False))
        check("paste page is newer than the draft and captions", PASTE.stat().st_mtime >= max(DR.stat().st_mtime, CAP.stat().st_mtime if CAP.exists() else 0), True)
    GI = (ROOT.parents[1] / ".gitignore").read_text().splitlines()
    for line in ("playoff-money-2026/*/paste-into-substack.html", "playoff-money-2026/*/raw/"):
        check(f".gitignore has {line}", line in GI, True)
    CJ = ROOT / "figures" / "cover.json"
    if CJ.exists():
        cfg = json.loads(CJ.read_text())
        check("cover: series builder, option A, the cover line, the series wordmark",
              (cfg["builder"], cfg["option"], cfg["headline"], cfg["wordmark"]), ("series-cover", "A", COVER, "LEDGER & WHISTLE · CFB PLAYOFF MONEY"))
        for size in ("1200x630", "1080x1080"):
            check(f"cover file exists: cover-fal-{size}.png", (ROOT / "figures" / f"cover-fal-{size}.png").exists(), True)
        bg = ROOT.parents[1] / cfg["background"]
        check("cover background is saved and not gitignored in series-cover", bg.exists() and "!raw/option-A-background.png" in (bg.parents[1] / ".gitignore").read_text(), True)
print("\nALL CHECKS PASS" if not fails else f"\n{len(fails)} FAILED: {fails}")
if __name__ == "__main__" and fails:
    sys.exit(1)

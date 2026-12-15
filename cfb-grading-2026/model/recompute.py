#!/usr/bin/env python3
"""cfb-grading-2026: grade the September roster-budget call (Piece 1) and the Big Ten call (Piece 2) against the
final regular-season AP poll (Dec 6, 2026) and the final 2026 Big Ten standings. Budgets are Piece 1's estimates.
Spearman = rank correlation, ties averaged, budget midpoint vs 2026 conference win share (9 games)."""
import csv, html, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
fails = []
def check(name, got, want, tol=0.0005):
    ok = (abs(got - want) <= tol) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    print(("ok   " if ok else "FAIL ") + f"{name}: {got} (want {want})")
    if not ok: fails.append(name)
B = {r["school"]: float(r["budget_mid_millions"]) for r in csv.DictReader(open(ROOT / "data/budgets-from-piece-1.csv"))}
AP = {r["team"]: int(r["rank"]) for r in csv.DictReader(open(ROOT / "data/ap-final-2026-12-06.csv"))}
S = list(csv.DictReader(open(ROOT / "data/big-ten-final-2026.csv")))
check("68 budgets, 25 ranked, 18 Big Ten", (len(B), len(AP), len(S)), (68, 25, 18))
check("ranked teams outside the budget data", sorted(t for t in AP if t not in B), ["Boise State", "New Mexico"])
SP = ["Florida", "South Carolina", "Auburn", "Nebraska", "Clemson", "Wisconsin", "UCLA"]
CH = ["BYU", "SMU", "Utah", "Iowa", "Houston", "Louisville", "Virginia"]
check("unranked big spenders now ranked", [(t, AP[t]) for t in SP if t in AP], [("Florida", 18), ("Auburn", 23), ("UCLA", 15)])
check("cheap ranked teams still ranked", [(t, AP[t]) for t in CH if t in AP], [("BYU", 10), ("Utah", 2), ("Iowa", 11), ("Houston", 16)])
mid = sorted(B, key=lambda t: -B[t]); top11 = mid[:11]
check("top-11 cut is $40.0M, next is USC at $38.5M", (B[mid[10]], mid[11], B[mid[11]]), (40.0, "USC", 38.5))
check("top 11 still ranked (count)", sum(t in AP for t in top11), 9)
check("top 11 that fell out", sorted(t for t in top11 if t not in AP), ["LSU", "Texas A&M"])
brank = lambda t: 1 + sum(v > B[t] for v in B.values())
check("budget rank of the four byes (of 68)", [(t, B[t], brank(t)) for t in ["Georgia", "Utah", "Notre Dame", "Wake Forest"]],
      [("Georgia", 32.5, 19), ("Utah", 20.0, 50), ("Notre Dame", 44.5, 7), ("Wake Forest", 18.0, 56)])
check("two byes in the bottom 20 of 68 on spending", sum(brank(t) >= 49 for t in ["Utah", "Wake Forest"]), 2)
check("Utah: teams with bigger budgets", brank("Utah") - 1, 49); check("Wake Forest: teams with bigger budgets", brank("Wake Forest") - 1, 55)
def ranks(v):
    s = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and v[s[j + 1]] == v[s[i]]: j += 1
        for k in range(i, j + 1): r[s[k]] = (i + j) / 2 + 1
        i = j + 1
    return r
def sp(x, y):
    a, b = ranks(x), ranks(y); n = len(a); ma, mb = sum(a) / n, sum(b) / n
    return sum((p - ma) * (q - mb) for p, q in zip(a, b)) / (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** .5
bud = [B[r["team"]] for r in S]; wp = [int(r["conf_w"]) / 9 for r in S]
check("Big Ten 2026 Spearman, all 18", round(sp(bud, wp), 3), 0.396)
TOP3 = ["Ohio State", "Oregon", "USC"]
check("top three payrolls by budget", sorted(sorted(B, key=lambda t: -B[t] if t in [r["team"] for r in S] else 0)[:3]), sorted(TOP3))
m14 = [i for i, r in enumerate(S) if r["team"] not in TOP3 + ["Purdue"]]
check("Big Ten 2026 Spearman, middle 14", round(sp([bud[i] for i in m14], [wp[i] for i in m14]), 3), 0.103)
rec = {r["team"]: (int(r["conf_w"]), int(r["conf_l"])) for r in S}
check("top-three payrolls' 2026 records", [rec[t] for t in TOP3], [(6, 3)] * 3)
check("best record in the conference", max(w for w, l in rec.values()), 7)
check("teams at 7-2", sorted(t for t in rec if rec[t] == (7, 2)), ["Indiana", "Iowa", "UCLA"])
check("Purdue tied for last at 2-7 with", sorted(t for t in rec if rec[t] == (2, 7)), ["Maryland", "Michigan St.", "Purdue", "Rutgers"])
place = lambda t: 1 + sum(w > rec[t][0] for w, l in rec.values())
check("Illinois, Iowa, Minnesota shared place", [place(t) for t in ["Illinois", "Iowa", "Minnesota"]], [9, 1, 9])
check("top half (places 1-9 outright, i.e. ahead of the 4-5 tie)", [t for t in ["Illinois", "Iowa", "Minnesota"] if rec[t][0] >= 5], ["Iowa"])
check("Michigan (tied for the 4th-biggest Big Ten payroll) 3-6", rec["Michigan"], (3, 6))
# --- added December 11 with the draft ---------------------------------------------------------------------------
C = {r["key"]: r for r in csv.DictReader(open(ROOT / "data/context.csv"))}
tied = lambda t: sorted(u for u in B if B[u] == B[t] and u != t)
check("Utah and Wake Forest sit on shared midpoints", (tied("Utah"), tied("Wake Forest")), (["Minnesota", "West Virginia"], ["Pitt", "Purdue", "Stanford"]))
check("Georgia and Notre Dame midpoints are unshared", (tied("Georgia"), tied("Notre Dame")), ([], []))
low20 = sorted(B.values())[:20]
check("the 20 smallest midpoints top out at $20.5M, so ties can't move Utah or Wake Forest out", (max(low20), B["Utah"] <= max(low20), sorted(B.values())[20]), (20.5, True, 21.0))
RANKED = sorted((t for t in AP if t in B), key=AP.get)
check("ranked teams in the budget data", len(RANKED), 23)
check("ranked teams with bottom-20 budgets", [t for t in RANKED if brank(t) >= 49], ["Utah", "Wake Forest", "Iowa", "Arizona", "Houston"])
check("biggest budget", (mid[0], B[mid[0]]), ("Ohio State", 51.5))
check("all 11 biggest budgets were ranked on Sept 13", all(r["ap_rank_2026_09_13"] for r in csv.DictReader(open(ROOT / "data/budgets-from-piece-1.csv")) if r["school"] in top11), True)
SEPT = {r["school"]: r["ap_rank_2026_09_13"] for r in csv.DictReader(open(ROOT / "data/budgets-from-piece-1.csv"))}
check("September: the seven cheap teams were ranked, the seven big spenders weren't", (all(SEPT[t] for t in CH), any(SEPT[t] for t in SP)), (True, False))
s14 = [i for i, r in enumerate(S) if r["team"] not in ["Indiana", "Oregon", "Ohio State", "Purdue"]]
SP14, SP14_SEPT, SP18 = round(sp([bud[i] for i in m14], [wp[i] for i in m14]), 3), round(sp([bud[i] for i in s14], [wp[i] for i in s14]), 3), round(sp(bud, wp), 3)
check("Big Ten 2026 Spearman on September's fourteen (top three by record and Purdue out)", SP14_SEPT, 0.073)
check("September's fourteen is described in the data", "Indiana, Oregon, Ohio State and Purdue" in C["sept_mid14"]["value"], True)
check("September's correlations are in the data note", all(x in C["piece2_url"]["note"] for x in ("0.472", "-0.071")), True)
bt = [r["team"] for r in S]; b10rank = lambda t: 1 + sum(B[u] > B[t] for u in bt)
check("Big Ten payroll ranks: Iowa, Michigan, Indiana", (b10rank("Iowa"), b10rank("Michigan"), b10rank("Indiana")), (17, 4, 4))
check("payroll ranks in the call: Illinois, Iowa, Minnesota", [b10rank(t) for t in ["Illinois", "Iowa", "Minnesota"]], [15, 17, 16])
check("five teams at 4-5, tied for ninth", (sorted(t for t in rec if rec[t] == (4, 5)), place("Illinois")), (["Illinois", "Minnesota", "Nebraska", "Northwestern", "Penn State"], 9))
check("Illinois and Minnesota are 12th and 13th in the standings file, which keeps CBS's order", (bt.index("Illinois") + 1, bt.index("Minnesota") + 1), (12, 13))
check("the 7-2 teams are one game ahead of the top three payrolls", 7 - rec["Ohio State"][0], 1)
GRADES = [
    ("Roster budgets", "At least some of the seven cheap ranked teams stay ranked", "Right", "4 of 7 still ranked"),
    ("Roster budgets", "The seven unranked big spenders don't converge on the ranked group", "Wrong", "3 of 7 now ranked"),
    ("Big Ten", "The three top payrolls stay at or near the top", "Right", "all 6-3, one game back"),
    ("Big Ten", "Purdue stays at the bottom", "Right", "2-7, tied for last"),
    ("Big Ten", "The middle fourteen reshuffle in a way payroll doesn't predict", "Right", f"rank correlation {SP14}"),
    ("Big Ten", "At least two of Illinois, Iowa and Minnesota finish in the top half", "Wrong", "only Iowa"),
]
N_RIGHT, N_WRONG = sum(g[2] == "Right" for g in GRADES), sum(g[2] == "Wrong" for g in GRADES)
check("six calls: Right, Wrong", (len(GRADES), N_RIGHT, N_WRONG), (6, 4, 2))
check("Call 21: quarterfinal dates in the data", C["qf_dates"]["value"], "Utah: Fiesta Bowl, Dec 30; Wake Forest: Rose Bowl, Jan 1")

norm = lambda t: t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("\xa0", " ")
TITLE = "Two of the four playoff byes went to rosters in the bottom 20 for spending. Here's how my September calls held up."
DEK = "Money still bought most of the top 11. Four of my six calls held. Two didn't, and I'm saying so."
COVER = ["Two byes.", "Bottom-20 budgets."]
DISCLOSURE = "I'm an Illinois basketball and football fan, not an alum."
QUOTES = [C[k]["value"] for k in ("piece1_call", "piece1_soft", "piece2_call")]
num = {0: "None", 1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 9: "Nine"}
apn = lambda ts: [f"{t} at No. {AP[t]}" for t in ts]
DRAFT_PHRASES = [
    f"which covered {len(B)} programs, Notre Dame had the seventh-biggest budget and Georgia the {brank('Georgia')}th",
    f"Utah was tied for {brank('Utah')}th and Wake Forest tied for {brank('Wake Forest')}th; {brank('Utah') - 1} programs had more to spend than Utah, and {brank('Wake Forest') - 1} had more than Wake Forest",
    f"Utah's midpoint was ${B['Utah']:.1f} million and Wake Forest's ${B['Wake Forest']:.1f} million, against ${B[mid[0]]:.1f} million for {mid[0]} at the top",
    f"a range for each of the {len(B)} teams",
    f"Of the {len(RANKED)} ranked teams in the budget data, five have bottom-20 budgets: those two, Iowa, Arizona and Houston.",
    "Four of the seven are still ranked: " + ", ".join(apn(["Utah", "BYU", "Iowa"])) + " and " + apn(["Houston"])[0] + ". SMU, Louisville and Virginia fell out.",
    "Three of the seven climbed into the final poll, " + ", ".join(apn(["UCLA", "Florida"])) + " and " + apn(["Auburn"])[0] + ", while South Carolina, Nebraska, Clemson and Wisconsin stayed out",
    "three of seven did",
    "about the 11 biggest budgets, all of which were ranked in September",
    "It's nine. LSU and Texas A&M fell out.",
    "That's four calls in two sentences.",
    "Ohio State, Oregon and USC each went 6-3 in conference play, one game behind Indiana, Iowa and UCLA at 7-2",
    "Purdue went 2-7 and tied for last with Maryland, Michigan State and Rutgers",
    "where 1 means payroll order and standings order match and 0 means no relationship",
    f"For the fourteen teams the call names it's {SP14}, and for all 18 it's {SP18}",
    "were 0.472 for all 18 and -0.071 for a middle fourteen that set aside the top three by record, which put Indiana out where this one puts USC out",
    f"On that same fourteen, this season's number is {SP14_SEPT}",
    f"Iowa, the {b10rank('Iowa')}th-biggest payroll in the conference, tied for the best record, and Michigan, tied for the fourth-biggest, went 3-6",
    "Illinois and Minnesota both went 4-5, part of a five-way tie for ninth, and CBS Sports' standings list them 12th and 13th",
    f"{num[N_RIGHT]} right, {num[N_WRONG].lower()} wrong",
    "since three of seven climbed into the poll",
    "when all 11 of the biggest budgets were ranked",
    "Two of the four byes went to bottom-20 budgets. Nine of the 11 biggest budgets are still ranked",
    "Call 21: At least one of Utah and Wake Forest, the two bye teams with bottom-20 budgets, wins a playoff game.",
    "Utah plays its quarterfinal in the Fiesta Bowl on December 30 and Wake Forest plays in the Rose Bowl on January 1",
    "The Athletic's reported ranges for 68 programs",
    "the final regular-season poll of December 6",
    "came out on December 6",
]
GRADE_LINES = ["**The cheap teams: Right.**", "**The big spenders: Wrong.**", "**The top three payrolls: Right, as \"near.\"**", "**Purdue at the bottom: Right, with company.**",
               "**The middle fourteen: Right.**", "**Illinois, Iowa and Minnesota: Wrong.**"]
LINKS_OK = {C[k]["url"] for k in ("ap_source", "b1g_source", "piece1_url", "piece2_url", "qf_dates", "playoff_piece_url", "ap_check")} | {"https://github.com/mgag70-prog/hqsports-research/tree/main/cfb-grading-2026"}
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?%?")

DR = ROOT / "draft.md"
if DR.exists():
    full = norm(DR.read_text())
    pub = full.split("## Not for publication")[0]
    body = pub.split("\n## Sources")[0]
    prose = body.split("## About this piece")[0]
    lines = pub.splitlines()
    check("no em dashes", "—" in pub, False)
    check("no ordinal dates", re.search(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:st|nd|rd|th)\b", pub) is None, True)
    check("no '$1,234 million' dollar style", re.search(r"\$\d,\d{3}(\.\d+)? million", pub) is None, True)
    check("title and dek", (lines[0], lines[2]), ("# " + TITLE, "*" + DEK + "*"))
    for q in QUOTES:
        check(f"call quoted verbatim: {q[:50]}...", '"' + norm(q) + '"' in prose, True)
    for q in re.findall(r'"([^"]{25,})"', prose):
        check(f"quotation is one of the three calls: {q[:40]}...", q in [norm(x) for x in QUOTES], True)
    for ph in DRAFT_PHRASES:
        check(f"draft says: {ph[:70]}", norm(ph) in pub, True)
    for g in GRADE_LINES:
        check(f"grade line: {g}", g in prose, True)
    check("grade lines match the scorecard, in order", [("Right" if "Right" in g else "Wrong") for g in GRADE_LINES], [g[2] for g in GRADES])
    # every number in the body sits in a call quotation, a checked phrase, a grade line, the title or dek, or a link
    rest = body
    for x in [norm(q) for q in QUOTES] + [norm(p) for p in DRAFT_PHRASES] + GRADE_LINES + [TITLE, DEK]:
        rest = rest.replace(x, " ")
    rest = re.sub(r"!\[[^\]]*\]\([^)]*\)|\[Caption[^\]]*\]|\]\([^)]*\)", " ", rest)
    check("no number outside a checked phrase", NUMBER.findall(rest), [])
    check("budgets are called September estimates", "Every budget in this piece is a September estimate." in prose and "Budgets are September estimates" in body, True)
    check("disclosure, verbatim, in About this piece", "*" + DISCLOSURE + "*" in body.split("## About this piece")[1], True)
    check("Call 21 is confirmed: no tag in the published text", "MATT TO CONFIRM" in pub, False)
    check("the generous-scorer sentence is cut; the tie fact stays", ("generous scorer" in pub, "part of a five-way tie for ninth" in pub), (False, True))
    for url in re.findall(r"\]\((https?://[^)\s]+)\)", pub):
        check(f"link is in the data: {url[8:60]}", url in LINKS_OK, True)
    words = len(re.findall(r"\S+", "\n".join(l for l in prose.splitlines() if not l.startswith(("![", "*[Caption")))))
    check(f"prose word count 900 to 1,200 (title through the call): {words}", 900 <= words <= 1200, True)
    check("cover line verbatim in draft.md", "Cover line (verbatim): " + " ".join(COVER) in full, True)
    check("house layout: a rule before the notes", "\n---\n\n## Not for publication" in full, True)
    for stem in ("fig-01-budget-vs-rank", "fig-02-scorecard"):
        check(f"figure slot and caption line: {stem}", f"(figures/{stem}.png)" in prose and f"captions.md, {stem}]" in prose, True)
        for ext in (".svg", ".png", "-700.png"):
            check(f"figure file exists: {stem}{ext}", (ROOT / "figures" / (stem + ext)).exists(), True)
    numbers_in = lambda t: {n.rstrip(".,") for n in NUMBER.findall(t)}
    CAP = ROOT / "figures/captions.md"
    if CAP.exists():
        cap = norm(CAP.read_text())
        check("caption numbers all appear in the draft", sorted(n for n in numbers_in(re.sub(r"fig-0\d", "", cap)) if n not in pub), [])
    TH = ROOT / "x-thread.md"
    if TH.exists():
        th = norm(TH.read_text()); posts = [p.strip() for p in re.split(r"^## Post \d+\n", th, flags=re.M)[1:]]
        texts = [re.sub(r"^Attach:.*\n+", "", p) for p in posts]
        check("thread has 4 to 5 posts", 4 <= len(posts) <= 5, True)
        check("thread numbers all appear in the draft", sorted(n for t in texts for n in numbers_in(t) if n not in pub), [])
        check("posts fit in 280 characters (a link counts 23)", [len(re.sub(r"https?://\S+", "x" * 23, t)) <= 280 for t in texts], [True] * len(posts))
        check("last post ends with the cover line and the piece link", texts[-1].endswith(" ".join(COVER) + "\nhttps://ledgerandwhistle.substack.com/p/two-of-the-four-cfb-playoff-byes"), True)
        check("thread has no em dashes or hashtags", bool(re.search(r"—|#\w", "\n".join(texts))), False)
    PASTE = ROOT / "paste-into-substack.html"
    if PASTE.exists():   # gitignored, so absent on a fresh clone
        pg = norm(html.unescape(PASTE.read_text()))
        check("paste page has the title, both figure slots, the disclosure and stops before the notes",
              (TITLE in pg, pg.count("fig-0"), DISCLOSURE in pg, "Not for publication" in pg, "READ FIRST" in pg), (True, pg.count("fig-0"), True, False, False))
        check("paste page names both figures", all(s_ in pg for s_ in ("fig-01-budget-vs-rank", "fig-02-scorecard")), True)
        check("paste page is newer than the draft and captions", PASTE.stat().st_mtime >= max(DR.stat().st_mtime, CAP.stat().st_mtime if CAP.exists() else 0), True)
    CO = ROOT / "figures" / "cover-options"
    if CO.exists():
        for letter in "ABC":
            for size in ("1200x630", "1080x1080"):
                check(f"cover option {letter} {size} exists", (CO / f"option-{letter}-{size}.png").exists(), True)
    CJ = ROOT / "figures" / "cover.json"
    if CJ.exists():
        cfg = json.loads(CJ.read_text())
        check("installed cover: headline is the cover line", cfg["headline"], COVER)
        for size in ("1200x630", "1080x1080"):
            a_, b_ = ROOT / "figures" / f"cover-fal-{size}.png", CO / f"option-{cfg['option']}-{size}.png"
            check(f"installed cover {size} is option {cfg['option']}, byte for byte", a_.exists() and b_.exists() and a_.read_bytes() == b_.read_bytes(), True)
    RAW = ROOT / "raw"
    if (RAW / "ncaa-ap.txt").exists():   # saved pages stay local
        t = norm((RAW / "ncaa-ap.txt").read_text()).replace("Southern Cal", "USC").replace("Miami (FL)", "Miami")
        seq = [(int(a), b.strip()) for a, b in re.findall(r"(?<![\d,])(\d{1,2}) ([A-Z][A-Za-z&. ]+?)(?: \(\d+\))? [\d,]+ \d+-\d+ \d+", t)]
        check("NCAA.com's AP Top 25 matches the data file, rank for rank", seq, sorted((r, t_) for t_, r in AP.items()))
    if (RAW / "cbs-standings.txt").exists():
        t = norm((RAW / "cbs-standings.txt").read_text()); i_ = t.index("Big Ten Conference Overall Home"); blk = t[i_:t.index("Big 12 Conference Overall Home", i_)].split("Losses ")[-1]
        got = [(m[0].strip(), m[1], m[2], m[3], m[4]) for m in re.findall(r"([A-Z][A-Za-z. ]+?) (\d) (\d) \d+ \d+ (\d+) (\d+) \d+ \d+ [WL]\d+ \d+ \d+ \d+ \d+", blk)]
        check("CBS's Big Ten standings match the data file, row for row", got, [(r["team"], r["conf_w"], r["conf_l"], r["overall_w"], r["overall_l"]) for r in S])
    if (RAW / "cbs-ap.txt").exists():
        t = norm((RAW / "cbs-ap.txt").read_text())
        check("CBS poll article: headline, byline, time", all(x in t for x in ("AP Top 25 poll: Wake Forest surges, Miami slides in final rankings ahead of CFP reveal", "Brad Crawford", "Dec 6, 2026 at 11:57 am ET")), True)
print("\nALL CHECKS PASS" if not fails else f"\n{len(fails)} FAILED: {fails}")
if __name__ == "__main__" and fails: sys.exit(1)

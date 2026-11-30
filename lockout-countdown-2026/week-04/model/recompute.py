#!/usr/bin/env python3
"""lockout-countdown-2026 week 4: Skubal's $450M, the free-agent tally against Nov 2021, and the last week before
expiration. Excludes accepted qualifying offers (week 3 rule) and extensions for players who weren't free agents
(Gavin Sheets, an arbitration-eligible Padre; also Troy Melton and A.J. Ewing).
Asserts every number and key phrase in draft.md, figures/captions.md and x-thread.md. Run from anywhere."""
import csv, pathlib, re, sys
from datetime import date
ROOT = pathlib.Path(__file__).resolve().parents[1]; REPO = ROOT.parents[1]
fails = []
def check(name, got, want, tol=0.005):
    ok = (abs(got - want) <= tol) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    print(("ok   " if ok else "FAIL ") + f"{name}: {got} (want {want})")
    if not ok: fails.append(name)
c = {r["key"]: r for r in csv.DictReader(open(ROOT / "data" / "context.csv"))}
S = list(csv.DictReader(open(ROOT / "data" / "signings.csv")))
V = lambda k: float(c[k]["value"])
T = round(sum(float(r["value_m"]) for r in S), 2)
check("reported FA $M through Nov 24", T, 1170.8)
check("deals with reported terms", len(S), 20, 0)
check("signings sorted by date, last on Nov 24", ([r["date"] for r in S] == sorted(r["date"] for r in S), S[-1]["date"]), (True, "2026-11-24"))
check("every signing has a source link", all(r["url"].startswith("https://") for r in S), True)
check("no player counted twice", len({r["player"] for r in S}), len(S), 0)
check("exclusions: no Sheets, Melton, Ewing, Bednar or Jeffers in the count", [r["player"] for r in S if r["player"].split()[-1] in ("Sheets", "Melton", "Ewing", "Bednar", "Jeffers")], [])
PCT = round(100 * T / V("nov2021_total"), 1); check("share of Nov 2021 %", PCT, 68.5)
GAP = round(V("nov2021_total") - T, 2); check("left to reach $1.7B ($M)", GAP, 537.8)
check("Nov 2021 total rounds to $1.7 billion", round(V("nov2021_total") / 1000, 1), 1.7, 0)
check("reported total is past $1 billion (title and cover line)", T >= 1000, True)
SKU = V("skubal_total")
SKU_PCT = round(100 * SKU / T, 1); check("Skubal share of reported total %", SKU_PCT, 38.4)
AAV = SKU / V("skubal_years"); check("Skubal average annual value $M", AAV, 50.0)
CAP_PCT = round(100 * AAV / V("cap_2028"), 1); check("Skubal AAV share of 2028 cap %", CAP_PCT, 19.4)
OVER_PRED = SKU - V("skubal_mlbtr_pred"); check("Skubal over MLBTR prediction $M", OVER_PRED, 25.0)
check("Skubal over the Blue Jays' reported offer $M", SKU - V("bluejays_offer_total"), 30.0)
spot = {r["team"]: float(r["projected_m"]) for r in csv.DictReader(open(REPO / "mlb-2027-cap-2026" / "data" / "2027-vs-cap.csv"))}
check("Mets 2027 projection matches the cap piece's data", spot["NYM"], V("nym_2027_projected"), 0)
NYM = round(V("nym_2027_projected") + AAV, 2); check("Mets 2027 projected + Skubal AAV $M", NYM, 356.78)
NYM_OVER = round(NYM - V("cap_2028"), 2); check("... over the 2028 cap $M", NYM_OVER, 98.58)
DAYS = (date(2026, 12, 1) - date(2026, 11, 25)).days
check("days left Nov 25 -> Dec 1", DAYS, int(V("days_left_from_nov25")), 0)
check("Nov 25 is a Wednesday", date(2026, 11, 25).strftime("%A"), "Wednesday")
check("Nov 23 is a Monday, Nov 24 a Tuesday", (date(2026, 11, 23).strftime("%A"), date(2026, 11, 24).strftime("%A")), ("Monday", "Tuesday"))
check("Skubal signed nine days before expiration", (date(2026, 12, 1) - date(2026, 11, 22)).days, 9, 0)
LOCK = (date(2022, 3, 10) - date(2021, 12, 2)).days + 1
check("2021-22 lockout length (both ends)", LOCK, int(V("lockout_2021_days")), 0)
check("99th day of a Dec 2 2026 lockout", str(date.fromordinal(date(2026, 12, 2).toordinal() + LOCK - 1)), "2027-03-10")
CUBS = sum(float(r["value_m"]) for r in S if r["team"] == "Cubs"); check("Cubs Nov 23-24 $M", CUBS, V("cubs_spree"))
late = [r for r in S if r["date"] >= "2026-11-23"]
SPRINT = round(sum(float(r["value_m"]) for r in late), 2); check("Nov 23-24 deals $M", SPRINT, 529.75)
check("Nov 23-24 deals", len(late), 11, 0)
W3 = round(sum(float(r["value_m"]) for r in S if r["date"] <= "2026-11-17"), 2); check("through Nov 17 matches week 3's $M", W3, V("week3_total"), 0)
D = {r["player"]: r for r in S}
terms = lambda p: (D[p]["team"], int(D[p]["years"]), float(D[p]["value_m"]), D[p]["date"])
check("Rogers", terms("Trevor Rogers"), ("Cubs", 5, 120.0, "2026-11-23")); check("Sato", terms("Teruaki Sato"), ("Cubs", 6, 120.0, "2026-11-24"))
check("Peralta", terms("Freddy Peralta"), ("Orioles", 5, 125.0, "2026-11-24")); check("Taira", terms("Kaima Taira"), ("Blue Jays", 5, 80.0, "2026-11-24"))
check("Skubal row", terms("Tarik Skubal"), ("Mets", 9, SKU, "2026-11-22"))
check("one more Skubal and a Peralta would close the gap", SKU + 125.0 > GAP, True)
# running total by day, for fig-01
RUN, acc = [], 0.0
for d in sorted({r["date"] for r in S}):
    acc = round(acc + sum(float(r["value_m"]) for r in S if r["date"] == d), 2); RUN.append((d, acc))
check("running total ends at the total", RUN[-1], ("2026-11-24", T))
check("running total after Skubal's day $M", dict(RUN)["2026-11-22"], 641.05)

print("\n-- draft, captions, thread --")
m = lambda v: f"${v:,.2f} million".replace(".00 million", " million")
TOT = "$1,170.8 million"; check("total as written", TOT, f"${T:,.1f} million")
COVER = f"{DAYS} days. $1 billion."
W1 = c["week1_piece"]["url"]; W2 = c["week2_call"]["url"]; W3U = c["week3_piece"]["url"]; CAPPIECE = c["nym_2027_projected"]["url"]
Q = lambda k: c[k]["value"]
DRAFT_PHRASES = [
    f"# {DAYS} days left, and free agents have landed $1 billion. The cap is still where it was.",
    "*The biggest contract of the offseason landed nine days before the deadline. Both sides spent the week drawing lines, not moving them.*",
    "Rob Manfred drew his on November 18, at the owners' meetings.",
    f'"{Q("manfred_cap")[:-1]}," the commissioner said, as ESPN\'s Jorge Castillo reported it', f'"{Q("manfred_lockout")}"',
    f'"{Q("meyer_response")}"', f'"{Q("meyer_globe")}"', "told the Boston Globe's Michael Silverman a day earlier",
    f"the union estimates players already get {Q('meyer_share')} percent of revenue under the owners' own definitions, while MLB's cap would split it 50-50 from 2028",
    f"On Monday, November 23, MLB offered a $1 million minimum salary for every player, up from the ${V('mlb_prev_minimum'):,.0f} it had proposed for players with under two years of service",
    f"It added ${V('mlb_prearb_bump'):,.0f} for pre-arbitration players who get through a full year mostly healthy, a {V('mlb_arb_bonus_pct'):.0f}% bonus for arbitration-eligible players who settle without a hearing, and a ${V('mlb_veteran_bonus'):,.0f} bonus each club could hand one veteran on a one-year deal",
    "Every piece still requires a cap and floor", f'the proposals "{Q("meyer_nov23")}."',
    "Tuesday, MLB withdrew its escrow proposal; any over- or underpayment to players would feed into later seasons' cap and floor instead, Eric Fisher reported for Front Office Sports",
    f'Meyer again, "{Q("meyer_escrow")}."', "That session was the last one scheduled before Thanksgiving, and MLB Trade Rumors expects the sides back at it before December 1.",
    "progress on a drug agreement, grievance procedures, and domestic violence and gambling policies",
    "on November 20 the union made a proposal on international amateurs that keeps bonus pools and leaves out an international draft",
    "through spokesperson Glen Caplin, is that its offer gives players earlier free agency, higher pay for young players and protection against demotion",
    f"Tarik Skubal agreed with the Mets on November 22: nine years, ${SKU:.0f} million, with a ${V('skubal_bonus'):.0f} million signing bonus, ${V('skubal_deferred'):.0f} million deferred, no opt-outs and a full no-trade clause, pending a physical",
    f"MLB Trade Rumors called it {Q('skubal_record')}.",
    f"It beat the site's own November 2 prediction by ${OVER_PRED:.0f} million", f"whose nine-year offer was ${V('bluejays_offer_total'):.0f} million according to Jon Heyman of the New York Post",
    f"the way [week 1]({W1}) did with payrolls",
    f"Skubal averages ${AAV:.0f} million a year, which is {CAP_PCT}% of the ${V('cap_2028')} million cap MLB has proposed for 2028",
    f"The Mets were already projected at ${V('nym_2027_projected')} million for 2027 in [my October cap piece]({CAPPIECE}), on Spotrac's numbers from before any November signing",
    f"add his ${AAV:.0f} million and they sit at ${NYM} million, which is ${NYM_OVER} million over that 2028 line",
    "That's arithmetic against a line that doesn't exist yet.",
    f"the figure the luxury tax would use may not be ${AAV:.0f} million, so I'm not putting a tax number on it",
    f"In [week 2]({W2}) I said clubs would commit less to free agents before the lockout than the $1.7 billion they committed in November 2021.",
    f"When [week 3]({W3U}) ran, my count stood at {m(W3)} and the call looked safe.",
    f"After Skubal, November 23 and 24 added {m(SPRINT)} across {len(late)} deals.",
    f"The Cubs spent ${CUBS:.0f} million in about 12 hours, on Trevor Rogers (five years, $120 million) Monday night and Teruaki Sato (six years, $120 million) Tuesday morning.",
    f"Freddy Peralta went to the Orioles for five years and $125 million; Kaima Taira got five years and $80 million from the Blue Jays, a figure that leaves out the ${V('taira_posting_fee')} million posting fee Toronto owes the Seibu Lions",
    f"\n{COVER}\n",
    f"By my count that's {TOT} in reported terms across {len(S)} deals through November 24, or {PCT}% of November 2021's total. Skubal is {SKU_PCT}% of it.",
    f"The call fails if another ${GAP} million lands before the lockout, and that is a lot closer than it looked a week ago",
    "accepted qualifying offers and extensions for players who weren't free agents, such as Gavin Sheets's three-year deal with the Padres",
    "If there's no deal by 11:59 p.m. ET on December 1, the owners are expected to lock out the players, ESPN reported.",
    f"The last lockout ran from December 2, 2021, to March 10, 2022, which is {LOCK} days.",
    "The union's board meets in Scottsdale at the end of November, and the Globe doesn't expect concessions from either side before at least February.",
    f"[Week 1]({W1}) covered what a lockout freezes",
    "| Lockout countdown | Week 4 |", f"| Days left | {DAYS} |",
    "| Last MLB proposal | November 23: $1 million minimum, cap still required; escrow withdrawn November 24 |",
    "| Union's last proposal | International amateurs, November 20 |",
    f"| Reported free-agent dollars | {TOT}, the least clubs have committed, by my count |",
    "| Next dates | Expiration 11:59 p.m. ET December 1; Winter Meetings December 7-9 at risk |",
    "If there's a lockout, I'll write about it on December 2.",
    f"If the owners lock out the players, the lockout lasts longer than the last one's {LOCK} days, which means past March 10, 2027. Checkable against MLB and MLBPA announcements.",
    f"{Q('prior_calls')} stand: no new agreement by 11:59 p.m. ET on December 1, clubs commit less to free agents before the lockout than the $1.7 billion they committed in November 2021, and the MLBPA does not file a disclaimer of interest before April 1, 2027.",
    f"{TOT} is the least clubs have committed", f"Skubal's ${AAV:.0f} million is ${SKU:.0f} million divided by nine years, not a luxury-tax figure",
    "The Mets' 2027 projection is Spotrac's from October 27, before November's signings.", "Days left counts from November 25 to December 1.",
    "I held Cubs season tickets from 1998 to 2021", f"The Cubs' ${CUBS:.0f} million in two signings is part of this week's count.",
]
def LINKS(t): return re.findall(r"\]\((https?://\S+?)\)(?=[,.]?(?:\s|$))", t, re.M)
def norm(t): return re.sub(r"[ \t]+", " ", t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"'))
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?(?:-\d+)?(?:\s?(?:million|billion|%))?")
KNOWN = set()
for ph in DRAFT_PHRASES: KNOWN |= {x.rstrip(",.") for x in NUMBER.findall(ph)}
KNOWN |= {"2026", "2021", "1998", str(len(S))}
DATED = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:-\d{1,2})?(?:, \d{4})?\b|"
                   r"\b\d{1,2}(?::\d\d)? p\.m\.|Week 4|\bfig-0[1-2]\b|\bweeks? [123]\b|Week [123]\b|week-0\d")
ORDINAL = re.compile(r"\b\d+(?:st|nd|rd|th)\b")
def stray_numbers(text, label, least=20):
    text = re.sub(r"\[[^\]]*\]\([^)]*\)", "[]", text)       # linked titles and their targets are other people's words
    body = DATED.sub("", norm("\n".join(l for l in text.splitlines() if not l.startswith("![") and "captions.md, fig-" not in l and not l.startswith("**fig-"))))
    scanned = [f.rstrip(",.") for f in NUMBER.findall(body)]
    check(f"{label}: numbers scanned", len(scanned) > least, True)
    for fig in scanned:
        if fig not in KNOWN: check(f"{label}: number not traced to the data: {fig}", False, True)
raw = (ROOT / "draft.md").read_text(); draft = norm(raw)
for ph in DRAFT_PHRASES: check(f"draft says: {ph.strip()[:70]}", norm(ph) in draft, True)
pub = raw.split("## Not for publication")[0]
stray_numbers(pub, "draft")
check("draft has no em dashes", raw.count("—"), 0, 0)
check("draft has no ordinals", ORDINAL.findall(raw), [])
head = raw.split("\n---\n")[0].strip().splitlines()
check("H1 first", head[0].startswith("# "), True)
DEK = head[-1].strip("*"); print(f"dek: {len(DEK)} characters"); check("dek under 150 characters", len(DEK) < 150, True)
check("house layout: About, Sources, Not for publication in order",
      [h for h in re.findall(r"^## (.+)$", raw, re.M) if h in ("About this piece", "Sources", "Not for publication")], ["About this piece", "Sources", "Not for publication"])
check("house layout: sections in order", re.findall(r"^## (.+)$", pub, re.M),
      ["The lines", "Skubal", "The week 2 call, now under real pressure", "What December 2 looks like", "The countdown", "What I expect", "About this piece", "Sources"])
TAGS = pub.count("[MATT TO CONFIRM]")
check("prediction confirmed: no [MATT TO CONFIRM] tag left", TAGS, 0, 0)
check("the prediction opens its section", "## What I expect\n\nIf the owners lock out the players" in raw, True)
check("cover line appears once in the published part", pub.count(COVER), 1, 0)
def tax_lines(text): return [l for l in re.split(r"(?<=[.;])\s+|\n", text) if re.search(r"luxury|\btax\b", l)]
def no_tax_claim(text, label):
    lines = tax_lines(text)
    check(f"{label}: no luxury-tax figure claimed for Skubal ({len(lines)} mention(s), each a disclaimer)", all(re.search(r"\bnot\b|n't", l) for l in lines), True)
no_tax_claim(pub, "draft")
check("draft mentions the deferral caveat", "Because part of the money is deferred, the figure the luxury tax would use may not be" in pub, True)
check("weeks 1-3 linked in the body", all(f"]({u})" in pub.split("## About this piece")[0] for u in (W1, W2, W3U)), True)
check("week 1's other offer numbers not repeated", all(x not in pub for x in ("$180.2", "$162.18", "$245.3", "$171.2", "20 of the same 21")), True)
check("week 2's 2021 breakdown not repeated", all(x not in pub for x in ("$561.2", "Seager", "Semien", "$2.38 billion")), True)
check("week 3's payroll figures not repeated", all(x not in pub for x in ("5.13", "$433.06", "$84.36", "$210.4", "nuclear option")), True)
check("no stale Blue Jays figure", "$400 million range" not in pub, True)
src = raw.split("## Sources")[1].split("---")[0]
items = [l for l in src.splitlines() if l.strip()]
check("Sources: every line a bulleted link", all(l.startswith("- ") and "](http" in l for l in items), True)
links = LINKS(src)
check("Sources: one link per line found", len(links), len(items), 0)
check("Sources: no duplicate links", len(links), len(set(links)), 0)
known_urls = {r["url"] for r in c.values()} | {r["url"] for r in S}
house = ("ledgerandwhistle.substack.com", "github.com/mgag70-prog")
for u in links:
    if not any(h in u for h in house): check(f"source link is in the data files: {u[:70]}", u in known_urls, True)
for u in LINKS(pub.split("## Sources")[0]):
    check(f"body link is listed or house: {u[:60]}", u in links or any(h in u for h in house), True)
for name in ("Trevor Rogers", "Teruaki Sato", "Freddy Peralta", "Kaima Taira", "Tarik Skubal"):
    check(f"Sources lists the {name} post", D[name]["url"] in links, True)
body = pub.split("## About this piece")[0]
WORDS = len(re.findall(r"\b[\w'.$%,-]+\b", re.sub(r"!\[.*?\]\(.*?\)|\*\[Caption.*?\]\*", "", body)))
print(f"draft body: {WORDS} words"); check("body 850 to 1,150 words", 850 <= WORDS <= 1150, True)

captxt = (ROOT / "figures" / "captions.md").read_text()
KEYS = ("fig-01-running-total", "fig-02-skubal-cap")
for key in KEYS:
    check(f"slot and caption for {key}", f"**{key}**" in captxt and f"captions.md, {key}]" in raw and f"figures/{key}.png" in raw, True)
for ph in (f"The count stood at {m(W3)} through November 17, jumped with Tarik Skubal's ${SKU:.0f} million on November 22, and reached {TOT} across {len(S)} deals after November 23 and 24 added {m(SPRINT)}",
           f"That's {PCT}% of the $1.7 billion clubs committed in November 2021; another ${GAP} million would match it",
           f"Tarik Skubal's nine-year, ${SKU:.0f} million contract averages ${AAV:.0f} million a year, {CAP_PCT}% of the ${V('cap_2028')} million salary cap MLB has proposed for 2028",
           f"not a luxury-tax figure; ${V('skubal_deferred'):.0f} million of the deal is deferred"):
    check(f"captions say: {ph[:60]}", ph in norm(captxt), True)
stray_numbers("\n".join(l for l in captxt.splitlines() if l and not l.startswith("**") and not l.startswith("#")), "captions", least=10)
no_tax_claim(captxt, "captions")
check("captions have no em dashes", captxt.count("—"), 0, 0)
check("captions have no ordinals", ORDINAL.findall(captxt), [])

thread = (ROOT / "x-thread.md").read_text()
posts = re.split(r"^## Post \d+.*$", thread, flags=re.M)[1:]
check("thread has five posts", len(posts), 5, 0)
for i, tbody in enumerate(posts, 1):
    text = "\n".join(l for l in tbody.strip().splitlines() if not l.startswith("Attach:")).strip()
    length = len(re.sub(r"https?://\S+|\[URL\]", "x" * 23, text))
    check(f"post {i} length {length} under 280", length < 280, True)
    for fig in NUMBER.findall(re.sub(r"https?://\S+|\[URL\]", "", text)):
        if fig.strip() and norm(fig.rstrip(",.")) not in draft:
            check(f"post {i} figure verbatim in draft: {fig}", False, True)
    for quote in re.findall(r'"([^"]+)"', norm(text)):
        check(f"post {i} quote verbatim in draft: {quote[:40]}", quote in draft, True)
check("thread ends with the cover line and the piece link", posts[-1].strip().endswith(f"{COVER}\nhttps://ledgerandwhistle.substack.com/p/6-days-left-and-free-agents-have"), True)
check("thread carries the piece link once", len(re.findall(r"https?://", thread.split("## Post 1")[1])), 1)
check("thread attaches both figures", all(f"figures/{k}.png" in thread for k in KEYS), True)
no_tax_claim("\n".join(posts), "thread")
check("thread has no em dashes", thread.count("—"), 0, 0)
check("thread has no ordinals", ORDINAL.findall(thread), [])
check("thread has no hashtags", re.search(r"(^|\s)#\w", "\n".join(posts)) is None, True)

paste = ROOT / "paste-into-substack.html"
if paste.exists():
    html = paste.read_text()
    check("paste: stops above Not for publication", "Not for publication" not in html, True)
    check("paste: no markdown table", "|---" not in html, True)
    check("paste: every draft link live", all(f'href="{u}"' in html for u in LINKS(pub)), True)
    check("paste: no em dashes", html.count("—"), 0, 0)
    check("paste: two figure slots", html.count("[Insert image: figures/fig-0"), 2, 0)
    check("paste: cover line carried over, no tag", COVER in html and "[MATT TO CONFIRM]" not in html, True)
if fails: print(f"\n{len(fails)} CHECK(S) FAILED: {fails}"); sys.exit(1)
print("\nALL CHECKS PASS")

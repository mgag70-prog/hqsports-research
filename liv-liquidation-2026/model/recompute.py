#!/usr/bin/env python3
"""liv-liquidation-2026: LIV Golf's wind-down, who gets paid in what order, and what Brooks Koepka's return cost.
Every figure is a reported one from data/context.csv (AP, ESPN, Sky Sports, Reuters, Front Office Sports, Syracuse
Law Review); the bankruptcy filings were not read. Checks the arithmetic, then asserts every number and key
phrase in draft.md, figures/captions.md and x-thread.md the way cbb-revenue-share-2026 does, and the quotes against
the fetched pages when raw/ is present. Run from anywhere; exits 1 on any failure."""
import csv, html, pathlib, re, sys
from datetime import date
ROOT = pathlib.Path(__file__).resolve().parents[1]
PREDICTION_CONFIRMED = True   # flip to True when Matt confirms "What I expect" and the tag comes out of draft.md
fails = []
def check(name, got, want, tol=0.005):
    ok = (abs(got - want) <= tol) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    print(("ok   " if ok else "FAIL ") + f"{name}: {got} (want {want})")
    if not ok: fails.append(name)
c, last = {}, ""
for r in csv.DictReader(open(ROOT / "data" / "context.csv")):
    last = r["url"] = last if r["url"] == "same" else r["url"]     # "same" means the row above's link
    c[r["key"]] = r
V = lambda k: float(c[k]["value"])
T = lambda k: c[k]["value"]

print("-- arithmetic --")
LOW, HIGH = V("koepka_donation") + V("koepka_forfeit_low"), V("koepka_donation") + V("koepka_forfeit_high")
check("Koepka total cost low $M", LOW, 55.0)
check("Koepka total cost high $M", HIGH, 90.0)
EXEC_AVG = round(V("exec_bonuses") / V("exec_count"), 2)
check("exec bonus average $M", EXEC_AVG, 2.23)
LOAN_SHARE = round(100 * V("pif_loan") / 1000 / V("pif_invested_espn"), 1)
check("PIF loan share of $6B invested %", LOAN_SHARE, 8.3)
PLAN_TO_FINAL = (date(2027, 1, 7) - date(2026, 11, 10)).days
check("days from plan filing to final hearing", PLAN_TO_FINAL, 58, 0)
check("days from conditional to final hearing", (date(2027, 1, 7) - date(2026, 11, 24)).days, 44, 0)
check("days from Chapter 11 to plan", (date(2026, 11, 10) - date(2026, 9, 8)).days, 63, 0)
check("Nov 24 2026 is a Tuesday", date(2026, 11, 24).strftime("%A"), "Tuesday")
check("Nov 16 2026 is a Monday (Rolapp's call)", date(2026, 11, 16).strftime("%A"), "Monday")
check("LIV told the court a day after BC Partners pulled out", (date(2026, 11, 5) - date(2026, 11, 4)).days, 1, 0)
check("court-document payments $M: Rahm, DeChambeau, Johnson, O'Neil", [V(k) for k in ("paid_rahm", "paid_dechambeau", "paid_johnson", "paid_oneil")], [26.64, 13.86, 10.73, 13.67])
check("Rahm was paid the most of the three players named", V("paid_rahm") > V("paid_dechambeau") > V("paid_johnson"), True)
CENTS = round(100 * V("unsecured_pool") / V("unsecured_claims"), 1)
check("unsecured pool, cents on the dollar at $100M of claims", CENTS, 2.0)
check("sources differ on PIF money: ESPN $6B, AP about $5B", (V("pif_invested_espn"), V("pif_equity_ap")), (6.0, 5.0))
check("ESPN's loan figure rounds the disclosure statement's", 0 < V("pif_loan") - V("pif_loan_disclosure") <= 5, True)
check("dates as written", [T(k) for k in ("chapter11_filed", "plan_filed", "hearing_conditional", "hearing_final", "voting_deadline",
                                          "return_date_benchmark", "rmp_closed", "dechambeau_dpwt", "rolapp_nov_date")],
      ["September 8, 2026", "November 10, 2026", "November 24, 2026", "January 7, 2027", "December 28, 2026",
       "August 24, 2027", "February 2, 2026", "November 17, 2026", "Monday, November 16, 2026"])

print("\n-- draft --")
def M(v, unit="million"): return f"${v:g} {unit}"
day = lambda k: T(k).rsplit(",", 1)[0].replace("Monday, ", "")      # "September 8, 2026" -> "September 8"
BC, DON, FL, FH = M(V("bc_partners")), M(V("koepka_donation")), M(V("koepka_forfeit_low")), M(V("koepka_forfeit_high"))
SUSP, INV = int(V("suspension")), int(V("dpwt_invites"))
check("nine invitation deals, written as a word", INV, 9, 0)
COVER = "The door is closed."
PRED = ("When the PGA Tour announces any path back for ex-LIV players, the price is at least Koepka's: "
        f"a donation of at least {DON} plus forfeited equity or bonuses.")
DRAFT_PHRASES = [
    f"# LIV is liquidating. Coming back early cost Brooks Koepka up to {M(HIGH)}, and the PGA Tour says it has no plans for another door.",
    f"*The Saudi fund's loan gets paid first and the players are unsecured. Koepka's way back cost {DON} plus up to {FH} in forfeited money.*",
    f"LIV Golf filed for Chapter 11 on {day('chapter11_filed')}, after Saudi Arabia's Public Investment Fund said it would stop paying for the league once the 2026 season ended.",
    f"a smaller successor, LIV 2.0, built on {BC} from BC Partners Credit. BC Partners pulled the money on November 4, and a day later LIV told the bankruptcy court it wouldn't go ahead.",
    f"The plan LIV filed on {day('plan_filed')} is a wind-down",
    f'"{T("liv_quote")}" and BC Partners\' exit',
    f"The court has a hearing on {day('hearing_conditional')} to conditionally approve the disclosure statement, creditors would vote by a proposed {day('voting_deadline')} deadline, "
    f"and the final hearing is {day('hearing_final')}, {PLAN_TO_FINAL} days after the plan went in. Liquidation follows.",
    "Start with what the fund put in, because the sources don't agree.",
    f"ESPN says the PIF invested {M(V('pif_invested_espn'), 'billion')} over five years; the AP, working from LIV's filing, says about {M(V('pif_equity_ap'), 'billion')} in equity.",
    "I can't reconcile the two from news reports, so both stand.",
    f"In June the PIF lent LIV nearly {M(V('pif_loan'))} to finish the season, and since that money went in as a secured loan, the fund is first in line to be paid, ESPN reported.",
    f"Measured against ESPN's {M(V('pif_invested_espn'), 'billion')}, the loan is {LOAN_SHARE}% of what the fund spent.",
    f'ESPN says golfers are owed "{T("players_owed")}" under their contracts and are very unlikely to recover much.',
    f"Front Office Sports reported on November 6 that unsecured claims run to more than {M(V('unsecured_claims'))} and that {M(V('unsecured_pool'))} is set aside to cover them, "
    "which at that claims figure works out to about two cents on the dollar.",
    "The two outlets are counting different things, and neither count is final.",
    f"The judge approved his separation from LIV, and the AP says it cost him a reported {M(V('rahm_owed'))} he was owed from when he joined.",
    f"The league had {M(V('nol'), 'billion')} in net operating losses",
    "ESPN, citing Octus bankruptcy attorney Kevin Eckhardt, reported they're worthless if LIV liquidates.",
    f"LIV finished paying {M(V('exec_bonuses'))} in retention bonuses to seven executives, about {M(EXEC_AVG)} each, roughly a month before it laid off "
    f"{int(V('layoffs'))} employees and furloughed {int(V('furloughed'))} more, the AP reported from the filing.",
    f"Players collected too. Front Office Sports reported on October 26 that court documents show LIV paid Rahm {M(V('paid_rahm'))} in the year before the filing, "
    f"Bryson DeChambeau {M(V('paid_dechambeau'))} and Dustin Johnson {M(V('paid_johnson'))}; CEO Scott O'Neil was paid {M(V('paid_oneil'))} from September 12, 2025 through August 28, 2026.",
    "In January, the tour opened a Returning Member Program for LIV players who had won a major or The Players Championship from 2022 through 2025. Four qualified.",
    "Brooks Koepka took it, and Bryson DeChambeau, Rahm and Cameron Smith passed.",
    f"Koepka's terms: a {DON} charity donation, no equity grants for five years and no FedEx Cup bonus money in 2026.",
    f"The tour's own estimate of what he gave up is {FL} to {FH}, the AP reported, assuming he averages a top-30 finish over those five years and holds his equity until he is 50.",
    f"Add the donation and his cost was {M(LOW)} to {M(HIGH)}.",
    f'"{T("rolapp_jan")}" The window shut on {day("rmp_closed")}. {COVER}',
    f"On Monday, {day('rolapp_nov_date')}, with LIV's wind-down plan on file, reporters asked Rolapp whether the program was coming back.",
    f'"{T("rolapp_nov_plans")}," he said, and then: "{T("rolapp_nov_rules")}" He hopes to say more "in the beginning of the New Year."',
    f"The rule today is a {SUSP}-month suspension, counted from a player's last LIV appearance.",
    f"ESPN, going by how the tour handled Patrick Reed, puts the earliest return for players like Rahm and Smith at {T('return_date_benchmark')}.",
    "Some may face more than that, sources told ESPN, and DeChambeau's path could be harder because he stayed a plaintiff in the players' suit against the tour after others dropped out.",
    "He came back as a nonmember on August 25 after his DP World Tour results earned him one of 10 PGA Tour cards for 2027.",
    "Rahm, Sergio Garcia and Tyrrell Hatton paid their fines, got releases for 2026 and committed to the DP World Tour for 2027",
    f"on {day('dechambeau_dpwt')} the European circuit said DeChambeau had taken full membership too, with nine more former LIV players, Smith among them, signed up for invitations to a set number of smaller events.",
    "My read: the tour got the outcome LIV's money couldn't buy.",
    "the price of coming back was set in January, when the league still existed",
    "Rolapp hasn't said what comes next, and I won't guess past his words.",
    PRED + (" [MATT TO CONFIRM]" if not PREDICTION_CONFIRMED else ""),
    "Figures are as reported by the AP, ESPN, Sky Sports, Reuters, Front Office Sports and the Syracuse Law Review; I didn't read the bankruptcy filings directly.",
    f"Koepka's {M(LOW)} to {M(HIGH)} is the donation plus the tour's estimate, and the per-executive bonus, the loan's share and the cents on the dollar are my arithmetic.",
]
CAPTION_PHRASES = [
    f"Chapter 11 filed {day('chapter11_filed')}; BC Partners pulls {BC} on November 4; LIV tells the court on November 5 it won't pursue LIV 2.0; wind-down plan filed {day('plan_filed')}; "
    f"hearing on {day('hearing_conditional')} to conditionally approve the disclosure statement; proposed voting deadline {day('voting_deadline')}; "
    f"final hearing {day('hearing_final')}, {PLAN_TO_FINAL} days after the plan was filed.",
    "the December 28 deadline is proposed",
    f"a {DON} charity donation, plus no equity grants for five years and no FedEx Cup bonus money in 2026, which the PGA Tour estimates at {FL} to {FH}. Together that's {M(LOW)} to {M(HIGH)}.",
    "The estimate assumes he averages a top-30 finish over those five years and holds his equity until he is 50.",
]
def norm(t): return re.sub(r"[ \t]+", " ", t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"'))
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?(?:-\d+)?(?:\s?(?:million|billion|%))?")
KNOWN = set()
for ph in DRAFT_PHRASES: KNOWN |= {x.rstrip(",") for x in NUMBER.findall(ph)}
KNOWN |= {"2026", "2027"}     # years left behind when a "Month D, YYYY" date is stripped
CAP_KNOWN = KNOWN | {x.rstrip(",") for ph in CAPTION_PHRASES for x in NUMBER.findall(ph)}
DATED = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:-\d{1,2})?\b|"
                   r"\bfig-0[1-2]\b|\[MATT TO CONFIRM\]")
ORDINAL = re.compile(r"\b\d+(?:st|nd|rd|th)\b")
def stray_numbers(text, label, known, least=20):
    text = re.sub(r"\[[^\]]*\]\([^)]*\)", "[]", text)       # linked titles and their targets are other people's words
    body = DATED.sub("", norm("\n".join(l for l in text.splitlines() if not l.startswith("![") and "captions.md, fig-" not in l and not l.startswith("**fig-"))))
    scanned = [f.rstrip(",") for f in NUMBER.findall(body)]
    check(f"{label}: numbers scanned", len(scanned) > least, True)
    for fig in scanned:
        if fig not in known: check(f"{label}: number not traced to the data: {fig}", False, True)
raw = (ROOT / "draft.md").read_text(); draft = norm(raw)
for ph in DRAFT_PHRASES: check(f"draft says: {ph.strip()[:70]}", norm(ph) in draft, True)
pub_part = raw.split("## Not for publication")[0]
body = pub_part.split("## About this piece")[0]
stray_numbers(pub_part, "draft", KNOWN)
check("draft has no em dashes", raw.count("—"), 0, 0)
check("draft has no ordinals", ORDINAL.findall(raw), [])
head = raw.split("\n---\n")[0].strip().splitlines()
check("H1 first", head[0].startswith("# "), True)
DEK = head[-1].strip("*"); print(f"dek: {len(DEK)} characters")
check("dek under 150 characters", len(DEK) < 150, True)
check("house layout: About, Sources, Not for publication in order",
      [h for h in re.findall(r"^## (.+)$", raw, re.M) if h in ("About this piece", "Sources", "Not for publication")], ["About this piece", "Sources", "Not for publication"])
check("prediction tag " + ("removed (confirmed)" if PREDICTION_CONFIRMED else "kept until Matt confirms"),
      pub_part.count("[MATT TO CONFIRM]"), 0 if PREDICTION_CONFIRMED else 1, 0)
check("prediction sits under 'What I expect'", PRED in raw.split("## What I expect")[1].split("## About this piece")[0], True)
check("no disclosure placeholder left in the piece (Matt took the line out)", "[MATT: disclosure" in pub_part or "*Disclosure:" in pub_part, False)
check("cover line appears once in the published part", pub_part.count(COVER), 1, 0)
check("both PIF figures in the body, with the disagreement stated", all(x in body for x in ("$6 billion", "about $5 billion in equity", "the sources don't agree")), True)
check("no single PIF total asserted in the H1 or dek", re.search(r"billion", "\n".join(head)) is None, True)
check("the $85 million and $90 million figures carry 'up to' or a range wherever they appear in the body",
      all(re.search(r"(up to|to) \$" + n + " million", l) for n in ("85", "90") for l in body.splitlines() if f"${n} million" in l), True)
check("Koepka's forfeited money is called the tour's estimate", "The tour's own estimate" in body, True)
check("judgment is labeled as a read", "My read:" in body.split("## What it means for the PGA Tour")[1], True)
check("no claim the tour has ruled a return out", re.search(r"\b(never|no path back|ruled out|permanent(ly)? ban)", body) is None, True)
check("the secondhand BBC figure and its source are gone", any(x in raw.split("## Not for publication")[0] for x in ("GolfMagic", "BBC", "$50.8 million", "$16.6 million", "$34.2 million")), False)
check("payments to players and the CEO are attributed to court documents via Front Office Sports", "Front Office Sports reported on October 26 that court documents show" in body, True)
check("construction note says the filings were not read", "I didn't read the bankruptcy filings directly" in pub_part, True)
src = raw.split("## Sources")[1].split("\n---\n")[0]
items = [l for l in src.splitlines() if l.strip()]
check("Sources: every line a bulleted link", all(l.startswith("- ") and "](http" in l for l in items), True)
check("Sources: every item but the repo line has a date", all(re.search(r", (accessed )?\w+ \d{1,2}, \d{4}$", l) for l in items if "GitHub" not in l), True)
links = re.findall(r"\]\((https?://[^)]+)\)", src)
check("Sources: no duplicate links", len(links), len(set(links)), 0)
known_urls = {r["url"] for r in c.values()}
for u in links:
    if "github.com/mgag70-prog" not in u: check(f"source link is in the data files: {u[:70]}", u in known_urls, True)
for u in re.findall(r"\]\((https?://[^)]+)\)", pub_part.split("## Sources")[0]):
    check(f"body link is listed in Sources: {u[:60]}", u in links, True)
USED = {c[k]["url"] for k in c if "not used in the draft" not in c[k]["note"]}
check("every context.csv link behind a draft figure is in Sources", sorted(USED - set(links)), [])
WORDS = len(re.findall(r"\b[\w'.$%,-]+\b", re.sub(r"!\[.*?\]\(.*?\)|\*\[Caption.*?\]\*", "", body.split("\n---\n", 1)[1])))
print(f"draft body: {WORDS} words"); check("body 900 to 1,200 words", 900 <= WORDS <= 1200, True)

print("\n-- source titles and quotes against the fetched pages in raw/ --")
RAW_PAGES = {"liv-execs-stars-paid-millions": "fos-paid", "liv-golf-creditors-face": "fos-2m", "liv-golf-files-bankruptcy-plan": "ap-nbc", "espn.com": "espn", "foxsports.com": "ap-fox", "skysports.com": "sky",
             "theglobeandmail.com": "globe", "bryson-dechambeau-heads-slew": "nbc-dechambeau",
             "lawreview.syr.edu": "syr"}
def page_titles(page):
    t = page.read_text(errors="ignore")
    found = re.findall(r"<title[^>]*>([^<]*)</title>|og:title\" content=\"([^\"]*)\"|<h1[^>]*>(?:<[^>]+>)*([^<]+)", t)
    return {html.unescape(html.unescape(x)).strip() for g in found for x in g if x.strip()}
for line in items:
    mt = re.search(r"\[([^\]]+)\]\((https?://[^)]+)\)", line)
    key = next((k for k in RAW_PAGES if k in mt[2]), None)
    if not key: continue
    page = ROOT / "raw" / f"{RAW_PAGES[key]}.html"
    if not page.exists(): print(f"skip (no raw/{page.name}): {mt[1][:50]}"); continue
    titles = {norm(x) for x in page_titles(page)}
    check(f"title matches live page: {mt[1][:55]}", any(norm(mt[1]) == x or x.startswith(norm(mt[1]) + " -") for x in titles), True)
QUOTES = {"ap-nbc": [T("liv_quote"), "pledged $300 million", "PIF invested approximately $5 billion in equity capital",
                     "laid off 289 employees and furloughed 22 others roughly a week before filing for bankruptcy",
                     "about a month after it finished paying $15.6 million in retention bonuses to seven executives",
                     "A hearing is scheduled for Nov. 24 to conditionally approve the disclosure statement", "the Jan. 7 hearing",
                     "a reported $100 million he was owed from when he joined", "filed for bankruptcy on Sept. 8"],
          "espn": ["after investing $6 billion over five years", "it made a nearly $500 million loan to LIV Golf in June",
                   "the PIF will be the first in line to be paid", "owed hundreds of millions of dollars", "its $5 billion in losses",
                   "if LIV liquidates, its NOLs are worthless", "It's very unlikely.", "pulled its offer of $300 million in financing a day earlier",
                   "can't return until Aug. 24, 2027", "as a nonmember Aug. 25", "one of 10 PGA Tour cards for 2027",
                   "remained a plaintiff after others pulled out", "more discipline than just a one-year suspension, sources told ESPN",
                   "paid their fines and were granted releases for 2026 while publicly committing to playing the DPWT in 2027"],
          "ap-fox": ["$5 million charity donation", T("rolapp_jan"), T("rolapp_jan_door"), "from $50 million to as high as $85 million", T("koepka_estimate_basis"),
                     "won majors or The Players Championship from 2022 through 2025", "will not be eligible for PGA Tour equity grants for five years",
                     "he will not receive FedEx Cup bonus money in 2026", "would be the only LIV players who could return"],
          "sky": [T("rolapp_nov_plans"), T("rolapp_nov_rules"), T("rolapp_nov_newyear"), "suspended for 12 months from their last LIV Golf appearance"],
          "globe": ["Brian Rolapp said on Monday there are currently no plans", "closed on Feb. 2 after a three-week application window", "Rules matter and they will be enforced."],
          "nbc-dechambeau": ["has taken Category 1 status for the first time on the European tour", "among nine players coming off LIV to have signed agreements",
                             "smaller tournaments where the presence of these former LIV players"],
          "fos-2m": ["more than $100 million in claims from LIV's unsecured creditors, but currently just $2 million set aside"],
          "syr": ["a November 24 hearing on the disclosure statement, a December 28 voting deadline, and a January 7 hearing", "PIF lent LIV about $495 million",
                  "sets aside no more than $2 million from PIF for the entire group"],
          "fos-paid": ["Jon Rahm was paid $26.64 million by LIV in the past year", "Bryson DeChambeau was paid $13.86 million during that time frame",
                       "Dustin Johnson was paid $10.73 million", "he was paid $13.67 million from Sept. 12, 2025, through Aug. 28, 2026", "According to bankruptcy documents filed late Thursday"]}
for name, quotes in QUOTES.items():
    page = ROOT / "raw" / f"{name}.html"
    if not page.exists(): print(f"skip (no raw/{name}.html)"); continue
    text = norm(html.unescape(html.unescape(re.sub(r"<[^>]+>", " ", page.read_text(errors="ignore")))))
    text = re.sub(r"\s+", " ", re.sub(r"[​‌‍⁠]", "", text).replace("–", "-")).replace(" ,", ",").replace(" .", ".")
    for q in quotes: check(f"raw/{name} says: {q[:55]}", norm(q) in text, True)

print("\n-- captions --")
captxt = (ROOT / "figures" / "captions.md").read_text()
for ph in CAPTION_PHRASES: check(f"captions say: {ph[:60]}", norm(ph) in norm(captxt), True)
stray_numbers("\n".join(l for l in captxt.splitlines() if l and not l.startswith("**") and not l.startswith("#")), "captions", CAP_KNOWN, least=8)
check("captions have no em dashes", captxt.count("—"), 0, 0)
check("captions have no ordinals", ORDINAL.findall(captxt), [])
FIG_KEYS = ("fig-01-wind-down-timeline", "fig-02-koepka-price")
for key in FIG_KEYS:
    check(f"{key}: caption, slot and image path in draft", f"**{key}**" in captxt and f"captions.md, {key}]" in raw and f"figures/{key}.png" in raw, True)

print("\n-- thread --")
thread = (ROOT / "x-thread.md").read_text()
posts = re.split(r"^## Post \d+.*$", thread, flags=re.M)[1:]
check("thread has five posts", len(posts), 5, 0)
for i, tbody in enumerate(posts, 1):
    text = "\n".join(l for l in tbody.strip().splitlines() if not l.startswith("Attach:")).strip()
    length = len(re.sub(r"https?://\S+|\[URL\]", "x" * 23, text))
    check(f"post {i} length {length} under 280", length < 280, True)
    for fig in NUMBER.findall(re.sub(r"https?://\S+|\[URL\]", "", text)):
        if fig.strip() and norm(fig.rstrip(",")) not in draft:
            check(f"post {i} figure verbatim in draft: {fig}", False, True)
    for q in re.findall(r'"([^"]+)"', norm(text)):
        check(f"post {i} quote verbatim in draft: {q[:40]}", q.rstrip(",.") in draft, True)   # closing punctuation follows the sentence it sits in
check("thread ends with the cover line and the piece link", posts[-1].strip().endswith(f"{COVER}\nhttps://ledgerandwhistle.substack.com/p/liv-is-liquidating-coming-back-early"), True)
check("thread states both PIF figures", "$6 billion" in thread and "about $5 billion" in thread, True)
check("thread has no em dashes", thread.count("—"), 0, 0)
check("thread has no ordinals", ORDINAL.findall(thread), [])
check("thread has no hashtags", re.search(r"(^|\s)#\w", "\n".join(posts)) is None, True)

paste = ROOT / "paste-into-substack.html"
if paste.exists():
    print("\n-- paste page --")
    page = paste.read_text()
    check("paste: stops above Not for publication", "Not for publication" not in page and "Alternate titles" not in page, True)
    check("paste: every draft link live", all(f'href="{u}"' in page for u in re.findall(r"\]\((https?://[^)]+)\)", pub_part)), True)
    check("paste: no em dashes", page.count("—"), 0, 0)
    check("paste: two figure slots", page.count("[Insert image: figures/fig-0"), 2, 0)
    check("paste: cover line present", html.escape(COVER, quote=False) in page, True)
    check("paste: prediction tag carried through until confirmed", ("[MATT TO CONFIRM]" in page) != PREDICTION_CONFIRMED, True)
if fails: print(f"\n{len(fails)} CHECK(S) FAILED: {fails}"); sys.exit(1)
print("\nALL CHECKS PASS")

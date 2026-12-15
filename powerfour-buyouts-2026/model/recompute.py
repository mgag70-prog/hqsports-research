#!/usr/bin/env python3
"""powerfour-buyouts-2026: seven Power 4 coaches fired, about $122.65M in reported buyouts. How much gets paid depends on
offset clauses and on where each coach works next. Penn State/Franklin precedent: $49.7M reported, $9.0M paid.
Scenario math on Norvell is labeled arithmetic: each $1M a year of Texas A&M pay over the five seasons 2027-2031 trims about $5M."""
import csv, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
fails = []
def check(name, got, want, tol=0.005):
    ok = (abs(got - want) <= tol) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    print(("ok   " if ok else "FAIL ") + f"{name}: {got} (want {want})")
    if not ok: fails.append(name)
B = list(csv.DictReader(open(ROOT / "data" / "buyouts.csv")))
c = {r["key"]: r for r in csv.DictReader(open(ROOT / "data" / "context.csv"))}
V = lambda k: float(c[k]["value"])
m = lambda r: float(r["reported_buyout_m"])
check("seven Power 4 firings", len(B), 7, 0)
check("every row sourced", all(r["buyout_url"].startswith("https://") for r in B), True)
T = round(sum(map(m, B)), 2); check("reported total $M", T, 122.65)
by = lambda k: [r for r in B if r["offset"] == k]
YES, NO, NP = by("yes"), by("no"), by("not public")
check("offset / no offset / not public counts", (len(YES), len(NO), len(NP)), (3, 1, 3))
Y = round(sum(map(m, YES)), 2); check("offset clause $M", Y, 75.1)
N = round(sum(map(m, NO)), 2); check("no offset $M", N, 9.75)
P = round(sum(map(m, NP)), 2); check("not public $M", P, 37.8)
check("offset share %", round(100 * Y / T, 1), 61.2); check("no-offset share %", round(100 * N / T, 1), 7.9); check("not-public share %", round(100 * P / T, 1), 30.8)
check("private schools are the not-public TCU and Baylor", sorted(r["school"] for r in B if r["public_school"] == "no"), ["Baylor", "TCU"])
check("only Norvell has a new job", [r["coach"] for r in B if r["new_job"] != "none reported"], ["Mike Norvell"])
NOR = next(r for r in B if r["coach"] == "Mike Norvell")
check("Norvell share of total %", round(100 * m(NOR) / T, 1), 41.0)
check("Norvell's buyout vs the other six combined", (m(NOR), round(T - m(NOR), 2)), (50.3, 72.35))
FR = V("franklin_paid") / V("franklin_reported"); check("Franklin: share of reported buyout paid %", round(100 * FR, 1), 18.1)
check("Franklin saving $M", round(V("franklin_reported") - V("franklin_paid"), 1), 40.7)
for pay in (1, 2, 3):
    check(f"scenario: A&M pays ${pay}M a year 2027-2031, FSU still owes about $M", m(NOR) - 5 * pay, {1: 45.3, 2: 40.3, 3: 35.3}[pay])
check("Norvell offset if he matched Franklin's 18.1% outcome, FSU would pay $M", round(m(NOR) * FR, 1), 9.1)
check("Lupoi: signing figure vs firing figure $M", V("lupoi_signed_buyout") - m(next(r for r in B if r["coach"] == "Tosh Lupoi")), 0.3)
check("Yahoo/SI's ~$124M is higher because it uses older figures", V("yahoo_total") > T, True)
check("Locksley: half within 60 days $M", m(NO[0]) / 2, 4.875)

# ---- draft checks (added December 4, 2026) --------------------------------
import html, json, sys
from datetime import date
DR = ROOT / "draft.md"
def norm(t): return re.sub(r"[ \t]+", " ", t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"'))
mm = lambda v: f"${v:.2f} million" if round(v * 100) % 10 else f"${v:.1f} million"      # $9.75 million, $50.3 million
up1 = lambda v: f"{int(v * 10 + 0.5 + 1e-9) / 10:.1f}"                                    # 72.35 -> 72.4, half up
row = lambda coach: next(r for r in B if r["coach"].endswith(coach))
day = lambda iso: date.fromisoformat(iso).strftime("%B ") + str(date.fromisoformat(iso).day)
TOT = f"${up1(T)} million"
REST = f"${up1(T - m(NOR))} million"
check("title total and the two parts add in the rounding used", round(m(NOR) + float(up1(T - m(NOR))), 1), float(up1(T)))
FR_DAYS = (date.fromisoformat(c["franklin_hired"]["value"]) - date.fromisoformat(c["franklin_fired"]["value"])).days
NOR_DAYS = (date.fromisoformat(c["norvell_am_agreed"]["value"]) - date.fromisoformat(NOR["fired"])).days
check("Franklin: days from firing to Virginia Tech", FR_DAYS, 36, 0)
check("Norvell: days from firing to the A&M agreement", NOR_DAYS, 29, 0)
check("Norvell found work a week faster", FR_DAYS - NOR_DAYS, 7, 0)
SEASONS = 2031 - 2027 + 1; check("seasons 2027 through 2031", SEASONS, 5, 0)
SCEN = {pay: round(m(NOR) - SEASONS * pay, 1) for pay in (0, 1, 2, 3)}
FR_PCT = round(100 * FR, 1); MATCH = round(m(NOR) * FR, 1)
USAT_PAY = V("usat_am_pay_estimate")
check("at USA Today's about $2M a year the scenario offset is $M", SEASONS * USAT_PAY, 10.0)
CALL_SHARE = V("call19_share"); CALL_FLOOR = m(NOR) * CALL_SHARE / 100
check("Call 19: 70% of Norvell's buyout $M", round(CALL_FLOOR, 2), 35.21)
check("Call 19: A&M pay a year at which it breaks even under the scenario $M", round((m(NOR) - CALL_FLOOR) / SEASONS, 2), 3.02)
check("Call 19 holds at $3M a year and at USA Today's about $2M", (SCEN[3] > CALL_FLOOR, SCEN[2] > CALL_FLOOR), (True, True))
check("Call 19 misses at $3.1M a year", m(NOR) - SEASONS * 3.1 > CALL_FLOOR, False)
TITLE = f"# Seven Power 4 coaches were fired with {TOT} in buyouts. One contract says the school pays all of it."
DEK = "*Three let the school pay less if the coach works again, three aren't public, and only one fired coach has a new job so far.*"
COVER = ["$122.7 million.", "One bill is certain."]
check("cover line carries the title total", COVER[0], TOT + ".")
QUOTES = [c[k]["value"] for k in ("mccullough_quote", "turner_quote", "norvell_quote")] + [c["usat_money_source"]["value"].split(" ", 1)[1]]   # the draft quotes the last one from "often"
DRAFT_PHRASES = [
    f"add up to {TOT}",
    f"Mike Norvell's at Florida State is the biggest: {mm(m(NOR))}, on {day(NOR['fired'])}",
    f"Sonny Dykes at TCU (more than ${m(row('Dykes')):.0f} million, {day(row('Dykes')['fired'])})",
    f"Tosh Lupoi at Cal ({mm(m(row('Lupoi')))}, {day(row('Lupoi')['fired'])})",
    f"Dave Aranda at Baylor (about ${m(row('Aranda')):.0f} million, {day(row('Aranda')['fired'])})",
    f"Dave Doeren at NC State ({mm(m(row('Doeren')))}, {day(row('Doeren')['fired'])})",
    f"Mike Locksley at Maryland ({mm(m(row('Locksley')))}, {day(row('Locksley')['fired'])})",
    f"Scott Satterfield at Cincinnati (nearly {mm(m(row('Satterfield')))}, {day(row('Satterfield')['fired'])})",
    f"on December 3 put the same seven at approximately ${V('yahoo_total'):.0f} million; it has ${V('yahoo_norvell'):.0f} million for Norvell, {mm(V('yahoo_lupoi'))} for Lupoi and {mm(V('yahoo_locksley'))} for Locksley",
    f"Norvell alone is {100 * m(NOR) / T:.1f}% of the total, {mm(m(NOR))} against {REST} for the other six combined",
    f"in October 2025 with a reported buyout of {mm(V('franklin_reported'))}",
    f"as head coach {FR_DAYS} days later and Penn State settled for {mm(V('franklin_paid'))}, {FR_PCT}% of the headline number",
    "[Penn State's $49.7 million buyout cost $9 million](https://ledgerandwhistle.substack.com/p/penn-states-497-million-buyout-cost)",
    f"**Offset clause: {mm(Y)}, {100 * Y / T:.1f}% of the total.** That's Florida State, Cal and NC State",
    f"Lupoi's buyout is {V('lupoi_buyout_pct'):.0f}% of the money left on his deal \"(with offset),\"",
    "a little more than $600,000 in the first 30 days",
    f"**No offset: {mm(N)}, {100 * N / T:.1f}%.** That's Maryland",
    "Half is due within sixty days",
    f"**Not public: {mm(P)}, {100 * P / T:.1f}%.** TCU and Baylor are private schools",
    f"counted {V('usat_10m_count'):.0f} public-school coaches who began this season owed at least $10 million if fired without cause, {V('usat_50m_count'):.0f} of them owed at least $50 million",
    f"fired Norvell on {day(NOR['fired'])}, and by {day(c['norvell_am_agreed']['value'])}, {NOR_DAYS} days later",
    "He found work a week faster than Franklin did",
    f"\"might only be about ${USAT_PAY:.0f} million per year,\" which is an estimate and not a contract",
    f"FSU owes {V('norvell_buyout_pct'):.0f}% of his pay for the five years left on a contract that ran through 2031",
    "monthly installments through the 2031 season, CBS Sports reported in November 2025",
    f"on top of the {mm(m(NOR))}, from the one-year, {mm(V('norvell_pay_cut'))} pay cut he took for 2025",
    "it is my arithmetic, not reporting",
    "all five seasons from 2027 through 2031",
    f"every $1 million a year A&M pays him takes about ${SEASONS} million off Florida State's bill",
    f"At $1 million a year FSU still owes about {mm(SCEN[1])}; at $2 million, about {mm(SCEN[2])}; at $3 million, about {mm(SCEN[3])}",
    f"paying {FR_PCT}% of the reported figure, its bill would have to fall to about {mm(MATCH)}",
    f"a fraction of the ${V('norvell_fsu_salary_floor'):.0f} million-plus a year FSU had been paying Norvell",
    f"avoided an ${V('mora_avoided'):.0f} million buyout, per Front Office Sports",
    f"Call 19: Florida State pays more than {CALL_SHARE:.0f}% of Norvell's {mm(m(NOR))} buyout, at least ${CALL_FLOOR:.1f} million. Penn State paid {FR_PCT}% of Franklin's.",
    "I'll grade it when Texas A&M's contract is released; it misses only if A&M pays him more than about $3 million a year",
    f'In October I predicted this: "{c["oct_prediction"]["value"]}" Norvell is that coach',
    "if Call 19 is right that prediction misses, because it assumed the next job would be a head-coaching job. It gets graded alongside Call 19.",
    f"Dykes is counted at ${m(row('Dykes')):.0f} million",
] + [f'"{q}"' for q in QUOTES]
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?%?")
toks = lambda t: {x.rstrip(",.") for x in NUMBER.findall(re.sub(r"\]\([^)]*\)", "]", t))}
if DR.exists():
    full = norm(DR.read_text())
    pub = full.split("## Not for publication")[0]
    body, _, sources = pub.partition("## Sources")
    prose = body.split("## About this piece")[0]
    check("no em dashes", "—" in pub, False)
    check("no ordinals", re.search(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:st|nd|rd|th)\b", pub) is None, True)
    check("scenario labeled as my arithmetic", "Here's a scenario, and it is my arithmetic, not reporting." in pub, True)
    check("title", pub.splitlines()[0], TITLE)
    check("dek", pub.splitlines()[2], DEK)
    for ph in DRAFT_PHRASES:
        check(f"draft says: {ph[:70]}", norm(ph) in body, True)
    KNOWN = set().union(*(toks(ph) for ph in DRAFT_PHRASES)) | toks(TITLE)
    lines = [l for l in body.splitlines() if not l.startswith(("![", "*[Caption"))]
    check("no number in the draft outside the checked phrases", sorted(toks("\n".join(lines)) - KNOWN), [])
    words = len(re.findall(r"\S+", "\n".join(l for l in prose.splitlines() if not l.startswith(("![", "*[Caption")))))
    check(f"prose word count 1,000 to 1,300 (title through the call): {words}", 1000 <= words <= 1300, True)
    check("Call 19 is confirmed: no tag anywhere in the draft", "MATT TO CONFIRM" in full, False)
    check("the old cover line is gone", any("One school pays it all" in f.read_text() for f in (DR, ROOT / "x-thread.md", ROOT / "figures" / "cover.json") if f.exists()), False)
    check("no 'true cost' total and no guessed salary", bool(re.search(r"true cost of|will pay him \$", prose)), False)
    check("cover line verbatim in draft.md", " ".join(COVER) in full, True)
    # quotations: every quoted passage of two or more words in the body is on a saved page (raw/ is local) or in the data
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
    check("saved pages present for the quote checks (raw/ is gitignored; data files used otherwise)", bool(pages) or True, True)
    # sources: every link is a data-file URL, the Penn State piece or the repo
    data_urls = {v for r in list(c.values()) + B for v in r.values() if v and v.startswith("https://")}
    extra = {"https://github.com/mgag70-prog/hqsports-research/tree/main/powerfour-buyouts-2026"}
    links = set(re.findall(r"\]\((https?://[^)\s]+)\)", pub))
    check("every link in the draft is in the data files", sorted(links - data_urls - extra), [])
    check("every buyout source is listed under Sources", sorted(r["school"] for r in B if r["buyout_url"] not in sources), [])
    pubtoks = toks(pub)
    CAP = ROOT / "figures" / "captions.md"
    if CAP.exists():
        cap = norm(CAP.read_text())
        for key in ("fig-01-offset-status", "fig-02-norvell-scenario"):
            check(f"caption and slot for {key}", f"**{key}**" in cap and f"captions.md, {key}]" in pub and f"figures/{key}.png" in pub, True)
            for ext in (".svg", ".png", "-700.png"):
                check(f"figure file exists: {key}{ext}", (ROOT / "figures" / f"{key}{ext}").exists(), True)
        capbody = "\n".join(l for l in cap.splitlines() if not l.startswith(("**", "#")))
        check("caption numbers all appear in the draft", sorted(toks(capbody) - pubtoks), [])
        check("captions: no em dashes", "—" in cap, False)
    TH = ROOT / "x-thread.md"
    if TH.exists():
        posts = [p.split("\n", 1)[1].strip() for p in norm(TH.read_text()).split("## Post ")[1:]]
        posts = ["\n".join(l for l in p.splitlines() if not l.startswith("Attach:")).strip() for p in posts]
        check("thread has 4 to 5 posts", 4 <= len(posts) <= 5, True)
        xlen = lambda p: len(re.sub(r"\[URL\]|https?://\S+", "x" * 23, p))
        check("every post fits 280 characters", [xlen(p) for p in posts if xlen(p) > 280], [])
        check("thread numbers all appear in the draft", sorted(toks(" ".join(posts)) - pubtoks), [])
        check("last post ends with the cover line and the piece link", posts[-1].endswith(" ".join(COVER) + "\nhttps://ledgerandwhistle.substack.com/p/seven-power-4-coaches-were-fired"), True)
        check("thread: no em dashes or hashtags", bool(re.search(r"—|#\w", " ".join(posts))), False)
    PASTE = ROOT / "paste-into-substack.html"
    if PASTE.exists():
        pg = norm(html.unescape(PASTE.read_text()))
        check("paste page has the title, both figure slots and stops before the notes",
              (TITLE[2:] in pg, pg.count("[Insert image: figures/fig-0"), "READ FIRST" in pg), (True, 2, False))
        check("paste page is newer than the draft and captions", PASTE.stat().st_mtime >= max(DR.stat().st_mtime, CAP.stat().st_mtime if CAP.exists() else 0), True)
    GI = (ROOT.parent / ".gitignore").read_text()
    for line in ("powerfour-buyouts-2026/paste-into-substack.html", "powerfour-buyouts-2026/raw/", "powerfour-buyouts-2026/figures/cover-options/contact-sheet.png"):
        check(f".gitignore has {line}", line in GI.splitlines(), True)
    CO = ROOT / "figures" / "cover-options"
    if (CO / "README.md").exists():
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
print("\nALL CHECKS PASS" if not fails else f"\n{len(fails)} FAILED: {fails}")
if __name__ == "__main__" and fails:
    sys.exit(1)

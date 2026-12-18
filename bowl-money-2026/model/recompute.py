#!/usr/bin/env python3
"""Friday piece, Dec 18, 2026: Alabama passed on an $8.2M bowl. What it gave up, and why bowl 'losses' mostly
measure the travel allowance, not the bowl. Every number in draft.md comes from here."""
import csv, html, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
fails = []
def check(name, got, want, tol=0.005):
    ok = (abs(got - want) <= tol) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    print(("ok   " if ok else "FAIL ") + f"{name}: {got} (want {want})")
    if not ok: fails.append(name)
c = {r["key"]: r for r in csv.DictReader(open(ROOT / "data" / "context.csv"))}
V = lambda k: float(c[k]["value"])
CIT, GAS, K6, K2 = V("citrus_payout"), V("gasparilla_payout"), V("sec_keep_over6"), V("sec_keep_under2")

# --- Alabama: what the choice cost the school ---
check("payout gap Citrus vs Gasparilla $M", round(CIT - GAS, 3), 7.075)
check("... rounds to about $7.1M", round(CIT - GAS, 1), 7.1)
check("Alabama keeps at Citrus vs Gasparilla, difference $M (AL.com's $1.9M)", round(K6 - K2, 1), V("alabama_gives_up"))
check("share of the payout gap Alabama itself gives up %", round(100 * (K6 - K2) / (CIT - GAS), 1), 26.9)
check("Citrus: share the school keeps %", round(100 * K6 / CIT, 1), 36.6)
check("Citrus: left for the conference pool $M", round(CIT - K6, 1), 5.2)
check("Gasparilla: share the school keeps %", round(100 * K2 / GAS, 1), 97.8)
check("Gasparilla: left for the pool $M", round(GAS - K2, 3), 0.025)
check("Citrus still pays the SEC: Oklahoma took the slot", "Oklahoma" in c["citrus_game"]["value"], True)
# 2023-24 retention for a $6M+ bowl vs now
check("SEC $6M+ retention rose from $2.05M to $3.0M ($M)", round(K6 - 2.05, 2), 0.95)

# --- Big Ten: the bowl team keeps a fixed share, everyone shares the rest ---
check("Wisconsin kept of a $6.4M ReliaQuest %", round(100 * V("b1g_reliaquest_keep") / V("b1g_reliaquest_payout"), 1), 34.8)
check("Wisconsin's projected bowl distribution exceeded what it kept from its own bowl $M", round(V("b1g_wisc_dist") - V("b1g_reliaquest_keep"), 2), 4.57)

# --- Action Network's five schools: what its formula measures ---
AN = {k: V("an_" + k) for k in ("lsu", "wyoming", "tennessee", "olemiss", "memphis")}
check("Action Network losses LSU, Wyoming, Tennessee, Ole Miss, Memphis $M", [round(AN[k], 2) for k in ("lsu", "wyoming", "tennessee", "olemiss", "memphis")], [-1.28, -1.23, -1.21, -0.45, -0.33])
check("LSU: 1.53 - (2.07 + 0.75) matches its -$1.28M within rounding", round(1.53 - (2.07 + 0.75), 2), -1.29)
check("Ole Miss: Category 19 alone covered its travel ($2.16M vs $2.07M); the coaching bonus made the loss", round(2.16 - 2.07, 2), 0.09)
check("Ole Miss loss is smaller than its $0.54M coaching bonus", abs(AN["olemiss"]) < 0.54, True)
check("Memphis loss is smaller than its $0.44M coaching bonus", abs(AN["memphis"]) < 0.44, True)
check("formula has no 13A term", "13" in c["an_method"]["value"], False)

# --- UConn 2011: the ticket guarantee ---
check("UConn sold % of its 17,500 Fiesta tickets", round(100 * 2771 / 17500, 1), 15.8)
check("UConn expenses over its stipend $M", round(4.3 - 2.5, 1), 1.8)

# --- parts of each Action Network figure (from the notes in context.csv), used by the draft and fig-02 ---
AN_NAMES = {"lsu": "LSU", "wyoming": "Wyoming", "tennessee": "Tennessee", "olemiss": "Ole Miss", "memphis": "Memphis"}
AN_PARTS = {}
for k in AN:
    m = re.search(r"revenue \$([\d.]+)M, expenses \$([\d.]+)M, coaching \$([\d.]+)M", c["an_" + k]["note"])
    check(f"Action Network parts parsed for {AN_NAMES[k]}", m is not None, True)
    AN_PARTS[k] = tuple(float(x) for x in m.groups())
for k, (rev, exp, bonus) in AN_PARTS.items():   # the page rounds each part to $0.01M, so allow $0.02M
    check(f"{AN_NAMES[k]}: revenue - expenses - bonus matches its reported loss within rounding", round(rev - exp - bonus, 2), round(AN[k], 2), tol=0.02)
check("LSU spent more than it took in before any bonus ($2.07M vs $1.53M)", AN_PARTS["lsu"][1] > AN_PARTS["lsu"][0], True)
check("Memphis: Category 19 covered its expenses ($0.65M vs $0.54M)", AN_PARTS["memphis"][0] > AN_PARTS["memphis"][1], True)
POOL_CIT, POOL_GAS = CIT - K6, GAS - K2

# --- draft, figures, thread, paste page, cover options ---
norm = lambda t: t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("\xa0", " ")
TITLE = f"# Alabama turned down an ${CIT} million bowl. It gave up about ${K6 - K2:.1f} million."
DEK = "*In the SEC, most of a bowl check goes to the conference. That's also why bowl teams look like they lose money.*"
COVER = [f"${CIT} million bowl.", f"${K6 - K2:.1f} million at stake."]
WEEK1 = c["week1_piece"]["url"]
GITHUB = "https://github.com/mgag70-prog/hqsports-research/tree/main/bowl-money-2026"
FIGS = ("fig-01-alabama-bowl-check", "fig-02-bowl-loss-parts")
loss = {k: f"${abs(AN[k]):.2f} million" for k in AN}
OM, ME = AN_PARTS["olemiss"], AN_PARTS["memphis"]
DRAFT_PHRASES = [
    "Alabama plays Cincinnati in the Gasparilla Bowl in Tampa today, Friday, December 18, when it could have waited for the Citrus Bowl in Orlando on January 2.",
    '"had first choice and chose Gasparilla,"', '"100% inaccurate."',
    f"The Citrus paid ${CIT} million and the Gasparilla ${GAS} million, according to Business of College Sports figures that AL.com cited on December 10. That's a gap of about ${CIT - GAS:.1f} million.",
    "from the games after the 2022 season", f"Alabama didn't give up ${CIT - GAS:.1f} million.",
    f"When a bowl pays more than $6 million, the school that played keeps ${K6:.0f} million plus a travel allowance; when it pays less than $2 million, the school keeps ${K2} million plus travel.",
    f"At the Citrus it would have kept ${K6:.0f} million, {100 * K6 / CIT:.1f}% of the check, and sent ${POOL_CIT:.1f} million to the pool. At the Gasparilla it keeps ${K2} million of ${GAS} million, or {100 * K2 / GAS:.1f}%, which leaves the pool about ${POOL_GAS * 1e6:,.0f}.",
    f"So the choice cost Alabama about ${K6 - K2:.1f} million, {100 * (K6 - K2) / (CIT - GAS):.1f}% of the gap between the two payouts. AL.com's Matt Stahl got to the same ${K6 - K2:.1f} million first.",
    "Oklahoma took the slot Alabama passed on and plays Wisconsin in Orlando on January 2",
    f"Under the 2023-24 bylaws a team in a bowl paying $6 million or more kept $2.05 million, and the remainder was split into 15 shares. It's ${K6:.0f} million now, ${K6 - 2.05:.2f} million more.",
    'For a bowl paying less than $6 million, the 2023-24 bylaws make the school "fully responsible for the contractually guaranteed ticket purchase number,"',
    "At $6 million and up, unused tickets come off the top",
    '"shall be divided equally among all universities," according to the conference handbook as the Wisconsin State Journal quoted it in 2023',
    f"Wisconsin kept ${V('b1g_reliaquest_keep')} million that season from a ReliaQuest Bowl that typically pays ${V('b1g_reliaquest_payout')} million. That's {100 * V('b1g_reliaquest_keep') / V('b1g_reliaquest_payout'):.1f}%. Its 2023-24 budget projected ${V('b1g_wisc_dist')} million in bowl money from the conference, ${V('b1g_wisc_dist') - V('b1g_reliaquest_keep'):.2f} million more than it kept from its own game.",
    "The Big Ten wrote that rule in 2022, after Rutgers filled in at the Gator Bowl following the 2021 season.",
    f"[week 1 of CFB Playoff Money]({WEEK1})",
    f"Its page lists five schools: LSU lost {loss['lsu']}, Wyoming {loss['wyoming']}, Tennessee {loss['tennessee']}, Ole Miss {loss['olemiss']} and Memphis {loss['memphis']}.",
    '"Every school analyzed posted a net loss," the page says, while the version Yahoo ran on December 7 covers 57 programs and says more than eight in 10 traditional bowl teams spent more than they brought in.',
    'It uses the NCAA\'s Category 19, which is "all amounts received related to participation in a post-season bowl game,"',
    'Category 13A, "conference distributions of revenue generated by a post-season bowl to conference members."',
    f"Ole Miss took in ${OM[0]:.2f} million and spent ${OM[1]:.2f} million, so the trip itself was covered with ${OM[0] - OM[1]:.2f} million to spare; the ${OM[2]:.2f} million in bonuses made the loss. Memphis's loss is also smaller than its bonuses, which came to ${ME[2]:.2f} million.",
    "I can't say what's inside any one school's Category 19.",
    "UConn was allotted 17,500 tickets for the 2011 Fiesta Bowl and sold 2,771. Its expenses reached $4.3 million against a $2.5 million stipend, and the AP wrote that it reportedly lost $1.8 million.",
    "But a number built from Category 19 leaves out the bowl money every member receives.",
    f"The earlier date cost Alabama about ${K6 - K2:.1f} million, if the payouts are still near their 2022 levels",
    f"The ${K6 - K2:.1f} million is the SEC's ${K6:.0f} million for a bowl paying more than $6 million minus its ${K2} million for a bowl paying less than $2 million",
    "The payouts are 2022-season figures", "the NCAA's 2019 reporting guide. The Big Ten numbers are from 2023.",
]
check("the data rows behind the quoted wording", all(x in norm(c[k]["value"] + c[k]["note"]) for k, x in (
    ("alabama_pick", "had first choice and chose Gasparilla"), ("alabama_pick", "100% inaccurate"), ("b1g_pool", "shall be divided equally among all universities"),
    ("ncaa_cat19", "all amounts received related to participation in a post-season bowl game"), ("ncaa_cat13a", "conference distributions of revenue generated by a post-season bowl to conference members"),
    ("an_method", "every school analyzed posted a net loss"), ("an_method", "more than eight in 10 traditional bowl teams spent more than they brought in"), ("an_method", "57 programs"),
    ("sec_tickets_rule", "contractually guaranteed ticket purchase"), ("sec_2023_tiers", "$6M and up keep $2,050,000"), ("sec_2023_tiers", "15 equal shares"),
    ("uconn_2011", "allotted 17,500 tickets, sold 2,771; expenses $4.3M against a $2.5M stipend; reportedly lost $1.8M"), ("b1g_pool", "rule added in 2022 after Rutgers' 2021 Gator Bowl"))), True)
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?%?")
toks = lambda t: {x.rstrip(",.") for x in NUMBER.findall(re.sub(r"\]\([^)]*\)", "]", t))}
ORD = r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:st|nd|rd|th)\b|\b\d+(?:st|nd|rd|th)\b"
DR = ROOT / "draft.md"
if DR.exists():
    full = norm(DR.read_text()); pub, _, notes = full.partition("## Not for publication")
    body, _, sources = pub.partition("## Sources"); prose = body.split("## About this piece")[0]; plines = pub.splitlines()
    check("no em dashes", "—" in pub, False)
    check("no ordinals", re.findall(ORD, pub), [])
    check("no '$1,234 million' dollar style and no '$8.2M' shorthand", re.search(r"\$\d,\d{3}(\.\d+)? million|\$[\d.]+M\b", pub) is None, True)
    check("title, dek, and no series label", (plines[0], plines[2]), (TITLE, DEK))
    for ph in DRAFT_PHRASES: check(f"draft says: {ph[:70]}", norm(ph) in body, True)
    KNOWN = set().union(*(toks(ph) for ph in DRAFT_PHRASES)) | toks(TITLE + DEK)
    lines = [l for l in body.splitlines() if not l.startswith(("![", "*[Caption"))]
    check("no number in the draft outside the checked phrases", sorted(toks("\n".join(lines)) - KNOWN), [])
    words = len(re.findall(r"\S+", "\n".join(l for l in prose.splitlines() if not l.startswith(("![", "*[Caption", "---")))))
    check(f"prose word count 900 to 1,200 (title through the last section): {words}", 900 <= words <= 1200, True)
    check("no Call and no confirm tag in this piece", bool(re.search(r"\bCall \d|MATT TO CONFIRM|What I expect", pub)), False)
    check("no attendance figures", bool(re.search(r"attendance|announced crowd|\bfans (?:attended|announced)", pub, re.I)), False)
    check("no SEC travel-allowance dollar figure", re.search(r"travel allowance of \$|allowance is \$", pub) is None, True)
    check("payouts are dated to 2022, not stated as this season's", "2022 season" in prose and re.search(r"(Citrus|Gasparilla)( Bowl)? pays \$", prose) is None, True)
    check("cover line verbatim in the notes", "Cover line (verbatim): " + " ".join(COVER) in notes, True)
    urls = {v for r in c.values() for v in list(r.values()) + [u.rstrip(".,;)") for u in re.findall(r"https://\S+", r["note"])] if v and v.startswith("https://")}
    links = re.findall(r"\]\((https?://[^)\s]+)\)", pub)
    check("every link in the draft is in the data files", sorted(set(links) - urls - {GITHUB}), [])
    check("week 1 linked once in the prose; week 2 not linked", (prose.count(WEEK1), "four-schools-host" in pub), (1, False))
    RAW = ROOT / "raw"
    if RAW.is_dir() and list(RAW.glob("*.txt")):   # saved pages are local only
        pages = norm(" ".join(re.sub(r"\s+", " ", f.read_text()) for f in sorted(RAW.glob("*.txt"))))
        for label, needle in [
            ("AL.com: first choice", "Alabama, as the SEC's top-ranked non-CFP team, had first choice and chose Gasparilla"),
            ("AL.com: Byrne", "the reports that we threatened to opt out are 100% inaccurate"),
            ("AL.com: NIL entity", "getting things done with earlier was the main goal of its Gasparilla Bowl request"),
            ("AL.com: payouts", "the Citrus Bowl paid out $8.2 million. The Gasparilla Bowl came in at $1.125 million"),
            ("AL.com: Gasparilla doesn't disclose", "we do not publicly disclose the Bowl's financial information, including team payouts"),
            ("AL.com: over $6 million", "For a bowl with a payout over $6 million, the school retains $3 million plus a travel allowance"),
            ("AL.com: under $2 million", "less than $2,000,000, the participating institution shall retain $1,100,000, plus a travel allowance"),
            ("AL.com: equal shares", "shall be divided into equal shares with one share to the Conference and one share to each member institution"),
            ("AL.com: $1.9 million", "Alabama could be giving up around $1.9 million if the bowls are still near their 2022 payouts"),
            ("AL.com: ticket rule quoted as current", "For bowl games providing receipts of less than $6 million, the participating institution shall be fully responsible for the contractually guaranteed ticket purchase number,\" the SEC's bylaws read"),
            ("SEC 2023-24: $2,050,000", "balance of $6,000,000 or more and all College Football Playoff games, the participating institution shall receive $2,050,000"),
            ("SEC 2023-24: unused tickets", "The cost of unused tickets up to the contractually guaranteed ticket purchase number shall be deducted prior to Conference distribution for all bowl games providing receipts of $6 million or more"),
            ("Wikipedia: Citrus matchup", "Citrus Bowl Camping World Stadium Orlando, Florida No. 14 Oklahoma Sooners (8-4) No. 25 Wisconsin Badgers"),
            ("Wikipedia: Gasparilla matchup", "Gasparilla Bowl Raymond James Stadium Tampa, Florida No. 13 Alabama Crimson Tide (9-3) Cincinnati Bearcats"),
            ("State Journal: Wisconsin's share", "Wisconsin gets to keep $2.225 million of the payout from the ReliaQuest Bowl"),
            ("State Journal: typical payout", "The game typically has a payout of $6.4 million"),
            ("State Journal: budget", "$6.795 million of that was slated to be from bowl revenue"),
            ("State Journal: handbook", '"shall be divided equally among all universities, subject to any new member financial integration plan," the Big Ten handbook reads'),
            ("State Journal: non-contract bowls", "Big Ten teams that play in non-contract bowls now get to keep the payout from the game but also are on the hook for all of their expenses"),
            ("NCAA: Category 19", "Input all amounts received related to participation in a post-season bowl game, including: • Expense reimbursements. • Ticket sales."),
            ("NCAA: Category 13A", "Conference distributions of revenue generated by a post-season bowl to conference members should be recorded in Category 13A"),
            ("Action Network: formula", "Bowl Profit/Loss = Category 19 revenue - (Category 41 expenses + Category 41A coaching compensation)"),
            ("Action Network: every school", "every school analyzed posted a net loss from its bowl trip"),
            ("Action Network: table", "LSU SEC $1.53M $2.07M $0.75M $218.5M -$1.28M Wyoming Mountain West $0.13M $1.09M $0.27M $53.7M -$1.23M Tennessee SEC $1.43M $2.10M $0.54M $231.8M -$1.21M Ole Miss SEC $2.16M $2.07M $0.54M $157.0M -$0.45M Memphis AAC $0.65M $0.54M $0.44M $64.3M -$0.33M"),
            ("Yahoo: 57 programs", "historical financial records for 57 programs"), ("Yahoo: eight in 10", "more than eight in 10 traditional bowl teams spent more than they brought in"),
            ("AP: UConn tickets", "UConn was allotted 17,500 tickets for the 2011 Fiesta but sold only 2,771"),
            ("AP: UConn expenses", "its bowl expenses ballooned to $4.3 million, far over its $2.5 million Big East stipend"), ("AP: UConn loss", "Connecticut reportedly lost $1.8 million"),
        ]: check(f"on the saved page: {label}", norm(needle).replace("–", "-") in pages.replace("–", "-"), True)
    CAPF = ROOT / "figures" / "captions.md"; pubtoks = toks(pub)
    check("captions.md exists", CAPF.exists(), True)
    if CAPF.exists():
        cap = norm(CAPF.read_text())
        for key in FIGS:
            check(f"caption and slot for {key}", f"**{key}**" in cap and f"captions.md, {key}]" in pub and f"figures/{key}.png" in pub, True)
            for ext in (".svg", ".png", "-700.png"): check(f"figure file exists: {key}{ext}", (ROOT / "figures" / f"{key}{ext}").exists(), True)
        capbody = "\n".join(l for l in cap.splitlines() if not l.startswith(("**", "#")))
        FIG_ONLY = {f"${x:.2f}" for p in AN_PARTS.values() for x in p} | {f"${POOL_GAS:.3f}", f"${K6:.1f}"}   # in the model, on the charts, not in the prose
        check("caption numbers all appear in the draft or the model", sorted(toks(capbody) - pubtoks - FIG_ONLY), [])
        check("captions: no em dashes or ordinals", "—" in cap or bool(re.search(ORD, cap)), False)
    XT = ROOT / "x-thread.md"
    check("x-thread.md exists", XT.exists(), True)
    if XT.exists():
        posts = [q.split("\n", 1)[1].strip() for q in norm(XT.read_text()).split("## Post ")[1:]]
        posts = ["\n".join(l for l in q.splitlines() if not l.startswith("Attach:")).strip() for q in posts]
        xlen = lambda q: len(re.sub(r"\[URL\]|https?://\S+", "x" * 23, q))
        check("thread has 4 to 5 posts", 4 <= len(posts) <= 5, True)
        check(f"every post fits 280 characters, links as 23: {[xlen(q) for q in posts]}", [xlen(q) for q in posts if xlen(q) > 280], [])
        check("thread numbers all appear in the draft (links excluded)", sorted(toks(re.sub(r"https?://\S+", "", " ".join(posts))) - pubtoks), [])
        check("last post ends with the cover line, then the live URL", posts[-1].endswith(" ".join(COVER) + "\nhttps://ledgerandwhistle.substack.com/p/alabama-turned-down-an-82-million"), True)
        check("thread: no em dashes, ordinals, hashtags, Call or attendance", bool(re.search(r"—|#\w|\bCall \d|attendance|" + ORD, " ".join(posts))), False)
    PASTE = ROOT / "paste-into-substack.html"
    check("paste page exists", PASTE.exists(), True)
    if PASTE.exists() and CAPF.exists():
        pg = norm(html.unescape(PASTE.read_text()))
        check("paste page has the title, both figure slots and stops before the notes", (TITLE[2:] in pg, pg.count("[Insert image: figures/fig-0"), "READ FIRST" in pg), (True, 2, False))
        check("paste page is newer than the draft and captions", PASTE.stat().st_mtime >= max(DR.stat().st_mtime, CAPF.stat().st_mtime), True)
    OPT = ROOT / "figures" / "cover-options"
    for letter in "ABC":
        for size in ("1200x630", "1080x1080"): check(f"cover option exists: option-{letter}-{size}.png", (OPT / f"option-{letter}-{size}.png").exists(), True)
    check("cover options: ranking and prompt record exist", (OPT / "README.md").exists() and (OPT / "prompts.md").exists(), True)
    if (OPT / "prompts.md").exists():
        check("cover options carry the cover line", "Cover line on every option: " + " ".join(COVER) in norm((OPT / "prompts.md").read_text()), True)
    CJ = ROOT / "figures" / "cover.json"
    check("cover.json exists", CJ.exists(), True)
    if CJ.exists():
        cfg = json.loads(CJ.read_text())
        check("installed cover: cover-options builder, option A, the cover line", (cfg["builder"], cfg["option"], cfg["headline"]), ("cover-options", "A", COVER))
        for size in ("1200x630", "1080x1080"):
            inst, opt = ROOT / "figures" / f"cover-fal-{size}.png", OPT / f"option-{cfg['option']}-{size}.png"
            check(f"installed cover-fal-{size}.png exists and is byte-identical to option {cfg['option']}", inst.exists() and opt.exists() and inst.read_bytes() == opt.read_bytes(), True)
        check("cover-prompt.md records the installed option's seed and request", all(str(cfg[k]) in (ROOT / "figures" / "cover-prompt.md").read_text() for k in ("seed", "request")), True)

print("\nALL CHECKS PASS" if not fails else f"\n{len(fails)} FAILED: {fails}")
if __name__ == "__main__" and fails: sys.exit(1)

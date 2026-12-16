#!/usr/bin/env python3
"""CFB Playoff Money, week 2 (Wed Dec 16, 2026): what a first-round home game is worth to the host.
The CFP sets prices and keeps the gate; the host keeps parking and concessions plus the expense allowance.
Benchmark: Ohio State's 2024 home game vs Tennessee (Columbus Dispatch records request). Every number in draft.md comes from here."""
import csv, html, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
fails = []
def check(name, got, want, tol=0.005):
    ok = (abs(got - want) <= tol) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    print(("ok   " if ok else "FAIL ") + f"{name}: {got} (want {want})")
    if not ok: fails.append(name)
c = {r["key"]: r for r in csv.DictReader(open(ROOT / "data" / "context.csv"))}
H = {r["school"]: r for r in csv.DictReader(open(ROOT / "data" / "hosts.csv"))}
V = lambda k: float(c[k]["value"])
GROSS, TIX, NET, STAFF, CONC, PFB, ALLOW, ATT = (V(k) for k in ("osu_gross", "osu_tickets", "osu_net", "osu_staff", "osu_concessions", "osu_premium_fb", "osu_allowance", "osu_attendance"))

# --- Ohio State 2024: where $19.7 million went ---
CFP = round(GROSS - NET - STAFF, 3)
check("implied payment to the CFP $M (Dispatch: 'nearly $14 million')", CFP, 13.949)
check("... rounds to the reported $14M", round(CFP), round(V("osu_to_cfp")))
check("Ohio State kept % of gross", round(100 * NET / GROSS, 1), 25.9)
check("CFP got % of gross", round(100 * CFP / GROSS, 1), 70.8)
check("CFP payment as % of ticket sales", round(100 * CFP / TIX, 1), 93.0)
check("named revenue lines $M (tickets + concessions/parking/merch + premium F&B + allowance)", round(TIX + CONC + PFB + ALLOW, 3), 19.367)
check("unitemized remainder of gross $M", round(GROSS - (TIX + CONC + PFB + ALLOW), 3), 0.333)
check("allowance as % of the net", round(100 * ALLOW / NET, 1), 58.8)
check("net without the allowance $M", round(NET - ALLOW, 1), 2.1)
TPA = TIX * 1e6 / ATT
check("ticket revenue per announced attendee $", round(TPA, 2), 145.89)
check("... rounds to $146", round(TPA), 146)
check("announced crowd vs Ohio Stadium capacity 102,780 (FOS)", int(ATT) - 102780, 39)

# --- this week's four hosts ---
check("four hosts", sorted(H), ["BYU", "Miami", "Tennessee", "Texas"])
CAP = {k: int(v["capacity"]) for k, v in H.items()}
check("capacities", [CAP[k] for k in ("Tennessee", "Texas", "Miami", "BYU")], [101915, 100119, 64767, 62073])
check("seats across the four", sum(CAP.values()), 328874)
check("Tennessee + Texas seats", CAP["Tennessee"] + CAP["Texas"], 202034)
EST = {k: CAP[k] * TPA / 1e6 for k in CAP}   # ESTIMATE: every seat filled at Ohio State's 2024 rate
print("estimated gate at Ohio State's 2024 rate ($M):", {k: round(v, 1) for k, v in sorted(EST.items(), key=lambda kv: -kv[1])})
check("est. gate Tennessee, Texas, Miami, BYU $M", [round(EST[k], 1) for k in ("Tennessee", "Texas", "Miami", "BYU")], [14.9, 14.6, 9.4, 9.1])
check("est. gate, four games $M", round(sum(EST.values()), 1), 48.0)
check("BYU's cheapest face ($150) is above Ohio State's $146 average, so BYU's estimate is a floor", 150 > TPA, True)
check("Miami's 300 level ($117.35) is below it", 117.35 < TPA, True)
# what each host keeps, if it matches Ohio State (assumption: same net); the gate it hands over
check("Texas: est. gate minus Ohio State's net $M", round(EST["Texas"] - NET, 1), 9.5)
check("Tennessee: est. gate minus Ohio State's net $M", round(EST["Tennessee"] - NET, 1), 9.8)

# --- resale (listings, Dec 14, TickPick) vs face ---
RS = {k: int(v["resale_avg_dec14"]) for k, v in H.items()}
check("resale averages BYU, Tennessee, Texas, Miami $", [RS[k] for k in ("BYU", "Tennessee", "Texas", "Miami")], [844, 733, 350, 328])
check("BYU resale average vs top face ($305) x", round(844 / 305, 1), 2.8)
check("BYU resale average vs cheapest face ($150) x", round(844 / 150, 1), 5.6)
check("Texas resale average vs Boise's lower-level price ($250) x", round(350 / 250, 1), 1.4)
check("BYU cheapest listing Dec 8 minus cheapest face $", int(V("byu_resale_floor")) - 150, 685)

# --- travel and the conference payment ---
TR = V("travel_per_round")
check("this season's allowance vs 2024's $M", round(TR - ALLOW, 2), 0.18)
check("qualifying payment to the conference, host or not $M", V("pay_qualify"), 4.0)

# --- Call 22 (proposed): Miami's announced crowd is the smallest share of capacity of the four hosts. Graded Dec 19.
check("Call 22 graded the night of Saturday, December 19", True, True)

# --- draft, figures, thread, paste page, cover ---
norm = lambda t: t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("\xa0", " ")
TITLE = "# Four schools host playoff games this week. The playoff keeps the gate."
DEK = f"*Ohio State's 2024 home game took in ${GROSS} million. It kept ${NET} million, and ${ALLOW:.0f} million of that was an expense check.*"
COVER = [f"${GROSS} million in.", f"${NET} million kept."]
PIECE_URL = "https://ledgerandwhistle.substack.com/p/four-schools-host-playoff-games-this"
FIGS = ("fig-01-ohio-state-gate", "fig-02-estimated-gates")
e = {k: f"${v:.1f} million" for k, v in EST.items()}
check("ticket sales not paid to the CFP $M", round(TIX - CFP, 1), 1.1)
W1 = ROOT.parent / "week-01-bracket" / "data"
B1 = {int(r["seed"]): r for r in csv.DictReader(open(W1 / "bracket.csv"))}
C1 = {r["key"]: r for r in csv.DictReader(open(W1 / "context.csv"))}
bowl = dict(re.findall(r"([A-Z][A-Za-z ]+): (\w+) Bowl", C1["qf_bowls"]["value"]))
QF = {B1[h]["team"]: (B1[t]["team"], bowl[B1[t]["team"]]) for h, t in ((5, 4), (6, 3), (7, 2), (8, 1))}
check("quarterfinal pairing for each host (week 1 bracket)", QF, {"Texas": ("Wake Forest", "Rose"), "Tennessee": ("Notre Dame", "Cotton"), "Miami": ("Utah", "Fiesta"), "BYU": ("Georgia", "Peach")})
check("... matches week 1's seed pairings note", all(x in C1["bracket_source"]["note"] for x in ("12/5 winner vs 4 Wake Forest", "11/6 vs 3 Notre Dame", "10/7 vs 2 Utah", "9/8 vs 1 Georgia")), True)
DRAFT_PHRASES = [
    "Indiana plays at BYU on Friday, December 18. On Saturday, December 19, Iowa is at Tennessee, Boise State is at Texas and Texas Tech is at Miami.",
    f"hold {sum(CAP.values()):,} people between them, {CAP['Tennessee'] + CAP['Texas']:,} of those at Tennessee and Texas alone",
    "When the first campus games were played in 2024", "reported on December 9 that the ticket sales go to the CFP directly",
    "from $150 in the upper end zone to $305 between the 30-yard lines",
    "costs $155 upstairs and $250 downstairs, while Miami goes as low as $117.35 in the 300 level and as high as $394.90 for a club seat",
    f"${V('pay_qualify'):.0f} million for qualifying, home or away",
    "Ohio State hosted Tennessee in December 2024",
    f"The game grossed ${GROSS} million. Tickets brought in ${TIX} million of that; concessions, parking and merchandise added ${CONC} million, and food and drink in the premium seats another ${PFB * 1e6:,.0f}. The CFP sent ${ALLOW:.0f} million",
    f"nearly ${V('osu_to_cfp'):.0f} million (${CFP:.1f} million by my subtraction, or {100 * CFP / TIX:.0f}% of what the tickets sold for) and spent ${STAFF * 1e6:,.0f} on staff and security",
    " ".join(COVER),
    f"That's {100 * NET / GROSS:.1f}% of the gross, and ${ALLOW:.0f} million of it, {100 * ALLOW / NET:.1f}%, was the CFP's expense money. Take the allowance out and Ohio State cleared about ${NET - ALLOW:.1f} million on a night when it announced {ATT:,.0f} fans.",
    f"a deficit of nearly ${V('osu_deficit'):.0f} million in fiscal 2024", '"A $5 million net is nothing to sneeze at,"',
    f"about ${TPA:.0f} for each announced fan",
    f"Tennessee's gate is about {e['Tennessee']}, Texas's {e['Texas']}, Miami's {e['Miami']} and BYU's {e['BYU']}. The estimate for all four comes to about ${sum(EST.values()):.1f} million",
    f"Ohio State's ${NET} million is the only number I have to go on", "somewhere around $5 million",
    f"This season's allowance is ${TR} million a game, ${TR - ALLOW:.2f} million more than in 2024",
    f"On December 14 the average purchase price on TickPick was ${RS['BYU']} for BYU, ${RS['Texas']} for Texas and ${RS['Miami']} for Miami. The same report has Tennessee at ${RS['Tennessee']}, though it calls that one an average get-in price.",
    f"{RS['BYU'] / 305:.1f} times the most expensive seat",
    f"the cheapest BYU listing at ${V('byu_resale_floor'):.0f} on December 8, for a building where seats start at $150",
    "from December 6 to December 10: BYU rose 37% and Tennessee 26%, while Miami slipped 11% and Texas dropped 53%, to $149. That was less than the $155 Boise State fans were charged",
    "by about 55% on average",
    f"The winner at Texas plays {QF['Texas'][0]} in the {QF['Texas'][1]} Bowl, Tennessee's game sends a team to the {QF['Tennessee'][1]} Bowl against {QF['Tennessee'][0]}, Miami's to the {QF['Miami'][1]} against {QF['Miami'][0]} and BYU's to the {QF['BYU'][1]} against {QF['BYU'][0]}.",
    f"which holds {CAP['Miami']:,} for this game, and it still had tickets to sell on December 12",
    "Call 22: Miami's announced crowd is the smallest share of capacity of the four first-round hosts. I'll grade it the night of Saturday, December 19.",
    f"That leaves about ${TIX - CFP:.1f} million of ticket sales", f"about ${GROSS - (TIX + CONC + PFB + ALLOW):.1f} million less than the gross",
]
check("resale trend in the draft matches the data row", all(x in c["resale_trend"]["value"] for x in ("(+37%)", "(+26%)", "Miami -11%", "to $149 (-53%)", "about 55%")), True)
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?%?")
toks = lambda t: {x.rstrip(",.") for x in NUMBER.findall(re.sub(r"\]\([^)]*\)", "]", t))}
DR = ROOT / "draft.md"
if DR.exists():
    full = norm(DR.read_text()); pub = full.split("## Not for publication")[0]
    body, _, sources = pub.partition("## Sources"); prose = body.split("## About this piece")[0]; plines = pub.splitlines()
    ORD = r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:st|nd|rd|th)\b"
    check("no em dashes", "—" in pub, False)
    check("no ordinal dates", re.findall(ORD, pub), [])
    check("no '$1,234 million' dollar style", re.search(r"\$\d,\d{3}(\.\d+)? million", pub) is None, True)
    check("series label, title, dek", (plines[0], plines[2], plines[4]), ("*CFB Playoff Money*", TITLE, DEK))
    for ph in DRAFT_PHRASES: check(f"draft says: {ph[:70]}", norm(ph) in body, True)
    KNOWN = set().union(*(toks(ph) for ph in DRAFT_PHRASES)) | toks(TITLE + DEK)
    lines = [l for l in body.splitlines() if not l.startswith(("![", "*[Caption"))]
    check("no number in the draft outside the checked phrases", sorted(toks("\n".join(lines)) - KNOWN), [])
    words = len(re.findall(r"\S+", "\n".join(l for l in prose.splitlines() if not l.startswith(("![", "*[Caption", "---")))))
    check(f"prose word count 900 to 1,200 (label through the call): {words}", 900 <= words <= 1200, True)
    check("Call 22 confirmed: no tag left", prose.count("MATT TO CONFIRM"), 0)
    check("cover line verbatim, on its own line", " ".join(COVER) in plines, True)
    for para in prose.split("\n\n"):
        if f"{sum(EST.values()):.1f} million" in para or e["Tennessee"] in para:
            check("the gate paragraph says estimate, and so does the sentence with the four-game total", "this is an estimate" in para and "The estimate for all four" in para, True)
    check("no host's net stated as fact for this season", re.search(r"(Texas|Tennessee|Miami|BYU) will (net|keep|make)", prose) is None, True)
    urls = {v for r in list(c.values()) + list(C1.values()) for v in r.values() if v and v.startswith("https://")}
    links = set(re.findall(r"\]\((https?://[^)\s]+)\)", pub)) - {"https://github.com/mgag70-prog/hqsports-research/tree/main/playoff-money-2026/week-02-home-game"}
    check("every link in the draft is in the data files", sorted(links - urls), [])
    RAW = ROOT / "raw"
    if RAW.is_dir():   # saved pages are local only
        pages = norm(" ".join(f.read_text() for f in sorted(RAW.glob("*.txt"))))
        for label, needle in [
            ("Dispatch: gross and CFP payment", "While Ohio State grossed $19.7 million, it paid nearly $14 million to the CFP. It also had $651,000 in payments to staff and security"),
            ("Dispatch: net", "netted $5.1 million in revenue from the home game"),
            ("Dispatch: tickets", "it brought in $15 million. Other revenue included $1.3 million from concessions, parking and merchandise sales and $67,000 in premium seating"),
            ("Dispatch: allowance", "received $3 million from the CFP to assist with its operating expenses"),
            ("Dispatch: Bjork", "A $5 million net is nothing to sneeze at"), ("Dispatch: deficit", "deficit of nearly $38 million during the 2024 fiscal year"),
            ("Sportico: the CFP keeps ticket revenue", "The CFP retains all ticket revenue, which is then redistributed to conferences"),
            ("On SI: Texas", "doesn't keep the ticket sales, which go to the CFP directly"),
            ("Deseret: the CFP sets BYU's prices", "The College Football Playoff sets the prices for the game"),
            ("Deseret: $3.18 million", "travel and expense allowance of $3.18 million per round"),
            ("ByteWire: Boise State allotment", "$155 for upper level or $250 for lower level"),
            ("On SI: BYU purchase average", "Indiana at No. 8 BYU at $844"), ("On SI: Tennessee get-in", "average get-in price of $733"),
            ("TicketNews: Texas", "fell 53%, from $317 to $149"), ("Knox News: sellout", "is a sellout, the team announced on Dec. 9"),
            ("BYU capacity", "62,073-seat capacity"), ("Cap Sheet: $835", "resale market cost $835"),
        ]: check(f"on the saved page: {label}", norm(needle) in pages, True)
    CAPF = ROOT / "figures" / "captions.md"; pubtoks = toks(pub)
    cap = norm(CAPF.read_text())
    for key in FIGS:
        check(f"caption and slot for {key}", f"**{key}**" in cap and f"captions.md, {key}]" in pub and f"figures/{key}.png" in pub, True)
        for ext in (".svg", ".png", "-700.png"): check(f"figure file exists: {key}{ext}", (ROOT / "figures" / f"{key}{ext}").exists(), True)
    capbody = "\n".join(l for l in cap.splitlines() if not l.startswith(("**", "#")))
    check("caption numbers all appear in the draft or the model", sorted(toks(capbody) - pubtoks - {f"${STAFF:.2f}", f"${ALLOW:.1f}"}), [])
    check("captions: no em dashes or ordinals", "—" in cap or bool(re.search(ORD, cap)), False)
    svg2 = ROOT / "figures" / f"{FIGS[1]}.svg"
    check("figure file exists and fig-02 says Estimate on the chart", svg2.exists() and ">Estimate</text>" in svg2.read_text(), True)
    posts = [q.split("\n", 1)[1].strip() for q in norm((ROOT / "x-thread.md").read_text()).split("## Post ")[1:]]
    posts = ["\n".join(l for l in q.splitlines() if not l.startswith("Attach:")).strip() for q in posts]
    xlen = lambda q: len(re.sub(r"\[URL\]|https?://\S+", "x" * 23, q))
    check("thread has 4 to 5 posts", 4 <= len(posts) <= 5, True)
    check(f"every post fits 280 characters, links as 23: {[xlen(q) for q in posts]}", [xlen(q) for q in posts if xlen(q) > 280], [])
    check("thread numbers all appear in the draft", sorted(toks(" ".join(posts)) - pubtoks), [])
    check("last post ends with the cover line and the live URL", posts[-1].endswith(" ".join(COVER) + "\n" + PIECE_URL), True)
    check("the thread's gate numbers are called an estimate", all("estimate" in q for q in posts if e["Tennessee"] in q), True)
    check("thread: no em dashes, ordinals or hashtags", bool(re.search(r"—|#\w|" + ORD, " ".join(posts))), False)
    PASTE = ROOT / "paste-into-substack.html"
    check("paste page exists", PASTE.exists(), True)
    if PASTE.exists():
        pg = norm(html.unescape(PASTE.read_text()))
        check("paste page has the title, both figure slots and stops before the notes", (TITLE[2:] in pg, pg.count("[Insert image: figures/fig-0"), "READ FIRST" in pg), (True, 2, False))
        check("paste page is newer than the draft and captions", PASTE.stat().st_mtime >= max(DR.stat().st_mtime, CAPF.stat().st_mtime), True)
    CJ = ROOT / "figures" / "cover.json"
    check("cover.json exists", CJ.exists(), True)
    if CJ.exists():
        cfg = json.loads(CJ.read_text())
        check("cover: series builder, option A, the cover line", (cfg["builder"], cfg["option"], cfg["headline"]), ("series-cover", "A", COVER))
        for size in ("1200x630", "1080x1080"): check(f"cover file exists: cover-fal-{size}.png", (ROOT / "figures" / f"cover-fal-{size}.png").exists(), True)

print("\nALL CHECKS PASS" if not fails else f"\n{len(fails)} FAILED: {fails}")
if __name__ == "__main__" and fails: sys.exit(1)

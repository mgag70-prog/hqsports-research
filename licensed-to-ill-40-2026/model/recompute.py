#!/usr/bin/env python3
"""licensed-to-ill-40-2026 (Off the Field): Licensed to Ill went platinum in 79 days and took 28 more years to reach
diamond; the band left Def Jam over money in 1989, and Def Jam still sells the record 40 years on.
Certifications are RIAA units (shipments) at the time; streams didn't count toward album awards until Feb 1 2016.
Asserts data now; draft/caption/thread checks run once those files exist."""
import csv, pathlib, re
from datetime import date
ROOT = pathlib.Path(__file__).resolve().parents[1]
fails = []
def check(name, got, want, tol=0.005):
    ok = (abs(got - want) <= tol) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    print(("ok   " if ok else "FAIL ") + f"{name}: {got} (want {want})")
    if not ok: fails.append(name)
c = {r["key"]: r for r in csv.DictReader(open(ROOT / "data" / "context.csv"))}
D = lambda k: date.fromisoformat(c[k]["value"]); V = lambda k: float(c[k]["value"])
REL, PLAT, NO1, DIA, RULE, RE = D("release_date"), D("platinum_date"), D("no1_date"), D("diamond_date"), D("riaa_streams_rule"), D("reissue_date")
check("release day", REL.strftime("%A"), "Saturday")
P_DAYS = (PLAT - REL).days; check("release to platinum, days", P_DAYS, 79, 0)
check("'just over three months' is close enough to 79 days? (2.6 months; prefer 79 days)", round(P_DAYS / 30.44, 1), 2.6)
N_DAYS = (NO1 - REL).days; check("release to No. 1, days", N_DAYS, 112, 0)
D_DAYS = (DIA - REL).days; check("release to diamond, days", D_DAYS, 10336, 0)
D_YRS = round(D_DAYS / 365.25, 1); check("release to diamond, years", D_YRS, 28.3)
TAIL = (DIA - PLAT).days; check("platinum to diamond, days", TAIL, 10257, 0)
TAIL_YRS = round(TAIL / 365.25, 1); check("platinum to diamond, years", TAIL_YRS, 28.1)
LATE = V("diamond_units") - V("platinum_units"); check("units added after platinum (M)", LATE, 9.0)
FIRST_RATE = round(1_000_000 / P_DAYS); check("first million: units per day", FIRST_RATE, 12658, 0)
TAIL_RATE = round(LATE * 1_000_000 / TAIL); check("next nine million: units per day", TAIL_RATE, 877, 0)
check("first-million pace vs later pace (x)", round(FIRST_RATE / TAIL_RATE, 1), 14.4)
TAIL_YR = round(LATE * 1_000_000 / (TAIL / 365.25) / 1000); check("later pace, thousand units per year", TAIL_YR, 320, 0)
check("headline '29 years' overstates: actual whole years", (DIA.year - REL.year) - ((DIA.month, DIA.day) < (REL.month, REL.day)), 28, 0)
GAP = (RULE - DIA).days; check("diamond came before streams counted, days", GAP, 334, 0)
check("... about 11 months", round(GAP / 30.44), 11, 0)
check("40th anniversary was Nov 15 2026", date(2026, 11, 15).toordinal() - REL.replace(year=2026).toordinal(), 0, 0)
check("reissue is a Thursday", RE.strftime("%A"), "Thursday")
check("reissue comes 40 years after release, plus months", (RE - REL.replace(year=2026)).days, 123, 0)
check("Paul's Boutique year", int(V("pauls_boutique_year")), 1989, 0)
check("CBS deal $", V("cbs_deal"), 600000, 0)
check("diamond rank", int(V("diamond_hiphop_rank")), 8, 0)
check("earlier diamond albums listed", len(c["diamond_hiphop_rank"]["note"].split(": ")[1].split(", ")), 7, 0)
check("Nov 28 2026 is a Saturday", date(2026, 11, 28).strftime("%A"), "Saturday")

DR = ROOT / "draft.md"
if DR.exists():
    print("\n-- draft --")
    pub = DR.read_text().split("## Not for publication")[0]
    thread = (ROOT / "x-thread.md").read_text() if (ROOT / "x-thread.md").exists() else ""
    for p in ["79 days", "March 7, 1987", "March 4, 2015", "February 1, 2016", "March 18, 2027", "$600,000", "eighth"]:
        check(f"draft carries '{p}'", p in pub, True)
    check("doesn't repeat the '29 years' headline as fact", re.search(r"\b29 years\b", pub.replace("29 Years Later", "")) is None, True)
    check("no em dashes", "—" in pub + thread, False)
    check("no ordinals in dates", re.search(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:st|nd|rd|th)\b", pub + thread) is None, True)
    # quotes are paired first, then filtered by length; matching 40+ characters directly also caught the prose between two short quotes
    quotes = [q for q in re.findall(r'"([^"]+)"', pub) if len(q) >= 40]
    check("long quotes are only from context.csv sources (no lyrics)", all(any(q[:30] in r["value"] or q[:30] in r["note"] for r in c.values()) for q in quotes), True)
    if thread:
        for i, post in enumerate(re.split(r"\n## Post \d+\n", thread)[1:], 1):
            n = len(re.sub(r"https?://\S+|\[URL\]", "x" * 23, post.strip())); check(f"thread post {i} under 280 ({n})", n <= 280, True)
    # ---------- draft-specific checks (added with the draft, November 28) ----------
    print("\n-- draft-specific --")
    import html as _html
    draft = DR.read_text()
    norm = lambda s: re.sub(r"\s+", " ", s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"'))
    strip_links = lambda s: re.sub(r"\]\([^)]*\)", "]", s)
    outline = (ROOT / "outline.md").read_text()
    H1 = "Licensed to Ill went platinum in 79 days. The next nine million took 28 years."
    LABEL = "*Off the Field*"   # series label, the italic line above the H1 (added November 28)
    check("series label, then the H1", (draft.splitlines()[0], draft.splitlines()[2], f"- H1: {H1}" in outline), (LABEL, "# " + H1, True))
    dek = draft.splitlines()[4].strip("*")
    check("dek is the outline's and under 150 characters", (dek in outline, len(dek) < 150), (True, True))
    COVER = "79 days. Then 28 years."
    check("cover line stands on its own line", f"\n\n{COVER}\n\n" in pub, True)
    check("cover line figures are the model's", COVER, f"{P_DAYS} days. Then {int(TAIL_YRS)} years.")
    for h in ("## About this piece", "## Sources", "## Not for publication"):
        check(f"house layout: '{h}'", h in draft, True)
    check("layout order", pub.index("## Who owns it") < pub.index("## About this piece") < pub.index("## Sources"), True)
    body = pub.split("## About this piece")[0]
    WORDS = len(strip_links(body).split())
    check(f"body is 700 to 900 words ({WORDS})", 700 <= WORDS <= 900, True)
    SINCE = (date(2026, 11, 28) - date(2026, 11, 15)).days
    check("'two weeks ago': days from the anniversary to November 28", SINCE, 14, 1)
    MONTHS_PAST_28 = round((DIA - REL.replace(year=REL.year + 28)).days / 30.44, 1)
    check("'28 years and about three and a half months': months past the 28th anniversary", MONTHS_PAST_28, 3.5, 0.15)
    # release years of the seven earlier diamond albums: no linked source; the draft says only that all came out after it
    OTHER_YEARS = {"Please Hammer, Don't Hurt 'Em": 1990, "All Eyez on Me": 1996, "Life After Death": 1997, "2Pac Greatest Hits": 1998,
                   "The Marshall Mathers LP": 2000, "The Eminem Show": 2002, "Speakerboxxx/The Love Below": 2003}
    check("the other seven diamond albums: count, earliest year, all after 1986", (len(OTHER_YEARS), min(OTHER_YEARS.values()), all(y > REL.year for y in OTHER_YEARS.values())), (7, 1990, True))
    check("each album the draft names is in the IBTimes row's list", all(n.replace(",", "") in c["diamond_hiphop_rank"]["note"].replace(",", "") for n in ("Please Hammer, Don't Hurt 'Em", "Life After Death", "The Marshall Mathers LP")), True)
    SHARE = V("diamond_units") / V("band_total_sales")
    check("'roughly a quarter': 10 million over Yahoo's 40 million", SHARE, 0.25)
    check("'from 1990 on' is cut", "1990" in pub, False)
    check("the streams rule cites Engadget, not the RIAA page", ("engadget.com" in c["riaa_streams_rule"]["url"], "riaa.com" in pub), (True, False))
    check("1,500 streams, 180-gram, 2-LP, quarter-inch and Chuck D are in the data notes",
          ("1,500 on-demand audio or video streams = 1 album" in c["riaa_streams_rule"]["note"], all(x in c["reissue_date"]["note"] for x in ("180-gram", "2-LP", "1/4-inch", "Chuck D", "Sterling Sound", "price not announced"))), (True, True))
    PHRASES = [
        "Saturday, November 15, 1986, on Def Jam, with Columbia distributing it and Rick Rubin producing alongside the band",
        "It turned 40 two weeks ago.", "The Daily Show and the SmartLess podcast for November 16",
        f"platinum on February 2, 1987, which is {P_DAYS} days after release",
        f'"took just over three months"; the dates say {P_DAYS} days',
        f"On March 7, 1987, {N_DAYS} days in, it reached No. 1 on the Billboard 200, the first rap album to get there",
        "the second rap album to go platinum", '"one of Columbia\'s fastest-selling debut albums."',
        f"A million units in {P_DAYS} days works out to about {FIRST_RATE:,} a day.",
        f"diamond, for {int(V('diamond_units'))} million units", "in the RIAA's database as of March 4, 2015",
        "The headlines rounded that up to 29; count the dates and it's 28 years and about three and a half months after release.",
        f"Platinum to diamond took {TAIL:,} days.",
        f"Nine million units across that stretch is about {TAIL_RATE} a day, or about {TAIL_YR},000 a year, so the launch ran at {round(FIRST_RATE / TAIL_RATE, 1)} times the pace",
        "It was the eighth hip-hop album to reach diamond, IBTimes reported.", "The other seven all came out after it: Please Hammer",
        f"on February 1, 2016, at 1,500 on-demand streams per album, and that was {GAP} days, about {round(GAP / 30.44)} months, after the diamond",
        f"Every one of the {int(V('diamond_units'))} million was a shipped album.",
        f"career total at over {int(V('band_total_sales'))} million, so this one record is roughly a quarter of it",
        f"gave it a ${int(V('cbs_deal')):,} distribution deal, as a company history of Simmons's Rush Communications puts it",
        'Simmons says the group "owed an album," that Def Jam held on to royalties, and that the Beasties left for Capitol with a "huge advance."',
        '"a little problem getting some royalties and record payments,"', "agreeing not to chase money they were owed",
        'told Spin\'s 1998 oral history', 'By the standards of 1998, he said, Capitol\'s was "the cheapest deal ever."',
        "I can't referee it from here.", f"Capitol put out Paul's Boutique in {int(V('pauls_boutique_year'))}.",
        f"On {RE.strftime('%A')}, March 18, 2027, Def Jam Recordings and UMe",
        f"a two-LP, 180-gram reissue: the original {int(V('reissue_tracks'))} tracks, cut at Sterling Sound by Joe Nino-Hernes",
        "from a high-resolution transfer of the 1986 quarter-inch master, with liner notes by Chuck D and an etching on the fourth side",
        '"allowed me to minimize handling of the tapes that have become fragile with time."', "Nobody has announced a price.",
        f"Forty years and {int(V('diamond_units'))} million units later, the 2027 vinyl is a Def Jam product.",
        "isn't public, so I didn't estimate it",
    ]
    flat = norm(pub)
    for p in PHRASES:
        check(f"draft says: {p[:70]}", norm(p) in flat, True)

    # every figure above "About this piece" is one the phrases above account for
    DATED = (r"(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:, \d{4})?"
             r"|\b(?:1986|1987|1989|1998|2015|2016|2026|2027)\b|fig-01")
    FIG = r"\$\d[\d,.]*\d|\d[\d,]*(?:\.\d+)?"
    found = set(re.findall(FIG, re.sub(DATED, " ", strip_links(norm(body)))))
    known = set(re.findall(FIG, re.sub(DATED, " ", norm(" ".join(PHRASES + [H1, COVER, "The first million: 79 days", "The next nine million: 28 years"])))))
    check("no figure in the body outside the checked phrases", sorted(found - known), [])

    # the outline's do-nots
    low = pub.lower()
    check("no cover-art description, no logo talk, no streaming-revenue estimate",
          [w for w in ("airplane", " jet", "plane ", "tail fin", "logo", "per stream", "$0.0") if w in low], [])
    check("no personal facts: nothing in the first person about owning, buying, seeing or growing up with the record",
          [w for w in ("i bought", "i owned", "my copy", "i saw ", "i grew up", "i was in", "season tickets", "when i was") if w in low], [])
    check("no [MATT TO CONFIRM] tags", "[MATT TO CONFIRM]" in pub, False)

    # quotes: verbatim in the pages that could be saved (raw/ is local only), otherwise verbatim in data/context.csv
    data_text = norm(" ".join(r["value"] + " " + r["note"] for r in c.values()))
    SAVED = {"took just over three months": "ibtimes", "a little problem getting some royalties and record payments": "spin-oral",
             "the cheapest deal ever": "spin-oral", "allowed me to minimize handling of the tapes that have become fragile with time": "hhd"}
    DATA_ONLY = ["one of Columbia's fastest-selling debut albums", "owed an album", "huge advance"]   # AOL and HITS returned 404 on November 28
    body_quotes = [q.rstrip(".,") for q in re.findall(r'"([^"]+)"', norm(body))]
    check("every quote in the body is one of the seven accounted for", sorted(set(body_quotes) - set(SAVED) - set(DATA_ONLY)), [])
    for q in body_quotes:
        check(f"quote is in data/context.csv: {q[:50]}", q in data_text, True)
    for q, name in SAVED.items():
        f = ROOT / "raw" / f"{name}.html"
        if f.exists():
            page = norm(_html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", f.read_text(errors="ignore"), flags=re.S))))
            check(f"quote is in the saved {name} page: {q[:50]}", q in page, True)

    ENG = ROOT / "raw" / "engadget.html"
    if ENG.exists():
        check("the saved Engadget page carries the 1,500-stream rule", "1,500 on-demand audio or video song streams will equal 10 track sales or 1 album sale" in norm(_html.unescape(re.sub(r"<[^>]+>", " ", ENG.read_text(errors="ignore")))), True)

    # sources: every link is one the data file carries, or the repo link
    urls = {r["url"] for r in c.values() if r["url"].startswith("http")}
    src = pub.split("## Sources")[1]
    links = re.findall(r"\]\((https?://[^)\s]+)\)", pub)
    check("every link is in data/context.csv (or the repo link)", [u for u in links if u not in urls and not u.startswith("https://github.com/mgag70-prog/hqsports-research/")], [])
    check("every source url in data/context.csv is listed", sorted(urls - set(links)), [])
    check("Sources is a bulleted list of linked titles", all(l.startswith("- ") and "](" in l for l in src.strip().splitlines() if l.strip() and l.strip() != "---"), True)
    print("body words above 'About this piece':", WORDS)

    KEY = "fig-01-units-per-day"
    num = lambda s: set(re.findall(r"\$\d[\d,.]*\d|\d[\d,]*\d(?:\.\d+)?", re.sub(r"fig-01", " ", s)))
    CAPF = ROOT / "figures" / "captions.md"
    if CAPF.exists():
        cap = norm(CAPF.read_text().split(f"**{KEY}**")[-1])
        check("caption names fig-01 and the draft has its slot", (f"**{KEY}**" in CAPF.read_text(), f"captions.md, {KEY}]" in draft, f"figures/{KEY}.png" in draft), (True, True, True))
        check("caption figures are verbatim in the draft", sorted(x for x in num(cap) if x not in flat), [])
        check("caption says what the units are", ("shipped units" in cap, "February 1, 2016" in cap, "not daily sales" in cap), (True, True, True))
        for f in (f"{KEY}.svg", f"{KEY}.png", f"{KEY}-700.png"):
            check(f"figures/{f} exists", (ROOT / "figures" / f).exists(), True)
    P = ROOT / "paste-into-substack.html"
    if P.exists():
        page = P.read_text()
        check("paste page: stops above 'Not for publication', has the figure slot, the cover line and live links",
              ("Not for publication" in page, f"[Insert image: figures/{KEY}.png]" in page, COVER in page, page.count("<a href=") == len(links)), (False, True, True, True))
        check("paste page: the series label is an italic line above the title", "<body><p><em>Off the Field</em></p>\n<h1>" in page, True)
    CJ = ROOT / "figures" / "cover.json"
    if CJ.exists():
        import json as _json
        cj = _json.loads(CJ.read_text())
        check("installed cover: headline is the cover line, wordmark names the series, both files exist",
              (" ".join(cj["headline"]), cj.get("wordmark"), all((ROOT / "figures" / f).exists() for f in ("cover-fal-1200x630.png", "cover-fal-1080x1080.png"))),
              (COVER, "LEDGER & WHISTLE · OFF THE FIELD", True))
    if thread:
        posts = [p.strip() for p in re.split(r"\n## Post \d+\n", thread)[1:]]
        check("thread has 3 to 4 posts", 3 <= len(posts) <= 4, True)
        for i, post in enumerate(posts, 1):
            text = re.sub(r"^Attach: .*\n+", "", post)
            check(f"thread post {i} figures are verbatim in the draft", sorted(x for x in num(text) if x not in flat), [])
            for q in re.findall(r'"([^"]+)"', text):
                check(f"thread post {i} quote is in the draft: {q}", q in flat or q.rstrip(".,") in flat, True)
        check("post 1 attaches fig-01", posts[0].startswith(f"Attach: `figures/{KEY}.png`"), True)
        check("last post ends with the cover line and the piece link", posts[-1].endswith(COVER + "\nhttps://ledgerandwhistle.substack.com/p/licensed-to-ill-went-platinum-in"), True)
        check("thread carries the piece link once and no hashtags", (len(re.findall(r"https?://", thread.split("## Post 1")[1])), "#" in "".join(posts)), (1, False))
print("\nALL CHECKS PASS" if not fails else f"\n{len(fails)} FAILED: {fails}")

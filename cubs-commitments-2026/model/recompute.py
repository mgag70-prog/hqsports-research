#!/usr/bin/env python3
"""cubs-commitments-2026: the Cubs spent $240M in 12 hours (Rogers 5/$120M, Sato 6/$120M) and their luxury-tax payroll
still projects below 2026, and below the owners' proposed 2028 cap, on both public trackers.
Two 2027 bases, kept separate and never blended:
  Spotrac (read Oct 27, before option/tender/FA decisions): $209.35M -> + both AAVs
  MLB Trade Rumors (Nov 23, after Rogers, before Sato): 'roughly $194MM' -> + Sato AAV
AAV = total / years. Tax AAV may be lower for Rogers (deferrals reduce present value), which only pushes the figure down.
Sato's ~$20M posting fee is cash, not tax payroll.
Asserts data now; draft/caption/thread checks run once those files exist. Run from anywhere."""
import csv, pathlib, re
from datetime import date
ROOT = pathlib.Path(__file__).resolve().parents[1]; REPO = ROOT.parent
fails = []
def check(name, got, want, tol=0.005):
    ok = (abs(got - want) <= tol) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    print(("ok   " if ok else "FAIL ") + f"{name}: {got} (want {want})")
    if not ok: fails.append(name)
c = {r["key"]: r for r in csv.DictReader(open(ROOT / "data" / "context.csv"))}
V = lambda k: float(c[k]["value"])
# cross-checks against the earlier pieces' data
floor = {r[0]: r for r in csv.reader(open(REPO / "mlb-floor-2026" / "data" / "2026-vs-cap-floor.csv"))}
check("2026 tax payroll matches the floor piece", float(floor["CHC"][1]), V("cubs_2026_tax"))
spot = {r["team"]: float(r["projected_m"]) for r in csv.DictReader(open(REPO / "mlb-2027-cap-2026" / "data" / "2027-vs-cap.csv"))}
check("2027 Spotrac projection matches the cap piece", spot["CHC"], V("spotrac_2027_tax"))
check("Spotrac 2027 rank", sorted(spot, key=lambda t: -spot[t]).index("CHC") + 1, int(V("spotrac_2027_rank")), 0)
w1 = {r["key"]: r for r in csv.DictReader(open(REPO / "lockout-countdown-2026" / "week-01" / "data" / "context.csv"))}
check("2028 cap matches week 1", float(w1["cap_2028"]["value"]), V("cap_2028"))
sg = {r["player"]: r for r in csv.DictReader(open(REPO / "lockout-countdown-2026" / "week-04" / "data" / "signings.csv"))}
check("Rogers terms match week 4", (int(sg["Trevor Rogers"]["years"]), float(sg["Trevor Rogers"]["value_m"])), (int(V("rogers_years")), V("rogers_total")))
check("Sato terms match week 4", (int(sg["Teruaki Sato"]["years"]), float(sg["Teruaki Sato"]["value_m"])), (int(V("sato_years")), V("sato_total")))

print("\n-- the spree --")
SPREE = V("rogers_total") + V("sato_total"); check("spree $M", SPREE, 240.0)
R_AAV = V("rogers_total") / V("rogers_years"); check("Rogers AAV $M", R_AAV, 24.0)
S_AAV = V("sato_total") / V("sato_years"); check("Sato AAV $M", S_AAV, 20.0)
ADD = R_AAV + S_AAV; check("added to 2027 tax payroll $M", ADD, 44.0)
CASH = SPREE + V("sato_posting_fee"); check("cash incl. posting fee $M (approx)", CASH, 260.0)
check("MLBTR: Rogers moves payroll 144 -> 168", V("mlbtr_2027_payroll_pre") + R_AAV, V("mlbtr_2027_payroll_rogers"))
check("MLBTR: $194M is $50M under the 2026 threshold", V("cbt_2026") - V("mlbtr_2027_tax_rogers"), 50.0)

print("\n-- estimate A: Spotrac base (highest) --")
A = round(V("spotrac_2027_tax") + ADD, 2); check("Spotrac 2027 + both AAVs $M", A, 253.35)
A_DOWN = round(V("cubs_2026_tax") - A, 2); check("below 2026 tax payroll $M", A_DOWN, 15.87)
A_CAP = round(V("cap_2028") - A, 2); check("under the 2028 cap $M", A_CAP, 4.85)
A_PRE_DOWN = round(V("cubs_2026_tax") - V("spotrac_2027_tax"), 2); check("pre-spree drop vs 2026 $M", A_PRE_DOWN, 59.87)
check("spree refilled share of the drop %", round(100 * ADD / A_PRE_DOWN, 1), 73.5)

print("\n-- estimate B: MLB Trade Rumors base (newest) --")
B = V("mlbtr_2027_tax_rogers") + S_AAV; check("MLBTR 2027 tax w/ Rogers + Sato AAV $M (about)", B, 214.0)
B_CAP = round(V("cap_2028") - B, 2); check("under the 2028 cap $M (about)", B_CAP, 44.2)
B_THR = V("cbt_2026") - B; check("below the 2026 tax threshold $M (about)", B_THR, 30.0)
GAP = round(A - B, 2); check("trackers disagree by $M", GAP, 39.35)
check("both estimates below 2026 tax payroll", (A < V("cubs_2026_tax"), B < V("cubs_2026_tax")), (True, True))
check("both estimates under the 2028 cap", (A < V("cap_2028"), B < V("cap_2028")), (True, True))
check("room under the cap is less than one more Rogers on the high estimate", A_CAP < R_AAV, True)
check("MLBTR's $50-60M room fits under the cap on its own base", B + V("mlbtr_capacity_high") - S_AAV < V("cap_2028"), True)

print("\n-- dates --")
check("Nov 23 Monday, Nov 24 Tuesday, Nov 27 Friday", tuple(date(2026, 11, d).strftime("%A") for d in (23, 24, 27)), ("Monday", "Tuesday", "Friday"))
check("days from Nov 27 to Dec 1 expiration", (date(2026, 12, 1) - date(2026, 11, 27)).days, 4, 0)
check("rotation free agents listed", len(c["rotation_fa"]["value"].split(", ")), int(V("rotation_fa_count")), 0)

# ---------- prose checks: run once Claude Code writes the files ----------
D = ROOT / "draft.md"
if D.exists():
    print("\n-- draft, captions, thread --")
    draft = D.read_text(); pub = draft.split("## Not for publication")[0]
    cap = (ROOT / "figures" / "captions.md").read_text() if (ROOT / "figures" / "captions.md").exists() else ""
    thread = (ROOT / "x-thread.md").read_text() if (ROOT / "x-thread.md").exists() else ""
    m = lambda v: "$" + f"{v:,.2f}".rstrip("0").rstrip(".") + " million"   # $258.2 million, $24 million, $269.22 million
    for p in [m(V("cubs_2026_tax")), m(V("spotrac_2027_tax")), m(A), m(A_DOWN), m(A_CAP), m(V("cap_2028")),
              "$240 million", "12 hours", "about $214 million", "about $44 million",
              "I held Cubs season tickets from 1998 to 2021."]:
        check(f"draft carries '{p}'", p in pub, True)
    check("disclosure is up front (first 1,200 characters)", "I held Cubs season tickets from 1998 to 2021." in pub[:1200], True)
    check("no em dashes", "—" in pub + cap + thread, False)
    check("no ordinals in dates", re.search(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:st|nd|rd|th)\b", pub + cap + thread) is None, True)
    check("no 'lack of commitment' framing", "lack of commitment" in pub.lower(), False)
    check("never blends the two trackers into one number", all(x not in pub for x in ("$233.75", "$233.7", "average of the two")), True)
    nums = set(re.findall(r"\$[\d,]+(?:\.\d+)?(?: (?:million|billion))?|\b\d+(?:\.\d+)?%", re.sub(r"\]\([^)]*\)", "]", pub)))
    print("numbers in draft (review any not traced above):", sorted(nums))

    # ---------- draft-specific checks (added with the draft, November 27) ----------
    print("\n-- draft-specific --")
    PREDICTION_CONFIRMED = True   # Call 17 confirmed November 27; the check now fails if a [MATT TO CONFIRM] tag reappears
    norm = lambda s: re.sub(r"\s+", " ", s.replace("’", "'").replace("“", '"').replace("”", '"'))
    strip_links = lambda s: re.sub(r"\]\([^)]*\)", "]", s)
    outline = (ROOT / "outline.md").read_text()
    H1 = "The Cubs spent $240 million in 12 hours. Their payroll still went down."
    check("H1 is the outline's", (draft.splitlines()[0], f"- H1: {H1}" in outline), ("# " + H1, True))
    dek = draft.splitlines()[2].strip("*")
    check("dek is the outline's and under 150 characters", (dek in outline, len(dek) < 150), (True, True))
    COVER = "$240 million. Payroll down."
    check("cover line stands on its own line", f"\n\n{COVER}\n\n" in pub, True)
    body = pub.split("## About this piece")[0]
    for h in ("## About this piece", "## Sources", "## Not for publication"):
        check(f"house layout: '{h}'", h in draft, True)
    check("layout order", pub.index("## What I expect") < pub.index("## About this piece") < pub.index("## Sources"), True)
    PHRASES = [
        f"pay Trevor Rogers {m(V('rogers_total'))} over five years", f"pay Teruaki Sato {m(V('sato_total'))} over six",
        '"$240MM in the span of 12 hours."', '"an escalator package and some deferrals,"',
        "their second- and fifth-highest picks in the 2027 draft and $1 million of their 2028 international bonus pool",
        "Sato is 27 and won the Triple Crown in Japan in 2026, hitting .306/.383/.609 with 39 home runs for Hanshin",
        f"a posting fee that MLB Trade Rumors puts at around {m(V('sato_posting_fee'))}",
        f"the cash cost of the two days is about {m(CASH)}",
        f"luxury-tax payroll at {m(V('cubs_2026_tax'))}, seventh in baseball",
        f"over that year's {m(V('cbt_2026'))} threshold",
        f"rejected the club's {m(V('qo_value'))} qualifying offer",
        c["rotation_fa"]["value"].replace(", David", " and David") + " all reached free agency",
        '"could lose an entire rotation."',
        f"at {m(V('spotrac_2027_tax'))}, 12th in baseball", f"That was {m(A_PRE_DOWN)} below 2026.",
        f"Rogers averages {m(R_AAV)} a year and Sato {m(S_AAV)}; add that {m(ADD)} and the Cubs sit at {m(A)}",
        f"The spree refilled 73.5% of the drop and still left them {m(A_DOWN)} below 2026.",
        'a tax number of "roughly $194MM" with Rogers on the books',
        f"Add Sato's {m(S_AAV)} and it's about {m(B)}, about {m(B_THR)} below the 2026 threshold.",
        f"The two differ by about ${round(GAP)} million, and I couldn't reconcile them from public pages.",
        "I won't average them.",
        f"so Rogers's tax figure is likely below {m(R_AAV)}, which would push both estimates down, not up",
        f"{m(V('cap_2028'))} per club starting in 2028",
        f"they're {m(A_CAP)} under that line", f"one more pitcher at Rogers's {m(R_AAV)} a year would put them over it",
        f"they're about ${round(B_CAP)} million under",
        '"another $50-60MM in short-term spending capacity even if ownership doesn\'t raise payroll."',
        "Justin Steele, Javier Assad, Edward Cabrera and Braxton Garrett", "Cade Horton and Ben Brown out to open the season",
        "Pedro Ramirez, Matt Shaw and Kevin Alcantara", "led the majors in scoring in 2026 and then lost in the Wild Card round",
        "expires December 1, four days from today", "lock the players out on December 2", "either happens by Tuesday or waits",
    ]
    flat = norm(pub)
    for p in PHRASES:
        check(f"draft says: {p[:70]}", norm(p) in flat, True)
    check("December 1 is a Tuesday", date(2026, 12, 1).strftime("%A"), "Tuesday")
    check("ranks in words match the data", (int(V("cubs_2026_tax_rank")), int(V("spotrac_2027_rank"))), (7, 12))
    check("about $39 million is the gap rounded", round(GAP), 39, 0)
    check("about $44 million under is estimate B's room rounded", round(B_CAP), 44, 0)
    PRED = (f"The Cubs' Opening Day 2027 luxury-tax payroll on Spotrac comes in below their 2026 figure of {m(V('cubs_2026_tax'))}. "
            "Checkable on Spotrac in April.")
    check("Call 17 opens 'What I expect', tagged the house way",
          "## What I expect\n\n" + PRED + ("" if PREDICTION_CONFIRMED else " [MATT TO CONFIRM]") + "\n" in pub, True)
    check("[MATT TO CONFIRM] tags above 'Not for publication'", pub.count("[MATT TO CONFIRM]"), 0 if PREDICTION_CONFIRMED else 1, 0)
    check("no other personal facts: one disclosure sentence, nothing else in first person about tickets",
          (pub.count("season tickets"), "alum" in pub.lower(), "I own" in pub), (1, False, False))
    check("Gausman's new team and terms are not used", any(x in draft for x in ("Tigers signed", "Detroit", "$25 million")), False)
    check("MLBTR's 2026 payroll figures stay out of the published part", any(x in pub for x in ("$222", "$249")), False)

    # every figure above Sources is one the phrases above account for
    DATED = (r"(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:, \d{4})?"
             r"|\b(?:1998|2021|2026|2027|2028)\b|fig-01|40-man|\bweek \d\b")
    scan = re.sub(DATED, " ", strip_links(norm(body)))
    found = set(re.findall(r"\$\d[\d,.]*\d(?:-\d+)?(?:MM)?|\.\d{3}/\.\d{3}/\.\d{3}|\d[\d,]*(?:\.\d+)?%?(?:th)?", scan))
    known = set(re.findall(r"\$\d[\d,.]*\d(?:-\d+)?(?:MM)?|\.\d{3}/\.\d{3}/\.\d{3}|\d[\d,]*(?:\.\d+)?%?(?:th)?",
                           re.sub(DATED, " ", norm(" ".join(PHRASES + [H1, COVER, PRED, "12 hours"])))))
    check("no figure in the body outside the checked phrases", sorted(found - known), [])

    # quotes are verbatim in the saved source pages (raw/ is local only)
    raws = [ROOT / "raw" / n for n in ("cubs-to-sign-trevor-rogers.html", "cubs-to-sign-teruaki-sato.html")]
    if all(r.exists() for r in raws):
        import html as _html
        page = norm(_html.unescape(re.sub(r"<[^>]+>", " ", " ".join(r.read_text(errors="ignore") for r in raws))))
        page = re.sub(r" (?=[,.])", "", page)
        for q in re.findall(r'"([^"]+)"', norm(body)):
            check(f"quote is in the saved MLB Trade Rumors pages: {q[:50]}", q.rstrip(".,") in page, True)

    # sources: every link is one the data file carries, or a house link
    urls = {r["url"] for r in c.values() if r["url"].startswith("http")}
    src = pub.split("## Sources")[1]
    links = re.findall(r"\]\((https?://[^)\s]+)\)", pub)
    stray = [u for u in links if u not in urls and not u.startswith("https://github.com/mgag70-prog/hqsports-research/")]
    check("every link is in data/context.csv (or the repo link)", stray, [])
    check("Sources is a bulleted list of linked titles", all(l.startswith("- ") and "](" in l for l in src.strip().splitlines() if l.strip() and l.strip() != "---"), True)
    for u in ("cubs-to-sign-trevor-rogers", "cubs-to-sign-teruaki-sato", "suntimes.com", "espn.com", "spotrac.com/mlb/tax/_/year/2026",
              "spotrac.com/mlb/tax/_/year/2027", "justbaseball.com", "tsn.ca", "6-days-left", "the-dodgers-are-already", "26-days-left", "i-paid-for-the-same"):
        check(f"Sources lists {u}", u in src, True)
    print("body words above 'About this piece':", len(strip_links(body).split()))

    num = lambda s: set(re.findall(r"\$\d[\d,.]*\d(?:MM)?(?: million)?|\d+(?:\.\d+)?%", s))
    if cap:
        check("caption figures are verbatim in the draft", sorted(x for x in num(cap) if x not in flat), [])
        check("caption names fig-01 and never blends", ("**fig-01-payroll-vs-cap**" in cap, "average of" in cap.lower()), (True, False))
        for f in ("fig-01-payroll-vs-cap.svg", "fig-01-payroll-vs-cap.png", "fig-01-payroll-vs-cap-700.png"):
            check(f"figures/{f} exists", (ROOT / "figures" / f).exists(), True)
    P = ROOT / "paste-into-substack.html"
    if P.exists():
        page = P.read_text()
        check("paste page: stops above 'Not for publication', has the figure slot, the cover line and live links",
              ("Not for publication" in page, "[Insert image: figures/fig-01-payroll-vs-cap.png]" in page, COVER in page,
               page.count("<a href=") == len(links), "[MATT TO CONFIRM]" in page), (False, True, True, True, False))
    if thread:
        posts = [p.strip() for p in re.split(r"\n## Post \d+\n", thread)[1:]]
        check("thread has 4 to 5 posts", 4 <= len(posts) <= 5, True)
        for i, post in enumerate(posts, 1):
            text = re.sub(r"^Attach: .*\n+", "", post)
            n = len(re.sub(r"https?://\S+|\[URL\]", "x" * 23, text))
            check(f"thread post {i} under 280 ({n})", n <= 280, True)
            check(f"thread post {i} figures are verbatim in the draft", sorted(x for x in num(text) if x not in flat), [])
            for q in re.findall(r'"([^"]+)"', text):
                check(f"thread post {i} quote is in the draft", q in flat, True)
        check("post 1 attaches fig-01", posts[0].startswith("Attach: `figures/fig-01-payroll-vs-cap.png`"), True)
        check("last post ends with the cover line and the piece link", posts[-1].endswith(COVER + "\nhttps://ledgerandwhistle.substack.com/p/the-cubs-spent-240-million-in-12"), True)
        check("thread carries the piece link once", len(re.findall(r"https?://", thread.split("## Post 1")[1])), 1)
        check("thread carries the disclosure", "I held Cubs season tickets from 1998 to 2021." in thread, True)
        check("thread: no hashtags or blended number", ("#" in "".join(posts), "average of" in thread), (False, False))
print("\nALL CHECKS PASS" if not fails else f"\n{len(fails)} FAILED: {fails}")

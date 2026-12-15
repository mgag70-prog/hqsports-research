#!/usr/bin/env python3
"""Checks for ledger-recap-2026-11/draft.md, "The Ledger: November 2026".

Same approach as ledger-recap-2026-10/model/check.py. Every line of the publishable part (H1 through the
closing question) is checked against the drafts of the pieces that line links: each number must appear in
one of them, and each quoted passage of three or more words must appear in one of them verbatim. Lines in
"What moved in November" can also draw on the CFB Playoff Money week 1 folder (outline.md and
data/context.csv) for the bracket date and the $116 million, which is also recomputed here.
Each quoted call must sit in its piece's "What I expect" section, and each call number must match the
Monday Ledger Note in notes/ where that number was logged.
Also checks the layout, the dek's counts, the word count, the calls table and the cover image.

Usage: python3 ledger-recap-2026-11/model/check.py"""
import csv, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DRAFT = (ROOT / "ledger-recap-2026-11/draft.md").read_text()
COVER = ROOT / "notes/the-ledger/header/option-B-1100x220.png"
LC = "lockout-countdown-2026/"

# November pieces, in publication order: published link to piece folder.
NOVEMBER = {
    "26-days-left-the-owners-moved-their": LC + "week-01",
    "the-median-buyer-paid-24-more-than": "scarcity-premium-2026",
    "20-days-left-and-the-mlb-free-agent": LC + "week-02",
    "pete-crow-armstrong-was-paid-894000": "pca-mvp-award-2026",
    "more-than-half-the-secs-mens-basketball": "cbb-revenue-share-2026",
    "13-days-left-and-mlb-took-its-salary": LC + "week-03",
    "liv-is-liquidating-coming-back-early": "liv-liquidation-2026",
    "6-days-left-and-free-agents-have": LC + "week-04",
    "the-cubs-spent-240-million-in-12": "cubs-commitments-2026",
    "licensed-to-ill-went-platinum-in": "licensed-to-ill-40-2026",
}
NO_CALL = {"licensed-to-ill-40-2026"}  # Off the Field: no prediction section
# December and October pieces the recap also links.
OTHER = {
    "baseball-is-locked-out-clubs-committed": LC + "lockout-day",
    "seven-power-4-coaches-were-fired": "powerfour-buyouts-2026",
    "the-playoff-bracket-pays-116-million": "playoff-money-2026/week-01-bracket",
    "penn-states-497-million-buyout-cost": "penn-state-buyout-2026",
    "baseballs-best-team-would-have-been": "mlb-floor-2026",
    "four-mlb-teams-season-ticket-contracts": "mlb-lockout-2026",
    "start-here": "start-here",
}
PIECES = {**NOVEMBER, **OTHER}
# Call number -> folder of the piece that made it. The LIV call is unnumbered.
CALL_FOLDER = {11: LC + "week-01", 12: "scarcity-premium-2026", 13: LC + "week-02", 14: "pca-mvp-award-2026",
               15: "cbb-revenue-share-2026", 16: LC + "week-03", 17: "cubs-commitments-2026", 18: LC + "week-04"}
UNNUMBERED = {"liv-liquidation-2026"}
PLAYOFF = "playoff-money-2026/week-01-bracket/"
MOVED_EXTRA = [PLAYOFF + "outline.md", PLAYOFF + "data/context.csv"]
STATUSES = {"Open", "At risk", "Right", "Wrong"}
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?(?:-\d+)?")
QUOTE = re.compile(r"\"([^\"]+)\"")

def norm(t): return re.sub(r"\s+", " ", t).replace("’", "'")
TEXT = {f: norm((ROOT / f / "draft.md").read_text()) for f in PIECES.values()}
for f in MOVED_EXTRA: TEXT[f] = norm((ROOT / f).read_text())
OCT_RECAP = (ROOT / "ledger-recap-2026-10/draft.md").read_text()
NOTES = [norm(l) for p in sorted((ROOT / "notes").glob("2026-1[12]-*-notes.md")) for l in p.read_text().splitlines()]

fails = []
def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))
    if not ok: fails.append(name)

def linked(line):
    folders = []
    for url in re.findall(r"\]\(([^)]+)\)", line):
        for key, folder in PIECES.items():
            if key in url: folders.append(folder)
    return folders

def in_text(tok, text):
    tok = tok.rstrip(",.")
    for t in {tok, tok.lstrip("$")}:
        if re.search(rf"(?<![\d.]){re.escape(t)}(?![\d])", text): return True
    return False

def prediction_section(folder):
    raw = (ROOT / folder / "draft.md").read_text().replace("’", "'")
    m = re.search(r"^## (What this predicts|What I expect)\n(.+?)(?=^## )", raw, re.M | re.S)
    return re.sub(r"\s+", " ", m.group(2)) if m else ""

public, _, rest = DRAFT.partition("\n## Sources\n")
sources_part, _, private = rest.partition("\n## Not for publication\n")
lines = [l for l in public.splitlines() if l.strip()]

# Layout
heads = re.findall(r"^## (.+)$", DRAFT, re.M)
check("section order", heads == ["What I published in November", "The calls on the record", "What moved in November", "Sources", "Not for publication"], str(heads))
check("H1", lines[0] == "# The Ledger: November 2026", lines[0])
dek = lines[1].strip("*")
check(f"dek under 150 characters ({len(dek)})", lines[1].startswith("*") and len(dek) < 150)
check("closing question is October's", lines[-1] == "Tell me in the comments: which of these would you bet against?", lines[-1][-60:])
check("no em dashes in the file", "—" not in DRAFT)
check("no ordinal dates", not re.search(r"\b\d{1,2}(st|nd|rd|th)\b", public))
check("no '$1,234 million' dollar style", not re.search(r"\$\d,\d{3}", public))
check("cover image exists", COVER.exists(), str(COVER.relative_to(ROOT)))

# Word count of the publishable text, links counted by their visible words
visible = re.sub(r"\]\([^)]+\)", "]", public)
visible = re.sub(r"^\|[-| ]+\|$", "", visible, flags=re.M)
words = len(re.findall(r"[A-Za-z0-9$][\w$.,%'/-]*", re.sub(r"[#*|\[\]]", " ", visible)))
check(f"word count {words} in 700 to 1,200", 700 <= words <= 1200)

# Calls table rows
rows = []
for l in public.splitlines():
    if l.startswith("| ") and not l.startswith("| Call"):
        rows.append([c.strip() for c in l.strip().strip("|").split("|")])
LABEL = re.compile(r"^(\d+)\. ")

# Numbers and quotes, line by line, against the linked drafts
moved = public.split("## What moved in November")[1]
for line in lines[2:]:
    folders = linked(line) + (MOVED_EXTRA if line in moved else [])
    label = line[:50]
    scan = re.sub(r"\]\([^)]+\)", "]", line)
    if scan.startswith("| "): scan = "| " + LABEL.sub("", scan[2:])   # call numbers are checked below
    scan = re.sub(r"\b[Cc]all \d+\b", "call", scan)                     # so are "Call 19" and "call 18"
    for q in QUOTE.findall(scan):
        q = q.strip().rstrip(",.")
        if len(q.split()) < 3: continue
        src = next((f for f in folders if q in TEXT[f]), None)
        check(f"quote {q[:60]!r}", src is not None, src or f"not in {folders or 'any linked draft'}")
    for tok in NUMBER.findall(scan):
        tok = tok.rstrip(",.")
        src = next((f for f in folders if in_text(tok, TEXT[f])), None)
        check(f"{tok}  ({label}...)", src is not None, src or f"not in {folders or 'any linked draft: line links no piece'}")

# Published list: each November piece once, in order, linked by its headline
pub = public.split("## What I published in November")[1].split("## ")[0]
pub_items = [l for l in pub.splitlines() if l.startswith("- ")]
check("ten pieces published, in order", [linked(l)[0] for l in pub_items] == list(NOVEMBER.values()), str(len(pub_items)))
for l in pub_items:
    title = re.match(r"- \[([^\]]+)\]", l).group(1)
    folder = linked(l)[0]
    h1 = re.search(r"^# (.+)$", (ROOT / folder / "draft.md").read_text(), re.M).group(1)
    check(f"link text is the {folder} headline", h1.startswith(title), title[:50])
# Every link in the file is the URL in that piece's x-thread.md
for key, folder in PIECES.items():
    url = "https://ledgerandwhistle.substack.com/p/" + key
    thread = ROOT / folder / "x-thread.md"
    if url in DRAFT:   # October pieces' threads carry no URL; October's recap is the record for those
        ok = (thread.exists() and url in thread.read_text()) or url in OCT_RECAP or key == "start-here"   # Start here: URL from Matt, December 9
        check(f"URL for {folder} is in its x-thread.md or October's recap", ok)
for url in re.findall(r"\]\((https://ledgerandwhistle[^)]+)\)", DRAFT):
    check(f"link is a known piece: {url[-40:]}", url.rsplit("/", 1)[1] in PIECES)

# Calls table
check("nine calls", len(rows) == 9, str(len(rows)))
order = []
for cells in rows:
    call, piece, when, status = cells
    folder = linked(piece)[0]
    order.append(folder)
    head = status.split(".")[0]
    check(f"status {head!r} allowed", head in STATUSES)
    if head != "Open":
        check(f"{head} row gives a reason", len(status) > len(head) + 20 and status.endswith("."))
    # the whole call is quoted, and the quote is in that piece's prediction section
    quotes = QUOTE.findall(call)
    body = LABEL.sub("", call)
    check(f"call from {folder} is one full quotation", len(quotes) == 1 and body == f'"{quotes[0]}"')
    sect = prediction_section(folder)
    for q in quotes:
        check(f"call quote is in the {folder} prediction section", q in sect, q[:50])
    # call number
    m = LABEL.match(call)
    if folder in UNNUMBERED:
        check(f"{folder} call is unnumbered, as published", m is None and not re.search(r"\bCall \d", sect))
    else:
        n = int(m.group(1)) if m else None
        check(f"call {n} belongs to {folder}", CALL_FOLDER.get(n) == folder)
        note = next((l for l in NOTES if l.startswith(f"{n}. ")), "")
        w = re.findall(r"[\w$.:'-]+", quotes[0]); nw = " ".join(re.findall(r"[\w$.:'-]+", note))
        shared = any(" ".join(w[i:i + 4]) in nw for i in range(len(w) - 3))
        check(f"call {n} is logged under that number in a Ledger Note", shared, note[:60])
nums = [int(LABEL.match(c[0]).group(1)) for c in rows if LABEL.match(c[0])]
check("numbered rows run 11 to 18 in order", nums == list(range(11, 19)), str(nums))
check("the unnumbered LIV row sits where it was published, after call 16", order.index("liv-liquidation-2026") == order.index(LC + "week-03") + 1)
missing = set(NOVEMBER.values()) - NO_CALL - set(order)
check("every November piece with a call has a row", not missing, ", ".join(sorted(missing)))
check("the piece with no row has no prediction section", all(prediction_section(f) == "" for f in NO_CALL))

# Grades match the lockout-day piece's own grading
grading = TEXT[LC + "lockout-day"].split("## Grading myself")[1].split("## The clock")[0]
status = {int(LABEL.match(c[0]).group(1)): c[3].split(".")[0] for c in rows if LABEL.match(c[0])}
check("call 11 graded Right in the lockout-day piece", status[11] == "Right" and re.search(r"Call 11,.+?lockout on December 2\. Right\.", grading) is not None)
check("call 13 graded Wrong in the lockout-day piece", status[13] == "Wrong" and re.search(r"Call 13,.+?\$1\.7 billion\. Wrong", grading) is not None)
check("call 16 Open in the lockout-day piece", status[16] == "Open" and re.search(r"Call 16,.+?April 1, 2027\. Open", grading) is not None)
check("every other call is Open", all(v == "Open" for k, v in status.items() if k not in (11, 13)))

# Dek counts
right = sum(1 for c in rows if c[3].startswith("Right")); wrong = sum(1 for c in rows if c[3].startswith("Wrong"))
check("dek: ten pieces, nine new calls, one wrong, one right",
      dek.startswith("Ten pieces in November, nine new calls, one already wrong, and the first one graded right.")
      and len(pub_items) == 10 and len(rows) == 9 and wrong == 1 and right == 1, f"{len(pub_items)} pieces, {len(rows)} calls, {wrong} wrong, {right} right")
check("first call graded right: October's recap had no Hit", "| Hit" not in (ROOT / "ledger-recap-2026-10/draft.md").read_text())

# Named call numbers in the prose
pf = prediction_section("powerfour-buyouts-2026")
check("Call 19 is the buyouts piece's call, more than 70%", "Call 19: Florida State pays more than 70% of Norvell's $50.3 million buyout" in pf and "Call 19, [made on December 4]" in public)
check("buyouts piece says the October prediction misses if Call 19 is right", "if Call 19 is right that prediction misses" in pf)
check("buyouts piece is dated December 4 in the outline", "call 19 (December 4)" in (ROOT / "ledger-recap-2026-11/outline.md").read_text())
check("Call 18 is the 99-day call", "Call 18 is the one I made in week 4" in TEXT[LC + "lockout-day"] and "Call 18 says this one runs longer" in public)

# What moved: facts that aren't a bare number match
ld = TEXT[LC + "lockout-day"]
check("77 deals, $2.33 billion, $1.71 billion and 49.7% sit together in the lockout-day draft",
      all(s in ld for s in ["$2.33 billion to free agents before the freeze, in reported terms, across 77 deals", "$1.71 billion they committed in November 2021", "49.7% of the money landed in the final seven days"]))
check("Padres: $306.5 million, five deals, Sunday night, about 50 minutes, Gonzalez", "The Padres added $306.5 million on Sunday night in five deals, inside about 50 minutes by ESPN's Alden Gonzalez's account" in ld)
check("recap states the Padres' night as the lockout-day draft does", "The Padres added $306.5 million in five deals on the month's last Sunday night, inside about 50 minutes by the account of ESPN's Alden Gonzalez." in public)
check("recap states the free-agent total as the lockout-day draft does", "$2.33 billion to free agents across 77 deals before the freeze, against $1.71 billion in November 2021, and 49.7% of the money landed in the final seven days" in public)
check("the Sunday was the month's last: the day after Saturday, November 28", "on Saturday, November 28" in ld and "A day later" in ld)
check("recap states Norvell's timeline as the buyouts draft does", "Florida State fired him on November 1 with a $50.3 million buyout and an offset clause, and 29 days later he had agreed to become Texas A&M's offensive coordinator." in public)
check("recap states the buyout total as the buyouts draft does", "seven Power 4 head coaches were fired this season with $122.7 million in reported buyouts, and Norvell's is 41.0% of the total" in public)
check("Skubal's is the biggest deal", "The biggest deal is still Tarik Skubal's" in ld)
check("second lockout in a row", "the second lockout in a row" in ld)
pw = TEXT["powerfour-buyouts-2026"]
check("Norvell: fired November 1, agreed 29 days later, A&M offensive coordinator", "Florida State fired Norvell on November 1, and by November 30, 29 days later, he had agreed to become Mike Elko's offensive coordinator at Texas A&M" in pw)
check("Norvell is 41.0% of $122.7 million", "Norvell alone is 41.0% of the total" in pw and "add up to $122.7 million" in pw)
with open(ROOT / PLAYOFF / "data/context.csv") as fh: ctx = {r["key"]: r for r in csv.DictReader(fh)}
pay = [float(ctx[k]["value"]) for k in ("pay_qualify", "pay_qf", "pay_sf", "pay_final")]
with open(ROOT / PLAYOFF / "data/bracket.csv") as fh: teams = len(list(csv.DictReader(fh)))
# 12 qualify, 8 reach a quarterfinal, 4 a semifinal, 2 the title game
pool = teams * pay[0] + 8 * pay[1] + 4 * pay[2] + 2 * pay[3]
check(f"performance pool recomputed: ${pool:.0f} million", teams == 12 and pool == 116 and "$116 million in performance money" in public)
check("bracket source is dated December 6", "Dec 6 2026" in ctx["bracket_source"]["source"] and "set on December 6" in public)
check("series started Wednesday December 9, linked to its first piece", "Wednesday December 9, 2026" in TEXT[PLAYOFF + "outline.md"] and "[CFB Playoff Money](https://ledgerandwhistle.substack.com/p/the-playoff-bracket-pays-116-million) started Wednesday." in public and "starts today" not in public)

# Sources: every linked piece is listed with its full headline; outside URLs come from the playoff data
for key, folder in PIECES.items():
    if key not in public: continue
    h1 = re.search(r"^# (.+)$", (ROOT / folder / "draft.md").read_text(), re.M).group(1)
    check(f"Sources lists {folder} by its headline", f"[{h1}](https://ledgerandwhistle.substack.com/p/{key})" in sources_part)
known = {r["url"] for r in ctx.values()}
for url in re.findall(r"\]\((https?://[^)]+)\)", sources_part):
    if "ledgerandwhistle" not in url: check(f"outside source is in the playoff data: {url[8:48]}", url in known)

page = ROOT / "ledger-recap-2026-11/paste-into-substack.html"
if page.exists():   # gitignored, so absent on a fresh clone
    ph = page.read_text()
    n_links = len(re.findall(r"\]\(https?://", public + sources_part))
    check(f"paste page carries all {n_links} links and none of the private notes", ph.count("<a href=") == n_links and "Not for publication" not in ph and "WORDING QUESTION" not in ph)
    check("paste page is newer than the draft", page.stat().st_mtime >= (ROOT / "ledger-recap-2026-11/draft.md").stat().st_mtime)
    check("paste page has one list item per call", all(html_q in ph for html_q in ["<strong>Piece:</strong>", "<strong>Checkable:</strong>", "<strong>Status:</strong>"]) and ph.count("<strong>Status:</strong>") == len(rows))
check("no placeholders or tags left", "_URL]" not in DRAFT and "[URL]" not in DRAFT and "[MATT TO CONFIRM" not in public)
check("total reads '19 numbered calls, plus the LIV call'", "That makes 19 numbered calls, plus the LIV call." in public and max(nums) == 18 and "Call 19:" in pf)
check("no other total of calls appears", not re.search(r"\b(20|twenty|19|nineteen) calls\b", DRAFT, re.I))
check("season-ticket line", "No 2027 games have been canceled; the season doesn't start until March." in public and "Opening Day is March 24" in ld)
check("Start here: one line, after the list, not a list item", public.count("[Start here](https://ledgerandwhistle.substack.com/p/start-here)") == 1 and not any("start-here" in l for l in pub_items))
check("Start here line matches its draft: five pieces to read first", "five pieces to read first" in TEXT["start-here"])

if fails:
    print(f"\n{len(fails)} CHECK(S) FAILED"); sys.exit(1)
print(f"\nALL CHECKS PASS ({words} words)")

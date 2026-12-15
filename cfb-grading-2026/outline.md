# Outline: grading the September college football calls (The Friday Piece, Friday December 11, 2026)

Folder `cfb-grading-2026/`. Data: data/ap-final-2026-12-06.csv, data/big-ten-final-2026.csv, data/budgets-from-piece-1.csv (copied from cfb-roster-budgets-2026), data/context.csv (verbatim calls). model/recompute.py is the source for every number.

## Title and dek
- H1: Two of the four playoff byes went to rosters in the bottom 20 for spending. Here's how my September calls held up.
- Dek: Money still bought most of the top 11. Three of my four calls held. One didn't, and I'm saying so.

## Opening
- In September (Pieces 1 and 2) I made two college football calls and said I'd grade them after the final regular-season AP poll. That poll came out December 6.
- The hook: the four bye teams' roster budgets, from Piece 1's estimates: Notre Dame 7th of 68, Georgia 19th, Utah 50th, Wake Forest 56th. Utah had 49 bigger budgets; Wake Forest 55. Budgets are September estimates (link Piece 1).

## Grade 1: the roster-budget call (Piece 1, quote verbatim from context.csv)
- Cheap ranked teams: 4 of 7 still ranked (BYU 10, Utah 2, Iowa 11, Houston 16); SMU, Louisville and Virginia fell out. "At least some": RIGHT.
- Unranked big spenders: 3 of 7 got into the final poll (UCLA 15, Florida 18, Auburn 23); South Carolina, Nebraska, Clemson and Wisconsin did not. The call said they shouldn't converge; three of seven did. Grade this half WRONG, plainly, or as "three of seven," and let readers see both halves. (Matt confirms the grade wording.)
- The softer one (quote it): of the 11 biggest budgets, 9 are still ranked; LSU and Texas A&M fell out. That's the "nine or ten" case the piece described.

## Grade 2: the Big Ten call (Piece 2, quote verbatim)
- Top three payrolls (Ohio State, Oregon, USC): all 6-3, one game behind Indiana, Iowa and UCLA at 7-2. "At or near the top": near. RIGHT, with that qualifier.
- Purdue at the bottom: 2-7, tied for last with Maryland, Michigan State and Rutgers. RIGHT (tied).
- Middle fourteen reshuffled in a way payroll doesn't predict: Spearman 0.103 for the middle 14 (September's two-year figure was -0.071), 0.396 for all 18 (September 0.472). RIGHT.
- Illinois, Iowa, Minnesota, at least two in the top half: only Iowa (7-2). Illinois and Minnesota went 4-5, in a five-way tie for 9th through 13th, and CBS's standings list them 12th and 13th. WRONG.
- Color: Iowa, the 17th Big Ten payroll, tied for the best conference record; Michigan, tied for the fourth-biggest, went 3-6. Purdue's bottom spot came with company.

## What it adds up to
- Money explains the top of the sport less in December than in September: two of the four byes went to bottom-20 budgets. But nine of the eleven biggest budgets are still ranked. Both are true; say both.
- Running tally line for The Ledger: these are pre-Ledger calls (made before the numbered list started). Matt decides whether to log them as graded in The Ledger; recommend yes, as "September calls, graded."

## Call 21 (house tag; Matt confirms)
- Proposed: at least one of the four bye teams with a bottom-20 budget (Utah or Wake Forest) wins a playoff game. Graded by January 1. (Note Call 20 is the SEC-vs-Big Ten playoff money call.)

## Figures
- fig-01: the final AP Top 25 teams in the dataset plotted by budget midpoint (x) vs final rank (y), byes highlighted; label Utah and Wake Forest. Note Boise State and New Mexico aren't in the budget data.
- fig-02: scorecard graphic: the six sub-calls with Right/Wrong marks (simple table image).

## Sources
- CBS Sports AP poll (Brad Crawford, Dec 6), CBS standings, Pieces 1 and 2, and the CFB Playoff Money piece for the byes.

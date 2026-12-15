Use /anti-ai-slop-writing. Draft the first CFB Playoff Money piece in ~/code/hqsports-research/playoff-money-2026/week-01-bracket.

Read first: outline.md, data/bracket.csv, data/context.csv, model/recompute.py; house layout and dollar style from ../../powerfour-buyouts-2026/draft.md ($X.X million, no "$1,234 million"); series label like ../../licensed-to-ill-40-2026 (italic *CFB Playoff Money* above the H1).

1. Fetch collegefootballplayoff.com's bracket and confirm the quarterfinal pairings and bowl assignments; fix data/bracket.csv and data/context.csv if they differ, and note what you checked.
2. Write draft.md from the outline, 1,000 to 1,300 words. Every number from the data or recompute.py. No ordinals, no em dashes. Call 20 carries the [MATT TO CONFIRM] tag.
3. Build figures/build_figures.py with fig-01 and fig-02 (house style, 1200 px plus 700 px) and figures/captions.md.
4. Cover: if ../series-cover/ exists, use its build command with the cover line "$116 million. Not all of it stays."; if it doesn't exist yet, stop and tell me.
5. x-thread.md (4 to 5 posts, [URL] after the cover line), build_paste.py and paste-into-substack.html; add playoff-money-2026/*/paste-into-substack.html and playoff-money-2026/*/raw/ to .gitignore.
6. Add draft checks to model/recompute.py and run it until ALL CHECKS PASS. Report title, dek, word count, recompute result, cover path.

Use /anti-ai-slop-writing. Draft CFB Playoff Money week 2 in ~/code/hqsports-research/playoff-money-2026/week-02-home-game. It publishes today.

Read first: outline.md, data/hosts.csv, data/context.csv, model/recompute.py; house layout, dollar style and series label from ../week-01-bracket/draft.md.

1. Confirm the quarterfinal each first-round winner goes to from ../week-01-bracket/data/bracket.csv and context.csv (qf_bowls) and fix the outline's section 6 line to match.
2. Write draft.md from the outline, 900 to 1,200 words. Every number from the data or recompute.py; call the four-game gate an estimate every time it appears. No ordinals, no em dashes. Call 22 carries the [MATT TO CONFIRM] tag.
3. Build figures/build_figures.py with fig-01 and fig-02 (house style, 1200 px plus 700 px) and figures/captions.md. fig-02 says "Estimate" on the chart.
4. Cover: python3 playoff-money-2026/series-cover/build_series.py cover playoff-money-2026/week-02-home-game '$19.7 million in. | $5.1 million kept.'
5. x-thread.md (4 to 5 posts, [URL] after the cover line) and build_paste.py; build paste-into-substack.html.
6. Add draft checks to model/recompute.py (title, dek, key phrases, no em dashes, no ordinals, thread posts ≤280 with links as 23) and run it until ALL CHECKS PASS. Report title, dek, word count, recompute result, cover path.

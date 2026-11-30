Use /anti-ai-slop-writing. Draft the Friday piece in ~/code/hqsports-research/cubs-commitments-2026.

Read first: outline.md, data/context.csv, model/recompute.py. Follow the house layout from lockout-countdown-2026/week-04 (H1, dek, body, "## About this piece", "## Sources" as bulleted linked titles with outlet and date, "## Not for publication").

1. Write draft.md from the outline. Every number must come from data/context.csv or recompute.py. Disclosure line near the top: "I held Cubs season tickets from 1998 to 2021." No other personal facts. Dates without ordinals ("November 23"). No em dashes. Never blend the Spotrac and MLB Trade Rumors estimates into one figure. Tag Call 17 the way earlier calls are tagged.
2. Build figures/fig-01 per the outline (copy the style and build script pattern from lockout-countdown-2026/week-04/figures/build_figures.py, 1200 px plus a 700 px version) and write figures/captions.md.
3. Write x-thread.md (4 to 5 posts, [URL] placeholder in the last post, last post ends with the cover line then the link, fig-01 attached to post 1).
4. Copy build_paste.py from week-04, adapt paths, and build paste-into-substack.html. Add cubs-commitments-2026/paste-into-substack.html and cubs-commitments-2026/raw/ to .gitignore.
5. Cover: run the cover-options builder (build_options.py cover, cover.json with "builder": "cover-options", fal nano-banana-pro) for three options. Cover line: "$240 million. Payroll down." Lining figures (Charter numerals). No team logos or marks. A: ivy on a brick outfield wall with a ledger page pinned to it, payroll column ticking down. B: a stadium scoreboard clock showing 12 hours, two baseballs on a stack of contracts. C: a balance scale, two baseballs on one side, a stack of cash that still sits below a chalk line on the other.
6. Add draft-specific checks to model/recompute.py where you add any number or phrase not already checked, then run python3 model/recompute.py and fix until ALL CHECKS PASS.

Report: the title, the dek, word count, the recompute result, and the three cover file paths.

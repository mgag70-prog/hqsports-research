# Cover prompt: cfb-grading-2026

Installed December 11, 2026: option B, the penalty flag and football on a frosted field, the top-ranked of three. A and C are in `figures/cover-options/` with the ranking in its README.

Built by `python3 figures/cover-options/build_options.py cover` from `figures/cover.json` and `raw/cover-background.png`. `tools/compose_cover.py` was not used for the composition: its panel layout would not reproduce it.

- **Model:** fal-ai/nano-banana-pro, generation (not an edit).
- **Seed and request:** 7802, 01a26554-a582-7432-b851-de18037f496f.
- **Background:** raw/cover-background.png, 2752x1536, a copy of raw/cover-options/option-B-background.png, as returned, with no edit.
- **Cost:** $0.15 for B. The three options cost $0.45 together at list price, not checked against the fal dashboard.
- **Prompt:** the subject and the full prompt as sent are under Option B in `cover-options/prompts.md`.
- **Cover line:** Two byes. Bottom-20 budgets.
  - Two lines in both formats, verbatim in draft.md under "Not for publication". The "20" is composited type, not model output.
  - Numerals are Charter Bold (lining figures), scaled to Georgia Bold's "O". The words stay in Georgia Bold.
- **Composition:** full-bleed, bottom gradient scrim in deep navy, wordmark top left, red rule, first line in paper and second in red. Square cropped from x 0.30. The wide headline is held to 50% of the width.
- **Checked:** no letters, numbers, logos, people or field markings at full resolution; the football is plain brown leather with white laces. Wide type runs from 96,89 to 689,536, inside the X-card safe zone of 93,84 to 1103,548. Both installed files are byte-identical to `cover-options/option-B-*.png`; recompute.py checks this.

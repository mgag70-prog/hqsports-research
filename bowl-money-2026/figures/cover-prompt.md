# Cover prompt: bowl-money-2026

Installed December 18, 2026: option A, the empty stadium at dusk, picked by Matt from three. B and C are in `figures/cover-options/` with the ranking in its README.

Built by `python3 figures/cover-options/build_options.py cover` from `figures/cover.json` and `raw/cover-background.png`. `tools/compose_cover.py` was not used for the composition: its panel layout would not reproduce it.

- **Model:** fal-ai/nano-banana-pro, generation (not an edit).
- **Parameters:** aspect_ratio 16:9, resolution 2K, num_images 1, output_format png.
- **Seed and request:** 8201, 01a28994-d842-7940-a7d4-04efc3a8a8a3.
- **Background:** raw/cover-background.png, 2752x1536, a copy of raw/cover-options/option-A-background.png, as returned, with no edit.
- **Cost:** $0.15 for A. The three options cost $0.45 together at list price, not checked against the fal dashboard.
- **Prompt:** the subject and the full prompt as sent are under Option A in `cover-options/prompts.md`. It says "a warm subtropical city" where the brief said Florida, because the house subject check rejects place names.
- **Cover line:** $8.2 million bowl. $1.9 million at stake.
  - Two lines in both formats, verbatim in draft.md under "Not for publication". The figures are composited type, not model output.
  - Numerals are Charter Bold (lining figures), scaled to Georgia Bold's "O". The dollar sign and the words stay in Georgia Bold.
- **Composition:** full-bleed, bottom gradient scrim in deep navy, wordmark top left, red rule, first line in paper and second in red. Square cropped from x 0.22. The scrim solved to 0.70 wide and 0.57 square.
- **Checked:** no letters, numbers, logos or people, looked at as a 1400 px copy of the background; the stadium is generic, the board at the right edge is blank and the field has no markings. Wide type runs from 96,89 to 1002,535, inside the X-card safe zone of 93,84 to 1103,548. Both installed files are byte-identical to `cover-options/option-A-*.png`; recompute.py checks this.

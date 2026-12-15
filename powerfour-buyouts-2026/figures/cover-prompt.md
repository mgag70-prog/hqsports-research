# Cover prompt: powerfour-buyouts-2026

Installed December 4, 2026: option A, the empty office, the top-ranked of three. B and C are in `figures/cover-options/` with the ranking in its README.

Built by `python3 figures/cover-options/build_options.py cover` from `figures/cover.json` and `raw/cover-background.png`. `tools/compose_cover.py` was not used for the composition: its panel layout would not reproduce it.

- **Model:** fal-ai/nano-banana-pro, generation (not an edit).
- **Parameters:** aspect_ratio 16:9, resolution 2K, num_images 1, output_format png.
- **Seed and request:** 7601, 01a24138-18fc-7ff2-917c-1c5d1b8dd72d.
- **Background:** raw/cover-background.png, 2752x1536, a copy of raw/cover-options/option-A-background.png, as returned, with no edit.
- **Cost:** $0.15 for A. The three options cost $0.45 together at list price, not checked against the fal dashboard.
- **Prompt:** the subject and the full prompt as sent are under Option A in `cover-options/prompts.md`.
- **Cover line:** $122.7 million. One bill is certain.
  - Two lines in both formats, verbatim in draft.md under "Not for publication". The "122.7" is composited type, not model output.
  - Numerals are Charter Bold (lining figures), scaled to Georgia Bold's "O". The dollar sign and the words stay in Georgia Bold.
- **Composition:** full-bleed, bottom gradient scrim in deep navy, wordmark top left, red rule, first line in paper and second in red. Square cropped from x 0.41. The wide headline is held to 64% of the width so the type is the size it was with the first, longer cover line. The scrim solved to 0.79 wide and 0.25 square (headline band p95 78 in both, at the ceiling of 78).
- **Checked:** no letters, numbers, logos or faces at full resolution; the stadium through the window is generic; the football is plain brown leather with white laces. Wide type runs from 96,89 to 860,525, inside the X-card safe zone of 93,84 to 1103,548. Both installed files are byte-identical to `cover-options/option-A-*.png`; recompute.py checks this.

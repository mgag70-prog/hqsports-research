# Cover prompt: licensed-to-ill-40-2026 (Off the Field)

Installed November 28, 2026: option C, the gold record over the ledger (all three options are in `figures/cover-options/`). The background is option C as generated; the composition mirrors it.

Built by `python3 figures/cover-options/build_options.py cover` from `figures/cover.json` and `raw/cover-background.png`. `tools/compose_cover.py` was not used for the composition: its panel layout would not reproduce it.

- **Model:** fal-ai/nano-banana-pro, fresh generation.
- **Parameters:** aspect_ratio 16:9, resolution 2K, num_images 1, output_format png.
- **Seed and request:** 9603, 01a22515-334c-75a3-9c2d-55c4e802b500.
- **Background:** raw/cover-background.png, 2752x1536, md5 397af1ed6ea6cb6f97bfaec70cdd4aae, a copy of raw/cover-options/option-C-background.png.
- **Cost:** $0.15 for C; the three options cost $0.45 together at list price (not checked against the fal dashboard). Installing generated nothing new.
- **Prompt:** the subject and the full prompt as sent are under Option C in `cover-options/prompts.md`.
- **Cover line:** 79 days. Then 28 years.
  - Two lines in both formats, verbatim in draft.md, its own line at the end of "The next nine million: 28 years".
- **Wordmark:** LEDGER & WHISTLE · OFF THE FIELD, from cover.json's "wordmark" field (new in tools/compose_cover.py on November 28; the default is unchanged). Same size, tracking and position as the house wordmark.
- **Figures:** "79" and "28" are Charter Bold lining figures scaled to Georgia Bold's "O"; the words are Georgia Bold.
- **Composition:**
  - Full-bleed, mirrored so the type sits under the telephone and off the lamp base. Wordmark top left, red rule; the first line in paper and the second in red.
  - The wide headline is held to 21% of the frame, the square headline to 66%.
  - The square is cropped from x 0.04, not option C's 0.16, so the longer wordmark ends left of the frame; the lamp falls outside the square.
  - Bottom gradient scrim in deep navy: 0.25 wide (headline band mean 16.3, p95 36), 0.25 square (mean 16.2, p95 47).
- **Checked:**
  - **Marks:** no letters, numbers, faces or logos seen. The disc label, the plate under it, the ledger pages and the telephone keys are blank. Telephone viewed at full resolution, the rest at a little over half.
  - **Safe zone:** in the wide, all type runs from 96,89 to 454,530 and the wordmark from 96,89 to 454,100, inside the X-card safe zone of 93,84 to 1103,548. The square has no X-card zone in the builder; its wordmark runs from 76,153 to 690,171 and all type from 75,153 to 776,997 of 1080, inside the 7% margin on every side.
  - **Files:** `cover-fal-1200x630.png` and `cover-fal-1080x1080.png`. They differ from `cover-options/option-C-*.png`, which keep the house wordmark and the 0.16 crop.

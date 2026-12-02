# Cover prompt: lockout-countdown-2026, lockout day

Installed December 2, 2026: option B2, the ballpark entrance gate. It replaced week 1's option A (the chained door), which was installed earlier the same day; A's files are still in `figures/cover-options/`.

Built by `python3 figures/cover-options/build_options.py cover` from `figures/cover.json` and `raw/cover-background.png`, the same way weeks 1 to 4 were. `tools/compose_cover.py` was not used for the composition: its panel layout would not reproduce it, and its build refuses this piece because `cover.json` names another builder.

- **Model:** fal-ai/nano-banana-pro, generation (not an edit).
- **Parameters:** aspect_ratio 16:9, resolution 2K, num_images 1, output_format png.
- **Seed and request:** 7505, 01a23720-ee16-7082-bef7-238fdd89c28c.
- **Background:** raw/cover-background.png, 2752x1536, a copy of raw/cover-options/option-B2-background.png, as returned, with no edit.
- **Cost:** $0.15 for B2. The piece's five generated options (B, B2, C, D, E) cost $0.75 together at list price, not checked against the fal dashboard.
- **Prompt:** the subject and the full prompt as sent are under Option B2 in `cover-options/prompts.md`.
- **Cover line:** Locked out. $2.3 billion in.
  - Two lines in both formats, verbatim in draft.md on its own line in "The money on the way in". The "2.3" is composited type, not model output.
  - Numerals are Charter Bold (lining figures), scaled to Georgia Bold's "O". The dollar sign and the words stay in Georgia Bold.
- **Composition:**
  - Full-bleed, with a bottom gradient scrim in deep navy and the wordmark top left.
  - Red rule; the first line in paper and the second in red.
  - Wide: default headline width; the type ends left of the baseball and below the padlock.
  - Square: cropped from x 0.84 so the padlock and the baseball are both in frame, with the headline held to 62% of the width so it ends left of the ball.
  - The scrim solved to 0.43 in the wide format and 0.55 in the square (headline band p95 78 in both, at the ceiling of 78).
- **Checked:**
  - **Marks:** no letters, numbers, logos or faces. I looked at the padlock, both pillar tops, the lit panels at the top corners and the baseball at full resolution; the brick and the gate are blank and there are no ticket windows.
  - **Brief:** wrought-iron gate between red-brick pillars, chain and padlock, dark concourse and a strip of lit grass through the bars, one baseball on the pavement. No chain-link anywhere. The padlock sits at mid-height, not upper middle, and the light reads as night more than dawn.
  - **Venue:** a generic brick entrance, not a recognizable ballpark.
  - **Baseball:** white leather with red stitching, unmarked.
  - **Safe zone:** the wide type runs from 96,89 to 905,539, inside the X-card safe zone of 93,84 to 1103,548.
  - **Match:** both installed files are byte-identical to `cover-options/option-B2-*.png`; recompute.py checks this.

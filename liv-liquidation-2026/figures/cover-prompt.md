# Cover prompt: liv-liquidation-2026

Installed November 20, 2026: option E, the chained gate in daylight (all five options are in `figures/cover-options/`). It replaces option C, the red door, which was installed earlier the same day. The background is an edit of option A's background, not a fresh generation.

Built by `python3 figures/cover-options/build_options.py cover` from `figures/cover.json` and `raw/cover-background.png`, the same way cbb-revenue-share-2026's cover was. `tools/compose_cover.py` was not used for the composition: its panel layout would not reproduce it, and its build refuses this piece because `cover.json` names another builder.

- **Model:** fal-ai/nano-banana-pro/edit, with option A's background as the input image. A itself was a fresh generation from fal-ai/nano-banana-pro (seed 9301, request 01a1f92c-1d77-7af0-be1c-759d1d666461).
- **Parameters:** aspect_ratio 16:9, resolution 2K, num_images 1, output_format png.
- **Seed and request:** 9312, 01a1f948-7f03-77b3-9ec7-e8b35e54d15f.
- **Background:** raw/cover-background.png, 2752x1536, md5 d672baff…, a copy of raw/cover-options/option-E-background.png.
- **Cost:** $0.15 for the edit, on top of $0.15 for A; the five options cost $0.75 together. Installing generated nothing new.
- **Prompt:** the edit instruction and the full prompt as sent are under Option E in `cover-options/prompts.md`; A's are under Option A.
- **Cover line:** The door is closed.
  - Two lines in both formats ("The door" / "is closed."), verbatim in draft.md in "What the way back cost".
- **Figures:** the line has no digits, so all of it is Georgia Bold, the house headline face; the Charter Bold lining-figure path in `build_options.py` doesn't fire.
- **Composition:**
  - Full-bleed, mirrored (nothing in the image to reverse) so the lantern sits right of the wordmark and the bag sits right of the type.
  - Wordmark top left, red rule; the first line in paper and the second in red.
  - The square is cropped from x 0.38.
  - Bottom gradient scrim in deep navy at its maximum, 0.96, in both formats. On a midday scene that still left the headline band over the house ceiling (p95 127 wide, 110 square), so the type band is darkened locally on top of it: 0.45 wide (band mean 44.4, p95 78), 0.35 square (mean 49.2, p95 78). Both are at the ceiling, not under it.
- **Checked:**
  - **Marks:** at full resolution there are no letters, numbers, faces or logos. The padlock has fine horizontal ridges and no engraving, the tan leather bag has no maker's mark, the club heads are unmarked and the two balls are blank.
  - **Place:** the clubhouse through the bars carries no name or sign and is the generic building from A; no recognizable real club or course, and no people.
  - **Colors:** blue sky, green turf, tan leather, grey stone, with navy from the scrim; no tour or team colors are meant.
  - **Safe zone:** the wide type runs from 96,89 to 606,524, inside the X-card safe zone of 93,84 to 1103,548.
  - **Match:** both installed files are byte-identical to `cover-options/option-E-*.png`.

The scrim and the local darkening take the left half and the bottom of the frame to navy, so the daylight shows only in the upper right. D and E are the brightest of the five options and the only two that needed local darkening to meet the ceiling (see the D and E section of `cover-options/README.md`).

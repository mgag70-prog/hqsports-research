# Cover options: bowl-money-2026

Three full-bleed options, generated December 18, 2026 with fal-ai/nano-banana-pro, $0.15 each, $0.45 at list price (not checked against the fal dashboard). Cover line on all three: "$8.2 million bowl. $1.9 million at stake." Prompts, seeds and request ids are in `prompts.md`. Rebuild with `python3 build_options.py build`. Matt picked A; it's installed as `figures/cover-fal-*.png`.

## Ranking

1. **A, the empty stadium at dusk** (seed 8201). Installed. The only one that reads as a Florida bowl game at a glance: palms over the upper deck, one floodlight on, every seat empty, a block of red seats for the accent. The wide scrim is the heaviest of the three (0.70) because the lit grass sits behind the headline, and the red seats end up partly behind the first line. The square, cropped from x 0.22, is the best single file of the six.
2. **C, the seats in the rain** (seed 8203). The strongest photograph and the cleanest type. It ranks second because wet seats and a blank card could front any story about an empty stadium; nothing in it says bowl or money. In the wide file the card sits just above the end of the first line. Square cropped from x 0.30, which keeps the red seat and the card.
3. **B, the football on the citrus crates** (seed 8202). The most literal about the Citrus Bowl, and the oranges show between the slats in the square. The model put the crates in the middle of the frame, not the right half as asked, so in the wide file the headline runs across the lower crates and hides the oranges. Square cropped from x 0.21. A regeneration with the stack pushed right would fix the wide file; I didn't spend on one.

## Checked on each background

- No letters, numerals, logos, team marks or people on any of the three, looked at as 1400 px copies of the 2752x1536 originals.
- A: the stadium is generic. The prompt said "a warm subtropical city" where the brief said Florida, because the house subject check rejects place names. The dark board at the right edge is blank and the field has no markings.
- B: the football is plain brown leather with white laces and no stripes or marks. The crates are bare wood and the lockers carry no plates.
- C: the card is blank and the seats carry no numbers. The red seat is plain.
- All six composed files pass the scrim targets, and the wide type sits inside the X-card safe zone (96,89 to 1002,535 on all three; zone 93,84 to 1103,548).

## How A was installed

To switch to another option: copy the chosen `raw/cover-options/option-X-background.png` to `figures/raw/cover-background.png`, write `figures/cover.json` with `"builder": "cover-options"`, the option's `square_crop_x` and the headline, then run `python3 build_options.py cover`. `model/recompute.py` checks the headline in cover.json once it exists.

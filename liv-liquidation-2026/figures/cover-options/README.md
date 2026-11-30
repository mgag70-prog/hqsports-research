# Cover options: liv-liquidation-2026

Three full-bleed options generated on November 20, 2026 by `build_options.py` (fal-ai/nano-banana-pro, fresh generations, no edits), seeds 9301 to 9303, $0.15 each, $0.45 in all. Prompts, seeds and request ids are in `prompts.md`. The style line is the poster one from cbb-revenue-share-2026 with a golf line in place of the basketball one (plain white dimpled ball with no printing, plain flags, a generic building that belongs to no real club) and the house no-text, no-logo, no-people rules appended.

**Option E is installed** (November 20, Matt's pick, replacing C, which was installed earlier the same day) as `figures/cover-fal-1200x630.png` and `figures/cover-fal-1080x1080.png`, built by `build_options.py cover` from `figures/cover.json`; both files are byte-identical to `option-E-*.png`. The record is in `figures/cover-prompt.md`. The ranking below covers A, B and C and was written before D and E existed; D and E are described in their own section at the end.

Every option carries the cover line "The door is closed." (verbatim in draft.md, end of the third paragraph of "What the way back cost"), composited in code: wordmark top left, red rule, "The door" in paper and "is closed." in red, a bottom gradient scrim in deep navy. All of it is Georgia Bold, the house headline face.

**Lining figures.** The cover line has no digits, so nothing on these covers is set in Charter Bold. The lining-figure code from cbb-revenue-share-2026 is still in `build_options.py` and sets any digit run in Charter Bold scaled to Georgia Bold's cap height, so a different cover line with a figure in it would come out right without another change.

All six files met the house luminance ceiling under the type from the scrim alone (headline band p95 at most 78; no local darkening fired), and the wide type sits inside the X-card safe zone on all three.

## Ranking

1. **C, the red door.** An arched clubhouse door painted brick red, shut, an iron padlock and hasp across it under one hanging lamp, a leather golf bag left leaning on the stonework with a few balls on the step. It's the cover line as a picture, it's the only one of the three with a big block of color, and it reads at thumbnail size. The cost: the type sits over the lower half of the door in the wide, and in the square the spilled balls show behind the "T" and "h" of "The door" (dimmed by the scrim, still visible). House defaults, no overrides. Seed 9303.
2. **A, the chained gate.** Black iron club gates chained shut with a brass padlock, an empty drive and a dark clubhouse behind the bars, a red lantern on the gatepost. The cleanest ground for the type and the most "locked out" of the three. It's mirrored (nothing in the image to reverse) because the lantern came back exactly under the wordmark; mirrored, it glows on the right. One stray ball on the drive sits behind "is" in the wide. The square is cropped from x 0.38 so the padlock stays in frame and the ball doesn't. It's quieter than C: mostly navy, with the red as a small accent. Seed 9301.
3. **B, the roped-off tee.** A white ball on a tee in a pool of light, a red rope strung across in front of it, a red band of sunset on the horizon. The simplest and most graphic image, and the square is the best square of the set. The wide is the weak one: the lit turf sits where the type goes, so the scrim runs at 0.65 and the headline is held to 0.36 of the frame width to stay left of the ball, which makes it the smallest type of the three. It also says "closed" with a rope, not a door. Seed 9302.

## What was checked

- Full-resolution crops on November 20: no letters, numbers, faces or logos in any of the three. A's padlock has plain horizontal ridges and no engraving. C's golf bag is plain dark leather with no maker's mark, and its club heads are unmarked. The balls in all three are white, dimpled and blank.
- No people. A's clubhouse and C's doorway are generic; neither is a recognizable real club or course.
- B's rope and posts carry nothing. There is no flag, pin or tee marker with printing in any image.
- Colors are navy, brick red, brass and white; no tour or team colors are meant, and there are no marks.
- Scrim strengths, wide and square: A 0.39 and 0.47, B 0.65 and 0.25, C 0.25 and 0.27. Headline band p95 after the scrim: A 74 and 63, B 78 and 41, C 67 and 78.
- Wide type runs from 96,89 to 606,524 on A and C and to 523,524 on B, inside the X-card safe zone of 93,84 to 1103,548.
- `build_options.py build` reported no overlay text missing from draft.md.
- `contact-sheet.png` is in `.gitignore` (added November 20); `figures/raw/` is covered by the repo-wide `*/figures/raw/` rule. FAL_KEY was read from the environment and is not written anywhere.

## Options D and E: the chained gate in daylight (added November 20; E is installed)

Two edits of option A's background (`fal-ai/nano-banana-pro/edit`, seeds 9311 and 9312, $0.15 each, $0.30 for the pair; $0.75 for all five options). Same gate, pillars and framing as A, moved to bright midday: blue sky, green fairway and the clubhouse visible through the bars, with a tan leather golf bag full of clubs standing on the drive in front of the locked gate and white balls at its base. Both use one prompt; only the seed differs. Prompts and request ids are under Option D and Option E in `prompts.md`. Like A, both are mirrored so the lantern sits right of the wordmark, and both squares are cropped from x 0.38.

E is the installed cover: `figures/cover.json`, `cover-prompt.md`, `raw/cover-background.png` and both `cover-fal-*.png` files now describe E, not C.

**Type on a bright scene.** The bottom scrim ran to its maximum (0.96) on all four files and still left the headline band over the house ceiling (p95 110 to 133 against 78), so the type band was darkened locally on top of it, at the smallest strength that met the ceiling:

| File | Scrim | Band p95 after scrim | Local darkening | Band mean / p95 after |
|---|---|---|---|---|
| D wide | 0.96 | 133 | 0.50 | 43.3 / 76 |
| D square | 0.96 | 122 | 0.45 | 46.3 / 76 |
| E wide | 0.96 | 127 | 0.45 | 44.4 / 78 |
| E square | 0.96 | 110 | 0.35 | 49.2 / 78 |

All four meet the ceiling (mean at most 50, p95 at most 78) and the type reads cleanly. The cost is that the left half and the bottom of each frame go to navy, so the daylight survives only in the upper right: sky, stone pillar, the bag and the hedge. The wide type runs from 96,89 to 606,524, inside the X-card safe zone.

**D against E.**

- **D (seed 9311):** the bag is larger and stands further from the padlock, with three balls at its base, so in the wide it reads at thumbnail size and sits clear of the type. In the square the bag's base and the balls fall behind the scrim and the "r" of "door" touches the bag.
- **E (seed 9312):** the bag is smaller and closer to the gate with two balls, a little hazier sky. It's the quieter wide, but the better square: the bag and both balls sit clear above the type.

I'd take D for the wide and E for the square if they could be mixed; as a pair from one background, D. Against C, both are brighter and more literal about golf, and both lose more of their picture to the scrim than C does.

**Checked at full resolution** (bag, padlock, lantern, clubhouse, pillars, in both): no letters, numbers, logos or faces. The padlocks have fine horizontal ridges and no engraving; the bags are plain tan leather with no maker's mark; the club heads are unmarked; the balls are blank; the clubhouse carries no name or sign and is the generic building from A, not a recognizable club. No people. `figures/raw/` and `contact-sheet.png` are gitignored; the sheet now shows all five options. FAL_KEY was read from the environment and is not written anywhere.

# Cover options: lockout-countdown-2026, lockout day

Six full-bleed options, all carrying the cover line "Locked out. $2.3 billion in." (verbatim in draft.md), composited in code with the wordmark at top left, a red rule, the first line in paper and the second in red, and a bottom gradient scrim in deep navy. The numerals are Charter Bold lining figures. Each has a 1200x630 and a 1080x1080 file.

**B2 is installed** as `figures/cover-fal-*.png` as of December 2, 2026, recorded in `figures/cover.json` and `figures/cover-prompt.md`. It replaced A, which had been installed that morning. `build_options.py cover` reproduces both installed files byte for byte.

## Seeds and costs

| Option | Picture | Seed | Request | Generated | Cost |
|---|---|---|---|---|---|
| A | Chained clubhouse door | 7101 | 01a1aa05-b782-7f82-8fd2-055c8a59f06a | November 4, 2026, for week 1; reused | $0.00 here ($0.15 then) |
| B | Padlocked chain-link gate, ball on the infield dirt | 7501 | 01a23717-95f8-7363-86ff-1716bc288e0e | December 2, 2026 | $0.15 |
| B2 | Ballpark entrance: iron gate between brick pillars, chained, ball on the plaza | 7505 | 01a23720-ee16-7082-bef7-238fdd89c28c | December 2, 2026 | $0.15 |
| C | Bat rack chained and padlocked | 7502 | 01a23717-9652-75b0-8110-b6fe1442cf75 | December 2, 2026 | $0.15 |
| D | Turnstiles wrapped in chain | 7503 | 01a23717-9697-76d0-93e6-87792d01532f | December 2, 2026 | $0.15 |
| E | Row of padlocked lockers, blank nameplates | 7504 | 01a23717-96d9-7b61-bd58-284aa75e52e6 | December 2, 2026 | $0.15 |

B to E and B2 are fal-ai/nano-banana-pro, one image each, $0.75 in all at list price ($0.60 for B to E, then $0.15 for B2), not checked against the fal dashboard. Prompts as sent are in `prompts.md`; A's is in `week-01/figures/cover-options/prompts.md`.

## Ranking

**B2 (installed).** A redo of B's idea at a ballpark's front gate: a wrought-iron gate between red-brick pillars, chain and padlock, a strip of lit outfield grass through the bars, one baseball on the plaza. It keeps what made B work, the lock in front and the game beyond it, loses the chain-link, and lets the wide headline run at full size. The padlock is small and sits at mid-height, and the light reads as night more than dawn. Chosen over the five ranked below, which were ranked before it existed.

1. **B, the gate.** The only option that shows both halves of the story: the lock in front and the game, one lit baseball on the dirt, on the far side of the fence. It reads as "locked out" at thumbnail size. The cost is type size in the wide format: the headline is held to 58% of the frame width so it ends left of the ball. In the square the chain passes behind the wordmark.
2. **D, the turnstiles.** The most graphic of the five: two brick red posts, heavy chain, hard light, and the best square in the set. It says "closed to fans" more than "players locked out", which is a slightly different story. In the wide format the first line crosses the foot of the left post.
3. **A, the chained door (installed).** Still the plainest picture of a lockout and the one the series has already used in week 1's options. Nothing wrong with it; B and D are simply fresher and brighter.
4. **E, the lockers.** The closest to the players' side of it, and the blank nameplates are a good detail, but the padlocks are small and the picture needs a second look to read. The model added a baseball on the bench, which wasn't asked for. Mirrored so the ball sits right of the type.
5. **C, the bat rack.** Handsome, but it reads as equipment storage before it reads as a lockout, and the headline covers the lower half of the bats in the wide format.

## What was checked

- Full-resolution crops of every padlock, the nameplates in E and both new baseballs on December 2: no letters, numbers, logos or faces. The padlocks are plain brass; one in D has faint surface scuffing that doesn't resolve into characters. E's nameplates are blank. No recognizable real venue, no people.
- Baseballs (A, B, E) are white leather with red stitching, unmarked. C and D have no ball.
- Red appears only as house brick red (door, dirt, wall, posts, bench); no team's color scheme.
- B2, checked the same way on December 2: padlock, pillar tops, the lit panels at the top corners and the ball are blank; no chain-link, no ticket windows. Both B2 files meet the luminance ceiling, and its wide type is inside the safe zone at 96,89 to 905,539.
- All ten files for A to E meet the house luminance ceiling under the type (headline band p95 at most 78). D's wide file and both of E's needed the local band darkening on top of the scrim.
- The wide type is inside the X-card safe zone (93,84 to 1103,548) on all five: 96,89 to 905,539, and 96,89 to 786,537 on B.
- `contact-sheet.png` and `figures/raw/` are gitignored by the lockout-countdown rules.

## Settings

- Square crops (`square_crop_x`): 0.22 on all five.
- B wide: `headline_max_width` 0.58, to keep the type off the baseball.
- B2: square crop 0.84 and square `headline_max_width` 0.62, so the padlock and the ball are both in the square and the type ends left of the ball. At 0.22 the square cut off both.
- D: `band_boost`. E: `band_boost` and `flip` (mirrored; there is no text in the image to reverse).
- To install another option: copy its background from `figures/raw/cover-options/` to `figures/raw/cover-background.png`, put its seed, request, subject and settings in `figures/cover.json`, run `build_options.py cover`, and update `cover-prompt.md`. recompute.py's cover check expects option B2 and compares the installed files with it.

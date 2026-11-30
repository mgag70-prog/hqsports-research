# The Sunday Recap image

Reusable image for "The Sunday Recap", the Sunday Ledger & Whistle Note. Built November 22, 2026 by `build_recap.py`, modeled on `../header/build_header.py`, with the house scrim, shadow and fal.ai helpers imported from `tools/compose_cover.py`. Four background options, each as `option-X-1200x630.png` and `option-X-1080x1080.png`. `contact-sheet.png` shows all eight (gitignored, 12 MB).

Every word is set in code. The model drew no letters:
- "THE SUNDAY RECAP" is Georgia Bold caps in paper #F7F5F0, on two lines.
- A 72x4 red #D4553D rule sits under it.
- "The week in five numbers" is Georgia in paper.
- The date line is Georgia in paper at 78%, with its numerals in Charter (lining figures). The macOS Georgia has only old-style figures, so this follows the cover builders: Charter digits scaled to Georgia's cap height.
- The "LEDGER & WHISTLE" wordmark is red, Georgia caps with the covers' tracking, top left.
- The scrim is house navy #16284A, solved per image.

## A new week

```
python3 notes/the-ledger/sunday-recap/build_recap.py build B --date "November 29, 2026"
```

`build` reads only `raw/option-X-background.png`. It never calls fal.ai; I ran it with `FAL_KEY` unset to confirm. Leave the letter off to rebuild all four. The date must read like "December 6, 2026": month in full, no ordinal ("December 1st, 2026" is refused). The layout doesn't depend on the date, so every week sits in the same place. The files are overwritten each time; `checks.json` records the date each option was last built with.

## Ranking

1. **B, still life (seed 6112). Recommended.** It is the house look: the same desk-and-baseball world as the Ledger header, so the Sunday Note reads as part of the set. The wide needed only the minimum scrim (0.25), so the photo is nearly unveiled, and it has the best contrast on every element (wordmark 4.6:1). The paper's columns are soft stripes and grey boxes, nothing that reads as writing. Weaker point: in the square, the title sits over the window frame and the scrim is heavier (0.75).
2. **C, scoreboard at dusk (seed 6113).** The flashy one, and the only one that says "numbers": the board shows an unlabeled bar chart in amber and brick red. The square is the best square of the four, with the type at the bottom over the dark field and the board clear above it. The wide carries a scrim floor of 0.90, so its left half is a flat navy panel and not a photo; see the note under Checks.
3. **D, editorial halftone (seed 6104).** Clean and modern, exactly on palette, and the safest for the no-text rule since it is pure geometry. It also looks least like the rest of Ledger & Whistle, which is photographic. The square crops out the cream halftone circle to keep the red bars off the title.
4. **A, newsprint front page (seed 6101).** The page itself came out well: bars, rules, blurred stripes and tinted boxes, no letterforms. But the page is bright, so the type needs a 0.61 to 0.64 scrim and sits on a navy field beside the page, not on it. The title's worst-case contrast is the lowest of the four (7.6:1, still well clear of 4.5).

## Seeds, requests and cost

Model `fal-ai/nano-banana-pro`, 16:9, resolution 2K, PNG, 2752x1536 returned. `FAL_KEY` was read from the environment and never printed or written.

| Option | Seed | Request id | Result | Cost |
|---|---|---|---|---|
| A | 6101 | 01a20672-a699-7340-b96d-9bc9f672a3cb | used | $0.15 |
| B (first try) | 6102 | 01a20672-a6de-7e83-8d08-678bd0d24fc1 | rejected: a blackletter nameplate on the folded paper that reads as a real newspaper's masthead | $0.15 |
| B | 6112 | 01a20673-5b2d-7821-b4e8-bf7dd19c6dee | used; prompt changed to an inside page with no nameplate | $0.15 |
| C (first try) | 6103 | 01a20672-a729-7072-931c-cbdf0a05502a | rejected on a strict reading: three pale marks at the aisle ends of the far stand, one of which could be a tiny standing figure at 4x; also unlit boards in the distance (no letterforms) | $0.15 |
| C | 6113 | 01a20674-5fec-7ea0-91e1-1abdd13c8e05 | used; prompt adds a deserted stadium and no other boards | $0.15 |
| D | 6104 | 01a20672-a76d-7133-a85d-5bbc4f3ea39a | used | $0.15 |

**Total: $0.90** for six images at the $0.15 list price. I haven't checked the figure against the fal dashboard.

The prompts as sent are in `raw/option-X-request.json` and print with `python3 notes/the-ledger/sunday-recap/build_recap.py prompt`. The rejected backgrounds and their records are in `raw/rejected/`.

## Checks

All eight files pass; `build` exits non-zero if any check fails. Luminance figures are mean / p95 (0 to 255) after the scrim. The type band (title, rule, subtitle, date) is held to the house band ceiling from `compose_cover.py`, 50 / 78. The strip under the wordmark is held to a tighter 44 / 50, because red on navy is about 3.5:1 at best and drops under 3:1 on lighter ground. Contrast is WCAG 2.x on the pixels under each element's ink, worst case (95th-percentile brightest background pixel).

| | A wide | A square | B wide | B square | C wide | C square | D wide | D square |
|---|---|---|---|---|---|---|---|---|
| Scrim strength | 0.61 | 0.64 | 0.25 | 0.75 | 0.90 | 0.65 | 0.25 | 0.25 |
| Type band | 39.9 / 77 | 38.3 / 77 | 21.0 / 36 | 41.9 / 78 | 35.9 / 42 | 28.5 / 31 | 37.6 / 52 | 39.3 / 52 |
| Under the wordmark | 26.5 / 27 | 27.3 / 28 | 17.2 / 18 | 33.0 / 37 | 35.0 / 36 | 44.0 / 48 | 27.1 / 37 | 25.5 / 31 |
| Title contrast | 7.6 | 8.4 | 15.0 | 7.4 | 12.9 | 14.7 | 10.9 | 11.0 |
| Subtitle | 15.5 | 15.3 | 16.9 | 12.7 | 14.0 | 14.9 | 11.2 | 11.6 |
| Date (78% paper) | 12.3 | 12.2 | 13.6 | 10.1 | 11.3 | 12.2 | 11.1 | 10.8 |
| Wordmark (red) | 4.2 | 4.1 | 4.6 | 3.7 | 3.7 | 3.1 | 3.8 | 4.0 |

- **Floors:** paper type 4.5:1, wordmark 3.0:1 (as on the header; the house red can't reach 4.5 on navy). C square's wordmark is the closest to its floor at 3.1, over dusk sky.
- **Clear space at 1x:** wide type spans x 96 to 623.5, y 95 to 468, inside the Substack X-card safe zone (x 94 to 1103, y 84 to 548). Square type keeps at least 64px left and 71px top; C square, with its block at the bottom, keeps 71px below.
- **Sizes:** every file is exactly 1200x630 or 1080x1080, checked with `magick` after writing.
- **C wide's scrim floor.** The model painted the dark left quarter of C as a flat black panel with a hard vertical edge, which showed as a seam behind "SUNDAY" at the solved scrim of 0.25. A floor of 0.90 turns the left half into one navy field and the seam is gone. The cost is that C wide is half panel, half photo.
- **No lettering, logos or faces.** I cut each used background into six full-resolution 918x768 tiles and looked at the four that hold the subject for A, B and C; the two left-hand tiles are the dark side, which I saw only in the 1400px review image. D I viewed as the review image plus one full-resolution tile, which is enough for flat geometry. What I found:
  - A: bars, rules, blurred stripes, halftone boxes. Faint show-through smudges at the top right corner of the page, not readable.
  - B (6112): the paper shows grey bars, empty boxes and stripes. The ball has stitching only, the cup and pencil are plain.
  - C (6113): the board shows bars only, with no digits. Three things a strict reader might ask about, each about 12px across in the 2752px source and 5px in the finished image: one small lit amber panel under the board, two small blue wall signs, and round discs on the seat ends. Zoomed 4x, none of them resolves into a letter, numeral or mark.
  - D: dots, bars and hairlines only.

## Files

- `build_recap.py`: `prompt`, `generate [A B C D] [--replace]`, `build [A B C D] [--date "..."]` and `sheet`. `generate --replace` moves the old background and its record to `raw/rejected/`, named by seed; change the seed in `OPTIONS` first.
- `checks.json`: every number in the table above, per option and format.
- `raw/` (gitignored, 43 MB): backgrounds as returned, one request record each, review JPEGs, `inspect/` crops and `rejected/`.
- `.gitignore` gained two lines, for `raw/` and `contact-sheet.png`. Nothing was staged or committed.

The script imports `ttc_face` from `liv-liquidation-2026/figures/cover-options/build_options.py` (to copy Charter out of its `.ttc`) and the contrast helpers from `../header/build_header.py`. If either file moves, `build` will fail at import.

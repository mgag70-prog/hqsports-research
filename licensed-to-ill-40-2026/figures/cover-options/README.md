# Cover options: licensed-to-ill-40-2026 (Off the Field)

Three full-bleed options generated on November 28, 2026 by `build_options.py` (fal-ai/nano-banana-pro, fresh generations, no edits), seeds 9601 to 9603, $0.15 each, $0.45 in all at list price (not checked against the fal dashboard). Prompts, seeds and request ids are in `prompts.md`. **Option C is installed** (November 28) as `figures/cover-fal-1200x630.png` and `figures/cover-fal-1080x1080.png`, with the wordmark "LEDGER & WHISTLE · OFF THE FIELD" and the square cropped from x 0.04 so the longer wordmark clears the frame; the record is in `figures/cover-prompt.md`. The option files here keep the house wordmark.

Every option carries the cover line "79 days. Then 28 years." (verbatim in draft.md, its own line at the end of "The next nine million: 28 years"), composited in code: wordmark top left, red rule, "79 days." in paper and "Then 28 years." in red, a bottom gradient scrim in deep navy. The numerals "79" and "28" are Charter Bold lining figures scaled to Georgia Bold's "O"; the words are Georgia Bold.

The style line is the lockout countdown one with the baseball and ballpark sentences taken out and two added: every sleeve, label, cassette, plaque and page is plain and unprinted, and no aircraft of any kind. Option A's subject says "brownstone stoop" without naming the borough, because the cover lint rejects place names.

## Ranking

1. **A, the crate on the stoop (seed 9601).** A wooden crate of records on a brownstone step at dusk, one blank cream sleeve leaning out, a red door behind. The blank sleeve is the brightest thing in the frame and reads as "the record" at thumbnail size, and the square is the best of the three. The wide headline is held to 26% of the frame to stay left of the crate, so the wide type is small, and the wordmark crosses a street-lamp pole in the wide.
2. **C, the gold record over the ledger (seed 9603).** A framed gold disc with a blank plate, an open empty ledger, a red-shaded desk lamp. It's the closest to the piece's argument, a certification hanging over the books. Mirrored so the type sits under the telephone and off the lamp base. The wide headline is held to 21% of the frame, the smallest type of the three, and the square crop cuts the lamp in half.
3. **B, the stereo on the fire escape (seed 9602).** A portable cassette stereo with a stack of clear cases and one red cassette. The largest wide type and a strong square, but it says 1986 and nothing about money, and in the wide the wordmark sits over the lit window (it passes the luminance check on the scrim, at 0.74).

## What was checked

- Each background viewed whole at a little over half resolution, plus full-resolution crops of A's crate, B's stereo and cassettes, and C's telephone: no letters, numbers, faces or logos. A's sleeve is blank and the door has no house number. B's stereo has unmarked dials and no brand; the cassette door has a small eject-arrow glyph, which is a symbol and not lettering. C's plate, disc label, ledger pages and telephone keys are blank. C's frame and A's door were looked at half-size only; look once more at whichever one you pick.
- No aircraft, no band likeness, no people, nothing from the album's cover art.
- All six files met the house luminance ceiling under the type from the scrim alone. Scrim, wide and square: A 0.44 and 0.25, B 0.74 and 0.32, C 0.25 and 0.25.
- Wide type sits inside the X-card safe zone of 93,84 to 1103,548: A runs 96,89 to 405,532; B 96,89 to 524,535; C 96,89 to 344,530.
- `build_options.py build` reported no overlay text missing from draft.md.
- FAL_KEY was read from the environment and is not written anywhere. `contact-sheet.png` and `figures/raw/` are gitignored.

## To install one

Copy `figures/raw/cover-options/option-X-background.png` to `figures/raw/cover-background.png`, write `figures/cover.json` with "builder": "cover-options", the option's seed, request id, subject, headline ["79 days.", "Then 28 years."], its `square_crop_x`, its wide `headline_max_width` (and for C, "flip": true and the square `headline_max_width`), then run `python3 figures/cover-options/build_options.py cover` and add `figures/cover-prompt.md`.

# Cover options: cubs-commitments-2026

Three full-bleed options generated on November 27, 2026 by `build_options.py` (fal-ai/nano-banana-pro, fresh generations, no edits), seeds 9501 to 9503, $0.15 each, $0.45 in all at list price (not checked against the fal dashboard). Prompts, seeds and request ids are in `prompts.md`. **Option A is installed** (November 27) as `figures/cover-fal-1200x630.png` and `figures/cover-fal-1080x1080.png`, built by `build_options.py cover` from `figures/cover.json`; the record is in `figures/cover-prompt.md`.

Every option carries the cover line "$240 million. Payroll down." (verbatim in draft.md, its own line at the end of "The 12 hours"), composited in code: wordmark top left, red rule, "$240 million." in paper and "Payroll down." in red, a bottom gradient scrim in deep navy. The numerals "240" are Charter Bold lining figures scaled to Georgia Bold's "O"; the dollar sign and the words are Georgia Bold.

## Ranking

1. **A, the ledger on the ivy wall (seed 9501).** A sheet of ruled ledger paper pinned to ivy-covered brick, a column of red bars stepping down the page, a baseball caught in the ivy. It's the only one that says both "Cubs" and "down" without a mark or a word, and the red bars read at thumbnail size. The wide headline is held to half the frame so it stays off the paper.
2. **C, the scale (seed 9503).** Two baseballs in the low pan, a banded stack of cash in the high pan, sitting under a chalk line on slate. The cleanest picture and the best square. It needs the piece's argument to explain the chalk line, and in the wide the headline is held to 34% of the frame, so the type is small.
3. **B, the clock (seed 9502).** A clock with both hands straight up over two baseballs on a stack of contracts, an empty ballpark behind. Without numerals the clock can't say "12 hours", so it reads as midnight. The wide type is the smallest of the three, and in the square the headline's first line crosses the bottom of the contract stack.

## What was checked

- Each background viewed as a crop of the subject at a little over half resolution on November 27: no letters, numbers, faces or logos. A's ledger page has ruled lines and red bars and no writing. B's clock dial has plain tick marks, no numerals and no maker's name. C's banknotes are seen edge-on with a blank red band. All baseballs are white with red stitching and no printing. I did not go over every pixel at full size; look once more at whichever one you pick.
- No people. A's ivy and brick are generic outfield wall; B's ballpark is empty, dark and carries no signs.
- All six files met the house luminance ceiling under the type from the scrim alone. Scrim, wide and square: A 0.53 and 0.25, B 0.25 and 0.25, C 0.25 and 0.49.
- Wide type sits inside the X-card safe zone of 93,84 to 1103,548: A runs 96,89 to 688,541; B and C run 96,89 to 500,535.
- `build_options.py build` reported no overlay text missing from draft.md.
- FAL_KEY was read from the environment and is not written anywhere. `contact-sheet.png` and `figures/raw/` are gitignored.

## To install one

Copy `figures/raw/cover-options/option-X-background.png` to `figures/raw/cover-background.png`, write `figures/cover.json` with "builder": "cover-options", the option's seed, request id, subject, headline ["$240 million.", "Payroll down."], its `square_crop_x` and its wide `headline_max_width`, then run `python3 figures/cover-options/build_options.py cover`.

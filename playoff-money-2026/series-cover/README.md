# Series cover: CFB Playoff Money

Wednesdays, December 9, 2026 to January 27, 2027. One background for the whole run; each week only the cover line changes.

Wordmark, top left: `LEDGER & WHISTLE · CFB PLAYOFF MONEY`, from `cover.json` ("wordmark"). Sample line on the options: "$116 million. Not all of it stays."

## A week's cover

```
python3 playoff-money-2026/series-cover/build_series.py cover playoff-money-2026/week-01-bracket '$116 million. Not all of it stays.'
```

Single quotes, so the shell leaves the dollar sign alone. The command:

- reads `raw/option-X-background.png` and never calls fal.ai;
- writes `figures/cover-fal-1200x630.png`, `figures/cover-fal-1080x1080.png` and `figures/cover.json` in the piece folder;
- breaks the line after each sentence, or wherever you put ` | `; one to three lines;
- uses the option named in `cover.json` ("option", now A) unless you pass `--option B`;
- stops if the type leaves the X-card safe zone, or if the ground behind the type can't be brought under the house luminance ceiling (50 mean, 78 at the 95th percentile);
- prints a note, and carries on, if the line isn't verbatim in the piece's `draft.md`.

A long line sets smaller, because each option caps the wide headline's width (46% of the frame on A, 52% on the others) to keep it off the subject.

The option A and B backgrounds in `raw/` are committed, so the command works on any clone. The C and D backgrounds and `contact-sheet.png` are gitignored by the `.gitignore` in this folder; the root `.gitignore` ignores `playoff-money-2026/*/raw/` and makes an exception for this folder's `raw/`. I haven't run git, so check `git status` shows the two backgrounds before you commit.

## Ranking

1. **A, football on banded cash in the tunnel.** It says "playoff money" with no caption, the gold light is the only color, and the left half is dark enough that the type needs the lightest scrim of the four. Passes with no local darkening in either format.
2. **B, confetti on an empty field.** Reads as a title game with nobody in it. The model added a football on the turf, which I didn't ask for; it's plain brown with white laces. The wide version needs the headline band darkened a little over the grass and yard lines, and the top-left scrim covers the floodlight.
3. **D, snowy stadium from above.** Good atmosphere, and the square is clean. Two problems: at full size the field has yard-line numerals you can read (10 to 50), which breaks the no-numerals rule, though at 1200 px they are a few pixels tall; and the stands read as snow-covered more than full.
4. **C, ledger and football in the press box.** Breaks the brief. The field through the window has blurred players and a full crowd in gold and red, plus a blurred scoreboard, and the ball has white stripes. No face or letter is legible. It also composes badly: the ledger sits in the lower third, so the type covers most of it.

Smaller things: on A the top note of each bundle shows blurred banknote printing; nothing is legible at any size I checked. None of the four shows a logo, a trophy or a recognizable stadium.

C and D would each need a new background to meet the rules in full ($0.15 each). I didn't regenerate; the four calls below are the only ones made.

## Checks on the sample builds (December 9, 2026)

| Option | Format | Scrim | Behind headline (mean/p95) | Behind wordmark | Local darkening | Type box, wide (safe zone 93,84 to 1103,548) |
|---|---|---|---|---|---|---|
| A | 1200x630 | 0.39 | 14.7/21 | 39.8/77 | none | 96,89 to 641,536 |
| A | 1080x1080 | 0.68 | 17.6/29 | 30.0/77 | none | |
| B | 1200x630 | 0.96 | 27.6/78 | 21.4/26 | 0.30 | 96,89 to 713,538 |
| B | 1080x1080 | 0.71 | 17.9/37 | 42.5/78 | none | |
| C | 1200x630 | 0.96 | 34.1/74 | 18.5/19 | 0.45 | 96,89 to 713,538 |
| C | 1080x1080 | 0.96 | 31.0/75 | 18.5/19 | 0.50 | |
| D | 1200x630 | 0.96 | 26.4/77 | 18.5/19 | 0.25 | 96,89 to 713,538 |
| D | 1080x1080 | 0.25 | 20.1/43 | 28.7/32 | none | |

Numerals are Charter Bold (lining figures) scaled to Georgia Bold's cap height; the rest of the line is Georgia Bold.

## Backgrounds

Model `fal-ai/nano-banana-pro`, 16:9, 2K, PNG, one image per request, generated December 9, 2026. Each came back 2752x1536. Full prompts are in `prompts.md`.

| Option | Seed | Request id | Cost |
|---|---|---|---|
| A | 7701 | 01a25b70-053d-7c30-998c-31d17c104b41 | $0.15 |
| B | 7702 | 01a25b70-058a-7f02-938d-bda515325203 | $0.15 |
| C | 7703 | 01a25b70-05d7-7a01-bc24-89f186ac949f | $0.15 |
| D | 7704 | 01a25b70-061f-7281-a1f6-f42214de883e | $0.15 |

Total $0.60 at list price, not checked against the fal.ai dashboard.

Two departures from the house cover prompt, both in `build_series.py`: the accent color is warm gold, not brick red, because red beside a football reads as a school's color; and the people rule is "no faces" with any spectators distant and blurred, because D asks for full stands.

## Other commands

```
python3 build_series.py prompt [A B C D]     # print the prompts, send nothing
python3 build_series.py generate [A B C D]   # fal.ai, FAL_KEY from the environment; refuses to overwrite a saved background
python3 build_series.py build [A B C D]      # the sample line on each option, plus the contact sheet
python3 build_series.py sheet
```

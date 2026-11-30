#!/usr/bin/env python3
"""Reusable "The Sunday Recap" image for Ledger & Whistle Notes: four background options, type set in code.

Backgrounds come from fal.ai (fal-ai/nano-banana-pro, 16:9, 2K), one per option. The model never draws a
letter: the wordmark, "THE SUNDAY RECAP", the subtitle and the date line are set here in Georgia over the
house navy scrim, with the helpers in tools/compose_cover.py. Numerals are set in Charter (lining figures)
because the macOS Georgia has only old-style ones; see "lining figures" below.

`build` reads only raw/option-X-background.png, so a new date never calls fal.ai.

Usage, from anywhere:
  python3 build_recap.py prompt [A B C D]                      # print the prompts, send nothing
  python3 build_recap.py generate [A B C D] [--replace]        # call fal.ai (FAL_KEY from env), $0.15 each
  python3 build_recap.py build [A B C D] [--date "November 29, 2026"]   # scrim, type, checks, PNGs
  python3 build_recap.py sheet                                 # contact sheet of what is built

Writes, next to this script:
  raw/option-X-background.png      the image as fal.ai returned it (raw/ is gitignored)
  raw/option-X-request.json        prompt, seed, request id, size, date
  raw/rejected/                    backgrounds replaced by `generate --replace`
  option-X-1200x630.png            wide
  option-X-1080x1080.png           square crop of the same background
  checks.json                      scrim, luminance, clear space, safe zone and contrast per option
  contact-sheet.png                all built options, labeled (gitignored)
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
HEADER = os.path.join(os.path.dirname(HERE), "header")
LIV = os.path.join(REPO, "liv-liquidation-2026", "figures", "cover-options")
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HEADER)
import compose_cover as cc  # noqa: E402  house scrim, shadow, magick and fal.ai helpers
import build_header as bh  # noqa: E402  contrast measurement and element rendering

RAW = os.path.join(HERE, "raw")
REJECTED = os.path.join(RAW, "rejected")
COST_PER_IMAGE = 0.15          # fal.ai list price for nano-banana-pro below 4K

TITLE = ["THE SUNDAY", "RECAP"]
SUBTITLE = "The week in five numbers"
DEFAULT_DATE = "November 22, 2026"
DATE_SHAPE = re.compile(r"^[A-Z][a-z]+ \d{1,2}, \d{4}$")   # "December 1, 2026"; never "December 1st"

# --- prompts ---------------------------------------------------------------------------------
COMPOSITION = (
    "Composition: a wide 16:9 frame. Everything of interest sits in the right half. The left 45 percent of "
    "the frame is calm and dark, falling away into deep navy shadow, with no objects, no bright spots and "
    "no detail in it."
)
RULES = (
    "The image contains no text of any kind: no letters, words, numbers, digits, dates, captions, labels, "
    "mastheads or watermarks, and nothing that imitates writing or looks like fake words. No logos, no brand "
    "names, no team marks or insignia. No people, no faces and no figures of people, not even in pictures "
    "within the scene."
)
# C's square puts the block at the bottom, over the dark field and seats, so the scoreboard stays unveiled;
# the scrim rises from the bottom and a second patch darkens the top-left corner under the wordmark.
# C's background has a hard vertical edge a quarter of the way in, where the model painted its dark left side as a
# flat black panel. A scrim floor of 0.90 turns the left half into one navy field, so the edge drops to a few levels.
C_WIDE = {"min_scrim": 0.90, "scrim": [{"x": (0.47, 0.64), "y": None}]}   # a shorter fade, off the lit bars
C_SQUARE = {"block_bottom": 1004, "scrim": [{"x": (0.80, 1.00), "y": (0.66, 0.44)}, {"x": (0.40, 0.66), "y": (0.10, 0.20)}]}
OPTIONS = {
    # square_x: left edge of the square crop, as a fraction of the spare width of the 16:9 background.
    # "square" / "wide": overrides of that format's FORMATS entry for this option.
    "A": {"seed": 6101, "square_x": 0.30, "name": "newsprint front page", "prompt": (
        "Overhead photograph of the front page of a Sunday sports section, printed on weathered, slightly "
        "yellowed newsprint with fold creases and visible paper fibre. The page is a layout dummy with nothing "
        "written on it: thick solid black and dark navy bars where the big lines would go, thin horizontal "
        "rule lines, column after column shown only as soft, blurred, even grey stripes, and a few empty "
        "rectangular picture boxes filled with flat grey halftone tone or a flat brick red tint, with nothing "
        "pictured inside them. Every area that would carry writing is a solid bar or an out-of-focus grey "
        "smear. Warm raking light from the right, fine film grain.")},
    # 6102 rejected: the model drew a blackletter nameplate on the paper that reads as a real masthead.
    "B": {"seed": 6112, "square_x": 1.00, "name": "still life", "prompt": (
        "Dramatic, cinematic still-life photograph for a publication about the money in sport. On a dark wood "
        "desk: a thick folded Sunday broadsheet, folded so that only the lower half of an inside page shows, "
        "with no nameplate and no masthead anywhere on it; the page is a printer's dummy whose columns are "
        "only soft, blurred, even grey stripes, with two blank flat grey picture boxes and nothing written on "
        "it. Beside it a plain white ceramic cup of black coffee on a saucer; a white baseball with red "
        "stitching and no stamp or printing on its leather; and a short plain yellow scorecard pencil. Warm, "
        "low morning light from a window at the right, long soft shadows, a little steam off the coffee. "
        "Shallow depth of field with the paper out of focus, matte surfaces, fine film grain, a palette of "
        "dark navy blue and warm amber with one accent of brick red.")},
    # 6103 rejected on a strict reading: three pale marks at the aisle ends of the far stand, one of which could
    # be a tiny standing figure at 4x, and unlit boards in the far distance (no letterforms, but boards).
    "C": {"seed": 6113, "square_x": 0.95, "square": C_SQUARE, "wide": C_WIDE, "name": "scoreboard at dusk", "prompt": (
        "Cinematic photograph, lit like a film poster still, of a large stadium scoreboard seen from the empty "
        "upper stands at dusk. The scoreboard's steel structure is painted dark navy blue with brick red trim. "
        "Its panels are blank dark glass, and a few of them show only glowing abstract horizontal bars of warm "
        "amber and brick red light, of different lengths, like a bar chart with no labels. No clock face, no "
        "advertising panels. Floodlights glow above it against a deep navy sky with a last band of ember red "
        "on the horizon. Rows of empty seats in shadow; the stadium is completely deserted, with nobody in the "
        "stands or on the field, and no other boards, hoardings or screens anywhere in the distance. High "
        "contrast, rich navy tones, fine film grain.")},
    "D": {"seed": 6104, "square_x": 0.25, "name": "editorial halftone", "prompt": (
        "Flat graphic design, not a photograph: the background of a modern magazine section-opener page. A deep "
        "navy blue field with a coarse halftone dot texture, like enlarged newsprint, the dots swelling and "
        "fading in smooth gradients. Bold brick red horizontal rules of different thicknesses and one thick "
        "brick red bar cross the right half, with a few thin off-white hairline rules between them and one "
        "large off-white halftone circle partly cut off by the right edge. Crisp edges, slight paper grain, "
        "confident and spare, only three colors: deep navy, brick red and warm off-white.")},
}

# --- frame and type, in 1x output pixels (everything is drawn at 2x) -----------------------------
SCALE = 2
PAD = 40                        # minimum clear space from inked type to every frame edge
TITLE_TRACKING = 0.03           # em, as on the header
TITLE_LEADING = 1.42            # baseline pitch in cap heights; all caps, so tighter than the covers' 1.62
# Worst-case (95th-percentile background) WCAG contrast floors. House red on house navy tops out near 3.6,
# so the wordmark is held to 3.0 as on the header; the rule is decoration and has no floor.
MIN_CONTRAST = {"wordmark": 3.0, "title": 4.5, "subtitle": 4.5, "date": 4.5}
FORMATS = {
    # Wide: wordmark top left, the block centred on block_center, scrim from the left edge.
    "wide": {"out": (1200, 630), "safe_box": cc.X_CARD_BOX, "margin_x": 96, "wordmark_px": 18,
             "wordmark_baseline": 108, "block_center": 0.555, "title_cap": 58, "title_max_w": 0.44,
             "gap_rule": 24, "rule": (72, 4), "gap_sub": 24, "sub_px": 31, "gap_date": 18, "date_px": 24,
             "scrim": [{"x": (0.56, 0.82), "y": None}]},
    # Square: the whole block upper left, scrim fading right and down.
    "square": {"out": (1080, 1080), "safe_box": None, "margin_x": 64, "wordmark_px": 18,
               "wordmark_baseline": 84, "block_top": 128, "title_cap": 66, "title_max_w": 0.62,
               "gap_rule": 28, "rule": (72, 4), "gap_sub": 26, "sub_px": 34, "gap_date": 20, "date_px": 26,
               "scrim": [{"x": (0.76, 1.00), "y": (0.50, 0.74)}]},
}
ZONE_PAD = (0.02, 0.03)         # a zone is an ink box padded by this, as fractions of the frame
# Luminance ceilings (mean, p95; 0-255) after the scrim. The type band takes the house band ceiling. The strip
# under the red wordmark is held darker: red on navy is 3.5:1 at best, and it falls under 3:1 once the ground
# is much lighter than the navy itself (luminance 38.6).
WORDMARK_TARGET = (44.0, 50)
# "scrim" is a list of patches; each gives (plateau, end) fractions along x and y as in compose_cover (full
# strength on the plateau side, none past end; None means no change along that axis). The scrim's opacity at
# a point is the solved strength times the strongest patch there.


def out_path(letter: str, name: str) -> str:
    return os.path.join(HERE, "option-%s-%dx%d.png" % (letter, *FORMATS[name]["out"]))


def background_path(letter: str) -> str:
    return os.path.join(RAW, "option-%s-background.png" % letter)


def option_prompt(letter: str) -> str:
    return " ".join((OPTIONS[letter]["prompt"], COMPOSITION, RULES))


# --- generate --------------------------------------------------------------------------------

def generate(letters: list[str], replace: bool) -> None:
    key = os.environ.get("FAL_KEY")
    if not key:
        sys.exit("FAL_KEY is not set")
    for letter in letters:
        if os.path.exists(background_path(letter)) and not replace:
            sys.exit("option %s already has a background; pass --replace to move it to raw/rejected/ and "
                     "generate again (change its seed in OPTIONS first)" % letter)
    os.makedirs(REJECTED, exist_ok=True)
    jobs = []
    for letter in letters:
        seed = OPTIONS[letter]["seed"]
        prompt = option_prompt(letter)
        submitted = cc.fal_request(cc.QUEUE_URL, key, {"prompt": prompt, "seed": seed, **cc.MODEL_PARAMS})
        print("%s: submitted %s, seed %d" % (letter, submitted["request_id"], seed), flush=True)
        jobs.append((letter, seed, prompt, submitted))
    for letter, seed, prompt, submitted in jobs:
        deadline = time.time() + cc.POLL_LIMIT_SECONDS
        while True:
            status = cc.fal_request(submitted["status_url"], key)["status"]
            if status == "COMPLETED":
                break
            if status not in ("IN_QUEUE", "IN_PROGRESS") or time.time() > deadline:
                raise RuntimeError("option %s: request %s ended %s" % (letter, submitted["request_id"], status))
            time.sleep(cc.POLL_SECONDS)
        images = cc.fal_request(submitted["response_url"], key).get("images") or []
        if not images:
            raise RuntimeError("option %s: fal.ai returned no image" % letter)
        dst, record = background_path(letter), os.path.join(RAW, "option-%s-request.json" % letter)
        if os.path.exists(dst):   # keep what is being replaced, named by the seed that made it
            old_seed = "unknown"
            if os.path.exists(record):
                with open(record) as f:
                    old_seed = json.load(f).get("seed", "unknown")
            stem = os.path.join(REJECTED, "option-%s-seed-%s" % (letter, old_seed))
            os.replace(dst, stem + "-background.png")
            if os.path.exists(record):
                os.replace(record, stem + "-request.json")
        with urllib.request.urlopen(images[0]["url"], timeout=120) as r, open(dst, "wb") as f:
            f.write(r.read())
        size = cc.image_size(dst)
        with open(record, "w") as f:
            json.dump({"letter": letter, "seed": seed, "request_id": submitted["request_id"], "model": cc.MODEL,
                       "params": cc.MODEL_PARAMS, "size": size, "date": date.today().isoformat(),
                       "cost_usd": COST_PER_IMAGE, "prompt": prompt}, f, indent=1)
        print("%s: wrote %s (%dx%d)" % (letter, os.path.relpath(dst, REPO), *size), flush=True)
    print("look at each background at full resolution for lettering, logos or faces before building")


# --- lining figures --------------------------------------------------------------------------
# The macOS Georgia has only old-style figures (its GSUB carries aalt and locl, no lnum), so "2026" would
# dip below the baseline. Digits are set in Charter (Matthew Carter, lining figures), scaled so its zero is
# as tall as Georgia's cap H. ImageMagick can't pick a face inside a .ttc, so the face is copied out to a
# temp file with the LIV cover builder's ttc_face; run widths come from hb-shape.
CHARTER_TTC = "/System/Library/Fonts/Supplemental/Charter.ttc"
CHARTER_FACE = {cc.FONT_SUPPORT: 0, cc.FONT_HEADLINE: 3}   # Roman for Georgia, Bold for Georgia Bold
_LINING: dict = {}


def lining_font(font: str) -> tuple[str, float]:
    """(path, scale): the Charter face that pairs with this Georgia face, and its size per Georgia px."""
    if font not in _LINING:
        sys.path.insert(0, LIV)
        from build_options import ttc_face  # noqa: E402
        _LINING.setdefault("dir", tempfile.TemporaryDirectory())
        path = ttc_face(CHARTER_TTC, CHARTER_FACE[font], os.path.join(_LINING["dir"].name, "charter-%d.ttf" % CHARTER_FACE[font]))
        scale = cc.text_extent(font, 400, 0, "H")[1] / cc.text_extent(path, 400, 0, "0")[1]
        _LINING[font] = (path, scale)
    return _LINING[font]


def runs(text: str, font: str, px: float) -> list[tuple[str, str, float]]:
    """The line as (text, font, px) runs: digits in Charter, everything else in the Georgia face given."""
    out = []
    for run in re.findall(r"\d+|\D+", text):
        if run.isdigit():
            path, scale = lining_font(font)
            out.append((run, path, px * scale))
        else:
            out.append((run, font, px))
    return out


def advance(text: str, font: str, px: float, tracking: float) -> float:
    shaped = subprocess.run(["hb-shape", "--font-size=%s" % px, font, text], capture_output=True, text=True, check=True).stdout
    glyphs = shaped.strip().strip("[]").split("|")
    return sum(float(re.search(r"\+(-?[\d.]+)", g).group(1)) for g in glyphs) + tracking * len(glyphs)


def line_width(text: str, font: str, px: float, tracking: float) -> float:
    return sum(advance(t, f, p, tracking) for t, f, p in runs(text, font, px))


def text_args(x: float, y: float, text: str, font: str, px: float, fill: str, tracking: float = 0.0) -> list[str]:
    """magick arguments drawing one line at baseline (x, y), digit runs in lining figures."""
    args, cx = [], float(x)
    for run, run_font, run_px in runs(text, font, px):
        lead = run[:len(run) - len(run.lstrip())]   # -annotate drops leading spaces, so step over them
        sx = cx + (advance(lead, run_font, run_px, tracking) if lead else 0.0)
        if run.strip():
            args += ["-font", run_font, "-pointsize", "%.2f" % run_px, "-kerning", "%.2f" % tracking, "-fill", fill,
                     "-annotate", "+%d+%d" % (round(sx), round(y)), run.strip()]
        cx += advance(run, run_font, run_px, tracking)
    return args


# --- layout ----------------------------------------------------------------------------------

def cap_height(font: str, px: float) -> int:
    return cc.text_extent(font, int(round(px)), 0, "H")[1]


def layout(fmt: dict) -> dict:
    """2x pixel sizes and baselines. Nothing here depends on the date, so every week sits the same."""
    s, (w, h) = SCALE, fmt["out"]
    title_px = round(100 * fmt["title_cap"] * s / cap_height(cc.FONT_HEADLINE, 100))
    limit = w * s * fmt["title_max_w"]
    widest = max(line_width(line, cc.FONT_HEADLINE, title_px, title_px * TITLE_TRACKING) for line in TITLE)
    if widest > limit:
        title_px = int(title_px * limit / widest)
    tracking = round(title_px * TITLE_TRACKING, 2)
    title_cap = cap_height(cc.FONT_HEADLINE, title_px)
    sub_px, date_px, wm_px = fmt["sub_px"] * s, fmt["date_px"] * s, fmt["wordmark_px"] * s
    sub_cap, date_cap = cap_height(cc.FONT_SUPPORT, sub_px), cap_height(cc.FONT_SUPPORT, date_px)
    pitch = title_cap * TITLE_LEADING
    title_block = title_cap + pitch * (len(TITLE) - 1)
    block = title_block + (fmt["gap_rule"] + fmt["rule"][1] + fmt["gap_sub"] + fmt["gap_date"]) * s + sub_cap + date_cap
    if "block_bottom" in fmt:
        top = fmt["block_bottom"] * s - block
    elif "block_top" in fmt:
        top = fmt["block_top"] * s
    else:
        top = h * s * fmt["block_center"] - block / 2
    lay = {"x": fmt["margin_x"] * s, "wm_px": wm_px, "wm_y": fmt["wordmark_baseline"] * s,
           "title_px": title_px, "title_tracking": tracking, "sub_px": sub_px, "date_px": date_px,
           "title_y": [top + title_cap + pitch * i for i in range(len(TITLE))]}
    lay["rule_y"] = lay["title_y"][-1] + fmt["gap_rule"] * s
    lay["sub_y"] = lay["rule_y"] + (fmt["rule"][1] + fmt["gap_sub"]) * s + sub_cap
    lay["date_y"] = lay["sub_y"] + fmt["gap_date"] * s + date_cap
    return lay


def elements(fmt: dict, lay: dict, date_line: str) -> dict:
    x, s = lay["x"], SCALE
    title = []
    for line, y in zip(TITLE, lay["title_y"]):
        title += text_args(x, y, line, cc.FONT_HEADLINE, lay["title_px"], cc.PAPER, lay["title_tracking"])
    return {
        "wordmark": text_args(x, lay["wm_y"], cc.WORDMARK, cc.FONT_SUPPORT, lay["wm_px"], cc.RED,
                              round(lay["wm_px"] * cc.WORDMARK_TRACKING, 2)),
        "title": title,
        "rule": ["-fill", cc.RED, "-draw", "rectangle %d,%d %d,%d" % (
            x, round(lay["rule_y"]), x + fmt["rule"][0] * s - 1, round(lay["rule_y"]) + fmt["rule"][1] * s - 1)],
        "subtitle": text_args(x, lay["sub_y"], SUBTITLE, cc.FONT_SUPPORT, lay["sub_px"], cc.PAPER),
        "date": text_args(x, lay["date_y"], date_line, cc.FONT_SUPPORT, lay["date_px"], cc.PAPER_MUTED),
    }


FILLS = {"wordmark": (cc.RED, 1.0), "title": (cc.PAPER, 1.0), "rule": (cc.RED, 1.0),
         "subtitle": (cc.PAPER, 1.0), "date": (cc.PAPER, 0.78)}


# --- scrim -----------------------------------------------------------------------------------

def scrim_alpha(fmt: dict, x: float, y: float, strength: float) -> float:
    patches = (((cc.falloff(x, *p["x"]) if p["x"] else 1.0) * (cc.falloff(y, *p["y"]) if p["y"] else 1.0)) for p in fmt["scrim"])
    return strength * max(patches)


def zone_stats(fmt: dict, grid: list[list[int]], zone: tuple, strength: float) -> tuple[float, float]:
    """(mean, p95) luminance of a zone under a scrim of this strength."""
    x0, y0, x1, y1 = zone
    rows, cols = len(grid), len(grid[0])
    navy = 0.2126 * cc.NAVY[0] + 0.7152 * cc.NAVY[1] + 0.0722 * cc.NAVY[2]
    values = []
    for r, row in enumerate(grid):
        y = y0 + (y1 - y0) * (r + 0.5) / rows
        for c, v in enumerate(row):
            a = scrim_alpha(fmt, x0 + (x1 - x0) * (c + 0.5) / cols, y, strength)
            values.append(v * (1.0 - a) + navy * a)
    values.sort()
    return sum(values) / len(values), values[int(len(values) * 0.95)]


def solve_scrim(fmt: dict, path: str, size: tuple[int, int], zones: list) -> tuple:
    """Smallest strength, from the house floor (or the format's min_scrim) up, that brings every zone under its ceiling."""
    grids = [(zone, target, cc.zone_grid(path, size, zone)) for zone, target in zones]
    stats = lambda s: [zone_stats(fmt, grid, zone, s) for zone, _, grid in grids]  # noqa: E731
    meets = lambda res: all(m <= t[0] and p <= t[1] for (m, p), (_, t, _) in zip(res, grids))  # noqa: E731
    strength = fmt.get("min_scrim", cc.SCRIM_FLOOR)
    while strength < cc.SCRIM_CEILING and not meets(stats(strength)):
        strength = round(strength + cc.SCRIM_STEP, 4)
    return strength, meets(stats(strength)), stats(0.0), stats(strength)


def apply_scrim(fmt: dict, src: str, dst: str, strength: float, size: tuple[int, int], workdir: str) -> None:
    w, h = size
    mask = os.path.join(workdir, "scrim-mask.pgm")
    xs = [[cc.falloff((x + 0.5) / w, *p["x"]) if p["x"] else 1.0 for x in range(w)] for p in fmt["scrim"]]
    with open(mask, "wb") as f:
        f.write(b"P5\n%d %d\n255\n" % (w, h))
        for y in range(h):
            ys = [cc.falloff((y + 0.5) / h, *p["y"]) if p["y"] else 1.0 for p in fmt["scrim"]]
            f.write(bytes(int(round(255 * strength * max(fx[x] * fy for fx, fy in zip(xs, ys)))) for x in range(w)))
    cc.magick(src, "(", "-size", "%dx%d" % (w, h), "xc:rgb(%d,%d,%d)" % cc.NAVY, mask,
              "-alpha", "off", "-compose", "CopyOpacity", "-composite", ")", "-compose", "Over", "-composite", dst)


# --- build -----------------------------------------------------------------------------------

def crop(src: str, fmt: dict, square_x: float, dst: str) -> list[int]:
    """Crop the background to the format's shape and scale it to 2x. Returns the crop box in source px."""
    w, h = cc.image_size(src)
    out_w, out_h = fmt["out"]
    if out_w == out_h:
        box = [h, h, int(round((w - h) * square_x)), 0]
    else:
        ch = min(h, w * out_h // out_w)
        cw = ch * out_w // out_h
        box = [cw, ch, (w - cw) // 2, (h - ch) // 2]
    cc.magick(src, "-crop", "%dx%d+%d+%d" % tuple(box), "+repage", "-filter", "Lanczos",
              "-resize", "%dx%d!" % (out_w * SCALE, out_h * SCALE), dst)
    return box


def padded(box: tuple, out: tuple[int, int]) -> tuple:
    x0, y0, x1, y1 = box
    return (max(0.0, x0 / out[0] - ZONE_PAD[0]), max(0.0, y0 / out[1] - ZONE_PAD[1]),
            min(1.0, x1 / out[0] + ZONE_PAD[0]), min(1.0, y1 / out[1] + ZONE_PAD[1]))


def build_one(letter: str, name: str, date_line: str) -> dict:
    fmt = {**FORMATS[name], **OPTIONS[letter].get(name, {})}
    out = fmt["out"]
    size = (out[0] * SCALE, out[1] * SCALE)
    lay = layout(fmt)
    parts = elements(fmt, lay, date_line)
    r = {"option": letter, "format": name, "size": list(out)}
    with tempfile.TemporaryDirectory() as work:
        bg = os.path.join(work, "crop.png")
        r["crop_px"] = crop(background_path(letter), fmt, OPTIONS[letter]["square_x"], bg)
        layer = os.path.join(work, "type.png")
        bh.render(layer, size, list(parts.values()))
        boxes = {}
        for el, args in parts.items():
            bh.render(os.path.join(work, el + ".png"), size, [args])
            boxes[el] = tuple(v / SCALE for v in cc.type_bounds(os.path.join(work, el + ".png")))
        x0, y0 = min(b[0] for b in boxes.values()), min(b[1] for b in boxes.values())
        x1, y1 = max(b[2] for b in boxes.values()), max(b[3] for b in boxes.values())
        r["ink_1x"] = [round(v, 1) for v in (x0, y0, x1, y1)]
        r["clear_1x"] = [round(x0, 1), round(y0, 1), round(out[0] - x1, 1), round(out[1] - y1, 1)]
        r["clear_ok"] = min(r["clear_1x"]) >= PAD
        if fmt["safe_box"]:
            bx0, by0, bx1, by1 = fmt["safe_box"]
            m = cc.SAFE_MARGIN_PX
            r["safe_zone"] = [bx0 + m, by0 + m, bx1 - m, by1 - m]
            r["safe_ok"] = x0 >= bx0 + m and y0 >= by0 + m and x1 <= bx1 - m and y1 <= by1 - m

        # Two zones: the type band (title, rule, subtitle, date) and the strip under the wordmark. The band's
        # right edge follows the title's width limit and not the ink, so the date never changes the scrim.
        block = [boxes[k] for k in ("title", "rule", "subtitle", "date")]
        right = max(max(b[2] for b in block), fmt["margin_x"] + out[0] * fmt["title_max_w"])
        band = padded((min(b[0] for b in block), min(b[1] for b in block), right, max(b[3] for b in block)), out)
        zones = [(band, cc.BAND_TARGET), (padded(boxes["wordmark"], out), WORDMARK_TARGET)]
        strength, met, before, after = solve_scrim(fmt, bg, size, zones)
        r.update(band=[round(v, 3) for v in band], scrim=strength, scrim_met=met,
                 band_before=[round(v, 1) for v in before[0]], band_after=[round(v, 1) for v in after[0]],
                 band_ceiling=list(cc.BAND_TARGET), wordmark_before=[round(v, 1) for v in before[1]],
                 wordmark_after=[round(v, 1) for v in after[1]], wordmark_ceiling=list(WORDMARK_TARGET))
        scrimmed = os.path.join(work, "scrimmed.png")
        apply_scrim(fmt, bg, scrimmed, strength, size, work)

        r["contrast"] = {}
        for el in parts:
            fill, alpha = FILLS[el]
            r["contrast"][el] = [round(v, 2) for v in bh.contrast_under(
                scrimmed, os.path.join(work, el + ".png"), bh.hex_rgb(fill), alpha, work)]
        r["contrast_ok"] = all(r["contrast"][k][0] >= floor for k, floor in MIN_CONTRAST.items())

        composed = os.path.join(work, "composed.png")
        cc.composite_type(scrimmed, layer, composed, size, work)
        dst = out_path(letter, name)
        cc.magick(composed, "-filter", "Lanczos", "-resize", "%dx%d!" % out, "-strip", "-depth", "8", dst)
        r["file"] = os.path.basename(dst)
        r["written_size"] = list(cc.image_size(dst))
    r["ok"] = bool(met and r["clear_ok"] and r.get("safe_ok", True) and r["contrast_ok"] and r["written_size"] == list(out))
    report(r)
    return r


def report(r: dict) -> None:
    print("%s %-6s scrim %.2f %s   type band %5.1f/%3.0f -> %5.1f/%3.0f (ceiling %.0f/%d)" % (
        r["option"], r["format"], r["scrim"], "ok" if r["scrim_met"] else "CEILING NOT MET",
        *r["band_before"], *r["band_after"], *r["band_ceiling"]), flush=True)
    print("         under the wordmark %5.1f/%3.0f -> %5.1f/%3.0f (ceiling %.0f/%d)" % (
        *r["wordmark_before"], *r["wordmark_after"], *r["wordmark_ceiling"]))
    print("         ink 1x %s, clear space L/T/R/B %s %s" % (r["ink_1x"], r["clear_1x"], "ok" if r["clear_ok"] else "UNDER 40px"))
    if "safe_ok" in r:
        print("         X-card safe zone %s: %s" % (r["safe_zone"], "ok" if r["safe_ok"] else "TYPE OUTSIDE"))
    print("         contrast worst/median: " + ", ".join("%s %.1f/%.1f" % (k, *v) for k, v in r["contrast"].items())
          + ("  ok" if r["contrast_ok"] else "  UNDER FLOOR"))
    print("         wrote %s %s" % (r["file"], "x".join(map(str, r["written_size"]))), flush=True)


def build(letters: list[str], date_line: str) -> None:
    if not DATE_SHAPE.match(date_line):
        sys.exit('--date must read like "November 29, 2026" (month in full, no ordinal): got %r' % date_line)
    for letter in letters:
        if not os.path.exists(background_path(letter)):
            sys.exit("option %s has no background; run generate first" % letter)
    checks_path = os.path.join(HERE, "checks.json")
    kept = {}
    if os.path.exists(checks_path):   # options not rebuilt this run keep their last record
        with open(checks_path) as f:
            kept = json.load(f).get("options", {})
    for letter in letters:
        kept[letter] = {"date_line": date_line, "seed": OPTIONS[letter]["seed"],
                        "formats": [build_one(letter, name, date_line) for name in FORMATS]}
    with open(checks_path, "w") as f:
        json.dump({"title": " ".join(TITLE), "subtitle": SUBTITLE, "min_contrast": MIN_CONTRAST,
                   "options": dict(sorted(kept.items()))}, f, indent=1)
    sheet()
    bad = ["%s %s" % (r["option"], r["format"]) for letter in letters for r in kept[letter]["formats"] if not r["ok"]]
    if bad:
        sys.exit("CHECKS FAILED: " + ", ".join(bad))
    print("ALL CHECKS PASS (%s)" % date_line)


def sheet() -> None:
    tiles = []
    for letter in OPTIONS:
        for name in FORMATS:
            path = out_path(letter, name)
            if os.path.exists(path):
                tiles += ["-label", "%s: %s, seed %d   %s" % (letter, OPTIONS[letter]["name"], OPTIONS[letter]["seed"],
                                                               os.path.basename(path)), path]
    if not tiles:
        sys.exit("nothing built yet")
    dst = os.path.join(HERE, "contact-sheet.png")
    cc.magick("montage", *tiles, "-font", cc.FONT_SUPPORT, "-pointsize", "20", "-fill", "#16284A",
              "-background", cc.PAPER, "-tile", "2x", "-geometry", "720x560>+18+14", dst)
    print("wrote contact-sheet.png")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("prompt", "generate", "build", "sheet"))
    parser.add_argument("letters", nargs="*", type=str.upper)
    parser.add_argument("--date", default=DEFAULT_DATE, help='date line, e.g. "November 29, 2026"')
    parser.add_argument("--replace", action="store_true", help="generate: replace an existing background")
    args = parser.parse_args(argv)
    letters = args.letters or list(OPTIONS)
    if any(x not in OPTIONS for x in letters):
        sys.exit("options are " + " ".join(OPTIONS))
    if args.command == "prompt":
        for letter in letters:
            print("--- %s, seed %d\n%s\n" % (letter, OPTIONS[letter]["seed"], option_prompt(letter)))
    elif args.command == "generate":
        generate(letters, args.replace)
    elif args.command == "build":
        build(letters, args.date)
    else:
        sheet()


if __name__ == "__main__":
    main(sys.argv[1:])

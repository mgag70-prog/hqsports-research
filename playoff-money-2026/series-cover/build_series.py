#!/usr/bin/env python3
"""Reusable series cover for "CFB Playoff Money" (Wednesdays, December 9, 2026 to January 27, 2027).

Four backgrounds from fal.ai (fal-ai/nano-banana-pro, 16:9, 2K), one per option. The model never draws a letter:
the wordmark (cover.json "wordmark"), the red rule and the cover line are set here over the house navy scrim, with
the helpers in tools/compose_cover.py. Numerals are set in Charter Bold (lining figures) because Georgia Bold has
only old-style ones. The wide format is checked against the X-card safe zone.
Adapted from powerfour-buyouts-2026/figures/cover-options/build_options.py and notes/the-ledger/sunday-recap/build_recap.py.

`build` and `cover` read only raw/option-X-background.png, so a new cover line never calls fal.ai.

Usage, from anywhere:
  python3 build_series.py prompt [A B C D]       # print the prompts, send nothing
  python3 build_series.py generate [A B C D]     # call fal.ai (FAL_KEY from env), $0.15 each
  python3 build_series.py build [A B C D]        # the sample line from cover.json on each option; writes the sheet
  python3 build_series.py sheet
  python3 build_series.py cover PIECE_FOLDER "COVER LINE" [--option A]
      # one week's cover: writes PIECE_FOLDER/figures/cover-fal-1200x630.png, cover-fal-1080x1080.png and
      # cover.json. The line breaks after each sentence; put " | " in it to choose the breaks yourself.
      # --option defaults to cover.json "option".

Files, next to this script:
  cover.json                       series name, wordmark, sample line, the default option
  raw/option-X-background.png      the image as fal.ai returned it (A and B are committed; C and D are gitignored here)
  prompts.md                       prompt, seed, request id, size, date and cost per option
  option-X-1200x630.png            wide, with the sample line
  option-X-1080x1080.png           square crop of the same background
  contact-sheet.png                all eight, labeled (gitignored here)
  README.md                        the ranking and how to reuse it
"""
import argparse
import json
import os
import sys
import tempfile
import time
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
import compose_cover as cc  # noqa: E402

RAW_DIR = os.path.join(HERE, "raw")
RECORD = os.path.join(HERE, "prompts.md")
with open(os.path.join(HERE, "cover.json")) as _f:
    SERIES = json.load(_f)
WORDMARK = SERIES["wordmark"]
COVER_LINE = SERIES["sample_line"]
DEEP_RGB = (10, 19, 38)
COST_PER_IMAGE = 0.15

# The house cover style asks for a brick red accent. This series uses warm gold instead: red beside a football
# reads as a school's color, and the series rule is that no palette identifies a school.
STYLE = (
    "Cinematic editorial photograph for a publication about the money in sport, lit like a film "
    "poster still: high contrast, one hard dramatic key light, deep black shadows, rich dark navy "
    "blue tones throughout, and warm gold as the only accent color. Any football is a plain brown "
    "leather ball with white laces and no markings. Fine film grain, polished and intense, full-bleed with no empty panel."
)
COMPOSITION = (
    "Wide 16:9 frame, the scene filling the whole image. The lower third of the frame stays darker "
    "and simpler than the rest, with no small objects in it, so a caption can sit over it. The top left corner is dark and plain."
)
# cc.RULES says "No people and no faces". Option D has full stands, so the people rule here is about faces.
RULES = (
    "The image contains no text of any kind: no letters, words, numbers, digits, captions, "
    "signage, scoreboards, labels or watermarks, and every surface that would normally carry "
    "writing is blank. No logos, no team marks, no mascots, no insignia, no trophy of any kind, and no "
    "color scheme that belongs to a particular school or team. No faces: nobody is close enough to the camera "
    "to be recognized, and any spectators are distant and blurred into soft points of light."
)
OPTIONS = {
    "A": {"seed": 7701, "square_crop_x": 0.40, "wide": {"headline_max_width": 0.46}, "subject": (
        "A brown leather football resting on top of several neat bundles of paper money, on a plain wooden bench "
        "against the wall of a concrete stadium tunnel, in the right half of the frame. The bundles are seen edge-on "
        "from a low angle, so only the stacked edges of the notes and their plain blank paper bands show, with no "
        "printing visible on any note. Warm gold light pours down the tunnel from the field end and rakes across the "
        "ball and the money; the tunnel walls are bare concrete and completely blank.")},
    "B": {"seed": 7702, "square_crop_x": 0.28, "band_boost": True, "wide": {"headline_max_width": 0.52}, "subject": (
        "An empty football stadium at night after a championship game, seen from low in one corner of the field, "
        "the grass brightly lit, the end zones plain unpainted green turf, the yard lines plain white stripes, gold "
        "confetti drifting down through the floodlight beams and settling on the turf, the stands empty and dark. "
        "Nothing on the field but grass, white stripes and confetti.")},
    "C": {"seed": 7703, "square_crop_x": 0.30, "band_boost": True, "wide": {"headline_max_width": 0.52}, "subject": (
        "An open leather-bound accounting ledger lying on a dark desk in a stadium press box at night, its cream "
        "pages ruled with faint lines and otherwise blank, a brown leather football resting on the open pages as a "
        "paperweight, in the right half of the frame, a warm gold desk lamp raking light across them, and through the "
        "wide window behind, far out of focus, a floodlit green football field.")},
    "D": {"seed": 7704, "square_crop_x": 0.22, "band_boost": True, "wide": {"headline_max_width": 0.52}, "subject": (
        "A large college football stadium on a snowy night, seen from high above at an angle, the floodlights on and "
        "glowing through falling snow, the field a bright green rectangle dusted white with plain white stripes and "
        "plain unpainted end zones, the stands full but far away and blurred into a soft warm gold shimmer, snow on "
        "the roofs and the dark ground around the stadium.")},
}

# Full-bleed formats: type bottom-left, scrim rising from the bottom and fading rightward, plus a
# top-left corner so the wordmark lands on dark ground too.
FORMATS = {
    "wide": {"out_size": (1200, 630), "safe_box": cc.X_CARD_BOX, "margin_x": 96 / 1200,
             "bottom": 0.83, "headline_max_width": 0.76, "headline_max_size": 0.175,
             "scrim_y": (0.98, 0.30), "scrim_x": (0.84, 1.00), "corner": 1.0,
             "corner_y": (0.18, 0.36), "corner_x": (0.40, 0.68)},
    "square": {"out_size": (1080, 1080), "safe_box": None, "margin_x": 0.07,
               "bottom": 0.905, "headline_max_width": 0.86, "headline_max_size": 0.105,
               "scrim_y": (0.98, 0.50), "scrim_x": None, "corner": 1.0,
               "corner_y": (0.18, 0.30), "corner_x": (0.42, 0.76)},
}
RULE = (0.012, 0.11, 0.55)   # red rule: height and width as fractions of frame height, gap above the headline in cap heights


def out_path(letter: str, fmt_name: str) -> str:
    w, h = FORMATS[fmt_name]["out_size"]
    return os.path.join(HERE, "option-%s-%dx%d.png" % (letter, w, h))


def background_path(letter: str) -> str:
    return os.path.join(RAW_DIR, "option-%s-background.png" % letter)


# --- prompt and generation -------------------------------------------------

def option_prompt(letter: str) -> str:
    subject = OPTIONS[letter]["subject"]
    problems = cc.lint_subject(subject)
    if problems:
        sys.exit("option %s subject breaks the cover rules:\n  %s" % (letter, "\n  ".join(problems)))
    return " ".join((STYLE, "Subject: " + subject, COMPOSITION, RULES))


def submit(letter: str, key: str) -> dict:
    seed = OPTIONS[letter]["seed"]
    prompt = option_prompt(letter)
    submitted = cc.fal_request(cc.QUEUE_URL, key, {"prompt": prompt, "seed": seed, **cc.MODEL_PARAMS})
    print("option %s: submitted %s, seed %d" % (letter, submitted["request_id"], seed), flush=True)
    return {"letter": letter, "prompt": prompt, "seed": seed, "submitted": submitted}


def collect(job: dict, key: str) -> dict:
    deadline = time.time() + cc.POLL_LIMIT_SECONDS
    while True:
        status = cc.fal_request(job["submitted"]["status_url"], key)["status"]
        if status == "COMPLETED":
            break
        if status not in ("IN_QUEUE", "IN_PROGRESS"):
            raise RuntimeError("option %s: fal.ai request ended with status %s" % (job["letter"], status))
        if time.time() > deadline:
            raise RuntimeError("option %s: still %s after %ds" % (job["letter"], status, cc.POLL_LIMIT_SECONDS))
        time.sleep(cc.POLL_SECONDS)
    result = cc.fal_request(job["submitted"]["response_url"], key)
    images = result.get("images") or []
    if not images:
        raise RuntimeError("option %s: fal.ai returned no image" % job["letter"])
    os.makedirs(RAW_DIR, exist_ok=True)
    dst = background_path(job["letter"])
    with urllib.request.urlopen(images[0]["url"], timeout=120) as response, open(dst, "wb") as f:
        f.write(response.read())
    job["size"] = cc.image_size(dst)
    print("option %s: wrote %s (%dx%d)" % (job["letter"], os.path.relpath(dst, HERE), *job["size"]), flush=True)
    return job


def write_record(jobs: list[dict]) -> None:
    params = ", ".join("%s %s" % (k, v) for k, v in cc.MODEL_PARAMS.items())
    new = not os.path.exists(RECORD)
    with open(RECORD, "a") as f:
        if new:
            f.write("# Series cover prompts: CFB Playoff Money\n\n")
            f.write("- Model: %s (generation)\n- Parameters: %s\n- Cost: $%.2f per image\n"
                    "- Wordmark: %s\n- Sample cover line on every option: %s\n\n" % (cc.MODEL, params, COST_PER_IMAGE, WORDMARK, " ".join(COVER_LINE)))
        for job in jobs:
            letter = job["letter"]
            f.write("## Option %s\n\n- Date: %s\n- Endpoint: %s\n- Seed: %d\n- Request: %s\n- Background: %s, %dx%d\n- Cost: $%.2f\n\n"
                    % (letter, date.today().isoformat(), cc.MODEL, job["seed"], job["submitted"]["request_id"],
                       os.path.relpath(background_path(letter), HERE), *job["size"], COST_PER_IMAGE))
            f.write("### Subject\n\n%s\n\n### Prompt as sent\n\n%s\n\n" % (OPTIONS[letter]["subject"], job["prompt"]))
    print("wrote", os.path.relpath(RECORD, HERE))


def generate(letters: list[str]) -> None:
    key = os.environ.get("FAL_KEY")
    if not key:
        sys.exit("FAL_KEY is not set")
    for letter in letters:
        if os.path.exists(background_path(letter)):
            sys.exit("option %s already has a background at %s; delete it to regenerate" % (letter, background_path(letter)))
    jobs = [submit(letter, key) for letter in letters]
    jobs = [collect(job, key) for job in jobs]
    write_record(jobs)
    print("look at each background for stray lettering, marks, faces or a recognizable place before building")


# --- scrim -----------------------------------------------------------------

def with_corner(fmt: dict, size: tuple[int, int]) -> dict:
    """The format with its top-left scrim patch widened to cover this series' longer wordmark."""
    end = fmt["margin_x"] + cc.wordmark_span(WORDMARK, size) + 0.03
    x0, x1 = fmt["corner_x"]
    return {**fmt, "corner_x": (max(x0, end), max(x1, end + 0.24))}


def alpha_at(fmt: dict, x: float, y: float, strength: float) -> float:
    main = cc.falloff(y, *fmt["scrim_y"]) * (cc.falloff(x, *fmt["scrim_x"]) if fmt["scrim_x"] else 1.0)
    corner = fmt["corner"] * cc.falloff(y, *fmt["corner_y"]) * cc.falloff(x, *fmt["corner_x"])
    return strength * max(main, corner)


def zone_stats(fmt: dict, grid: list[list[int]], zone: tuple, strength: float, rgb: tuple) -> tuple[float, float]:
    x0, y0, x1, y1 = zone
    rows, cols = len(grid), len(grid[0])
    luma = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
    values = []
    for r, row in enumerate(grid):
        y = y0 + (y1 - y0) * (r + 0.5) / rows
        for c, v in enumerate(row):
            a = alpha_at(fmt, x0 + (x1 - x0) * (c + 0.5) / cols, y, strength)
            values.append(v * (1.0 - a) + luma * a)
    values.sort()
    return sum(values) / len(values), values[int(len(values) * 0.95)]


def solve_scrim(fmt: dict, path: str, size: tuple[int, int], zones: list, rgb: tuple) -> tuple:
    grids = [(zone, target, cc.zone_grid(path, size, zone)) for zone, target in zones]
    stats = lambda s: [zone_stats(fmt, grid, zone, s, rgb) for zone, _, grid in grids]
    meets = lambda result: all(m <= t[0] and p <= t[1] for (m, p), (_, t, _) in zip(result, grids))
    strength = cc.SCRIM_FLOOR
    while strength < cc.SCRIM_CEILING and not meets(stats(strength)):
        strength = round(strength + cc.SCRIM_STEP, 4)
    return strength, meets(stats(strength)), stats(0.0), stats(strength)


def band_luma(path: str, size: tuple[int, int], zone: tuple) -> tuple[float, float]:
    grid = cc.zone_grid(path, size, zone)
    values = sorted(v for row in grid for v in row)
    return sum(values) / len(values), values[int(len(values) * 0.95)]


def darken_band(src: str, dst: str, size: tuple[int, int], zone: tuple, rgb: tuple, workdir: str) -> tuple:
    """Lay a feathered local scrim over the headline zone, at the smallest strength that meets the ceiling.

    Returns (strength, met, (mean, p95)). The mask is the zone padded by 4% of the frame and blurred."""
    w, h = size
    x0, y0, x1, y1 = zone
    pad_x, pad_y = int(w * 0.04), int(h * 0.04)
    rect = "rectangle %d,%d %d,%d" % (int(w * x0) - pad_x, int(h * y0) - pad_y, int(w * x1) + pad_x, int(h * y1) + pad_y)
    mask = os.path.join(workdir, "band-mask.png")
    for step in range(2, 20):
        strength = step * 0.05
        cc.magick("-size", "%dx%d" % (w, h), "xc:black", "-fill", "white", "-draw", rect,
                  "-blur", "0x%d" % max(1, int(h * 0.03)), "-evaluate", "multiply", "%.3f" % strength, mask)
        cc.magick(src, "(", "-size", "%dx%d" % (w, h), "xc:rgb(%d,%d,%d)" % rgb, mask,
                  "-alpha", "off", "-compose", "CopyOpacity", "-composite", ")", "-compose", "Over", "-composite", dst)
        mean, p95 = band_luma(dst, size, zone)
        if mean <= cc.BAND_TARGET[0] and p95 <= cc.BAND_TARGET[1]:
            return strength, True, (mean, p95)
    return strength, False, (mean, p95)


def apply_scrim(fmt: dict, src: str, dst: str, strength: float, size: tuple[int, int], rgb: tuple, workdir: str) -> None:
    w, h = size
    mask = os.path.join(workdir, "mask.pgm")
    with open(mask, "wb") as f:
        f.write(b"P5\n%d %d\n255\n" % (w, h))
        for y in range(h):
            f.write(bytes(int(round(255 * alpha_at(fmt, (x + 0.5) / w, (y + 0.5) / h, strength))) for x in range(w)))
    cc.magick(src, "(", "-size", "%dx%d" % (w, h), "xc:rgb(%d,%d,%d)" % rgb, mask,
              "-alpha", "off", "-compose", "CopyOpacity", "-composite", ")", "-compose", "Over", "-composite", dst)


# --- type ------------------------------------------------------------------

# --- lining figures ----------------------------------------------------------
# Georgia Bold (cc.FONT_HEADLINE) has only old-style figures: its GSUB carries aalt and locl, no lnum, so "$0" reads
# like "$o". Digits in the headline are set in Charter Bold (Matthew Carter, lining figures), face 3 of the macOS
# Charter.ttc, scaled so the zero matches the height of Georgia Bold's "O". ImageMagick can't pick a face inside a
# .ttc, so that face is copied out to a standalone font file in a temp dir; run widths come from hb-shape.
import re  # noqa: E402
import struct  # noqa: E402
import subprocess  # noqa: E402

LINING_TTC, LINING_INDEX = "/System/Library/Fonts/Supplemental/Charter.ttc", 3
_LINING = {}


def ttc_face(ttc: str, index: int, dst: str) -> str:
    """Copy one face out of a TrueType collection into a standalone sfnt file."""
    with open(ttc, "rb") as f:
        data = f.read()
    if data[:4] != b"ttcf":
        sys.exit("%s is not a font collection" % ttc)
    count = struct.unpack(">I", data[8:12])[0]
    if index >= count:
        sys.exit("%s has %d faces, no index %d" % (ttc, count, index))
    off = struct.unpack(">I", data[12 + 4 * index:16 + 4 * index])[0]
    sfnt, num = data[off:off + 4], struct.unpack(">H", data[off + 4:off + 6])[0]
    records = [struct.unpack(">4sIII", data[off + 12 + 16 * i:off + 28 + 16 * i]) for i in range(num)]
    head = bytearray(sfnt + data[off + 4:off + 12])
    body, pos = bytearray(), 12 + 16 * num
    for tag, checksum, t_off, length in records:
        head += struct.pack(">4sIII", tag, checksum, pos + len(body), length)
        body += data[t_off:t_off + length] + b"\0" * (-length % 4)
    with open(dst, "wb") as f:
        f.write(bytes(head) + bytes(body))
    return dst


def lining_font() -> str:
    if "path" not in _LINING:
        _LINING["dir"] = tempfile.TemporaryDirectory()
        _LINING["path"] = ttc_face(LINING_TTC, LINING_INDEX, os.path.join(_LINING["dir"].name, "charter-bold.ttf"))
    return _LINING["path"]


def lining_scale() -> float:
    """Charter point size per Georgia point size that makes Charter's zero as tall as Georgia Bold's O."""
    if "scale" not in _LINING:
        _LINING["scale"] = cc.text_extent(cc.FONT_HEADLINE, 400, 0, "O")[1] / cc.text_extent(lining_font(), 400, 0, "0")[1]
    return _LINING["scale"]


def runs(line: str) -> list[tuple[str, bool]]:
    """The line split into (text, is_number) runs; a decimal stays one Charter run, point included."""
    return [(r, r[0].isdigit()) for r in re.findall(r"\d(?:[\d.,]*\d)?|\D+", line)]


def advance(text: str, digits: bool, px: float) -> float:
    font, extra = (lining_font(), []) if digits else (cc.FONT_HEADLINE, [])
    size = px * lining_scale() if digits else px
    out = subprocess.run(["hb-shape", *extra, "--font-size=%s" % size, font, text], capture_output=True, text=True, check=True).stdout
    return sum(float(a) for a in re.findall(r"\+(-?[\d.]+)", out))


def line_width(line: str, px: float) -> float:
    return sum(advance(text, digits, px) for text, digits in runs(line))


def headline_px(fmt: dict, size: tuple[int, int], lines: list[str]) -> int:
    limit = size[0] * fmt["headline_max_width"]
    widest = max(line_width(line, 100) for line in lines)    # mixed Georgia and Charter runs, by advance width
    return min(int(size[1] * fmt["headline_max_size"]), int(100 * limit / widest))


def headline_block(fmt: dict, size: tuple[int, int], lines: list[str]) -> dict:
    """Pixel positions of the wordmark, red rule and the headline lines, bottom-anchored."""
    w, h = size
    px = headline_px(fmt, size, lines)
    cap = cc.text_extent(cc.FONT_HEADLINE, px, 0, "H")[1]
    pitch = cc.HEADLINE_LEADING * cap
    baselines = [h * fmt["bottom"] - pitch * (len(lines) - 1 - i) for i in range(len(lines))]
    rule_h, rule_w, rule_gap = RULE
    rule_y1 = baselines[0] - cap - cap * rule_gap
    return {"x": int(w * fmt["margin_x"]), "px": px, "cap": cap, "baselines": baselines,
            "rule": (int(w * fmt["margin_x"]), round(rule_y1 - h * rule_h), round(h * rule_w), round(h * rule_h))}


def render_type(fmt: dict, dst: str, size: tuple[int, int], lines: list[str] = COVER_LINE) -> dict:
    w, h = size
    lay = headline_block(fmt, size, lines)
    x = lay["x"]
    wordmark_px = max(1, round(h * cc.WORDMARK_SIZE))
    rx, ry, rw, rh = lay["rule"]
    args = ["-size", "%dx%d" % (w, h), "xc:none",
            "-font", cc.FONT_SUPPORT, "-pointsize", str(wordmark_px),
            "-kerning", str(round(wordmark_px * cc.WORDMARK_TRACKING, 2)),
            "-fill", cc.RED, "-annotate", "+%d+%d" % (x, round(h * fmt.get("wordmark_baseline", cc.WORDMARK_BASELINE))), WORDMARK,
            "-fill", cc.RED, "-draw", "rectangle %d,%d %d,%d" % (rx, ry, rx + rw, ry + rh),
            "-kerning", "0"]
    for line, y, fill in zip(lines, lay["baselines"], [cc.PAPER] + [cc.RED] * (len(lines) - 1)):
        cx = float(x)
        for text, digits in runs(line):   # digits in Charter Bold (lining), the rest in Georgia Bold
            font, px = (lining_font(), lay["px"] * lining_scale()) if digits else (cc.FONT_HEADLINE, lay["px"])
            lead = text[:len(text) - len(text.lstrip())]   # -annotate drops leading spaces, so step over them here
            sx = cx + (advance(lead, digits, lay["px"]) if lead else 0)
            args += ["-font", font, "-pointsize", "%.2f" % px, "-fill", fill, "-annotate", "+%d+%d" % (round(sx), round(y)), text.lstrip()]
            cx += advance(text, digits, lay["px"])
    cc.magick(*args, dst)
    return lay


def type_zones(fmt: dict, size: tuple[int, int], lay: dict) -> list:
    """The headline block and the wordmark strip, each paired with the house luminance ceiling."""
    w, h = size
    x0 = fmt["margin_x"] - 0.01
    top = (lay["rule"][1] - 4) / h
    bottom = min(1.0, (lay["baselines"][-1] + lay["cap"] * 0.35) / h)
    right = min(0.99, fmt["margin_x"] + fmt["headline_max_width"] + 0.02)
    word = (x0, cc.WORDMARK_BASELINE - 0.04, min(0.99, fmt["margin_x"] + cc.wordmark_span(WORDMARK, size) + 0.01), cc.WORDMARK_BASELINE + 0.02)
    return [((x0, top, right, bottom), cc.BAND_TARGET), (word, cc.BAND_TARGET)]


def safe_check(fmt: dict, layer: str, size: tuple[int, int]) -> None:
    zone = cc.safe_zone(fmt, size)
    if not zone:
        return
    bx0, by0, bx1, by1 = cc.type_bounds(layer)
    zx0, zy0, zx1, zy1 = zone
    scale = fmt["out_size"][0] / size[0]
    inside = bx0 >= zx0 and by0 >= zy0 and bx1 <= zx1 and by1 <= zy1
    print("         type %d,%d to %d,%d in the X-card safe zone %d,%d to %d,%d (output px)   %s"
          % (bx0 * scale, by0 * scale, bx1 * scale, by1 * scale,
             zx0 * scale, zy0 * scale, zx1 * scale, zy1 * scale, "ok" if inside else "TYPE OUTSIDE THE SAFE ZONE"), flush=True)
    if not inside:
        sys.exit("type falls outside the X-card safe zone")


# --- builds ----------------------------------------------------------------

def crop_source(fmt: dict, src: str, crop_x: float, workdir: str) -> str:
    return cc.prepare_source({"out_size": fmt["out_size"]}, src, {"square_crop_x": crop_x}, workdir)


def compose(src: str, opt: dict, label: str, out_for, lines: list[str], strict: bool = False) -> None:
    """Scrim and type over a background for both formats; opt gives square_crop_x, flip and per-format overrides.

    strict (the `cover` command): if the scrim alone can't meet the luminance ceiling behind the type, the headline
    band is darkened locally, and the build stops if that still isn't enough."""
    for name, fmt in FORMATS.items():
        with tempfile.TemporaryDirectory() as work:
            source = src
            if opt.get("flip"):   # mirrored so the subject clears the type; no text in the image to reverse
                source = os.path.join(work, "flipped.png")
                cc.magick(src, "-flop", source)
            cropped = crop_source(fmt, source, opt["square_crop_x"], work)
            size = cc.image_size(cropped)
            layer = os.path.join(work, "type.png")
            fmt = with_corner({**fmt, **opt.get(name, {})}, size)   # per-format: "headline_max_width"
            lay = render_type(fmt, layer, size, lines)
            zones = type_zones(fmt, size, lay)
            strength, met, before, after = solve_scrim(fmt, cropped, size, zones, DEEP_RGB)
            print(cc.describe("%s %s" % (label, name), strength, met, before, after), flush=True)
            safe_check(fmt, layer, size)
            scrimmed, composed = os.path.join(work, "scrimmed.png"), os.path.join(work, "composed.png")
            apply_scrim(fmt, cropped, scrimmed, strength, size, DEEP_RGB, work)
            if not met and (strict or opt.get("band_boost")):
                boosted = os.path.join(work, "boosted.png")
                s2, met, (m2, p2) = darken_band(scrimmed, boosted, size, zones[0][0], DEEP_RGB, work)
                print("         band darkened locally at %.2f -> %5.1f/%3.0f   %s" % (s2, m2, p2, "ok" if met else "TARGET NOT MET"), flush=True)
                scrimmed = boosted
            if strict and not met:
                sys.exit("the ground behind the type is too bright for this line on this option; try a shorter line or another --option")
            cc.composite_type(scrimmed, layer, composed, size, work)
            final = out_for(name)
            cc.magick(composed, "-resize", "%dx%d!" % fmt["out_size"], "-strip", "-depth", "8", final)
            print("         wrote", final if strict else os.path.relpath(final, HERE))


def build_photo(letter: str) -> None:
    src = background_path(letter)
    if not os.path.exists(src):
        sys.exit("option %s has no background at %s; run generate first" % (letter, src))
    compose(src, OPTIONS[letter], letter, lambda name: out_path(letter, name), COVER_LINE)


def split_line(text: str) -> list[str]:
    """A cover line as headline lines: at " | " if given, else after each sentence."""
    parts = text.split("|") if "|" in text else re.split(r"(?<=[.?!])\s+", text)
    lines = [p.strip() for p in parts if p.strip()]
    if not 1 <= len(lines) <= 3:
        sys.exit("a cover line sets as one to three lines; got %d: %r" % (len(lines), lines))
    return lines


def request_record(letter: str) -> dict:
    """Seed and request id for an option, read back from prompts.md."""
    out = {"seed": OPTIONS[letter]["seed"]}
    if os.path.exists(RECORD):
        with open(RECORD) as f:
            m = re.search(r"^## Option %s\n(.+?)(?=^## |\Z)" % letter, f.read(), re.M | re.S)
        req = re.search(r"^- Request: (\S+)", m.group(1), re.M) if m else None
        if req:
            out["request"] = req.group(1)
    return out


def build_cover(piece: str, text: str, letter: str) -> None:
    """One week's cover: PIECE/figures/cover-fal-*.png and cover.json, from the saved background. No fal.ai call."""
    piece = os.path.abspath(os.path.expanduser(piece))
    if not os.path.isdir(piece):
        sys.exit("no piece folder at %s" % piece)
    src = background_path(letter)
    if not os.path.exists(src):
        sys.exit("option %s has no saved background at %s" % (letter, src))
    lines = split_line(text)
    draft = os.path.join(piece, "draft.md")
    if os.path.exists(draft):
        with open(draft) as f:
            body = cc.normalize(f.read())
        if cc.normalize(" ".join(lines)) not in body:
            print("NOTE: the cover line is not verbatim in %s" % draft)
    else:
        print("NOTE: no draft.md in the piece folder yet, so the cover line was not checked against it")
    figures = os.path.join(piece, "figures")
    os.makedirs(figures, exist_ok=True)
    compose(src, OPTIONS[letter], "cover", lambda name: os.path.join(figures, cc.FORMATS[name]["out_name"]), lines, strict=True)
    record = {"builder": "series-cover", "series": SERIES["series"], "wordmark": WORDMARK, "headline": lines,
              "option": letter, "background": os.path.relpath(src, REPO), "model": cc.MODEL, **request_record(letter),
              "rebuild": "python3 %s cover %s %s --option %s" % (os.path.relpath(os.path.abspath(__file__), REPO),
                                                                os.path.relpath(piece, REPO), json.dumps(" | ".join(lines)), letter)}
    with open(os.path.join(figures, "cover.json"), "w") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("         wrote", os.path.join(figures, "cover.json"))


def contact_sheet() -> None:
    tiles = []
    for letter in OPTIONS:
        for name in FORMATS:
            path = out_path(letter, name)
            if not os.path.exists(path):
                sys.exit("missing %s; build it first" % os.path.relpath(path, HERE))
            tiles += ["-label", "%s  %s" % (letter, os.path.basename(path)), path]
    sheet = os.path.join(HERE, "contact-sheet.png")
    cc.magick("montage", *tiles, "-font", cc.FONT_SUPPORT, "-pointsize", "22", "-fill", "#16284A",
              "-background", cc.PAPER, "-tile", "2x%d" % len(OPTIONS), "-geometry", "600x600>+18+14", sheet)
    print("wrote", os.path.relpath(sheet, HERE))


def build(letters: list[str]) -> None:
    for letter in letters:
        build_photo(letter)
    if sorted(letters) == sorted(OPTIONS):
        contact_sheet()


def main(argv: list[str]) -> None:
    if argv and argv[0] == "cover":
        ap = argparse.ArgumentParser(prog="build_series.py cover")
        ap.add_argument("piece", help="piece folder, e.g. playoff-money-2026/week-02-first-round")
        ap.add_argument("line", help='cover line, e.g. "$116 million. Not all of it stays."')
        ap.add_argument("--option", default=SERIES["option"], choices=sorted(OPTIONS))
        a = ap.parse_args(argv[1:])
        return build_cover(a.piece, a.line, a.option)
    if not argv or argv[0] not in ("prompt", "generate", "build", "sheet"):
        sys.exit(__doc__)
    letters = [a.upper() for a in argv[1:]] or list(OPTIONS)
    if any(x not in OPTIONS for x in letters):
        sys.exit(__doc__)
    if argv[0] == "prompt":
        for letter in letters:
            print("== option %s, seed %d\n%s\n" % (letter, OPTIONS[letter]["seed"], option_prompt(letter)))
    elif argv[0] == "generate":
        generate(letters)
    elif argv[0] == "build":
        build(letters)
    else:
        contact_sheet()


if __name__ == "__main__":
    main(sys.argv[1:])

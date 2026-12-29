#!/usr/bin/env python3
"""Berries on the approved bushes (note 152): hand placed on the lit crown, in the colours of the
approved berry icons.

    python3 scripts/art/berry_bushes.py            writes art-source/scenery/<bush>-berries[-fall].png
    python3 scripts/art/berry_bushes.py --review   only the review picture

The review picture goes to art-source/build/review/berry-bushes.png (git ignored): each bush bare
and full in spring and in fall, on the season's grass with the game's ground shadow.
"""
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

SRC = os.path.join(ROOT, "art-source", "scenery")
# Top left pixel of each berry, by hand: in twos and threes on the lit clumps, none on the outline.
SPOTS = {
    "bush-a": [(9, 6), (11, 8), (9, 10), (18, 7), (20, 10), (24, 11), (22, 13), (4, 13), (6, 16),
               (13, 15), (16, 16), (14, 18), (27, 15)],
    "bush-b": [(12, 7), (7, 9), (10, 9), (18, 5), (21, 7), (25, 11), (23, 14), (4, 13), (7, 15),
               (14, 13), (17, 14), (15, 16), (12, 19)],
    "bush-small-a": [(5, 7), (8, 5), (12, 6), (3, 10), (9, 9), (12, 10), (10, 12)],
    "bush-small-b": [(4, 5), (7, 6), (9, 9), (4, 9), (10, 6)],
}
# Rows of a berry: a glint at the top left, the body, a dark foot. 3 by 3 px.
SHAPE = ["hm.", "mmd", ".dd"]
COLOURS = {
    "spring": {"h": (252, 220, 187), "m": (224, 146, 67), "d": (133, 49, 24)},
    "fall": {"h": (204, 102, 167), "m": (75, 20, 92), "d": (42, 12, 61)},
}
PALETTE = {"spring": "home", "fall": "home-fall"}


def full(bush, season):
    idx = px.read_indexed(os.path.join(SRC, f"{bush}.png")).copy()
    bare = idx.copy()
    for x0, y0 in SPOTS[bush]:
        for dy, row in enumerate(SHAPE):
            for dx, c in enumerate(row):
                y, x = y0 + dy, x0 + dx
                if c == "." or y >= idx.shape[0] or x >= idx.shape[1]:
                    continue
                # Only over leaves: never the outline's outside, the trunk or the grass at the foot.
                if px.RAMP_OF[bare[y][x]] == "leaf" and px.STEP_OF[bare[y][x]] > 0:
                    idx[y][x] = px.PAL.index(COLOURS[season][c])
    return idx


def save(idx, path):
    im = Image.fromarray(idx.astype("uint8"), "P")
    im.putpalette(px.flat_palette())
    im.save(path, transparency=0)


def review():
    z, cw, ch = 6, 44, 40
    out = Image.new("RGB", (cw * 4, ch * 4))
    for r, season in enumerate(("spring", "fall")):
        pal = px.variant_palette(PALETTE[season])
        for c, bush in enumerate(SPOTS):
            for k, idx in enumerate((px.read_indexed(os.path.join(SRC, f"{bush}.png")),
                                     full(bush, season))):
                cell = Image.new("RGBA", (cw, ch), pal[px.INDEX_OF[("lawn", 4)]] + (255,))
                pic = Image.fromarray(px.to_rgba(idx, pal), "RGBA")
                w = 28 if pic.width > 24 else pic.width - 2
                shade = Image.new("RGBA", (cw, ch))
                h = max(round(w * 0.3), 3)
                ImageDraw.Draw(shade).ellipse(
                    [cw // 2 - w // 2, 34 - h // 2, cw // 2 + w // 2, 34 + h // 2], fill=(20, 40, 30, 90))
                cell.alpha_composite(shade)
                cell.alpha_composite(pic, (cw // 2 - pic.width // 2, 35 - pic.height))
                out.paste(cell.convert("RGB"), (c * cw, (r * 2 + k) * ch))
    path = os.path.join(ROOT, "art-source", "build", "review", "berry-bushes.png")
    out.resize((out.width * z, out.height * z), Image.NEAREST).save(path)
    print(path)


if "--review" not in sys.argv:
    for b in SPOTS:
        save(full(b, "spring"), os.path.join(SRC, f"{b}-berries.png"))
        save(full(b, "fall"), os.path.join(SRC, f"{b}-berries-fall.png"))
review()

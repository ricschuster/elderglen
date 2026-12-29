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
# Top left pixel of each berry, by hand: uneven bunches of one to three on the lit clumps, none on the outline.
SPOTS = {
    "bush-a": [(9, 7), (13, 8), (11, 12), (19, 6), (21, 11), (25, 12), (4, 13), (5, 18), (14, 16),
               (18, 18), (24, 17), (16, 5)],
    "bush-b": [(12, 6), (7, 10), (11, 11), (19, 6), (23, 10), (21, 14), (4, 14), (7, 18), (13, 16),
               (17, 14), (25, 17), (15, 19)],
    "bush-small-a": [(8, 5), (3, 10), (7, 10), (13, 11), (10, 9)],
    "bush-small-b": [(5, 5), (9, 7), (3, 9), (9, 8)],
}
# Rows of a berry, 4 by 4 px: a glint at the top left, the body, a dark side and foot (d), and the
# dark rim on the leaves below and to the right (o). The light is from the top left.
SHAPE = [".hm..", "hmmdo", "mmddo", ".ddo.", ".oo.."]
# Master palette colours. `o` is the dark rim: deep green leaf in spring, deepest plum in fall.
COLOURS = {
    "spring": {"h": (252, 220, 187), "m": (224, 146, 67), "d": (133, 49, 24), "o": (4, 46, 35)},
    "fall": {"h": (250, 175, 195), "m": (124, 36, 128), "d": (75, 20, 92), "o": (42, 12, 61)},
}
PALETTE = {"spring": "home", "fall": "home-fall"}


def full(bush, season):
    idx = px.read_indexed(os.path.join(SRC, f"{bush}.png")).copy()
    bare = idx.copy()
    for x0, y0 in SPOTS[bush]:
        for dy, row in enumerate(SHAPE):
            for dx, c in enumerate(row):
                y, x = y0 + dy, x0 + dx
                if c == ".":
                    continue
                inside = y < idx.shape[0] and x < idx.shape[1]
                # Only over leaves: never the outline's outside, the trunk or the grass at the foot.
                leaf = inside and px.RAMP_OF[bare[y][x]] == "leaf" and px.STEP_OF[bare[y][x]] > 0
                if c == "o":
                    # The shadow gives way to the outline and to a berry already there.
                    if leaf and px.RAMP_OF[idx[y][x]] == "leaf":
                        idx[y][x] = px.PAL.index(COLOURS[season][c])
                    continue
                if not leaf:
                    raise SystemExit(f"{bush}: the berry at {(x0, y0)} is cut at {(x, y)}")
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

#!/usr/bin/env python3
"""Review sheets for the note 138 O4 seed: the hermit's tower (summer and winter) beside the
approved Outpost, library, forge hut and healer, each with a human and a Brimmer on the game
ground shadow, the map door tile marked in magenta. Writes art-source/build/review/
o4-tower-seed-1x.png and o4-tower-seed-3x.png (not committed). Winter on the home-winter palette."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mock_buildings as mb  # noqa: E402
from mock_buildings import px  # noqa: E402
from mock_other_buildings import figure, with_people  # noqa: E402
from PIL import Image  # noqa: E402

OBJ = os.path.join(mb.ROOT, "art-source", "objects")
WINTER = px.variant_palette("home-winter")
DOOR_X0, DOOR_X1 = 48, 63  # the map door tile (4th of 7)


def load(n, winter=False):
    a = px.read_indexed(os.path.join(OBJ, n + ".png"))
    return Image.fromarray(px.to_rgba(a, WINTER), "RGBA") if winter else mb.rgba(a)


def tower(winter=False):
    out = load("hermit-tower-winter" if winter else "hermit-tower", winter).copy()
    mag = (255, 0, 255, 255)
    for x in range(DOOR_X0, DOOR_X1 + 1):  # review only: the map door tile
        out.putpixel((x, out.height - 1), mag)
    for x in (DOOR_X0, DOOR_X1):
        for y in range(out.height - 5, out.height):
            out.putpixel((x, y), mag)
    return out


def widen(img, label, f):
    need = int(f.getlength(label)) + 10
    if img.width >= need:
        return img
    out = Image.new("RGBA", (need, img.height), (0, 0, 0, 0))
    out.alpha_composite(img, (0, 0))
    return out


def main():
    os.makedirs(mb.REVIEW, exist_ok=True)
    human, brimmer = figure("human-m", "hair-short"), figure("halfling-f", "hair-short")
    wp = lambda i: with_people(i, human, brimmer)
    layout = [
        [("approved: Outpost", wp(load("outpost"))), ("approved: library", wp(load("library"))),
         ("approved: forge hut", wp(load("forge-hut"))), ("approved: healer", wp(load("healer")))],
        [("hermit's tower", wp(tower())), ("hermit's tower winter", wp(tower(True)))],
    ]
    for scale, fs in ((1, 8), (3, 5)):
        f = mb.font(fs * (1 if scale == 1 else 2))
        padded = [[(lab, widen(img, lab, f)) for lab, img in row] for row in layout]
        mb.sheet_set(scale, f"o4-tower-seed-{scale}x.png", padded, fs=fs)
    print(f"O4 review: hermit's tower summer/winter; sheets o4-tower-seed-1x/3x.png in {mb.REVIEW}")


if __name__ == "__main__":
    main()

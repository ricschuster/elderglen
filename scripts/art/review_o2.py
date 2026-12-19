#!/usr/bin/env python3
"""Review sheets for the note 138 O2 seed: forge hut (open with props, shut, winter) and the mine
mouth, beside the approved library and smithy, each with a human and a Brimmer on the game ground
shadow. Writes art-source/build/review/o2-seed-1x.png and o2-seed-3x.png (not committed)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mock_buildings as mb  # noqa: E402
from mock_buildings import px  # noqa: E402
from mock_other_buildings import figure, with_people  # noqa: E402
from PIL import Image  # noqa: E402

OBJ = os.path.join(mb.ROOT, "art-source", "objects")


def load(n):
    return mb.rgba(px.read_indexed(os.path.join(OBJ, n + ".png")))


def forge(state, winter=False, props=False):
    b = load("forge-hut-winter" if winter else "forge-hut")
    out = Image.new("RGBA", (b.width, b.height + 6), (0, 0, 0, 0))
    out.alpha_composite(b, (0, 0))
    out.alpha_composite(load("forge-hut-door-" + state), (0, 0))
    if props:
        p = load("forge-hut-props")
        for (x, w, at) in ((0, 24, 104), (24, 32, 128), (56, 24, 2)):
            out.alpha_composite(p.crop((x, 0, x + w, 32)), (at, out.height - 32))
    for x in range(48, 64):  # review only: the map door tile
        out.putpixel((x, out.height - 1), (255, 0, 255, 255))
    for x in (48, 63):
        for y in range(out.height - 5, out.height):
            out.putpixel((x, y), (255, 0, 255, 255))
    return out


def main():
    os.makedirs(mb.REVIEW, exist_ok=True)
    human, brimmer = figure("human-m", "hair-short"), figure("halfling-f", "hair-bob")
    wp = lambda i: with_people(i, human, brimmer)
    appr = [("approved, for comparison: library", wp(load("library"))), ("approved: smithy", wp(load("smithy")))]
    layout = [
        appr,
        [("forge hut open (building + open leaves + props)", wp(forge("open", props=True))),
         ("forge hut shut (no props)", wp(forge("shut")))],
        [("forge hut winter, shut", wp(forge("shut", winter=True))),
         ("mine mouth", wp(load("mine-mouth")))],
        [("mine mouth winter", wp(load("mine-mouth-winter")))],
    ]
    for scale in (1, 3):
        mb.sheet_set(scale, f"o2-seed-{scale}x.png", layout, fs=10)
    print(f"O2 seed review: forge open/shut/winter, mine mouth and winter; sheets o2-seed-1x/3x.png in {mb.REVIEW}")


if __name__ == "__main__":
    main()

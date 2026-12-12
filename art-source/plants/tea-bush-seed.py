"""The tea bush finish (Package TB1, note 115, 2026-12-12): hand drawn leaf blades.

Seeds the four tea bush pictures, each a 16x32 cell standing on one tile, from the PT1b
blockouts (`shapes_pt1b.py`, `TEA`): tea-bush-0 (a cutting, 7 px), -1 (young, three clumps,
12 px), -2 (grown, a tall jagged bush the width of its tile, 20 px) and -bearing (the grown
bush with pale fresh blades standing on its top, the leaf to pick, 22 px).

Each picture is a hand drawn grid, one digit a pixel: the `crop` step (0 the closed outline and
the crisp parting under a blade, 1 the deep gaps, 2 to 4 the blades), `.` empty. Every blade is
placed by hand as FT1d's leaves (`leaves_hand.py`) at bush scale: a pointed lens two pixels wide
and three to five long, its lit left a step above its shaded right, light from the top left,
standing up on top, pointing out at the sides and drooping at the foot, its tip a single pixel
capped by the outline (the jagged edge). Blade layouts were drafted with a scratch blade line
script (not kept), then drawn by hand at 8x over two look rounds.

Colour: the darker blue green `crop` ramp only (a core ramp, the same in every season
variant, so the bush is an evergreen and never reads as a fruit tree sapling), `crop` 4 the
brightest on the body; the bearing's fresh blades are the only `crop` 5 pixels (not `emerald`,
which turns gold in fall and beige in winter, while the bush bears in fall too).

The PNGs are the source after this seed (the px shape pass edits them), so it refuses to
write over them without --force; --out <dir> writes a trial elsewhere.

    python3 art-source/plants/tea-bush-seed.py [--out dir] [--force]
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import px  # noqa: E402

W, H = 16, 32
# name: (top row in the cell, rows); the bottom row is the cell's last (the foot on the tile)
GRIDS = {}
GRIDS["tea-bush-0"] = (25, [
    ".......0........",
    "...0..040..0....",
    ".0040.0430030.0.",
    "0404301430320020",
    "0330430430320210",
    ".02212132121110.",
    "..000000000000..",
])
GRIDS["tea-bush-1"] = (20, [
    ".......0........",
    "...0..040.0.....",
    "..0400443030.0..",
    ".04430433032030.",
    "0434304320321320",
    "0320320320210210",
    ".01421321310210.",
    "0304302132021210",
    ".02320123201210.",
    "..012102121010..",
    "...0111111110...",
    "....00000000....",
])
GROWN = [  # the grown bush below its top tier, shared by -2 and -bearing
    "0401230131221030",
    "0430140104010320",
    ".04304301430330.",
    "011203240320120.",
    "0401124302130130",
    "0430104301320320",
    ".04301330131320.",
    ".01204021320110.",
    "0301430132011020",
    "0320320132010210",
    ".02112022112110.",
    "..022102102210..",
    "...0112111210...",
    "....01111110....",
    ".....000000.....",
]
GRIDS["tea-bush-2"] = (12, [
    "........0.......",
    "....0..040..0...",
    "...04004430030..",
    "..0443043303320.",
    ".0.043143213200.",
] + GROWN)
GRIDS["tea-bush-bearing"] = (10, [
    "....0...0...0...",
    "...050.050.050..",
    "..055405540540..",
    "..054155411540..",
    "..0411541214110.",
    "..0221021101210.",
    ".0.033132112100.",
] + GROWN)


def picture(name):
    y0, rows = GRIDS[name]
    assert y0 + len(rows) == H, name
    idx = np.zeros((H, W), np.uint8)
    for k, row in enumerate(rows):
        assert len(row) == W, (name, k)
        for x, c in enumerate(row):
            if c != ".":
                idx[y0 + k, x] = px.INDEX_OF[("crop", int(c))]
    return idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for name in GRIDS:
        path = os.path.join(a.out, f"{name}.png")
        if os.path.exists(path) and not a.force:
            raise SystemExit(f"{path} exists (the PNG is the source); --force to overwrite")
        px.write_indexed(picture(name), path)
        print("wrote", path)


if __name__ == "__main__":
    main()

"""ID2 (note 115): split the decor sheet and place the ID1 shapes as placeholders.

Reads the grids of `shapes_id1.py` (never changes them) and writes:

    art-source/decor/tall/<cell-name>.png   one picture per standing piece, feet on the bottom row
    art/placed/placed-decor.png/.json       the 12 flat cells, 16x16, pixels unchanged
    art/placed/placed-decor-tall.png/.json  20 one tile pieces, 16x32
    art/placed/placed-decor-bird.png/.json  the bird house, 16x48
    art/placed/placed-decor-wide.png/.json  doghouses and cat trees, 32x32

Safe to run again: the flat cells are read by name from the current `placed-decor` sheet.

    python3 art-source/decor/place_id1.py
"""
import json
import os

import numpy as np
from PIL import Image

import shapes_id1 as s

ROOT = s.dt.ROOT
PLACED = os.path.join(ROOT, "art", "placed")
TALL_DIR = os.path.join(s.HERE, "tall")
COLS = 10


def write_sheet(name, cell, items):
    """items: [(cell name, RGBA image)] in name order, laid left to right in COLS columns."""
    w, h = cell
    cols = min(COLS, len(items))
    rows = -(-len(items) // cols)
    sheet = Image.new("RGBA", (cols * w, rows * h), (0, 0, 0, 0))
    for i, (_, im) in enumerate(items):
        assert im.size == (w, h), (name, im.size)
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(os.path.join(PLACED, name + ".png"))
    with open(os.path.join(PLACED, name + ".json"), "w") as f:
        json.dump({"cell": [w, h], "names": [n for n, _ in items]}, f, indent=2)
        f.write("\n")
    print(name, sheet.size, len(items))


def main():
    old = json.load(open(os.path.join(PLACED, "placed-decor.json")))
    sheet = Image.open(os.path.join(PLACED, "placed-decor.png")).convert("RGBA")
    ow, oh = old["cell"]
    cols = sheet.width // ow
    flat = []
    for i, n in enumerate(old["names"]):
        if n in s.SHAPES:
            continue
        x, y = (i % cols) * ow, (i // cols) * oh
        flat.append((n, sheet.crop((x, y, x + ow, y + oh))))
    pal = s.px.variant_palette("home")
    os.makedirs(TALL_DIR, exist_ok=True)
    groups = {(16, 32): [], (16, 48): [], (32, 32): []}
    for n in sorted(s.SHAPES):
        im = s.rgba(s.build(n), pal)
        im.save(os.path.join(TALL_DIR, n + ".png"))
        groups[s.CELL.get(n, (16, 32))].append((n, im))
    write_sheet("placed-decor", (16, 16), flat)
    write_sheet("placed-decor-tall", (16, 32), groups[(16, 32)])
    write_sheet("placed-decor-bird", (16, 48), groups[(16, 48)])
    write_sheet("placed-decor-wide", (32, 32), groups[(32, 32)])


if __name__ == "__main__":
    main()

"""I2c review: the farm house fixtures in the human set. Writes
`art-source/build/review/i2c-fixtures.png`.

    python3 art-source/interiors/review_i2c.py

Left: the kitchen back wall at tier 1 and the nursery at tier 2, 3x, plus the divorce chest
crop (the chest is a spouse-room fixture, forced visible here). Right: the raw pieces at 6x.
Reuses the key frame's shell and ground shadow (`keyframe_farmhouse.py`); the crop is swapped
per panel and the start furniture is left out.
"""
import os

import numpy as np
from PIL import Image

import keyframe_farmhouse as kf

OUT = os.path.join(kf.ROOT, "art-source", "build", "review", "i2c-fixtures.png")
TS, Z = kf.TS, kf.Z
PIECES = ["stove", "fridge", "divorce-chest", "crib", "child-bed"]
# (title, crop in tiles x0, y0, x1, y1, tier layers over the ground, extra marker layers)
PANELS = [
    ("Kitchen back wall, tier 1", (21, 25, 33, 32), ("ground-t1",), ()),
    ("Nursery, tier 2", (36, 13, 54, 21), ("ground-t1", "ground-t2"), ("markers-fixtures-t2",)),
    ("Divorce chest (forced visible)", (47, 33, 56, 41), ("ground-t1",),
     ("markers-fixtures-chest-t1",)),
]


def panel(title, crop, tier, extra, pal):
    kf.CROP = crop
    kf.wear = lambda *a: None  # the worn hollows are tier 1 start room only
    ground, fixtures, exits = kf.load_map(extra, tier)
    base = kf.shell(ground, [])
    out = Image.fromarray(kf.px.to_rgba(base, pal), "RGBA")
    x0, y0 = crop[0], crop[1]
    tiles = kf.seed.load()
    stand = []
    for name, tx, ty, tw in fixtures:
        art = kf.FIXTURE_ART.get(name)
        if not art or not (crop[0] <= tx < crop[2] and crop[1] <= ty < crop[3]):
            continue
        im = Image.fromarray(kf.px.to_rgba(tiles[art], pal), "RGBA")
        rows = kf.FIXTURE_ROWS.get(name, 1)
        stand.append((im, (tx - x0) * TS, (ty + rows - y0) * TS))
    for im, x, ground_y in sorted(stand, key=lambda t: t[2]):
        kf.rs.under(out, x + im.width / 2, ground_y, kf.rs.prop_size(im.width), "dirt", 1)
        out.alpha_composite(im, (x, ground_y - im.height))
    return out.resize((out.width * Z, out.height * Z), Image.NEAREST)


def main():
    pal = kf.px.variant_palette("home")
    panels = [panel(*p, pal) for p in PANELS]
    tiles = kf.seed.load()
    raw = []
    for n in PIECES:
        im = Image.fromarray(kf.px.to_rgba(tiles[n], pal), "RGBA")
        bg = Image.new("RGBA", im.size, (122, 108, 94, 255))
        bg.alpha_composite(im)
        raw.append(bg.resize((im.width * 6, im.height * 6), Image.NEAREST))
    pad, lab = 16, 18
    lw = max(p.width for p in panels)
    lh = sum(lab + p.height + pad for p in panels)
    rw = max(r.width for r in raw)
    rh = sum(lab + r.height + pad for r in raw)
    canvas = Image.new("RGBA", (pad + lw + pad + rw + pad, pad + max(lh, rh)), (50, 46, 44, 255))
    y = pad
    for (title, *_), p in zip(PANELS, panels):
        kf.label(canvas, title + " (3x)", pad, y)
        canvas.alpha_composite(p, (pad, y + lab))
        y += lab + p.height + pad
    y = pad
    for n, r in zip(PIECES, raw):
        kf.label(canvas, n + " (6x)", pad + lw + pad, y)
        canvas.alpha_composite(r, (pad + lw + pad, y + lab))
        y += lab + r.height + pad
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    canvas.save(OUT)
    print("wrote", os.path.relpath(OUT, kf.ROOT), canvas.size)


if __name__ == "__main__":
    main()

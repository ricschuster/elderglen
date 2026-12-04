#!/usr/bin/env python3
"""grass-winter-seed: flat snow over the lawn (note 120 rulings 1 and 4, package 31).

Writes terrain/grass-spring-winter.png (and its names file) from terrain/grass-spring.png:
the winter sibling of the grass dual grid source (the season sibling rule makes it
`<stem>-winter`). Every turf pixel becomes the base step (turf 3, recoloured to lawn 3,
the pale cyan white of `home-winter`), so no blade texture shows, and a few sparse dots
of turf 1 (lawn 1, a pale sky blue) are scattered over it: about one pixel in 150, single
pixels or short pairs, kept off each piece's border pixels so the pieces still join.

Deterministic: a fixed seed per piece name. Rerun after changing the numbers, then
`npm run art:export`.
"""
import os
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

SRC = os.path.join(HERE, "grass-spring.png")
OUT = os.path.join(HERE, "grass-spring-winter.png")
TURF = list(range(94, 102))
T1, T3 = 95, 97
RATE = 1 / 150  # dots per opaque pixel


def piece(a, name):
    rng = np.random.default_rng(zlib.crc32(name.encode()) ^ 0x5A0F)
    out = a.copy()
    turf = np.isin(a, TURF)
    out[turf] = T3
    h, w = a.shape
    inner = np.zeros_like(turf)
    inner[1:h - 1, 1:w - 2] = True
    spots = np.argwhere(turf & inner)
    n = int(round(len(spots) * RATE + rng.uniform(-0.5, 0.5)))
    if n <= 0 or not len(spots):
        return out
    for y, x in spots[rng.choice(len(spots), size=min(n, len(spots)), replace=False)]:
        out[y, x] = T1
        if rng.random() < 0.3 and turf[y, x + 1]:
            out[y, x + 1] = T1
    return out


def main():
    idx, cell, names = px.read_sheet(SRC)
    cells = px.sheet_cells(idx, cell, names)
    out = np.zeros_like(idx)
    per_row = idx.shape[1] // cell[0]
    for i, n in enumerate(names):
        y, x = (i // per_row) * cell[1], (i % per_row) * cell[0]
        out[y:y + cell[1], x:x + cell[0]] = piece(cells[n], n)
    px.write_indexed(out.astype(np.uint8), OUT)
    with open(os.path.join(HERE, "grass-spring.json")) as f:
        meta = f.read()
    with open(os.path.join(HERE, "grass-spring-winter.json"), "w") as f:
        f.write(meta)


main()

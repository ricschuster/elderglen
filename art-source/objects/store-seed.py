#!/usr/bin/env python3
"""store-seed: the Brimmer general store (note 126, ST1).

Writes objects/store.png and objects/store-winter.png (160 by 168). The drawing is the owner's
MB3 store3() (scripts/art/mock_buildings.py), copied here and compacted to the 10 tile lot
(note 127: 44, 52, door tile (49, 59)): a turf burrow mound with two round windows and a chimney,
a shingle eave, and a tiled, timber shopfront under it with a fascia sign board and a cap sign,
a bay window of goods, an azure door, a hat peg, the Help Wanted notice board, crates, sacks and
a barrel. The mock was 176 wide with the door right of centre (x 108); here the door is at x 88,
so the facade is rearranged, nothing is scaled: the facade runs 3 to 156 (was 8 to 167), the sign
board is 28 to 148 (was 30 to 150), the bay is on the left at 22 to 72 (was 24 to 84, now with
two mullions), the door is at 78 to 98 (was 98 to 118), the barrel stands right of the door, the
notice board is at 112 to 134 (was 130 to 152), the crates are at x 138 and 134 (were 156 and
150) and the third sack is dropped. The mound (half width 48, two windows, two chimneys) is
unchanged. Winter sibling: snow on the mound top, the eave,
the sign cap and the props; no speckle.
Anchor: the door's foot step (88, 167); door tile (49, 59), lot x 44, y 52, 10 by 8 tiles.

The seed of the shape pass (ST1b). Run from art-source/:
    python3 objects/store-seed.py
Once ST1b has run, set FROZEN = True: the PNGs are then the source and this script refuses to
write over them unless --force.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = True  # ST1b ran: the PNGs are the source (use --force to reseed)
NAMES = ("store",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

LEDGE = {"post", "wool", "cream", "gold", "stone", "paint", "siding", "roof"}


def store():
    C = mb.C
    W, H = 160, 168
    c = C(W, H, 31)
    mb.mound(c, 88, 48, 3, 46, 74, 118, footing=False)
    mb.window_round(c, 56, 89)
    mb.window_round(c, 120, 89)
    mb.chimney(c, 58, 12, 44, w=10)
    mb.chimney(c, 108, 6, 40, w=10)
    x0, x1 = 3, 156
    mb.shingles(c, x0 - 3, x1 + 3, 100, 112, "roof", 5, 4, 3, scallop=5)
    c.rect(x0 - 3, 113, x1 + 3, 114, "post", 2)
    c.rect(x0 - 3, 113, x1 + 3, 113, "post", 4)
    mb.tiled(c, x0, x1, 115, 135)  # the tiled front, hung tiles
    c.planks(x0, 136, x1, 167, "siding", 4, 5, 3, pitch=4)
    c.rect(x0, 135, x1, 135, "post", 1)
    for px_ in (x0, x1 - 5):
        c.rect(px_, 115, px_ + 5, 167, "post", 3)
        c.rect(px_, 115, px_, 167, "post", 4)
        c.rect(px_ + 5, 115, px_ + 5, 167, "post", 1)
    # fascia sign board with a flat cap sign, centred over the door
    c.box(28, 121, 148, 131, ("paint", 3), ("post", 1), ("paint", 4))
    for x in range(34, 144, 8):
        c.put(x, 126, "gold", 3)
        c.put(x + 1, 126, "gold", 2)
    mb.hat(c, 88, 132, 14, ("wool", 3), ("wool", 4), "cap", ("cloth", 3))
    # bay window on the left: sill panel, mullions, goods
    c.box(22, 138, 72, 167, ("post", 3), ("post", 1))
    c.rect(24, 140, 70, 156, "post", 1)
    mb.bay_goods(c, 26, 142, 68, 154)
    for mx in (39, 55):
        c.rect(mx, 140, mx + 1, 156, "post", 3)
    c.rect(22, 156, 72, 157, "post", 4)
    c.planks(24, 158, 70, 166, "post", 3, 4, 1, pitch=3)
    # door, with a step
    mb.front_door(c, 78, 166, 20, 30, ("azure", 3), ("azure", 4), ("azure", 1))
    c.rect(74, 167, 102, 167, "stone", 3)
    mb.hat_peg(c, 103, 146, 3)
    # the Help Wanted notice board
    c.box(112, 138, 134, 158, ("post", 3), ("post", 1), ("post", 4))
    c.rect(114, 140, 132, 156, "cream", 2)
    c.rect(115, 141, 131, 142, "fruit", 3)  # HELP WANTED strip
    for k, (nx, ny, nw, nh) in enumerate(((115, 144, 7, 8), (124, 145, 7, 6), (116, 153, 6, 3), (125, 152, 7, 4))):
        c.rect(nx, ny, nx + nw - 1, ny + nh - 1, "cream", 4 if k % 2 else 3)
        for ly in range(ny + 2, ny + nh - 1, 2):
            c.rect(nx + 1, ly, nx + nw - 2, ly, "cream", 1)
    # crates, sacks, barrel
    mb.crate(c, 138, 152, 12, 12)
    mb.crate(c, 134, 160, 10, 8)
    mb.sack(c, 6, 150, 12, 17, "cream", 3)
    mb.sack(c, 17, 154, 11, 13, "gold", 2)
    mb.barrel(c, 101, 156, 9, 11)
    c.outline()
    return c.a.copy()


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    top = {}
    for x in range(w):
        for y in range(h):
            if a[y, x]:
                top[x] = y
                break
    # the mound (and chimney cap): a cap from each column's top edge, thick on the crown
    for x in range(w):
        y0 = top.get(x)
        if y0 is None or y0 > 70:
            continue
        depth = int(round(2 + 5 * max(0.0, 1 - (y0 - 12) / 40)))
        depth += (x * 5) % 3 - 1
        if (58 <= x <= 67 or 108 <= x <= 117) and y0 < 50:
            depth = 3  # the chimneys' caps
        for d in range(1, depth + 1):
            y = y0 + d
            if y >= h or ramp(x, y) is None:
                break
            out[y, x] = S7 if d < depth else S5
        out[y0, x] = S7
    # ledges with open air above: the eave, the sign cap and board, sill, sacks, crates, barrel
    for y in range(1, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    out[y - 1, xx] = S7
                    out[y, xx] = S5
                x = x1
            x += 1
    # the eave: the shingle top band under the turf lip, and the sign board's top edge
    for x in range(w):
        for y in (100, 101):
            if ramp(x, y) in ("roof", "post"):
                out[y, x] = S7 if y == 100 else S5
    for x in range(28, 149):
        out[122, x] = S7
    return out


a = store()
px.write_indexed(a, os.path.join(HERE, "store.png"))
px.write_indexed(snow(a), os.path.join(HERE, "store-winter.png"))
print("wrote store and store-winter", a.shape)

#!/usr/bin/env python3
"""mine-mouth-seed: the dwarf cut stone portal of the mine (note 138, O2 key frame).

Writes objects/mine-mouth.png and objects/mine-mouth-winter.png (80 by 96): a cliff face with a
grass lip (as cliff-a and cliff-cave), and set into it an old, worn dwarf portal: dressed jambs,
a carved lintel slab (cracked, one corner chipped, moss in the joints), timber props and a header
beam inside the dark, a brass lamp on the right jamb, and the rail leaving the mouth over a dirt
apron and bending to the lower left toward the cart stop. Older and rougher than the forge hut.
Winter: snow on the lintel, jamb heads, ledges and the cliff top; no speckle.
Lot 5 by 4 tiles (80 by 64) on the Mountain, x 66 to 70, y 7 to 10; the picture overhangs upward
32 px (the cliff top), so the lot starts at picture y 32. Door (68, 10), bottom middle: anchor the
door's foot (40, 95). Cart stop (66, 12) is two tiles below the lot on its left, so the rail
leaves the picture at the bottom left. No door state: the mine mouth is not a shop (note 139).

The seed of the shape pass (O2). Run from art-source/:
    python3 objects/mine-mouth-seed.py
Once the shape pass has run, set FROZEN = True: the PNGs are then the source and this script
refuses to write over them unless --force.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = False
NAMES = ("mine-mouth",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 80, 96
OX0, OX1 = 26, 54      # the opening, x
OY0 = 44               # the opening's top
FLOOR = 86             # the mouth's floor, apron below


def mouth():
    c = mb.C(W, H, 48)
    ctop = lambda x: 14 + int(abs(x - 40) * 0.12) + int(2 * math.sin(x * 0.5))
    for y in range(H):  # the cliff face and its grass lip, as cliff-a
        for x in range(W):
            t = ctop(x)
            if y >= t:
                c.put(x, y, "stone", 2 if (x + y * 2) % 11 else 3)
                if y - t < 3:
                    c.put(x, y, "grass", 4 if (x + y) % 2 else 3)
                elif y - t == 3:
                    c.put(x, y, "dirt", 2)
    r = np.random.default_rng(3)
    for _ in range(34):  # strata and cracks in the rock
        x, y = int(r.integers(0, W)), int(r.integers(20, 84))
        if c.ramp_at(x, y) == "stone":
            c.rect(x, y, x + int(r.integers(4, 12)), y, "stone", int(r.choice([1, 4])))
    for x in (4, 9, 70, 75):  # a few tufts and roots hanging from the lip
        for k in range(3):
            c.put(x + k, ctop(x + k) + 4, "grass", 2)
    ac = mb.C(W, H, 1)  # the dressed jambs and lintel: ashlar, then worn
    mb.ashlar(ac, 14, 26, 66, FLOOR, ch=4, bw=9)
    for y in range(26, FLOOR + 1):
        for x in range(14, 67):
            if OX0 <= x <= OX1 and y >= OY0:
                continue
            c.put(x, y, "stone", int(px.STEP_OF[ac.a[y, x]]))
    c.rect(12, 26, 68, 26, "stone", 0)  # lintel slab: one block, a carved band, a drip course
    c.rect(12, 27, 68, 28, "stone", 4)
    c.rect(13, 29, 67, 41, "stone", 3)
    c.rect(13, 29, 67, 29, "stone", 4)
    c.rect(13, 41, 67, 41, "stone", 1)
    c.rect(12, 42, 68, 43, "stone", 2)
    c.rect(12, 43, 68, 43, "stone", 1)
    mb.meander(c, 18, 62, 32, 38)
    c.line(48, 30, 45, 40, "stone", 1)  # a crack through the slab
    c.line(45, 40, 47, 43, "stone", 1)
    for k in range(4):  # chipped corner, top left
        c.rect(12, 26 + k, 14 - k, 26 + k, "stone", 0)
    for x in range(14, 66):  # worn: moss in the joints and under the drip course
        if (x * 5) % 13 < 3:
            c.put(x, 28, "grass", 2)
            c.put(x, 29, "grass", 3)
        if (x * 7) % 17 < 2:
            c.put(x, 44, "grass", 2)
    for y in range(OY0, FLOOR, 3):  # worn jamb stones, a few rounded and out of line
        for x in (14, 15, 16, 17, 18):
            if (x + y) % 5 == 0:
                c.put(x, y, "stone", 4)
    for y in range(OY0, FLOOR + 1):  # jamb shadow and the dark inside
        for x in range(OX0, OX1 + 1):
            c.put(x, y, "void", 0)
    for y in range(OY0, FLOOR + 1):
        c.put(OX0 - 1, y, "stone", 1)
        c.put(OX1 + 1, y, "stone", 1)
    c.rect(OX0 - 3, FLOOR + 1, OX1 + 3, FLOOR + 1, "stone", 2)  # the threshold stone
    c.rect(OX0 - 3, FLOOR + 1, OX1 + 3, FLOOR + 1, "stone", 4)
    # timber props and the header beam inside the dark, a diagonal brace each side
    c.rect(OX0, OY0, OX1, OY0 + 3, "post", 3)
    c.rect(OX0, OY0, OX1, OY0, "post", 4)
    c.rect(OX0, OY0 + 3, OX1, OY0 + 3, "post", 1)
    for px0 in (OX0, OX1 - 3):
        c.rect(px0, OY0 + 4, px0 + 3, FLOOR, "post", 2)
        c.rect(px0, OY0 + 4, px0, FLOOR, "post", 3)
        c.rect(px0 + 3, OY0 + 4, px0 + 3, FLOOR, "post", 1)
    c.line(OX0 + 4, OY0 + 18, OX0 + 11, OY0 + 4, "post", 2)
    c.line(OX1 - 4, OY0 + 18, OX1 - 11, OY0 + 4, "post", 2)
    c.line(OX0 + 4, OY0 + 19, OX0 + 11, OY0 + 5, "post", 1)
    c.line(OX1 - 4, OY0 + 19, OX1 - 11, OY0 + 5, "post", 1)
    for y in range(OY0 + 22, FLOOR):  # a far set of props, deeper in
        for x in (36, 44):
            c.put(x, y, "post", 1)
    c.rect(34, OY0 + 20, 46, OY0 + 21, "post", 1)
    # the apron, then the rail leaving toward the lower left (the cart stop)
    for y in range(FLOOR + 2, H):
        for x in range(W):
            if c.ramp_at(x, y) is None or y > FLOOR + 1:
                c.put(x, y, "dirt", 3 if (x * 3 + y) % 7 else 2)
    pts = [(40, 88), (34, 89), (26, 91), (16, 93), (6, 95), (0, 95)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for t in range(x0 - x1 + 1):
            x = x0 - t
            y = y0 + (y1 - y0) * t // max(x0 - x1, 1)
            c.put(x, y, "stone", 4)
            c.put(x, y + 2 if y < H - 2 else y, "stone", 3)
    for x in range(4, 40, 5):  # sleepers
        y = 88 + (40 - x) * 7 // 40
        c.rect(x, min(y - 1, H - 2), x + 1, min(y + 3, H - 1), "post", 2)
    c.rect(34, FLOOR - 1, 46, FLOOR - 1, "stone", 4)
    # a brass lamp on the right jamb face, always lit
    lx, ly = 62, 52
    for yy in range(ly - 4, ly + 20):
        for xx in range(lx - 11, lx + 12):
            if (xx - lx) ** 2 + (yy - ly - 6) ** 2 <= 100 and (xx + yy) % 2 == 0 and c.ramp_at(xx, yy) == "stone":
                c.put(xx, yy, "amber", 1)
    c.rect(lx - 5, ly - 3, lx, ly - 3, "stone", 1)
    c.rect(lx, ly - 3, lx, ly, "stone", 1)
    c.rect(lx - 3, ly + 1, lx + 3, ly + 1, "gold", 2)
    c.rect(lx - 3, ly + 2, lx + 3, ly + 9, "gold", 2)
    c.rect(lx - 2, ly + 3, lx + 2, ly + 8, "amber", 3)
    c.rect(lx - 1, ly + 4, lx + 1, ly + 7, "gold", 3)
    c.put(lx, ly + 5, "gold", 4)
    c.rect(lx - 3, ly + 10, lx + 3, ly + 10, "gold", 1)
    c.outline()
    return c.a.copy()


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    for x in range(w):  # the cliff top: the grass lip under a cap
        for y in range(h):
            if ramp(x, y) == "grass" and ramp(x, y - 1) is None:
                depth = 5 + ((x * 5) % 3)
                for d in range(depth):
                    if ramp(x, y + d) in ("grass", "stone", "dirt"):
                        out[y + d, x] = I[("lawn", 7 if d < depth - 1 else 5)]
    for y in range(1, h):  # stone ledges with open or grass air above: lintel, jamb heads, sill
        x = 0
        while x < w:
            if ramp(x, y) == "stone" and ramp(x, y - 1) in (None, "grass") and y > 20:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) == "stone" and ramp(x1 + 1, y - 1) in (None, "grass"):
                    x1 += 1
                if x1 - x >= 2:
                    for xx in range(x, x1 + 1):
                        out[y - 1, xx] = I[("lawn", 7)]
                        out[y, xx] = I[("lawn", 5)]
                x = x1
            x += 1
    for x in range(13, 68):  # the lintel's top: a thicker drift
        for y in range(25, 29):
            if ramp(x, y) == "stone":
                out[y, x] = I[("lawn", 7 if y < 28 else 5)]
    return out


a = mouth()
px.write_indexed(a, os.path.join(HERE, "mine-mouth.png"))
px.write_indexed(snow(a), os.path.join(HERE, "mine-mouth-winter.png"))
print("wrote mine-mouth and mine-mouth-winter", a.shape)

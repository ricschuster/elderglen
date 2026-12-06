#!/usr/bin/env python3
"""burrow-retired-seed: the Brimmer retired couple's burrow (note 126, BR1).

Writes objects/burrow-retired.png and objects/burrow-retired-winter.png (96 by 88). The drawing
is the owner's MB3 retired3() (scripts/art/mock_buildings.py), copied here and compacted to the
6 by 5 tile lot (note 127: 64, 80, door tile (67, 84)). The mock was 112 wide by 104 high with
the door at x 56 and everything in front of the door (porch deck, bench legs, hedge, tree
trunk, laundry) running down to row 102; the picture is at most 96 wide and its foot is the
row one below the door step (87). The door stays at x 56 and the mound at 56 (half 36, so 20
to 92), nothing is scaled. What moved: the porch deck is two rows (86 and 87) under the door
and the porch posts stop at 87; the two benches sit 6 rows higher with shorter legs; the
laundry line is pulled in to posts at 84 and 93 (was 92 and 108) with three shorter garments;
the old crooked tree keeps its crown and its trunk now stands on row 87 (was 100); the clipped
hedge is a low run at the left of the door (22 to 35, rows 82 to 87; was 30 to 89 at rows 97
to 102, which would have hidden the porch and run off the lot); the banked grass runs 2 to 93.
Winter sibling: snow on the mound top, the chimney cap, the porch roof, the tree crown, the
hedge top and the bench backs; no speckle.
Anchor: the door's foot step (56, 87); door tile (67, 84), lot x 64, y 80, 6 by 5 tiles.

The seed of the shape pass (BR1b). Run from art-source/:
    python3 objects/burrow-retired-seed.py
BR1b has run and FROZEN = True: the PNGs are the source and this script refuses to
write over them unless --force.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import numpy as np  # noqa: E402
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = True  # BR1b (burrow-retired-shape-pass.py) has run; the PNGs are the source
NAMES = ("burrow-retired",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

LEDGE = {"roof", "post", "leaf", "bark", "linen", "cloth"}
W, H = 96, 88  # the drawing
OUT_W, OUT_H = 128, 128  # BR2: the written picture (the drawing is padded to it)


def retired():
    C, np = mb.C, mb.np
    c = C(W, H, 42)
    mb.mound(c, 56, 52, 36, 62, 68, 86, footing=False)
    # a deep sunk house: grass banked up the front, moss on turf
    r = np.random.default_rng(9)
    for _ in range(150):
        x, y = int(r.integers(6, 94)), int(r.integers(38, 70))
        if c.ramp_at(x, y) == "turf":
            c.disc(x, y, float(r.choice([1, 2, 2])), "leaf", int(r.choice([2, 3, 3])))
    for x in range(2, 94):
        for y in range(80, 88):
            if y - 80 > 2 * math.sin(x * 0.4) + 2:
                c.put(x, y, "grass", 2 if (x + y) % 3 else 3)
    mb.window_round(c, 22, 74)
    mb.window_round(c, 88, 74)
    mb.chimney(c, 28, 20, 52, w=8)
    mb.door_round(c, 56, 86, ("azure", 2), ("azure", 3), ("azure", 1))
    mb.hat_peg(c, 74, 72, 1)
    # the porch: two posts, a shingled roof, a deck of two rows under the door
    for px_ in (37, 75):
        c.rect(px_, 62, px_ + 2, 87, "post", 3)
        c.rect(px_, 62, px_, 87, "post", 4)
        c.rect(px_ + 2, 62, px_ + 2, 87, "post", 1)
    mb.shingles(c, 32, 82, 54, 62, "roof", 4, 3, 2)
    c.rect(32, 63, 82, 64, "post", 2)
    c.rect(32, 63, 82, 63, "post", 4)
    c.rect(36, 86, 80, 87, "post", 3)
    c.rect(36, 86, 80, 86, "post", 4)
    c.rect(36, 87, 80, 87, "post", 1)
    # two benches, 6 rows higher than the mock, with shorter legs
    for x in (40, 68):
        c.rect(x + 1, 70, x + 2, 82, "post", 2)
        c.rect(x + 1, 70, x + 1, 82, "post", 3)
        c.rect(x + 2, 79, x + 10, 80, "post", 3)
        c.rect(x + 10, 70, x + 10, 80, "post", 2)
        c.line(x - 1, 86, x + 4, 87, "post", 1)
        c.line(x + 4, 87, x + 10, 87, "post", 1)
        c.line(x + 10, 87, x + 13, 85, "post", 1)
        c.rect(x + 2, 76, x + 8, 78, "cloth", 3)
    # the washing line, pulled in to the right edge of the lot
    c.rect(84, 70, 85, 87, "post", 2)
    c.rect(93, 70, 94, 87, "post", 2)
    c.line(85, 71, 93, 73, "stone", 3)
    for x, col in ((86, ("linen", 4)), (89, ("cloth", 3)), (92, ("linen", 3))):
        c.rect(x, 73, x + 2, 80, *col)
        c.rect(x, 73, x + 2, 73, "linen", 2)
        c.rect(x + 2, 74, x + 2, 80, col[0], max(1, col[1] - 2))
    # an old crooked tree at the left corner (trunk on row 87, was 100), and a low trim hedge
    for k in range(26):
        tx = 12 + int(5 * math.sin(k * 0.22)) - k // 6
        c.rect(tx, 87 - k, tx + 4, 87 - k, "bark", 3 if k % 3 else 2)
    c.line(8, 65, 2, 57, "bark", 2)
    c.line(9, 67, 22, 57, "bark", 2)
    for (cx, cy, rad) in ((4, 53, 7), (16, 49, 9), (26, 57, 6), (8, 63, 6)):
        c.disc(cx, cy, rad, "leaf", 3)
        c.disc(cx - 2, cy - 2, rad - 3, "leaf", 4)
    c.rect(4, 87, 20, 87, "bark", 1)
    for x in range(22, 36):  # the hedge, clipped square
        c.rect(x, 82, x, 87, "leaf", 3 if (x // 3) % 2 else 4)
    c.rect(22, 82, 35, 82, "leaf", 5)
    c.rect(22, 87, 35, 87, "leaf", 1)
    c.outline()
    return c.a.copy()


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    # the mound and the chimney cap: a cap from each column's top edge (x 14 to 96)
    for x in range(14, 96):
        y0 = next((y for y in range(h) if a[y, x] and px.RAMP_OF[a[y, x]] != "wool"), None)
        if y0 is None or y0 > 64:
            continue
        depth = int(round(2 + 3 * max(0.0, 1 - (y0 - 6) / 40))) + (x * 5) % 3 - 1
        if 23 <= x <= 33 and y0 < 40:
            depth = 3  # the chimney's cap
        for d in range(1, depth + 1):
            y = y0 + d
            if y >= h or ramp(x, y) is None:
                break
            out[y, x] = S7 if d < depth else S5
        out[y0, x] = S7
    # the porch roof, the tree crown, the hedge, the bench backs: a hat on each open ledge
    for y in range(1, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None and (x < 14 or 32 <= x <= 82):
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    out[y - 1, xx] = S7
                    out[y, xx] = S5
                x = x1
            x += 1
    return out


def pad(a):
    """BR2: the 96 by 88 seed drawing sits at (16, 40) of the 128 by 128 canvas (door x 72, foot row 127)."""
    out = np.zeros((OUT_H, OUT_W), a.dtype)
    out[OUT_H - 88 :, 16:112] = a
    return out


a = retired()
px.write_indexed(pad(a), os.path.join(HERE, "burrow-retired.png"))
px.write_indexed(pad(snow(a)), os.path.join(HERE, "burrow-retired-winter.png"))
print("wrote burrow-retired and burrow-retired-winter", pad(a).shape)

#!/usr/bin/env python3
"""outpost-seed: the kingdom road Outpost (note 126, OU1).

Writes objects/outpost.png and objects/outpost-winter.png (208 by 168, the approved MB2 look: a
sturdy kingdom stone road station, a low slate hip roof, a heavy arched door on a stone step with a
lantern, a small window with shutters, the road news board with a horn sign, and the square watch
tower at the right corner with arrow slits, a lit lookout window, a merlon parapet and a flag).
The drawing lives in scripts/art/mock_buildings.py (outpost()); this script writes it as indexed
pictures. The mock's packed yard and two empty stall frames lie below and beside the wall (rows
164 and down); they belong to the stall yard (note 127), so the picture is cropped to the
building, rows 0 to 167, with the dirt cleared and the wall foot outlined.
Winter sibling: snow on the slate hip roof and the news board roof, the tower parapet and
ledges, sills, the door step and lantern top, the horn sign and the flag's staff cap.
Anchor: the door's foot (93, 167); the door tile is (103, 59), the lot 12 by 8 at (97, 52); the
tower overhangs the lot's east edge by about two tiles.

The seed of the shape pass (OU1b, objects/outpost-shape-pass.py, which reseeds from the mock itself
and compacts the picture to 192 by 168). FROZEN: the PNGs are the source. Run from art-source/:
    python3 objects/outpost-seed.py
Once OU1b has run, set FROZEN = True: the PNGs are then the source and this script refuses to
write over them unless --force.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings  # noqa: E402

FROZEN = True
NAMES = ("outpost",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

LEDGE = {"stone", "post", "cloth", "gold", "siding", "limewash"}


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    # slate roofs (the hip roof, the news board roof): a deep cap from each column's top edge
    # with a ragged lower border, deeper near the ridge
    for x in range(w):
        for y in range(h):
            if ramp(x, y) == "roof" and ramp(x, y - 1) != "roof":
                depth = 6 + ((x * 7) % 3)
                for d in range(depth):
                    if ramp(x, y + d) != "roof":
                        break
                    out[y + d, x] = I[("lawn", 7 if d < depth - 1 else 5)]
    # ledges with open air above: parapet merlons, sills, step, signs, lantern caps
    for y in range(1, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                if x1 - x >= 3:
                    for xx in range(x, x1 + 1):
                        out[y - 1, xx] = I[("lawn", 7)]
                        if ramp(xx, y) == "stone":
                            out[y, xx] = I[("lawn", 5)]
                x = x1
            x += 1
    # the window sill (rows 147 to 149) and the door step (row 164): a cap on their top rows
    for y, x0, x1 in ((147, 109, 127), (164, 66, 106)):
        for x in range(x0, x1 + 1):
            if ramp(x, y) == "stone":
                out[y, x] = I[("lawn", 7)]
                if y == 164:
                    out[y + 1, x] = I[("lawn", 5)]
    # the arch's brow over the door (the door is 14 wide at x 86): a cap on the voussoirs
    for x in range(88, 100):
        for y in range(100, 125):
            if ramp(x, y) == "stone" and ramp(x, y - 1) is None:
                out[y, x] = I[("lawn", 7)]
                break
    return out


BASE = 163
a = mock_buildings.outpost().a[: BASE + 5].copy()  # the building only: the yard is the stall yard's
for _y in range(a.shape[0]):
    for _x in range(a.shape[1]):
        if a[_y, _x] and px.RAMP_OF[a[_y, _x]] == "dirt":
            a[_y, _x] = 0
# the wall foot, exposed now the yard is gone: a dark stone line under it
for _x in range(a.shape[1]):
    if a[BASE, _x] and not a[BASE + 1, _x]:
        a[BASE + 1, _x] = I[("stone", 0)]
px.write_indexed(a, os.path.join(HERE, "outpost.png"))
px.write_indexed(snow(a), os.path.join(HERE, "outpost-winter.png"))
print("wrote outpost and outpost-winter")

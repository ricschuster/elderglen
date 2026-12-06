#!/usr/bin/env python3
"""inn-seed: the inn and kitchen (note 126, IN1).

Writes objects/inn.png and objects/inn-winter.png (240 by 232, the approved MB3 look: a double
turf mound, broad left hump and taller right, two kitchen chimneys, the tall two storey timber
front, a deep porch with carved posts and a shingled porch roof, brass door plate, studs,
handle, lanterns and the sign, benches and a barrel table outside). The drawing lives in
scripts/art/mock_buildings.py (inn3()); this script only writes it as indexed pictures.
Winter sibling: snow drifted on the two mounds (the turf shows at the steep sides), the front
and porch shingle roofs, the chimney caps, sills and ledges, the sign and the bench.
Anchor: the bottom centre (120, 231), the door's foot. Lot 14 by 10 (door tile (72, 53)).

A clean seed for the shape pass (IN1b). Run from art-source/:
    python3 objects/inn-seed.py
Once IN1b has run, set FROZEN = True: the PNGs are then the source and this script refuses to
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

FROZEN = False
NAMES = ("inn",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

LEDGE = {"stone", "post", "cloth", "gold", "siding", "limewash"}


def snow(a):
    h, w = a.shape
    out = a.copy()
    rng = np.random.default_rng(11)
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    step = lambda x, y: px.STEP_OF[a[y, x]]
    # turf mounds: a cap from each column's top, thinner where the slope is steep
    top = {}
    for x in range(w):
        for y in range(h):
            if ramp(x, y) == "turf":
                top[x] = y
                break
    for x, t in top.items():
        lt, rt = top.get(x - 3, t + 9), top.get(x + 3, t + 9)
        slope = max(abs(lt - t), abs(rt - t)) / 3
        if slope > 1.4 and t > 12:  # steep flank: turf shows, just a rim
            depth = 1
        else:
            depth = 8 + int(rng.integers(0, 4)) - int(slope * 2)
        for d in range(max(depth, 1)):
            y = t + d
            if ramp(x, y) != "turf":
                break
            out[y, x] = I[("lawn", 7 if d < 2 else 5)] if d < depth - 1 or depth == 1 else I[("lawn", 5)]
            if d == depth - 1 and rng.random() < 0.5 and d > 1:
                out[y, x] = a[y, x]  # ragged lower edge
    # shingle roofs: the top rows of each run, a scatter below
    for y in range(h):
        for x in range(w):
            r = ramp(x, y)
            if r == "shingle" and step(x, y) >= 3:
                if ramp(x, y - 1) != "shingle":
                    out[y, x] = I[("lawn", 7)]
                    if ramp(x, y + 1) == "shingle":
                        out[y + 1, x] = I[("lawn", 7)]
                    if ramp(x, y + 2) == "shingle":
                        out[y + 2, x] = I[("lawn", 5)]
                elif ramp(x, y - 3) != "shingle" and rng.random() < 0.5:
                    out[y, x] = I[("lawn", 5)]
                elif rng.random() < 0.05:
                    out[y, x] = I[("lawn", 5)]
    # ledges with open air above: chimney caps, sills, sign, bench, porch beam ends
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
                        if ramp(xx, y) in ("stone", "post") and rng.random() < 0.4:
                            out[y, xx] = I[("lawn", 5)]
                x = x1
            x += 1
    return out


c = mock_buildings.inn3()
px.write_indexed(c.a, os.path.join(HERE, "inn.png"))
px.write_indexed(snow(c.a), os.path.join(HERE, "inn-winter.png"))
print("wrote inn and inn-winter")

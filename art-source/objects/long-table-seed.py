#!/usr/bin/env python3
"""long-table-seed: the Long Table, the village hall (note 126, LT1).

Writes objects/long-table-ruined.png and objects/long-table-restored.png (288 by 212, the
approved MB2b look: 16 tiles wide, the lower 86 px hipped slate roof, old kingdom stone in
rough big blocks, tall arched windows, the 58 px road-folk door, one stone chimney breaking
the ridge) and their winter siblings long-table-ruined-winter.png and
long-table-restored-winter.png (snow on the roof slopes, the chimney cap, the wide coping and
sill courses, the rubble tops). The drawing lives in scripts/art/mock_buildings.py
(long_table2(ruined)); this script only writes it as indexed pictures. Ruined: a fallen roof
section showing rafters and a tie beam, a boarded window, dark windows, ivy, rubble, wall
holes. Restored: whole roof, lanterns, banners, a flag, smoke from the chimney.
Anchor: the bottom centre (144, 211), the door's foot. The hall lot grows from 14 to 16
tiles (note 126), so the picture stands on a 16 by 10 lot.

A clean seed for the shape pass (LT1b). Run from art-source/:
    python3 objects/long-table-seed.py
After LT1b the PNGs are the source and this script is frozen: it refuses to write over
them unless --force.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings  # noqa: E402

FROZEN = True  # LT1b (the shape pass) froze it; the PNGs are the source
NAMES = ("long-table-ruined", "long-table-restored")
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")


def snow(a):
    """Winter sibling: snow on the roof slopes, the chimney cap, wide lit stone courses
    (coping, sills, corbels) and the rubble tops."""
    h, w = a.shape
    out = a.copy()
    rng = np.random.default_rng(5)
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and a[y, x] else None
    step = lambda x, y: px.STEP_OF[a[y, x]]
    for y in range(h):
        x = 0
        while x < w:
            r = ramp(x, y)
            # roof: the top two rows of each slope run, and a scatter on the lit slope
            if r == "roof" and step(x, y) >= 3:
                if ramp(x, y - 1) != "roof":
                    out[y, x] = I[("lawn", 7)]
                    if y + 1 < h and ramp(x, y + 1) == "roof":
                        out[y + 1, x] = I[("lawn", 5)]
                elif y > 0 and ramp(x, y - 2) != "roof" and rng.random() < 0.6:
                    out[y, x] = I[("lawn", 5)]
                elif rng.random() < 0.22:
                    out[y, x] = I[("lawn", 5)]
            # wide lit stone runs (coping, sills, corbel tops) and anything with open air above
            if r == "stone" and step(x, y) >= 4:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) == "stone" and step(x1 + 1, y) >= 4:
                    x1 += 1
                if x1 - x >= 5 or all(ramp(xx, y - 1) is None for xx in range(x, x1 + 1)):
                    for xx in range(x, x1 + 1):
                        out[y, xx] = I[("lawn", 7)]
                        if ramp(xx, y + 1) == "stone" and rng.random() < 0.5:
                            out[y + 1, xx] = I[("lawn", 5)]
                x = x1
            elif r == "stone" and step(x, y) >= 3 and ramp(x, y - 1) is None:
                out[y, x] = I[("lawn", 7)]
            x += 1
    return out


for ruined, name in ((True, "long-table-ruined"), (False, "long-table-restored")):
    c = mock_buildings.long_table2(ruined)
    px.write_indexed(c.a, os.path.join(HERE, name + ".png"))
    px.write_indexed(snow(c.a), os.path.join(HERE, name + "-winter.png"))
print("wrote long-table-ruined/restored and their winter siblings")

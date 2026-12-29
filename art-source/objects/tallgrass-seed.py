#!/usr/bin/env python3
"""tallgrass-seed: the farm's tall grass pictures (note 120 W2, redrawn for note 150 comment 16).

Writes tallgrass-a..c.png (16 x 18, anchored at the bottom centre) and their -summer, -fall and
-winter siblings. A full round clump as wide as its tile: lit blades that arch outward over a dark
foot, no flat outline, so a patch reads as a meadow and never as a (dark, small, lumpy) weed.

The maps below are drawn by hand; each letter is a role and `RAMPS` gives the roles their colors
in each season: fresh green in spring and summer (summer in the leaf ramp, since the lawn ramp
turns as yellow as the summer ground), straw gold in fall, teal with frosted tips in winter
(note 120 ruling 6). The weeds are maroon in fall and brown in winter.

Rerun after changing a map, then `npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

# o foot, d gap between blades, m shaded side, l blade, h lit blade
RAMPS = {
    "": dict(o=("leaf", 1), d=("leaf", 2), m=("leaf", 3), l=("lawn", 5), h=("lawn", 6)),
    "-summer": dict(o=("leaf", 1), d=("leaf", 3), m=("leaf", 4), l=("leaf", 5), h=("leaf", 6)),
    "-fall": dict(o=("lawn", 0), d=("lawn", 1), m=("gold", 2), l=("gold", 3), h=("gold", 4)),
    "-winter": dict(o=("needle", 1), d=("needle", 2), m=("needle", 4), l=("needle", 5), h=("lawn", 1)),
}

MAPS = {
    "a": """
................
........l.......
....l...lm......
....lm..lm..l...
....hm..lm..lm..
.l..hm.dhm.dlm..
.lm.hmddhm.dlm.l
.hmdhmddhm.dhm.l
..hmdhmdhmddhmdl
l.hmdhmdhmdhmdhm
lmdhmhmdhmdhmdhm
.lmdlmlmdlmlmdlm
.dlmlmlmdlmlmlmd
.dlmdlmlmlmdlmd.
..dmmdmdmmdmdmm.
..oddddddddddoo.
...oodoodoodoo..
....oooooooo....
""",
    "b": """
.........l......
.........lm.....
.....l...lm.....
.....lm..hm...l.
..l..lm..hm..lm.
..lm.hm.dhm..lm.
..hm.hmdlhm.dhm.
..dhmhmdhmd.dhm.
l..hmdhmhmdlhm..
lm.hmdhmhmdhmdhl
.hmdhmhmdhmhmdhm
.dlmlmlmdlmlmlm.
..lmdlmdlmlmdlm.
.ldlmlmdlmdlmld.
..dmmdmdmmdmmd..
..odddddddddddo.
...odoodoodoo...
....oooooooo....
""",
    "c": """
................
......l.........
......lm...l....
..l...hm...lm...
..lm..hm...hm...
..hm.dhm.l.hm.l.
...hmdhm.lmhmdlm
...hmdhmhmdhmdhm
.l.dhmdhmhmdhmhm
.lmdhmdhmhmdhmhd
l.hmdhmhmdhmhmd.
lmlmdlmlmdlmdlml
.lmdlmdlmdlmldlm
.dlmdlmlmdlmlmd.
..dmmdmdmmdmmd..
..odddddddddddo.
...oodoodoodoo..
....oooooooo....
""",
}

for name, text in MAPS.items():
    rows = text.split()
    assert len(rows) == 18 and all(len(r) == 16 for r in rows), name
    for season, ramp in RAMPS.items():
        pic = np.zeros((18, 16), np.uint8)
        for y, row in enumerate(rows):
            for x, role in enumerate(row):
                if role != ".":
                    pic[y, x] = px.INDEX_OF[ramp[role]]
        px.write_indexed(pic, os.path.join(HERE, f"tallgrass-{name}{season}.png"))
print("wrote tallgrass-a..c and their summer, fall and winter siblings")

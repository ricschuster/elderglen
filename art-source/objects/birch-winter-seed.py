#!/usr/bin/env python3
"""birch-winter-seed: the bare winter birch (note 120 package 5, redrawn bold in package 35).

Writes objects/birch-winter.png and its layers -wood and -mass from objects/birch.png,
birch-wood.png and birch-mass.png. Package 35 (snow redo ruling 7) replaced the fine twig
haze of packages 5 and 16 with the bold bare tree of bare_tree.py: the white trunk and the
drawn limbs of birch-wood.png stay as drawn (a silver birch, limewash); from the limb ends and
along the stems a few one pixel branches on the warm pink brown paint ramp fork upward into the
leafy birch's crown outline, the outer ones drooping a little at the tips. Snow lines the
top of every branch that is not near vertical. No dead leaves: a birch drops them.

Gust layers: the mass map is the outer one pixel branches and their snow; the wood layer is
the rest. Deterministic: a fixed seed. Rerun after changing the numbers below, then
`npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if len(sys.argv) < 2 or os.path.abspath(sys.argv[1]) == HERE:
    sys.exit("frozen: objects/birch-winter.png has hand edits; give another output folder")
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
from bare_tree import Bare, px  # noqa: E402

full = px.read_indexed(os.path.join(HERE, "birch.png"))
wood = px.read_indexed(os.path.join(HERE, "birch-wood.png"))
mass = px.read_indexed(os.path.join(HERE, "birch-mass.png"))
crown = (mass > 0) & (full > 0)
H, W = wood.shape
# The leafy birch's crown has gaps between its hanging strands: fill each row between its
# outer crown pixels, down to row 40 (below it hang only the long strands).
for y in range(41):
    xs = np.nonzero(crown[y])[0]
    if len(xs):
        crown[y, xs.min():xs.max() + 1] = True
crown[41:] = False

pic = wood.copy()
tree = Bare(pic, crown, wood > 0, 3511)
# Branches, placed by hand on the drawn limbs (read off `px txt objects/birch-wood.png`):
# (x, y, angle in degrees with -90 straight up, length to the first fork, forks). Limb ends
# fork once upward; side branches leave the stems at 40 to 80 degrees off upright and run
# to the crown outline, drooping at the tips (silver birch).
BRANCHES = [
    (17, 2.5, -100, 4.0, 1), (17.5, 6, -55, 4.0, 1), (11, 7.5, -118, 4.0, 1),
    (23, 9.5, -72, 4.0, 1), (15.5, 12, -150, 4.0, 0), (24, 14, -30, 4.0, 0),
    (6.5, 18.5, -125, 4.0, 1), (9, 22, -160, 4.0, 0), (27.5, 18.5, -80, 4.0, 1),
    (29.5, 24, -35, 4.0, 0), (14.5, 21, -140, 4.0, 0), (4.5, 31.5, -150, 4.0, 1),
    (8, 35, -165, 4.0, 0), (32, 29.5, -38, 4.0, 1), (31, 35, -22, 4.0, 0),
    (25.5, 30, -140, 3.0, 0),
]
for x, y, a, n, forks in BRANCHES:
    tree.branch((x, y), a, 1, 0, n, forks, spread=(20, 30), lift=0.15, droop=0.5,
                shrink=0.85)
tree.tidy()
snow, owner = tree.snow(2, 52)
bends = tree.write("birch-winter", owner, OUT)
print(f"birch-winter: {int((tree.level >= 0).sum())} branch pixels, {int(snow.sum())} snow, "
      f"{bends} bending")

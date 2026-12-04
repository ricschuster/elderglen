#!/usr/bin/env python3
"""oak-winter-seed: the bare winter oak (note 120 package 4, redrawn bold in package 35).

Writes objects/oak-winter.png and its layers -wood and -mass from objects/oak.png,
objects/oak-wood.png and objects/oak-mass.png. Package 35 (snow redo ruling 7) replaced the
lacy twig dome of packages 4 and 15 with a bold bare tree (bare_tree.py): the drawn trunk
and limbs of oak-wood.png stay, moved onto the warm pink brown paint ramp, and a few branches
fork upward from the limb ends (two pixels, then one) into the leafy oak's crown outline,
with snow lining the top of every branch that is not near vertical. Three dead leaves hang
on (oak leaves do, note 120), on the leaf ramp, which `home-winter` makes dead brown.

Gust layers: the mass map is the outer one pixel branches, their snow and the leaves; the
wood layer is the rest. Deterministic: a fixed seed. Rerun after changing the numbers below,
then `npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bare_tree import L, Bare, bark_to_paint, px  # noqa: E402

full = px.read_indexed(os.path.join(HERE, "oak.png"))
wood = px.read_indexed(os.path.join(HERE, "oak-wood.png"))
mass = px.read_indexed(os.path.join(HERE, "oak-mass.png"))
crown = (mass > 0) & (full > 0)

pic = bark_to_paint(wood)
tree = Bare(pic, crown, wood > 0, 3501)
# Starts (read off `px txt objects/oak-wood.png`): the drawn limb ends and two side limbs,
# as (x, y, angle in degrees with -90 straight up, width, length to the first fork).
STARTS = [
    (26.5, 24.5, -86, 3, 6.0),
    (37.5, 34.5, -55, 3, 6.0),
    (6.5, 36.5, -118, 2, 5.0),
    (9.5, 36.5, -80, 2, 6.0),
    (21.0, 34.0, -145, 3, 7.0),
    (34.5, 42.5, -18, 2, 6.0),
]
for x, y, a, w, n in STARTS:
    tree.branch((x, y), a, w, 0, n, 2, spread=(20, 34), lift=0.18, three=0.0, shrink=0.8)
tree.tidy()
snow, owner = tree.snow(4, 50)

# Three dead leaves hang under outer branch tips.
rng = np.random.default_rng(3502)
H, W = pic.shape
ends = [(x, y) for y in range(H) for x in range(W) if tree.level[y, x] >= tree.last
        and y + 1 < H and pic[y + 1, x] == 0]
leaves = np.zeros_like(crown)
for i in rng.choice(len(ends), 3, replace=False):
    x, y = ends[i]
    pic[y + 1, x] = L + int(rng.choice([2, 3]))
    leaves[y + 1, x] = True
tree.level[leaves] = tree.last

bends = tree.write("oak-winter", owner)
print(f"oak-winter: {int((tree.level >= 0).sum())} branch pixels, {int(snow.sum())} snow, "
      f"{bends} bending")

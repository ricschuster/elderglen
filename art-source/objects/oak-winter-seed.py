#!/usr/bin/env python3
"""oak-winter-seed: the bare winter oak (note 120 ruling 9, package 4).

Writes objects/oak-winter.png and its layers -wood and -mass from objects/oak.png,
objects/oak-wood.png and objects/oak-mass.png. The limbs of oak-wood.png stay as drawn;
branches grow from their upper parts into the oak's crown outline by space colonisation
(points scattered in the crown, each pulling the nearest branch end towards it), so the
twigs fill the same broad low crown and the bare tree reads as the same oak. Branch width
and tone follow how much grows beyond them: the main limbs two pixels, lit on the left
(B4, shade B2) as the drawn limbs; branches B3 to B2. Package 15 (note 120 W3) made the
crown airy so close oaks read one by one on the snow: fewer fine twigs on B3 with B4 tips,
stair corners and 2 px blobs tidied to one pixel lines, a sparse haze on B4 and B5, and a
lawn ramp snow cap on the flat tops of the limbs. A few dead leaves hang on (oak leaves
do, note 120), on the leaf ramp, which `home-winter` makes dead brown.

Gust layers: the mass map is the twigs and the leaves (what bends in a gust); the wood
layer is the picture without them (the limbs stay still). Deterministic: a fixed seed.
Rerun after changing the numbers below, then `npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

rng = np.random.default_rng(1203)
full = px.read_indexed(os.path.join(HERE, "oak.png"))
wood = px.read_indexed(os.path.join(HERE, "oak-wood.png"))
mass = px.read_indexed(os.path.join(HERE, "oak-mass.png"))
H, W = full.shape
B = px.NAMES.index("bark 0")  # bark ramp, steps B0..B6
L = px.NAMES.index("leaf 0")  # leaf ramp, dead brown in home-winter

crown = (mass > 0) & (full > 0)
# Points to grow towards: scattered in the crown, a little denser at the rim, so the
# twig tips reach the outline.
ys, xs = np.nonzero(crown)
pick = rng.choice(len(xs), 300, replace=False)
points = [np.array([xs[i], ys[i]], float) + rng.uniform(-0.4, 0.4, 2) for i in pick]
inner = crown.copy()
for _ in range(2):  # the rim: crown pixels within two of the outline
    inner[1:-1, 1:-1] &= (inner[:-2, 1:-1] & inner[2:, 1:-1] & inner[1:-1, :-2]
                          & inner[1:-1, 2:])
rys, rxs = np.nonzero(crown & ~inner)
for i in rng.choice(len(rxs), 140, replace=False):
    points.append(np.array([rxs[i], rys[i]], float))

# Branch nodes: start from the drawn limbs' ends and a few points along them (read off
# `px txt objects/oak-wood.png`), so the branching happens in the grown wood, not as
# stubs all along the limbs.
STARTS = [(26, 24), (36, 34), (6, 36), (9, 36), (21, 32), (16, 41), (31, 41)]
nodes = [np.array(s, float) for s in STARTS]
parent = [-1] * len(nodes)
seed = len(nodes)
TURN = np.cos(np.radians(50))  # a twig leaves its branch at 50 degrees at most


def heading(k):
    """The direction node k grew in, or None for a start node."""
    return None if parent[k] < 0 else (nodes[k] - nodes[parent[k]]) / np.hypot(
        *(nodes[k] - nodes[parent[k]]))


def grow(points, step, reach, kill, rounds, jitter):
    """Space colonisation: each point pulls its nearest node; a pulled node puts out a
    new node towards its points, turned no more than TURN off its own heading, so twigs
    leave at an angle and never as a spur square to the branch."""
    for _ in range(rounds):
        if not points:
            return
        arr = np.array(nodes)
        pull = {}
        for p in points:
            d = np.hypot(*(arr - p).T)
            k = int(np.argmin(d))
            if d[k] < reach:
                pull.setdefault(k, []).append((p - arr[k]) / max(d[k], 1e-6))
        if not pull:
            return
        for k, dirs in pull.items():
            v = np.mean(dirs, 0)
            v = v / max(np.hypot(*v), 1e-6) + rng.uniform(-jitter, jitter, 2)
            v = v / np.hypot(*v)
            h = heading(k)
            if h is not None and v @ h < TURN:  # turn v back to the cone round h
                side = v - (v @ h) * h
                side = side / max(np.hypot(*side), 1e-6)
                v = TURN * h + np.sqrt(1 - TURN * TURN) * side
            nodes.append(nodes[k] + step * v)
            parent.append(k)
        arr = np.array(nodes)
        points[:] = [p for p in points if np.min(np.hypot(*(arr - p).T)) > kill]


# First the branches (as package 4), then a second, finer growth: many points, densest
# at the rim, so fine twigs branch on and on into a lacy dome filling the outline.
grow(points, 1.2, 16.0, 2.2, 200, 0.3)
branches = len(nodes)
fine = [np.array([xs[i], ys[i]], float) + rng.uniform(-0.4, 0.4, 2)
        for i in rng.choice(len(xs), 260, replace=False)]
fine += [np.array([rxs[i], rys[i]], float)
         for i in rng.choice(len(rxs), min(len(rxs), 170), replace=False)]
grow(fine, 1.0, 6.0, 1.8, 120, 0.35)

# Pipe model on the branches only: a node's weight is how many branch nodes grow beyond
# it (the fine twigs stay one pixel and do not thicken the limbs).
weight = [1] * len(nodes)
for k in range(branches - 1, seed - 1, -1):
    if parent[k] >= 0:
        weight[parent[k]] += weight[k]
child = np.zeros(len(nodes), int)
for k in range(seed, len(nodes)):
    child[parent[k]] += 1
tip = [child[k] == 0 for k in range(len(nodes))]

pic = full.copy()
pic[crown] = 0  # the leaves go; the drawn limbs come back from the wood layer
pic = np.where(wood > 0, wood, pic)
twig = np.zeros_like(crown)


def put(x, y, step, outer):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H and (wood[y, x] == 0):
        if pic[y, x] == 0 or int(pic[y, x]) - B > step:  # darker wins over a lighter twig
            pic[y, x] = B + step
        twig[y, x] |= outer


for k in range(seed, len(nodes)):
    a, b = nodes[parent[k]], nodes[k]
    w = weight[k]
    n = int(np.ceil(np.hypot(*(b - a)) * 2)) + 1
    for t in np.linspace(0, 1, n):
        x, y = a + (b - a) * t
        if w >= 24:  # a main limb: two pixels, lit on the left
            put(x - 0.5, y, 4, False)
            put(x + 0.5, y, 2, False)
        elif k >= branches:  # a fine twig, lighter towards the tip
            put(x, y, 4 if tip[k] else 3, True)
        else:
            put(x, y, 3 if w >= 6 else 2, w < 6)

# Tidy twig ends (package 15): one pixel lines, no L corners or 2 px blobs. A twig pixel
# with a filled neighbour on one side and one above or below, and the opposite sides
# empty, is a stair corner: drop it (its neighbours still touch diagonally). Then any
# fully filled 2 by 2 block loses one twig pixel.
def filled(x, y):
    return 0 <= x < W and 0 <= y < H and pic[y, x] > 0


for y in range(H):
    for x in range(W):
        if not twig[y, x] or pic[y, x] == 0:
            continue
        for dx, dy in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
            if (filled(x + dx, y) and filled(x, y + dy) and not filled(x - dx, y)
                    and not filled(x, y - dy)):
                pic[y, x] = 0
                twig[y, x] = False
                break
for y in range(H - 1):
    for x in range(W - 1):
        block = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
        if all(pic[b] > 0 for b in [(v, u) for u, v in block]):
            for u, v in block:
                if twig[v, u]:
                    pic[v, u] = 0
                    twig[v, u] = False
                    break

# A faint haze of twigs between them: few single pixels on light bark steps, so the
# crown has a little mass at 1x and the snow shows through.
near = np.zeros_like(crown)
for dy in range(-2, 3):
    for dx in range(-2, 3):
        near |= np.roll(np.roll(twig, dy, 0), dx, 1)
haze = crown & near & (pic == 0) & (wood == 0) & (rng.random(crown.shape) < 0.05)
pic[haze] = B + rng.choice([4, 5, 5], haze.shape)[haze]
twig |= haze

# Snow on the main limbs (package 15, the lawn ramp as the caps of packages 7 and 8): a
# lawn 4 shade row on each flat run of limb top and lawn 7 above it mid run (lawn 7 alone
# vanishes on the snow, as package 13 found), so the dark trunk and limbs stand apart from
# the lighter twig crown. Only inside the crown's rows.
LAWN = px.NAMES.index("lawn 0")
limb = (pic > 0) & ~twig
top_row = int(np.nonzero(crown.any(1))[0].max())
snow = np.zeros_like(crown)
for y in range(1, top_row):
    for x in range(1, W - 1):
        if limb[y, x] and (pic[y - 1, x] == 0 or twig[y - 1, x]):
            sides = int(limb[y, x - 1]) + int(limb[y, x + 1])
            if sides:
                snow[y - 1, x] = True
                pic[y - 1, x] = LAWN + 4
                twig[y - 1, x] = False
            if sides == 2 and y >= 2 and (pic[y - 2, x] == 0 or twig[y - 2, x]):
                snow[y - 2, x] = True
                pic[y - 2, x] = LAWN + 7
                twig[y - 2, x] = False

# A few dead leaves hang on near the twig tips: sparse, not a canopy.
tips = [k for k in range(seed, len(nodes)) if tip[k]]
leaves = np.zeros_like(crown)
for k in rng.choice(tips, min(15, len(tips)), replace=False):
    x, y = (int(round(v)) for v in nodes[k])
    for dx, dy in [(0, 1)] + ([(1, 1)] if rng.random() < 0.4 else []):
        X, Y = x + dx, y + dy
        if 0 <= X < W and 0 <= Y < H and wood[Y, X] == 0 and crown[Y, X]:
            pic[Y, X] = L + int(rng.choice([2, 3, 3, 4]))
            leaves[Y, X] = True

bends = (twig | leaves) & (pic > 0)
px.write_indexed(pic, os.path.join(HERE, "oak-winter.png"))
px.write_indexed(np.where(bends, 0, pic).astype(np.uint8),
                 os.path.join(HERE, "oak-winter-wood.png"))
px.write_indexed(np.where(bends, L + 4, 0).astype(np.uint8),
                 os.path.join(HERE, "oak-winter-mass.png"))
print(f"oak-winter: {len(nodes) - seed} branch nodes, {int(leaves.sum())} leaves, "
      f"{int(bends.sum())} bending pixels, {int(snow.sum())} snow pixels")

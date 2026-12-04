#!/usr/bin/env python3
"""birch-winter-seed: the bare winter birch (note 120 ruling 9, package 5).

Writes objects/birch-winter.png and its layers -wood and -mass from objects/birch.png,
birch-wood.png and birch-mass.png. The white trunk and the drawn limbs of birch-wood.png
stay as drawn; fine twigs grow from the limb ends into the leafy birch's crown outline by
space colonisation, drooping at the tips (silver birch has thin pendulous twigs). A twig
leaves its branch at 50 degrees at most, so no square stubs. Twigs are one pixel on the
bark ramp (B3 with B2 now and then, tips B4) with a sparse haze of single pixels on B4 and B5. Package 16 (note 120 W9) made the crown airy as the oak's: half the growth points and a wider kill distance, lighter twigs (were B2 and B3 with B1 tips), stair corners and 2 px blobs tidied to one pixel lines, a haze a third as dense. No limb snow: the limbs are white limewash. No
dead leaves: a birch drops them. Lighter and airier than the oak's dome.

Gust layers: the mass map is the twigs and the haze (what bends); the wood layer is the
picture without them. Deterministic: a fixed seed. Rerun after changing the numbers
below, then `npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

rng = np.random.default_rng(1204)
full = px.read_indexed(os.path.join(HERE, "birch.png"))
wood = px.read_indexed(os.path.join(HERE, "birch-wood.png"))
mass = px.read_indexed(os.path.join(HERE, "birch-mass.png"))
H, W = full.shape
B = px.NAMES.index("bark 0")  # bark ramp, steps B0..B6
L = px.NAMES.index("leaf 0")

crown = (mass > 0) & (full > 0)
ys, xs = np.nonzero(crown)
inner = crown.copy()
for _ in range(2):  # the rim: crown pixels within two of the outline
    inner[1:-1, 1:-1] &= (inner[:-2, 1:-1] & inner[2:, 1:-1] & inner[1:-1, :-2]
                          & inner[1:-1, 2:])
rys, rxs = np.nonzero(crown & ~inner)

# Branch nodes: the ends of the drawn limbs (a wood pixel with no wood above it).
STARTS = []
for y in range(1, 48):
    for x in range(1, W - 1):
        if wood[y, x] and not wood[y - 1, x - 1:x + 2].any() and crown[y, x]:
            STARTS.append((x, y))
nodes = [np.array(s, float) for s in STARTS]
parent = [-1] * len(nodes)
seed = len(nodes)
TURN = np.cos(np.radians(50))  # a twig leaves its branch at 50 degrees at most
SAG = np.array([0.0, 0.32])  # the droop: a downward pull on every new twig


def heading(k):
    if parent[k] < 0:
        return None
    d = nodes[k] - nodes[parent[k]]
    return d / np.hypot(*d)


def grow(points, step, reach, kill, rounds, jitter):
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
            v = v / max(np.hypot(*v), 1e-6) + rng.uniform(-jitter, jitter, 2) + SAG
            v = v / np.hypot(*v)
            h = heading(k)
            if h is not None and v @ h < TURN:
                side = v - (v @ h) * h
                side = side / max(np.hypot(*side), 1e-6)
                v = TURN * h + np.sqrt(1 - TURN * TURN) * side
            nodes.append(nodes[k] + step * v)
            parent.append(k)
        arr = np.array(nodes)
        points[:] = [p for p in points if np.min(np.hypot(*(arr - p).T)) > kill]


pts = [np.array([xs[i], ys[i]], float) + rng.uniform(-0.4, 0.4, 2)
       for i in rng.choice(len(xs), 320, replace=False)]
pts += [np.array([rxs[i], rys[i]], float)
        for i in rng.choice(len(rxs), min(len(rxs), 130), replace=False)]
grow(pts, 1.0, 12.0, 1.8, 220, 0.3)

child = np.zeros(len(nodes), int)
for k in range(seed, len(nodes)):
    child[parent[k]] += 1
pic = full.copy()
pic[crown] = 0  # the leaves go; the drawn limbs and trunk come back from the wood layer
pic = np.where(wood > 0, wood, pic)
twig = np.zeros_like(crown)


def put(x, y, step):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H and wood[y, x] == 0 and crown[y, x]:
        if pic[y, x] == 0 or int(pic[y, x]) - B > step:
            pic[y, x] = B + step
            twig[y, x] = True


for k in range(seed, len(nodes)):
    a, b = nodes[parent[k]], nodes[k]
    n = int(np.ceil(np.hypot(*(b - a)) * 2)) + 1
    for t in np.linspace(0, 1, n):
        x, y = a + (b - a) * t
        put(x, y, 4 if child[k] == 0 else 3 - int(rng.random() < 0.3))

# Tidy twig ends (as the oak, package 15): one pixel lines, no L corners or 2 px blobs. A twig pixel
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

near = np.zeros_like(crown)
for dy in range(-2, 3):
    for dx in range(-2, 3):
        near |= np.roll(np.roll(twig, dy, 0), dx, 1)
haze = crown & near & (pic == 0) & (wood == 0) & (rng.random(crown.shape) < 0.06)
pic[haze] = B + rng.choice([4, 5, 5], haze.shape)[haze]
twig |= haze

bends = twig & (pic > 0)
px.write_indexed(pic, os.path.join(HERE, "birch-winter.png"))
px.write_indexed(np.where(bends, 0, pic).astype(np.uint8),
                 os.path.join(HERE, "birch-winter-wood.png"))
px.write_indexed(np.where(bends, L + 4, 0).astype(np.uint8),
                 os.path.join(HERE, "birch-winter-mass.png"))
print(f"birch-winter: {len(nodes) - seed} twig nodes, {int(bends.sum())} bending pixels")

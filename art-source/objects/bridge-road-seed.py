#!/usr/bin/env python3
"""bridge-road-seed: the timber road bridge over the river's middle crossing (note 125, BR1).

Writes objects/bridge-road.png (128 by 92) and its winter sibling bridge-road-winter.png.
The river there is 7 tiles (112 px) across and the road 5 tiles (80 px) deep, so the picture
spans the water plus half a tile of bank at each end. Top down three quarter view: planks
laid across the road (running north to south), a far rail whose south face shows, a near
rail with its top and its front face, a beam fascia under the near deck edge and a dark
shadow strip on the water below it. Anchor: the bottom centre (64, 91).

A clean seed for the shape pass (BR1b): the rail is straight and the planks even, on
purpose. Run once from art-source/:
    python3 objects/bridge-road-seed.py
After the shape pass (BR1b, 2026-12-06) the PNGs are the source and this script is frozen:
it refuses to write over them unless --force.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 128, 92
I = px.INDEX_OF
a = np.zeros((H, W), np.uint8)
rng = np.random.default_rng(1206)


def put(x, y, ramp, step):
    if 0 <= x < W and 0 <= y < H:
        a[y, x] = I[(ramp, step)]


# Rows: far rail 3..10, deck 11..73, near rail top 70..76 (over the deck), beam face 77..84,
# water shadow 85..91.
DECK0, DECK1 = 11, 76
# The deck: planks 5 wide with a dark seam column, shade by plank, a lit top edge.
x = 0
while x < W:
    shade = int(rng.choice([3, 3, 4, 2, 4]))
    for xx in range(x, min(x + 5, W)):
        for y in range(DECK0, DECK1 + 1):
            s = shade
            if xx == x:
                s = 1  # seam
            elif xx == x + 1:
                s = min(shade + 1, 4)  # lit left edge
            put(xx, y, "timber", s)
    # one or two nail dots near each plank end
    put(x + 2, DECK0 + 6, "timber", 1)
    put(x + 2, DECK1 - 6, "timber", 1)
    x += 5
# Stringer shadows: the far rail casts a band onto the deck, a lit band mid road is skipped.
for xx in range(W):
    for y in range(DECK0, DECK0 + 3):
        if a[y, xx]:
            put(xx, y, "timber", 0 if y == DECK0 else 1)
# Cross beams showing as two faint dark lines under planks (every 40 px).
for bx in (14, 56, 98):
    for y in range(DECK0 + 3, DECK1 - 1):
        put(bx, y, "timber", 1)
        put(bx + 1, y, "timber", 1)

# Far rail: a top rail (lit), its south face, posts rising above it.
for xx in range(W):
    put(xx, 5, "siding", 0)
    put(xx, 6, "siding", 6)
    put(xx, 7, "siding", 5)
    for y in (8, 9):
        put(xx, y, "siding", 3)
    put(xx, 10, "siding", 0)
POSTS = [3, 35, 67, 99, 121]
for px0 in POSTS:
    for y in range(1, 13):
        for xx in range(px0, px0 + 5):
            e = xx in (px0, px0 + 4) or y in (1, 12)
            put(xx, y, "siding", 0 if e else (6 if xx == px0 + 1 else 4 if xx < px0 + 3 else 2))
    for xx in range(px0 + 1, px0 + 4):
        put(xx, 2, "siding", 6)

# Near rail: top face, then its front face down to the beam; posts stand in front.
for xx in range(W):
    put(xx, 68, "siding", 0)
    for y in (69, 70):
        put(xx, y, "siding", 6 if y == 69 else 5)
    for y in (71, 72, 73):
        put(xx, y, "siding", 4)
    for y in (74, 75):
        put(xx, y, "siding", 2)
    put(xx, 76, "siding", 0)
for px0 in POSTS:
    for y in range(64, 86):
        for xx in range(px0, px0 + 5):
            e = xx in (px0, px0 + 4) or y in (64, 85)
            put(xx, y, "siding", 0 if e else (6 if xx == px0 + 1 else 4 if xx < px0 + 3 else 2))
    for xx in range(px0 + 1, px0 + 4):
        put(xx, 65, "siding", 6)

# The beam fascia under the near deck edge: the deck's thick side, dark and shaded.
for xx in range(W):
    put(xx, 77, "timber", 3)
    for y in (78, 79, 80):
        put(xx, y, "timber", 2)
    for y in (81, 82):
        put(xx, y, "timber", 1)
    put(xx, 83, "timber", 0)
# Posts' feet re-drawn over the fascia are already done above (rows to 85).

# Shadow on the water south of the bridge: deep water tones, ragged lower edge.
for xx in range(W):
    depth = 7 if (xx // 4) % 3 else 6
    for y in range(84, 84 + depth):
        if a[y, xx] == 0 or y >= 84:
            step = 0 if y < 86 else 1 if y < 88 else 2
            if a[y, xx] == 0:
                put(xx, y, "water", step)

for _n in ("bridge-road.png", "bridge-road-winter.png"):
    if os.path.exists(os.path.join(HERE, _n)) and "--force" not in sys.argv:
        sys.exit(f"{_n} exists; it is the source now (use --force to reseed)")
px.write_indexed(a, os.path.join(HERE, "bridge-road.png"))

# Winter sibling: snow on the rail tops, post caps and the deck's lit edges.
w = a.copy()
RAMP = np.array([px.RAMP_OF[i] or "" for i in range(len(px.NAMES))])
STEP = np.array([int(px.NAMES[i].split()[-1]) if px.RAMP_OF[i] else 0 for i in range(len(px.NAMES))])


def snow(x, y, s):
    w[y, x] = I[("lawn", s)]


for xx in range(W):
    for y in (6, 7):  # far rail top
        if RAMP[a[y, xx]] == "siding":
            snow(xx, y, 7 if y == 6 else 5)
    for y in (69, 70):  # near rail top
        if RAMP[a[y, xx]] == "siding":
            snow(xx, y, 7 if y == 69 else 5)
    if RAMP[a[71, xx]] == "siding" and (xx // 3) % 2:
        snow(xx, 71, 3)
for px0 in POSTS:
    for xx in range(px0 + 1, px0 + 4):
        snow(xx, 2, 7)
        snow(xx, 65, 7)
# Snow drifted onto the deck's far edge and in a few seams.
for xx in range(W):
    if rng.random() < 0.7:
        for y in (DECK0 + 1, DECK0 + 2):
            if RAMP[a[y, xx]] == "timber":
                snow(xx, y, 5 if y == DECK0 + 1 else 3)
    if rng.random() < 0.18 and RAMP[a[DECK0 + 3, xx]] == "timber":
        snow(xx, DECK0 + 3, 3)
px.write_indexed(w, os.path.join(HERE, "bridge-road-winter.png"))
print("wrote bridge-road.png and bridge-road-winter.png")

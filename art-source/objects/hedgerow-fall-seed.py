#!/usr/bin/env python3
"""hedgerow-fall-seed: haws and rosehips on the hedgerows (note 120 fall list, package 24).

Writes objects/hedgerow-fall.png, hedgerow-v2-fall.png, hedgerow-end-l-fall.png and
hedgerow-end-r-fall.png (16 by 32, as the leafy pieces, same outline and lobes). Haws, the
hawthorn's berries: small dark red clusters of 1 to 3 px (cloth 2 core, cloth 3 on a flank).
Rosehips: a few single oval 2 px orange red berries (cloth 4) with a 1 px highlight (cloth 5)
and a dark red base px (cloth 2). Cloth is the saturated red ramp (note 117: life
saturated); home-fall does not override it. Spread over the lit leaf surface, about a tenth
of the spring blossom, more toward the outer edges of each lobe's lit face. The leaf outline
(leaf 0) is never covered.

One periodic strip, 32 columns wide, as the spring seed: piece a is columns 0 to 15, b is 16
to 31, so a-b-a-b tiles with no seam; the left end takes columns 16 to 31, the right end
columns 0 to 15.

Deterministic: a fixed seed. Rerun after changing the numbers, then `npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

rng = np.random.default_rng(1203)
L = px.NAMES.index("leaf 0")
C = px.NAMES.index("cloth 0")
H, P = 32, 32

a = px.read_indexed(os.path.join(HERE, "hedgerow.png")).astype(int)
b = px.read_indexed(os.path.join(HERE, "hedgerow-v2.png")).astype(int)
strip = np.hstack([a, b])
ok = (strip >= L + 1) & (strip <= L + 6)
# edge distance: a leaf px with a non-leaf neighbour within 2 px is "outer"
outer = np.zeros((H, P), bool)
for y in range(H):
    for x in range(P):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                yy = y + dy
                if 0 <= yy < H and strip[yy, (x + dx) % P] == 0:
                    outer[y, x] = True

ov = np.zeros((H, P), int)


def put(y, x, v):
    x %= P
    if 0 <= y < H and ok[y, x] and ov[y, x] == 0:
        ov[y, x] = v


for y in range(3, 26):
    for x in range(P):
        if not ok[y, x] or ov[y, x]:
            continue
        r = rng.random()
        p = 0.075 if outer[y, x] else 0.03
        if y > 16:
            p *= 0.6
        if r < p * 0.78:  # a haw cluster of 1 to 3 px
            put(y, x, C + 2)
            if rng.random() < 0.5:
                put(y + (1 if rng.random() < 0.6 else 0), x + 1, C + 2)
            if rng.random() < 0.25:
                put(y - 1, x, C + 3)  # the lit top
        elif r < p * 0.78 + p * 0.22 * 0.45:  # a rosehip, 2 px oval, vertical
            if ok[y + 1, x % P] and not ov[y + 1, x % P]:
                ov[y, x] = C + 5  # highlight
                ov[y + 1, x % P] = C + 4
                if rng.random() < 0.5 and ok[y + 2, x % P] and not ov[y + 2, x % P]:
                    ov[y + 2, x % P] = C + 2  # dark base
tot = (ov > 0).sum()


def piece(name, src, col0):
    leafy = px.read_indexed(os.path.join(HERE, src + ".png")).astype(int)
    out = leafy.copy()
    for x in range(16):
        sx = (col0 + x) % P
        for y in range(H):
            v = ov[y, sx]
            if v and L + 1 <= leafy[y, x] <= L + 6:
                out[y, x] = v
    px.write_indexed(out, os.path.join(HERE, src + "-fall.png"))
    print(name, "berry px", int(((out >= C) & (out <= C + 5) & (leafy != out)).sum()))


piece("a", "hedgerow", 0)
piece("b", "hedgerow-v2", 16)
piece("end-l", "hedgerow-end-l", 16)
piece("end-r", "hedgerow-end-r", 0)
print("strip total", tot)

#!/usr/bin/env python3
"""hedgerow-winter-seed: the bare winter hedge (note 120 ruling 9, package 6).

Writes objects/hedgerow-winter.png, hedgerow-v2-winter.png, hedgerow-end-l-winter.png and
hedgerow-end-r-winter.png (32 by 16, as the leafy pieces, same silhouette): a laid hawthorn
hedge in winter. A hedge is a wall in play, so it stays solid at 1x: the whole silhouette
is filled with a dark interior tangle (bark steps B0 and B1) with lighter twig strokes
(B2 to B3, tips B4) criss-crossing it, a ragged twiggy top with a light haze of single
pixels, and pale stems standing in the dark base. A few dead brown leaves (leaf ramp) hang
on, sparse.

The twig field is one periodic strip, 32 columns wide (period 32): piece a is columns 0 to
15 and piece b columns 16 to 31, so a-b-a-b tiles with no seam; the left end takes columns
16 to 31 (so an a follows it) and the right end columns 0 to 15. The hedgerow-mass layers
are not read by the game (only trees have gust layers), so no -mass siblings.

Deterministic: a fixed seed. Rerun after changing the numbers below, then
`npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

rng = np.random.default_rng(1206)
B = px.NAMES.index("bark 0")
L = px.NAMES.index("leaf 0")
H, P = 32, 32  # picture height; the strip's period

# Twig strokes on the periodic strip (x wraps at P). Each is a line of 7 to 13 steps.
age = np.full((H, P), -1, int)  # which stroke covers the pixel (for the layering)
tip = np.zeros((H, P), bool)
strokes = []
for _ in range(105):
    x, y = rng.uniform(0, P), rng.uniform(4, H - 4)
    ang = np.radians(rng.choice([-1, 1]) * rng.uniform(15, 60) - 90 + rng.uniform(-8, 8))
    n = int(rng.integers(9, 17))
    strokes.append((x, y, ang, n))
twig = np.zeros((H, P), int)  # 0 none, else bark step of the lightest stroke there
for x, y, ang, n in strokes:
    step = 2 + int(rng.random() < 0.3)
    for t in range(n):
        px_, py_ = int(round(x + np.cos(ang) * t)) % P, int(round(y + np.sin(ang) * t))
        if 0 <= py_ < H:
            twig[py_, px_] = max(twig[py_, px_], step)
            if t == n - 1:
                tip[py_, px_] = True
# Stems: pale verticals standing in the base.
stem = np.zeros((H, P), bool)
for sx in range(0, P, 4):
    x = (sx + int(rng.integers(0, 3))) % P
    for y in range(H - 1, H - 1 - int(rng.integers(9, 15)), -1):
        stem[y, x] = True
        if rng.random() < 0.18:
            x = (x + int(rng.choice([-1, 1]))) % P
noise = rng.random((H, P))
noise2 = rng.random((H, P))


def piece(name, src, col0):
    leafy = px.read_indexed(os.path.join(HERE, src + ".png"))
    out = np.zeros_like(leafy)
    top = np.full(16, H)
    for x in range(16):
        ys = np.nonzero(leafy[:, x])[0]
        top[x] = ys[0] if len(ys) else H
    for x in range(16):
        sx = (col0 + x) % P
        for y in range(H):
            if leafy[y, x] == 0:
                continue
            depth = y - top[x]
            if depth < 2 and noise[y, sx] < 0.45 - 0.15 * depth:
                continue  # a ragged, twiggy top edge
            v = B + (1 if noise2[y, sx] < 0.14 else 0)  # the dark interior tangle
            if twig[y, sx]:
                v = B + twig[y, sx]
                if tip[y, sx] or depth < 3:
                    v = B + 4 if depth < 3 else B + 3
            if y >= H - 14 and stem[y, sx]:
                v = B + 3 if y < H - 3 else B + 2
            out[y, x] = v
    # A light haze above the top edge, and a few dead leaves in the tangle.
    for x in range(16):
        sx = (col0 + x) % P
        for y in range(max(0, top[x] - 2), top[x]):
            if leafy[y, x] == 0 and noise[y, sx] < 0.18 and leafy[min(H - 1, y + 2), x]:
                out[y, x] = B + 5
        for y in range(top[x] + 1, H - 8):
            if out[y, x] and noise[y, sx] > 0.965:
                out[y, x] = L + 3
    px.write_indexed(out, os.path.join(HERE, src + "-winter.png"))
    print(name, int((out > 0).sum()), "px of", int((leafy > 0).sum()))


piece("a", "hedgerow", 0)
piece("b", "hedgerow-v2", 16)
piece("end-l", "hedgerow-end-l", 16)
piece("end-r", "hedgerow-end-r", 0)

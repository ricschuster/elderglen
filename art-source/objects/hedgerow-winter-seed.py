#!/usr/bin/env python3
"""hedgerow-winter-seed: the bare winter hedge (note 120 ruling 9, package 6).

Writes objects/hedgerow-winter.png, hedgerow-v2-winter.png, hedgerow-end-l-winter.png and
hedgerow-end-r-winter.png (32 by 16, as the leafy pieces, same silhouette): a laid hawthorn
hedge in winter, as a solid wall at 1x. It keeps the leafy hedge's form: its outline on
bark B0, its rounded lobes and corners and its light-top, dark-base shading (each leaf step
maps to a bark step). Twig strokes carry the lit grey-brown (bark B3, B4, leaf 4, 5) on the
upper side of each lobe; the gaps between lobes and the base are dark (B0, B1). A dusting of
snow (lawn ramp, winter only) lies 1 to 2 px on the lobe tops; a few dead leaves, sparse.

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
S = px.NAMES.index("lawn 0")
H, P = 32, 32  # picture height; the strip's period

# Twig strokes on the periodic strip (x wraps at P): short diagonals, both ways.
twig = np.zeros((H, P), bool)
for _ in range(150):
    x, y = rng.uniform(0, P), rng.uniform(2, H - 6)
    dx = rng.choice([-1, 1]) * rng.uniform(0.4, 1.0)
    dy = -rng.uniform(0.6, 1.0)
    for t in range(int(rng.integers(4, 9))):
        yy = int(round(y + dy * t))
        if 0 <= yy < H:
            twig[yy, int(round(x + dx * t)) % P] = True
noise = rng.random((H, P))
snow = rng.random((H, P))


def piece(name, src, col0):
    leafy = px.read_indexed(os.path.join(HERE, src + ".png")).astype(int)
    out = np.zeros_like(leafy)
    solid = leafy > 0
    pad = np.pad(solid, 1, mode="edge")  # piece edges are not outline
    edge = solid & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for x in range(16):
        sx = (col0 + x) % P
        for y in range(H):
            v = int(leafy[y, x])
            if v == 0:
                continue
            lum = v - L if L <= v <= L + 6 else 0
            step = [0, 1, 2, 3, 3, 4, 5][lum]  # the leafy shading, as bark steps
            if edge[y, x] and lum <= 1:
                step = 0  # the dark outline
            elif not twig[y, sx]:
                step = max(0, step - 1 - int(noise[y, sx] < 0.2))  # dark gap between twigs
            elif lum >= 4 and noise[y, sx] < 0.25:
                step = min(5, step + 1)
            out[y, x] = B + step
            if step >= 4 and twig[y, sx]:
                out[y, x] = L + 4 + (step - 4)  # cool grey-brown lit twigs (leaf 4, 5)
    for x in range(16):  # snow on each lobe's top, 1 to 2 px
        sx = (col0 + x) % P
        ys = np.nonzero(leafy[:, x])[0]
        if not len(ys) or snow[ys[0], sx] > 0.95:
            continue
        y0 = ys[0]
        if leafy[y0, x] - L >= 4 or leafy[y0 + 1, x] - L >= 4:
            out[y0, x] = S + 5
            if snow[y0, sx] < 0.6 and leafy[y0 + 1, x] - L >= 3:
                out[y0 + 1, x] = S + 4
    for _ in range(3):  # a few dead leaves
        x, y = int(rng.integers(0, 16)), int(rng.integers(6, 22))
        if out[y, x] and out[y, x] < S:
            out[y, x] = L + 3
    px.write_indexed(out, os.path.join(HERE, src + "-winter.png"))
    print(name, int((out > 0).sum()), "px of", int((leafy > 0).sum()))


piece("a", "hedgerow", 0)
piece("b", "hedgerow-v2", 16)
piece("end-l", "hedgerow-end-l", 16)
piece("end-r", "hedgerow-end-r", 0)

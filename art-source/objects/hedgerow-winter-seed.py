#!/usr/bin/env python3
"""hedgerow-winter-seed: the bare winter hedge (note 120 ruling 9, package 6).

Writes objects/hedgerow-winter.png, hedgerow-v2-winter.png, hedgerow-end-l-winter.png and
hedgerow-end-r-winter.png (32 by 16, as the leafy pieces, same silhouette): a laid hawthorn
hedge in winter, as a solid wall at 1x. It keeps the leafy hedge's form: its outline on
bark B0, its rounded lobes and corners and its light-top, dark-base shading (each leaf step
maps to a bark step). Twig strokes carry the lit grey-brown (bark B3, B4, leaf 4, 5) on the
upper side of each lobe; the gaps between lobes and the base are dark (B0, B1). A dusting of
snow (lawn ramp, winter only) lies 1 to 2 px on the lobe tops; a few dead leaves, sparse.

Package 17 (W4) lightens it: the lobes are open twig work, not a solid fill. Twig strokes and
a sparse fill carry the grey-brown (leaf 3 to 5) with the snow ground showing between them;
the outline is B2, B3 with a few gaps; the base is a dense dark band (B1, B2) and four 1 px
stems (B1, B2) rise from it; no 2 by 2 blobs in the twigs (the oak's tidy idea).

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
keep = rng.random((H, P))
# Thick stems: a few 2 px wide upright stems on the strip (x wraps at P), base to mid height.
stems = {4: 0.5, 14: 0.38, 23: 0.55, 29: 0.3}  # column -> height fraction of the lobe (1 px)


def piece(name, src, col0):
    leafy = px.read_indexed(os.path.join(HERE, src + ".png")).astype(int)
    out = np.zeros_like(leafy)
    solid = leafy > 0
    pad = np.pad(solid, 1, mode="edge")  # piece edges are not outline
    edge = solid & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for x in range(16):
        sx = (col0 + x) % P
        ys = np.nonzero(leafy[:, x])[0]
        if not len(ys):
            continue
        top, bot = ys[0], ys[-1]
        for y in range(H):
            v = int(leafy[y, x])
            if v == 0:
                continue
            lum = v - L if L <= v <= L + 6 else 0
            base = y >= bot - 4  # the dark base: dense, B1 and B2
            stem_h = stems.get(sx)
            on_stem = stem_h is not None and y >= bot - stem_h * (bot - top)
            if base:
                if keep[y, sx] < 0.12:
                    continue
                out[y, x] = B + (1 if y >= bot - 1 else 2) + int(noise[y, sx] < 0.25)
            elif on_stem:
                out[y, x] = B + 1 + (y < bot - stem_h * (bot - top) + 3)  # B1, B2 at the tip
            elif edge[y, x]:
                if not twig[y, sx] and keep[y, sx] > 0.97:
                    continue  # a gap in the outline: the snow ground shows
                out[y, x] = B + 2  # the firm lobe outline
            elif twig[y, sx] or keep[y, sx] < 0.47:
                # lighter, greyer twigs: the cool grey-brown ramp (leaf 3 to 5) on the lit side
                out[y, x] = L + 3 + (lum >= 4) + (lum >= 5 and noise[y, sx] < 0.5)
            # everything else stays empty: the ground shows between the twigs
    # the oak's tidy idea: no 2 by 2 blobs in the twig field (stems and base keep theirs)
    for y in range(H - 1):
        for x in range(15):
            q = out[y : y + 2, x : x + 2]
            if all(L + 3 <= int(t) <= L + 6 for t in q.flat):
                out[y + 1, x + 1] = 0
    for x in range(16):  # snow on each lobe's top, 1 to 2 px
        sx = (col0 + x) % P
        ys = np.nonzero(leafy[:, x])[0]
        if not len(ys):
            continue
        y0 = ys[0]
        if leafy[y0, x] - L >= 2 or leafy[y0 + 1, x] - L >= 2:
            out[y0, x] = S + 7  # white on top, a lawn 5 shade row under it (and a 4 sometimes)
            if leafy[y0 + 1, x] > 0:
                out[y0 + 1, x] = S + 5
                if snow[y0, sx] < 0.4 and leafy[y0 + 2, x] > 0:
                    out[y0 + 2, x] = S + 4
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

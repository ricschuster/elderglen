#!/usr/bin/env python3
"""hedgerow-spring-seed: hawthorn blossom on the hedgerows (note 120 ruling 8, package 10).

Writes objects/hedgerow-spring.png, hedgerow-v2-spring.png, hedgerow-end-l-spring.png and
hedgerow-end-r-spring.png (16 by 32, as the leafy pieces, same outline and lobes): the hedge
foamed with May blossom. Clusters of 2 to 4 px: a near white core (linen 4), a cream step
around it (linen 3), a pale pink-white step (linen 2) on some flanks and a shaded step
(linen 1) on the underside. Densest on the lit upper half of each lobe, sparser lower down,
about a third of the lit leaf surface; the leaves between stay as drawn, with a few fresh
pale leaf tips (leaf 5, 6) on the top edge. The leaf outline (leaf 0) is never covered.

The blossom field is one periodic strip, 32 columns wide: piece a is columns 0 to 15 and
piece b columns 16 to 31, so a-b-a-b tiles with no seam (clusters cross the piece edges);
the left end takes columns 16 to 31 and the right end columns 0 to 15, as the winter hedge.

Deterministic: a fixed seed. Rerun after changing the numbers below, then
`npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

rng = np.random.default_rng(1207)
L = px.NAMES.index("leaf 0")
N = px.NAMES.index("linen 0")
H, P = 32, 32

a = px.read_indexed(os.path.join(HERE, "hedgerow.png")).astype(int)
b = px.read_indexed(os.path.join(HERE, "hedgerow-v2.png")).astype(int)
strip = np.hstack([a, b])
ok = (strip >= L + 1) & (strip <= L + 6)  # leaf, not the outline (leaf 0) nor bark


def density(y):
    """Chance of a cluster seed at row y: dense in the lit upper half, thin below."""
    if y < 3 or y > 22:
        return 0.0
    return 0.085 if y <= 13 else max(0.015, 0.085 - 0.012 * (y - 13))


ov = np.zeros((H, P), int)
for y in range(H):
    for x in range(P):
        if not ok[y, x] or rng.random() > density(y):
            continue
        ov[y, x] = N + 4  # the core
        for dx, dy in ((1, 0), (-1, 0), (0, -1), (1, -1), (-1, 0)):
            if rng.random() < 0.38:
                ov[(y + dy), (x + dx) % P] = max(ov[(y + dy), (x + dx) % P], N + 3)
        for dx in (0, 1, -1):  # the shaded underside
            if rng.random() < 0.55 and ov[y + 1, (x + dx) % P] == 0:
                ov[y + 1, (x + dx) % P] = N + (1 if dx == 0 else 2)
tips = rng.random((H, P))


def piece(name, src, col0):
    leafy = px.read_indexed(os.path.join(HERE, src + ".png")).astype(int)
    out = leafy.copy()
    for x in range(16):
        sx = (col0 + x) % P
        col = leafy[:, x]
        ys = np.nonzero(col)[0]
        for y in range(H):
            v = ov[y, sx]
            if v and L + 1 <= col[y] <= L + 6:
                out[y, x] = v
        if len(ys) and tips[ys[0], sx] < 0.35 and out[ys[0], x] < N and col[ys[0]] >= L + 4:
            out[ys[0], x] = L + 6  # a fresh pale leaf tip on the top edge
            if tips[ys[0], sx] < 0.15 and out[ys[0] + 1, x] < N and col[ys[0] + 1] >= L + 3:
                out[ys[0] + 1, x] = L + 5
    px.write_indexed(out, os.path.join(HERE, src + "-spring.png"))
    lit = (leafy[4:15] >= L + 1) & (leafy[4:15] <= L + 6)
    cov = ((out[4:15] >= N) & (out[4:15] <= N + 4) & lit).sum() / max(1, lit.sum())
    print(name, "lit cover %.2f" % cov)


piece("a", "hedgerow", 0)
piece("b", "hedgerow-v2", 16)
piece("end-l", "hedgerow-end-l", 16)
piece("end-r", "hedgerow-end-r", 0)

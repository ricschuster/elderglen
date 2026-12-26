#!/usr/bin/env python3
"""Seeds the lake ice of Frostday (note 147 A6a): the repeating sheet, its edge under the snow, and
the loose stamps, as indexed PNGs beside this file.

    python3 art-source/terrain/wild/ice-seed.py <folder>

Winter only, on the winter palette: `shoal` 1 to 4 is the ice, `lawn` the snow on it, `water` the
dark under it. `ice` is one 256 by 192 field that repeats both ways, so that its frosted patches
are larger than a tile. `iceshore` is a strip like `shore`: 64 px along the shore (periodic) by 40
across it, rows 0 to 7 land, row 8 the first pixel of ice.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scenery"))
import px  # noqa: E402
from scenery_lib import c, h2, new  # noqa: E402

if len(sys.argv) < 2 or os.path.abspath(sys.argv[1]) == HERE:
    raise SystemExit("frozen: give an output folder other than art-source/terrain/wild/")
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
DEEP, BODY, FROST, PALE = (c("shoal", k) for k in (1, 2, 3, 4))
SNOW, SOFT, SHADE = c("lawn", 7), c("lawn", 2), c("lawn", 0)
FW, FH = 256, 192


def periodic(w, h, nx, ny, seed):
    """Value noise, 0 to 1, that repeats after w by h, on a lattice of nx by ny."""
    g = np.random.default_rng(seed).uniform(0, 1, (ny, nx))
    ys, xs = np.mgrid[0:h, 0:w]
    fx, fy = (xs + 0.5) / w * nx, (ys + 0.5) / h * ny
    x0, y0 = np.floor(fx).astype(int), np.floor(fy).astype(int)
    a, b = fx - x0, fy - y0
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    p = lambda y, x: g[y % ny, x % nx]  # noqa: E731
    return ((p(y0, x0) * (1 - a) + p(y0, x0 + 1) * a) * (1 - b)
            + (p(y0 + 1, x0) * (1 - a) + p(y0 + 1, x0 + 1) * a) * b)


def write(name, pic, names=None):
    px.write_indexed(pic.astype(np.uint8), os.path.join(OUT, name + ".png"))
    if names:
        with open(os.path.join(OUT, name + ".json"), "w") as f:
            json.dump({"cell": [pic.shape[1], pic.shape[0]], "names": names}, f, indent=2)
            f.write("\n")


def ice():
    """Clear ice with broad frosted patches, their edges broken in flat strokes, and a few dark
    strokes where it is clearest."""
    big = (0.55 * periodic(FW, FH, 6, 6, 11) + 0.3 * periodic(FW, FH, 13, 16, 12)
           + 0.15 * periodic(FW, FH, 30, 40, 15))
    v = big + 0.13 * (periodic(FW, FH, 36, 96, 13) - 0.5)
    a = np.full((FH, FW), BODY)
    a[v > 0.52] = FROST
    rng = np.random.default_rng(3)
    for _ in range(210):                                   # flat dabs of the next tone
        w, x, y = int(rng.integers(2, 7)), int(rng.integers(0, FW)), int(rng.integers(0, FH))
        clear = v[y, x] < 0.36 and all(v[y, (x + q) % FW] < 0.4 for q in range(w))
        for q in range(w):
            i = a[y, (x + q) % FW]
            a[y, (x + q) % FW] = DEEP if clear else FROST if i == BODY else PALE if i == FROST else i
        if clear and w > 5:
            a[(y + 1) % FH, (x + 1) % FW:(x + 1) % FW + w - 2] = DEEP
    return a


def shore():
    """Snow blown over the ice's edge: a lumpy tongue, its soft lower rim, a thin shade, then
    frosted ice that breaks up into the sheet."""
    W, H = 64, 40
    x = np.arange(W) + 0.5
    wave = lambda k, p: np.sin(2 * math.pi * k * x / W + p)  # noqa: E731
    reach = 3.4 + 1.7 * wave(1, 0.4) + 1.3 * wave(3, 2.0) + 0.8 * wave(5, 4.1)
    fine = periodic(W, H, 16, 40, 21)
    a = np.zeros((H, W), int)
    for y in range(4, H):
        for q in range(W):
            d = y - 8 + 0.5 - reach[q]                     # px past the snow's rim
            if d <= -1.4:
                a[y, q] = SNOW if y >= 6 or h2(q // 2, y, 3) > 0.4 else 0
            elif d <= 0:
                a[y, q] = SOFT
            elif d <= 1:
                a[y, q] = SHADE
            elif d <= 2:
                a[y, q] = DEEP if fine[y, q] > 0.42 else BODY
            elif d + 7 * (fine[y, q] - 0.5) < 6:
                a[y, q] = PALE
            elif d + 14 * (fine[y, q] - 0.5) < 14:
                a[y, q] = FROST
    return a


def crackline(pic, pts, seed, fork=()):
    """A crack: a dark hairline, its lower lip catching the light, bent at each point."""
    h, w = pic.shape
    path = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        path += [(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)) for k in range(n)]
    path.append(pts[-1])
    for x, y in path:
        if 0 <= y + 1 < h and 0 <= x < w and pic[y + 1, x] == 0:
            pic[y + 1, x] = PALE
    for k, (x, y) in enumerate(path):
        if 0 <= y < h and 0 <= x < w:
            end = min(k, len(path) - 1 - k)
            pic[y, x] = DEEP if end < 4 or h2(k // 3, seed) > 0.72 else c("shoal", 0)
    for f in fork:
        crackline(pic, f, seed + 1)
    return pic


def details():
    a = new(46, 24)
    crackline(a, [(1, 6), (9, 9), (15, 7), (24, 13), (33, 12), (44, 18)], 1,
              [[(15, 7), (19, 2)], [(24, 13), (22, 19), (25, 22)], [(33, 12), (39, 8)]])
    write("ice-detail-crack-a", a)
    a = new(26, 34)
    crackline(a, [(4, 1), (7, 8), (5, 14), (12, 21), (13, 27), (21, 32)], 2,
              [[(5, 14), (1, 18)], [(12, 21), (19, 18), (24, 20)]])
    write("ice-detail-crack-b", a)
    a = new(24, 12)
    crackline(a, [(1, 9), (7, 6), (13, 7), (22, 2)], 3, [[(13, 7), (17, 10)]])
    write("ice-detail-crack-c", a)
    # skate marks: long shallow curves, pale, crossing
    for n, w, h, arcs in (("a", 40, 18, ((2, 3, 18, 15, 38, 11), (6, 15, 18, 4, 34, 3))),
                          ("b", 32, 14, ((1, 11, 14, 1, 30, 6), (3, 13, 15, 4, 30, 9))),
                          ("c", 20, 22, ((2, 1, 14, 8, 17, 20), (6, 1, 17, 8, 19, 17)))):
        a = new(w, h)
        for i, (x0, y0, cx, cy, x1, y1) in enumerate(arcs):
            for t in np.linspace(0, 1, 90):
                x = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1
                y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y1
                if h2(int(t * 14), i, w) > 0.16:
                    a[int(y), int(x)] = PALE
        write("ice-detail-scratch-" + n, a)
    # blown snow: low tongues with a tail downwind, each a run of overlapping mounds
    for n, w, h, mounds in (
            ("a", 46, 16, ((14, 8, 10, 6), (24, 9, 9, 4.6), (34, 9, 8, 2.6), (7, 10, 5, 3))),
            ("b", 32, 12, ((11, 6, 8, 4.6), (19, 7, 8, 3), (27, 7, 4, 1.4))),
            ("c", 20, 8, ((8.5, 4, 6, 3), (14, 4.6, 4, 1.8))),
            ("d", 62, 22, ((17, 10, 13, 7.6), (30, 13, 12, 7), (43, 13, 10, 4), (53, 13, 8, 2), (9, 14, 6, 4)))):
        ys, xs = np.mgrid[0:h, 0:w]
        r = np.min([((xs + 0.5 - x) / rx) ** 2 + ((ys + 0.5 - y) / ry) ** 2 for x, y, rx, ry in mounds], 0)
        r = r + 0.22 * (periodic(w, h, max(3, w // 5), max(2, h // 3), 40 + w) - 0.5)
        a = new(w, h)
        a[(r < 1.12) & (periodic(w, h, w // 3, h, 9) > 0.45)] = PALE
        body = r < 0.92
        a[body] = SNOW
        low = body & ~np.vstack([body[1:], np.zeros((1, w), bool)])
        a[low] = SHADE
        up = np.vstack([low[1:], np.zeros((1, w), bool)])
        a[up & body & ~low] = SOFT
        write("ice-detail-drift-" + n, a)
    # sheen: two slanting streaks of light on clear ice
    for n, w, h, streaks in (("a", 16, 12, ((9, 0, 9), (14, 2, 6))), ("b", 12, 9, ((6, 0, 6), (10, 1, 7)))):
        a = new(w, h)
        for x, y, ln in streaks:
            for k in range(ln):
                for i in (0, 1):
                    if 0 <= x - k + i < w and y + k < h:
                        a[y + k, x - k + i] = PALE if i or k % 5 else SNOW
        write("ice-detail-sheen-" + n, a)


write("ice", ice(), ["fill"])
write("iceshore", shore(), ["edge"])
details()

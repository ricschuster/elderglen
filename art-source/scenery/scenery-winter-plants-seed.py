"""Seed for the winter ferns and low bushes drawn anew in package A5 (note 147): bracken bent over
to one side and half under the snow, bushes as a dark dome of twigs under a cap of snow. The green
pictures stay as they were. Frozen: the PNGs had a hand pass.
`python3 scenery-winter-plants-seed.py <folder>` writes a trial."""
import os
import random

import numpy as np

from scenery_lib import HERE, c, curve, h2, new, noise, outline, px, save
from scenery_shapes import dot

SNOW = c("lawn", 7), c("lawn", 1), c("lawn", 0)


def bank(pic, humps, seed):
    """Low snow in front of the foot, with a blue lower edge so that it shows on snow."""
    h, w = pic.shape
    for x0, x1, up in humps:
        for x in range(max(0, x0), min(w, x1 + 1)):
            t = (x - x0) / (x1 - x0)
            n = int(round(up * (4 * t * (1 - t)) ** 0.6))
            low = h - 1 - int(1.9 * abs(2 * t - 1) ** 2.2)
            for k in range(n):
                pic[low - k, x] = SNOW[1] if k == 0 and 0.12 < t < 0.9 and h2(x // 3, 4, w) > 0.25 else SNOW[0]
    return pic


def dead_frond(pic, pts, wide, front, seed):
    """One bracken frond: a dark rib with leaflets that hang from it, curled and uneven; the far ones
    darker. Snow lies in broken runs along its back."""
    h, w = pic.shape
    q, tan, t = curve(pts, 160)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    n = int(s[-1])
    leaf, rib = ((("roof", 3), ("bark", 3)), ("bark", 1)) if front else ((("bark", 3), ("bark", 2)), ("bark", 1))
    lit = ("thatch", 5) if front else ("bark", 4)
    at = [int(np.argmin(np.abs(s - k))) for k in range(n + 1)]
    for k, i in enumerate(at):
        f, (x, y) = k / n, q[i]
        ln = int(round(wide * min(1, f * 4) * (1 - f) ** 0.55 * (0.7 + 0.6 * h2(k // 2, 1, seed))))
        if k % 2 == 0 and f > 0.16:
            for j in range(1, ln + 1):                     # hanging leaflets, their tips forward
                back = 0.35 * j * (1 if tan[i, 0] > 0 else -1)
                dot(pic, int(x + back), int(y + j), c(*(leaf[0] if j < ln else leaf[1])))
            if ln > 2 and f < 0.8:
                dot(pic, int(x), int(y - 1), c(*lit))
    for k, i in enumerate(at):
        x, y = int(q[i, 0]), int(q[i, 1])
        dot(pic, x, y, c(*rib) if k / n < 0.5 else c(*leaf[1]))
        if front and 0.22 < k / n < 0.85 and h2(k // 4, 2, seed) > 0.42 and abs(tan[i, 0]) > 0.5:
            dot(pic, x, y - 1, SNOW[0]), dot(pic, x, y, SNOW[1])


def bracken(name, w, h, fronds, humps, stubs=()):
    pic = new(w, h)
    for k, (pts, wide, front) in enumerate(fronds):
        dead_frond(pic, pts, wide, front, w + 7 * k)
    for x, y, dx in stubs:                                 # snapped stalks
        for j in range(4):
            dot(pic, x + (dx * j) // 3, y - j, c("bark", 2 if j else 1))
        dot(pic, x + dx, y - 4, c("thatch", 5))
    save(name + "-winter", bank(pic, humps, w))


bracken("fern-small", 18, 14, [(((7, 12), (5, 5), (1, 8)), 2.6, 0), (((8, 12), (9, 1), (16, 8)), 4.0, 1)], [(1, 12, 2.6), (8, 17, 1.8)])
bracken("fern-medium", 26, 20, [(((10, 18), (8, 8), (2, 12)), 3.4, 0), (((11, 18), (18, 12), (24, 16)), 3.0, 0), (((11, 18), (11, 1), (21, 8)), 5.4, 1)],
        [(2, 17, 3.2), (13, 25, 2.2)])
bracken("fern-large", 36, 28, [(((14, 26), (8, 14), (2, 21)), 4.4, 0), (((16, 26), (26, 18), (34, 23)), 3.8, 0), (((15, 26), (12, 6), (5, 9)), 5.0, 1),
                               (((16, 26), (18, 0), (30, 11)), 7.0, 1)], [(3, 24, 4.2), (18, 35, 2.8)], [(21, 24, 1)])
bracken("fern-bank", 64, 38, [(((14, 34), (8, 22), (2, 28)), 5, 0), (((30, 34), (24, 14), (15, 14)), 6, 0), (((48, 35), (57, 24), (62, 31)), 5, 0),
                              (((16, 34), (18, 8), (29, 19)), 7.4, 1), (((33, 34), (36, 6), (50, 16)), 8.4, 1), (((46, 35), (42, 25), (33, 29)), 4.6, 1),
                              (((52, 35), (52, 21), (59, 21)), 4.4, 1)],
        [(4, 27, 4.4), (22, 46, 5.2), (42, 62, 3.6)], [(23, 31, -1), (41, 30, 1)])
bracken("fern-tall", 48, 38, [(((20, 35), (12, 18), (4, 24)), 5.4, 0), (((25, 35), (36, 24), (45, 30)), 4.8, 0), (((21, 35), (15, 6), (7, 11)), 6.0, 1),
                              (((23, 35), (24, -3), (39, 12)), 8.6, 1)], [(6, 32, 5.0), (26, 46, 3.4)], [(29, 32, 1), (15, 31, -1)])


def low_bush(name, w, h, dome, seed, canes=(), leaves=0, stems=11):
    """Twigs crossing in a dome, dark at its heart, their tips free of it all round, snow caught in
    loose loads on the upper side."""
    rng = random.Random(seed)
    n = noise(w, h, 3, seed)
    n2 = noise(w, h, 2, seed + 1)
    m, deep = np.zeros((h, w), bool), np.zeros((h, w))
    for cx, cy, rx, ry in dome:
        for y in range(h - 2):
            for x in range(w):
                d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 + 0.7 * (n[y, x] - 0.5)
                if d < 1:
                    m[y, x] = True
                    deep[y, x] = max(deep[y, x], 1 - d)
    pic = new(w, h)
    for y, x in zip(*np.nonzero(m)):
        if deep[y, x] > 0.22 and n2[y, x] > 0.42:
            pic[y, x] = c("paint", 0 if deep[y, x] > 0.55 and y > h * 0.45 else 1)
    mid = np.mean([d[0] for d in dome])
    for k in range(stems):                                 # stems fan out from a narrow foot, back ones first
        f = ((k * 5) % stems + 0.5) / stems * 2 - 1
        tx = mid + f * w * 0.47 + rng.uniform(-1.5, 1.5)
        ty = 1 + abs(f) ** 1.7 * h * 0.52 + rng.uniform(0, 3)
        q, tan, t = curve(((mid + f * w * 0.26 + rng.uniform(-1, 1), h - 2), (mid + f * w * 0.34, h * 0.5), (tx, ty)), 60)
        lit = 2 if k < stems // 3 else 3 if k % 3 else 4
        for (x, y), g in zip(q, t):
            dot(pic, int(x), int(y), c("paint", lit if g < 0.75 else 2))
        for i, side in ((22, 1), (32, -1), (42, 1)):       # side twigs
            a = np.arctan2(tan[i, 1], tan[i, 0]) + side * rng.uniform(0.5, 0.9)
            for j in range(1, rng.randint(3, 5)):
                dot(pic, int(q[i, 0] + j * np.cos(a)), int(q[i, 1] + j * np.sin(a)), c("paint", max(2, lit - 1)))
    for k in range(leaves):                                # leaves that would not fall
        x, y = int(w * (0.12 + 0.76 * h2(k, 1, seed))), int(h * (0.35 + 0.45 * h2(k, 2, seed)))
        if m[y, x]:
            dot(pic, x, y, c("roof", 3)), dot(pic, x + 1, y, c("roof", 2)), dot(pic, x, y - 1, c("amber", 1))
    for pts in canes:                                      # long canes over it, thorny
        q, tan, t = curve(pts, 90)
        for i, (x, y) in enumerate(q):
            dot(pic, int(x), int(y), c("paint", 3)), dot(pic, int(x), int(y) + 1, c("paint", 1))
            if i % 13 == 6:
                dot(pic, int(x) + 1, int(y) - 1, c("paint", 1))
    for k in range(w // 6):                                # the loads of snow
        x0 = int(w * (0.16 + 0.68 * (k + 0.5) / (w // 6)))
        col = np.nonzero(m[:, x0])[0]
        if not len(col):
            continue
        y0, r = col[0] + 2 + int(3 * h2(k, 3, seed)), 2 + int(2.2 * h2(k, 4, seed))
        for x in range(x0 - r, x0 + r + 1):
            up = 1 + int(1.6 * (1 - ((x - x0) / (r + 0.5)) ** 2))
            for j in range(up):
                dot(pic, x, y0 - j, SNOW[0])
            dot(pic, x, y0 + 1, SNOW[1] if abs(x - x0) < r else c("paint", 1))
    save(name + "-winter", bank(pic, [(int(mid - w * 0.36), int(mid + w * 0.32), 2.4)], seed))


low_bush("bush-small-a", 20, 18, [(7, 12, 6.2, 6.6), (13, 12, 6.2, 7.2)], 71)
low_bush("bush-small-b", 16, 16, [(8, 10.5, 6.4, 6.6)], 72, stems=9)
low_bush("bramble", 32, 24, [(8, 15.5, 7, 6.6), (17, 14.5, 8.6, 8.6), (25, 16.5, 6, 5.6)], 73, leaves=8, stems=15,
         canes=[((12, 16), (5, 4), (1, 20)), ((18, 14), (28, 1), (30, 21))])


def toadstools(name):
    """The ring in winter, from its green picture: the red gone brown and dull, a cap of snow on each
    that still stands, and some of them only a low mound."""
    pic = px.read_indexed(os.path.join(HERE, name + ".png")).copy()
    h, w = pic.shape
    seen, groups = np.zeros((h, w), bool), []
    for y0, x0 in zip(*np.nonzero(pic)):                   # each toadstool is one patch of pixels
        if seen[y0, x0]:
            continue
        todo, spots = [(y0, x0)], []
        seen[y0, x0] = True
        while todo:
            y, x = todo.pop()
            spots.append((y, x))
            for j in (-1, 0, 1):
                for i in (-1, 0, 1):
                    yy, xx = y + j, x + i
                    if 0 <= yy < h and 0 <= xx < w and pic[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        todo.append((yy, xx))
        groups.append(spots)
    out = new(w, h)
    big = [g for g in groups if len(g) > 14]
    for k, g in enumerate(big):
        ys, xs = [p[0] for p in g], [p[1] for p in g]
        x0, x1, y1 = min(xs), max(xs), max(ys)
        if k % 3 != 1:
            for y, x in g:
                r, s = px.RAMP_OF[pic[y, x]], px.STEP_OF[pic[y, x]]
                out[y, x] = c("wool", min(3, s)) if r in ("cloth", "fruit", "roof", "amber") else pic[y, x]
            for x in range(x0, x1 + 1):
                top = min(y for y, xx in g if xx == x) if x in xs else None
                if top is not None and top < min(ys) + 4:
                    dot(out, x, top + 1, SNOW[0]), dot(out, x, top + 2, SNOW[0] if x0 + 1 < x < x1 - 1 else SNOW[1])
        for x in range(x0 - 1, x1 + 2):                    # snow drifted against it, or over it
            t = (x - x0 + 1) / (x1 - x0 + 2)
            n = int(round((4 if k % 3 == 1 else 2) * (4 * t * (1 - t)) ** 0.6))
            for j in range(n):
                dot(out, x, y1 - j, SNOW[0] if j else SNOW[1])
    save(name + "-winter", out)


toadstools("toadstools-back")
toadstools("toadstools-front")

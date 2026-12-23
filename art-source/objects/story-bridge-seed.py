#!/usr/bin/env python3
"""story-bridge-seed: the King's bridge at the east end of Hearthwell (note 143 A1, note 144).

The last picture of ring 1: one great arch of the lost kingdom's rough stone (note 136 V6), a
deck of worn flags, two end pillars with lamp niches. Three states, 192 by 120, placed with
the top left at map pixel (1728, 962): the river is picture x 16 to 175, the deck rows 14 to
61 (map rows 61 to 63).

  story-bridge-broken   stumps at each bank with the first ring stones reaching out, fallen
                        stones in the river
  story-bridge-mended   the whole arch, one stone out of the north parapet at the crown
  story-bridge-whole    with Marl's stone in

Each has a `-winter` sibling with snow. The shape pass (story-bridge-shape-pass.py) follows
takes this draft, derives the states and writes the pictures. Run from art-source/:
    python3 objects/story-bridge-shape-pass.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
K = lambda n: I[("stone", n)]  # noqa: E731
WA = lambda n: I[("water", n)]  # noqa: E731
W, H = 192, 120
DECK_TOP, SOUTH = 14, 62
WATER = 108  # the arch springs from the water here
CX = 95.5
RX, RY, RING = 56.0, 27.0, 9.0
GAP = (89, 103)  # the crown stone: picture columns (map 1817 to 1830), rows 2 to 14, on the arch's crown


def hump(x):
    """How far the north parapet's top has dropped from the crown at column x."""
    u = (x - CX) / 96.0
    return int(round(3.2 * u * u))


def blocks(a, rng, x0, x1, y0, y1, widths=(11, 22), tones=(2, 2, 3, 3, 4), prev=()):
    """One course of rough blocks: a joint at each left edge and along the foot, a lit top."""
    x = x0 - int(rng.integers(0, 9))
    joints = []
    while x < x1:
        w = int(rng.integers(*widths))
        while any(abs(x + w - j) < 3 for j in prev):
            w += 2
        t = tones[int(rng.integers(len(tones)))]
        l, r = max(x, x0), min(x + w, x1)
        if r > l:
            a[y0:y1, l:r] = K(t)
            a[y0, l:r] = K(min(t + 1, 4))
            a[y1 - 1, l:r] = K(1)
            if x >= x0:
                a[y0:y1, x] = K(1)
                if y1 - y0 > 4:  # a knocked off corner
                    a[y0, min(x + 1, r - 1)] = K(t - 1)
            for _ in range((r - l) * (y1 - y0) // 22):
                yy, xx = int(rng.integers(y0 + 1, max(y0 + 2, y1 - 1))), int(rng.integers(l, r))
                if a[yy, xx] == K(t):
                    a[yy, xx] = K(t - 1) if rng.random() < 0.6 else K(min(t + 1, 4))
        x += w
        joints.append(x)
    return joints


def north_parapet(a, rng):
    j = []
    for x in range(W):
        top = 2 + hump(x)
        a[top : DECK_TOP, x] = K(3)
    # coping stones (rows top to top + 4), then one rough course
    x = 0
    while x < W:
        w = int(rng.integers(13, 23))
        t = int(rng.integers(3, 5))
        for c in range(x, min(x + w, W)):
            top = 2 + hump(c)
            a[top, c] = K(0)
            a[top + 1 : top + 3, c] = K(4)
            a[top + 3 : top + 5, c] = K(t - 1)
            a[top + 5, c] = K(1)
            if c == x:
                a[top + 1 : top + 5, c] = K(1)
        x += w
    x = 0
    while x < W:
        w = int(rng.integers(9, 18))
        t = int(rng.integers(2, 4))
        for c in range(x, min(x + w, W)):
            top = 8 + hump(c)
            a[top : DECK_TOP, c] = K(1) if c == x else K(t)
        x += w
    a[DECK_TOP - 1, :] = K(1)


def flag(a, rng, x, y0, w, y1, t):
    """One worn flag: a lit lip inside a dark joint, a few chips at odd places."""
    l, r = max(x, 0), min(x + w, W)
    if r - l < 1:
        return
    a[y0:y1, l:r] = K(t)
    a[y0, l:r] = K(2)
    if x >= 0:
        a[y0:y1, x] = K(2)
        a[y1 - 1, x] = K(1)
        a[y0, x] = K(1)
    if r - l > 5:
        lip = int(rng.integers(l + 1, l + 3))
        a[y0 + 1, lip : r - int(rng.integers(1, 5))] = K(4)
    for _ in range((r - l) * (y1 - y0) // 55):
        yy, xx = int(rng.integers(y0 + 2, y1 - 1)), int(rng.integers(l, max(l + 1, r - 3)))
        a[yy, xx : xx + int(rng.integers(1, 4))] = K(t - 1) if rng.random() < 0.65 else K(min(t + 1, 4))


def deck(a, rng):
    """Worn flags in four uneven courses, some stones small, some split in two."""
    a[DECK_TOP:SOUTH] = K(3)
    rows = [DECK_TOP, 24, 39, 49, SOUTH]
    for n, (y0, y1) in enumerate(zip(rows, rows[1:])):
        x = -int(rng.integers(0, 14))
        while x < W:
            w = int(rng.choice((8, 11, 14, 19, 24, 31)))
            t = 4 if (n in (1, 2) and rng.random() < 0.5) else 3
            if y1 - y0 > 11 and w < 20 and rng.random() < 0.45:
                mid = y0 + int(rng.integers(6, y1 - y0 - 4))
                flag(a, rng, x, y0, w, mid, t)
                flag(a, rng, x, mid, w, y1, 3)
            else:
                flag(a, rng, x, y0 + int(rng.random() < 0.2), w, y1, t)
            x += w
    a[DECK_TOP] = K(1)
    a[DECK_TOP + 1] = np.where(a[DECK_TOP + 1] == K(3), K(2), a[DECK_TOP + 1])


# Where the flags give out on each bank, a course at a time: whole or half flags, the steps
# between courses shallow.
END_W = [(14, 4), (24, 6), (32, 4), (39, 7), (49, 5), (56, 4)]
END_E = [(14, 5), (24, 3), (31, 5), (39, 4), (49, 7), (56, 5)]


def ends(a):
    """A laid edge on each bank: a mortar joint and no dark outline, so it reads as mended."""
    for y in range(DECK_TOP, SOUTH):
        for table, west in ((END_W, True), (END_E, False)):
            e = [v for y0, v in table if y0 <= y][-1]
            step = any(y == y0 for y0, _ in table[1:])
            cols = range(e) if west else range(W - e, W)
            a[y, list(cols)] = 0
            edge, inner = (e, e + 1) if west else (W - e - 1, W - e - 2)
            a[y, edge] = K(2)
            a[y, inner] = K(4) if west else K(3)
            if step:  # the joint between two courses runs out to the edge
                a[y, edge : edge + (5 if west else 1)] = K(2)
                if not west:
                    a[y, edge - 4 : edge + 1] = K(2)


def south_face(a, rng):
    """The south parapet, a string course, the spandrel walls down to the water."""
    a[SOUTH : WATER] = K(2)
    j = []
    x = 0
    while x < W:  # coping
        w = int(rng.integers(13, 23))
        t = int(rng.integers(3, 5))
        r = min(x + w, W)
        a[SOUTH, x:r] = K(0)
        a[SOUTH + 1 : SOUTH + 3, x:r] = K(4)
        a[SOUTH + 3 : SOUTH + 5, x:r] = K(t - 1)
        a[SOUTH + 1 : SOUTH + 5, x] = K(1)
        a[SOUTH + 5, x:r] = K(0)
        x += w
    j = blocks(a, rng, 0, W, SOUTH + 6, SOUTH + 12, widths=(10, 19))
    # the string course the deck rests on
    a[74] = K(4)
    a[75] = K(3)
    a[76] = K(0)
    for y0, y1, t in ((77, 85, (2, 3, 3, 4)), (85, 92, (2, 2, 3, 3)), (92, 100, (2, 2, 3, 4)),
                      (100, WATER, (1, 2, 2, 3))):
        j = blocks(a, rng, 0, W, y0, y1, tones=t, prev=j)


def arch(a, rng):
    """The one arch: water and shade under it, a soffit, thirteen rough ring stones."""
    yy, xx = np.mgrid[0:H, 0:W]
    dx, dy = xx - CX, WATER - yy
    inner = ((dx / RX) ** 2 + (dy / RY) ** 2 <= 1) & (yy < WATER)
    a[inner] = WA(0)
    soffit = inner & ~(((dx / (RX - 4)) ** 2 + ((dy) / (RY - 6)) ** 2 <= 1))
    a[soffit] = K(1)
    a[soffit & ((xx + yy) % 2 == 0) & ~(((dx / (RX - 2)) ** 2 + (dy / (RY - 3)) ** 2) > 1)] = K(0)
    for y, x0, n in ((97, 62, 9), (100, 108, 14), (102, 74, 16), (104, 97, 8), (105, 56, 10), (106, 122, 9)):
        a[y, x0 : x0 + n] = np.where(a[y, x0 : x0 + n] == WA(0), WA(1), a[y, x0 : x0 + n])
    # ring stones: thirteen wedges, the crown one larger and proud
    count = 13
    edges = np.linspace(0, np.pi, count + 1)
    edges[6] -= 0.02
    edges[7] += 0.02
    tones = (3, 4, 3, 2, 4, 3, 4, 3, 4, 2, 3, 4, 3)
    out = (2, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 1)  # rough: some stand proud
    ang = np.arctan2(dy / (RY + 4), dx / (RX + 4))
    stone = np.full((H, W), -1)
    for i in range(count):
        proud = out[i] + (2 if i == 6 else 0)
        ox, oy = RX + RING + proud, RY + RING + proud
        cell = (~inner) & ((dx / ox) ** 2 + (dy / oy) ** 2 <= 1) & (yy < WATER) & (ang >= edges[i]) & (ang < edges[i + 1])
        stone[cell] = i
    ring = stone >= 0
    for i in range(count):
        cell = stone == i
        t = tones[i]
        a[cell] = K(t)
        a[cell & ~np.roll(cell, 1, 0)] = K(min(t + 1, 4))
        ys, xs = np.nonzero(cell)
        for k in rng.choice(len(ys), size=min(len(ys), 4), replace=False):
            a[ys[k], xs[k]] = K(t - 1)
    other = np.roll(stone, 1, 1)
    a[ring & (other >= 0) & (other != stone)] = K(1)  # radial joints
    # one unbroken stepped line over the ring, and one under it
    outer = ring | inner
    a[ring & ~(np.roll(outer, 1, 0) & np.roll(outer, 1, 1) & np.roll(outer, -1, 1))] = K(0)
    a[inner & ~(np.roll(inner, 1, 0) & np.roll(inner, 1, 1) & np.roll(inner, -1, 1))] = K(0)


def pillars(a):
    """The end pillars: they rise over both parapets, a lamp niche in the north ones."""
    for x0 in (1, W - 17):
        for top, foot, niche in ((0, 24, True), (54, WATER, False)):
            x1 = x0 + 16
            a[top + 3 : foot, x0:x1] = K(3)
            a[top + 3 : foot, x0 + 1 : x0 + 4] = K(4)
            a[top + 3 : foot, x1 - 5 : x1 - 1] = K(2)
            a[top + 3 : foot, x0] = K(1)
            a[top + 3 : foot, x1 - 1] = K(0)
            for y in range(top + 12, foot, 9):
                a[y, x0:x1] = K(1)
                a[y + 1, x0 + 1 : x1 - 1] = K(4)
            # the cap: a flat stone and a low point
            a[top + 2 : top + 6, x0 - 1 : x1 + 1] = K(3)
            a[top + 2, x0 - 1 : x1 + 1] = K(4)
            a[top + 5, x0 - 1 : x1 + 1] = K(1)
            a[top + 6, x0:x1] = K(0)
            a[top, x0 + 5 : x1 - 5] = K(4)
            a[top + 1, x0 + 2 : x1 - 2] = K(4)
            if niche:
                a[top + 9 : top + 19, x0 + 5 : x0 + 11] = K(0)
                a[top + 8, x0 + 6 : x0 + 10] = K(0)
                a[top + 19, x0 + 4 : x0 + 12] = K(4)
                a[top + 14 : top + 19, x0 + 7 : x0 + 9] = K(1)
            a[foot - 1, x0:x1] = K(0)


def waterline(a, rng, x0, x1):
    """Where stone meets water: a wet dark course, a broken bright line, a short shadow."""
    for x in range(x0, x1):
        a[WATER - 1, x] = K(0)
        a[WATER, x] = WA(3) if rng.random() < 0.55 else WA(1)
        deep = 4 + (1 if (x // 7) % 2 else 0) + int(rng.integers(0, 2))
        for y in range(WATER + 1, WATER + deep):
            if y < WATER + deep - 1 or (x + y) % 2:
                a[y, x] = WA(0)


def banks(a, rng):
    """Grass and weed over the feet of the end walls, and leaf in the old joints."""
    for x in list(range(0, 18)) + list(range(W - 18, W)):
        d = min(x, W - 1 - x)
        h = max(1, 9 - d // 2 + int(rng.integers(-2, 3)))
        for k in range(h):
            y = WATER + 3 - k
            a[y, x] = I[("leaf", 1)] if k < 2 else I[("leaf", 2)] if rng.random() < 0.65 else I[("leaf", 3)]
        a[WATER + 4 : WATER + 6, x] = np.where(rng.random(2) < 0.4, WA(0), 0) if d > 8 else 0
    for x, y, n in ((19, 88, 14), (24, 80, 7), (168, 92, 16), (160, 101, 9), (15, 100, 12), (176, 70, 8), (6, 34, 5)):
        for _ in range(n * 2):
            px_, py = x + int(rng.integers(-3, 4)), y + int(rng.integers(-4, 6))
            if 0 <= px_ < W and a[py, px_]:
                a[py, px_] = I[("leaf", int(rng.integers(1, 4)))]


def whole():
    rng = np.random.default_rng(144)
    a = np.zeros((H, W), np.uint8)
    north_parapet(a, rng)
    deck(a, rng)
    south_face(a, rng)
    arch(a, rng)
    ends(a)
    pillars(a)
    waterline(a, rng, 0, W)
    a[WATER : WATER + 6, 40:152] = np.where(a[WATER : WATER + 6, 40:152] == WA(3), WA(1), a[WATER : WATER + 6, 40:152])
    banks(a, rng)
    return a


def mended(a):
    """One stone out of the north parapet: an empty socket with a rubble bed."""
    a = a.copy()
    g0, g1 = GAP
    a[0:8, g0:g1] = 0
    a[8:DECK_TOP, g0:g1] = K(1)
    a[8, g0:g1] = K(0)
    for dx, y, t in ((2, 10, 3), (3, 10, 2), (7, 11, 2), (8, 9, 3), (11, 11, 3), (5, 12, 2), (10, 12, 2), (1, 12, 3)):
        a[y, g0 + dx] = K(t)
        a[y + 1, g0 + dx] = K(0)
    a[2:DECK_TOP, g0 - 1] = K(0)
    a[2:DECK_TOP, g1] = K(0)
    a[3:DECK_TOP, g1 + 1] = K(4)
    return a


# The ragged ends of the stumps, by row: the last column standing on the west, the first on
# the east. The face keeps the first ring stones, reaching out over the water.
WEST = [(0, 46), (9, 50), (14, 41), (22, 37), (27, 45), (36, 40), (43, 33), (50, 39), (57, 47), (62, 50),
        (74, 54), (80, 57), (86, 52), (92, 47), (96, 44), (108, 44)]
EAST = [(0, 143), (9, 148), (14, 152), (22, 147), (30, 155), (38, 150), (46, 157), (55, 150), (62, 143),
        (74, 138), (80, 135), (86, 139), (92, 145), (96, 148), (108, 148)]


def edge(table, y):
    for (y0, v0), (y1, v1) in zip(table, table[1:]):
        if y0 <= y < y1:
            return v0 if y - y0 < (y1 - y0 + 1) // 2 else v1
    return table[-1][1]


FALLEN = [  # (x, y, rows): each a tipped block, drawn top face then side
    (58, 70, ["..kkkkkk......", ".k4444443kk...", "k444444333 3k", "k3333333331 1k", ".k222222221 1k", "..kkkk11111kk.", "......kkkkk..."]),
    (84, 90, ["....kkkkk...", "..kk44444k..", ".k4444443 3k", "k33333333 22k", "k222233322 1k", ".kkk222211kk", "....kkkkkk.."]),
    (116, 62, [".kkkkkkk..", "k4444444k.", "k43333333k", "k33333222k", "k22222221k", ".kkkkkkkk."]),
    (126, 95, ["..kkkk..", ".k4443k.", "k433332k", "k222211k", ".kkkkkk."]),
    (68, 101, [".kkkkk.", "k44433k", "k32221k", ".kkkkk."]),
    (101, 76, [".kkkk.", "k4432k", ".kkkk."]),
    (104, 108, ["..kkkkkkk.", ".k4444333k", "k333322221k", "kkkkkkkkkk."]),
]


def broken(a):
    rng = np.random.default_rng(61)
    out = a.copy()
    for y in range(H):
        l, r = edge(WEST, y), edge(EAST, y)
        out[y, l + 1 : r] = 0
    # the first ring stones hold on and reach out past the walls, along the arch's own curve
    yy, xx = np.mgrid[0:H, 0:W]
    d = ((xx - CX) / (RX + RING + 1)) ** 2 + ((WATER - yy) / (RY + RING + 1)) ** 2
    ring = (d <= 1) & (((xx - CX) / RX) ** 2 + ((WATER - yy) / RY) ** 2 > 1) & (yy < WATER)
    reach = ring & ((xx <= 62) | (xx >= 130)) & (a > 0)
    out[reach] = a[reach]
    # the broken section: rubble core behind each snapped edge
    for y in range(2, WATER):
        for x, step in ((edge(WEST, y), -1), (edge(EAST, y), 1)):
            if not out[y, x] or reach[y, x]:
                continue
            for k in range(1, 4):
                c = x + step * k
                if out[y, c] and rng.random() < 0.95 - 0.25 * k:
                    out[y, c] = K(1) if rng.random() < 0.7 else I[("dirt", 1)]
    # one unbroken stepped line along every broken edge
    gone = (out == 0) & (a > 0)
    near = np.roll(gone, 1, 0) | np.roll(gone, -1, 0) | np.roll(gone, 1, 1) | np.roll(gone, -1, 1)
    out[(out > 0) & near & (yy < WATER) & (xx > 20) & (xx < W - 20)] = K(0)
    return out


if __name__ == "__main__":
    print("the draft is composed by story-bridge-shape-pass.py, which writes the pictures")

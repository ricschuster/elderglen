#!/usr/bin/env python3
"""wildcliff-seed: the structure pass of the wild maps' cliff pieces (note 147, package A1).

Writes the four indexed source sheets faces.png, faces-grey.png, tiles.png, tiles-grey.png with
their -winter siblings, and wildcliff.json (each piece's box in its sheet). The rock is the farm
cliff's (objects/cliff-*.png): the same strata, the same rows at the seams, its own grass lip.
Every column's left and right pixel columns hold the strata at fixed rows, so pieces of one height
join in any order, and the short ones also join the farm's own pieces.

Rock is drawn in tones 0 to 4 (crack, dark bed, light bed, lit edge, sparkle), which `BROWN` and
`GREY` turn into palette entries. FROZEN: after the hand pass the PNGs are the source.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = True
I = px.INDEX_OF
STONE = [I[("stone", i)] for i in range(5)]
SLATE = [I[("shoal", i)] for i in range(5)]
MEADOW = [I[("meadow", i)] for i in range(8)]
LAWN = [I[("lawn", i)] for i in range(8)]  # the snow of the ground
LEAF = [I[("leaf", i)] for i in range(7)]
BROWN = STONE
GREY = [STONE[0], STONE[2], STONE[3], STONE[4], STONE[4]]


class Pic:
    """A picture in three layers: rock tones (-1 empty), plants and grass as palette entries
    (0 none), and `up`, the pixels that face the sky and carry snow."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.t = np.full((h, w), -1, int)
        self.o = np.zeros((h, w), int)
        self.up = np.zeros((h, w), bool)

    def put(self, x, y, tone):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.t[y, x] = tone

    def over(self, x, y, entry):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.o[y, x] = entry

    fixed = None  # finished entries (spring, winter) for a picture with two ramps

    def out(self, ramp, winter):
        if self.fixed:
            return self.fixed[winter]
        lut = np.array([0] + list(ramp))
        a = lut[self.t + 1]
        a = np.where(self.o > 0, self.o, a)
        if winter:
            snow = self.up & ((self.t >= 0) & ~np.isin(self.o, LEAF) | (self.t < 0) & (self.o > 0))
            for y, x in zip(*np.nonzero(snow)):
                below = y + 1 < self.h and self.up[y + 1, x]
                a[y, x] = MEADOW[6] if below else MEADOW[1]
        return a.astype(np.uint8)


def farm(n):
    return px.read_indexed(os.path.join(HERE, "..", "objects", f"cliff-{n}.png"))


# Strata: (first row, last row, bed tone). Between two beds lies a crack row.
SHORT = [(12, 15, 2), (17, 28, 1), (30, 36, 2), (38, 51, 1)]
TALL = [(12, 15, 2), (17, 27, 1), (29, 36, 2), (38, 43, 1),
        (51, 62, 2), (64, 83, 1)]
LEDGE = 44  # the tall face's shelf: rows 44 to 50


def curve(points, w):
    pts = sorted([(0, 0), (w - 1, 0)] + list(points))
    return np.rint(np.interp(range(w), [p[0] for p in pts], [p[1] for p in pts])).astype(int)


def beds(p, strata, wobble, joints, facets, gaps, rnd):
    """The beds with their cracks. wobble: {bed: [(x, dy)]} moves the crack over that bed;
    joints: (bed, x, lean, share) upright cracks from the bed's top (a negative share: from its
    foot); facets: (bed, polygon, tone) flat planes; gaps: {bed: (x0, x1)} where the crack over
    that bed closes, so the beds never box in a block."""
    w = p.w
    tops = []
    for i, (a, _, _) in enumerate(strata):
        tops.append(a + curve(wobble.get(i, []), w))
    tops.append(np.full(w, p.h))
    for i, (_, last, tone) in enumerate(strata):
        end = tops[i + 1] - 1 if i + 1 < len(strata) else tops[i + 1]
        if len(strata) > 4 and i == 3:
            end = np.full(w, LEDGE)
        for x in range(w):
            for y in range(tops[i][x], end[x]):
                p.put(x, y, tone)
            if i and not (len(strata) > 4 and i == 4):
                g0, g1 = gaps.get(i, (99, 99))
                shut = g0 <= x <= g1
                p.put(x, tops[i][x] - 1, 1 if shut else 0)
                p.put(x, tops[i][x], tone if shut else 2)
    ends = [tops[i + 1] - 1 for i in range(len(strata))]
    for bed, poly, tone in facets:
        fill(p, poly, tone, tops[bed], ends[bed])
    for bed, x, lean, share in joints:
        top, bot = tops[bed][x], ends[bed][x]
        n = bot - top
        run = int(round(abs(share) * n))
        for k in range(run + 1):
            y = top + k if share > 0 else bot - k
            xx = x + int(round(lean * k / max(1, n)))
            if y >= p.h or not 1 < xx < w - 2:
                continue
            p.put(xx, y, 0 if k < run or strata[bed][2] == 1 else 1)
            if k < run * 0.6 and p.t[y, xx + 1] > 0:
                p.put(xx + 1, y, strata[bed][2] + 1)
    # The light catches the upper edge of the light beds, in runs.
    for i, (_, _, tone) in enumerate(strata):
        if tone != 2 or i == 0:
            continue
        x = 0
        while x < w:
            run = 2 + int(rnd.integers(0, 6))
            if rnd.random() < 0.55:
                for k in range(x, min(w, x + run)):
                    if p.t[tops[i][k], k] >= 2 and 0 < k < w - 1:
                        p.put(k, tops[i][k], 3)
                for k in range(x + 1, min(w, x + run)):
                    p.up[tops[i][k], k] = True
            x += run + 1
    return tops, ends


def fill(p, poly, tone, top, end):
    n = len(poly)
    ys = [y for _, y in poly]
    half = min(ys) + (max(ys) - min(ys)) * 0.45
    for y in range(p.h):
        first = True
        for x in range(p.w):
            inside = False
            for k in range(n):
                (x0, y0), (x1, y1) = poly[k], poly[(k + 1) % n]
                if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                    inside = not inside
            if inside and top[x] < y < end[x]:
                p.put(x, y, 3 if tone == 2 and first and y < half and y % 5 else tone)
                first = False


def grass_lip(p, src, at=0):
    """The farm cliff's own lip: every meadow pixel of its rows 0 to 12."""
    a = src[:13]
    for y in range(13):
        for x in range(a.shape[1]):
            if a[y, x] in MEADOW:
                p.over(at + x, y, a[y, x])


def stone_lip(p, top, rim, joints):
    """The bare cliff's lip: broken slabs seen from above, a lit top, a chipped lower rim with its
    shadow. `top` and `rim` are the steps of the two edges, `joints` where a slab has split."""
    t, r = curve(top, p.w), curve(rim, p.w)
    for x in range(p.w):
        y0, y1 = 3 + t[x], 10 + r[x]
        for y in range(y0, y1 + 1):
            p.put(x, y, 3 if y < y1 - 2 else 2)
            p.up[y, x] = y < y1 - 2
        p.put(x, y0, 2)
        p.put(x, y1 + 1, 0)
        for y in range(y1 + 2, 13):
            p.put(x, y, 1)
    for g in joints:
        for y in range(3 + t[g], 11 + r[g]):
            p.put(g + (y > 7), y, 0 if y > 5 else 1)


TUFT_TOP = [1, 0, 2, 1, 1, 0, 2, 2, 0, 1, 2, 0, 1, 1, 2, 1]
TUFT_LOW = [5, 6, 6, 5, 5, 7, 8, 8, 6, 5, 6, 7, 7, 6, 5, 5]


def ledge(p, gaps, grey, rnd, sway):
    """The tall face's shelf: grass over a lit rim; between the `gaps` (x0, x1) it is gone and
    the rock runs through. `sway` moves it up and down inside the piece."""
    n = p.w
    dy = curve(sway, n)
    gone = {x for g0, g1 in gaps for x in range(g0, g1 + 1)}
    for x in range(n):
        y0 = LEDGE + dy[x]
        if x in gone:
            for y in range(LEDGE - 4, LEDGE + 9):
                p.put(x, y, 2 if y > LEDGE - 3 + (x * 5 % 7) // 2 + abs(x - 17) // 3 else 1)
            continue
        for y in range(LEDGE - 3, y0):
            p.put(x, y, 1)
        for y in range(y0 + 7, LEDGE + 9):
            p.put(x, y, 2)
        for k, t in enumerate((0, 1, 2, 3, 3, 3, 2, 0)):
            p.put(x, y0 - 1 + k, t)
            p.up[y0 - 1 + k, x] = 1 < k < 6
        k = x % 16
        if grey:
            if TUFT_LOW[k] > 6:
                p.put(x, y0 + 5, 0), p.put(x, y0 + 6, 1)
            continue
        a, b = y0 - 1 + TUFT_TOP[k], y0 + TUFT_LOW[k]
        for y in range(a, b + 1):
            s = 6 if y == a else 5 if y < a + 2 else 4 if y < b - 1 else 1 if y == b - 1 else 0
            p.over(x, y, MEADOW[s])
    for g0, g1 in gaps:  # the broken ends of the shelf
        for y in range(LEDGE - 2, LEDGE + 8):
            lean = (y - LEDGE) // 4
            p.put(g0 + lean, y, 0 if y > LEDGE else 1)
            p.put(g0 + lean + 1, y, 3)
            p.put(g1 - lean, y, 0 if y > LEDGE + 2 else 1)
            for q in (g0 + lean, g0 + lean + 1, g1 - lean):
                p.over(q, y, 0)


SWAY = [[(4, 0), (6, -2), (11, -2)], [(6, 0), (8, 2), (12, 1)], [(3, 0), (5, 1), (9, -1)],
        [(8, 0), (10, -2), (13, -1)]]


def nicks(p, rows, rnd, n):
    """A few short chips on the big planes, two pixels, never on a seam."""
    for _ in range(n):
        x, y = int(rnd.integers(2, p.w - 4)), int(rnd.integers(*rows))
        t = p.t[y, x]
        if t in (1, 2) and p.t[y, x + 1] == t and p.t[y - 1, x] == t:
            p.put(x, y, t - 1)
            p.put(x + 1, y, t - 1)
            if p.t[y + 1, x + 1] == t:
                p.put(x + 1, y + 1, t + 1)


def foot_tufts(p, xs):
    for x, tall in xs:
        for k in range(tall):
            p.over(x, p.h - 1 - k, MEADOW[2 if k < tall - 1 else 4])


def boulder(p, cx, base, rx, ry):
    """A fallen rock at the foot: lit from the upper left, a dark rim."""
    for y in range(base - 2 * ry, base + 1):
        for x in range(cx - rx - 1, cx + rx + 2):
            u, v = (x - cx) / (rx + 0.3), (y - (base - ry)) / (ry + 0.3)
            d = abs(u) ** 2.4 + abs(v) ** 2.4
            if d > 1:
                continue
            edge = d > 0.62
            s = -u * 0.7 - v
            tone = 3 if s > 0.35 else 2 if s > -0.35 else 1
            if edge and s < 0.25:
                tone = 0
            p.put(x, y, tone)
            p.over(x, y, 0) if 0 <= x < p.w and 0 <= y < p.h else None
            if s > 0.6 and 0 <= x < p.w and 0 <= y < p.h:
                p.up[y, x] = True


def shift(items, dy):
    return [(b + 0, poly, t) for b, poly, t in items] if not dy else [
        (b, [(x, y + dy) for x, y in poly], t) for b, poly, t in items]


# --- the plain columns: wobble, joints, facets, per height -------------------------------
S = {
    "a": dict(w={1: [(5, 0), (6, 2), (11, 2), (12, 0)], 2: [(3, 0), (5, -3), (10, -3), (13, 0)],
                 3: [(6, 0), (8, 3), (13, 3)]},
              j=[(2, 10, 1, 0.6)], gap={1: (6, 9), 3: (2, 5)},
              f=[(1, [(1, 27), (5, 20), (10, 21), (8, 27)], 2),
                 (3, [(3, 52), (6, 44), (12, 43), (13, 48), (9, 52)], 2)]),
    "b": dict(w={1: [(8, 0), (10, -1), (13, -1)], 2: [(4, 0), (5, 2), (11, 3), (12, 0)],
                 3: [(4, 0), (5, -2), (9, -2), (11, 1)]},
              j=[(1, 6, 2, 0.55)], gap={2: (6, 10), 3: (11, 13)},
              f=[(3, [(7, 47), (9, 40), (13, 40), (14, 45), (11, 49)], 2)]),
    "c": dict(w={1: [(3, 0), (4, 2), (12, 1)], 2: [(7, 0), (8, -4), (12, -3), (14, 0)],
                 3: [(2, 0), (4, 4), (9, 3), (11, 0)]},
              j=[(3, 11, -3, 0.6)], gap={1: (9, 13), 2: (1, 5)},
              f=[(1, [(2, 23), (7, 18), (12, 19), (9, 24)], 2),
                 (2, [(8, 37), (11, 29), (14, 30), (13, 37)], 1)]),
    "d": dict(w={1: [(7, 0), (8, 3), (13, 2)], 2: [(2, 0), (3, 2), (6, 2), (8, -1), (13, -1)],
                 3: [(7, 0), (9, -3), (13, -2)]},
              j=[(2, 5, -1, -0.7)], gap={2: (9, 12), 3: (3, 6)},
              f=[(1, [(7, 28), (12, 19), (14, 23), (12, 28)], 2),
                 (3, [(1, 46), (5, 41), (8, 44), (5, 50), (2, 50)], 2)]),
}
T = {
    "a": dict(w={**S["a"]["w"], 4: [(6, 2), (11, 1)], 5: [(4, 0), (6, 5), (12, 4), (13, 0)]},
              j=[(4, 5, 1, 0.6)], f=S["a"]["f"][:1] + [
                  (5, [(1, 84), (3, 76), (7, 75), (9, 79), (7, 84)], 2)],
              gap={**S["a"]["gap"], 5: (7, 10)}, g=[]),
    "b": dict(w={**S["b"]["w"], 4: [(4, -1), (10, 1)], 5: [(3, 0), (4, -4), (10, -3), (12, 0)]},
              j=[(1, 6, 2, 0.55), (5, 11, -3, 0.45)], f=[
                  (4, [(1, 63), (1, 57), (9, 63)], 1),
                  (5, [(3, 76), (5, 63), (10, 63), (8, 78)], 2)],
              gap={**S["b"]["gap"], 5: (1, 2)}, g=[]),
    "c": dict(w={**S["c"]["w"], 4: [(8, 2)], 5: [(6, 0), (8, 3), (13, 2)]},
              j=[(5, 4, 2, 0.5)], f=S["c"]["f"][:1] + [
                  (4, [(3, 64), (11, 53), (14, 53), (9, 64)], 1)],
              gap={**S["c"]["gap"], 5: (2, 5)}, g=[]),
    "d": dict(w={**S["d"]["w"], 4: [(5, -1), (9, 1)], 5: [(2, 0), (4, 3), (8, 2), (10, -3), (13, -2)]},
              j=[(2, 5, -1, -0.7), (4, 9, -1, -0.6)], f=S["d"]["f"][:1] + [
                  (5, [(5, 80), (9, 67), (13, 66), (14, 74), (10, 80)], 2)],
              gap={**S["d"]["gap"], 5: (11, 13)}, g=[]),
}
LIPS = ["a", "b", "c", "d", "foot"]
# The bare lip per piece: the steps of the top edge and of the broken lower rim, and its joints.
STONE_LIPS = {
    "a": ([(3, 0), (4, 2), (9, 2), (10, 0)], [(6, 0), (7, 2), (12, 2), (13, 0)], [4]),
    "b": ([(8, 0), (9, -2), (13, -2)], [(2, 0), (3, -2), (8, -1), (9, 1)], []),
    "c": ([(5, 0), (6, -1), (10, -1), (11, 2), (14, 2)], [(4, 0), (5, 3), (10, 2), (11, -1)], [11]),
    "d": ([(2, 0), (3, 1), (7, 1), (8, -1)], [(8, 0), (9, -3), (13, -2)], [8]),
}


def face(height, spec, lip, grey, seed, w=16, lipx=None):
    """One face column (or a wide one): beds, ledge, lip."""
    rnd = np.random.default_rng(seed)
    strata = SHORT if height == "short" else TALL
    p = Pic(w, 52 if height == "short" else 84)
    beds(p, strata, spec["w"], spec["j"], spec["f"], spec["gap"], rnd)
    if height == "tall":
        ledge(p, spec["g"], grey, rnd, spec.get("sway", SWAY[seed % 4]))
    nicks(p, (18, 27), rnd, 2)
    nicks(p, (40, 49) if height == "short" else (62, 80), rnd, 3)
    for x in range(1, w - 1):
        if rnd.random() < 0.45:
            p.put(x, p.h - 1, 0)
    if not grey:
        for x in range(w):
            if rnd.random() < 0.3:
                foot_tufts(p, [(x, 1 + int(rnd.random() < 0.35))])
    if grey:
        stone_lip(p, *(STONE_LIPS[lip] if isinstance(lip, str) else lip))
    else:
        for k, n in enumerate([lip] if isinstance(lip, str) else lip):
            grass_lip(p, farm(n), 16 * k)
    return p


def buttress(p, top):
    """A broad rib of rock standing out of the face from the lip to the foot: narrow under the lip,
    wide at the foot, a lit left plane, a shaded right one and a broken ridge between them."""
    # (share of the height, left edge, ridge, right edge)
    line = [(0, 12, 16, 19), (.14, 11, 17, 20), (.2, 9, 16, 21), (.38, 9, 14, 20), (.42, 8, 15, 22),
            (.6, 7, 17, 22), (.66, 5, 16, 24), (.85, 5, 14, 24), (.9, 3, 15, 26), (1, 3, 16, 27)]
    ks = [q[0] for q in line]
    for y in range(top, p.h):
        k = (y - top) / (p.h - 1 - top)
        a, mid, b = (int(round(np.interp(k, ks, [q[i] for q in line]))) for i in (1, 2, 3))
        for x in range(a, b + 1):
            tone = 3 if x == a + 1 or x == a + 2 and k > 0.2 and (y // 6) % 3 else 2 if x < mid else 1
            if x == a:
                tone = 0 if (y // 5) % 4 else 1
            if x == b:
                tone = 0
            p.put(x, y, tone)
            p.over(x, y, 0)
            p.up[y, x] = False
    h = p.h - top
    for y0, xa, n, d in ((.2, 10, 4, 1), (.42, 15, 6, -1), (.66, 7, 8, 1), (.86, 17, 6, 1)):
        y0 = int(top + y0 * h)
        for k in range(n):
            y = y0 + (k // 2) * d
            p.put(xa + k, y, 0)
            if p.t[y + 1, xa + k] in (2, 3):
                p.put(xa + k, y + 1, 3)


WIDE = {
    "wide-a": dict(w={1: [(5, 2), (7, 2), (25, -1)], 2: [(3, 0), (5, -3), (9, -3), (24, 2), (29, 2)],
                      3: [(6, 2), (24, 3), (28, 0)]},
                   j=[(3, 5, 1, 0.5)], gap={1: (24, 28), 2: (1, 3), 3: (3, 6)}, f=[]),
    "wide-b": dict(w={1: [(6, 0), (8, 3), (15, 4), (22, 2), (24, 0)],
                      2: [(8, 0), (10, 4), (20, 3), (22, -2), (28, -2)],
                      3: [(5, 0), (7, -3), (15, -2), (17, 3), (26, 4), (28, 0)]},
                   j=[(2, 21, -2, 0.8), (3, 16, -4, 0.6)], gap={1: (16, 21), 2: (3, 7), 3: (8, 13)},
                   f=[(1, [(3, 28), (7, 20), (15, 21), (18, 24), (9, 29)], 2),
                      (3, [(16, 52), (18, 44), (25, 43), (28, 48), (22, 52)], 2)]),
}


def wide(height, n, grey, seed):
    spec = dict(WIDE[n])
    if height == "tall":
        spec["w"] = {**spec["w"], 3: [(8, 1), (20, 2)], 4: [(12, 2), (24, -1)],
                     5: [(4, 0), (7, 4), (13, 5), (17, -2), (27, -3), (29, 0)]}
        spec["j"] = [j for j in spec["j"] if j[0] < 3] + [(5, 15, -4, 0.5)]
        spec["gap"] = {**spec["gap"], 5: (18, 25)}
        spec["f"] = [f for f in spec["f"] if f[0] < 3] + [
            (5, [(16, 82), (19, 66), (27, 64), (29, 72), (23, 80)], 2),
            (4, [(1, 64), (9, 54), (13, 54), (8, 64)], 1)]
        spec["g"] = [(9, 23)] if n == "wide-a" else [(12, 24)]
        spec["sway"] = [(4, 0), (7, 2), (26, -2)]
    lips = ("c", "a") if n == "wide-a" else ("foot", "b")
    if grey:
        lips = {"wide-a": ([(6, 0), (8, 2), (12, 2), (14, -2), (22, -1), (24, 1)],
                           [(4, 0), (6, 3), (13, 2), (15, -1), (23, 0), (25, 3), (28, 2)], [14]),
                "wide-b": ([(4, 0), (5, -2), (17, -1), (19, 2), (26, 2)],
                           [(9, 0), (11, -3), (18, -2), (20, 2), (28, 1)], [19])}[n]
    p = face(height, spec, lips, grey, seed, w=32)
    if n == "wide-a":
        buttress(p, 13)
    return p


def ivy(p, x, y0, n):
    """One hanging strand: lit leaves on its left, dark ones on its right, thin at the tip."""
    for k in range(n):
        c = x + (0, 0, 1, 1, 0, -1, -1)[k % 7]
        y = y0 + k
        thin = k > n * 0.7
        if k % 4 != 3 and not thin:
            p.over(c - 1, y, LEAF[4 if k % 4 == 0 else 3])
        p.over(c, y, LEAF[3 if k % 3 else 4])
        if k % 4 != 1:
            p.over(c + 1, y, LEAF[1 if k % 2 else 2])


def cushion(p, x, y, rows=((1, 4), (0, 6), (0, 7), (2, 5))):
    """A small moss cushion sitting on an edge."""
    for k, (a, b) in enumerate(rows):
        for q in range(a, b):
            p.over(x + q, y + k, LEAF[4 if k == 0 or k == 1 and q < 3 else 1 if k == 3 or q == b - 1 else 3])


def variants(height, grey):
    out = {}
    table = S if height == "short" else T
    for i, n in enumerate("abcd"):
        out[n] = face(height, table[n], n, grey, 10 + i)
    h = out["a"].h
    # The foot: fallen rock and grass.
    p = face(height, table["c"], "foot" if not grey else "a", grey, 20)
    boulder(p, 11, h - 1, 3, 3)
    boulder(p, 4, h - 1, 3, 4)
    boulder(p, 8, h - 1, 2, 1)
    if not grey:
        foot_tufts(p, [(0, 1), (1, 2), (7, 2), (8, 3), (13, 2), (14, 3), (15, 1)])
    out["foot"] = p
    # Moss and ivy hanging from the lip.
    p = face(height, table["b"], "c", grey, 21)
    deep = 30 if height == "short" else 37
    if grey:
        cushion(p, 3, 27 if height == "short" else 26)
        cushion(p, 8, 45 if height == "tall" else 36)
        cushion(p, 2, h - 3, ((1, 3), (0, 5), (0, 6)))
    else:
        for x, n in ((3, 9), (6, 21 if height == "short" else 26), (11, 14)):
            ivy(p, x, 11, n)
        if height == "tall":
            ivy(p, 11, 50, 13)
            ivy(p, 8, 51, 7)
    out["moss"] = p
    # A wide crack down the whole face.
    p = face(height, table["d"], "b", grey, 22)
    x = 8
    path = [0, 0, 1, 2, 2, 3, 2, 1, 0, -1, -1, -2, -3, -3, -2, -1, 0, 1, 2, 2, 1, 0, -1, -2]
    for y in range(13, h - 2):
        xx = x + path[(y // 2) % len(path)]
        broad = 13 < y < h - 14 and (y // 9) % 2 == 0
        p.put(xx, y, 0)
        p.put(xx + 1, y, 0 if broad else p.t[y, xx + 1])
        if (y // 5) % 3:
            p.put(xx + (2 if broad else 1), y, 3)
        p.over(xx, y, 0), p.over(xx + 1, y, 0)
        if p.t[y, xx - 1] > 1:
            p.put(xx - 1, y, 1)
    out["crack"] = p
    for n in ("wide-a", "wide-b"):
        out[n] = wide(height, n, grey, 30)
    if grey:
        out["blend"] = blend(height)
    out["end-l"], out["end-r"] = ends(height, grey, table)
    out["in-l"], out["in-r"] = inner(height, grey, table)
    return out


def blend(height):
    """Brown turning to grey, 32 wide: the brown side's rock runs out in steps under a leaning
    crack. Returns the finished entries (it holds both ramps)."""
    a, b = wide(height, "wide-b", False, 30), wide(height, "wide-b", True, 30)
    both = []
    for winter in (False, True):
        x_, y_ = a.out(BROWN, winter), b.out(GREY, winter)
        for y in range(a.h):
            at = 17 + (3 if y < 13 else 0) - (y - 12) // 9 + (2, 0, 0, 3, 1)[(y // 5) % 5]
            y_[y, :at] = x_[y, :at]
            if y > 13:
                y_[y, at] = STONE[0] if (y // 7) % 4 else STONE[1]
        both.append(y_)
    a.fixed = both
    return a


LEFT = [2, 2, 1, 1, 1, 1, 1, 2, 3, 3, 2, 2, 2, 1, 1, 1]


def ends(height, grey, table):
    """The outer corners. The rock's own edge runs 1 to 2 pixels in from the cell's side, lit on
    the left end and in shade on the right one, and joins the side rims above."""
    pair = []
    for side, n in (("l", "a"), ("r", "c")):
        p = face(height, table[n], n, grey, 40)
        w = 16
        fx = (lambda x: x) if side == "l" else (lambda x: w - 1 - x)
        for y in range(p.h):
            e = LEFT[(y // 3) % 16] + (0 if y < p.h - 6 else -1 if y > p.h - 4 else 0)
            for k in range(0, e):
                p.t[y, fx(k)] = -1
                p.o[y, fx(k)] = 0
                p.up[y, fx(k)] = False
            if y < 4:
                for k in range(e, e + 4):
                    p.t[y, fx(k)] = -1
                continue
            row = (0, 3, 3, 2) if side == "l" else (0, 1, 1, 1)
            for k, t in enumerate(row):
                p.put(fx(e + k), y, t)
                p.o[y, fx(e + k)] = 0
                p.up[y, fx(e + k)] = False
            if side == "l" and y > 12 and (y // 5) % 4 == 3:
                p.put(e + 2, y, 2)
            if y > 12 and p.t[y, fx(e + 4)] > 0 and (y % 13) == 5:
                for k in range(1, 5):
                    p.put(fx(e + k), y, 0 if side == "r" else 2)
        if not grey:  # the last blades of the lip lean over the corner
            for y in range(3, 11):
                k = 5 + (y % 3 == 1) - (y > 7)
                p.over(fx(k), y, MEADOW[5 if side == "l" else 3])
        pair.append(p)
    return pair


def inner(height, grey, table):
    """The inner corners: the face meets a wall that comes toward the viewer. `in-r` has the
    wall on its right (a deep crease), `in-l` on its left (the crease, then a cast shade)."""
    pair = []
    for side, n in (("l", "b"), ("r", "d")):
        p = face(height, table[n], n, grey, 50)
        fx = (lambda x: x) if side == "l" else (lambda x: 15 - x)
        for y in range(11, p.h):
            on_ledge = height == "tall" and LEDGE - 1 <= y <= LEDGE + 6
            wide_ = 6 if side == "l" else 4
            wide_ += (0, 1, 1, 0, -1, 0)[(y // 3) % 6]
            for k in range(wide_):
                x = fx(k)
                if p.o[y, x] in MEADOW and y < 13:
                    continue
                if k < 1 + (y // 7 % 3 == 1):
                    p.t[y, x] = 0
                    if not on_ledge or k == 0:
                        p.o[y, x] = 0
                elif p.t[y, x] > 0:
                    p.t[y, x] = max(1, p.t[y, x] - 1)
                p.up[y, x] = p.up[y, x] and k > 2
        # Three more pixels of dark crease outside the column, under the neighbour's rough edge.
        q = Pic(22, p.h)
        q.t[:, 3:19], q.o[:, 3:19], q.up[:, 3:19] = p.t, p.o, p.up
        reach = range(0, 3) if side == "l" else range(19, 22)
        for y in range(8, p.h):
            for x in reach:
                q.put(x, y, 1)
        pair.append(q)
    return pair


# --- the rims and tops, 16 by 16 --------------------------------------------------------
RIM = [[1, 1, 1, 0, 0, 0, 0, 1, 1, 2, 2, 2, 1, 1, 1, 1],
       [1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 2, 2, 1, 1],
       [1, 1, 2, 2, 3, 3, 2, 2, 1, 1, 1, 1, 0, 0, 0, 1]]
INNER = [[6, 6, 6, 7, 7, 6, 5, 5, 5, 6, 7, 7, 7, 6, 6, 6],
         [6, 6, 5, 5, 5, 6, 6, 7, 8, 8, 7, 6, 6, 6, 5, 6],
         [6, 7, 7, 7, 8, 7, 7, 6, 6, 5, 5, 5, 5, 6, 6, 6]]
BLADES = [[2, 3, 2, 3, 4, 3, 2, 2, 3, 3, 4, 3, 2, 4, 3, 3],
          [3, 2, 2, 3, 3, 4, 3, 3, 2, 3, 3, 2, 4, 3, 2, 3],
          [2, 3, 4, 3, 2, 3, 3, 2, 2, 3, 4, 4, 3, 2, 3, 2]]
SPLIT = [(10, 1, 4), (3, 0, 3), (7, 2, 5)]


def rim(kind, v, grey):
    """A side or back edge: a strip of rock at the cell's side, then the edge of the top (grass
    hanging over it, or a chipped lit slab). Drawn along k (the run) and d (the depth inward).
    From behind only a thin line of rock shows under the grass."""
    p = Pic(16, 16)
    put = {"west": lambda k, d: (d, k), "east": lambda k, d: (15 - d, k),
           "back": lambda k, d: (k, d)}[kind]
    thin = 3 if kind == "back" and not grey else 0
    for k in range(16):
        e, f = RIM[v][k], INNER[v][k] - thin
        if thin:
            e = min(e, 1)
        for d in range(e, f + 1):
            back = f - d
            if kind == "west":
                t = 0 if d == e else 3 if d < e + 3 else 2 if back > 1 else 1
            elif kind == "east":
                t = 0 if d == e else 1 if back > 1 or grey else 2
            else:
                t = 0 if d == e else 3 if d == e + 1 else 2 if back > 1 else 1
            x, y = put(k, d)
            p.put(x, y, t)
            p.up[y, x] = kind == "back" and d > e or grey and back < 2
        if grey:
            for d in range(f + 1, f + 4):
                p.put(*put(k, d), 3 if d < f + 3 else 2)
                x, y = put(k, d)
                p.up[y, x] = d < f + 3
            if (k * 5 + v * 3) % 16 < 9:
                p.put(*put(k, f), 1 if kind != "east" else 0)
        else:
            n = BLADES[v][k]
            p.over(*put(k, f), MEADOW[0 if kind != "west" else 1])
            for d in range(f + 1, f + n + 1):
                near = d - f
                step = {"west": 5, "back": 6, "east": 3}[kind] if near == 1 else (
                    {"west": 5, "back": 5, "east": 4}[kind] if near == 2 else 4)
                p.over(*put(k, d), MEADOW[step])
            if kind == "back" and k in ((2, 7, 8, 13), (4, 5, 11), (1, 9, 14))[v]:
                p.over(k, f, MEADOW[5])  # a blade standing up over the rock
                p.over(k, f - 1, MEADOW[6])
    at, a, b = SPLIT[v]
    if not thin:
        for i, d in enumerate(range(a, b + 1)):
            p.put(*put(at + i // 2, RIM[v][at] + d), 0)
    return p


def merge(a, b, own):
    """`a` where `own(x, y)`, else `b`."""
    p = Pic(16, 16)
    for y in range(16):
        for x in range(16):
            s = a if own(x, y) else b
            p.t[y, x], p.o[y, x], p.up[y, x] = s.t[y, x], s.o[y, x], s.up[y, x]
    return p


def corners(grey):
    w, e, b = rim("west", 0, grey), rim("east", 0, grey), rim("back", 0, grey)
    out = {}
    nw = merge(w, b, lambda x, y: y > x)
    ne = merge(e, b, lambda x, y: y > 15 - x)
    for p, fx in ((nw, lambda x: x), (ne, lambda x: 15 - x)):  # round the corner
        for y in range(5):
            for x in range(5 - y):
                p.t[y, fx(x)] = -1
                p.o[y, fx(x)] = 0
                p.up[y, fx(x)] = False
            p.put(fx(5 - y), y, 0)
    out["back-l"], out["back-r"] = nw, ne
    # A notch in the back edge: only the meeting of two rims, in the cell's upper corner.
    out["nook-l"] = merge(w, b, lambda x, y: x > y)
    out["nook-r"] = merge(e, b, lambda x, y: 15 - x > y)
    for n, fx in (("nook-l", lambda x: x), ("nook-r", lambda x: 15 - x)):
        p = out[n]
        for y in range(16):
            for x in range(16):
                if max(x, y) > 8 or x + y > 12:
                    p.t[y, fx(x)] = -1
                    p.o[y, fx(x)] = 0
                    p.up[y, fx(x)] = False
    # The top of a side rim that starts at a face's lip (an inner corner): the lip bends round.
    for n, src, fx in (("turn-l", rim("east", 0, grey), lambda x: 15 - x),
                       ("turn-r", rim("west", 0, grey), lambda x: x)):
        for y in range(9):
            for x in range(12):
                px_ = fx(x)
                if y < 5 or (y < 8 and x < 8 - y):
                    src.t[y, px_], src.o[y, px_], src.up[y, px_] = -1, 0, False
                    if grey and y > 2 and x < 9:
                        src.put(px_, y, 3 if y > 3 else 2)
                        src.up[y, px_] = True
                elif not grey and y < 7 and x < 9:
                    src.over(px_, y, MEADOW[5 if y == 5 else 1 if x < 5 else 4])
        out[n] = src
    # Grass creeping over a bare top from a grassy neighbour's side.
    for n, put in (("fringe-l", lambda k, d: (d, k)), ("fringe-r", lambda k, d: (15 - d, k)),
                   ("fringe-u", lambda k, d: (k, d)), ("fringe-d", lambda k, d: (k, 15 - d))):
        p = Pic(16, 16)
        for k, m in enumerate([4, 5, 4, 3, 2, 3, 5, 7, 6, 6, 4, 3, 4, 6, 5, 4]):
            for d in range(m + 1):
                p.over(*put(k, d), LAWN[2 if d == m else 4 if d == m - 1 and k % 3 == 0 else 3])
        out[n] = p
    return out


def top_swatch(seed=5, n=4):
    """The bare top, n by n tiles that repeat together: big worn slabs, low contrast."""
    size = 16 * n
    rnd = np.random.default_rng(seed)
    pts = []
    for gy in range(3):
        for gx in range(3):
            pts.append(((gx + 0.5 + rnd.uniform(-.36, .36) + 0.5 * (gy % 2)) * size / 3 % size,
                        (gy + 0.5 + rnd.uniform(-.3, .3)) * size / 3 % size))
    p = Pic(size, size)
    yy, xx = np.mgrid[0:size, 0:size]
    warp = 2.2 * np.sin(2 * np.pi * yy / size * 3 + 1) + 1.3 * np.sin(2 * np.pi * xx / size * 5)
    warp2 = 2.0 * np.sin(2 * np.pi * xx / size * 2 + 2) + 1.2 * np.sin(2 * np.pi * yy / size * 5)
    dist = []
    for cx, cy in pts:
        dx = (xx + warp - cx + size / 2) % size - size / 2
        dy = (yy + warp2 - cy + size / 2) % size - size / 2
        dist.append(np.hypot(dx, dy * 1.35))
    own = np.argmin(dist, 0)
    p.t[:] = 2
    diff_r = own != np.roll(own, -1, 1)
    diff_d = own != np.roll(own, -1, 0)
    crack = diff_r | diff_d
    keep = (np.sin(xx * 2 * np.pi / size * 2 + own) + np.sin(yy * 2 * np.pi / size * 3 + own * 2)) > -0.35
    p.t[crack & keep] = 1
    lit = np.roll(crack & keep, (1, 1), (0, 1)) & ~crack
    p.t[lit & ((xx + yy) % 11 < 7)] = 3
    for _ in range(9):
        x, y = int(rnd.integers(0, size)), int(rnd.integers(0, size))
        for dx, dy, t in ((0, 0, 3), (1, 0, 3), (0, 1, 1), (1, 1, 1)):
            p.t[(y + dy) % size, (x + dx) % size] = t
    return p


def snow_top(p):
    """Winter: snow over the slabs, the joints as soft hollows, a little rock left bare."""
    a = np.full((p.h, p.w), LAWN[3])
    a[p.t == 1] = LAWN[1]
    a[np.roll(p.t == 1, 1, 0) & (p.t != 1)] = LAWN[5]
    return a


def marks(grey):
    """Loose bits for any top cell: chips, a boulder, moss, a tuft."""
    out = {}
    p = Pic(16, 16)
    for x, y in ((4, 9), (10, 5), (11, 12)):
        for dx, dy, t in ((0, 0, 3), (1, 0, 3), (2, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 0), (0, 2, 0), (1, 2, 0)):
            p.put(x + dx, y + dy, t)
        p.up[y, x:x + 2] = True
    out["mark-a"] = p
    p = Pic(16, 16)
    boulder(p, 7, 12, 5, 4)
    boulder(p, 12, 13, 2, 1)
    out["mark-b"] = p
    p = Pic(16, 16)  # a flat cushion of moss and lichen
    for y, (a, b) in enumerate([(6, 9), (4, 11), (3, 12), (3, 13), (4, 13), (5, 11), (8, 10)]):
        for x in range(a, b + 1):
            s = 1 if y > 4 or x > b - 2 else 3 if (x + 2 * y) % 5 < 2 else 2
            p.over(x, y + 5, LEAF[s + 1])
            p.up[y + 5, x] = y < 5
    out["mark-c"] = p
    p = Pic(16, 16)
    path = [(3, 3), (4, 4), (5, 4), (6, 5), (7, 6), (7, 7), (8, 8), (9, 8), (10, 9), (10, 10), (11, 11), (12, 11)]
    for x, y in path:
        p.put(x, y, 0)
        p.put(x, y + 1, 3)
    out["mark-d"] = p
    return out


def low(p):
    """The low face (36 rows) out of the short one: the lip and top bed over the foot."""
    q = Pic(p.w, 36)
    if p.fixed:
        q.fixed = [np.vstack([a[:12], a[28:]]) for a in p.fixed]
        return q
    for a, b in ((q.t, p.t), (q.o, p.o), (q.up, p.up)):
        a[:12], a[12:] = b[:12], b[28:]
    return q


FACE_ORDER = ["a", "b", "c", "d", "foot", "moss", "crack", "end-l", "end-r", "in-l", "in-r",
              "wide-a", "wide-b", "blend"]


def sheets(grey):
    faces, tiles = {}, {}
    short = variants("short", grey)
    order = FACE_ORDER if grey else FACE_ORDER[:-1]
    for n in order:
        faces[f"short-{n}"] = short[n]
    tall = variants("tall", grey)
    for n in order:
        faces[f"tall-{n}"] = tall[n]
    for n in FACE_ORDER[:11] + (["blend"] if grey else []):
        faces[f"low-{n}"] = low(short[n])
    for kind in ("west", "east", "back"):
        for v, n in enumerate("abc"):
            tiles[f"{kind}-{n}"] = rim(kind, v, grey)
    tiles.update(corners(grey))
    tiles.update(marks(grey))
    return faces, tiles


def main():
    if FROZEN and "--force" not in sys.argv:
        raise SystemExit("frozen: the PNGs carry hand edits and are the source")
    boxes = {"faces": {}, "faces-grey": {}, "tiles": {}}
    for grey in (False, True):
        ramp, tag = (GREY, "-grey") if grey else (BROWN, "")
        faces, tiles = sheets(grey)
        swatch = top_swatch()
        for winter in (False, True):
            end = "-winter" if winter else ""
            # Faces: short in a row, tall under it, low last; 16 pixel columns.
            sheet = np.zeros((52 + 84 + 36 + 8, 20 * 18), np.uint8)
            x = {"short": 0, "tall": 0, "low": 0}
            y = {"short": 0, "tall": 54, "low": 140}
            for n, p in faces.items():
                kind = n.split("-")[0]
                sheet[y[kind]:y[kind] + p.h, x[kind]:x[kind] + p.w] = p.out(ramp, winter)
                boxes["faces" + tag][n] = [x[kind], y[kind], p.w, p.h]
                x[kind] += p.w + 2
            px.write_indexed(sheet, os.path.join(HERE, f"faces{tag}{end}.png"))
            sheet = np.zeros((80, 16 * 9), np.uint8)
            sheet[:64, :64] = snow_top(swatch) if winter else np.array(ramp)[swatch.t]
            for k in range(16):
                boxes["tiles"][f"top-{k + 1}"] = [k % 4 * 16, k // 4 * 16, 16, 16]
            for k, (n, p) in enumerate(tiles.items()):
                bx, by = 64 + k % 5 * 16, k // 5 * 16
                sheet[by:by + 16, bx:bx + 16] = p.out(ramp, winter)
                boxes["tiles"][n] = [bx, by, 16, 16]
            px.write_indexed(sheet, os.path.join(HERE, f"tiles{tag}{end}.png"))
    with open(os.path.join(HERE, "wildcliff.json"), "w") as f:
        json.dump(boxes, f, indent=2)
        f.write("\n")
    print("wrote faces and tiles, brown and grey, with winter")


if __name__ == "__main__":
    main()

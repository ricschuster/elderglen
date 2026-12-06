#!/usr/bin/env python3
"""smithy-shape-pass: the SM1b shape pass on the Brimmer smithy (note 126), one shot.

Redraws the SM1 seed (160 by 168, door at x 81 to 94, anchor (88, 167); size, anchor and door
position do not change) and keeps the owner's MB3 design: a turf burrow mound with two round
windows and a tall chimney, a stone eave, a stone facade between two posts, an open forge bay,
a quench trough, a heap by the wall, a front door, a hat peg and the leather cap bracket sign.
Changes:
  - the mound is the approved general store pattern (ST1b): a loaf in deep muted leaf greens, soft
    clumps, lit left and shaded right, tufts on the silhouette and the crown, wildflower clusters,
    a turf fringe over a rammed earth face with stones and roots, and a turf fringe spilling over
    the eave (no hard base); in winter the greens are the needle ramp under a rounded snow cap and
    the earth keeps its colour with a dusting;
  - the chimney is a stout forge stack in stone courses, lit on the left, with a cap slab, a flue
    pot and a dark thick smoke plume; in winter a rounded snow cap with the flue left bare;
  - the stone eave is staggered courses with varied stones and an eave shadow line;
  - the soot is a few irregular stains above the forge bay (no comb lines);
  - the forge bay has a dark back wall with beams and a rack of hammer and tongs, a stone hearth
    with a hood, a glowing coal bed and flames, a warm light spill on the floor, a larger anvil on
    a stump;
  - the quench trough has wood staves, iron hoops and a lit water surface; the heap is lumps of
    ore and coal with small embers; horseshoes on nails and a stack of bar stock fill the facade;
  - the door has a lit stone step, strap hinges and a ring; the hat peg holds a leather cap; the
    cap sign is a larger leather cap on an iron bracket;
  - winter: rounded snow on the eave ends and under the mound, the sign cap, the trough rim and
    the heap; no speckle.
Written once; the two PNGs are the source now and smithy-seed.py is frozen. Run from art-source/
only to redo the whole pass:
    python3 objects/smithy-shape-pass.py            (writes smithy.png and smithy-winter.png)
    python3 objects/smithy-shape-pass.py --review   (also build/review/sm1b-smithy-3x.png)
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

I = px.INDEX_OF
W, H = 160, 168
CX, TOP, BASE = 88, 30, 101
HALF = 68
FACE = 80  # the turf lip over the earth face
LEDGE = {"post", "wool", "cream", "gold", "stone", "paint", "siding", "roof", "timber", "needle", "bark"}
X0, X1 = 3, 156  # the facade
BL, BR = 11, 76  # the forge bay


class Canvas(mb.C):
    """The mock canvas; in winter the leaf and turf greens are drawn as the needle ramp, which
    survives the winter palette (the leaf ramp turns brown there)."""

    winter = False

    def put(self, x, y, r, s):
        if self.winter and r in ("leaf", "turf"):
            r, s = "needle", max(1, min(6, s))
        super().put(x, y, r, s)


def smooth_noise(seed, passes=3, shape=(H, W)):
    r = np.random.default_rng(seed)
    n = r.random(shape)
    for _ in range(passes):
        p = np.pad(n, 1, mode="edge")
        n = sum(p[1 + dy : 1 + dy + shape[0], 1 + dx : 1 + dx + shape[1]] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    return (n - n.min()) / (n.max() - n.min())


def half_width(y):
    """The mound's loaf profile: rounded crown, flaring to the full width at the eave."""
    t = min(max((y - TOP) / (BASE - TOP), 0.0), 1.0)
    n = 2.35
    hw = HALF * (1 - (1 - t) ** n) ** (1 / n)
    return hw + 1.3 * math.sin(y * 0.21) * min(1, t * 3)


def mound_mask():
    m = np.zeros((H, W), bool)
    for y in range(TOP, BASE + 1):
        hw = half_width(y)
        for x in range(max(0, int(math.ceil(CX - hw))), min(W, int(CX + hw) + 1)):
            m[y, x] = True
    return m


# ---- the mound (the approved ST1b pattern) ---------------------------------------------------

def lip_of(x):
    return FACE + int(round(2.0 * math.sin(x * 0.31 + 1.0) + 0.8 * math.sin(x * 0.83)))


def mound(c, winter):
    rng = np.random.default_rng(77)
    n1 = smooth_noise(5, 2)
    n2 = smooth_noise(9, 1)
    m = mound_mask()
    lip = {x: lip_of(x) for x in range(W)}
    face_noise = smooth_noise(13, 2)
    for y in range(TOP, BASE + 1):
        for x in range(W):
            if not m[y, x] or y < lip[x] - 1:
                continue
            u = (x - CX) / HALF
            k = y - lip[x]
            v = (y - FACE) / (BASE - FACE)
            lvl = 3.0 - 0.9 * u - 0.5 * v + (face_noise[y, x] - 0.5) * 1.6
            if (y - 83) % 7 == 0 or (y - 83 + int(2 * math.sin(x * 0.2))) % 7 == 0:
                lvl -= 0.9  # a layer line
            elif (y - 84) % 7 == 0:
                lvl += 0.5
            s = 2 if lvl < 2.3 else 3 if lvl < 3.5 else 4
            if k < 2:
                s = 1  # under the turf lip
            elif k == 2 and s > 2:
                s -= 1
            if y >= BASE - 2:
                s = 1 if y == BASE else min(s, 2)  # above the eave
            c.put(x, y, "soil", s)
    for _ in range(110):  # pebbles and flecks
        x, y = int(rng.integers(26, 151)), int(rng.integers(FACE + 3, BASE - 2))
        if m[y, x]:
            c.put(x, y, "dirt", 1 if rng.random() < 0.6 else 2)
    # stones in the earth: (cx, cy, rx, ry)
    for (sx, sy, rx, ry) in ((46, 88, 3, 2), (60, 94, 3, 2), (72, 86, 3, 2), (101, 87, 3, 2), (113, 94, 4, 3),
                             (127, 88, 3, 2), (136, 96, 2, 2), (88, 83, 2, 1), (52, 97, 2, 1)):
        for y in range(sy - ry - 1, sy + ry + 2):
            for x in range(sx - rx - 1, sx + rx + 2):
                d = ((x - sx) / (rx + 0.5)) ** 2 + ((y - sy) / (ry + 0.5)) ** 2
                if d <= 1.0 and m[y, x]:
                    s = 3
                    if (x - sx) / (rx + 0.5) + (y - sy) / (ry + 0.5) < -0.7:
                        s = 4
                    elif (x - sx) / (rx + 0.5) + (y - sy) / (ry + 0.5) > 0.7:
                        s = 2
                    if d > 0.62 and (y > sy or x > sx):
                        s = 1
                    c.put(x, y, "stone", s)
        for x in range(sx - rx + 1, sx + rx + 2):
            if m[sy + ry + 1, x] and c.ramp_at(x, sy + ry + 1) == "soil":
                c.put(x, sy + ry + 1, "soil", 1)
    # roots hanging from the turf lip
    for (rx0, steps) in ((54, ((0, 3), (1, 3), (0, 3), (-1, 2))), (96, ((0, 2), (-1, 3), (0, 3), (1, 3), (1, 2))),
                         (131, ((0, 3), (1, 2), (0, 3), (-1, 3)))):
        x, y = rx0, lip[rx0]
        for dx, dy in steps:
            for _ in range(dy):
                y += 1
                c.put(x, y, "bark", 3)
                c.put(x + 1, y, "bark", 2)
            x += dx
        c.put(x, y + 1, "bark", 2)
        c.put(rx0 + 2, lip[rx0] + 3, "bark", 3)
        c.put(rx0 + 3, lip[rx0] + 4, "bark", 2)
    # the turf
    for y in range(TOP, BASE + 1):
        for x in range(W):
            if not m[y, x] or y >= lip[x]:
                continue
            u = (x - CX) / HALF
            v = (y - TOP) / (FACE - TOP)
            d = 0.75 * u + 0.45 * v
            lvl = 3.4 - 2.2 * d + (n1[y, x] - 0.5) * 2.0 + (n2[y, x] - 0.5) * 0.6
            if lvl > 4.6:
                r, s = "leaf", 5
            elif lvl > 3.5:
                r, s = "leaf", 4
            elif lvl > 2.5:
                r, s = "leaf", 3
            elif lvl > 1.5:
                r, s = "leaf", 2
            else:
                r, s = "turf", 2
            c.put(x, y, r, s)
    # blade strokes: a lighter pixel with a darker foot
    for _ in range(230):
        x, y = int(rng.integers(24, 153)), int(rng.integers(TOP + 3, FACE - 2))
        if m[y, x] and m[y + 1, x] and y + 1 < lip[x] and c.ramp_at(x, y) in ("leaf", "turf"):
            cur = px.STEP_OF[c.a[y, x]]
            if c.ramp_at(x, y) == "leaf" and 2 <= cur <= 5:
                c.put(x, y, "leaf", min(cur + 1, 6))
                c.put(x, y + 1, "leaf", max(cur - 1, 1))
    # the shaded rim on the right, a lit rim on the left
    for y in range(TOP, BASE + 1):
        xs = [x for x in range(W) if m[y, x]]
        if not xs or y >= lip[xs[0]]:
            continue
        lx, rx = xs[0], xs[-1]
        c.put(rx, y, "leaf", 1)
        if y < lip[rx - 1]:
            c.put(rx - 1, y, "leaf", 2)
        if y < FACE - 6 and y % 3 != 0:
            c.put(lx, y, "leaf", 5)
    # the fringe of turf over the earth face
    for x in range(W):
        if not m[lip[x], x] and not m[lip[x] - 1, x]:
            continue
        if rng.random() < 0.55:
            ln = int(rng.integers(1, 4))
            for k in range(ln):
                if m[lip[x] + k, x]:
                    c.put(x, lip[x] + k, "leaf", 3 if k < ln - 1 else 2)
    if not winter:
        top_edge = {}
        for x in range(W):
            ys = [y for y in range(H) if m[y, x]]
            if ys and ys[0] < lip[x]:
                top_edge[x] = ys[0]
        for x, y0 in top_edge.items():  # tufts on the silhouette
            if rng.random() < 0.42:
                ln = int(rng.integers(1, 4))
                for k in range(ln):
                    yy = y0 - 1 - k
                    if yy >= 0:
                        c.put(x, yy, "leaf", (5 if x < CX else 4) if k == ln - 1 else 3)
        for y in range(TOP + 4, BASE - 2):
            xs = [x for x in range(W) if m[y, x]]
            if not xs:
                continue
            for side, x0 in ((-1, xs[0]), (1, xs[-1])):
                if rng.random() < 0.32:
                    ln = int(rng.integers(1, 3))
                    for k in range(ln):
                        c.put(x0 + side * (1 + k), y, "leaf", 4 if side < 0 else 2)
        for (fx, fy, cols) in ((44, 66, (("bloom", 2), ("cream", 4), ("bloom", 1))), (56, 72, (("fruit", 4), ("bloom", 2), ("cream", 4))),
                               (104, 42, (("bloom", 1), ("cream", 4), ("bloom", 2))), (123, 62, (("cream", 4), ("fruit", 4), ("bloom", 2))),
                               (138, 73, (("bloom", 2), ("bloom", 1), ("cream", 4))), (94, 70, (("cream", 4), ("bloom", 2), ("cream", 3))),
                               (36, 76, (("bloom", 1), ("cream", 4), ("fruit", 4)))):
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx]:
                    c.put(fx + dx, fy + dy, *cols[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    return m


def eave_join(c, winter):
    """After the eave: the mound's dark foot, a turf fringe over the first eave rows, and tufts
    spilling at the mound's two ends, so the base is not a hard line."""
    rng = np.random.default_rng(8)
    lo, hi = int(CX - half_width(BASE)) - 1, int(CX + half_width(BASE)) + 1
    for x in range(lo, hi + 1):
        c.put(x, BASE, "soil", 1)
        if c.ramp_at(x, BASE + 1) == "stone":
            c.put(x, BASE + 1, "stone", 1)
    for x in range(lo + 2, hi - 1):
        if rng.random() < 0.55:
            ln = int(rng.integers(1, 4))
            for k in range(ln):
                c.put(x, BASE + 1 + k, "leaf", 3 if k < ln - 1 else 2)
    for side, xe in ((-1, lo), (1, hi)):
        for k in range(0 if winter else 8):
            yy = BASE - 8 + k
            if rng.random() < 0.6:
                xx = CX + side * (int(round(half_width(yy))) + 1)
                c.put(xx, yy, "leaf", 3)
                if rng.random() < 0.5:
                    c.put(xx + side, yy, "leaf", 2)


def window(c, cx, cy):
    mb.window_round(c, cx, cy)
    for dx in (-5, -2, 1, 4):
        c.put(cx + dx, cy - 7, "leaf", 2)


# ---- chimney, smoke --------------------------------------------------------------------------

def snow_dome(c, x0, x1, top):
    """A rounded snow dome on a slab spanning x0 to x1 (the slab's top row is `top`)."""
    c.rect(x0 + 1, top - 1, x1 - 1, top - 1, "lawn", 7)
    c.rect(x0, top, x1, top, "lawn", 7)
    c.rect(x0 + 2, top - 2, x1 - 2, top - 2, "lawn", 7)
    c.put(x1 - 1, top - 1, "lawn", 6)
    c.put(x1, top, "lawn", 5)
    c.rect(x0 + 1, top + 1, x1 - 1, top + 1, "lawn", 5)
    c.put(x0, top + 1, "lawn", 6)


def chimney(c, x, top, bot, w, winter):
    """A stout stone stack: courses with a lit left edge and a shaded right, a cap slab, a flue
    pot. Winter: snow humps on the slab, the flue pot bare and warm."""
    rng = np.random.default_rng(x * 3 + top)
    y = top + 4
    row = 0
    while y <= bot:
        ch = 5 if row % 3 == 1 else 4
        xs = [x + (2 if row % 2 else 5)]
        while xs[-1] + 6 < x + w:
            xs.append(xs[-1] + int(rng.integers(5, 8)))
        for yy in range(y, min(y + ch, bot + 1)):
            for xx in range(x, x + w):
                s = 3 if rng.random() > 0.25 else 2
                if xx == x:
                    s = 4
                elif xx == x + 1:
                    s = 4 if rng.random() > 0.4 else 3
                elif xx >= x + w - 3:
                    s = 2 if xx < x + w - 1 else 1
                if yy == y + ch - 1:
                    s = 2 if xx < x + w - 2 else 1  # the course line
                elif yy == y and xx < x + w - 3:
                    s = min(4, s + 1)
                if xx in xs and yy < y + ch - 1:
                    s = 1 if xx >= x + w - 3 else 2
                c.put(xx, yy, "stone", s)
        y += ch
        row += 1
    # the foot: a ledge flaring a pixel, and grass blades around the base
    c.rect(x - 1, bot, x + w, bot, "stone", 2)
    c.put(x - 1, bot, "stone", 4)
    c.put(x + w, bot, "stone", 1)
    for xx in range(x - 3, x + w + 3):
        if (xx * 7) % 3 != 1:
            c.put(xx, bot + 1, "leaf", 3 if xx < x + w // 2 else 2)
            if xx % 4 == 0:
                c.put(xx, bot, "leaf", 4)
    # the shadow under the cap and the cap slab
    for xx in range(x, x + w):
        c.put(xx, top + 3, "stone", 1)
    c.rect(x - 2, top, x + w + 1, top, "stone", 4)
    c.rect(x - 2, top + 1, x + w + 1, top + 1, "stone", 3)
    c.rect(x - 2, top + 2, x + w + 1, top + 2, "stone", 2)
    c.put(x + w + 1, top, "stone", 3)
    c.put(x + w + 1, top + 1, "stone", 2)
    c.put(x + w, top + 2, "stone", 1)
    c.put(x + w + 1, top + 2, "stone", 1)
    # the flue pot: a short clay-stone pot with a dark mouth
    fx0, fx1 = x + 5, x + w - 6
    c.rect(fx0, top - 3, fx1, top - 1, "stone", 3)
    c.rect(fx0, top - 3, fx0 + 1, top - 1, "stone", 4)
    c.rect(fx1 - 1, top - 3, fx1, top - 1, "stone", 2)
    c.rect(fx0 - 1, top - 1, fx1 + 1, top - 1, "stone", 2)
    c.rect(fx0, top - 3, fx1, top - 3, "stone", 1)
    c.rect(fx0 + 1, top - 3, fx1 - 1, top - 3, "stone", 0)
    c.rect(fx0 - 1, top - 4, fx1 + 1, top - 4, "stone", 2)  # the pot's lip
    c.rect(fx0, top - 4, fx0 + 1, top - 4, "stone", 4)
    c.rect(fx0 + 1, top - 3, fx1 - 1, top - 3, "stone", 0)
    if winter:
        snow_dome(c, x - 2, x + 2, top)
        snow_dome(c, x + w - 3, x + w + 1, top)
        c.put(fx0 + 2, top - 3, "amber", 3)  # a warm gleam in the bare flue
        c.put(fx0 + 3, top - 3, "amber", 2)
        c.rect(fx0, top - 1, fx1, top - 1, "stone", 3)
    else:
        for xx in range(fx0 + 1, fx1):  # soot above the flue
            c.put(xx, top - 4, "stone", 0)
    return x + w // 2, top - 5


def smoke(c, bx, by):
    """A dark, thick plume of overlapping puffs growing as it rises, lit on the left."""
    puffs = [(bx, by - 2, 3.0), (bx + 1, by - 7, 3.9), (bx + 3, by - 12, 4.8), (bx + 6, by - 16, 5.2), (bx - 2, by - 14, 3.6), (bx + 9, by - 11, 3.2)]
    mask = np.zeros((H, W), bool)
    for (cx, cy, r) in puffs:
        for yy in range(int(cy - r) - 1, int(cy + r) + 2):
            for xx in range(int(cx - r) - 2, int(cx + r) + 3):
                if 0 <= yy < H and 0 <= xx < W and (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r + 0.6:
                    mask[yy, xx] = True
    n = smooth_noise(41, 2)
    for yy in range(H):
        for xx in range(W):
            if not mask[yy, xx]:
                continue
            left = xx == 0 or not mask[yy, xx - 1]
            up = yy == 0 or not mask[yy - 1, xx]
            right = xx == W - 1 or not mask[yy, xx + 1]
            down = yy == H - 1 or not mask[yy + 1, xx]
            s = 2
            if n[yy, xx] > 0.68:
                s = 3
            elif n[yy, xx] < 0.28:
                s = 1
            if left or (up and xx < bx + 4):
                s = 3 if not (left and up) else 4
            if right or down:
                s = 1
            c.put(xx, yy, "wool", s)


# ---- the eave ---------------------------------------------------------------------------------

def eave(c):
    """Staggered courses of stone, lit on the left, varied stones, an eave shadow line."""
    rng = np.random.default_rng(21)
    courses = ((102, 4), (106, 4), (110, 4), (114, 3))
    for k, (y0, ch) in enumerate(courses):
        x = -(int(rng.integers(3, 9)) if k % 2 else 0)
        while x < W:
            bw = int(rng.integers(8, 14))
            base = int(rng.choice([2, 3, 3, 3, 4]))
            for yy in range(y0, y0 + ch):
                for xx in range(max(x, 0), min(x + bw, W)):
                    s = base
                    if xx < 56:
                        s = min(s + 1, 4) if yy < y0 + ch - 1 else s
                    elif xx > 112:
                        s = max(s - 1, 1)
                    if yy == y0:
                        s = min(s + 1, 4)
                    elif yy == y0 + ch - 1:
                        s = 1 if ch == 3 else max(1, s - 1)
                    if xx == x:
                        s = 1
                    elif xx == x + 1 and yy > y0:
                        s = min(s + 1, 4)
                    c.put(xx, yy, "stone", s)
            if rng.random() < 0.3:  # a chip or a darker patch
                cx0 = x + int(rng.integers(2, max(3, bw - 2)))
                c.put(cx0, y0 + 1, "stone", 1)
                c.put(cx0 + 1, y0 + 2, "stone", 1)
            x += bw
    c.rect(0, 116, W - 1, 116, "stone", 1)  # the eave shadow line
    c.rect(0, 117, W - 1, 117, "stone", 1)
    for x in range(0, W):
        c.put(x, 118, "stone", 1 if x % 5 else 2)


# ---- the soot ----------------------------------------------------------------------------------

def soot(c):
    """A few irregular stains rising from the lintel, not lines."""
    n = smooth_noise(61, 1)
    for (xa, xb, hm) in ((14, 25, 6), (30, 41, 4), (46, 63, 7), (66, 75, 5)):
        for x in range(xa, xb + 1):
            u = (x - xa) / (xb - xa)
            prof = 4 * u * (1 - u)
            ht = int(round(hm * (0.25 + 0.75 * prof) + (n[120, x] - 0.5) * 3))
            for k in range(max(0, ht)):
                y = 125 - k
                if y < 120 or c.ramp_at(x, y) != "stone":
                    continue
                c.put(x, y, "stone", 1 if k < ht * 0.55 and n[y, x] > 0.3 else 2)


# ---- the forge bay -----------------------------------------------------------------------------

def bay(c, winter):
    rng = np.random.default_rng(5)
    # the lintel beam
    c.rect(BL, 126, BR, 131, "post", 2)
    c.rect(BL, 126, BR, 126, "post", 4)
    c.rect(BL, 127, BR, 127, "post", 3)
    c.rect(BL, 131, BR, 131, "post", 0)
    for gx in range(BL + 3, BR - 2, 7):
        c.rect(gx, 128, gx + 3, 128, "post", 1)
    for bx in (BL + 2, BR - 2):
        c.put(bx, 129, "stone", 3)
        c.put(bx, 130, "stone", 1)
    # the dark back wall
    c.rect(BL + 3, 132, BR - 3, 167, "stone", 0)
    for r, yy in enumerate(range(137, 161, 6)):
        for x in range(BL + 3, BR - 2):
            c.put(x, yy, "stone", 1)
        for x in range(BL + 3 + (4 if r % 2 else 0), BR - 2, 9):
            for k in range(1, 5):
                c.put(x, yy + k, "stone", 1)
    # the warm cast of the fire on the back wall
    for y in range(132, 161):
        for x in range(BL + 3, BR - 2):
            d = math.hypot((x - 55) / 34.0, (y - 154) / 24.0)
            ramp, s = c.ramp_at(x, y), px.STEP_OF[c.a[y, x]]
            if ramp != "stone":
                continue
            if d < 0.6:
                c.put(x, y, "soil", 2 if s else 1)
            elif d < 0.95:
                c.put(x, y, "soil", 1 if s else 0)
    # ceiling beams: a rafter under the lintel and a back beam; the side posts
    c.rect(BL + 3, 132, BR - 3, 132, "post", 1)
    c.rect(BL + 3, 133, BR - 3, 134, "post", 2)
    c.rect(BL + 3, 134, BR - 3, 134, "post", 1)
    for yy in (143, 144):
        for x in range(BL + 3, 38):
            c.put(x, yy, "post", 1 if yy == 144 else 2)
        for x in range(73, BR - 2):
            c.put(x, yy, "post", 1 if yy == 144 else 2)
    c.rect(BL, 132, BL + 2, 167, "post", 2)
    c.rect(BL, 132, BL, 167, "post", 3)
    c.rect(BL + 2, 132, BL + 2, 167, "post", 1)
    c.rect(BR - 2, 132, BR, 167, "post", 2)
    c.rect(BR - 2, 132, BR - 2, 167, "post", 3)
    c.rect(BR, 132, BR, 167, "post", 1)
    # the floor and the warm light spill
    c.rect(BL + 3, 161, BR - 3, 167, "post", 0)
    c.rect(BL + 3, 161, BR - 3, 161, "stone", 1)
    for y in range(162, 168):
        for x in range(BL + 3, BR - 2):
            d = math.hypot((x - 55) / 31.0, (y - 162) / 7.0)
            if d < 0.45:
                c.put(x, y, "amber", 2)
            elif d < 0.75:
                c.put(x, y, "amber", 1)
            elif d < 1.0:
                c.put(x, y, "soil", 1)
    # the hearth hood and body (stone, lit on the left)
    for y in range(134, 148):
        hw = 6 + (y - 134) * 11 / 13
        for x in range(int(round(55 - hw)), int(round(55 + hw)) + 1):
            s = 3
            if x < 55 - hw + 2:
                s = 4
            elif x > 55 + hw - 3:
                s = 2
            if (y - 134) % 4 == 3:
                s = 1 if s <= 2 else 2
            elif (x * 3 + y) % 11 == 0:
                s = 2
            c.put(x, y, "stone", s)
    c.rect(37, 146, 73, 146, "stone", 4)  # the hood's lip
    c.rect(37, 147, 73, 147, "stone", 1)
    for y in range(148, 161):
        for x in range(38, 73):
            s = 3
            if x <= 39:
                s = 4
            elif x >= 71:
                s = 2
            if (y - 148) % 4 == 3:
                s = 2 if x < 71 else 1
            elif (x + 5 * ((y - 148) // 4)) % 9 == 0:
                s = 2
            c.put(x, y, "stone", s)
    c.rect(38, 160, 72, 160, "stone", 4)  # the hearth lip, lit
    # the opening: dark with a rounded top, the fire inside
    n = smooth_noise(11, 2)
    for y in range(148, 160):
        for x in range(44, 67):
            if y == 148 and (x < 47 or x > 63):
                continue
            if y == 149 and (x < 45 or x > 65):
                continue
            c.put(x, y, "wall", 0 if y < 152 else 1)
    for y in range(155, 160):  # the coal bed: glowing and dark lumps
        for x in range(45, 66):
            v = n[y, x] + 0.1 * (y - 155) / 5
            c.put(x, y, "wall", 5 if v > 0.78 else 4 if v > 0.58 else 3 if v > 0.42 else 2 if v > 0.26 else 1)
    for (fx, fh) in ((49, 5), (55, 8), (61, 6)):  # flames: tongues of orange with a yellow core
        for k in range(fh):
            wd = max(0, 3 - (k * 3) // fh)
            for dx in range(-wd, wd + 1):
                c.put(fx + dx, 154 - k, "wall", 4 if abs(dx) == wd and wd > 0 else 5 if k < fh - 2 else 3)
        c.put(fx, 154 - fh, "wall", 3)
    for x in (43, 67):  # the opening's glowing rim
        for y in range(150, 160):
            c.put(x, y, "amber", 2)
    c.rect(44, 148, 66, 148, "stone", 1)
    # the rack on the back wall: a bar with a hammer and tongs
    c.rect(14, 135, 33, 135, "post", 3)
    c.rect(14, 136, 33, 136, "post", 1)
    for x in (15, 32):
        c.put(x, 137, "post", 2)
    c.rect(16, 136, 21, 138, "stone", 3)  # hammer head, hung from the bar
    c.rect(16, 136, 21, 136, "stone", 4)
    c.rect(20, 137, 21, 138, "stone", 2)
    c.rect(18, 139, 19, 145, "post", 3)
    c.rect(18, 139, 18, 145, "post", 4)
    c.rect(19, 139, 19, 145, "post", 2)
    for k in range(11):  # the tongs: two arms crossing, with the jaws open
        c.put(24 + (k // 5), 137 + k, "stone", 4)
        c.put(28 - (k // 5), 137 + k, "stone", 3)
    c.put(25, 142, "stone", 4)
    c.put(27, 142, "stone", 4)
    c.put(24, 148, "stone", 3)
    c.put(29, 148, "stone", 2)
    c.rect(26, 136, 26, 136, "stone", 1)
    # the anvil on a clear stump
    c.rect(14, 154, 31, 154, "post", 4)  # the stump's top
    c.rect(14, 155, 31, 155, "post", 3)
    c.rect(15, 156, 31, 167, "post", 2)
    c.rect(15, 156, 18, 167, "post", 3)
    c.rect(30, 156, 31, 167, "post", 1)
    for gx, gy, gl in ((21, 157, 5), (25, 160, 6), (19, 163, 4), (27, 164, 3)):
        for k in range(gl):
            c.put(gx, gy + k, "post", 1)
    c.put(15, 167, "post", 2)
    c.rect(13, 166, 15, 167, "post", 1)
    c.rect(31, 166, 33, 167, "post", 1)
    c.rect(18, 152, 28, 153, "stone", 2)  # foot
    c.rect(18, 152, 28, 152, "stone", 3)
    c.rect(21, 148, 25, 151, "stone", 2)  # waist
    c.rect(21, 148, 22, 151, "stone", 3)
    c.rect(15, 144, 31, 147, "stone", 3)  # face
    c.rect(15, 144, 31, 144, "stone", 4)
    c.rect(15, 147, 31, 147, "stone", 2)
    for k, xe in enumerate((38, 37, 35, 33)):  # the horn
        c.rect(32, 144 + k, xe, 144 + k, "stone", 4 if k == 0 else 3 if k < 3 else 2)
    c.put(14, 145, "stone", 4)
    c.rect(29, 145, 31, 146, "stone", 2)  # firelight on the right of the face
    c.put(32, 145, "amber", 3)
    c.put(32, 146, "amber", 2)
    c.rect(30, 156, 30, 160, "post", 3)


# ---- trough, heap, props -----------------------------------------------------------------------

def trough(c):
    c.rect(102, 146, 120, 146, "post", 3)  # the rim
    c.rect(102, 147, 120, 147, "post", 2)
    RIM_PIX.extend((x, y) for x in range(102, 121) for y in (146, 147))
    c.rect(104, 148, 118, 152, "water", 3)  # the water, a clear highlight and ripple
    c.rect(104, 148, 118, 148, "water", 5)
    c.rect(104, 149, 106, 149, "water", 6)
    c.rect(106, 150, 108, 150, "water", 7)
    c.rect(112, 149, 115, 149, "water", 4)
    c.rect(111, 151, 116, 151, "water", 2)
    c.rect(102, 148, 103, 166, "post", 2)
    c.rect(119, 148, 120, 166, "post", 1)
    for y in range(153, 167):  # wood staves
        for x in range(104, 119):
            k = (x - 104) % 4
            c.put(x, y, "post", 3 if k == 0 else 2 if k in (1, 2) else 1)
    c.rect(104, 153, 118, 153, "post", 1)  # the shadow under the water line
    for yy in (156, 163):  # iron hoops
        c.rect(102, yy, 120, yy, "stone", 2)
        c.rect(102, yy + 1, 120, yy + 1, "stone", 0)
        c.put(103, yy, "stone", 4)
        c.put(110, yy, "stone", 4)
        c.put(117, yy, "stone", 4)
    c.rect(102, 166, 120, 166, "post", 0)
    c.rect(101, 167, 121, 167, "post", 0)


def lump(c, x, y, w, h, kind):
    """A chunky angular lump with chopped corners, lit top left."""
    base = {"coal": ("stone", 1), "ore": ("soil", 3), "rock": ("stone", 3)}[kind]
    for dy in range(h):
        for dx in range(w):
            if (dx in (0, w - 1)) and (dy in (0, h - 1)):
                continue
            r, s = base
            if dy == 0 or dx == 0:
                s += 1
            elif dy == h - 1 or dx == w - 1:
                s -= 1
            if kind == "coal" and dy == 0 and dx == 1:
                r, s = "stone", 3
            c.put(x + dx, y + dy, r, max(0, min(4, s)))
            HEAP_PIX.append((x + dx, y + dy))
    if kind == "ore":  # rust and a metallic fleck
        c.put(x + w - 2, y + 1, "amber", 2)
        c.put(x + 1, y + h - 2, "stone", 3)
    if kind == "coal":
        c.put(x + w - 2, y + 1, "stone", 2)


HEAP_ROWS = (
    ((135, 149, 6, 5, "coal"), (141, 150, 6, 5, "rock")),
    ((130, 154, 6, 6, "coal"), (136, 154, 6, 6, "ore"), (142, 155, 6, 5, "coal")),
    ((127, 160, 6, 6, "ore"), (133, 161, 6, 5, "coal"), (139, 160, 6, 6, "rock"), (145, 161, 5, 5, "ore")),
)


def heap(c):
    for row in HEAP_ROWS:
        for (x, y, w, h, k) in row:
            lump(c, x, y, w, h, k)
    c.rect(127, 166, 149, 167, "stone", 0)
    c.rect(128, 166, 148, 166, "stone", 1)


def embers(c):
    for (ex, ey) in ((133, 165), (144, 159), (139, 153)):
        c.put(ex, ey, "wall", 5)
        c.put(ex + 1, ey + 1, "wall", 3)


def horseshoes(c):
    shape = ((1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (0, 1), (1, 1), (5, 1), (6, 1), (0, 2), (1, 2), (5, 2), (6, 2), (0, 3), (1, 3), (5, 3), (6, 3), (0, 4), (1, 4), (5, 4), (6, 4))
    for (hx, hy) in ((112, 130), (122, 127), (127, 136)):
        for (dx, dy) in shape:
            s = 0
            if dx == 0 and dy in (1, 2):
                s = 2
            c.put(hx + dx, hy + dy, "stone", s)
        for k in range(2, 5):
            c.put(hx + 3, hy + 0, "stone", 3)
        c.put(hx + 3, hy - 1, "stone", 4)  # the nail
        c.put(hx + 3, hy - 2, "stone", 1)
        c.put(hx + 1, hy + 5, "stone", 1)  # a shadow below
        c.put(hx + 5, hy + 5, "stone", 1)



def bars(c):
    """A bundle of iron bar stock leaning against the wall, tied with a strap."""
    for k, (bx, top) in enumerate(((121, 154), (123, 152), (125, 155))):
        for y in range(top, 167):
            c.put(bx, y, "stone", 4 if y == top else 3)
            c.put(bx + 1, y, "stone", 2 if y > top else 3)
    for y in (158, 159):
        c.rect(121, y, 126, y, "bark", 3 if y == 158 else 2)
    c.rect(121, 166, 126, 166, "stone", 1)


def door(c):
    mb.front_door(c, 81, 166, 14, 26, ("post", 2), ("post", 3), ("post", 1), glass_top=False)
    # the lit stone step
    c.rect(78, 165, 97, 165, "stone", 4)
    c.rect(77, 166, 98, 166, "stone", 3)
    c.rect(76, 167, 99, 167, "stone", 2)
    for x in (79, 85, 91, 96):
        c.put(x, 166, "stone", 2)
    for x in (82, 89, 94):
        c.put(x, 167, "stone", 1)
    for x in (78, 97):
        c.put(x, 165, "stone", 3)
    # strap hinges: a long iron strap with a curled end and nail heads
    for yy in (146, 160):
        c.rect(81, yy, 87, yy + 1, "stone", 1)
        c.rect(81, yy, 87, yy, "stone", 2)
        c.put(81, yy - 1, "stone", 2)
        c.put(81, yy + 2, "stone", 2)
        c.put(88, yy, "stone", 1)
        for nx in (82, 85):
            c.put(nx, yy, "stone", 4)
    # the pull ring on a back plate
    c.rect(89, 151, 92, 157, "stone", 1)
    c.rect(89, 151, 89, 157, "stone", 2)
    c.ring(91, 155, 2, "stone", 3)
    c.put(91, 153, "stone", 4)
    c.put(91, 152, "stone", 4)


def peg_cap(c):
    """A leather cap on a wooden peg."""
    c.rect(100, 127, 103, 128, "post", 3)
    c.rect(100, 127, 103, 127, "post", 4)
    c.rect(102, 129, 103, 129, "post", 2)
    for y in range(130, 136):
        t = (y - 130) / 5
        hw = 2.0 + 3.0 * t ** 0.7
        for x in range(int(102 - hw), int(102 + hw) + 1):
            s = 3 if (x < 101 and y < 134) else 1 if x > 103 else 2
            if y == 135:
                s = 1 if x > 101 else 2
            c.put(x, y, "post", s)
    c.rect(96, 136, 107, 136, "post", 1)  # the flat peak
    c.rect(96, 136, 99, 136, "post", 3)
    c.rect(98, 137, 107, 137, "post", 0)
    c.put(102, 130, "gold", 3)  # the button
    c.put(100, 133, "post", 4)  # a stitch
    c.put(104, 134, "post", 0)


CAP_PIX = []
HEAP_PIX = []
RIM_PIX = []


def cap_sign(c):
    """A larger leather cap hung from an iron bracket."""
    c.rect(141, 124, 157, 124, "stone", 3)  # the bracket arm
    c.rect(141, 125, 157, 125, "stone", 1)
    c.rect(141, 124, 141, 131, "stone", 2)
    c.line(141, 131, 148, 125, "stone", 2)
    c.put(145, 126, "stone", 4)
    for hx in (144, 154):  # two short chains to the cap
        c.put(hx, 126, "stone", 3)
        c.put(hx, 127, "stone", 2)
        c.put(hx, 128, "stone", 3)
        c.put(hx, 129, "stone", 2)
    # the crown
    for y in range(130, 146):
        t = (y - 130) / 15
        hw = 6.0 + 4.5 * (1 - (1 - t) ** 2.0) ** 0.5
        for x in range(int(149 - hw), int(149 + hw) + 1):
            s = 2
            if x < 149 - hw * 0.45 and y < 141:
                s = 3
            elif x > 149 + hw * 0.5:
                s = 1
            if y < 132 and x > 150:
                s = 2
            if x == int(149 + hw):
                s = 0
            c.put(x, y, "post", s)
            CAP_PIX.append((x, y))
    c.rect(139, 143, 158, 144, "post", 1)  # the band
    c.rect(139, 143, 148, 143, "post", 3)
    c.rect(139, 144, 158, 144, "post", 0)
    for k in range(5):  # the peak (brim) jutting to the left
        c.rect(131 + k, 145 + (k // 3), 147 - k * 0, 145 + (k // 3), "post", 1)
    c.rect(131, 145, 147, 145, "post", 2)
    c.rect(131, 145, 143, 145, "post", 3)
    c.rect(132, 146, 148, 146, "post", 1)
    c.rect(133, 147, 148, 147, "post", 0)
    c.put(149, 130, "gold", 3)  # the button
    c.put(149, 131, "gold", 2)
    for x in (143, 146, 152, 155):  # stitches along the seams and the band
        c.put(x, 141, "post", 4)
    for y in (134, 138):
        c.put(149, y, "post", 0)
        c.put(148, y + 1, "post", 0)
    c.rect(150, 133, 152, 133, "post", 3)
    c.rect(137, 147, 156, 148, "stone", 1)  # the cap's shadow on the wall
    c.rect(139, 149, 150, 149, "stone", 1)


# ---- winter ------------------------------------------------------------------------------------

def round_snow(out, pix, x0, x1, maxdepth):
    """Snow on the topmost pixel of each column of an object (pix is its pixel list): deep in the
    middle, thin at the ends, a bright top and a soft bottom row."""
    S7, S6, S5, S4 = (I[("lawn", k)] for k in (7, 6, 5, 4))
    mid = (x0 + x1) / 2.0
    for x in range(x0, x1 + 1):
        ys = sorted(y for (px_, y) in pix if px_ == x)
        if not ys:
            continue
        top = ys[0]
        t = (x - x0 + 0.5) / (x1 - x0 + 1)
        d = min(len(ys), max(1, int(round(maxdepth * math.sin(math.pi * t) ** 0.6))))
        for k in range(d):
            y = top + k
            out[y, x] = (S5 if x < mid else S4) if k == d - 1 and d > 1 else (S7 if x < mid else S6)
            if k == 0:
                out[y, x] = S7
        if d > 1 and top > 0:
            out[top - 1, x] = S7 if 0 < t < 1 and d > 2 else out[top - 1, x]


def winter_snow(a, m):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S6, S5, S4 = (I[("lawn", k)] for k in (7, 6, 5, 4))
    mm = m
    snow = np.zeros((h, w), bool)
    for y in range(TOP, FACE - 3):
        for x in range(w):
            if not mm[y, x] or ramp(x, y) in ("stone", "lawn"):
                continue
            thick = 1.4 + 5.2 * max(0.0, 1 - (y - TOP) / 52.0) ** 1.5
            dist = 99.0
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (-1, -1), (1, -1)):
                k = 1
                while k < 9:
                    xx, yy = x + dx * k, y + dy * k
                    if not (0 <= yy < h and 0 <= xx < w) or not mm[yy, xx]:
                        break
                    k += 1
                dist = min(dist, k * (1.0 if dx == 0 or dy == 0 else 0.8))
            if dist <= thick:
                snow[y, x] = True
    for _ in range(2):
        p = np.pad(snow, 1)
        n = sum(p[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        pm = np.pad(~mm, 1)
        out_n = sum(pm[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        snow = mm & ((n + out_n >= 5) | (snow & (n + out_n >= 4)))
    for y in range(h):
        for x in range(w):
            if ramp(x, y) in ("stone", "lawn"):
                snow[y, x] = False
    for y in range(h):
        for x in range(w):
            if not snow[y, x]:
                continue
            below = snow[y + 1, x] if y + 1 < h else False
            left_lit = x < CX
            if not below:
                s = S5 if left_lit else S4
            elif not (y > 0 and mm[y - 1, x]) or not snow[y - 1, x]:
                s = S7
            else:
                s = S7 if left_lit else S6
            out[y, x] = s
    # a dusting on the earth face: stone tops and a few layer ledges
    rng = np.random.default_rng(31)
    for y in range(FACE + 3, BASE - 1):
        for x in range(26, 151):
            if not mm[y, x] or ramp(x, y) not in ("soil", "stone"):
                continue
            if ramp(x, y - 1) == "soil" and ramp(x, y) == "stone" and rng.random() < 0.8:
                out[y, x] = S5
            elif ramp(x, y) == "soil" and px.STEP_OF[a[y, x]] == 4 and rng.random() < 0.18:
                out[y, x] = S5
    # the eave: snow piled on its two exposed ends against the mound, and a rounded drip of
    # snow under the turf fringe along the eave's top course
    for side in (-1, 1):
        for x in range(0, 24) if side < 0 else range(W - 1, W - 25, -1):
            hw = half_width(BASE)
            edge = CX + side * hw
            gap = (edge - x) * (-side)  # distance from the mound edge, outwards
            if gap < -1:
                continue
            depth = int(round(5 * max(0.0, 1 - max(gap, 0) / 20.0) ** 0.8)) + (1 if gap < 6 else 0)
            for d in range(depth):
                y = 101 - d + 1
                if 0 <= y < h and (out[y, x] == 0 or ramp(x, y) in ("stone", None)):
                    out[y, x] = S7 if d == depth - 1 else (S6 if side > 0 else S5) if d == 0 else S7
    for x in range(int(CX - half_width(BASE)) + 2, int(CX + half_width(BASE))):
        if ramp(x, 102) == "stone":
            depth = 2 + int(round(0.6 + 0.9 * math.sin(x * 0.35)))
            for d in range(depth):
                out[102 + d, x] = S7 if d < depth - 1 else S5
    # rounded snow on the sign's cap, the trough rim and the heap
    round_snow(out, CAP_PIX, 131, 158, 3)
    round_snow(out, RIM_PIX, 102, 120, 2)
    round_snow(out, HEAP_PIX, 127, 150, 2)
    return out


# ---- assembly ----------------------------------------------------------------------------------

def build(winter):
    c = Canvas(W, H, 33)
    c.winter = winter
    m = mound(c, winter)
    window(c, 30, 92)
    window(c, 146, 92)
    sx, sy = chimney(c, 64, 27, 58, 22, winter)
    eave(c)
    eave_join(c, winter)
    c.masonry(X0, 119, X1, 167, ch=5)
    for px_ in (X0, X1 - 5):
        c.rect(px_, 119, px_ + 5, 167, "stone", 2)
        c.rect(px_, 119, px_, 167, "stone", 4)
        c.rect(px_ + 5, 119, px_ + 5, 167, "stone", 1)
    c.rect(X0, 119, X1, 119, "stone", 1)
    soot(c)
    bay(c, winter)
    trough(c)
    heap(c)
    horseshoes(c)
    bars(c)
    door(c)
    peg_cap(c)
    cap_sign(c)
    if winter:
        c.a = winter_snow(c.a.copy(), m)
    embers(c)
    c.outline()
    smoke(c, sx, sy)
    return c.a.copy()


def review(spring, winter):
    from PIL import Image
    z = 3
    sp = px.to_rgba(spring, px.variant_palette("home"))
    wi = px.to_rgba(winter, px.variant_palette("home-winter"))
    bg = np.array([112, 148, 98, 255], np.uint8)
    out = np.tile(bg, (H + 8, 340, 1))
    for off, im in ((0, sp), (180, wi)):
        reg = out[:H, off : off + 160]
        mk = im[..., 3] > 0
        reg[mk] = im[mk]
    img = Image.fromarray(out).resize((340 * z, (H + 8) * z), Image.NEAREST)
    path = os.path.join(HERE, "..", "build", "review", "sm1b-smithy-3x.png")
    img.save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "smithy.png"))
    px.write_indexed(wi, os.path.join(HERE, "smithy-winter.png"))
    print("wrote smithy and smithy-winter", sp.shape)
    if "--review" in sys.argv:
        review(sp, wi)

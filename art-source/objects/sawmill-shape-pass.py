#!/usr/bin/env python3
"""sawmill-shape-pass: the SW1b shape pass on the Brimmer sawmill (note 126), one shot.

Redraws the SW1 seed (224 by 208, door at x 120, anchor (120, 207); size, anchor and door
position do not change) and keeps the owner's MB3 design: a long turf burrow mound with two
round windows and a chimney, a shingle eave with bargeboard, a plank house end with a carved
door and porch, two open workshop bays (the saw and log piles left, the lumber stack right), a
hat peg and the wide hat sign. The wheel stays outside the lot (note 127). Changes:
  - the mound is the approved ST1b pattern (as the store and smithy), fitted to this loaf: deep
    muted greens lit left, shaded right, tufts, wildflowers, a turf fringe over a rammed earth face
    with stones and roots, a turf fringe and end spill over the eave; winter is the needle ramp
    under a rounded snow cap with the earth only dusted;
  - the chimney is a stone stack in courses with a cap slab and a flue pot (the smithy's);
  - the shingle eaves are staggered courses, lit left, with an eave shadow line;
  - the bays are open timber bays: back wall, beams, posts, a warm interior, sawdust on the floor;
  - the saw is a toothed circular blade in a timber frame with a log on the carriage;
  - the log piles are stacked end-on logs with bark rims and lit end grain rings; the lumber stack
    is planks with lit edges and spacer sticks (winter: snow caps on top only);
  - the house end has a planked porch gable with shingles, a carved door and a lit stone step;
  - a knit cap on the peg, a larger woodsman's hat sign with a rounded winter snow line.
Written once; the two PNGs are the source now and sawmill-seed.py is frozen. Run from art-source/
only to redo the whole pass:
    python3 objects/sawmill-shape-pass.py            (writes sawmill.png and sawmill-winter.png)
    python3 objects/sawmill-shape-pass.py --review   (also build/review/sw1b-sawmill-3x.png)
"""
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

_spec = importlib.util.spec_from_file_location("smithy_pass", os.path.join(HERE, "smithy-shape-pass.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

I = px.INDEX_OF
W, H = 224, 208
CX, TOP, BASE = 108, 44, 123
HALF = 94
FACE = 100
EX0, EX1 = 9, 207  # the eave
X0, X1 = 12, 204  # the frontage
# the smithy helpers read their own globals: point them at this canvas
S.W, S.H = W, H
S.smooth_noise.__defaults__ = (3, (H, W))
Canvas = S.Canvas
smooth_noise = S.smooth_noise


def half_width(y):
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


def lip_of(x):
    return FACE + int(round(2.0 * math.sin(x * 0.31 + 1.0) + 0.8 * math.sin(x * 0.83)))


# ---- the mound (the approved ST1b pattern) -----------------------------------------------------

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
            if (y - FACE - 3) % 7 == 0 or (y - FACE - 3 + int(2 * math.sin(x * 0.2))) % 7 == 0:
                lvl -= 0.9
            elif (y - FACE - 2) % 7 == 0:
                lvl += 0.5
            s = 2 if lvl < 2.3 else 3 if lvl < 3.5 else 4
            if k < 2:
                s = 1
            elif k == 2 and s > 2:
                s -= 1
            if y >= BASE - 2:
                s = 1 if y == BASE else min(s, 2)
            c.put(x, y, "soil", s)
    for _ in range(190):
        x, y = int(rng.integers(20, 197)), int(rng.integers(FACE + 3, BASE - 2))
        if m[y, x]:
            c.put(x, y, "dirt", 1 if rng.random() < 0.6 else 2)
    for (sx, sy, rx, ry) in ((30, 108, 3, 2), (48, 114, 3, 2), (70, 106, 4, 2), (88, 113, 3, 2), (130, 108, 3, 2),
                             (149, 115, 4, 3), (166, 107, 3, 2), (184, 113, 3, 2), (104, 111, 2, 1), (60, 119, 2, 1),
                             (140, 104, 2, 1), (121, 117, 2, 1)):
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
    for (rx0, steps) in ((40, ((0, 3), (1, 3), (0, 3), (-1, 2))), (80, ((0, 2), (-1, 3), (0, 3), (1, 3), (1, 2))),
                         (138, ((0, 3), (1, 2), (0, 3), (-1, 3))), (174, ((0, 2), (1, 3), (0, 3), (-1, 2)))):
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
    for _ in range(420):
        x, y = int(rng.integers(18, 199)), int(rng.integers(TOP + 3, FACE - 2))
        if m[y, x] and m[y + 1, x] and y + 1 < lip[x] and c.ramp_at(x, y) in ("leaf", "turf"):
            cur = px.STEP_OF[c.a[y, x]]
            if c.ramp_at(x, y) == "leaf" and 2 <= cur <= 5:
                c.put(x, y, "leaf", min(cur + 1, 6))
                c.put(x, y + 1, "leaf", max(cur - 1, 1))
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
        for x, y0 in top_edge.items():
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
        flw = ((40, 74, (("bloom", 2), ("cream", 4), ("bloom", 1))), (62, 84, (("fruit", 4), ("bloom", 2), ("cream", 4))),
               (84, 58, (("bloom", 1), ("cream", 4), ("bloom", 2))), (134, 62, (("cream", 4), ("fruit", 4), ("bloom", 2))),
               (160, 78, (("bloom", 2), ("bloom", 1), ("cream", 4))), (186, 86, (("cream", 4), ("bloom", 2), ("cream", 3))),
               (28, 90, (("bloom", 1), ("cream", 4), ("fruit", 4))), (122, 90, (("bloom", 2), ("cream", 4), ("fruit", 4))),
               (100, 80, (("cream", 4), ("bloom", 1), ("bloom", 2))), (172, 62, (("fruit", 4), ("bloom", 2), ("cream", 4))))
        for (fx, fy, cols) in flw:
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx]:
                    c.put(fx + dx, fy + dy, *cols[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    return m


def eave_join(c, winter):
    rng = np.random.default_rng(8)
    lo, hi = int(CX - half_width(BASE)) - 1, int(CX + half_width(BASE)) + 1
    for x in range(lo, hi + 1):
        c.put(x, BASE, "soil", 1)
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


# ---- shingles ----------------------------------------------------------------------------------

def shingle_run(c, x0, x1, y0, courses, seed, maskfn=None, lit_to=None):
    """Staggered courses of shingles: lit top row and left edge, a dark scalloped lower row.
    courses is a list of heights; maskfn(x, y) limits the run (a gable)."""
    rng = np.random.default_rng(seed)
    y = y0
    lit_to = lit_to if lit_to is not None else (x0 + x1) // 2
    for k, ch in enumerate(courses):
        x = x0 - (int(rng.integers(2, 6)) if k % 2 else 0)
        while x <= x1:
            bw = int(rng.integers(6, 10))
            base = int(rng.choice([2, 3, 3, 3, 4]))
            for yy in range(y, y + ch):
                for xx in range(max(x, x0), min(x + bw, x1 + 1)):
                    if maskfn and not maskfn(xx, yy):
                        continue
                    s = base
                    if xx < lit_to - 40:
                        s = min(s + 1, 5)
                    elif xx > lit_to + 40:
                        s = max(s - 1, 1)
                    if yy == y:
                        s = min(s + 1, 6)
                    if yy == y + ch - 1:
                        s = 1 if (xx - x) % bw not in (0, bw - 1) else 2
                    elif yy == y + ch - 2 and bw > 6:
                        s = max(1, s - 1)
                    if xx == x:
                        s = 1
                    elif xx == x + 1 and yy > y and yy < y + ch - 1:
                        s = min(s + 1, 6)
                    c.put(xx, yy, "shingle", s)
            x += bw
        y += ch
    return y


def eave(c):
    y = shingle_run(c, EX0, EX1, 124, (4, 4, 4, 3), 21)
    c.rect(EX0, y, EX1, y + 1, "shingle", 0)  # the eave shadow line
    c.rect(EX0, y + 2, EX1, y + 2, "post", 1)
    c.rect(EX0, 139, EX1, 140, "post", 2)
    c.rect(EX0, 139, EX1, 139, "post", 4)
    mb.bargeboard(c, EX0, EX1, 141)


# ---- bays --------------------------------------------------------------------------------------

BAYS = ((18, 85), (157, 198))
FLOOR = 196
PILE_PIX = []
LUM_PIX = []
HAT_PIX = []
PEG_PIX = []
ARM_PIX = []


def bay_shell(c, xa, xb, seed):
    rng = np.random.default_rng(seed)
    n = smooth_noise(seed, 2)
    cxm = (xa + xb) / 2
    for y in range(154, FLOOR):
        for x in range(xa, xb + 1):
            k = (x - xa) % 5
            warm = 1.0 - abs(x - cxm) / ((xb - xa) / 2.0) * 0.6
            lvl = (y - 154) / (FLOOR - 154) * 2.2 + warm * 1.2 + (n[y, x] - 0.5) * 1.0
            if k == 4:
                c.put(x, y, "post", 0)
            else:
                s = 1 if lvl < 1.7 else 2 if lvl < 2.9 else 3
                c.put(x, y, "soil", s)
            if k == 4 and 168 < y < 192 and (x * 7 + y) % 13 == 0:  # light through a board gap
                c.put(x, y, "amber", 2)
    # the lintel beam, a back beam and a shaded gap under them
    for y in range(154, 160):
        for x in range(xa, xb + 1):
            c.put(x, y, "post", 0 if y < 157 else 1)
    c.rect(xa, 160, xb, 161, "post", 2)
    c.rect(xa, 160, xb, 160, "post", 3)
    c.rect(xa, 162, xb, 162, "post", 0)
    for x in range(xa + 6, xb, 14):  # rafters running to the back wall
        c.rect(x, 154, x + 1, 159, "post", 1)
    # the floor: sawdust, with a shadow where it meets the wall
    c.rect(xa, FLOOR, xb, FLOOR, "post", 0)
    for y in range(FLOOR + 1, 208):
        for x in range(xa, xb + 1):
            r = rng.random()
            s = 4 if r < 0.45 else 3 if r < 0.8 else 5
            if y == FLOOR + 1:
                s = 2
            c.put(x, y, "siding", s)
            if rng.random() < 0.06:
                c.put(x, y, "cream", 3)


def timber_posts(c):
    for px_ in (X0, 86, 151, 199):
        mb.carved_post(c, px_, 148, 207)
    # the lintel across the bays: carved, pierced, with corner braces
    for (xa, xb) in ((X0, 91), (151, X1)):
        c.rect(xa, 148, xb, 153, "post", 2)
        c.rect(xa, 148, xb, 148, "post", 4)
        c.rect(xa, 149, xb, 149, "post", 3)
        c.rect(xa, 153, xb, 153, "post", 0)
        c.rect(xa, 152, xb, 152, "post", 1)
        for k in range((xb - xa) // 12):
            c.rect(xa + 8 + k * 12, 150, xa + 11 + k * 12, 151, "post", 4)
    for (bx, d) in ((18, 1), (85, -1), (157, 1), (198, -1)):  # corner braces
        for k in range(9):
            for w in range(2):
                c.put(bx + d * k - (0 if d > 0 else 1) + w * 0, 154 + k, "post", 3 if w == 0 else 1)
                c.put(bx + d * (k + 1) - (0 if d > 0 else 1), 154 + k, "post", 1)


def log_end(c, cx, cy, r=4, pile=None):
    """An end-on log: a thin bark rim, wide lit end grain with rings, a dark pith."""
    ri = r - 1.1
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            d = math.hypot(x - cx, y - cy)
            if d > r + 0.35:
                continue
            if pile is not None:
                pile.append((x, y))
            lit = (x - cx) + (y - cy) < 1
            if d > ri:
                s = 3 if (x - cx) + (y - cy) < -1 else 1 if (x - cx) + (y - cy) > r * 0.5 else 2
                c.put(x, y, "bark", s)
            else:
                ring = int(d * 1.15) % 2 == 0
                s = (6 if ring else 5) if lit else (4 if ring else 3)
                if d < 1.2:
                    s = 2
                c.put(x, y, "siding", s)
    c.put(cx, cy, "siding", 1)
    c.put(cx - r + 1, cy - 1, "bark", 4)  # a bark highlight


def log_pile(c, x0, yb, rows, r=4):
    """A stack: the bottom row has rows[0] logs, each row above sits in the gaps."""
    sp = 2 * r
    for ri, n in enumerate(rows):
        y = yb - ri * (sp - 1)
        xs = x0 + ri * r
        for k in range(n):
            log_end(c, xs + k * sp, y, r, PILE_PIX)


def saw(c):
    bx, by, R = 40, 168, 10
    # the frame: two uprights, a crossbeam and an arbor bracket
    for ux in (24, 54):
        c.rect(ux, 160, ux + 3, 195, "post", 3)
        c.rect(ux, 160, ux, 195, "post", 4)
        c.rect(ux + 3, 160, ux + 3, 195, "post", 1)
    c.rect(22, 156, 59, 159, "post", 3)
    c.rect(22, 156, 59, 156, "post", 4)
    c.rect(22, 159, 59, 159, "post", 1)
    c.rect(28, 160, 53, 160, "post", 1)
    # the carriage: rails, legs, a log on it
    c.rect(18, 180, 85, 181, "post", 4)
    c.rect(18, 182, 85, 185, "post", 2)
    c.rect(18, 185, 85, 185, "post", 0)
    for lx in (22, 80):
        c.rect(lx, 186, lx + 3, FLOOR + 3, "post", 2)
        c.rect(lx, 186, lx, FLOOR + 3, "post", 3)
    for y in range(172, 180):  # a side-on log: lit top, bark furrows
        t = (y - 172) / 7.0
        s = 4 if t < 0.2 else 3 if t < 0.6 else 2 if t < 0.85 else 1
        for x in range(46, 85):
            ss = s
            if (x * 5 + y * 3) % 11 == 0:
                ss = max(0, s - 1)
            c.put(x, y, "bark", ss + 1 if ss < 5 else ss)
    c.rect(46, 171, 84, 171, "bark", 1)
    c.rect(46, 180, 84, 180, "bark", 0)
    for (fx, fy) in ((60, 175), (70, 177), (77, 174)):  # knots and bark flecks
        c.put(fx, fy, "bark", 1)
        c.put(fx + 1, fy, "bark", 2)
    c.put(84, 176, "bark", 1)
    for y in range(172, 180):  # the sawn end: a lit ring face and the kerf in the blade
        for x in range(46, 49):
            c.put(x, y, "siding", 6 if x == 46 else 5)
    c.put(46, 175, "siding", 3)
    # the blade: a toothed disc with slots, a hub and an arbor
    c.disc(bx, by, R, "stone", 3)
    for y in range(by - R, by + R + 1):
        for x in range(bx - R, bx + R + 1):
            d = math.hypot(x - bx, y - by)
            if d <= R + 0.4:
                s = 4 if (x - bx) + (y - by) < -3 else 2 if (x - bx) + (y - by) > 4 else 3
                if d > R - 1.2:
                    s = min(4, s + 1) if (x - bx) + (y - by) < 0 else max(1, s - 1)
                c.put(x, y, "stone", s)
    for a in range(0, 360, 20):  # teeth
        t = math.radians(a)
        for rr in (R + 1, R + 2):
            x, y = round(bx + rr * math.cos(t)), round(by + rr * math.sin(t))
            c.put(x, y, "stone", 3 if rr == R + 1 else 4 if math.cos(t) + math.sin(t) < 0.4 else 2)
        for k in (1, 2):
            t2 = t + math.radians(8 * k)
            x, y = round(bx + (R + 0.4) * math.cos(t2)), round(by + (R + 0.4) * math.sin(t2))
            c.put(x, y, "stone", 1)
    for a in (30, 150, 270):  # slots
        t = math.radians(a)
        for rr in (4, 5, 6, 7):
            c.put(round(bx + rr * math.cos(t)), round(by + rr * math.sin(t)), "stone", 1)
    c.disc(bx, by, 2, "stone", 4)
    c.put(bx, by, "stone", 0)
    c.put(bx - 1, by - 1, "stone", 4)
    c.rect(bx - 1, 160, bx + 1, by - 2, "post", 2)  # the arbor hanger
    c.rect(50, 172, 50, 179, "stone", 0)  # kerf
    for k in range(5):  # sawdust spray and a heap
        c.put(52 + k * 2, 188 - (k % 2), "cream", 3)
    for dx in range(-9, 10):
        h_ = max(0, 4 - abs(dx) // 2)
        for k in range(h_):
            c.put(40 + dx, FLOOR + 3 - k, "siding", 6 if (dx < 0 and k == h_ - 1) else 5)
            if k == h_ - 1:
                c.put(40 + dx, FLOOR + 3 - k, "cream", 3 if dx < 2 else 2)


def left_bay_logs(c):
    log_pile(c, 25, 202, (4, 3, 2), r=5)
    log_pile(c, 71, 202, (2, 1), r=5)


def right_bay(c):
    # leaning boards on the back wall
    for k in range(5):
        x = 160 + k * 4
        for y in range(166, 196):
            xx = x + (196 - y) // 14
            c.put(xx, y, "siding", 4 if y % 9 else 2)
            c.put(xx + 1, y, "siding", 3)
            c.put(xx + 2, y, "siding", 1)
        c.put(x + 2, 166, "siding", 6)
    # a chopping stump with an axe
    sx0, sx1 = 161, 172
    c.rect(sx0, 190, sx1, 191, "post", 4)
    c.rect(sx0, 192, sx1, 192, "post", 3)
    c.rect(sx0 - 1, 193, sx1 + 1, 206, "post", 2)
    c.rect(sx0 - 1, 193, sx0 + 2, 206, "post", 3)
    c.rect(sx1, 193, sx1 + 1, 206, "post", 1)
    for gy in (196, 200, 204):
        c.rect(sx0 + 4, gy, sx0 + 8, gy, "post", 1)
    c.rect(sx0 + 3, 190, sx0 + 5, 190, "post", 3)
    c.rect(165, 181, 166, 191, "post", 3)  # axe haft
    c.put(165, 181, "post", 4)
    c.rect(163, 180, 168, 183, "stone", 3)  # head
    c.rect(163, 180, 168, 180, "stone", 4)
    c.rect(167, 181, 168, 183, "stone", 2)
    c.rect(162, 181, 162, 183, "stone", 4)
    # the lumber stack: planks with lit edges and spacer sticks, 23 wide, 6 layers
    lx0, lx1 = 176, 198
    for k in range(2):  # base beams
        c.rect(lx0 + 1 + k * 15, 205, lx0 + 5 + k * 15, 207, "post", 1)
    n = smooth_noise(3, 1)
    for layer in range(6):
        y0 = 203 - (layer + 1) * 4 - 0 + 0
        for y in range(y0, y0 + 3):
            for x in range(lx0, lx1 + 1):
                s = 4 if y == y0 else 3 if y == y0 + 1 else 2
                s += 1 if n[y, x] > 0.6 else (-1 if n[y, x] < 0.25 else 0)
                if x == lx0:
                    s = 6
                elif x == lx1:
                    s = 1
                c.put(x, y, "siding", max(1, min(6, s + (1 if y == y0 else 0))))
                LUM_PIX.append((x, y))
        c.rect(lx0, y0 + 3, lx1, y0 + 3, "post", 0 if layer < 5 else 1)  # the spacer gap
        for sx in (lx0 + 3, lx0 + 11, lx1 - 4):  # spacer sticks
            c.rect(sx, y0 + 3, sx + 2, y0 + 3, "post", 3)
        for sx in (lx0 + 7, lx0 + 15):  # a dark knot or end
            c.put(sx, y0 + 1, "siding", 1)
    top = 203 - 6 * 4
    c.rect(lx0, top, lx1, top, "siding", 7)


# ---- sign, peg ---------------------------------------------------------------------------------

def hat_sign(c):
    """A big woodsman's felt hat on a timber arm, hung from two chains: pointed crown, a band with
    a feather, a wide curled brim."""
    ax0, ax1 = 96, 144
    c.rect(ax0, 99, ax1, 100, "post", 3)
    c.rect(ax0, 99, ax1, 99, "post", 4)
    c.rect(ax0, 101, ax1, 101, "post", 1)
    ARM_PIX.extend((x, y) for x in range(ax0, ax1 + 1) for y in (99, 100))
    for hx in (106, 134):
        for y in range(102, 105):
            c.put(hx, y, "stone", 3 if y % 2 else 2)
    cx = 120
    for y in range(104, 117):  # the crown, a little dished at the top
        t = (y - 104) / 12.0
        hw = 6.0 + 3.0 * t
        for x in range(int(cx - hw), int(cx + hw) + 1):
            s = 3
            if x < cx - hw * 0.3:
                s = 4
            elif x > cx + hw * 0.35:
                s = 2
            if x == int(cx + hw):
                s = 1
            if y == 104:
                s = 5 if x < cx else 3
            c.put(x, y, "cloth", s)
            HAT_PIX.append((x, y))
    for y in range(105, 109):  # a crease in the crown
        c.put(cx, y, "cloth", 2)
        c.put(cx + 1, y, "cloth", 1)
    c.rect(cx - 9, 114, cx + 9, 116, "post", 2)  # the band
    c.rect(cx - 9, 114, cx + 9, 114, "post", 4)
    c.rect(cx - 9, 116, cx + 9, 116, "post", 0)
    c.rect(cx + 3, 114, cx + 6, 116, "gold", 3)
    c.rect(cx + 3, 114, cx + 6, 114, "gold", 4)
    for k in range(9):  # the feather
        c.put(cx + 6 + k // 2, 113 - k, "cream", 4 if k % 2 == 0 else 3)
        c.put(cx + 7 + k // 2, 113 - k, "cream", 2)
    c.put(cx + 10, 104, "cream", 4)
    for y, (x0, x1, s) in enumerate(((cx - 18, cx + 18, 3), (cx - 19, cx + 19, 2), (cx - 17, cx + 17, 1))):  # the brim
        c.rect(x0, 117 + y, x1, 117 + y, "cloth", s)
        HAT_PIX.extend((x, 117 + y) for x in range(x0, x1 + 1))
    c.rect(cx - 18, 117, cx - 2, 117, "cloth", 4)
    c.rect(cx - 19, 118, cx - 16, 118, "cloth", 4)
    c.rect(cx + 14, 118, cx + 19, 118, "cloth", 1)
    c.rect(cx - 12, 120, cx + 12, 120, "soil", 1)  # a soft shadow on the earth
    c.rect(cx - 6, 121, cx + 8, 121, "soil", 1)


def knit_cap(c, cx, y0):
    """A knit cap on a peg: a ribbed cuff, a rounded body, a bobble."""
    for y in range(y0, y0 + 7):
        t = (y - y0) / 6.0
        hw = 2.0 + 2.8 * t ** 0.7
        for x in range(int(cx - hw), int(cx + hw) + 1):
            s = 3 if x < cx - hw * 0.3 else 1 if x > cx + hw * 0.4 else 2
            c.put(x, y, "azure", s)
            PEG_PIX.append((x, y))
    c.rect(cx - 5, y0 + 6, cx + 5, y0 + 7, "linen", 3)
    c.rect(cx - 5, y0 + 7, cx + 5, y0 + 7, "linen", 1)
    for x in range(cx - 5, cx + 6, 2):
        c.put(x, y0 + 6, "linen", 4)
    for x in range(cx - 4, cx + 6, 2):
        c.put(x, y0 + 5, "azure", 1)
    c.disc(cx - 1, y0 - 1, 1.5, "linen", 4)
    c.put(cx, y0, "linen", 2)


def peg(c):
    c.rect(95, 183, 99, 184, "post", 3)
    c.rect(95, 183, 99, 183, "post", 4)
    c.rect(98, 185, 99, 185, "post", 1)
    knit_cap(c, 98, 187)


# ---- house end ---------------------------------------------------------------------------------

def house(c):
    hl, hr = 92, 150
    c.planks(hl, 154, hr, 207, "siding", 4, 5, 3, pitch=4, vertical=True)
    c.rect(hl, 154, hl, 207, "post", 4)
    c.rect(hr, 154, hr, 207, "post", 1)
    # the porch gable: staggered shingles under a bargeboard rake, a carved tie beam
    apex, eaves_y = 153, 170
    mid = 120

    def inside(x, y):
        return abs(x - mid) <= (y - apex) * 1.9 + 2

    shingle_run(c, hl - 4, hr + 4, apex, (4, 4, 4, 4, 2), 31, maskfn=inside)
    for y in range(apex, eaves_y + 1):  # the rake boards
        hw = (y - apex) * 1.9 + 2
        for (xx, s) in ((int(mid - hw), 4), (int(mid + hw), 1)):
            for w in range(-1, 2):
                c.put(xx + w, y, "post", s if w == 0 else 3)
    c.rect(hl - 4, eaves_y + 1, hr + 4, eaves_y + 2, "post", 3)
    c.rect(hl - 4, eaves_y + 1, hr + 4, eaves_y + 1, "post", 4)
    c.rect(hl - 4, eaves_y + 3, hr + 4, eaves_y + 3, "post", 0)
    for dx in range(hl - 3, hr + 5, 4):
        c.put(dx, eaves_y + 2, "post", 1)
    c.rect(hl, eaves_y + 4, hr, eaves_y + 5, "siding", 0)  # shade under the roof
    # carved side boards and dentils
    for sx in (94, 142):
        c.rect(sx, 176, sx + 3, 207, "post", 3)
        c.rect(sx, 176, sx, 207, "post", 4)
        c.rect(sx + 3, 176, sx + 3, 207, "post", 1)
        for dy in range(180, 206, 5):
            c.rect(sx + 1, dy, sx + 2, dy + 1, "post", 1)
    mb.door_round(c, 120, 206, ("amber", 3), ("amber", 4), ("amber", 1))
    # carved door: panel lines and a lit lock plate
    for y in range(188, 205, 6):
        c.rect(112, y, 128, y, "amber", 2)
    c.rect(119, 183, 120, 205, "amber", 1)
    # the lit stone step
    c.rect(103, 204, 137, 204, "stone", 4)
    c.rect(102, 205, 138, 205, "stone", 3)
    c.rect(101, 206, 139, 207, "stone", 2)
    for x in (106, 114, 123, 131):
        c.put(x, 205, "stone", 2)
    for x in (110, 119, 128, 135):
        c.put(x, 206, "stone", 1)
    c.rect(101, 207, 139, 207, "stone", 1)
    c.rect(103, 204, 108, 204, "stone", 4)


def porch_snow_pts():
    return [(x, y) for x in range(88, 153) for y in range(153, 171)]


# ---- winter ------------------------------------------------------------------------------------

def winter_snow(a, m, c_unused=None):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S6, S5, S4 = (I[("lawn", k)] for k in (7, 6, 5, 4))
    snow = np.zeros((h, w), bool)
    for y in range(TOP, FACE - 3):
        for x in range(w):
            if not m[y, x] or ramp(x, y) in ("stone", "lawn"):
                continue
            thick = 1.4 + 5.2 * max(0.0, 1 - (y - TOP) / 56.0) ** 1.5
            dist = 99.0
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (-1, -1), (1, -1)):
                k = 1
                while k < 9:
                    xx, yy = x + dx * k, y + dy * k
                    if not (0 <= yy < h and 0 <= xx < w) or not m[yy, xx]:
                        break
                    k += 1
                dist = min(dist, k * (1.0 if dx == 0 or dy == 0 else 0.8))
            if dist <= thick:
                snow[y, x] = True
    for _ in range(2):
        p = np.pad(snow, 1)
        n = sum(p[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        pm = np.pad(~m, 1)
        out_n = sum(pm[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        snow = m & ((n + out_n >= 5) | (snow & (n + out_n >= 4)))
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
            elif not (y > 0 and m[y - 1, x]) or not snow[y - 1, x]:
                s = S7
            else:
                s = S7 if left_lit else S6
            out[y, x] = s
    rng = np.random.default_rng(31)
    for y in range(FACE + 3, BASE - 1):
        for x in range(20, 197):
            if not m[y, x] or ramp(x, y) not in ("soil", "stone"):
                continue
            if ramp(x, y - 1) == "soil" and ramp(x, y) == "stone" and rng.random() < 0.8:
                out[y, x] = S5
            elif ramp(x, y) == "soil" and px.STEP_OF[a[y, x]] == 4 and rng.random() < 0.18:
                out[y, x] = S5
    # the eave: snow piled on its two exposed ends, a rounded drip under the turf fringe, and a
    # thin cap along the front edge of the lower eave courses
    for side in (-1, 1):
        rngx = range(EX0, EX0 + 20) if side < 0 else range(EX1, EX1 - 20, -1)
        for x in rngx:
            edge = CX + side * half_width(BASE)
            gap = (edge - x) * (-side)
            if gap < -1:
                continue
            depth = int(round(5 * max(0.0, 1 - max(gap, 0) / 16.0) ** 0.8)) + (1 if gap < 6 else 0)
            for d in range(depth):
                y = 123 - d + 1
                if 0 <= y < h and (out[y, x] == 0 or ramp(x, y) in ("shingle", None)):
                    out[y, x] = S7 if d == depth - 1 else (S6 if side > 0 else S5) if d == 0 else S7
    for x in range(int(CX - half_width(BASE)) + 2, int(CX + half_width(BASE))):
        if ramp(x, 124) == "shingle":
            depth = 2 + int(round(0.6 + 0.9 * math.sin(x * 0.35)))
            for d in range(depth):
                out[124 + d, x] = S7 if d < depth - 1 else S5
    # the porch gable: a rounded cap along the rake
    for x in range(86, 155):
        for y in range(150, 172):
            if ramp(x, y) in ("shingle", "post") and ramp(x, y - 1) not in ("shingle", "post"):
                dep = 3 if abs(x - 120) < 14 else 2
                for d in range(dep):
                    out[y - 1 + d, x] = S7 if d < dep - 1 else S5
                break
    S_.round(out, ARM_PIX, 96, 144, 2)
    S_.round(out, HAT_PIX, 100, 140, 3)
    S_.round(out, PEG_PIX, 93, 103, 2)
    pile_cols = {}
    for (x, y) in PILE_PIX:
        pile_cols.setdefault(x, []).append(y)
    S_.round(out, [(x, y) for (x, y) in PILE_PIX if x < 60], 18, 60, 3)
    S_.round(out, [(x, y) for (x, y) in PILE_PIX if x >= 60], 62, 86, 3)
    S_.round(out, LUM_PIX, 176, 198, 3)
    # the bay lintel tops carry a little snow on the posts' capitals
    for px_ in (X0, 86, 151, 199):
        for x in range(px_ - 1, px_ + 7):
            if ramp(x, 148) == "post":
                out[147, x] = S7
                out[148, x] = S5 if x > px_ + 2 else S7
    return out


class S_:
    @staticmethod
    def round(out, pix, x0, x1, maxdepth):
        S.round_snow(out, pix, x0, x1, maxdepth)


# ---- assembly ----------------------------------------------------------------------------------

def build(winter):
    for L in (PILE_PIX, LUM_PIX, HAT_PIX, PEG_PIX, ARM_PIX):
        L.clear()
    c = Canvas(W, H, 35)
    c.winter = winter
    m = mound(c, winter)
    window(c, 38, 112)
    window(c, 178, 112)
    sx, sy = S.chimney(c, 99, 22, 58, 18, winter)
    eave(c)
    eave_join(c, winter)
    c.rect(X0, 148, X1, 207, "post", 0)
    for (xa, xb) in BAYS:
        bay_shell(c, xa, xb, 17 + xa)
    saw(c)
    left_bay_logs(c)
    right_bay(c)
    house(c)
    timber_posts(c)
    hat_sign(c)
    peg(c)
    if winter:
        c.a = winter_snow(c.a.copy(), m)
    c.outline()
    S.smoke(c, sx, sy)
    return c.a.copy()


def review(spring, winter):
    from PIL import Image
    z = 3
    sp = px.to_rgba(spring, px.variant_palette("home"))
    wi = px.to_rgba(winter, px.variant_palette("home-winter"))
    bg = np.array([112, 148, 98, 255], np.uint8)
    out = np.tile(bg, (H + 8, 2 * W + 20, 1))
    for off, im in ((0, sp), (W + 16, wi)):
        reg = out[:H, off : off + W]
        mk = im[..., 3] > 0
        reg[mk] = im[mk]
    img = Image.fromarray(out).resize(((2 * W + 20) * z, (H + 8) * z), Image.NEAREST)
    path = os.path.join(HERE, "..", "build", "review", "sw1b-sawmill-3x.png")
    img.save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "sawmill.png"))
    px.write_indexed(wi, os.path.join(HERE, "sawmill-winter.png"))
    print("wrote sawmill and sawmill-winter", sp.shape)
    if "--review" in sys.argv:
        review(sp, wi)

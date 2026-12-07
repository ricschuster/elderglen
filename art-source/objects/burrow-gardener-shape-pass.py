#!/usr/bin/env python3
"""burrow-gardener-shape-pass: the gardener's burrow at standing room (note 126, BG1b then BG2).

BG2 redraws the burrow at 128 by 128 (anchor (72, 127), door x 72, the foot step on the last row; lot
(63, 54), 8 by 6, door tile (67, 59)), as a sibling of BY2c and BR2, from scratch and not scaled. The owner's
MB3 design stays: a turf hill with a roof garden, a round red door, round windows with flower boxes,
cold frames, vegetable beds and now a bench. Changes from BG1b:
  - the earth face (turf lip to the grass bank) is about 40 to 43 px and the round door is 32 tall and
    25 wide, so a person fits; windows are radius 5 with sills 15 px over the bank top;
  - one broad low turf loaf about 40 rows high; both ends are turf slopes in the hill's own greens;
    the light is kept gentle so the right half does not read as a dark half;
  - the roof garden has four tilled rows; the beds, cold frames and bench are grown to person scale
    (beds 21 wide and about 13 tall, frames 14 wide and 14 tall, a bench 20 wide with the seat 13 px up);
  - winter: the needle ramp (frosted teal) under a rounded snow cap; earth flecks use soil and bark.
The two PNGs are the source; burrow-gardener-seed.py is frozen. Run from art-source/ to redo the pass:
    python3 objects/burrow-gardener-shape-pass.py            (writes burrow-gardener.png and -winter)
    python3 objects/burrow-gardener-shape-pass.py --review   (also build/review/bg2-burrow-gardener-3x.png)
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

_spec = importlib.util.spec_from_file_location("br1b", os.path.join(HERE, "burrow-retired-shape-pass.py"))
br = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(br)  # the BR2 helpers: Canvas, chimney, smoke, window, bank, noise

I = px.INDEX_OF
W, H = 128, 128
CX = 72  # the door
HUMP = (72, 52, 42)  # cx, half width, top row: one broad low loaf (BU2d: lower, fuller crown)
FOOT = 122  # the grass bank's nominal top row (ground row 126, step row 127)
BASE = FOOT + 4  # where the hill reaches its full width
LIP = 78  # the turf lip over the earth face
GROUND = 126
ROWS = (49, 57, 65, 72)  # soil row tops of the roof garden
KINDS = ("carrot", "bean", "cabbage", "lettuce")
FRAMES = (43, 88)  # cold frame left edges (14 wide)
CHIM = (101, 62, 76, 8)  # BU2d: x, top, foot row, width: on the hill's right shoulder, drawn over the turf
S = {k: I[("lawn", k)] for k in range(8)}


def half_width(y):
    cx, half, top = HUMP
    t = min(max((y - top) / (BASE - top), 0.0), 1.0)
    n = 3.4  # BU2d: wider at the crown, gentler shoulders
    return half * (1 - (1 - t) ** n) ** (1 / n) + 0.9 * math.sin(y * 0.21 + 2) * min(1, t * 3)


def hill_mask():
    m = np.zeros((H, W), bool)
    for y in range(HUMP[2], FOOT + 6):
        hw = half_width(y)
        for x in range(int(math.ceil(CX - hw)), int(CX + hw) + 1):
            if 0 <= x < W:
                m[y, x] = True
    return m


def lip_of(x):
    return LIP + int(round(1.7 * math.sin(x * 0.23 + 1.0) + 0.9 * math.sin(x * 0.61) + 0.5 * math.sin(x * 1.3)))


def top_of(m, x):
    ys = np.nonzero(m[:, x])[0]
    return int(ys[0]) if len(ys) else 999


# ---- the mound ---------------------------------------------------------------------------------

def mound(c, winter):
    rng = np.random.default_rng(77)
    n1, n2, fn = br.smooth_noise(5, 2), br.smooth_noise(9, 1), br.smooth_noise(13, 2)
    m = hill_mask()
    lip = {x: lip_of(x) for x in range(W)}
    # both ends ease out to the ground: the silhouette widens near the foot, and a turf slope covers
    # each end of the face along a diagonal from the lip down to the bank
    for y in range(58, FOOT + 6):
        xs = np.nonzero(m[y])[0]
        ext = int(round(3 * ((y - 58) / (FOOT + 5 - 58)) ** 1.6))
        m[y, max(0, xs.min() - ext) : xs.min()] = True
        m[y, xs.max() + 1 : xs.max() + 1 + min(ext, W - 1 - xs.max())] = True
    wl = np.zeros((H, W), bool)
    wr = np.zeros((H, W), bool)
    xl, xr = {}, {}
    for y in range(LIP - 2, FOOT + 6):
        sp = min(1.0, max(0.0, (y - LIP) / (FOOT - LIP)))
        xl[y] = 40 - int(round(16 * sp ** 1.15 + (fn[y, 30] - 0.5) * 3))
        xr[y] = 104 + int(round(16 * sp ** 1.15 + (fn[y, 110] - 0.5) * 3))
        for x in range(W):
            if m[y, x] and y >= lip[x] + 1:
                if x < xl[y]:
                    wl[y, x] = True
                elif x > xr[y]:
                    wr[y, x] = True
    wedge = wl | wr
    # the earth face
    for y in range(LIP - 3, FOOT + 6):
        for x in range(W):
            if not m[y, x] or y < lip[x] - 1 or wedge[y, x]:
                continue
            u = (x - CX) / 46
            k = y - lip[x]
            v = (y - LIP) / (FOOT - LIP)
            lvl = 3.0 - 0.9 * u + 0.45 * v + (fn[y, x] - 0.5) * 1.6
            for (ax, ay, ar) in ((CX, 108, 22), (44, 100, 10), (100, 100, 10)):  # darker round the door, windows
                dd = math.hypot((x - ax) * (1.0 if ax != CX else 0.8), y - ay)
                if dd < ar:
                    lvl -= 0.9 * (1 - dd / ar)
            if (y - 84) % 6 == 0 or (y - 84 + int(2 * math.sin(x * 0.2))) % 6 == 0:
                lvl -= 0.9  # a layer line
            elif (y - 85) % 6 == 0:
                lvl += 0.5
            s = 2 if lvl < 2.3 else 3 if lvl < 3.5 else 4
            if k < 2:
                s = 1  # under the turf lip
            elif k < 4 and s > 2:
                s = 2
            c.put(x, y, "soil", s)
    for _ in range(70):  # flecks: soil and bark stay earth coloured in winter
        x, y = int(rng.integers(34, 112)), int(rng.integers(LIP + 3, FOOT))
        if m[y, x] and c.ramp_at(x, y) == "soil" and (rng.random() < 0.35 or not winter):
            c.put(x, y, *(("soil", 4) if rng.random() < 0.5 else ("bark", 3)))
    stones = ((50, 88, 2, 1), (62, 86, 1, 1), (88, 90, 2, 1), (98, 86, 1, 1), (108, 96, 1, 2), (34, 100, 1, 1),
              (114, 110, 2, 1), (30, 112, 2, 1), (96, 114, 2, 1), (52, 116, 1, 1), (46, 92, 1, 2), (104, 106, 1, 1),
              (58, 96, 1, 1), (112, 100, 1, 1), (38, 88, 1, 1), (84, 84, 1, 1))
    for (sx, sy, rx, ry) in stones:
        for y in range(sy - ry - 1, sy + ry + 2):
            for x in range(sx - rx - 1, sx + rx + 2):
                d = ((x - sx) / (rx + 0.5)) ** 2 + ((y - sy) / (ry + 0.5)) ** 2
                if d <= 1.0 and m[y, x] and y >= lip[x] + 3 and not wedge[y, x]:
                    e = (x - sx) / (rx + 0.5) + (y - sy) / (ry + 0.5)
                    s = 4 if e < -0.7 else 2 if e > 0.7 else 3
                    if d > 0.62 and (y > sy or x > sx):
                        s = 1
                    c.put(x, y, "stone", s)
    for (rx0, steps) in ((46, ((0, 2), (1, 2), (0, 2))), (76, ((0, 2), (-1, 2), (0, 2), (1, 2))), (108, ((0, 3), (1, 2), (0, 2))),
                         (58, ((0, 2), (1, 2))), (94, ((0, 3), (-1, 2), (0, 1)))):
        x, y = rx0, lip[rx0]
        for dx, dy in steps:
            for _ in range(dy):
                y += 1
                c.put(x, y, "bark", 3)
                c.put(x + 1, y, "bark", 2)
            x += dx
        c.put(x, y + 1, "bark", 2)
    top = HUMP[2]
    for y in range(top - 2, FOOT + 6):  # the turf: one gentle lighting, lit upper left, moderate shade right
        for x in range(W):
            if not m[y, x] or (y >= lip[x] and not wedge[y, x]):
                continue
            u = (x - CX) / 50
            v = (y - top) / max(1, LIP - top)
            lvl = 3.5 - 1.15 * (0.7 * u + 0.4 * v) + (n1[y, x] - 0.5) * 2.0 + (n2[y, x] - 0.5) * 0.6
            if wedge[y, x]:
                dist = (xl[y] - x) if wl[y, x] else (x - xr[y])
                lvl = 3.9 - 0.5 * min(1.0, dist / 10) + (n1[y, x] - 0.5) * 2.0 + (1.0 if winter else 0.0)
                if dist <= 1:
                    lvl -= 0.8
            r, s = ("leaf", 5) if lvl > 4.6 else ("leaf", 4) if lvl > 3.5 else ("leaf", 3) if lvl > 2.5 else ("leaf", 2) if lvl > 1.5 else ("turf", 2)
            c.put(x, y, r, s)
    for _ in range(110):  # blade strokes
        x, y = int(rng.integers(26, 118)), int(rng.integers(top + 2, LIP - 2))
        if m[y, x] and m[y + 1, x] and y + 1 < lip[x] and c.ramp_at(x, y) in ("leaf", "turf"):
            cur = px.STEP_OF[c.a[y, x]]
            if c.ramp_at(x, y) == "leaf" and 2 <= cur <= 5:
                c.put(x, y, "leaf", min(cur + 1, 6))
                c.put(x, y + 1, "leaf", max(cur - 1, 1))
    for y in range(top, FOOT):  # a soft shaded rim right, a lit rim left
        xs = [x for x in range(W) if m[y, x]]
        if not xs or y >= lip[xs[0]]:
            continue
        lx, rx = xs[0], xs[-1]
        if y < lip[rx - 1]:
            c.put(rx, y, "leaf", 2)
        if y % 3 != 0:
            c.put(lx, y, "leaf", 5)
    for x in range(W):  # the fringe of turf over the earth face
        if not m[lip[x], x] and not m[lip[x] - 1, x]:
            continue
        if rng.random() < 0.7:
            ln = int(rng.integers(1, 5))
            for k in range(ln):
                if m[lip[x] + k, x]:
                    c.put(x, lip[x] + k, "leaf", 3 if k < ln - 1 else 2)
    if not winter:
        for x in range(W):  # short rounded tufts on the silhouette
            if not m[:, x].any():
                continue
            y0 = top_of(m, x)
            if y0 < lip[x] and rng.random() < 0.3:
                for k in range(int(rng.integers(1, 3))):
                    if y0 - 1 - k >= 0:
                        c.put(x, y0 - 1 - k, "leaf", 4 if x < CX else 3)
        for y in range(top + 4, LIP - 4):
            xs = [x for x in range(W) if m[y, x]]
            for side, x0 in ((-1, xs[0]), (1, xs[-1])):
                if rng.random() < 0.3 and 0 <= x0 + side * 2 < W:
                    for k in range(int(rng.integers(1, 3))):
                        c.put(x0 + side * (1 + k), y, "leaf", 4 if side < 0 else 3)
        for (fx, fy, cols3) in ((34, 70, (("bloom", 2), ("cream", 4), ("bloom", 1))), (46, 62, (("fruit", 4), ("bloom", 2), ("cream", 4))),
                                (100, 64, (("cream", 4), ("bloom", 2), ("cream", 3))), (112, 72, (("bloom", 1), ("cream", 4), ("fruit", 3))),
                                (62, 74, (("cream", 4), ("fruit", 4), ("bloom", 2)))):
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx] and fy + dy < lip[fx + dx] - 2:
                    c.put(fx + dx, fy + dy, *cols3[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    return m


# ---- the roof garden ---------------------------------------------------------------------------

def sag(x):
    return int(round(2.2 * ((x - CX) / 48.0) ** 2))


def crop(c, kind, x, y0, k):
    """One plant standing on the row whose soil top is y0 (crops reach up to y0 - 5)."""
    if kind == "carrot":  # a feathery top, a gold shoulder in the soil
        c.put(x, y0, "gold", 2)
        for dy, hw, s in ((-4, 0, 5), (-3, 1, 4), (-2, 1, 4), (-1, 2, 3)):
            for dx in range(-hw, hw + 1):
                c.put(x + dx, y0 + dy, "leaf", s if dx >= 0 or hw == 0 else s + 1)
        c.put(x, y0 - 5 + (k % 2), "leaf", 5)
    elif kind == "bean":  # a cane with leaf pairs and a red flower
        for yy in range(y0 - 5, y0):
            c.put(x, yy, "post", 3)
        c.put(x, y0 - 5, "post", 4)
        for yy, dx in ((y0 - 1, -1), (y0 - 2, 1), (y0 - 3, -1), (y0 - 4, 1)):
            c.put(x + dx, yy, "leaf", 5 if dx < 0 else 3)
            c.put(x + dx * 2, yy, "leaf", 4)
        c.put(x, y0 - 2, "leaf", 4)
        c.put(x, y0 - 4, "leaf", 4)
        if k % 2 == 0:
            c.put(x + 1, y0 - 5, "cloth", 4)
            c.put(x - 1, y0 - 3, "cloth", 3)
    elif kind == "cabbage":  # a round head, folded leaves, a lit crown
        for dy, hw, s in ((-5, 0, 5), (-4, 1, 4), (-3, 2, 4), (-2, 3, 3), (-1, 3, 3)):
            for dx in range(-hw, hw + 1):
                c.put(x + dx, y0 + dy, "crop", s if dx <= 0 else max(2, s - 1))
        c.put(x - 1, y0 - 3, "crop", 5)
        c.put(x, y0 - 4, "crop", 5)
        c.rect(x, y0 - 2, x, y0 - 1, "crop", 2)
        c.put(x + 3, y0 - 1, "crop", 2)
        c.put(x - 3, y0 - 1, "crop", 2)
    else:  # lettuce: a low frilly rosette
        for dx, s in ((-1, 5), (0, 6), (1, 5)):
            c.put(x + dx, y0 - 3, "leaf", s)
        for dx, s in ((-2, 4), (-1, 5), (0, 5), (1, 4), (2, 3)):
            c.put(x + dx, y0 - 2, "leaf", s)
        for dx, s in ((-3, 3), (-2, 4), (-1, 4), (0, 4), (1, 3), (2, 3), (3, 2)):
            c.put(x + dx, y0 - 1, "leaf", s)


def clump(c, x, y0, ramp, k):
    """BU2d: a leafy clump 4 wide and 4 tall standing on the soil row y0, lit upper left."""
    for dy, (xa, xb) in zip((-4, -3, -2, -1), ((0, 1), (-1, 2), (-1, 2), (-1, 2))):
        for dx in range(xa, xb + 1):
            lit = dy + dx
            s_ = 5 if lit <= -4 else 4 if lit <= -2 else 3 if dx < 2 else 2
            c.put(x + dx, y0 + dy, ramp, s_)
    c.put(x - 1, y0 - 1, ramp, 2)
    c.put(x + 2, y0 - 1, ramp, 1)


def roof_crop(c, kind, x, y0, k):
    if kind == "carrot":  # a feathery clump with a gold shoulder in the soil
        clump(c, x, y0, "leaf", k)
        c.put(x + 1, y0 - 5, "leaf", 5)
        c.put(x - 1, y0 - 4 + (k % 2), "leaf", 4)
        c.put(x, y0, "gold", 3)
        c.put(x + 1, y0, "gold", 2)
    elif kind == "bean":  # a darker clump on a cane with red flowers
        clump(c, x, y0, "leaf", k)
        c.rect(x + 1, y0 - 7, x + 1, y0 - 5, "post", 3)
        c.put(x + 1, y0 - 7, "post", 4)
        c.put(x + 2, y0 - 6, "cloth", 4)
        c.put(x - 1, y0 - 3, "cloth", 3)
    elif kind == "cabbage":  # a round blue-green head
        for dy, xa, xb, s_ in ((-4, 0, 1, 5), (-3, -1, 2, 4), (-2, -1, 2, 4), (-1, -1, 2, 3)):
            for dx in range(xa, xb + 1):
                c.put(x + dx, y0 + dy, "crop", s_ if dx <= 0 else s_ - 1)
        c.put(x - 1, y0 - 1, "crop", 2)
        c.put(x + 2, y0 - 1, "crop", 2)
        c.put(x, y0 - 3, "crop", 5)
    else:  # lettuce: a wide light rosette, 4 wide and 3 tall
        for dy, xa, xb in ((-3, 0, 1), (-2, -1, 2), (-1, -1, 2)):
            for dx in range(xa, xb + 1):
                c.put(x + dx, y0 + dy, "leaf", 6 if dy + dx <= -3 else 5 if dx < 1 else 4)
        c.put(x - 2, y0 - 1, "leaf", 3)
        c.put(x + 3, y0 - 1, "leaf", 2)


def roof_garden(c, m, winter):
    cxl = CHIM[0]
    for i, y0 in enumerate(ROWS):
        hw = half_width(y0 - 4) - 5
        xlo, xhi = int(math.ceil(CX - hw)), int(CX + hw)
        # FX1: where the chimney stands the row runs up to it (2 px clear) and takes up again on
        # its far side, so the rows read even round it
        segs = [(xlo, xhi)]
        if CHIM[1] - 8 <= y0 <= CHIM[2] + 2:
            segs = [(xlo, min(xhi, cxl - 3))]
            if xhi - (cxl + CHIM[3] + 3) >= 6:
                segs.append((cxl + CHIM[3] + 3, xhi))
        for xlo, xhi in segs:
            garden_row(c, i, y0, xlo, xhi, winter)


def garden_row(c, i, y0, xlo, xhi, winter):
    if True:
        for x in range(xlo, xhi + 1):
            y = y0 + sag(x)
            edge = min(x - xlo, xhi - x)
            if winter:  # soft snow ridges: a lit crest, a blue shaded furrow
                if edge >= 1:
                    if edge >= 2:
                        c.a[y - 1, x] = S[7]
                    c.a[y, x] = S[6] if x < CX else S[5]
                    c.a[y + 1, x] = S[4] if x < CX else S[3]
                    c.a[y + 2, x] = S[2]
                continue
            c.put(x, y, "soil", 4 if (x + i) % 3 else 3)  # a lit ridge, broken by clods
            c.put(x, y + 1, "soil", 3 if (x // 2 + i) % 3 else 2)
            c.put(x, y + 2, "soil", 2 if x % 4 else 1)  # the furrow, shaded
        if winter:
            return
        pitch = {"carrot": 7, "bean": 8, "cabbage": 8, "lettuce": 7}[KINDS[i]]
        k = 0
        for x in range(xlo + 3 + (i % 2) * 3, xhi - 3, pitch):
            roof_crop(c, KINDS[i], x, y0 + sag(x), k)
            k += 1


# ---- cold frames, beds, bench --------------------------------------------------------------------

def cold_frame(c, fx, winter):
    """A person-scale cold frame: 14 wide, a plank box (rows 119 to 125) under a sloped glass lid."""
    x0, x1 = fx, fx + 13
    c.rect(x0, 119, x1, 125, "post", 3)
    c.rect(x0, 119, x1, 119, "post", 4)
    c.rect(x0, 122, x1, 122, "post", 2)
    c.rect(x0, 125, x1, 125, "post", 1)
    c.rect(x0, 119, x0, 125, "post", 4)
    c.rect(x1, 119, x1, 125, "post", 1)
    c.rect(x0 + 1, 113, x1 - 1, 118, "glass", 1)
    c.rect(x0 + 1, 113, x1 - 1, 113, "glass", 2)
    for k in range(6):  # sky glint on a slant
        c.put(x0 + 2 + k, 118 - k, "glass", 3)
        if k % 2 == 0:
            c.put(x0 + 3 + k, 118 - k, "glass", 3)
    if not winter:
        for x in range(x0 + 2, x1 - 1):  # green showing through
            if (x + fx) % 3:
                c.put(x, 117, "leaf", 3)
            if (x + fx) % 2:
                c.put(x, 118, "leaf", 4)
    c.rect(x0, 112, x1, 112, "post", 4)  # frame: back bar, front bar, a muntin, side rails
    c.rect(x0, 113, x0, 118, "post", 3)
    c.rect(x1, 113, x1, 118, "post", 2)
    c.rect(x0 + 7, 113, x0 + 7, 118, "post", 3)
    c.rect(x0, 118, x1, 118, "post", 2)
    if winter:  # snow on the lid: a rounded hat over the back bar and the upper pane
        c.rect(x0 + 1, 113, x1 - 1, 113, "lawn", 7)  # BU2d: the hat starts under the back bar, clear of the window box
        c.rect(x0 + 1, 114, x1 - 1, 114, "lawn", 6)
        c.rect(x0 + 1, 115, x1 - 1, 115, "lawn", 4)
        c.rect(x0 + 2, 115, x0 + 3, 115, "lawn", 5)
        c.rect(x0 + 7, 113, x0 + 7, 114, "lawn", 5)


def bed(c, y_soil, x0, x1, kind, winter):
    """A raised bed: plank front (3 rows and a foot shade), a soil top (3 rows), crops above."""
    c.rect(x0, y_soil, x1, y_soil + 2, "soil", 3)
    c.rect(x0, y_soil, x1, y_soil, "soil", 4)
    c.rect(x0, y_soil + 3, x1, y_soil + 5, "post", 3)
    c.rect(x0, y_soil + 3, x1, y_soil + 3, "post", 4)
    c.rect(x0, y_soil + 5, x1, y_soil + 5, "post", 2)
    c.rect(x0, y_soil + 6, x1, y_soil + 6, "post", 1)
    c.rect(x0, y_soil + 3, x0, y_soil + 5, "post", 4)
    c.rect(x1, y_soil + 3, x1, y_soil + 5, "post", 1)
    for xx in range(x0 + 5, x1, 6):  # plank joins
        c.rect(xx, y_soil + 4, xx, y_soil + 5, "post", 1)
    c.rect(x0, y_soil - 1, x0, y_soil + 2, "post", 3)  # corner posts rise past the soil
    c.rect(x1, y_soil - 1, x1, y_soil + 2, "post", 2)
    c.put(x0, y_soil - 1, "post", 4)
    if winter:
        c.rect(x0 + 1, y_soil - 1, x1 - 1, y_soil - 1, "lawn", 6)
        c.rect(x0 + 2, y_soil - 2, x1 - 2, y_soil - 2, "lawn", 7)
        c.rect(x0 + 1, y_soil, x1 - 1, y_soil, "lawn", 7)
        c.rect(x0 + 1, y_soil + 1, x1 - 1, y_soil + 1, "lawn", 5)
        c.rect(x0 + 1, y_soil + 2, x1 - 1, y_soil + 2, "lawn", 3)
        c.rect(x0, y_soil - 1, x0, y_soil - 1, "lawn", 7)
        c.rect(x1, y_soil - 1, x1, y_soil - 1, "lawn", 6)
        return
    if kind is None:
        return
    for k, x in enumerate(range(x0 + 3, x1 - 1, 5 if kind != "carrot" else 4)):
        crop(c, kind, x, y_soil + 1, k)


def poles(c, y_soil, xs, winter):
    """Tall bean poles on the upper bed: canes 14 px high with leaf pairs, a string and red flowers."""
    for k, x in enumerate(xs):
        for yy in range(y_soil - 12, y_soil):
            c.put(x, yy, "post", 3)
        c.put(x, y_soil - 12, "post", 4)
        if winter:
            c.put(x, y_soil - 13, "lawn", 7)
            continue
        for j, yy in enumerate(range(y_soil - 2, y_soil - 11, -4)):
            dx = -1 if (j + k) % 2 == 0 else 1
            c.put(x + dx, yy, "leaf", 5 if dx < 0 else 3)
            c.put(x + dx * 2, yy, "leaf", 4)
        if k % 2 == 0:
            c.put(x + 1, y_soil - 10, "cloth", 4)


def bench(c, winter):
    """A plank bench right of the cold frame, back to the wall: seat 18 wide, back 14 (BU2d: 3 px off the window ring), seat 13 px up, back 26 px."""
    x0 = 111
    c.rect(x0, 100, x0 + 1, 125, "post", 3)  # back uprights
    c.rect(x0, 100, x0, 125, "post", 4)
    c.rect(x0 + 12, 100, x0 + 13, 125, "post", 2)
    c.rect(x0 + 12, 100, x0 + 12, 125, "post", 3)
    for (ya, yb) in ((101, 104), (107, 110)):  # slats
        c.rect(x0, ya, x0 + 13, ya, "post", 4)
        c.rect(x0, ya + 1, x0 + 13, yb, "post", 3)
        c.rect(x0, yb, x0 + 13, yb, "post", 2)
        c.rect(x0 + 6, ya, x0 + 6, yb, "post", 2)
    c.rect(x0 - 2, 113, x0 + 15, 113, "post", 4)  # seat: lit top, face, shade
    c.rect(x0 - 2, 114, x0 + 15, 114, "post", 3)
    c.rect(x0 - 2, 115, x0 + 15, 115, "post", 1)
    c.rect(x0, 116, x0 + 1, 125, "post", 2)  # legs
    c.rect(x0 + 12, 116, x0 + 13, 125, "post", 1)
    if winter:
        c.rect(x0 - 1, 112, x0 + 14, 112, "lawn", 7)
        c.rect(x0, 111, x0 + 13, 111, "lawn", 6)
        c.rect(x0 + 2, 99, x0 + 11, 99, "lawn", 7)
        c.rect(x0 + 1, 100, x0 + 11, 100, "lawn", 5)


def door(c):
    cx, base, R = CX, GROUND, 12
    door_body(c, cx, base, R, base - 19, ("cloth", 3), ("cloth", 4), ("cloth", 1), 2)
    cy = base - 19
    c.ring(cx + 6, cy + 8, 2.4, "stone", 4)
    c.put(cx + 6, cy + 6, "stone", 0)
    y1, y2, y3 = base - 1, base, base + 1  # the stone step
    c.rect(cx - 15, y1, cx + 15, y1, "stone", 4)
    c.rect(cx - 15, y2, cx + 15, y2, "stone", 3)
    c.rect(cx - 15, y3, cx + 15, y3, "stone", 2)
    for x in (cx - 15, cx + 15):
        c.put(x, y1, "stone", 3)
        c.put(x, y2, "stone", 2)
        c.put(x, y3, "stone", 1)
    for x in (cx - 8, cx + 1, cx + 10):
        c.put(x, y2, "stone", 1)
        c.put(x, y3, "stone", 1)


def door_body(c, cx, base, R, cy, body, hi, lo, frame):
    """The round plank door as BR2, 2R+1 wide and 32 tall, here in the gardener's red planks."""
    top = cy - R

    def inside(x, y, rr):
        return abs(x - cx) <= rr and (y >= cy or (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr + rr * 0.6)

    for y in range(top - 3, base + 1):
        for x in range(cx - R - 3, cx + R + 4):
            if inside(x, y, R + 2):
                c.put(x, y, "timber", 0)
            if inside(x, y, R + 1):
                c.put(x, y, "timber", frame if x > cx - R else 3)
    for y in range(top, base + 1):
        for x in range(cx - R, cx + R + 1):
            if inside(x, y, R):
                k = (x - (cx - R)) % 5
                c.put(x, y, *(lo if k == 4 else hi if k == 0 else body))
    for yy in (cy - 4, cy + 11):
        for x in range(cx - R, cx - 1):
            if inside(x, yy, R):
                c.put(x, yy, "stone", 1)
                c.put(x, yy + 1, "stone", 0)
        c.put(cx - R + 1, yy, "stone", 3)
        c.put(cx - 4, yy, "stone", 3)


# ---- winter snow -------------------------------------------------------------------------------

def winter_snow(a, m):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    snow = np.zeros((h, w), bool)
    for y in range(HUMP[2] - 2, LIP + 2):
        for x in range(w):
            if not m[y, x] or ramp(x, y) != "needle" or y >= lip_of(x):
                continue
            thick = 2.0 + 3.6 * max(0.0, 1 - (y - 36) / 40.0) ** 1.2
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
        on = sum(pm[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        snow = m & ((n + on >= 5) | (snow & (n + on >= 4)))
    for y in range(h):
        for x in range(w):
            if ramp(x, y) != "needle" or y >= lip_of(x):
                snow[y, x] = False
    for y in range(h):
        for x in range(w):
            if not snow[y, x]:
                continue
            below = snow[y + 1, x] if y + 1 < h else False
            if not below:
                s = S[5] if x < CX else S[4]
            elif not (y > 0 and m[y - 1, x]) or not snow[y - 1, x]:
                s = S[7]
            else:
                s = S[7] if x < CX else S[6]
            out[y, x] = s
    for y in range(HUMP[2] - 2, HUMP[2] + 6):  # any crown pixel the cap missed
        for x in range(w):
            if ramp(x, y) == "needle" and m[y, x]:
                out[y, x] = S[7]
    rng = np.random.default_rng(31)
    for y in range(LIP + 2, FOOT):  # a dusting on the earth: stone tops and a few ledges
        for x in range(w):
            if not m[y, x] or ramp(x, y) not in ("soil", "stone"):
                continue
            if ramp(x, y - 1) == "soil" and ramp(x, y) == "stone" and rng.random() < 0.8:
                out[y, x] = S[5]
            elif ramp(x, y) == "soil" and px.STEP_OF[a[y, x]] == 4 and rng.random() < 0.05:
                out[y, x] = S[5]
    return out


# ---- assembly ----------------------------------------------------------------------------------

def build(winter):
    c = br.Canvas(W, H, 41)
    c.winter = winter
    m = mound(c, winter)
    br.bank(c)
    smk = br.chimney(c, CHIM[0], CHIM[1], CHIM[2], CHIM[3], winter)  # BU2d: on the right shoulder, foot in the turf
    for k, fx in enumerate(range(CHIM[0] - 2, CHIM[0] + CHIM[3] + 2, 2)):
        c.put(fx, CHIM[2] + 1, *(("lawn", 6 if k % 2 else 5) if winter else ("leaf", 4 if k % 2 else 3)))
        c.put(fx + 1, CHIM[2], *(("lawn", 5) if winter else ("leaf", 3)))
        if k % 2 == 0:
            c.put(fx, CHIM[2] - 1, *(("lawn", 6) if winter else ("leaf", 4)))
    if winter:
        c.a = winter_snow(c.a.copy(), m)
    roof_garden(c, m, winter)
    br.window(c, 44, 100, True)
    br.window(c, 100, 100, True)
    door(c)
    mb.hat_peg(c, 90, 104, 2)
    for lx in (11, 20):  # BU2d: one simpler bean bed on legs, pulled in from the left edge, over the carrot bed
        c.rect(lx, 107, lx + 1, 125, "post", 2)
        c.rect(lx, 107, lx, 125, "post", 3)
        c.rect(lx, 125, lx + 1, 125, "post", 1)
    bed(c, 100, 8, 23, None, winter)
    poles(c, 100, (12, 19), winter)
    bed(c, 119, 8, 23, "carrot", winter)
    for fx in FRAMES:
        cold_frame(c, fx, winter)
    bench(c, winter)
    c.outline()
    br.smoke(c, smk[0], smk[1] - 2)
    return c.a.copy()


def review(spring, winter):
    from PIL import Image
    z = 3
    sp = px.to_rgba(spring, px.variant_palette("home"))
    wi = px.to_rgba(winter, px.variant_palette("home-winter"))
    bg = np.array([112, 148, 98, 255], np.uint8)
    out = np.tile(bg, (H + 6, 2 * W + 24, 1))
    for off, im in ((0, sp), (W + 12, wi)):
        reg = out[:H, off : off + W]
        mk = im[..., 3] > 0
        reg[mk] = im[mk]
    img = Image.fromarray(out).resize((out.shape[1] * z, out.shape[0] * z), Image.NEAREST)
    path = os.path.join(HERE, "..", "build", "review", "bg2-burrow-gardener-3x.png")
    img.save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "burrow-gardener.png"))
    px.write_indexed(wi, os.path.join(HERE, "burrow-gardener-winter.png"))
    print("wrote burrow-gardener and burrow-gardener-winter", sp.shape)
    if "--review" in sys.argv:
        review(sp, wi)

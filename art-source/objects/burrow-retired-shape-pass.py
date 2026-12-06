#!/usr/bin/env python3
"""burrow-retired-shape-pass: the BR1b shape pass on the Brimmer retired couple's burrow (note 126).

Redraws the BR1 seed (96 by 88, anchor (56, 87), door x 56; size, anchor and door unchanged).
The owner's MB3 design stays: a deep sunk house under turf with a porch, a round blue door, a
bench, a washing line, a crooked tree and a clipped hedge. Changes:
  - the mound follows the approved store pattern fitted as one broad low turf hill (wider than
    tall, soft double crown): deep muted greens in soft clumps, lit left and shaded right, short
    rounded tufts, wildflowers, a turf fringe over a rammed-earth face (bands, stones, roots);
    winter: the needle ramp (frosted teal) under a rounded snow cap, the earth only dusted (soil
    and bark flecks, never dirt, which turns white in winter);
  - the crooked tree is smaller and stands at the left edge, clear of the mound and its window;
    winter: bare branches with snow on the limbs (no flat crown);
  - the porch roof is shingle courses with light and shade, a thin beam; the deck is boards with
    a back edge, a lit top, seams and a front shadow;
  - one bench (back slats, seat, legs, a cushion); the second bench and the hat peg are gone;
  - the washing line has room: the right window is gone, two garments with folds and pegs;
  - the hedge is three rounded leaf clumps, light on top, dark at the base;
  - the chimney is a sturdy stack in courses with a cap slab, a flue pot and a smoke wisp.
Written once; the two PNGs are the source now and burrow-retired-seed.py is frozen. Run from
art-source/ only to redo the whole pass:
    python3 objects/burrow-retired-shape-pass.py            (writes burrow-retired.png and -winter)
    python3 objects/burrow-retired-shape-pass.py --review   (also build/review/br1b-burrow-retired-3x.png)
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
W, H = 96, 88
CX = 56  # the door
BASE = 86  # where the hill reaches its full width
HUMPS = ((47, 27, 35), (66, 26, 37))  # one broad loaf, a soft saddle
LIP = 64  # the turf lip over the earth face
GROUND = 81  # the grass bank's top row
FOOT = 82  # the face runs to the picture's foot (FOOT + 6)
LEDGE = {"post", "cream", "stone", "timber", "linen", "azure", "shingle", "roof", "cloth"}


class Canvas(mb.C):
    """The mock canvas; in winter the leaf and turf greens are drawn as the needle ramp, which
    survives the winter palette (the leaf ramp turns brown there)."""

    winter = False

    def put(self, x, y, r, s):
        if self.winter and r in ("leaf", "turf"):
            r, s = "needle", max(1, min(6, s))
        super().put(x, y, r, s)


def smooth_noise(seed, passes=3):
    r = np.random.default_rng(seed)
    n = r.random((H, W))
    for _ in range(passes):
        p = np.pad(n, 1, mode="edge")
        n = sum(p[1 + dy : 1 + dy + H, 1 + dx : 1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    return (n - n.min()) / (n.max() - n.min())


def half_width(hump, y):
    cx, half, top = hump
    t = min(max((y - top) / (BASE - top), 0.0), 1.0)
    n = 1.9
    hw = half * (1 - (1 - t) ** n) ** (1 / n)
    return hw + 1.0 * math.sin(y * 0.21 + cx) * min(1, t * 3)


def hump_mask(hump):
    cx, half, top = hump
    m = np.zeros((H, W), bool)
    for y in range(top, FOOT + 6):
        hw = half_width(hump, y)
        for x in range(int(math.ceil(cx - hw)), int(cx + hw) + 1):
            if 0 <= x < W:
                m[y, x] = True
    return m


def lip_of(x):
    return LIP + int(round(1.5 * math.sin(x * 0.31 + 1.0) + 0.7 * math.sin(x * 0.83)))


def top_of(m, x):
    ys = np.nonzero(m[:, x])[0]
    return int(ys[0]) if len(ys) else 999


# ---- the mounds --------------------------------------------------------------------------------

def mound(c, winter):
    rng = np.random.default_rng(77)
    n1, n2, face_noise = smooth_noise(5, 2), smooth_noise(9, 1), smooth_noise(13, 2)
    ms = [hump_mask(h) for h in HUMPS]
    m = ms[0] | ms[1]
    lip = {x: lip_of(x) for x in range(W)}
    # the notch between the humps: the column where the two silhouettes cross
    cols = [x for x in range(W) if ms[0][:, x].any() and ms[1][:, x].any()]
    xv = min(cols, key=lambda x: abs(top_of(ms[0], x) - top_of(ms[1], x)))
    yv = min(top_of(ms[0], xv), top_of(ms[1], xv))
    # the earth face
    for y in range(LIP - 3, FOOT + 6):
        for x in range(W):
            if not m[y, x] or y < lip[x] - 1:
                continue
            u = (x - CX) / 36
            k = y - lip[x]
            v = (y - LIP) / (FOOT - LIP)
            lvl = 3.0 - 0.9 * u - 0.5 * v + (face_noise[y, x] - 0.5) * 1.6
            if (y - 62) % 6 == 0 or (y - 62 + int(2 * math.sin(x * 0.2))) % 6 == 0:
                lvl -= 0.9  # a layer line
            elif (y - 63) % 6 == 0:
                lvl += 0.5
            s = 2 if lvl < 2.3 else 3 if lvl < 3.5 else 4
            if k < 2:
                s = 1  # under the turf lip
            elif k == 2 and s > 2:
                s -= 1
            c.put(x, y, "soil", s)
    # earth flecks: soil and bark stay earth coloured in winter (dirt turns white there)
    for _ in range(40):
        x, y = int(rng.integers(22, 92)), int(rng.integers(LIP + 3, FOOT))
        if m[y, x] and c.ramp_at(x, y) == "soil":
            if rng.random() < 0.5:
                c.put(x, y, "soil", 4)
            else:
                c.put(x, y, "bark", 3)
    # stones in the earth: (cx, cy, rx, ry)
    for (sx, sy, rx, ry) in ((36, 77, 1, 2), (41, 70, 2, 1), (71, 72, 2, 1), (77, 78, 2, 2), (87, 72, 1, 2), (63, 80, 2, 1), (50, 78, 2, 1)):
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
    # roots hanging from the turf lip
    for (rx0, steps) in ((34, ((0, 2), (1, 2), (0, 2))), (72, ((0, 2), (-1, 2), (0, 2), (1, 2))), (89, ((0, 3), (1, 2), (0, 2)))):
        x, y = rx0, lip[rx0]
        for dx, dy in steps:
            for _ in range(dy):
                y += 1
                c.put(x, y, "bark", 3)
                c.put(x + 1, y, "bark", 2)
            x += dx
        c.put(x, y + 1, "bark", 2)
    # the turf: each pixel belongs to the hump whose silhouette is higher in that column
    tops = [[top_of(mm, x) for x in range(W)] for mm in ms]
    for y in range(30, FOOT + 6):
        for x in range(W):
            if not m[y, x] or y >= lip[x]:
                continue
            i = 0 if (tops[0][x] < tops[1][x] and ms[0][y, x]) or not ms[1][y, x] else 1
            cx, half, top = HUMPS[i]
            u = (x - cx) / half
            v = (y - top) / max(1, LIP - top)
            d = 0.75 * u + 0.45 * v
            lvl = 3.4 - 2.2 * d + (n1[y, x] - 0.5) * 2.0 + (n2[y, x] - 0.5) * 0.6
            # the valley: a soft darker crease running down from the notch
            dy = y - yv
            if dy > -2:
                lvl -= 1.0 * math.exp(-(((x - xv) / 3.2) ** 2)) * min(1.0, (dy + 2) / 5) * max(0.0, 1 - dy / 14)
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
    for _ in range(110):
        x, y = int(rng.integers(26, 91)), int(rng.integers(36, LIP - 2))
        if m[y, x] and m[y + 1, x] and y + 1 < lip[x] and c.ramp_at(x, y) in ("leaf", "turf"):
            cur = px.STEP_OF[c.a[y, x]]
            if c.ramp_at(x, y) == "leaf" and 2 <= cur <= 5:
                c.put(x, y, "leaf", min(cur + 1, 6))
                c.put(x, y + 1, "leaf", max(cur - 1, 1))
    # the shaded rim on the right, a lit rim on the left
    for y in range(30, FOOT):
        xs = [x for x in range(W) if m[y, x]]
        if not xs or y >= lip[xs[0]]:
            continue
        lx, rx = xs[0], xs[-1]
        if y < lip[rx - 1]:
            c.put(rx, y, "leaf", 1)
            c.put(rx - 1, y, "leaf", 2)
        if y % 3 != 0:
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
    # tufts on the silhouette, wildflowers, and a few blades in the valley notch
    if not winter:
        for x in range(W):
            if not m[:, x].any():
                continue
            y0 = top_of(m, x)
            if y0 < lip[x] and rng.random() < 0.4:
                ln = int(rng.integers(1, 3))  # BY1c: short rounded tufts, no spiky crown
                for k in range(ln):
                    if y0 - 1 - k >= 0:
                        c.put(x, y0 - 1 - k, "leaf", 4 if x < CX else 3)
        for y in range(37, FOOT - 6):
            xs = [x for x in range(W) if m[y, x]]
            for side, x0 in ((-1, xs[0]), (1, xs[-1])):
                if rng.random() < 0.3:
                    ln = int(rng.integers(1, 3))
                    for k in range(ln):
                        c.put(x0 + side * (1 + k), y, "leaf", 4 if side < 0 else 2)
        for (dx, dy, s) in ((0, -1, 4), (-1, -1, 4), (1, -1, 3)):
            c.put(xv + dx, yv + dy, "leaf", s)
        for (fx, fy, cols3) in ((30, 52, (("bloom", 2), ("cream", 4), ("bloom", 1))), (45, 43, (("fruit", 4), ("bloom", 2), ("cream", 4))),
                                (70, 46, (("cream", 4), ("bloom", 2), ("cream", 3))), (84, 54, (("bloom", 1), ("cream", 4), ("fruit", 3))),
                                (58, 42, (("bloom", 2), ("bloom", 1), ("cream", 4))), (38, 56, (("cream", 4), ("fruit", 4), ("bloom", 2)))):
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx]:
                    c.put(fx + dx, fy + dy, *cols3[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    return m, (xv, yv)


# ---- the stone footing -------------------------------------------------------------------------


def window(c, cx, cy, box):
    r = 4
    # BY1c: a smooth stone ring, shaded by angle (lit upper left, shaded lower right), no notches
    for y in range(cy - r - 3, cy + r + 4):
        for x in range(cx - r - 3, cx + r + 4):
            d = math.hypot(x - cx, y - cy)
            if d > r + 1.45:
                continue
            lit = ((x - cx) + (y - cy)) / max(d, 0.5)
            st = 4 if lit < -0.5 else 2 if lit > 0.5 else 3
            if d > r + 0.75 and lit > 0.0:
                st = 1
            c.put(x, y, "stone", st)
    c.disc(cx, cy, r - 0.8, "timber", 1)
    c.disc(cx, cy, r - 1.5, "glass", 2)
    for y in range(cy, cy + r):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= (r - 1.5) ** 2:
                c.put(x, y, "glass", 1)
    c.put(cx - 2, cy - 2, "glass", 3)
    c.put(cx - 1, cy - 2, "glass", 3)
    c.put(cx - 2, cy - 1, "glass", 3)
    c.rect(cx - r + 1, cy, cx + r - 1, cy, "timber", 3)
    c.rect(cx, cy - r + 1, cx, cy + r - 1, "timber", 3)
    c.put(cx - r + 1, cy, "timber", 4)
    c.put(cx, cy - r + 1, "timber", 4)
    c.rect(cx - r - 1, cy + r + 1, cx + r + 1, cy + r + 1, "stone", 4)
    c.rect(cx - r - 1, cy + r + 2, cx + r + 1, cy + r + 2, "stone", 2)
    if box:
        x0, y0, w = cx - r - 1, cy + r + 3, 2 * r + 3
        c.box(x0, y0, x0 + w - 1, y0 + 2, ("post", 3), ("post", 1), ("post", 4))
        c.rect(x0 + 1, y0 + 1, x0 + w - 2, y0 + 1, "post", 2)
        if not c.winter:
            cols = (("bloom", 2), ("fruit", 4), ("cream", 4), ("cloth", 4))
            for k in range(w):
                c.put(x0 + k, y0 - 1, "leaf", 4 if k % 2 == 0 else 3)
                if k % 2 == 0:
                    c.put(x0 + k, y0 - 2, *cols[(k // 2) % len(cols)])
                    c.put(x0 + k, y0, "leaf", 3)

def chimney(c, x, top, bot, w, winter):
    rng = np.random.default_rng(x * 3 + top)
    y = top + 3
    row = 0
    while y <= bot:
        ch = 4
        xs = [x + (2 if row % 2 else 4)]
        while xs[-1] + 5 < x + w:
            xs.append(xs[-1] + 5)
        for yy in range(y, min(y + ch, bot + 1)):
            for xx in range(x, x + w):
                s = 3 if rng.random() > 0.2 else 4
                if xx == x:
                    s = 4
                elif xx >= x + w - 2:
                    s = 2 if xx == x + w - 2 else 1
                if yy == y + ch - 1:
                    s = 2 if xx < x + w - 2 else 1
                elif yy == y and xx < x + w - 2:
                    s = min(4, s + (1 if xx < x + 4 else 0))
                if xx in xs and yy < y + ch - 1:
                    s = 2
                c.put(xx, yy, "stone", s)
        y += ch
        row += 1
    for xx in range(x, x + w):
        c.put(xx, top + 3, "stone", 1)
    c.rect(x - 1, top, x + w, top, "stone", 4)
    c.rect(x - 1, top + 1, x + w, top + 1, "stone", 3)
    c.rect(x - 1, top + 2, x + w, top + 2, "stone", 2)
    c.put(x + w, top + 1, "stone", 2)
    c.put(x + w, top, "stone", 3)
    c.put(x - 1, top, "stone", 4)
    if winter:
        snow_cap(c, x - 1, x + w, top)
        return (x + w // 2, top - 2)
    c.rect(x + 2, top - 2, x + w - 3, top - 1, "stone", 3)
    c.rect(x + 3, top - 2, x + w - 4, top - 2, "stone", 0)
    c.put(x + 2, top - 1, "stone", 4)
    return (x + w // 2, top - 3)


def snow_cap(c, x0, x1, top):
    c.rect(x0 + 1, top - 1, x1 - 1, top - 1, "lawn", 7)
    c.rect(x0, top, x1, top, "lawn", 7)
    c.rect(x0 + 2, top - 2, x1 - 3, top - 2, "lawn", 7)
    c.rect(x1 - 1, top - 1, x1 - 1, top - 1, "lawn", 6)
    c.put(x1, top, "lawn", 5)
    c.rect(x0 + 1, top + 1, x1 - 1, top + 1, "lawn", 5)
    c.put(x0, top + 1, "lawn", 6)


def smoke(c, cx0, base_y):
    for k in range(4):
        px_ = cx0 + int(round(1.4 * math.sin(k * 0.9 + 1)))
        py = base_y - k * 2
        if py < 0:
            break
        c.put(px_, py, "wool", 5 if k < 2 else 4)
        c.put(px_ + 1, py, "wool", 4)


# ---- the lean-to -------------------------------------------------------------------------------


# ---- winter snow on the hill ---------------------------------------------------------------------

def winter_snow(a, m):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S6, S5, S4 = (I[("lawn", k)] for k in (7, 6, 5, 4))
    snow = np.zeros((h, w), bool)
    for y in range(30, LIP + 2):
        for x in range(w):
            if not m[y, x] or ramp(x, y) != "needle" or y >= lip_of(x):
                continue
            thick = 2.0 + 3.6 * max(0.0, 1 - (y - 32) / 30.0) ** 1.2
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
            if ramp(x, y) != "needle" or y >= lip_of(x):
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
    # a dusting on the earth face: stone tops and a few layer ledges
    rng = np.random.default_rng(31)
    for y in range(LIP + 2, FOOT):
        for x in range(w):
            if not m[y, x] or ramp(x, y) not in ("soil", "stone"):
                continue
            if ramp(x, y - 1) == "soil" and ramp(x, y) == "stone" and rng.random() < 0.8:
                out[y, x] = S5
            elif ramp(x, y) == "soil" and px.STEP_OF[a[y, x]] == 4 and rng.random() < 0.05:
                out[y, x] = S5
    return out, ramp


def snow_props(out, ramp, hill_snow_done=True):
    """Snow on the porch roof, then a rounded hat on each open ledge (bank, hedge, bench, posts)
    and on the bare limbs of the tree."""
    h, w = out.shape
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    # the porch roof: its top two shingle rows under a rounded thick cap
    for x in range(ROOF[0], ROOF[1] + 1):
        e = min(x - ROOF[0], ROOF[1] - x)
        for y in (ROOF[2], ROOF[2] + 1):
            if e == 0 and y == ROOF[2]:
                continue
            out[y, x] = S7 if y == ROOF[2] else S5
        if e >= 2:
            out[ROOF[2] - 1, x] = S7
        if e >= 5:
            out[ROOF[2] - 2, x] = S7
    a = out.copy()
    rp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    for y in range(68, h):
        x = 0
        while x < w:
            if rp(x, y) in ("needle", "post", "cloth", "linen") and rp(x, y - 1) is None:
                x1 = x
                while x1 + 1 < w and rp(x1 + 1, y) in ("needle", "post", "cloth", "linen") and rp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    edge = xx in (x, x1)
                    if not edge or x1 - x < 3:
                        out[y - 1, xx] = S7
                    out[y, xx] = S5 if not edge else out[y, xx]
                x = x1
            x += 1
    for y in range(36, 76):  # the bare limbs of the tree
        for x in range(0, 24):
            if rp(x, y) == "bark" and rp(x, y - 1) is None:
                out[y - 1, x] = S7
    return out


# ---- the porch, bench, line, hedge, tree ---------------------------------------------------------

ROOF = (30, 80, 52)  # x0, x1, top row of the porch roof


def bank(c):
    rng = np.random.default_rng(5)
    for x in range(2, 94):
        top = GROUND + int(round(1.5 + 1.4 * math.sin(x * 0.45) + 0.8 * math.sin(x * 0.17)))
        for y in range(top, 88):
            k = y - top
            s = 3 if k == 0 else 2 if k < 3 else 2
            if x % 5 == 0 and k == 1:
                s = 3
            if y >= 86:
                s = 2 if y == 86 else 1
            c.put(x, y, "leaf", s)
        if rng.random() < 0.45:
            c.put(x, top - 1, "leaf", 3)
            if rng.random() < 0.3:
                c.put(x, top - 2, "leaf", 3)


def tree(c, winter):
    trunk = []
    for k in range(30):
        tx = 10 + int(round(2 * math.sin(k * 0.2))) - k // 10
        wd = 3 if k < 16 else 2
        trunk.append((tx, wd))
        for i in range(wd):
            c.put(tx + i, 87 - k, "bark", 4 if i == 0 else 2 if i == wd - 1 and wd == 3 else 3)
    c.rect(7, 87, 14, 87, "bark", 1)
    c.put(7, 86, "bark", 2)
    c.put(14, 86, "bark", 2)
    top = 87 - 29
    tx = trunk[-1][0]
    limbs = [((tx, top + 2), (tx - 5, top - 6)), ((tx + 1, top + 3), (tx + 9, top - 4)), ((tx, top + 1), (tx + 1, top - 10))]
    if winter:
        limbs += [((tx - 3, top - 3), (tx - 7, top - 9)), ((tx + 5, top - 1), (tx + 8, top - 8)), ((tx + 1, top - 7), (tx + 5, top - 12)),
                  ((tx + 8, top - 4), (tx + 12, top - 6)), ((tx - 4, top - 4), (tx - 6, top - 2))]
    for (p0, p1) in limbs:
        c.line(p0[0], p0[1], p1[0], p1[1], "bark", 3)
        c.line(p0[0] + 1, p0[1], p1[0] + 1, p1[1], "bark", 2)
    if winter:
        return
    for (cx, cy, rad) in ((5, 51, 6), (13, 49, 6), (9, 44, 5), (3, 58, 4), (17, 56, 4)):
        for y in range(cy - rad - 1, cy + rad + 2):
            for x in range(max(0, cx - rad - 1), min(W, cx + rad + 2)):
                d = math.hypot(x - cx, y - cy)
                if d > rad + 0.3:
                    continue
                t = ((x - cx) + (y - cy)) / max(d, 0.5)
                s = 5 if (y - cy) < -rad * 0.55 and x <= cx else 4 if t < -0.45 else 2 if t > 0.55 else 3
                if d > rad - 0.9 and t > 0.1:
                    s = 1 if y > cy else 2
                c.put(x, y, "leaf", s)


def hedge(c):
    for (cx, cy, rad) in ((24, 85, 4.0), (29, 84, 4.4), (33, 85, 3.6)):
        for y in range(int(cy - rad) - 1, 88):
            for x in range(int(cx - rad) - 1, int(cx + rad) + 2):
                d = math.hypot(x - cx, (y - cy) * 1.1)
                if d > rad:
                    continue
                t = ((x - cx) + (y - cy)) / max(d, 0.5)
                s = 4 if (y - cy) < -rad * 0.3 and t < 0.2 else 3 if t < 0.6 else 2
                if y >= 86:
                    s = 1
                c.put(x, y, "leaf", s)
        c.put(cx - 1, int(cy - rad) + 1, "leaf", 5)
        c.put(cx, int(cy - rad), "leaf", 5)


def porch(c):
    x0, x1, y0 = ROOF
    for px_ in (33, 75):  # posts, lit left, shaded right
        c.rect(px_, 62, px_ + 2, 87, "post", 3)
        c.rect(px_, 62, px_, 87, "post", 4)
        c.rect(px_ + 2, 62, px_ + 2, 87, "post", 1)
    # the deck: back edge, lit boards with seams, a front lip and its shadow
    c.rect(32, 83, 78, 83, "post", 2)
    c.rect(32, 84, 78, 84, "post", 4)
    c.rect(32, 85, 78, 85, "post", 3)
    c.rect(32, 86, 78, 86, "post", 2)
    c.rect(32, 87, 78, 87, "post", 1)
    for x in range(36, 78, 7):
        c.rect(x, 84, x, 86, "post", 1)
        c.put(x + 1, 84, "post", 4)
    c.put(32, 84, "post", 4)
    c.rect(32, 83, 32, 87, "post", 4)
    # the roof: courses of shingles, lit left and shaded right, a lit ridge, scalloped edges
    for y in range(y0, y0 + 10):
        k = y - y0
        course, r = k // 3, k % 3
        off = (course % 2) * 3
        for x in range(x0, x1 + 1):
            if (x == x0 or x == x1) and (k == 0 or k == 9):
                continue
            s = (4, 3, 2)[r]
            if (x + off) % 6 == 0 and r < 2:
                s -= 1
            if x > 62:
                s -= 1
            if k == 0:
                s = 4
            if k == 9:
                s = 1
            c.put(x, y, "roof", max(1, min(5, s)))
    c.rect(x0 + 2, y0 + 10, x1 - 2, y0 + 10, "post", 3)  # a thin beam
    c.rect(x0 + 2, y0 + 11, x1 - 2, y0 + 11, "post", 1)
    c.put(x0 + 2, y0 + 10, "post", 4)


def bench(c):
    c.rect(37, 70, 38, 82, "linen", 3)  # back uprights and legs
    c.rect(37, 70, 37, 82, "linen", 4)
    c.rect(42, 70, 43, 82, "linen", 2)
    c.rect(42, 70, 42, 82, "linen", 3)
    for (ya, yb) in ((71, 72), (74, 75)):  # slats
        c.rect(37, ya, 43, ya, "linen", 4)
        c.rect(37, ya + 1, 43, yb, "linen", 3)
        c.rect(40, ya, 40, yb, "linen", 2)
    c.rect(35, 79, 45, 79, "linen", 4)  # seat: lit top, face, shade
    c.rect(35, 80, 45, 80, "linen", 3)
    c.rect(35, 81, 45, 81, "post", 1)
    c.rect(37, 82, 38, 85, "linen", 2)  # legs
    c.rect(42, 82, 43, 85, "post", 1)
    c.rect(38, 77, 43, 78, "cloth", 3)  # a cushion
    c.rect(38, 77, 43, 77, "cloth", 4)
    c.rect(43, 78, 43, 78, "cloth", 2)
    c.put(40, 77, "cloth", 5)


def laundry(c):
    c.rect(82, 70, 83, 87, "post", 3)
    c.rect(82, 70, 82, 87, "post", 4)
    c.rect(93, 70, 94, 87, "post", 2)
    c.rect(93, 70, 93, 87, "post", 3)
    c.line(83, 71, 93, 73, "stone", 3)
    c.line(83, 72, 93, 74, "stone", 1)
    # a shirt: sleeves, body, folds, a lit side, a shaded side
    for x in range(84, 89):
        c.put(x, 73, "linen", 4)
        c.put(x, 74, "linen", 3)
    for y in range(75, 82):
        for x in range(85, 88):
            c.put(x, y, "linen", 4 if x == 85 else 2 if x == 87 else 3)
    c.rect(85, 81, 87, 81, "linen", 1)
    c.rect(86, 76, 86, 79, "linen", 2)  # a fold
    c.rect(84, 74, 84, 75, "linen", 2)
    c.rect(88, 74, 88, 75, "linen", 2)
    # a cloth: a cloth stripe, folds
    for y in range(74, 80):
        for x in range(90, 93):
            c.put(x, y, "cloth", 4 if x == 90 else 2 if x == 92 else 3)
    c.rect(90, 77, 92, 77, "linen", 4)
    c.rect(90, 79, 92, 79, "cloth", 1)
    c.put(91, 75, "cloth", 2)
    for (x, y) in ((84, 72), (88, 72), (90, 73), (92, 73)):  # pegs
        c.put(x, y, "post", 1)
        c.put(x, y + 1, "post", 1)


# ---- assembly ----------------------------------------------------------------------------------

def build(winter):
    c = Canvas(W, H, 43)
    c.winter = winter
    smk = chimney(c, 28, 24, 56, 9, winter)
    m, _ = mound(c, winter)
    bank(c)
    window(c, 26, 71, True)
    tree(c, winter)
    hedge(c)
    porch(c)
    mb.door_round(c, 56, 86, ("azure", 2), ("azure", 3), ("azure", 1))
    bench(c)
    laundry(c)
    if winter:
        out, ramp = winter_snow(c.a.copy(), m)
        c.a = snow_props(out, ramp)
    c.outline()
    smoke(c, smk[0], smk[1] - 2)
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
    path = os.path.join(HERE, "..", "build", "review", "br1b-burrow-retired-3x.png")
    img.save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "burrow-retired.png"))
    px.write_indexed(wi, os.path.join(HERE, "burrow-retired-winter.png"))
    print("wrote burrow-retired and burrow-retired-winter", sp.shape)
    if "--review" in sys.argv:
        review(sp, wi)

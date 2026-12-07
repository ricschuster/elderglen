#!/usr/bin/env python3
"""burrow-retired-shape-pass: the shape pass on the Brimmer retired couple's burrow (note 126).

BR2: redrawn at 128 by 128 with standing room (anchor (72, 127), door x 72; lot 89, 54, 8 by 6, door tile
(93, 59)), following BY2c. Nothing is scaled. The BR1b look stays: a deep sunk house under turf, a porch
with a shingle roof, a round blue door, a bench, a washing line, a crooked tree, a clipped hedge, a
stone chimney. What changed:
  - one broad low turf loaf (soft double crown, no dark valley); both ends ease out to the ground as
    turf slopes in the hill's own greens; the earth face is about 40 rows; the grass bank at its foot;
  - the door is 25 wide and 32 tall (drawn as BY2c's door_body), windows radius 5 with sills 15 px
    over the bank, porch eaves 35 px over the ground, a bench and a rocking chair at person scale,
    the washing line, tree and hedge grown to match;
  - winter: the needle ramp (frosted teal) under a rounded snow cap, the earth only dusted.
The two PNGs are written here (burrow-retired-seed.py is frozen). Run from art-source/:
    python3 objects/burrow-retired-shape-pass.py            (writes burrow-retired.png and -winter)
    python3 objects/burrow-retired-shape-pass.py --review   (also build/review/br2-burrow-retired-3x.png)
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
W, H = 128, 128
CX = 72  # the door
FOOT = 122  # the grass bank's nominal top row (ground row 126, step row 127)
BASE = FOOT + 3  # where the humps reach their full width
HUMPS = ((62, 44, 42), (86, 38, 43))  # (centre x, half width, top y): one broad loaf, a shallow saddle
LIP = 76  # the turf lip over the earth face
GROUND = 126
LEDGE = {"post", "cream", "stone", "timber", "linen", "azure", "shingle", "roof", "cloth"}
ROOF = (38, 104, 78)  # x0, x1, top row of the porch roof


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
    n = 2.5  # BU2d: a lower loaf with fuller shoulders
    hw = half * (1 - (1 - t) ** n) ** (1 / n)
    return hw + 1.0 * math.sin(y * 0.21 + cx) * min(1, t * 3)


def hump_mask(hump):
    cx, half, top = hump
    m = np.zeros((H, W), bool)
    for y in range(top + 1, FOOT + 6):
        hw = half_width(hump, y)
        for x in range(int(math.ceil(cx - hw)), int(cx + hw) + 1):
            if 0 <= x < W:
                m[y, x] = True
    return m


def lip_of(x):
    return LIP + int(round(1.8 * math.sin(x * 0.23 + 1.0) + 0.9 * math.sin(x * 0.61) + 0.5 * math.sin(x * 1.3)))


def top_of(m, x):
    ys = np.nonzero(m[:, x])[0]
    return int(ys[0]) if len(ys) else 999


# ---- the mound ---------------------------------------------------------------------------------

def mound(c, winter):
    rng = np.random.default_rng(77)
    n1, n2, face_noise = smooth_noise(5, 2), smooth_noise(9, 1), smooth_noise(13, 2)
    ms = [hump_mask(h) for h in HUMPS]
    m = ms[0] | ms[1]
    lip = {x: lip_of(x) for x in range(W)}
    # both ends ease out to the ground: the silhouette widens a little near the foot, and a turf slope
    # covers each end of the face along a diagonal that runs from the lip down to the bank
    for y in range(60, FOOT + 6):
        xs = np.nonzero(m[y])[0]
        ext = int(round(3 * ((y - 60) / (FOOT + 5 - 60)) ** 1.6))
        m[y, max(0, xs.min() - ext) : xs.min()] = True
        m[y, xs.max() + 1 : xs.max() + 1 + min(ext, W - 1 - xs.max())] = True
    wl = np.zeros((H, W), bool)
    wr = np.zeros((H, W), bool)
    xl, xr = {}, {}
    for y in range(LIP - 2, FOOT + 6):
        sp = min(1.0, max(0.0, (y - LIP) / (FOOT - LIP)))
        nz = (face_noise[y, 30] - 0.5) * 3
        xl[y] = 34 - int(round(17 * sp ** 1.15 + nz))
        xr[y] = 104 + int(round(19 * sp ** 1.15 + (face_noise[y, 110] - 0.5) * 3))
        for x in range(W):
            if m[y, x] and y >= lip[x] + 1:
                if x < xl[y]:
                    wl[y, x] = True
                elif x > xr[y]:
                    wr[y, x] = True
    wedge = wl | wr
    yv = top_of(m, 74)
    # the earth face
    for y in range(LIP - 3, FOOT + 6):
        for x in range(W):
            if not m[y, x] or y < lip[x] - 1 or wedge[y, x]:
                continue
            u = (x - CX) / 46
            k = y - lip[x]
            v = (y - LIP) / (FOOT - LIP)
            lvl = 3.0 - 0.9 * u + 0.45 * v + (face_noise[y, x] - 0.5) * 1.6
            for (ax, ay, ar) in ((CX, 108, 22), (32, 100, 10)):  # darker round the door and the window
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
    # earth flecks: soil and bark stay earth coloured in winter (dirt turns white there)
    for _ in range(70):
        x, y = int(rng.integers(34, 112)), int(rng.integers(LIP + 3, FOOT))
        keep = rng.random() < 0.35 or not winter
        if keep and m[y, x] and c.ramp_at(x, y) == "soil":
            if rng.random() < 0.5:
                c.put(x, y, "soil", 4)
            else:
                c.put(x, y, "bark", 3)
    # stones in the earth: (cx, cy, rx, ry)
    stones = ((50, 100, 2, 1), (52, 112, 2, 1), (92, 100, 2, 2), (96, 112, 2, 1), (110, 90, 2, 1), (114, 104, 1, 2), (108, 116, 2, 1),
              (104, 98, 2, 1), (45, 108, 2, 1), (46, 118, 2, 1), (36, 90, 1, 1), (56, 96, 1, 1), (88, 94, 2, 1), (97, 120, 1, 1),
              (28, 112, 1, 1), (44, 94, 1, 2), (100, 106, 1, 1), (50, 88, 1, 1))
    for (sx, sy, rx, ry) in stones:
        for y in range(sy - ry - 1, sy + ry + 2):
            for x in range(sx - rx - 1, sx + rx + 2):
                d = ((x - sx) / (rx + 0.5)) ** 2 + ((y - sy) / (ry + 0.5)) ** 2
                if d <= 1.0 and m[y, x] and y >= lip[x] + 3 and not wedge[y, x]:
                    s = 3
                    if (x - sx) / (rx + 0.5) + (y - sy) / (ry + 0.5) < -0.7:
                        s = 4
                    elif (x - sx) / (rx + 0.5) + (y - sy) / (ry + 0.5) > 0.7:
                        s = 2
                    if d > 0.62 and (y > sy or x > sx):
                        s = 1
                    c.put(x, y, "stone", s)
    # roots hanging from the turf lip
    for (rx0, steps) in ((46, ((0, 2), (1, 2), (0, 2))), (76, ((0, 2), (-1, 2), (0, 2), (1, 2))), (108, ((0, 3), (1, 2), (0, 2))),
                         (56, ((0, 2), (1, 2))), (94, ((0, 3), (-1, 2), (0, 1)))):
        x, y = rx0, lip[rx0]
        for dx, dy in steps:
            for _ in range(dy):
                y += 1
                c.put(x, y, "bark", 3)
                c.put(x + 1, y, "bark", 2)
            x += dx
        c.put(x, y + 1, "bark", 2)
    # the turf: one lighting over the whole loaf, a soft bump per crown
    for y in range(30, FOOT + 6):
        for x in range(W):
            if not m[y, x] or (y >= lip[x] and not wedge[y, x]):
                continue
            u = (x - 72) / 48
            v = (y - 42) / max(1, LIP - 42)
            d = 0.75 * u + 0.45 * v
            crown = max(1 - abs(x - 62) / 24, 1 - abs(x - 86) / 24, 0.0)
            lvl = 3.5 - 1.3 * d + 0.35 * crown + (n1[y, x] - 0.5) * 2.0 + (n2[y, x] - 0.5) * 0.6
            if wedge[y, x]:
                dist = (xl[y] - x) if wl[y, x] else (x - xr[y])
                lvl = 3.9 - 0.5 * min(1.0, dist / 10) + (n1[y, x] - 0.5) * 2.0 + (1.0 if winter else 0.0)
                if dist <= 1:
                    lvl -= 0.8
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
        x, y = int(rng.integers(30, 118)), int(rng.integers(38, LIP - 2))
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
            c.put(rx, y, "leaf", 2)
        if y % 3 != 0:
            c.put(lx, y, "leaf", 5)
    # the fringe of turf over the earth face
    for x in range(W):
        if not m[lip[x], x] and not m[lip[x] - 1, x]:
            continue
        if rng.random() < 0.7:
            ln = int(rng.integers(1, 5))
            for k in range(ln):
                if m[lip[x] + k, x]:
                    c.put(x, lip[x] + k, "leaf", 3 if k < ln - 1 else 2)
    # tufts on the silhouette and wildflowers
    if not winter:
        for x in range(W):
            if not m[:, x].any():
                continue
            y0 = top_of(m, x)
            if y0 < lip[x] and rng.random() < 0.3:
                for k in range(int(rng.integers(1, 3))):
                    if y0 - 1 - k >= 0:
                        c.put(x, y0 - 1 - k, "leaf", 4 if x < CX else 3)
        for y in range(46, LIP - 4):
            xs = [x for x in range(W) if m[y, x]]
            for side, x0 in ((-1, xs[0]), (1, xs[-1])):
                if rng.random() < 0.3:
                    for k in range(int(rng.integers(1, 3))):
                        c.put(x0 + side * (1 + k), y, "leaf", 4 if side < 0 else 2)
        for (fx, fy, cols3) in ((40, 68, (("bloom", 2), ("cream", 4), ("bloom", 1))), (58, 54, (("fruit", 4), ("bloom", 2), ("cream", 4))),
                                (90, 56, (("cream", 4), ("bloom", 2), ("cream", 3))), (104, 68, (("bloom", 1), ("cream", 4), ("fruit", 3))),
                                (74, 50, (("bloom", 2), ("bloom", 1), ("cream", 4))), (50, 62, (("cream", 4), ("fruit", 4), ("bloom", 2)))):
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx]:
                    c.put(fx + dx, fy + dy, *cols3[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    return m, (74, yv)


# ---- windows, door, chimney ---------------------------------------------------------------------

def window(c, cx, cy, box):
    r = 5  # BY2c: a little bigger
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


def door_body(c, cx, base, R, cy, body, hi, lo, frame):
    """BR2: the round plank door as BY2c, 2R+1 wide and 32 tall, in the retired burrow's blue planks."""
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
            thick = 2.0 + 3.8 * max(0.0, 1 - (y - 40) / 42.0) ** 1.2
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


def snow_props(out, ramp):
    """Snow on the porch roof, then a rounded hat on each open ledge (bank, hedge, bench, chair,
    posts) and on the bare limbs of the tree."""
    h, w = out.shape
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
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
    for y in range(90, h):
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
    for y in range(40, 100):  # the bare limbs of the tree
        for x in range(0, 32):
            if rp(x, y) == "bark" and rp(x, y - 1) is None:
                out[y - 1, x] = S7
    return out


# ---- the bank, tree, hedge, porch, bench, chair, line ---------------------------------------------

def bank(c):
    rng = np.random.default_rng(5)
    for x in range(4, 125):
        top = FOOT - 1 + int(round(1.4 + 1.4 * math.sin(x * 0.45) + 0.8 * math.sin(x * 0.17)))
        for y in range(top, H):
            k = y - top
            s = 3 if k == 0 else 2
            if x % 5 == 0 and k == 1:
                s = 3
            if y >= 126:
                s = 2 if y == 126 else 1
            c.put(x, y, "leaf", s)
        if rng.random() < 0.45:
            c.put(x, top - 1, "leaf", 3)
            if rng.random() < 0.3:
                c.put(x, top - 2, "leaf", 3)


def tree(c, winter):
    trunk = []
    for k in range(56):
        tx = 10 + int(round(3 * math.sin(k * 0.11))) - k // 16
        wd = 4 if k < 26 else 3
        trunk.append((tx, wd))
        for i in range(wd):
            c.put(tx + i, 126 - k, "bark", 4 if i == 0 else 2 if i == wd - 1 else 3)
    c.rect(5, 126, 16, 126, "bark", 1)
    c.rect(6, 125, 8, 125, "bark", 2)
    c.rect(13, 125, 15, 125, "bark", 2)
    top = 126 - 55
    tx = trunk[-1][0]
    limbs = [((tx, top + 3), (tx - 8, top - 10)), ((tx + 1, top + 4), (tx + 14, top - 7)), ((tx, top + 1), (tx + 2, top - 16))]
    if winter:
        limbs += [((tx - 5, top - 5), (tx - 11, top - 15)), ((tx + 8, top - 2), (tx + 13, top - 14)), ((tx + 2, top - 11), (tx + 8, top - 20)),
                  ((tx + 13, top - 7), (tx + 19, top - 10)), ((tx - 6, top - 6), (tx - 9, top - 3))]
    for (p0, p1) in limbs:
        c.line(p0[0], p0[1], p1[0], p1[1], "bark", 3)
        c.line(p0[0] + 1, p0[1], p1[0] + 1, p1[1], "bark", 2)
    if winter:
        return
    for (cx, cy, rad) in ((7, 56, 9), (20, 52, 10), (12, 42, 8), (3, 68, 6), (25, 64, 6)):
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
    for (cx, cy, rad) in ((21, 121, 7.0), (29, 120, 7.6), (36, 121, 5.6)):
        for y in range(int(cy - rad) - 1, H):
            for x in range(int(cx - rad) - 1, int(cx + rad) + 2):
                d = math.hypot(x - cx, (y - cy) * 1.1)
                if d > rad:
                    continue
                t = ((x - cx) + (y - cy)) / max(d, 0.5)
                s = 4 if (y - cy) < -rad * 0.3 and t < 0.2 else 3 if t < 0.6 else 2
                if y >= 125:
                    s = 1
                c.put(x, y, "leaf", s)
        c.put(cx - 1, int(cy - rad) + 1, "leaf", 5)
        c.put(cx, int(cy - rad), "leaf", 5)
        c.put(cx - 2, int(cy - rad) + 2, "leaf", 5)


def porch(c):
    x0, x1, y0 = ROOF
    for px_ in (40, 100):  # posts, lit left, shaded right
        c.rect(px_, y0 + 6, px_ + 2, 127, "post", 3)
        c.rect(px_, y0 + 6, px_, 127, "post", 4)
        c.rect(px_ + 2, y0 + 6, px_ + 2, 127, "post", 1)
    # the deck: back edge, lit boards with seams, a front lip and its shadow
    c.rect(38, 122, 104, 122, "post", 2)
    c.rect(38, 123, 104, 123, "post", 4)
    c.rect(38, 124, 104, 124, "post", 3)
    c.rect(38, 125, 104, 125, "post", 3)
    c.rect(38, 126, 104, 126, "post", 2)
    c.rect(38, 127, 104, 127, "post", 1)
    for x in range(44, 104, 8):
        c.rect(x, 123, x, 126, "post", 1)
        c.put(x + 1, 123, "post", 4)
    c.rect(38, 122, 38, 127, "post", 4)
    # the roof: courses of shingles, lit left and shaded right, a lit ridge, scalloped edges
    for y in range(y0, y0 + 12):
        k = y - y0
        course, r = k // 3, k % 3
        off = (course % 2) * 3
        for x in range(x0, x1 + 1):
            if (x == x0 or x == x1) and (k == 0 or k == 11):
                continue
            s = (4, 3, 2)[r]
            if (x + off) % 6 == 0 and r < 2:
                s -= 1
            if x > 76:
                s -= 1
            if k == 0:
                s = 4
            if k == 11:
                s = 1
            c.put(x, y, "roof", max(1, min(5, s)))
    c.rect(x0 + 2, y0 + 12, x1 - 2, y0 + 12, "post", 3)  # a thin beam
    c.rect(x0 + 2, y0 + 13, x1 - 2, y0 + 13, "post", 1)
    c.put(x0 + 2, y0 + 12, "post", 4)


def bench(c):
    """A painted bench under the porch left of the door, back to the wall: seat 18 wide (BU2d), 13 px up, back 26 px."""
    x0 = 44
    # FX1: the seat stops at x0 + 13 so it stays clear of the door frame (x 59 and 60)
    c.rect(x0, 100, x0 + 1, 125, "linen", 3)  # back uprights
    c.rect(x0, 100, x0, 125, "linen", 4)
    c.rect(x0 + 12, 100, x0 + 13, 125, "linen", 2)
    c.rect(x0 + 12, 100, x0 + 12, 125, "linen", 3)
    for (ya, yb) in ((101, 103), (106, 108)):  # slats
        c.rect(x0, ya, x0 + 13, ya, "linen", 4)
        c.rect(x0, ya + 1, x0 + 13, yb, "linen", 3)
        c.rect(x0 + 6, ya, x0 + 6, yb, "linen", 2)
    c.rect(x0 - 2, 113, x0 + 13, 113, "linen", 4)  # seat: lit top, face, shade
    c.rect(x0 - 2, 114, x0 + 13, 114, "linen", 3)
    c.rect(x0 - 2, 115, x0 + 13, 115, "post", 1)
    c.rect(x0, 116, x0 + 1, 122, "linen", 2)  # legs
    c.rect(x0 + 12, 116, x0 + 13, 122, "post", 1)
    c.rect(x0 + 1, 110, x0 + 12, 112, "cloth", 3)  # a cushion
    c.rect(x0 + 1, 110, x0 + 12, 110, "cloth", 4)
    c.rect(x0 + 12, 111, x0 + 12, 112, "cloth", 2)
    c.put(x0 + 5, 110, "cloth", 5)


def chair(c):
    """A rocking chair right of the door: back with slats, a seat 13 px up, and a curved runner."""
    x0 = 90
    c.rect(x0 + 1, 100, x0 + 2, 120, "post", 3)
    c.rect(x0 + 1, 100, x0 + 1, 120, "post", 4)
    c.rect(x0 + 7, 100, x0 + 8, 120, "post", 2)
    c.rect(x0 + 7, 100, x0 + 7, 120, "post", 3)
    for (ya, yb) in ((101, 102), (105, 106), (109, 110)):  # slats
        c.rect(x0 + 1, ya, x0 + 8, yb, "post", 3)
        c.rect(x0 + 1, ya, x0 + 8, ya, "post", 4)
    c.rect(x0 - 1, 113, x0 + 9, 113, "post", 4)  # seat
    c.rect(x0 - 1, 114, x0 + 9, 114, "post", 3)
    c.rect(x0 - 1, 115, x0 + 9, 115, "post", 1)
    c.rect(x0 + 1, 111, x0 + 8, 112, "cloth", 3)  # a cushion
    c.rect(x0 + 1, 111, x0 + 8, 111, "cloth", 4)
    c.rect(x0 - 1, 116, x0, 121, "post", 2)  # legs
    c.rect(x0 + 8, 116, x0 + 9, 121, "post", 1)
    for x in range(x0 - 4, x0 + 14):  # the curved runner
        u = (x - (x0 + 4.5)) / 9.0
        y = 124 + int(round(1.6 * u * u))
        c.put(x, y, "post", 3)
        c.put(x, y + 1, "post", 1)
    c.put(x0 - 4, 123, "post", 4)
    c.put(x0 + 13, 123, "post", 2)


def laundry(c):
    c.rect(105, 90, 106, 127, "post", 3)
    c.rect(105, 90, 105, 127, "post", 4)
    c.rect(123, 90, 124, 127, "post", 2)
    c.rect(123, 90, 123, 127, "post", 3)
    c.line(106, 92, 123, 96, "stone", 3)
    c.line(106, 93, 123, 97, "stone", 1)
    # a shirt: sleeves, body, folds, a lit side, a shaded side
    for x in range(108, 117):
        c.put(x, 96, "linen", 4)
        c.put(x, 97, "linen", 3)
    for y in range(98, 112):
        for x in range(109, 116):
            c.put(x, y, "linen", 4 if x == 109 else 2 if x == 115 else 3)
    c.rect(109, 111, 115, 111, "linen", 1)
    c.rect(112, 100, 112, 108, "linen", 2)  # a fold
    c.rect(108, 98, 108, 101, "linen", 2)
    c.rect(116, 98, 116, 101, "linen", 2)
    # a cloth: a cloth stripe, folds
    for y in range(97, 108):
        for x in range(118, 122):
            c.put(x, y, "cloth", 4 if x == 118 else 2 if x == 121 else 3)
    c.rect(118, 101, 121, 101, "linen", 4)
    c.rect(118, 106, 121, 106, "linen", 3)
    c.rect(118, 107, 121, 107, "cloth", 1)
    c.put(119, 99, "cloth", 2)
    for (x, y) in ((109, 94), (115, 95), (118, 95), (121, 96)):  # pegs
        c.put(x, y, "post", 1)
        c.put(x, y + 1, "post", 1)
        c.put(x, y + 2, "post", 1)


def door(c):
    cx, base, R = CX, GROUND, 12
    door_body(c, cx, base, R, base - 19, ("azure", 2), ("azure", 3), ("azure", 1), 2)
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


# ---- assembly ----------------------------------------------------------------------------------

def build(winter):
    c = Canvas(W, H, 43)
    c.winter = winter
    smk = chimney(c, 44, 28, 62, 10, winter)
    m, _ = mound(c, winter)
    bank(c)
    window(c, 32, 100, True)
    tree(c, winter)
    hedge(c)
    porch(c)
    bench(c)
    door(c)
    chair(c)
    laundry(c)
    if winter:
        out, ramp = winter_snow(c.a.copy(), m)
        c.a = snow_props(out, ramp)
        # FX1: the right hill slope was the darkest teal of the three burrows; lift its darkest
        # needle step one step (columns 84 on, hill rows only) to match the gardener's
        for y in range(40, 80):
            for x in range(84, W):
                i = c.a[y, x]
                if i and px.RAMP_OF[i] == "needle" and px.STEP_OF[i] == 2:
                    c.a[y, x] = I[("needle", 3)]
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
    path = os.path.join(HERE, "..", "build", "review", "br2-burrow-retired-3x.png")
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

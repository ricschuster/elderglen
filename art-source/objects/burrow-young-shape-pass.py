#!/usr/bin/env python3
"""burrow-young-shape-pass: the BY1b shape pass on the Brimmer young adults' burrow (note 126).

BY2: redrawn for the 8 by 6 lot (128 by 112, anchor (72, 111), door x 72, lot 32, 38, door tile
(36, 43)): a broader, taller hill, the props spread out. Nothing is scaled. Earlier, BY1b redraws the BY1 seed and
keeps the owner's MB3 design: two lopsided turf humps, a lean-to store on the left, two round
windows, a chimney, a round door, a hat peg and a handcart by the door. Changes:
  - the mounds follow the approved store pattern: deep muted leaf greens in soft clumps, lit left
    and shaded right, tufts on the silhouette, wildflower clusters and a turf fringe over a
    rammed-earth face (soil bands, stones, roots). The two humps are one mask; a turf valley (a
    darker crease with a few tufts) runs down from the notch instead of a hard seam;
  - winter: the greens are drawn as the needle ramp (frosted teal) under a thick rounded snow cap,
    the earth is only dusted; the earth flecks use soil and bark, which stay earth coloured;
  - the chimney is a short stone stack in courses with a cap slab and a flue pot (winter: a
    rounded snow cap);
  - the lean-to stands clear of the low hump: a sloping shingle roof in staggered courses lit on
    the left, two posts, a plank back wall, a barrel, two crates and a sack;
  - the door is a round Brimmer door painted red with a cream arched border and a small flower,
    on a lit stone step; round windows with stone frames, glass, mullions, a flower box on the
    left; a small hat on a peg; a handcart with plank sides, two spoked wheels, a sack and a
    crate; a stone footing in courses with light and joints;
  - winter: rounded snow on the lean-to roof, cart, crates, sack, peg and hat; no speckle.
Written once; the two PNGs are the source now and burrow-young-seed.py is frozen. Run from
art-source/ only to redo the whole pass:
    python3 objects/burrow-young-shape-pass.py            (writes burrow-young.png and -winter)
    python3 objects/burrow-young-shape-pass.py --review   (also build/review/by2c-burrow-young-3x.png)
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
W, H = 128, 128  # BY2c: standing room, 16 rows taller
CX = 72  # the door
FOOT = 121  # the stone footing's top row (ground row 126, step row 127)
BASE = FOOT + 3  # where the humps reach their full width
HUMPS = ((66, 37, 33), (80, 33, 35), (92, 32, 35))  # (centre x, half width, top y): one broad loaf, a shallow saddle (BY2b)
LIP = 76  # the turf lip over the earth face (BY2c: face about 40 to 44 rows)
GROUND = 126
LEDGE = {"post", "cream", "stone", "timber", "linen", "azure", "shingle"}


class Canvas(mb.C):
    """The mock canvas; in winter the leaf and turf greens are drawn as the needle ramp, which
    survives the winter palette (the leaf ramp turns brown there)."""

    winter = False
    ox = 0  # a drawing offset for the props that were laid out for the 96 by 88 picture
    oy = 0

    def put(self, x, y, r, s):
        if self.winter and r in ("leaf", "turf"):
            r, s = "needle", max(1, min(6, s))
        super().put(x + self.ox, y + self.oy, r, s)

    def ramp_at(self, x, y):
        return super().ramp_at(x + self.ox, y + self.oy)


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
    n = 2.5
    hw = half * (1 - (1 - t) ** n) ** (1 / n)
    return hw + 1.0 * math.sin(y * 0.21 + cx) * min(1, t * 3)


def hump_mask(hump):
    cx, half, top = hump
    m = np.zeros((H, W), bool)
    for y in range(top + 1, FOOT + 6):  # BY2b: no one pixel spike on the top row
        hw = half_width(hump, y)
        for x in range(int(math.ceil(cx - hw)), int(cx + hw) + 1):
            if 0 <= x < W:
                m[y, x] = True
    return m


def lip_of(x):
    return LIP + int(round(2.2 * math.sin(x * 0.23 + 1.0) + 1.0 * math.sin(x * 0.61) + 0.6 * math.sin(x * 1.3)))


def top_of(m, x):
    ys = np.nonzero(m[:, x])[0]
    return int(ys[0]) if len(ys) else 999


# ---- the mounds --------------------------------------------------------------------------------

def mound(c, winter):
    rng = np.random.default_rng(77)
    n1, n2, face_noise = smooth_noise(5, 2), smooth_noise(9, 1), smooth_noise(13, 2)
    ms = [hump_mask(h) for h in HUMPS]
    m = ms[0] | ms[1] | ms[2]
    lip = {x: lip_of(x) for x in range(W)}
    # BY2b: the hill's west shoulder comes down over the back of the lean-to (turf only, no earth)
    for x in range(25, 44):
        ht = int(round(11 * math.sqrt(max(0.0, 1 - ((x - 44) / 19) ** 2))))
        for y in range(lip[x] - 1 - ht, lip[x]):
            m[y, x] = True
    # the right end (BY2c): the silhouette eases out to the ground, and a turf slope covers the face's
    # right end along a diagonal that runs from the lip down to the footing's end
    for y in range(60, FOOT + 6):
        xs = np.nonzero(m[y])[0]
        sp = (y - 60) / (FOOT + 5 - 60)
        edge = int(xs.max())
        m[y, edge + 1 : edge + 1 + int(round((126 - 123) * sp ** 1.6))] = True
    wedge = np.zeros((H, W), bool)
    xb = {}
    for y in range(LIP - 2, FOOT + 6):
        sp = min(1.0, max(0.0, (y - LIP) / (FOOT - LIP)))
        xb[y] = 107 + int(round(17 * sp ** 1.15 + (face_noise[y, 110] - 0.5) * 3))
        for x in range(W):
            if m[y, x] and y >= lip[x] + 1 and x > xb[y]:
                wedge[y, x] = True
    # the saddle between the crowns
    xv = 79
    yv = top_of(m, xv)
    # the earth face
    for y in range(LIP - 3, FOOT + 6):
        for x in range(W):
            if not m[y, x] or y < lip[x] - 1 or wedge[y, x]:
                continue
            u = (x - CX) / 40
            k = y - lip[x]
            v = (y - LIP) / (FOOT - LIP)
            lvl = 3.0 - 0.9 * u + 0.45 * v + (face_noise[y, x] - 0.5) * 1.6
            # darker round the door arch and the windows, so they sit in the hill
            for (ax, ay, ar) in ((CX, 108, 22), (48, 99, 10), (100, 96, 10)):
                dd = math.hypot((x - ax) * (1.0 if ax != CX else 0.8), y - ay)
                if dd < ar:
                    lvl -= 0.9 * (1 - dd / ar)
            if (y - 86) % 6 == 0 or (y - 86 + int(2 * math.sin(x * 0.2))) % 6 == 0:
                lvl -= 0.9  # a layer line
            elif (y - 87) % 6 == 0:
                lvl += 0.5
            s = 2 if lvl < 2.3 else 3 if lvl < 3.5 else 4
            if k < 2:
                s = 1  # under the turf lip
            elif k < 4 and s > 2:
                s = 2
            c.put(x, y, "soil", s)
    # earth flecks: soil and bark stay earth coloured in winter (dirt turns white there)
    for _ in range(75):
        x, y = int(rng.integers(34, 120)), int(rng.integers(LIP + 3, FOOT))
        keep = rng.random() < 0.35 or not winter  # BY2b: thin the flecks in winter
        if keep and m[y, x] and c.ramp_at(x, y) == "soil":
            if rng.random() < 0.5:
                c.put(x, y, "soil", 4)
            else:
                c.put(x, y, "bark", 3)
    # stones in the earth: (cx, cy, rx, ry)
    stones = ((40, 99, 1, 2), (60, 84, 2, 1), (84, 100, 2, 2), (94, 99, 2, 1), (116, 97, 1, 2), (54, 100, 2, 1), (110, 90, 2, 1),
              (36, 87, 1, 1), (41, 84, 1, 1), (57, 89, 1, 1), (90, 87, 2, 1), (106, 84, 1, 1), (113, 93, 2, 1), (37, 97, 1, 1), (79, 84, 1, 1), (66, 101, 2, 1))
    stones = tuple((sx, 76 + int(round((sy - 81) * 1.9)), rx, ry) for (sx, sy, rx, ry) in stones) + (
        (44, 112, 2, 1), (60, 117, 2, 1), (88, 112, 1, 2), (98, 118, 2, 1), (108, 106, 2, 2), (50, 106, 1, 1), (100, 82, 2, 1), (46, 89, 1, 1), (82, 90, 1, 1))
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
    for (rx0, steps) in ((41, ((0, 2), (1, 2), (0, 2))), (81, ((0, 2), (-1, 2), (0, 2), (1, 2))), (104, ((0, 3), (1, 2), (0, 2))),
                         (52, ((0, 2), (1, 2))), (95, ((0, 3), (-1, 2), (0, 1))), (112, ((0, 2), (-1, 3)))):
        x, y = rx0, lip[rx0]
        for dx, dy in steps:
            for _ in range(dy):
                y += 1
                c.put(x, y, "bark", 3)
                c.put(x + 1, y, "bark", 2)
            x += dx
        c.put(x, y + 1, "bark", 2)
    # the turf: one lighting over the whole loaf (BY2b), a soft bump per crown, a faint saddle shade
    for y in range(28, FOOT + 6):
        for x in range(W):
            if not m[y, x] or (y >= lip[x] and not wedge[y, x]):
                continue
            u = (x - 78) / 46
            v = (y - 33) / max(1, LIP - 33)
            d = 0.75 * u + 0.45 * v
            crown = max(1 - abs(x - 66) / 22, 1 - abs(x - 92) / 22, 0.0)
            lvl = 3.4 - 2.2 * d + 0.35 * crown + (n1[y, x] - 0.5) * 2.0 + (n2[y, x] - 0.5) * 0.6
            dy = y - yv
            if dy > -1:
                lvl -= 0.35 * math.exp(-(((x - xv) / 5.0) ** 2)) * min(1.0, (dy + 1) / 6) * max(0.0, 1 - dy / 16)
            if wedge[y, x]:
                # BY2c: the slope end takes the loaf's own mid greens, lit softly, a dark line at its edge
                lvl = 3.9 - 0.5 * min(1.0, (x - xb[y]) / 10) + (n1[y, x] - 0.5) * 2.0 + (1.0 if winter else 0.0)
                if x <= xb[y] + 1:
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
        x, y = int(rng.integers(34, 121)), int(rng.integers(36, LIP - 2))
        if m[y, x] and m[y + 1, x] and y + 1 < lip[x] and c.ramp_at(x, y) in ("leaf", "turf"):
            cur = px.STEP_OF[c.a[y, x]]
            if c.ramp_at(x, y) == "leaf" and 2 <= cur <= 5:
                c.put(x, y, "leaf", min(cur + 1, 6))
                c.put(x, y + 1, "leaf", max(cur - 1, 1))
    # the shaded rim on the right, a lit rim on the left
    for y in range(28, FOOT):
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
        if rng.random() < 0.8:
            ln = int(rng.integers(1, 5))
            for k in range(ln):
                if m[lip[x] + k, x]:
                    c.put(x, lip[x] + k, "leaf", 3 if k < ln - 1 else 2)
    # tufts on the silhouette, wildflowers, and a few blades in the valley notch
    if not winter:
        for x in range(W):
            if not m[:, x].any():
                continue
            y0 = top_of(m, x)
            if y0 < lip[x] and rng.random() < 0.25:
                ln = int(rng.integers(1, 3))  # BY1c: short rounded tufts, no spiky crown
                for k in range(ln):
                    if y0 - 1 - k >= 0:
                        c.put(x, y0 - 1 - k, "leaf", 4 if x < CX else 3)
        for y in range(40, LIP - 4):
            xs = [x for x in range(W) if m[y, x]]
            for side, x0 in ((-1, xs[0]), (1, xs[-1])):
                if rng.random() < 0.3:
                    ln = int(rng.integers(1, 3))
                    for k in range(ln):
                        c.put(x0 + side * (1 + k), y, "leaf", 4 if side < 0 else 2)
        for (fx, fy, cols3) in ((46, 60, (("bloom", 2), ("cream", 4), ("bloom", 1))), (60, 48, (("fruit", 4), ("bloom", 2), ("cream", 4))),
                                (90, 48, (("cream", 4), ("bloom", 2), ("cream", 3))), (104, 60, (("bloom", 1), ("cream", 4), ("fruit", 3))),
                                (78, 56, (("bloom", 2), ("bloom", 1), ("cream", 4))), (54, 66, (("cream", 4), ("fruit", 4), ("bloom", 2)))):
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx]:
                    c.put(fx + dx, fy + dy, *cols3[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    return m, (xv, yv)


# ---- the stone footing -------------------------------------------------------------------------

def footing(c, m):
    rng = np.random.default_rng(21)
    for row, (ya, yb) in enumerate(((FOOT, FOOT + 2), (FOOT + 3, FOOT + 5))):
        xs = [x for x in range(W) if m[ya, x]]
        xl, xr = min(xs), max(xs)
        x = xl - (3 if row else 0)
        while x <= xr:
            bw = int(rng.integers(6, 10))
            base = int(rng.choice([2, 3, 3, 3]))
            for yy in range(ya, yb + 1):
                for xx in range(max(x, xl), min(x + bw, xr + 1)):
                    s = base
                    if yy == ya:
                        s = min(4, base + 1)
                    elif yy == yb:
                        s = max(1, base - 1)
                    if xx == x + bw - 1:
                        s = 1  # the joint on the right
                    elif xx == x or (xx == x + 1 and yy == ya):
                        s = min(4, base + 1)  # the lit left edge
                    c.put(xx, yy, "stone", s)
            x += bw
    for x in range(min(x for x in range(W) if m[FOOT, x]), max(x for x in range(W) if m[FOOT, x]) + 1):
        c.put(x, FOOT - 1, "soil", 1)  # the shade above the footing


# ---- windows, door, peg, cart ------------------------------------------------------------------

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


def door_body(c, cx, base, R, cy):
    """BY2c: the round plank door, 2R+1 wide and 31 tall (was 21 by 25): a dark outline, a timber frame,
    red planks with a lit left edge, iron hinge straps."""
    top = cy - R

    def inside(x, y, rr):
        return abs(x - cx) <= rr and (y >= cy or (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr + rr * 0.6)

    for y in range(top - 3, base + 1):
        for x in range(cx - R - 3, cx + R + 4):
            if inside(x, y, R + 2):
                c.put(x, y, "timber", 0)
            if inside(x, y, R + 1):
                c.put(x, y, "timber", 2 if x > cx - R else 3)
    for y in range(top, base + 1):
        for x in range(cx - R, cx + R + 1):
            if inside(x, y, R):
                k = (x - (cx - R)) % 5
                c.put(x, y, "cloth", 2 if k == 4 else 4 if k == 0 else 3)
    for yy in (cy - 4, cy + 11):
        for x in range(cx - R, cx - 1):
            if inside(x, yy, R):
                c.put(x, yy, "stone", 1)
                c.put(x, yy + 1, "stone", 0)
        c.put(cx - R + 1, yy, "stone", 3)
        c.put(cx - 4, yy, "stone", 3)


def door(c):
    cx, base = CX, GROUND
    R, cy = 12, GROUND - 19
    door_body(c, cx, base, R, cy)
    # a cream painted arch border with a small flower
    for y in range(cy - 10, base - 6):
        for x in range(cx - 10, cx + 11):
            dx = x - cx
            inside = (y >= cy and abs(dx) <= 9) or (y < cy and dx * dx + (y - cy) ** 2 <= 9.4 ** 2)
            inner = (y >= cy and abs(dx) <= 7) or (y < cy and dx * dx + (y - cy) ** 2 <= 7.4 ** 2)
            if inside and not inner:
                c.put(x, y, "linen", 4 if (dx < 2 and y < base - 7) else 3)
            elif inside and inner:
                c.put(x, y, "cloth", 3 if (x - cx) % 4 else 2)
    for x in range(cx - 9, cx + 10):
        c.put(x, base - 7, "linen", 3)
    for x in range(cx - 7, cx + 8):
        c.put(x, base - 8, "cloth", 2)
    # the flower: a bloom centre, cream petals, a stem and two leaves
    fy = cy + 1
    c.put(cx, fy, "bloom", 2)
    for dx, dy in ((0, -2), (-2, 0), (2, 0), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
        c.put(cx + dx * (1 if abs(dx) + abs(dy) == 2 and dx * dy == 0 else 1), fy + dy, "linen", 4 if dx <= 0 else 3)
    c.put(cx, fy, "bloom", 2)
    c.rect(cx, fy + 3, cx, fy + 5, "crop", 3)
    c.put(cx - 1, fy + 4, "crop", 4)
    c.put(cx + 1, fy + 5, "crop", 4)
    # the iron ring on the right
    c.ring(cx + 6, cy + 9, 1.8, "stone", 4)
    # turf blades hanging over the lintel
    rng = np.random.default_rng(4)
    for x in range(cx - 14, cx + 15):
        if rng.random() < 0.65:
            ln = int(rng.integers(2, 4))
            for k in range(ln):
                c.put(x, lip_of(x) - 1 + k, "leaf", 3 if k < ln - 1 else 2)
    # the lit stone step
    y1, y2, y3 = base - 1, base, base + 1
    c.rect(cx - 16, y1, cx + 16, y1, "stone", 4)
    c.rect(cx - 16, y2, cx + 16, y2, "stone", 3)
    c.rect(cx - 16, y3, cx + 16, y3, "stone", 2)
    for x in (cx - 16, cx + 16):
        c.put(x, y1, "stone", 3)
        c.put(x, y2, "stone", 2)
        c.put(x, y3, "stone", 1)
    for x in (cx - 8, cx + 1, cx + 10):
        c.put(x, y2, "stone", 1)
        c.put(x, y3, "stone", 1)
    for x in (cx - 14, cx - 5, cx + 4, cx + 13):
        c.put(x, y1, "stone", 4)
        c.put(x + 1, y1, "stone", 4)


def peg(c):
    c.ox, c.oy = 14, 38
    c.rect(69, 62, 75, 63, "post", 2)
    c.rect(69, 62, 75, 62, "post", 4)
    c.rect(71, 64, 72, 65, "post", 3)
    c.put(72, 64, "post", 2)
    mb.hat(c, 72, 70, 7, ("azure", 3), ("azure", 4), "round", ("linen", 3))
    c.ox = c.oy = 0


def sack(c, x0, y0):
    """A tied sack, 8 wide, 8 tall: flared top, a rope tie at the neck, a lit left and a shade side."""
    for (dx, dy, st) in ((2, 0, 3), (5, 0, 3), (3, 0, 4), (4, 0, 2)):
        c.put(x0 + dx, y0 + dy, "cream", st)
    c.rect(x0 + 3, y0 + 1, x0 + 4, y0 + 1, "cream", 3)
    c.rect(x0 + 2, y0 + 2, x0 + 5, y0 + 2, "post", 3)  # the rope tie
    c.put(x0 + 5, y0 + 2, "post", 1)
    for yy in range(3, 8):
        bulge = 0 if yy in (3, 7) else 1
        xa, xb = 1 - bulge, 6 + bulge
        if yy == 7:
            xa, xb = 1, 6
        for xx in range(xa, xb + 1):
            st = 4 if xx - xa < 2 else 3
            if xb - xx == 0:
                st = 1
            elif xb - xx < 3:
                st = 2
            if yy == 7:
                st = min(st, 2)
            c.put(x0 + xx, y0 + yy, "cream", st)
    c.put(x0 + 3, y0 + 5, "cream", 2)  # a fold


def cart(c):
    c.ox, c.oy = 20, 40
    # the handle behind, the painted box with plank sides, two spoked wheels, a sack and a crate
    c.line(86, 80, 90, 75, "post", 3)
    c.line(87, 80, 91, 75, "post", 2)
    c.box(69, 78, 87, 83, ("azure", 3), ("azure", 1), ("azure", 4))
    for yy in (80, 82):
        c.rect(70, yy, 86, yy, "azure", 2)
    c.rect(70, 79, 86, 79, "azure", 4)
    for x in (74, 80):
        c.rect(x, 79, x, 83, "azure", 1)
    sack(c, 70, 70)
    mb.crate(c, 79, 72, 7, 6)
    for wx in (74, 83):
        c.disc(wx, 83, 4.4, "post", 1)
        c.disc(wx, 83, 3.4, "post", 4)
        c.disc(wx, 83, 2.4, "post", 2)
        c.rect(wx - 3, 83, wx + 3, 83, "post", 4)
        c.rect(wx, 80, wx, 86, "post", 4)
        for dx, dy in ((-2, -2), (2, 2), (2, -2), (-2, 2)):
            c.put(wx + dx, 83 + dy, "post", 4)
        c.put(wx, 83, "stone", 3)
    c.ox = c.oy = 0


# ---- the chimney -------------------------------------------------------------------------------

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

def roof_top(x):
    return 44 - int(round(x * 0.27))  # BY2c: eaves 35 rows over the ground at the left


def leanto(c):
    c.ox, c.oy = 0, 40
    X0, X1 = 0, 34
    # the back wall of dark planks
    for x in range(X0 + 1, X1):
        top = roof_top(x) + 8
        for y in range(top, 87):
            s = 1 if (x % 4) else 0
            if y < top + 3:
                s = 0
            c.put(x, y, "post", s)
    # a high shelf plank on the wall with two jars
    c.rect(4, 62, 30, 62, "post", 3)
    c.rect(4, 63, 30, 63, "post", 1)
    c.rect(6, 58, 8, 61, "gold", 3)
    c.put(6, 58, "gold", 4)
    c.rect(14, 57, 17, 61, "sage", 3)
    c.rect(14, 57, 14, 61, "sage", 4)
    c.rect(25, 58, 27, 61, "cloth", 3)
    c.put(25, 58, "cloth", 4)
    # the sloping roof: shingle courses staggered, lit on the left
    for x in range(X0, X1 + 1):
        t = roof_top(x)
        for r in range(0, 9):
            course, row = r // 3, r % 3
            off = 3 if course % 2 else 0
            joint = (x + off) % 6 == 0
            s = (4, 3, 2)[row]
            if joint:
                s = 1 if row == 2 else 2
            if x < 12 and row < 2 and not joint:
                s = min(5, s + 1)
            elif x > 22 and not joint:
                s = max(1, s - 1)
            c.put(x, t + r, "shingle", s)
        c.put(x, t + 7, "post", 1)
        c.put(x, t + 8, "post", 0)
    # the front posts
    for px0 in (1, 30):
        c.rect(px0, roof_top(px0) + 9, px0 + 2, 87, "post", 3)
        c.rect(px0, roof_top(px0) + 9, px0, 87, "post", 4)
        c.rect(px0 + 2, roof_top(px0) + 9, px0 + 2, 87, "post", 1)
    # the store: a barrel, two crates stacked, a sack
    barrel(c, 4, 71, 8, 16)
    mb.crate(c, 14, 75, 11, 12)
    mb.crate(c, 16, 67, 8, 8)
    mb.sack(c, 26, 74, 5, 13, "cream", 3)
    c.ox = c.oy = 0


def barrel(c, x, y, w, h):
    for yy in range(h):
        bulge = 1 if 1 < yy < h - 2 else 0
        for xx in range(x - bulge, x + w + bulge):
            k = (xx - x) / max(1, w - 1)
            s = 4 if k < 0.2 else 2 if k > 0.8 else 3
            if xx in (x - bulge, x + w + bulge - 1):
                s = 1
            c.put(xx, y + yy, "post", s)
    for yy in (y + 2, y + h - 3):
        c.rect(x - 1, yy, x + w, yy, "stone", 2)
        c.rect(x - 1, yy, x + 1, yy, "stone", 4)
    c.rect(x, y, x + w - 1, y, "post", 4)
    c.rect(x, y + h - 1, x + w - 1, y + h - 1, "post", 1)


# ---- winter ------------------------------------------------------------------------------------

def winter_snow(a, m):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S6, S5, S4 = (I[("lawn", k)] for k in (7, 6, 5, 4))
    snow = np.zeros((h, w), bool)
    for y in range(28, LIP + 2):
        for x in range(w):
            if not m[y, x] or ramp(x, y) in ("stone", "lawn") or y >= lip_of(x):
                continue
            thick = 2.0 + 3.6 * max(0.0, 1 - (y - 31) / 45.0) ** 1.2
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
            if ramp(x, y) in ("stone", "lawn") or y >= lip_of(x):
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
            if ramp(x, y - 1) == "soil" and ramp(x, y) == "stone" and rng.random() < 0.25:
                out[y, x] = S5
            elif ramp(x, y) == "soil" and px.STEP_OF[a[y, x]] == 4 and rng.random() < 0.01:
                out[y, x] = S5
    # the lean-to roof: a rounded thick snow cover following the slope
    for x in range(0, 35):
        t = roof_top(x) + 40
        depth = 1 if x == 0 else 2 if x == 1 else 3
        if x >= 33:
            depth = 2
        for d in range(depth):
            y = t - 1 - d
            if a[y, x] == 0 or ramp(x, y) in ("shingle", "lawn"):
                out[y, x] = S7 if d else S6 if x > 20 else S7
        if ramp(x, t) == "shingle":
            out[t, x] = S5
    # ledge snow on open tops (crates, sack, cart, peg, hat, flower box, wheels), rounded ends
    for y in range(40, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None and not (y < 28) and not (x > 55 and x < 76 and y < 40) and not (x < 38 and y < 104):
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    edge = xx in (x, x1)
                    if not edge or x1 - x < 3:
                        out[y - 1, xx] = S7
                    out[y, xx] = S5 if not edge else out[y, xx]
                x = x1
            x += 1
    return out


# ---- assembly ----------------------------------------------------------------------------------

def build(winter):
    c = Canvas(W, H, 43)
    c.winter = winter
    leanto(c)
    smk = chimney(c, 59, 19, 44, 10, winter)
    m, _ = mound(c, winter)
    footing(c, m)
    window(c, 48, 99, True)
    window(c, 100, 96, False)
    door(c)
    peg(c)
    cart(c)
    out_c = c
    if winter:
        c.a = winter_snow(c.a.copy(), m)
    c.outline()
    smoke(c, smk[0], smk[1] - 2)
    return out_c.a.copy()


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
    path = os.path.join(HERE, "..", "build", "review", "by2c-burrow-young-3x.png")
    img.save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "burrow-young.png"))
    px.write_indexed(wi, os.path.join(HERE, "burrow-young-winter.png"))
    print("wrote burrow-young and burrow-young-winter", sp.shape)
    if "--review" in sys.argv:
        review(sp, wi)

#!/usr/bin/env python3
"""healer-shape-pass: the HL1b shape pass on the elf healer (note 126), one shot.

Redraws the HL1 seed (160 by 200, the 10 tile lot, door at x 88, anchor (88, 179); width, door and
anchor do not change) with the owner's MB2 design kept: a domed leaf roof over pale curved silver
timber, vines on lattice, leaf shaped windows, a curved arched door, a low curved herb wall with
beds, two drying racks. Changes:
  - the dome is overlapping living leaves: each leaf is a lance shape with a vein, its tip points
    down and covers the course below, a dark rim under every leaf, a light side (left) and a shade
    side (right), a few lighter leaf tips, irregular tips and notches at every course and at the
    eave. The greens are the needle ramp (deep, muted, and it survives the winter palette); the
    roof flowers are four small clusters of 2 to 3 px blooms;
  - winter: the same leaves as a dark frosted evergreen (needle, cool grey-blue shoal tips), a
    snow crown that follows the dome (thick on top, 2 rows on the flanks, smoothed, rounded);
  - the herb wall is a low curved wall of stacked pale stone (a cap, two courses, a joint
    rhythm), herbs leaning over it, a 3 row rounded snow cap in winter;
  - the racks stand clear of the wall with two posts each and hanging herb bundles (a string, a
    tied top, stems, a leafy fan); the wall's arc is 54 wide each side (was 71) so they fit;
  - the vines are fuller (two twisting stems with leaf pairs), a diamond lattice behind;
  - the silver boards have fewer, longer, smoother lines; the door's carved vine is one lit line
    with a shadow; the glass is clean (a gradient, one highlight, a mullion cross); the sills get
    tidy rounded snow in winter.
Written once; the two PNGs are the source now and healer-seed.py is frozen. Run from art-source/
only to redo the whole pass:
    python3 objects/healer-shape-pass.py            (writes healer.png and healer-winter.png)
    python3 objects/healer-shape-pass.py --review   (also art-source/build/review/hl1b-healer-3x.png)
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
RA = np.array([px.RAMP_OF[i] if i else "" for i in range(len(px.TOKENS))], dtype=object)
W, H = 176, 200  # drawn wide, cut to 160
CX = 88
S7, S6, S5, S4, S3, S2 = (I[("lawn", k)] for k in (7, 6, 5, 4, 3, 2))
WALL_R = 54  # the herb wall's half width


def rowhw(y, top, eave, hw_e, dome):
    t = (y - top) / (eave - top)
    return max(2.0, hw_e * (max(t, 0) ** dome) * (0.88 + 0.12 * mb.smooth(t)) + 7 * max(0, (t - 0.88) / 0.12))


# ---- the leaf roof ----------------------------------------------------------------------------

def leaf_roof(c, mask, rcx, top, eave, hw_e, dome, seed, winter, pitch=6, length=10, wl=4.6):
    """Overlapping lance leaves, courses drawn from the eave up so each course's tips cover the
    one below; a dark rim under every leaf, a vein, light left and shade right."""
    rng = np.random.default_rng(seed)
    ys = list(range(top, eave - 4, pitch))
    for k in range(len(ys) - 1, -1, -1):
        y0 = ys[k]
        hwc = rowhw(min(y0 + 2, eave), top, eave, hw_e, dome)
        lim = min(hwc - 3, 69.0)
        step = 8
        xs = [0.0]
        n = int(lim // step) + 1
        for j in range(1, n + 1):
            xs += [j * step * 1.0, -j * step * 1.0]
        # the outermost leaves sit on the profile so the edge is leaf tips, not a clip
        if True:
            xs = [x for x in xs if abs(x) <= lim + 1.5]
            for sgn in (-1, 1):
                xs.append(sgn * lim)
        shift = 4 if k % 2 else 0
        cells = sorted(set(round(x + (shift if abs(x) < lim - 0.5 else 0)) for x in xs))
        for lx in cells:
            if abs(lx) > lim + 1:
                continue
            warm = (not winter) and rng.random() < 0.2
            wl2 = wl * (0.86 + 0.28 * rng.random())
            ln = length + int(rng.integers(-1, 2))
            tilt = int(rng.integers(-1, 2)) + (1 if lx > 20 else -1 if lx < -20 else 0)
            bright = rng.random() < 0.16
            cxl = rcx + lx
            yl = y0
            while yl < y0 + 14 and rowhw(yl + 1, top, eave, hw_e, dome) < abs(lx) - 2:
                yl += 1  # an outer leaf starts where the dome is wide enough: a round crown
            rows = []
            for dy in range(ln):
                u = dy / (ln - 1)
                if u < 0.3:
                    f = 0.8 + 0.2 * (u / 0.3)
                else:
                    f = max(0.0, 1 - ((u - 0.3) / 0.7) ** 1.55)
                half = wl2 * f
                ox = int(round(tilt * u * 1.5))
                x0 = int(round(cxl + ox - half))
                x1 = int(round(cxl + ox + half))
                if dy == ln - 1:
                    x0 = x1 = int(round(cxl + ox))
                rows.append((x0, x1))
            for dy, (x0, x1) in enumerate(rows):
                y = yl + dy
                if y > eave + 1:
                    break
                for x in range(x0, x1 + 1):
                    if abs(x - rcx) > hw_e + 7 or x > 159:
                        continue
                    t = (y - top) / (eave - top)
                    hwr = rowhw(y, top, eave, hw_e, dome)
                    d = (x - rcx) / hwr - 0.25 * t
                    b = 3 if d < -0.2 else 2 if d < 0.3 else 1
                    if winter:
                        b += 1
                    if bright:
                        b += 1
                    below = dy + 1 < ln and rows[dy + 1][0] <= x <= rows[dy + 1][1] if dy + 1 < ln else False
                    edge_l = x == x0
                    edge_r = x == x1
                    s = b
                    if x > cxl + 1:
                        s = b - 1  # the leaf's shade half
                    if x == int(round(cxl)) and 2 <= dy < ln - 1:
                        s = b - 1  # the vein
                    elif (edge_l and dy > 1 and dy < ln - 3) and d < 0.05:
                        s = b + 1  # a lit left edge on the light side
                    if not below or dy == ln - 1:
                        s = max(0, b - 1)  # the dark rim under the leaf, its tip
                    s = max(0, min(5, s))
                    if warm and below and dy < ln - 1:
                        c.put(x, y, "turf", max(1, min(3, s)))
                        mask[y, x] = True
                        continue
                    if (not below or dy >= ln - 2) and winter and d < 0.2 and x <= cxl + 1 and dy >= ln - 3:
                        c.a[y, x] = I[("shoal", 2)]  # frost on a leaf tip
                    elif (not below) and dy < ln - 1 and not winter:
                        c.put(x, y, "needle", s)
                    elif winter and s >= 4 and (x * 7 + y * 3) % 11 == 0 and d < 0.0:
                        c.a[y, x] = I[("shoal", 1)]  # a soft frosted highlight on a lit leaf
                    else:
                        if bright and not winter and edge_l and dy in (2, 3) and d < 0.2:
                            c.put(x, y, "needle", 6)
                        else:
                            c.put(x, y, "needle", s)
                    mask[y, x] = True
    # a spring leaf highlight on the lit upper left of some leaves (turf, a warmer green)
    if not winter:
        for _ in range(26):
            y = int(rng.integers(top + 6, eave - 10))
            hwr = rowhw(y, top, eave, hw_e, dome)
            x = int(rcx + rng.integers(-int(hwr * 0.9), int(hwr * 0.15)))
            if mask[y, x] and px.RAMP_OF[c.a[y, x]] == "needle" and px.STEP_OF[c.a[y, x]] >= 4:
                c.put(x, y, "turf", 2)
                c.put(x + 1, y, "turf", 2)
    # the ridge finial
    c.rect(rcx - 1, top - 5, rcx, top, "silver", 3)
    c.put(rcx - 1, top - 5, "silver", 4)
    c.put(rcx, top - 6, "silver", 4)


def blooms(c, winter):
    """Four small clusters of 2 to 3 px blooms on the dome."""
    clusters = ((66, 58, 0), (112, 72, 1), (72, 96, 1), (118, 100, 0), (140, 52, 2))
    for cx0, cy0, kind in clusters:
        for dx, dy, big in ((0, 0, 1), (4, 2, 0), (1, 5, 0), (5, 6, 1)):
            x, y = cx0 + dx, cy0 + dy
            if c.ramp_at(x, y) != "needle":
                continue
            pet = ("cloth", 4) if (kind + dx) % 2 == 0 else ("bloom", 2)
            if winter:
                pet = ("cloth", 2) if (kind + dx) % 2 == 0 else ("bloom", 0)
            if big:
                c.rect(x, y, x + 1, y + 1, *pet)
                c.put(x, y, "bloom", 1 if not winter else 0)
                c.put(x + 1, y + 1, *pet)
            else:
                c.put(x, y, *pet)
                c.put(x + 1, y, *pet)


def dome_snow(c, mask, apex, depth_top, rng_seed, rcx):
    """A crown that follows the dome: thick near the apex, 2 rows on the flanks, smoothed
    column by column (no lone pixels), a rounded, lumpy lower edge."""
    xs = [x for x in range(c.w) if mask[:, x].any()]
    top = {x: int(np.nonzero(mask[:, x])[0][0]) for x in xs}
    lo, hi = min(xs), max(xs)
    raw = {}
    for x in xs:
        drop = top[x] - apex
        raw[x] = 2.0 + (depth_top - 2.0) * math.exp(-((drop / 30.0) ** 2) * 1.1)
        raw[x] += 0.9 * math.sin((x - rcx) * 0.42) * min(1.0, raw[x] / 5)
    # smooth, then step limit
    sm = {}
    for x in xs:
        vals = [raw.get(x + o, raw[x]) for o in range(-3, 4)]
        sm[x] = sum(vals) / len(vals)
    dep = {x: max(2, int(round(sm[x]))) for x in xs}
    for _ in range(3):
        for x in xs[1:]:
            if x - 1 not in dep:
                continue
            if dep[x] - dep[x - 1] > 1:
                dep[x] = dep[x - 1] + 1
            if dep[x - 1] - dep[x] > 1:
                dep[x - 1] = dep[x] + 1
    # the edge columns taper
    for x in xs:
        edge = min(x - lo, hi - x)
        if edge < 2:
            dep[x] = 1 if edge == 0 else min(dep[x], 2)
    for x in xs:
        y0 = top[x]
        d = dep[x]
        if d >= 6:
            for k in range(1, 3 if d >= 8 else 2):  # round the crown by lifting it 1 or 2 rows
                if mask[y0 + 1, x] and (x - lo) > 1 and (hi - x) > 1:
                    pass
        for k in range(d):
            y = y0 + k
            if y >= c.h or not mask[y, x]:
                continue
            lit = x <= rcx + 6
            if k == d - 1:
                col = S3 if lit else S2
                if d >= 4 and k >= 3:
                    pass
            elif k >= d - 2 and d >= 4:
                col = S4 if lit else S3
            else:
                col = S7 if (lit or k < 2) else S6
            c.a[y, x] = col


# ---- the parts ---------------------------------------------------------------------------------

def board_wall(c):
    for y in range(110, 177):
        hw = 54 + 4 * math.sin((y - 110) / 66 * math.pi)
        for x in range(int(CX - hw), int(CX + hw) + 1):
            k = (x + int(1.6 * math.sin(y * 0.045 + x * 0.015))) % 10
            s = 4 if k == 0 else 2 if k == 9 else 3
            if x < CX - hw + 3:
                s = min(5, s + 1)
            if x > CX + hw - 4:
                s = max(1, s - 1)
            if y < 114:
                s = max(1, s - 2)
            c.put(x, y, "silver", s)
    c.rect(CX - 58, 176, CX + 58, 177, "silver", 1)


def windows(c, winter):
    for wx in (50, 126):
        for y in range(128, 166):
            t = (y - 128) / 37
            hw = 8 * math.sin(math.pi * t) ** 0.8
            for x in range(int(wx - hw - 2), int(wx + hw + 3)):
                dx = abs(x - wx)
                if dx <= hw + 2:
                    c.put(x, y, "silver", 1 if dx > hw + 1 else 5 if x < wx else 4)
                if dx <= hw:
                    g = 3 if (x - wx) + (y - 142) * 0.5 in () else 2
                    if y > 152:
                        g = 1
                    elif y > 146:
                        g = 2
                    else:
                        g = 2
                    # one soft highlight stripe, upper left
                    dd = (x - wx) + (y - 130) * 0.6
                    if -6.5 <= dd <= -4.5 and y < 150:
                        g = 3
                    c.put(x, y, "glass", g)
        for y in range(129, 165):  # the mullion cross
            t = (y - 128) / 37
            hw = 8 * math.sin(math.pi * t) ** 0.8
            if hw > 1:
                c.put(wx, y, "silver", 3)
        for x in range(wx - 7, wx + 8):
            t = (146 - 128) / 37
            hw = 8 * math.sin(math.pi * t) ** 0.8
            if abs(x - wx) <= hw:
                c.put(x, 146, "silver", 3)
        c.put(wx, 126, "silver", 5)
        c.rect(wx - 3, 166, wx + 3, 166, "silver", 4)  # the sill
        c.rect(wx - 3, 167, wx + 3, 167, "silver", 2)
        if winter:
            for x, y, s in ((wx - 2, 165, S7), (wx - 1, 165, S7), (wx, 165, S7), (wx + 1, 165, S7), (wx + 2, 165, S7),
                            (wx - 3, 166, S5), (wx + 3, 166, S5), (wx - 1, 164, S7), (wx, 164, S7), (wx + 1, 164, S7),
                            (wx - 2, 166, S7), (wx - 1, 166, S5), (wx, 166, S5), (wx + 1, 166, S5), (wx + 2, 166, S7)):
                c.a[y, x] = s


def door(c, winter):
    dcx, dbase, R, Ht, cyd = 88, 176, 11, 20, 152
    for y in range(cyd - Ht - 3, dbase + 1):
        t = max(0.0, (cyd - y) / Ht)
        hw = R * (1 - t ** 1.5) if y < cyd else R
        for x in range(int(dcx - hw - 3), int(dcx + hw + 4)):
            dx = abs(x - dcx)
            if dx <= hw + 3:
                c.put(x, y, "silver", 1 if dx > hw + 2 else 4 if x < dcx else 5)
            if dx <= hw and t < 1:
                k = (x - dcx + R) % 5
                c.put(x, y, "timber", 1 if k == 4 else 3 if k == 0 else 2)
    # a carved vine: one clear relief line with a lit edge and a shadow, three small leaves
    for k in range(28):
        yy = dbase - 3 - k
        xx = dcx - 3 + int(round(3.2 * math.sin(k * 0.5)))
        c.put(xx + 1, yy, "timber", 0)
        c.put(xx, yy + 1, "timber", 0) if k % 2 == 0 else None
        c.put(xx, yy, "timber", 4)
        if k in (5, 12, 19):
            sg = 1 if k != 12 else -1
            for j, (ox, oy) in enumerate(((1, -1), (2, -1), (3, 0))):
                c.put(xx + sg * ox, yy + oy, "timber", 4)
                c.put(xx + sg * ox + 1, yy + oy + 1, "timber", 0)
    c.rect(dcx + 5, 164, dcx + 6, 165, "gold", 3)
    c.rect(dcx - 14, dbase + 1, dcx + 14, dbase + 2, "silver", 3)
    c.rect(dcx - 17, dbase + 3, dcx + 17, dbase + 3, "silver", 1)
    if winter:
        for x in range(dcx - 12, dcx + 13):
            c.a[dbase + 1, x] = S5 if abs(x - dcx) > 9 else S4


def vines(c, winter):
    for sx, seed in ((36, 7), (140, 9), (70, 11)):
        rng = np.random.default_rng(seed)
        for x in range(sx - 9, sx + 10):  # a faint diamond lattice behind
            for y in range(128, 174):
                a = (x - sx) + (y - 128)
                b = (x - sx) - (y - 128)
                if a % 9 == 0 or b % 9 == 0:
                    c.put(x, y, "silver", 2)
        for ph, side in ((0.0, 1), (math.pi, -1)):
            pts = []
            for y in range(176, 123, -1):
                xx = sx + 4.2 * math.sin(y * 0.13 + ph) + rng.normal(0, 0.25)
                pts.append((int(round(xx)), y))
                c.put(int(round(xx)), y, "needle", 1)
            for i, (xx, y) in enumerate(pts):
                if i % 4 == 2 and y < 173:
                    sg = 1 if (i // 4) % 2 else -1
                    base = 3 if not winter else 2
                    lx = xx + sg * 2
                    for oy, (a0, a1) in enumerate(((1, 3), (0, 4), (1, 3))):
                        for ox in range(a0, a1 + 1):
                            st = base + (1 if oy == 0 else 0) - (1 if ox >= 3 and oy == 2 else 0)
                            c.put(xx + sg * (1 + ox), y + oy - 1, "needle", max(1, st))
                    if winter:
                        c.put(lx + sg, y - 1, "shoal", 1)
        for k in range(3):  # a few small flowers
            fx, fy = sx + int(rng.integers(-6, 7)), 132 + k * 14 + int(rng.integers(-2, 3))
            if c.ramp_at(fx, fy) in ("needle", "silver"):
                col = ("cloth", 4) if not winter else ("bloom", 0)
                c.put(fx, fy, *col)
                c.put(fx + 1, fy, *col)
                if not winter:
                    c.put(fx, fy + 1, "bloom", 2)


def beds(c, winter):
    for bx0, bx1 in ((44, 76), (100, 132)):
        for k in range(2):
            y = 181 + k * 4
            c.rect(bx0, y, bx1, y + 2, "soil", 3)
            c.rect(bx0, y + 2, bx1, y + 2, "soil", 1)
            for x in range(bx0 + 2, bx1, 4):
                col = [("needle", 4), ("sage", 3), ("crop", 4), ("bloom", 2)][((x // 4) + k) % 4]
                if winter:
                    col = [("needle", 2), ("sage", 2), ("needle", 3), ("sage", 3)][((x // 4) + k) % 4]
                c.rect(x, y - 1, x + 1, y + 1, *col)
            if winter:  # a drift along the top of each bed row
                for x in range(bx0, bx1 + 1):
                    if (x // 3 + k) % 3:
                        c.a[y, x] = S6
                        c.a[y + 1, x] = S4
    for k in range(4):
        c.rect(84 + (k % 2) * 3, 179 + k * 4, 91 + (k % 2) * 3, 181 + k * 4, "stone", 3)
        c.rect(84 + (k % 2) * 3, 181 + k * 4, 91 + (k % 2) * 3, 181 + k * 4, "stone", 2)
        if winter:
            c.rect(85 + (k % 2) * 3, 179 + k * 4, 90 + (k % 2) * 3, 179 + k * 4, "lawn", 6)


def wall_y(x):
    return 172 + 17 * math.sqrt(max(0.0, 1 - ((x - CX) / WALL_R) ** 2))


def herb_wall(c, winter):
    """A low curved wall of stacked pale stone: a lit cap, two courses, joints, a foot shadow."""
    rng = np.random.default_rng(31)
    segs = ((CX - WALL_R, CX - 10), (CX + 10, CX + WALL_R))
    for a, b in segs:
        for x in range(a, b + 1):
            yt = int(round(wall_y(x))) - 3
            shade = 1 if x > CX else 0
            rows = [("limewash", 6 - shade), ("limewash", 5 - shade), ("limewash", 5 - shade), ("limewash", 4 - shade),
                    ("limewash", 3), ("limewash", 4 - shade), ("limewash", 4 - shade), ("limewash", 2)]
            for r, (rr, ss) in enumerate(rows):
                s = ss
                if r in (1, 2, 3) and (x % 11 == 0):
                    s = 3  # a joint in the upper course
                if r in (5, 6) and ((x + 5) % 11 == 0):
                    s = 3
                if x in (a, b) and r > 0:
                    s = max(1, ss - 1)
                c.put(x, yt + r, rr, max(0, s))
            c.put(x, yt + 8, "limewash", 1)
    # herbs leaning over the wall: small tufts on the top, a few hanging over the face
    cols = [("needle", 4), ("sage", 3), ("crop", 3), ("sage", 4), ("needle", 3)]
    for a, b in segs:
        for x in range(a + 3, b - 2, 6):
            yt = int(round(wall_y(x))) - 3
            col = cols[(x // 6) % len(cols)]
            lean = -1 if x < CX else 1  # leaning outward over the wall
            for i in range(-2, 3):  # five fronds fanning up and out
                hh = 5 - abs(i) + int(rng.integers(0, 2))
                for j in range(hh):
                    hx = x + i + int(round(j * 0.35 * (1 if i >= 0 else -1) * (abs(i) + 1) / 2))
                    st = col[1] if j < hh - 1 else min(col[1] + 1, 4 if col[0] != "needle" else 6)
                    if j == 0:
                        st = max(1, col[1] - 1)
                    c.put(hx, yt - 1 - j, col[0], st)
            for k in range(2):  # a frond drooping over the face
                c.put(x + lean * (2 + k), yt + 1 + k, col[0], max(1, col[1] - 1 - k))
            if (x // 6) % 3 == 0:
                c.put(x + 1, yt - 5, "bloom", 2)
                c.put(x - 2, yt - 4, "cloth", 4)
    if winter:
        for a, b in segs:
            for x in range(a, b + 1):
                yt = int(round(wall_y(x))) - 3
                e = min(x - a, b - x)
                th = 3 if e >= 3 else 2 if e >= 1 else 1
                for k in range(th):
                    y = yt - 2 + k + (1 if e < 3 else 0)
                    c.a[y, x] = S7 if k < th - 1 else (S4 if x < CX else S3)
                if e >= 3 and th == 3 and x % 6 == 0:
                    c.a[yt - 3, x] = S7  # a soft lump, two wide
                    c.a[yt - 3, x + 1] = S7


def racks(c, winter):
    for P in (3, 146):
        for px_ in (P, P + 11):
            c.rect(px_, 148, px_ + 1, 182, "silver", 2)
            c.rect(px_, 148, px_, 182, "silver", 3)
            c.rect(px_, 183, px_ + 1, 183, "silver", 0)
        c.rect(P - 1, 148, P + 12, 149, "silver", 4)
        c.rect(P - 1, 150, P + 12, 150, "silver", 2)
        c.rect(P - 1, 151, P + 12, 151, "silver", 1)
        for j, (col, mid) in enumerate((("sage", 3), ("crop", 4))):
            bx = P + 3 + j * 5
            if j == 1:
                col, mid = "needle", 4
            c.put(bx, 152, "post", 2)  # a string
            c.rect(bx - 1, 153, bx + 1, 154, "cloth", 3)  # a tied top
            c.put(bx, 153, "cloth", 4)
            c.put(bx - 1, 155, "post", 2)  # stems
            c.put(bx + 1, 155, "post", 3)
            widths = (2, 3, 4, 4, 4, 3, 3, 2, 1)
            for i, wd in enumerate(widths):
                y = 156 + i
                xs0 = bx - wd // 2 + (1 if i in (3, 6) else 0)
                for x in range(xs0, xs0 + wd + (1 if wd % 2 == 0 else 0)):
                    s = mid + (1 if x <= bx - 1 else -1 if x >= bx + 1 else 0)
                    if i in (7, 8):
                        s -= 1
                    lim = 5 if col != "needle" else 6
                    s = max(1, min(lim - 1 if col == "sage" else lim, s))
                    if i % 3 == 1 and x == xs0:
                        s = max(1, s - 2)  # a dark leaf gap
                    c.put(x, y, col, s)
            if j == 0:
                c.put(bx + 1, 160, "bloom", 2)
                c.put(bx - 1, 158, "bloom", 1)
        if winter:
            c.rect(P - 1, 147, P + 12, 147, "lawn", 6)
            for x in range(P - 1, P + 13):
                c.a[148, x] = S7
                c.a[149, x] = S5 if 0 < x - P + 1 < 13 else S3
            c.a[147, P - 1] = 0
            c.a[147, P + 12] = 0
            for px_ in (P, P + 11):
                c.a[147, px_] = S7
                c.a[147, px_ + 1] = S7


def build(winter):
    c = mb.C(W, H, 51)
    mask_back = np.zeros((H, W), bool)
    mask_main = np.zeros((H, W), bool)
    leaf_roof(c, mask_back, 134, 30, 108, 22, 0.6, 5, winter, pitch=5, length=9, wl=3.8)
    board_wall(c)
    leaf_roof(c, mask_main, CX, 28, 118, 64, 0.38, 7, winter)
    # the back roof's apex is hidden where the main dome is drawn; its snow before the dome
    blooms(c, winter)
    c.line(CX - 40, 118, CX - 40, 123, "silver", 3)
    c.disc(CX - 40, 126, 3, "gold", 3)
    windows(c, winter)
    door(c, winter)
    vines(c, winter)
    beds(c, winter)
    herb_wall(c, winter)
    racks(c, winter)
    if winter:
        vis_main = mask_main & (RA[c.a] == "needle")
        dome_snow(c, mask_main, 28, 9.5, 3, CX)
        mb_back = mask_back & ~mask_main
        dome_snow(c, mb_back, 30, 7.5, 4, 134)
        # finials: a small cap on each
        for rcx, top in ((CX, 28), (134, 30)):
            c.a[top - 6, rcx] = S7
            c.a[top - 5, rcx - 1] = S7
    c.outline()
    return c.a[:, :160].copy()


def review(spring, winter):
    from PIL import Image
    z = 3
    sp = px.to_rgba(spring, px.variant_palette("home"))
    wi = px.to_rgba(winter, px.variant_palette("home-winter"))
    bg = np.array([112, 148, 98, 255], np.uint8)
    out = np.tile(bg, (200, 340, 1))
    for off, im in ((0, sp), (180, wi)):
        reg = out[:, off : off + 160]
        m = im[..., 3] > 0
        reg[m] = im[m]
    img = Image.fromarray(out).resize((340 * z, 200 * z), Image.NEAREST)
    path = os.path.join(HERE, "..", "build", "review", "hl1b-healer-3x.png")
    img.save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "healer.png"))
    px.write_indexed(wi, os.path.join(HERE, "healer-winter.png"))
    print("wrote healer and healer-winter", sp.shape)
    if "--review" in sys.argv:
        review(sp, wi)

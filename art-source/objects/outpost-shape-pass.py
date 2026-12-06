#!/usr/bin/env python3
"""outpost-shape-pass: the OU1b shape pass on the Outpost (note 126), one shot.

Reseeds from scripts/art/mock_buildings.outpost() (the approved MB2 look) without its hip roof,
lantern and outline, then:
  - compacts the picture to 192 by 168 so it fits the 12 tile lot (97 to 108) with the arch's
    centre at x 104 (tile 103's centre): columns are deleted from the window bay, the wall gap
    and the tower, and a few are added between the news board and the arch (no scaling);
  - redraws the hip roof in tile courses (shadow row, body, lit lower edge, lit left hip, shaded
    right hip), the tower top (merlons with lit tops, cornice) and the flag;
  - gives the stone form (lit tops and left sides, shaded right and foot, weathered blocks, mortar
    a step darker on the shaded side), a stone hood and lit keystone over the door, and a clean
    lantern with a two step halo; then outlines once;
  - writes the winter sibling with drifted snow.
Written once; the two PNGs are the source now and outpost-seed.py is frozen. Run from art-source/
only to redo the whole pass:
    python3 objects/outpost-shape-pass.py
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
ST = np.array([px.STEP_OF[i] if i else -1 for i in range(len(px.TOKENS))])
rng = np.random.default_rng(2026)
W, H, BASE = 192, 168, 163
DOOR_X, ARCH_CY = 104, 130  # the arch's centre column and the centre of its curve
TOWER = (154, 187)  # tower body columns; the parapet overhangs four each side
PARAPET = (150, 191)


def T(r, s):
    return I[(r, int(max(0, min(max(k for (rr, k) in I if rr == r), s))))]


# ---- seed and compaction ----------------------------------------------------------------------
def seed():
    noop = lambda *a, **k: None
    mb.lantern, mb.hip_roof, mb.C.outline = noop, noop, noop
    a = mb.outpost().a[: BASE + 5].copy()
    a[RA[a] == "dirt"] = 0
    # the old columns: delete from the window bay, the wall gap and the tower; add six to the
    # wall between the board and the arch
    gone = {108, 114, 115, 121, 122, 127} | set(range(131, 145)) | set(range(157, 164)) | set(range(193, 200))
    cols = []
    for x in range(a.shape[1]):
        if x in gone:
            continue
        cols.append(x)
        if x == 58:
            cols += [58] * 6
    out = np.zeros((a.shape[0], W), a.dtype)
    out[:, 12 : 12 + len(cols)] = a[:, cols]
    assert 12 + len(cols) == W, len(cols)
    return out


def ramp(a, x, y):
    return RA[a[y, x]] if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and a[y, x] else ""


# ---- roof ---------------------------------------------------------------------------------------
def roof(a, xr0=49, xr1=122, xe0=14, xe1=156, ry=76, ey=112):
    n = ey - ry
    for y in range(ry, ey + 1):
        t = (y - ry) / n
        l = int(round(xr0 + (xe0 - xr0) * t))
        r = int(round(xr1 + (xe1 - xr1) * t))
        course, v = divmod(y - ry - 2, 5)
        for x in range(l, r + 1):
            if a[y, x]:
                continue
            if y <= ry + 1:
                s = 5 if y == ry else 4
            else:
                off = 4 if course % 2 else 0
                s = (2, 3, 3, 3, 4)[v]
                if v and (x + off) % 9 == 0 and v < 4:
                    s = 2  # a joint between tabs
                tab = ((x + off) // 9 * 7 + course * 5) % 11
                if v in (1, 2, 3) and tab == 0:
                    s += 1
                elif v in (1, 2) and tab == 5:
                    s -= 1
                lit = l + 5 + 11 * t
                shade = r - 5 - 11 * t
                if x < lit:
                    s += 1
                elif x > shade:
                    s -= 1
                if int(lit) == x:
                    s = max(s, 5)  # the left hip line, lit
                if int(shade) == x:
                    s = 1  # the right hip line, in shade
            if x == l:
                s = 5 if y > ry + 1 else s  # lit rake edge
            if x == r:
                s = 1  # shaded rake edge
            a[y, x] = T("roof", s)
    # the eave: a shadow on the wall under it
    for x in range(14, 156):
        for y, d in ((113, 1), (114, 1)):
            pass
    for x in range(20, 156):
        for y, d in ((115, 2), (116, 1)):
            if ramp(a, x, y) == "stone":
                a[y, x] = T("stone", max(1, ST[a[y, x]] - d))
    # the news board roof: a shadow row under it
    for x in range(26, 69):
        if ramp(a, x, 117) == "roof":
            a[117, x] = T("roof", 2)
    # the ridge ends read as caps
    for x in range(xr0, xr1 + 1):
        if not a[ry - 1, x]:
            a[ry - 1, x] = T("roof", 0)


# ---- stone --------------------------------------------------------------------------------------
def label(mask):
    lab = np.zeros(mask.shape, int)
    n = 0
    for y, x in zip(*np.nonzero(mask)):
        if lab[y, x]:
            continue
        n += 1
        stack = [(y, x)]
        lab[y, x] = n
        while stack:
            cy, cx = stack.pop()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = cy + dy, cx + dx
                if 0 <= yy < mask.shape[0] and 0 <= xx < mask.shape[1] and mask[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    stack.append((yy, xx))
    return lab, n


def stone_form(a):
    h, w = a.shape
    wall = np.zeros((h, w), bool)
    wall[117:BASE, 20:TOWER[0]] = True
    wall[39:BASE, TOWER[0] : TOWER[1] + 1] = True
    wall[108:, 84:125] = False  # arch ring and door
    wall[120:150, 125:150] = False  # the window bay
    wall[76:104, 157:184] = False  # the lookout window
    wall[56:76, 166:176] = False  # slits, and above
    wall[108:128, 166:176] = False
    face = wall & (RA[a] == "stone") & (ST[a] >= 2)
    lab, n = label(face)
    out = a.copy()
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        if len(ys) < 6:
            continue
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        weathered = rng.random() < 0.14
        for y, x in zip(ys, xs):
            s = 3
            if y == y0:
                s = 4
            elif y == y1:
                s = 2
            if x - x0 <= 1 and y != y1:
                s += 1
            if x == x1 and x1 - x0 >= 3:
                s -= 1
            if TOWER[0] <= x <= TOWER[1] and y >= 39:
                tx = x - TOWER[0]
                if tx < 6:
                    s += 1
                elif TOWER[1] - x < 9:
                    s -= 1 + (TOWER[1] - x < 4)
            if weathered:
                s -= 1
            out[y, x] = T("stone", max(2, min(4, s)))
        if weathered:
            out[y0, x1] = T("stone", 1)
            out[y0 + 1, x0 + 2 if x1 - x0 > 4 else x0] = T("stone", 4)
    # mortar a step darker on the shaded side of the tower
    for y in range(39, BASE):
        for x in range(TOWER[0] + 22, TOWER[1] + 1):
            if wall[y, x] and RA[a[y, x]] == "stone" and ST[a[y, x]] == 1:
                out[y, x] = T("stone", 0)
    # the dark foot of the walls and the tower
    for x in range(20, TOWER[1] + 1):
        if 84 <= x < 125:
            continue
        if ramp(out, x, BASE) == "stone":
            out[BASE, x] = T("stone", 1)
        if ramp(out, x, BASE - 1) == "stone":
            out[BASE - 1, x] = T("stone", min(2, ST[out[BASE - 1, x]]))
    # a shadow under the tower cornice
    for x in range(TOWER[0], TOWER[1] + 1):
        for y, d in ((39, 2), (40, 1)):
            if ramp(out, x, y) == "stone":
                out[y, x] = T("stone", max(1, ST[out[y, x]] - d))
    return out


def tower_top(a):
    a[0:39, 140:] = 0
    P0, P1 = PARAPET
    # the crenel floor and the cornice, lit on the left, shaded on the right
    for x in range(P0, P1 + 1):
        for y, s in ((30, 4), (31, 4), (32, 3), (33, 3), (34, 3), (35, 2), (36, 2), (37, 1), (38, 1)):
            e = 1 if x - P0 < 2 else -1 if P1 - x < 2 else 0
            a[y, x] = T("stone", s + e if s > 1 else s)
    for mx0, mx1 in ((150, 157), (162, 168), (173, 179), (184, 191)):
        for y in range(20, 30):
            for x in range(mx0, mx1 + 1):
                s = 4 if y < 22 else 3
                if x == mx0:
                    s = 4
                elif x == mx1:
                    s = 2
                if y == 25 and mx0 < x < mx1:
                    s = 2  # a course joint
                if y == 29:
                    s = 2
                a[y, x] = T("stone", s)
    # the flag on a pole at the third merlon
    for y in range(0, 20):
        a[y, 173] = T("post", 3)
        a[y, 174] = T("post", 2)
    a[0, 173] = T("gold", 4)
    for y in range(2, 14):
        length = 16 - (y - 2) // 2
        for x in range(175, 175 + length):
            u = (x - 175) % 8
            s = 4 if y == 2 else 2 if y == 13 else 3
            if u in (6, 7):
                s -= 1
            a[y, x] = T("cloth", s)
    for x in range(175, 190):
        a[6, x] = T("gold", 4 if x < 182 else 3)
        a[7, x] = T("gold", 3 if x < 182 else 2)
        a[8, x] = T("gold", 2)


# ---- the door's hood, the lantern ---------------------------------------------------------------
def hood(a):
    cx, cy = DOOR_X, ARCH_CY
    for y in range(cy - 24, BASE - 8):
        for x in range(cx - 24, cx + 25):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy) if dy < 0 else abs(dx)
            if dy >= -6:  # an arc over the door only: it stops short of the window's shutter
                continue
            if 18 < r <= 20.5:
                ang = math.atan2(dy, dx)  # lit at the upper left
                s = 4 if (dx < 0 and (dy < -6 or dx < -5)) else 3 if dx < 6 else 2
                if 0 < y - cy < 4 and False:
                    s = 2
                a[y, x] = T("stone", s)
            elif 20.5 < r <= 21.5:
                a[y, x] = T("stone", 0)
    # the lit keystone
    for y in range(cy - 22, cy - 15):
        for x in range(cx - 2, cx + 3):
            a[y, x] = T("stone", 4)
        a[y, cx - 3] = T("stone", 1)
        a[y, cx + 3] = T("stone", 1)
    a[cy - 16, cx - 2 : cx + 3] = T("stone", 2)


def lantern(a, x=77, y=130):
    for yy in range(y - 4, y + 19):
        for xx in range(x - 10, x + 11):
            d = math.hypot(xx - x, (yy - y - 6) * 1.1)
            if ramp(a, xx, yy) == "stone" and ST[a[yy, xx]] >= 2:
                if d <= 5.5:
                    a[yy, xx] = T("amber", 2)
                elif d <= 8.5:
                    a[yy, xx] = T("amber", 1)
    iron = T("stone", 1)
    a[y - 3, x - 5 : x + 1] = iron
    a[y - 3 : y + 1, x] = iron
    a[y + 1, x - 2 : x + 3] = iron
    a[y + 2 : y + 9, x - 2 : x + 3] = T("amber", 3)
    a[y + 4 : y + 7, x - 1 : x + 2] = T("gold", 3)
    a[y + 5, x] = T("gold", 4)
    a[y + 9, x - 2 : x + 3] = iron
    a[y + 2 : y + 10, x - 3] = iron
    a[y + 2 : y + 10, x + 3] = iron


def outline(a):
    h, w = a.shape
    add = []
    for y in range(h):
        for x in range(w):
            if a[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < h and a[yy, xx]:
                    add.append((x, y, RA[a[yy, xx]]))
                    break
    for x, y, r in add:
        a[y, x] = T(r, 0)


def spring():
    a = seed()
    tower_top(a)
    roof(a)
    a = stone_form(a)
    hood(a)
    lantern(a)
    outline(a)
    return a


# ---- winter -------------------------------------------------------------------------------------
LED = {"stone", "post", "cloth", "gold", "limewash", "cream"}
S7, S6, S5 = I[("lawn", 7)], I[("lawn", 6)], I[("lawn", 5)]


def winter(a):
    h, w = a.shape
    out = a.copy()
    r = lambda x, y: ramp(out, x, y)
    # hip roof: top edge per column, a cap thick on the ridge, thinner on the hips, scalloped
    top = {}
    for x in range(w):
        for y in range(60, 114):
            if r(x, y) == "roof":
                top[x] = y
                break
    for x, y0 in top.items():
        if x > TOWER[0] - 1 or y0 > 112:
            continue
        on_ridge = 49 <= x <= 122
        depth = (9 if on_ridge else 6) + int(round(1.6 * math.sin(x * 0.55) + 1.2 * math.sin(x * 0.23 + 1)))
        if on_ridge and y0 > 78:
            depth = 6
        for d in range(depth):
            y = y0 + d
            if r(x, y) != "roof":
                break
            edge = d >= depth - 1
            shade = x > 122 + (y - 76) * 0.5
            out[y, x] = S5 if edge else (S6 if (shade or d == depth - 2) else S7)
    # drifts down the rakes: a band along each visible roof edge, uneven, with a shaded lower edge
    for y in range(78, 111):
        xs = [x for x in range(w) if r(x, y) == "roof"]
        if not xs:
            continue
        l, rr = min(xs), max(xs)
        wl = 4 + int(round(1.5 * math.sin(y * 0.8) + 1.2 * math.sin(y * 0.31)))
        for x in range(l, l + wl):
            if r(x, y) == "roof":
                out[y, x] = S5 if x == l + wl - 1 else S7
        if rr < TOWER[0] - 2:
            wr = 4 + int(round(1.5 * math.sin(y * 0.9 + 2) + 1.2 * math.sin(y * 0.37)))
            for x in range(rr - wr + 1, rr + 1):
                if r(x, y) == "roof":
                    out[y, x] = S5 if x == rr - wr + 1 else S6
    # the gutter: a continuous bank on the last two rows of the eave
    for x in range(16, TOWER[0] - 1):
        if r(x, 111) == "roof":
            out[111, x] = S7
            out[112, x] = S5 if r(x, 112) == "roof" else out[112, x]
    # ledges with open air above: merlon tops, sills, step, board roof, hood top, cornice
    for y in range(1, h):
        x = 0
        while x < w:
            if r(x, y) in LED and r(x, y - 1) == "" and not (y < 31 and x > 140):
                x1 = x
                while x1 + 1 < w and r(x1 + 1, y) in LED and r(x1 + 1, y - 1) == "":
                    x1 += 1
                if x1 - x >= 3:
                    for xx in range(x, x1 + 1):
                        out[y - 1, xx] = S7
                        if r(xx, y) == "stone" and out[y, xx] != S7:
                            out[y, xx] = S6 if xx < x1 - 1 else S5
                x = x1
            x += 1
    # the merlon tops: a lit drift over the top two rows, with a blue lower edge
    for mx0, mx1 in ((150, 157), (162, 168), (173, 179), (184, 191)):
        for x in range(mx0 + (2 if mx0 == 173 else 0), mx1 + 1):
            out[19, x] = S7 if x > mx0 else S6
            out[20, x] = S7 if x < mx1 else S6
            out[21, x] = S5 if (x * 3) % 4 else S6
    # the board roof (rows 114 to 117, x 26 to 68): a drift on top
    for x in range(26, 69):
        if r(x, 114) == "roof":
            out[113, x] = S7
            out[114, x] = S6 if x % 5 else S7
    # the hood: snow on the upper arc
    cx, cy = DOOR_X, ARCH_CY
    for x in range(cx - 17, cx + 18):
        for y in range(cy - 24, cy - 8):
            if r(x, y) == "stone" and r(x, y - 1) in ("", "roof") and ST[a[y, x]] >= 3:
                out[y, x] = S7
                if r(x, y + 1) == "stone" and abs(x - cx) < 14:
                    out[y + 1, x] = S6
    return out


if __name__ == "__main__":
    sp = spring()
    px.write_indexed(sp, os.path.join(HERE, "outpost.png"))
    px.write_indexed(winter(sp), os.path.join(HERE, "outpost-winter.png"))
    print("wrote outpost and outpost-winter", sp.shape)

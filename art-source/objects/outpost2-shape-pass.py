#!/usr/bin/env python3
"""outpost2-shape-pass: OU2b, the shape pass on the taller Outpost (note 126).

Reads the OU2 pictures (outpost-ou2.png and outpost-ou2-winter.png, kept as the record) and writes
outpost.png and outpost-winter.png (192 by 224, anchor unchanged). Rerunning redoes the whole pass.
  1. the hip roof is redrawn deeper (ridge row 100, was 118; same tile courses, colours, hips);
  2. the lookout window is rebuilt: lintel, shutters, a wider glass with a mullion and a transom,
     a projecting sill, and fresh wall courses around it;
  3. the tower courses are re-laid (course heights 4 to 8 rows, block widths and joints vary,
     per block shade breaks, a few chipped blocks); the rows around the tower windows stay;
  4. the door keeps three iron bands (one thicker at the foot) with hinge straps;
  5. the roof's end at the tower (x 149 to 153) is clipped clean; the lantern halo is trimmed
     off the hood side.
The winter picture gets the same changes, plus a drifted roof, sills and the tower window ledge.
The news board and the lantern keep their height (board centre 31 px over the ground, head top).
Run from art-source/:   python3 objects/outpost2-shape-pass.py
"""
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
RA, ST = px.RAMP_OF, px.STEP_OF
RY, EY = 100, 154  # ridge row and eave row of the roof (was 118 and 154)
S7, S6, S5 = I[("lawn", 7)], I[("lawn", 6)], I[("lawn", 5)]


def T(r, s):
    top = max(k for (rr, k) in I if rr == r)
    return I[(r, int(max(0, min(top, s))))]


def ramp(a, x, y):
    return RA[a[y, x]] if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and a[y, x] else ""


# ---- 1. roof ---------------------------------------------------------------------------------
def roof(a, ry=RY, ey=EY, xr0=49, xr1=122, xe0=14, xe1=156, clip=152):
    n = ey - ry
    for y in range(ry, ey + 1):
        t = (y - ry) / n
        l = int(round(xr0 + (xe0 - xr0) * t))
        r = int(round(xr1 + (xe1 - xr1) * t))
        course, v = divmod(y - ry - 2, 5)
        for x in range(l, min(r, clip) + 1):
            if a[y, x]:
                continue
            if y <= ry + 1:
                s = 5 if y == ry else 4
            else:
                off = 4 if course % 2 else 0
                s = (2, 3, 3, 3, 4)[v]
                if v and (x + off) % 9 == 0 and v < 4:
                    s = 2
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
                    s = max(s, 5)
                if int(shade) == x:
                    s = 1
            if x == l:
                s = 5 if y > ry + 1 else s
            if x == r:
                s = 1
            a[y, x] = T("roof", s)
    # outline: roof step 0 on every empty pixel beside the new roof
    add = []
    for y in range(ry - 2, ey + 1):
        for x in range(10, 154):
            if a[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if ramp(a, x + dx, y + dy) == "roof" and a[y + dy, x + dx] != T("roof", 0):
                    add.append((x, y))
                    break
    for x, y in add:
        a[y, x] = T("roof", 0)


def redo_roof(a, old_roof):
    a[old_roof] = 0
    a[137:148, 153] = T("stone", 0)  # the tower's left edge shows down to the roof
    roof(a)


# ---- 3. tower courses --------------------------------------------------------------------------
FACE = (154, 182)  # front face columns; x 183 is the corner line, 184 to 186 the side face
TOP_M = [46, 53, 59, 67, 73, 79]  # mortar rows (79 and 156 and 219 stay as they were)
BOT_M = [156, 164, 170, 177, 183, 190, 197, 203, 211, 219]


def lay_tower(a):
    rng = random.Random(2612)
    ref_body, ref_mort = a[81].copy(), a[79].copy()
    c0 = FACE[0]

    def blocks(prev):
        for _ in range(40):
            js, pos = [], c0
            while pos <= FACE[1]:
                end = min(pos + rng.choice((4, 5, 6, 7, 8, 9, 10, 12)) - 1, FACE[1])
                if FACE[1] - end <= 3:
                    end = FACE[1]
                if end < FACE[1]:
                    js.append(end + 1)
                pos = end + 2
            if all(abs(j - p) >= 2 for j in js for p in prev):
                return js
        return js

    def course(y0, y1, prev):
        js = blocks(prev)
        edges = [c0 - 1] + js + [FACE[1] + 1]
        h = y1 - y0 + 1
        for b in range(len(edges) - 1):
            xa, xb = edges[b] + 1, edges[b + 1] - 1
            if b == 0:
                xa = c0
            d = rng.choices((0, -1, 1, -2), (58, 22, 10, 10))[0]
            chip = d <= -1 and rng.random() < 0.35
            for y in range(y0, y1 + 1):
                for x in range(xa, xb + 1):
                    base = 3 + d - (1 if x >= FACE[1] - 5 else 0)
                    s = base
                    if y == y0:
                        s = base + 1
                    elif y == y1:
                        s = base - 1
                    elif x >= xb:
                        s = base - 1
                    if x <= xa + 1 and y != y1:
                        s = base + 1
                    if chip and y == y0 and x >= xb - 1:
                        s = 1
                    if chip and y == y1 and x <= xa:
                        s = 1
                    a[y, x] = T("stone", max(2, min(4, s)))
            if b < len(edges) - 2:
                a[y0 : y1 + 1, edges[b + 1]] = T("stone", 1)
            a[y0 : y1 + 1, FACE[1] + 1 : 36] = ref_body[FACE[1] + 1 : 36]
        return js

    def mortar(y):
        a[y, 154:176] = T("stone", 1)
        a[y, 176:187] = ref_mort[176:187]
        a[y, 176:184] = T("stone", 0)

    for ms, first in ((TOP_M, 41), (BOT_M, 157)):
        prev, y0 = [], first
        for m in ms:
            if m > 156 and m != 156 or m < 80:
                if m != ms[0] or ms is TOP_M or m != 156:
                    pass
            if m == 156:
                continue
            if y0 <= m - 1:
                prev = course(y0, m - 1, prev)
            if m != 219 or True:
                mortar(m)
            y0 = m + 1


# ---- 2. window ---------------------------------------------------------------------------------
def lay_wall(a, x0, x1, ms, y_top, y_bot, rng):
    """Fresh wall courses in x0..x1 between mortar rows ms (y_top..y_bot), lit left, shaded right."""
    ys = [y_top - 1] + ms + [y_bot + 1]
    prev = []
    for k in range(len(ys) - 1):
        ya, yb = ys[k] + 1, ys[k + 1] - 1
        if yb < ya:
            continue
        for _ in range(30):
            js, pos = [], x0
            if k % 2:
                pos = x0
            while pos <= x1:
                end = min(pos + rng.choice((6, 7, 8, 9, 11)) - 1, x1)
                if x1 - end <= 3:
                    end = x1
                if end < x1:
                    js.append(end + 1)
                pos = end + 2
            if all(abs(j - p) >= 2 for j in js for p in prev):
                break
        edges = [x0 - 1] + js + [x1 + 1]
        for b in range(len(edges) - 1):
            xa, xb = edges[b] + 1, edges[b + 1] - 1
            d = rng.choices((0, -1, 1), (65, 25, 10))[0]
            for y in range(ya, yb + 1):
                for x in range(xa, xb + 1):
                    base = (3 if x < 141 else 2) + d
                    s = base + 1 if y == ya else (base - 1 if y == yb else base)
                    if x == xa and y != yb:
                        s = base + 1
                    elif x == xb:
                        s = base - 1
                    a[y, x] = T("stone", max(1, min(4, s)))
            if b < len(edges) - 2:
                a[ya : yb + 1, edges[b + 1]] = T("stone", 1)
        for y in (ys[k + 1],):
            if y <= y_bot:
                a[y, x0 : x1 + 1] = T("stone", 1)
        prev = js


def window(a, winter):
    rng = random.Random(9)
    a[163:205, 124:153] = 0
    lay_wall(a, 124, 152, [169, 176, 183, 190, 197, 204], 163, 204, rng)
    a[204, 124:153] = T("stone", 1)
    # lintel and sill (projecting two px each side of the shutters)
    for x in range(125, 151):
        end = x in (125, 150)
        a[163, x] = T("stone", 4)
        a[164, x] = T("stone", 4 if not end else 3)
        a[165, x] = T("stone", 3)
        a[166, x] = T("stone", 2 if not end else 1)
        a[191, x] = T("stone", 4)
        a[192, x] = T("stone", 3 if x < 148 else 2)
        a[193, x] = T("stone", 1)
        a[194, x] = T("stone", 2) if a[194, x] == T("stone", 3) or a[194, x] == T("stone", 4) else a[194, x]
    # shutters and the frame
    for y in range(167, 191):
        for x, tone in ((127, "P4"), (128, "P3"), (129, "P1"), (146, "P4"), (147, "P3"), (148, "P1")):
            a[y, x] = I[("post", int(tone[1]))]
        a[y, 130] = a[y, 145] = T("stone", 1)
    a[167, 127:149] = T("stone", 1)
    a[190, 127:149] = T("stone", 1)
    # glass: two lights of six, a mullion of two, a transom at rows 175 and 176
    for y in range(168, 190):
        for x in range(131, 145):
            a[y, x] = I[("glass", 1 if y < 175 else 2)]
        a[y, 137] = T("stone", 4)
        a[y, 138] = T("stone", 3)
    a[175, 131:145] = T("stone", 4)
    a[176, 131:145] = T("stone", 3)
    a[168, 131:145] = I[("glass", 1)]
    for x in (131, 139):  # a lit left edge in each light
        a[177:189, x] = I[("glass", 3)]
        a[169:174, x] = I[("glass", 3)]
    # a shade under the sill on the fresh wall
    for x in range(126, 150):
        if ramp(a, x, 194) == "stone":
            a[194, x] = T("stone", min(2, ST[a[194, x]]))
    if winter:
        for x in range(126, 150):
            if 127 <= x <= 148:
                a[191, x] = S7 if x not in (126, 149) else S6
            a[192, x] = S6 if 128 <= x <= 147 else a[192, x]


# ---- 4. door -----------------------------------------------------------------------------------
def door(a):
    DX0, DX1 = 90, 119
    plain = a[188, DX0 : DX1 + 1].copy()
    for y in (185, 186, 199, 200):
        a[y, DX0 : DX1 + 1] = plain
    P = lambda s: I[("post", s)]
    band = [(165, 2), (192, 2), (212, 2)]  # rows kept: 165-166 (arch) and 212-213 (foot)
    for y in (192, 193):
        for x in range(DX0, DX1 + 1):
            if a[y, x] and ramp(a, x, y) == "post":
                a[y, x] = T("stone", 1 if y == 192 else 0)
    # hinge straps: a plate at each outer edge, three rows thick, a rivet, tapering inward
    for yb in (166, 193, 213):
        for side in (0, 1):
            for k in range(9):
                x = DX0 + k if side == 0 else DX1 - k
                thick = 3 if k < 6 else 2
                rows = (yb - 1, yb, yb + 1) if thick == 3 else (yb, yb + 1)
                for y in rows:
                    if ramp(a, x, y) in ("post", "stone"):
                        a[y, x] = T("stone", 0 if y >= yb else 1)
            xr = DX0 + 2 if side == 0 else DX1 - 2
            if ramp(a, xr, yb) == "stone":
                a[yb, xr] = T("stone", 3)


# ---- 5. roof end and halo -----------------------------------------------------------------------
def halo(a):
    for y in range(172, 200):
        for x in list(range(66, 72)) + list(range(84, 92)):  # the halo is the amber ramp, steps 1 and 2
            if a[y, x] and RA[a[y, x]] == "amber" and ST[a[y, x]] <= 2:
                # the stone beside it in the same row
                s = 3
                for xx in range(x + 1, 93) if x >= 84 else range(x - 1, 60, -1):
                    if ramp(a, xx, y) == "stone":
                        s = ST[a[y, xx]]
                        break
                a[y, x] = T("stone", s)


# ---- winter ------------------------------------------------------------------------------------
def snow_roof(out, ry=RY, ey=EY):
    h, w = out.shape
    r = lambda x, y: ramp(out, x, y)
    top = {}
    for x in range(w):
        for y in range(ry - 2, ey):
            if r(x, y) == "roof":
                top[x] = y
                break
    for x, y0 in top.items():
        if x > 153 or y0 > ey:
            continue
        on_ridge = 49 <= x <= 122
        depth = (9 if on_ridge else 6) + int(round(1.6 * math.sin(x * 0.55) + 1.2 * math.sin(x * 0.23 + 1)))
        if on_ridge and y0 > ry + 2:
            depth = 6
        for d in range(depth):
            y = y0 + d
            if r(x, y) != "roof":
                break
            edge = d >= depth - 1
            shade = x > 122 + (y - ry) * 0.5
            out[y, x] = S5 if edge else (S6 if (shade or d == depth - 2) else S7)
    for y in range(ry + 2, ey - 1):
        xs = [x for x in range(w) if r(x, y) == "roof"]
        if not xs:
            continue
        l, rr = min(xs), max(xs)
        wl = 4 + int(round(1.5 * math.sin(y * 0.8) + 1.2 * math.sin(y * 0.31)))
        for x in range(l, l + wl):
            if r(x, y) == "roof":
                out[y, x] = S5 if x == l + wl - 1 else S7
        if rr < 152:
            wr = 4 + int(round(1.5 * math.sin(y * 0.9 + 2) + 1.2 * math.sin(y * 0.37)))
            for x in range(rr - wr + 1, rr + 1):
                if r(x, y) == "roof":
                    out[y, x] = S5 if x == rr - wr + 1 else S6
    for x in range(16, 153):
        if r(x, ey - 1) == "roof":
            out[ey - 1, x] = S7
            out[ey, x] = S5 if r(x, ey) == "roof" else out[ey, x]


def tower_sill_snow(a):
    xs = [x for x in range(156, 186) if ramp(a, x, 126) == "stone" and ST[a[126, x]] == 4]
    for x in xs[1:-1]:
        a[125, x] = S7
        a[126, x] = S7
        a[127, x] = S6


# ---- run ----------------------------------------------------------------------------------------
for suffix in ("", "-winter"):
    old_spring = px.read_indexed(os.path.join(HERE, "outpost-ou2.png"))
    a = px.read_indexed(os.path.join(HERE, f"outpost-ou2{suffix}.png"))
    old_roof = (RA_MASK := np.zeros(a.shape, bool))
    for y in range(80, 157):
        for x in range(10, 154):
            if old_spring[y, x] and RA[old_spring[y, x]] == "roof":
                RA_MASK[y, x] = True
    redo_roof(a, RA_MASK)
    if suffix:
        snow_roof(a)
    window(a, bool(suffix))
    lay_tower(a)
    if suffix:
        tower_sill_snow(a)
    door(a)
    halo(a)
    px.write_indexed(a, os.path.join(HERE, f"outpost{suffix}.png"))
    print("wrote outpost" + suffix, a.shape)

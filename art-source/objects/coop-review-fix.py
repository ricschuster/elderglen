#!/usr/bin/env python3
"""coop-review-fix: the F1r review fixes on the base coop (note 137), reproducible.

Loads the F1b PNG (objects/coop.png as the shape pass left it, kept as build/coop-f1b.png the
first time this runs, so a rerun is deterministic), applies the review fixes and writes
objects/coop.png and coop-winter.png. Geometry (roof masks, rake) comes from
coop-shape-pass.py; nothing is reseeded. Size, anchor, footprint and door are unchanged.

  1. Roof planes repainted to the cottage's thatch: one step darker, light falling from the
     ridge, a darker rim, zone edges broken by streaks down the slope, no dither.
  2. Pen: the back hurdle raised 3 px; a light ground floor with horizontal straw, flat
     scratched patches and claw marks, a shadow band under the back hurdle and the wall, a
     trough with a top face and a ground shadow; darker hurdles.
  3. Hen hatch: guides, slide board and high lintel gone; a low dark arch on the sill.
  4. Ridge: a thatch roll with a lighter block cut skirt and a notched edge, no bark.
  5. Winter: roof snow with an even lumpy lower edge at the side eaves, no moss; pen snow
     with shadows and tracks, hurdles dark with snow on the upper rods and stake heads.

Run from art-source/:  python3 objects/coop-review-fix.py
"""
import importlib.util
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("coop_shape_pass", os.path.join(HERE, "coop-shape-pass.py"))
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)

c, h2, erode_dist, smooth1, rake = sp.c, sp.h2, sp.erode_dist, sp.smooth1, sp.rake
W, H, APX, RL, RR = sp.W, sp.H, sp.APX, sp.RL, sp.RR
EAVE_Y, APEX_Y, VERGE = sp.EAVE_Y, sp.APEX_Y, sp.VERGE
HX0, HX1, HY0, HY1 = sp.HX0, sp.HX1, sp.HY0, sp.HY1
PL = sp.PL

SRC = os.path.join(HERE, "coop.png")
F1B_COPY = os.path.join(HERE, "..", "build", "coop-f1b.png")
RIDGE_BOT = int(round(rake(APX))) - VERGE


def ramp(img, x, y):
    return px.RAMP_OF[img[y, x]] if 0 <= y < H and 0 <= x < W and img[y, x] else None


def step(img, x, y):
    return px.STEP_OF[img[y, x]] if img[y, x] else -1


def masks():
    scratch = np.zeros((H, W), dtype=np.uint8)
    plane, lip = sp.roof(scratch)
    return plane, lip


# ================================================================= 1 and 4: roof
def roof(img, plane, lip):
    full = plane | lip
    p = np.pad(full, 1)
    edge = plane & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    ed = erode_dist(full, 7)
    k = (EAVE_Y - APEX_Y) / (APX - RL)
    lo = sp.noise(W, H, 10, 201) - 0.5
    pl = np.pad(lip, 1)
    near_lip = pl[:-2, 1:-1] | pl[2:, 1:-1]
    streak = {True: smooth1(200, 3, 211), False: smooth1(200, 3, 212)}
    for y in range(H):
        for x in range(W):
            if not plane[y, x] or edge[y, x]:
                continue
            left = x < APX
            u = abs(x + 0.5 - APX) / (APX - RL)
            e = ed[y, x]
            if left:
                v = 3.85 + 1.1 * max(0.0, 0.55 - u) / 0.55 - 0.5 * max(0.0, u - 0.5) / 0.5
            else:
                v = 3.4 + 0.8 * max(0.0, 0.45 - u) / 0.45 - 0.4 * max(0.0, u - 0.5) / 0.5
            v += 0.45 * lo[y, x]
            v -= 1.15 * max(0.0, 1 - (e - 1) / 3.0)
            v -= 0.9 * max(0.0, u - 0.78) / 0.22
            if near_lip[y, x]:
                v -= 0.5
            s = int(round(y + k * x)) if left else int(round(y - k * x))
            seg = int((abs(x - APX) + 2 * (s % 3)) // 5)
            st = 0.9 * (streak[left][s % 200] - 0.5)
            r_ = h2(s, seg, 17)
            st += 0.75 if r_ > 0.86 else -0.75 if r_ < 0.1 else 0
            img[y, x] = c("thatch", int(min(6, max(2, np.floor(v + st + 0.5)))))
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c("thatch", 0)
    # moss: small soft clumps low on the planes, as on the cottage
    for mx, my, cells in ((54, 42, ((0, 0, 3), (1, 0, 3), (-1, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 2))),
                          (10, 48, ((0, 0, 3), (1, 0, 2), (0, 1, 2), (-1, 1, 2))),
                          (49, 25, ((0, 0, 3), (1, 0, 2), (0, 1, 2)))):
        for dx, dy, s_ in cells:
            if plane[my + dy, mx + dx] and ed[my + dy, mx + dx] > 2:
                img[my + dy, mx + dx] = c("leaf", s_)
    # the ridge: a thatch roll, lit left, with a lighter block cut skirt and a notched edge
    roll = {APX - 2: 5, APX - 1: 6, APX: 5, APX + 1: 4}
    skirt = {APX - 4: 5, APX - 3: 5, APX + 2: 4, APX + 3: 4}
    for y in range(0, RIDGE_BOT + 1):
        for x in range(APX - 6, APX + 6):
            if not plane[y, x] or edge[y, x]:
                continue
            notch = (y + (1 if x > APX else 0)) % 4 != 0
            if x in roll:
                s_ = roll[x]
                if x == APX - 1 and y % 5 == 3:
                    s_ = 5
            elif x in skirt:
                s_ = skirt[x]
            elif x == APX - 5:
                s_ = 5 if notch else 3
            elif x == APX + 4:
                s_ = 4 if notch else 2
            else:
                continue
            if y <= 1 and x in skirt:
                s_ -= 1
            img[y, x] = c("thatch", s_)


# ================================================================= 3: hatch
def hatch(img):
    # the wall comes back over the old guides and board; the bays repaint the whole wall the
    # same as F1b (deterministic), the hatch zone included, so redraw the hatch after
    sp.wall_bays(img)
    gx0, gx1 = HX0 - 1, HX1 + 1
    ox0, ox1, oy0, oy1 = HX0, HX1, HY0, HY1
    for y in range(oy0, oy1 + 1):
        for x in range(ox0, ox1 + 1):
            img[y, x] = c("void", 0)
    for (x, y) in ((ox0, oy0), (ox1, oy0), (ox0 + 1, oy0), (ox1 - 1, oy0), (ox0, oy0 + 1), (ox1, oy0 + 1)):
        img[y, x] = c("siding", 2)
    # a short oak lintel just over the arch, and plain jambs down to the sill
    img[oy0 - 1, gx0:gx1 + 1] = c("siding", 5)
    img[oy0 - 1, gx0] = c("siding", 4)
    img[oy0 - 1, gx1] = c("siding", 2)
    img[oy0 - 2, gx0 + 1:gx1] = c("siding", 1)
    for y in range(oy0, oy1 + 1):
        img[y, gx0] = c("siding", 4)
        img[y, gx1] = c("siding", 1)
    # the old slide board's pull ring is gone with the board
    if ramp(img, (gx0 + gx1) // 2, HY0 - 5) == "stone":
        img[HY0 - 5, (gx0 + gx1) // 2] = img[HY0 - 5, (gx0 + gx1) // 2 - 1]
    # bedding straw just inside the threshold, dark above it
    for x, s_ in ((ox0 + 1, 4), (ox0 + 2, 3), (ox0 + 4, 4), (ox0 + 5, 3), (ox0 + 6, 4)):
        img[oy1, x] = c("thatch", s_)


# ================================================================= 2: pen
SX = [64, 69, 74, 79, 84, 89, 94]
SHADE = np.zeros((H, W), int)   # the pen floor's shade (2 deep, 1 soft), for the winter
BACK_BASE = 70


def pen(img):
    fence = np.zeros((H, W), bool)
    floor = np.zeros((H, W), bool)
    for y in range(58, H):
        for x in range(PL, W):
            if y >= 63 or x >= 66:
                img[y, x] = 0
    fy0, fy1 = BACK_BASE + 1, 96
    # ---- ground: trampled earth under loose straw, the straw thick by the house and the trough
    # and thinning to bare earth and grass at the far side; shade under the back hurdle and the
    # wall, short stake shadows falling down and right (they say ground, not a board)
    for y in range(fy0, fy1 + 1):
        for x in range(PL, 93):
            if y == fy1 and h2(x, y, 5) > 0.5:
                continue
            floor[y, x] = True
            img[y, x] = c("dirt", 2)
    # the straw mat: one irregular shape, thick by the house and round the trough, bare earth
    # beyond it; inside, long flat wisps (light) with a dark gap under some
    mn = sp.noise(W, H, 5, 401) - 0.5
    mat = np.zeros((H, W), bool)
    for y in range(fy0, fy1 + 1):
        for x in range(PL, 93):
            d = 0.95 - 0.75 * (x - PL) / 30
            d += 0.55 * max(0.0, 1 - (((x - 78) / 10) ** 2 + ((y - 79) / 5) ** 2))
            if floor[y, x] and d + 0.6 * mn[y, x] > 0.5:
                mat[y, x] = True
                img[y, x] = c("thatch", 5)
    for y in range(fy0 + 1, fy1 + 1):
        x = PL + (y * 3) % 5
        while x < 93:
            ln = 3 + int(h2(x, y, 402) * 3)
            if h2(x, y, 403) < 0.5:
                for t in range(ln):
                    if x + t < 93 and mat[y, x + t]:
                        img[y, x + t] = c("thatch", 6)
                if y + 1 <= fy1 and mat[y + 1, x + 1] and h2(x, y, 404) < 0.5:
                    img[y + 1, x + 1] = c("thatch", 4)
            x += ln + 2 + int(h2(x, y, 405) * 4)
    # loose straws on the bare earth
    for x, y in ((86, 77), (89, 82), (84, 88), (88, 92), (82, 94)):
        for t in range(3):
            if floor[y, x + t] and not mat[y, x + t]:
                img[y, x + t] = c("thatch", 6 if t < 2 else 4)
    # a tuft or two of grass at the far front corner
    for x, y in ((90, 93), (87, 96)):
        for dx, dy, v in ((0, 0, 4), (1, 0, 3), (0, -1, 5), (-1, 0, 2)):
            if floor[y + dy, x + dx] and x + dx < 93:
                img[y + dy, x + dx] = c("lawn", v)
    # shade: under the back hurdle (dappled by its gaps) and along the house wall
    def shade(x, y, deep):
        if not floor[y, x]:
            return
        SHADE[y, x] = 2 if deep else 1
        if mat[y, x]:
            img[y, x] = c("thatch", 3 if deep else 4)
        else:
            img[y, x] = c("dirt", 1)
    for x in range(PL, 93):
        shade(x, fy0, True)
        if h2(x // 2, 0, 31) > 0.3:
            shade(x, fy0 + 1, True)
    for y in range(fy0, fy1 + 1):
        shade(PL, y, True)
        shade(PL + 1, y, y < fy0 + 4 or h2(0, y // 2, 34) > 0.5)
        if y < fy0 + 6:
            shade(PL + 2, y, y < fy0 + 3)
    for sx in SX[1:-1]:  # stake shadows from the back hurdle's feet
        for k in range(3):
            shade(sx + 1 + k, fy0 + 1 + k, True)
    # hens' scratchings: little claw marks in the bare earth
    for x, y in ((87, 79), (89, 86), (85, 84), (90, 76)):
        for dx, dy in ((0, 0), (2, 0), (1, 1)):
            if floor[y + dy, x + dx] and not mat[y + dy, x + dx]:
                img[y + dy, x + dx] = c("dirt", 1)
    # ---- the trough: a box with its open top seen from above, a shadow on the ground
    tx0, tx1, ty0 = 73, 83, 76
    for x in range(tx0 + 1, tx1 + 3):
        for y in (ty0 + 5, ty0 + 6):
            if floor[y, x] and not (y == ty0 + 6 and x in (tx0 + 1, tx1 + 2)):
                img[y, x] = c("dirt", 1)
                SHADE[y, x] = 2 if y == ty0 + 5 else 1
    for y in range(ty0, ty0 + 5):
        for x in range(tx0, tx1 + 1):
            if y == ty0 and x in (tx0, tx1):
                continue
            if y == ty0:
                s_ = 5            # far rim, lit
            elif y in (ty0 + 1, ty0 + 2):
                s_ = 1            # inside
            elif y == ty0 + 3:
                s_ = 4            # near rim
            else:
                s_ = 2            # front board
            if x == tx0 and y > ty0:
                s_ = 4 if y < ty0 + 3 else 3
            if x == tx1 and y > ty0:
                s_ = 2 if y < ty0 + 3 else 1
            img[y, x] = c("siding", s_)
    for x in range(tx0 + 1, tx1):
        img[ty0 + 1, x] = c("thatch", 5 if x % 3 else 3)
        if x % 4 == 1:
            img[ty0 + 2, x] = c("thatch", 4)
    for x, y in ((tx0 - 2, ty0 + 4), (tx1 + 3, ty0 + 2), (tx1 + 2, ty0 + 3)):
        img[y, x] = c("thatch", 5)

    # ---- hurdles, darker than the floor
    def stake(x, top, foot, back):
        lit, sh = (3, 1) if back else (4, 2)
        for y in range(top, foot + 1):
            img[y, x] = c("bark", lit)
            img[y, x + 1] = c("bark", sh)
            fence[y, x] = fence[y, x + 1] = True
        img[top, x] = c("bark", lit + 2)
        kind = int(h2(x, top, 3) * 3)
        if kind == 0:
            img[top, x + 1] = c("bark", 0)
        elif kind == 1:
            img[top - 1, x] = c("bark", lit + 1)
            fence[top - 1, x] = True
        img[foot, x] = c("bark", 1)
        img[foot, x + 1] = c("bark", 0)

    def rod(x0, x1, y, band, back):
        hi, lo_ = (4, 2) if back else (5, 2)
        for x in range(x0, x1 + 1):
            near = min(range(len(SX)), key=lambda i: abs(SX[i] + 0.5 - x))
            sx = SX[near]
            over = (near + band) % 2 == 0
            if sx <= x <= sx + 1 and not over:
                continue
            row = y + (0 if over else 1)
            twist = (x // 2 + band) % 3
            img[row, x] = c("bark", hi if twist else hi - 1)
            img[row + 1, x] = c("bark", lo_)
            fence[row, x] = fence[row + 1, x] = True

    tops_b = [63, 60, 62, 61, 60, 61, 59]
    for i, sx in enumerate(SX):
        stake(sx, tops_b[i], BACK_BASE, True)
    rod(66, 93, BACK_BASE - 8, 0, True)
    rod(PL, 93, BACK_BASE - 3, 1, True)
    # the right side seen edge on: a thin woven strip with rod ends and mid stake heads
    for y in range(BACK_BASE - 9, 98):
        img[y, 94] = c("bark", 3 if y % 3 else 4)
        img[y, 95] = c("bark", 1)
        fence[y, 94] = fence[y, 95] = True
    for ry in range(BACK_BASE - 6, 95, 5):
        img[ry, 93] = c("bark", 4)
        img[ry + 1, 93] = c("bark", 2)
        fence[ry:ry + 2, 93] = True
    for hy in (77, 84, 91):
        img[hy - 2, 94] = c("bark", 5)
        img[hy - 2, 95] = c("bark", 1)
        img[hy - 1, 94] = c("bark", 4)
        fence[hy - 2:hy, 94:96] = True
    tops_f = [86, 85, 87, 85, 86, 87, 85]
    for i, sx in enumerate(SX):
        stake(sx, tops_f[i], 97, False)
    rod(PL, 93, 88, 0, False)
    rod(PL, 93, 94, 1, False)
    return fence, floor, tops_b, tops_f


# ================================================================= 5: winter
def winter(img, plane, lip, fence, floor, tops_b, tops_f):
    out = sp.snow(img, plane, np.zeros_like(fence), np.zeros_like(floor), lip)
    full = plane | lip
    ed = erode_dist(full, 7)
    p = np.pad(full, 1)
    edge = plane & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    lump = smooth1(H, 4, 301)
    # roof: one blanket, an even lumpy lower edge at the side eaves over a band of shaded thatch
    for y in range(H):
        for x in range(W):
            if not plane[y, x] or edge[y, x]:
                continue
            left = x < APX
            u = abs(x + 0.5 - APX) / (APX - RL)
            # the exposed band: the last few px of each side eave, under the snow's edge
            band = 2 + int(round(1.6 * lump[y])) if u > 0.82 else 0
            side = (x - RL) if left else (RR - x)
            if side < band and u > 0.82:
                out[y, x] = c("thatch", 2 if side < band - 1 else 1)
                continue
            if side == band and u > 0.82:
                v = 4 if left else 2      # the rounded snow edge, shaded under
            elif left:
                v = 7 if ed[y, x] > 2 else 6
            else:
                v = 5 if ed[y, x] > 2 else 4
                if abs(x - APX) < 9:
                    v = 6
            out[y, x] = c("lawn", v)
    # the ridge roll still shows under the snow: a soft seam each side
    for y in range(2, RIDGE_BOT + 1):
        for x, v in ((APX - 3, 6), (APX + 2, 4), (APX + 3, 3)):
            if plane[y, x] and not edge[y, x]:
                out[y, x] = c("lawn", v)
    # no moss in winter anywhere on the roof
    for y, x in zip(*np.nonzero(full)):
        if ramp(out, x, y) == "leaf":
            out[y, x] = c("lawn", 6)
    # pen floor: snow, blue-grey shade under the back hurdle, the wall and the trough, hen tracks
    for y, x in zip(*np.nonzero(floor)):
        r = ramp(img, x, y)
        if fence[y, x] or r not in ("dirt", "thatch"):
            continue
        out[y, x] = c("lawn", {2: 1, 1: 3}.get(SHADE[y, x], 5))
    for x, y in ((67, 80), (70, 82), (73, 84), (86, 79), (89, 81), (80, 88), (83, 90)):
        for dx, dy in ((0, 0), (1, 1), (-1, 1)):
            if floor[y + dy, x + dx] and not fence[y + dy, x + dx]:
                out[y + dy, x + dx] = c("lawn", 2)
    for x, y in ((78, 82), (81, 83)):  # a tuft of straw by the trough still shows
        out[y, x] = c("thatch", 5)
        out[y, x + 1] = c("thatch", 4)
    # trough: snow fills it, rim dark below
    for x in range(74, 83):
        out[77, x] = c("lawn", 7)
        out[78, x] = c("lawn", 5)
    # hurdles stay dark: snow as a line on the upper rods and caps on the stake heads
    for base, back in ((BACK_BASE - 8, True), (88, False)):
        for x in range(PL, 94):
            for y in (base, base + 1):
                if fence[y, x] and ramp(img, x, y) == "bark" and not fence[y - 1, x]:
                    out[y, x] = c("lawn", 7)
                    break
    for tops in (tops_b, tops_f):
        for sx, t in zip(SX, tops):
            for x in (sx, sx + 1):
                if x > 95:
                    continue
                yy = t - 1 if fence[t - 1, x] else t
                out[yy, x] = c("lawn", 7)
    for hy in (77, 84, 91, BACK_BASE - 9):
        out[hy - 2 if hy != BACK_BASE - 9 else hy, 94] = c("lawn", 7)
    return out


def main():
    os.makedirs(os.path.dirname(F1B_COPY), exist_ok=True)
    if not os.path.exists(F1B_COPY):
        shutil.copy(SRC, F1B_COPY)
    img = px.read_indexed(F1B_COPY).copy()
    plane, lip = masks()
    roof(img, plane, lip)
    hatch(img)
    fence, floor, tops_b, tops_f = pen(img)
    px.write_indexed(img, SRC)
    px.write_indexed(winter(img, plane, lip, fence, floor, tops_b, tops_f),
                     os.path.join(HERE, "coop-winter.png"))
    print("wrote coop and coop-winter", img.shape)


if __name__ == "__main__":
    main()

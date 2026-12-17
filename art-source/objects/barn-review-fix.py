#!/usr/bin/env python3
"""barn-review-fix: the F2br review fixes on the base barn (note 137), reproducible.

Loads the F2bb PNGs (objects/barn.png and barn-winter.png as the shape pass left them, kept as
build/barn-f2bb.png and barn-winter-f2bb.png the first time this runs, so a rerun is
deterministic), applies the review fixes and writes both PNGs. Roof geometry (planes, hips, ridge,
gable masks) comes from barn-shape-pass.py run on the F2ba seed in memory; nothing is reseeded.
Size 112 by 128, anchor (56, 127), footprint, door opening (x 44 to 67, rows 82 to 123), door
tile, the cross gable (the big tier's loft door spot), the right bay window (the deluxe's second
door) and the left bay (its stone end wall) unchanged. No dither, noise or generated streaks:
every streak, lump and spar below is from a hand list.

  1. Main thatch: the embossed noise field (dark blotches that read as rot) replaced by the
     cottage's calm planes: a flat value per band (lit under the ridge, darker toward the eave,
     ragged band edges from a hand list), a step darker into the right hip, then straw streaks
     one by one from a hand list. Hips flat: the left lit, the right in shade.
  2. Hip outline: the jitter on both hip slopes removed, so the outline steps evenly; the few
     straw ends standing proud are kept.
  3. Ridge: spars between the liggers and a block cut skirt of points with shade under each
     point (the cottage's ridge), in place of the plain band with a dashed skirt.
  4. Cross gable ridge: the bark rungs (read as a ladder) gone; a plain rounded roll, lit left,
     shade right.
  5. Gable verge ends: tucked onto the main eave lip, no longer hanging over the wall plate.
  6. Doors: the braces stop a plank short of the meeting stiles, so each leaf reads as ledged
     and braced (no chevron); the latch bar moved onto the middle ledge, clear of the braces.
  7. Winter: rebuilt from the fixed summer with the shape pass's snow; the blanket's banding
     and the small arc lumps replaced by a calm blanket with a lit crest above the ragged edge,
     a soft turn into the right hip, and four rounder lumps with a blue grey underside and a
     cast shadow; the ridge points show through the snow.

Run from art-source/:  python3 objects/barn-review-fix.py
"""
import importlib.util
import os
import random
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("barn_shape_pass", os.path.join(HERE, "barn-shape-pass.py"))
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)

c, h2, rs, erode_dist = sp.c, sp.h2, sp.rs, sp.erode_dist
W, H = sp.W, sp.H
RIDGE_TOP, RIDGE_Y, RX0, RX1, LIP_T, EAVE = sp.RIDGE_TOP, sp.RIDGE_Y, sp.RX0, sp.RX1, sp.LIP_T, sp.EAVE
GC = sp.GC
DX0, DX1, DY0, FOOT = sp.DX0, sp.DX1, sp.DY0, sp.FOOT

SRC = os.path.join(HERE, "barn.png")
SRC_W = os.path.join(HERE, "barn-winter.png")
BUILD = os.path.join(HERE, "..", "build")
F2BB = os.path.join(BUILD, "barn-f2bb.png")
F2BB_W = os.path.join(BUILD, "barn-winter-f2bb.png")
SEED = os.path.join(BUILD, "barn-f2ba.png")

# ragged band edges of the main thatch (rows added to the band limits), by column, by hand
BAND_OFF = [0, 3, -1, 1, 4, 0, -2, 2, 0, 5, 1, -1, 3, 0, -3, 1, 2, -1, 4, 0, 1, -2, 3, 0, -1, 2, 0, 4, -2, 1, 0, 3]
# straw streaks on the front plane: (x, top row, length, +1 lighter or -1 darker), by hand
STREAKS = [
    (20, 24, 3, 1), (24, 20, 4, 1), (31, 22, 3, 1), (37, 19, 4, -1), (44, 21, 3, 1), (50, 19, 4, 1),
    (63, 20, 3, 1), (70, 22, 4, -1), (77, 19, 3, 1), (84, 21, 4, 1), (29, 26, 3, -1), (41, 25, 4, 1),
    (47, 27, 3, -1), (66, 26, 3, 1), (74, 25, 4, 1), (81, 27, 3, -1), (88, 24, 3, 1),
    (17, 33, 4, 1), (23, 31, 5, -1), (28, 36, 4, 1), (35, 33, 3, 1), (40, 38, 4, -1), (19, 41, 3, -1),
    (25, 44, 4, 1), (31, 41, 3, -1), (14, 48, 4, 1), (22, 50, 3, -1), (27, 48, 4, 1), (73, 34, 4, 1),
    (78, 31, 3, -1), (84, 35, 4, 1), (90, 32, 3, -1), (76, 40, 3, 1), (82, 43, 4, -1), (88, 40, 3, 1),
    (93, 46, 4, -1), (79, 49, 3, 1), (86, 51, 4, 1),
    (8, 58, 4, -1), (13, 62, 3, 1), (19, 57, 4, -1), (24, 60, 3, 1), (10, 66, 3, -1), (17, 67, 4, -1),
    (26, 65, 3, 1), (84, 57, 4, -1), (89, 60, 3, 1), (95, 56, 4, -1), (99, 63, 3, -1), (91, 66, 4, -1),
    (85, 64, 3, 1),
]
# hip streaks, running out and down: (x, top row, length, step change)
HIP_STREAKS = [(14, 30, 4, 1), (10, 44, 4, -1), (6, 58, 3, -1), (97, 30, 4, 1), (101, 44, 4, 1), (104, 58, 3, -1)]
# winter lumps on the blanket: (centre x, centre row, half width, half height), by hand
LUMPS = [(24, 41, 6, 3), (41, 30, 5, 2.5), (75, 32, 5, 2.5), (89, 46, 6, 3)]
NOTCH = 8                                   # the ridge skirt's point spacing (the cottage's)


def masks():
    """Run the shape pass's geometry on the F2ba seed in memory: the main roof with the hip
    jitter off, the cross gable, and the pixels the cross gable paints on the main plane."""
    img = px.read_indexed(SEED).copy()
    orig = sp.smooth1
    sp.smooth1 = lambda n, cell, salt: [0.5] * n if salt in (201, 202) else orig(n, cell, salt)
    try:
        plane, lhip, rhip, ridge, lip, _ = sp.main_roof(img, random.Random(2117))
    finally:
        sp.smooth1 = orig
    a = img.copy()
    gplane, glip, gtop, glb, glt = sp.cross_gable(img, random.Random(5))
    gmade = (a != img) & plane & ~gplane & ~glip
    return dict(plane=plane, lhip=lhip, rhip=rhip, ridge=ridge, lip=lip, gplane=gplane, glip=glip,
                gtop=gtop, glb=glb, glt=glt, gmade=gmade)


def rhip_x(y):
    return W - 1 - sp.hip_line(y)


# ================================================================= 1 and 2: main thatch
def main_thatch(img, f2bb, m):
    plane, lhip, rhip, ridge = m["plane"], m["lhip"], m["rhip"], m["ridge"]
    gm = m["gplane"] | m["glip"]
    front = plane & ~lhip & ~rhip & ~gm
    # clear the old roof's thatch outside the new outline (the jitter and its straw ends)
    for y in range(RIDGE_TOP, LIP_T):
        for x in range(W):
            if rs(img, x, y)[0] == "thatch" and not (plane[y, x] or ridge[y, x] or gm[y, x]):
                img[y, x] = 0
    ed = erode_dist(plane, 3)
    for y, x in zip(*np.nonzero(plane & ~gm)):
        o = BAND_OFF[x % len(BAND_OFF)]
        o2 = BAND_OFF[(x + 11) % len(BAND_OFF)]
        if lhip[y, x]:
            v = 5 if y < 46 + o else 4
            if ed[y, x] == 2:
                v -= 1
        elif rhip[y, x]:
            v = 3 if y < 30 + o else 2
        else:
            v = 5 if y < 30 + o else 4 if y < 54 + o2 else 3
            if x > rhip_x(y) - 5:
                v -= 1                                              # turning into the right hip
        if y == LIP_T - 1:
            v = 1 if rhip[y, x] else 2                              # the dark line over the lip
        img[y, x] = c("thatch", v)
    # the hip arrises: a lit seam on the left, a dark one on the right (the shape pass's)
    for y in range(RIDGE_Y, LIP_T - 1):
        for x in range(1, W - 1):
            if lhip[y, x] and front[y, x + 1]:
                img[y, x + 1] = c("thatch", 6 if y < 46 else 5)
            if rhip[y, x] and front[y, x - 1]:
                img[y, x] = c("thatch", 1)
    for x, y0, ln, d in STREAKS:
        for y in range(y0, y0 + ln):
            if front[y, x] and ed[y, x] >= 2 and y < LIP_T - 1:
                img[y, x] = c("thatch", max(2, min(6, px.STEP_OF[img[y, x]] + d)))
    for x0, y0, ln, d in HIP_STREAKS:
        sgn = -1 if x0 < W // 2 else 1
        for t in range(ln):
            x, y = x0 + sgn * (t // 2), y0 + t
            if (lhip[y, x] or rhip[y, x]) and ed[y, x] >= 2:
                img[y, x] = c("thatch", max(1, min(6, px.STEP_OF[img[y, x]] + d)))
    # the cross gable's own marks on the main plane (valley shade, cap, cap shadow) come back
    img[m["gmade"]] = f2bb[m["gmade"]]


# ================================================================= 3: ridge
def ridge(img, m):
    rmask = m["ridge"]
    for y in range(RIDGE_TOP + 1, RIDGE_Y + 3):
        for x in range(W):
            if not rmask[y, x] or rs(img, x, y) == ("thatch", 0):
                continue
            s = 6 if y < RIDGE_Y else 5
            if x > RX1 - 7 or x < RX0 + 3:
                s -= 1
            img[y, x] = c("thatch", s)
    for ly in (RIDGE_Y - 3, RIDGE_Y):                               # the liggers
        for x in range(RX0 + 2, RX1 - 1):
            img[ly, x] = c("bark", 3 if (x + ly) % 3 else 2)
    for x in range(RX0 + 5, RX1 - 3, NOTCH):                        # spars between them
        img[RIDGE_Y - 2:RIDGE_Y, x] = c("bark", 4 if x < RX1 - 7 else 3)
    # the skirt: points hanging below the band, shade under each point, notches between
    for x in range(RX0 + 3, RX1 - 2):
        d = abs(((x - RX0 - 3) % NOTCH) - NOTCH // 2)
        d = NOTCH // 2 - d                                          # 0 at a notch
        pb = RIDGE_Y + 1 + min(d, 2)
        dark = 1 if x > RX1 - 7 else 0
        for y in range(RIDGE_Y + 1, pb + 3):
            if not (m["plane"][y, x] or rmask[y, x]):
                continue
            if y <= pb:
                img[y, x] = c("thatch", 5 - dark)
            elif y == pb + 1:
                img[y, x] = c("thatch", 3 - dark)
            elif d >= 2:
                img[y, x] = c("thatch", 2)


# ================================================================= 4: gable ridge
def gable_ridge(img, m):
    gtop, glb, glt = m["gtop"], m["glb"], m["glt"]
    top, bot = gtop[GC] - 1, glb[GC] - glt[GC]
    tones = {GC - 3: 6, GC - 2: 6, GC - 1: 5, GC: 4, GC + 1: 3, GC + 2: 3}
    for y in range(top + 1, bot + 1):
        for x, s in tones.items():
            img[y, x] = c("thatch", s)
    for x, y in ((GC - 2, top + 4), (GC + 1, top + 7), (GC - 1, top + 10), (GC + 1, top + 13)):
        if y <= bot:
            img[y, x] = c("thatch", px.STEP_OF[img[y, x]] - 1)      # a few straw ticks


# ================================================================= 5: verge ends
def verge_ends(img):
    for x0, x1, ref in ((28, 35, 26), (76, 84, 86)):
        for y in range(EAVE + 1, EAVE + 6):
            for x in range(x0, x1 + 1):
                if rs(img, x, y)[0] == "thatch":
                    img[y, x] = img[y, ref]
        for x in range(x0 + 2, x1 - 1):
            if rs(img, x, EAVE)[0] == "thatch":
                img[EAVE, x] = c("thatch", 0)


# ================================================================= 6: doors
def doors(img):
    """The shape pass's doors with the braces a plank short of the meeting stiles and the
    latch bar on the middle ledge."""
    mid = (DX0 + DX1 + 1) // 2
    ledges = (87, 100, 114)
    for li, (x0, x1, dk) in enumerate(((DX0, mid - 1, 0), (mid, DX1, 1))):
        for pi in range(4):
            p0 = x0 + 3 * pi
            for y in range(DY0, FOOT + 1):
                for x in range(p0, p0 + 3):
                    s = (1, 4, 3)[x - p0] - dk
                    if x == p0 == x0:
                        s = 0
                    if y < DY0 + 2:
                        s -= 1
                    if y == FOOT:
                        s = min(s, 1)
                    img[y, x] = c("siding", max(0, s))
        for kx, ky in ((x0 + 10, 95), (x0 + 10, 121)):
            img[ky, kx] = c("siding", 2 - dk)
            img[ky + 1, kx] = c("siding", 1)
        lx0, lx1 = x0 + 1, x1 - 1
        for ry in ledges:
            img[ry, lx0:lx1 + 1] = c("siding", 6 - dk)
            img[ry + 1, lx0:lx1 + 1] = c("siding", 4 - dk)
            img[ry + 2, lx0:lx1 + 1] = c("siding", 3 - dk)
            img[ry + 1:ry + 3, lx0] = c("siding", 5 - dk)
            img[ry + 1:ry + 3, lx1] = c("siding", 1)
            for x in range(lx0, lx1 + 1):
                img[ry + 3, x] = c("siding", max(0, px.STEP_OF[img[ry + 3, x]] - 2))
        hinge, latch = (lx0, lx1 - 4) if li == 0 else (lx1 - 1, lx0 + 3)
        for ya, yb in ((ledges[0] + 4, ledges[1] - 1), (ledges[1] + 4, ledges[2] - 1)):
            n = yb - ya
            for kk in range(n + 1):
                y = yb - kk
                xc = int(round(hinge + (latch - hinge) * kk / n))
                img[y, xc] = c("siding", 5 - dk)
                img[y, xc + 1] = c("siding", 3 - dk)
                img[y, xc + 2] = c("siding", 1)
    for ry in (ledges[0], ledges[2]):
        for x0, d in ((DX0, 1), (DX1, -1)):
            for kk in range(10):
                x = x0 + d * kk
                if kk < 9:
                    img[ry, x] = c("stone", 3 if kk in (2, 5, 8) else 1)
                img[ry + 1, x] = c("stone", 0)
            img[ry + 2, x0 + d] = c("stone", 0)
            jx = DX0 - 1 if d == 1 else DX1 + 1
            img[ry, jx] = c("stone", 2)
            img[ry + 1, jx] = c("stone", 0)
            img[ry + 2, jx] = c("stone", 0)
    ly = ledges[1]                                                  # the latch bar on the ledge
    for x in range(mid - 4, mid + 4):
        img[ly - 1, x] = c("siding", 6)
        img[ly, x] = c("siding", 5)
        img[ly + 1, x] = c("siding", 3)
        img[ly + 2, x] = c("siding", 1)
        img[ly + 3, x] = c("siding", 0)
    img[ly - 2, mid + 1:mid + 3] = c("stone", 1)
    img[ly - 1:ly + 3, mid + 3] = c("stone", 0)


# ================================================================= 7: winter
def winter(summer, m):
    out = sp.winter(summer, m)
    plane, lhip, rhip, rmask = m["plane"], m["lhip"], m["rhip"], m["ridge"]
    gm = m["gplane"] | m["glip"]
    roof = (plane | rmask) & ~gm
    snow = roof & np.vectorize(lambda v: v != 0 and px.RAMP_OF[v] == "lawn")(out)

    def sn(x, y):
        return 0 <= y < H and snow[y, x]

    # the blanket: calm, lit under the ridge, a crest above the overhang, a turn into the hip
    for y, x in zip(*np.nonzero(snow & ~lhip & ~rhip & ~rmask)):
        if not sn(x, y + 1) or not sn(x, y + 2) or y <= RIDGE_Y + 5:
            continue
        v = 7 if (y < RIDGE_Y + 12 or not sn(x, y + 3)) else 6
        if x > rhip_x(y) - 4:
            v = 5
        out[y, x] = c("lawn", v)
    # the ridge under snow: the lower ligger faint, the points showing
    for x in range(RX0 + 3, RX1 - 2):
        if sn(x, RIDGE_Y):
            out[RIDGE_Y, x] = c("lawn", 5)
        d = NOTCH // 2 - abs(((x - RX0 - 3) % NOTCH) - NOTCH // 2)
        pb = RIDGE_Y + 1 + min(d, 2)
        for y in range(RIDGE_Y + 1, pb + 3):
            if not sn(x, y):
                continue
            far = x > RX1 - 7
            out[y, x] = c("lawn", (5 if far else 7) if y <= pb else 2 if y == pb + 1 else (6 if d >= 2 else 7))
    # lumps: lit crest, blue grey underside, cast shadow below
    for y, x in zip(*np.nonzero(snow & ~rhip & ~rmask)):
        if not sn(x, y + 1) or not sn(x, y + 2):
            continue
        for cx, cy, rx, ry in LUMPS:
            dd = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if dd < 1 and y < cy:
                out[y, x] = c("lawn", 7)                            # the lit crest
            elif 0.6 <= dd < 1 and y >= cy:
                out[y, x] = c("lawn", 1)                            # the blue grey underside
            elif dd < 0.6 and y >= cy:
                out[y, x] = c("lawn", 2 if x > cx - rx * 0.3 else 5)
            elif 1 <= dd < 1.7 and y > cy and x > cx - rx * 0.2:
                out[y, x] = c("lawn", 2)                            # cast shadow, down right
    return out


def main():
    os.makedirs(BUILD, exist_ok=True)
    if not os.path.exists(F2BB):
        shutil.copy(SRC, F2BB)
        shutil.copy(SRC_W, F2BB_W)
    f2bb = px.read_indexed(F2BB)
    img = f2bb.copy()
    m = masks()
    main_thatch(img, f2bb, m)
    ridge(img, m)
    sp.outline_roof(img, m["plane"] | m["ridge"] | m["lip"] | m["gplane"] | m["glip"])
    gable_ridge(img, m)
    verge_ends(img)
    doors(img)
    px.write_indexed(img, SRC)
    px.write_indexed(winter(img, m), SRC_W)
    print("wrote barn and barn-winter", img.shape)


if __name__ == "__main__":
    main()

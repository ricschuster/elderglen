#!/usr/bin/env python3
"""cabin-plank-seed: the plank guest cabin (note 137, F5g, ruling 9), third of the three cabins.

Writes objects/cabin-plank.png, cabin-plank-t1.png and cabin-plank-t2.png (64 by 100), the same
three with -winter, and objects/cabin-plank-spec.json.
It starts from the approved log cabin (the six pictures at commit 0de87c1a, read with `git show`)
and keeps its geometry, door, lintel, step, window, carved bargeboard and pendant, loft window,
flower boxes and porch hood (the hood function of cabin-log-hand.py, loaded without running it).
Redrawn here:
  walls     broad limewashed boards, upright with a few cover strips (STRIPS), between plain oak
            corner posts, a tie beam and a sill beam; three wide level boards in the gable (LEVEL)
  plinth    low fieldstone in unequal stones (PLINTH_STONES)
  roof      living turf: an oak verge log and eave boards, a line of dark sod, a brown sod edge,
            and grass in three broad tones with a few tufts and flowers (LIT_*, MID_*, TUFTS_*)
  chimney   fieldstones of unequal size (CHIMNEY_STONES), lit on the left
Summer and winter only; in winter snow covers the turf down to a dry straw brown edge.
Outside the parts' boxes every tier has the base's pixels (asserted).

Run from art-source/:
    python3 objects/cabin-plank-seed.py
Structure pass only: masses, materials, ramps, values. It is frozen since the F5i shape pass
(cabin-plank-shape-pass.py): the PNGs are the source and this script refuses to write over them unless --force.
Hand lists only: no dither, noise or generated streaks.
"""
import importlib.util
import io
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN = True                                       # since the F5i shape pass
TIERS = ("", "-t1", "-t2")
for _t in TIERS:
    for _s in ("", "-winter"):
        _n = f"cabin-plank{_t}{_s}.png"
        if FROZEN and os.path.exists(os.path.join(HERE, _n)) and "--force" not in sys.argv:
            sys.exit(f"{_n} exists; it is the source now (use --force to reseed)")

_spec = importlib.util.spec_from_file_location("lh", os.path.join(HERE, "cabin-log-hand.py"))
lh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lh)
rf = lh.rf
px, c, ramp, rake = rf.px, rf.c, rf.ramp, rf.rake
W, H, GC, PLINTH = rf.W, rf.H, rf.GC, rf.PLINTH
CX0, CX1 = rf.CX0, rf.CX1
LOG_REV = "0de87c1a"                                # the approved log cabin (F5h)
WL, WR = 2, 61                                      # the wall's columns, the plinth 1 px proud


def load(sfx):
    raw = subprocess.run(["git", "show", f"{LOG_REV}:art-source/objects/cabin-log{sfx}.png"],
                         cwd=HERE, check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


# ================================================================= kept from the log cabin
KEEP = ((13, 59, 34, 62), (12, 59, 35, 62), (15, 63, 32, 95), (12, 96, 35, 99), (39, 70, 54, 81),
        (38, 82, 55, 83))


def barge(x):
    """Rows of the carved bargeboard under the verge."""
    return 4 if (x if x < GC else 63 - x) % 4 in (0, 1) else 3


def kept(x, y):
    """Door, lintel, step, window, and the carved bargeboard with its pendant."""
    if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in KEEP):
        return True
    if WL <= x <= WR and rake(x) < y <= rake(x) + barge(x):
        return True
    return y in rf.PENDANT and rf.PENDANT[y][0] <= x <= rf.PENDANT[y][1]


# ================================================================= the walls
TIE = (55, 57)                                      # the tie beam's rows
SILL = (85, 87)                                     # the sill beam's rows
STRIPS = (9, 37, 42, 49, 55)                         # cover strips: the lit column, its shade right
DULL = ((6, 8), (44, 48))                           # boards whose wash is a step greyer
LEVEL = (42, 49)                                    # the gable's level joints
JOINT = c("siding", 4)                              # bare oak shows in a joint: warm, not violet
# wash worn to the oak near the foot: (x0, x1, y, siding tone)
WORN = ((6, 8, 84, 5), (6, 7, 83, 5), (6, 6, 82, 6), (11, 12, 84, 5), (12, 12, 83, 6),
        (36, 36, 84, 5), (45, 49, 84, 5), (55, 57, 84, 4), (56, 57, 83, 5), (57, 57, 82, 5))


def walls(a):
    for x in range(WL, WR + 1):
        for y in range(rake(x) + 1, PLINTH):
            if kept(x, y):
                continue
            s = 5
            if y > TIE[1]:
                if any(p <= x <= q for p, q in DULL) or x > 52:
                    s = 4
                if x in STRIPS:
                    s = 6 if x < 50 else 5
                elif x - 1 in STRIPS:
                    a[y, x] = JOINT
                    continue
            elif y in LEVEL:
                a[y, x] = JOINT
                continue
            elif y - 1 in LEVEL and x < 38:
                s = 6
            elif x > 42:
                s = 4
            a[y, x] = c("limewash", s)
    for x0, x1, y, s in WORN:
        for x in range(x0, x1 + 1):
            if not kept(x, y):
                a[y, x] = c("siding", s)
    for x in range(WL, WR + 1):                      # the shadows of verge and tie beam
        for y in range(rake(x) + barge(x) + 1, rake(x) + 10):
            if not kept(x, y) and y < TIE[0]:
                a[y, x] = c("limewash", 2 if y < rake(x) + 8 else 3)
        for y in (TIE[1] + 1, TIE[1] + 2):
            if not kept(x, y):
                a[y, x] = c("limewash", 2 if y == TIE[1] + 1 else 3)
    for y0, tones in ((TIE[0], (5, 4, 2)), (SILL[0], (5, 4, 1))):
        for k, s in enumerate(tones):
            for x in range(WL, WR + 1):
                if not kept(x, y0 + k) and y0 + k > rake(x):
                    a[y0 + k, x] = c("siding", s - (1 if x > 44 and s > 2 else 0))
    for x, s in ((2, 0), (3, 6), (4, 4), (5, 2), (58, 4), (59, 3), (60, 2), (61, 0)):
        for y in range(rake(x) + 1, PLINTH):         # the corner posts
            if not kept(x, y):
                deep = y < rake(x) + barge(x) + 4
                a[y, x] = c("siding", max(0, s - (2 if deep else 0)))


# the plinth's stones: (x0, y0, x1, y1, tone), joints at the right and the bottom
PLINTH_STONES = ((1, 88, 8, 94, 3), (9, 88, 14, 91, 3), (9, 92, 14, 94, 2),
                 (33, 88, 37, 94, 2), (38, 88, 46, 91, 3), (38, 92, 42, 94, 3), (43, 92, 50, 94, 2),
                 (47, 88, 50, 91, 3), (51, 88, 59, 94, 3), (60, 88, 62, 94, 2))
CHIMNEY_STONES = ((46, 3, 53, 6, 3), (46, 7, 48, 12, 3), (49, 7, 53, 10, 3), (49, 11, 53, 15, 2),
                  (46, 13, 48, 15, 3), (46, 16, 51, 20, 3), (52, 16, 53, 22, 2), (46, 21, 51, 24, 3),
                  (52, 23, 53, 24, 2), (46, 25, 49, 30, 3), (50, 25, 53, 28, 2), (50, 29, 53, 34, 2),
                  (46, 31, 49, 38, 3), (50, 35, 53, 38, 2))


def stones(a, rows, inside):
    for x0, y0, x1, y1, tone in rows:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not inside(x, y):
                    continue
                right, low = x == x1, y == y1
                corner = (x in (x0, x1 - 1)) and (y in (y0, y1 - 1)) and x1 - x0 > 3
                s = tone
                if right or low:
                    s = 1                            # the joint
                elif y == y0 and not corner and x < x1 - 1 and tone > 2:
                    s = 4                            # the lit top
                elif corner and (x, y) != (x0, y0) or y == y1 - 1 and y1 - y0 > 4:
                    s = 2                            # rounded corners and the belly
                a[y, x] = c("stone", s)


# ================================================================= the roof
# how much fuller than the thatch the turf stands, x 1 to 62 (rows)
FULL = (0, 0, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 1, 2, 1, 1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1,
        0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0, 0, 0)
# where each tone ends (columns from the ridge), a number per row back from the verge
LIT_L = (12, 12, 13, 15, 17, 18, 18, 17, 15, 14, 14, 16, 19, 21, 22, 22, 21, 20)
MID_L = (25, 24, 24, 25, 27, 28, 28, 28, 27, 26, 26, 27, 29, 30, 30, 30, 30, 30)
LIT_R = (4, 4, 5, 7, 8, 8, 7, 6, 6, 7, 9, 11, 12, 12, 11, 10, 10, 10)
MID_R = (21, 21, 22, 24, 25, 25, 24, 23, 23, 24, 26, 27, 27, 27, 26, 26, 26, 26)
# rows of grass hanging over the sod edge, x 1 to 62
FRINGE = (0, 0, 0, 1, 2, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 2, 2, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 2,
          1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0, 0, 0, 1, 1, 2, 1, 0, 0, 0, 0, 0, 0)
TUFT = ("..h.h", ".hhbh", "hbbb.", ".ss..")
TUFT_S = ("h.h", "hbb", ".s.")
# (x, y, big, tones of head, body, shade); lit slope, then the shaded one
TUFTS = ((20, 15, 1, 5, 4, 3), (26, 12, 0, 5, 4, 3), (12, 23, 1, 5, 4, 2), (7, 31, 0, 4, 3, 2),
         (16, 25, 0, 5, 4, 3), (36, 14, 1, 4, 3, 2), (41, 21, 0, 3, 3, 1), (56, 32, 1, 3, 2, 1))
FLOWERS = ((23, 19, "cream", 4), (25, 20, "cream", 3), (22, 21, "cream", 4), (14, 29, "bloom", 1),
           (38, 18, "bloom", 1))
SOD = 4                                             # rows of oak under the sod


def roof_top(x):
    return max(1, rf.roof_top(x) - FULL[x - 1]) if 0 < x < W - 1 else rf.roof_top(x)


def turf_from(x):
    """Rows back from the verge where the grass starts."""
    return SOD + 4 - FRINGE[x - 1] if 0 < x < W - 1 else SOD + 4


def roof(a):
    for x in range(W):
        for y in range(0, rake(x) + 1):
            a[y, x] = 0
        d, left = rf.side(x)
        for y in range(roof_top(x), rake(x) + 1):
            b = rake(x) - y
            if b < SOD:                              # the verge log
                v = ("siding", ((0, 3, 5, 6) if left else (0, 2, 4, 5))[b])
            elif d > 29:                             # the eave board, lying back along the edge
                v = ("siding", 5 if left else 3)
            elif b == SOD:
                v = ("soil", 1)                      # the dark line of sod
            elif b < turf_from(x) or d == 29:
                v = ("soil", (3 if left else 2) + (1 if b == SOD + 2 and d % 7 < 3 else 0))
            else:
                n = min(17, b - SOD)
                lit, mid = (LIT_L, MID_L) if left else (LIT_R, MID_R)
                s = 4 if d < lit[n] else 3 if d < mid[n] else 2
                v = ("leaf", s if left else max(2, s - 1))       # in shade, but never a hole
            a[y, x] = c(*v)
    for x, y, big, h, b, s in TUFTS:
        for dy, row in enumerate(TUFT if big else TUFT_S):
            for dx, ch in enumerate(row):
                if ch != "." and ramp(a[y + dy, x + dx]) == "leaf":
                    a[y + dy, x + dx] = c("leaf", {"h": h, "b": b, "s": s}[ch])
    for x, y, r, s in FLOWERS:
        a[y, x] = c(r, s)


# ================================================================= the chimney
def chimney_foot(x):
    return rf.roof_top(x) + 11


FOOT_GRASS = (0, 1, 2, 1, 0, 0, 1, 2, 1, 0)         # grass rising at the chimney's foot, x 45 to 54


def chimney(a, log):
    a[0:3, CX0 - 1:CX1 + 2] = log[0:3, CX0 - 1:CX1 + 2]              # the cap as it was
    for x in range(CX0, CX1 + 1):
        a[3:chimney_foot(x) + 1, x] = c("stone", 0)
    stones(a, CHIMNEY_STONES, lambda x, y: y <= chimney_foot(x))
    for x in range(CX0, CX1 + 1):
        f = chimney_foot(x) + 1
        a[f, x] = c("leaf", 1)
        for k in range(FOOT_GRASS[x - CX0]):
            a[f - 1 - k, x] = c("leaf", 2)
    for x in range(CX1 + 1, CX1 + 4):                # its shadow on the turf
        for y in range(roof_top(x) + 1, rf.roof_top(x) + 13 - (x - CX1)):
            if ramp(a[y, x]) == "leaf":
                a[y, x] = c("leaf", 1)


def outline(a):
    op = np.pad(a > 0, 1)
    edge = op[1:-1, 1:-1] & ~(op[:-2, 1:-1] & op[2:, 1:-1] & op[1:-1, :-2] & op[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        a[y, x] = c(ramp(a[y, x]), 0)


def build(log):
    a = log.copy()
    for y in range(40, PLINTH):                      # the log ends go, the wall has a plain edge
        for x in range(W):
            if y > rake(x) and not kept(x, y):
                a[y, x] = 0
    walls(a)
    for x0, x1 in ((1, 14), (33, 62)):
        a[PLINTH:95, x0:x1 + 1] = c("stone", 1)
    stones(a, PLINTH_STONES, lambda x, y: True)
    roof(a)
    chimney(a, log)
    outline(a)
    return a


# ================================================================= winter
# the snow's lower edge, rows back from the verge, x 1 to 62: the dry turf shows under it
SNOW = (6, 6, 7, 9, 10, 10, 9, 8, 7, 7, 7, 7, 8, 9, 11, 12, 12, 11, 9, 8, 7, 7, 8, 9, 10, 9, 8, 7, 7,
        8, 9, 9, 8, 7, 7, 7, 7, 8, 9, 9, 8, 7, 8, 9, 10, 10, 9, 8, 7, 7, 7, 9, 10, 11, 10, 9, 7, 7, 6,
        6, 6, 6)


LEDGE = ((2, 7, 2), (8, 12, 1), (13, 14, 2), (33, 40, 1), (41, 46, 2), (47, 53, 1), (54, 61, 2))


def snow(a, log_w):
    w = a.copy()
    for x0, x1, n in LEDGE:                          # on the plinth, with a shaded lip
        for x in range(x0, x1 + 1):
            for k in range(n):
                w[PLINTH + k, x] = c("lawn", 2 if k == 1 else 6)
    for y in range(H):                               # cap, ledge, lintel and sill as on the log cabin
        for x in range(W):
            if ramp(log_w[y, x]) == "lawn" and a[y, x] and (
                    y >= 96 or kept(x, y) or (y < 3 and CX0 - 1 <= x <= CX1 + 1)):
                w[y, x] = log_w[y, x]
    for x in range(1, W - 1):
        d, left = rf.side(x)
        for y in range(roof_top(x), rake(x) + 1):
            b = rake(x) - y
            v = a[y, x]
            if ramp(v) == "stone" or px.STEP_OF[v] == 0:
                continue
            if b >= SNOW[x - 1]:
                s = 7 if left else 3
                if b == SNOW[x - 1]:
                    s = 2 if left else 1             # the snow's shaded lip
                elif d > 27 or CX1 < x <= CX1 + 3 and y < rf.roof_top(x) + 13 - (x - CX1):
                    s = 5 if left else 2
                elif 28 <= x < GC + 2:
                    s = 7
                w[y, x] = c("lawn", s)
            elif ramp(v) == "leaf":                  # dry turf, straw coloured in places
                w[y, x] = c("leaf", 6 if FRINGE[x - 1] == 2 and left else 5 if left else 4)
    for x in range(CX0 + 1, CX1):
        w[chimney_foot(x) + 1, x] = c("lawn", 5)
    return w


# ================================================================= the parts
def hood_shade(t, base):
    """The hood's shadow on the pale boards: the barn's violet under it, greyer beside it."""
    for y in range(53, 69):
        for x in range(10, 42):
            if t[y, x] != base[y, x] and ramp(t[y, x]) == "limewash" and ramp(base[y, x]) == "limewash":
                low = 2 if x < 36 and y > 63 else 3
                t[y, x] = c("limewash", max(low, px.STEP_OF[t[y, x]]))
            elif base[y, x] == JOINT != t[y, x] and (
                    ramp(t[y, x]) == "siding" and x >= 37 and px.STEP_OF[t[y, x]] < 3):
                t[y, x] = c("siding", 3)


def tier2(img, t1_old, t2_old):
    """The loft window, and the flower boxes: only what the log cabin's tier 2 painted."""
    rf.glyph(img, 27, 38, rf.LOFT_WINDOW, rf.WK)
    for x0, y0, x1, y1 in ((26, 46, 37, 50), (38, 81, 55, 85)):
        box = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        new = t2_old[box] != t1_old[box]
        img[box][new] = t2_old[box][new]


def main():
    sums = build(load(""))
    wins = snow(sums, load("-winter"))
    for sfx, base in (("", sums), ("-winter", wins)):
        t1 = base.copy()
        lh.hood(t1, bool(sfx))
        hood_shade(t1, base)
        t2 = t1.copy()
        tier2(t2, load("-t1" + sfx), load("-t2" + sfx))
        for parts, pic in ((rf.PARTS1, t1), (rf.PARTS2, t2)):
            free = np.ones((H, W), bool)
            for bx0, by0, bx1, by1 in parts:
                free[by0:by1 + 1, bx0:bx1 + 1] = False
            assert (pic[free] == base[free]).all(), "a part paints outside its box"
            assert ((pic > 0) == (base > 0)).all(), "a part changes the silhouette"
        for tier, pic in zip(TIERS, (base, t1, t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-plank{tier}{sfx}.png"))
    with open(os.path.join(HERE, "cabin-log-spec.json")) as f:
        spec = json.load(f)
    spec["comment"] = (
        "Plank guest cabin (note 137, F5g, ruling 9), objects/cabin-plank.png (tier 0), "
        "cabin-plank-t1.png (tier 1: the porch hood) and cabin-plank-t2.png (tier 2 and 3: also the "
        "loft window and the flower boxes), each with a -winter sibling; seeded by "
        "objects/cabin-plank-seed.py (frozen after the next shape pass: the PNGs are then the "
        "source). The log cabin's geometry: every number is cabin-log-spec.json's, in the picture's "
        "pixels. Same size and silhouette in every tier; the parts are drawn over the base. The "
        "bottom 48 rows (52 to 99) are the 4 by 3 tile footprint, 64 wide; the roof rises above it "
        "and the chimney to row 0. Anchor bottom centre. The mailbox (note 110) is a separate piece "
        "on the tile below the right end; the tile in front of the door stays free.")
    with open(os.path.join(HERE, "cabin-plank-spec.json"), "w") as f:
        json.dump(spec, f, indent=2)
        f.write("\n")
    old = load("") > 0
    print("wrote the six cabin-plank pictures (F5g) and the spec; silhouette against the log cabin:",
          int(((sums > 0) & ~old).sum()), "px added,", int((old & ~(sums > 0)).sum()), "px removed")


if __name__ == "__main__":
    main()

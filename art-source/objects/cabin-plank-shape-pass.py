#!/usr/bin/env python3
"""cabin-plank-shape-pass: the F5i shape pass on the plank guest cabin (note 137, ruling 9).

Reads the six F5g seed pictures at commit 930e5590 with `git show` (so a rerun never applies an
edit twice; no file in build/ is needed), redraws the base once, carries it to every tier and to
winter, and writes objects/cabin-plank.png, -t1, -t2 and their -winter siblings. The helpers, the
porch hood and the chimney and plinth stones come from cabin-log-hand.py, loaded without running
it. Size 64 by 100, anchor (32, 99), footprint, silhouette, door, step, window, bargeboard,
chimney place and palette unchanged.

  1. Ridge: the light wraps over the top and ends in a broken edge on the shaded slope (LIT, MID).
  2. Turf: broad calm masses, a few large unequal clumps of longer grass (CLUMPS), some of it
     bending over the verge (HANG) and the eaves (EAVE); the right slope has its own shapes.
  3. Sod: a thin uneven dark line of earth with a few roots and pebbles (EARTH), then the lit oak.
  4. Boards: unequal boards in their own tones with dark joints (UPRIGHT, LEVEL), knots, worn feet.
  5. Chimney and plinth: the log cabin's rounded hand set stones.
  6. The hood's shadow on the pale wall is one soft shape (HOOD_SHADE).
  7. Winter: one soft cap whose edge swells and thins over a little dull turf (SNOW).

Frozen since the F5j review fixes (cabin-plank-review-fix.py), which loads its helpers; the PNGs are
the source, and a run here would write the F5i pictures over them.
Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/cabin-plank-shape-pass.py
"""
import importlib.util
import io
import os
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("lh", os.path.join(HERE, "cabin-log-hand.py"))
lh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lh)
rf = lh.rf
px, c, ramp, rake = rf.px, rf.c, rf.ramp, rf.rake
W, H, GC, PLINTH, CX0, CX1 = rf.W, rf.H, rf.GC, rf.PLINTH, rf.CX0, rf.CX1
REV = "930e5590"                                    # the F5g seed
WL, WR = 6, 57                                      # the boards, between the corner posts
WALL = ("limewash", "siding")


def load(sfx):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/cabin-plank{sfx}.png"],
                         cwd=HERE, check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


# door, lintel, step, window and sill: never repainted
KEEP = ((13, 59, 34, 62), (12, 59, 35, 62), (15, 63, 32, 95), (12, 96, 35, 99), (39, 70, 54, 81),
        (38, 82, 55, 83))


def barge(x):
    return 4 if (x if x < GC else 63 - x) % 4 in (0, 1) else 3


def kept(x, y):
    """Door, lintel, step, window, and the carved bargeboard with its pendant."""
    if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in KEEP):
        return True
    if rake(x) < y <= rake(x) + barge(x):
        return True
    return y in rf.PENDANT and rf.PENDANT[y][0] <= x <= rf.PENDANT[y][1]


def edges(a):
    op = np.pad(a > 0, 1)
    return op[1:-1, 1:-1] & ~(op[:-2, 1:-1] & op[2:, 1:-1] & op[1:-1, :-2] & op[1:-1, 2:])


# ================================================================= 4: the boards
TIE, SILL = 55, 85                                  # top rows of the tie beam and the sill beam
# upright boards (x0, x1, limewash step); the column after each is its joint
UPRIGHT = ((6, 8, 4), (10, 14, 5), (33, 36, 4), (38, 40, 5), (42, 49, 4), (51, 57, 5))
# level boards in the gable (y0, y1, ((from column, step), ...)); a new entry starts at a butt joint
LEVEL = ((30, 38, ((0, 5),)), (40, 43, ((0, 4), (36, 5))), (45, 50, ((0, 5), (46, 4))),
         (52, 54, ((0, 4), (24, 5))))
TURN = 54                                           # from here the upright boards turn from the light
# knots and thin wash: (x, y, ramp, step)
MARKS = ((12, 70, "siding", 4), (12, 71, "siding", 3), (13, 71, "limewash", 3), (11, 70, "limewash", 3),
         (12, 72, "limewash", 4),
         (45, 64, "siding", 4), (46, 64, "siding", 3), (44, 64, "limewash", 3), (45, 65, "limewash", 3),
         (46, 65, "limewash", 3), (47, 64, "limewash", 3),
         (20, 47, "siding", 4), (21, 47, "siding", 3), (22, 47, "limewash", 4), (20, 48, "limewash", 4),
         (43, 47, "limewash", 3), (44, 47, "limewash", 3))
# the wash worn to the oak at the foot: x, rows up from the sill beam, the top one a thin wash
WORN = {6: 3, 7: 2, 8: 2, 10: 1, 11: 1, 14: 2, 33: 1, 34: 2, 35: 3, 36: 2, 38: 1, 55: 1, 56: 3, 57: 4}


def walls(a):
    for x in range(WL, WR + 1):
        for y in range(rake(x) + barge(x) + 1, SILL):
            if kept(x, y) or TIE <= y < TIE + 3:
                continue
            if y < TIE:
                v = ("siding", 3)
                for y0, y1, butts in LEVEL:
                    if y0 <= y <= y1:
                        i = [k for k, b in enumerate(butts) if b[0] <= x][-1]
                        s = butts[i][1]
                        v = ("siding", 3) if i and x == butts[i][0] else (
                            "limewash", 6 if y == y0 and s == 5 and x < 40 else s)
                under = y - rake(x) - barge(x)       # the verge's shade
                if under < 5 and v[0] == "limewash":
                    v = ("limewash", 2 if under < 3 else 3)
            else:
                v = ("siding", 3)
                for x0, x1, s in UPRIGHT:
                    if x0 <= x <= x1:
                        v = ("limewash", 4 if x >= TURN else 6 if x == x0 and s == 5 else s)
                if y < TIE + 5 and v[0] == "limewash":
                    v = ("limewash", 2 if y == TIE + 3 else 3)
                up = SILL - y
                if v[0] == "limewash" and up <= WORN.get(x, 0):
                    v = ("limewash", 3) if up == WORN[x] and up > 1 else ("siding", 5 if x < 50 else 4)
            a[y, x] = c(*v)
    for x, y, r, s in MARKS:
        a[y, x] = c(r, s)


# ================================================================= 1 to 3: the turf
# columns where each tone starts and ends, a pair per row back from the verge (rows 4 to 23)
LIT = ((20, 33), (19, 34), (17, 36), (15, 37), (14, 36), (15, 34), (18, 33), (20, 33), (20, 35),
       (18, 37), (15, 38), (12, 38), (10, 36), (10, 35), (12, 35), (15, 37), (16, 38), (15, 37),
       (14, 36), (14, 36))
MID = ((5, 42), (5, 44), (4, 46), (4, 47), (4, 46), (6, 43), (7, 42), (6, 42), (4, 43), (3, 44),
       (3, 44), (3, 44), (4, 44), (5, 44), (5, 44), (4, 44), (3, 44), (3, 44), (3, 44), (3, 44))
# the shaded slope's own lighter swell right of the chimney: columns per row back from the verge
SWELL = {8: (54, 56), 9: (53, 58), 10: (54, 59), 11: (54, 60), 12: (56, 60), 13: (56, 60), 14: (57, 59),
         17: (57, 58), 18: (56, 59), 19: (56, 58)}
# the lowest grass row over the verge's foot, x 1 to 62: 5 to 7 is the sod's edge, under 4 it bends
# over the oak
HANG = (7, 7, 6, 6, 7, 7, 6, 5, 4, 3, 2, 2, 3, 5, 6, 7, 7, 7, 6, 6, 7, 7, 6, 4, 3, 4, 6, 7, 7, 6, 6,
        6, 7, 7, 6, 6, 7, 7, 6, 6, 5, 4, 3, 2, 3, 2, 4, 6, 7, 7, 6, 6, 7, 7, 6, 4, 3, 5, 6, 7, 7, 7)
EARTH = {6: ("soil", 4), 7: ("soil", 4), 17: ("stone", 3), 28: ("soil", 4), 33: ("stone", 2),
         38: ("soil", 3), 39: ("soil", 3), 51: ("stone", 2), 60: ("soil", 3)}
EAVE = ((2, 50, 3), (2, 51, 3), (3, 50, 3), (61, 49, 2), (61, 50, 2))      # x, y, step: over the eave board
VERGE_L, VERGE_R = (0, 3, 5, 6), (0, 2, 4, 5)       # the oak, from its underside up
# clumps of longer grass: (x, y, rows), digits leaf steps
CLUMPS = (
    (13, 20, ("....555.....",
              "..554445.5..",
              ".5444444554.",
              "544444444444",
              "344344434443",
              ".33.333.333.")),
    (25, 12, ("...55..",
              ".554445",
              "5444444",
              ".344343",
              "..33.3.")),
    (5, 33, ("..44...",
             ".444.44",
             "4443444",
             "3333333",
             ".22.222")),
    (13, 31, ("..55",
              ".544",
              "4443",
              ".33.")),
    (36, 18, ("..44...",
              ".44433.",
              "4433333",
              "3333333",
              "2322322",
              ".22.22.")),
    (55, 35, (".33..",
              "33333",
              "23232",
              ".22..")),
)
FLOWERS = ((22, 18, "cream", 4), (24, 19, "cream", 4), (21, 19, "cream", 3), (23, 21, "cream", 4),
           (38, 21, "bloom", 1), (40, 23, "bloom", 1))


def tops(s0):
    """The seed's back edge row, the chimney's columns bridged."""
    t = [next(y for y in range(3, H) if s0[y, x]) for x in range(W)]
    for x in range(CX0, CX1 + 1):
        t[x] = rf.roof_top(x)
    return t


def roof(a, edge, top):
    for x in range(1, W - 1):
        d, left = rf.side(x)
        for y in range(top[x], rake(x) + 1):
            if ramp(a[y, x]) == "stone" or edge[y, x]:
                continue
            b, hang = rake(x) - y, HANG[x - 1]
            if d > 29 and b > 3:
                continue                             # the eave board, as it was
            if b >= hang and b > 0:
                n = min(19, max(0, b - 4))
                s = 4 if LIT[n][0] <= x <= LIT[n][1] else 3 if MID[n][0] <= x <= MID[n][1] else 2
                if b in SWELL and SWELL[b][0] <= x <= SWELL[b][1]:
                    s = 3
                if b == hang:
                    s = max(2, s - 1)                # its own shade at the edge
                v = ("leaf", s)
            elif b < 4:
                v = ("siding", (VERGE_L if left else VERGE_R)[b])
            elif b == 4:
                v = ("soil", 0)
            else:
                v = EARTH.get(x, ("soil", 1))
            a[y, x] = c(*v)
    for x0, y0, rows in CLUMPS:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ramp(a[y0 + dy, x0 + dx]) == "leaf" and not edge[y0 + dy, x0 + dx]:
                    a[y0 + dy, x0 + dx] = c("leaf", ch)
    for x, y, r, s in FLOWERS:
        a[y, x] = c(r, s)
    for x, y, s in EAVE:
        if a[y, x] and not edge[y, x]:
            a[y, x] = c("leaf", s)
    for x, n in ((CX1 + 1, 9), (CX1 + 2, 5)):        # the chimney's shadow, thin and short
        for y in range(top[x] + 1, top[x] + 1 + n):
            a[y, x] = c("leaf", 1 if x == CX1 + 1 and y > top[x] + 3 else 2)


# ================================================================= 7: winter
# the snow's lower edge, rows back from the verge, x 1 to 62
SNOW = (5, 5, 6, 6, 7, 7, 7, 7, 6, 6, 6, 5, 5, 5, 5, 6, 6, 7, 8, 8, 8, 8, 7, 7, 6, 6, 5, 5, 5, 5, 5,
        5, 5, 5, 5, 6, 6, 6, 7, 7, 7, 6, 6, 5, 5, 5, 5, 6, 7, 8, 8, 8, 7, 7, 6, 6, 6, 5, 5, 5, 5, 5)


def snow(w, s1, edge, top):
    for x in range(1, W - 1):
        d, left = rf.side(x)
        for y in range(top[x], rake(x) + 1):
            if ramp(s1[y, x]) == "stone" and y < rake(x) - 6 or edge[y, x]:
                continue
            b = rake(x) - y
            if b >= SNOW[x - 1]:
                n = min(19, max(0, b - 4))
                lit, mid = LIT[n][1], MID[n][1]
                s = 7 if x < lit - 1 else 5 if x < lit + 1 else 4 if x <= mid else 3
                if b == SNOW[x - 1]:
                    s = 3 if left else 2             # the soft lip
                elif d > 28:
                    s = 5 if left else 2
                w[y, x] = c("lawn", s)
            elif ramp(s1[y, x]) in ("leaf", "cream", "bloom"):
                w[y, x] = c("leaf", 4 if left else 3)           # a little dull turf
            else:
                w[y, x] = s1[y, x]
    for x in range(CX0 + 1, CX1):                    # the drift at the chimney's foot
        y = rf.roof_top(x) + 12
        w[y, x] = c("lawn", 5)


# ================================================================= 6: the parts
# the hood's shadow on the wall: row, the last shaded column right of the hood, and the step
HOOD_SHADE = {64: (39, 3), 65: (38, 3), 66: (37, 3), 67: (36, 3), 68: (36, 4)}


def hood_shade(t, base):
    for y in range(53, 69):
        for x in range(10, 42):
            on_post = any(p - 1 <= x <= p + 2 for p in rf.POSTS) and y > rf.HOOD[3]
            hooded = y <= rf.HOOD[3] and lh.HOOD_ROWS[y - 53][x - 10:x - 9] not in ("", ".")
            if on_post or hooded or kept(x, y) or ramp(base[y, x]) not in WALL:
                continue
            t[y, x] = base[y, x]
            if y in HOOD_SHADE and (x < 12 and y < 66 or 12 < x <= HOOD_SHADE[y][0]):
                s = HOOD_SHADE[y][1]
                t[y, x] = c("limewash", s) if ramp(base[y, x]) == "limewash" else c("siding", 2)


def tier2(img, t1_old, t2_old):
    """The loft window, and the flower boxes: only what the seed's tier 2 painted."""
    rf.glyph(img, 27, 38, rf.LOFT_WINDOW, rf.WK)
    for x0, y0, x1, y1 in ((26, 46, 37, 50), (38, 81, 55, 85)):
        box = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        new = t2_old[box] != t1_old[box]
        img[box][new] = t2_old[box][new]


def main():
    s0, w0 = load(""), load("-winter")
    edge, top = edges(s0), tops(s0)
    s1 = s0.copy()
    walls(s1)
    lh.stones(s1, 46, 3, lh.CHIMNEY)
    lh.stones(s1, 2, PLINTH, lh.PLINTH_L)
    lh.stones(s1, 33, PLINTH, lh.PLINTH_R)
    roof(s1, edge, top)
    w1 = np.where(w0 == s0, s1, w0)
    snow(w1, s1, edge, top)
    for sfx, base in (("", s1), ("-winter", w1)):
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
            assert ((pic > 0) == (s0 > 0)).all(), "the silhouette changed"
        for tier, pic in (("", base), ("-t1", t1), ("-t2", t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-plank{tier}{sfx}.png"))
    print("wrote the six cabin-plank pictures (F5i)")


if __name__ == "__main__":
    main()

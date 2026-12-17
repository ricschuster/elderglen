#!/usr/bin/env python3
"""barn-hand: the F2bh hand draw round on the base barn (note 137), reproducible.

Starts from the F2br pictures as committed (`F2BR`, read with `git show`), so a rerun gives the
same result and the round is never applied twice. Roof geometry (planes, hips, ridge, cross
gable masks) comes from barn-review-fix.py's masks() (the shape pass run on the F2ba seed in
memory). Every texture mark below is placed by hand from the lists in this file; the fills are
flat bases (one tone per zone) that the marks break up. No dither, no noise, no generated
streaks. Size 112 by 128, anchor (56, 127), footprint, door opening and tile, palette, shapes
and the room for the big tier (loft door in the cross gable) and the deluxe (second door in the
right bay, stone end wall in the left bay) unchanged.

  1. Main thatch: a flat lit zone under the ridge skirt, a mid zone and a darker eave zone
     whose limits drift with the light (lower on the left, higher toward the shaded right) and
     break into straw fingers per column (OFF_A, OFF_C, by hand); straw streaks one by one
     down the fall line (STREAKS); the left hip lit, the right hip one even shade plane with
     its own hand straw (HIP_L, HIP_R); the arrises and the dark line over the lip kept.
  2. Gable planes: one base per plane (left lit, right shade), a valley shade pixel, straw
     streaks along the rake (GABLE_L, GABLE_R).
  3. Limewash bays: flattened to one base, hand shade under the plate (PLATE), beside the posts
     (POST_SHADE), under the mid rail and at the plinth (RAIL, SPLASH), under the braces, hand
     daubs (DAUB); grain ticks on the posts (GRAIN) and the door planks (DOOR_GRAIN).
  4. Doors: two ledged and braced leaves; each brace drawn per row from a hand list (BRACE_L,
     BRACE_R), both rising from the lower left, a plank short of the meeting stiles.
  5. Vent slits and window: the cottage's window (dark frame and glass, single glints, reveal
     shadow, sill line and its shadow) from a hand grid (WINDOW); slits with a reveal (SLIT).
  6. Winter: the summer roof wet, the snow's lower edge per column (EDGE, by hand) with two
     low lobes heaped on the eave, a lit crest, a rounded turn and a blue grey underside,
     eave thatch showing under it, drips down the fall line (DRIPS), straw ends at the hip
     silhouettes (RIM_L, RIM_R), the blanket turning into the right hip in the ramp's shade
     steps that read (2, then 1 on the hip); caps on the slit heads and sills, the window
     head and sill and the left mid rail (CAPS); a little snow at the plinth foot (FOOT).

Run from art-source/:  python3 objects/barn-hand.py
"""
import importlib.util
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("barn_review_fix", os.path.join(HERE, "barn-review-fix.py"))
rf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rf)

F2BR = "f1c985bb"  # the commit holding the F2br review fix pictures
W, H = rf.W, rf.H
RIDGE_Y, LIP_T, GC = rf.RIDGE_Y, rf.LIP_T, rf.GC
DX0, DX1, DY0, FOOT_Y = rf.DX0, rf.DX1, rf.DY0, rf.FOOT


def f2br(name):
    raw = subprocess.run(["git", "show", f"{F2BR}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(HERE, "..", "build", f"f2br-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path)


def c(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def rs(img, x, y):
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


def rows(text):
    return [r for r in text.strip("\n").split("\n")]


def streaks(text):
    return [tuple(int(v) for v in ln.split()) for ln in text.strip().split("\n")]


# ================================================================= 1: main thatch
# per column fingers (x 0 to 111): the lit zone ends at 31 - 10 x / 111 + (digit - 4); the eave
# zone starts at 57 - 6 x / 111 - (digit - 4)
OFF_A = ("4453644724553844926443572446539472445638245473694425384672445397462453845726443975"
         "462485346724539456274854369453")
OFF_C = ("3544726354483624559472354638244573925446382457394526448372546394472583456249374562"
         "854736244957362548374625539435")
# straw on the front plane, each "x top length step" (absolute thatch step), straight down
STREAKS = streaks("""
20 21 4 6
23 24 5 4
26 20 3 6
29 23 6 4
31 21 3 6
34 25 4 4
36 20 5 6
39 22 3 4
42 21 4 6
44 26 5 4
47 20 3 6
49 23 4 4
62 21 4 6
64 24 5 4
67 20 3 6
69 22 6 4
72 25 3 6
74 20 4 4
77 23 5 6
79 21 3 4
82 26 4 6
85 20 5 4
87 23 3 6
90 21 4 4
92 25 3 6
18 27 4 6
16 31 3 4
12 40 5 3
14 34 4 5
17 44 6 3
19 36 3 5
21 48 5 3
22 31 4 5
24 39 6 3
26 45 3 5
28 33 5 3
30 50 4 5
31 40 3 3
33 28 4 5
35 44 5 3
37 34 4 5
38 52 3 3
40 30 6 3
42 38 3 5
44 33 4 3
60 30 4 5
63 35 5 3
65 42 3 5
67 32 6 3
70 38 4 5
71 46 5 3
73 30 3 5
75 41 4 3
76 50 5 5
78 35 3 3
80 44 6 3
81 29 4 5
83 38 3 5
85 47 5 3
86 33 4 3
88 41 3 5
90 36 5 3
91 49 4 5
93 43 3 3
95 37 4 5
97 46 5 3
99 52 4 3
15 50 4 5
13 55 3 3
27 54 4 3
34 49 3 5
66 52 3 3
84 54 4 5
94 56 3 3
9 62 4 2
11 58 3 4
13 66 5 2
15 61 4 4
17 69 3 2
19 57 5 2
20 64 4 4
22 60 3 2
24 67 5 2
25 56 4 4
27 63 3 2
29 58 5 4
30 66 4 2
32 61 3 4
33 69 2 2
74 58 4 2
76 63 3 4
78 67 5 2
80 60 4 4
82 65 3 2
84 69 2 4
86 58 5 2
88 62 4 4
90 66 3 2
92 59 4 2
94 64 5 4
96 61 3 2
98 67 4 2
100 63 3 4
101 70 2 2
85 71 2 4
79 71 2 2
14 71 2 4
23 71 2 2
31 72 1 4
""")
# hip straw, "x top length step", one pixel outward every two rows down the hip
HIP_L = streaks("""
17 18 4 6
15 25 5 4
16 31 4 6
13 33 6 4
14 39 5 5
12 45 4 3
11 50 6 5
9 53 4 3
10 58 5 4
8 61 6 3
7 66 4 4
5 68 5 3
12 56 3 3
""")
HIP_R = streaks("""
94 17 4 2
96 23 5 4
95 28 4 2
98 33 5 2
97 38 4 4
100 41 6 2
99 47 4 2
102 50 5 4
101 56 6 2
104 58 4 2
103 64 5 4
106 66 5 2
105 70 3 2
""")
# the front's turn into the right hip: this many pixels left of the arris, per row from row 14
TURN = "45354645354465354645534645354645534654354645356453465435464535"


def rhip_x(y):
    return rf.rhip_x(y)


def main_thatch(img, m):
    plane, lhip, rhip = m["plane"], m["lhip"], m["rhip"]
    gm = m["gplane"] | m["glip"]
    front = plane & ~lhip & ~rhip & ~gm & ~m["gmade"]
    paint = np.zeros((H, W), bool)
    for y, x in zip(*np.nonzero(plane & ~gm & ~m["gmade"])):
        r, s = rs(img, x, y)
        if r != "thatch" or s == 0 or (front[y, x] and y < 20):
            continue
        paint[y, x] = True
        if lhip[y, x]:
            v = 5 if y < 44 else 4
        elif rhip[y, x]:
            v = 3
        else:
            a = int(round(31 - 10 * x / 111)) + int(OFF_A[x]) - 4
            e = int(round(57 - 6 * x / 111)) - (int(OFF_C[x]) - 4)
            v = 5 if y < a else 3 if y >= e else 4
            if x > rhip_x(y) - int(TURN[(y - 14) % len(TURN)]):
                v = min(v, 3)
        img[y, x] = c("thatch", v)

    def put(x, y, st):
        if 0 <= x < W and 0 <= y < LIP_T - 1 and paint[y, x]:
            img[y, x] = c("thatch", st)

    for x, y0, n, st in STREAKS:
        for t in range(n):
            if front[y0 + t, x]:
                put(x, y0 + t, st)
    for x0, y0, n, st in HIP_L:
        for t in range(n):
            if lhip[y0 + t, x0 - t // 2]:
                put(x0 - t // 2, y0 + t, st)
    for x0, y0, n, st in HIP_R:
        for t in range(n):
            if rhip[y0 + t, x0 + t // 2]:
                put(x0 + t // 2, y0 + t, st)
    # the rim of each hip against the sky one step darker; the arrises (lit left, dark right)
    full = plane | m["ridge"] | m["lip"]
    for y, x in zip(*np.nonzero(paint & (lhip | rhip))):
        if not full[y, x - 1] or not full[y, x + 1] or img[y, x - 1] == c("thatch", 0) \
                or img[y, x + 1] == c("thatch", 0):
            img[y, x] = c("thatch", max(1, px.STEP_OF[img[y, x]] - 1))
    for y in range(RIDGE_Y, LIP_T - 1):
        for x in range(1, W - 1):
            if lhip[y, x] and front[y, x + 1] and paint[y, x + 1]:
                img[y, x + 1] = c("thatch", 6 if y < 46 else 5)
            if rhip[y, x] and front[y, x - 1] and paint[y, x]:
                img[y, x] = c("thatch", 1)
    for x in range(W):
        if paint[LIP_T - 1, x]:
            img[LIP_T - 1, x] = c("thatch", 1 if rhip[LIP_T - 1, x] else 2)


# ================================================================= 2: gable planes
# "x top length step", along the rake (about two pixels out for every three rows down)
GABLE_L = streaks("""
51 38 5 6
48 40 6 4
50 43 4 6
46 44 6 4
44 47 5 6
47 48 4 4
42 50 6 6
45 52 4 4
39 53 5 6
43 55 4 6
37 57 5 3
41 58 4 5
35 60 6 3
39 62 4 5
34 64 5 3
37 66 3 5
32 68 4 3
""")
GABLE_R = streaks("""
59 38 5 4
62 40 6 2
65 42 4 4
61 44 5 2
64 46 6 4
68 47 4 2
66 50 5 4
70 51 6 2
68 54 4 4
73 55 5 2
71 58 6 4
76 59 4 2
74 62 5 4
78 63 4 2
76 66 4 4
79 68 3 2
80 71 2 4
""")


def gable(img, m):
    gp, gl = m["gplane"], m["glip"]
    bot = m["glb"][GC] - m["glt"][GC]
    paint = np.zeros((H, W), bool)
    for y, x in zip(*np.nonzero(gp)):
        if rs(img, x, y)[0] != "thatch" or img[y, x] == c("thatch", 0):
            continue
        if GC - 4 <= x <= GC + 3 and y <= bot + 1:
            continue                                                # the gable ridge roll
        paint[y, x] = True
        left = x < GC
        v = (5 if y < 56 else 4) if left else 3
        out = x - 1 if left else x + 1                              # the valley side
        if not (gp[y, out] or gl[y, out]):
            v = 3 if left else 2
        img[y, x] = c("thatch", v)
    for lst, sgn in ((GABLE_L, -1), (GABLE_R, 1)):
        for x0, y0, n, st in lst:
            for t in range(n):
                x, y = x0 + sgn * int(round(t * 0.65)), y0 + t
                if paint[y, x]:
                    img[y, x] = c("thatch", st)


# ================================================================= 3: limewash and grain
BAYS = [(7, 83, 34, 99), (7, 103, 34, 114), (39, 83, 41, 114), (70, 83, 73, 114),
        (78, 83, 105, 89), (78, 90, 78, 101), (101, 90, 105, 101), (78, 103, 105, 114)]
# shade under the wall plate: per bay the first three rows from its left edge (digits are
# limewash steps, "." leaves the base)
PLATE = {
    (7, 83): ["1223333334333333333433333332", "2334444344444443444444434443", "3.4..4.....4....4...4.....4."],
    (39, 83): ["222", "334", "4.4"],
    (70, 83): ["1223", "2334", "34.4"],
    (78, 83): ["2233333333343333333433333332", "3344434444444344444443444443", "4.4...4....4.....4......4.."],
}
# shade beside the posts: per bay left edge x, the column's steps from row 83 (first) and a
# few extra pixels in the second column ("." none)
POST_SHADE = {
    7: ("44444444444444444" + "...44444444444", "..4...4....4..4." + "....4...4..4.."),
    39: ("4444444444444444444444444444444", "...4....4.....4......4....4..."),
    70: ("4444444444444444444444444444444", "..4.....4....4.......4....4...."),
    78: ("4444444444444444444" + "..44444444444", ".4...4.....4.4...." + "...4..4...4.."),
}
RAIL = {7: "3443444434444344443444434443", 78: "3444434444344443444434444344"}       # row 103
SPLASH = {7: "4454554545445554545455445454", 78: "4545545455454455454554545545"}     # row 114
DAUB = [
    (11, 86, 3, 4), (18, 90, 2, 6), (29, 88, 3, 4), (27, 95, 2, 6), (10, 94, 2, 4), (31, 92, 2, 4),
    (12, 106, 3, 4), (20, 108, 2, 6), (27, 105, 3, 4), (16, 111, 2, 4), (30, 110, 2, 6), (9, 109, 2, 6),
    (40, 99, 1, 6), (40, 107, 1, 4), (71, 95, 2, 6), (72, 108, 1, 4),
    (85, 86, 3, 4), (94, 87, 2, 6), (82, 106, 3, 4), (90, 109, 2, 6), (97, 105, 3, 4), (101, 111, 2, 4),
    (87, 112, 2, 6), (103, 107, 2, 4),
    (47, 66, 2, 4), (63, 68, 2, 4), (55, 72, 3, 6), (51, 57, 2, 6), (60, 60, 1, 4),
]
# grain ticks on the posts: (x, top row, length), one step darker
GRAIN = [(4, 88, 2), (5, 97, 3), (4, 108, 2), (5, 113, 2), (36, 86, 2), (37, 95, 3), (36, 106, 2),
         (37, 111, 2), (75, 89, 2), (76, 99, 3), (75, 107, 2), (107, 87, 2), (107, 96, 2), (106, 104, 3),
         (108, 111, 2), (68, 92, 2), (68, 105, 3), (67, 84, 2)]


def limewash(img):
    for x0, y0, x1, y1 in BAYS:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                r, s = rs(img, x, y)
                if r == "limewash" and s >= 3:
                    img[y, x] = c("limewash", 5)
    for (x0, y0), rws in PLATE.items():
        for dy, row in enumerate(rws):
            for dx, ch in enumerate(row):
                if ch != "." and rs(img, x0 + dx, y0 + dy)[0] == "limewash":
                    img[y0 + dy, x0 + dx] = c("limewash", int(ch))
    for x0, (col, col2) in POST_SHADE.items():
        for k, ch in enumerate(col):
            if ch != "." and rs(img, x0, 83 + k) == ("limewash", 5):
                img[83 + k, x0] = c("limewash", int(ch))
        for k, ch in enumerate(col2):
            if ch != "." and rs(img, x0 + 1, 83 + k) == ("limewash", 5):
                img[83 + k, x0 + 1] = c("limewash", int(ch))
    for tbl, y in ((RAIL, 103), (SPLASH, 114)):
        for x0, row in tbl.items():
            for dx, ch in enumerate(row):
                if rs(img, x0 + dx, y)[0] == "limewash":
                    img[y, x0 + dx] = c("limewash", int(ch))
    # shade under the braces (left bay and the right bay's corner brace)
    for x0, y0, x1, y1 in ((8, 84, 33, 98), (99, 83, 105, 89)):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if rs(img, x, y)[0] == "siding" and rs(img, x, y + 1) == ("limewash", 5):
                    img[y + 1, x] = c("limewash", 4)
    for x0, y, n, st in DAUB:
        for x in range(x0, x0 + n):
            if rs(img, x, y) == ("limewash", 5):
                img[y, x] = c("limewash", st)
    for x, y0, n in GRAIN:
        for y in range(y0, y0 + n):
            r, s = rs(img, x, y)
            if r == "siding" and s >= 2:
                img[y, x] = c("siding", s - 1)


# ================================================================= 4: doors
LEDGES = (87, 100, 114)
# brace per row (top to bottom of each panel): the column, from the leaf's left edge, of the
# brace's lit edge; the brace is three pixels (lit, face, shadow). Both leaves rise from the
# lower left, so the pair never reads as an X or a chevron.
BRACE_L = ("665443221", "6554332211")       # rows 91 to 99, rows 104 to 113
BRACE_R = ("877655443", "8876655433")
DOOR_GRAIN = [(46, 84, 2), (49, 93, 3), (52, 107, 2), (55, 120, 2), (46, 118, 3), (49, 104, 2),
              (58, 95, 2), (61, 85, 3), (64, 109, 2), (61, 119, 2), (58, 105, 3), (64, 96, 2)]


def doors(img):
    mid = (DX0 + DX1 + 1) // 2
    for li, (x0, x1, dk, brace) in enumerate(((DX0, mid - 1, 0, BRACE_L), (mid, DX1, 1, BRACE_R))):
        for pi in range(4):
            p0 = x0 + 3 * pi
            for y in range(DY0, FOOT_Y + 1):
                for x in range(p0, p0 + 3):
                    s = (1, 4, 3)[x - p0] - dk
                    if x == p0 == x0:
                        s = 0
                    if y < DY0 + 2:
                        s -= 1
                    if y == FOOT_Y:
                        s = min(s, 1)
                    img[y, x] = c("siding", max(0, s))
        for x, y0, n in DOOR_GRAIN:
            if x0 <= x <= x1:
                for y in range(y0, y0 + n):
                    s = px.STEP_OF[img[y, x]]
                    if s >= 2:
                        img[y, x] = c("siding", s - 1)
        lx0, lx1 = x0 + 1, x1 - 1
        for ry in LEDGES:
            img[ry, lx0:lx1 + 1] = c("siding", 6 - dk)
            img[ry + 1, lx0:lx1 + 1] = c("siding", 4 - dk)
            img[ry + 2, lx0:lx1 + 1] = c("siding", 3 - dk)
            img[ry + 1:ry + 3, lx0] = c("siding", 5 - dk)
            img[ry + 1:ry + 3, lx1] = c("siding", 1)
            for x in range(lx0, lx1 + 1):
                img[ry + 3, x] = c("siding", max(0, px.STEP_OF[img[ry + 3, x]] - 2))
        for ya, cols in zip((LEDGES[0] + 4, LEDGES[1] + 4), brace):
            for k, ch in enumerate(cols):
                y, bx = ya + k, x0 + int(ch)
                img[y, bx] = c("siding", 5 - dk)
                img[y, bx + 1] = c("siding", 4 - dk)
                img[y, bx + 2] = c("siding", 1)
        kx = x0 + (9 if li == 0 else 2)                             # a knot per leaf
        img[96, kx] = c("siding", 2 - dk)
        img[97, kx] = c("siding", 1)
        img[121, x0 + 5] = c("siding", 2 - dk)
    for ry in (LEDGES[0], LEDGES[2]):                               # strap hinges and pintles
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
    ly = LEDGES[1]                                                  # the latch bar on the ledge
    for x in range(mid - 4, mid + 4):
        img[ly - 1, x] = c("siding", 6)
        img[ly, x] = c("siding", 5)
        img[ly + 1, x] = c("siding", 3)
        img[ly + 2, x] = c("siding", 1)
        img[ly + 3, x] = c("siding", 0)
    img[ly - 2, mid + 1:mid + 3] = c("stone", 1)
    img[ly - 1:ly + 3, mid + 3] = c("stone", 0)


# ================================================================= 5: window and slits
# 0 limewash 0 (frame), a limewash 1 (reveal shadow), 6 limewash 6 (sill), b limewash 2 (sill
# shadow), 1 2 3 4 siding steps, Q glass 0, R glass 1, r glass 2, g glass 3 (a glint),
# u void, "." kept
WINDOW_X, WINDOW_Y = 83, 89
WINDOW = """
00000000000000000
0aaaaaaaaaaaaaaa0
01111111111111130
01QQQQQQ2QQQQQQ30
01QgQQQQ2QQQgQQ30
01RRrRRR2RRRrRR30
01222222222222230
01RRRrRR2RRrRRR30
01RRRRrR2RRRRrR30
01RRRRRR2RRRRRR30
01444444444444430
02222222222222220
66666666666666666
.bbbbbbbbbbbbbbbb
"""
SLIT = """
.0000.
.0112.
.01u3.
.0uu3.
.0uu3.
.0uu3.
.0uu3.
.0uu3.
.0uu3.
.0uu3.
.0uu3.
.0442.
666666
"""
SLITS = ((12, 87), (22, 87))
CODE = {"0": ("limewash", 0), "a": ("limewash", 1), "6": ("limewash", 6), "b": ("limewash", 2),
        "1": ("siding", 1), "2": ("siding", 2), "3": ("siding", 3), "4": ("siding", 4),
        "Q": ("glass", 0), "R": ("glass", 1), "r": ("glass", 2), "g": ("glass", 3)}


def grid(img, text, x0, y0):
    for dy, row in enumerate(rows(text)):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            img[y0 + dy, x0 + dx] = c("void", 0) if ch == "u" else c(*CODE[ch])


def openings(img):
    grid(img, WINDOW, WINDOW_X, WINDOW_Y)
    for x0, y0 in SLITS:
        grid(img, SLIT, x0, y0)
    for x in range(WINDOW_X, WINDOW_X + 17):                        # under the old sill
        if rs(img, x, 103)[0] == "siding":
            img[103, x] = c("limewash", 4)


# ================================================================= 6: winter
# the snow's lowest row per column (x 0 to 111): 56 + digit; two lobes heaped on the eave
# (x 18 to 25 and 84 to 91) and a small one on the right hip (97 to 100); 9 under the gable
EDGE = ("000000" "455465545655" "78999887" "565456556" + "9" * 43 + "565546" "78998897"
        "54565788754554" "000000")
DEEP = {20, 21, 22, 86, 87, 90, 98, 99}           # the lobes' undersides in the deepest shade
DRIPS = [(12, 2), (16, 3), (29, 2), (80, 3), (95, 2), (102, 2), (9, 1), (27, 1)]
RIM_L = {22: 0, 27: 1, 33: 0, 38: 1, 44: 0, 49: 1, 55: 0}      # row: which edge pixel shows straw
RIM_R = {24: 0, 30: 1, 35: 0, 41: 0, 46: 1, 52: 0, 57: 1}
CAPS = [(12, 86, 6), (22, 86, 6), (12, 99, 6), (22, 99, 6), (83, 88, 17), (83, 101, 17),
        (8, 99, 3), (18, 99, 3), (29, 99, 4)]
# snow at the plinth foot: height per column from x 2 (row 123 up), "." none; the door gap skipped
FOOT = ("1211.1222111.12211.1121122.11221.1211" + "." * 30 + "1211.12221.1112211.12.12221.11221.121.1221.")


def wet(s):
    return 4 if s >= 5 else s


def winter(summer, wint, m):
    out = wint.copy()
    plane, lhip, rhip, ridge = m["plane"], m["lhip"], m["rhip"], m["ridge"]
    gm = m["gplane"] | m["glip"]
    roofm = plane | ridge | gm | m["lip"]
    # the wall, doors and openings from the summer picture; the plinth ledge snow kept
    for y in range(80, H):
        for x in range(W):
            if roofm[y, x]:
                continue
            keep = out[y, x] and px.RAMP_OF[out[y, x]] == "lawn" and y == 117
            if not keep:
                out[y, x] = summer[y, x]
    # thatch still showing on the gable planes: the new summer straw, wet
    for y, x in zip(*np.nonzero(m["gplane"])):
        if rs(out, x, y)[0] == "thatch" and rs(summer, x, y)[0] == "thatch":
            out[y, x] = c("thatch", wet(rs(summer, x, y)[1]))
    body = plane & ~gm
    snow = np.zeros((H, W), bool)
    for y, x in zip(*np.nonzero(body)):
        if y < 20 or rs(summer, x, y) == ("thatch", 0) or rs(summer, x, y)[0] is None:
            continue
        if y <= 56 + int(EDGE[x]):
            snow[y, x] = True
    for x, n in DRIPS:
        e = 56 + int(EDGE[x])
        for y in range(e + 1, e + 1 + n):
            if body[y, x] and y < LIP_T - 1:
                snow[y, x] = True
    for side, tbl in ((0, RIM_L), (1, RIM_R)):
        for y, k in tbl.items():
            xs = [x for x in range(W) if snow[y, x] and ((x < GC) if side == 0 else (x >= GC))]
            if xs:
                snow[y, (min(xs) + k) if side == 0 else (max(xs) - k)] = False
    for y, x in zip(*np.nonzero(body & (y_grid() >= 20))):
        if m["gmade"][y, x] and snow[y, x]:
            continue                                                # valley line kept from F2br
        if not snow[y, x]:
            if rs(summer, x, y)[0] == "thatch":
                s = wet(rs(summer, x, y)[1])
                if y > 0 and snow[y - 1, x]:
                    s = max(1, s - 1)                               # the shadow under the snow
                out[y, x] = c("thatch", s)
            continue
        below = not snow[y + 1, x]
        below2 = not snow[y + 2, x]
        e = 56 + int(EDGE[x])
        drip = y > e
        if rhip[y, x]:
            v = 0 if below else 1
        elif lhip[y, x]:
            v = 1 if below else 7
        else:
            v = 7 if y < 26 else 6
            if x > rhip_x(y) - 4:
                v = 2                                               # the turn into the right hip
            if drip:
                v = 1 if below else 2
            elif below:
                v = 0 if x in DEEP else 1
            elif below2:
                v = 2                                               # the rounded overhang
            elif not snow[y + 3, x] and v == 6:
                v = 7                                               # the lit crest
        out[y, x] = c("lawn", v)
    for x0, y, n in CAPS:
        for x in range(x0, x0 + n):
            out[y, x] = c("lawn", 7)
            if rs(out, x, y + 1)[0] == "limewash" and rs(out, x, y + 1)[1] >= 3:
                out[y + 1, x] = c("lawn", 2)
    for k, ch in enumerate(FOOT):
        x = 2 + k
        if ch == ".":
            continue
        for d in range(int(ch)):
            y = 123 - d
            if rs(out, x, y)[0] == "stone":
                out[y, x] = c("lawn", 7 if d == int(ch) - 1 else 5)
    return out


def y_grid():
    return np.arange(H)[:, None].repeat(W, 1)


def main():
    m = rf.masks()
    summer = f2br("barn.png")
    wint = f2br("barn-winter.png")
    main_thatch(summer, m)
    gable(summer, m)
    limewash(summer)
    doors(summer)
    openings(summer)
    out_w = winter(summer, wint, m)
    px.write_indexed(summer, os.path.join(HERE, "barn.png"))
    px.write_indexed(out_w, os.path.join(HERE, "barn-winter.png"))
    print("wrote objects/barn.png and objects/barn-winter.png")


if __name__ == "__main__":
    main()

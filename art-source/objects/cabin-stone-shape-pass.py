#!/usr/bin/env python3
"""cabin-stone-shape-pass: the F5d shape pass on the stone guest cabin (note 137, ruling 9).

Reads the six F5c seed pictures at commit a1f28196 with `git show` (so a rerun never applies an
edit twice; no file in build/ is needed), redraws the base once, carries it to every tier and to
winter, and writes objects/cabin-stone.png, -t1, -t2 and their -winter siblings. The helpers and
the porch hood come from cabin-log-hand.py, loaded without running it. Size 64 by 100, anchor
(32, 99), footprint, silhouette, door, step, window, chimney place and palette unchanged.

  1. Roof: oak shingles in the silo cap's browns, courses with uneven butts over a thin shade line
     and a few short soft seams (LEFT, RIGHT), one broad light near the ridge; a thin verge
     notched where each course ends; a ridge of two worn boards (RIDGE).
  2. Chimney: unequal rounded stones, lit at the top left, the right side in shade (CHIMNEY).
  3. Plinth: large hand set stones of unequal length under a lit ledge (PLINTH_L, PLINTH_R).
  4. Corners: rough unequal stones that bite into the wall, part of one list with the fieldstones
     (STONES); no slivers by the door; a shallow arch of five stones over the window (ARCH).
  5. Wall: rounded fieldstones, larger low down, a few warm ones among the cool, quiet joints.
  6. Winter takes every summer change where the seed's winter matched its summer; the snow ends
     on the thin verge, stepping at the butts (SNOW_L, SNOW_R).
  7. Moss at the plinth's foot (summer only), a worn mark on the step.

Frozen since the F5e review fixes (cabin-stone-review-fix.py), which load its helpers; the PNGs are
the source, and a run here would write the F5d pictures over them.
Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/cabin-stone-shape-pass.py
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
px, c, ramp, rake, shade = rf.px, rf.c, rf.ramp, rf.rake, rf.shade
W, H, GC, APEX, PLINTH, CX0, CX1 = rf.W, rf.H, rf.GC, rf.APEX, rf.PLINTH, rf.CX0, rf.CX1
REV = "a1f28196"                                    # the F5c seed
WL, WR = 2, 61                                      # the wall's columns


def load(sfx):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/cabin-stone{sfx}.png"],
                         cwd=HERE, check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


# door, lintel, step, window and sill: never repainted
KEEP = ((13, 59, 34, 62), (12, 59, 35, 62), (15, 63, 32, 95), (12, 96, 35, 99), (39, 70, 54, 81),
        (38, 82, 55, 83))


def kept(x, y):
    """Door, lintel, step, window, and the carved bargeboard with its pendant (as the seed's)."""
    if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in KEEP):
        return True
    n = 4 if (x if x < GC else 63 - x) % 4 in (0, 1) else 3
    if 2 <= x <= 61 and rake(x) < y <= rake(x) + n:
        return True
    return y in rf.PENDANT and rf.PENDANT[y][0] <= x <= rf.PENDANT[y][1]


def edges(a):
    op = np.pad(a > 0, 1)
    return op[1:-1, 1:-1] & ~(op[:-2, 1:-1] & op[2:, 1:-1] & op[1:-1, :-2] & op[1:-1, 2:])


# ================================================================= 4 and 5: the wall
# every stone as (x0, y0, x1, y1, tone): 3 the body, 2 one without a lit top, 4 a pale corner stone,
# c a lit right corner, w warm (the stone ramp is the cool). A pixel goes to the stone it is nearest to, so the shapes stay round.
STONES = (
    # the left corner and the door's left, from the plinth up
    (2, 79, 9, 87, "4"), (10, 82, 14, 87, "3"), (2, 74, 6, 78, "3"), (7, 75, 14, 81, "w"),
    (2, 66, 8, 73, "4"), (9, 68, 14, 74, "3"), (2, 61, 5, 65, "3"), (6, 60, 14, 67, "3"),
    # the door's right, under the window, the right corner
    (33, 80, 38, 87, "3"), (39, 84, 47, 87, "3"), (48, 84, 53, 87, "2"), (54, 81, 61, 87, "c"),
    (55, 75, 61, 80, "3"), (56, 68, 61, 74, "c"), (57, 61, 61, 67, "3"),
    (33, 73, 37, 79, "w"), (33, 66, 37, 72, "3"),
    # over the door and the window
    (36, 59, 42, 68, "2"), (43, 56, 50, 62, "3"), (51, 60, 56, 66, "3"),
    (3, 55, 11, 59, "3"), (12, 53, 18, 58, "3"), (19, 54, 27, 58, "3"), (28, 53, 34, 58, "3"),
    (35, 54, 42, 58, "3"), (51, 54, 60, 59, "w"),
    # the gable
    (8, 48, 14, 53, "3"), (15, 47, 23, 52, "3"), (24, 48, 29, 52, "w"), (30, 46, 38, 52, "3"),
    (39, 48, 44, 53, "2"), (45, 47, 54, 53, "3"),
    (15, 41, 20, 46, "3"), (21, 41, 28, 46, "3"), (29, 41, 34, 45, "3"), (35, 40, 43, 47, "3"),
    (44, 41, 50, 46, "2"),
    (20, 36, 26, 40, "2"), (27, 35, 33, 40, "3"), (34, 36, 39, 39, "3"), (40, 35, 45, 40, "3"),
    (28, 29, 35, 34, "3"),
)
BODY = {"4": ("stone", 3), "3": ("stone", 3), "2": ("stone", 3), "c": ("stone", 3), "w": ("timber", 3)}
ARCH_AT = (36, 62)                                  # five stones over the window, 1 is the joint
ARCH = ("........1111111.......",
        "....1111144444111111..",
        ".111444314333314443111",
        "1444143313333314332144",
        "1433143331333213332143",
        "1433313331333213321332",
        "1333313321332213321322",
        "1222212221222212221222")


def wall(a):
    geo = [((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 0.9, (y1 - y0) / 2 + 0.9)
           for x0, y0, x1, y1, _ in STONES]
    ids = np.full((H, W), -1, int)
    for x in range(WL, WR + 1):
        for y in range(rake(x) + 1, PLINTH):
            ids[y, x] = min(range(len(geo)), key=lambda i: (
                abs((x - geo[i][0]) / geo[i][2]) ** 3 + abs((y - geo[i][1]) / geo[i][3]) ** 3))
    for x in range(WL + 1, WR):
        for y in range(rake(x) + 1, PLINTH - 1):
            if kept(x, y):
                continue
            i = ids[y, x]
            tone, mid = STONES[i][4], geo[i][0]

            def other(dx, dy):
                return ids[y + dy, x + dx] not in (-1, i)
            up, dn, le, ri = other(0, -1), other(0, 1), other(-1, 0), other(1, 0)
            v = BODY[tone]
            if dn or (up and (le or ri)):
                v = ("stone", 1)                     # the bed joint and the rounded corners
            elif ri:
                v = ("stone", 1 if y > geo[i][1] else 2)     # the side joint, opening downward
            elif (up and x < mid + 1 and tone != "2" and (x < 52 or tone == "c")) or (tone == "4" and x < mid + 1
                                                                     and y < geo[i][1] + 1):
                v = ("stone", 4)                     # the light on its top left
            elif y + 2 < PLINTH and ids[y + 2, x] != i and x > mid:
                v = ("stone", 2)                     # the belly turns under
            a[y, x] = c(*v)
    for dy, row in enumerate(ARCH):
        for dx, ch in enumerate(row):
            if ch != ".":
                a[ARCH_AT[1] + dy, ARCH_AT[0] + dx] = c("stone", ch)
    for x in range(WL + 1, WR):                      # the verge's shadow, in stone only
        for y in range(rake(x) + 4, min(rake(x) + 9, PLINTH)):
            if not kept(x, y):
                s = px.STEP_OF[a[y, x]]
                a[y, x] = c("stone", max(1, s - (2 if y < rake(x) + 7 else 1)))


# ================================================================= 2 and 3: chimney, plinth
CHIMNEY = ("34433122",                              # x 46 to 53, rows 3 to 38; 1 is the joint
           "43333212",
           "33333212",
           "33332122",
           "12221111",
           "11111332",
           "34413322",
           "43331322",
           "33331222",
           "33321111",
           "12211332",
           "11113322",
           "34433322",
           "43333322",
           "33333221",
           "12222111",
           "11111132",
           "34431332",
           "33333132",
           "33332122",
           "13321111",
           "11111332",
           "34133322",
           "33133322",
           "32133221",
           "11112111",
           "34431132",
           "43333122",
           "33333122",
           "33332121",
           "12221111",
           "11114332",
           "33133322",
           "33133222",
           "32112211",
           "11111111")
PLINTH_L = ("4444443444444",                        # x 2 to 14, rows 88 to 94
            "1334333113343",
            "3433333133333",
            "3333333213333",
            "3333333213333",
            "2333332212333",
            "1222222111222")
PLINTH_R = ("44444434444444444344444434444",        # x 33 to 61, rows 88 to 94
            "33433311334433333113343311332",
            "43333321343333333313433331332",
            "33333321333333333313333321322",
            "33333321333333333213333321322",
            "23333211233333332212333211222",
            "22222111122222222111222111221")


# ================================================================= 1: the roof
def roof_top(x):
    """The back edge (the seed's)."""
    d = abs(x + 0.5 - GC)
    if d < 3:
        return 8
    return max(9, rake(x) - 21) + {28: 0, 29: 1, 30: 5, 31: 9}.get(int(d), 0)


# courses from the ridge out: (first column from the ridge, shingles from the verge to the back as
# (rows, tone, columns its butt hangs lower, a soft seam on its back side)
LEFT = (
    (3, ((4, "o", 0, 0), (3, "o", 0, 1), (4, "l", 1, 0), (3, "l", 1, 1), (4, "l", 0, 0), (9, "l", 1, 0))),
    (7, ((3, "o", 1, 0), (4, "o", 1, 1), (3, "o", 0, 0), (4, "l", 0, 1), (3, "l", 1, 0), (9, "l", 1, 0))),
    (12, ((4, "o", 0, 1), (3, "o", 1, 0), (5, "o", 1, 1), (3, "l", 0, 0), (9, "l", 0, 0))),
    (16, ((3, "s", 1, 1), (4, "o", 1, 0), (3, "o", 0, 0), (4, "o", 0, 1), (3, "l", 1, 0), (9, "l", 1, 0))),
    (21, ((5, "o", 0, 1), (3, "o", 0, 0), (4, "o", 1, 1), (3, "o", 1, 0), (9, "o", 0, 0))),
    (25, ((4, "o", 1, 0), (4, "o", 1, 1), (3, "s", 0, 0), (4, "o", 0, 0), (9, "o", 1, 0))),
    (29, ((9, "o", 0, 0),)),
)
RIGHT = (
    (3, ((3, "o", 1, 0), (4, "o", 0, 1), (3, "l", 1, 0), (4, "l", 0, 0), (3, "l", 1, 1), (9, "l", 0, 0))),
    (7, ((4, "o", 0, 1), (3, "o", 1, 0), (4, "o", 0, 1), (3, "l", 1, 0), (9, "l", 0, 0))),
    (12, ((3, "o", 1, 0), (5, "o", 0, 1), (3, "o", 1, 0), (4, "o", 0, 0), (9, "o", 1, 0))),
    (16, ((4, "o", 0, 1), (3, "o", 1, 0), (4, "o", 0, 1), (9, "o", 1, 0))),
    (21, ((3, "o", 1, 0), (4, "o", 0, 1), (3, "o", 1, 0), (4, "o", 0, 1), (9, "o", 1, 0))),
    (25, ((4, "o", 0, 1), (3, "o", 1, 0), (5, "o", 0, 0), (3, "o", 1, 0), (9, "o", 0, 0))),
    (29, ((9, "o", 0, 0),)),
)
# body tones, the shade under a butt, the seam
LIT = {"l": ("bark", 5), "o": ("bark", 4), "s": ("timber", 3), "-": ("timber", 2)}
DIM = {"l": ("bark", 4), "o": ("timber", 2), "-": ("timber", 1)}
VERGE_L = (("bark", 0), ("timber", 1), ("bark", 4), ("bark", 5))        # drip edge up to the arris
VERGE_R = (("bark", 0), ("timber", 1), ("bark", 3), ("bark", 4))
# the ridge: two boards, the front one lapping the back; siding steps, x 29 to 34, rows 9 to 26
RIDGE = ("245431", "245431", "245421", "244421", "244431", "245431", "245431", "235431",
         "234321", "255431", "255431", "255431", "245431", "245421", "245431", "244431",
         "245431", "233321")


def shingle(course, b):
    """(tone, hang, rows left in it, seam) of the shingle b rows behind the verge."""
    for rows, tone, hang, seam in course[1]:
        if b < rows:
            return tone, hang, rows - 1 - b, seam
        b -= rows
    return tone, hang, 9, 0


def roof(a, edge):
    for x in range(1, W - 1):
        d, left = rf.side(x)
        courses, key = (LEFT, LIT) if left else (RIGHT, DIM)
        for y in range(roof_top(x), rake(x) + 1):
            if edge[y, x] or ramp(a[y, x]) == "stone" or GC - 3 <= x < GC + 3 and y < APEX - 1:
                continue
            b = rake(x) - y
            if b < 4:
                v = (VERGE_L if left else VERGE_R)[b]
                if b == 3 and any(d == n[0] + 1 for n in courses[1:]):
                    v = key["-"]                     # the course ends: a notch in the arris
                a[y, x] = c(*v)
                continue
            n = max((i for i, q in enumerate(courses)
                     if d >= q[0] + (shingle(courses[i - 1], b - 4)[1] if i else 0)), default=0)
            tone, hang, left_rows, seam = shingle(courses[n], b - 4)
            k = d - courses[n][0] - (shingle(courses[n - 1], b - 4)[1] if n else 0)
            v = key[tone]
            if n and k == 0:
                v = ("bark", 3) if left and tone == "o" else key["-"]    # shade under the butt above
            elif seam and left_rows == 0 and k >= 3:
                v = key["-"]                         # a short seam up from the butt
            a[y, x] = c(*v)
    for dy, row in enumerate(RIDGE):
        for dx, ch in enumerate(row):
            a[9 + dy, GC - 3 + dx] = c("siding", ch)
    for x, rows in ((CX1 + 1, 11), (CX1 + 2, 7)):      # the chimney's shadow
        for y in range(roof_top(x), roof_top(x) + rows):
            if not edge[y, x]:
                a[y, x] = c("timber", 1)


# ================================================================= 6: winter
# rows of bare roof over the verge's underside, from the ridge out
SNOW_L = (5, 5, 5, 6, 6, 5, 4, 4, 4, 5, 5, 7, 7, 7, 6, 6, 4, 4, 3, 3, 4, 6, 6, 6, 5, 5, 4, 4, 3, 3, 3)
SNOW_R = (5, 5, 5, 4, 4, 4, 6, 6, 6, 7, 5, 5, 4, 4, 3, 4, 4, 6, 6, 6, 5, 5, 4, 4, 4, 5, 5, 4, 3, 3, 3)
# soft steps in the snow over the courses: x, first row over the verge, rows
DIPS = ((24, 10, 4), (19, 12, 5), (14, 9, 4), (9, 13, 3), (4, 9, 4))


def snow(w, s1, w0, edge):
    for x in range(1, W - 1):
        d, left = rf.side(x)
        if d > 30:
            continue
        n = (SNOW_L if left else SNOW_R)[d]
        for y in range(roof_top(x), rake(x) + 1):
            if edge[y, x] or ramp(s1[y, x]) == "stone":
                continue
            b = rake(x) - y
            if b < n:
                w[y, x] = s1[y, x]
            else:
                s = 7 if x < GC else {32: 6, 33: 5, 34: 4}.get(x, 3 if x < 57 else 2)
                if b == n:
                    s = 5 if left else 1             # the snow's thin lower edge
                w[y, x] = c("lawn", s)
            if b == n - 1 and b > 3:                 # its shade on the shingles
                w[y, x] = c("timber", 2 if left else 1)
    for x, b, rows in DIPS:
        for y in range(rake(x) - b - rows + 1, rake(x) - b + 1):
            w[y, x] = c("lawn", 5)
    for x in range(CX0 + 1, CX1):                    # the drift at the chimney's foot
        y = max(y for y in range(rake(x)) if ramp(s1[y, x]) == "stone") + 1
        w[y, x] = c("lawn", 5)


# ================================================================= 7: the marks
MOSS = ((4, 94, 2), (5, 94, 3), (6, 94, 2), (5, 93, 2), (41, 94, 2), (42, 94, 3), (42, 93, 2),
        (59, 94, 2), (60, 94, 2))
STEP = ((20, 98, 2), (21, 98, 2), (14, 97, 2))      # a worn mark on the step


# ================================================================= the parts
def tier2(img, t1_old, t2_old):
    """The loft window and the flower boxes: what the seed's tier 2 painted, the shade redone."""
    rf.glyph(img, 27, 38, rf.LOFT_WINDOW, rf.WK)
    for x0, y0, x1, y1 in ((26, 46, 37, 50), (38, 81, 55, 85)):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if t2_old[y, x] != t1_old[y, x]:
                    if ramp(t2_old[y, x]) == "stone":
                        shade(img, y, x, 1, 1)
                    else:
                        img[y, x] = t2_old[y, x]


def main():
    s0, w0 = load(""), load("-winter")
    edge = edges(s0)
    s1 = s0.copy()
    wall(s1)
    lh.stones(s1, 46, 3, CHIMNEY)
    lh.stones(s1, 2, 88, PLINTH_L)
    lh.stones(s1, 33, 88, PLINTH_R)
    roof(s1, edge)
    for x, y, s in STEP:
        s1[y, x] = c("stone", s)
    w1 = np.where(w0 == s0, s1, w0)
    snow(w1, s1, w0, edge)
    for x, y, s in MOSS:
        s1[y, x] = c("leaf", s)
    for sfx, base in (("", s1), ("-winter", w1)):
        t1 = base.copy()
        lh.hood(t1, bool(sfx))
        t2 = t1.copy()
        tier2(t2, load("-t1" + sfx), load("-t2" + sfx))
        for parts, pic in ((rf.PARTS1, t1), (rf.PARTS2, t2)):
            free = np.ones((H, W), bool)
            for bx0, by0, bx1, by1 in parts:
                free[by0:by1 + 1, bx0:bx1 + 1] = False
            assert (pic[free] == base[free]).all(), "a part paints outside its box"
            assert ((pic > 0) == (s0 > 0)).all(), "the silhouette changed"
        for tier, pic in (("", base), ("-t1", t1), ("-t2", t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-stone{tier}{sfx}.png"))
    print("wrote the six cabin-stone pictures (F5d)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""cabin-stone-hand: the F5f hand draw round on the stone guest cabin (note 137, ruling 9).

Reads the six F5e pictures at commit 010effcc with `git show` (so a rerun never applies the round
twice; no file in build/ is needed), edits the base once, carries it to every tier and to winter,
and writes objects/cabin-stone.png, -t1, -t2 and their -winter siblings. The wall's raster, the
snow, the hood and the loft parts come from cabin-stone-review-fix.py and the scripts it loads,
none of them run. Size 64 by 100, anchor (32, 99), footprint, silhouette, door, window, chimney
place, hood, parts and palette unchanged.

  1. Roof: six courses where seven were, two near values, the light on the lower half of two
     groups only, a soft shade under the butts, and a joint only where one is listed, so some
     neighbours merge (LEFT, RIGHT).
  2. Ridge: four caps of unequal length with soft laps (RIDGE).
  3. Wall: the right third turns from the light stone by stone, warm stones stand in unequal
     groups, larger unequal stones lie under the sill (STONES, ARCH).
  4. Marks: a slipped shingle, a chipped corner stone, a lichen spot, the worn step; moss in a
     lap of the shaded slope and at the wall's foot (summer only).
  Winter takes every summer change where the F5e winter matched its summer; the snow's edge steps
  at the new courses (SNOW_L, SNOW_R).

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/cabin-stone-hand.py
"""
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("rv", os.path.join(HERE, "cabin-stone-review-fix.py"))
rv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rv)
sp, lh, rf, px, c, ramp, rake = rv.sp, rv.lh, rv.rf, rv.px, rv.c, rv.ramp, rv.rake
W, H, GC, APEX = rv.W, rv.H, rv.GC, rv.APEX
rv.REV = "010effcc"                                 # the F5e pictures

# ================================================================= 1: the shingles
# courses from the ridge out: (first column from the ridge, shingles from the verge to the back as
# (rows, tone, columns its butt hangs lower, 1 where a joint shows on its back side))
LEFT = (
    (3, ((3, "l", 1, 0), (4, "l", 0, 1), (4, "h", 1, 0), (3, "h", 0, 1), (9, "l", 1, 0))),
    (7, ((5, "l", 0, 1), (3, "s", 2, 0), (4, "l", 1, 1), (9, "h", 0, 0))),
    (12, ((3, "s", 1, 1), (4, "l", 0, 0), (3, "l", 1, 1), (5, "l", 2, 1), (9, "s", 0, 0))),
    (16, ((4, "l", 0, 1), (3, "l", 2, 0), (5, "s", 0, 1), (9, "l", 1, 0))),
    (21, ((3, "h", 1, 0), (5, "h", 0, 1), (3, "l", 1, 1), (9, "l", 0, 0))),
    (26, ((4, "s", 0, 1), (3, "s", 1, 1), (9, "l", 0, 0))),
)
RIGHT = (
    (3, ((4, "m", 0, 1), (3, "l", 1, 0), (4, "l", 0, 1), (9, "l", 1, 0))),
    (7, ((3, "m", 1, 1), (5, "m", 0, 0), (3, "l", 2, 1), (9, "l", 1, 0))),
    (12, ((5, "m", 0, 1), (3, "l", 1, 0), (4, "m", 0, 1), (9, "m", 1, 0))),
    (16, ((3, "m", 1, 0), (4, "m", 0, 1), (5, "m", 2, 0), (9, "m", 0, 0))),
    (21, ((4, "m", 0, 1), (3, "m", 1, 0), (5, "m", 0, 1), (9, "m", 1, 0))),
    (26, ((3, "m", 1, 0), (5, "m", 0, 1), (9, "m", 0, 0))),
)
# body tones, h lit on its lower half; "-" the shade under a butt, "j" a joint
LIT = {"h": ("bark", 6), "l": ("bark", 5), "s": ("timber", 3), "-": ("bark", 4), "j": ("bark", 4)}
DIM = {"l": ("bark", 4), "m": ("timber", 2), "-": ("timber", 1), "j": ("bark", 3)}
# the ridge: caps 3, 6, 4 and 5 px long; x 29 to 34, rows 9 to 26
RIDGE = ("255542", "255542", "44442M",
         "256542", "256542", "255542", "255542", "255542", "44422M",
         "256642", "256542", "255542", "44442M",
         "256542", "256542", "255542", "255542", "M4444M")


def shingle(course, b):
    """(tone, hang, joint, rows left in it) of the shingle b rows behind the verge."""
    for rows, tone, hang, joint in course[1]:
        if b < rows:
            return tone, hang, joint, rows - 1 - b
        b -= rows
    return tone, hang, 0, 9


def roof(a, edge):
    for x in range(1, W - 1):
        d, left = rf.side(x)
        courses, key = (LEFT, LIT) if left else (RIGHT, DIM)
        for y in range(sp.roof_top(x), rake(x) + 1):
            if edge[y, x] or ramp(a[y, x]) == "stone" or GC - 3 <= x < GC + 3 and y < APEX - 1:
                continue
            b = rake(x) - y
            if b < 4:
                v = (rv.VERGE_L if left else rv.VERGE_R)[b]
                if b == 3 and any(d == n[0] + 1 for n in courses[1:]):
                    v = key["-"]                     # the course ends: a notch in the arris
                a[y, x] = c(*v)
                continue
            starts = [q[0] + (shingle(courses[i - 1], b - 4)[1] if i else 0)
                      for i, q in enumerate(courses)]
            n = max((i for i, s in enumerate(starts) if d >= s), default=0)
            tone, _, joint, back = shingle(courses[n], b - 4)
            v = key[tone]
            if tone == "h" and d < courses[n][0] + 2:
                v = key["l"]                         # its upper part, still in the course's tone
            if n and d == starts[n]:
                v = key["-"]                         # the shade under the butt above
            elif joint and back == 0 and d >= starts[n] + 2:
                v = key["j"]                         # the joint, up the slope from the butt
            a[y, x] = c(*v)
    for d, rows, r, s in SLIPPED:
        for b in rows:
            a[rake(GC - 1 - d) - b, GC - 1 - d] = c(r, s)
    rf.glyph(a, GC - 3, 9, RIDGE, rv.CAP)
    for x, rows in ((sp.CX1 + 1, 11), (sp.CX1 + 2, 7)):     # the chimney's shadow
        for y in range(sp.roof_top(x), sp.roof_top(x) + rows):
            if not edge[y, x]:
                a[y, x] = c("timber", 1)


# ================================================================= 3: the wall
# (x0, y0, x1, y1, tone) as in the shape pass, plus: r a stone whose far
# corner turns from the light, q one lit only on its near corner, v a warm r
STONES = (
    # the left corner and the door's left, from the plinth up
    (2, 79, 9, 87, "4"), (10, 82, 14, 87, "w"), (2, 74, 6, 78, "3"), (7, 75, 14, 81, "w"),
    (2, 66, 8, 73, "4"), (9, 68, 14, 74, "3"), (2, 61, 5, 65, "w"), (6, 60, 14, 67, "3"),
    # the door's right, under the window, the right corner
    (33, 80, 41, 87, "3"), (42, 79, 54, 87, "r"), (55, 81, 61, 87, "q"),
    (55, 75, 61, 80, "q"), (56, 68, 61, 74, "q"), (57, 61, 61, 67, "q"),
    (33, 73, 37, 79, "w"), (33, 66, 37, 72, "3"),
    # over the door and the window
    (36, 59, 42, 68, "2"), (43, 56, 50, 62, "r"), (51, 60, 56, 66, "q"),
    (3, 55, 11, 59, "3"), (12, 53, 18, 58, "3"), (19, 54, 27, 58, "3"), (28, 53, 34, 58, "w"),
    (35, 54, 42, 58, "3"), (51, 54, 60, 59, "q"),
    # the gable
    (8, 48, 14, 53, "3"), (15, 47, 23, 52, "3"), (24, 48, 29, 52, "w"), (30, 46, 38, 52, "w"),
    (39, 48, 44, 53, "2"), (45, 47, 54, 53, "v"),
    (15, 41, 20, 46, "3"), (21, 41, 28, 46, "3"), (29, 41, 34, 45, "3"), (35, 40, 43, 47, "r"),
    (44, 41, 50, 46, "q"),
    (20, 36, 26, 40, "w"), (27, 35, 33, 40, "3"), (34, 36, 39, 39, "3"), (40, 35, 45, 40, "r"),
    (28, 29, 35, 34, "3"),
)
TURN = {"r": 1.3, "v": 1.3, "q": 0.85}              # where across a stone its shade begins
ARCH = (".......1111111111.......",                 # the F5e arch, its right end turned away
        "...111111444433111111...",
        ".1114444143333213333111.",
        "144443331333332133333221",
        "144333331333332133333221",
        "143333333133321333332221",
        "133333332133321333322221",
        "122222222122221222222221")
PLINTH_R = {88: (48, 60), 89: (56, 60), 90: (58, 60)}    # rows and columns a step down at the right


def wall(a):
    sp.STONES, sp.ARCH, sp.ARCH_AT = STONES, ARCH, rv.ARCH_AT
    sp.BODY.update({"r": ("stone", 3), "q": ("stone", 3), "v": ("timber", 3)})
    sp.wall(a)
    for x0, y0, x1, y1, tone in STONES:
        if tone not in TURN:
            continue
        for y in range(y0, y1 + 1):
            for x in range(max(x0, sp.WL + 1), min(x1, sp.WR - 1) + 1):
                if sp.kept(x, y) or y <= rake(x) or a[y, x] not in (c("stone", 3), c("timber", 3),
                                                                     c("stone", 4)):
                    continue
                if rv.ARCH_AT[1] <= y < rv.ARCH_AT[1] + 8 and 35 <= x <= 58:
                    continue
                if (x - x0) / (x1 - x0) + (y - y0) / (y1 - y0) > TURN[tone]:
                    a[y, x] = c("stone", 2)
                elif a[y, x] == c("stone", 4):
                    a[y, x] = c("stone", 3)
    for y, (x0, x1) in PLINTH_R.items():
        for x in range(x0, x1 + 1):
            if ramp(a[y, x]) == "stone" and px.STEP_OF[a[y, x]] > 2:
                a[y, x] = c("stone", px.STEP_OF[a[y, x]] - 1)


# ================================================================= 4: the marks
# the slipped shingle: column from the ridge, rows behind the verge, ramp, step. The bare lath it
# left, its body over the course below, its butt
SLIPPED = ((17, (8, 9, 10), "timber", 1), (18, (8, 9, 10), "timber", 2),
           (19, (8, 9, 10), "bark", 5), (20, (8, 9, 10), "bark", 5), (21, (8, 9, 10), "bark", 5),
           (22, (8, 9, 10), "bark", 6), (23, (8, 9, 10), "bark", 6), (24, (8, 9, 10), "timber", 2),
           (20, (7,), "bark", 4), (21, (7,), "bark", 4), (22, (7,), "bark", 4), (23, (7,), "bark", 4))
# x, y, ramp, step
MARKS = ((3, 72, "stone", 1), (3, 71, "stone", 1), (4, 72, "stone", 1), (3, 70, "stone", 2),
         (4, 71, "stone", 2), (5, 72, "stone", 2),                        # the chipped corner stone
         (11, 70, "thatch", 5), (12, 70, "timber", 4), (11, 71, "timber", 4), (10, 71, "thatch", 5),
         (12, 72, "thatch", 5),                                           # lichen
         (19, 96, "stone", 3), (20, 96, "stone", 3), (25, 96, "stone", 3), (26, 96, "stone", 3),
         (20, 97, "stone", 2), (21, 97, "stone", 3), (22, 97, "stone", 3), (23, 97, "stone", 3),
         (24, 97, "stone", 4), (34, 96, "stone", 2))                      # the worn step
MOSS = ((58, 44, 2), (58, 45, 2), (58, 46, 3), (58, 47, 2), (59, 46, 2), (59, 47, 2),   # a dark lap
        (3, 94, 2), (4, 93, 3), (4, 92, 2), (7, 94, 2))                   # the wall's foot

# ================================================================= winter
# rows of bare roof over the verge's underside, from the ridge out, stepping at the new courses
SNOW_L = (5, 5, 5, 5, 5, 4, 4, 5, 6, 6, 5, 4, 4, 5, 5, 4, 5, 6, 6, 5, 5, 4, 4, 5, 5, 4, 4, 4, 3, 3, 3)
SNOW_R = (5, 5, 5, 4, 4, 4, 4, 5, 6, 6, 5, 5, 4, 4, 4, 4, 5, 6, 6, 5, 4, 4, 5, 5, 5, 4, 4, 4, 3, 3, 3)
DIPS = ((24, 11, 5), (19, 13, 4), (15, 9, 5), (10, 12, 4), (5, 9, 3))     # x, first row over the verge, rows


def main():
    s0, w0 = rv.load(""), rv.load("-winter")
    edge = sp.edges(s0)
    s1 = s0.copy()
    wall(s1)
    roof(s1, edge)
    for x, y, r, s in MARKS:
        s1[y, x] = c(r, s)
    w1 = np.where(w0 == s0, s1, w0)
    sp.SNOW_L, sp.SNOW_R, sp.DIPS = SNOW_L, SNOW_R, DIPS
    sp.snow(w1, s1, w0, edge)
    for x, y, s in MOSS:
        s1[y, x] = c("leaf", s)
    for sfx, base in (("", s1), ("-winter", w1)):
        t1 = base.copy()
        lh.hood(t1, bool(sfx))
        rv.hood_shade(t1, base)
        t2 = t1.copy()
        sp.tier2(t2, rv.load("-t1" + sfx), rv.load("-t2" + sfx))
        for parts, pic in ((rf.PARTS1, t1), (rf.PARTS2, t2)):
            free = np.ones((H, W), bool)
            for bx0, by0, bx1, by1 in parts:
                free[by0:by1 + 1, bx0:bx1 + 1] = False
            assert (pic[free] == base[free]).all(), "a part paints outside its box"
            assert ((pic > 0) == (s0 > 0)).all(), "the silhouette changed"
        for tier, pic in (("", base), ("-t1", t1), ("-t2", t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-stone{tier}{sfx}.png"))
    print("wrote the six cabin-stone pictures (F5f)")


if __name__ == "__main__":
    main()

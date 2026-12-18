#!/usr/bin/env python3
"""cabin-plank-review-fix: the F5j review fixes on the plank guest cabin (note 137, ruling 9).

Reads the six F5i pictures at commit 16c10f33 with `git show` (so a rerun never applies the fixes
twice; no file in build/ is needed), fixes the base once, carries it to every tier and to winter,
and writes objects/cabin-plank.png, -t1, -t2 and their -winter siblings. The helpers, the snow, the
hood's shade and the loft parts come from cabin-plank-shape-pass.py, loaded without running it.
Size 64 by 100, anchor (32, 99), footprint, silhouette, door, step, window, bargeboard, chimney
place, hood, parts and palette unchanged.

  1. Turf tone: the lit slope was the ground's own green. Its body is a step deeper, with straw
     tipped clumps that catch the sun (CLUMPS, STRAW); the shaded slope is a step under it.
  2. Sod edge: one even cut layer on the boards: two rows of earth with listed cuts between the
     sods (CUTS), a shaded underside and a lit lip of grass, a few blades over it (BLADES).
  3. Lower wall: five unequal boards right of the door with dark joints and their own tones, one
     butt joint, and knots that sit in their grain (UPRIGHT, BUTT, MARKS).
  4. Chimney and plinth: their own stones (CHIMNEY, PLINTH_L, PLINTH_R).
  Winter takes every summer change where the F5i winter matched its summer; the snow's edge is
  redrawn over the new sod (SNOW).

Frozen since the F5k hand draw round (cabin-plank-hand.py), which loads its helpers; the PNGs are
the source, and a run here would write the F5j pictures over them.
Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/cabin-plank-review-fix.py
"""
import importlib.util
import io
import os
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("sp", os.path.join(HERE, "cabin-plank-shape-pass.py"))
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)
lh, rf, px, c, ramp, rake = sp.lh, sp.rf, sp.px, sp.c, sp.ramp, sp.rake
W, H, PLINTH, CX1 = sp.W, sp.H, sp.PLINTH, sp.CX1
REV = "16c10f33"                                    # the F5i pictures


def load(sfx):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/cabin-plank{sfx}.png"],
                         cwd=HERE, check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


# ================================================================= 1 and 2: the turf
# rows back from the verge's underside: 0 to 3 oak, 4 a dark line, 5 and 6 earth, 7 the grass's
# shaded underside, 8 its lit lip, then the slope
CUTS = (5, 11, 19, 25, 38, 44, 53, 59)              # columns where one sod ends and the next starts
PALE = (2, 3, 14, 15, 16, 22, 29, 30, 31, 41, 48, 49)     # a paler crumb in the earth's upper row
BLADES = (8, 9, 21, 28, 35, 47, 56)                 # columns where grass hangs a row lower
LIP_DULL = (4, 10, 11, 18, 24, 25, 33)              # columns where the lit lip is worn
# clumps that catch the sun: (x, y, rows); digits leaf steps, s straw
CLUMPS = (
    (25, 11, ("...s55..",
              ".5545s54",
              "55444445",
              "44s4444.",
              ".4.22.4.")),
    (19, 18, ("....5s5...",
              "..55545s5.",
              ".5s4445544",
              "5444444s44",
              ".44.4444.4",
              "..2..22...")),
    (7, 27, ("....s55.",
             "..5554s5",
             ".5s44444",
             "54444s44",
             ".44.444.",
             "..2..2..")),
    (26, 19, ("..s5..",
              ".55s45",
              "544444",
              ".4.44.",
              "..2...")),
    (15, 28, ("..5s.",
              ".5544",
              "54s44",
              ".4.4.")),
    (3, 37, ("..5s.",
             ".5s44",
             "54444",
             ".4.4.")),
    (37, 16, ("..44..",
              ".44343",
              "433333",
              ".3.33.")),
    (55, 35, (".33..",
              "33433",
              ".3.33")),
)
STRAW = ((14, 24), (13, 25), (24, 16), (23, 17), (33, 18), (34, 17), (6, 34), (7, 33), (21, 25), (22, 24),
         (12, 32), (13, 31))
FLOWERS = ((14, 25, "cream", 4), (16, 24, "cream", 4), (15, 26, "cream", 3),
           (39, 21, "bloom", 1), (41, 22, "bloom", 1))
KEY = {"s": ("thatch", 5)}


def roof(a, edge, top):
    for x in range(1, W - 1):
        d, left = rf.side(x)
        for y in range(top[x], rake(x) + 1):
            b = rake(x) - y
            pebble = b < 7                           # F5i's pebbles in the earth go, the chimney stays
            if ramp(a[y, x]) == "stone" and not pebble or edge[y, x] or d > 29 and b > 3:
                continue
            if b < 4:
                v = ("siding", (sp.VERGE_L if left else sp.VERGE_R)[b])
            elif b == 4:
                v = ("soil", 0)
            elif b < 7:
                v = ("soil", 1 if x in CUTS else 3 if left else 2)
                if b == 6 and x in PALE:
                    v = ("soil", 4)
                if b == 6 and x in BLADES:
                    v = ("leaf", 3 if left else 2)
            elif b == 7:
                v = ("leaf", 2 if left else 1)
            elif b == 8:
                v = ("leaf", (4 if x in LIP_DULL else 5) if left else 3)
            else:
                lit = sp.MID[min(19, b - 4)]
                v = ("leaf", 3 if lit[0] <= x <= lit[1] else 2)
            a[y, x] = c(*v)
    turf = lambda x, y: ramp(a[y, x]) == "leaf" and not edge[y, x] and rake(x) - y > 8
    for x0, y0, rows in CLUMPS:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and turf(x0 + dx, y0 + dy):
                    a[y0 + dy, x0 + dx] = c(*KEY.get(ch, ("leaf", ch)))
    for x, y in STRAW:
        if turf(x, y):
            a[y, x] = c(*KEY["s"])
    for x, y, r, s in FLOWERS:
        a[y, x] = c(r, s)
    for x, n in ((CX1 + 1, 9), (CX1 + 2, 5)):        # the chimney's shadow
        for y in range(top[x] + 1, top[x] + 1 + n):
            a[y, x] = c("leaf", 1)


# ================================================================= 3: the lower wall
UPRIGHT = ((6, 8, 5), (10, 14, 4), (33, 36, 5), (38, 43, 4), (45, 47, 5), (49, 53, 4), (55, 57, 4))
BUTT = ((38, 43, 65),)                              # a board pieced from two: columns and row
# knots in their grain, and thin wash: (x, y, ramp, step)
MARKS = ((12, 73, "siding", 5), (12, 74, "siding", 4), (12, 75, "siding", 5), (12, 72, "limewash", 3),
         (12, 76, "limewash", 3), (12, 77, "limewash", 3),
         (51, 63, "siding", 5), (51, 64, "siding", 4), (51, 62, "limewash", 3), (51, 65, "limewash", 3),
         (51, 66, "limewash", 3),
         (34, 74, "limewash", 4), (34, 75, "limewash", 4), (34, 76, "limewash", 4), (34, 77, "limewash", 4))
GABLE_MARKS = tuple(m for m in sp.MARKS if m[1] < sp.TIE)
WORN = {6: 3, 7: 2, 8: 2, 10: 1, 11: 1, 14: 2, 33: 1, 34: 2, 35: 3, 36: 2, 38: 1, 55: 1, 56: 3, 57: 4}


def walls(a):
    sp.UPRIGHT, sp.WORN, sp.MARKS, sp.TURN = UPRIGHT, WORN, GABLE_MARKS, 55
    sp.walls(a)
    for x0, x1, y in BUTT:
        for x in range(x0, x1 + 1):
            a[y, x] = c("siding", 3)
            a[y + 1, x] = c("limewash", 5)
    for x, y, r, s in MARKS:
        a[y, x] = c(r, s)


# ================================================================= 4: the stones
CHIMNEY = ("34431332", "33331322", "33321322", "33321221", "12211111", "11113442", "34413332",
           "33313322", "33213221", "32211111", "11111342", "34443132", "33333122", "33333121",
           "13332211", "11221111", "11111332", "33431322", "33321322", "22211322", "11111221",
           "13443111", "13333132", "12332122", "11221122", "34411111", "33313432", "33213322",
           "22113221", "11111111", "33443132", "33332122", "12221111", "11134432", "34313322",
           "33213222")
PLINTH_L = ("3444431334431", "3333331333332", "3333321333322", "2333221222221", "1222111111111",
            "1111134431343", "2221222221222")
PLINTH_R = ("34431344444131333443113344312", "33331333333213323333213333321",
            "33321333333213323333213333221", "22211233332113322222112332211",
            "11111122221113321111111111111", "33443111111113321344431334331",
            "22222132233212211222221222221")


# ================================================================= winter
# the snow's lower edge, rows back from the verge, x 1 to 62: 7 lies on the sod, under it the snow
# hangs over the earth, above it a little dull turf shows
SNOW = (5, 5, 5, 6, 7, 7, 7, 8, 9, 9, 8, 7, 7, 7, 7, 6, 6, 5, 5, 6, 7, 7, 7, 7, 8, 8, 7, 7, 6, 6, 6,
        6, 6, 7, 7, 7, 7, 6, 5, 5, 6, 7, 7, 7, 7, 7, 8, 9, 9, 8, 7, 7, 7, 6, 6, 7, 7, 7, 6, 5, 5, 5)


def main():
    s0, w0 = load(""), load("-winter")
    assert len(SNOW) == 62 and all(len(r) == 29 for r in PLINTH_R) and all(len(r) == 13 for r in PLINTH_L)
    edge, top = sp.edges(s0), sp.tops(s0)
    s1 = s0.copy()
    walls(s1)
    lh.stones(s1, 46, 3, CHIMNEY)
    lh.stones(s1, 2, PLINTH, PLINTH_L)
    lh.stones(s1, 33, PLINTH, PLINTH_R)
    roof(s1, edge, top)
    w1 = np.where(w0 == s0, s1, w0)
    sp.SNOW = SNOW
    sp.snow(w1, s1, edge, top)
    for sfx, base in (("", s1), ("-winter", w1)):
        t1 = base.copy()
        lh.hood(t1, bool(sfx))
        sp.hood_shade(t1, base)
        t2 = t1.copy()
        sp.tier2(t2, load("-t1" + sfx), load("-t2" + sfx))
        for parts, pic in ((rf.PARTS1, t1), (rf.PARTS2, t2)):
            free = np.ones((H, W), bool)
            for bx0, by0, bx1, by1 in parts:
                free[by0:by1 + 1, bx0:bx1 + 1] = False
            assert (pic[free] == base[free]).all(), "a part paints outside its box"
            assert ((pic > 0) == (s0 > 0)).all(), "the silhouette changed"
        for tier, pic in (("", base), ("-t1", t1), ("-t2", t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-plank{tier}{sfx}.png"))
    print("wrote the six cabin-plank pictures (F5j)")


if __name__ == "__main__":
    main()

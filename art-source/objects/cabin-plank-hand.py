#!/usr/bin/env python3
"""cabin-plank-hand: the F5k hand draw round on the plank guest cabin (note 137, ruling 9).

Reads the six F5j pictures at commit b2725e54 with `git show` (so a rerun never applies the round
twice; no file in build/ is needed), edits the base once, carries it to every tier and to winter,
and writes objects/cabin-plank.png, -t1, -t2 and their -winter siblings. The boards, the sod, the
snow, the hood and the loft parts come from the earlier scripts, loaded without running them.
Size 64 by 100, anchor (32, 99), footprint, door, window, bargeboard, chimney place, hood, parts
and palette unchanged; the silhouette gains only the seed head's pixels (SEED).

  1. Turf: the speckled straw is gathered into drawn clumps of unequal size, each with a lit top
     and a shade under it, calm green between; two quiet clumps on the shaded slope (CLUMPS).
  2. Frame: the corner posts, tie beam and sill beam are darker oak, lit on the left or upper edge
     (POST_L, POST_R, BEAM).
  3. Boards: no butt joint over the window; a replaced lower board left of the door (BUTT, NEW).
  4. Flowers: three small heads, the single bright pixels gone (FLOWERS).
  5. Hand marks: the replaced board and its nails, a nail row over the window, a drip of limewash under
     the sill, a seed head against the sky, the worn step, moss at the plinth's foot (summer only).

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/cabin-plank-hand.py
"""
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("rv", os.path.join(HERE, "cabin-plank-review-fix.py"))
rv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rv)
sp, lh, rf, px, c = rv.sp, rv.lh, rv.rf, rv.px, rv.c
W, H = rv.W, rv.H
rv.REV = "b2725e54"                                 # the F5j pictures

# ================================================================= 1 and 4: the turf
# clumps: (x, y, rows); digits leaf steps, s straw. The lit slope's body is step 3, the shaded one's 2
CLUMPS = (
    (23, 11, ("...55s5....",                        # the crown, the largest
              ".555ss5544.",
              "55444444444",
              "44444444443",
              ".4424444243",
              "..22.222.2.")),
    (18, 19, (".555..",
              "554444",
              "444444",
              ".22.22")),
    (7, 27, ("...5555..",
             ".55ss5444",
             "554444444",
             "444444443",
             ".4424444.",
             "..22.222.")),
    (3, 37, ("..55.",
             ".5444",
             "44444",
             ".222.")),
    (36, 16, ("..44..",
              ".44443",
              "444433",
              ".22.22")),
    (54, 32, (".333...",                            # the shaded slope
              "344333.",
              "3333333",
              "3333333",
              ".11.111")),
    (56, 40, ("..333",
              ".3433",
              "33333",
              ".11.1")),
)
FLOWERS = ((20, 25, "cream", 4), (21, 25, "cream", 4), (20, 26, "cream", 3), (21, 26, "cream", 4),
           (17, 28, "cream", 4), (18, 28, "cream", 3),
           (39, 22, "bloom", 1), (40, 22, "bloom", 1))
SEED = ((20, 15, "thatch", 3), (20, 14, "thatch", 3), (20, 13, "thatch", 4), (20, 12, "thatch", 5),
        (19, 12, "thatch", 4), (19, 11, "thatch", 5))

# ================================================================= 2: the oak frame
# siding steps across each post from its left edge, and down each beam from its top
POST_L, POST_R, BEAM = (5, 3, 1), (4, 2, 1), (4, 2, 1)
POST_TOP, POST_END = 58, 87                         # the first two rows lie in the eave's shade
TIE_ROW, SILL_ROW = 55, 85
PEGS = ((4, 86), (59, 86), (9, 56), (54, 56))


def frame(a):
    for y in range(POST_TOP, POST_END + 1):
        dark = 1 if y < POST_TOP + 2 else 0
        for x0, steps in ((3, POST_L), (58, POST_R)):
            for i, s in enumerate(steps):
                a[y, x0 + i] = c("siding", max(1, s - dark))
    for row in (TIE_ROW, SILL_ROW):
        for i, s in enumerate(BEAM):
            for x in range(sp.WL, sp.WR + 1):
                if not sp.kept(x, row + i):
                    a[row + i, x] = c("siding", s - 1 if x > 45 and s > 1 else s)
    for x, y in PEGS:
        a[y, x] = c("siding", 0)


# ================================================================= 3 and 5: the boards, the marks
UPRIGHT = ((6, 8, 4), (10, 14, 5), (33, 36, 5), (38, 43, 4), (45, 47, 5), (49, 53, 4), (55, 57, 4))
BUTT = ((10, 14, 69),)
NEW = (10, 14, 70, 84)                              # the replaced board, its limewash thinner
KNOT = tuple(m for m in rv.MARKS if m[0] not in (12, 51))     # the knots by the door and the window go
MARKS = ((11, 72, "siding", 2), (13, 72, "siding", 2),                       # its two nails
         (11, 79, "siding", 5), (11, 80, "siding", 5), (11, 81, "siding", 5), (11, 82, "siding", 5),
         (13, 76, "siding", 5), (13, 77, "siding", 5), (13, 78, "siding", 5),       # bare oak
         (12, 84, "siding", 5), (13, 84, "siding", 5),
         (40, 62, "siding", 3), (42, 62, "siding", 3), (46, 62, "siding", 3), (50, 62, "siding", 3),
         (52, 62, "siding", 3),                                                     # the nail row
         (41, 84, "limewash", 6), (41, 85, "limewash", 5), (42, 84, "limewash", 6),  # the drip
         (20, 96, "stone", 3), (21, 96, "stone", 2), (22, 96, "stone", 2), (23, 96, "stone", 2),
         (24, 96, "stone", 2), (25, 96, "stone", 3),                                # the worn step
         (22, 97, "stone", 3), (23, 97, "stone", 4), (24, 97, "stone", 4))
MOSS = ((36, 94, 2), (37, 93, 3), (39, 94, 2), (53, 94, 2), (54, 94, 3), (54, 93, 2), (9, 94, 2))


def walls(a):
    rv.UPRIGHT, rv.BUTT, rv.MARKS = UPRIGHT, BUTT, KNOT
    rv.walls(a)
    x0, x1, y0, y1 = NEW
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            a[y, x] = c("limewash", 5 if y == y0 else 4)
    frame(a)
    for x, y, r, s in MARKS:
        a[y, x] = c(r, s)


def main():
    s0, w0 = rv.load(""), rv.load("-winter")
    edge, top = sp.edges(s0), sp.tops(s0)
    rv.CLUMPS, rv.STRAW, rv.FLOWERS = CLUMPS, (), FLOWERS
    s1 = s0.copy()
    walls(s1)
    rv.roof(s1, edge, top)
    for x, y, r, s in SEED:
        s1[y, x] = c(r, s)
    shape = s0 > 0
    for x, y, _, _ in SEED:
        shape[y, x] = True
    w1 = np.where(w0 == s0, s1, w0)
    sp.SNOW = rv.SNOW
    sp.snow(w1, s1, edge, top)
    for x, y, s in MOSS:
        s1[y, x] = c("leaf", s)
    for sfx, base in (("", s1), ("-winter", w1)):
        t1 = base.copy()
        lh.hood(t1, bool(sfx))
        sp.hood_shade(t1, base)
        t2 = t1.copy()
        sp.tier2(t2, rv.load("-t1" + sfx), rv.load("-t2" + sfx))
        for parts, pic in ((rf.PARTS1, t1), (rf.PARTS2, t2)):
            free = np.ones((H, W), bool)
            for bx0, by0, bx1, by1 in parts:
                free[by0:by1 + 1, bx0:bx1 + 1] = False
            assert (pic[free] == base[free]).all(), "a part paints outside its box"
            assert ((pic > 0) == shape).all(), "the silhouette changed beyond the seed head"
        for tier, pic in (("", base), ("-t1", t1), ("-t2", t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-plank{tier}{sfx}.png"))
    print("wrote the six cabin-plank pictures (F5k)")


if __name__ == "__main__":
    main()

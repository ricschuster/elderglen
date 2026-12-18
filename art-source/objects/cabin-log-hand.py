#!/usr/bin/env python3
"""cabin-log-hand: the F5h hand draw round on the log guest cabin (note 137, rulings 1 and 9).

Reads the six F5r pictures at commit d62992da with `git show` (so a rerun never applies the round
twice; no file in build/ is needed), edits the base once, carries it to every tier and writes
objects/cabin-log.png, -t1, -t2 and their -winter siblings. The roof's shape, the thatch raster,
the part boxes and the loft window come from cabin-log-review-fix.py, loaded without running it.
Size 64 by 100, anchor (32, 99), footprint, door, window, chimney place and palette unchanged.

  1. Porch hood: grey and brown blocks read as masonry. A small lean-to roof, narrow at the wall
     and wide at the eave, in the silo cap's warm brown oak: two courses with uneven butts and a
     thin shade under each, a lit top edge, a clear eave (HOOD_ROWS). The snow follows the slope.
  2. Chimney: fewer, larger stones of their own shapes, the right side in shade (CHIMNEY).
  3. Plinth: rounder hand set stones in two courses, no lit dashes (PLINTH_L, PLINTH_R).
  4. Left thatch slope: two broad swells and a few straws in unequal groups (LIT_L, STRAWS_L).
  5. Marks: moss at a log end and the plinth's foot, a worn step, straw wisps under the verge,
     the bargeboard's carving a touch clearer.
  Winter takes every summer change where the F5r winter matched its summer (new moss is summer
  only, as on the stable).

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/cabin-log-hand.py
"""
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("rf", os.path.join(HERE, "cabin-log-review-fix.py"))
rf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rf)
px, c, ramp, rake, shade = rf.px, rf.c, rf.ramp, rf.rake, rf.shade

rf.REV = "d62992da"                                  # the F5r pictures
W, H, GC = rf.W, rf.H, rf.GC

# ================================================================= 2 and 3: the stones
CHIMNEY = ("34443132",                               # x 46 to 53, rows 3 to 38; 1 is the joint
           "33333122",
           "33332122",
           "12221111",
           "11111332",
           "33134332",
           "33133322",
           "32133322",
           "21113221",
           "11111111",
           "34433312",
           "33333212",
           "13322111",
           "11111132",
           "33431332",
           "33331322",
           "33321322",
           "12211121",
           "11111111",
           "33443322",
           "33333222",
           "13322211",
           "11111111",
           "34313332",
           "33313322",
           "33213322",
           "12111221",
           "11111111",
           "33344332",
           "33333322",
           "33332221",
           "11122111",
           "33313322",
           "33113322",
           "33113222",
           "11111111")
PLINTH_L = ("3443313344331",                         # x 2 to 14, rows 88 to 94
            "3333331333333",
            "3333321333332",
            "2332213233221",
            "1111334111133",
            "3331333321333",
            "2221233221232")
PLINTH_R = ("13444331334443313344331333221",         # x 33 to 61, rows 88 to 94
            "33333332333333213333332133322",
            "33333321333333213333322132222",
            "23332213233332212333221122221",
            "11111333411113334311113321111",
            "33321333332133333332133322132",
            "22221233321123333221122221122")


def stones(a, x0, y0, rows):
    """Redraw stone faces only: outline, thatch and moss stay."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            v = a[y0 + dy, x0 + dx]
            if ramp(v) == "stone" and px.STEP_OF[v] > 0:
                a[y0 + dy, x0 + dx] = c("stone", ch)


# ================================================================= 4: the left slope
rf.LIT_L = (11, 13, 14, 13, 12, 12, 15, 19, 20, 18, 14, 13, 16, 19, 20, 18)
rf.MID_L = (25, 27, 28, 28, 26, 24, 24, 25, 28, 30, 30, 29, 28, 30, 31, 31)
rf.STRAWS_L = ((9, 4, 9, 4), (12, 5, 3, 4), (22, 10, 7, 5), (19, 2, 3, 5), (11, 12, 3, 6),
               (8, 9, 4, 4))

# ================================================================= 5: the marks
WISPS = ((12, 1, 2, 4), (13, 1, 1, 3), (41, 1, 2, 3), (55, 1, 2, 3))    # x, rows under, n, tone
MOSS = ((3, 86, 2), (4, 86, 3), (4, 87, 2), (5, 87, 2),                # the low left log end
        (5, 94, 2), (43, 94, 2), (44, 94, 3), (45, 94, 2), (44, 93, 2))
WORN = ((96, 19, 27, 3), (97, 21, 25, 4), (96, 13, 13, 3), (98, 24, 24, 2))    # row, x0, x1, tone


def marks(a):
    for x in range(9, 55):                           # carved lobes: a lit belly, a cut between
        if abs(x - GC + 0.5) < 5:
            continue
        m = (x if x < GC else 63 - x) % 4
        y = rake(x)
        if m in (0, 1) and ramp(a[y + 4, x]) == "siding":
            a[y + 4, x] = c("siding", 4 if x < GC else 3)
        elif m == 3 and ramp(a[y + 3, x]) == "siding":
            a[y + 3, x] = c("siding", 1)
    for x, dy, n, s in WISPS:
        for k in range(n):
            a[rake(x) + dy + k, x] = c("thatch", s)
    for y, x0, x1, s in WORN:
        a[y, x0:x1 + 1] = c("stone", s)


# ================================================================= 1: the porch hood
HOOD_X, HOOD_Y = 10, 53
# o outline, digits bark oak, r the rail under the eave
HOOD_ROWS = (".....oooooooooooooooooo.....",
             "....o666666665555554444o....",
             "....o444444444444444433o....",
             "...o44434444443444444333o...",
             "...o55411555541155411443o...",
             "..o1113311111331113311111o..",
             ".o344444444444444444444333o.",
             ".o444443444444344444444333o.",
             "o44444434444443444434444333o",
             "o55541155555411554115541443o",
             ".orrrrrrrrrrrrrrrrrrrrrrrro.")
# the snow's lower edge, rows under the hood's top row, x 10 to 37
HOOD_SNOW = (8, 8, 8, 7, 7, 6, 6, 6, 7, 7, 8, 8, 8, 7, 6, 6, 5, 5, 6, 7, 7, 7, 6, 6, 6, 7, 7, 7)


def hood(img, winter):
    """Tier 1: a lean-to roof of brown oak shingles on two braced posts. It only paints itself and
    darkens what is under and right of it, so it stands on any cabin's wall."""
    x0, y0, x1, y1 = rf.HOOD
    for y in range(y1 + 1, y1 + 6):                  # the deep shadow, slipping right
        for x in range(x0 + 2 + (y - y1) // 2, x1 + 4):
            shade(img, y, x, 3 if y < y1 + 4 else 1, 0 if y < y1 + 3 else 1)
    for dy, row in enumerate(HOOD_ROWS):             # its thin shadow on the wall to the right
        if dy > 2:
            shade(img, y0 + dy, x0 + len(row.rstrip(".")), 1, 1)
    for px0 in rf.POSTS:
        for y in range(y1 + 1, 97):
            for k, s in enumerate((0, 6, 3, 0)):
                img[y, px0 - 1 + k] = c("siding", max(0, s - (2 if y < y1 + 3 else 0)))
    for k in range(4):                               # knee braces
        img[y1 + 1 + k, 19 - k] = c("siding", 4)
        img[y1 + 1 + k, 28 + k] = c("siding", 3)
    key = {str(k): ("bark", k) for k in range(7)} | {"o": ("bark", 0), "r": ("siding", 1)}
    rf.glyph(img, HOOD_X, HOOD_Y, HOOD_ROWS, key)
    if winter:
        for k, n in enumerate(HOOD_SNOW):
            for dy in range(n + 1):
                if HOOD_ROWS[dy][k] in ".o" and dy:
                    continue
                if HOOD_ROWS[dy][k] != ".":
                    s = 1 if dy == n else 4 if k > 21 else 7
                    img[HOOD_Y + dy, HOOD_X + k] = c("lawn", s)


def main():
    s0, w0 = rf.load(""), rf.load("-winter")
    s1 = s0.copy()
    rf.thatch(s1)
    stones(s1, 46, 3, CHIMNEY)
    stones(s1, 2, 88, PLINTH_L)
    stones(s1, 33, 88, PLINTH_R)
    marks(s1)
    rf.round_ridge(s1)
    w1 = np.where(w0 == s0, s1, w0)
    for x, y, s in MOSS:
        s1[y, x] = c("leaf", s)
    for sfx, base in (("", s1), ("-winter", w1)):
        t1 = base.copy()
        hood(t1, bool(sfx))
        for y in range(54, 69):                      # lime in the hood's shade as wood: no violet
            for x in range(10, 41):
                v = t1[y, x]
                if v != base[y, x] and ramp(v) == "limewash" and px.STEP_OF[v] < 3:
                    t1[y, x] = c("siding", 1)
        t2 = t1.copy()
        rf.tier2(t2, rf.load("-t1" + sfx), rf.load("-t2" + sfx))
        for parts, pic in ((rf.PARTS1, t1), (rf.PARTS2, t2)):
            free = np.ones((H, W), bool)
            for bx0, by0, bx1, by1 in parts:
                free[by0:by1 + 1, bx0:bx1 + 1] = False
            assert (pic[free] == base[free]).all(), "a part paints outside its box"
            assert ((pic > 0) == (base > 0)).all(), "a part changes the silhouette"
        for tier, pic in (("", base), ("-t1", t1), ("-t2", t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-log{tier}{sfx}.png"))
    print("wrote the six cabin-log pictures (F5h)")


if __name__ == "__main__":
    main()

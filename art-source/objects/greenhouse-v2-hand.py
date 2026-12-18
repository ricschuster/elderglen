#!/usr/bin/env python3
"""greenhouse-v2-hand: the F4h hand draw round on the greenhouse (note 137, rulings 3 and 8).

Reads the four F4r pictures at commit e53dfe68 with `git show` (so a rerun never applies the round
twice; no file in build/ is needed) and writes objects/greenhouse-v2.png, -winter, -ruin and
-ruin-winter. The floor mask, the stones and flags and the frame constants come from
greenhouse-v2-review-fix.py, loaded without running it. Size 96 by 112, anchor (48, 111),
footprint, door bay, door and step rows, frame, fanlight and palette unchanged.

  1. Ruin, winter floor: the scale-like drifts are one calm snow field with three broad drifts of
     their own shapes that run on behind the posts (SNOW), the wall's shadow with a soft edge,
     the stones under their caps, one thin place by the wall.
  2. Vines: leaf clumps of their own shapes, lit top left and dark bottom right (CLUMPS, VINES),
     over the bare stems of the winter picture; the stems show between them. Winter keeps its
     bare stems and few dead leaves.
  3. Repaired front: the bean canes are two leafy climbers on canes with a few red flowers, the
     ferns fountains of arching fronds, the seed trays a few seedlings (PLANTS).
  4. Repaired winter roof: the snow's lip by hand, gone, deeper or over the bar in places (LIPS),
     four places where the snow has slid off a purlin and the glass shows (SLIDES).
  5. Repaired gable: a few soft slanting reflections of uneven length (GABLE).
  6. Ruin, summer floor: the dry and damp patches in shapes of their own (PATCHES).
  7. Moss and chips on the base, a little wear and rust on the iron.
  Winter takes every summer change where the F4r winter matched its summer (the moss is summer
  only, as on the stable).

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/greenhouse-v2-hand.py
"""
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("rf", os.path.join(HERE, "greenhouse-v2-review-fix.py"))
rf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rf)
px, c, ramp, step, stamp, ye = rf.px, rf.c, rf.ramp, rf.step, rf.stamp, rf.ye

rf.REV = "e53dfe68"          # the F4r pictures
W, H = rf.W, rf.H
FLOOR0, BASE0, DOOR1, TRANS, RAIL = rf.FLOOR0, rf.BASE0, rf.DOOR1, rf.TRANS, rf.RAIL
FRAME_X = rf.POST_X | {8, 24, 56, 72, 87}

# ================================================================= 3: the plants behind the glass
# L lit, M mid, D dark, t cane, r flower, "." the dim inside (kept above the rail, crop 0 below)
BEAN_L = [(2, 79, ["  t  t",
                   " LL  t",
                   "LLMDt ",
                   "LMMD t",
                   "rMDLLt",
                   " tLLMM",
                   " tLMMD"]),
          (2, 87, ["LLtMMD",
                   "LMMDr ",
                   "MMDtLL",
                   " DtLLM",
                   "LLMLMD",
                   "MMDMDD"])]
BEAN_R = [(88, 79, [" t t  ",
                    " tLL  ",
                    " LLMM ",
                    "LLMMDr",
                    "LMMD t",
                    " MDtLL",
                    " t LMM"]),
          (88, 87, ["LL MMD",
                    "LMMrD ",
                    "MMDDt ",
                    "rDtLL ",
                    " tLLMM",
                    " tMMDD"]),
          (85, 81, [" t", "tL", "LM", "rM", "MD"]),
          (84, 87, ["  L", " LM", "LMM", "MMD", " MD", " DD"])]
FERNS = [(9, 87, [" LL   ", "LMMLL ", "M MMML", "  LMDM", " LMMD ", "  MD  "]),
         (49, 87, ["  L LL ", " LMLMML", "LMDMM M", "M LMMD ", " LMMMD ", "  DMD  "]),
         (73, 87, ["   LL ", " LLMML", "LMMD M", "M LMD ", "  MMD ", "  MD  "])]
TRAYS = [(26, 91, [" L    ", "LM  LM"]), (58, 91, ["    L ", "LM LMD"]), (82, 92, ["LM"])]


def plants(a, s0):
    key = {"L": c("crop", 3), "M": c("crop", 2), "D": c("crop", 1), "t": c("timber", 1),
           "r": c("fruit", 3)}
    clear = [(2, 8, 80, 85), (85, 94, 80, 85), (2, 8, 87, 92), (84, 94, 87, 92), (9, 15, 87, 92),
             (49, 56, 87, 92), (73, 79, 87, 92), (25, 31, 91, 92), (57, 63, 91, 92),
             (81, 84, 92, 92)]
    inside = np.zeros((H, W), bool)
    for x0, x1, y0, y1 in clear:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1):
                if ramp(a[y, x]) != "silver" and ramp(a[y, x]) != "soil":
                    inside[y, x] = True
                    a[y, x] = c("sage", 1) if y < RAIL else c("crop", 0 if y > 88 else 1)
    glass = np.array([[ramp(v) not in ("silver", None) for v in row] for row in s0])
    for x, y, art in BEAN_L + BEAN_R + FERNS + TRAYS:
        stamp(a, x, y, art, key, glass)
    for x in range(2, 94):                     # the trays' rim: one lit edge, no dots
        if ramp(a[93, x]) == "crop" and any(ramp(a[94, x + d]) == "soil" for d in (-1, 0, 1)):
            a[93, x] = c("soil", 3)


# ================================================================= 5: the gable's glass
# (x, y, width) runs up a slant, glass 2; a tip of glass 3 on two of them
GABLE = [(34, 57, 4), (35, 56, 5), (36, 55, 5), (37, 54, 5), (38, 53, 5), (40, 52, 4), (41, 51, 4),
         (42, 50, 3), (44, 49, 2),
         (51, 55, 2), (52, 54, 3), (53, 53, 3), (54, 52, 3), (56, 51, 2), (57, 50, 2),
         (23, 57, 3), (24, 56, 3), (26, 55, 2), (27, 54, 2),
         (68, 57, 2), (69, 56, 2), (70, 55, 2)]
GABLE_TIPS = [(43, 50), (42, 51), (70, 55)]


def gable(a):
    for x0, y, n in GABLE:
        for x in range(x0, x0 + n):
            if ramp(a[y, x]) == "glass" and step(a[y, x]) == 1:
                a[y, x] = c("glass", 2)
    for x, y in GABLE_TIPS:
        if ramp(a[y, x]) == "glass":
            a[y, x] = c("glass", 3)


# ================================================================= 4: the winter roof
# the lip lies on the row above each bar, v rows behind the front barge (9, 17, 25).
# (v, x, n, kind): "-" no lip, "+" a deeper lip, "o" snow over the bar itself
LIPS = [(25, 18, 5, "-"), (25, 26, 4, "+"), (25, 36, 6, "o"), (25, 43, 3, "-"), (25, 3, 4, "+"),
        (17, 4, 3, "-"), (17, 10, 5, "o"), (17, 20, 6, "+"), (17, 33, 4, "-"), (17, 40, 5, "+"),
        (9, 5, 6, "+"), (9, 18, 3, "-"), (9, 33, 7, "-"), (9, 42, 3, "o"),
        (25, 51, 4, "-"), (25, 57, 5, "+"), (25, 67, 5, "o"), (25, 83, 6, "-"),
        (17, 50, 5, "+"), (17, 58, 3, "-"), (17, 82, 5, "+"), (17, 89, 3, "-"),
        (9, 52, 6, "o"), (9, 60, 3, "-"), (9, 67, 4, "-"), (9, 74, 4, "+")]
# snow gone from the glass, slid down from a purlin: (x, v of the top row, rows): g glass, s the
# snow's shaded edge. The strings lie along the bars, so a row follows the slope
SLIDES = [(19, 15, ["        gggg", "     ggggggg", "  sggggggggg", " sgggggggggg", "sggggggggggg",
                    " ssggggggggg", "   s sgggggg"]),
          (7, 23, ["    gggg", "  sggggg", " sgggggg", "  ssgggg", "     sgg"]),
          (65, 23, ["ggggg      ", "gggggggs   ", "ggggggggs  ", "gggggggggs ", "ggggggggggs",
                    "gggggggss  ", "ggggss     "]),
          (81, 14, ["ggg    ", "gggggs ", "ggggggs", "ggggs  ", "ggs    "])]


def roof_snow(w, s):
    def snow(x, y):
        return ramp(w[y, x]) == "lawn"

    for v, x0, n, kind in LIPS:
        for x in range(x0, x0 + n):
            y = ye(x) - v
            left = x < 48
            if not snow(x, y):
                continue
            if kind == "-":
                w[y, x] = c("lawn", 7 if left else 2)
            elif kind == "+" and snow(x, y - 1):
                w[y - 1, x] = c("lawn", 5 if left else 1)
                w[y, x] = c("lawn", 3 if left else 0)
            elif kind == "o":
                w[y, x] = c("lawn", 7 if left else 2)
                if ramp(w[y + 1, x]) == "silver":
                    w[y + 1, x] = c("lawn", 4 if left else 1)
    for x0, v0, art in SLIDES:
        for j, row in enumerate(art):
            for i, ch in enumerate(row):
                x, y = x0 + i, ye(x0 + i) - v0 + j
                if ch == " " or not snow(x, y):
                    continue
                w[y, x] = s[y, x] if ch == "g" else c("lawn", 3 if x < 48 else 0)


# ================================================================= 6: the ruin's summer floor
# e dry earth, d damp earth
PATCHES = [(34, 83, ["    eee     ", " eeeeeee e  ", "eeeeeeeeeee ", "  eeee eee  ", "        ee  "]),
           (67, 84, ["   eee       ", " eeeeee  ee  ", "eeeeeeeeeeee ", "  eeeeeeeeeee", "     eee ee  "]),
           (18, 92, ["      ee   ", "  eeeeeee  ", " eeeeeeeee ", "eeee eeee  ", " ee        "]),
           (77, 94, ["    ee   ", " eeeeeee ", "eeeee eee", "  ee     "]),
           (35, 106, ["  eeee  ", "eeeeeee ", "   ee   "]),
           (50, 93, ["     ddd    ", "  dddddddd  ", " dddddddddd ", "dddd dddddd ", "  dd   dd   "]),
           (9, 84, ["  ddd", "ddddd", " ddd "])]


def floor_summer():
    rf.DRY, rf.DAMP = [], []
    f = np.full((H, W), c("post", 2), np.uint8)
    for x, y, art in PATCHES:
        stamp(f, x, y, art, {"e": c("post", 3), "d": c("post", 1)})
    base = np.full((H, W), c("post", 2), np.uint8)
    g = rf.floor_summer()
    return np.where(g == base, f, g)


# ================================================================= 1: the ruin's winter floor
# runs (x, y, n, step): the field is lawn 6, the drifts' tops 7, their lee 2 and 1.
# drift A banks in the left back corner, its foot running down to the left; B is the broad one
# across the door and the 4th bay; C comes in from the right
TOP_A = [(3, 83, 24), (3, 84, 25), (3, 85, 22), (3, 86, 18), (3, 87, 14), (3, 88, 9)]
LEE_A = [(27, 84, 3, 2), (25, 85, 5, 2), (21, 86, 7, 2), (17, 87, 4, 2), (21, 87, 4, 1),
         (12, 88, 6, 2), (18, 88, 3, 1), (7, 89, 7, 2), (14, 89, 4, 1), (3, 90, 6, 2),
         (9, 90, 5, 1), (3, 91, 4, 1)]
TOP_B = [(49, 86, 12), (44, 87, 22), (40, 88, 29), (37, 89, 33), (35, 90, 34), (34, 91, 33),
         (34, 92, 29), (35, 93, 22), (38, 94, 12)]
LEE_B = [(69, 90, 2, 2), (67, 91, 4, 2), (63, 92, 6, 2), (57, 93, 8, 2), (65, 93, 3, 1),
         (50, 94, 10, 2), (60, 94, 4, 1), (40, 95, 13, 2), (53, 95, 6, 1), (36, 96, 6, 2),
         (44, 96, 8, 1), (38, 94, 2, 2)]
TOP_C = [(82, 88, 11), (78, 89, 15), (76, 90, 17), (75, 91, 18), (77, 92, 16), (82, 93, 11)]
LEE_C = [(74, 92, 3, 2), (76, 93, 6, 2), (80, 94, 8, 2), (77, 94, 3, 1), (87, 95, 6, 2),
         (83, 95, 4, 1)]
DOORWAY = [(34, 102, 4, 3), (36, 103, 5, 2), (39, 104, 6, 2), (43, 105, 4, 3)]
WALL_EDGE = [(3, 82, 9), (14, 82, 5), (33, 82, 11), (47, 82, 8), (58, 82, 13), (75, 82, 7),
             (86, 82, 6), (36, 83, 5), (61, 83, 6)]        # the shadow's soft edge, lawn 3
THIN = [(66, 82, ["  dd ded   ", "deeeeeedd  ", " wdeeedeew ", "   wwdww   "])]


def floor_winter():
    f = np.full((H, W), c("lawn", 6), np.uint8)
    for x0, y, n in TOP_A + TOP_B + TOP_C:
        f[y, x0:x0 + n] = c("lawn", 7)
    for x0, y, n, s in LEE_A + LEE_B + LEE_C + DOORWAY:
        f[y, x0:x0 + n] = c("lawn", s)
    f[80, 3:93] = c("lawn", 0)
    f[81, 3:93] = c("lawn", 1)
    for x0, y, n in WALL_EDGE:
        f[y, x0:x0 + n] = c("lawn", 3 if y > 82 else 2)
    f[98, 3:33] = f[98, 47:93] = c("lawn", 2)              # the hollow behind the front base
    for x0, n in ((6, 8), (20, 10), (52, 7), (66, 12), (84, 6)):
        f[97, x0:x0 + n] = c("lawn", 3)
    f[BASE0:DOOR1 + 1, 33] = c("lawn", 2)                  # the doorway's left cheek
    for x, y, art in THIN:
        stamp(f, x, y, art, {"e": c("post", 2), "d": c("post", 1), "w": c("lawn", 3)})
    stamp(f, 50, 87, rf.SASH, {"a": c("silver", 2), ".": c("lawn", 3)})
    key = {"T": c("lawn", 7), "s": c("lawn", 5), "f": c("stone", 3), "d": c("stone", 2),
           "h": c("lawn", 2)}
    for x, y, art in rf.ROCKS:
        stamp(f, x, y, art, key)
    return f


# ================================================================= 2: the vines
CLUMPS = {
    "A": [" LM   ", "LLMM  ", "LMMDM ", " MDDMD", "  D DD"],
    "B": [" LL  ", "LLMM ", "MLMDM", " DMDD", "  D  "],
    "C": ["LL  ", "LMMD", " MDD", "  D "],
    "E": ["LM ", "MMD", " D "],
    "F": [" LM", "LMD", " MD", " D "],
    "G": [" LM ", "LMMD", "LMD ", " MMD", " LDD", " MD ", "  D "],
    "H": ["  LL ", " LMMD", "LMMDD", "MMDD ", " D   "],
    "K": [" LL  LM  ", "LLMMLMMD ", "MMDMMDDMD", " D DD  D "],
    "N": ["  LM LL ", "LLMMMMMD", " MDDMDD ", "  D  D  "],
    "T": ["LM", "MD", "D "]}
VINES = [  # (clump, x, y): root 1 up the left post and along the beam, with its hanging runs
    ("K", 2, 62), ("N", 12, 62), ("E", 20, 62), ("B", 2, 67), ("F", 2, 73), ("A", 2, 78),
    ("C", 2, 84), ("E", 3, 91), ("F", 9, 66), ("G", 10, 70), ("F", 12, 75), ("H", 6, 76),
    ("T", 17, 66),
    # root 2 up the 5th post, along the beam and out on two loose ends
    ("N", 61, 62), ("H", 60, 67), ("C", 60, 73), ("A", 61, 77), ("E", 61, 84), ("C", 59, 88),
    ("E", 68, 63), ("F", 69, 67), ("T", 71, 71), ("B", 73, 63), ("E", 80, 63), ("C", 66, 75),
    # root 3 up the right post and along the transom
    ("K", 82, 73), ("F", 85, 77), ("C", 90, 75), ("H", 89, 80), ("F", 91, 86), ("E", 90, 92)]


def stones_row(src, x, y):
    for d in range(1, 30):
        for xx in (x - d, x + d):
            if 2 <= xx < 94 and ramp(src[y, xx]) == "stone":
                return src[y, xx]
    return 0


def under(src, floor, x, y):
    """What stands behind a vine pixel: the frame, the wall or the floor."""
    def near(dx, dy, reach):
        for k in range(1, reach):
            xx, yy = x + dx * k, y + dy * k
            if 0 <= xx < W and ramp(src[yy, xx]) != "leaf":
                return src[yy, xx]
        return 0

    if x in FRAME_X and not (x == 79 and y < TRANS):       # the 6th post is bent off its line there
        a, b = near(0, -1, 14), near(0, 1, 14)
        if ramp(a) == "silver" and ramp(b) == "silver":
            return min(a, b) if x in rf.POST_X else c("silver", 1)
    if (y == TRANS or (y == RAIL and x < 64)) and "silver" in (ramp(near(-1, 0, 5)), ramp(near(1, 0, 5))):
        return c("silver", 1)
    if y < 68:
        return 0
    return stones_row(src, x, y) if y < FLOOR0 else floor[y, x]


def vines(r, v0, floor):
    src = r.copy()
    for y in range(62, BASE0):
        for x in range(W):
            if ramp(src[y, x]) == "leaf":
                r[y, x] = under(src, floor, x, y)
    for y in range(62, BASE0):
        for x in range(2, 94):
            if ramp(v0[y, x]) == "timber":
                r[y, x] = src[y, x] if ramp(src[y, x]) == "timber" else c("timber", 1)


def leaves(r):
    key = {"L": c("leaf", 4), "M": c("leaf", 3), "D": c("leaf", 1)}
    for name, x, y in VINES:
        stamp(r, x, y, CLUMPS[name], key)


# ================================================================= 7: marks
MOSS = [(3, 108, 3), (4, 108, 2), (5, 108, 2), (2, 109, 2), (3, 109, 2), (4, 109, 1), (5, 109, 1),
        (6, 109, 1), (57, 103, 3), (58, 103, 2), (59, 103, 1), (58, 104, 1), (86, 109, 2),
        (87, 109, 1), (88, 109, 1), (87, 108, 2)]
MOSS_RUIN = [(20, 103, 3), (21, 103, 2), (22, 103, 2), (21, 104, 2), (22, 104, 1), (23, 104, 1),
             (53, 108, 3), (54, 108, 2), (55, 108, 2), (54, 109, 2), (55, 109, 1), (56, 109, 1),
             (78, 101, 3), (79, 101, 2), (80, 101, 2), (79, 102, 1), (80, 102, 1)]
CHIPS = [(12, 101, 2), (13, 101, 1), (13, 102, 1), (26, 105, 2), (27, 105, 1), (53, 105, 2),
         (69, 101, 2), (70, 101, 1), (76, 105, 1), (77, 105, 1), (9, 106, 1)]
WEAR = [(0, 70, 3), (0, 71, 3), (15, 89, 3), (15, 90, 3), (63, 79, 3), (79, 92, 3), (47, 83, 3)]
RUST = [(16, 97, 2), (63, 97, 3), (80, 96, 2), (1, 96, 2), (72, 73, 2)]


def marks(a, ruin):
    for x, y, s in CHIPS:
        if ramp(a[y, x]) == "stone":
            a[y, x] = c("stone", s)
    for x, y, s in WEAR:
        if ramp(a[y, x]) == "silver":
            a[y, x] = c("silver", s)
    if not ruin:
        for x, y, s in RUST:
            if ramp(a[y, x]) == "silver":
                a[y, x] = c("bark", s)


def moss(a, ruin):
    for x, y, s in MOSS + (MOSS_RUIN if ruin else []):
        if ramp(a[y, x]) == "stone":
            a[y, x] = c("leaf", s)


def main():
    s0, w0 = rf.load(""), rf.load("-winter")
    s1 = s0.copy()
    plants(s1, s0)
    gable(s1)
    marks(s1, False)
    w1 = np.where(w0 == s0, s1, w0)
    roof_snow(w1, s1)
    moss(s1, False)

    r0, v0 = rf.load("-ruin"), rf.load("-ruin-winter")
    r1, v1 = r0.copy(), v0.copy()
    floor = floor_summer()
    m = rf.floor_mask(r0)
    vines(r1, v0, floor)
    m &= np.array([[ramp(p) != "timber" for p in row] for row in r1])
    r1[m] = floor[m]
    marks(r1, True)
    m = rf.floor_mask(v0)
    v1[m] = floor_winter()[m]
    same = (v0 == r0) & np.array([[ramp(p) in ("stone", "silver") for p in row] for row in r0])
    iron = r0.copy()
    marks(iron, True)
    v1 = np.where(same & (iron != r0), iron, v1)
    leaves(r1)
    moss(r1, True)

    for sfx, img in (("", s1), ("-winter", w1), ("-ruin", r1), ("-ruin-winter", v1)):
        px.write_indexed(img.astype(np.uint8), os.path.join(HERE, f"{rf.STEM}{sfx}.png"))
    print("wrote", rf.STEM, "summer, winter, ruin, ruin-winter (F4h)")


if __name__ == "__main__":
    main()

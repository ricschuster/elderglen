#!/usr/bin/env python3
"""stable-review-fix: the F3tr review fixes on the stable (note 137, ruling 7), reproducible.

Reads the F3tb pictures at commit 9e055a94 with `git show` (so a rerun never applies the fixes
twice; no file in build/ is needed) and writes objects/stable.png and stable-winter.png.
Size 64 by 70, anchor (32, 69), footprint, horse tile, open bay, beam underside (row 29, 40 px
above the ground) and palette unchanged.

  1. Winter roof: the cap was thin and read as stripes (the ligger and the skirt as dashes,
     a bare thatch band, a dashed snow lip on the eave). Redrawn as one soft cap from the roll
     down over the plane, ligger and skirt covered, a soft dip where the roll meets the plane,
     the lower edge ragged by hand: in most columns the snow runs over onto the lip's top, in
     five pockets it stops short and wet thatch shows; a soft blue grey underside (lawn 4),
     shade at the right end, three small lumps with a soft shadow.
  2. Summer roof: the tufts and streaks made crumbs at 1x. The plane is repainted calm like
     the barns' thatch: a field of thatch 4 at the back and 5 toward the front eave (the step
     row per column from a hand string, so it makes no line), long lit straw runs and a few
     dark ones from hand lists, the right end a step down. The roll's face gets cut straw ends
     from hand lists, and the skirt's scallops their own widths, not a repeat of six.
  3. The hat: its 14 px brim made a red blob, the loudest thing in the picture. Redrawn the
     size of the barn's hat on its peg: a 3 px crown, a band, a 7 px brim, its shadow.
  4. The bay: the back wall's left panel stepped down (it read as a lit window), the stud
     beside it, the plinth's lit stones and the trough's water a step down, so the bay reads
     dim with the horse in it.
  5. The floor straw: bright flecks made noise at 1x; flecks calmed to one step over the floor.
  6. Two see-through pixels beside the post pads (6, 66) and (57, 66) filled with floor.
  Winter takes every summer change where the F3tb winter matched its summer.

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/stable-review-fix.py
"""
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

REV = "9e055a94"            # the F3tb pictures
I = px.INDEX_OF
W, H = 64, 70
SKIRT, LIP_T = 5, 20


def c(ramp, s):
    return I[(ramp, int(s))]


def rs(img, x, y):
    v = img[y, x]
    return (px.RAMP_OF[v], px.STEP_OF[v]) if v else (None, 0)


def inset(y):
    return 2 if y < 6 else 1 if y < 13 else 0


def load(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as fh:
        fh.write(raw)
    try:
        return px.read_indexed(fh.name).copy()
    finally:
        os.unlink(fh.name)


# ================================================================= 2: the summer roof
# the row where the back's thatch 4 turns to the front's thatch 5, per column (12 + digit)
STEP_ROW = "1100122101102211001221110012210011220011012211001122100121100121"
LIT = [(5, 9, 3), (10, 14, 4), (13, 8, 3), (18, 13, 5), (24, 10, 4), (27, 15, 3), (33, 9, 3),
       (36, 13, 5), (42, 8, 4), (46, 14, 3), (50, 10, 3), (55, 13, 4)]
DARK = [(7, 10, 3), (14, 12, 3), (21, 15, 3), (25, 8, 3), (32, 11, 4), (36, 15, 3), (43, 10, 3),
        (50, 15, 3), (54, 8, 3), (58, 12, 2)]
ROLL_TICKS_2 = [6, 11, 15, 22, 26, 31, 37, 42, 46, 51, 55]       # cut straw ends on the roll
ROLL_TICKS_4 = [4, 8, 13, 18, 20, 24, 29, 33, 35, 40, 44, 49, 53, 57]
SCALLOPS = [5, 4, 6, 5, 3, 6, 4, 5, 6, 4, 5, 3, 5, 6, 4, 5]      # skirt scallop widths from x 3


def summer_roof(a):
    for y in range(7, LIP_T - 1):
        i = inset(y)
        for x in range(i + 2, W - 2 - i):
            s = 5 if y >= 12 + int(STEP_ROW[x]) else 4
            if x >= W - 12:
                s -= 1
            if x >= W - 5:
                s -= 1
            a[y, x] = c("thatch", s)
    for lst, d in ((LIT, 1), (DARK, -1)):
        for x, y0, n in lst:
            for y in range(y0, min(y0 + n, LIP_T - 1)):
                i = inset(y)
                if i + 2 <= x < W - 2 - i:
                    a[y, x] = c("thatch", max(1, min(6, rs(a, x, y)[1] + d)))
    # the roll's face: cut straw ends
    for x in ROLL_TICKS_2:
        a[2, x] = c("thatch", 5)
    for x in ROLL_TICKS_4:
        a[4, x] = c("thatch", 4 if x < W - 9 else 3)
    # the skirt: scallops of their own widths, a dark notch between, a shadow under each
    x = 3
    for w in SCALLOPS:
        if x >= W - 3:
            break
        a[SKIRT, x] = c("thatch", 3)
        a[6, x] = c("thatch", 3)
        for xx in range(x + 1, min(x + w, W - 3)):
            a[SKIRT, xx] = c("thatch", 5 if xx < W - 9 else 4)
            a[6, xx] = c("thatch", 4 if xx < W - 9 else 3)
        x += w
    for xx in range(x, W - 3):
        a[SKIRT, xx] = c("thatch", 4)


# ================================================================= 3: the hat
def hat(a):
    for y in range(38, 46):                                   # take the old hat and peg off
        for x in range(36, 54):
            r, _ = rs(a, x, y)
            if r in ("cloth", "linen") or (r == "siding" and y in (39, 40) and x >= 46):
                a[y, x] = c("limewash", 0 if y in (38, 45) else 1)
    a[44, 38:53] = c("limewash", 1)                            # the old brim's shadow
    marks = [
        (40, 47, "siding", 4), (40, 48, "siding", 2),          # the peg
        (39, 43, "cloth", 0), (39, 44, "cloth", 0), (39, 45, "cloth", 0),
        (40, 42, "cloth", 0), (40, 43, "cloth", 2), (40, 44, "cloth", 3), (40, 45, "cloth", 1),
        (40, 46, "cloth", 0),
        (41, 42, "cloth", 0), (41, 43, "linen", 3), (41, 44, "linen", 3), (41, 45, "linen", 2),
        (41, 46, "cloth", 0),
        (42, 41, "cloth", 2), (42, 42, "cloth", 2), (42, 43, "cloth", 2), (42, 44, "cloth", 2),
        (42, 45, "cloth", 1), (42, 46, "cloth", 1), (42, 47, "cloth", 0),
        (43, 42, "cloth", 0), (43, 43, "cloth", 0), (43, 44, "cloth", 0), (43, 45, "cloth", 0),
        (43, 46, "cloth", 0),
        (44, 43, "limewash", 0), (44, 44, "limewash", 0), (44, 45, "limewash", 0),
        (44, 46, "limewash", 0), (44, 47, "limewash", 0),
    ]
    for y, x, r, s in marks:
        a[y, x] = c(r, s)


# ================================================================= 4, 5, 6: the bay
def bay(a):
    for y in range(39, 45):                                   # the wall's left panel
        for x in range(6, 14):
            r, s = rs(a, x, y)
            if r == "limewash" and s >= 2:
                a[y, x] = c("limewash", s - 1)
            if r in ("siding", "stone") and s >= 4:
                a[y, x] = c(r, 2)                               # the bright stud
    for y in range(46, 52):                                   # the plinth's lit stones
        for x in range(6, 42):
            r, s = rs(a, x, y)
            if r == "stone" and s >= 3:
                a[y, x] = c("stone", s - 1)
    for y in (49, 50):                                        # the trough's water
        for x in range(42, 54):
            r, s = rs(a, x, y)
            if r == "water":
                a[y, x] = c("water", {6: 4, 5: 4, 4: 3, 3: 2, 2: 1}.get(s, s))
    a[49, 44] = c("water", 5)                                 # one glint
    for y in range(53, 69):                                   # the floor's flecks
        for x in range(6, 58):
            r, s = rs(a, x, y)
            if r != "thatch":
                continue
            top = 2 if y < 57 else 3
            if s > top:
                a[y, x] = c("thatch", top)
    for x in (6, 57):
        if a[66, x] == 0:
            a[66, x] = c("thatch", 2)


# ================================================================= 1: the winter cap
# the snow's last row per column: 20 runs over onto the lip's top, 21 hangs over its front,
# 19 a dip, 17 and 18 a flat bottomed pocket
EDGE = [20, 20, 20, 20, 21, 21, 20, 18, 17, 17, 17, 18, 20, 20, 21, 20,
        20, 20, 21, 21, 20, 20, 19, 19, 20, 20, 21, 20, 20, 20, 20, 20,
        19, 18, 17, 17, 17, 17, 18, 20, 20, 21, 21, 20, 20, 20, 20, 20,
        19, 19, 20, 20, 21, 20, 20, 20, 18, 17, 17, 18, 20, 20, 20, 20]
DIPS = [(4, 9), (16, 21), (28, 31), (40, 46), (51, 54)]       # the roll's edge under the snow
LUMPS = [(12, 10), (30, 12), (44, 9)]


def winter_roof(w, s):
    for y in range(1, 24):                                    # wet thatch from the new summer
        for x in range(W):
            r, st = rs(s, x, y)
            w[y, x] = c("thatch", 4) if r == "thatch" and st >= 5 else s[y, x]

    def shade(x, v):
        if x >= W - 4:
            return v - 2
        if x >= W - 9:
            return v - 1
        return v

    for x in range(1, W - 1):
        e = EDGE[x]
        for y in range(1, e + 1):
            i = inset(y) + (1 if y == 0 else 0)
            if y >= 6 and not (i + 1 <= x <= W - 2 - i):
                continue
            if y < 6 and not (i + 1 <= x <= W - 2 - i):
                continue
            if y >= LIP_T and not (2 <= x <= W - 3):
                continue
            v = 7
            if y == SKIRT and any(a0 <= x <= a1 for a0, a1 in DIPS):
                v = 6
            if y == e:
                v = 4 if e < LIP_T else 5                       # the soft underside
            w[y, x] = c("lawn", max(2, shade(x, v)))
        below = e + 1
        r, st = rs(w, x, below)
        if r == "thatch" and below <= 23:
            w[below, x] = c("thatch", max(1, st - 1))           # the cap's shadow
    for lx, ly in LUMPS:
        for dx in (1, 2, 3):
            if rs(w, lx + dx, ly + 1)[0] == "lawn":
                w[ly + 1, lx + dx] = c("lawn", shade(lx + dx, 6))


def main():
    s0, w0 = load("stable.png"), load("stable-winter.png")
    s1 = s0.copy()
    summer_roof(s1)
    hat(s1)
    bay(s1)
    w1 = np.where(w0 == s0, s1, w0)
    winter_roof(w1, s1)
    px.write_indexed(s1, os.path.join(HERE, "stable.png"))
    px.write_indexed(w1, os.path.join(HERE, "stable-winter.png"))
    print("wrote stable.png and stable-winter.png", s1.shape)


if __name__ == "__main__":
    main()

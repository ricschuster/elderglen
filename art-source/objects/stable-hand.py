#!/usr/bin/env python3
"""stable-hand: the F3th hand draw round on the stable (note 137, ruling 7), reproducible.

Reads the F3tr pictures at commit 5faa6808 with `git show` (so a rerun never applies the round
twice; no file in build/ is needed) and writes objects/stable.png and stable-winter.png. The
roof plane's step row, straw runs, the winter cap's snow edge and the cap's raster come from
stable-review-fix.py, loaded without running it.
Size 64 by 70, anchor (32, 69), footprint, horse tile, open bay, beam underside (row 29, 40 px
above the ground) and palette unchanged.

  1. Summer roof, right end: the shade side was a block cut straight down at x 52 with a second,
     darker step at x 59. Now one step down from an edge per row (SHADE_EDGE) that moves in runs
     of two or three rows like straw bundles, narrow at the back and wider toward the front
     eave; the dark straw runs stop at thatch 3 there; only the cut face keeps a second step.
  2. Back wall, right panel: the empty limewash 1 rectangle read as a lit window. It keeps
     limewash 1 like the left panel; the roof's shadow comes down a ragged extra row (WEDGE),
     a lead rope hangs coiled on a second peg right of the hat (COIL) so the panel reads as wall
     with things on it, and the hat's band is a step quieter.
  3. Eave lip: the flat lit two row band now has a profile per column from a hand string
     (LIP_COLS): a lit top, a mid, a shade under it and the dark underside, a few straw ends
     crossing the dark line above (LINE_ENDS) and hanging below the lip (HANG).
  4. Winter cap: the barns' read; the roll's top lit, its face a step down and a broken shadow
     under the lobes (ROLL_SHADOW), the plane lit at the back and a step down at the front (from
     the summer step row), a lit crest over the rounded underside along the ragged edge, small
     drifts with a shade run under each (DRIFTS), the right end a shade side on the same ragged
     edge as the summer roof and a cut face.
  5. Hand marks: worn earth at the front of the horse tile (WORN), two wisps of hay dropped under
     the rack (HAY), a small moss clump on the right post pad (MOSS, summer only).
  Winter takes every summer change where the F3tr winter matched its summer.

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/stable-hand.py
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("rf", os.path.join(HERE, "stable-review-fix.py"))
rf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rf)

REV = "5faa6808"            # the F3tr pictures
I = px.INDEX_OF
W, H = 64, 70
LIP_T = rf.LIP_T
c, rs, inset = rf.c, rf.rs, rf.inset


def load(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as fh:
        fh.write(raw)
    try:
        return px.read_indexed(fh.name).copy()
    finally:
        os.unlink(fh.name)


# ================================================================= 1: the roof's shade side
# the first shaded column per row of the plane (rows 7 to 18), in straw bundle runs
SHADE_EDGE = {7: 57, 8: 57, 9: 56, 10: 56, 11: 57, 12: 55, 13: 55, 14: 52, 15: 52, 16: 53,
              17: 51, 18: 51}


def roof_plane(a):
    for y in range(7, LIP_T - 1):
        i = inset(y)
        last = W - 3 - i
        for x in range(i + 2, last + 1):
            s = 5 if y >= 12 + int(rf.STEP_ROW[x]) else 4
            if x >= SHADE_EDGE[y]:
                s -= 1
            if x == last:
                s -= 1                                          # the cut face
            a[y, x] = c("thatch", s)
    for lst, d in ((rf.LIT, 1), (rf.DARK, -1)):
        for x, y0, n in lst:
            for y in range(y0, min(y0 + n, LIP_T - 1)):
                i = inset(y)
                if i + 2 <= x < W - 2 - i:
                    floor = 3 if x >= SHADE_EDGE[y] else 1              # no dark pits in the shade
                    a[y, x] = c("thatch", max(floor, min(6, rs(a, x, y)[1] + d)))


# ================================================================= 3: the eave lip
# per column profile, rows 20 to 23 (lit top, mid, shade, underside); x 2 to 61
PROFILES = {"A": (6, 5, 4, 2), "B": (6, 6, 4, 2), "C": (7, 5, 4, 3), "D": (6, 5, 3, 2),
            "E": (6, 5, 4, 3)}
LIP_COLS = "ABACABDAEBCABADBACEBABDACABEADBACABDAEBACABDBAEBACADBAEBCABD"
LIP_SHADE = {20: 52, 21: 51, 22: 53, 23: 50}                   # first shaded column per row
LINE_ENDS = [(8, 4), (23, 4), (24, 5), (41, 4), (55, 3)]
HANG = [(5, 2), (18, 2), (33, 2), (47, 2)]                     # straw ends below the lip, row 24


def lip(a):
    assert len(LIP_COLS) == 60
    for k, ch in enumerate(LIP_COLS):
        x = 2 + k
        for j, s in enumerate(PROFILES[ch]):
            y = 20 + j
            if x >= LIP_SHADE[y]:
                s -= 1
            a[y, x] = c("thatch", max(1, s))
    for x, s in LINE_ENDS:
        a[19, x] = c("thatch", s)
    for x, s in HANG:
        a[24, x] = c("thatch", s)


# ================================================================= 2: the back wall's right panel
WEDGE = {39: (41, 47)}                # row 39: limewash 1 span, the rest of the row 0
COIL = [  # a hemp lead rope coiled on a second peg, right of the hat
    (51, 39, "siding", 4), (52, 39, "siding", 2),
    (50, 40, "thatch", 4), (51, 40, "thatch", 4), (52, 40, "thatch", 3),
    (49, 41, "thatch", 4), (52, 41, "limewash", 0), (53, 41, "thatch", 2),
    (49, 42, "thatch", 3), (53, 42, "thatch", 2),
    (50, 43, "thatch", 3), (51, 43, "thatch", 2), (52, 43, "thatch", 2),
    (52, 44, "thatch", 2), (50, 44, "limewash", 0), (51, 44, "limewash", 0),
    (53, 44, "limewash", 0), (52, 45, "thatch", 1),
]


def wall(a):
    for y in WEDGE:
        for x in range(38, 55):
            if rs(a, x, y)[0] != "limewash":
                continue
            lo, hi = WEDGE.get(y, (99, 0))
            a[y, x] = c("limewash", 1 if lo <= x <= hi else 0)
    for x in range(43, 48):
        a[44, x] = c("limewash", 0)                             # the hat's shadow
    a[41, 43] = c("linen", 2)                                   # the band a step quieter
    a[41, 45] = c("linen", 1)
    for x, y, r, st in COIL:
        a[y, x] = c(r, st)


# ================================================================= 5: hand marks
WORN = [  # (x, y, ramp, step): trodden earth at the front of the horse tile
    (21, 66, "soil", 2), (22, 66, "soil", 3), (23, 66, "soil", 3), (24, 66, "soil", 2),
    (19, 67, "soil", 2), (20, 67, "soil", 3), (21, 67, "soil", 3), (22, 67, "soil", 4),
    (23, 67, "soil", 3), (24, 67, "thatch", 3), (25, 67, "soil", 3), (26, 67, "soil", 2),
    (20, 68, "soil", 2), (21, 68, "soil", 3), (22, 68, "soil", 3), (23, 68, "soil", 3),
    (24, 68, "soil", 3), (25, 68, "soil", 2), (27, 68, "soil", 2),
]
HAY = [  # wisps dropped under the rack, on the floor's back edge
    (16, 53, "thatch", 4), (17, 53, "thatch", 3), (18, 54, "thatch", 3),
    (25, 53, "thatch", 4), (26, 53, "thatch", 4), (27, 54, "thatch", 3), (24, 54, "thatch", 3),
]
MOSS = [(59, 66, 3), (60, 66, 3), (61, 66, 2), (60, 67, 2)]  # leaf ramp, right post pad


def marks(a):
    for x, y, r, s in WORN + HAY:
        a[y, x] = c(r, s)


def moss(a):
    for x, y, s in MOSS:
        a[y, x] = c("leaf", s)


# ================================================================= 4: the winter cap
ROLL_EDGE = {1: 56, 2: 55, 3: 56, 4: 55, 5: 54, 6: 56}          # the roll's shade side
ROLL_SHADOW = [(5, 9), (29, 31), (41, 46)]                     # row 6, under the lobes
DRIFTS = [(11, 10, 4), (29, 12, 4), (43, 9, 3), (20, 15, 3)]


def shade_from(y):
    if y <= 6:
        return ROLL_EDGE.get(y, 55)
    if y < LIP_T - 1:
        return SHADE_EDGE[y]
    return LIP_SHADE.get(y, 52)


def winter_cap(w):
    snow = np.zeros((H, W), bool)
    for y in range(0, 23):
        for x in range(W):
            snow[y, x] = rs(w, x, y)[0] == "lawn"
    for x in range(W):
        ys = [y for y in range(23) if snow[y, x]]
        if not ys:
            continue
        bottom = max(ys)
        for y in ys:
            if y <= 2:
                v = 7                                           # the roll's lit top
            elif y <= 5:
                v = 6
            elif y == 6:
                v = 4 if any(a0 <= x <= a1 for a0, a1 in ROLL_SHADOW) else 6
            else:
                v = 7 if y < 10 + int(rf.STEP_ROW[x]) else 6
            if y == bottom:
                v = 2 if bottom >= LIP_T else 3                 # the rounded underside
            elif y == bottom - 1 and y >= 7:
                v = 7                                           # the lit crest
            if x >= shade_from(y):
                v = {7: 4, 6: 3, 4: 2, 3: 2, 2: 1}[v]
            row_last = max(xx for xx in range(W) if snow[y, xx])
            if x == row_last and y < LIP_T:
                v = min(v, 2)                                   # the cut face
            w[y, x] = c("lawn", v)
    for x0, y, n in DRIFTS:
        for x in range(x0, x0 + n):
            if snow[y, x] and snow[y + 1, x]:
                w[y, x] = c("lawn", 7 if x < shade_from(y) else 4)
                w[y + 1, x] = c("lawn", 3 if x < shade_from(y + 1) else 2)


def main():
    s0, w0 = load("stable.png"), load("stable-winter.png")
    s1 = s0.copy()
    roof_plane(s1)
    lip(s1)
    wall(s1)
    marks(s1)
    w1 = np.where(w0 == s0, s1, w0)
    rf.winter_roof(w1, s1)                                      # wet thatch and the snow shape
    winter_cap(w1)
    moss(s1)                                                    # summer only
    px.write_indexed(s1, os.path.join(HERE, "stable.png"))
    px.write_indexed(w1, os.path.join(HERE, "stable-winter.png"))
    print("wrote stable.png and stable-winter.png", s1.shape)


if __name__ == "__main__":
    main()

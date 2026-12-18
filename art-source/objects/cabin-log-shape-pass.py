#!/usr/bin/env python3
"""cabin-log-shape-pass: the F5b shape pass on the log guest cabin (note 137, ruling 9).

Reads the six F5a seed pictures from commit bc71bdaf with git show, so a rerun never applies an
edit twice, and writes objects/cabin-log.png, -t1, -t2 and their -winter siblings. The PNGs are the
source afterwards; cabin-log-seed.py is frozen. Size, anchor, footprint, door, window, step,
bargeboard and chimney place are the seed's. The base is shaped first, the parts are laid over it,
and every tier is checked against the base outside the parts. All marks are hand lists.

  1. Thatch: calm fields whose edges are straw fingers lying down the slope, single straws, cut
     ends at the eave ends and the verge, a rolled ridge with a binding, skirt and a round cut end.
  2. Logs: joints that wander, so the logs taper; lime that breaks where two logs touch; knots,
     checks, worn highlights; ten log ends from six drawings, each with its own place.
  3. Plinth and chimney: hand set stones of unequal size. The hat by the door is gone (no room
     clear of the hood's post); the carved bargeboard is the Brimmer hand.
  4. Parts: a silvered oak shingle hood (the silo cap's timber) with a deep shadow, its posts with
     knee braces; a light framed loft window; flower boxes with blooms two pixels across.
  5. Winter: one soft cap with an uneven melt edge, sprigs with berries in the boxes.

Run from art-source/:  python3 objects/cabin-log-shape-pass.py
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

SEED = "bc71bdaf"
I = px.INDEX_OF
W, H = 64, 100
GC, APEX, EAVE, VERGE, DEPTH = 32, 28, 58, 7, 15
FOOT, PLINTH = 95, 88
WL, WR = 4, 59
CX0, CX1 = 45, 54                                   # the chimney


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def seed(name):
    raw = subprocess.run(["git", "show", f"{SEED}:./{name}.png"], cwd=HERE, check=True,
                         capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(raw)), np.uint8)


def rake(x):
    """The verge's underside row (the seed's)."""
    k = (EAVE - APEX) / (np.hypot(GC, 4) - 4)
    return int(round(APEX + k * (np.hypot(x + 0.5 - GC, 4) - 4)))


def roof_top(x):
    """The roof's back edge row (the seed's)."""
    d = abs(x + 0.5 - GC)
    y = rake(x) - VERGE - DEPTH + 1
    if d < 6:
        y = rake(GC + 5) - VERGE - DEPTH + 1 - (1 if d < 5 else 0)
    if d > 27:
        y += int(round((d - 27) ** 2 * 0.55))
    return y


def side(x):
    """Columns from the ridge, and whether x is on the lit left slope."""
    return (GC - 1 - x, True) if x < GC else (x - GC, False)


def col(d, left):
    return GC - 1 - d if left else GC + d


def shade(img, y, x, n, low=0):
    v = img[y, x]
    if v:
        img[y, x] = c(px.RAMP_OF[v], max(low, px.STEP_OF[v] - n))


def glyph(img, x0, y0, rows, key):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                img[y0 + dy, x0 + dx] = c(*key[ch])


# ================================================================= thatch
# where each tone ends (columns from the ridge), one number per straw row, verge to back edge
LIT_L = (8, 11, 10, 13, 12, 12, 16, 14, 15, 19, 17, 21, 20, 20, 23, 22)
MID_L = (21, 22, 25, 23, 24, 27, 25, 26, 26, 29, 27, 28, 30, 29, 30, 30)
LIT_R = (6, 7, 7, 9, 8, 8, 11, 10, 10, 12, 11, 11, 12, 12, 13, 13)
MID_R = (17, 19, 18, 21, 23, 22, 24, 24, 26, 25, 27, 26, 28, 27, 28, 28)
# single straws: (columns from the ridge, straw row, length, step change)
STRAWS_L = ((7, 3, 4, -1), (9, 8, 3, -1), (13, 11, 5, -1), (17, 6, 3, 1), (19, 2, 4, -1),
            (12, 1, 3, 1), (22, 9, 4, 1), (24, 5, 3, -1), (21, 12, 3, -1), (26, 8, 3, 1),
            (16, 13, 3, 1), (10, 13, 3, -1), (27, 3, 3, -1), (15, 4, 2, -1), (25, 1, 3, 1),
            (28, 6, 2, -1), (8, 11, 2, 1), (23, 13, 4, 1), (18, 9, 2, -1))
STRAWS_R = ((7, 2, 3, -1), (9, 5, 3, 1), (8, 9, 4, -1), (11, 2, 3, 1), (16, 1, 4, 1),
            (20, 2, 3, -1), (26, 4, 3, 1), (25, 8, 3, -1), (27, 10, 2, 1), (9, 12, 3, 1),
            (24, 2, 2, 1), (28, 7, 2, -1))
# cut ends under the verge: (column, rows up from the underside, length up, step)
BUTTS = ((2, 1, 2, 4), (5, 2, 1, 2), (8, 1, 1, 4), (9, 3, 1, 3), (13, 1, 2, 3), (15, 2, 1, 5),
         (18, 1, 1, 4), (20, 2, 2, 2), (23, 1, 2, 4), (27, 2, 1, 2), (28, 1, 1, 4), (31, 2, 1, 2),
         (34, 1, 1, 3), (36, 2, 1, 1), (39, 1, 2, 3), (42, 2, 1, 1), (44, 1, 1, 3), (48, 2, 2, 1),
         (50, 1, 1, 3), (53, 1, 2, 2), (56, 2, 1, 1), (58, 1, 1, 3), (61, 2, 1, 1))
WORN = ((3, 5), (11, 12), (17, 19), (25, 26), (37, 39), (46, 47), (52, 55), (60, 61))   # lip's light
OVER = (4, 7, 12, 14, 19, 21, 24, 40, 43, 49, 57, 60)       # straws that cross the step behind it
EAVE_L = (5, 3, 5, 6, 3, 5, 2, 4)
EAVE_R = (2, 1, 3, 2, 1, 2, 3, 1)
ROLL = (3, 5, 6, 6, 6, 5, 5, 4, 3, 1)                       # the rolled ridge across, x 27 to 36
ROLL_END = ("..1111..",
            ".155541.",
            "15444341",
            "15434441",
            "14444341",
            ".143431.",
            "..1111..")
TK = {str(k): ("thatch", k) for k in range(8)}


def roof(img):
    for x in range(W):
        yb, (d, left) = rake(x), side(x)
        lit, mid = (LIT_L, MID_L) if left else (LIT_R, MID_R)
        for y in range(roof_top(x), yb - VERGE + 1):
            b = min(15, yb - VERGE - y)
            s = (5 if left else 4) if d < lit[b] else (4 if left else 3) if d < mid[b] else \
                (3 if left else 2)
            img[y, x] = c("thatch", s)
    for left, straws in ((True, STRAWS_L), (False, STRAWS_R)):
        for (d, b, n, ds) in straws:
            for k in range(n):
                x = col(d + k, left)
                y = rake(x) - VERGE - b
                if 0 < x < W - 1 and y > roof_top(x):
                    shade(img, y, x, -ds, 1)
    # the cut straw at the two eave ends
    for x, tones in ((1, EAVE_L), (62, EAVE_R)):
        for k, y in enumerate(range(rake(x) - VERGE, roof_top(x), -1)):
            img[y, x] = c("thatch", tones[k % 8])
    # the verge lip
    for x in range(W):
        yb, left = rake(x), x < GC
        for e, s in enumerate((0, 2, 3, 4, 5, 6, 5)):
            img[yb - e, x] = c("thatch", s - (0 if left or e == 0 else 1))
        img[yb - VERGE, x] = c("thatch", (2 if left else 1) + (2 if x in OVER else 0))
    for (x, e, n, s) in BUTTS:
        for k in range(n):
            img[rake(x) - e - k, x] = c("thatch", s)
    for (x0, x1) in WORN:
        for x in range(x0, x1 + 1):
            shade(img, rake(x) - 5, x, 1)
    # the ridge: a roll running back, its skirt on both slopes, a binding, the round cut end
    for (y0, y1) in ((10, 13), (14, 18), (19, 21)):         # skirt scallops, hand spaced
        for y in range(y0, y1 + 1):
            for left in (True, False):
                s = 5 if left else 4
                for d, v in ((5, s), (6, s if y < y1 else s - 2), (7, s - 2 if y0 < y < y1 else 0)):
                    if v and y > roof_top(col(d, left)):
                        img[y, col(d, left)] = c("thatch", v)
    for k, s in enumerate(ROLL):
        x = GC - 5 + k
        for y in range(roof_top(x), APEX - VERGE + 1):
            img[y, x] = c("thatch", s)
    for (x, y, n, s) in ((29, 14, 2, 5), (32, 13, 3, 6), (34, 14, 2, 5)):
        img[y:y + n, x] = c("thatch", s)
    for y in (11,):                                         # the hazel binding bends over it
        for k, (dy, s) in enumerate(((2, 1), (1, 2), (0, 3), (0, 3), (0, 3), (0, 2), (0, 2), (1, 2),
                                     (1, 1), (2, 1))):
            img[y + dy, GC - 5 + k] = c("bark", s)
    glyph(img, GC - 4, 16, ROLL_END, TK)
    for (x, y) in ((58, 42), (59, 43), (59, 44)):           # a little moss, shaded side
        img[y, x] = c("leaf", 2)


# ================================================================= logs
# the joint above each log, bottom log first: (from column, row, lime step or None for touching)
JOINTS = (
    ((4, 88, None),),
    ((4, 82, 4), (10, 82, 3), (33, 81, 3), (40, 82, 4), (49, 82, None), (54, 83, 3)),
    ((4, 76, 3), (9, 76, 4), (33, 76, None), (36, 76, 3), (55, 76, 3)),
    ((4, 71, 3), (11, 70, 4), (33, 70, 4), (38, 69, 3), (51, 70, 3), (55, 70, None)),
    ((4, 64, 4), (12, 64, None), (33, 63, 4), (42, 64, 4), (47, 64, None), (51, 64, 3)),
    ((4, 58, 3), (13, 58, 4), (19, 57, 4), (31, 58, None), (35, 58, 4), (45, 57, 3), (54, 58, 3)),
    ((4, 52, 3), (15, 52, 4), (23, 52, None), (27, 51, 4), (39, 52, 3), (49, 52, 3)),
    ((4, 46, 3), (20, 46, 4), (30, 45, 4), (36, 46, None), (39, 46, 3)),
    ((4, 40, 3), (28, 40, 4), (34, 39, 3)),
    ((4, 34, 2),),
    ((4, 27, None),),
)
ROUND = {3: (5, 3, 1), 4: (5, 4, 3, 1), 5: (5, 4, 3, 2, 1), 6: (5, 4, 4, 3, 2, 1),
         7: (5, 5, 4, 4, 3, 2, 1)}
DULL = (2, 5)                                               # weathered logs, a step quieter on top
WEAR = ((0, 36, 39), (0, 47, 48), (1, 9, 11), (3, 37, 41), (3, 54, 55), (4, 15, 18), (4, 40, 46),
        (6, 24, 26), (6, 38, 39), (7, 33, 34))              # (log, x0, x1): the top light breaks
CHECKS = ((10, 85, 4, 1), (37, 86, 5, 1), (48, 85, 3, 2), (41, 61, 6, 1), (49, 60, 4, 2),
          (40, 67, 5, 2), (34, 73, 3, 1), (9, 61, 4, 2), (21, 55, 6, 1), (40, 54, 4, 1),
          (25, 49, 5, 2), (33, 43, 4, 2), (8, 79, 3, 2))
KNOTS = ((10, 73), (51, 66), (43, 60), (36, 79), (18, 54), (41, 49))
KNOT = (".2.", "232", ".1.")
SK = {str(k): ("siding", k) for k in range(8)}
ENDS = {
    "A": ("..11..", ".1651.", "163551", "152341", ".1541.", "..11.."),
    "B": ("..111..", ".16651.", "1633351", "1532341", ".15341.", "..111.."),
    "C": (".111..", "16551.", "153351", "154241", ".1111."),
    "D": ("..111.", ".16551", "163251", "153441", ".1541.", "..11.."),
    "E": ("..111..", ".16551.", "1653351", "1632341", "1533441", ".15441.", "..111.."),
    "F": (".111..", "16551.", "163251", "152441", ".1541.", "..11.."),
}
END_AT = (("B", 1, 82), ("A", 2, 76), ("C", 3, 71), ("E", 1, 64), ("D", 2, 59),
          ("A", 57, 82), ("E", 56, 75), ("D", 56, 70), ("F", 57, 64), ("C", 57, 59))


def joint(n, x):
    """The row and the lime of joint n at column x."""
    return [(y, s) for (x0, y, s) in JOINTS[n] if x0 <= x][-1]


def logs(img):
    for x in range(WL, WR + 1):
        for n in range(len(JOINTS) - 1):
            (y0, _), (y1, lime) = joint(n, x), joint(n + 1, x)
            prof = ROUND[min(7, max(3, y0 - y1 - 1))]
            for k, s in enumerate(prof):
                if k == 0 and (n in DULL or x > 40 or any(m == n and a <= x <= b for m, a, b in WEAR)):
                    s -= 1
                if x > 52 and s > 2:
                    s -= 1
                if y1 + 1 + k > rake(x):
                    img[y1 + 1 + k, x] = c("siding", s)
            if y1 > rake(x):
                img[y1, x] = c("siding", 0) if lime is None else c("limewash", lime)
    for (x, y, n, s) in CHECKS:
        img[y, x:x + n] = c("siding", s)
    for (x, y) in KNOTS:
        glyph(img, x, y, KNOT, SK)
    for x in range(WL, WR + 1):                             # the verge's shadow
        for y in range(rake(x) + 1, rake(x) + 8):
            v = img[y, x]
            img[y, x] = c(px.RAMP_OF[v], min(px.STEP_OF[v], 1 if y < rake(x) + 6 else 2))
    for x in (*range(WL, 8), *range(WR - 3, WR + 1)):       # the dark between the crossed ends
        for y in range(rake(x) + 1, PLINTH):
            img[y, x] = c("siding", 0)
    for (g, x0, y0) in END_AT:
        for dy, row in enumerate(ENDS[g]):
            for dx, ch in enumerate(row):
                y, x = y0 + dy, x0 + dx
                if ch == "." or y <= rake(x):
                    continue
                s = int(ch) - (1 if x0 > GC and ch in "456" else 0)
                img[y, x] = c("siding", max(1, s - 2) if y <= rake(x) + 4 else s)


# ================================================================= stones
# x0, x1, y0, y1, tone of the face; the mortar is what is left
PLINTH_STONES = ((2, 7, 88, 90, 3), (9, 14, 88, 91, 2), (2, 5, 92, 94, 2), (7, 11, 93, 94, 3),
                 (13, 14, 93, 94, 2), (33, 38, 88, 90, 3), (40, 47, 88, 91, 2), (49, 53, 88, 90, 3),
                 (55, 61, 88, 89, 2), (33, 35, 92, 94, 2), (37, 42, 93, 94, 3), (44, 50, 93, 94, 2),
                 (52, 56, 92, 94, 2), (58, 61, 91, 94, 2))
CHIMNEY_STONES = ((46, 50, 3, 5, 3), (52, 53, 3, 6, 3), (46, 47, 7, 9, 2), (49, 53, 8, 10, 3),
                  (46, 48, 11, 13, 3), (50, 51, 12, 14, 2), (53, 53, 12, 14, 3), (46, 50, 16, 17, 2),
                  (52, 53, 16, 19, 3), (46, 47, 19, 22, 3), (49, 50, 19, 21, 3), (52, 53, 21, 22, 2),
                  (49, 53, 24, 26, 3), (46, 47, 24, 25, 2), (46, 49, 28, 30, 3), (51, 53, 28, 31, 2),
                  (47, 50, 32, 34, 2), (52, 53, 33, 37, 3))


def stones(img, spec, dim_from, inside):
    for (x0, x1, y0, y1, t) in spec:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not inside(x, y):
                    continue
                if y == y1 and x == x1 and x1 - x0 > 2 and y1 > y0:
                    continue                                # a worn corner
                s = (3 if x == x0 else 4) if y == y0 else t
                if y == y1 and y1 - y0 > 1 and x > x0 + (x1 - x0) // 2:
                    s = t - 1 if t > 2 else t
                img[y, x] = c("stone", s - (1 if x >= dim_from else 0))


def plinth(img, old):
    own = np.zeros((H, W), bool)
    own[PLINTH:FOOT + 1, WL - 3:WR + 4] = True
    own[:, 15:33] = False                                   # the door and its frame
    img[own] = c("stone", 1)
    stones(img, PLINTH_STONES, 52, lambda x, y: own[y, x])
    for (x, y, s) in ((2, 94, 2), (3, 94, 3), (3, 93, 2), (4, 94, 2)):
        img[y, x] = c("leaf", s)


def foot(x):
    return roof_top(x) + 11


def chimney(img, old):
    img[0:3, CX0 - 1:CX1 + 2] = old[0:3, CX0 - 1:CX1 + 2]   # the cap is the seed's
    for x in range(CX0, CX1 + 1):
        img[3:foot(x) + 1, x] = c("stone", 1 if x < CX1 else 0)
    stones(img, CHIMNEY_STONES, 52, lambda x, y: y <= foot(x))
    for x in range(CX0, CX1 + 1):
        img[foot(x) + 1, x] = c("thatch", 0)
    for x, (a, b) in zip(range(CX1 + 1, CX1 + 4), ((3, 12), (4, 11), (6, 10))):   # its shadow
        for y in range(roof_top(x) + a, roof_top(x) + b):
            img[y, x] = c("thatch", 1)


# ================================================================= the base
def keep(img, old, x0, y0, x1, y1):
    img[y0:y1 + 1, x0:x1 + 1] = old[y0:y1 + 1, x0:x1 + 1]


def base_summer(old):
    img = np.zeros((H, W), np.uint8)
    logs(img)
    plinth(img, old)
    keep(img, old, 13, 59, 34, 62)                          # lintel, door, step, window
    keep(img, old, 15, 63, 32, 95)
    keep(img, old, 12, 96, 35, 99)
    keep(img, old, 38, 70, 55, 83)
    roof(img)
    for x in range(WL - 2, WR + 3):                         # the carved bargeboard, the pendant
        n = 4 if (x if x < GC else 63 - x) % 4 in (0, 1) else 3
        keep(img, old, x, rake(x) + 1, x, rake(x) + n)
    for y, x0, x1 in ((32, 31, 32), (33, 31, 32), (34, 30, 33), (35, 30, 33), (36, 31, 32), (37, 31, 32)):
        keep(img, old, x0, y, x1, y)
    chimney(img, old)
    pad = np.pad(img > 0, 1)
    edge = (img > 0) & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    return img


# ================================================================= winter
# how far the snow hangs over the verge lip, one number per column: swells, thin places, two gaps
MELT = (2, 3, 3, 4, 4, 4, 3, 2, 2, 1, 1, 2, 3, 3, 3, 2, 2, 2, 3, 4, 5, 5, 4, 3, 2, 1, 1, 1, 2, 2, 3, 3,
        3, 2, 2, 1, 1, 2, 3, 4, 4, 3, 3, 2, 1, 1, 1, 2, 2, 3, 3, 2, 1, 1, 2, 3, 4, 5, 4, 4, 3, 3, 2, 2)
# soft hollows in the cover: (columns from the ridge, straw row, length, lawn step)
HOLLOWS_L = ((9, 9, 5, 4), (10, 8, 5, 3), (19, 5, 6, 4), (21, 4, 5, 3), (24, 11, 4, 4), (13, 3, 3, 4))
HOLLOWS_R = ((7, 6, 4, 2), (9, 5, 3, 1), (25, 7, 3, 1), (26, 4, 3, 1))
LEDGE = ((2, 6, 1), (3, 4, 2), (8, 13, 1), (9, 11, 2), (33, 36, 1), (39, 46, 1), (41, 43, 2),
         (48, 49, 1), (52, 60, 1), (56, 59, 2))             # plinth snow: x0, x1, rows
END_SNOW = ((3, 4, 83), (4, 5, 77), (3, 4, 65), (59, 60, 83), (58, 59, 76), (58, 59, 65))


def base_winter(img, old, old_w):
    out = img.copy()
    for box in ((13, 59, 34, 62), (12, 96, 35, 99), (38, 70, 55, 83)):   # lintel, step, sill
        keep(out, old_w, *box)
    stone = {c("stone", s) for s in range(5)}
    for x in range(1, W - 1):
        yb, (d, left) = rake(x), side(x)
        for y in range(roof_top(x) + 1, yb - VERGE + 1):
            if img[y, x] in stone:
                continue
            s = 7 if left else 3 if d < 20 else 2
            if CX1 < x <= CX1 + 3:
                s = 1
            out[y, x] = c("lawn", s)
        n = MELT[x]
        for e in range(n):
            s = (7 if left else 4) if e < n - 1 else (1 if n < 4 else 0)
            out[yb - VERGE + 1 + e, x] = c("lawn", s)
    for left, marks in ((True, HOLLOWS_L), (False, HOLLOWS_R)):
        for (d, b, n, s) in marks:
            for k in range(n):
                x = col(d + k, left)
                y = rake(x) - VERGE - b
                if y > roof_top(x) and img[y, x] not in stone:
                    out[y, x] = c("lawn", s)
    # the roll under the snow: a soft round back, a curved fold where its end drops to the verge
    for k, s in enumerate((4, 6, 7, 7, 7, 7, 5, 4, 2, 1)):
        x = GC - 5 + k
        out[roof_top(x) + 1:APEX - VERGE - 1, x] = c("lawn", s)
    for k, y in enumerate((17, 18, 19, 19, 19, 19, 19, 19, 18, 17)):
        out[y, GC - 5 + k] = c("lawn", 2 if k < 6 else 1)
        out[y + 1:APEX - VERGE + 1, GC - 5 + k] = c("lawn", 6 if k < 6 else 3)
    for x in range(CX0 - 1, CX1 + 2):                       # the chimney's cap and foot
        out[0, x] = c("lawn", 7 if x < CX1 - 1 else 5)
    for x, n in zip(range(CX0, CX1 + 1), (1, 1, 2, 1, 0, 1, 1, 0, 2, 1)):
        out[1, x] = c("lawn", 5)
        for k in range(n):
            out[foot(x) - k, x] = c("lawn", 5)
        out[foot(x) + 1, x] = c("lawn", 1)
    for (x0, x1, n) in LEDGE:
        for k in range(n):
            out[PLINTH + k, x0:x1 + 1] = c("lawn", (7 if x0 < 46 else 5) if k == 0 else 2)
    for (x0, x1, y) in END_SNOW:
        out[y, x0:x1 + 1] = c("lawn", 6)
    return out


# ================================================================= the upgrade parts
HOOD = (10, 53, 37, 63)
POSTS = (13, 33)
# each course: rows, inset, and its shingles (width, tone, rows its butt drops); T timber, B bark
COURSES = (
    (54, 55, 3, ((3, "T4", 0), (2, "T3", 0), (3, "T4", 0), (3, "B5", 0), (2, "T4", 0), (3, "T4", 0),
                 (2, "T3", 0), (3, "T4", 0))),
    (56, 58, 2, ((2, "T3", 0), (3, "T4", 0), (3, "B4", 0), (2, "T3", 0), (3, "T4", 0), (2, "T3", 0),
                 (3, "T3", 0), (2, "B4", 0), (3, "T3", 0))),
    (59, 61, 1, ((3, "T3", 1), (3, "B4", 0), (2, "T4", 1), (3, "T3", 1), (3, "T4", 0), (2, "B4", 1),
                 (3, "T3", 0), (3, "T3", 1), (2, "B4", 0), (3, "T3", 1))),
)
HOOD_SNOW = (5, 5, 6, 6, 6, 6, 5, 5, 5, 4, 4, 4, 5, 5, 6, 6, 6, 5, 5, 5, 4, 4, 5, 5, 5, 4)


def hood(img, winter):
    """Tier 1: a pent hood of silvered oak shingles on two braced posts. It only paints itself and
    darkens what is under it, so it stands on any cabin's wall."""
    x0, y0, x1, y1 = HOOD
    for y in range(y1 + 1, y1 + 6):                         # the deep shadow, slipping right
        for x in range(x0 + 2 + (y - y1) // 2, x1 + 4):
            shade(img, y, x, 3 if y < y1 + 4 else 1, 0 if y < y1 + 3 else 1)
    for px0 in POSTS:
        for y in range(y1 + 1, FOOT + 2):
            for k, s in enumerate((0, 6, 3, 0)):
                img[y, px0 - 1 + k] = c("siding", max(0, s - (2 if y < y1 + 3 else 0)))
    for k in range(4):                                      # knee braces
        img[y1 + 1 + k, 19 - k] = c("siding", 4)
        img[y1 + 1 + k, 28 + k] = c("siding", 3)
    img[y0, x0 + 4:x1 - 3] = c("timber", 0)
    for (ya, yb, ins, course) in COURSES:
        x = x0 + ins + 1
        for y in range(ya, yb + 1):
            img[y, x0 + ins] = img[y, x1 - ins] = c("timber", 0)
        for i, (w, t, drop) in enumerate(course):
            last = x1 - ins - 1
            wend = last if i == len(course) - 1 else min(last, x + w - 1)
            ramp, tone = {"T": "timber", "B": "bark"}[t[0]], int(t[1])
            for xx in range(x, wend + 1):
                for y in range(ya, yb + 1 + drop):
                    s = tone
                    if y == ya and ya > y0 + 1:
                        s = 1                               # the shadow of the course above
                    elif xx == wend:
                        s = 2                               # the slit between two shingles
                    elif xx > x1 - 7:
                        s -= 1
                    img[y, xx] = c(ramp, s)
            x = wend + 1
    for x in range(x0, x1 + 1):                             # the oak rail under the ragged edge
        if x in (x0, x1) or px.RAMP_OF[img[y1 - 1, x]] not in ("timber", "bark"):
            img[y1 - 1, x] = c("siding", 5 if x < x1 - 6 else 4)
        img[y1, x] = c("siding", 2 if x not in (x0, x1) else 0)
    if winter:
        for k, n in enumerate(HOOD_SNOW):
            x = x0 + 1 + k
            for y in range(y0 + (1 if 3 <= k <= 22 else 3 if k in (1, 2, 23, 24) else 5), y0 + 1 + n):
                img[y, x] = c("lawn", (7 if x < x1 - 8 else 4) if y < y0 + n else 1)


LOFT = (27, 38)
LOFT_WINDOW = ("oooooooooo",
               "oHHHHHHHho",
               "oHBDmmBDho",
               "oHDDmmDDho",
               "oHaDmmaDho",
               "oHaammaaho",
               "oHabmmabho",
               "oHhhhhhhho",
               "oooooooooo")
WK = {"o": ("limewash", 0), "H": ("siding", 6), "h": ("siding", 4), "m": ("siding", 2),
      "D": ("glass", 0), "a": ("glass", 1), "b": ("glass", 2), "B": ("glass", 3),
      "G": ("leaf", 4), "g": ("leaf", 3), "d": ("leaf", 1), "R": ("cloth", 4), "r": ("cloth", 2),
      "y": ("bloom", 1), "w": ("bloom", 2), "N": ("needle", 5), "n": ("needle", 2),
      "S": ("lawn", 7), "s": ("lawn", 2), "6": ("siding", 6), "5": ("siding", 5),
      "3": ("siding", 3), "2": ("siding", 2), "0": ("siding", 0)}
BOX_WIN = (".RRg.GwwG.RR.Ggww.",
           "GRrGgdyygGRrGgdyyG",
           "0665g666666g566550",
           "033323333G33332330",
           "000000000000000000")
BOX_LOFT = (".RR.GwwG.RR.",
            "GRrGgyygGRrG",
            "0666g6666550",
            "033333323330",
            "000000000000")
BOX_WIN_W = (".nN.NN..nNN..Nn.N.",
             "nNNRNnSSnNNRSnNNRn",
             "0SSS66SSSSS665SSS0",
             "033323333333332330",
             "000000000000000000")
BOX_LOFT_W = (".nN.NNn..Nn.",
              "nNRNnSnNNRNn",
              "0SSS66SSS650",
              "033333323330",
              "000000000000")


def tier2(img, winter):
    glyph(img, *LOFT, LOFT_WINDOW, WK)
    glyph(img, 26, 46, BOX_LOFT_W if winter else BOX_LOFT, WK)
    glyph(img, 38, 81, BOX_WIN_W if winter else BOX_WIN, WK)


# the parts' boxes, shadows included; every other pixel is the base's in every tier
PARTS1 = ((10, 53, 40, 68), (12, 61, 35, 96))
PARTS2 = PARTS1 + ((26, 38, 37, 50), (38, 81, 55, 85))

if __name__ == "__main__":
    old, old_w = seed("cabin-log"), seed("cabin-log-winter")
    summer = base_summer(old)
    for win, base in ((False, summer), (True, base_winter(summer, old, old_w))):
        t1 = base.copy()
        hood(t1, win)
        t2 = t1.copy()
        tier2(t2, win)
        for parts, pic in ((PARTS1, t1), (PARTS2, t2)):
            free = np.ones((H, W), bool)
            for (bx0, by0, bx1, by1) in parts:
                free[by0:by1 + 1, bx0:bx1 + 1] = False
            assert (pic[free] == base[free]).all(), "a part paints outside its box"
            assert ((pic > 0) == (base > 0)).all(), "a part changes the silhouette"
        for n, pic in (("", base), ("-t1", t1), ("-t2", t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-log{n}{'-winter' if win else ''}.png"))
    print("wrote the six cabin-log pictures")

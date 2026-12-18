#!/usr/bin/env python3
"""barn-big-shape-pass: the big barn's shape pass (note 137, F2Bb).

Starts from the F2Ba seed output (kept as build/barn-big-f2Ba.png, -winter, -open and
-open-winter; copied there on the first run) and writes objects/barn-big.png,
barn-big-winter.png, barn-big-open.png and barn-big-open-winter.png. After it the PNGs are the
source and barn-big-seed.py is frozen. Rows 80 to 127 (people door, gate, window, plinth: the
base barn's pixels) are never touched; the roof and the cross gable above them are redrawn:

  1. Silhouette: one straight hip line per side from the top row (x 23 and 88, row 8) to the
     eave (x 0 and 111, row 72), the shoulders gone; the eave rows below it square.
  2. Front plane: courses of unequal height from hand lists, each course line wandering and
     breaking by hand, a short joint tick per shingle under the line, one tone per shingle
     from hand strings (lit oak toward the ridge, old dark toward the eave), weathered silver
     in larger hand placed patches. Values as the big coop's roof (F2h).
  3. Hips: courses running parallel to the hip's eave (the silhouette), the left hip lit with
     tones per shingle, the right hip one even shade; oak arris cappings, a lit and a shade
     face each, joints, the left capping's shadow on the front plane.
  4. Cross gable: its planes in courses running back, a 3 row verge, a bargeboard with a real
     scalloped lower edge and drops (the beam in the pendant's place); a bigger loft door (12 by 14, two
     ledged leaves, a lit sill), a hoist beam over it with its shadow on the door head, an iron
     pulley, one rope and a hook. The verge ends land square on the eave (x 31 to 35, 77 to 81).
  5. Winter: built from the fixed summer plus snow: a crest on the ridge, a ragged edge per
     column with the eave courses showing, rounded lobes with blue grey undersides, drips,
     the right hip and the gable's right plane in the snow's shade steps (0 to 2), caps on the
     beam, the loft sill and the tie beam, a lip on the verge.
  6. Open: the same roof over the base barn's open gate (rows 80 down from the seed's open).

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/barn-big-shape-pass.py
"""
import os
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 112, 128
PLATE = 80
NAMES = ("barn-big.png", "barn-big-winter.png", "barn-big-open.png", "barn-big-open-winter.png")
BUILD = os.path.join(HERE, "..", "build")
SEED = [os.path.join(BUILD, n.replace("barn-big", "barn-big-f2Ba")) for n in NAMES]
REV = "2b16b8c9"     # the base barn pictures the seed grew from (for the rake)


def c(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def rs(img, x, y):
    if not (0 <= x < W and 0 <= y < H):
        return (None, -1)
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


# ================================================================= geometry
RIDGE = (8, 12)
EAVE = 77                  # the lowest butt row; 78 fascia, 79 its underside


def xo(y):
    """The silhouette's left edge: one straight hip line from (23, 8) to (0, 72)."""
    if y < 8:
        return None
    if y >= 79:
        return 1
    return max(0, round(23 - 23 * (y - 8) / 64))


def arris(y):
    """The left arris (the hip capping's line) from the ridge end to the eave corner."""
    return round(25 - 18 * (y - 12) / 65)


def rake():
    """yb[x]: the bargeboard's top row per column, from the base barn's thatch verge."""
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/barn.png"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(BUILD, "f2Bb-src-barn.png")
    with open(path, "wb") as fh:
        fh.write(raw)
    img = px.read_indexed(path)
    roof = np.zeros((H, W), bool)
    for y in range(PLATE):
        for x in range(W):
            if img[y, x] and px.RAMP_OF[img[y, x]] in ("thatch", "bark"):
                roof[y, x] = True
    yb = {x: next(y for y in range(30, PLATE + 1) if not roof[y, x]) for x in range(35, 78)}
    yb[77] = 77
    return yb


YB = rake()
VERGE, BOARD, GD = 3, 3, 14
GC = 55.5


def gtop(x):
    return YB[x] - VERGE - GD


# ================================================================= 2: the front plane
# course heights from the eave up (rows 13 to 77)
HEIGHTS = [5, 5, 4, 5, 4, 4, 5, 4, 4, 4, 3, 4, 4, 3, 4, 3]
# per course line (the top row of course k, counted from the eave): (from x, row shift)
WANDER = [
    [(0, 0), (19, -1), (44, 0), (88, 1), (101, 0)],
    [(0, 0), (12, 1), (30, 0), (79, -1), (97, 0)],
    [(0, 0), (25, -1), (40, 0), (66, 1), (90, 0)],
    [(0, 1), (16, 0), (58, -1), (75, 0), (99, 1)],
    [(0, 0), (34, 1), (49, 0), (83, -1)],
    [(0, -1), (21, 0), (62, 1), (80, 0), (95, -1)],
    [(0, 0), (28, -1), (45, 0), (70, 1), (86, 0)],
    [(0, 0), (14, 1), (37, 0), (54, -1), (77, 0), (92, 1)],
    [(0, 1), (24, 0), (68, -1), (84, 0)],
    [(0, 0), (31, -1), (52, 0), (73, 1), (96, 0)],
    [(0, 0), (18, 1), (41, 0), (87, -1)],
    [(0, -1), (27, 0), (60, 1), (78, 0)],
    [(0, 0), (35, 1), (55, 0), (81, -1), (94, 0)],
    [(0, 0), (22, -1), (48, 0), (71, 1)],
    [(0, 1), (30, 0), (64, -1), (85, 0)],
    [(0, 0), (40, -1), (57, 0), (76, 1)],
]
# gaps in a course line (the butt sits flat): (course, x0, x1)
GAPS = [(1, 23, 26), (2, 70, 72), (3, 36, 38), (4, 85, 88), (5, 15, 17), (6, 56, 58),
        (7, 28, 31), (8, 90, 92), (9, 44, 46), (10, 64, 67), (11, 33, 35), (12, 75, 77),
        (13, 50, 52), (14, 38, 40), (2, 22, 24), (6, 92, 94), (9, 13, 15)]
# shingle widths per course (left to right, starting at a hand offset)
WIDTHS = [
    (-3, [6, 7, 5, 8, 6, 7, 6, 5, 8, 7, 6, 7, 5, 6, 8, 7, 6, 5, 7]),
    (-5, [7, 5, 8, 6, 7, 6, 8, 5, 7, 6, 7, 8, 6, 5, 7, 6, 8, 7]),
    (-1, [5, 7, 6, 8, 5, 7, 6, 7, 8, 6, 5, 7, 6, 8, 7, 5, 6, 7]),
    (-6, [8, 6, 7, 5, 7, 8, 6, 6, 7, 5, 8, 6, 7, 6, 5, 7, 8, 6]),
    (-2, [6, 8, 5, 7, 6, 7, 5, 8, 6, 7, 6, 5, 8, 7, 6, 7, 5, 6]),
    (-4, [7, 6, 8, 6, 5, 7, 8, 6, 7, 5, 7, 6, 8, 5, 7, 6, 7, 8]),
    (0, [5, 8, 6, 7, 7, 5, 6, 8, 6, 7, 5, 8, 6, 7, 6, 5, 8, 6]),
    (-7, [8, 5, 7, 6, 8, 6, 5, 7, 7, 6, 8, 5, 6, 7, 8, 6, 7, 5]),
    (-3, [6, 7, 7, 5, 8, 6, 7, 5, 6, 8, 7, 6, 5, 7, 6, 8, 5, 7]),
    (-5, [7, 6, 5, 8, 6, 7, 8, 6, 5, 7, 6, 7, 8, 5, 7, 6, 6, 8]),
    (-1, [6, 8, 7, 5, 7, 6, 5, 8, 7, 6, 7, 5, 6, 8, 6, 7, 8, 5]),
    (-6, [8, 6, 5, 7, 8, 5, 7, 6, 7, 8, 5, 6, 7, 6, 8, 7, 5, 6]),
    (-2, [5, 7, 8, 6, 6, 7, 5, 8, 6, 5, 8, 7, 6, 7, 5, 6, 8, 7]),
    (-4, [7, 5, 6, 8, 7, 6, 8, 5, 6, 7, 7, 5, 8, 6, 7, 5, 6, 8]),
    (-7, [6, 8, 7, 6, 5, 8, 6, 7, 5, 7, 8, 6, 5, 7, 6, 8, 7, 6]),
    (-2, [8, 6, 5, 7, 6, 8, 7, 5, 8, 6, 7, 6, 5, 8, 7, 6, 5, 7]),
]
# one tone per shingle, eave course first: g lit oak, f warm oak, a shade oak, d old dark,
# n newer (a step browner), s and l silver (set by the patches below)
TONES = [
    "fffdfaffdfffafdffaf", "ffdfffafffdfaffff", "fafffdfffafffdfff", "ffafffffdffffafff",
    "fffgfffaffffgffff", "ffgfffffgffaffgff", "fgfffgffgfffgfffg", "gffgfnfgfffgffgfg",
    "fgfgfffgfgfffgfgf", "gfgfnfgfffgfgffgg", "fgffgfgfgffgfgfgf", "gfgfgffgfgfgffgfg",
    "fgfgnfgfgfgfgfgf", "gfgfgfgffgfgfgfgg", "gfgggfgfgfgggfgf", "ggfgfgggfgfgfggf",
]
TONE = {"g": ("bark", 6), "f": ("bark", 5), "a": ("bark", 4), "d": ("timber", 2),
        "n": ("siding", 5), "s": ("timber", 3), "l": ("timber", 4)}
# weathered silver patches (centre x, centre y, half width, half height): a shingle whose
# centre falls inside one is silver; light silver above row 32
PATCHES = [(36, 22, 11, 5), (74, 19, 9, 4), (86, 40, 10, 6), (24, 45, 8, 7), (48, 34, 7, 4),
           (68, 58, 6, 5), (95, 64, 6, 6), (14, 66, 7, 5), (61, 28, 5, 3)]


def course_lines():
    """tops[k][x]: the top row (the course line) of course k at column x, k 0 the eave's."""
    tops, y = [], EAVE + 1
    for k, h in enumerate(HEIGHTS):
        y -= h
        row = np.zeros(W, int)
        for x in range(W):
            shift = [s for (x0, s) in WANDER[k] if x0 <= x][-1]
            row[x] = y + shift
        tops.append(row)
    return tops


TOPS = course_lines()


def joints_of(k):
    off, ws = WIDTHS[k]
    js, x = [], off
    for w in ws:
        x += w
        js.append(x)
    return js


JOINTS = [joints_of(k) for k in range(len(HEIGHTS))]


def front_tone(k, j, x0, x1, y0, y1):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for (px_, py_, hw, hh) in PATCHES:
        if ((cx - px_) / hw) ** 2 + ((cy - py_) / hh) ** 2 <= 1:
            return TONE["l" if cy < 32 else "s"]
    t = TONES[k]
    return TONE[t[min(j, len(t) - 1)]]


def paint_front(img, mask):
    for y, x in zip(*np.nonzero(mask)):
        k = next((k for k in range(len(HEIGHTS)) if TOPS[k][x] <= y), None)
        if k is None:
            k = len(HEIGHTS) - 1
        js = JOINTS[k]
        j = sum(1 for v in js if v <= x)
        x0 = js[j - 1] if j else WIDTHS[k][0]
        x1 = js[j] if j < len(js) else W
        y0 = TOPS[k][x]
        y1 = TOPS[k - 1][x] - 1 if k else EAVE
        body = front_tone(k, j, x0, x1, y0, y1)
        dark = ("timber", 1) if y > 58 else ("timber", 2)
        out = body
        gap = any(g[0] == k and g[1] <= x <= g[2] for g in GAPS)
        if y == y0 and not gap and k < len(HEIGHTS) - 1:
            out = ("timber", 1) if body in (("timber", 2), ("bark", 4)) else dark
        elif x == x0 and y0 < y <= y0 + 2:
            out = ("timber", 1) if body == ("timber", 2) else dark      # the joint tick
        elif y == y1 and x != x0 and body == ("bark", 5) and (x - x0) % 7 == 1:
            out = ("bark", 6)                                           # a lit butt corner
        img[y, x] = c(*out)


# ================================================================= 3: the hips
# hip courses: widths counted from the silhouette inward
HIP_W = [3, 3, 2, 3, 3]
# joint rows per hip course (ticks under each course line), left hip; the right hip mirrors
HIP_J = [[17, 24, 31, 37, 44, 50, 57, 63, 70], [20, 27, 34, 40, 47, 53, 60, 67, 74],
         [15, 23, 29, 36, 42, 49, 55, 62, 69], [26, 33, 39, 46, 52, 59, 65, 72],
         [38, 44, 51, 58, 64, 71]]
HIP_T = ["gfsgfgfsgf", "fgfgsffgfg", "gsfgfgfsgf", "fgfgfsfgfg", "gfgfsgfgfg"]


def hip_course(d):
    acc = 0
    for k, w in enumerate(HIP_W):
        if d < acc + w:
            return k, d - acc
        acc += w
    return len(HIP_W) - 1, d - acc + w


def paint_hips(img, left, right):
    for side, mask in ((-1, left), (1, right)):
        for y, x in zip(*np.nonzero(mask)):
            e = xo(y) if side < 0 else W - 1 - xo(y)
            d = (x - e) * -side                     # distance in from the silhouette
            k, q = hip_course(d)
            w = HIP_W[min(k, len(HIP_W) - 1)]
            hi = q == w - 1                         # the course's high side (the line)
            j = sum(1 for v in HIP_J[k] if v <= y)
            if side < 0:
                body = TONE[HIP_T[k][min(j, len(HIP_T[k]) - 1)].replace("s", "l")
                            if y < 32 else HIP_T[k][min(j, len(HIP_T[k]) - 1)]]
                line = ("timber", 2)
            else:
                body, line = ("timber", 2), ("timber", 1)
            out = body
            if hi and d > 0:
                out = line
            elif y in HIP_J[k] and q >= w - 2:
                out = line
            img[y, x] = c(*out)


def paint_cappings(img, cap_l, cap_r):
    for y in range(RIDGE[1] + 1, EAVE + 1):
        a = arris(y)
        b = W - 1 - a
        joint = (y - 13) % 8 == 7
        for x, s in ((a - 1, 5), (a, 3)):
            if cap_l[y, x]:
                img[y, x] = c("siding", 2 if joint and s == 3 else (4 if joint else s))
        if cap_l[y, a + 1]:
            img[y, a + 1] = c("timber", 1)          # its shadow on the front plane
        for x, s in ((b, 4), (b + 1, 2)):
            if cap_r[y, x]:
                img[y, x] = c("siding", 1 if joint and s == 2 else (3 if joint else s))
        if cap_r[y, b + 2]:
            img[y, b + 2] = c("timber", 0)          # the capping's edge on the shade hip


# ================================================================= 4: the cross gable
GP_W = [3, 4, 3, 4, 3, 4, 3, 4]     # the gable planes' courses from the ridge outward
GP_J = [[38, 44, 51, 57], [36, 42, 48, 55, 61], [41, 47, 53, 60, 66], [39, 45, 52, 58, 64, 70],
        [43, 50, 56, 63, 69], [47, 54, 60, 67, 73], [51, 58, 64, 71], [55, 62, 68, 75]]
GP_T = ["gfgs", "fgsfg", "gfgfs", "fsgfgf", "gfgfg", "fgfsgf", "gfgf", "fgfg"]
# the loft door, the beam, the pulley
LOFT = (50, 60, 61, 73)            # x0, y0 (head), x1, y1 (the door's foot); sill rows 74, 75
BEAM = (53, 53, 58, 58)            # x0, y0, x1, y1 (end grain's foot)
PULLEY = [  # stone steps over (54, 59)
    "..0..",
    ".040.",
    "04310",
    "03210",
    ".010.",
]
STRUTS = (((40, 75), 1), ((71, 75), -1))


def gp_course(d):
    acc = 0
    for k, w in enumerate(GP_W):
        if d < acc + w:
            return k, d - acc
        acc += w
    return len(GP_W) - 1, 0


def paint_gable(img):
    # the planes
    for x in range(36, 77):
        lit = x < GC
        d = int(abs(x - GC) - 0.5) - 1             # 0 at the gable's ridge capping's side
        for y in range(gtop(x) + 1, YB[x] - VERGE):
            if x in (54, 55, 56, 57):
                continue
            k, q = gp_course(max(0, d))
            j = sum(1 for v in GP_J[k] if v <= y)
            if lit:
                body = TONE[GP_T[k][min(j, len(GP_T[k]) - 1)]]
                line = ("timber", 2)
            else:
                body, line = ("timber", 2), ("timber", 1)
            out = body
            if q == 0 and d > 0:
                out = line
            elif y in GP_J[k] and q <= 1:
                out = line
            img[y, x] = c(*out)
        t = gtop(x)                                 # the valley
        if t >= RIDGE[1]:
            img[t, x] = c("timber", 0)
            img[t + 1, x] = c("timber", 1)
    # the gable's ridge capping back from the apex
    for y in range(gtop(56) + 1, YB[56] - VERGE):
        for x, s in ((54, 5), (55, 4), (56, 3), (57, 1)):
            img[y, x] = c("siding", s)
    for y in range(gtop(56) + 3, YB[56] - VERGE, 5):
        img[y, 55:57] = c("siding", 2)
    # the verge: stacked shingle ends, a tick every third column
    for x in range(31, 82):
        if x in YB:
            v = YB[x] - VERGE
        else:
            v = YB[35] - VERGE + round(1.6 * (35 - x)) if x < 35 else \
                YB[77] - VERGE + round(1.6 * (x - 77))
        lit = x < GC
        for r in range(VERGE):
            y = v + r
            if y > 79:
                break
            s = ((("bark", 6), ("bark", 5), ("timber", 0)) if lit else
                 (("bark", 5), ("bark", 4), ("timber", 0)))[r]
            if r == 1 and x % 3 == 0:
                s = ("timber", 2) if lit else ("timber", 1)
            img[y, x] = c(*s)
    # clear the old gable wall details to limewash (the old door, beam, pulley, rope, board
    # shade); the struts are redrawn below
    for x in range(36, 77):
        for y in range(YB[x] + BOARD, 77):
            r = rs(img, x, y)[0]
            if r in ("siding", "limewash", "stone", "linen", "bark", "timber"):
                img[y, x] = c("limewash", 5)
    # the bargeboard: four rows, a scalloped lower edge (lobes) with a drop at each cusp,
    # outlined against the limewash, its shadow under it
    for x in range(36, 77):
        lit = x < GC
        b0 = YB[x]
        p = (55 - x) % 4 if lit else (x - 56) % 4
        lobe = 0 if abs(x - GC) < 2 else (0, 2, 3, 2)[p]
        face = (5, 4, 3, 3) if lit else (3, 2, 2, 2)
        foot = b0 + BOARD + lobe                    # the first row under the board
        for y in range(b0, min(foot, 77)):
            r = y - b0
            img[y, x] = c("siding", face[min(r, 3)] if r < BOARD else face[2])
        if p == 0 and abs(x - GC) >= 2:             # the drop
            for r, s in enumerate((4 if lit else 2, 3 if lit else 1, 0)):
                if foot + r < 77:
                    img[foot + r, x] = c("siding", s)
            foot += 3
        elif foot < 77:
            img[foot, x] = c("siding", 0)
            foot += 1
        if lobe == 0 and foot < 77 and rs(img, x, foot)[0] == "limewash":
            img[foot, x] = c("limewash", 3)         # a touch of shade at the cusps
    # the hoist beam
    bx0, by0, bx1, by1 = BEAM
    for y in range(by0, by1 + 1):
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1) or y == by1:
                s = ("siding", 0)
            elif y == by1 - 3:
                s = ("siding", 5)                            # the lit arris
            elif y >= by1 - 2:
                s = ("bark", ((6, 6, 5, 5), (5, 4, 4, 4))[y - (by1 - 2)][x - bx0 - 1])
            else:
                s = ("siding", (4, 3, 3, 2)[x - bx0 - 1])   # the top face
            img[y, x] = c(*s)
    for y in range(by0 + 1, LOFT[1]):                     # its shadow on the wall, down right
        for dx in (1, 2, 3):
            if rs(img, bx1 + dx, y)[0] == "limewash" and dx <= 1 + (y - by0) // 3:
                img[y, bx1 + dx] = c("limewash", 1 if dx < 3 else 2)
    # the struts from the tie beam into the corners
    for (fx, fy), d in STRUTS:
        for k in range(6):
            x, y = fx + d * k, fy - k
            img[y, x] = c("siding", 4 if d > 0 else 3)
            img[y, x + d] = c("siding", 2 if d > 0 else 1)
            if rs(img, x + 1, y + 1)[0] == "limewash":
                img[y + 1, x + 1] = c("limewash", 3)
    # the loft door: frame, two ledged leaves, the beam's shadow on the head, a lit sill
    x0, y0, x1, y1 = LOFT
    for y in range(y0 - 1, y1 + 3):
        for x in range(x0 - 1, x1 + 2):
            if y == y0 - 1 or x in (x0 - 1, x1 + 1):
                s = ("siding", 0)                           # the opening's dark edge
            elif y == y0:
                s = ("siding", 5)                           # the head
            elif x == x0:
                s = ("siding", 4)
            elif x == x1:
                s = ("siding", 2)
            elif y == y1 + 1:
                s = ("siding", 6)                           # the sill, lit
            elif y == y1 + 2:
                s = ("siding", 1)
            elif y == y0 + 1:
                s = ("siding", 0)                           # the head's shadow on the boards
            elif x == 56:
                s = ("siding", 0)                           # the meeting stiles
            else:
                k = (x - x0 - 1) % 3 if x < 56 else (x - 57) % 3
                s = ("siding", 1) if k == 0 else ("siding", 3 if k == 1 else 2)
            img[y, x] = c(*s)
    for ly in (y0 + 4, y1 - 2):                            # the ledges
        img[ly, x0 + 1:56] = c("siding", 4)
        img[ly, 57:x1] = c("siding", 4)
        img[ly + 1, x0 + 1:56] = c("siding", 1)
        img[ly + 1, 57:x1] = c("siding", 1)
    for hy in (y0 + 4, y1 - 2):                            # strap hinge ends on the jambs
        img[hy, x0 + 1:x0 + 3] = c("stone", 3)
        img[hy, x1 - 2:x1] = c("stone", 3)
    for x in range(x0 - 1, x1 + 3):                        # the sill's shadow
        if rs(img, x, y1 + 3)[0] == "limewash":
            img[y1 + 3, x] = c("limewash", 2)
    for x in range(55, 61):                                # the beam's shadow on the head
        img[y0, x] = c("siding", 2)
    # the pulley, the rope, the hook
    for dy, row in enumerate(PULLEY):
        for dx, ch in enumerate(row):
            if ch != ".":
                img[59 + dy, 54 + dx] = c("stone", int(ch))
    for y in range(64, 69):
        img[y, 57] = c("linen", 3)
        img[y, 58] = c("siding", 0)
    for x, y, s in ((57, 69, 3), (57, 70, 2), (56, 71, 2), (57, 71, 0), (55, 70, 3)):
        img[y, x] = c("stone", s)


# ================================================================= the summer roof
def summer(seed):
    img = seed.copy()
    sil = np.zeros((H, W), bool)
    for y in range(RIDGE[0], PLATE):
        e = xo(y)
        sil[y, e:W - e] = True
    # the gable zone: plane, verge, board and wall below (columns 36 to 76)
    gable = np.zeros((H, W), bool)
    for x in range(36, 77):
        gable[gtop(x):PLATE, x] = True
    # the tie beam and the wall plate rows stay the seed's under the gable
    keep = np.zeros((H, W), bool)
    keep[77:PLATE, 36:77] = True
    for y in range(PLATE):
        for x in range(W):
            if not sil[y, x] and not keep[y, x]:
                img[y, x] = 0
    left = np.zeros((H, W), bool)
    right = np.zeros((H, W), bool)
    cap_l = np.zeros((H, W), bool)
    cap_r = np.zeros((H, W), bool)
    front = np.zeros((H, W), bool)
    for y in range(RIDGE[1] + 1, EAVE + 1):
        a = arris(y)
        b = W - 1 - a
        for x in range(W):
            if not sil[y, x] or (gable[y, x] and y >= gtop(x)):
                continue
            if x < a - 1:
                left[y, x] = True
            elif x > b + 1:
                right[y, x] = True
            elif x <= a:
                cap_l[y, x] = True
            elif x >= b:
                cap_r[y, x] = True
            else:
                front[y, x] = True
    paint_front(img, front)
    paint_hips(img, left, right)
    paint_cappings(img, cap_l | front, cap_r | right)   # shadows fall on front and hip
    for y in range(RIDGE[0], RIDGE[1] + 1):                # the ridge capping
        e = xo(y)
        for x in range(e, W - e):
            img[y, x] = c("siding", (0, 5, 4, 3, 1)[y - RIDGE[0]])
        img[y, e] = c("siding", (0, 3, 2, 2, 1)[y - RIDGE[0]])     # the end, chamfered
        img[y, W - 1 - e] = c("siding", (0, 2, 1, 1, 0)[y - RIDGE[0]])
    for x in range(30, 84, 9):
        img[RIDGE[0] + 1:RIDGE[0] + 4, x] = c("siding", 2)
    for x in range(W):                                     # the eave: fascia and underside
        if 36 <= x <= 76:
            continue
        if sil[78, x]:
            img[78, x] = c("bark", 3)
        if sil[79, x]:
            img[79, x] = c("timber", 0)
    paint_gable(img)
    # the outline against the sky
    out = img.copy()
    for y in range(PLATE):
        for x in range(W):
            if not img[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < W and 0 <= yy < H) or img[yy, xx] == 0:
                    out[y, x] = c("timber", 0)
                    break
    out[RIDGE[0]:RIDGE[1] + 1] = np.where(img[RIDGE[0]:RIDGE[1] + 1] > 0,
                                          out[RIDGE[0]:RIDGE[1] + 1], 0)
    # the finial on the verge's apex, over the outline
    fy = YB[56] - VERGE - 3
    for dy, row in enumerate(["53.", "52.", "530", ".0."]):
        for dx, ch in enumerate(row):
            if ch != ".":
                out[fy + dy, 55 + dx] = c("siding", int(ch))
    return out, left, right, cap_l, cap_r, front


# ================================================================= 5: winter
# the snow's lower edge on the front plane and the hips per column (hand written, ragged)
EDGE = [63, 64, 63, 65, 64, 62, 63, 65, 66, 64, 63, 64, 66, 65, 63, 62, 64, 65, 64, 66,
        67, 65, 64, 63, 65, 66, 64, 65, 63, 64, 66, 65, 64, 63, 65, 64, 62, 63, 65, 64,
        66, 65, 63, 64, 65, 63, 62, 64, 66, 65, 64, 63, 65, 66, 64, 63, 64, 65, 63, 62,
        64, 66, 65, 63, 64, 65, 66, 64, 63, 65, 64, 62, 63, 64, 66, 65, 64, 63, 65, 66,
        64, 65, 63, 62, 64, 65, 64, 66, 65, 63, 64, 65, 63, 64, 66, 64, 63, 65, 64, 62,
        63, 65, 64, 66, 65, 63, 64, 65, 66, 64, 63, 64]
DRIPS = [(9, 2), (17, 3), (28, 2), (44, 1), (83, 2), (91, 3), (99, 2), (104, 1)]
STAMP = {
    "A": [".7777.", "776667", "066660", "100001", ".1111."],
    "B": [".777.", "06660", "10001", ".111."],
    "C": [".77.", "0660", ".11."],
}
LUMPS = [(30, 30, "A"), (46, 22, "B"), (66, 32, "A"), (80, 24, "B"), (38, 46, "B"),
         (76, 46, "A"), (25, 55, "C"), (87, 56, "C"), (56, 18, "C"), (17, 37, "C")]
CREST = [(28, 37), (47, 58), (69, 80)]


def winter(summ, wbase, left, right, cap_l, cap_r, front):
    out = wbase.copy()
    out[:PLATE] = summ[:PLATE]
    a = summ

    def outline(x, y):
        return a[y, x] == c("timber", 0) and any(
            not (0 <= x + dx < W and 0 <= y + dy < H) or a[y + dy, x + dx] == 0
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    snow = np.zeros((H, W), bool)
    for y in range(RIDGE[1] + 1, EAVE + 1):
        for x in range(W):
            if (front | left | right | cap_l | cap_r)[y, x] and y <= EDGE[x] and \
                    not outline(x, y):
                snow[y, x] = True
    for x0, n in DRIPS:
        e = EDGE[x0]
        for i in range(1, n + 1):
            if front[e + i, x0] or left[e + i, x0] or right[e + i, x0]:
                snow[e + i, x0] = True
    for y, x in zip(*np.nonzero(snow)):
        e = EDGE[x]
        if right[y, x] or cap_r[y, x] and x > W - 1 - arris(y):
            s = 1 if y < e else 0                       # the shade hip: steps 0 to 2
        elif cap_r[y, x]:
            s = 6
        elif left[y, x] or cap_l[y, x]:
            s = 7 if y < e else 5
        else:
            s = 7 if y < RIDGE[1] + 4 else (6 if y < e - 1 else 5)
        if y > e:
            s = 5 if not right[y, x] else 0             # the drips
        out[y, x] = c("lawn", s)
    for y, x in zip(*np.nonzero(front | left | right)):
        if not snow[y, x] and y == EDGE[x] + 1 and (y - 1 < 0 or snow[y - 1, x]):
            out[y, x] = c("timber", 0 if right[y, x] else 1)   # the snow's shadow
    for x0, y0, k in LUMPS:
        for dy, row in enumerate(STAMP[k]):
            for dx, ch in enumerate(row):
                x, y = x0 + dx, y0 + dy
                if ch != "." and snow[y, x] and front[y, x]:
                    out[y, x] = c("lawn", int(ch))
    # the ridge: snow on the capping, a crest standing above it in three places
    for y in range(RIDGE[0] + 1, RIDGE[1] + 1):
        e = xo(y)
        for x in range(e + 1, W - 1 - e):
            out[y, x] = c("lawn", (7, 7, 6, 1)[y - RIDGE[0] - 1])
    for x0, x1 in CREST:
        for x in range(x0, x1 + 1):
            out[RIDGE[0] - 1, x] = c("timber", 0)
            out[RIDGE[0], x] = c("lawn", 7)
        out[RIDGE[0], x0 - 1] = out[RIDGE[0], x1 + 1] = c("timber", 0)
    # the gable planes, its ridge capping, the verge's lip
    for x in range(36, 77):
        lit = x < GC
        for y in range(gtop(x) + 1, YB[x] - VERGE):
            if outline(x, y):
                continue
            if x in (54, 55, 56):
                out[y, x] = c("lawn", 7)
            elif x == 57:
                out[y, x] = c("lawn", 1)
            else:
                out[y, x] = c("lawn", 6 if lit else 1)
        if gtop(x) >= RIDGE[1]:
            out[gtop(x), x] = c("lawn", 0)              # the valley as a shade crease
            out[gtop(x) + 1, x] = c("lawn", 1 if not lit else 5)
        v = YB[x] - VERGE
        out[v, x] = c("lawn", 7 if lit else 2)          # the lip on the verge
        out[v + 1, x] = c("lawn", 5 if lit else 1)
        if x % 5 == 2 and v + 3 < YB[x] + BOARD:
            out[v + 2, x] = c("lawn", 5 if lit else 0)  # a lump hanging over the board
    fy = YB[56] - VERGE - 3
    out[fy, 55] = c("lawn", 7)
    # caps: the beam, the loft sill, the tie beam, the struts
    bx0, by0, bx1, by1 = BEAM
    for y in range(by0, by1 - 2):
        out[y, bx0 + 1:bx1 - 1] = c("lawn", 7)
        out[y, bx1 - 1] = c("lawn", 1)
    out[by0 - 1, bx0 + 1:bx1] = c("timber", 0)
    x0, y0, x1, y1 = LOFT
    out[y1 + 1, x0 - 1:x1 + 2] = c("lawn", 7)
    out[y1, x0 - 1] = out[y1, x1 + 1] = c("lawn", 6)
    for x in range(36, 77):
        if rs(out, x, 77) == ("siding", 5):
            out[77, x] = c("lawn", 7)
    for (fx, fy_), d in STRUTS:
        for k in range(1, 6):
            out[fy_ - k - 1, fx + d * k] = c("lawn", 7) if d > 0 else c("lawn", 5)
    return out


def main():
    os.makedirs(BUILD, exist_ok=True)
    for name, keep in zip(NAMES, SEED):
        if not os.path.exists(keep):
            shutil.copyfile(os.path.join(HERE, name), keep)
    seed = [px.read_indexed(p) for p in SEED]
    summ, left, right, cap_l, cap_r, front = summer(seed[0])
    summ[PLATE:] = seed[0][PLATE:]
    wint = winter(summ, seed[1], left, right, cap_l, cap_r, front)
    opened = seed[2].copy()
    opened[:PLATE] = summ[:PLATE]
    w_open = seed[3].copy()
    w_open[:PLATE] = wint[:PLATE]
    for img, name in zip((summ, wint, opened, w_open), NAMES):
        px.write_indexed(img, os.path.join(HERE, name))
    print("wrote objects/" + ", ".join(NAMES))


if __name__ == "__main__":
    main()

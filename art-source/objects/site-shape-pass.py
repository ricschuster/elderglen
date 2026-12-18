#!/usr/bin/env python3
"""site-shape-pass: the F5m shape pass on the building site pictures (note 137, ruling 10).

Reads the four F5l seed pictures at commit bc1f608c with `git show` (so a rerun never applies an
edit twice), redraws what read wrong and writes objects/site-{coop,barn,stable,silo}.png and their
-winter siblings. Sizes, anchors, footprints, openings and palette unchanged (site-spec.json).

  1. Plinths: rounded fieldstones set one by one (FRONT), as on the finished buildings.
  2. Back course: a low wall further back, lit on top, with an uneven foot in the bare
     earth of its trench (BACK, EARTH).
  3. Barn: the plank stack lies lengthwise on bearers (STACKS).
  4. Coop: the hat's post is the other pen post's twin, the hat has a brim and a crown (HAT).
  5. Silo: round hoops (front halves lit and before the poles, back halves dark and behind), the
     ring's inner wall and earth floor, the pile on the ground before the ring.
  6. Timbers: edge steps (NICKS), grain, knots (GRAIN, KNOTS) and cut joints (SEATS).
  7. Winter: the new summer pictures under hand listed snow (SNOW), a digit of depth a column.

Frozen since the F5n review fixes (site-review-fix.py), which loads its helpers; the PNGs are the
source, and a run here would write the F5m pictures over them.
Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/site-shape-pass.py
"""
import io
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

REV = "bc1f608c"                                    # the F5l seed
INV = {v: k for k, v in px.INDEX_OF.items()}


def c(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def load(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}.png"],
                         cwd=HERE, check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


def ramp(v):
    return INV[v][0] if v else ""


# ================================================================= the stones
# a stone: x, y, width, height, tone. Its corners are knocked off, its top edge is lit, its right
# and lower edges are in shade; the joints between stones are stone 1, the outline stone 0.
FRONT = {
    "coop": (
        # left of the door, x 0 to 16
        (1, 68, 6, 4, 3), (8, 68, 4, 3, 2), (13, 68, 3, 4, 3),
        (1, 73, 3, 2, 2), (5, 73, 5, 2, 3), (8, 72, 4, 1, 2), (11, 73, 5, 2, 2),
        # right of the door, x 33 to 63
        (34, 68, 4, 3, 3), (39, 68, 7, 4, 3), (47, 69, 4, 2, 2), (52, 68, 5, 4, 3), (58, 68, 5, 3, 2),
        (34, 72, 4, 3, 2), (39, 73, 4, 2, 2), (44, 73, 6, 2, 3), (47, 72, 4, 1, 2), (51, 73, 5, 2, 2),
        (57, 72, 6, 3, 3)),
    "barn": (
        (1, 95, 5, 4, 3), (7, 95, 6, 3, 3), (14, 95, 2, 4, 2),
        (1, 100, 7, 3, 2), (7, 99, 5, 1, 2), (9, 100, 4, 3, 3), (14, 100, 2, 3, 2),
        (34, 95, 5, 3, 3), (34, 99, 5, 4, 2),
        (73, 95, 5, 4, 3), (79, 95, 8, 4, 3), (88, 96, 4, 2, 2), (93, 95, 6, 4, 3), (100, 96, 4, 3, 2),
        (105, 95, 6, 3, 3),
        (73, 100, 4, 3, 2), (78, 100, 5, 3, 3), (84, 100, 4, 3, 2), (88, 99, 4, 1, 2), (89, 101, 7, 2, 3),
        (97, 100, 5, 3, 2), (103, 100, 3, 3, 3), (105, 99, 6, 1, 2), (107, 101, 4, 2, 2)),
    "stable": (
        (1, 56, 5, 3, 4), (7, 56, 3, 3, 3),
        (54, 56, 4, 3, 4), (59, 56, 4, 3, 3)),
}
# the back course: each stone's lit top face is two rows, its front face under it; feet uneven
BACK = {
    "coop": ((9, 47, 6, 4, 3), (16, 46, 8, 5, 2), (25, 47, 5, 5, 3), (40, 46, 7, 5, 3),
             (48, 47, 6, 4, 2)),
    "barn": ((9, 67, 5, 5, 2), (24, 67, 8, 5, 3), (40, 67, 7, 4, 2), (48, 66, 9, 6, 3),
             (58, 67, 5, 5, 2), (64, 66, 7, 5, 3), (79, 67, 6, 5, 3), (86, 66, 8, 5, 2), (95, 67, 7, 5, 3)),
    "stable": ((9, 38, 6, 5, 2), (16, 37, 8, 6, 3), (25, 38, 5, 4, 2), (31, 38, 7, 5, 3),
               (39, 37, 6, 5, 2), (46, 38, 8, 5, 3)),
}


# bare earth of the footing trench under the back course, uneven: row, first and last column
EARTH = {
    "coop": ((51, 9, 30), (52, 9, 19), (52, 22, 31), (53, 12, 16), (51, 40, 54), (52, 41, 52), (53, 46, 50)),
    "barn": ((71, 9, 32), (72, 9, 23), (72, 26, 32), (73, 11, 13), (73, 27, 30), (71, 40, 71), (72, 41, 57),
             (72, 60, 70), (73, 46, 54), (73, 63, 66), (71, 79, 102), (72, 79, 91), (72, 94, 102),
             (73, 82, 87)),
    "stable": ((43, 9, 54), (44, 9, 30), (44, 35, 54), (45, 38, 41), (45, 47, 52)),
}


def body(stones):
    """{(x, y): step} of the stones, corners off."""
    p = {}
    for x, y, w, h, t in stones:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                corner = xx in (x, x + w - 1) and yy in (y, y + h - 1)
                if corner and w > 3 and h > 2 and (xx, yy) != (x, y + h - 1):
                    continue
                s = t
                if yy == y and xx < x + w - 1:
                    s = min(4, t + 1)
                elif h > 2 and (yy == y + h - 1 or xx == x + w - 1):
                    s = t - 1
                p[xx, yy] = max(1, s)
    return p


def masonry(stones, line=0):
    """The stones with joints between them and a dark line round the whole."""
    p = body(stones)
    mass = {(x + i, y + j) for x, y in p for i in (-1, 0, 1) for j in (-1, 0, 1)}
    for x, y in mass - set(p):
        rim = any((x + i, y + j) not in mass for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        p[x, y] = line if rim else 1
    return p


def back_wall(a, name):
    stones = BACK[name]
    p = masonry(stones, line=1)
    for x, y, w, h, t in stones:
        for xx in range(x, x + w):
            p[xx, y] = 4 if xx < x + w - 2 else 3               # the top face
            p[xx, y + 1] = 3
            if h > 4:
                p[xx, y + 2] = 2
        for xx in (x - 1, x, x + w - 1, x + w):                 # the foot breaks into the grass
            p.pop((xx, y + h), None)
    paint(a, p, "stone", behind=True)
    for y, x0, x1 in EARTH[name]:
        paint(a, {(x, y): 4 if x < x1 else 3 for x in range(x0, x1 + 1)}, "soil", behind=True)


def paint(a, p, rmp, behind=False):
    for (x, y), s in p.items():
        if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and not (behind and a[y, x]):
            a[y, x] = c(rmp, s)


# ================================================================= the timbers
def box(a, p, line=1):
    """Paint {(x, y): siding step} with a dark line round it."""
    for x, y in p:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + i, y + j) not in p and 0 <= x + i < a.shape[1] and 0 <= y + j < a.shape[0]:
                a[y + j, x + i] = c("siding", line)
    for (x, y), s in p.items():
        a[y, x] = c("siding", s)


def post(a, x0, x1, y0, y1, back=0):
    box(a, {(x, y): (7 if y == y0 + 1 and not back else 6 if x == x0 + 1 else 4 if x == x1 - 1 else 5)
            - back for x in range(x0 + 1, x1) for y in range(y0 + 1, y1)})


# an edge step: the outline moves one in. "L" and "R" edges: column, first and last row;
# "T" and "B" edges: row, first and last column
NICKS = {
    "coop": (("L", 2, 54, 59), ("R", 39, 47, 50), ("R", 61, 55, 63), ("R", 34, 21, 25),
             ("T", 36, 15, 21), ("B", 42, 44, 50), ("R", 95, 59, 64)),
    "barn": (("L", 2, 66, 73), ("R", 39, 82, 88), ("L", 72, 79, 88), ("R", 109, 67, 71), ("L", 53, 38, 43),
             ("T", 6, 35, 46), ("B", 12, 62, 68), ("B", 60, 83, 91), ("T", 54, 86, 97)),
    "stable": (("L", 2, 35, 40), ("R", 61, 45, 51), ("T", 1, 37, 45), ("B", 26, 26, 35),
               ("T", 20, 40, 45)),
}
# short grain marks: x, y, length, step, the way it runs: "v", "h", "/" or "\\"
GRAIN = {
    "coop": ((5, 45, 4, 4, "v"), (6, 62, 3, 4, "v"), (4, 56, 3, 4, "v"), (36, 55, 5, 4, "v"),
             (37, 44, 2, 4, "v"), (58, 46, 5, 4, "v"), (57, 60, 4, 4, "v"), (31, 15, 4, 4, "v"),
             (32, 29, 3, 4, "v"), (9, 40, 5, 4, "h"), (19, 39, 3, 3, "h"), (43, 40, 6, 4, "h"),
             (93, 53, 4, 4, "v"), (94, 69, 2, 3, "v"), (11, 27, 4, 4, "/"), (21, 18, 3, 4, "/"),
             (46, 21, 4, 3, "\\")),
    "barn": ((5, 66, 5, 4, "v"), (6, 84, 4, 4, "v"), (36, 63, 4, 4, "v"), (35, 83, 6, 4, "v"),
             (75, 68, 5, 4, "v"), (76, 89, 3, 4, "v"), (106, 53, 1, 4, "v"), (106, 75, 6, 4, "v"),
             (105, 64, 3, 4, "v"), (55, 33, 5, 4, "v"), (56, 50, 3, 4, "v"), (24, 9, 6, 4, "h"),
             (40, 10, 4, 4, "h"), (61, 8, 5, 4, "h"), (14, 57, 5, 4, "h"), (44, 56, 4, 4, "h"),
             (60, 57, 7, 4, "h"), (88, 57, 4, 3, "h"), (96, 58, 4, 4, "h"), (11, 33, 3, 4, "v"),
             (16, 19, 3, 4, "v"), (7, 45, 2, 4, "v"), (44, 40, 2, 4, "v"), (49, 32, 2, 4, "v"),
             (67, 41, 2, 3, "v")),
    "stable": ((5, 30, 4, 4, "v"), (4, 46, 5, 4, "v"), (58, 33, 5, 4, "v"), (57, 52, 2, 4, "v"),
               (12, 23, 4, 4, "h"), (27, 22, 6, 4, "h"), (45, 24, 5, 4, "h"), (23, 3, 5, 4, "h"),
               (39, 4, 5, 4, "h")),
}
KNOTS = {"coop": ((36, 48), (25, 39)), "barn": ((5, 76), (51, 9), (75, 81)), "stable": ((58, 43), (37, 23))}
# a post housed in a beam: the post's outer columns, the beam's edge row, the way in, the depth
SEATS = {
    "coop": ((2, 8, 42, -1), (33, 39, 42, -1), (55, 61, 42, -1), (29, 34, 36, 1)),
    "barn": ((2, 8, 60, -1), (33, 39, 60, -1), (72, 78, 60, -1), (103, 109, 60, -1), (53, 58, 54, 1),
             (53, 58, 12, -1)),
    "stable": ((2, 8, 26, -1), (55, 61, 26, -1), (11, 15, 6, -1), (48, 52, 6, -1)),
}
# peg heads: the seed's, and where they go now that the housings take their place
PEGS = {
    "coop": (((4, 39), (35, 39), (57, 39)), ((4, 38), (36, 38), (57, 38), (30, 40))),
    "barn": (((4, 57), (35, 57), (74, 57), (105, 57), (55, 9)),
             ((4, 56), (36, 56), (75, 56), (105, 56), (55, 8))),
    "stable": (((4, 23), (57, 23)), ((4, 22), (58, 22))),
}


def timbers(a, name):
    old, new = PEGS[name]
    for x, y in old:
        a[y, x] = a[y, x + 1] = a[y - 1, x] = c("siding", 5)
    for side, at, p0, p1 in NICKS[name]:
        for k in range(p0, p1 + 1):
            d = 1 if side in "LT" else -1
            for i, v in enumerate((0, c("siding", 1), c("siding", 6 if d > 0 else 4))):
                if side in "LR":
                    a[k, at + i * d] = v
                else:
                    a[at + i * d, k] = v
    for x0, x1, y, d in SEATS[name]:
        dark = INV[a[y + 8 * -d, x0 + 1]][1] < 6                # a back post keeps its own shade
        for k in range(3):
            for x in range(x0, x1 + 1):
                s = 1 if k == 2 or x in (x0, x1) else 6 if x == x0 + 1 else 4 if x == x1 - 1 else 5
                a[y + k * d, x] = c("siding", s - 1 if dark and s > 1 else s)
    for x, y, n, s, way in GRAIN[name]:
        for k in range(n):
            i, j = {"v": (0, 1), "h": (1, 0), "/": (1, -1), "\\": (1, 1)}[way]
            xx, yy = x + i * k, y + j * k
            assert ramp(a[yy, xx]) == "siding" and INV[a[yy, xx]][1] > 2, (name, x, y)
            a[yy, xx] = c("siding", s)
    for x, y in KNOTS[name]:
        a[y, x] = a[y, x + 1] = c("siding", 3)
        a[y + 1, x] = c("siding", 2)
        a[y + 1, x + 1] = c("siding", 3)
        a[y - 1, x] = c("siding", 4)
    for x, y in new:
        a[y, x] = a[y, x + 1] = c("siding", 2)
        a[y - 1, x] = c("siding", 7)


def end_grain(a, *runs):
    """A cut end: (x, y0, y1) pale wood with a heart line."""
    for x, y0, y1 in runs:
        for y in range(y0, y1 + 1):
            a[y, x] = c("siding", 7)
        a[(y0 + y1 + 1) // 2, x] = c("siding", 4)


# a stack, from the ground up: (left, right, top row, rows) of each board; the last is seen from above
STACKS = {
    "coop": ((65, 92, 65, 2), (67, 94, 62, 2), (66, 90, 59, 2), (68, 92, 55, 3)),
    "barn": ((44, 67, 90, 2), (43, 65, 87, 2), (45, 68, 84, 2), (44, 66, 80, 3)),
    "silo": ((27, 46, 91, 2), (26, 44, 88, 2), (27, 45, 84, 3)),
}


def stack(a, boards, bearers, base):
    for bx in bearers:
        box(a, {(x, y): 3 for x in range(bx, bx + 4) for y in (base - 1,)})
    for i, (x0, x1, y0, n) in enumerate(boards):
        top = i == len(boards) - 1
        p = {}
        for x in range(x0 + 1, x1):
            for y in range(y0 + 1, y0 + 1 + n):
                p[x, y] = 7 if x == x1 - 1 else 6 if top and y < y0 + n else 5 if top or y == y0 + 1 else 4
        box(a, p)


# the hat: rows from its crown down, cloth steps, "b" the band
HAT = (66, 36, ("....00000....",
                "...0233210...",
                "...0332210...",
                "...0bbbbb0...",
                ".00322222100.",
                "0332222221110",
                ".00000000000."))


def hat(a):
    x0, y0, rows = HAT
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != ".":
                a[y0 + j, x0 + i] = c("linen", 1) if ch == "b" else c("cloth", int(ch))


# ================================================================= the pictures
def strip_stone(a):
    a[np.vectorize(ramp)(a) == "stone"] = 0


def posts_down(a, posts, y, to):
    """The posts' feet run on behind the plinth's uneven top."""
    for x0, x1 in posts:
        a[y + 1:to + 1, x0:x1 + 1] = a[y, x0:x1 + 1]


def coop():
    a = load("site-coop")
    strip_stone(a)
    a[34:72, 64:96] = 0
    post(a, 70, 74, 41, 58)
    stack(a, STACKS["coop"], (68, 84), 70)
    post(a, 91, 95, 48, 75)
    hat(a)
    posts_down(a, ((2, 8), (33, 39), (55, 61)), 64, 69)
    timbers(a, "coop")
    end_grain(a, (1, 37, 41), (62, 37, 41))
    paint(a, masonry(FRONT["coop"]), "stone")
    back_wall(a, "coop")
    return a


def barn():
    a = load("site-barn")
    ladder = a[94:, 10:26].copy()
    strip_stone(a)
    a[74:100, 43:70] = 0
    posts_down(a, ((2, 8), (33, 39), (72, 78), (103, 109)), 91, 96)
    timbers(a, "barn")
    end_grain(a, (1, 55, 59), (110, 55, 59), (18, 7, 11), (71, 7, 11))
    paint(a, masonry(FRONT["barn"]), "stone")
    for y, x in zip(*np.nonzero(np.vectorize(ramp)(ladder) == "siding")):
        a[94 + y, 10 + x] = ladder[y, x]
    back_wall(a, "barn")
    stack(a, STACKS["barn"], (47, 60), 95)
    return a


def stable():
    a = load("site-stable")
    strip_stone(a)
    posts_down(a, ((2, 8), (55, 61)), 52, 57)
    timbers(a, "stable")
    end_grain(a, (1, 21, 25), (62, 21, 25), (6, 2, 5), (57, 2, 5))
    paint(a, masonry(FRONT["stable"]), "stone")
    for x, y in ((13, 46), (13, 47), (32, 46), (32, 47)):       # gaps in the stack's dark line
        a[y, x] = c("siding", 1)
    back_wall(a, "stable")
    return a


CX, RX = 23.5, 21.5
# the ring's stones laid flat, the ledge's top at row 0 (the left part a course higher, rows -5 to -1);
# each column then drops by the ring's curve
RING = ((3, -5, 6, 4, 3), (10, -5, 4, 4, 2), (15, -5, 4, 4, 3),
        (3, 0, 4, 3, 2), (8, 0, 7, 4, 3), (16, 0, 5, 3, 3), (22, 0, 8, 4, 3), (31, 0, 5, 3, 2), (37, 0, 8, 4, 2),
        (3, 4, 6, 4, 3), (10, 5, 5, 3, 2), (16, 4, 6, 4, 3), (23, 5, 5, 3, 2), (29, 5, 6, 3, 3), (36, 5, 4, 3, 2),
        (41, 5, 4, 3, 2),
        (3, 9, 4, 2, 2), (8, 9, 6, 2, 3), (15, 9, 4, 2, 2), (20, 9, 7, 2, 3), (28, 9, 4, 2, 2), (33, 9, 7, 2, 2),
        (41, 9, 4, 2, 2))
# the far side's inner wall: x, row from the rim's edge, width, height, tone
INNER = ((6, 3, 5, 3, 2), (12, 3, 7, 3, 2), (20, 3, 5, 3, 2), (26, 3, 8, 3, 2), (35, 3, 6, 3, 2),
         (10, 7, 6, 2, 1), (17, 7, 6, 2, 2), (24, 7, 7, 2, 1), (32, 7, 5, 2, 2))
SILO_NICKS = (("L", 3, 22, 27), ("R", 44, 20, 25), ("R", 8, 61, 66))
SILO_GRAIN = ((5, 6, 5), (6, 41, 4), (5, 62, 5), (41, 13, 4), (42, 40, 5), (41, 64, 4), (6, 24, 3))


def arc(x, e):
    return e * max(0.0, 1 - ((x - CX) / RX) ** 2) ** 0.5


def hoop(a, cy, front, x0=2, x1=45):
    """Half a hoop: the band between two ellipses, so it closes round the poles at its ends."""
    p = {}
    for x in range(x0 + 1, x1):
        hi = arc(x, 6)
        for k in range(3 if front else 2):
            y = int(round(cy + hi)) + k if front else int(round(cy - hi)) + k
            p[x, y] = (6, 5, 4)[k] - (x > 35) if front else 3 - k + (x < 14)
    cols = sorted({x for x, _ in p})
    for x in cols:                                              # close the steep ends
        for n in (x - 1, x + 1):
            if n in cols:
                ys, ns = [y for q, y in p if q == x], [y for q, y in p if q == n]
                for y in range(max(ys) + 1, min(ns)):
                    p[x, y] = 4 if front else 3
    box(a, p)


def silo():
    a = np.zeros_like(load("site-silo"))
    ring = masonry([(x, y + 20, w, h, t) for x, y, w, h, t in RING])
    drop = [int(round(arc(x, 6))) for x in range(48)]
    # inside: the earth floor, the far inner wall, the far rim's top face
    for x in range(3, 45):
        rim = 75 - drop[x]
        for y in range(rim, 76 + drop[x]):
            a[y, x] = c("soil", 3) if y > rim + 8 else c("stone", 1)
        a[rim - 1, x] = c("stone", 0)
        for k, s in ((0, 4), (1, 3)):
            a[rim + k, x] = c("stone", s - (x > 34))
    for (x, y), s in body(INNER).items():
        if y - 0 < 2 * drop[x]:
            a[75 - drop[x] + y, x] = c("stone", min(s, 2))
    for cy in (51, 32, 13):
        hoop(a, cy, False, 6, 31 if cy == 13 else 41)
    post(a, 21, 25, 4, 80, back=1)
    post(a, 3, 8, 0, 80)
    post(a, 39, 44, 8, 80)
    for side, at, p0, p1 in SILO_NICKS:
        d = 1 if side == "L" else -1
        for y in range(p0, p1 + 1):
            a[y, at] = 0
            a[y, at + d] = c("siding", 1)
            a[y, at + 2 * d] = c("siding", 6 if d > 0 else 4)
    for x, y, n in SILO_GRAIN:
        a[y:y + n, x] = c("siding", 4)
    for cy in (51, 32):
        hoop(a, cy, True)
    hoop(a, 13, True, 2, 20)
    end_grain(a, (19, 19, 21))
    for x, y in ((5, 54), (41, 54), (5, 35), (41, 35), (5, 16)):
        a[y + 1, x] = a[y + 1, x + 1] = c("siding", 2)
        a[y, x] = c("siding", 7)
    for (x, y), s in ring.items():
        yy = 75 + y - 20 + drop[min(44, max(3, x))]
        if 0 <= x < 48 and 0 <= yy < 96:
            a[yy, x] = c("stone", s - 1 if x > 34 and s > 2 else s)
    stack(a, STACKS["silo"], (29, 39), 95)
    for x, y, n in ((2, 93, 3), (13, 95, 2)):                   # shavings, as the seed's
        for k in range(n):
            a[y, x + k] = c("siding", 6 if k else 7)
    return a


# ================================================================= winter
# snow: first column, the row to look down from, a digit of depth for each column (0: bare). A pair
# (row, way) follows the silo ring's curve: 1 the near side, -1 the far side.
SNOW = {
    "coop": (
        (2, 0, "123223332233322333223223332332"), (32, 0, "22332222332223222122232212222211"),
        (10, 35, "1223322232221223321"), (35, 35, "12232223322112233221"),
        (41, 55, "1223322223221"), (66, 55, "0122333222322233223321221"),
        (92, 47, "232"), (66, 35, "1110222221110"),
        (0, 67, "12"), (9, 67, "2232211"), (40, 67, "122322122332221"), (62, 67, "21"),
        (9, 45, "1222122232211222211221"), (40, 45, "1222211"),
        (0, 75, "10110011101000110"), (33, 75, "1101110010111100010110011101101"), (1, 74, "0110000000011"),
        (36, 74, "110000000111000000001"), (17, 52, "1100011")),
    "barn": (
        (18, 5, "122332223332222332222122333222332222112233322233222321"),
        (3, 13, "3434344344343"), (23, 15, "455545"),
        (36, 14, "23323332333233322"), (59, 14, "222322223222322221"),
        (9, 53, "12221"), (26, 53, "122321"), (42, 53, "12233222121"), (59, 53, "12233223221"),
        (80, 53, "12233222332221122332221"), (104, 47, "23232"),
        (45, 79, "122332223332223322321"), (80, 76, "122232222332212232221"),
        (0, 94, "12"), (9, 94, "2321"), (79, 94, "122233222122332212233221"), (110, 94, "21"),
        (9, 65, "122221"), (26, 65, "122211"), (51, 65, "2223221122"), (79, 65, "122211222232221"),
        (0, 103, "1101100111010"), (33, 103, "0110110"), (72, 103, "1011100110111010001101110011011100101101"),
        (2, 102, "110000011"), (75, 102, "0110000001110000000000110000011"), (43, 73, "1100000011100")),
    "stable": (
        (6, 0, "1223322233322122233222332221122332222332223322212221"),
        (1, 20, "12233222332221222332222122332223322221223322233222122332222321"),
        (15, 42, "1223322332233221"), (40, 45, "122332223221"),
        (9, 36, "122221"), (16, 36, "12222112211221"), (34, 36, "1221222211222"),
        (0, 55, "12"), (9, 55, "21"), (53, 55, "12"), (62, 55, "21"),
        (0, 59, "01101110010"), (53, 59, "10111001101"), (20, 43, "110001")),
    "silo": (
        (4, 0, "2332"), (40, 7, "2322"), (22, 3, "222"),
        (9, 12, "12233222321"),
        (9, 31, "122332222321"), (21, 37, "23322"), (26, 31, "2233222332211"),
        (9, 50, "122322332221"), (21, 56, "22332"), (26, 50, "2322233222111"),
        (9, (74, -1), "122222221221"), (26, (74, -1), "2222122222211"),
        (2, (69, 1), "1222322332223221"), (18, (74, 1), "122332223322223322221222221"),
        (28, 84, "1223322333223221"),
        (5, (87, 1), "110011101001110011"), (26, 95, "110001101000110011011")),
}


def winter(a, name):
    out = a.copy()
    if name != "silo":                                          # the footing trench is snowed in
        out[np.vectorize(ramp)(a) == "soil"] = c("lawn", 5)
    for x0, y0, depths in SNOW[name]:
        for i, d in enumerate(depths):
            x, d = x0 + i, int(d)
            y = y0 if isinstance(y0, int) else y0[0] + y0[1] * int(round(arc(x, 6)))
            while y < a.shape[0] and not a[y, x]:
                y += 1
            if not d or y == a.shape[0]:
                continue
            if y and not a[y - 1, x] and 0 < i < len(depths) - 1:
                out[y - 1, x] = c("lawn", 2)                    # the soft edge on white ground
            for k in range(d):
                if y + k < a.shape[0] and a[y + k, x]:
                    out[y + k, x] = c("lawn", 7 if k < d - 1 or d == 1 else 5)
    return out


if __name__ == "__main__":
    for nm, make in (("coop", coop), ("barn", barn), ("stable", stable), ("silo", silo)):
        pic = make()
        px.write_indexed(pic, os.path.join(HERE, f"site-{nm}.png"))
        px.write_indexed(winter(pic, nm), os.path.join(HERE, f"site-{nm}-winter.png"))
        print("wrote", nm, pic.shape)

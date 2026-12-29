#!/usr/bin/env python3
"""The farm fish pond, shape round (note 93, "The pond's real art"): three rims to choose from.
Pictures only, not wired into the game.

    python3 scripts/art/fish_pond.py                    writes the layered parts
    python3 scripts/art/fish_pond.py --review PLATE     also draws the review pictures

A dry-laid field stone, B dressed flags with a sunk lip, C a pool in turf with a plank landing.
Every stone and mark is placed by hand in the lists below, in tile space: x and y 0 to 79 are the
5 by 5 solid tiles, a negative y rises over the far edge. The light is from the top left.

Parts, in art-source/objects/fish-pond/: rim-<a|b|c> and water-<a|b|c> (80 by 100, the tiles are the
bottom 80 rows), fish-<e|d|n>-<0|1> (shadow, two tail beats, shallow colour) and the same with -deep,
sign, bucket-empty, bucket-full, bubble, wish. PLATE is a 1280 by 800 screenshot of the farm at 12:00 with
today's placeholder pond at tile (73, 26) and the camera at world pixel (648, 264).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mock_buildings as mb  # noqa: E402
from mock_buildings import C, px  # noqa: E402
from mock_other_buildings import figure  # noqa: E402

ROOT = mb.ROOT
OUT = os.path.join(ROOT, "art-source", "objects", "fish-pond")
REVIEW = os.path.join(ROOT, "art-source", "build", "review")
W, H, TOP = 80, 100, 20  # the canvas, and the rows over the tiles


class Pic(C):
    """A canvas whose y counts from the first tile row."""

    def __init__(self, w=W, h=H, top=TOP):
        super().__init__(w, h)
        self.top = top

    def put(self, x, y, r, s):
        super().put(x, y + self.top, r, s)

    def at(self, x, y):
        y += self.top
        i = self.a[y, x] if 0 <= x < self.w and 0 <= y < self.h else 0
        return (px.RAMP_OF[i], px.STEP_OF[i]) if i else None

    def marks(self, rows):
        """Hand marks: (x, y, ramp, steps) lays one pixel for each digit, a dot skips."""
        for x, y, r, steps in rows:
            for k, s in enumerate(steps):
                if s != ".":
                    self.put(x + k, y, r, int(s))


def stencil(c, x0, y0, rows, key):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in key:
                c.put(x0 + dx, y0 + dy, *key[ch])


# ---- stones ---------------------------------------------------------------------------
def inside(x, y, x0, y0, x1, y1, r):
    """In a box with four own corner radii (top left, top right, bottom right, bottom left)."""
    for (cx, cy, sx, sy), q in zip(((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)), r):
        ax, ay = (x - cx) * sx, (y - cy) * sy
        if ax < q and ay < q and (q - ax - 0.5) ** 2 + (q - ay - 0.5) ** 2 > q * q + 0.3:
            return False
    return x0 <= x <= x1 and y0 <= y <= y1


def stone(c, x0, y0, x1, y1, tone, r, face=1, ramp="stone", ink=True):
    """One stone: an ink line round it, a lit top and left edge, a darker right, a front face."""
    top = len([k for k in px.INDEX_OF if k[0] == ramp]) - 1
    m = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if inside(x, y, x0, y0, x1, y1, r)}
    if ink:
        for x, y in m:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx, y + dy) not in m:
                    c.put(x + dx, y + dy, "stone", 0)
    for x, y in m:
        s = tone
        if (x, y - 1) not in m or ((x - 1, y) not in m and y < y1 - face):
            s = tone + 1
        elif any((x, y + k) not in m for k in range(1, face + 1)) or (x + 1, y) not in m:
            s = tone - 1
        c.put(x, y, ramp, max(0, min(top, s)))


# ---- water ----------------------------------------------------------------------------
def runs(text):
    """'5x6 4x4' is five pixels of 6, then four of 4: a hand set ragged edge."""
    out = []
    for t in text.split():
        n, v = t.split("x")
        out += [int(v)] * int(n)
    return out


UNDER_FAR = runs("4x9 5x8 3x7 6x9 4x7 7x8 3x7 5x9 4x8 6x7 3x8 5x7 6x8 9x7")
UNDER_LEFT = runs("9x6 5x5 4x6 6x4 3x5 7x4 5x5 4x3 6x4 5x3 9x4")
# (x, y, ramp steps): light ripples, laid by eye in loose pairs, off the fish.
RIPPLES = [(34, 25, "4554"), (37, 26, "44"), (55, 24, "455"), (22, 31, "44"), (47, 36, "45754"),
           (50, 37, "44"), (60, 39, "44"), (25, 45, "4554"), (28, 46, "4"), (41, 49, "44"),
           (56, 52, "4574"), (54, 53, "44"), (33, 58, "455"), (20, 56, "44"), (46, 61, "44"),
           (62, 30, "45"), (39, 33, "4"), (62, 59, "44")]


# Where the light line on the near and the right edge breaks.
NEAR_GAPS = {23, 24, 31, 40, 41, 42, 53, 60, 61}
RIGHT_GAPS = {34, 41, 42, 43, 52, 58, 59}


def water(mask):
    c = Pic()
    pts = {(x, y) for y in range(H - TOP) for x in range(W) if mask(x, y)}
    far = {x: min(y for a, y in pts if a == x) for x in {p[0] for p in pts}}
    left = {y: min(x for x, b in pts if b == y) for y in {p[1] for p in pts}}
    x0, y0 = min(far), min(left)
    for x, y in pts:
        d, e = y - far[x], x - left[y]
        a, b = UNDER_FAR[x - x0], UNDER_LEFT[y - y0]
        s = 3
        if d < a or e < b:
            s = 2
        if d < a // 2 or e < b // 3:
            s = 1
        c.put(x, y, "water", s)
    # The near and right edges catch the sky: a broken light line.
    for x, y in pts:
        near, right = (x, y + 1) not in pts, (x + 1, y) not in pts
        if (near and x - x0 > 7 and x not in NEAR_GAPS) or (right and y > 30 and y not in RIGHT_GAPS):
            c.put(x, y, "water", 5 if near else 4)
    for x, y, steps in RIPPLES:
        if all((x + k, y) in pts for k in range(-2, len(steps) + 2)):
            c.marks([(x, y, "water", steps)])
    return c


# ---- the three rims -------------------------------------------------------------------
def mask_a(x, y):
    return inside(x, y, 10, 11, 70, 69, (7, 6, 6, 7))


def mask_b(x, y):
    return inside(x, y, 12, 14, 67, 66, (3, 3, 3, 3))


def mask_c(x, y):
    return abs((x - 39.5) / 30.5) ** 2.7 + abs((y - 39.5) / 28) ** 2.7 <= 1


# x0, y0, x1, y1, tone, corner radii: whole stones and pairs in turn, no two alike.
FIELD = [
    # far side, left to right
    (5, 3, 14, 12, 3, (5, 3, 3, 4)), (16, 1, 24, 6, 2, (3, 3, 2, 2)), (16, 8, 22, 12, 3, (2, 2, 2, 2)),
    (24, 8, 30, 13, 2, (2, 3, 2, 3)), (26, 0, 37, 6, 3, (4, 3, 3, 2)), (32, 8, 37, 12, 2, (2, 2, 2, 2)),
    (39, 2, 49, 12, 2, (4, 5, 4, 3)), (51, 1, 58, 6, 3, (3, 3, 2, 2)), (51, 8, 60, 13, 3, (2, 3, 3, 2)),
    (60, 2, 66, 6, 2, (2, 3, 2, 2)), (62, 8, 67, 11, 2, (2, 2, 2, 2)), (68, 3, 76, 13, 3, (3, 5, 4, 3)),
    # left side
    (1, 14, 9, 21, 2, (4, 3, 3, 3)), (1, 23, 5, 29, 3, (2, 2, 2, 2)), (7, 23, 11, 28, 2, (2, 2, 2, 2)),
    (0, 31, 10, 41, 3, (4, 4, 5, 4)), (1, 43, 6, 48, 2, (3, 2, 2, 2)), (8, 43, 11, 49, 3, (2, 2, 2, 2)),
    (1, 50, 10, 57, 3, (3, 3, 4, 3)), (0, 59, 9, 66, 2, (3, 3, 3, 3)),
    # right side
    (70, 15, 78, 23, 2, (3, 4, 3, 4)), (69, 25, 78, 32, 3, (3, 3, 3, 3)), (69, 34, 72, 40, 2, (2, 2, 2, 2)),
    (74, 34, 79, 41, 3, (2, 3, 2, 2)), (69, 43, 79, 53, 2, (5, 4, 4, 4)), (70, 55, 74, 60, 3, (2, 2, 2, 2)),
    (76, 55, 79, 61, 2, (2, 2, 2, 2)), (70, 62, 78, 67, 3, (3, 3, 3, 3)),
    # near side
    (2, 68, 13, 77, 3, (4, 4, 3, 6)), (15, 69, 22, 73, 2, (2, 3, 2, 2)), (15, 75, 24, 78, 3, (2, 2, 2, 2)),
    (24, 68, 35, 73, 3, (3, 3, 2, 2)), (26, 75, 33, 78, 2, (2, 2, 2, 2)), (37, 69, 46, 78, 2, (4, 4, 3, 3)),
    (48, 68, 54, 72, 3, (2, 2, 2, 2)), (48, 74, 57, 78, 2, (2, 3, 2, 2)), (56, 69, 65, 72, 2, (2, 2, 2, 2)),
    (59, 74, 66, 78, 3, (2, 2, 2, 2)), (67, 69, 77, 77, 2, (3, 3, 6, 3)),
]


def rim_a():
    c = Pic()
    # The dark hearting fills only the joints: the stones grown by two pixels, then shrunk by one.
    near = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    bed = {(x, y) for x0, y0, x1, y1, _, r in FIELD for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)
           if inside(x, y, x0, y0, x1, y1, r)}
    for _ in range(2):
        bed = {(x + dx, y + dy) for x, y in bed for dx, dy in near}
    for x, y in bed:
        if all((x + dx, y + dy) in bed for dx, dy in near):
            c.put(x, y, "stone", 0)
    # The light line along the near stones, where the water shows.
    c.marks([(17, 66, "water", "55"), (21, 66, "water", "555"), (27, 66, "water", "5555"), (33, 66, "water", "55"),
             (39, 66, "water", "555"), (47, 66, "water", "55555"), (54, 66, "water", "5"), (57, 66, "water", "555"),
             (64, 66, "water", "44")])
    for x0, y0, x1, y1, t, r in FIELD:
        stone(c, x0, y0, x1, y1, t, r, face=3 if y1 > 76 and y1 - y0 > 6 else 2 if y1 - y0 > 4 else 1)
    # The far stones' wet feet, and moss and lichen by hand in the joints and on the shaded sides.
    c.marks([
        (9, 6, "stone", "4"), (8, 7, "stone", "44"), (30, 3, "stone", "44"), (43, 5, "stone", "33"), (45, 8, "stone", "1"),
        (72, 7, "stone", "4"), (4, 34, "stone", "44"), (3, 35, "stone", "4"), (6, 38, "stone", "2"), (73, 47, "stone", "33"),
        (75, 50, "stone", "1"), (41, 72, "stone", "33"), (6, 71, "stone", "44"), (72, 72, "stone", "3"),
        (14, 6, "meadow", "2"), (14, 7, "meadow", "32"), (13, 8, "meadow", "43"), (14, 9, "meadow", "2"),
        (24, 6, "meadow", "32"), (23, 7, "meadow", "243"), (24, 8, "meadow", "2"),
        (49, 6, "meadow", "32"), (49, 7, "meadow", "4332"), (51, 8, "meadow", "32"),
        (66, 7, "meadow", "32"), (67, 8, "meadow", "3"), (66, 6, "meadow", "2"),
        (5, 22, "meadow", "332"), (6, 23, "meadow", "2"), (4, 21, "meadow", "43"), (6, 24, "meadow", "3"),
        (2, 42, "meadow", "2332"), (6, 43, "meadow", "33"), (7, 44, "meadow", "2"), (4, 41, "meadow", "43"),
        (4, 58, "meadow", "332"), (3, 57, "meadow", "43"),
        (74, 24, "meadow", "23"), (75, 33, "meadow", "232"), (73, 34, "meadow", "2"), (73, 35, "meadow", "3"),
        (74, 54, "meadow", "332"), (75, 55, "meadow", "2"), (75, 56, "meadow", "3"), (73, 53, "meadow", "43"),
        (13, 73, "meadow", "22"), (14, 74, "meadow", "332"), (24, 74, "meadow", "432"), (35, 73, "meadow", "32"),
        (35, 74, "meadow", "43"), (34, 75, "meadow", "32"), (47, 73, "meadow", "332"), (57, 73, "meadow", "432"),
        (58, 74, "meadow", "2"), (66, 73, "meadow", "2"), (66, 74, "meadow", "3"),
    ])
    tufts(c, [(12, 79), (36, 79), (47, 79), (58, 79), (1, 68), (78, 69), (0, 50), (79, 42)])
    return c


def tufts(c, spots):
    """Grass blades at a stone's foot, three rows."""
    for k, (x, y) in enumerate(spots):
        for dx, h in ((-2, 1), (-1, 3), (0, 2), (1, 3 if k % 2 else 1), (2, 2 if k % 3 else 1)):
            for j in range(h):
                c.put(x + dx, y - j, "meadow", 3 if j < h - 1 else 4)


# B: long flags, squared, the corner ones laid square; a course of ledge stones a step lower.
FLAGS = [
    (1, 1, 14, 10, 3), (16, 1, 36, 10, 3), (38, 1, 51, 10, 2), (53, 1, 63, 10, 3), (65, 1, 78, 10, 3),
    (1, 12, 9, 33, 3), (1, 35, 9, 47, 2), (1, 49, 9, 68, 3),
    (70, 12, 78, 26, 2), (70, 28, 78, 50, 3), (70, 52, 78, 68, 3),
    (1, 70, 14, 75, 3), (16, 70, 28, 75, 2), (30, 70, 51, 75, 3), (53, 70, 63, 75, 3), (65, 70, 78, 75, 3),
]


def rim_b():
    c = Pic()
    for y in range(1, 79):
        for x in range(1, 79):
            if inside(x, y, 0, 0, 79, 79, (3, 3, 3, 3)) and not mask_b(x, y):
                c.put(x, y, "stone", 0)
    # The sunk lip: a narrow ledge inside the flags, in shade at the far and left side, lit at the others.
    for x in range(11, 69):
        c.put(x, 12, "stone", 1)
        c.put(x, 13, "stone", 1 if x in (21, 34, 52, 61) else 2)
        c.put(x, 67, "stone", 1 if x in (19, 38, 47, 63) else 3)
    for y in range(13, 68):
        c.put(11, y, "stone", 0 if y in (24, 40, 57) else 1)
        c.put(68, y, "stone", 1 if y in (21, 37, 45, 60) else 3)
    for x0, y0, x1, y1, t in FLAGS:
        stone(c, x0, y0, x1, y1, t, (2, 2, 1, 1) if x0 in (1, 65) else (1, 1, 1, 1), face=1)
        if y0 == 70:  # the front face, two rows under each near flag
            for x in range(x0, x1 + 1):
                c.put(x, 76, "stone", 0)
                c.put(x, 77, "stone", 2)
                c.put(x, 78, "stone", 1)
    for x in range(2, 78):
        c.put(x, 79, "stone", 0)
    # The mason's work by hand: chisel strokes, a crack, worn corners, a small knot on the far left flag.
    c.marks([
        (20, 4, "stone", "44.4"), (27, 7, "stone", "22"), (31, 4, "stone", "2"), (42, 5, "stone", "33"), (47, 3, "stone", "3"),
        (57, 6, "stone", "22"), (56, 3, "stone", "4"), (4, 17, "stone", "44"), (3, 24, "stone", "2"), (4, 25, "stone", "2"),
        (5, 26, "stone", "2"), (5, 27, "stone", "1"), (4, 40, "stone", "33"), (5, 55, "stone", "44"), (4, 62, "stone", "22"),
        (73, 18, "stone", "33"), (74, 33, "stone", "44"), (72, 41, "stone", "22"), (74, 58, "stone", "4"), (73, 64, "stone", "22"),
        (20, 72, "stone", "33"), (36, 72, "stone", "44.4"), (44, 73, "stone", "22"), (57, 72, "stone", "22"),
        (50, 9, "stone", "0"), (51, 10, "stone", "0"), (30, 70, "stone", "0"), (78, 28, "stone", "0"),
    ])
    knot = [".oo.oo.", "o..o..o", "o.o.o.o", ".o.o.o.", "o.o.o.o", "o..o..o", ".oo.oo."]
    stencil(c, 4, 2, knot, {"o": ("stone", 1)})
    c.marks([(15, 11, "meadow", "32"), (37, 11, "meadow", "3"), (10, 34, "meadow", "2"), (9, 48, "meadow", "32"),
             (69, 27, "meadow", "3"), (52, 78, "meadow", "3"), (51, 79, "meadow", "343"), (15, 78, "meadow", "3"),
             (14, 79, "meadow", "433"), (3, 79, "meadow", "34")])
    return c


# C: low stones round an oval, half sunk; the gaps between them are turf.
SUNK = [
    (17, 5, 27, 11, 3, (4, 3, 3, 4)), (30, 4, 38, 9, 2, (3, 3, 3, 3)), (41, 3, 53, 9, 3, (4, 4, 3, 3)),
    (56, 5, 64, 11, 2, (3, 4, 3, 3)), (66, 10, 72, 18, 3, (3, 3, 3, 3)), (71, 21, 77, 31, 2, (3, 4, 4, 3)),
    (72, 34, 78, 41, 3, (3, 3, 3, 3)), (71, 44, 77, 55, 3, (3, 4, 4, 3)), (67, 58, 74, 65, 2, (3, 3, 4, 3)),
    (57, 67, 67, 73, 3, (3, 3, 4, 3)), (45, 69, 54, 75, 2, (3, 3, 3, 3)), (31, 69, 42, 75, 3, (4, 3, 3, 4)),
    (2, 40, 8, 48, 3, (3, 3, 3, 4)), (1, 27, 8, 37, 2, (4, 3, 3, 3)), (3, 18, 10, 24, 3, (4, 3, 3, 3)),
    (8, 11, 15, 16, 2, (3, 3, 3, 3)), (3, 51, 9, 58, 2, (3, 3, 3, 3)), (7, 61, 14, 68, 3, (3, 3, 3, 4)),
]


def rim_c():
    c = Pic()
    # The turf bank: a lit crown, broken at its outer edge so it melts into the field.
    for y in range(80):
        for x in range(80):
            if mask_c(x, y):
                continue
            q = abs((x - 39.5) / 38.5) ** 3.2 + abs((y - 39.5) / 37.5) ** 3.2
            i = abs((x - 39.5) / 32) ** 2.7 + abs((y - 39.5) / 29.6) ** 2.7
            if q <= 1:
                c.put(x, y, "water" if i <= 1 else "meadow", 0 if i <= 1 else 2)
    for x0, y0, x1, y1, t, r in SUNK:
        stone(c, x0, y0, x1, y1, t, r, face=2)
    # Turf grown up over the stones' outer feet.
    tufts(c, [(29, 11), (39, 10), (54, 11), (65, 12), (16, 13), (9, 26), (6, 39), (73, 33), (74, 43), (71, 57),
              (43, 76), (55, 76), (67, 73), (37, 76), (75, 56), (4, 49), (75, 20), (62, 75), (49, 77), (30, 77)])
    # Reeds and marsh marigolds, far left.
    for x, foot, h, head in ((9, 21, 19, 1), (12, 19, 23, 1), (14, 22, 16, 0), (16, 20, 18, 1), (18, 22, 12, 0),
                             (7, 22, 14, 0), (11, 23, 12, 0)):
        for k in range(h):
            c.put(x + (1 if k > h * 0.6 else 0), foot - k, "leaf", 2 if k < 3 else 3 if k < h * 0.6 else 4)
        if head:
            for k in range(5):
                c.put(x + 1, foot - h + 3 - k, "post", 3)
                c.put(x + 2, foot - h + 3 - k, "post", 1)
            c.put(x + 1, foot - h - 2, "leaf", 4)
    pads = ["..ll.", ".lmml", "lmmmd", ".ddd."]
    for x, y in ((17, 20), (12, 24), (22, 17)):
        stencil(c, x, y, pads, {"l": ("leaf", 5), "m": ("leaf", 4), "d": ("leaf", 1)})
    flower = [".y.", "yhy", ".d."]
    for x, y in ((18, 18), (13, 22), (23, 15), (21, 21)):
        stencil(c, x, y, flower, {"y": ("gold", 3), "h": ("gold", 4), "d": ("gold", 1)})
    # The plank landing: six boards across two bearers, from the near turf out over the water.
    for y0, x0, x1, t in ((48, 14, 31, 3), (53, 13, 30, 3), (58, 14, 31, 4), (63, 13, 31, 3), (68, 14, 30, 3), (73, 13, 31, 3)):
        c.rect(x0 - 1, y0, x1 + 1, y0 + 4, "timber", 0)
        c.rect(x0, y0, x1, y0 + 3, "timber", t)
        c.rect(x0, y0, x1, y0, "timber", 4)
        c.rect(x1, y0 + 1, x1, y0 + 3, "timber", 2)
        c.rect(x0, y0 + 3, x1, y0 + 3, "timber", 2)
        for x in (16, 28):
            c.put(x, y0 + 1, "timber", 1)
    c.rect(13, 47, 31, 47, "timber", 0)
    for x in (15, 27):  # the bearers' feet in the turf
        c.rect(x, 78, x + 2, 79, "timber", 1)
        c.put(x, 78, "timber", 2)
    for y in range(50, 69):  # its shadow on the water
        for x in (32, 33):
            if not c.at(x, y):
                c.put(x, y, "water", 1)
    c.marks([(19, 50, "timber", "222"), (24, 55, "timber", "22"), (17, 60, "timber", "33"), (22, 60, "timber", "333"),
             (18, 65, "timber", "22"), (25, 65, "timber", "2"), (21, 70, "timber", "2222"), (18, 75, "timber", "22")])
    return c


# ---- fish, sign, bucket, bubble, wish --------------------------------------------------
FISH = {
    "e-0": ["#....###...", "##.#######.", ".##########", "##.#######.", "#....##...."],
    "e-1": ["#...###....", "##########.", ".##########", "#..#######.", "....###...."],
    "d-0": ["......###", "....#####", "...######", "...######", "...####..", "#..###...", "####.....", ".###.....", "..##.....", "...##...."],
    "d-1": ["......###", "....#####", "...######", "..######.", "..#####..", "..####...", "#####....", "###......", "..##.....", "...#....."],
    "n-0": ["..#..", ".###.", ".###.", "#####", "#####", ".###.", ".###.", "..#..", "..#..", ".###.", "##.##"],
    "n-1": ["..#..", ".###.", ".###.", "#####", "#####", ".###.", ".###.", "..##.", "..##.", ".####", ".#..#"],
}
# x, y of the middle, the picture, flip x, flip y, deep. Ten, in the order the game would add them.
SWIM = [(42, 40, "e-0", 0, 0, 0), (28, 28, "d-0", 1, 0, 0), (55, 31, "e-1", 1, 0, 1), (34, 52, "d-1", 0, 0, 0),
        (59, 45, "n-0", 0, 0, 0), (44, 25, "e-0", 0, 0, 1), (51, 57, "e-1", 0, 0, 0), (27, 40, "n-1", 0, 1, 1),
        (40, 62, "e-0", 1, 0, 1), (62, 22, "d-1", 1, 1, 0)]
# On C the landing covers the near left and the reeds the far left.
SWIM_SHIFT = {"c": {1: (10, 4), 3: (6, -1), 7: (-3, 5), 8: (1, 1)}}


def fish(name, deep=False):
    rows = FISH[name]
    c = Pic(len(rows[0]), len(rows), 0)
    stencil(c, 0, 0, rows, {"#": ("water", 2 if deep else 1)})
    return c


def sign():
    """A notice board under its own small gable, on one post: 22 by 30."""
    c = Pic(22, 30, 0)
    c.box(9, 22, 12, 28, ("bark", 3), ("bark", 1))
    c.rect(10, 22, 10, 28, "bark", 4)
    c.rect(8, 29, 13, 29, "stone", 0)
    c.box(1, 5, 20, 23, ("limewash", 5), ("bark", 1))
    c.rect(2, 6, 19, 6, "bark", 2)
    c.rect(2, 22, 19, 22, "bark", 3)
    c.rect(2, 7, 2, 21, "bark", 4)
    c.rect(19, 7, 19, 21, "bark", 2)
    c.rect(3, 7, 18, 7, "limewash", 4)
    roof = [".........oooo.........", "......oooollmooo......", "...ooollllmmmmmdooo...", "ooollllmmmmmmmmmmddooo",
            "ollmmmmmmmmmmmmmmmmddo", ".oooooooooooooooooooo."]
    stencil(c, 0, 0, roof, {"o": ("bark", 0), "l": ("bark", 5), "m": ("bark", 4), "d": ("bark", 3)})
    return c


def bucket(full):
    """A staved pail, wider at the top, with an iron hoop and a rope handle standing up: 16 by 21."""
    c = Pic(16, 21, 0)
    rows = [".....cccccc.....", "...cc......nn...", "..c..........n..", ".c............n.", ".c............n.",
            ".coooooooooooon.", ".ollllmmmmmmddo.", "olssssssssssssdo", "olssssssssssssdo", "oolllmmmmmmdddoo", "olmmjmmjmmjmdddo",
            "olmmjmmjmmjmdddo", "oiiiiiiiiikkkkko", ".olmjmmjmmjddo..", ".olmjmmjmmjdddo.", ".olmjmmjmmjdddo.", "..iiiiiiiikkkk..",
            "..olmjmmjmjddo..", "..olmjmmjmjddo..", "...oooooooooo..."]
    stencil(c, 0, 0, rows, {"o": ("post", 0), "l": ("post", 4), "m": ("post", 3), "d": ("post", 2), "j": ("post", 2),
                            "s": ("post", 0), "i": ("silver", 3), "k": ("silver", 1), "c": ("cream", 3), "n": ("cream", 2)})
    if full:
        heap = [".....ohhaao.....", "..ohaahaahaaoo..", "olahaabahaabbado", "olabahaabaabbbdo"]
        stencil(c, 0, 5, heap, {"o": ("amber", 0), "h": ("amber", 4), "a": ("amber", 3), "b": ("amber", 2),
                                "l": ("post", 4), "d": ("post", 2)})
    return c


def bubble():
    """The goods bubble: a round of vellum with an oak edge and two drops falling to the bucket, 22 by 30."""
    c = Pic(22, 30, 0)
    c.disc(10.5, 10.5, 10, "bark", 1)
    c.disc(10.5, 10.5, 9, "limewash", 4)
    c.disc(10, 10, 8.2, "limewash", 6)
    drops = [".oooo.", "ohhhho", "ohhhvo", ".oooo.", "......", "..oo..", ".ohvo.", "..oo.."]
    stencil(c, 6, 22, drops, {"o": ("bark", 1), "h": ("limewash", 6), "v": ("limewash", 4)})
    return c


def wish():
    """The wish mark: a drop of light over a ring on the water, 15 by 24."""
    c = Pic(15, 24, 0)
    drop = ["......oo.......", "......oo.......", ".....ohho......", ".....ohho......", "....ohhhho.....", "...ohhyhhho....", "..ohhhyhhhvo...",
            "..ohhyyyhhvo...", ".ohyyywyyyhvo..", "..ohhyyyhhvo...", "..ohhhyhhvvo...", "...ohhyhvvo....", "....oovvoo.....", "......oo......."]
    stencil(c, 1, 0, drop, {"o": ("bark", 1), "h": ("limewash", 6), "v": ("limewash", 4), "y": ("gold", 2), "w": ("gold", 4)})
    c.marks([(4, 18, "water", "6777776"), (2, 19, "water", "67"), (11, 19, "water", "76"), (1, 20, "water", "6"), (13, 20, "water", "6"),
             (2, 21, "water", "56"), (11, 21, "water", "65"), (4, 22, "water", "5566655")])
    return c


DIGITS = {"1": ["010", "110", "010", "010", "111"], "0": ["111", "101", "101", "101", "111"]}

RIMS = {"a": (rim_a, mask_a, "A  dry-laid field stone"), "b": (rim_b, mask_b, "B  dressed flags, sunk lip"),
        "c": (rim_c, mask_c, "C  pool in turf, plank landing")}


def parts():
    out = {}
    for k, (rim, mask, _) in RIMS.items():
        out[f"rim-{k}"], out[f"water-{k}"] = rim(), water(mask)
    for n in FISH:
        out[f"fish-{n}"], out[f"fish-{n}-deep"] = fish(n), fish(n, True)
    out.update({"sign": sign(), "bucket-empty": bucket(False), "bucket-full": bucket(True), "bubble": bubble(), "wish": wish()})
    return out


def save(c, path):
    im = Image.fromarray(c.a, "P")
    im.putpalette(px.flat_palette())
    im.save(path, transparency=0)


# ---- review ---------------------------------------------------------------------------
PAL = px.variant_palette("home")


def rgba(c):
    return Image.fromarray(px.to_rgba(c.a, PAL), "RGBA")


def icon(folder, name):
    return Image.fromarray(px.to_rgba(px.read_indexed(os.path.join(ROOT, "art-source", folder, name + ".png")), PAL), "RGBA")


def number(im, x, y, text):
    """The count, white on ink, in the game's own small figures later."""
    d = ImageDraw.Draw(im)
    ink, white = PAL[px.INDEX_OF[("bark", 0)]] + (255,), PAL[px.INDEX_OF[("limewash", 6)]] + (255,)
    d.rectangle([x - 1, y - 1, x + 4 * len(text) - 1, y + 5], fill=ink)
    for k, ch in enumerate(text):
        for dy, row in enumerate(DIGITS[ch]):
            for dx, b in enumerate(row):
                if b == "1":
                    d.point((x + k * 4 + dx, y + dy), fill=white)


def pond(p, key, full=True, asks=False, n=10):
    """One whole pond, 80 by 100 with the tiles at the bottom."""
    im = rgba(p[f"water-{key}"])
    for i, (x, y, name, fx, fy, deep) in enumerate(SWIM[:n]):
        f = rgba(p[f"fish-{name}" + ("-deep" if deep else "")])
        f = f.transpose(Image.FLIP_LEFT_RIGHT) if fx else f
        f = f.transpose(Image.FLIP_TOP_BOTTOM) if fy else f
        dx, dy = SWIM_SHIFT.get(key, {}).get(i, (0, 0))
        im.alpha_composite(f, (x + dx - f.width // 2, y + dy - f.height // 2 + TOP))
    im.alpha_composite(rgba(p[f"rim-{key}"]))
    if asks:
        im.alpha_composite(rgba(p["wish"]), (33, 22 + TOP))
    s = rgba(p["sign"])
    s.alpha_composite(icon("icons-fish", "icon-fish-carp"), (3, 6))
    number(s, 13, 19, "10")
    im.alpha_composite(s, (58, -18 + TOP))
    bx, by = (14, 52) if key == "c" else (0, 58)
    im.alpha_composite(rgba(p["bucket-full" if full else "bucket-empty"]), (bx, by + TOP))
    if full:
        b = rgba(p["bubble"])
        b.alpha_composite(ICON_GOOD, (3, 3))
        im.alpha_composite(b, (bx, by - 27 + TOP))
    return im


ICON_GOOD = None


def shadow(im, cx, foot, width):
    """The game's ground shadow (`propShadow`)."""
    h = min(max(round(width * 0.3), 3), 5)
    o = Image.new("RGBA", im.size)
    ImageDraw.Draw(o).ellipse([cx - width // 2, foot - h // 2, cx + width // 2, foot + h // 2], fill=(20, 40, 30, 90))
    im.alpha_composite(o)


def person(im, pic, cx, foot):
    shadow(im, cx, foot, 13)
    im.alpha_composite(pic, (cx - pic.width // 2, foot - pic.height + 1))


def review(plate):
    global ICON_GOOD
    ICON_GOOD = icon("icons-roe", "icon-roe-carp")
    p = parts()
    human, brimmer = (Image.fromarray(np.asarray(f, np.uint8), "RGBA") if not isinstance(f, Image.Image) else f
                      for f in (figure("human-m", "hair-short"), figure("halfling-f", "hair-short")))
    scene = Image.open(plate).convert("RGBA").resize((640, 400), Image.NEAREST)
    # 3x: four panels on the farm's own grass.
    pw, ph = 124, 124
    grass = scene.crop((350, 125, 350 + pw, 125 + ph))
    today = scene.crop((520, 150, 600, 234))
    cells = []
    for key in "abc":
        for full in (True, False):
            g = grass.copy()
            shadow(g, *((41, 112, 82) if key != "c" else (45, 109, 58)))
            g.alpha_composite(pond(p, key, full, not full), (1, 12))
            person(g, human, 92, 86)
            person(g, brimmer, 111, 86)
            cells.append((RIMS[key][2] + ("" if full else "  (bucket empty, a wish)"), g))
    g = grass.copy()
    g.paste(today, (1, 30))
    person(g, human, 92, 86)
    person(g, brimmer, 111, 86)
    z = 3
    cw, ch = pw * z + 8, ph * z + 26
    out = Image.new("RGB", (cw * 4, ch * 2), (24, 22, 20))
    d = ImageDraw.Draw(out)
    order = [cells[0], cells[2], cells[4], ("today's placeholder", g), cells[1], cells[3], cells[5]]
    for i, (label, im) in enumerate(order):
        x, y = i % 4 * cw, i // 4 * ch
        d.text((x + 6, y + 6), label, fill="white", font_size=14)
        out.paste(im.convert("RGB").resize((pw * z, ph * z), Image.NEAREST), (x + 4, y + 24))
    path = os.path.join(REVIEW, "fish-pond-shapes.png")
    out.save(path)
    print(path)
    # 1x: the three in the farm screenshot, at tiles 55, 61 and 67, row 26; today's stands at 73.
    s = scene.copy()
    for key, tx in zip("abc", (55, 61, 67)):
        x, y = tx * 16 - 648, 26 * 16 - 264
        shadow(s, *((x + 40, y + 81, 82) if key != "c" else (x + 44, y + 78, 58)))
        s.alpha_composite(pond(p, key), (x, y - TOP))
    person(s, brimmer, 66 * 16 + 8 - 648, 200)
    person(s, human, 72 * 16 + 8 - 648, 200)
    big = s.convert("RGB").resize((1280, 800), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for t, tx in zip("ABC", (55, 61, 67)):
        d.text(((tx * 16 - 648 + 38) * 2, 478), t, fill="white", font_size=18, stroke_width=2, stroke_fill="black")
    d.text((1100, 478), "today", fill="white", font_size=18, stroke_width=2, stroke_fill="black")
    path = os.path.join(REVIEW, "fish-pond-shapes-1x.png")
    big.save(path)
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, pic in parts().items():
        save(pic, os.path.join(OUT, name + ".png"))
    if "--review" in sys.argv:
        review(sys.argv[sys.argv.index("--review") + 1])

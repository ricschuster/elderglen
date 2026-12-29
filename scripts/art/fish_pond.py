#!/usr/bin/env python3
"""The farm fish pond (note 93, "The pond's real art"): a rim of dry-laid field stone, reeds and marsh
marigolds at the far left corner, and the pit while it is dug.

    python3 scripts/art/fish_pond.py                    writes the layered parts
    python3 scripts/art/fish_pond.py --review           also draws a review picture

Every stone and mark is placed by hand in the lists below, in tile space: x and y 0 to 79 are the
5 by 5 solid tiles, a negative y rises over the far edge. The light is from the top left.

Parts, in art-source/objects/fish-pond/: rim-<season>, pit-<season>, water-<name> (80 by 100, the tiles
are the bottom 80 rows), reeds-<season>, fish-<e|d|n>-<0|1> (shadow, two tail beats), sign, bucket-empty
and bucket-full (each with a -winter sibling), bubble, wish and count-<1 to 10>. `export_pond.py` puts them
in art/placed/. The ramps of each water are in waters.json beside the parts. The two rims not chosen
are in the history (commit a226fd9c).
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mock_buildings as mb  # noqa: E402
from mock_buildings import C, px  # noqa: E402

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


# Three waters are flat in their middle tone: a few ripples a little darker, (x, y, length).
DIM = {"amber": ("timber", 2), "ember": ("siding", 3), "moonlight": ("shoal", 2)}
DIM_RIPPLES = [(30, 37, 4), (50, 45, 5), (51, 46, 2), (22, 50, 3), (37, 55, 4), (58, 34, 3), (43, 31, 3), (54, 60, 4), (27, 62, 3), (36, 42, 2)]
# The Deepglow's lights, down in the water.
GLOWS = [(24, 34), (37, 45), (50, 29), (58, 50), (44, 60), (29, 57)]
# Where the light line on the near and the right edge breaks.
NEAR_GAPS = {23, 24, 31, 40, 41, 42, 53, 60, 61}
RIGHT_GAPS = {34, 41, 42, 43, 52, 58, 59}


def water(mask, tones=None, name=""):
    """`tones`: eight (ramp, step) in place of the steps of the river's own ramp."""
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
    # The light line along the near stones, where the water shows.
    c.marks([(17, 66, "water", "555555"), (29, 65, "water", "44"), (36, 66, "water", "555"), (43, 66, "water", "5555555"),
             (56, 65, "water", "444"), (63, 66, "water", "44")])
    if tones:
        lut = np.arange(256, dtype=c.a.dtype)
        for step, (ramp, to) in enumerate(tones):
            lut[px.INDEX_OF[("water", step)]] = px.INDEX_OF[(ramp, to)]
        c.a = lut[c.a]
    if name in DIM:
        c.marks([(x, y, DIM[name][0], str(DIM[name][1]) * n) for x, y, n in DIM_RIPPLES])
    if name == "glow":
        for x, y in GLOWS:
            c.marks([(x, y - 1, "crop", "22"), (x - 1, y, "crop", "2432"), (x, y + 1, "crop", "22")])
    return c


# ---- the rim -------------------------------------------------------------------
def mask_a(x, y):
    return inside(x, y, 10, 11, 70, 69, (7, 6, 6, 7))


# x0, y0, x1, y1, tone, corner radii: whole stones and pairs in turn, no two alike.
FIELD = [
    # far side, left to right
    (5, 3, 14, 12, 3, (5, 3, 3, 4)), (16, 1, 24, 6, 2, (3, 3, 2, 2)), (16, 8, 22, 12, 3, (2, 2, 2, 2)),
    (24, 8, 30, 13, 2, (2, 3, 2, 3)), (26, 0, 37, 6, 3, (4, 3, 3, 2)), (32, 8, 37, 12, 2, (2, 2, 2, 2)),
    (39, 2, 49, 12, 2, (4, 5, 4, 3)), (51, 1, 58, 6, 3, (3, 3, 2, 2)), (51, 8, 60, 13, 3, (2, 3, 3, 2)),
    (60, 2, 66, 6, 2, (2, 3, 2, 2)), (62, 8, 67, 11, 2, (2, 2, 2, 2)), (68, 3, 76, 13, 3, (3, 5, 4, 3)),
    # left side
    (1, 14, 9, 21, 2, (4, 3, 3, 3)), (1, 23, 5, 29, 3, (2, 2, 2, 2)), (7, 23, 11, 28, 2, (2, 2, 2, 2)),
    (1, 31, 10, 41, 3, (4, 4, 5, 4)), (1, 43, 6, 48, 2, (3, 2, 2, 2)), (8, 43, 11, 49, 3, (2, 2, 2, 2)),
    (1, 50, 10, 57, 3, (3, 3, 4, 3)), (1, 59, 9, 66, 2, (3, 3, 3, 3)),
    # right side
    (70, 15, 78, 23, 2, (3, 4, 3, 4)), (69, 25, 78, 32, 3, (3, 3, 3, 3)), (69, 34, 72, 40, 2, (2, 2, 2, 2)),
    (74, 34, 78, 41, 3, (2, 3, 2, 2)), (69, 43, 78, 53, 2, (5, 4, 4, 4)), (70, 55, 74, 60, 3, (2, 2, 2, 2)),
    (76, 55, 78, 61, 2, (2, 2, 2, 2)), (70, 62, 78, 67, 3, (3, 3, 3, 3)),
    # near side
    (2, 68, 13, 77, 3, (4, 4, 3, 6)), (15, 69, 22, 73, 2, (2, 3, 2, 2)), (15, 75, 24, 78, 3, (2, 2, 2, 2)),
    (24, 68, 35, 73, 3, (3, 3, 2, 2)), (26, 75, 33, 78, 2, (2, 2, 2, 2)), (37, 69, 46, 78, 2, (4, 4, 3, 3)),
    (48, 68, 54, 72, 3, (2, 2, 2, 2)), (48, 74, 57, 78, 2, (2, 3, 2, 2)), (56, 69, 65, 72, 2, (2, 2, 2, 2)),
    (59, 74, 66, 78, 3, (2, 2, 2, 2)), (67, 69, 77, 77, 2, (3, 3, 6, 3)),
]


SEASONS = ("spring", "summer", "fall", "winter")
# Moss is drawn in steps 2 to 4 of the spring meadow; the other seasons' meadow is ochre or straw.
MOSS = {"spring": ("meadow", "234"), "summer": ("turf", "123"), "fall": ("moss", "123"), "winter": ("moss", "012")}
# Cushions on the stones' tops, by hand, so that the moss shows at the game's size.
CUSHIONS = [
    (17, 2, "343"), (16, 3, "34432"), (17, 4, "232"), (43, 3, "3443"), (44, 4, "34432"), (46, 5, "332"), (47, 6, "2"),
    (52, 9, "3432"), (52, 10, "332"), (53, 11, "2"), (1, 37, "343"), (1, 38, "3443"), (2, 39, "23332"), (4, 40, "22"),
    (2, 51, "3443"), (3, 52, "343"), (3, 53, "2"), (75, 44, "343"), (74, 45, "34432"), (75, 46, "3432"), (77, 47, "2"),
    (72, 16, "343"), (72, 17, "32"), (29, 69, "3443"), (30, 70, "34332"), (32, 71, "22"), (38, 70, "343"),
    (38, 71, "34432"), (39, 72, "332"), (71, 70, "3443"), (72, 71, "34432"), (74, 72, "332"), (50, 75, "343"), (51, 76, "32"),
]
# Snow on a stone's top: how deep it lies in each column, laid as a ragged edge; and the ice along the banks.
SNOW = runs("3x2 2x3 4x2 1x1 3x3 2x2 4x3 2x1 5x2 3x3 1x2 4x1 2x3 3x2")
ICE_FAR = runs("5x3 4x2 3x1 5x2 4x0 6x2 3x3 4x1 3x0 7x2 5x1 2x0 4x2 9x3")
ICE_NEAR = runs("6x3 5x2 4x1 7x0 3x1 6x2 5x1 6x0 4x1 6x2 9x3")
ICE_LEFT = runs("8x3 5x2 4x1 6x0 7x1 6x2 5x1 5x0 4x1 9x3")
ICE_RIGHT = runs("7x3 4x1 6x0 5x1 7x2 4x1 8x0 5x1 4x2 9x3")


def snow_on(c, box, r, most=4):
    x0, y0, x1, y1 = box
    room = min(most, y1 - y0 - 1)
    for x in range(x0, x1 + 1):
        col = [y for y in range(y0, y1 + 1) if inside(x, y, x0, y0, x1, y1, r)]
        n = min(room, SNOW[(x + y0) % len(SNOW)] + (1 if y1 - y0 > 7 else 0))
        for k, y in enumerate(col[:n]):
            c.put(x, y, "meadow", 0 if k == n - 1 and n > 1 else 4 if x < x1 else 1)


def ice(c):
    """A thin broken shelf of ice round the bank; open water in the middle, where the fish are."""
    for y in range(11, 70):
        for x in range(10, 71):
            if not mask_a(x, y):
                continue
            sides = ((y - 11, ICE_FAR[x - 10]), (69 - y, ICE_NEAR[x - 10]), (x - 10, ICE_LEFT[y - 11]), (70 - x, ICE_RIGHT[y - 11]))
            in_by = [n - d for d, n in sides if d < n]
            if in_by or not inside(x, y, 12, 13, 68, 67, (7, 6, 6, 7)) and (x < 20 or x > 62) and (y < 20 or y > 60):
                c.put(x, y, "water", 5 if in_by and max(in_by) == 1 else 7 if (x + 2 * y) % 11 == 0 else 6)


def rim_a(season="spring"):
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
    for x0, y0, x1, y1, t, r in FIELD:
        stone(c, x0, y0, x1, y1, t, r, face=3 if y1 > 76 and y1 - y0 > 6 else 2 if y1 - y0 > 4 else 1)
    # Worn spots, then moss by hand in the joints, on the shaded sides and on the tops.
    marks = [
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
    ]
    marks += [(x, y, "meadow", steps) for x, y, steps in CUSHIONS]
    ramp, to = MOSS[season]
    c.marks([(x, y, ramp, "".join(to[int(k) - 2] for k in steps)) if r == "meadow" else (x, y, r, steps)
             for x, y, r, steps in marks])
    if season == "winter":
        for x0, y0, x1, y1, _, r in FIELD:
            snow_on(c, (x0, y0, x1, y1), r)
        ice(c)
    tufts(c, [(12, 79), (36, 79), (47, 79), (58, 79), (1, 68), (78, 69), (0, 50), (79, 42)])
    return c


def tufts(c, spots):
    """Grass blades at a stone's foot, three rows."""
    for k, (x, y) in enumerate(spots):
        for dx, h in ((-2, 1), (-1, 3), (0, 2), (1, 3 if k % 2 else 1), (2, 2 if k % 3 else 1)):
            for j in range(h):
                c.put(x + dx, y - j, "meadow", 3 if j < h - 1 else 4)


def reeds(season):
    """Reeds and marsh marigolds in the far left corner of the water, a standing picture of its own."""
    c = Pic(32, 48, 24)
    dry = season in ("fall", "winter")
    ramp, tones = ("thatch", (2, 4, 5)) if dry else ("leaf", (2, 3, 4))
    # x, foot, height, whether it bears a head, and which way the tip leans.
    stems = [(9, 19, 20, 1, 1), (12, 18, 24, 1, 1), (14, 20, 17, 0, -1), (16, 19, 19, 1, 1), (18, 20, 13, 0, 1),
             (7, 20, 15, 0, -1), (11, 21, 13, 0, -1), (20, 20, 9, 0, 1)]
    for n, (x, foot, h, head, lean) in enumerate(stems):
        if season == "winter" and n in (2, 7):
            h = 6  # broken off
        top = x + (lean if h > 6 else 0)
        for k in range(h):
            c.put(top if k > h * 0.6 else x, foot - k, ramp, tones[0] if k < 3 else tones[1] if k < h * 0.6 else tones[2])
        if head:
            for k in range(5):
                c.put(top, foot - h + 3 - k, "post", 3)
                c.put(top + 1, foot - h + 3 - k, "post", 1)
            c.put(top, foot - h - 2, ramp, tones[2])
            if season == "winter":
                c.marks([(top, foot - h - 2, "meadow", "44"), (top, foot - h - 1, "meadow", "41")])
    for x, y, steps in ((5, 12, "4"), (6, 13, "4"), (21, 14, "4"), (22, 13, "4"), (13, 9, "3"), (17, 12, "3")):
        c.put(x, y, ramp, tones[int(steps) - 2])  # bent blades
    if season == "winter":  # snow caught at the feet, on the ice
        c.marks([(7, 21, "meadow", "144441"), (13, 20, "meadow", "14444441"), (9, 22, "meadow", "0144410"), (17, 21, "meadow", "0110")])
        return c
    pads = ["..ll.", ".lmml", "lmmmd", ".ddd."]
    lit = {"l": ("moss", 3), "m": ("moss", 2), "d": ("moss", 0)} if dry else {"l": ("leaf", 5), "m": ("leaf", 4), "d": ("leaf", 1)}
    for x, y in ((17, 18), (12, 21), (22, 16)):
        stencil(c, x, y, pads, lit)
    if season == "spring":
        flower = [".y.", "yhy", ".d."]
        for x, y in ((18, 16), (13, 19), (23, 14), (21, 19), (9, 20)):
            stencil(c, x, y, flower, {"y": ("gold", 3), "h": ("gold", 4), "d": ("gold", 1)})
    return c


# ---- the pit --------------------------------------------------------------------------
PIT_EDGE_FAR = runs("4x4 5x2 6x1 4x2 7x0 5x1 6x2 4x1 7x0 5x2 5x1 6x3 9x4")
PIT_EDGE_NEAR = runs("5x3 6x1 4x2 7x1 6x0 5x2 6x1 7x0 5x1 6x2 9x3")
PIT_EDGE_SIDE = runs("6x3 5x1 7x0 4x2 6x1 5x0 7x1 5x2 6x0 9x3")
HEAP = [(56, 63, 63, 69, 2, (3, 3, 2, 2)), (72, 62, 78, 68, 3, (3, 3, 2, 2)), (63, 60, 72, 67, 3, (4, 3, 2, 2)),
        (53, 69, 61, 76, 3, (4, 3, 2, 3)), (62, 68, 71, 77, 2, (3, 4, 3, 3)), (72, 69, 78, 76, 2, (3, 3, 3, 2))]
STAKES = [(5, 3), (73, 3), (73, 58), (5, 71)]


def pit(season):
    """The hole while the carpenter works: thrown up earth round it, stakes with string, a plank in, the stones waiting."""
    c = Pic()

    def cut_in(x, y, by):
        return (10 + by + PIT_EDGE_SIDE[min(y, 59)] <= x <= 69 - by - PIT_EDGE_SIDE[59 - min(y, 59)]
                and 11 + by + PIT_EDGE_FAR[min(max(x - 8, 0), 65)] <= y <= 68 - by - PIT_EDGE_NEAR[min(max(x - 8, 0), 59)])

    for y in range(1, 79):
        for x in range(1, 79):
            e = PIT_EDGE_SIDE[(y + 7) % 58] + PIT_EDGE_FAR[(x + 11) % 66]
            if not inside(x, y, 1, 1, 78, 78, (13, 14, 13, 14)) or min(x, y, 79 - x, 79 - y) <= e // 2:
                continue
            c.put(x, y, "dirt", 2 if (x * 7 + y * 13) % 23 else 3)
    for y in range(80):
        for x in range(80):
            if not c.at(x, y):
                continue
            if cut_in(x, y, 0):
                deep = next((k for k in range(1, 12) if not cut_in(x, y - k, 0)), 12)
                left = next((k for k in range(1, 7) if not cut_in(x - k, y, 0)), 7)
                # The far wall in the shade with its layers, then the floor.
                s = ("soil", 0) if deep == 1 else ("soil", 3) if deep in (2, 3, 4) else ("soil", 2) if deep < 9 else ("soil", 0) if deep == 9 else ("soil", 1)
                if deep > 9 and left > 3:
                    s = ("soil", 2)
                c.put(x, y, *s)
            elif cut_in(x, y - 1, 0) or cut_in(x - 1, y, 0):
                c.put(x, y, "dirt", 3)  # the near and the right lip in the light
            elif not c.at(x, y + 1) or not c.at(x + 1, y):
                c.put(x, y, "dirt", 1)
    # Roots and stones in the wall, spade cuts and clods on the floor, clods on the bank.
    c.marks([(20, 18, "soil", "4"), (21, 19, "soil", "4"), (22, 19, "soil", "4"), (37, 17, "stone", "32"), (38, 18, "stone", "2"), (52, 19, "soil", "44"),
             (54, 20, "soil", "4"), (61, 17, "stone", "3"),
             (24, 33, "soil", "3333"), (23, 34, "soil", "1111"), (35, 38, "soil", "33333"), (34, 39, "soil", "11111"), (48, 32, "soil", "3333"),
             (47, 33, "soil", "1111"), (54, 42, "soil", "333"), (53, 43, "soil", "1111"), (27, 47, "soil", "3333"), (26, 48, "soil", "11111"),
             (42, 50, "soil", "333"), (41, 51, "soil", "1111"), (33, 58, "soil", "33"), (47, 58, "soil", "333"), (46, 59, "soil", "111"),
             (28, 5, "dirt", "11"), (27, 4, "dirt", "33"), (44, 6, "dirt", "111"), (45, 5, "dirt", "33"), (57, 4, "dirt", "11"), (5, 25, "dirt", "11"),
             (4, 24, "dirt", "33"), (6, 44, "dirt", "111"), (6, 43, "dirt", "33"), (73, 28, "dirt", "11"), (72, 27, "dirt", "33"), (74, 45, "dirt", "11"),
             (24, 73, "dirt", "111"), (24, 72, "dirt", "33"), (40, 74, "dirt", "11"), (39, 73, "dirt", "33")])
    # The plank: down from the near left bank to the floor.
    for k in range(27):
        x, y = 22 + k // 5, 72 - k
        c.rect(x - 1, y, x + 7, y, "timber", 0)
        c.rect(x, y, x + 6, y, "timber", 3)
        c.put(x, y, "timber", 4)
        c.put(x + 6, y, "timber", 2)
        if k % 7 == 3:
            c.rect(x + 1, y, x + 5, y, "timber", 2)  # cleats for the feet
        elif k % 7 == 4:
            c.rect(x + 1, y, x + 5, y, "timber", 4)
        if 7 < k:
            c.put(x + 8, y, "soil", 0)
    c.rect(26, 45, 34, 45, "timber", 0)
    c.rect(21, 73, 29, 73, "timber", 0)
    # The string sags a little between the stakes; on the right it ends behind the heap.
    (ax, ay), (bx, by), (rx, ry), (lx, ly) = STAKES
    for x in range(ax + 3, bx):
        c.put(x, ay + 1 + (2 if 24 < x < 58 else 1 if 12 < x < 68 else 0), "cream", 3 if x % 5 else 2)
    for y in range(ay + 3, ly):
        c.put(ax + 1, y, "cream", 3 if y % 5 else 2)
    for y in range(by + 3, ry):
        c.put(bx + 1, y, "cream", 3 if y % 5 else 2)
    for x, y in STAKES:
        c.box(x, y - 5, x + 2, y + 5, ("timber", 3), ("timber", 0))
        c.put(x + 1, y - 4, "timber", 4)
        c.marks([(x, y + 1, "cream", "342")])
        if season == "winter":
            c.marks([(x, y - 6, "meadow", "444"), (x, y - 5, "meadow", "441")])
    # The heap of field stones, the same as in the rim, in front of the last stake.
    for x0, y0, x1, y1, t, r in HEAP:
        stone(c, x0, y0, x1, y1, t, r, face=2)
    c.marks([(65, 62, "stone", "44"), (55, 71, "stone", "44"), (66, 73, "stone", "33")])
    if season == "winter":
        for x0, y0, x1, y1, _, r in HEAP:
            snow_on(c, (x0, y0, x1, y1), r, 3)
        c.marks([(24, 66, "meadow", "441"), (25, 60, "meadow", "4441"), (27, 53, "meadow", "441"), (28, 48, "meadow", "44"), (22, 71, "meadow", "4441")])
    return c


# ---- fish, sign, bucket, bubble, wish --------------------------------------------------
FISH = {
    "e-0": ["#....###...", "##.#######.", ".##########", "##.#######.", "#....##...."],
    "e-1": ["#...###....", "##########.", ".##########", "#..#######.", "....###...."],
    "d-0": [".........##", ".......####", ".....#####.", ".....#####.", ".....####..", "....#####..", ".#.###.....", ".####......",
            "..##.......", "...##......"],
    "d-1": [".........##", ".......####", ".....#####.", ".....#####.", ".....####..", "....#####..", "...###.....", "#####......",
            ".###.......", "..#........"],
    "n-0": ["..#..", ".###.", ".###.", "#####", "#####", ".###.", ".###.", "..#..", "..#..", ".###.", "##.##"],
    "n-1": ["..#..", ".###.", ".###.", "#####", "#####", ".###.", ".###.", "..##.", "..##.", ".####", ".#..#"],
}
# x, y of the middle, the picture, flip x, flip y, deep. Ten, in the order the game would add them.
SWIM = [(42, 40, "e-0", 0, 0, 0), (28, 28, "d-0", 1, 0, 0), (55, 31, "e-1", 1, 0, 1), (34, 52, "d-1", 0, 0, 0),
        (59, 45, "n-0", 0, 0, 0), (44, 25, "e-0", 0, 0, 1), (51, 57, "e-1", 0, 0, 0), (27, 40, "n-1", 0, 1, 1),
        (40, 62, "e-0", 1, 0, 1), (62, 22, "d-1", 1, 1, 0)]
def fish(name):
    """One shadow, all of one step: the game tints it to the darkest step of the water it swims in, or the next."""
    rows = FISH[name]
    c = Pic(len(rows[0]), len(rows), 0)
    stencil(c, 0, 0, rows, {"#": ("water", 1)})
    return c


def sign(winter=False):
    """A notice board under its own small gable, on one post: 22 by 30."""
    c = Pic(22, 30, 0)
    c.box(9, 22, 12, 28, ("bark", 3), ("bark", 1))
    c.rect(10, 22, 10, 28, "bark", 4)
    c.rect(8, 29, 13, 29, "stone", 0)
    c.box(1, 5, 20, 24, ("limewash", 5), ("bark", 1))
    c.rect(2, 6, 19, 6, "bark", 2)
    c.rect(2, 23, 19, 23, "bark", 3)
    c.rect(2, 7, 2, 22, "bark", 4)
    c.rect(19, 7, 19, 22, "bark", 2)
    c.rect(3, 7, 18, 7, "limewash", 4)
    roof = [".........oooo.........", "......oooollmooo......", "...ooollllmmmmmdooo...", "ooollllmmmmmmmmmmddooo",
            "ollmmmmmmmmmmmmmmmmddo", ".oooooooooooooooooooo."]
    stencil(c, 0, 0, roof, {"o": ("bark", 0), "l": ("bark", 5), "m": ("bark", 4), "d": ("bark", 3)})
    if winter:
        # One unbroken line along the top, so that the cap stands off the snowy ground; the roof shows under it.
        lie = [".........oooo.........", "......ooossssooo......", "...ooossssssssssooo...", "ooosst.sstt.sst.tssooo", "...t.......s....t....."]
        stencil(c, 0, 0, lie, {"o": ("water", 5), "s": ("meadow", 4), "t": ("meadow", 0)})
    return c


def bucket(full, winter=False):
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
    if winter:
        lie = ["...sst..........", ".ssst.......sst.", "..t..........t.."] if full else [
            ".sst............", ".ssssst....ssst.", "..ssssssssssst..", "..tsssssssstt..."]
        stencil(c, 0, 6 if full else 5, lie, {"s": ("meadow", 4), "t": ("meadow", 0)})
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


DIGITS = {"0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"], "2": ["111", "001", "111", "100", "111"],
          "3": ["111", "001", "111", "001", "111"], "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
          "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "001", "010", "010"], "8": ["111", "101", "111", "101", "111"],
          "9": ["111", "101", "111", "001", "111"]}


def count(n):
    """The population on the sign: white figures on ink."""
    text = str(n)
    c = Pic(4 * len(text) + 1, 7, 0)
    c.rect(0, 0, c.w - 1, 6, "bark", 0)
    for k, ch in enumerate(text):
        stencil(c, 1 + 4 * k, 1, DIGITS[ch], {"1": ("limewash", 6)})
    return c


def waters():
    with open(os.path.join(OUT, "waters.json")) as f:
        return {name: [tuple(t) for t in tones] for name, tones in json.load(f).items()}


# The river's water in winter is a step lighter than the palette's, so that the fish are seen in it.
WINTER_RIVER = [("water", k) for k in (0, 2, 3, 4, 5, 6, 6, 7)]


def parts():
    out = {"water-river": water(mask_a), "water-river-winter": water(mask_a, WINTER_RIVER)}
    for name, tones in waters().items():
        out[f"water-{name}"] = water(mask_a, tones, name)
    for s in SEASONS:
        out[f"rim-{s}"], out[f"pit-{s}"], out[f"reeds-{s}"] = rim_a(s), pit(s), reeds(s)
    for n in FISH:
        out[f"fish-{n}"] = fish(n)
    for w in (False, True):
        tail = "-winter" if w else ""
        out["sign" + tail], out["bucket-empty" + tail], out["bucket-full" + tail] = sign(w), bucket(False, w), bucket(True, w)
    out.update({f"count-{n}": count(n) for n in range(1, 11)})
    out.update({"bubble": bubble(), "wish": wish()})
    return out


def save(c, path):
    im = Image.fromarray(c.a, "P")
    im.putpalette(px.flat_palette())
    im.save(path, transparency=0)


# ---- review ---------------------------------------------------------------------------
def rgba(c, pal):
    return Image.fromarray(px.to_rgba(c.a, pal), "RGBA")


def pond(p, season, tint="river", n=10, full=True):
    """One whole pond, 80 by 104 with the tiles at the bottom."""
    home = px.variant_palette("home")
    pal = px.variant_palette("home" if season == "spring" else f"home-{season}")
    tail = "-winter" if season == "winter" else ""
    im = Image.new("RGBA", (80, 104))
    own = pal if tint == "river" else home
    im.alpha_composite(rgba(p[f"water-{tint}" + (tail if tint == "river" else "")], own), (0, 4))
    tones = [("water", k) for k in range(8)] if tint == "river" else waters()[tint]
    for x, y, name, fx, fy, deep in sorted(SWIM[:n], key=lambda f: -f[5]):
        f = p[f"fish-{name}"]
        c = Pic(f.w, f.h, 0)
        c.a[f.a > 0] = px.INDEX_OF[tones[2 if deep else 1]]
        f = rgba(c, own)
        f = f.transpose(Image.FLIP_LEFT_RIGHT) if fx else f
        f = f.transpose(Image.FLIP_TOP_BOTTOM) if fy else f
        im.alpha_composite(f, (x - f.width // 2, y - f.height // 2 + 24))
    im.alpha_composite(rgba(p[f"rim-{season}"], pal), (0, 4))
    im.alpha_composite(rgba(p[f"reeds-{season}"], pal), (0, 0))
    im.alpha_composite(rgba(p["sign" + tail], pal), (58, 6))
    im.alpha_composite(rgba(p[("bucket-full" if full else "bucket-empty") + tail], pal), (0, 82))
    return im


def review():
    p = parts()
    cells = [(s, pond(p, s, full=s != "winter")) for s in SEASONS]
    for s in ("spring", "winter"):
        im = Image.new("RGBA", (80, 104))
        im.alpha_composite(rgba(p[f"pit-{s}"], px.variant_palette("home" if s == "spring" else "home-winter")), (0, 4))
        cells.append((f"pit, {s}", im))
    cells += [(name, pond(p, "summer", name)) for name in waters()]
    z, per = 4, 5
    out = Image.new("RGB", (per * 88 * z, -(-len(cells) // per) * 110 * z), (70, 120, 50))
    d = ImageDraw.Draw(out)
    for i, (label, im) in enumerate(cells):
        x, y = i % per * 88 * z, i // per * 110 * z
        if "winter" in label:
            d.rectangle([x, y, x + 88 * z, y + 110 * z], fill=(233, 245, 247))
        big = im.resize((80 * z, 104 * z), Image.NEAREST)
        out.paste(big, (x + 16, y + 20), big)
        d.text((x + 6, y + 3), label, fill="black" if "winter" in label else "white", font_size=15)
    path = os.path.join(REVIEW, "fish-pond-parts.png")
    out.save(path)
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, pic in parts().items():
        save(pic, os.path.join(OUT, name + ".png"))
    if "--review" in sys.argv:
        review()

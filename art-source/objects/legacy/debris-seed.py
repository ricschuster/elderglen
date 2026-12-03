# Debris variety seed (note 119 step 12.13): three pebble clusters (`pebbles-a..c`, looks of a
# small stone) and three fallen branches (`branch-a..c`, looks of a twig). Run once:
#   python3 objects/legacy/debris-seed.py
# from art-source/. The PNGs are the source from then on and are not rewritten from here.
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "tools"))
import numpy as np  # noqa: E402
import px  # noqa: E402

LETTER = {"K": "stone", "B": "bark", "L": "leaf"}


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = {}

    def put(self, x, y, r, s, over=True):
        if 0 <= x < self.w and 0 <= y < self.h and (over or (x, y) not in self.p):
            self.p[(x, y)] = (r, s)

    def save(self, name):
        a = np.zeros((self.h, self.w), np.uint8)
        for (x, y), (r, s) in self.p.items():
            a[y, x] = px.INDEX_OF[(LETTER[r], s)]
        px.write_indexed(a, os.path.join(ROOT, name + ".png"))


def pebble(c, x, y, w, h, outline, moss=()):
    outline = outline and w >= 5 and h >= 4
    """A lit-from-upper-left pebble in a w by h box at x, y; moss = offsets of leaf pixels."""
    cells = {}
    for j in range(h):
        for i in range(w):
            nx = (i + 0.5) / w * 2 - 1
            ny = (j + 0.5) / h * 2 - 1
            if nx * nx + ny * ny > 1.15:
                continue
            light = -(nx * 0.6 + ny * 0.8)
            cells[(i, j)] = 4 if light > 0.35 else 3 if light > -0.05 else 2 if light > -0.5 else 1
    for (i, j), s in cells.items():
        edge = any((i + a, j + b) not in cells for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        low = (i + 1, j) not in cells or (i, j + 1) not in cells
        if edge and outline:
            s = 0
        elif low:
            s = 1
        c.put(x + i, y + j, "K", s)
    for i, j, t in moss:
        c.put(x + i, y + j, "L", t)


def pebbles_a():
    c = Canvas(14, 8)
    pebble(c, 1, 2, 5, 4, True)
    pebble(c, 7, 1, 6, 5, True, [(1, 0, 3), (2, 0, 4), (3, 0, 3)])
    pebble(c, 5, 5, 3, 2, False)
    pebble(c, 10, 6, 3, 2, False)
    pebble(c, 0, 6, 3, 2, False)
    return c


def pebbles_b():
    c = Canvas(12, 7)
    pebble(c, 3, 1, 6, 5, True, [(1, 0, 3), (2, 0, 4), (1, 1, 3)])
    pebble(c, 0, 3, 4, 3, True)
    pebble(c, 9, 4, 3, 3, False)
    c.put(2, 6, "L", 2)
    c.put(3, 6, "L", 3)
    c.put(8, 6, "L", 2)
    return c


def pebbles_c():
    c = Canvas(16, 8)
    pebble(c, 0, 3, 4, 4, True)
    pebble(c, 5, 2, 5, 4, True, [(2, 0, 3), (3, 0, 4)])
    pebble(c, 11, 1, 5, 4, True)
    pebble(c, 7, 6, 3, 2, False)
    pebble(c, 12, 5, 3, 2, False)
    pebble(c, 3, 0, 3, 2, False)
    c.put(5, 7, "L", 2)
    c.put(6, 7, "L", 3)
    return c


def limb(c, x0, y0, x1, y1, thick=2):
    """A stick as stair steps from x0,y0 to x1,y1: lit top, body, dark underside."""
    n = abs(x1 - x0)
    path = [(x0 + (1 if x1 > x0 else -1) * i, round(y0 + (y1 - y0) * i / max(n, 1))) for i in range(n + 1)]
    for x, y in path:
        if thick == 2:
            c.put(x, y - 1, "B", 5, over=False)
            c.put(x, y, "B", 3)
            c.put(x, y + 1, "B", 1, over=False)
        else:
            c.put(x, y, "B", 4)
            c.put(x, y + 1, "B", 1, over=False)
    return path


def leaf(c, x, y):
    c.put(x, y, "L", 4)
    c.put(x + 1, y, "L", 3)
    c.put(x, y + 1, "L", 2)
    c.put(x + 1, y + 1, "L", 1)


def branch_a():
    c = Canvas(18, 9)
    limb(c, 1, 6, 15, 3)
    limb(c, 8, 5, 13, 7, 1)  # a fork spreading down
    limb(c, 4, 5, 6, 3, 1)
    c.put(16, 3, "B", 6)
    c.put(16, 2, "B", 5)
    leaf(c, 11, 4)
    return c


def branch_b():
    c = Canvas(16, 8)
    limb(c, 1, 3, 12, 5)
    limb(c, 6, 4, 11, 1, 1)  # the fork rising
    limb(c, 12, 5, 14, 6, 1)
    c.put(0, 3, "B", 6)
    leaf(c, 8, 5)
    return c


def branch_c():
    c = Canvas(20, 10)
    limb(c, 1, 7, 18, 5)
    limb(c, 7, 6, 12, 2, 1)
    limb(c, 12, 5, 15, 8, 1)
    limb(c, 4, 7, 7, 8, 1)
    c.put(19, 5, "B", 6)
    c.put(0, 7, "B", 6)
    leaf(c, 14, 3)
    leaf(c, 9, 7)
    return c


for name, fn in [("pebbles-a", pebbles_a), ("pebbles-b", pebbles_b), ("pebbles-c", pebbles_c),
                 ("branch-a", branch_a), ("branch-b", branch_b), ("branch-c", branch_c)]:
    fn().save(name)

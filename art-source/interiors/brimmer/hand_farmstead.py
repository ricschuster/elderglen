"""N1f (note 142): the forest farmstead's signature pieces, drawn from hand coordinates.

    python3 art-source/interiors/brimmer/hand_farmstead.py [NAME ...]

Seed and shape pass in one: every shape is a box, a row list or an ellipse with its place written down
(no scatter, no random numbers). Light from the upper left; `O` is the set outline. A piece stands on
its block's lower rows. The counter is built on the approved counter pictures. `export.py` packs them
(`FARMSTEAD`).

    shop   keepers-counter 80x32 (a measure of feed, its scoop, a brass bell), halter-rack 48x48,
           feed-sacks 48x48, hay-barrow 32x48, egg-basket 32x32
    pen    pump-trough 48x32, milk-churns 32x32, byre-sill 16x32 (flat, in the opening from the shop)
    home   keepers-hearth 48x48 (unlit)
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


hf = _load("hfish_n1f", "hand_fisher.py")
hs, px, I, O, H, ST, CL, GD = hf.hs, hf.px, hf.I, hf.O, hf.H, hf.ST, hf.CL, hf.GD
new, R, OB, KEY, draw = hf.new, hf.R, hf.OB, hf.KEY, hf.draw


def ramp(name, top):
    return lambda s: I(name, max(0, min(s, top)))


SI, TH, WO, CO, WA = (ramp(n, t) for n, t in (("silver", 5), ("thatch", 7), ("wool", 5), ("cloth", 5), ("azure", 4)))


def egg(a, cx, cy, rx, ry, col, mid):
    """An outlined ellipse in `col`, lit from the upper left: the round form of every lump here."""
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if not (0 <= y < a.shape[0] and 0 <= x < a.shape[1]):
                continue
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 1:
                continue
            edge = ((x - cx) / (rx - 1)) ** 2 + ((y - cy) / (ry - 1)) ** 2 > 1
            t = ((x - cx) / rx + (y - cy) / ry) / 1.4
            a[y, x] = O if edge else col(mid + 1 if t < -.4 else mid - 1 if t > .45 else mid)


def rows(a, y0, spans, col, mid):
    """A solid from its silhouette: per row (x0, x1), outlined, the left edge lit and the right in shade."""
    n = len(spans)
    for j, (x0, x1) in enumerate(spans):
        y = y0 + j
        a[y, x0:x1 + 1] = O
        if j in (0, n - 1):
            continue
        w = x1 - x0 - 1
        a[y, x0 + 1:x1] = col(mid)
        a[y, x0 + 1:x0 + 1 + max(1, w // 4)] = col(mid + 1)
        a[y, x1 - max(1, w // 4):x1] = col(mid - 1)
    for j in range(n - 1):  # close the outline where the next row is wider or narrower
        (a0, a1), (b0, b1) = spans[j], spans[j + 1]
        y = y0 + j
        for lo, hi, yy in ((b0, a0, y + 1), (a0, b0, y), (a1, b1, y + 1), (b1, a1, y)):
            if lo < hi:
                a[yy, lo:hi + 1] = O


def straws(a, marks, light=7, dark=4):
    """Hand placed stalks: (x, y, length, slope sign, lit or not)."""
    for x, y, n, s, lit in marks:
        for k in range(n):
            a[y + (s * k) // 3, x + k] = TH(light if lit else dark)


def line(m, pts, col, w=1):
    """Pixels of `col` along straight runs between the points, `w` wide, into the dict `m`."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            x, y = round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)
            for i in range(w):
                m[x + i, y] = col


def lay(a, m):
    """Lay the pixels of `m` on the picture with the outline round them."""
    for x, y in m:
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if q not in m and 0 <= q[0] < a.shape[1] and 0 <= q[1] < a.shape[0]:
                a[q[1], q[0]] = O
    for (x, y), c in m.items():
        a[y, x] = c


# ---------------------------------------------------------------- keepers-counter 80x32
def keepers_counter():
    parts = [px.read_indexed(os.path.join(HERE, n + ".png"))
             for n in ("counter-left", "counter-mid", "counter-mid", "counter-mid", "counter-right")]
    a = np.hstack(parts).copy()
    # a round oak measure of loose grain, the scoop's tin mouth sunk in it, its oak handle standing out
    rows(a, 6, [(1, 18)] * 5 + [(2, 17)] * 3, H, 4)
    R(a, 2, 7, 17, 7, H(6))
    R(a, 2, 10, 17, 10, SI(2))
    draw(a, 1, 1, ["....OOOOOO........",
                   "..OOHGCHGGOOO.....",
                   ".OHGHGGCGHGGFOO...",
                   "OGCHGGHGGFGCGFFO..",
                   "OHGGCGGHGCGGFGEFO.",
                   "OGHGGGCGGGFGGCFEFO"])
    draw(a, 11, 0, ["......OO.",
                    "....OO65O",
                    "..OO654O.",
                    "OOd54OO..",
                    "OedcO....",
                    ".OdO....."])
    for x, y in ((21, 11), (23, 12), (24, 10), (27, 12), (30, 11)):  # a little feed spilled
        a[y, x] = TH(6)
    for x, y, n in ((38, 10, 5), (44, 12, 4), (33, 9, 4), (66, 11, 5)):  # knife and wear marks in the top
        a[y, x:x + n] = H(4)
    # the brass counter bell on its oak foot
    draw(a, 52, 4, ["....OO....",
                    "...OZYO...",
                    "..OOOOOO..",
                    ".OZZYYXXO.",
                    "OZZYYYYXWO",
                    "OZYYYYXXWO",
                    "OYYYYYXWWO",
                    "OOOOOOOOOO",
                    "O55444433O",
                    "OOOOOOOOOO"])
    return a


# ---------------------------------------------------------------- halter-rack 48x48
HALTER = [".....aaa.....",
          "...aabbbcc...",
          "..ab.....bc..",
          ".ab.......bc.",
          ".ab.......bc.",
          ".abbbbbbbbbc.",
          "..ab.....bc..",
          "..ab.....bc..",
          "..ab.....bc..",
          "...ab...bc...",
          "...ab...bc...",
          "...gbbbbbg...",
          "...a.....c...",
          "...ab...bc...",
          "....abbbc....",
          "......g......",
          "......t......",
          "......t......",
          ".......t.....",
          ".......tt....",
          "........t...."]


def halter(a, x, y, col):
    """A halter on its peg: the crown, a browband, cheek straps that draw in to the noseband, the lead below.
    Thin straps with the boards showing through, so no outline: a dark edge down and right of each strap."""
    key = {"a": col(4), "b": col(3), "c": col(2), "g": GD(4), "t": TH(6)}
    on = [(i, j, key[ch]) for j, r in enumerate(HALTER) for i, ch in enumerate(r) if ch != "."]
    for i, j, _ in on:
        a[y + j, x + i + 1] = a[y + j + 1, x + i] = H(1)
    for i, j, c in on:
        a[y + j, x + i] = c
    draw(a, x + 4, y - 2, ["OOOOO", "O655O"])


def strap_bell(a, x, y):
    """A small brass bell on a leather strap."""
    draw(a, x, y, ["..O..", ".O3O.", ".O3O.", ".O2O.", ".OOO.", "OZYXO", "OZYXO", "OYYWO", "OOOOO", "..X.."])


def halter_rack():
    a = new(48, 48)
    OB(a, 0, 2, 47, 46, H, 3)  # the boarded back, four wide boards
    R(a, 2, 17, 45, 17, H(2))
    for x, y, n in ((3, 9, 4), (20, 23, 6), (40, 24, 5), (15, 21, 3), (30, 9, 3), (3, 24, 3)):
        a[y, x:x + n] = H(2)
    OB(a, 0, 2, 47, 6, H, 5)  # the peg rail
    for x, y, n in ((9, 4, 4), (26, 5, 5), (38, 4, 3)):
        a[y, x:x + n] = H(4)
    halter(a, 1, 6, CO)
    halter(a, 34, 6, WA)
    strap_bell(a, 14, 6)
    strap_bell(a, 29, 6)
    # a loose oval coil of rope on the middle peg: two turns not quite in step, a tail with a frayed end
    m = {}
    ring = ((23, 7), (21, 9), (20, 12), (20, 16), (21, 19), (23, 21), (25, 20), (26, 17), (26, 12), (25, 9), (24, 7))
    line(m, ring, TH(5), 2)
    line(m, ((22, 10), (22, 16), (23, 18), (25, 16), (25, 11), (24, 9)), TH(4))
    line(m, ((25, 19), (27, 21), (27, 25)), TH(5))
    lay(a, m)
    for x, y in ((21, 9), (20, 11), (20, 13), (20, 15), (21, 18), (23, 21), (26, 18), (26, 15), (27, 13), (26, 10)):
        a[y, x] = TH(7)  # the twist, lit
    for x, y in ((21, 12), (21, 14), (21, 16), (22, 20), (25, 20), (27, 16), (27, 11), (27, 23)):
        a[y, x] = TH(3)
    a[25, 26] = a[26, 28] = TH(5)
    draw(a, 22, 5, ["OOOO", "O65O", "OCCO"])
    # the shelf and what stands on it: a pail, a scrubbing brush, a pail
    OB(a, 0, 42, 47, 46, H, 5)
    R(a, 1, 28, 46, 28, H(1))
    pail(a, 3, 29)
    pail(a, 32, 29)
    draw(a, 17, 33, ["...OOOOOOO...",
                     ".OO6555554OO.",
                     "O655555554443",
                     "OOOOOOOOOOOOO",
                     "OnmnmnmnmnmlO",
                     "OnmnmnmnmnmlO",
                     "OmlmlmlmlmlkO",
                     ".O.O.O.O.O.O."])
    a[46, 2:46] = H(3)
    a[47, 2:7] = O
    a[47, 41:46] = O
    return a


def pail(a, x, y):
    """A tin milk pail 13 by 14: the open mouth, the bail lying over the rim."""
    rows(a, y + 2, [(x, x + 12), (x, x + 12), (x, x + 12), (x, x + 12), (x + 1, x + 11), (x + 1, x + 11),
                    (x + 1, x + 11), (x + 1, x + 11), (x + 2, x + 10), (x + 2, x + 10), (x + 3, x + 9)], SI, 4)
    draw(a, x, y, ["...OOOOOOO...",
                   ".OOdcccccdOO.",
                   "OedbbbbbbbdeO",
                   "OOeeddddddOOO"])
    a[y + 7, x + 2:x + 11] = SI(3)


# ---------------------------------------------------------------- feed-sacks 48x48
def sack(a, x, y, mark, h=26):
    """A full tied sack 25 wide: a short neck with two ears, square shoulders, corners that sag at the foot."""
    rows(a, y + 5, [(x + 8, x + 16), (x + 5, x + 19), (x + 3, x + 21), (x + 2, x + 22), (x + 1, x + 23)]
         + [(x + 1, x + 23)] * (h - 14) + [(x, x + 24)] * 3 + [(x + 1, x + 23)], CL, 2)
    draw(a, x + 7, y, ["OO...O...OO",
                       "OnOOOnOOOmO",
                       ".OnmmnmmlO.",
                       "..OnmmmlO..",
                       "..OTSSSRO..",
                       "..OOOOOOO.."])
    for dx, dy, n in ((8, 7, 5), (13, 7, 3), (17, 7, 5), (4, 11, 4)):  # folds falling from the neck
        for k in range(n):
            a[y + dy + k, x + dx - (k if dx < 12 else -k) // 2] = CL(1)
    if mark:
        draw(a, x + 8, y + 13, mark)


WHEAT = ["....S....", ".S..S..S.", "..S.S.S..", ".S.SSS.S.", "..S.S.S..", "...SSS...", "....S....", "....S...."]
HOOF = ["...S.S...", "..SS.SS..", ".SSS.SSS.", ".SSS.SSS.", ".SSS.SSS.", ".SS...SS."]


def feed_sacks():
    a = new(48, 48)
    sack(a, 1, 2, None)
    sack(a, 23, 0, WHEAT)
    sack(a, 23, 22, HOOF)
    # the open sack in front: a rolled rim, a heap of grain, the scoop in it
    x, y = 0, 26
    rows(a, y + 4, [(x, x + 26)] * 6 + [(x + 1, x + 25)] * 6 + [(x, x + 26)] * 4 + [(x + 1, x + 25)], CL, 2)
    draw(a, x, y - 4, ["........OOOOOOOOOO.........",
                       "......OOHHHHGGGGFFOO.......",
                       "....OOHHGGHHGGGGGFFFOO.....",
                       "...OHHGGHGGGGHGGGGFFFEO....",
                       "..OHGGHGGGGHGGGGFGGFFFEO...",
                       ".OGGHGGGGHGGGGGGGGFGFFFEO..",
                       "OnnGGGGGGGGGGGGGGFFFFEElllO",
                       "OnnnnnnnmmmmmmmmmmmmmlllllO",
                       "OmnnnmmmmmmmmmmmmmmmlllllkO",
                       ".OOOOOOOOOOOOOOOOOOOOOOOOO."])
    draw(a, x + 13, y - 7, [".......OOO", "......O65O", ".....O54O.", ".OOOO54O..", "OeeedO3O..", "OeddddO...",
                            ".OddcO....", "..OOO....."])
    draw(a, x + 9, y + 9, WHEAT)
    for yy, dx in ((9, 3), (10, 3), (11, 4), (12, 4), (13, 5), (9, 22), (10, 22), (11, 21), (12, 21)):  # folds
        a[y + yy, x + dx] = CL(1)
    return a


# ---------------------------------------------------------------- hay-barrow 32x48
def hay_barrow():
    a = new(32, 48)
    K = H(1)
    # the far shaft and the far leg, behind the tray
    m = {}
    line(m, [(23, 26), (30, 22)], H(4), 1)
    lay(a, m)
    # the hay, forked on in lumps: a high crown left of the middle, a slump on the right
    top = {4: 20, 5: 17, 6: 15, 7: 14, 8: 13, 9: 12, 10: 12, 11: 11, 12: 11, 13: 11, 14: 11, 15: 12, 16: 12, 17: 13,
           18: 14, 19: 14, 20: 15, 21: 17, 22: 19, 23: 22}
    for x, y0 in top.items():
        for y in range(y0, 27):
            lit = (x - 4) * .5 + (y - y0)
            a[y, x] = TH(6 if lit < 6 else 5 if lit < 14 else 4)
        a[y0 - 1, x] = K
        for q, dx in ((top.get(x - 1, 27), -1), (top.get(x + 1, 27), 1)):  # close the steps of the outline
            for y in range(y0, q - 1):
                a[y, x + dx] = K
    straws(a, ((9, 13, 4, 1, 1), (12, 15, 5, 1, 1), (7, 17, 5, -1, 1), (6, 21, 4, 1, 1), (11, 20, 6, -1, 1),
               (17, 18, 4, 1, 1), (15, 23, 5, 1, 1), (13, 12, 3, 1, 1), (9, 23, 4, 1, 1),
               (14, 18, 3, -1, 0), (18, 22, 4, -1, 0), (8, 19, 3, 1, 0), (12, 24, 4, 1, 0), (20, 20, 3, 1, 0)), 7, 3)
    for x, y, c in ((6, 13, 5), (5, 12, 5), (4, 12, 6), (14, 9, 5), (15, 8, 6), (15, 7, 5), (20, 13, 5), (21, 12, 6),
                    (22, 12, 5), (3, 19, 5), (2, 18, 5), (24, 20, 5), (25, 20, 6), (11, 9, 5), (10, 9, 5), (9, 8, 6)):
        a[y, x] = TH(c)  # stalks that stick out of the heap
    # the tray: a lit rim board, two side boards that draw in to the foot
    rows(a, 25, [(3, 25), (3, 25), (3, 25), (4, 24), (4, 24), (4, 24), (5, 23), (5, 23), (6, 22), (6, 22)], H, 4)
    R(a, 4, 26, 24, 26, H(6))
    R(a, 5, 29, 23, 29, H(1))
    for x, y, n in ((6, 28, 4), (15, 28, 5), (12, 31, 5), (18, 32, 3)):
        a[y, x:x + n] = H(3)
    for x in (11, 19):  # the battens and their nails
        R(a, x, 27, x + 1, 33, H(5))
        a[27, x] = a[31, x] = SI(2)
    for x, y, n, s in ((5, 25, 4, 1), (13, 25, 3, 1), (20, 25, 4, 1)):  # hay over the rim
        straws(a, ((x, y, n, s, 1),))
    a[27, 8] = a[28, 8] = a[27, 17] = TH(6)
    # the near shaft from under the tray to its grip, and the leg it stands on
    m = {}
    line(m, [(21, 33), (24, 30), (30, 27)], H(5), 1)
    line(m, [(21, 34), (24, 31), (29, 28)], H(3), 1)
    line(m, [(20, 34), (20, 43)], H(4), 2)
    lay(a, m)
    R(a, 20, 34, 20, 42, H(5))
    a[27, 29:31] = H(6)
    # one small wheel seen a little from the side: a narrow oval, the tyre's edge on the right
    egg(a, 11, 37, 5.6, 7.4, SI, 2)
    egg(a, 10, 37, 5.6, 7.4, H, 5)
    egg(a, 10, 37, 3.9, 5.6, lambda s: H(1), 0)
    for k in range(-4, 5):
        a[37 + k, 10] = H(5)
    for dx, dy in ((-2, -2), (-1, -1), (1, 1), (2, 2), (-2, 2), (-1, 1), (1, -1), (2, -2)):
        a[37 + dy, 10 + dx] = H(4)
    draw(a, 9, 36, ["OOO", "OdO", "OOO"])
    return a


# ---------------------------------------------------------------- egg-basket 32x32
def eggs(a, spots):
    for x, y, c in spots:
        col, mid = {"w": (CL, 3), "b": (ramp("amber", 4), 3)}[c]
        draw(a, x, y, [".OOO.", "O...O", "O...O", "O...O", ".OOO."])
        R(a, x + 1, y + 1, x + 3, y + 3, col(mid))
        a[y + 1, x + 1] = a[y + 1, x + 2] = a[y + 2, x + 1] = col(mid + 1)
        a[y + 3, x + 2] = a[y + 3, x + 3] = a[y + 2, x + 3] = col(mid - 1)


def egg_basket():
    a = new(32, 32)
    # the handle, an arch over the eggs
    m = {}
    line(m, ((6, 18), (6, 14), (8, 10), (11, 8), (20, 8), (23, 10), (25, 14), (25, 18)), TH(5))
    line(m, ((7, 14), (9, 10), (11, 9), (20, 9), (22, 10), (24, 14)), TH(3))
    lay(a, m)
    for x, y in ((6, 15), (7, 12), (10, 8), (13, 8), (16, 8), (19, 8)):
        a[y, x] = TH(7)
    eggs(a, ((9, 12, "w"), (13, 11, "b"), (17, 12, "w"), (7, 15, "b"), (11, 15, "w"), (15, 15, "w"), (19, 15, "b")))
    rows(a, 18, [(4, 27), (4, 27), (4, 27), (5, 26), (5, 26), (6, 25), (6, 25), (7, 24), (8, 23)], TH, 5)
    R(a, 5, 19, 26, 19, TH(7))
    for x in (7, 11, 16, 20, 24):
        a[19, x] = TH(5)
    for y, xs in ((21, (7, 11, 15, 19, 23)), (23, (9, 13, 17, 21))):  # the weave: over and under strokes
        for x in xs:
            a[y, x:x + 2] = TH(7 if x < 14 else 6)
            a[y + 1, x:x + 2] = TH(3)
    # a low oak stand
    OB(a, 3, 26, 28, 29, H, 5)
    a[28, 4:28] = H(3)
    a[27, 9:13] = a[27, 20:23] = H(4)
    for x in (4, 24):
        OB(a, x, 28, x + 3, 31, H, 3)
    return a


# ---------------------------------------------------------------- dairy-shelf 32x32
def dairy_shelf():
    """The shop's own shelf: whole cheeses and butter above, stoneware crocks tied with cloth below."""
    a = new(32, 32)
    R(a, 0, 1, 31, 31, O)
    R(a, 1, 2, 30, 3, H(6))
    R(a, 1, 3, 30, 3, H(5))
    R(a, 2, 5, 29, 28, H(1))
    for x in (1, 30):
        R(a, x, 5, x, 28, H(3))
    for y in (15, 29):
        R(a, 1, y, 30, y, H(6))
        R(a, 1, y + 1, 30, y + 1, H(3))
    for x, y, n in ((6, 2, 4), (19, 3, 5), (9, 29, 3), (22, 29, 4), (12, 15, 3)):
        a[y, x:x + n] = H(4)
    # two whole cheeses stacked, a red waxed one with a wedge out, a butter pat on its board
    draw(a, 2, 6, [".OOOOOOOO.",
                   "OZZZZZYYYO",
                   "OYXXXXXWWO",
                   "OOOOOOOOOO",
                   "OZZZZYYYYO",
                   "OYYYYXXXXO",
                   "OXXXXXWWWO",
                   "OXWWWWWVVO",
                   ".OOOOOOOO."])
    draw(a, 13, 7, ["..OOOOOO..",
                    ".OTTTTTSO.",
                    "OTTTZTSSSO",
                    "OTTZZYSSSO",
                    "OSZZZYYSRO",
                    "OSYYXXXXRO",
                    "ORYYXXXXRO",
                    ".OOOOOOOO."])
    draw(a, 23, 10, [".OOOO.", "OnnnmO", "OnmmlO", "O5444O", "OOOOOO"])
    # three crocks, each its own height
    draw(a, 2, 18, [".OnnnmO.", "OnOOOOmO", "OOeeddOO", "OeeeddcO", "OeKKKKcO", "OeeeddcO", "OedddccO", "OdddcccO", "OddccccO",
                    "OdcccccO", ".OOOOOO."])
    draw(a, 11, 17, ["..OOOOOO..", ".OTTSSSRO.", "OTOOOOOORO", "OOHHGGGFOO", "OHHGGGGFFO", "OHGGGGGFEO", "OCCCCCCCCO", "OGGGGGFFEO",
                     "OGGGGFFFEO", "OGGGFFFEEO", "OFFFFFEEEO", ".OOOOOOOO."])
    draw(a, 22, 20, [".OnnmO.", "OnOOOmO", "OOeedOO", "OeeddcO", "OeKKKcO", "OeddccO", "OdddccO", "OddcccO", ".OOOOO."])
    a[31, 1:31] = O
    return a


# ---------------------------------------------------------------- hearth-bench 32x16
def hearth_bench():
    """A low oak bench with a red cushion, in the look of the inn's bench: nothing above the seat."""
    a = new(32, 16)
    OB(a, 0, 4, 31, 12, H, 4)
    R(a, 1, 5, 30, 5, H(5))
    R(a, 1, 10, 30, 10, H(6))
    R(a, 1, 11, 30, 11, H(3))
    for x, y, n in ((2, 7, 3), (1, 9, 2), (26, 6, 4), (27, 8, 3)):
        a[y, x:x + n] = H(3)
    R(a, 3, 12, 28, 13, O)
    R(a, 6, 12, 25, 12, H(2))
    for x in (2, 26):
        OB(a, x, 12, x + 3, 15, H, 4)
        a[13, x + 1] = H(3)
    OB(a, 6, 2, 25, 10, CO, 3)
    R(a, 7, 3, 24, 3, CO(5))
    R(a, 7, 3, 7, 9, CO(4))
    R(a, 7, 9, 24, 9, CO(2))
    R(a, 24, 4, 24, 9, CO(2))
    for x, y in ((11, 6), (16, 5), (21, 6)):  # the tufts and a crease from each
        a[y, x] = CO(1)
        a[y + 1, x - 1] = CO(2)
    a[4, 9:12] = CO(4)
    return a


# ---------------------------------------------------------------- hay-trusses 32x48
def truss(a, x, y, w, marks):
    """A cut truss of hay: a squared block, its lit top, two cords, cut stalk ends."""
    OB(a, x, y, x + w, y + 11, TH, 5)
    R(a, x + 1, y + 1, x + w - 1, y + 2, TH(6))
    R(a, x + 1, y + 9, x + w - 1, y + 10, TH(4))
    straws(a, tuple((x + dx, y + dy, n, s, lit) for dx, dy, n, s, lit in marks), 7, 3)
    for cx in (x + 3, x + w - 4):
        R(a, cx, y + 1, cx, y + 10, TH(3))
        a[y + 1, cx] = a[y + 2, cx] = TH(7)
    for q in ((x, y), (x + w, y), (x, y + 11), (x + w, y + 11)):
        a[q[1], q[0]] = 0
    for dy in (3, 6, 8):  # the cut ends: ragged at both sides, pressed layers between
        a[y + dy, x] = TH(5)
        a[y + dy + 1, x + w] = TH(4)
        a[y + dy, x + 1:x + 3] = TH(3 if dy == 6 else 6)
        a[y + dy, x + w - 2:x + w] = TH(3)


def hay_trusses():
    a = new(32, 48)
    truss(a, 6, 14, 18, ((4, 2, 4, 1, 1), (8, 3, 5, 1, 1), (6, 6, 4, -1, 0), (10, 8, 4, -1, 0), (5, 8, 3, 1, 1), (10, 5, 3, 1, 1),
                          (5, 5, 2, 1, 0)))
    truss(a, 2, 25, 22, ((4, 3, 5, 1, 1), (10, 2, 4, 1, 1), (6, 7, 5, 1, 0), (12, 5, 5, -1, 1), (14, 8, 3, 1, 0), (9, 5, 3, 1, 0),
                          (5, 9, 4, -1, 1), (14, 3, 3, 1, 0)))
    truss(a, 0, 36, 24, ((4, 3, 3, 1, 1), (8, 4, 6, 1, 1), (5, 8, 5, -1, 0), (14, 3, 4, 1, 0), (15, 7, 4, -1, 1), (12, 8, 3, 1, 1),
                          (6, 6, 3, 1, 0), (10, 2, 3, 1, 1)))
    for x, y, c in ((11, 13, 6), (10, 12, 5), (19, 13, 5), (20, 12, 6), (1, 31, 5), (4, 24, 5), (3, 23, 6), (24, 34, 5)):
        a[y, x] = TH(c)
    # a hay fork leaning on the stack, tines up
    m = {}
    line(m, ((26, 46), (28, 18)), H(5))
    line(m, ((27, 46), (29, 18)), H(3))
    line(m, ((26, 9), (26, 14), (27, 16), (30, 16), (31, 14), (31, 9)), SI(3))
    line(m, ((28, 17), (29, 17)), SI(2))
    lay(a, m)
    return a


# ---------------------------------------------------------------- straw-drift 48x32 (flat)
def straw_drift():
    """Trodden straw with no edge: close stalks in the middle, then single dark ones further and further out."""
    a = new(48, 32)
    straws(a, ((3, 14, 3, 1, 0), (6, 7, 3, -1, 0), (8, 22, 4, 1, 0), (13, 3, 3, 1, 0), (24, 2, 4, 1, 0), (35, 5, 3, -1, 0),
               (42, 11, 3, 1, 0), (43, 19, 3, -1, 0), (36, 26, 4, 1, 0), (26, 28, 3, 1, 0), (15, 27, 4, -1, 0),
               (9, 11, 4, 1, 0), (8, 17, 5, 1, 0), (14, 8, 5, 1, 0), (22, 6, 4, -1, 0), (30, 8, 5, 1, 0), (37, 13, 4, -1, 0),
               (37, 19, 4, 1, 0), (31, 23, 5, -1, 0), (21, 24, 5, 1, 0), (14, 21, 5, -1, 0)), 6, 4)
    straws(a, ((13, 13, 6, 1, 0), (20, 11, 6, -1, 0), (28, 12, 6, 1, 0), (32, 17, 5, 1, 0), (24, 20, 6, -1, 0), (16, 18, 6, 1, 0),
               (21, 16, 7, 1, 0), (28, 18, 5, -1, 0)), 6, 5)
    straws(a, ((15, 15, 5, 1, 1), (18, 12, 5, 1, 1), (24, 10, 5, 1, 1), (25, 14, 6, 1, 1), (30, 15, 5, -1, 1), (20, 20, 5, 1, 1),
               (27, 21, 5, 1, 1), (13, 17, 4, -1, 1), (33, 11, 4, 1, 1), (18, 9, 4, -1, 1)), 6, 4)
    for x, y in ((19, 13), (27, 15), (22, 20), (32, 14)):
        a[y, x] = TH(7)
    return a


# ---------------------------------------------------------------- milk-churns 32x32
def churn(a, x, y, h):
    """A tin milk churn 15 wide: a mushroom lid, a neck, sloping shoulders, two hoops, a side handle."""
    rows(a, y + 5, [(x + 4, x + 10), (x + 3, x + 11), (x + 2, x + 12), (x + 1, x + 13)]
         + [(x, x + 14)] * (h - 11) + [(x + 1, x + 13), (x + 1, x + 13)], SI, 4)
    draw(a, x + 2, y, ["...OOOOO...",
                       ".OOffeedOO.",
                       "OffeeedddcO",
                       "OOOOOOOOOOO",
                       "..OeeddcO.."])
    for yy in (y + 11, y + h - 5):
        R(a, x + 1, yy, x + 13, yy, SI(2))
        a[yy - 1, x + 1:x + 13] = SI(5)
    R(a, x + 3, y + 13, x + 3, y + h - 7, SI(5))


def milk_churns():
    a = new(32, 32)
    churn(a, 1, 3, 24)
    churn(a, 16, 7, 25)
    return a


# ---------------------------------------------------------------- pump-trough 48x32
def pump_trough():
    a = new(48, 32)
    # the stone trough: a pale rim, water to the brim, a front of three big stones
    R(a, 0, 11, 38, 30, O)
    R(a, 1, 12, 37, 29, ST(3))
    R(a, 1, 12, 37, 13, ST(4))
    R(a, 1, 12, 2, 21, ST(4))
    R(a, 4, 14, 34, 19, O)
    R(a, 5, 15, 33, 18, WA(2))
    R(a, 5, 15, 33, 15, WA(1))
    for x, y, n in ((7, 17, 6), (16, 16, 4), (12, 18, 5), (28, 17, 4), (21, 18, 3)):
        a[y, x:x + n] = WA(3)
    a[17, 8:11] = WA(4)
    R(a, 1, 20, 37, 20, ST(4))
    R(a, 1, 21, 37, 21, O)
    R(a, 1, 22, 37, 22, ST(4))
    R(a, 1, 28, 37, 29, ST(2))
    for x in (13, 26):
        R(a, x, 22, x, 29, ST(1))
        a[23:28, x + 1] = ST(4)
    for x, y, n in ((5, 25, 3), (18, 26, 4), (31, 24, 3), (8, 27, 2)):
        a[y, x:x + n] = ST(2)
    # the iron pump on an oak post, its spout over the water, the handle swung out right
    OB(a, 37, 6, 45, 31, H, 4)
    a[8:30, 41] = H(3)
    draw(a, 35, 0, ["...OOOOOO....",
                    "..OedccbbO...",
                    "..OOOOOOOOOO.",
                    "..OedccbOedcO",
                    "..OedccbOOObO",
                    "..OOOOOOO.ObO",
                    "..........ObO",
                    "..........ObO",
                    "..........ObO",
                    "..........OcO",
                    "..........OOO"])
    draw(a, 27, 6, [".OOOOOOOOOO", "OedddddcccO", "OdccccccbbO", "OdcOOOOOOOO", "OcbO.......", "OOOO......."])
    draw(a, 28, 12, ["NN", "NM", "NM", "NM", "NN"])
    a[17, 26:32] = WA(4)
    return a


# ---------------------------------------------------------------- byre-sill 16x32 (flat), byre-post 16x32
def byre_sill():
    """Three worn doorstep stones level with both floors: no outline, only joints, so it lies flat."""
    a = new(16, 32)
    a[:, :] = ST(3)
    # two joints, neither quite straight
    for x in range(16):
        a[10 if x < 9 else 11, x] = ST(2)
        a[21 if x > 5 else 20, x] = ST(2)
    a[10, 0] = a[11, 15] = a[20, 0] = a[21, 15] = ST(1)
    a[:, 0] = ST(2)
    a[:, 15] = ST(2)
    R(a, 0, 0, 15, 2, ST(1))  # the wall's shade at both ends
    R(a, 0, 30, 15, 31, ST(1))
    for x, y, n in ((5, 5, 5), (4, 6, 4), (6, 14, 6), (5, 15, 8), (6, 16, 4), (5, 25, 5), (7, 26, 4)):
        a[y, x:x + n] = ST(4)  # the middle worn pale by feet
    for x, y, n in ((3, 8, 3), (11, 5, 2), (2, 13, 2), (10, 18, 3), (3, 23, 2), (11, 28, 2)):
        a[y, x:x + n] = ST(2)
    return a


def byre_post():
    """The oak post that ends the wall over the opening, its foot on a stone pad."""
    a = new(16, 32)
    OB(a, 1, 8, 14, 13, H, 5)
    R(a, 2, 9, 13, 9, H(6))
    R(a, 2, 12, 13, 12, H(3))
    OB(a, 3, 13, 12, 28, H, 4)
    R(a, 4, 14, 5, 27, H(5))
    R(a, 10, 14, 11, 27, H(3))
    a[14, 4:12] = H(2)
    for x, y, n in ((7, 16, 5), (8, 22, 4), (6, 19, 3)):
        R(a, x, y, x, y + n - 1, H(3))
    a[11, 4] = a[11, 11] = O
    OB(a, 2, 27, 13, 31, ST, 3)
    R(a, 3, 28, 12, 28, ST(4))
    a[30, 8:12] = ST(2)
    return a


# ---------------------------------------------------------------- keepers-hearth 48x48
def keepers_hearth():
    a = new(48, 48)
    # the limewashed cob breast: rounded shoulders that draw in to the flue
    rows(a, 0, [(15, 32), (14, 33), (14, 33), (13, 34), (13, 34), (12, 35), (11, 36), (10, 37), (8, 39), (6, 41),
                (5, 42), (4, 43)], CL, 3)
    rows(a, 15, [(2, 45)] * 32, CL, 3)
    for y in range(1, 46):  # the lit side is a narrow edge, not a white band
        if 12 <= y <= 15:
            continue
        left = int(np.flatnonzero(a[y])[0])
        a[y, left + 3:24][a[y, left + 3:24] == CL(4)] = CL(3)
    for x, y, n in ((18, 4, 3), (26, 7, 4), (14, 9, 3), (6, 22, 3), (39, 27, 3), (5, 36, 3), (40, 40, 3), (38, 20, 3)):
        a[y, x:x + n] = CL(2)
    # the arch: broad fieldstones round a dark, unlit fireplace
    for y in range(20, 47):
        for x in range(8, 40):
            d = ((x - 23.5) / 15.5) ** 2 + ((min(y, 34) - 34) / 14) ** 2
            if d <= 1:
                a[y, x] = ST(3)
            if 1 >= d > .86:
                a[y, x] = O
            if d <= .5:
                a[y, x] = O
            if d <= .42:
                a[y, x] = ST(0) if y < 40 else ST(1)
    for x, y in ((9, 32), (10, 39), (37, 32), (36, 39)):  # joints of the jambs
        R(a, x, y, x + 3, y, ST(1))
        a[y + 1, x:x + 3] = ST(4)
    for x, y, dx in ((12, 25, 1), (18, 21, 1), (28, 21, -1), (34, 25, -1), (23, 20, 0)):  # joints of the ring
        for k in range(4):
            if a[y + k, x + dx * k // 2] != O:
                a[y + k, x + dx * k // 2] = ST(1)
    for x, y, n in ((15, 24, 3), (20, 22, 3), (25, 22, 3), (30, 24, 2), (10, 29, 2)):
        a[y, x:x + n] = ST(4)
    # a black kettle on its chain
    R(a, 23, 26, 23, 30, SI(3))
    draw(a, 17, 29, ["....OOOOO....",
                     "..OfeeeddOO..",
                     ".Oe.......dO.",
                     ".OOOOOOOOOOO.",
                     "OeffeeeddddcO",
                     ".OOOOOOOOOOO.",
                     ".OdccbbbbbaO.",
                     "OcdccbbbbbbaO",
                     "OcdccbbbbbaaO",
                     ".OccbbbbbaaO.",
                     "..OOOOOOOOO.."])
    hs.logs(a, 15, 45)
    # the oak mantel with a milk jug, a plate and three cow bells under it
    OB(a, 0, 12, 47, 17, H, 5)
    R(a, 1, 16, 46, 16, H(3))
    for x, y, n in ((6, 14, 6), (21, 15, 8), (37, 14, 5)):
        a[y, x:x + n] = H(3)
    draw(a, 37, 3, ["..OOOO...", ".OnnmlO..", ".OOOOOOO.", "..OnmlOlO", ".OnnmmOlO", ".OMLLKOO.", ".OnnmmlO.", ".OnmmllO.", "..OOOOO.."])
    draw(a, 2, 5, ["..OOOOO..", ".OnnnnmO.", "OnnMLMnmO", "OnMnnnLmO", "OnnLMLmlO", ".OnnmmlO.", "..OOOOO.."])
    for x in (5, 38):
        draw(a, x, 17, ["..O..", ".OOO.", "OZYXO", "OYYXO", "OYXWO", "OOOOO", "..O.."])
    a[47, 1:47] = O
    return a


PIECES = {"keepers-counter": keepers_counter, "halter-rack": halter_rack, "feed-sacks": feed_sacks,
          "hay-barrow": hay_barrow, "egg-basket": egg_basket, "pump-trough": pump_trough,
          "milk-churns": milk_churns, "byre-sill": byre_sill, "byre-post": byre_post,
          "dairy-shelf": dairy_shelf, "hearth-bench": hearth_bench, "hay-trusses": hay_trusses,
          "straw-drift": straw_drift, "keepers-hearth": keepers_hearth}
NAMES = list(PIECES)


def load():
    """The pieces as drawn: every farmstead PNG in this folder, by name."""
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    for n in sys.argv[1:] or PIECES:
        px.write_indexed(PIECES[n](), os.path.join(HERE, n + ".png"))
    print(f"wrote {len(sys.argv[1:] or PIECES)} farmstead pictures")


if __name__ == "__main__":
    main()

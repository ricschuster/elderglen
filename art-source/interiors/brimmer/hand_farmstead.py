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


# ---------------------------------------------------------------- keepers-counter 80x32
def keepers_counter():
    parts = [px.read_indexed(os.path.join(HERE, n + ".png"))
             for n in ("counter-left", "counter-mid", "counter-mid", "counter-mid", "counter-right")]
    a = np.hstack(parts).copy()
    # a round oak measure heaped high with grain
    rows(a, 6, [(1, 17), (1, 17), (1, 17), (1, 17), (2, 16), (2, 16), (2, 16), (3, 15)], H, 4)
    R(a, 2, 10, 16, 10, SI(2))
    draw(a, 1, 0, ["....OOOOOO.......",
                   "...OHHGGGFOO.....",
                   "..OHHGHGGGFFO....",
                   ".OHHGGGGHGGFFO...",
                   "OGHGGHGGGGGFFEO..",
                   "OHGGGGGHGGFGFFFO.",
                   "OOOOOOOOOOOOOOOOO"])
    # the tin scoop on the top beside it, its oak handle to the right, a little feed spilled
    draw(a, 20, 5, [".OOOOOO........",
                    "OGHGGedO.......",
                    "OHGGedcOOOOOOO.",
                    "OfeeddcO655544O",
                    "OeddccbOOOOOOO.",
                    ".OOOOOO........"])
    draw(a, 36, 10, ["..G..", "GG.G."])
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
def collar(a, x, y, col, mid):
    """A cow's collar hung from a peg: a broad leather loop, a buckle, a big bell at the foot."""
    egg(a, x + 6, y + 8, 6.6, 8.6, col, mid)
    for yy in range(y + 3, y + 14):  # the open middle
        for xx in range(x + 2, x + 11):
            if ((xx - x - 6) / 4.4) ** 2 + ((yy - y - 8) / 6.2) ** 2 <= 1:
                e = ((xx - x - 6) / 3.4) ** 2 + ((yy - y - 8) / 5.2) ** 2 > 1
                a[yy, xx] = O if e else H(3)
    draw(a, x + 3, y - 2, ["..OOO..", "..O6O..", "..O5O.."])
    draw(a, x + 2, y + 13, ["..OOOOO..",
                            ".OZYYYXO.",
                            ".OZYYXWO.",
                            "OZYYYYXWO",
                            "OYYYYYXWO",
                            "OOOOOOOOO",
                            "...OXO...",
                            "...OOO..."])


def halter_rack():
    a = new(48, 48)
    OB(a, 0, 2, 47, 46, H, 3)  # the boarded back, four wide boards
    for y in (13, 24):
        R(a, 2, y, 45, y, H(1))
        R(a, 2, y + 1, 45, y + 1, H(4))
    for x, y, n in ((3, 8, 5), (20, 11, 6), (40, 17, 4), (16, 21, 3), (30, 9, 3), (3, 21, 2)):
        a[y, x:x + n] = H(2)
    OB(a, 0, 2, 47, 6, H, 5)  # the peg rail
    collar(a, 2, 5, CO, 3)
    collar(a, 33, 5, WA, 2)
    # a coil of halter rope between them, its end hanging with a knot
    egg(a, 24, 14, 7.6, 7.6, TH, 5)
    egg(a, 24, 14, 5, 5, TH, 5)
    egg(a, 24, 14, 3.2, 3.2, lambda s: H(2), 2)
    for x, y in ((18, 12), (20, 9), (24, 8), (28, 9), (30, 13), (29, 17), (25, 20), (20, 18)):
        a[y, x] = TH(3)
    draw(a, 22, 4, ["OOO", "O6O", "OGO", "OGO"])
    draw(a, 26, 20, [".OGO", ".OFO", "OGGO", "OFFO", ".OO."])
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
    rows(a, 6, [(12, 18), (9, 22), (7, 24), (5, 26), (4, 27), (3, 28), (2, 29), (2, 29), (1, 30), (1, 30), (0, 31),
                (0, 31), (0, 31), (0, 31), (0, 31), (1, 30), (1, 30), (2, 29)], TH, 6)
    straws(a, ((10, 9, 6, 1, 1), (17, 8, 5, 1, 1), (6, 12, 7, 1, 1), (14, 12, 6, -1, 1), (3, 16, 6, 1, 1),
               (11, 17, 8, 1, 1), (20, 13, 5, 1, 0), (22, 17, 6, 1, 0), (5, 19, 5, -1, 0), (15, 20, 7, -1, 0),
               (9, 14, 4, -1, 0), (18, 16, 4, 1, 0), (24, 20, 5, -1, 0), (4, 21, 4, 1, 1)))
    for x, y in ((0, 14), (31, 13), (8, 6), (22, 6), (0, 20), (31, 21)):  # loose ends past the outline
        a[y, x] = TH(5)
    # the cart's side: two broad boards and the shafts running out to the left foot
    OB(a, 0, 23, 31, 32, H, 4)
    R(a, 2, 27, 29, 27, H(2))
    R(a, 2, 28, 29, 28, H(5))
    for x in (4, 26):
        OB(a, x, 21, x + 3, 33, H, 5)
    draw(a, 1, 33, ["OOOO", "O53O", "O53O", "O53O", "O53O", "O53O", "O53O", "O53O", "O53O", "O53O", "O53O", "O53O", "OOOO"])
    # one big spoked wheel, iron tyre
    egg(a, 19, 35, 11.6, 11.6, SI, 2)
    egg(a, 19, 35, 10.2, 10.2, H, 5)
    egg(a, 19, 35, 7.6, 7.6, lambda s: O, 0)
    for k in range(-6, 7):
        a[35 + k, 18:21] = [H(5), H(4), H(2)]
        a[34:37, 19 + k] = [H(5), H(4), H(2)]
    for k in range(-4, 5):
        a[35 + k, 19 + k] = H(4)
        a[35 + k, 19 - k] = H(4)
    egg(a, 19, 35, 3, 3, SI, 3)
    return a


# ---------------------------------------------------------------- egg-basket 32x32
def eggs(a, spots):
    for x, y, c in spots:
        col, mid = {"w": (CL, 3), "b": (ramp("amber", 4), 3), "g": (ramp("sage", 4), 3)}[c]
        egg(a, x, y, 3.6, 4.3, col, mid)


def egg_basket():
    a = new(32, 32)
    # the handle, an arch over the eggs
    egg(a, 15.5, 11, 12.6, 11, TH, 5)
    egg(a, 15.5, 12, 9.6, 9, lambda s: O, 0)
    for y in range(4, 22):
        for x in range(7, 25):
            if ((x - 15.5) / 8.6) ** 2 + ((y - 12) / 8) ** 2 <= 1:
                a[y, x] = 0
    eggs(a, ((10, 9, "w"), (16, 8, "b"), (22, 9, "w"), (7, 13, "b"), (13, 12, "w"), (19, 12, "w"), (25, 13, "b")))
    rows(a, 15, [(1, 30), (1, 30), (1, 30), (2, 29), (2, 29), (2, 29), (3, 28), (3, 28), (4, 27), (4, 27), (5, 26),
                 (6, 25)], TH, 5)
    R(a, 2, 16, 29, 16, TH(7))
    R(a, 2, 17, 29, 17, TH(4))
    for y, off in ((19, 0), (22, 2), (25, 0)):  # the weave: broad over and under strokes
        for x in range(4 + off, 27, 5):
            if a[y, x] != O and a[y, x + 2] != O:
                a[y, x:x + 3] = TH(6)
                a[y + 1, x:x + 3] = TH(3)
    # a low oak stand
    OB(a, 1, 26, 30, 29, H, 5)
    for x in (2, 26):
        OB(a, x, 28, x + 3, 31, H, 3)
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
    churn(a, 1, 0, 27)
    churn(a, 16, 4, 28)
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


# ---------------------------------------------------------------- byre-sill 16x32
def byre_sill():
    a = new(16, 32)
    OB(a, 4, 0, 11, 31, H, 4)
    R(a, 5, 0, 5, 31, H(5))
    R(a, 10, 0, 10, 31, H(3))
    a[0, 5:11] = H(3)
    for x, y, n in ((7, 4, 6), (8, 13, 7), (6, 20, 5), (9, 25, 4)):  # worn grain along the board
        R(a, x, y, x, y + n - 1, H(3))
    for y in (2, 28):
        draw(a, 7, y, ["OO", "O6"])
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
                     "..OOcbbbbOO..",
                     ".Oc.......bO.",
                     ".OOOOOOOOOOO.",
                     "OcdcccbbbbbaO",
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
          "milk-churns": milk_churns, "byre-sill": byre_sill, "keepers-hearth": keepers_hearth}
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

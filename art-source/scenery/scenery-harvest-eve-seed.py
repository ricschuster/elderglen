"""Seed for package A6b: the Harvest Showing on the green, Hollow Eve's maze and the Beach's
Lamplight Evening (note 147). `python3 scenery-harvest-eve-seed.py <folder>` writes a trial.
Frozen: the PNGs had a hand pass. The hedge itself is hedge-maze-seed.py."""
import importlib.util
import json
import math
import os

import numpy as np
from PIL import Image

from scenery_lib import HERE, c, curve, foot, grid, h2, new, over, px, save, stone, tufts, wrap_outline
from scenery_shapes import beam, dot, line, poly, rect, ripple

_spec = importlib.util.spec_from_file_location("fair", os.path.join(HERE, "scenery-fair-seed.py"))
fair = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fair)
W, CR = fair.W, fair.CR
G = {**fair.G, "f": ("amber", 4), "e": ("amber", 1), "E": ("amber", 0), "H": ("hair", 3), "q": ("cloth", 1), "1": ("needle", 2),
     "2": ("needle", 3), "3": ("needle", 4), "4": ("needle", 5), "i": ("silver", 4), "I": ("silver", 5), "j": ("silver", 2), "J": ("silver", 1),
     "A": ("fruit", 2), "F": ("fruit", 3), "u": ("moss", 1), "U": ("moss", 3), "W": ("limewash", 6), "v": ("limewash", 3), "V": ("limewash", 2), "x": ("root", 1), "X": ("limewash", 5)}


# ---------------------------------------------------------------- round things
def gourd(pic, cx, cy, rx, ry, ramp="amber", seed=0, ribs=2.2, top=3, stem=True, stripe=None):
    """A ribbed gourd lit from the upper left, with its own dark line and a dry stalk."""
    H, Wd = pic.shape
    for y in range(max(0, int(cy - ry - 1)), min(H, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(Wd, int(cx + rx + 2))):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = abs(u) ** 2.3 + abs(v) ** 2.3
            if d > 1:
                continue
            half = math.sqrt(max(0.05, 1 - v * v))
            rib = math.asin(max(-1, min(1, u / half))) * ribs
            s = top - 0.9 * u - 1.1 * v
            r = abs(rib - round(rib))
            if r > 0.4:
                s -= 1
            col = ramp
            if stripe and r < 0.17:
                col, s = stripe, s
            if d > 1 - 2.1 / min(rx, ry) and (u * 0.5 + v) > -0.2 or d > 1 - 1.3 / min(rx, ry):
                s = 0
            elif u < -0.2 and v < -0.35 and r < 0.2:
                s += 1
            pic[y, x] = c(col, int(round(max(0, min(4, s)))))
    if stem:
        x, y = int(cx), int(cy - ry)
        over(pic, grid(".uU\n.u.\nuUu", G), x - 1, y - 2)
    return pic


FACE = ["o...o", "o...o", ".....", "o...o", ".ooo."]
GRIN = ["oo..oo", "oo..oo", "......", "o....o", "oo.ooo", ".oooo."]


def carve(pic, x, y, rows, lit):
    """A cut face: dark, or a candle behind it with a bright heart."""
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == "o":
                dot(pic, x + i, y + j, c("gold", 4 if j > 1 or (i + j) % 3 else 3) if lit else c("amber", 0))
                if lit:
                    for q, r in ((i, j - 1), (i - 1, j), (i + 1, j)):
                        if not (0 <= r < len(rows) and 0 <= q < len(rows[r]) and rows[r][q] == "o"):
                            dot(pic, x + q, y + r, c("amber", 1))


def paper(pic, x, y, ramp, lit, w=8, h=9, tall=0):
    """A paper lantern: a round ribbed shade between two dark caps, `x` its left edge."""
    mid = x + (w - 1) / 2
    for j in range(h):
        half = w / 2 * (0.72 + 0.32 * math.sin(math.pi * (j + 0.5) / h))
        for i in range(-1, w + 1):
            u = (x + i - mid) / half
            if abs(u) > 1:
                continue
            if lit:
                s = 4 - (1 if abs(u) > 0.55 else 0) - (1 if j % 3 == 2 else 0)
                near = math.hypot(u, (j - h * 0.62) / (h * 0.42)) < 0.62
                v = c("gold", 4) if near else c(ramp, s)
            else:
                v = c(ramp, max(1, 3 - (1 if u > 0.35 else 0) - (1 if j % 3 == 2 else 0) + (1 if u < -0.3 and j < 4 else 0)))
            if abs(u) > 1 - 1.0 / half:
                v = c(ramp, 2 if lit else 0)
            dot(pic, x + i, y + j, v)
    a, b = int(mid - 1), int(mid + 2)
    for yy in (y - 1, y + h):
        rect(pic, a, yy, b - a + 1, 1, W[1])
    return pic


def rosette(pic, x, y, ramp):
    over(pic, grid(".rR.\nrYyR\nrYyR\n.rr.\nr..r\nr..r", {"r": (ramp, 2), "R": (ramp, 4 if ramp != "azure" else 3), "y": ("cream", 3), "Y": ("cream", 4)}), x, y)


def cloth(pic, x, y, w, h, ramp, s, trim=None, fold=9):
    """A cloth down to the grass, in soft folds, with a scalloped hem."""
    for i in range(w):
        k = i % fold
        t = s + (1 if k in (2, 3) else 0) - (1 if k >= fold - 2 else 0)
        ln = h - (1 if k in (0, fold - 1) else 0)
        for j in range(ln):
            v = c(ramp, t)
            if trim and ln - 4 <= j < ln - 2:
                v = c(trim, 3 if t >= s else 2)
            if j == ln - 1 or i in (0, w - 1):
                v = c(ramp, 0)
            elif j == 0:
                v = c(ramp, max(0, s - 1))
            dot(pic, x + i, y + j, v)


# ---------------------------------------------------------------- the Harvest Showing
CHEESE = """
..bbbbbb..
.bYYYYYyb.
bYyyyyyyoo
byYyyyoooo
byyyyyoyoo
.bbbbbbbb."""
PIE = """
...f.ff...
.ffOOOOff.
fOoOOoOOof
0bOOOOOOb0
.nCCCCCCn.
..0nnnn0.."""
LOAF = """
..0000000.
.0HOfOHOf0
0HOfHOfHOe
0HHOHHOHHe
.00000000."""
MARROW = """
....0000000000..
..00lGGlGGGlGG0.
.0lGgllGgglGggG0
00GggGgggGgggg10
.0gkgggkggggk10.
..000000000000.."""
JAR = """
.nNn.
.bbb.
bC{b}wb
b{b}{a}{b}b
b{a}{b}{a}b
b{a}{a}{a}b
.bbb."""
CUP = """
yYYYYyo
y.YYy.o
yyYYyoo
.yYyyo.
..yyo..
...o...
..yyo..
.yYyyo."""
JUG = """
.0XX0..
0Xvvx0.
.0Xv00.
0XXvv.0
0XzzvV0
0Xvzv0.
0XvvV0.
.0000.."""


def show_table():
    """The display table: the valley's best, each with its card or rosette."""
    pic = new(56, 42)
    cloth(pic, 2, 23, 52, 18, "sage", 3, "limewash", 13)
    rect(pic, 1, 19, 54, 5, W[1])
    rect(pic, 2, 19, 52, 3, c("limewash", 6)), rect(pic, 2, 22, 52, 1, c("limewash", 4))
    for x in range(3, 53, 4):                              # the cloth's checked border
        rect(pic, x, 22, 2, 1, c("sage", 2))
    over(pic, grid(MARROW, G), 1, 13)
    over(pic, grid(JAR.format(a="r", b="R"), G), 13, 8), over(pic, grid(JAR.format(a="o", b="O"), G), 18, 7)
    gourd(pic, 29, 11, 9.4, 8.6, "amber", ribs=2.6)
    over(pic, grid(CHEESE, G), 38, 10)
    over(pic, grid(LOAF, G), 44, 14), over(pic, grid(PIE, G), 36, 16)
    for x, y, a, b in ((49, 10, "r", "R"), (52, 11, "r", "R"), (50, 8, "y", "Y")):
        over(pic, grid(f".g.\n0{b}0\n{a}{b}{a}\n0{a}0", G), x, y)
    for x, r in ((7, "azure"), (27, "cloth"), (45, "azure")):
        rosette(pic, x, 26, r)
    for x in (16, 37):                                     # the cards
        rect(pic, x, 26, 6, 5, CR[1]), rect(pic, x, 26, 6, 4, CR[4]), rect(pic, x + 1, 27, 4, 1, CR[2]), rect(pic, x + 1, 29, 3, 1, CR[2])
    return foot(pic)


def show_counter():
    """The prize counter, open behind: a cup, ribbons, a hat, a chair leg of the furniture."""
    pic = new(60, 66)
    for x in (6, 50):
        fair.pole(pic, x, 14, 65)
    line(pic, 9, 21, 50, 21, CR[1])                        # rosettes on a cord under the awning
    for k, r in enumerate(("cloth", "azure", "gold", "cloth", "azure")):
        rosette(pic, 13 + k * 8, 21, r)
    cloth(pic, 7, 50, 46, 16, "cloth", 3, "gold", 9)
    rect(pic, 2, 46, 56, 5, W[1]), rect(pic, 3, 46, 54, 2, W[7]), rect(pic, 3, 48, 54, 1, W[6]), rect(pic, 3, 49, 54, 1, W[4])
    over(pic, grid(CUP, G), 27, 38)
    over(pic, grid("...yYy...\n..yYyyo..\n..cooob..\n.tTTttth.\nhTTttttth\n.hhhhhhh.", G), 11, 41)  # the straw hat
    over(pic, grid("..ggG..\n.0ttt0.\n0tTtth0\n0tTtth0\n.0hhh0.", G), 21, 42)  # a seed bag
    over(pic, grid("WWWWWWW\nWvWWvWW\nzzZzzZz\nWWvWWvW\n0000000", {**G, "0": ("limewash", 1)}), 37, 42)  # a folded quilt
    over(pic, grid(".fO.\nfOOo\nOOoo\n.eo.\n..e.", G), 46, 42)
    fair.awning(pic, 8, 52, 1, 12, 6, [("crop", 3), ("cream", 3)], 6)
    rect(pic, 8, 1, 45, 1, c("crop", 0))
    over(pic, grid("Y...Y...Y\nyY.yYy.Yy\nyyyyYyyyy\n.ooooooo.", G), 25, 53)
    return pic


def cask(pic, x, y, w=14, h=12, tap=True):
    """A cask lying on its side, its head to the buyer."""
    cx, cy = x + w / 2, y + h / 2
    for j in range(h):
        for i in range(w):
            u, v = (x + i + 0.5 - cx) / (w / 2), (y + j + 0.5 - cy) / (h / 2)
            d = u * u + v * v
            if d > 1:
                continue
            s = 5 - (i // 3 % 2) - (1 if u > 0.4 else 0) - (1 if v > 0.5 else 0)
            v_ = W[1] if d > 0.86 else c("shingle", 4 if u < 0 and v < 0 else 2) if d > 0.62 else W[s]
            pic[y + j, x + i] = v_
    if tap:
        rect(pic, int(cx) - 1, int(cy) + 1, 3, 2, c("gold", 3)), dot(pic, int(cx), int(cy) + 3, c("gold", 2)), dot(pic, int(cx), int(cy), c("gold", 4))


MUG = "0XX0.\n0OO00\n0Xv.0\n0Xv00\n.00.."


def cider_stall():
    """The inn's cider and pies: casks on the counter, pies under the awning."""
    pic = new(60, 66)
    for x in (6, 50):
        fair.pole(pic, x, 14, 65)
    fair.boards(pic, 8, 50, 44, 16, 3, 9)
    rect(pic, 2, 46, 56, 5, W[1]), rect(pic, 3, 46, 54, 2, W[7]), rect(pic, 3, 48, 54, 1, W[6]), rect(pic, 3, 49, 54, 1, W[4])
    cask(pic, 5, 34)
    over(pic, grid(PIE, G), 30, 41), over(pic, grid(PIE, G), 41, 41), over(pic, grid(PIE, G), 35, 36)
    for x in (20, 25):
        over(pic, grid(MUG, G), x, 42)
    poly(pic, [(20, 50), (39, 50), (39, 61), (20, 61)], CR[0]), poly(pic, [(21, 50), (38, 50), (38, 60), (21, 60)], CR[4])
    over(pic, grid("...u.G..\n...uGg..\n.RrurRR.\nRRrrrrRr\nRRRrrrrr\nrRrrrrrq\n.rrrrrq.\n..rq.q..", G), 26, 52)
    over(pic, grid("..k..\n.kgk.\ngGkgG\n.g.g.", G), 9, 54), over(pic, grid("..k..\n.kgk.\ngGkgG\n.g.g.", G), 45, 54)
    fair.awning(pic, 8, 52, 1, 12, 6, [("amber", 3), ("cream", 4)], 6)
    rect(pic, 8, 1, 45, 1, c("amber", 0))
    return pic


def bandstand():
    """A round timber stand under a shingled roof, two steps up, bunting along the eave."""
    pic = new(100, 104)
    for x in (30, 66):                                     # the far posts and the shade inside
        fair.pole(pic, x, 40, 80, 3, (3, 2, 2))
    for y in range(76, 92):                                # the floor, an oval of boards
        half = 40 * math.sqrt(max(0, 1 - ((y - 84) / 9.5) ** 2))
        for x in range(int(50 - half), int(50 + half)):
            pic[y, x] = W[5 if (y - 76) % 4 else 3] if h2(x // 13, (y - 76) // 4, 2) > 0.2 else W[4]
    for x in range(9, 91):                                 # its front, a skirt of boards under a rim
        d = int(round(7 * math.sqrt(max(0, 1 - ((x - 49.5) / 41) ** 2))))
        rect(pic, x, 84 + d, 1, 2, W[7 if x < 60 else 6]), rect(pic, x, 86 + d, 1, 1, W[1])
        k = (x - 9) % 6
        for y in range(87 + d, 95 + d):
            pic[y, x] = W[1 if k == 5 or y == 94 + d else (4 if k == 0 else 3) - (1 if x > 66 else 0)]
    rect(pic, 40, 92, 20, 5, W[1]), rect(pic, 41, 92, 18, 2, W[6]), rect(pic, 41, 94, 18, 2, W[4])   # the steps
    rect(pic, 38, 97, 24, 6, W[1]), rect(pic, 39, 97, 22, 2, W[7]), rect(pic, 39, 99, 22, 3, W[4])
    over(pic, grid("""
..000000000..
.0WWWWWWWWW0.
0WWWWWXWWWWv0
0vWWWWWWWvvv0
00vvvvvvvvv00
0Y000000000o0
0rYrrrYrrrYq0
0rrYrYrYrYrq0
0rrrYrrrYrqq0
0YYYYYYYyyoo0
.00000000000.""", {**G, "0": ("cloth", 0)}), 35, 70)    # a drum
    over(pic, grid("""
....00....
...0NN0...
....0n0...
....0n0...
....0n0...
....0n0...
....0n0...
..000n00..
.0HOOnHH0.
0HOOOnOHe0
0HOO0n0He0
.0HO0n0e0.
.0HOOnOe0.
0HOOOnOHe0
0HOOOnOHe0
0HHO000He0
.0HHHHee0.
..000000..""", {**G, "0": ("siding", 0), "n": ("siding", 2)}), 54, 64)   # a bass fiddle
    for x in (10, 85):                                     # the near posts
        fair.pole(pic, x, 40, 91, 5, (6, 5, 4, 3, 2))
    for x0, x1 in ((15, 29), (71, 85)):                    # rails between them
        rect(pic, x0, 74, x1 - x0, 3, W[1]), rect(pic, x0, 74, x1 - x0, 1, W[6]), rect(pic, x0, 75, x1 - x0, 1, W[4])
        for x in range(x0 + 2, x1 - 1, 5):
            rect(pic, x, 77, 2, 10, W[4]), rect(pic, x + 1, 77, 1, 10, W[1])
    # the roof: a cone of shingles in rows, lit on the left
    for y in range(8, 42):
        t = (y - 8) / 34
        half = 5 + 44 * t ** 0.92
        row, k = divmod(y - 8, 5)
        for x in range(int(50 - half), int(50 + half) + 1):
            u = (x - 50) / half
            s = 4 if u < -0.45 else 3 if u < 0.2 else 2 if u < 0.7 else 1
            if k == 4:
                s -= 2
            elif k == 0 and s < 5:
                s += 1
            if (x + (row % 2) * 4 + int(h2(row, x // 8, 2) * 2)) % 8 == 0 and k in (1, 2, 3) and abs(u) < 0.9:
                s -= 1                                     # the gaps between the shingles
            if abs(x - 50) > half - 1.2 or y == 8:
                s = 0
            pic[y, x] = c("shingle", max(0, min(5, s)))
    rect(pic, 1, 42, 98, 1, W[6]), rect(pic, 1, 43, 98, 2, W[4]), rect(pic, 1, 45, 98, 1, W[1]), rect(pic, 0, 42, 1, 3, W[1]), rect(pic, 99, 42, 1, 3, W[1])
    rect(pic, 48, 2, 5, 7, W[1]), rect(pic, 49, 3, 2, 6, c("gold", 3)), rect(pic, 51, 3, 1, 6, c("gold", 1)), rect(pic, 49, 0, 3, 3, c("gold", 4)), dot(pic, 51, 2, c("gold", 2))
    for k in range(10):                                    # flags along the eave
        ramp, s = (("cloth", 3), ("gold", 3), ("sage", 3), ("cream", 4))[k % 4]
        for i in range(7):
            for j in range(7 - 2 * abs(i - 3) + 1):
                dot(pic, 6 + k * 9 + i, 46 + j, c(ramp, 1 if j == 7 - 2 * abs(i - 3) else s - (i > 3)))
    return foot(pic)


def barrels():
    """Two casks of apples and a basket spilling a few."""
    pic = new(40, 32)

    def tub(x, y, w, h, fruit):
        for i in range(w):
            u = (i + 0.5 - w / 2) / (w / 2)
            rect(pic, x + i, y - (3 if abs(u) < 0.75 else 1), 1, 4, c(fruit, 1))
        for row, n in ((0, w // 4 - 1), (1, w // 4)):      # apples one by one, the back row first
            for k in range(n):
                over(pic, grid(".00.\n0ab0\nabb0\n0bc0\n.00.", {"0": (fruit, 0), "a": (fruit, 4), "b": (fruit, 3), "c": (fruit, 2)}),
                     x + (2 if row == 0 else 0) + k * 4, y - 4 + row * 3 - (k % 2 if row == 0 else 0))
        for j in range(h):
            half = w / 2 + 1.3 * math.sin(math.pi * (j + 1) / (h + 1))
            for i in range(-2, w + 2):
                u = (i + 0.5 - w / 2) / half
                if abs(u) > 1:
                    continue
                s = (5, 5, 4, 3, 2)[min(4, int((u + 1) * 2.5))] - (1 if i % 4 == 1 else 0)
                v = c("shingle", (4, 3, 2, 1)[min(3, int((u + 1) * 2))]) if j in (3, h - 5) else W[s]
                if abs(u) > 1 - 1.2 / half or j == h - 1:
                    v = W[1]
                dot(pic, x + i, y + 1 + j, v)
            if j == 0:
                rect(pic, x, y + 1, w, 1, W[6])
    tub(3, 11, 16, 19, "cloth"), tub(21, 13, 13, 17, "gold")
    for x, y, a, b in ((33, 27, "r", "R"), (36, 28, "r", "R"), (30, 28, "y", "Y")):
        over(pic, grid(f".u.\n0{b}0\n{a}{b}{a}\n0{a}0", G), x, y)
    return pic


def stook():
    """A shock of corn, bound at the waist, a gourd at its foot."""
    pic = new(28, 40)
    for y in range(4, 39):                                 # a full sheaf: fan, waist, skirt
        t = (y - 20) / 18
        half = 4.6 + (6.2 * abs(t) ** 1.15 if t < 0 else 7.4 * t ** 0.8)
        for x in range(28):
            u = (x + 0.5 - 13.5) / half
            if abs(u) > 1 or y < 5 + 2 * h2(x, 4) + 3 * abs(u):
                continue
            q = (u + 1) * 5.5 + 0.35 * math.sin(y * 0.5)
            s = 6 - (q % 1 < 0.34) * 2 + (int(q) % 3 == 0) - (u > 0.3) - (u > 0.7) - (abs(t) < 0.16)
            pic[y, x] = c("thatch", 2 if abs(u) > 1 - 1.1 / half else max(2, s))
    for x, y in ((1, 5), (5, 2), (9, 3), (13, 1), (17, 3), (21, 4)):   # the ears
        over(pic, grid(".T.\nTyt\ntYh\nTyh\n.t.", {**G, "h": ("thatch", 3)}), x, y)
    rect(pic, 8, 19, 11, 3, c("cloth", 1)), rect(pic, 9, 19, 9, 2, c("cloth", 3)), rect(pic, 10, 19, 4, 1, c("cloth", 4))
    line(pic, 16, 21, 19, 27, c("cloth", 3)), line(pic, 14, 21, 14, 26, c("cloth", 2))
    gourd(pic, 21.5, 34, 6, 5, "amber", 3)
    tufts(pic, [(2, 13)], 5, tall=4)
    return pic


def heap():
    """The harvest heap: gourds of three kinds."""
    pic = new(46, 32)
    gourd(pic, 13, 16, 9, 8, "amber", 1, 2.6)
    gourd(pic, 30, 14, 8, 7.4, "cream", 2, 2.4, 3)
    gourd(pic, 38, 23, 7, 6.6, "amber", 4)
    gourd(pic, 21, 22.6, 10, 8.4, "amber", 3, 2.8)
    gourd(pic, 7, 26, 5.6, 4.8, "crop", 5, 1.7, 3, stripe="gold")
    gourd(pic, 31, 27, 5.4, 4.2, "crop", 6, 1.7, 3, stripe="gold")
    tufts(pic, [(13, 18), (38, 43)], 7, tall=4)
    return pic


def hay_seat():
    """A bale with a folded blanket on it: one tile, to sit on. Ragged all round, so that nobody
    takes it for a chest."""
    pic = new(22, 18)
    for y in range(3, 18):
        for x in range(1, 21):
            q = h2(x // 2, y, 8)
            s = (7 if q < 0.6 else 6) if y < 9 else 6 if q < 0.25 else 5 if q < 0.8 else 4
            pic[y, x] = c("thatch", 4 if y == 9 else s - (x > 17 and y > 8))
    for x in range(1, 21):
        pic[17, x] = c("thatch", 3)
        if h2(x, 2) > 0.45:
            pic[3, x] = 0
    for y in range(4, 17):
        pic[y, 1], pic[y, 20] = c("thatch", 4 if y < 9 else 3), c("thatch", 3)
    for x in (5, 17):                                      # twine
        rect(pic, x, 4, 1, 13, c("thatch", 3))
    for x, y in ((0, 6), (0, 11), (0, 15), (21, 8), (21, 13), (21, 16), (4, 2), (18, 2)):
        dot(pic, x, y, c("thatch", 6))
    for i in range(8):                                     # the blanket over the edge
        ln = 8 + (i % 2)
        for j in range(ln):
            ramp, s = ("cloth", 3) if j % 4 != 2 else ("limewash", 5)
            pic[3 + j, 7 + i] = c(ramp, 1 if j == ln - 1 or i in (0, 7) else s - (1 if i > 5 else 0))
    return pic


# ---------------------------------------------------------------- people of the festivals
def figure(body, hair, tones, way="down"):
    """An unnamed guest from the people's own layers (as in the game), as palette indices."""
    art = os.path.join(HERE, "..", "..", "art", "people", body)
    pal = px.variant_palette("home")
    where = {tuple(int(v) for v in pal[i][:3]): i for (r, k), i in sorted(px.INDEX_OF.items(), key=lambda q: -q[1])}
    out = new(16, 36)

    def layer(name, own=None):
        path = os.path.join(art, f"people-{body}-{name}")
        with open(path + ".json") as f:
            meta = json.load(f)
        w, h = meta["cell"]
        img = Image.open(path + ".png").convert("RGBA")
        k = meta["names"].index(f"people-{body}-{name}-{way}-0")
        cols = img.width // w
        a = np.array(img.crop((k % cols * w, k // cols * h, k % cols * w + w, k // cols * h + h)))
        for y, x in zip(*np.nonzero(a[..., 3])):
            i = where[tuple(int(v) for v in a[y, x, :3])]
            if own and own in tones and i in {c(own, s) for s in range(6)}:
                ramp, add = tones[own]
                i = c(ramp, px.STEP_OF[i] + add)
            out[y + 36 - h, x] = i
    layer(f"hair-{hair}-back", "hair"), layer("body")
    if way != "up":
        layer("eyes")
    layer("boots"), layer("trousers", "wool"), layer("shirt", "cloth"), layer(f"hair-{hair}-front", "hair")
    return out


def judge():
    """The Showing's judge: a tall hat, a rosette, a board to write on, the pencil behind her ear."""
    pic = new(24, 44)
    over(pic, figure("human-f", "bun", {"hair": ("limewash", 0), "cloth": ("needle", 0), "wool": ("root", 0)}), 4, 8)
    pic[:13] = 0                                           # the bun goes into the hat
    over(pic, grid("""
....00000...
...0zzzz10..
...0zZzz10..
...0rRrrq0..
.00zZzzzz100
0zzzzzzzz110
.0000000000.""", {**G, "z": ("needle", 3), "Z": ("needle", 4), "1": ("needle", 2), "0": ("needle", 0)}), 6, 8)
    line(pic, 17, 18, 20, 15, c("gold", 3)), dot(pic, 20, 15, c("cloth", 3))
    over(pic, grid("00000000\n0CCCCCc0\n0CbbbCc0\n0CCCCCc0\n0CbbCCc0\n0ccccbb0\n00000000", {**G, "0": ("siding", 1)}), 5, 28)
    rosette(pic, 14, 25, "cloth")
    return pic


def neighbour():
    """The neighbour with two marrows, to be safe."""
    pic = new(28, 40)
    over(pic, figure("human-m", "bald-ring", {"hair": ("bark", 0), "cloth": ("azure", 0), "wool": ("bark", 0)}), 6, 4)
    over(pic, grid(MARROW, G), 4, 24), over(pic, grid(MARROW, {**G, "l": ("gold", 3), "G": ("crop", 4)}), 8, 28)
    return pic


def child():
    """The child who may look at the table very closely, hands behind the back."""
    pic = new(18, 38)
    over(pic, figure("halfling-child-f", "pigtails", {"hair": ("hair", 0), "cloth": ("gold", 0), "wool": ("azure", 0)}, "up"), 1, 2)
    return pic


def baker():
    """The baker, floury apron, the loaf that is not as good."""
    pic = new(20, 40)
    over(pic, figure("halfling-m", "short", {"hair": ("thatch", 0), "cloth": ("limewash", 1), "wool": ("bark", 0)}), 2, 4)
    over(pic, grid(LOAF, G), 5, 28)
    return pic


def guest():
    """Somebody at a bend of the maze: a gourd for a head, a long cloak, a lantern held out."""
    pic = new(26, 42)
    for y in range(17, 41):                                # the cloak
        half = 4.6 + (y - 17) * 0.19
        for x in range(26):
            u = (x + 0.5 - 12) / half
            if abs(u) < 1:
                fold = math.sin(u * 7 + y * 0.05)
                s = 3 if fold > 0.55 else 1 if fold < -0.6 else 2
                pic[y, x] = c("root", 0 if abs(u) > 1 - 1.1 / half or y == 40 and h2(x // 2, 3) > 0.3 else s - (u > 0.5))
    rect(pic, 8, 17, 9, 2, c("root", 4)), rect(pic, 9, 18, 7, 1, c("root", 1)), dot(pic, 12, 18, c("gold", 4))
    gourd(pic, 12, 10, 8, 7, "amber", 2, 2.4, 3)
    carve(pic, 9, 7, FACE, True)
    beam(pic, (17, 23), (22, 21), (3, 2), "root")          # an arm and its lantern
    paper(pic, 18, 25, "amber", True, 6, 7)
    line(pic, 21, 21, 21, 24, W[1])
    return pic


# ---------------------------------------------------------------- Hollow Eve
def scarecrow():
    """Straw in a coat, arms out, his head turned to whoever comes."""
    pic = new(34, 48)
    beam(pic, (16, 22), (16, 47), (5, 3, 2), "siding")
    beam(pic, (2, 23), (32, 21), (5, 3), "siding")
    for x, side in ((0, -1), (30, 1)):                     # straw hands
        for k in range(6):
            line(pic, x + 2, 22, x + 2 + side * (1 + k % 3), 20 + k, c("thatch", 6 - k % 3))
    poly(pic, [(5, 20), (29, 19), (29, 25), (23, 26), (24, 38), (10, 38), (11, 27), (5, 27)], c("sage", 0))
    poly(pic, [(6, 21), (28, 20), (28, 24), (22, 25), (23, 37), (11, 37), (12, 26), (6, 26)], c("sage", 2))
    for y in range(21, 37):
        for x in range(6, 28):
            if pic[y, x] == c("sage", 2):
                if x < 11 or x in (12, 13):
                    pic[y, x] = c("sage", 3)
                elif x > 20:
                    pic[y, x] = c("sage", 1)
    line(pic, 17, 22, 17, 37, c("sage", 0))
    for y in (25, 29, 33):
        dot(pic, 16, y, c("gold", 3))
    over(pic, grid("rRrR\nRrRr\nrRrq\n", G), 19, 31), over(pic, grid("OoO\noOo\nOoe", G), 8, 22)
    for k, x in enumerate(range(10, 25)):                  # straw out of the hem, the collar
        for j in range(2 + (k * 5) % 4):
            dot(pic, x, 37 + j, c("thatch", 6 - (k + j) % 3))
    for k, x in enumerate(range(12, 22)):
        for j in range(1 + (k * 3) % 3):
            dot(pic, x, 20 + j, c("thatch", 7 - (k + j) % 3))
    for y in range(8, 21):                                 # the sack head
        for x in range(9, 25):
            u, v = (x + 0.5 - 17) / 6.4, (y + 0.5 - 14) / 6.6
            d = u * u + v * v
            if d < 1:
                pic[y, x] = CR[0] if d > 0.74 else CR[3 if u + v < 0 else 2]
    for x in (13, 19):                                     # button eyes and a stitched smile
        rect(pic, x, 12, 2, 2, W[1]), dot(pic, x, 12, c("azure", 3))
    for k, (x, y) in enumerate(((13, 16), (14, 17), (15, 18), (16, 18), (17, 18), (18, 18), (19, 17), (20, 16))):
        dot(pic, x, y, CR[0])
    over(pic, grid("""
.......000.......
......0nNm00.....
.....0nNnmmm0....
.....0nnnmmm0....
....00rRrrrq00...
.000nNnnnnmmm000.
0nNNnnnnnmmmmmm.0
.00000000000000..""", {**G, "0": ("siding", 1)}), 8, 2)
    tufts(pic, [(12, 21)], 4, tall=5)
    return pic


def gourds(lit):
    """The stack that wobbles and grins: three gourds, a face in each."""
    pic = new(28, 46)
    gourd(pic, 14, 36.4, 12, 9.4, "amber", 1, 2.9, stem=False)
    gourd(pic, 13, 22, 9.4, 8, "amber", 2, 2.5, stem=False)
    gourd(pic, 15, 10, 6.6, 6, "amber", 3, 2.2)
    big = [".oo...oo.", "ooo...ooo", "ooo...ooo", "....o....", "o.......o", "oo.oooooo", ".ooooo.o.", "..ooooo.."]
    carve(pic, 10, 32, big, lit), carve(pic, 10, 18, GRIN, lit), carve(pic, 12, 8, FACE, lit)
    line(pic, 23, 40, 26, 43, c("moss", 2)), line(pic, 26, 43, 27, 44, c("moss", 1))
    over(pic, grid("..gG\n.gGg\n.kg.", G), 22, 27)
    return foot(pic)


def eve_gourd(lit):
    pic = new(18, 18)
    gourd(pic, 9, 10.6, 8.2, 6.8, "amber", 4, 2.4)
    carve(pic, 6, 8, GRIN, lit)
    return foot(pic)


def ghost(f):
    """A sheet with a bow tie, a hand high over the grass, swaying."""
    pic = new(26, 42)
    up, sway = (0, 1, 2, 1)[f], (0, 1, 0, -1)[f]
    for y in range(28):
        half = 9 * math.sqrt(max(0, 1 - ((y - 9) / 9.2) ** 2)) if y < 9 else 9 + (y - 9) * 0.09
        off = sway * (y / 28) ** 2 * 2
        for x in range(26):
            u = (x + 0.5 - 13 - off) / half if half else 9
            if abs(u) > 1:
                continue
            hem = 25 + 2.4 * math.sin(x * 0.95 + f * 1.57)
            if y > hem:
                continue
            fold = math.sin(u * 6.5 + 0.4) if y > 13 else -1 if u > 0.62 else 1
            s = 6 if fold > -0.35 else 5 if fold > -0.8 else 4
            if u > 0.72:
                s = 3
            edge = abs(u) > 1 - 1.1 / half or y + 1 > hem or y == 0
            pic[y + 3 - up + 1, x] = c("limewash", 2 if edge else s)
    top = 4 - up
    for x in (9, 15):                                      # eyes, a small round mouth, the bow tie
        rect(pic, x, top + 7, 2, 4, c("limewash", 0)), dot(pic, x, top + 7, c("limewash", 1))
    rect(pic, 12, top + 12, 2, 1, c("limewash", 1))
    over(pic, grid("rr...rr\nrRr0rRr\nrrR0Rrr\nrr...rr", {**G, "0": ("cloth", 0)}), 10, top + 14)
    for i, (x, y) in enumerate(((3, 19), (22, 17))):       # two raised corners of the sheet
        over(pic, grid(".vv.\nvWWv\nvWXv\n.vWX", {**G, "v": ("limewash", 2)}), x - 1 + (sway if i else 0), top + y - 4)
    for x in range(6, 21):                                 # its shade on the ground, a loose row
        if (x + f) % 3:
            dot(pic, x, 40 + (x % 2), 0)
    return pic


def raven():
    """A carved raven on a post, one eye brighter than wood should be."""
    pic = new(22, 46)
    fair.pole(pic, 9, 19, 45, 4)
    rect(pic, 6, 17, 10, 3, W[1]), rect(pic, 7, 17, 8, 1, W[6]), rect(pic, 7, 18, 8, 1, W[4])
    over(pic, grid("""
.....0000......
....011110.....
...01Y1110.....
0001101110.....
0jj000111100...
.00.011111110..
....0111211110.
....01122111110
.....01122211110
......01112221110
.......000111111.
........y0y00111.
........y.y...011
...............00""", {**G, "0": ("shingle", 0), "1": ("shingle", 1), "2": ("shingle", 3), "j": ("shingle", 4)}), 3, 4)
    over(pic, grid("..k.\n.kg.\nkgGk\n.gk.", G), 6, 30), tufts(pic, [(6, 15)], 9, tall=5)
    return pic


def booth():
    """Hollow Eve's booth, one tile wide: a tall hutch of gourd lamps and odd wares."""
    pic = new(32, 46)
    rect(pic, 4, 12, 24, 34, W[1]), rect(pic, 5, 12, 22, 33, W[2])
    for x in (3, 26):
        fair.pole(pic, x, 12, 45, 3, (5, 4, 2))
    rect(pic, 3, 27, 26, 4, W[1]), rect(pic, 4, 27, 24, 2, W[7]), rect(pic, 4, 29, 24, 1, W[5])
    gourd(pic, 10.5, 23, 4.4, 3.9, "amber", 1, 1.8), carve(pic, 8, 21, ["o..o", "....", "oooo"], True)
    paper(pic, 19, 18, "root", True, 7, 8)
    over(pic, grid(JAR.format(a="p", b="P"), G), 14, 20)
    fair.boards(pic, 4, 31, 24, 15, 3, 8)
    gourd(pic, 16, 39, 6, 5, "amber", 2, 2.0), carve(pic, 13, 36, GRIN, True)
    fair.awning(pic, 5, 27, 1, 9, 4, [("root", 3), ("amber", 3)], 5, 2)
    rect(pic, 5, 1, 23, 1, c("root", 0))
    return pic


def bonfire(f):
    """The great fire: logs leaned together over a ring of stones. `f` None is the pile unlit."""
    pic = new(32, 50)
    for k, (x, y) in enumerate(((5, 43), (10, 40), (22, 40), (27, 43))):
        stone(pic, x, y, 3.8, 3.4, k + 3)
    for x0, x1, t in ((15, 18, 20), (9, 20, 21), (23, 12, 20), (4, 19, 25), (28, 13, 25)):
        beam(pic, (x0, 44), (x1, t), (5, 4, 3, 1), "siding", grain=x0)
        for s in (0, 1):                                   # the cut end
            dot(pic, int(x1) - s, t, W[6])
    for k, x in enumerate((6, 12.5, 19.5, 26)):
        stone(pic, x, 46, 4.1, 3.2, k + 12)
    if f is None:
        return foot(pic)
    rng = [h2(k, f, 77) for k in range(40)]
    tongues = [(16, 2 + 3 * rng[0], 6.8), (10.5, 13 + 5 * rng[1], 4.6), (21.5, 12 + 5 * rng[2], 4.6), (7, 25 + 4 * rng[3], 3.2), (25, 24 + 4 * rng[4], 3.2)]
    for ramp, s, shrink in (("cloth", 2, 0), ("cloth", 3, 1.0), ("amber", 3, 2.1), ("gold", 3, 3.4), ("gold", 4, 5.0)):
        for k, (cx, top, r) in enumerate(tongues):
            foot_y, tp = 42 - shrink * 0.7, top + shrink * 3.4
            for y in range(int(tp), int(foot_y) + 1):
                t = max(0, (y - tp) / (foot_y - tp))
                half = (r - shrink) * min(1, 1.25 * t ** 0.8) * (1 - 0.35 * max(0, t - 0.7) / 0.3)
                mid = cx + (2.4 * math.sin(t * 5 + f * 1.57 + k * 2)) * (1 - t)
                if half < 0.45:
                    half = 0.5 if shrink < 2 else 0
                for x in range(int(round(mid - half)), int(round(mid + half)) + (1 if half >= 0.5 else 0)):
                    dot(pic, x, y, c(ramp, s))
    for x0, x1, t in ((5, 13, 34), (27, 19, 34)):          # two logs in front, dark against the fire
        beam(pic, (x0, 44), (x1, t), (4, 3, 1), "siding")
    for k, x in enumerate((6, 12.5, 19.5, 26)):
        stone(pic, x, 46, 4.1, 3.2, k + 12)
    for x in range(3, 29):                                 # the glow on the stones' tops
        ys = np.nonzero(pic[42:, x] == c("stone", 4))[0]
        if len(ys):
            pic[42 + ys[0], x] = c("amber", 4)
    for k in range(5):
        dot(pic, 6 + int(20 * rng[10 + k]), 1 + int(14 * rng[20 + k]), c("gold" if k % 2 else "amber", 3))
    return foot(pic)


# On the hedge: the picture's foot is the hedge cell's, so what hangs or stands has empty rows under it.
def hedge_lantern(lit):
    pic = new(12, 22)
    line(pic, 4, 2, 8, 2, c("shingle", 0)), dot(pic, 3, 3, c("shingle", 0)), dot(pic, 6, 1, c("shingle", 3))
    line(pic, 6, 3, 6, 4, c("shingle", 0))
    glow = {"g": ("gold", 4), "G": ("gold", 3), "a": ("amber", 3)} if lit else {"g": ("glass", 1), "G": ("glass", 0), "a": ("glass", 0)}
    over(pic, grid("..000..\n.03210.\n0Ggga20\n0gggG10\n0Ggga10\n0GgaG10\n.02110.\n..000..", {**glow, "0": ("shingle", 0), "1": ("shingle", 1), "2": ("shingle", 2), "3": ("shingle", 4)}), 3, 5)
    return pic


def hedge_sign():
    """A small board on the hedge with a lantern painted on it, and an arrow burnt under it."""
    pic = new(18, 24)
    rect(pic, 1, 4, 16, 15, W[1])
    rect(pic, 2, 5, 14, 12, W[6]), rect(pic, 2, 5, 14, 1, W[7]), rect(pic, 2, 16, 14, 2, W[4])
    rect(pic, 2, 11, 14, 1, W[5])
    over(pic, grid("..00..\n.0000.\n0yYYy0\n0YWWo0\n0yYYo0\n.0000.", {**G, "0": ("shingle", 1)}), 6, 5)
    line(pic, 4, 14, 13, 14, W[1]), line(pic, 11, 12, 13, 14, W[1]), line(pic, 11, 16, 13, 14, W[1])
    for x in (3, 14):
        dot(pic, x, 6, W[2])
    over(pic, grid(".4.\n34.\n.32", G), 0, 2), over(pic, grid("43.\n.32\n.2.", G), 15, 16)
    return pic


def wicket():
    """The way out: a low arched door in the hedge, a cart wheel burnt into it."""
    pic = new(20, 32)
    for y in range(6, 31):
        for x in range(2, 18):
            u = (x + 0.5 - 10) / 8
            top = 13 - 7 * math.sqrt(max(0, 1 - u * u))
            if y < top:
                continue
            ring = y < top + 2.2 or abs(u) > 0.76
            pic[y, x] = W[(5 if u < 0 else 3)] if ring else W[(4, 4, 3, 4, 2)[(x - 4) % 5]]
            if y < top + 1 or x in (2, 17) or (not ring and (abs(u) > 0.62 or y < top + 3.2)):
                pic[y, x] = W[1]
    for t in np.linspace(0, 2 * math.pi, 40):
        dot(pic, int(10 + 3.6 * math.cos(t)), int(18 + 3.6 * math.sin(t)), W[1])
    for a in range(0, 180, 45):
        q = math.radians(a)
        line(pic, 10 - 3 * math.cos(q), 18 - 3 * math.sin(q), 10 + 3 * math.cos(q), 18 + 3 * math.sin(q), W[1])
    rect(pic, 9, 17, 2, 2, c("gold", 3)), rect(pic, 14, 23, 1, 2, c("gold", 4))
    rect(pic, 1, 30, 18, 2, c("stone", 0)), rect(pic, 2, 30, 16, 1, c("stone", 4))
    for x, y in ((0, 9), (2, 5), (6, 3), (12, 3), (16, 6), (17, 11)):   # sprigs over the arch
        over(pic, grid(".4.\n434\n.21", G), x, y)
    return pic


def topiary():
    """A clipped ball on a collar that stands on the hedge."""
    pic = new(24, 44)
    cx, cy, rx, ry = 12, 10, 7.6, 7.2
    m = new(24, 44)
    for y in range(44):
        for x in range(24):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = u * u + v * v + 0.22 * (h2(x // 2, y // 2, 4) - 0.5)
            if d < 1:
                s = 4.0 - 1.7 * u - 1.9 * v + 1.5 * (h2(x // 2, y // 2, 9) - 0.5) + (0.8 if h2(x, y, 6) > 0.8 else 0)
                m[y, x] = c("needle", int(max(1, min(6, round(s)))))
    for x in range(8, 17):                                 # the collar it grows from
        for y in range(16, 26):
            if abs(x - 12) < 1.8 + max(0, y - 21) * 0.7:
                m[y, x] = m[y, x] if m[y, x] and y < 19 else c("needle", 3 if x < 12 else 1)
    p = np.pad(m > 0, 1)
    edge = (m > 0) & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    m[edge] = c("needle", 0)
    return wrap_outline(over(pic, m), c("needle", 0))


# ---------------------------------------------------------------- lanterns
STRING = [("cloth", 0), ("gold", 0), ("azure", 0), ("amber", 0), ("root", 0)]


def lantern_string(lit):
    """Paper lanterns on a cord from post to post, laid out like `bunting`."""
    pic = new(64, 44)

    def sag(x):
        return int(round(4 + 8 * (1 - ((x - 31.5) / 31.5) ** 2)))
    for x in range(64):
        pic[sag(x), x] = CR[1]
        if x and sag(x - 1) != sag(x):
            pic[min(sag(x), sag(x - 1)), x] = CR[1]
    for k in range(5):
        x = 4 + k * 12
        paper(pic, x, sag(x + 3) + 2, STRING[k][0], lit, 8 if k % 2 == 0 else 7, 9 if k % 2 == 0 else 8)
    return pic


def lantern_pole(lit):
    """A bent willow wand pushed into the sand, a paper lantern at its tip."""
    pic = new(24, 48)
    q, _, _ = curve(((6, 47), (5, 14), (7, -3), (16, 7)), 220)
    for x, y in q:
        for i, s in ((-1, 1), (2, 1)):
            dot(pic, int(x) + i, int(y), W[s])
    for x, y in q:
        dot(pic, int(x), int(y), W[6 if int(y) % 9 else 4]), dot(pic, int(x) + 1, int(y), W[4])
    line(pic, 16, 7, 16, 10, W[1])
    paper(pic, 12, 11, "cloth", lit, 9, 11)
    rect(pic, 16, 23, 1, 4, c("gold", 3)), dot(pic, 15, 26, c("gold", 2)), dot(pic, 17, 26, c("gold", 2))
    for x in range(1, 13):                                 # sand heaped at the foot
        for y in range(45, 48):
            if abs(x - 6.5) < 2 + (y - 45) * 1.8:
                pic[y, x] = c("thatch", 7 if x < 7 and y < 47 else 6)
    out = new(34, 48)
    return over(out, pic, 10, 0)


def floating(kind, f):
    """A paper lantern on its raft of bark, rocking on the water."""
    pic = new(20, 24)
    dy = (0, 1, 1, 0)[f]
    ramp = {"a": "cloth", "b": "gold", "c": "azure"}[kind]
    if kind == "c":                                        # a folded boat with a candle
        over(pic, grid("""
...00.....00...
..0ZZ0...0ZZ0..
.0ZWWZ0y0ZWWz0.
0ZWWWZYYYZWWzz0
.0zZZZZZZZzzz0.
..00zzzzzzz00..
....0000000....""", {**G, "0": ("azure", 1), "W": ("azure", 4), "Z": ("azure", 3), "z": ("azure", 2)}), 2, 10 + dy)
        over(pic, grid(".Y.\nyYy\nyWy\n.X.", G), 8, 7 + dy)
    else:
        w, h = (9, 10) if kind == "a" else (10, 8)
        paper(pic, 5, 6 + dy + (10 - h), ramp, True, w, h)
        rect(pic, 3, 17 + dy, 14, 2, W[1]), rect(pic, 4, 17 + dy, 12, 1, W[5]), dot(pic, 2, 17 + dy, W[1]), dot(pic, 17, 17 + dy, W[1])
    for k, (a, b, y) in enumerate(((1, 5, 19), (14, 18, 19), (5, 14, 21))):   # ring and its warm glimmer
        for x in range(a, b + 1):
            if h2(x // 2, k, f) > 0.25:
                dot(pic, x, y + (dy if k < 2 else 0), c("amber" if k == 2 else "water", 3 if k == 2 else 6))
    if f in (1, 2):
        rect(pic, 7, 23, 5, 1, c("amber", 2))
    return pic


def lantern_stall(lit):
    """The lantern stall on the sand, open behind: paper lanterns under a sail cloth."""
    pic = new(60, 66)
    for x in (6, 50):
        fair.pole(pic, x, 12, 65)
    fair.boards(pic, 8, 50, 44, 16, 4, 11)
    rect(pic, 2, 46, 56, 5, W[1]), rect(pic, 3, 46, 54, 2, W[7]), rect(pic, 3, 48, 54, 1, W[6]), rect(pic, 3, 49, 54, 1, W[4])
    for k, (x, ramp) in enumerate(((5, "gold"), (13, "azure"), (44, "root"))):
        paper(pic, x, 38 - (k == 1), ramp, lit and k != 1, 7, 7 + (k == 1))
    over(pic, grid(".0XXX0.\n0XvvvX0\n0XvvvX0\n.0XXX0.", {**G, "0": ("limewash", 2)}), 23, 42)       # paper, a pot of paste, candles
    over(pic, grid("0.0.0\nX.X.X\nXvXvX\nXvXvX\n00000", {**G, "0": ("amber", 2)}), 33, 41)
    for x in range(11, 50):                                # a long wave painted on the boards
        y = int(round(57.5 + 1.7 * math.sin(x * 0.42)))
        dot(pic, x, y, c("azure", 4)), dot(pic, x, y + 1, c("azure", 2)), dot(pic, x, y + 4, c("azure", 2)) if x % 8 < 5 else None
    fair.awning(pic, 8, 52, 1, 10, 6, [("azure", 2), ("limewash", 5)], 6)
    rect(pic, 8, 1, 45, 1, c("azure", 0))
    for k, x in enumerate((11, 21, 32, 42)):               # hung under the awning, small enough to see a keeper by
        line(pic, x + 3, 14, x + 3, 17, W[1])
        paper(pic, x, 18 + (k % 2) * 2, ("cloth", "gold", "amber", "cloth")[k], lit, 7, 7)
    return pic


def lantern_basket(lit):
    """A basket of folded lanterns for sale, one burning to show."""
    pic = new(26, 26)
    paper(pic, 3, 5, "azure", False, 7, 8), paper(pic, 16, 6, "root", False, 7, 8), paper(pic, 9, 2, "gold", lit, 9, 10)
    b = fair.basket(24, 22, ("c", "C"), 4)
    b[:11] = 0
    over(pic, b, 1, 4)
    return pic


def drift_bench():
    """A plank of silver driftwood on two stones."""
    pic = new(36, 20)
    stone(pic, 7, 15, 5, 4.6, 4), stone(pic, 28, 15, 5, 4.6, 9)
    for x in range(1, 35):
        y = 6 + int(round(0.9 * math.sin(x / 6))) + (x > 30)
        for j, s in enumerate((0, 4, 5, 4, 3, 2, 0)):
            if (x in (1, 34) and j in (0, 1, 5, 6)):
                continue
            t = s - (1 if j in (2, 3) and h2(x // 5, j, 3) > 0.66 else 0)
            pic[y + j, x] = c("limewash", 1 if x in (1, 34) or t == 0 else max(1, min(5, t)))
    for x, y in ((9, 9), (22, 9)):
        over(pic, grid(".11.\n1551\n.11.", {"1": ("limewash", 2), "5": ("limewash", 4)}), x, y)
    return pic


if __name__ == "__main__":
    for name, draw in (("show-table", show_table), ("show-counter", show_counter), ("cider-stall", cider_stall), ("bandstand", bandstand),
                       ("apple-barrels", barrels), ("corn-stook", stook), ("gourd-heap", heap), ("hay-seat", hay_seat), ("show-judge", judge),
                       ("show-neighbour", neighbour), ("show-child", child), ("show-baker", baker), ("eve-guest", guest), ("eve-scarecrow", scarecrow),
                       ("eve-raven", raven), ("eve-booth", booth), ("hedge-sign", hedge_sign), ("hedge-wicket", wicket), ("driftwood-bench", drift_bench)):
        save(name, draw())
    for name, draw in (("eve-gourds", gourds), ("eve-gourd", eve_gourd), ("hedge-lantern", hedge_lantern), ("lantern-string", lantern_string),
                       ("lantern-pole", lantern_pole), ("lantern-stall", lantern_stall), ("lantern-basket", lantern_basket)):
        save(name, draw(False)), save(name + "-lit", draw(True))
    save("hedge-ball", topiary())
    save("bonfire", bonfire(None))
    for f in range(4):
        save(f"bonfire-lit-{f}", bonfire(f)), save(f"eve-ghost-{f}", ghost(f))
        for kind in "abc":
            save(f"float-lantern-{kind}-{f}", floating(kind, f))

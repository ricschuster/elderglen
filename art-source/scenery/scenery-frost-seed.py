"""Seed for package A6a's Frostday: the festival counter, prize table, rope rail, brazier, sledges,
the fish scale, snow lanterns, snowmen, the ice carving and the fishing holes (note 147). Winter
only. Frozen: the PNGs had a hand pass. `python3 scenery-frost-seed.py <folder>` writes a trial."""
import importlib.util
import math
import os

import numpy as np

from scenery_lib import c, grid, h2, new, over, px, save, snow, wood
from scenery_shapes import beam, dot, line, poly, rect

_at = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenery-fair-seed.py")
_spec = importlib.util.spec_from_file_location("fair", _at)
fair = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fair)
W, CR = fair.W, fair.CR
SN, SB, SD = c("lawn", 7), c("lawn", 1), c("lawn", 0)
IRON = {k: c("silver", k) for k in range(6)}
Z = {"0": ("silver", 0), "1": ("silver", 1), "2": ("silver", 2), "3": ("silver", 3), "4": ("silver", 4),
     "5": ("silver", 5), "r": ("cloth", 2), "R": ("cloth", 3), "S": ("cloth", 4), "g": ("gold", 2),
     "G": ("gold", 3), "Y": ("gold", 4), "h": ("gold", 1), "b": ("azure", 1), "B": ("azure", 2),
     "Z": ("azure", 3), "w": ("lawn", 7), "s": ("lawn", 1), "q": ("lawn", 0), "o": ("amber", 2),
     "O": ("amber", 3), "k": ("bark", 0), "K": ("bark", 2), "L": ("bark", 4), "c": ("cream", 2),
     "C": ("cream", 4), "d": ("cream", 3), "m": ("cream", 1), "y": ("bloom", 1), "Q": ("bloom", 2),
     "n": ("needle", 2), "N": ("needle", 3)}


def snowcap(pic, x0, x1, y, seed, deep=3, drip=2):
    """A pillow of snow on a level edge: its top wavy, its underside soft blue with a few drips."""
    for x in range(x0, x1 + 1):
        e = min(x - x0, x1 - x)
        up = max(1, min(deep, 1 + e) - (1 if h2(x // 5, 1, seed) > 0.6 else 0))
        dn = int(h2(x // 4, 2, seed) * (drip + 0.99)) if e > 0 else 0
        for k in range(up):
            dot(pic, x, y - 1 - k, SN)
        for k in range(dn):
            dot(pic, x, y + k, SN if k < dn - 1 else SB)
        if dn == 0:
            dot(pic, x, y - 1, SB)
    return pic


# ---------------------------------------------------------------- counter and prize table
def counter():
    """The festival counter, 2 tiles: hats on pegs, a wreath, a snowed awning in blue and white."""
    pic = new(46, 66)
    for x in (6, 36):
        fair.pole(pic, x, 16, 65)
    fair.boards(pic, 8, 50, 30, 15, 3, 7)
    rect(pic, 2, 46, 42, 5, W[1])
    rect(pic, 3, 46, 40, 2, W[7]), rect(pic, 3, 48, 40, 1, W[6]), rect(pic, 3, 49, 40, 1, W[4])
    rect(pic, 9, 51, 28, 1, W[2])
    fair.awning(pic, 8, 37, 3, 13, 6, [("azure", 2), ("limewash", 6)], 6)
    snowcap(pic, 7, 38, 4, 3, 3, 4)
    # on the counter: a hat, a snow lamp, a stack of folded rugs
    over(pic, grid("""
...ww...
..wsww..
.bBBBZb.
.bBBBBb.
bwwwwwsb
.bbbbbb.""", Z), 10, 40)
    over(pic, grid("""
..00..
.0330.
.0yO0.
.0QO0.
.0000.""", Z), 20, 41)
    over(pic, grid("""
kSSSSRRrk
kCCCCCddk
kBBBBBbbk
kSSSSRRrk
kkkkkkkkk""", Z), 27, 41)
    # a fir wreath with a bow on the front
    for t in np.linspace(0, 2 * math.pi, 60):
        for r, s in ((4.6, 1), (3.8, 3), (3.0, 2)):
            dot(pic, int(23 + r * math.cos(t)), int(57 + r * math.sin(t)), c("needle", s + (1 if math.sin(t) + math.cos(t) < 0 else 0)))
    for x, y in ((20, 54), (26, 56), (20, 59), (25, 60)):
        dot(pic, x, y, c("cloth", 3))
    over(pic, grid("""
R.R
SRr
R.r""", Z), 22, 60)
    snowcap(pic, 2, 8, 46, 8, 2, 1), snowcap(pic, 36, 43, 46, 9, 2, 1)
    return pic


CUP = """
0YYYYYYg0
0GYYGGgg0
g0GYGGg0g
g0GYGGg0g
.g0GGg0g.
..0GGg0..
...0g0...
...0G0...
..0GGg0..
..00000.."""

FISH = """
.......0000......
0....00Z4430000..
030.0ZZ444433330.
02300244444433w00
.0223344455444430
02300334455555550
0200.0033455550..
0......0000000..."""


def prizes():
    """The prize table, 3 tiles: a cup, the winner's cap and a fish on a board, on a blue cloth."""
    pic = new(52, 38)
    rect(pic, 1, 16, 50, 22, c("azure", 0))
    for x in range(2, 50):
        fold = (x - 2) % 8
        s = 3 if fold == 1 else 1 if fold >= 6 else 2
        hem = 35 + (1 if fold in (2, 3, 4) else 0)
        for y in range(16, hem + 1):
            t = min(3, s + 1) if y < 19 else s
            pic[y, x] = c("limewash", 6 if s > 1 else 5) if hem - 4 <= y <= hem - 3 else c("azure", t)
        for y in range(hem + 1, 38):
            pic[y, x] = 0
        pic[hem, x] = c("azure", 0)
    pic[36:, [1, 50]] = 0
    rect(pic, 2, 19, 48, 1, c("azure", 1))
    for x in range(6, 48, 8):                              # stitched stars
        for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
            dot(pic, x + dx, 26 + dy, c("limewash", 6))
    over(pic, grid(CUP, Z), 6, 7)
    rect(pic, 18, 14, 19, 3, W[1]), rect(pic, 19, 14, 17, 1, W[6]), rect(pic, 19, 15, 17, 1, W[4])
    over(pic, grid(FISH, Z), 19, 7)
    over(pic, grid("""
....ww...
...wwws..
..0SSRr0.
.0SRRRRr0
.0SRRRRr0
.wwwwwsss
.sssssssq""", Z), 39, 10)
    return pic


# ---------------------------------------------------------------- the rope rail
def stake(pic, x, y0, y1):
    fair.pole(pic, x, y0, y1, 3, (5, 4, 2))
    rect(pic, x - 1, y0 - 1, 5, 2, SN), rect(pic, x, y0 + 1, 3, 1, SB)
    for i, d in ((-2, 1), (-1, 2), (0, 1), (1, 1), (2, 2), (3, 2), (4, 1)):  # snow at its foot
        for k in range(d):
            dot(pic, x + i, y1 - k, SN if k or d == 1 else SB)


def rope(pic, x0, x1, y, sag=4):
    for x in range(x0, x1 + 1):
        t = (x - x0) / (x1 - x0)
        yy = int(round(y + sag * 4 * t * (1 - t)))
        dot(pic, x, yy, CR[3 if x % 3 else 2]), dot(pic, x, yy + 1, CR[1])
        if yy > y + sag - 1.2 and h2(x // 3, 4) > 0.3:
            dot(pic, x, yy - 1, SN)


def rail():
    """Two tiles of rail: a stake in the first tile, the rope on to the next piece's stake."""
    pic = new(32, 22)
    rope(pic, 0, 6, 11, 0), rope(pic, 9, 31, 9, 4)
    pic[:, :6] = 0
    stake(pic, 6, 3, 21)
    rect(pic, 5, 9, 5, 2, CR[2]), rect(pic, 5, 11, 5, 1, CR[1])
    for x, r in ((17, "R"), (24, "B")):                    # rags tied on, so nobody trips
        y = 14 if x == 17 else 13
        rect(pic, x, y, 3, 4, c(*Z[r])), rect(pic, x + 2, y, 1, 4, c(*Z[r.lower()]))
        dot(pic, x + 1, y + 4, c(*Z[r]))
    return pic


def rail_end():
    pic = new(16, 22)
    rope(pic, 0, 6, 9, 0)
    stake(pic, 6, 3, 21)
    rect(pic, 5, 9, 5, 2, CR[2]), rect(pic, 5, 11, 5, 1, CR[1])
    return pic


# ---------------------------------------------------------------- the brazier
def flames():
    import re
    text = open(os.path.join(os.path.dirname(_at), "scenery-camp-water-seed.py")).read()
    part = text[text.index("FLAMES = "):text.index("def fire(")]
    F = {"r": ("cloth", 3), "o": ("amber", 2), "y": ("bloom", 1), "w": ("bloom", 2), "a": ("amber", 3)}
    return [grid(t, F) for t in re.findall(r'"""(.*?)"""', part, re.S)][:4]


def brazier(frame=None):
    """An iron basket on three legs, waist high, coals in it; frames 0 to 3 burn."""
    pic = new(24, 36)
    for x0, x1 in ((7, 3), (16, 20)):
        line(pic, x0, 24, x1, 34, IRON[0]), line(pic, x0 + 1, 24, x1 + 1, 34, IRON[2 if x0 < 10 else 1])
    rect(pic, 11, 25, 3, 10, IRON[0]), rect(pic, 11, 26, 1, 8, IRON[3]), rect(pic, 12, 26, 1, 8, IRON[2])
    line(pic, 6, 30, 18, 30, IRON[1])
    for y in range(14, 26):                                # the basket
        half = 9.5 - max(0, y - 18) * 0.62
        for x in range(24):
            u = x + 0.5 - 12
            if abs(u) > half:
                continue
            bar = int(x) % 4 == 0 or y in (18, 23, 24)
            s = 3 if u < -3 else 2 if u < 4 else 1
            pic[y, x] = IRON[s] if bar else IRON[0]
            if frame is not None and not bar:
                pic[y, x] = c("amber", 3 if h2(x, y, frame) > 0.6 else 2) if y < 22 else c("cloth", 2)
    rect(pic, 2, 13, 20, 3, IRON[0]), rect(pic, 3, 13, 18, 1, IRON[4]), rect(pic, 3, 14, 18, 1, IRON[2])
    for x in range(4, 20):                                 # coals and split logs on top
        k = 1 + int(2 * h2(x // 3, 5))
        for i in range(k):
            pic[12 - i, x] = c("bark", 2 if i == k - 1 else 1)
    if frame is None:
        snowcap(pic, 4, 9, 12, 4, 2, 0), snowcap(pic, 15, 19, 12, 6, 1, 0)
    else:
        over(pic, flames()[frame], 6, 2)
    return pic


# ---------------------------------------------------------------- sledges
def runner(pic, x0, x1, y, curl=6):
    """A runner on the snow with its nose curled up on the left."""
    for x in range(x0 + 4, x1 + 1):
        dot(pic, x, y, W[1]), dot(pic, x, y - 1, W[5]), dot(pic, x, y - 2, W[1])
    for t in np.linspace(0, math.pi * 0.62, 30):
        x, yy = x0 + 4 - 4.4 * math.sin(t), y - 1 - curl / 2 * (1 - math.cos(t))
        dot(pic, int(round(x)), int(round(yy)), W[5]), dot(pic, int(round(x)) - 1, int(round(yy)), W[1])
        dot(pic, int(round(x)) + 1, int(round(yy)), W[1])


def sledge():
    """A child's sledge with a red seat and its pull rope."""
    pic = new(34, 20)
    runner(pic, 5, 30, 14, 8), runner(pic, 3, 28, 18, 9)
    for x in (10, 18, 26):
        rect(pic, x, 11, 3, 6, W[1]), rect(pic, x, 11, 1, 6, W[4])
    rect(pic, 6, 6, 26, 6, W[1])
    for k, (a, b) in enumerate(((4, 3), (3, 2))):
        rect(pic, 7, 7 + 2 * k, 24, 1, c("cloth", a)), rect(pic, 7, 8 + 2 * k, 24, 1, c("cloth", b))
    for x in (10, 18, 26):
        dot(pic, x + 1, 7, W[7]), dot(pic, x + 1, 9, W[7])
    line(pic, 2, 10, 0, 15, CR[2]), line(pic, 0, 15, 2, 19, CR[2])
    snowcap(pic, 22, 30, 7, 5, 2, 1)
    return pic


def wood_sledge():
    """A long sledge with a load of split logs for the braziers, roped down."""
    pic = new(52, 32)
    runner(pic, 5, 48, 26, 9), runner(pic, 3, 46, 30, 10)
    for x in (10, 24, 40):
        rect(pic, x, 22, 3, 7, W[1]), rect(pic, x, 22, 1, 7, W[4])
    rect(pic, 6, 20, 44, 4, W[1]), rect(pic, 7, 20, 42, 1, W[6]), rect(pic, 7, 21, 42, 2, W[4])
    ends = [grid(t, {"k": ("bark", 0), "a": ("bark", 2), "b": ("bark", 5), "B": ("bark", 6), "d": ("bark", 4)}) for t in ("""
..aaaa..
.abBBbk.
abBddBbk
abBdBBbk
abBBBbdk
.kbbbdk.
..kkkk..""", """
..aaaa..
.abbBBk.
abBBdBbk
abBddBbk
abbBBbdk
.kbdbbk.
..kkkk..""")]
    k = 0
    for y, n, x0 in ((13, 6, 6), (7, 5, 9), (1, 4, 13)):
        for i in range(n):
            over(pic, ends[(k * 2 + i) % 3 % 2], x0 + i * 7 - (i > 2), y + (h2(k, 8) > 0.7))
            k += 1
    for x in (16, 38):
        line(pic, x, 2, x, 20, CR[1]), line(pic, x + 1, 2, x + 1, 20, CR[3])
    snowcap(pic, 13, 40, 3, 7, 3, 2)
    return pic


# ---------------------------------------------------------------- the fish scale
def scale():
    """The weighing stand: a beam on a post, a fish on the hook, brass weights in the pan."""
    pic = new(46, 50)
    rect(pic, 13, 45, 20, 4, W[1]), rect(pic, 14, 45, 18, 1, W[6]), rect(pic, 14, 46, 18, 2, W[4])
    fair.pole(pic, 21, 5, 45, 4)
    beam(pic, (3, 11), (43, 7), (6, 4, 3), "siding")
    rect(pic, 20, 6, 6, 6, c("gold", 0)), rect(pic, 21, 7, 4, 4, c("gold", 2)), rect(pic, 21, 7, 2, 2, c("gold", 4))
    line(pic, 6, 12, 6, 16, IRON[1])
    fish = np.rot90(grid(FISH, Z), 1)                      # head up on the hook, tail down
    over(pic, fish, 2, 16)
    for x0, x1 in ((40, 34), (40, 45)):
        line(pic, x0, 10, x1, 27, IRON[1])
    rect(pic, 32, 27, 14, 4, c("gold", 0)), rect(pic, 33, 27, 12, 1, c("gold", 4)), rect(pic, 33, 28, 12, 1, c("gold", 2)), rect(pic, 35, 29, 8, 1, c("gold", 1))
    pic[30, 32:35] = pic[30, 43:46] = 0
    for x, h_ in ((35, 5), (39, 3)):
        rect(pic, x, 27 - h_, 4, h_, IRON[0]), rect(pic, x + 1, 28 - h_, 2, h_ - 1, IRON[2]), rect(pic, x + 1, 28 - h_, 1, h_ - 1, IRON[4])
    snowcap(pic, 20, 25, 6, 2, 3, 1), snowcap(pic, 29, 36, 7, 3, 1, 0), snowcap(pic, 14, 20, 45, 5, 2, 1)
    return pic


# ---------------------------------------------------------------- snow lantern, snowmen, carving
def lantern(lit):
    """A little dome of snowballs with a candle inside, knee high."""
    pic = new(20, 20)
    for y in range(20):
        for x in range(20):
            u, v = (x + 0.5 - 10) / 9, (y + 0.5 - 19.5) / 16
            if u * u + v * v < 1:
                s = 7 if u + v < -0.75 else 5 if u + v < -0.35 else 2 if u + v < 0.2 else 1
                pic[y, x] = c("lawn", s)
    for x, y in ((3, 13), (8, 13), (13, 13), (16, 13), (5, 9), (10, 8), (14, 9)):  # joints
        for i in range(3):
            dot(pic, x + i - 1, y, SD)
    for y in range(11, 19):                                # the mouth, then the candle
        for x in range(6, 14):
            if abs(x + 0.5 - 10) < 3.8 - max(0, 13 - y) * 0.9:
                pic[y, x] = c("amber", 3 if y > 12 else 2) if lit else c("azure", 0 if y < 16 else 1)
    rect(pic, 9, 15, 2, 4, CR[4] if lit else CR[3]), rect(pic, 10, 15, 1, 4, CR[3] if lit else CR[2])
    if lit:
        dot(pic, 9, 14, c("bloom", 2)), dot(pic, 10, 14, c("bloom", 2)), dot(pic, 9, 13, c("bloom", 2)), dot(pic, 9, 12, c("bloom", 1))
        for x, y in ((8, 14), (11, 14), (8, 13), (10, 13), (10, 12), (7, 15), (12, 15)):
            dot(pic, x, y, c("bloom", 1))
        for x, y in ((3, 13), (4, 13), (13, 13), (16, 13), (10, 8), (11, 8), (5, 9), (14, 9)):
            dot(pic, x, y, c("amber", 4))
    return edge(pic)


def edge(pic):
    """Snow shapes get a soft blue outline on their right and foot, none on the lit side."""
    p = np.pad(pic, 1)
    out = pic.copy()
    for y, x in zip(*np.nonzero(pic)):
        if px.RAMP_OF[pic[y, x]] == "lawn":
            if p[y + 1, x + 2] == 0 or p[y + 2, x + 1] == 0:
                out[y, x] = c("shoal", 1)
            elif p[y + 1, x] == 0 or p[y, x + 1] == 0:
                out[y, x] = SD
    return out


def ball(pic, cx, cy, r):
    for y in range(pic.shape[0]):
        for x in range(pic.shape[1]):
            u, v = (x + 0.5 - cx) / r, (y + 0.5 - cy) / (r * 0.94)
            if u * u + v * v < 1:
                q = u * 0.7 + v + 0.18 * (h2(x // 2, y // 2, 3) - 0.5)
                pic[y, x] = c("lawn", 7 if q < -0.05 else 4 if q < 0.42 else 1 if q < 0.86 else 0)


def snowman(kind):
    pic = new(30, 40)
    ball(pic, 15, 31, 9.4), ball(pic, 15, 18.6, 7), ball(pic, 15, 9.6, 5.4)
    pic = edge(pic)
    bark = lambda k: c("bark", k)  # noqa: E731
    for x0, y0, x1, y1 in ((9, 18, 2, 13), (21, 18, 28, 12), (4, 15, 1, 16), (26, 14, 28, 16)):
        line(pic, x0, y0, x1, y1, bark(2))
    for x in (12, 16):
        dot(pic, x, 8, bark(0)), dot(pic, x, 9, bark(0))
    rect(pic, 14, 10, 4, 1, c("amber", 3)), rect(pic, 14, 11, 2, 1, c("amber", 2))
    for x, y in ((12, 12), (13, 13), (15, 13), (16, 12)):
        dot(pic, x, y, bark(1))
    for y in (19, 22, 28):
        rect(pic, 14, y, 2, 2, bark(1)), dot(pic, 14, y, bark(3))
    if kind == "a":                                        # a felt hat and a red scarf
        rect(pic, 8, 5, 15, 2, W[1]), rect(pic, 9, 5, 12, 1, c("sage", 3))
        rect(pic, 11, 0, 9, 6, W[1]), rect(pic, 12, 1, 7, 4, c("sage", 2)), rect(pic, 12, 1, 3, 4, c("sage", 3)), rect(pic, 12, 4, 7, 1, c("gold", 2))
        scarf = "cloth"
    else:                                                  # a straw hat of the summer's, a blue scarf
        rect(pic, 6, 5, 19, 2, c("thatch", 3)), rect(pic, 7, 5, 16, 1, c("thatch", 7))
        rect(pic, 11, 1, 9, 5, c("thatch", 3)), rect(pic, 12, 1, 7, 4, c("thatch", 6)), rect(pic, 12, 4, 7, 1, c("cloth", 3)), rect(pic, 12, 1, 3, 3, c("thatch", 7))
        scarf = "azure"
    s = 3 if scarf == "cloth" else 2
    band = grid("""
.aa......a.
abbbcccccca
.abcccccca.
..aaaaaaca.
......accca
......acca.
.....accca.
.....awwa..
.....acca..
.....a.a...""", {"a": (scarf, s - 2), "b": (scarf, s + 1), "c": (scarf, s), "w": ("limewash", 6)})
    over(pic, band, 10, 13)
    return pic


def carving():
    """A leaping fish carved from lake ice on a block of it."""
    pic = new(34, 50)
    ice = [c("shoal", 0), c("azure", 3), c("shoal", 2), c("azure", 4), c("shoal", 4)]  # bluer than the lake
    light = c("lawn", 7)
    rect(pic, 3, 34, 28, 16, ice[0])                       # the block
    rect(pic, 4, 35, 26, 4, ice[4]), rect(pic, 4, 39, 26, 10, ice[3])
    rect(pic, 24, 39, 6, 10, ice[2]), rect(pic, 4, 47, 26, 2, ice[2]), rect(pic, 4, 39, 26, 1, ice[2])
    for x, y, n in ((7, 45, 4), (12, 46, 3), (19, 45, 4)):
        for k in range(n):
            dot(pic, x + k, y - k, light)
    for x in range(5, 29):                                 # the wave that lifts it
        up = int(round(3 + 11 * math.exp(-((x - 17) / 5.0) ** 2) + 1.4 * math.sin(x * 1.1)))
        for k in range(up):
            pic[34 - k, x] = ice[4 if x < 16 else 3 if x < 21 else 2]
        for k in range(2 + x % 3, up - 1, 4):
            pic[34 - k, x] = ice[2 if x < 21 else 1]
        pic[34 - up, x], pic[35 - up, x] = ice[1], light
    fish = grid(LEAP, {"0": ("shoal", 0), "1": ("azure", 3), "2": ("azure", 3), "3": ("azure", 4), "4": ("shoal", 4), "w": ("lawn", 7)})
    for x in range(fish.shape[1]):                         # nose up: each few columns a step higher
        over(pic, fish[:, x:x + 1], 3 + x, 15 - x * 2 // 5)
    return pic


LEAP = """
...........000..............
.........004440.............
00......04444440............
0400..00wwwww444000.........
044400w44444444444w400......
.0444444141414144444w400....
.04334444444444444444k4400..
..033414141414143144kk4440..
..0332333333333331344444400.
.0332032313131332133333300..
.0320.00222222222013322230..
0320....0003322000222220....
000.......03320..000000.....
...........000..............""".replace("k", "0")


# ---------------------------------------------------------------- the holes and the angler's gear
def hole(seed):
    """A hole cut through the ice, one tile of dark water, chips heaped round it."""
    pic = new(26, 22)
    ys, xs = np.mgrid[0:22, 0:26]
    th = np.arctan2(ys + 0.5 - 11, xs + 0.5 - 13)
    wob = 1 + 0.05 * np.sin(3 * th + seed) + 0.04 * np.sin(5 * th + 2 * seed)
    r = np.hypot((xs + 0.5 - 13) / 8.2, (ys + 0.5 - 11) / 7.0) / wob
    heap = 1.32 + 0.08 * np.sin(4 * th + seed * 3) + 0.07 * np.sin(9 * th + seed)
    ring = (r >= 1) & (r < heap)
    pic[ring] = c("lawn", 4)
    for y, x in zip(*np.nonzero(ring)):
        q = h2(x // 2, y // 2, seed)
        pic[y, x] = SN if q > 0.5 else c("shoal", 4) if q > 0.22 else c("lawn", 1)
        if y + 1 < 22 and r[y + 1, x] >= heap[y + 1, x]:
            pic[y, x] = c("shoal", 1)
    pic[r < 1] = c("water", 2)
    wall = (r < 1) & np.vstack([np.zeros((4, 26), bool), ~(r < 1)[:-4]])
    pic[wall] = c("shoal", 1)                              # the ice's thickness on the far side
    top = (r < 1) & np.vstack([np.zeros((2, 26), bool), ~(r < 1)[:-2]])
    pic[top] = c("shoal", 3)
    pic[(r < 1) & ~wall & (r > 0.8)] = c("water", 1)
    for x, y, n in ((9, 12, 4), (14, 14, 5), (12, 10, 3)):
        for k in range(n):
            dot(pic, x + k + seed % 2, y, c("water", 4))
    return pic


def stool():
    """An upturned crate to sit on, a pail with a catch, a short rod across it."""
    pic = new(34, 24)
    rect(pic, 1, 9, 17, 15, W[1])
    rect(pic, 2, 10, 15, 3, W[6])
    for k, y in enumerate((14, 19)):
        rect(pic, 2, y, 15, 1, W[5]), rect(pic, 2, y + 1, 15, 2, W[4]), rect(pic, 2, y + 3, 15, 1, W[3])
    rect(pic, 4, 9, 11, 3, c("cloth", 1)), rect(pic, 4, 8, 11, 3, c("cloth", 3)), rect(pic, 4, 8, 11, 1, c("cloth", 4))
    rect(pic, 8, 8, 1, 3, CR[4]), rect(pic, 11, 8, 1, 3, CR[4])
    for j in range(11):                                    # the pail
        half = 6.2 - j * 0.14
        for i in range(34):
            u = (i + 0.5 - 26) / half
            if abs(u) < 1:
                pic[13 + j, i] = IRON[0] if abs(u) > 1 - 1 / half or j in (0, 10) else IRON[4 if u < -0.4 else 3 if u < 0.35 else 2]
                if j == 6 and abs(u) < 0.8:
                    pic[13 + j, i] = IRON[2 if u < 0.2 else 1]
    over(pic, grid("""
0.0...
030030
.03020
.02300""", Z), 23, 9)
    line(pic, 3, 7, 33, 1, W[1]), line(pic, 3, 6, 33, 0, W[5]), rect(pic, 2, 6, 5, 2, W[2])
    return pic


if __name__ == "__main__":
    save("frost-counter", counter())
    save("prize-table", prizes())
    save("rope-rail", rail()), save("rope-rail-end", rail_end())
    save("brazier", brazier())
    for f in range(4):
        save(f"brazier-lit-{f}", brazier(f))
    save("sledge", sledge()), save("wood-sledge", wood_sledge())
    save("fish-scale", scale())
    save("snow-lantern", lantern(False)), save("snow-lantern-lit", lantern(True))
    save("snowman-a", snowman("a")), save("snowman-b", snowman("b"))
    save("ice-carving", carving())
    save("ice-hole-a", hole(1)), save("ice-hole-b", hole(4))
    save("ice-stool", stool())

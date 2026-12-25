"""Seed for package A6a's Seedswap Fair: the seed stall, swap table, sacks, crates, baskets,
handcart, signboard, bunting and the withy arch (note 147). Frozen: the PNGs had a hand pass.
`python3 scenery-fair-seed.py <folder>` writes a trial."""
import math

import numpy as np

from scenery_lib import c, foot, grid, h2, new, over, px, save, tufts
from scenery_shapes import beam, dot, line, poly, rect

W = {k: c("siding", k) for k in range(8)}
CR = {k: c("cream", k) for k in range(5)}

# ---------------------------------------------------------------- small goods
G = {"0": ("siding", 1), "k": ("needle", 1), "g": ("crop", 3), "G": ("crop", 4), "l": ("crop", 5),
     "d": ("soil", 1), "s": ("soil", 3), "c": ("cream", 3), "C": ("cream", 4), "b": ("cream", 1),
     "r": ("cloth", 3), "R": ("cloth", 4), "y": ("gold", 3), "Y": ("gold", 4), "o": ("amber", 2),
     "O": ("amber", 3), "z": ("azure", 2), "Z": ("azure", 3), "p": ("root", 3), "P": ("root", 4),
     "w": ("limewash", 6), "t": ("thatch", 6), "T": ("thatch", 7), "h": ("thatch", 4),
     "m": ("siding", 3), "n": ("siding", 4), "N": ("siding", 5), "a": ("bark", 3)}


def packet(face, mark):
    """A folded paper seed packet, 6 by 8, with a painted dot of what is in it."""
    return grid(f"""
bCCCCb
bccccb
bC{face}{mark}Cb
bC{mark}{face}Cb
bCggCb
bCCgcb
bccccb
.bbbb.""", G)


def packets(pic, x, y, kinds, step=5, lean=0):
    for i, k in enumerate(kinds):
        over(pic, packet(*k), x + i * step, y + ((i * 2 + lean) % 3 == 1))


SPROUTS = [grid(t, G) for t in ("""
.G...l.
.lG.Gg.
..gGg..
...g...
""", """
l...G..
GG.gGl.
.gGg...
..g....
""", """
..l.l..
.GGGG..
g.gg.g.
..kg...
""")]


def sprouts(pic, x0, x1, y, seed, step=6, flowers=""):
    """A row of seedlings, their stems on row y."""
    x, k = x0, 0
    while x + 5 <= x1:
        s = SPROUTS[int(h2(k, seed) * 3)]
        over(pic, s, x, y - 3 - (k % 2))
        if flowers:
            f = flowers[(k + seed) % len(flowers)]
            dot(pic, x + 2, y - 5 - (k % 2), c(*G[f]))
            dot(pic, x + 3, y - 5 - (k % 2), c(*G[f.upper()]))
            dot(pic, x + 3, y - 4 - (k % 2), c(*G[f]))
        x += step
        k += 1


def tray(pic, x, y, w, seeds):
    """A seed tray tilted to the buyer: a lit back rim, bins of seed, a front board."""
    h = 8
    rect(pic, x, y, w, h, W[1])
    rect(pic, x + 1, y, w - 2, 1, W[6])
    n = len(seeds)
    for i, (a, b) in enumerate(seeds):
        x0 = x + 1 + i * (w - 2) // n
        x1 = x + 1 + (i + 1) * (w - 2) // n - 1
        for yy in range(y + 1, y + 5):
            for xx in range(x0, x1):
                pic[yy, xx] = c(*G[a if h2(xx, yy, 7 + i) > 0.42 or yy == y + 4 else b])
        rect(pic, x0, y + 1, x1 - x0, 1, c(*G[b]))
        rect(pic, x1, y + 1, 1, 4, W[2])
    rect(pic, x + 1, y + 5, w - 2, 1, W[5])
    rect(pic, x + 1, y + 6, w - 2, 1, W[4])


def awning(pic, x0, x1, y0, h, spread, stripes, width=6, drop=3):
    """A cloth roof on a slope: stripes that fan out, a shaded fold at the eave, a scalloped hem."""
    mid = (x0 + x1) / 2
    for y in range(h):
        a, b = x0 - spread * y / h, x1 + spread * y / h
        for x in range(int(round(a)), int(round(b)) + 1):
            u = (x - mid) * (x1 - x0) / (b - a) + (x1 - x0) / 2
            ramp, lo = stripes[int(u // width) % len(stripes)]
            s = lo + (1 if y < 3 else 0) - (1 if y >= h - 3 else 0)
            if x in (int(round(a)), int(round(b))) or y == 0:
                s = 0
            pic[y0 + y, x] = c(ramp, s)
    a, b = int(round(x0 - spread)), int(round(x1 + spread))
    for x in range(a, b + 1):
        k = (x - a) % (width + 1)
        ramp, lo = stripes[((x - a) // (width + 1)) % len(stripes)]
        d = drop + (0 if k in (0, width) else 1 if k in (1, width - 1) else 2)
        for i in range(d):
            pic[y0 + h + i, x] = c(ramp, 0 if i == d - 1 or k == 0 else lo - (1 if i == 0 else 0))
    return pic


def pole(pic, x, y0, y1, w=4, tones=(5, 4, 3, 2)):
    rect(pic, x - 1, y0, w + 2, y1 - y0 + 1, W[1])
    for i in range(w):
        rect(pic, x + i, y0 + 1, 1, y1 - y0, W[tones[i]])
    for k in range(y0 + 3, y1 - 2, 7):
        if h2(k, x) > 0.4:
            dot(pic, x + 1 + k % 2, k, W[tones[2]])
            dot(pic, x + 1 + k % 2, k + 1, W[tones[2]])


def boards(pic, x, y, w, h, tone=3, step=8):
    """Upright planks, each lit at its left."""
    rect(pic, x, y, w, h, W[1])
    for i in range(1, w - 1):
        k = (i - 1) % step
        if k == step - 1:
            continue
        s = tone + (1 if k == 0 else 0) - (1 if k == step - 2 else 0)
        for j in range(1, h - 1):
            t = s - (1 if h2((i - 1) // step, j // 4, x + k // 3) > 0.8 else 0) - (1 if j == h - 2 else 0)
            pic[y + j, x + i] = W[max(1, t)]


def sprig(pic, x, y):
    """The fair's mark: a seed splitting into two leaves, 11 by 9."""
    over(pic, grid("""
.gg.....gg.
gGGg...gGGg
gGlGg.gGlGg
.gGGg.gGGg.
...gggGg...
.....g.....
....OCO....
....OoO....
.....o.....""", G), x, y)


# ---------------------------------------------------------------- the seed stall, 4 tiles
SACK = """
..bbbbbbb..
.b{b}{a}{b}{a}{b}{a}{b}b.
b{a}{b}{a}{a}{b}{a}{b}{a}b
bCCCCCCccbb
.bCCcccccb.
.bCcCcccbb.
bCCccccccbb
bCcccccbcbb
bCccccccbbb
bccccccbbbb
.bbbbbbbbb."""


def sack(pic, x, y, a, b):
    over(pic, grid(SACK.format(a=a, b=b), {**G, "b": ("cream", 1), "c": ("cream", 2), "C": ("cream", 3)}), x, y)
    for i in range(11):
        if pic[y + 10, x + i] == CR[1]:
            pic[y + 10, x + i] = CR[0]


def stall():
    pic = new(76, 66)
    for x in (7, 65):
        pole(pic, x, 14, 65)
    boards(pic, 9, 50, 58, 15, 3, 9)
    rect(pic, 3, 46, 70, 5, W[1])                          # the counter's top
    rect(pic, 4, 46, 68, 2, W[7])
    rect(pic, 4, 48, 68, 1, W[6])
    rect(pic, 4, 49, 68, 1, W[4])
    rect(pic, 10, 51, 56, 1, W[2])
    tray(pic, 11, 39, 22, [("o", "O"), ("c", "C"), ("p", "P")])
    tray(pic, 34, 39, 15, [("g", "l"), ("y", "Y")])
    rect(pic, 50, 42, 14, 5, W[1])                         # a rack of packets
    packets(pic, 50, 36, [("r", "R"), ("Z", "z"), ("y", "O")], 4)
    rect(pic, 50, 43, 14, 1, W[6]), rect(pic, 50, 44, 14, 2, W[4])
    poly(pic, [(28, 49), (47, 49), (47, 60), (37, 64), (28, 60)], CR[0])  # the fair's cloth
    poly(pic, [(29, 49), (46, 49), (46, 59), (37, 62), (29, 59)], CR[4])
    rect(pic, 45, 50, 2, 10, CR[3]), rect(pic, 29, 49, 18, 1, CR[2])
    sprig(pic, 32, 51)
    awning(pic, 9, 66, 1, 13, 6, [("fruit", 3), ("limewash", 6)], 6)
    rect(pic, 9, 1, 58, 1, c("fruit", 0))
    sack(pic, 11, 54, "t", "T"), sack(pic, 54, 54, "o", "O")
    return pic


def bigsacks():
    """Three open sacks of seed, a scoop in the middle one."""
    pic = new(40, 28)

    def one(x, y, w, h, a, b):
        m = new(w, h)
        for j in range(5, h):
            t = j / (h - 1)
            half = w / 2 * (0.74 + 0.27 * math.sin(math.pi * min(0.78, 0.05 + t * 0.72)))
            half -= 2.2 * max(0, t - 0.88) / 0.12
            for i in range(w):
                u = (i + 0.5 - w / 2) / half
                if abs(u) > 1:
                    continue
                s = 3 if u < -0.35 else 2 if u < 0.45 else 1
                if h2(i // 2, j // 4, w) > 0.8 and s > 1:
                    s -= 1
                m[j, i] = CR[s]
        for i in range(w):                                 # the rolled lip and the heap in it
            u = (i + 0.5 - w / 2) / (w / 2 * 0.92)
            if abs(u) < 1:
                hump = int(round(4.2 * math.sqrt(1 - u * u)))
                for k in range(hump):
                    m[5 - k, i] = c(*G[b if h2(i, k, x) > 0.45 or k == hump - 1 else a])
                m[6, i], m[7, i] = CR[4 if u < 0.4 else 3], CR[1]
        for f, (x0, bend, ln) in enumerate(((0.24, -1.6, 7), (0.46, 0.4, 5), (0.7, 1.6, 8))):  # folds from the tie
            for k in range(ln):
                xx = int(round(w * x0 + bend * k / ln))
                if m[8 + k, xx]:
                    m[8 + k, xx] = CR[1]
                    m[8 + k, xx - 1] = CR[3 if f < 2 else 2]
        edge = m > 0
        p = np.pad(edge, 1)
        rim = edge & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
        for yy, xx in zip(*np.nonzero(rim)):
            if yy > 5:
                m[yy, xx] = CR[0]
            elif yy < 5:
                m[yy, xx] = c(px.RAMP_OF[m[yy, xx]], max(1, px.STEP_OF[m[yy, xx]] - 1))
        over(pic, m, x, y)
    one(12, 1, 16, 22, "g", "l")
    one(1, 6, 17, 21, "o", "O")
    one(22, 8, 17, 20, "t", "T")
    line(pic, 28, 12, 35, 4, W[1]), line(pic, 27, 12, 34, 4, W[6])
    return pic


# ---------------------------------------------------------------- the swap table, 3 tiles
def pot(pic, x, y, flower):
    over(pic, grid(f"""
..{flower.upper()}{flower}.l.
.G{flower}gGG.
..gGgg.
0OOOoo0
.0Oooa.
.0Ooa0.
..000..""", G), x, y)


def table(kind="a"):
    """Trestles, a plank and a cloth; `a` has seed trays and pots, `b` bulbs, a scale of beans and jars."""
    pic = new(52, 34)
    for x0, x1 in ((7, 3), (11, 15), (40, 36), (44, 48)):  # trestles
        beam(pic, (x0, 16), (x1, 33), (5, 3), "siding")
    rect(pic, 1, 12, 50, 4, W[1])
    rect(pic, 2, 12, 48, 2, W[7]), rect(pic, 2, 14, 48, 1, W[5])
    for x in range(12, 41):                                # a checked runner hanging in front
        low = 25 + (1 if (x // 3) % 2 else 0)
        for y in range(12, low):
            s = ((x - 12) // 3 + (y - 12) // 3) % 2
            dim = 1 if y > 14 and x > 37 else 0
            pic[y, x] = c("sage", 3 - dim) if s else c("limewash", 6 - dim)
        pic[15, x] = pic[low, x] = c("sage", 1)
    rect(pic, 12, 12, 1, 14, c("sage", 1)), rect(pic, 40, 12, 1, 14, c("sage", 1))
    if kind == "a":
        tray(pic, 3, 5, 17, [("t", "T"), ("r", "R"), ("g", "l")])
        packets(pic, 22, 4, [("y", "Y"), ("p", "P")], 5)
        pot(pic, 34, 6, "y")
        pot(pic, 42, 6, "p")
        return pic
    pic[pic == c("sage", 3)], pic[pic == c("sage", 2)] = c("amber", 3), c("amber", 2)
    pic[pic == c("sage", 1)] = c("amber", 1)
    pot(pic, 3, 6, "r")
    over(pic, grid("""
..............
...G..l..G....
..GgG.g.GgG...
...tT.tT.tT...
.btTTttTTtTTb.
bCCCCCCCCCCccb
.bcccccccccbb.
..bbbbbbbbbb..""", G), 12, 5)                              # bulbs in a dish, their tips green
    for x, (a, b) in ((28, ("r", "R")), (34, ("y", "Y")), (40, ("g", "l"))):  # jars of beans
        over(pic, grid(f"""
.nNn.
.bbb.
bC{b}wb
b{b}{a}{b}b
b{a}{b}{a}b
b{a}{a}{a}b
.bbb.""", G), x, 6)
    packets(pic, 46, 4, [("Z", "z")], 5)
    return pic


# ---------------------------------------------------------------- crates, baskets, tub, cart, board
def crate(pic, x, y, w, h, seed, flowers=""):
    """An open slatted crate of seedlings in dark earth."""
    rect(pic, x, y, w, 3, W[1])
    rect(pic, x + 1, y + 1, w - 2, 2, c("soil", 1))
    sprouts(pic, x + 1, x + w - 1, y + 2, seed, 6, flowers)
    rect(pic, x, y + 3, w, h - 3, W[1])
    for k in range((h - 3) // 5):
        yy = y + 3 + k * 5
        rect(pic, x + 1, yy, w - 2, 1, W[6]), rect(pic, x + 1, yy + 1, w - 2, 2, W[5]), rect(pic, x + 1, yy + 3, w - 2, 1, W[3])
        for q in range(x + 3, x + w - 3):
            if h2(q // 4, k, seed) > 0.72:
                dot(pic, q, yy + 2, W[4])
    for q in (x + 1, x + w - 4):
        rect(pic, q, y + 3, 3, h - 4, W[4]), rect(pic, q, y + 3, 1, h - 4, W[6]), rect(pic, q + 2, y + 3, 1, h - 4, W[2])
        dot(pic, q + 1, y + 5, W[1]), dot(pic, q + 1, y + h - 4, W[1])


def crates():
    pic = new(36, 38)
    crate(pic, 6, 8, 20, 14, 8, "zr")
    crate(pic, 1, 24, 20, 14, 3)
    crate(pic, 19, 22, 17, 16, 5, "yp")
    return pic


def basket(w, h, fill, seed):
    """A round willow basket with a hoop handle."""
    pic = new(w, h)
    top = h - 11
    for t in np.linspace(math.pi, 2 * math.pi, 60):        # the handle behind
        x, y = int(w / 2 + (w / 2 - 3) * math.cos(t)), int(top + 2 + (top + 1) * math.sin(t))
        dot(pic, x, y, W[5] if math.cos(t) < 0.2 else W[3]), dot(pic, x, y + 1, W[1])
    for i in range(2, w - 2):
        u = (i + 0.5 - w / 2) / (w / 2 - 2)
        hump = int(round(4 * math.sqrt(max(0, 1 - u * u))))
        for k in range(hump):
            pic[top + 1 - k, i] = c(*G[fill[1] if h2(i // 2, k // 2, seed) > 0.5 or k == hump - 1 else fill[0]])
    for j in range(10):
        half = w / 2 - 1 - (j / 9) ** 2 * 2.6
        for i in range(w):
            u = (i + 0.5 - w / 2) / half
            if abs(u) > 1:
                continue
            s = (6, 5, 4, 3)[min(3, int((u + 1) * 2))]
            if j > 1:
                s -= ((i // 2 + j // 2) % 2) * 2
            pic[top + 1 + j, i] = W[1] if abs(u) > 1 - 1.6 / half or j == 9 else W[max(1, s + (1 if j == 0 else 0))]
        if j == 2:
            rect(pic, 3, top + 1 + j, w - 6, 1, W[2])
    return pic


def baskets():
    pic = new(36, 26)
    over(pic, basket(20, 24, ("o", "O"), 3), 0, 1)
    over(pic, basket(18, 20, ("p", "w"), 9), 17, 6)
    return pic


def tub():
    """A half cask planted with spring flowers."""
    pic = new(22, 28)
    for j in range(12):
        half = 9.6 - j * 0.12
        for i in range(22):
            u = (i + 0.5 - 11) / half
            if abs(u) > 1:
                continue
            s = (5, 5, 4, 3, 2)[min(4, int((u + 1) * 2.5))] - (1 if i % 4 == 1 else 0)
            pic[16 + j, i] = c("shingle", (4, 3, 2, 1)[min(3, int((u + 1) * 2))]) if j in (3, 8) else W[s]
            if abs(u) > 1 - 1.3 / half or j == 11:
                pic[16 + j, i] = W[1]
    rect(pic, 2, 15, 18, 2, W[1]), rect(pic, 3, 15, 16, 1, c("soil", 1))
    for y in range(20):
        for x in range(22):
            for cx, cy, rx, ry in ((5, 13, 4, 4), (16, 13, 4, 4), (10.5, 11, 6, 6)):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 < 1:
                    pic[y, x] = c("crop", 4 if h2(x // 2, y // 2, 3) > 0.62 else 3 if (x - cx) + (y - cy) < 2 else 2)
    for x, y, f in ((3, 9, "y"), (8, 5, "r"), (13, 4, "y"), (17, 9, "p"), (10, 9, "w"), (6, 12, "p"), (14, 10, "r"), (18, 13, "y"), (2, 13, "w")):
        a, b = c(*G[f]), c(*G[f.upper() if f != "w" else "w"])
        dot(pic, x, y - 1, b), dot(pic, x - 1, y, b), dot(pic, x + 1, y, a), dot(pic, x, y + 1, a)
        dot(pic, x, y, c("gold", 4) if f != "y" else c("amber", 2))
    return pic


def cart():
    """A two wheeled handcart that brought the seedlings, resting on its leg."""
    pic = new(60, 36)
    beam(pic, (38, 21), (59, 15), (5, 4, 2), "siding")
    beam(pic, (47, 20), (49, 35), (5, 3), "siding")
    sprouts(pic, 5, 41, 11, 4, 6, "yrz")
    sprouts(pic, 8, 40, 14, 9, 6)
    for x in range(4, 42):                                 # leaves crowd down to the rail
        for y in (10, 11):
            if y == 11 or h2(x // 2, 6) > 0.4:
                dot(pic, x, y, c("crop", 2 if h2(x, y, 5) > 0.35 else 1))
    rect(pic, 3, 12, 40, 12, W[1])
    for k in range(2):
        y = 13 + 5 * k
        rect(pic, 4, y, 38, 1, c("sage", 4)), rect(pic, 4, y + 1, 38, 2, c("sage", 3)), rect(pic, 4, y + 3, 38, 1, c("sage", 2))
    for x in (4, 22, 39):
        rect(pic, x, 12, 3, 12, W[5]), rect(pic, x + 2, 12, 1, 12, W[3]), rect(pic, x - 1, 12, 1, 12, W[1])
    rect(pic, 2, 23, 42, 2, W[3]), rect(pic, 2, 25, 42, 1, W[1])
    cx, cy = 20, 25.5
    for y in range(36):                                    # the wheel
        for x in range(60):
            r = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if r < 10.4:
                lit = (x - cx) + (y - cy) < 0
                if r > 9.4 or 6.9 < r < 7.7:
                    pic[y, x] = W[1]
                elif r > 7.4:
                    pic[y, x] = W[5 if lit else 3]
                elif r > 3.0:
                    a = (math.atan2(y + 0.5 - cy, x + 0.5 - cx) * 4 / math.pi) % 1
                    if min(a, 1 - a) * r < 0.95:
                        pic[y, x] = W[5 if lit else 4]
                    elif y > 25:
                        pic[y, x] = 0
                else:
                    pic[y, x] = W[1] if r > 2.2 else W[6 if lit else 4]
    return pic


def board():
    """A painted board on two legs: the fair's mark over a row of seeds."""
    pic = new(26, 32)
    for x in (4, 19):
        pole(pic, x, 6, 31, 3, (5, 4, 2))
    rect(pic, 1, 5, 24, 18, W[1])
    rect(pic, 2, 6, 22, 16, CR[4])
    rect(pic, 2, 21, 22, 1, CR[3]), rect(pic, 23, 6, 1, 16, CR[3])
    rect(pic, 1, 4, 24, 2, W[5]), rect(pic, 1, 3, 24, 1, W[1])
    sprig(pic, 7, 8)
    for x, y, f in ((4, 19, "r"), (7, 18, "y"), (10, 19, "z"), (13, 18, "r"), (16, 19, "y"), (19, 18, "z")):
        dot(pic, x, y, c(*G[f])), dot(pic, x + 1, y, c(*G[f.upper()]))
    return pic


# ---------------------------------------------------------------- bunting, in spring and in winter
FLAGS = {"": [("cloth", 3), ("gold", 3), ("sage", 3), ("limewash", 6), ("azure", 3)],
         "-winter": [("cloth", 3), ("limewash", 6), ("azure", 2), ("cream", 4), ("sage", 2)]}


def bunting(tail):
    """Flags on a cord from post to post, four tiles apart; the ground is the bottom row."""
    pic = new(64, 44)

    def sag(x):
        return int(round(4 + 9 * (1 - ((x - 31.5) / 31.5) ** 2)))
    for x in range(64):
        pic[sag(x), x] = CR[1]
        if x and sag(x - 1) != sag(x):
            pic[min(sag(x), sag(x - 1)), x] = CR[1]
    for k in range(8):
        x0 = 2 + k * 8 - (1 if k > 3 else 0)
        ramp, s = FLAGS[tail][k % 5]
        for i in range(7):
            top = sag(x0 + i) + 1
            ln = 8 - abs(i - 3) * 2
            for j in range(ln):
                pale = ramp in ("limewash", "cream")
                t = (2 if pale else 0) if j == ln - 1 else s - (1 if i > 3 else 0) + (1 if j == 0 and i < 4 and not pale else 0)
                pic[top + j, x0 + i] = c(ramp, t)
        if tail and k % 3 == 1:                            # snow caught on the cord
            for i in range(1, 5):
                pic[sag(x0 + i) - 1, x0 + i] = c("lawn", 7)
    return pic


def bunting_post(tail):
    pic = new(14, 48)
    pole(pic, 5, 3, 47)
    rect(pic, 4, 1, 6, 3, W[1]), rect(pic, 5, 1, 4, 2, W[6])
    for y in range(12, 36, 5):                             # a ribbon wound round it
        for i in range(4):
            dot(pic, 5 + i, y - i // 2, c("cloth", 4 if i < 2 else 3 if i < 3 else 2))
            dot(pic, 5 + i, y + 1 - i // 2, c("cloth", 3 if i < 2 else 2))
    rect(pic, 3, 5, 8, 3, c("cloth", 1)), rect(pic, 4, 5, 5, 2, c("cloth", 4)), dot(pic, 9, 6, c("cloth", 3))
    line(pic, 3, 8, 2, 13, c("cloth", 3)), line(pic, 10, 8, 11, 12, c("cloth", 2))
    if tail:
        rect(pic, 4, 0, 6, 2, c("lawn", 7)), rect(pic, 5, 2, 4, 1, c("lawn", 1))
    tufts(pic, [(2, 10)], 5, tall=3 if tail else 4)
    return pic


def arch():
    """The way in: a hoop of withies between two posts, green and in flower, and the banner."""
    pic = new(100, 72)
    for x in (15, 81):
        pole(pic, x, 22, 71, 5, (6, 5, 4, 3, 2))
    pts = [(50 + 33 * math.cos(t), 27 + 19 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 220)]
    for x, y in pts:
        for j, s in enumerate((5, 4, 3, 1)):
            dot(pic, int(x), int(y) + j - 1, W[s])
    for x in (31, 68):                                     # the banner on two cords
        line(pic, x, 14, x, 24, CR[1])
    for x in range(26, 74):
        d = int(round(2.0 * math.sin(math.pi * (x - 26) / 47)))
        side = x in (26, 73)
        rect(pic, x, 22 + d, 1, 16, CR[0] if side else CR[4 if x < 70 else 3])
        pic[22 + d, x] = pic[37 + d, x] = CR[0]
        if not side:
            pic[23 + d, x], pic[36 + d, x] = c("fruit", 3), c("fruit", 2)
    sprig(pic, 44, 27)
    over(pic, packet("r", "R"), 32, 27), over(pic, packet("y", "O"), 61, 27)
    spots = pts[::9] + [(17 + (k % 2) * 2, 26 + 5 * k) for k in range(5)] + [(82 + (k % 2) * 2, 26 + 5 * k) for k in range(5)]
    for k, (x, y) in enumerate(spots):                     # leaves along the hoop and down the posts
        rx, ry = (4.6, 3.6) if k % 3 != 1 else (3.4, 2.8)
        x, y = x + 1.5 * (h2(k, 1) - 0.5), y + 1.5 * (h2(k, 2) - 0.5)
        for yy in range(max(0, int(y - 5)), min(72, int(y + 6))):
            for xx in range(max(0, int(x - 6)), min(100, int(x + 7))):
                d = ((xx + 0.5 - x) / rx) ** 2 + ((yy + 0.5 - y) / ry) ** 2 + 0.5 * (h2(xx, yy, k) - 0.5)
                if d < 1:
                    q = xx - x + (yy - y) * 1.4
                    pic[yy, xx] = c("crop", (4 if q < -1.6 else 3 if q < 2 else 2) + (h2(xx // 2, yy // 2, k) > 0.84))
    crop = {c("crop", k) for k in range(2, 6)}             # a dark edge under and right of the leaves
    p = np.pad(pic, 1)
    for yy in range(71):
        for xx in range(99):
            if pic[yy, xx] in crop and (p[yy + 2, xx + 1] == 0 or p[yy + 1, xx + 2] == 0):
                pic[yy, xx] = c("crop", 1)
    for k, (x, y) in enumerate(spots):
        if k % 2:
            f = "yRwP"[(k // 2) % 4]
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                dot(pic, int(x) + dx, int(y) + dy, c(*G[f]))
            dot(pic, int(x), int(y), c("gold", 4) if f != "y" else c("amber", 2))
    tufts(pic, [(12, 21), (78, 87)], 4, tall=5)
    return pic


def one_crate():
    pic = new(22, 22)
    crate(pic, 1, 8, 20, 14, 6, "y")
    return foot(pic)


if __name__ == "__main__":
    save("seed-stall", stall())
    save("seed-sacks", bigsacks())
    save("swap-table", table()), save("swap-table-b", table("b"))
    save("seedling-crate", one_crate())
    save("seedling-crates", crates())
    save("seed-baskets", baskets())
    save("flower-tub", tub())
    save("seedling-cart", cart())
    save("fair-board", board())
    save("fair-arch", arch())
    for tail in ("", "-winter"):
        save("bunting" + tail, bunting(tail))
        save("bunting-post" + tail, bunting_post(tail))

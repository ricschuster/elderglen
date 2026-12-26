"""Seed for package A6c: Hearthwell's own festivals (note 147): the Hat Parade, Cake Day, the Midwinter
Feast on the square and in the hall, and the Night Market with its pier.
`python3 scenery-hearthwell-seed.py <folder>` writes a trial. Frozen: the PNGs had a hand pass."""
import importlib.util
import math
import os

import numpy as np

from scenery_lib import HERE, c, curve, foot, grid, h2, new, over, save, stone, tufts
from scenery_shapes import beam, dot, line, poly, rect

_spec = importlib.util.spec_from_file_location("eve", os.path.join(HERE, "scenery-harvest-eve-seed.py"))
eve = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(eve)
fair, W, CR, G = eve.fair, eve.W, eve.CR, eve.G
_spec = importlib.util.spec_from_file_location("frost", os.path.join(HERE, "scenery-frost-seed.py"))
frost = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(frost)
snowcap, paper, cloth, rosette = frost.snowcap, eve.paper, eve.cloth, eve.rosette


def top(pic, x, y, w):
    """A counter's plank: lit edge, face and the dark line under it."""
    rect(pic, x, y, w, 5, W[1]), rect(pic, x + 1, y, w - 2, 2, W[7]), rect(pic, x + 1, y + 2, w - 2, 1, W[6]), rect(pic, x + 1, y + 3, w - 2, 1, W[4])


# ---------------------------------------------------------------- hats
HATS = {
    "tall": "..00000..\n..03210..\n..03210..\n..03210..\n..0BBb0..\n003322100\n.0000000.",
    "straw": "...000...\n..03320..\n.0333210.\n.0BBBbb0.\n033332210\n.0000000.",
    "round": "...000...\n..03320..\n.0332210.\n.0BBBbb0.\n.0000000.",
    "feather": ".......F.\n..000.Ff.\n.03320f..\n0332210..\n0BBBbb000\n033332210\n.0000000.",
    "point": ".....00..\n....0320.\n...03210.\n...0320..\n..033210.\n..0BBb0..\n033322110\n.0000000.",
    "bonnet": "..0000...\n.033320..\n03323210.\n0332321b0\n.0332100B\n..000..b.",
}


def hat(pic, x, y, kind, ramp, band="gold"):
    """One hat, `y` the row its brim stands on."""
    pale = ramp in ("cream", "thatch", "limewash")
    lo = {"thatch": 3, "limewash": 2}.get(ramp, 0)
    lg = {"0": (ramp, 0 if ramp != "thatch" else 2), "1": (ramp, 1 + lo + pale * (ramp == "cream")), "2": (ramp, 2 + lo + (ramp == "cream")),
          "3": (ramp, 3 + lo + (ramp == "cream")), "b": (band, 1 if band != "cream" else 2), "B": (band, 3), "f": ("azure", 2), "F": ("azure", 4)}
    g = grid(HATS[kind], lg)
    over(pic, g, x, y - g.shape[0] + 1)


def ribbon(pic, x, y, ln, ramp, sway=1.6, seed=0):
    """A ribbon end that hangs and turns once."""
    for k in range(ln):
        xx = int(round(x + sway * math.sin(k * 0.55 + seed)))
        s = 4 if math.cos(k * 0.55 + seed) > 0.2 else 3 if math.cos(k * 0.55 + seed) > -0.6 else 2
        dot(pic, xx, y + k, c(ramp, min(s, 3 if ramp in ("gold",) and s == 4 else s))), dot(pic, xx + 1, y + k, c(ramp, max(1, s - 1)))


def bow(pic, x, y, ramp):
    over(pic, grid("SR.rR\nRRSrr\nSR.rR\n.R.r.\nR...r", {"S": (ramp, 4), "R": (ramp, 3), "r": (ramp, 2)}), x - 2, y - 1)


def hat_counter():
    """The parade's hat counter, open behind: hats on wooden heads, ribbons under a plum awning."""
    pic = new(46, 66)
    for x in (6, 36):
        fair.pole(pic, x, 14, 65)
    cloth(pic, 7, 50, 32, 16, "root", 3, "gold", 8)
    top(pic, 2, 46, 42)
    for x, k, r, b, up in ((4, "tall", "azure", "cream", 0), (14, "straw", "thatch", "cloth", 3), (24, "feather", "cloth", "gold", 0), (33, "point", "crop", "gold", 2)):
        rect(pic, x + 3, 45 - up, 3, up + 1, W[4]), dot(pic, x + 5, 45, W[2])
        hat(pic, x, 45 - up, k, r, b)
    fair.awning(pic, 8, 37, 1, 12, 6, [("root", 3), ("cream", 3)], 6)
    rect(pic, 8, 1, 30, 1, c("root", 0))
    for k, (x, r) in enumerate(((11, "cloth"), (33, "azure"))):   # clear of the keepers' faces
        ribbon(pic, x, 18, 8 + 2 * k, r, 1.0, k)
    over(pic, grid("..YYYY..\n..YyyY..\n..rrrr..\n.YYyyyo.\nYYyyyyoo\n.oooooo.", {**G, "o": ("gold", 1), "r": ("cloth", 3)}), 19, 54)
    return pic


def hat_stand(kind):
    """A turned post with pegs, a hat on every one."""
    pic = new(28, 50)
    rect(pic, 12, 8, 4, 38, W[1]), rect(pic, 13, 8, 1, 37, W[6]), rect(pic, 14, 8, 1, 37, W[4])
    for y in (18, 31, 41):                                 # turned rings
        rect(pic, 11, y, 6, 2, W[1]), rect(pic, 12, y, 3, 1, W[6]), rect(pic, 15, y, 1, 1, W[4])
    for x0, x1 in ((13, 6), (14, 21)):                     # feet
        beam(pic, (x0, 43), (x1, 48), (5, 3), "siding")
    for y, side in ((22, -1), (25, 1), (34, -1), (37, 1)):
        x = 13 if side < 0 else 14
        line(pic, x, y + 1, x + side * 7, y - 1, W[1]), line(pic, x, y, x + side * 7, y - 2, W[5])
    sets = {"a": (("tall", "cloth", "gold"), ("straw", "thatch", "azure"), ("bonnet", "root", "gold"), ("round", "crop", "cream"), ("feather", "gold", "cloth")),
            "b": (("point", "azure", "gold"), ("bonnet", "cream", "cloth"), ("feather", "crop", "gold"), ("straw", "thatch", "root"), ("tall", "sage", "cream"))}[kind]
    for (k, r, b), (x, y) in zip(sets, ((10, 9), (1, 21), (18, 24), (1, 33), (18, 36))):
        hat(pic, x, y, k, r, b)
    return foot(pic)


def mirror():
    """A standing glass to try a hat before."""
    pic = new(26, 42)
    for x in (3, 20):
        rect(pic, x, 10, 3, 30, W[1]), rect(pic, x, 10, 1, 29, W[5]), rect(pic, x + 1, 10, 1, 29, W[3])
        rect(pic, x - 2, 39, 7, 3, W[1]), rect(pic, x - 1, 39, 5, 1, W[5])
        rect(pic, x, 8, 3, 2, c("gold", 3))
    for y in range(2, 37):
        for x in range(4, 22):
            u, v = (x + 0.5 - 13) / 8.2, (y + 0.5 - 19) / 16.5
            d = u * u + v * v
            if d > 1:
                continue
            if d > 0.86:
                pic[y, x] = W[1]
            elif d > 0.64:
                pic[y, x] = W[6 if u + v < 0 else 4]
            elif d > 0.56:
                pic[y, x] = W[1]
            else:
                q = x + y
                pic[y, x] = c("glass", 3 if q in (25, 26, 29) else 2 if q < 30 else 1)
    bow(pic, 13, 3, "cloth")
    return pic


RIBBONS = ("cloth", "gold", "azure", "crop", "root", "cream")


def ribbon_pole():
    """The parade's pole: a great hat on top, a hoop of flowers under it, long ribbons to the grass."""
    pic = new(76, 96)
    cx = 38
    order = [0, 5, 1, 4, 2, 3]
    ends = [cx - 33, cx - 21, cx - 9, cx + 9, cx + 21, cx + 33]
    rect(pic, cx - 3, 16, 6, 78, W[1])
    for i, s in enumerate((6, 5, 4, 3)):
        rect(pic, cx - 2 + i, 16, 1, 77, W[s])
    for y in range(24, 92):                                # a ribbon wound down the pole
        k = (y * 2) % 16
        for i in range(4):
            if (k + i * 2) % 16 < 6:
                dot(pic, cx - 2 + i, y, c("cloth", 4 if i == 0 else 3 if i < 3 else 2))
    for n in order:                                        # ribbons from the hoop, outer ones first
        q, _, _ = curve(((cx + (n - 2.5) * 6.2, 21), (ends[n] * 0.86 + cx * 0.14, 42), (ends[n], 84 + (n in (1, 4)) * 4 + (n in (2, 3)) * 7)), 200)
        r = RIBBONS[n]
        for x, y in q:
            t = math.cos(y * 0.21 + n)
            s = 4 if t > 0.45 else 3 if t > -0.5 else 2
            for i in range(3 if abs(t) > 0.5 else 2):
                dot(pic, int(x) + i, int(y), c(r, max(1, s - (i == 2))))
        x, y = int(q[-1][0]), int(q[-1][1])                # its cut end lies on the grass
        for i in range(4):
            dot(pic, x + (i if n > 2 else -i + 1), y + 1 + i // 2, c(r, 3 if i < 2 else 2))
    for k in range(52):                                    # the hoop, a flattened ring of leaves
        a = 2 * math.pi * k / 52
        x, y = cx + 18 * math.cos(a), 20 + 4 * math.sin(a)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) < 4 and h2(int(x) + dx, int(y) + dy, 5) > 0.24:
                    dot(pic, int(x) + dx, int(y) + dy, c("crop", max(1, 3 - (dy > 0) + (dy < -1) - (math.sin(a) < 0) + (h2(int(x), dx, dy) > 0.8))))
    for k, x in enumerate(range(cx - 17, cx + 18, 5)):
        y = 20 + int(4 * math.sqrt(max(0, 1 - ((x - cx) / 18) ** 2)))
        f = "RyPwR"[k % 5]
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            dot(pic, x + dx, y + dy, c(*G[f]))
        dot(pic, x, y, c("gold", 4) if f != "y" else c("amber", 2))
    # the great hat
    over(pic, grid("""
......00000000......
.....0333332210.....
.....0333322210.....
.....0333322210.....
.....0333322210.....
.....0333322210.....
.....0BBBBBbbb0.....
.....0BBBBbbbb0.....
..0003333322211000..
.033333333222221110.
0333333332222221110.
.00000000000000000..""", {"0": ("root", 0), "1": ("root", 1), "2": ("root", 2), "3": ("root", 3), "B": ("gold", 3), "b": ("gold", 2)}), cx - 10, 4)
    over(pic, grid("..F.\n.FFf\n.Fff\nFFf.\nFf..\nf...", {"F": ("azure", 4), "f": ("azure", 2)}), cx + 4, 5)
    tufts(pic, [(cx - 6, cx + 5)], 4, tall=4)
    return pic


def standard():
    """The parade's standard at the turn: a banner with a hat on it, a gilt hat on the pole."""
    pic = new(30, 64)
    fair.pole(pic, 13, 6, 63, 3, (5, 4, 2))
    rect(pic, 3, 12, 24, 3, W[1]), rect(pic, 4, 12, 22, 1, W[6])
    for x in range(5, 25):
        d = 45 - abs(x - 14.5) * 0.5 if 9 < x < 20 else 41
        lo = int(38 + 7 * (1 - abs(x - 14.5) / 10))
        for y in range(15, lo + 1):
            s = 3 - (1 if (x - 5) % 7 == 6 else 0) + (1 if (x - 5) % 7 == 1 else 0)
            pic[y, x] = c("root", 0 if y == lo or x in (5, 24) else s)
        for y in (lo - 2, lo - 1):
            if x not in (5, 24):
                pic[y, x] = c("gold", 3 if x < 18 else 2)
        del d
    rect(pic, 6, 15, 18, 1, c("root", 1))
    over(pic, grid("...YYYYY...\n...YYyyy...\n...YYyyy...\n...rrrrr...\n...YYyyo...\nYYYYyyyyooo\n.ooooooooo.", {**G, "o": ("gold", 1), "r": ("cloth", 3)}), 9, 22)
    for x, r in ((3, "cloth"), (25, "azure")):
        ribbon(pic, x, 15, 14, r, 1.0, x)
    over(pic, grid(".0000.\n.0Yy0.\n.0Yy0.\n0YYyy0\n.0000.", {**G, "0": ("gold", 0)}), 11, 2)
    tufts(pic, [(9, 19)], 3, tall=4)
    return pic


# ---------------------------------------------------------------- cakes
def tier(pic, cx, y, half, h, body, icing, drip=2, seed=0, shade=0):
    """One round cake layer: an oval top of icing that runs down the side. `y` is its top's middle row."""
    (br, bs), (ir, is_) = body, icing
    e = max(1.9, half * 0.33)
    for x in range(int(cx - half), int(cx + half) + 1):
        u = (x + 0.5 - cx) / half
        if abs(u) > 1:
            continue
        lip = e * math.sqrt(1 - u * u)
        d = drip + (1.8 * h2(x // 3, seed, 3) if drip else 0)
        for yy in range(int(round(y - lip)), int(round(y + lip + h)) + 1):
            edge = abs(u) > 1 - 1.1 / half or yy >= int(round(y + lip + h))
            if yy <= y + lip:
                v = c(ir, is_ + (1 if u < 0.1 and yy < y else 0))
            elif yy <= y + lip + d:
                v = c(ir, is_ - (1 if u > 0.3 else 0))
            else:
                v = c(br, max(1, bs - (1 if u > 0.35 else 0) + (1 if u < -0.5 else 0)))
            if edge or yy == int(round(y - lip)):
                v = c(ir if yy <= y + lip + d else br, 0 if ir not in ("limewash", "cream", "blossom") or yy > y + lip + d else (2 if ir == "limewash" else 1 if ir == "cream" else 0))
            dot(pic, x, yy, v)
    return pic


def berries(pic, cx, y, half, ramp, step=3):
    for k, x in enumerate(range(int(cx - half), int(cx + half) + 1, step)):
        yy = int(round(y + half * 0.2 * math.sqrt(max(0, 1 - ((x - cx) / (half + 1)) ** 2))))
        rect(pic, x, yy - 1, 2, 2, c(ramp, 3)), dot(pic, x, yy - 1, c(ramp, 4)), dot(pic, x + 1, yy, c(ramp, 1))


def plate(pic, cx, y, half):
    rect(pic, int(cx - half), y, int(2 * half), 1, c("limewash", 6)), rect(pic, int(cx - half) + 1, y + 1, int(2 * half) - 2, 1, c("limewash", 3))


def stand_foot(pic, cx, y, h):
    """A cake stand's stem and foot under a plate."""
    rect(pic, int(cx) - 1, y, 2, h, c("limewash", 4)), rect(pic, int(cx), y, 1, h, c("limewash", 2)), rect(pic, int(cx) - 3, y + h - 1, 6, 1, c("limewash", 5))


def cake(pic, kind, cx, y):
    """A cake whose plate stands on row `y`."""
    if kind == "berry":                                    # cream sponge with a crown of berries
        plate(pic, cx, y - 1, 8), tier(pic, cx, y - 8, 6.5, 5, ("amber", 3), ("cream", 4), 2, 1), berries(pic, cx - 1, y - 9, 4, "cloth")
    elif kind == "choc":                                   # dark cake, a cherry
        plate(pic, cx, y - 1, 8), tier(pic, cx, y - 9, 6.5, 6, ("soil", 2), ("soil", 3), 3, 2), berries(pic, cx, y - 11, 0, "cloth")
        for x in (-4, 3):
            dot(pic, int(cx) + x, y - 9, c("cream", 4)), dot(pic, int(cx) + x + 1, y - 9, c("cream", 3))
    elif kind == "plum":                                   # plum icing with stars on it
        plate(pic, cx, y - 1, 8), tier(pic, cx, y - 8, 6.5, 5, ("amber", 3), ("root", 4), 2, 5)
        for x, yy in ((-3, -9), (1, -8), (3, -10), (-1, -10)):
            dot(pic, int(cx) + x, y + yy, c("gold", 4))
    elif kind == "stand":                                  # small cakes on a tall stand
        for yy, half in ((y - 5, 7), (y - 14, 5)):
            for k in range(int(half * 2) // 4):
                x = int(cx - half) + 1 + k * 4
                r = ("cloth", "cream", "root", "gold")[(k + y) % 4]
                over(pic, grid(".TT.\nTTTt\n0oo0\n.oo.", {"T": (r, 4 if r != "gold" else 4), "t": (r, 3 if r != "cream" else 3), "0": ("soil", 2), "o": ("amber", 2)}), x, yy - 4)
                dot(pic, x + 1, yy - 5, c("cloth", 3) if r != "cloth" else c("cream", 4))
            plate(pic, cx, yy, half + 1)
        stand_foot(pic, cx, y - 12, 4), stand_foot(pic, cx, y - 3, 3)
    elif kind == "pie":
        over(pic, grid(eve.PIE, G), int(cx) - 5, y - 5)
    elif kind == "roll":                                   # a jam roll, cut
        over(pic, grid("""
.0000000000...
0OOOOOOOO0CC0.
0oOOOOOO0CrrC0
0ooOOOO0CrCCrC
0eooooo0CrCrC0
.0eeeee00CCC0.
..000000.000..""", {**G, "0": ("amber", 0)}), int(cx) - 7, y - 6)
    elif kind == "ring":                                   # a ring cake with green icing
        plate(pic, cx, y - 1, 7), tier(pic, cx, y - 6, 5.8, 4, ("amber", 2), ("crop", 4), 2, 8)
        rect(pic, int(cx) - 1, y - 7, 3, 1, c("amber", 0)), rect(pic, int(cx) - 1, y - 6, 3, 1, c("amber", 1))
        for x in (-4, 3):
            dot(pic, int(cx) + x, y - 6, c("cloth", 4))
    elif kind == "tarts":
        plate(pic, cx, y - 1, 8)
        for k, r in enumerate(("cloth", "gold", "root")):
            over(pic, grid(".RRr.\nfRrrf\n0OOo0\n.000.", {**G, "R": (r, 4), "r": (r, 3), "0": ("amber", 1)}), int(cx) - 7 + k * 5, y - 5)
    elif kind == "tower":                                  # the great cake, four layers and a hat
        plate(pic, cx, y - 1, 15), rect(pic, int(cx) - 13, y, 27, 1, c("limewash", 1))
        tier(pic, cx, y - 12, 13, 7, ("amber", 3), ("cream", 4), 2, 1), berries(pic, cx, y - 10, 10, "cloth", 4)
        tier(pic, cx, y - 21, 10, 7, ("soil", 2), ("root", 4), 2, 3)
        for x in range(-7, 8, 5):
            dot(pic, int(cx) + x, y - 18 + (abs(x) < 4), c("gold", 4)), dot(pic, int(cx) + x + 1, y - 18 + (abs(x) < 4), c("gold", 3))
        tier(pic, cx, y - 30, 7.4, 7, ("amber", 3), ("cream", 4), 3, 6), berries(pic, cx, y - 29, 5, "azure", 4)
        tier(pic, cx, y - 37, 4.6, 5, ("soil", 2), ("fruit", 3), 2, 7)
        hat(pic, int(cx) - 4, y - 38, "straw", "thatch", "cloth")


def cake_table(w, cakes, end=""):
    """A length of the long table: one cloth that runs on from piece to piece, and its cakes."""
    h, y = 72, 48
    pic = new(w, h)
    x0, x1 = (2 if "l" in end else 0), (w - 2 if "r" in end else w)
    for x in range(x0, x1):                                # the cloth down to the grass, folds of 8
        k = x % 8
        hem = h - 1 - (1 if k in (0, 7) else 0)
        for yy in range(y + 5, hem + 1):
            s = 6 - (1 if k in (6, 7) else 0) - (1 if k == 7 else 0)
            pic[yy, x] = c("limewash", s)
        pic[hem, x] = c("limewash", 1)
        if hem - 5 <= hem - 4:
            pic[hem - 4, x] = c("fruit", 3 if k < 6 else 2)
            pic[hem - 2, x] = c("fruit", 3 if k < 6 else 2)
        pic[y + 5, x] = c("limewash", 3)
    for yy in range(y - 4, y + 5):                         # the top, checked, with a scalloped lace edge
        for x in range(x0, x1):
            pic[yy, x] = c("fruit", 3) if ((x // 4) + ((yy - y + 4) // 3)) % 2 and yy < y + 3 else c("limewash", 6)
    rect(pic, x0, y - 5, x1 - x0, 1, c("limewash", 1)), rect(pic, x0, y + 4, x1 - x0, 1, c("limewash", 4))
    for x in range(x0, x1):
        if x % 8 in (3, 4):
            pic[y + 6, x] = c("limewash", 4)
    for x in range(8, w - 7, 16):                          # swags of leaves and a bow at each fall
        for i in range(-7, 8):
            d = int(round(3.5 * (1 - (i / 7.5) ** 2)))
            dot(pic, x + i, y + 7 + d, c("crop", 3)), dot(pic, x + i, y + 8 + d, c("crop", 2 if i % 3 else 4))
        if x + 8 < w - 3:
            bow(pic, x + 8, y + 8, ("fruit", "azure", "gold")[(x // 16) % 3])
    if "l" in end:
        rect(pic, 1, y - 5, 1, h - y + 3, c("limewash", 1))
    if "r" in end:
        rect(pic, w - 2, y - 5, 1, h - y + 3, c("limewash", 1))
    if "l" in end:
        pic[:, 0] = 0
    if "r" in end:
        pic[:, w - 1] = 0
    for kind, cx, yy in cakes:
        cake(pic, kind, cx, y + yy)
    return pic


def costume_stall():
    """Cordelia's stand of cake clothes: a hat like a sponge, one like a tart, on a low painted counter."""
    pic = new(30, 36)
    fair.boards(pic, 3, 21, 24, 15, 5, 8)
    for x in range(4, 26):
        for y in (25, 26, 31):
            if (x + y) % 5 < 3:
                dot(pic, x, y, c("fruit", 3 if y != 31 else 2))
    top(pic, 0, 17, 30)
    tier(pic, 8, 8, 5.6, 4, ("amber", 3), ("cream", 4), 2, 1), berries(pic, 8, 6, 1, "cloth")
    rect(pic, 1, 15, 14, 2, c("fruit", 3)), rect(pic, 1, 15, 8, 1, c("fruit", 4)), rect(pic, 1, 16, 14, 1, c("fruit", 1))
    over(pic, grid("""
....0RR0....
..0RRrRRr0..
.0fRRRrrrf0.
0fOfOfOfOfe0
.0ooooooee0.
..00000000..""", {**G, "0": ("amber", 0), "R": ("azure", 3), "r": ("azure", 2)}), 17, 10)
    bow(pic, 23, 18, "fruit")
    return pic


def cake_board():
    """The day's board: a slice of cake painted on it."""
    pic = fair.board()
    rect(pic, 3, 7, 20, 14, CR[4])
    over(pic, grid("""
.........00...
.......00CC0..
.....00CCCCC0.
...00CCCCCcc0.
.00CCCCCcccc0.
0rrrrrrrrrrr0.
0OOOOOOOOOoo0.
0CCCCCCCCCcc0.
0OOOOOOOOOoo0.
0000000000000.""", {**G, "0": ("soil", 1), "r": ("cloth", 3)}), 6, 9)
    rect(pic, 15, 7, 2, 2, c("cloth", 3)), dot(pic, 15, 7, c("cloth", 4))
    return pic


# ---------------------------------------------------------------- midwinter
def candle(pic, x, y, h, lit, w=2):
    """A wax candle whose foot stands on row `y`."""
    rect(pic, x, y - h + 1, w, h, c("cream", 4)), rect(pic, x + w - 1, y - h + 1, 1, h, c("cream", 3))
    dot(pic, x, y - h, c("soil", 1))
    if lit:
        for dx, dy, v in ((0, -1, ("gold", 4)), (0, -2, ("gold", 4)), (0, -3, ("amber", 3)), (1, -1, ("gold", 3)), (-1, -1, ("amber", 3)), (1, -2, ("amber", 3)), (0, 0, ("gold", 4))):
            dot(pic, x + dx, y - h + dy, c(*v))


def one_piece(pic):
    """Drop whatever does not hang together with the largest part."""
    seen, best = np.zeros(pic.shape, int), (0, 0)
    n = 0
    for y0, x0 in zip(*np.nonzero(pic)):
        if seen[y0, x0]:
            continue
        n += 1
        todo, size = [(y0, x0)], 0
        seen[y0, x0] = n
        while todo:
            y, x = todo.pop()
            size += 1
            for q in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= q[0] < pic.shape[0] and 0 <= q[1] < pic.shape[1] and pic[q] and not seen[q]:
                    seen[q] = n
                    todo.append(q)
        best = max(best, (size, n))
    pic[seen != best[1]] = 0
    return pic


def fir(pic, cx, y0, y1, half, rows, seed, snowy=True):
    """A cut fir: rows of drooping boughs, each with its own shade under it, snow on the tips."""
    span = (y1 - y0) / rows
    for r in range(rows - 1, -1, -1):
        base = y0 + (r + 1) * span + 3
        hw = half * ((r + 1) / rows) ** 0.86
        head = y0 + max(0, r - 0.55) * span
        for y in range(int(head), int(base) + 4):
            t = (y - head) / (base - head)
            for x in range(int(cx - hw) - 1, int(cx + hw) + 2):
                u = (x + 0.5 - cx) / hw
                bough = 2.6 * math.cos(u * math.pi * (2.2 + 0.55 * r) + r * 1.3) + 1.2 * (h2(x // 2, r, seed) - 0.5)
                low = base + bough - abs(u) * 1.2
                if abs(u) > min(1, 0.16 + t) or y > low:
                    continue
                s = 4.2 - 1.6 * u - 2.2 * t + 1.1 * (h2(x // 2, y // 2, seed) - 0.5)
                if h2(x, y // 2, seed + 3) > 0.8:
                    s += 1
                if y > low - 2:
                    s = 1
                if abs(u) > min(1, 0.16 + t) - 1.3 / hw or y > low - 1:
                    s = 0
                dot(pic, x, y, c("needle", int(max(0, min(5, round(s))))))
        if snowy:
            for x in range(int(cx - hw), int(cx + hw) + 1):
                if h2(x // 4, r, seed + 9) > 0.45:
                    col = np.nonzero(pic[:, x])[0]
                    yy = int(base - 5 - 3 * h2(x // 4, r, 2) + abs(x - cx) / hw * 2)
                    if len(col) and pic[min(yy, pic.shape[0] - 1), x]:
                        for q, v in ((yy, 7), (yy + 1, 1)):
                            if pic[q, x]:
                                pic[q, x] = c("lawn", v)
    return pic


def feast_tree(lit, w=72, h=100, hall=False):
    """The laden evergreen: candles, red apples, straw stars and ribbons, a gold star on top."""
    pic = new(w, h)
    cx, half = w / 2, w / 2 - 4
    base = h - (12 if hall else 10)
    if hall:                                               # a tub with iron hoops
        for j in range(12):
            for x in range(int(cx) - 8 + j // 5, int(cx) + 8 - j // 5):
                u = (x + 0.5 - cx) / 8
                pic[h - 12 + j, x] = W[1] if abs(u) > 0.88 or j in (0, 11) else c("shingle", 2 if u > 0 else 3) if j in (3, 8) else W[(5, 4, 3, 2)[min(3, int((u + 1) * 2))]]
    else:
        rect(pic, int(cx) - 4, h - 13, 8, 12, c("bark", 1)), rect(pic, int(cx) - 3, h - 13, 3, 11, c("bark", 3)), rect(pic, int(cx), h - 13, 2, 11, c("bark", 2))
    rows = 6 if not hall else 5
    fir(pic, cx, 9, base - 4, half, rows, 4, not hall)
    one_piece(pic)
    span = (base - 13) / rows
    for r in range(rows):                                  # what hangs on the boughs
        hw = half * ((r + 1) / rows) ** 0.86
        y = int(9 + (r + 1) * span)
        n = 1 + r
        for k in range(n + 1):
            u = (k + 0.5) / (n + 1) * 2 - 1
            x = int(cx + u * hw * 0.86)
            yy = y - int(2 * math.cos(u * 2)) + (k % 2)
            what = (k * 2 + r) % 5
            if what in (0, 2):                             # an apple
                over(pic, grid(".R.\nSRr\nRRq\n.q.", {"R": ("cloth", 3), "S": ("cloth", 5), "r": ("cloth", 2), "q": ("cloth", 0)}), x - 1, yy - 2)
            elif what in (1, 4):                           # a candle on its clip
                dot(pic, x - 1, yy, c("gold", 2)), dot(pic, x, yy, c("gold", 3)), dot(pic, x + 1, yy, c("gold", 2))
                candle(pic, x, yy - 1, 4, lit, 1)
            else:                                          # a straw star
                over(pic, grid("T.t.T\n.TTt.\ntTYTt\n.tTt.\nT.t.t", G), x - 2, yy - 3)
    for r in range(1, rows):                               # a ribbon from bough to bough
        hw = half * ((r + 0.5) / rows) ** 0.86
        for x in range(int(cx - hw * 0.8), int(cx + hw * 0.8)):
            u = (x - cx) / hw
            y = int(9 + r * span + 4 + 3 * u + 1.5 * math.cos(u * 5))
            if pic[y, x] and h2(x // 5, r, 8) > 0.2:
                rr = [c("needle", k) for k in range(7)]
                if pic[y, x] in rr and pic[y + 1, x] in rr:
                    pic[y, x], pic[y + 1, x] = c("cloth", 4 if u < 0 else 3), c("cloth", 2)
    over(pic, grid("""
.....0.....
....0Y0....
....0Y0....
00000Y00000
0YYYYYyyyo0
.0yYYyyyo0.
..0YYyyo0..
.0YYyoyyo0.
.0Yy000yo0.
.000...000.""", {**G, "0": ("gold", 0), "o": ("gold", 2)}), int(cx) - 5, 0)
    if lit:
        for x, y in ((cx - 1, 4), (cx, 5), (cx - 2, 5)):
            dot(pic, int(x), y, c("limewash", 6))
    if not hall:
        for x in range(int(cx) - 15, int(cx) + 15):        # snow round the foot
            e = 1 - ((x + 0.5 - cx) / 15) ** 2
            for k in range(int(4 * math.sqrt(e))):
                dot(pic, x, h - 1 - k, c("lawn", 7 if k else 1))
    return pic


def goblet(pic, x, y):
    over(pic, grid("Yyo\nYyo\n.o.\nyoo", G), x, y - 3)


def feast_things(pic, x0, x1, y, lit, menu, seed=0):
    """What stands along a feast table, a letter a tile; `y` is the front row."""
    step = (x1 - x0) / max(1, len(menu))
    for k, ch in enumerate(menu):
        x = int(x0 + k * step)
        cx = x + 8
        if ch == "p":                                      # a laid place: a plate and a cup
            over(pic, grid(".XWWWX.\nXWvvvWX\n.XXXXX.", G), x + 4, y - 2), goblet(pic, x + 11, y - 3)
        elif ch == "c":                                    # a branched candlestick in a ring of fir
            for i in range(-6, 7):
                dot(pic, cx + i, y - (1 if abs(i) < 5 else 0), c("needle", 3 if i % 3 else 5)), dot(pic, cx + i, y, c("needle", 1 if abs(i) < 6 else 2))
            for i in (-4, 3):
                dot(pic, cx + i, y - 1, c("cloth", 3)), dot(pic, cx + i + 1, y - 1, c("cloth", 2))
            rect(pic, cx, y - 9, 1, 8, c("gold", 3)), rect(pic, cx + 1, y - 9, 1, 8, c("gold", 1))
            line(pic, cx - 5, y - 9, cx + 6, y - 9, c("gold", 3)), line(pic, cx - 4, y - 8, cx + 5, y - 8, c("gold", 1))
            for i, hh in ((-6, 6), (0, 8), (5, 6)):
                candle(pic, cx + i, y - 10, hh, lit)
        elif ch == "r":                                    # a roast bird on a dish
            over(pic, grid("""
......0000....
....00OOOo00..
...0OfOOOoo00.
.00OffOOooo0CC
0CC0OOOOooe00C
.00.0oooee0...
.l0000000000l.
GlGXXXXXXXXGlG
.gGWWWWWWWWgG.
...XXXXXXXX...""", {**G, "0": ("amber", 0)}), x + 1, y - 9)
        elif ch == "b":                                    # loaves
            over(pic, grid(eve.LOAF, G), x, y - 4), over(pic, grid(eve.LOAF, G), x + 6, y - 3)
        elif ch == "s":                                    # the soup pot of Serving Night, with its ladle
            over(pic, grid("""
...........aa.
..00000000aa..
.0rOoOoOrao20.
0332222222110.
03322222221100
.032222222110.
.033222222110.
..0322222110..
...00000000...""", {"0": ("shingle", 0), "1": ("shingle", 2), "2": ("shingle", 3), "3": ("shingle", 5), "r": ("amber", 1), "O": ("amber", 3), "o": ("amber", 2), "a": ("gold", 3)}), x + 1, y - 8)
        elif ch == "u":                                    # a pudding with holly on it
            tier(pic, cx, y - 8, 6, 5, ("soil", 2), ("cream", 4), 2, 4), plate(pic, cx, y - 1, 7)
            over(pic, grid("G.g\n.R.\nR.R", G), cx - 1, y - 12)
        elif ch == "a":                                    # apples in a bowl
            over(pic, grid(eve.G and """
...RR.RR...
..SRrSRrr..
.RSRrRRrrq.
0444444433.0
.0444443330.
..04443330..
...000000...""".replace(".0\n.04", "\n.04"), {**G, "S": ("cloth", 4), "0": ("bark", 1), "4": ("siding", 5), "3": ("siding", 3), "q": ("cloth", 1)}), x + 2, y - 6)
    return pic


def feast_table(tiles, menu, lit):
    """The feast table outside: planks on trestles, a red runner with a snow white hem, all of it laid."""
    w = tiles * 16
    pic = new(w, 46)
    y = 27
    for x in range(10, w, max(24, (w - 20) // 3 - 1)):     # trestles
        beam(pic, (x, y + 4), (x - 4, 45), (5, 3), "siding"), beam(pic, (x + 3, y + 4), (x + 7, 45), (4, 2), "siding")
    rect(pic, 1, y - 7, w - 2, 14, W[1])
    for j, s in enumerate((5, 6, 6, 4, 6, 6, 5, 4, 6, 6, 6)):
        rect(pic, 2, y - 6 + j, w - 4, 1, W[s])
    rect(pic, 2, y + 5, w - 4, 1, W[3])
    for x in range(6, w - 6):                              # the runner over the front
        k = x % 9
        for yy in range(y - 5, y + 13 - (1 if k in (0, 8) else 0)):
            s = 3 if yy < y + 5 else 3 - (1 if k > 6 else 0) + (1 if k in (2, 3) else 0)
            pic[yy, x] = c("cloth", s)
        pic[y + 4, x] = c("cloth", 4)
        pic[y + 5, x] = c("cloth", 1)
        hem = y + 12 - (1 if k in (0, 8) else 0)
        pic[hem, x], pic[hem - 1, x] = c("cloth", 0), c("limewash", 6)
        pic[hem - 3, x] = c("gold", 3 if k % 2 else 2)
    feast_things(pic, 2, w - 1, y + 1, lit, menu)
    return pic


def cauldron(f):
    """The soup of Serving Night over a small fire, a ladle in it, steam in the cold."""
    pic = new(40, 48)
    for x, y in ((8, 44), (15, 46), (24, 46), (31, 44)):
        stone(pic, x, y, 4, 3, x)
    for k, (cx, tp, r) in enumerate(((20, 28, 6), (14, 33, 4), (26, 32, 4))):
        tp += int(3 * h2(k, f, 7))
        for ramp, s, sh in (("cloth", 3, 0), ("amber", 3, 1.4), ("gold", 4, 2.8)):
            for y in range(int(tp + sh * 2), 45):
                t = (y - tp - sh * 2) / (45 - tp - sh * 2)
                half = (r - sh) * min(1, 1.5 * t)
                mid = cx + 1.8 * math.sin(t * 5 + f * 1.57 + k) * (1 - t)
                for x in range(int(mid - half), int(mid + half) + 1):
                    dot(pic, x, y, c(ramp, s))
    for x0, x1 in ((9, 17), (31, 23)):
        beam(pic, (x0, 46), (x1, 41), (4, 2), "siding")
    for x0, x1 in ((3, 19), (37, 21)):                     # the tripod
        line(pic, x0, 47, x1, 3, W[1]), line(pic, x0 + 1, 47, x1 + 1, 3, W[5 if x0 < 20 else 3]), line(pic, x0 + 2, 47, x1 + 2, 3, W[1])
    rect(pic, 19, 1, 4, 4, W[1]), rect(pic, 20, 1, 2, 2, W[6]), line(pic, 20, 5, 20, 14, c("shingle", 1))
    for t in np.linspace(math.pi, 2 * math.pi, 40):
        dot(pic, int(20.5 + 9 * math.cos(t)), int(20 + 7 * math.sin(t)), c("shingle", 1))
    for y in range(18, 36):                                # the pot
        half = 11 * math.sqrt(max(0, 1 - ((y - 23) / 13.0) ** 2)) if y > 20 else 11
        for x in range(int(20.5 - half), int(20.5 + half) + 1):
            u = (x + 0.5 - 20.5) / half
            s = 4 if -0.7 < u < -0.4 else 3 if u < 0 else 2 if u < 0.55 else 1
            if abs(u) > 1 - 1.2 / half or y == 35:
                s = 0
            pic[y, x] = c("shingle", s)
            if y > 31 and s:
                pic[y, x] = c("amber", 1 if u > 0 else 2)
    for x in range(10, 32):
        u = (x + 0.5 - 21) / 11
        for y in range(int(19 - 2.6 * math.sqrt(1 - u * u)), int(19 + 2.6 * math.sqrt(1 - u * u)) + 1):
            pic[y, x] = c("amber", 3 if (x + y + f) % 5 else 4)
        pic[int(19 - 2.6 * math.sqrt(1 - u * u)), x] = c("shingle", 1)
        pic[int(19 + 2.6 * math.sqrt(1 - u * u)), x] = c("shingle", 4 if u < 0 else 3)
    for x, y in ((15, 19), (24, 18), (19, 20)):
        dot(pic, x, y, c("crop", 4)), dot(pic, x + 1, y, c("cloth", 3))
    line(pic, 26, 19, 32, 8, W[1]), line(pic, 27, 19, 33, 8, W[6])
    for k in range(3):                                     # steam
        for i in range(5):
            y = 14 - i - (f * 2 + k * 5) % 10
            dot(pic, int(14 + k * 5 + 1.6 * math.sin((y + k) * 0.8)), y, c("lawn", 1 if i in (0, 4) else 3))
    return pic


def gifts():
    """Gifts for the one name each drew, heaped in the snow."""
    pic = new(38, 26)

    def box(x, y, w, h, ramp, s, band):
        rect(pic, x, y, w, h, c(ramp, 0)), rect(pic, x + 1, y + 1, w - 2, h - 2, c(ramp, s)), rect(pic, x + 1, y + 1, w - 2, 3, c(ramp, min(s + 1, 4)))
        rect(pic, x + w - 3, y + 4, 2, h - 5, c(ramp, s - 1)), rect(pic, x + 1, y + 4, w - 2, 1, c(ramp, s - 1))
        m = x + w // 2 - 1
        rect(pic, m, y + 1, 2, h - 2, c(band, 3)), rect(pic, m + 1, y + 4, 1, h - 5, c(band, 2)), bow(pic, m, y, band)
    box(12, 5, 15, 13, "crop", 3, "cloth")
    box(1, 13, 14, 12, "cloth", 3, "gold")
    box(23, 12, 14, 13, "azure", 2, "cream")
    box(14, 16, 11, 9, "gold", 3, "root")
    for x in range(0, 38):
        if h2(x // 3, 4) > 0.3:
            dot(pic, x, 25, c("lawn", 7))
    return pic


# ---------------------------------------------------------------- the hall at midwinter
def hall_spread(menu, lit, tiles=4):
    """A stretch of the feast on the hall's own Long Table; the table itself is the hall's.
    The things stand 19 px above the picture's foot, on the table's top."""
    pic = new(tiles * 16, 48)
    for x in range(tiles * 16):                            # a line of fir down the middle
        y = 27 + int(round(0.9 * math.sin(x * 0.4)))
        if h2(x // 7, tiles, 6) > 0.12:
            dot(pic, x, y, c("needle", 4 if x % 3 else 5)), dot(pic, x, y + 1, c("needle", 2)), dot(pic, x, y - 1, c("needle", 3 if x % 2 else 4))
    feast_things(pic, 0, tiles * 16, 29, lit, menu)
    return pic


def hall_pudding(lit):
    """The middle of the hall's table: the great pudding on a gilt dish, holly on it, a blue flame round it when lit."""
    pic = hall_spread("", lit, 2)
    rect(pic, 5, 28, 22, 1, c("gold", 4)), rect(pic, 4, 29, 24, 1, c("gold", 3)), rect(pic, 6, 30, 20, 1, c("gold", 1))
    for y in range(10, 29):
        for x in range(6, 27):
            u, v = (x + 0.5 - 16) / 9.6, (y + 0.5 - 20) / 9.6
            d = u * u + v * v
            if d < 1:
                s = 3 - (1 if u + v > 0.35 else 0) - (1 if u + v > 0.95 else 0) + (1 if u + v < -0.9 else 0)
                pic[y, x] = c("soil", 0 if d > 0.84 else s)
                if d < 0.7 and h2(x // 2, y // 2, 3) > 0.86:
                    pic[y, x] = c("amber", 2)
    for x in range(9, 24):                                 # white sauce over its top
        u = (x + 0.5 - 16) / 7.6
        a = int(20 - 9.4 * math.sqrt(1 - ((x + 0.5 - 16) / 9.8) ** 2))
        for y in range(a, a + 3 + int(4 * h2(x // 3, 5)) + (2 if abs(u) < 0.5 else 0)):
            pic[y, x] = c("cream", 1 if y == a else 4 if u < 0.3 else 3)
    over(pic, grid(".gG.Gg.\nggGRgGg\n.gRRRg.\n...R...", {**G, "g": ("needle", 3), "G": ("needle", 5)}), 13, 6)
    if lit:
        for k, x in enumerate((3, 7, 11, 20, 24, 28)):
            t = 4 + int(3 * h2(k, 3))
            for i in range(t):
                dot(pic, x, 28 - i, c("azure", 4 if i < t - 2 else 3)), dot(pic, x + 1, 28 - i, c("azure", 3)) if i < t - 2 else None
    return pic


def garland():
    """Evergreen hung along the hall's wall in two falls, red ribbon at the nails."""
    pic = new(64, 24)
    for x in range(64):
        t = (x % 32) / 31.5 * 2 - 1
        y = 4 + int(round(8 * (1 - t * t)))
        for dy in range(-3, 4):
            if h2(x, dy, 6) > (0.62 if abs(dy) == 3 else 0.1):
                s = 4 - (dy + 3) // 2 + (h2(x // 2, dy, 3) > 0.72)
                dot(pic, x, y + dy, c("needle", max(0, min(5, s + 1))))
        low = np.nonzero(pic[:, x])[0][-1]                 # a dark edge under it, off the grey stone
        pic[low, x] = c("needle", 0)
        if x % 9 == 4:
            dot(pic, x, y, c("cloth", 4)), dot(pic, x + 1, y, c("cloth", 2)), dot(pic, x, y + 1, c("cloth", 2))
        if x % 9 == 0:
            dot(pic, x, y + 1, c("gold", 4)), dot(pic, x, y + 2, c("gold", 2))
    for x in (2, 32, 61):
        bow(pic, x, 4, "cloth"), ribbon(pic, x - 1, 8, 9, "cloth", 0.8, x)
    return pic


def mantel():
    """A short swag for the great hearth's mantel, a bow at each end and a gold star in the middle."""
    pic = new(40, 16)
    part = garland()[:, 12:52]
    part = np.where(np.isin(part, [c("cloth", k) for k in range(6)]), 0, part)
    for x in range(40):                                    # one shallow fall on the brass rail, not two deep ones
        rows = np.nonzero(part[:, x])[0]
        drop = int(round(4 * (1 - ((x - 19.5) / 19.5) ** 2)))
        for k, y in enumerate(rows[-6:]):
            dot(pic, x, 1 + drop + k, int(part[y, x]))
        if x % 7 == 3:
            dot(pic, x, 4 + drop, c("cloth", 4)), dot(pic, x + 1, 4 + drop, c("cloth", 2))
    for x in (3, 36):
        bow(pic, x, 3, "cloth"), ribbon(pic, x - 1, 6, 8, "cloth", 0.6, x)
    for dx, dy, k in ((0, -2, 5), (-2, 0, 4), (-1, 0, 5), (0, 0, 5), (1, 0, 4), (2, 0, 3), (0, -1, 5), (-1, 1, 3), (0, 1, 4), (1, 1, 2), (-2, 2, 2), (2, 2, 2)):
        dot(pic, 19 + dx, 8 + dy, c("gold", k))
    return pic


def wreath():
    pic = new(22, 24)
    for k in range(150):
        a = 2 * math.pi * k / 150
        for r in (4.6, 5.6, 6.6, 7.6, 8.4):
            if h2(k // 3, int(r * 3), 2) > (0.5 if r > 8 or r < 5 else 0.05):
                s = 3.2 - 1.3 * math.cos(a) * 0.6 - 1.4 * math.sin(a) + (h2(k // 4, int(r), 5) > 0.7) - (r < 5.2)
                dot(pic, int(11 + r * math.cos(a)), int(10 + r * math.sin(a)), c("needle", int(max(0, min(5, round(s))))))
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        x, y = int(11 + 6.4 * math.cos(a)), int(10 + 6.4 * math.sin(a))
        dot(pic, x, y, c("cloth", 4)), dot(pic, x + 1, y, c("cloth", 3)), dot(pic, x, y + 1, c("cloth", 2))
    bow(pic, 11, 17, "cloth"), ribbon(pic, 9, 19, 5, "cloth", 0.5, 1), ribbon(pic, 13, 19, 5, "cloth", 0.5, 2)
    return pic


# ---------------------------------------------------------------- the Night Market
def keeper(pic, x, body, hair, tones, y):
    """A stall's own keeper behind the counter, from the people's layers; the counter hides the legs."""
    over(pic, eve.figure(body, hair, tones), x, y - 36)


def market(lit, draw, stripes, who):
    """A market booth 2 tiles wide: posts, its keeper, a counter with goods, a snowed awning and lanterns."""
    pic = new(46, 62)
    for x in (4, 38):
        fair.pole(pic, x, 12, 61)
    rect(pic, 8, 14, 30, 30, c("trim" if not lit else "siding", 0 if not lit else 1))
    if lit:                                                # the lamp's light on the back cloth
        for y in range(14, 44):
            for x in range(8, 38):
                d = math.hypot((x - 23) / 15, (y - 22) / 16)
                pic[y, x] = W[3] if d < 0.62 else W[2] if d < 0.95 else W[1]
    keeper(pic, 15, *who, 52 if who[0].startswith("halfling") else 57)
    fair.boards(pic, 5, 47, 36, 15, 3, 8)
    top(pic, 0, 43, 46)
    draw(pic, lit)
    fair.awning(pic, 7, 38, 3, 9, 5, stripes, 6)
    snowcap(pic, 6, 39, 4, 3, 3, 3), snowcap(pic, 1, 5, 43, 8, 2, 1), snowcap(pic, 41, 44, 43, 9, 2, 1)
    return pic


def lantern_goods(pic, lit):
    paper(pic, 1, 33, "gold", lit, 8, 9), paper(pic, 37, 34, "azure", lit, 7, 8)
    candle(pic, 11, 42, 6, lit), candle(pic, 32, 42, 5, lit)
    for k, (x, r) in enumerate(((7, "cloth"), (33, "root"))):
        paper(pic, x, 16 + k, r, lit, 7, 8)
    for x, r in ((8, "cloth"), (19, "gold"), (30, "azure")):
        paper(pic, x, 50, r, False, 7, 8)


def curio_goods(pic, lit):
    over(pic, grid(".000.\n0ZWZ0\n0Zzz0\n0zZz0\n.000.\n0YYo0", {**G, "0": ("azure", 0)}), 2, 37)   # a glass ball
    over(pic, grid("..0..\n.0Y0.\n0YyO0\n0CkC0\n0CkkC\n0CCC0\n00000", {**G, "0": ("siding", 1)}), 9, 36)       # a clock
    over(pic, grid(".00..00\n0ii00i0\n0iIii10\n.0ijj0.\n..0j0..\n.00000.", {**G, "0": ("shingle", 0), "1": ("silver", 2)}), 31, 37)   # a tin bird
    over(pic, grid(".nNn.\n.bbb.\nbZzwb\nbzZzb\nbzzzb\n.bbb.", G), 39, 37)
    over(pic, grid("..k..\n.kYk.\nkYYok\n.kok.\n..k..", G), 8, 51), over(pic, grid("..k..\n.kYk.\nkYYok\n.kok.\n..k..", G), 33, 51)
    over(pic, grid("""
....YY....
..YYyyyY..
.Yy....yY.
YycC44Cc.yY
.Yy....yo.
..yyyyoo..
....oo....""", {**G, "4": ("azure", 1)}), 18, 50)          # an eye on the boards
    for x, r in ((8, "sage"), (34, "root")):
        paper(pic, x, 16, r, lit, 6, 8)


def trader_goods(pic, lit):
    over(pic, grid("""
..0000..
.0i00j0.
0iIjjj00
0iijjj.0
0iijjj00
.0jjj10.
.000000.""", {**G, "0": ("silver", 0), "1": ("silver", 1)}), 1, 36)                 # the hot drink's kettle
    over(pic, grid(eve.MUG, G), 9, 39)
    over(pic, grid(".0r0r0.\n0rRrRr0\n0RrRrR0\nmmmmmmm\nnNnNnNn\n.mmmmm.", {**G, "0": ("cloth", 1)}), 29, 37)       # cranberries
    over(pic, grid("..00..\n.0tT0.\n0tTTt0\n0httt0\n.0000.", {**G, "0": ("thatch", 2)}), 37, 38)
    for k, (x, r, s) in enumerate(((7, "crop", 3), (13, "cloth", 2), (27, "azure", 2), (33, "amber", 2))):    # rugs over the front
        rect(pic, x, 47, 6, 12, c(r, s)), rect(pic, x, 47, 1, 12, c(r, s + 1)), rect(pic, x + 5, 47, 1, 12, c(r, s - 1))
        for y in (49, 53, 57):
            rect(pic, x + 1, y, 4, 1, c("cream", 3))
        for i in range(0, 6, 2):
            dot(pic, x + i, 59, c("cream", 3))
    paper(pic, 7, 16, "amber", lit, 7, 8), paper(pic, 33, 17, "gold", lit, 6, 7)
    if lit:
        for y in range(31, 36):
            dot(pic, 5 + (y % 2), y, c("limewash", 5))


def hat_goods(pic, lit):
    hat(pic, 1, 42, "point", "azure", "gold"), hat(pic, 32, 42, "feather", "cloth", "gold")
    hat(pic, 8, 58, "tall", "root", "gold"), hat(pic, 19, 57, "straw", "thatch", "azure"), hat(pic, 29, 58, "round", "crop", "cloth")
    for x, y in ((8, 59), (19, 58), (29, 59)):
        rect(pic, x + 1, y, 7, 1, W[1])
    paper(pic, 7, 16, "root", lit, 7, 8), paper(pic, 34, 16, "gold", lit, 6, 8)


def dress(hair, shirt, legs):
    return {"hair": hair, "cloth": shirt, "wool": legs}


MARKET = {
    "market-lanterns": (lantern_goods, [("cloth", 3), ("gold", 3)], ("human-f", "bun", dress(("bark", 0), ("azure", 0), ("wool", 0)))),
    "market-curios": (curio_goods, [("root", 3), ("sage", 3)], ("human-m", "bald-ring", dress(("limewash", 0), ("root", 0), ("bark", 0)))),
    "market-trader": (trader_goods, [("amber", 3), ("cream", 3)], ("human-m", "short", dress(("hair", 0), ("sage", 0), ("bark", 0)))),
    "market-hats": (hat_goods, [("azure", 2), ("limewash", 6)], ("halfling-m", "short", dress(("thatch", 0), ("cloth", 0), ("wool", 0)))),
}


def walk():
    """The lit pier: five tiles of planks along the bank on piles, snow swept to its edge."""
    pic = new(32, 96)
    for y in range(12, 96, 16):                            # piles on the water side
        rect(pic, 1, y - 6, 6, 9, W[1]), rect(pic, 2, y - 6, 4, 2, W[6]), rect(pic, 2, y - 4, 2, 6, W[4]), rect(pic, 4, y - 4, 2, 6, W[3])
        rect(pic, 2, y - 7, 4, 1, c("lawn", 7))
        for x in range(0, 8):
            dot(pic, x, y + 3, c("water", 5 if x % 3 else 6))
    rect(pic, 6, 4, 22, 90, W[1])
    for k in range(15):
        y = 5 + k * 6
        x0, x1 = 6 + int(h2(k, 3) * 2), 27 - int(h2(k, 4) * 2)
        s = 5 if h2(k, 1) > 0.4 else 4
        rect(pic, x0, y, x1 - x0, 1, W[s + 1]), rect(pic, x0, y + 1, x1 - x0, 3, W[s]), rect(pic, x0, y + 4, x1 - x0, 1, W[s - 2])
        for i in range(3):
            q = x0 + 2 + int(h2(k, i, 7) * 15)
            rect(pic, q, y + 1 + i, 4, 1, W[s - 1])
        dot(pic, x0 + 1, y + 2, W[1]), dot(pic, x1 - 2, y + 2, W[1])
    for y in range(6, 93):                                 # trodden snow left along the land side
        n = int(1 + 3.2 * h2(y // 4, 8))
        for x in range(28 - n, 28):
            dot(pic, x, y, c("lawn", 7 if x > 28 - n else 1))
    return pic


def pier_booth(lit):
    """The pier keeper's post: rods in a rack, a fish on the board, a lantern."""
    pic = new(26, 52)
    fair.pole(pic, 4, 6, 51, 3, (5, 4, 2))
    line(pic, 7, 9, 19, 9, W[1]), line(pic, 7, 8, 19, 8, W[5])
    line(pic, 17, 9, 17, 12, W[1])
    paper(pic, 13, 13, "cloth", lit, 9, 10)
    snowcap(pic, 4, 19, 8, 3, 2, 0)
    for x0, x1, t in ((12, 9, 15), (16, 15, 26), (21, 23, 17)):    # rods, their tips free of the lantern
        line(pic, x0, 40, x1, t, W[1]), line(pic, x0 + 1, 40, x1 + 1, t, W[6])
    rect(pic, 7, 36, 18, 13, W[1]), rect(pic, 8, 37, 16, 11, c("azure", 1)), rect(pic, 8, 37, 16, 1, c("azure", 3))
    over(pic, grid("""
...iiii....
i.iIIIIii..
iiIIIIIIkI.
i.jiiiijj..
...jjjj....""", {**G, "I": ("limewash", 6), "i": ("limewash", 4), "j": ("silver", 3), "k": ("azure", 0)}), 10, 40)
    rect(pic, 9, 49, 2, 3, W[2]), rect(pic, 21, 49, 2, 3, W[2])
    snowcap(pic, 7, 24, 36, 5, 2, 1)
    return pic


if __name__ == "__main__":
    save("hat-counter", hat_counter()), save("hat-stand-a", hat_stand("a")), save("hat-stand-b", hat_stand("b")), save("hat-mirror", mirror())
    save("ribbon-pole", ribbon_pole()), save("parade-standard", standard())
    save("cake-table-left", cake_table(80, (("berry", 13, 0), ("stand", 31, 1), ("roll", 49, 2), ("plum", 67, 0)), "l"))
    save("cake-table-middle", cake_table(64, (("tower", 24, 1), ("tarts", 51, 2))))
    save("cake-table-right", cake_table(80, (("choc", 12, 0), ("pie", 27, 2), ("stand", 43, 1), ("berry", 59, 0), ("ring", 72, 2)), "r"))
    save("costume-stall", costume_stall()), save("cake-board", cake_board())
    for tail, lit in (("", False), ("-lit", True)):
        save("feast-tree" + tail, feast_tree(lit)), save("hall-tree" + tail, feast_tree(lit, 44, 70, True))
        save("feast-table-west" + tail, feast_table(6, "prcsbu", lit)), save("feast-table-east" + tail, feast_table(5, "bcrap", lit))
        save("hall-spread-a" + tail, hall_spread("prbp", lit)), save("hall-spread-b" + tail, hall_spread("usap", lit)), save("hall-candles" + tail, hall_spread("cp", lit, 2)), save("hall-pudding" + tail, hall_pudding(lit))
        for name, (goods, stripes, who) in MARKET.items():
            save(name + tail, market(lit, goods, stripes, who))
        save("pier-booth" + tail, pier_booth(lit))
    for f in range(4):
        save(f"feast-cauldron-{f}", cauldron(f))
    save("gift-pile", gifts()), save("hall-garland", garland()), save("hall-mantel", mantel()), save("hall-wreath", wreath()), save("market-pier", walk())

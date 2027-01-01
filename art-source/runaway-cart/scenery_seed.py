"""Seed (draft) pictures of the scenery behind the track, a look of its own for each ride.

    python3 art-source/runaway-cart/scenery_seed.py [--force]

After the hand pass (`scenery_hand.py`) the PNGs are the source: this refuses to overwrite a
picture unless given `--force`.
"""
import math
import random

import numpy as np

from scenery_kit import C, Pic, mountain, pine, rock, save, wander

PICS = {}  # name: Pic


def new(name, w, h, fill=None, wx=False, wy=False):
    PICS[name] = Pic(w, h, fill, wx, wy)
    return PICS[name]


def sky(name, bands, seed):
    """Broad painted bands; each edge is a run of long, soft cloud backs, never a straight line."""
    p = new(name, 384, 216, bands[0][0], wx=True)
    r = random.Random(seed)
    for c, y in bands[1:]:
        p.rect(c, 0, y + 14, 384, 216)
        x = 0
        while x < 384:
            w = r.randint(46, 96)
            lift = r.randint(0, 9)
            p.oval(c, x - 10, y + lift, w + 20, 34)
            x += w
    return p


# ---------------------------------------------------------------- 1 The Pit Head
p = sky("pit-sky", [("water0", 0), ("azure0", 62), ("water1", 128)], 4)
r = random.Random(11)
for k in range(46):
    x, y = r.randrange(384), int(r.random() ** 1.3 * 150)
    p.dots("glass0" if k % 4 else "shoal3", (x, y))
p = new("pit-far", 512, 110, wx=True)
for k, (x, t, a, b) in enumerate(((60, 34, 1.2, 1.5), (185, 8, 1.1, 1.3), (300, 42, 1.5, 1.2), (395, 20, 1.2, 1.1),
                                  (478, 48, 1.3, 1.4))):
    mountain(p, x, t, a, b, "azure1", "azure1", "water1", 20 + k, 64)
p.rect("azure1", 0, 88, 512, 22)
p = new("pit-near", 512, 80, wx=True)
g = [0] * 512
knots = [(0, 30), (48, 22), (70, 24), (118, 24), (140, 40), (196, 46), (240, 30), (262, 28), (322, 28), (350, 42),
         (408, 50), (450, 38), (512, 30)]
j = wander(512, 9, hold=(3, 9), lo=-2, hi=2)
for (x0, y0), (x1, y1) in zip(knots, knots[1:]):
    for x in range(x0, x1):
        g[x] = round(y0 + (y1 - y0) * (x - x0) / (x1 - x0)) + j[x]
        p.rect("azure0", x, g[x], 1, 80)
        if (x // 9) % 3 == 0:
            p.rect("water1", x, g[x] + 1, 1, 2 + x % 9 // 3)
for x, h in ((20, 15), (29, 11), (150, 13), (210, 17), (219, 12), (232, 15), (360, 12), (420, 17), (430, 13), (462, 15)):
    pine(p, x, g[x] + 3, h, "azure0")


def shed(p, x, y, w, h, wall, roof, pane, rim, lean=0, edge=None):
    """A plank shed, its foot on row y: roof with a lit slope, a window with a cross."""
    p.rect(wall, x, y - h, w, h)
    ridge = x + w // 2 + lean
    p.poly(roof, (x - 3, y - h), (ridge, y - h - w // 3), (x + w + 2, y - h))
    if edge:
        p.line(edge, (x - 3, y - h), (ridge, y - h - w // 3))
    for k in range(x + 4, x + w - 1, 5):
        p.line(roof, (k, y - h + 2), (k, y - 1))
    if pane:
        p.rect(rim, x + w // 2 - 3, y - h + 4, 6, 7)
        p.rect(pane, x + w // 2 - 2, y - h + 5, 4, 5)
        p.line(rim, (x + w // 2, y - h + 5), (x + w // 2, y - h + 9))


shed(p, 84, 27, 22, 13, "azure0", "water0", "gold1", "gold0")
shed(p, 276, 31, 18, 12, "azure0", "water0", "gold1", "gold0", -3)
shed(p, 297, 31, 13, 9, "azure0", "water0", None, None)
# the winding tower: two legs, braces, the big wheel, a hut at its foot
p = new("pit-tower", 72, 112)
for c, d in (("water0", 0),):
    p.line(c, (30, 22), (16, 111), width=4)
    p.line(c, (38, 22), (50, 111), width=4)
    p.line(c, (38, 24), (69, 111), width=3)
    for y0, y1 in ((36, 56), (56, 80), (80, 106)):
        xl0, xr0 = 30 - (y0 - 22) * 14 / 89, 38 + (y0 - 22) * 12 / 89
        xl1, xr1 = 30 - (y1 - 22) * 14 / 89, 38 + (y1 - 22) * 12 / 89
        p.line(c, (xl0, y0), (xr0, y0), width=2)
        p.line(c, (xl0, y0), (xr1, y1))
        p.line(c, (xr0, y0), (xl1, y1))
p.oval("water0", 19, 3, 31, 31)
p.oval("water1", 22, 6, 25, 25)
for k in range(4):
    t = k * math.pi / 4 + .3
    p.line("water0", (34 - 12 * math.cos(t), 18 - 12 * math.sin(t)), (34 + 12 * math.cos(t), 18 + 12 * math.sin(t)))
p.oval("water0", 31, 15, 7, 7)
p.rect("water0", 23, 32, 24, 3)
shed(p, 20, 112, 30, 18, "water0", "azure0", "gold2", "gold0", 0, "azure1")
p = new("pit-shed", 58, 40)
shed(p, 4, 40, 30, 20, "water0", "azure0", "gold2", "gold0", -3, "azure1")
shed(p, 36, 40, 18, 13, "water0", "azure0", "gold1", "gold0", 2, "azure1")
p.rect("water0", 24, 4, 4, 12)
p = new("pit-heap", 64, 24)
for y in range(24):
    p.rect("water0", 22 - y * .9, y, 12 + y * 1.9, 1)
p.line("azure1", (22, 0), (8, 15))

# ---------------------------------------------------------------- 2 The Long Drop
sky("drop-sky", [("azure1", 0), ("shoal0", 48), ("shoal1", 122)], 8)
p = new("drop-moon", 64, 64)
p.oval("shoal1", 0, 0, 64, 64)
p.oval("shoal2", 5, 5, 54, 54)
p.oval("shoal3", 9, 9, 46, 46)
for x, y, w, h in ((20, 18, 13, 10), (34, 28, 12, 12), (22, 36, 8, 6), (38, 17, 6, 5)):
    p.oval("shoal2", x, y, w, h)
p = new("drop-far", 512, 130, wx=True)
for k, (x, t, a, b) in enumerate(((40, 30, .8, .9), (118, 62, 1, .8), (206, 6, .7, .9), (300, 50, .9, .9),
                                  (372, 20, .8, .7), (452, 58, .9, 1))):
    mountain(p, x, t, a, b, "shoal0", "shoal1", "azure1", 50 + k, 74)
    for y in range(0, 15 - k % 3 * 3):  # snow on the lit side
        p.rect("shoal2", x - y * a + 1, t + y, max(1, y * a * (.9 if y < 8 else .4)), 1)
p.rect("shoal0", 0, 118, 512, 12)
p = new("drop-mist", 384, 60, wx=True)
r = random.Random(5)
for c, y, n, h in (("shoal1", 14, 9, 30), ("shoal0", 32, 8, 30)):
    p.rect(c, 0, y + 16, 384, 60)
    for k in range(n):
        p.oval(c, k * 384 / n - 14, y + r.randint(-9, 8), 384 / n + 34, h)
p = new("drop-near", 512, 110, wx=True)
for k, (x, t, a, b) in enumerate(((20, 40, .9, .8), (140, 12, .8, .9), (252, 54, .9, 1), (350, 24, .9, .8),
                                  (440, 50, 1, .9))):
    mountain(p, x, t, a, b, "azure0", "azure1", "water0", 80 + k, 58)
p.rect("azure0", 0, 98, 512, 12)
p = new("drop-spire", 48, 120)
e, f = wander(120, 3, hold=(3, 8)), wander(120, 4, hold=(3, 8))
for y in range(120):
    w = 3 + y * .14
    p.rect("azure0", 23 - w + e[y] * .6, y, 2 * w + (f[y] - e[y]) * .6, 1)
    p.rect("azure1", 24 - w + e[y] * .6, y, max(1, w * (.7 if y % 31 < 20 else .25)), 1)
p = new("drop-hut", 56, 44)
for y in range(20):
    p.rect("azure0", 12 - y * .6, 24 + y, 32 + y * 1.2, 1)
shed(p, 17, 27, 20, 11, "azure0", "water0", "gold2", "gold0", 0, "shoal2")
p = new("drop-cloud", 96, 22)
for x, y, w, h in ((4, 10, 40, 12), (22, 3, 36, 18), (50, 8, 42, 13)):
    p.oval("shoal1", x, y, w, h)
p.rect("_", 0, 19, 96, 3)

# ---------------------------------------------------------------- 3 The Water Wheels
new("gorge-wall", 384, 216, None, True, True).put(
    rock(384, 216, 46, 6, "sage1", "needle1", "sage2", "needle1", 2.3, .8, .2))
p = new("gorge-far", 384, 216, None, True, True)  # buttresses, each as tall as you like
for k, (x, w) in enumerate(((36, 42), (128, 26), (226, 54), (322, 30))):
    e, f = wander(216, 30 + k, 2, (5, 12), -6, 6), wander(216, 40 + k, 2, (5, 12), -6, 6)
    for y in range(216):
        p.rect("needle1", x + e[y], y, w + f[y] - e[y], 1)
        p.rect("sage0", x + w * .62 + e[(y + 70) % 216], y, w * .38 + f[y] - e[(y + 70) % 216], 1)
        if y % 43 < 26:
            p.rect("sage1", x + e[y] + 1, y, 3, 1)
p = new("gorge-near", 384, 84, wx=True)
r = random.Random(21)
x = 0
p.rect("sage0", 0, 52, 384, 40)
for x, t, w in ((-8, 30, 60), (186, 44, 60), (80, 38, 64), (284, 36, 52), (150, 22, 44), (40, 8, 50), (236, 14, 56), (326, 24, 54)):
    e = wander(84, x + 99, hold=(2, 5), lo=-2, hi=2)
    for y in range(t, 84):  # wet boulders, round backed, a dull shine on the left shoulder
        q = min(1, (y - t + 1) / (w * .55))
        half = w / 2 * math.sqrt(1 - (1 - q) ** 2)
        p.rect("sage0", x + w / 2 - half + e[y] * q, y, 2 * half, 1)
        if 2 < y - t < w * .45:
            p.rect("needle1", x + w / 2 - half + 2 + e[y] * q, y, half * .42, 1)
for f in range(3):  # a thin fall, 48 rows that repeat; the streaks slide 16 a picture
    p = new(f"gorge-fall-{f}", 20, 48, None, False, True)
    p.rect("sage2", 3, 0, 14, 48)
    for k, (x, y, n) in enumerate(((5, 2, 18), (8, 20, 14), (11, 6, 22), (14, 30, 12), (6, 34, 9), (13, 14, 8))):
        p.line("sage3", (x, y + 16 * f), (x, y + 16 * f + n), width=1 + k % 2)
    for y in range(0, 48, 3):
        p.dots("sage2", (2, y + f), (17, y + f + 1))
    q = new(f"gorge-foam-{f}", 48, 20)
    for k in range(7):
        h = 9 + (k * 5 + f * 4) % 9
        q.oval("sage2", k * 6, 20 - h, 12, 14)
    for k in range(5):
        h = 5 + (k * 7 + f * 5) % 6
        q.oval("sage3", 6 + k * 7, 20 - h, 8, 10)
p = new("gorge-lip", 36, 14)
p.poly("sage0", (0, 4), (6, 0), (30, 1), (35, 5), (33, 13), (26, 9), (10, 9), (3, 13))
p = new("gorge-fern", 44, 34)
for k, (dx, dy) in enumerate(((-20, 12), (-15, 22), (-7, 28), (3, 30), (11, 25), (18, 15))):
    for s in range(18):
        t = s / 17
        x, y = 22 + dx * t, 3 + dy * t * t
        p.rect("needle2" if k % 2 else "needle1", x - 2 * (1 - t), y, 1 + 4 * (1 - t), 2)
p.rect("sage0", 10, 0, 24, 5)

# ---------------------------------------------------------------- 4 The Bell Line
p = new("hall-wall", 384, 216, "limewash0", True, True)
for row in range(18):  # dressed stone, courses hardly seen
    for k in range(13):
        x = k * 30 + row % 2 * 15
        if (row * 7 + k * 5) % 11 < 4:
            p.line("wool1", (x, row * 12), (x + 8 + k % 3 * 4, row * 12))
            p.line("wool1", (x, row * 12), (x, row * 12 + 7))


def arch(p, x, y, w, h, c):
    """A round headed opening, its crown on row y, centre column x."""
    p.oval(c, x - w // 2, y, w, w)
    p.rect(c, x - w // 2, y + w // 2, w, h - w // 2)


for tier in range(2):
    for bay in range(4):
        x, y = 48 + bay * 96 + tier * 48, tier * 108 + 10
        arch(p, x, y, 58, 92, "wool1")
        arch(p, x, y + 5, 48, 87, "wool0")
        arch(p, x - 12, y + 30, 16, 62, "root0")
        arch(p, x + 12, y + 30, 16, 62, "root0")
        for k in range(5):  # the ring of wedge stones
            t = math.pi * (k + 1) / 6
            p.line("limewash0", (x - 24 * math.cos(t), y + 29 - 24 * math.sin(t)),
                   (x - 28 * math.cos(t), y + 29 - 28 * math.sin(t)))
p = new("hall-pillar", 384, 216, None, True, True)  # the near pillars, 192 apart
for x in (60, 252):
    p.rect("root0", x, 0, 34, 216)
    p.rect("wool0", x + 3, 0, 8, 216)
    p.rect("wool1", x + 4, 0, 2, 216)
    for y in (30, 138):
        p.poly("root0", (x - 7, y), (x + 41, y), (x + 34, y + 12), (x, y + 12))
        p.poly("wool0", (x - 5, y + 1), (x + 12, y + 1), (x + 11, y + 11), (x + 2, y + 11))
p = new("hall-lantern", 17, 30)
p.line("wool0", (8, 0), (8, 8))
p.poly("wool0", (3, 12), (8, 7), (13, 12))
p.rect("wool0", 3, 12, 11, 14)
p.rect("gold1", 5, 14, 7, 10)
p.rect("gold2", 6, 15, 5, 8)
p.rect("gold3", 7, 17, 3, 4)
p.rect("wool0", 6, 26, 5, 2)
p = new("hall-rod", 3, 16)
p.rect("wool0", 1, 0, 1, 16)
p = new("hall-glow", 63, 63)
p.oval("gold0", 0, 0, 63, 63)
p = new("hall-glow-core", 35, 35)
p.oval("gold1", 0, 0, 35, 35)
p = new("hall-face", 64, 84)  # a dwarf king cut in the wall, seen from the front
p.poly("wool1", (8, 20), (20, 4), (44, 4), (56, 20), (58, 50), (46, 83), (18, 83), (6, 50))
p = new("hall-banner", 24, 56)
p.poly("root0", (2, 2), (21, 2), (21, 54), (12, 46), (2, 54))
p.poly("wool1", (4, 4), (19, 4), (19, 48), (12, 42), (4, 48))

# ---------------------------------------------------------------- 5 The Hanging Track
new("cave-wall", 384, 216, None, True, True).put(
    rock(384, 216, 26, 14, "azure0", "water0", "azure1", "root0", 1, 1.15, .35))


def teeth(p, c, lit, spots, down):
    """Stalactites from the top, or stalagmites from the foot."""
    for k, (x, w, n) in enumerate(spots):
        e = wander(n, k * 13 + w, hold=(3, 6), lo=-2, hi=2)
        for y in range(n):
            half = w / 2 * ((1 - y / n) ** 1.35)
            yy = y if down else p.h - 1 - y
            p.rect(c, x - half + e[y] * .5, yy, max(1, 2 * half), 1)
            if lit and half > 2:
                p.rect(lit, x - half + 1 + e[y] * .5, yy, 1 + half // 5, 1)


p = new("cave-top", 384, 92, wx=True)
p.rect("root0", 0, 0, 384, 12)
teeth(p, "root0", "root1", ((20, 34, 60), (50, 22, 36), (92, 44, 84), (128, 20, 30), (160, 26, 48), (204, 36, 70),
                            (238, 20, 32), (276, 40, 56), (318, 30, 88), (350, 24, 40)), True)
p = new("cave-low", 384, 84, wx=True)
p.rect("water0", 0, 66, 384, 18)
teeth(p, "water0", "azure0", ((10, 44, 60), (48, 30, 42), (96, 40, 78), (140, 36, 40), (186, 50, 66), (232, 30, 36),
                              (262, 40, 72), (306, 44, 46), (350, 34, 58)), False)
for f in range(3):
    p = new(f"cave-crystal-{f}", 48, 44)
    for x, t, w, lean in ((13, 18, 9, -5), (34, 14, 10, 6), (23, 3, 12, 0)):
        p.poly("azure2", (x - w // 2, 43), (x - w // 2 + lean, t + 7), (x + lean, t), (x + w // 2 + lean, t + 7), (x + w // 2, 43))
        p.poly("water3", (x - w // 2, 43), (x - w // 2 + lean, t + 7), (x + lean, t), (x + lean, 43))
        p.line("water4", (x - 1, 40), (x - 1 + lean, t + 5))
    p.oval("water0", 3, 37, 42, 16)
    q = new(f"cave-shard-{f}", 20, 20)
    q.poly("azure2", (4, 19), (6, 8), (9, 2), (13, 8), (15, 19))
    q.poly("water3", (4, 19), (6, 8), (9, 2), (9, 19))
p = new("cave-glow", 63, 63)
p.oval("azure2", 0, 0, 63, 63)
p = new("cave-pillar", 40, 96, None, False, True)
e, f = wander(96, 71, hold=(4, 8)), wander(96, 72, hold=(4, 8))
for y in range(96):
    p.rect("root0", 7 + e[y], y, 26 + f[y] - e[y], 1)
    p.rect("root1", 9 + e[y], y, 4 if y % 32 < 20 else 1, 1)

# ---------------------------------------------------------------- 6 The Last Mile
LIGHT = {  # the same picture in three lights: what each part is painted with
    "day": dict(s0="azure2", s1="azure3", s2="glass1", s3="shoal3", cloud="shoal3", sun="limewash4",
                fb="shoal2", fl="sage3", fd="shoal1", mb="sage2", ml="needle4", md="needle3", nb="sage1", nl="needle3",
                nd="needle1", wall="limewash2", roof="skin1", pane="sage1", hay="moss3", coat="wool2"),
    "gold": dict(s0="glass0", s1="linen1", s2="linen1", s3="linen1", cloud="limewash2", sun="skin4",
                 fb="limewash1", fl="linen1", fd="linen0", mb="linen0", ml="limewash1", md="wool1", nb="limewash0",
                 nl="linen0", nd="wool0", wall="limewash2", roof="wall0", pane="gold2", hay="wool3", coat="wool2"),
    "dusk": dict(s0="azure1", s1="limewash0", s2="linen0", s3="skin2", cloud="linen0", sun="skin3",
                 fb="limewash0", fl="wool1", fd="root0", mb="wool0", ml="limewash0", md="root0", nb="sage0",
                 nl="wool0", nd="needle0", wall="limewash1", roof="wool0", pane="gold3", hay="wool1", coat="wool1"),
}


def hill(w, knots, seed):
    """Row of the ground for each column: soft curves through the knots, closed round."""
    out = []
    for (x0, y0), (x1, y1) in zip(knots, knots[1:] + [(w, knots[0][1])]):
        for x in range(x0, x1):
            t = (1 - math.cos((x - x0) / (x1 - x0) * math.pi)) / 2
            out.append(round(y0 + (y1 - y0) * t))
    return out


def field(p, c, ground, x, deep, w, h):
    """A field that follows the lie of the hill, its ends drawn out thin."""
    n = len(ground)
    for k in range(w):
        t = min(1, 2.6 * min(k, w - 1 - k) / w)
        p.rect(c, x + k, ground[(x + k) % n] + deep + round((1 - t) * h / 2), 1, round(t * h))


def farm(p, x, y, L, s=1):
    p.rect(L["wall"], x, y - 5 * s, 10 * s, 5 * s)
    p.poly(L["roof"], (x - 1, y - 5 * s), (x + 2 * s, y - 9 * s), (x + 8 * s, y - 9 * s), (x + 10 * s, y - 5 * s))
    p.rect(L["pane"], x + 2 * s, y - 4 * s, s, 2 * s)
    p.rect(L["pane"], x + 6 * s, y - 4 * s, s, 2 * s)


FAR = hill(512, [(0, 34), (70, 12), (150, 40), (236, 20), (320, 44), (420, 8)], 1)
MID = hill(512, [(0, 26), (84, 44), (176, 18), (270, 42), (350, 24), (440, 40)], 2)
NEAR = hill(384, [(0, 30), (70, 14), (170, 34), (270, 18)], 3)
for n, L in LIGHT.items():
    sky(f"mile-{n}-sky", [(L["s0"], 0), (L["s1"], 40), (L["s2"], 84), (L["s3"], 128)], 31)
    p = PICS[f"mile-{n}-sky"]
    p = new(f"mile-{n}-far", 512, 96, wx=True)
    for x in range(512):
        p.rect(L["fb"], x, FAR[x], 1, 96)
    for x, w, d, h, c in ((40, 34, 9, 7, "fl"), (84, 40, 10, 8, "fl"), (206, 44, 9, 7, "fl"), (262, 34, 12, 7, "fl"),
                          (392, 36, 8, 7, "fl"), (436, 44, 9, 8, "fl"), (64, 60, 24, 7, "fd"), (290, 60, 14, 6, "fd"),
                          (470, 52, 14, 7, "fd"), (196, 40, 24, 6, "fd")):
        field(p, L[c], FAR, x, d, w, h)
    farm(p, 226, 30, L)
    farm(p, 410, 19, L)
    p = new(f"mile-{n}-mid", 512, 96, wx=True)
    for x in range(512):
        p.rect(L["mb"], x, MID[x], 1, 96)
    r = random.Random(3)
    for c0, c1 in ((130, 212), (318, 372), (20, 50), (440, 470)):
        x = c0
        while x < c1:
            pine(p, x, MID[x % 512] + 4, r.randint(12, 23), L["md"], None, 1)
            x += r.randint(5, 10)
    for x, w, d, h in ((56, 76, 8, 7), (226, 70, 7, 8), (384, 58, 8, 6), (150, 60, 22, 7), (330, 54, 26, 6)):
        field(p, L["ml"], MID, x, d, w, h)
    p = new(f"mile-{n}-near", 384, 80, wx=True)
    for x in range(384):
        p.rect(L["nb"], x, NEAR[x], 1, 80)
        if x % 7 < 5:
            p.rect(L["nl"], x, NEAR[x] + 1, 1, 1 + (x // 7) % 3)
    p = new(f"mile-{n}-sun", 48, 48)
    p.oval(L["cloud"], 0, 0, 48, 48)
    p.oval(L["sun"], 7, 7, 34, 34)
    p = new(f"mile-{n}-scarecrow", 30, 40)
    p.rect(L["nd"], 14, 10, 2, 30)
    p.rect(L["nd"], 3, 15, 24, 2)
    p.poly(L["coat"], (8, 14), (21, 14), (20, 27), (9, 27))
    p.oval(L["hay"], 11, 5, 8, 8)
    p.poly(L["nd"], (7, 7), (11, 5), (13, 1), (18, 1), (19, 5), (22, 7))
    p = new(f"mile-{n}-farm", 64, 44)
    p.rect(L["md"], 0, 40, 64, 4)
    farm(p, 20, 41, L, 3)
    pine(p, 9, 42, 26, L["md"])
    p = new(f"mile-{n}-pines", 52, 60)
    for x, h in ((12, 42), (38, 48), (25, 57)):
        pine(p, x, 60, h, L["nd"], L["nl"])

# ---------------------------------------------------------------- 7 The Root Cellar
p = new("cellar-wall", 384, 216, "post1", True, True)
r = random.Random(77)
for k in range(30):  # clods and stones in the earth
    x, y, w, h = r.randrange(384), r.randrange(216), r.randint(10, 26), r.randint(6, 12)
    c = ("post0", "post0", "stone0")[k % 3]
    p.oval(c, x, y, w, h)
    if k % 3 == 2:
        p.oval("stone1", x + 1, y + 1, w - 4, h - 4)
p = new("cellar-top", 384, 84, wx=True)
g = hill(384, [(0, 20), (60, 10), (130, 26), (200, 12), (280, 24), (340, 10)], 1)
for x in range(384):
    p.rect("post0", x, 0, 1, g[x])


def root(p, x, y, n, c, lit, seed, thick=4):
    """A root out of the roof: it bends as it goes and gets thinner."""
    r, lean = random.Random(seed), 0
    for k in range(n):
        if k % 6 == 0:
            lean = max(-1, min(1, lean + r.choice((-1, 0, 1)) * .6))
        x += lean * .7
        w = max(1, thick * (1 - k / n))
        p.rect(c, x, y + k, w + 1, 1)
        if lit and w > 1.6:
            p.rect(lit, x, y + k, 1, 1)
        if k in (n // 3, n // 2) and thick > 2:
            root(p, x, y + k, n // 3, c, None, seed * 3 + k, thick / 2)


for k, (x, n) in enumerate(((26, 46), (40, 30), (96, 58), (150, 36), (176, 62), (232, 40), (268, 50), (322, 64), (360, 34))):
    root(p, x, g[x] - 4, n, "post2", "post3", k + 5)
p = new("cellar-low", 384, 72, wx=True)
g = hill(384, [(0, 40), (70, 30), (150, 44), (240, 28), (330, 42)], 1)
for x in range(384):
    p.rect("post0", x, g[x], 1, 72)


def sack(p, x, y, w, h, c, lit, dark):
    p.oval(dark, x - 1, y - h, w + 2, h + 4)
    p.oval(c, x, y - h + 1, w, h + 2)
    p.oval(lit, x + 2, y - h + 3, w // 2, h // 2)
    p.poly(c, (x + w // 2 - 4, y - h - 4), (x + w // 2 + 4, y - h - 4), (x + w // 2 + 2, y - h + 2), (x + w // 2 - 2, y - h + 2))
    p.rect("_", x - 1, y, w + 2, 5)
    p.rect(dark, x + w // 2 - 2, y - h, 5, 1)


p = new("cellar-sacks", 64, 36)
sack(p, 4, 36, 24, 22, "post2", "post3", "post0")
sack(p, 38, 36, 22, 20, "post2", "post3", "post0")
sack(p, 20, 36, 26, 28, "post2", "post3", "post0")
p = new("cellar-shelf", 72, 72)  # a round niche dug in the earth, two boards of jars
arch(p, 36, 0, 66, 72, "post0")
arch(p, 36, 3, 60, 69, "soil0")
arch(p, 36, 6, 56, 66, "post0")
p = new("cellar-barrel", 34, 40)
p.oval("post0", 2, 0, 30, 10)
p.poly("post0", (3, 4), (30, 4), (33, 20), (30, 39), (3, 39), (0, 20))
p.poly("post2", (5, 5), (28, 5), (31, 20), (28, 38), (5, 38), (2, 20))
p = new("cellar-lamp", 17, 30)
p.put(PICS["hall-lantern"].a)
p = new("cellar-glow", 63, 63)
p.oval("gold1", 0, 0, 63, 63)

# ---------------------------------------------------------------- holders in the play layer
p = new("bell-post", 46, 28)  # outdoors: a post beside the bell with an arm over it
p.rect("thatch0", 37, 0, 7, 28)
p.rect("thatch0", 0, 4, 38, 6)
p.line("thatch0", (22, 9), (37, 24), width=3)
p = new("bell-post-down", 7, 16)
p.rect("thatch0", 0, 0, 7, 16)
p = new("bell-beam", 46, 14)  # inside: a beam on two iron rods that go up into the dark
p.rect("thatch0", 0, 7, 46, 7)
p.rect("thatch1", 1, 8, 44, 5)
p = new("bell-beam-up", 46, 16, None, False, True)
for x in (5, 38):
    p.rect("silver0", x, 0, 3, 16)
    p.rect("silver1", x + 1, 0, 1, 16)
p = new("pie-crag", 46, 40)  # outdoors: a tooth of rock with the ledge pegged into it
p = new("pie-crag-down", 46, 32, None, False, True)
e, f = wander(32, 61, hold=(3, 6), lo=-2, hi=2), wander(32, 62, hold=(3, 6), lo=-2, hi=2)
TOP = [3, 5, 6, 8, 9, 9, 10, 11, 13, 14, 14, 15, 15, 15, 16]
for y in range(72):
    q, yy = (PICS["pie-crag"], y) if y < 40 else (p, y - 40)
    a, b = (e[(y - 40) % 32], f[(y - 40) % 32]) if y > 13 else (0, 0)
    half = TOP[y] if y < 15 else 16
    q.rect("wool0", 23 - half + a - 1, yy, 2 * half + b - a + 2, 1)
    q.rect("silver0", 23 - half + a, yy, 2 * half + b - a, 1)
p = new("pie-nook", 46, 52)  # inside: a wall pillar with a small lit window
p.rect("wool0", 4, 8, 38, 44)
p.rect("wool1", 5, 9, 36, 43)
arch(p, 23, 14, 24, 32, "wool0")
arch(p, 23, 16, 20, 30, "gold0")
p = new("pie-nook-down", 46, 16, None, False, True)
p.rect("wool0", 4, 0, 38, 16)
p.rect("wool1", 5, 0, 36, 16)

if __name__ == "__main__":
    save({n: p.a for n, p in PICS.items()})

"""Paint shot `house-twelve` of the story film (note 151): "House twelve. It never went out."

Aldreth at the old doorsill in Highsill, in her mended post coat, the lit road lamp in her
hand, and the people of the city turned to her. Writes art-source/film/pictures/house-twelve.png (640x360,
the light full on the faces), house-twelve-dim.png (the same moment before the light has
grown), the strips house-twelve-flame/-speak/-blink/-child/-woman/-old.png and
house-twelve.json with their places. Refuses to overwrite them unless given --force;
`--draft PATH` paints the picture alone.

Every face is a relief lit by the lamp (war_tools.py), so the light falls on it as it would.
"""

import math
import sys

import evenglade_tools as T
import numpy as np
import war_tools as K
from evenglade_tools import EVERY, HOUSE, NAMES, OUT, H, W, XX, YY, borrow, clean, door, move, noise2, rgb, shape, smoothstep, toward
from PIL import Image
from war_tools import Close, Head, big_face

LAMP = (258, 176)  # the top of the ring in her hand
FLAME = (258, -262, 158)
REST = {"speak": "smile", "eyes": 1.0, "child": 0, "woman": 0, "old": 0}

# ---------------------------------------------------------------- the city and the house


def draw_city(s):
    """The street behind, asleep and dark: gables one over the other up the hill."""
    s.lay(EVERY, "void", 0, (0, 0, 1))
    sky = np.interp(YY + 5 * noise2(H, W, 8, 50, 11), [0, 60, 130], [0, 1, 2.4])
    tones = np.array([rgb(c) for c in "0b0e24 11142f 171b3c 1f2349".split()], float)
    s.fix[:] = tones[clean(np.clip(np.floor(sky), 0, 3).astype(int), EVERY, 2)]
    r = np.random.default_rng(12)
    for _ in range(34):
        x, y = int(r.integers(0, 330)), int(r.integers(0, 62))
        s.fix[y, x] = rgb(("5a5f8e", "8d90b8", "c9c8dc")[int(r.integers(3))])
    walls = ["23233f", "2a2946", "31304f"]
    for x, base, wide, tall, roof, tint in (
        (236, 128, 70, 44, 34, 0), (30, 126, 84, 40, 36, 0), (134, 132, 92, 50, 42, 0),
        (292, 178, 86, 70, 44, 1), (86, 196, 104, 76, 48, 1), (-4, 214, 96, 84, 44, 2), (206, 232, 96, 92, 50, 2),
    ):
        a, b, top = x - wide / 2, x + wide / 2, base - tall
        m = shape([(a, H), (a, top), (x, top - roof), (b, top), (b, H)], False)
        s.fix[m] = rgb(walls[tint])
        patch = noise2(H, W, 7, 15, 20 + int(x)) > 0.35
        s.fix[m & patch] = rgb(["292947", "302f4e", "383757"][tint])
        beam = rgb(["1a1931", "1d1b34", "211d37"][tint])
        for pts in ([(a + 2, top), (a + 2, H)], [(b - 2, top), (b - 2, H)], [(a, top + 2), (b, top + 2)], [(a, top + 34), (b, top + 34)], [(x - 14, top + 2), (x - 14, top + 34)], [(x + 16, top + 2), (x + 16, top + 34)], [(a + 4, top + 32), (x - 16, top + 4)]):
            for px, py in T.trace(pts):
                if 0 <= px < W - 1 and 0 <= py < H:
                    k = np.s_[py : py + 2, px : px + 2]
                    s.fix[k] = np.where(m[k][:, :, None], beam, s.fix[k])
        w = m & (np.abs(XX - x - 1) < 7) & (YY > top + 9) & (YY < top + 26)
        s.fix[w] = rgb("131328")
        if int(x) in (30, 134, 206):  # the flame has already gone from sill to sill
            s.fix[w] = rgb("c9803a")
            s.fix[w & (YY > top + 17)] = rgb("e6a24e")
            s.fix[w & (np.abs(XX - x - 4) < 3)] = rgb("a8602f")
        s.fix[w & ((np.abs(XX - x - 1) < 1) | (YY == round(top + 17)))] = beam
        for q in (-1, 1):  # the two slopes, in courses of shingles
            e = x + q * (wide / 2 + 5)
            sl = shape([(x - q, top - roof - 4), (e, top + 4), (e - q * 7, top + 7), (x - q, top - roof + 7)], False)
            c = rgb(["332743", "3d2c49", "45304c"][tint]) if q < 0 else rgb(["241d37", "2a213c", "2e2440"][tint])
            s.fix[sl] = c
            s.fix[sl & ((XX + YY * q) % 9 < 1.0)] = beam
    s.fix[(YY > 205) & (XX < 300) & (noise2(H, W, 12, 60, 14) > -2)] = rgb("1b1930")


def draw_house(s):
    """The oldest house, close to: cob, the stone foot, the post, and the open door."""
    s.z = 0
    door.mat[:] = 0
    wall = XX >= 306
    door.fill(wall & (YY < 236), door.COB, 2.4 + 0.6 * noise2(H, W, 22, 38, 31) + 0.4 * noise2(H, W, 7, 12, 32))
    for path in ([(420, 30), (412, 48), (421, 66), (414, 84), (424, 100)], [(414, 84), (402, 94)]):
        for x, y in T.trace(path):
            door.lvl[y, x] = 0
    low = wall & (YY >= 236)
    door.fill(low, door.STONE, np.zeros((H, W)))
    door.rubble(300, 660, [237, 38, 34, 42, 30], 33)
    borrow(s, wall, HOUSE)
    T.timber(s, [(300, -4), (322, -4), (323, H), (299, H)], 34, 8, 2, cast=(5, 4, 1.2))
    T.timber(s, [(320, 222), (444, 224), (444, 240), (320, 238)], 35, 6, 2, "x", cast=(2, 6, 1.1))
    s.lay((XX >= 478) & (XX < 640), "void", 1, (0, 0, 1))
    inside = clean((noise2(H, W, 30, 22, 39) + np.clip((YY - 60) / 160, -0.5, 0.6) > 0.35).astype(int), EVERY, 2) == 1
    s.fix[XX >= 478] = rgb("120d18")
    s.fix[(XX >= 478) & inside] = rgb("1a1119")
    T.timber(s, [(440, -4), (480, -4), (481, H), (438, H)], 36, 14, 2, cast=(-5, 4, 1.2))
    T.timber(s, [(618, -4), (644, -4), (644, H), (616, H)], 37, 14, 2)
    T.timber(s, [(420, -4), (644, -4), (644, 22), (420, 18)], 38, 18, 2, "x", cast=(0, 9, 1.4))
    # Old cuts in the post, where each generation was measured.
    for y, n in ((84, 9), (97, 7), (103, 10), (121, 8), (139, 9)):
        s.stroke([(443, y), (443 + n, y - 1)], -2)
        s.stroke([(443, y + 1), (443 + n, y)], 0.8)


# ---------------------------------------------------------------- the people of Highsill


def curls(s, f, name, places, r, tone=0.4):
    for i, (x, y) in enumerate(places):
        x, y = f([(x, y)])[0]
        s.part([(x - r, y), (x - r * 0.3, y - r), (x + r * 0.8, y - r * 0.7), (x + r, y + r * 0.3), (x + r * 0.2, y + r), (x - r * 0.7, y + r * 0.7)], name, tone - 0.45 * (i % 3), r, cast=(0, 1, 0.6))


def bust(s, f, cloth, skin, wide=1.0, turn=0.0, tone=0.0, slope=0.17, seed=1):
    """Neck, shoulders and chest under a head."""
    n = f.size
    x, y = f([(0.08, 1.0)])[0]
    q = -1 if f.flip else 1
    w = n * 0.98 * wide
    s.limb([(x + q * n * 0.02, y - n * 0.3, n * 0.25), (x + q * n * 0.05, y + n * 0.2, n * 0.29)], skin, -0.7)
    top = y - n * 0.02
    pts = [(x - w, top + n * (slope + 0.24)), (x - w * 0.72, top + n * slope), (x - n * 0.3, top), (x + n * 0.34, top), (x + w * 0.72, top + n * slope), (x + w, top + n * (slope + 0.24)), (x + w * 1.12, top + n * 1.3), (x + w * 1.08, H + 60), (x - w * 1.08, H + 60), (x - w * 1.12, top + n * 1.3)]
    folds = [([(x - w * 0.6, top + n * 0.3), (x - w * 0.42, top + n * 1.5)], n * 0.08, -n * 0.09), ([(x + w * 0.5, top + n * 0.3), (x + w * 0.62, top + n * 1.6)], n * 0.09, n * 0.1), ([(x + w * 0.1, top + n * 0.5), (x - w * 0.05, top + n * 1.7)], n * 0.08, -n * 0.08), ([(x - w * 0.8, top + n * 0.5), (x - w * 0.8, top + n * 1.4)], n * 0.06, n * 0.07)]
    m = s.part(pts, cloth, tone, n * 0.42, folds, cast=(5, 5, 1.2, 3), tex=0.6, seed=seed)
    for a in (-1, 1):  # where the arm lies against the side, and the seam over the shoulder
        arm = T.spline([(x + a * w * 0.6, top + n * 0.75), (x + a * w * 0.66, top + n * 1.3), (x + a * w * 0.62, top + n * 2.3)], 8)
        s.stroke(arm, -1.7, m)
        s.stroke([(u + a, v) for u, v in arm], -0.8, m)
        s.stroke([(u - a, v) for u, v in arm], 0.6, m)
        s.stroke(T.spline([(x + a * w * 0.7, top + n * slope), (x + a * w * 0.55, top + n * 0.42), (x + a * w * 0.6, top + n * 0.75)], 6), -0.8, m)
    g = x - q * n * 0.12
    s.stroke([(g, top + n * 0.3), (g - q * 2, top + n * 2.6)], -1.4, m)
    s.stroke([(g + 1, top + n * 0.3), (g + 1 - q * 2, top + n * 2.6)], 0.6, m)
    for i in range(4):
        b = top + n * (0.5 + 0.38 * i)
        for u, v, t in ((0, 0, 1.6), (1, 0, 0.8), (0, 1, 0.6), (1, 1, -0.6)):
            if 0 <= b + v < H - 1:
                T.dot(s, g + q * 4 + u, b + v, "wood", t, True)
    return m


def short_hair(s, f, name, tone=0.3, back=True, seed=3, rough=0.8):
    n = f.size
    if back:
        s.part(f([(-0.2, -0.03), (0.1, -0.07), (0.4, 0.06), (0.52, 0.34), (0.47, 0.62), (0.33, 0.72), (0.2, 0.5), (0.1, 0.1)]), name, tone - 0.6, n * 0.16, tex=rough, seed=seed)

    def front():
        m = s.part(f([(-0.36, 0.27), (-0.39, 0.12), (-0.24, -0.06), (0.06, -0.10), (0.36, 0.02), (0.5, 0.26), (0.47, 0.5), (0.4, 0.55), (0.35, 0.38), (0.25, 0.24), (0.02, 0.15), (-0.18, 0.17), (-0.28, 0.2)]), name, tone, n * 0.14, tex=rough, seed=seed + 1, cast=(0, 2, 0.6))
        r = np.random.default_rng(seed)
        crown = (0.16, -0.05)
        for i in range(9):  # tufts that fall from the crown over the brow, no two alike
            u = -0.36 + i * 0.075 + r.uniform(-0.02, 0.02)
            v = 0.17 + 0.9 * max(0, u - 0.05) ** 1.3 + r.uniform(0.0, 0.085)
            mid = ((u + crown[0]) / 2 - 0.05, 0.0 + 0.2 * max(0, u))
            line = f([crown, mid, (u, v - 0.06), (u - 0.03, v)])
            s.limb([(*q, w * n / 46) for q, w in zip(line, (1.6, 3.0, 2.3, 0.7))], name, tone + float(r.choice([-0.3, 0.1, 0.5])), rim=0.9, only=None)
        for i in range(8):
            u = -0.3 + i * 0.1
            s.stroke(T.spline(f([crown, ((u + crown[0]) / 2 - 0.03, 0.01 + 0.1 * max(0, u)), (u, 0.13 + 0.5 * max(0, u))]), 5), float(r.choice([-1.0, 0.8])), m)
        T.ear(s, f, SKIN[0], False, 0.31)

    return front


def long_hair(s, f, name, ends, tone=0.3, seed=88):
    """Hair from a parting: a mass, and over it locks that each end in their own place."""
    root = (-0.13, -0.03)
    n = f.size / 74
    top = s.part(f([(-0.40, 0.40), (-0.44, 0.2), (-0.36, 0.0), (-0.16, -0.10), (0.1, -0.13), (0.36, -0.04), (0.56, 0.16), (0.63, 0.42), (0.6, 0.8), (0.44, 0.8), (0.44, 0.6), (0.4, 0.45), (0.33, 0.30), (0.2, 0.19), (0.03, 0.10), (-0.12, 0.07), (-0.24, 0.13), (-0.33, 0.24), (-0.365, 0.38)]), name, tone - 0.1, 11 * n, cast=(1, 2, 0.8))
    for i, (u, v) in enumerate(ends):
        q = [root, (0.06 + i * 0.022, 0.035 - i * 0.017), (0.26 + i * 0.03, 0.19 - i * 0.02), (0.42 + i * 0.022, 0.52), (u, (v + 0.52) / 2), (u - 0.03, v)]
        s.limb([(*a, b * n) for a, b in zip(T.spline(f(q), 5)[::5], (1.6, 3.6, 4.4, 4.4, 4.2, 1.2))], name, tone + (0.0, 0.5, -0.2, 0.3)[i % 4], rim=1.3, cast=(0, 1, 0.4))
    for i, (u, v) in enumerate(((-0.3, 0.27), (-0.39, 0.42))):
        s.limb([(*a, b * n) for a, b in zip(f([root, (-0.24 - i * 0.03, 0.03), (u - 0.02, v - 0.12), (u, v)]), (1.6, 3.4, 3.0, 0.8))], name, tone + 0.3 - 0.4 * i, rim=1.2, cast=(0, 1, 0.4))
    K.strands(s, top, [f([root, (0.06 + d, 0.03 - d * 0.5), (0.3 + d, 0.2 - d * 0.6), (0.43 + d, 0.5), (0.45 + d, 0.8)]) for d in (0.0, 0.07, 0.14)], (-1.1, 0.8), seed)


SKIN = ["fair"]


def person(s, x, y, size, yaw, flip, skin, cloth, z, roll=0, face=None, **kw):
    s.z = z
    SKIN[0] = skin
    return Head(x, y, size, yaw, roll, flip, **(face or {}))


def back_row(s):
    """Those who could not get nearer: small, dark, only a brow or a cheek caught."""
    plain = (30, 0, 1.0, 1.0, 0.0)
    # The last five: turn, tilt, jaw, brow, years.
    for x, y, n, flip, skin, hair, cloth, seed, eyes, (yaw, roll, jaw, brow, age) in (
        (22, 150, 32, True, "tan", "dark", "umber", 1, 1.0, plain), (214, 134, 31, True, "fair", "ginger", "slate", 2, 1.0, (56, -9, 0.88, 0.7, 0.0)),
        (118, 118, 30, True, "deep", "crow", "wine", 3, 1.0, plain), (606, 86, 31, False, "pale", "silver", "slate", 4, 0.8, (42, -8, 0.92, 1.7, 1.0)),
        (538, 84, 30, False, "olive", "dark", "umber", 5, 1.0, (20, 10, 1.14, 1.7, 0.3)),
    ):
        f = person(s, x, y, n, yaw, flip, skin, cloth, -8 if x > 300 else 4, roll, {"jaw": jaw})
        if yaw > 50:  # nearly a profile: the edge of the face is brow, nose, lips and chin
            near = f.outline()[8:]
            edge = [(-0.16, 0.01), (-0.31, 0.12), (-0.36, 0.28), (-0.365, 0.38), (-0.335, 0.45), (-0.37, 0.53), (-0.415, 0.62), (-0.41, 0.66), (-0.335, 0.70), (-0.34, 0.76), (-0.325, 0.80), (-0.29, 0.86), (-0.29, 0.92), (-0.2, 0.985)]
            f.outline = lambda edge=edge, near=near: edge + near
            f.profile = True
        bust(s, f, cloth, skin, 1.0, seed=60 + seed)
        front = short_hair(s, f, hair, 0, seed=70 + seed)
        big_face(s, f, skin, eyes, -0.5, -0.4, "small" if seed % 2 else "calm", "umber", hair, brow, 0.0, age)
        front()


def father_and_child(s, k):
    """She sees best of all, from up there."""
    f = person(s, 62, 142, 46, 32, True, "brown", "teal", 26, 2, {"jaw": 1.08})
    bust(s, f, "teal", "brown", 1.12, seed=41)
    front = short_hair(s, f, "crow", 0.2, seed=42, rough=1.4)
    big_face(s, f, "brown", 1.0, -0.6, -0.4, "smile", "umber", "crow", 1.3, 0.012, 0.35, stubble=0.7)
    front()
    # The child: legs over his shoulders, one hand in his hair, the other out toward the lamp.
    s.z = 34
    s.part([(36, 88), (52, 76), (76, 75), (92, 86), (95, 112), (80, 126), (50, 126), (34, 112)], "gold", 0, 13, [([(56, 84), (54, 118)], 3, -3), ([(78, 84), (82, 116)], 3, 3)], cast=(3, 5, 1.2, 2))
    for a, b in ((38, 34), (92, 98)):
        s.limb([(a + (6 if a < 60 else -6), 118, 8), (a, 138, 8), (b, 172, 6.5)], "umber", 0.2, [([(a - 7, 136), (a + 7, 138)], 1.8, -2.4)], cast=(2, 3, 1.0))
    for x, q in ((34, 1), (98, -1)):  # small shoes, and his hands holding them safe
        s.limb([(x - q * 20, 214, 11), (x - q * 14, 188, 8), (x - q * 8, 164, 6)], "teal", 0.2, [([(x - q * 26, 194), (x - q * 4, 190)], 2, -3)], cast=(2, 4, 1.1))
        for i in range(4):
            s.limb([(x - q * 7, 152 + i * 4, 2.6), (x + q * 1, 150.5 + i * 4, 2.4), (x + q * 6, 152 + i * 4, 1.9)], "brown", 0.5 - 0.3 * (i % 2), rim=1.0, cast=(0, 1, 0.8))
        p = lambda pts, x=x, q=q: [(x - q * a, b, *r) for a, b, *r in pts]  # noqa: E731
        s.limb(p([(0, 170, 5.4), (1, 176, 5.0)]), "wool", 0.5, rim=1.2, cast=(1, 2, 0.8))
        shoe = s.part(p([(-7, 177), (4, 174), (8, 179), (15, 183), (18, 188), (15, 192), (2, 192), (-7, 189)]), "rust", 0.5, 5, cast=(1, 4, 1.3))
        s.stroke(p([(-7, 190), (3, 192), (16, 191)]), -2.2, shoe)
        s.stroke(p([(-5, 179), (4, 177), (8, 181)]), 0.9, shoe)
        s.ink(p([(3, 181), (7, 184)]), "linen", 0.3)
    c = Head(68, 58 - k, 39, 30, 5, True, jaw=0.9)
    s.limb([(63, 68, 6.5), (64, 82, 9)], "deep", -0.5)
    s.part(c([(-0.3, 0.0), (0.1, -0.12), (0.46, 0.02), (0.6, 0.36), (0.5, 0.66), (0.28, 0.72), (0.1, 0.4)]), "crow", -0.2, 7, tex=1.4, seed=43)
    big_face(s, c, "deep", 1.0, -0.7, 0.3, "glad" if k else "wonder", "umber", "crow", 0.8, 0.014)
    curls(s, c, "crow", [(-0.36, 0.2), (-0.32, 0.05), (-0.18, -0.05), (0.0, -0.1), (0.18, -0.09), (0.34, -0.02), (0.46, 0.12), (0.53, 0.3), (0.5, 0.48), (0.44, 0.62), (-0.2, 0.12), (-0.02, 0.06), (0.16, 0.08), (0.3, 0.18), (0.38, 0.34)], 5.2, 0.6)
    s.limb([(40, 94, 6.4), (32, 112, 5.6), (44, 121, 4.4)], "gold", 0.4, [([(26, 108), (38, 112)], 1.5, -2)], cast=(1, 3, 1.0))
    T.hand(s, 45, 122, "deep", 10, 0.85, 0.5, 0.6)
    dy = -5 * k
    s.limb([(90, 92, 6.6), (110, 98 + dy * 0.5, 5.6), (126, 90 + dy, 4.6)], "gold", 0.5, [([(106, 91), (109, 105)], 1.5, -2)], cast=(1, 4, 0.9))
    T.hand(s, 128, 89 + dy, "deep", -22, 0.9, 1.0, 0.8)


def young_man(s):
    f = person(s, 172, 146, 44, 24, True, "fair", "wine", 34, 8, {"jaw": 1.12, "wide": 0.95})
    bust(s, f, "wine", "fair", 1.05, seed=44)
    # He ran out with his coat open: a waistcoat, a shirt, two long lapels.
    s.part([(158, 172), (184, 172), (192, 230), (198, 362), (158, 362), (152, 230)], "moss", -0.4, 12, [([(172, 200), (174, 340)], 2, -3), ([(162, 220), (164, 340)], 3, 3)], smooth=False)
    for y in range(212, 350, 17):
        s.part([(173, y - 2), (177, y - 2), (177, y + 2), (173, y + 2)], "wood", 1.0, 2, cast=(1, 1, 0.8))
    s.part([(156, 166), (186, 166), (184, 182), (174, 200), (160, 184)], "linen", -0.5, 5, [([(172, 176), (174, 196)], 1.4, -2.6)], smooth=False)
    s.part([(158, 162), (146, 172), (140, 192), (150, 212), (156, 250), (156, 362), (147, 362), (146, 240), (140, 208), (130, 190), (138, 170)], "wine", 0.5, 5, cast=(3, 3, 1.1))
    s.part([(182, 162), (194, 172), (202, 194), (196, 214), (198, 250), (202, 362), (193, 362), (190, 250), (184, 214), (177, 200), (186, 184)], "wine", 0.7, 5, cast=(-3, 3, 1.1))
    front = short_hair(s, f, "blond", 0.2, seed=45)
    big_face(s, f, "fair", 1.0, -0.7, -0.4, "half", "slate", "ochre", 1.6, 0.008, 0.3)
    front()


def old_woman(s, k):
    """She was told of the road by her grandmother, and had stopped believing it."""
    f = person(s, 112, 232, 54, 30, True, "pale", "dusk", 78, 4)
    bust(s, f, "dusk", "pale", 1.02, seed=46)
    s.part(f([(-0.42, 0.98), (-0.05, 1.16), (0.4, 0.98), (0.66, 1.2), (0.2, 1.62), (-0.06, 1.78), (-0.34, 1.5), (-0.6, 1.2)]), "wool", 0.0, 9, [(f([(-0.3, 1.1), (-0.06, 1.6)]), 2, -3), (f([(0.4, 1.1), (0.06, 1.62)]), 2, 3)], cast=(0, 3, 1.0))
    s.part(f([(-0.4, 0.16), (-0.24, -0.08), (0.12, -0.12), (0.46, 0.04), (0.58, 0.4), (0.54, 0.84), (0.36, 1.1), (0.0, 1.12), (0.1, 0.6)]), "wine", -0.1, 10, cast=(3, 4, 1.1))
    big_face(s, f, "pale", 1.0 if k < 2 else 0.0, -0.6, -0.5, "calm", "slate", "silver", 0.9, 0.022, 1.0, 0.7, pinch=0.6)
    hair = s.part(f([(-0.33, 0.24), (-0.26, 0.1), (0.0, 0.08), (0.24, 0.16), (0.37, 0.36), (0.36, 0.5), (0.27, 0.34), (0.08, 0.2), (-0.12, 0.18)]), "silver", 0.3, 4)
    s.stroke(f([(-0.2, 0.15), (0.1, 0.15), (0.3, 0.32)]), -1.0, hair)
    scarf = s.part(f([(-0.41, 0.22), (-0.34, 0.02), (-0.1, -0.12), (0.2, -0.12), (0.5, 0.06), (0.6, 0.42), (0.52, 0.86), (0.3, 1.06), (0.12, 1.08), (0.3, 0.9), (0.42, 0.62), (0.4, 0.36), (0.26, 0.16), (0.0, 0.06), (-0.2, 0.08), (-0.32, 0.18)]), "wine", 0.5, 7, [(f([(0.0, -0.04), (0.36, 0.1), (0.5, 0.5)]), 1.6, -2.4), (f([(0.46, 0.4), (0.44, 0.8)]), 1.4, 2)], cast=(0, 2, 0.8))
    for i in range(9):  # a stitched border
        u = -0.3 + i * 0.075
        a, b = f([(u, 0.1 - 0.045 * math.sin((u + 0.35) * 4) + max(0, u - 0.05) * 0.5)])[0]
        T.dot(s, a, b, "straw", 1.0, True) if scarf[min(H - 1, round(b)), round(a)] else None
    # Her hand over her mouth: sleeve, wrist, and four thin fingers across the lips.
    dy = 1.5 * (k == 1)
    s.z = 92
    x, y = f.on([(0.02, 0.86)], 0.3)[0]
    y += dy
    s.limb([(74, 330, 15), (92, 306, 12.5), (108, y + 28, 9)], "dusk", 0.4, [([(82, 300), (104, 310)], 2.4, -3), ([(94, 288), (112, 296)], 2, 2.6)], cast=(3, 5, 1.2, 2))
    s.limb([(103, y + 24, 8.4), (115, y + 21, 8)], "linen", 0.6)
    s.limb([(111, y + 20, 5.4), (117, y + 9, 6.4)], "pale", 0.2)
    s.part([(108, y + 9), (111, y + 1), (119, y - 2), (127, y + 1), (127, y + 8), (120, y + 14), (112, y + 14)], "pale", 0.3, 5, cast=(1, 2, 1.0))
    for i in range(4):
        a = 1.7 * i
        s.limb([(125 - i * 2.0, y + 7 - i * 4.0, 2.2), (133 - i * 0.6 - a * 0.3, y + 3 - i * 3.6, 2.1), (138 - a, y + 1.5 - i * 3.3, 1.6)], "pale", 0.6 - 0.4 * (i % 2), rim=0.9, cast=(0, 1, 0.7))
    s.limb([(112, y + 4, 2.3), (114, y - 7, 1.9)], "pale", 0.4, rim=0.7)


def boy(s):
    """In front, chin up, his face full in the light."""
    f = person(s, 196, 298, 46, 34, True, "olive", "moss", 100, -12, {"jaw": 0.92})
    bust(s, f, "moss", "olive", 0.95, seed=47)
    s.part(f([(-0.34, 1.06), (0.0, 1.2), (0.36, 1.02), (0.46, 1.16), (0.04, 1.42), (-0.42, 1.2)]), "rust", 0.2, 4, cast=(0, 2, 0.8))
    front = short_hair(s, f, "chestnut", 0.2, seed=48, rough=1.6)
    big_face(s, f, "olive", 1.05, -0.8, -0.9, "wonder", "moss", "chestnut", 0.9, 0.02)
    front()


def door_people(s):
    """They have come out of the old house's own kitchen."""
    f = person(s, 522, 146, 45, 34, False, "brown", "ochre", 12, 3)
    bust(s, f, "ochre", "brown", 1.0, seed=49)
    # A shawl thrown on over the kitchen dress, one end over the other.
    a = s.part([(546, 170), (562, 180), (574, 204), (572, 240), (550, 256), (520, 246), (504, 230), (520, 208), (534, 190)], "rust", -0.3, 11, [([(556, 184), (544, 222), (516, 236)], 3, -4), ([(566, 200), (558, 240)], 3, 4)], cast=(3, 4, 1.2, 2))
    b = s.part([(502, 172), (516, 180), (528, 196), (546, 222), (556, 262), (546, 274), (520, 252), (490, 244), (474, 232), (478, 202), (488, 182)], "rust", 0.1, 11, [([(498, 180), (520, 214), (546, 262)], 3, -4), ([(488, 192), (504, 230), (530, 256)], 3, 4)], cast=(3, 4, 1.2, 2))
    for m in (a, b):
        low = T.rim_of(m) & ~move(m, -2, 0)
        for y, x in zip(*np.nonzero(low)):
            if x % 3 == 0:
                s.ink([(x, y), (x + 1, y + 6)], "straw", -0.9)
    s.part(f([(-0.16, -0.14), (0.3, -0.12), (0.62, 0.14), (0.62, 0.5), (0.4, 0.66), (0.2, 0.4)]), "crow", 0, 8, tex=1.5, seed=50)
    big_face(s, f, "brown", 1.0, -0.6, -0.1, "small", "umber", "crow", 0.9, 0.018, 0.2)
    wrap = s.part(f([(-0.36, 0.22), (-0.38, 0.06), (-0.2, -0.12), (0.12, -0.17), (0.44, -0.02), (0.54, 0.24), (0.42, 0.36), (0.2, 0.17), (-0.1, 0.13)]), "teal", 0.6, 5, [(f([(-0.3, 0.1), (0.1, 0.0), (0.46, 0.2)]), 1.4, -2.4), (f([(-0.2, -0.04), (0.14, -0.1), (0.44, 0.08)]), 1.2, 1.6)], cast=(0, 2, 0.8))
    s.stroke(f([(-0.34, 0.2), (-0.1, 0.12), (0.2, 0.16)]), 0.8, wrap)
    T.ear(s, f, "brown", False, 0.3)


def old_man(s, k):
    """He walked a stretch of it as a boy, before it was given up. Cap off."""
    f = person(s, 590, 184, 52, 32, False, "ruddy", "slate", 44, 4, {"jaw": 1.05})
    bust(s, f, "slate", "ruddy", 1.1, seed=51)
    # A herdsman's coat: fleece turned out at the collar, wooden toggles.
    for pts in ([(572, 196), (582, 214), (588, 246), (580, 268), (564, 262), (548, 242), (544, 222), (556, 206)], [(612, 194), (628, 206), (640, 226), (638, 248), (618, 264), (600, 268), (592, 246), (600, 214)]):
        s.part(pts, "wool", -0.1, 10, tex=1.8, seed=57, cast=(2, 4, 1.2, 2))
    s.part(f([(0.02, 0.2), (0.34, 0.08), (0.52, 0.3), (0.52, 0.62), (0.36, 0.8), (0.24, 0.5)]), "silver", -0.4, 6, tex=1.2, seed=52)
    big_face(s, f, "ruddy", 1.0 if k == 0 else 0.55, -0.6, -0.2, "smile" if k else "calm", "slate", "silver", 1.9, 0.01 + 0.006 * k, 1.0, 0.8, 1.15)
    up = 0.012 * k
    beard = [(-0.36, 0.7), (-0.29, 0.74), (-0.24, 0.9), (-0.12, 0.92), (0.0, 0.9), (0.08, 0.76), (0.22, 0.68), (0.34, 0.56), (0.42, 0.66), (0.36, 0.94), (0.16, 1.18), (-0.1, 1.28), (-0.28, 1.14), (-0.36, 0.92)]
    m = s.part(f(beard), "silver", 0.3, 8, [(f([(u, 0.84), (u * 0.7 - 0.05, 1.2)]), 1.5, 2.4 if i % 2 else -2.4) for i, u in enumerate((-0.28, -0.16, -0.02, 0.12, 0.25))], cast=(1, 3, 1.0))
    K.strands(s, m, [f([(u, 0.86 + 0.04 * (i % 3)), (u * 0.7 - 0.04, 1.1 + 0.03 * (i % 2))]) for i, u in enumerate(np.linspace(-0.3, 0.3, 9))], (-0.8, 0.7), 53)
    s.part(f([(-0.31, 0.77 - up), (-0.2, 0.71), (-0.12, 0.725), (-0.02, 0.70), (0.1, 0.76 - up), (0.06, 0.79), (-0.1, 0.765), (-0.24, 0.79)]), "silver", 0.9, 3, cast=(0, 1, 0.8))
    s.part(f([(0.1, 0.02), (0.3, 0.0), (0.5, 0.2), (0.52, 0.5), (0.42, 0.6), (0.37, 0.42), (0.27, 0.22)]), "silver", 0.2, 5, tex=1.0, seed=54)
    for q in ([(0.1, 0.02), (0.3, 0.1), (0.42, 0.34)], [(0.16, -0.0), (0.4, 0.12), (0.48, 0.44)], [(0.02, -0.0), (-0.16, 0.0), (-0.27, 0.1)], [(0.06, -0.01), (-0.06, 0.03), (-0.16, 0.12)]):
        s.limb([(*a, b) for a, b in zip(f(q), (2.0, 2.4, 0.8))], "silver", 0.6, rim=1.0)
    T.ear(s, f, "ruddy", False, 0.31)
    # The cap held to his chest.
    s.z = 60
    s.limb([(628, 262, 14), (616, 300, 12), (584, 300, 10)], "slate", 0.4, [([(604, 292), (628, 300)], 2.4, -3)], cast=(1, 5, 1.2, 2))
    s.part([(548, 288), (560, 276), (580, 274), (594, 284), (590, 300), (570, 308), (552, 304)], "leather", 0.4, 9, [([(556, 296), (584, 284)], 2, -3)], cast=(1, 4, 1.2))
    for i in range(4):
        s.limb([(585 - i, 285 + i * 5, 3), (573 - i, 283 + i * 5.2, 2.6)], "ruddy", 0.6 - 0.4 * (i % 2), rim=1.0, cast=(0, 1, 0.7))


def girl(s):
    f = person(s, 482, 238, 46, 33, False, "fair", "plum", 66, -5, {"jaw": 0.94})
    n = 46
    s.part(f([(-0.2, -0.06), (0.2, -0.1), (0.52, 0.1), (0.62, 0.5), (0.62, 1.1), (0.56, 1.7), (0.3, 1.8), (0.16, 1.2), (0.1, 0.5)]), "chestnut", -0.5, 9, [(f([(0.44, 0.4), (0.46, 1.5)]), 2, -3)], cast=(4, 4, 1.1, 2))
    bust(s, f, "plum", "fair", 0.98, seed=55)
    s.part(f([(-0.34, 1.14), (0.04, 1.3), (0.42, 1.1), (0.46, 1.22), (0.04, 1.44), (-0.4, 1.24)]), "linen", 0.1, 3, cast=(0, 2, 0.8))
    big_face(s, f, "fair", 1.0, -0.7, -0.5, "half", "moss", "chestnut", 0.8, 0.018)
    long_hair(s, f, "chestnut", [(0.44, 1.0), (0.4, 1.35), (0.5, 1.5), (0.58, 1.42), (0.62, 1.2)], 0.5, 56)


def near_backs(s):
    """Two who stand between us and her, only their edges lit."""
    s.z = 40
    a = s.part([(-40, 330), (-14, 306), (22, 304), (50, 318), (64, 346), (66, 390), (-40, 390)], "umber", -3.0, 26, [([(30, 312), (42, 356)], 4, -4)])
    b = s.part([(-24, 300), (-20, 262), (-2, 246), (18, 246), (34, 260), (39, 284), (32, 306), (14, 318), (-12, 318)], "umber", -2.8, 22, [([(8, 250), (24, 268), (28, 300)], 3, -4), ([(-6, 252), (8, 280), (10, 312)], 3, 3)])
    for m, way in ((a, 1), (b, 1)):
        rim = m & ~(move(m, 0, -way) & move(m, 1, 0))
        rim2 = m & ~rim & ~(move(m, 0, -2 * way) & move(m, 2, 0))
        s.tone[rim] += 4.2
        s.tone[rim2] += 2.4


# ---------------------------------------------------------------- Aldreth


def patch(s, pts, name, tone, coat, seed, check=None, thread="linen"):
    """Cloth sewn on cloth: it follows the fold under it, its edge raised, its stitches seen."""
    m = shape(pts, False) & coat
    lit = s.tone.copy()
    s.shadow(m, 1, 1, 0.5, 1)
    s.mat[m] = NAMES[name]
    s.tone[m] = tone + 0.35 * (noise2(H, W, 3, 4, seed)[m] > 0.3)
    if check:
        u, v = (XX * 0.96 + YY * 0.28), (YY * 0.96 - XX * 0.28)
        s.mat[m & ((u % 9 < 3) | (v % 9 < 3))] = NAMES[check]
    s.tone[m & ~move(m, 1, 0)] += 0.8
    s.tone[m & ~move(m, -1, 0)] -= 1.2
    del lit
    line = T.trace([*pts, pts[0]])
    cx, cy = np.mean(pts, 0)
    for i, (x, y) in enumerate(line):
        if i % 5 < 2:  # big even stitches, over the edge
            a = 1 if x < cx else -1
            b = 1 if y < cy else -1
            for k in (0, 1):
                T.dot(s, x + a * k, y + b * k, thread, 0.9 - 0.7 * k, True)


def aldreth(s, mouth="smile", eyes=1.0):
    s.z = 60
    who = 7
    s.who = who
    f = Head(338, 92, 74, 24, -3)
    # Hood lying on her back, then hair behind, then the coat.
    s.part([(284, 150), (300, 130), (330, 124), (372, 126), (398, 142), (410, 164), (380, 176), (300, 172)], "post", -0.9, 13, [([(300, 140), (296, 166)], 3, 4), ([(384, 140), (396, 164)], 3, 4)], cast=(7, 5, 1.3, 4))
    s.part(f([(-0.3, 0.0), (0.1, -0.1), (0.48, 0.06), (0.62, 0.42), (0.64, 0.84), (0.56, 1.06), (0.3, 1.04), (0.1, 0.8), (-0.2, 0.9), (-0.38, 0.8), (-0.4, 0.4)]), "chestnut", -0.9, 14, [(f([(0.46, 0.3), (0.5, 0.9)]), 2.4, -3)], cast=(6, 5, 1.2, 3))
    s.limb([(344, 112, 14), (347, 146, 17)], "fair", -0.5, [([(338, 124), (342, 146)], 3, -3.4), ([(356, 118), (346, 146)], 2.4, 2.6)])
    body = [(272, 172), (290, 158), (322, 149), (372, 149), (398, 158), (416, 174), (424, 206), (424, 250), (430, 300), (440, 372), (252, 372), (262, 300), (272, 250), (266, 206)]
    folds = [([(300, 170), (298, 238), (286, 300)], 6, -6), ([(394, 176), (398, 240), (408, 340)], 6, 6), ([(330, 262), (318, 366)], 6, 6), ([(352, 262), (356, 366)], 5, -5), ([(384, 262), (396, 366)], 6, -6), ([(292, 262), (280, 366)], 5, 5), ([(312, 236), (330, 250)], 3, -3), ([(388, 230), (366, 250)], 3, -3)]
    coat = s.part(body, "post", 0.0, 26, folds, tex=0.5, seed=80, cast=(9, 6, 1.4, 4))
    # The wrapped front edge, from the collar to the hem.
    s.stroke(T.spline([(338, 172), (330, 212), (326, 250), (318, 300), (312, 359)], 9), -1.8, coat)
    s.stroke(T.spline([(339, 172), (331, 212), (327, 250), (319, 300), (313, 359)], 9), 0.8, coat)
    patch(s, [(366, 188), (394, 184), (398, 212), (370, 216)], "dusk", 0.0, coat, 81)
    patch(s, [(276, 268), (304, 264), (306, 298), (274, 304)], "wine", 0.0, coat, 82, "straw")
    patch(s, [(372, 292), (410, 288), (418, 326), (378, 332)], "moss", 0.0, coat, 83)
    patch(s, [(352, 318), (378, 322), (376, 348), (350, 346)], "wool", -0.3, coat, 84, "dusk")
    # A long tear, closed again.
    tear = T.spline([(300, 316), (306, 330), (302, 346)], 8)
    s.stroke(tear, -2.0, coat)
    for x, y in tear[::4]:
        s.ink([(x - 3, y - 1), (x + 3, y + 1)], "linen", 0.6)
    # Belt with its brass, and buttons that do not match.
    belt = s.part([(268, 246), (326, 252), (424, 244), (426, 256), (326, 265), (268, 258)], "leather", -0.1, 5, smooth=False, cast=(0, 3, 1.1))
    s.stroke([(268, 256), (326, 263), (424, 254)], -0.7, belt)
    s.part([(331, 250), (335, 247), (357, 246), (361, 249), (361, 263), (357, 266), (335, 267), (331, 264)], "gold", 0.8, 2, smooth=False, cast=(1, 2, 1.0))
    s.part([(335, 251), (357, 250), (357, 262), (335, 263)], "leather", -0.6, 2, smooth=False)
    s.limb([(345, 257, 0.9), (362, 256, 1.1)], "pewter", 1.2)  # wide, with a short tongue: it must not read as a letter
    for x, y, name in ((346, 190, "gold"), (343, 210, "wood"), (341, 230, "pewter")):
        s.part([(x - 3.6, y), (x, y - 3.6), (x + 3.6, y), (x, y + 3.6)], name, 0.9, 3, cast=(1, 2, 1.0))
        T.dot(s, x, y, "dark", -1, True)
    # Collar turned up, the blue scarf of the post inside it.
    s.part([(320, 140), (334, 152), (352, 154), (372, 140), (380, 150), (368, 166), (346, 176), (326, 168), (314, 152)], "blue", 0.3, 7, [([(322, 148), (342, 164), (374, 150)], 2, -3), ([(326, 160), (346, 170), (364, 162)], 1.6, 2.4)], cast=(0, 4, 1.1))
    s.part([(338, 164), (350, 164), (354, 178), (350, 200), (340, 198), (336, 180)], "blue", 0.1, 5, [([(345, 168), (346, 196)], 1.6, -2.6)], cast=(2, 3, 1.0))
    for pts in ([(314, 136), (324, 146), (336, 172), (326, 182), (306, 170), (298, 154)], [(376, 134), (392, 144), (400, 160), (382, 178), (356, 184), (352, 174), (368, 158)]):
        m = s.part(pts, "post", 0.5, 7, cast=(1, 4, 1.2))
        edge = T.rim_of(m) & (XX % 4 < 2)
        s.mat[move(edge, -2, 0) & m] = NAMES["straw"]
    # Strap of the post bag, over the far shoulder and down to the bag at her side.
    strap = s.part([(382, 156), (394, 154), (338, 236), (300, 296), (292, 290), (330, 228)], "leather", 0.2, 4, smooth=False, cast=(1, 3, 1.0))
    s.stroke([(385, 158), (333, 233), (296, 292)], -0.9, strap)
    bag = s.part([(262, 296), (300, 288), (314, 296), (316, 340), (304, 356), (264, 358), (252, 346), (254, 304)], "leather", -0.1, 12, cast=(4, 4, 1.4, 2))
    s.part([(258, 296), (300, 287), (315, 295), (314, 318), (290, 328), (258, 322)], "leather", 0.5, 8, cast=(0, 3, 1.1))
    s.part([(284, 320), (294, 319), (295, 332), (285, 333)], "gold", 0.6, 2, smooth=False)
    s.stroke([(260, 318), (289, 324), (312, 315)], -0.9, bag)

    face(s, f, mouth, eyes * 0.78)

    # Her left hand on the strap.
    s.z = 78
    s.limb([(409, 184, 17), (420, 226, 15), (392, 232, 12), (378, 222, 10.5)], "post", 0.2, [([(406, 222), (430, 228)], 3, -4.4), ([(404, 210), (420, 236)], 2.4, 3.4), ([(398, 194), (424, 200)], 2.4, -2.6)], cast=(2, 7, 1.4, 2))
    sleeve = (XX > 396) & (YY > 200) & (s.mat == NAMES["post"]) & (s.pos[:, :, 2] == 78)
    patch(s, [(408, 208), (428, 212), (424, 234), (404, 230)], "check", 0.2, sleeve, 86)
    s.limb([(381, 213, 7.5), (377, 230, 7.5)], "linen", 0.1, cast=(-1, 2, 0.6))
    grip(s, 366, 218, -1)
    # Her right arm carries the lamp.
    s.z = 86
    s.limb([(284, 184, 17), (268, 220, 14.5), (258, 204, 11.5), (258, 197, 11)], "post", 0.3, [([(256, 216), (282, 224)], 3, -4.4), ([(270, 194), (290, 206)], 3, -3.6), ([(262, 226), (276, 208)], 2.4, 3)], cast=(3, 7, 1.4, 2))
    arm = (XX < 300) & (YY > 170) & (YY < 240) & (s.mat == NAMES["post"]) & (s.pos[:, :, 2] == 86)
    patch(s, [(266, 212), (282, 206), (286, 224), (270, 232)], "dusk", 0.1, arm, 87)
    # The forearm comes up from behind the ring: sleeve, cuff and wrist, into the fist that lamp_hand paints.
    s.limb([(287, 202, 13), (279, 189, 11.5), (273, 181, 10)], "post", 0.4, [([(268, 192), (288, 184)], 2.4, -3.4)], cast=(3, 5, 1.2, 2))
    s.limb([(272, 180, 8.4), (268, 175, 7.6)], "linen", 0.3, cast=(1, 2, 0.8))
    s.limb([(267, 174, 5.8), (262, 169, 6)], "fair", 0.2)


def grip(s, x, y, q):
    """A fist round a strap: back of the hand, four fingers, the thumb along them."""
    s.part([(x + 10, y - 7), (x + 2, y - 11), (x - 7, y - 9), (x - 9, y), (x - 6, y + 9), (x + 3, y + 10), (x + 11, y + 6)], "fair", 0.3, 7, cast=(1, 4, 1.2))
    for i in range(4):
        b = y - 7 + i * 5
        s.limb([(x + 1, b - 0.5, 2.8), (x - 6, b + 0.4, 2.8), (x - 9.5 + (i == 3) * 2, b + 1.6, 2.3)], "fair", 0.75 - 0.25 * (i % 2), rim=1.5, cast=(0, 1, 0.8))
    s.limb([(x + 6, y - 8, 3), (x - 1, y - 12, 2.6), (x - 6, y - 11.5, 2.1)], "fair", 0.9, rim=1.2, cast=(0, 2, 0.8))


def face(s, f, mouth, eyes):
    big_face(s, f, "fair", eyes, -0.45, -0.05, mouth, "moss", "chestnut", 1.0, 0.002, 1.3, 0.85, 0.98, pinch=0.6)
    # Hair to the jaw, cut by herself, parted anyhow and tucked behind the ear; some of it grey.
    root = (-0.13, -0.03)
    top = s.part(f([(-0.40, 0.42), (-0.45, 0.2), (-0.36, 0.0), (-0.16, -0.10), (0.1, -0.13), (0.36, -0.04), (0.56, 0.16), (0.64, 0.42), (0.66, 0.7), (0.62, 0.94), (0.5, 1.04), (0.44, 0.9), (0.46, 0.7), (0.42, 0.52), (0.375, 0.40), (0.33, 0.30), (0.2, 0.19), (0.03, 0.10), (-0.12, 0.07), (-0.24, 0.13), (-0.33, 0.24), (-0.365, 0.38)]), "chestnut", 0.2, 11, cast=(1, 3, 0.8))
    r = np.random.default_rng(88)
    ends = [(0.36, 0.37), (0.44, 0.52), (0.47, 0.72), (0.45, 0.93), (0.51, 1.02), (0.57, 0.98), (0.62, 0.9), (0.64, 0.7), (0.62, 0.48)]
    for i, (u, v) in enumerate(ends):  # locks, each with its own round and its own end
        q = [root, (0.06 + i * 0.022, 0.035 - i * 0.017), (0.26 + i * 0.03, 0.17 - i * 0.02 + 0.06 * (v > 0.6)), (u - 0.02, v - 0.2), (u - 0.015, v)]
        w = [1.6, 3.6, 4.4, 4.0, 1.2]
        s.limb([(*a, b) for a, b in zip(T.spline(f(q), 5)[::5], w)], "chestnut", (0.3, 0.75, 0.1, 0.6)[i % 4], rim=1.3, cast=(0, 1, 0.4))
    for i, (u, v) in enumerate(((-0.28, 0.25), (-0.37, 0.36), (-0.41, 0.46))):
        q = [root, (-0.22 - i * 0.03, 0.03 + 0.02 * (1 - i)), (u - 0.03, v - 0.12), (u, v)]
        s.limb([(*a, b) for a, b in zip(f(q), (1.6, 3.4, 3.0, 0.8))], "chestnut", (0.7, 0.2, 0.5)[i], rim=1.2, cast=(0, 1, 0.4))
    lines = [[root, (0.06 + d, 0.03 - d * 0.5), (0.3 + d, 0.2 - d * 0.6), (0.43 + d, 0.5), (0.46 + d, 0.86)] for d in (0.0, 0.05, 0.1, 0.15)]
    K.strands(s, top, [f(q) for q in lines], (-1.1, 0.8), 88)
    for q in ([(0.02, 0.05), (0.2, 0.13), (0.33, 0.29)], [(0.42, 0.44), (0.47, 0.62), (0.47, 0.8)], [(0.16, 0.0), (0.4, 0.18), (0.49, 0.38)], [(-0.2, 0.05), (-0.32, 0.17), (-0.37, 0.3)]):
        for x, y in T.trace(T.spline(f(q), 6)):
            T.dot(s, x, y, "silver", -0.3, True)
    T.ear(s, f, "fair", False, 0.345)
    # The gray has begun at the temple.
    for q, w in (([(0.1, 0.07), (0.27, 0.19), (0.385, 0.37), (0.43, 0.5)], (0.8, 1.7, 1.6, 0.7)), ([(0.41, 0.66), (0.45, 0.8), (0.46, 0.94)], (0.8, 1.5, 0.7))):
        s.limb([(*a, b) for a, b in zip(f(q), w)], "silver", -0.5, rim=1.2)
    for q, w, t in (
        ([(-0.1, -0.04), (0.06, 0.02), (0.24, 0.13), (0.36, 0.3), (0.42, 0.44)], (1.0, 2.0, 2.4, 2.0, 0.7), -0.2),
        ([(-0.1, -0.06), (0.12, -0.04), (0.34, 0.1), (0.46, 0.34), (0.5, 0.56)], (0.8, 1.4, 1.7, 1.5, 0.6), -0.8),
        ([(-0.15, -0.03), (-0.26, 0.05), (-0.34, 0.18), (-0.38, 0.33)], (0.9, 1.8, 1.8, 0.7), -0.3),
        ([(0.5, 0.6), (0.53, 0.76), (0.53, 0.95)], (0.7, 1.4, 0.6), -0.8),
    ):
        s.limb([(*a, b) for a, b in zip(f(q), w)], "silver", t, rim=1.2)
    # One loose lock over the brow.
    s.limb([(*p, r) for p, r in zip(f([(-0.12, 0.08), (-0.2, 0.2), (-0.27, 0.3), (-0.26, 0.37)]), (1.8, 1.7, 1.2, 0.7))], "chestnut", 0.8)


# ---------------------------------------------------------------- the road lamp, close to

IRON = [rgb(c) for c in ("0b0c16", "1a1c2b", "2b2f42", "454a60", "686e85", "8d91a3")]
FIRE = [rgb(c) for c in ("5a2a1c", "7a3d1e", "a85c26", "d5832f", "f2ab45", "ffcd68", "ffe797", "fff8d6")]
SWAY = [(0.0, 30, 0.0), (-1.0, 27, 0.6), (0.4, 33, -0.4), (1.0, 28, -0.6)]  # lean, height, curl


def draw_lamp(pic, kind=0, strength=1.0):
    """The lamp of the first shot at twice its size, with what only shows from near."""
    out = pic.copy()
    cx, top = LAMP
    lean_, tall, curl = SWAY[kind]
    x, y = XX - cx, YY - top

    def put(m, c):
        out[m] = c

    # Ring, a little flat at the top from hands.
    e = np.hypot(x / 12.0, (y - 11) / 11.0)
    ring = (e < 1) & (e > 0.78)
    put(ring, IRON[3])
    put(ring & (e > 0.93), IRON[1])
    put(ring & (e < 0.9) & (x < 2) & (y < 14), IRON[4])
    put((np.abs(x) < 4) & (y >= 19) & (y < 25), IRON[3])
    # Vent cap and its slots, warm inside.
    put((np.abs(x) <= 9) & (y >= 24) & (y < 30), IRON[2])
    put((x >= -9) & (x < -4) & (y >= 24) & (y < 30), IRON[3])
    put((np.abs(x) <= 9) & (y == 24), IRON[4])
    put((np.abs(x) <= 9) & (y == 30), IRON[0])
    put((np.abs(x) <= 6) & (y > 30) & (y < 36), IRON[1])
    for q in (-4, 0, 4):
        put((np.abs(x - q) < 1) & (y > 30) & (y < 35), FIRE[4])
        put((np.abs(x - q) < 1) & (y == 34), FIRE[2])
    # Hipped roof in three plates, seams, rivets, one old dent.
    half = 7 + (y - 36) * 0.98 + np.clip(y - 53, 0, 9) * 0.7
    roof = (y >= 36) & (y < 58) & (np.abs(x) <= half)
    u = x / np.maximum(half, 1)
    wear = noise2(H, W, 3, 5, 91)
    put(roof, IRON[2])
    put(roof & (u < -0.38), IRON[3])
    put(roof & (u < -0.38) & (wear > 0.35), IRON[4])
    put(roof & (u > 0.42), IRON[1])
    put(roof & (u >= -0.38) & (u <= 0.42) & (wear < -0.45), IRON[1])
    put(roof & (np.abs(u + 0.38) < 1.0 / half), IRON[5])
    put(roof & (np.abs(u - 0.42) < 1.0 / half), IRON[0])
    put(roof & (x <= -half + 1.2), IRON[4])
    put(roof & (y == 36), IRON[4])
    for a, b in ((-15, 54), (-5, 54), (6, 54), (17, 54), (-7, 41), (4, 41)):
        put((np.abs(x - a) < 1) & (y == b), IRON[5])
        put((np.abs(x - a) < 1) & (y == b + 1), IRON[0])
    put((np.abs(x - 2) + np.abs(y - 48) * 1.6 < 3.4), IRON[1])
    put((np.abs(x) <= 27) & (y >= 58) & (y < 61), IRON[2])
    put((np.abs(x) <= 27) & (y == 58), IRON[4])
    put((np.abs(x) <= 25) & (y >= 61) & (y < 63), FIRE[1])
    put((np.abs(x) <= 15) & (y >= 61) & (y < 63), FIRE[3])
    # Horn panes, scraped thin and cloudy, the light grained by them.
    pane = (np.abs(x) <= 23) & (y >= 63) & (y < 112)
    ex = np.hypot((x - lean_) / 1.05, (y - 90) / 1.5)
    grain = noise2(H, W, 17, 3.4, 92) * 0.55 + 0.3 * noise2(H, W, 6, 2.2, 93)
    v = 6.7 - ex * 0.19 - 0.9 * (np.abs(x) > 16) + grain
    idx = clean(np.clip(np.floor(v), 1, 6).astype(int), pane, 2)
    out[pane] = np.array(FIRE)[idx][pane]
    # The flame on its wick: a hot heart, a pale leaf, a soft skin.
    t = np.clip((105 - y) / tall, 0, 1)
    wide = 7.0 * np.sin(np.pi * np.clip(0.2 + 0.8 * t, 0, 1) ** 0.8) ** 0.95 * (1 - 0.25 * t) + 0.4
    mid = lean_ * 5 * t * t + curl * np.sin(t * 6)
    q = np.abs(x - mid) / wide
    on = (y <= 105) & (y > 105 - tall)
    put(on & (q < 1.45), FIRE[5])
    put(on & (q < 1.0), FIRE[6])
    put(on & (q < 0.6) & (t < 0.8), FIRE[7])
    put(on & (q < 0.42) & (t < 0.16), FIRE[4])
    put((np.abs(x) < 1) & (y >= 102) & (y < 108), rgb("5a2b1e"))
    # Oil cup.
    cup = (y >= 107) & (y < 112) & (np.abs(x) <= 6 + (y - 107) * 0.6)
    put(cup, FIRE[1])
    put(cup & (y == 107), FIRE[3])
    put(cup & (x < -4), FIRE[2])
    # The cage: posts, a hoop, rivets.
    for a, c in ((-16, FIRE[1]), (16, FIRE[0])):
        put((np.abs(x - a) < 1) & (y >= 63) & (y < 112), c)
    put((np.abs(x) <= 24) & (np.abs(y - 80) < 1), FIRE[0])
    put((x >= -26) & (x < -22) & (y >= 61) & (y < 113), IRON[3])
    put((x == -26) & (y >= 61) & (y < 113), IRON[4])
    put((x == -23) & (y >= 61) & (y < 113), FIRE[2])
    put((x > 22) & (x <= 26) & (y >= 61) & (y < 113), IRON[1])
    put((x == 23) & (y >= 61) & (y < 113), FIRE[2])
    for a in (-25, 24):
        for b in (66, 80, 107):
            put((np.abs(x - a) < 1) & (np.abs(y - b) < 1), IRON[5])
    # Foot: a rolled rim, a plate, stub feet.
    put((np.abs(x) <= 27) & (y >= 112) & (y < 114), FIRE[3])
    put((np.abs(x) <= 16) & (y == 112), FIRE[5])
    put((np.abs(x) <= 29) & (y >= 114) & (y < 118), IRON[2])
    put((x >= -29) & (x < -8) & (y == 114), IRON[4])
    put((x >= -8) & (x <= 29) & (y == 114), IRON[3])
    put((x > 14) & (x <= 29) & (y >= 115) & (y < 118), IRON[1])
    put((np.abs(x) <= 29) & (y == 118), IRON[1])
    put((np.abs(x) <= 27) & (y > 118) & (y < 122), IRON[0])
    for a in (-20, 0, 20):
        put((np.abs(x - a) < 5) & (y > 119) & (y < 124), IRON[1])
    return out


def lamp_hand(s):
    """Fingers closed over the ring; the lamp hangs from them."""
    s.z = 118
    x, y = LAMP
    s.part([(x - 10, y - 3), (x - 9, y - 13), (x - 1, y - 18), (x + 9, y - 15), (x + 12, y - 5), (x + 9, y + 4), (x - 5, y + 5)], "fair", 0.2, 7)
    for i in range(4):
        a = x - 8.5 + i * 5.4
        s.limb([(a + 0.6, y - 9, 2.9), (a, y - 2, 2.9), (a + 0.2, y + 3.4, 2.4)], "fair", 0.6 - 0.3 * (i % 2), rim=1.6, cast=(1, 0, 0.8))
    s.limb([(x + 11, y - 9, 3.2), (x + 8, y - 1, 2.8), (x + 3, y + 3, 2.3)], "fair", 0.8, rim=1.2, cast=(0, 2, 0.8))


# ---------------------------------------------------------------- light


def shade(s, k=1.0):
    """k is how far the light has grown: 0 only near the lamp, 1 on every face."""
    n, p = s.nrm, s.pos
    lamp = (1.0 + 1.2 * k) * toward(p, FLAME, 74 + 70 * k, 0.28, n)
    # What the pale coats and faces near the lamp give back, from before and a little above it.
    back = (0.10 + 0.62 * k) * toward(p, (FLAME[0], -170, 250), 130 + 40 * k, 0.35, n)
    glow = (lamp + back) * (1 - 0.72 * s.sunless)
    glow = glow / (1 + 0.16 * glow)
    moon = np.clip(-0.45 * n[:, :, 0] + 0.6 * n[:, :, 1] + 0.45 * n[:, :, 2], 0, 1)
    room = 0.07 + 0.085 * moon
    total = (glow + room) * (1 - 0.22 * s.dull)
    skin = np.isin(s.mat, [NAMES[q] for q in T.SKINS])
    flat = (s.own == 0) & (np.isin(s.mat, [NAMES["cob"], NAMES["stone"]]))
    total = total * (1 + 0.3 * flat * noise2(H, W, 9, 17, 95))
    dark = np.isin(s.mat, [NAMES["deep"], NAMES["brown"]])
    level = 0.25 * skin + 0.55 * dark + 6.2 * np.power(np.maximum(total, 0), 0.6) - 0.25 + s.tone
    level = np.where(~skin & (level > 5), 5 + (level - 5) * 0.6, level)
    # On skin the last steps come slowly, so that no face burns out.
    level = np.where(skin & (level > 5.6), 5.6 + (level - 5.6) * 0.62, level)
    hue = glow / (total + 0.02) * 4.6 + 0.05
    idx = clean(np.clip(np.floor(level), 0, 8).astype(int), EVERY, 2)
    hue = clean(np.clip(np.floor(hue), 0, 4).astype(int), EVERY, 2)
    out = np.array(T.RAMPS)[s.mat, hue, idx]
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def scene(pose=None):
    p = {**REST, **(pose or {})}
    s = Close(0)
    T.LEAN[0] = None
    draw_city(s)
    draw_house(s)
    back_row(s)
    door_people(s)
    father_and_child(s, p["child"])
    young_man(s)
    old_man(s, p["old"])
    girl(s)
    aldreth(s, p["speak"], p["eyes"])
    old_woman(s, p["woman"])
    boy(s)
    near_backs(s)
    return s


def picture(s, k=1.0, flame=0, hand=None):
    """Light the scene, hang the lamp in it, then close her fingers over the ring."""
    pic = draw_lamp(shade(s, k), flame)
    h = hand or held(s)
    m = h.own == 99
    pic[m] = shade(h, k)[m]
    return pic


def held(s):
    h = Close(0)
    h.who = 99
    lamp_hand(h)
    return h


def main():
    draft = "--draft" in sys.argv
    names = [f"house-twelve{q}" for q in (".png", "-dim.png", "-flame.png", "-speak.png", "-blink.png", "-child.png", "-woman.png", "-old.png", ".json")]
    if not draft and any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    if draft:
        k = float(sys.argv[sys.argv.index("--light") + 1]) if "--light" in sys.argv else 1.0
        Image.fromarray(picture(scene(), k)).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    s = scene()
    lit, dim = picture(s, 1.0), picture(s, 0.0)
    Image.fromarray(lit).save(OUT / "house-twelve.png")
    Image.fromarray(dim).save(OUT / "house-twelve-dim.png")
    # The lamp keeps its own light, so its four cells serve both pictures.
    flames = [draw_lamp(lit, i) for i in range(4)]
    assert (flames[0][200:290, 230:288] == lit[200:290, 230:288]).all()
    x, y, busy, row = K.cells(flames)
    info = {
        "picture": "house-twelve.png", "dim": "house-twelve-dim.png", "size": [W, H],
        "note": "house-twelve.png is the full light, -dim.png the start. Strips have two rows: 0 for the full light, 1 for the dim picture. Build both pictures with their own row, then fade dim into full as one: out = dim * (1 - a) + full * a. Column 0 is the picture at rest.",
        "layers": ["child", "old", "woman", "speak", "blink", "flame"],
        "flame": {"file": "house-twelve-flame.png", "cell": T.sheet([row], OUT / "house-twelve-flame.png"), "at": [x, y], "frames": 4, "fps": 8, "order": [0, 1, 0, 2, 0, 3, 2, 1], "note": "one row, the same over both pictures"},
    }
    plans = (
        ("speak", [{"speak": m} for m in ("half", "small", "open", "round")], 10, "Columns: 0 smile (rest), 1 lips part, 2 small, 3 open, 4 round. House 1 4 3, twelve 2 3 1, 0; It 2, never 3 1, went 4, out 3 2, 0."),
        ("blink", [{"eyes": 0.5}, {"eyes": 0.0}], 12, "0, then 1 2 2 1 0 for one blink; twice in the shot, not while a word opens her mouth wide."),
        ("child", [{"child": 1}], 0, "0 until she has spoken, then 1 and stay: the child laughs and reaches."),
        ("woman", [{"woman": 1}, {"woman": 2}], 6, "0, once 1 for half a second (her hand presses), then 2 (eyes shut) for a third of a second, then 1, 0."),
        ("old", [{"old": 1}], 0, "0, then 1 at about 4 s and stay: he smiles."),
    )
    taken = busy.copy()
    for name, poses, fps, note in plans:
        looks = [scene(q) for q in poses]
        rows, px = [], None
        for k, rest in ((1.0, lit), (0.0, dim)):
            pics = [rest] + [picture(q, k) for q in looks]
            d = np.any([(p != rest).any(2) for p in pics], 0)
            px = d if px is None else px | d
            rows.append(pics)
        px &= ~busy
        assert not (px & taken).any() or name == "blink", f"{name} meets another strip"
        taken |= px
        ys, xs = np.nonzero(px)
        box = np.s_[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
        out = [[(np.dstack([p, np.full((H, W), 255, np.uint8)]) * px[:, :, None])[box].astype(np.uint8) for p in r] for r in rows]
        file = f"house-twelve-{name}.png"
        info[name] = {"file": file, "cell": T.sheet(out, OUT / file), "at": [int(xs.min()), int(ys.min())], "frames": len(poses) + 1, "rows": ["full", "dim"], "fps": fps, "note": note}
        print(name, info[name]["cell"], info[name]["at"], flush=True)
    K.save_json("house-twelve.json", info)


if __name__ == "__main__":
    main()

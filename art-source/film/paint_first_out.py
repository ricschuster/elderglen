"""Paint the second half of shot `first-out` (note 151): "The oil was full. The wick was sound."

Ferrow, who has kept these lamps for eleven winters, kneels at the doorsill and holds the
first lamp up to the last of the night. Writes art-source/film/pictures/first-out-hands.png (640x360), the
strips first-out-hands-tilt/-face/-smoke.png and first-out-hands.json with their places.
Refuses to overwrite them unless given --force; `--draft PATH [tilt face smoke]` paints one
picture alone.

Cold light only: a paler edge of sky, low on the left. The lamp is the lamp of the first shot
at a little over twice its size. It is drawn in its own measure and then leaned, so its oil
can stay level while it moves.
"""

import copy
import math
import sys

import evenglade_tools as T
import numpy as np
import war_tools as K
from evenglade_tools import EVERY, NAMES, OUT, H, W, XX, YY, clean, move, noise2, rgb, shape
from PIL import Image
from war_tools import Close, Head, big_face

FOOT = (246, 214)  # the middle of the lamp's foot, where it rests in his hands
TILTS = (6.5, 4.0, 1.5)  # degrees the lamp leans toward him
FACES = ({"eyes": 0.8, "gaze": -0.8, "look": 1.75}, {"eyes": 0.0, "lift": -0.004}, {"eyes": 1.15, "gaze": -1.05, "look": -0.5, "lift": 0.02, "pinch": 1.5})
ART = "first-out-hands"
CORNER = 322  # where the house ends and the open land begins

T.material("felt", T.cloth_ramp("4f5f78"), 0.28)
T.material("beard", T.cloth_ramp("d2d0cc"), 0.28)


def cold_ramps():
    """Nine steps for each material as the hour before dawn shows it; no step is warm."""
    lum_of = np.array([0.3, 0.59, 0.11])
    skins = {NAMES[k] for k in (*T.SKINS, "lipred")}
    out = []
    for i, r in enumerate(T.RAMPS):
        own = r[2]
        lum = own @ lum_of
        blue = np.stack([lum * 0.62 + 6, lum * 0.76 + 9, lum * 0.98 + 24], 1)
        c = own * np.array([0.56, 0.7, 0.92]) * 0.5 + blue * 0.5
        if i in skins:  # flesh keeps a little of its red, or he would be a dead man
            c = c * 0.6 + own * np.array([0.72, 0.69, 0.8]) * 0.4 + np.array([0, 0, 6])
        if i in (NAMES["beard"], NAMES["white"], NAMES["pewter"]):  # grey, not blue
            c = c * 0.5 + (c @ lum_of)[:, None] * np.array([0.5, 0.515, 0.55])
        out.append(np.clip(c, 0, 232))
    return np.array(out)


# ---------------------------------------------------------------- the land, still asleep

SKY = [rgb(c) for c in "0c0f27 11153a 171d47 1d2754 283665 394b7a 536893 768bac 9babc0".split()]


def sky_level(x, y):
    v = np.interp(y, [0, 60, 110, 150, 176, 192, 204], [0.3, 1.3, 2.7, 4.3, 6.1, 7.5, 8.4])
    return v - 1.7 * np.clip(np.abs(x - 214) / 230, 0, 1.4) ** 1.5


def draw_land(s):
    v = sky_level(XX, YY) + 0.75 * noise2(H, W, 9, 70, 21) + 0.35 * noise2(H, W, 4, 26, 22)
    idx = clean(np.clip(np.floor(v), 0, 8).astype(int), EVERY, 3)
    s.fix[:] = np.array(SKY, float)[idx]
    r = np.random.default_rng(23)
    for _ in range(46):  # the last stars, fewer and fainter toward the pale edge
        x, y = int(r.integers(0, 318)), int(r.integers(0, 120) * r.uniform(0.4, 1))
        s.fix[y, x] = np.array(rgb("aab4d6" if r.random() < 0.3 else "5c6798"))
    # Two lines of fells, then the low land in long folds, each fold a little nearer and darker.
    far = 190 - 19 * np.exp(-(((XX - 72) / 34) ** 2)) - 12 * np.exp(-(((XX - 118) / 26) ** 2)) - 9 * np.exp(-(((XX - 292) / 60) ** 2)) + 3.2 * K.noise2(1, W, 1, 11, 24)[0] + 1.2 * K.noise2(1, W, 1, 4, 25)[0]
    near = 199 - 9 * np.exp(-(((XX - 8) / 60) ** 2)) - 6 * np.exp(-(((XX - 190) / 50) ** 2)) + 1.6 * K.noise2(1, W, 1, 14, 26)[0]
    s.fix[YY >= far] = rgb("3b4776")
    lit = (YY >= far) & (noise2(H, W, 7, 9, 27) + (XX - 70) / 60 * 0.4 > 0.35) & (YY < far + 13)
    s.fix[lit] = rgb("323c69")
    s.fix[YY >= near] = rgb("283059")
    folds = [(207, 2.5, 60, "222b4e"), (214, 3, 74, "1d2745"), (223, 4, 90, "1a243e"), (236, 5, 84, "172037"), (254, 6, 110, "131b2f"), (282, 8, 120, "101829")]
    for i, (y, amp, wide, c) in enumerate(folds):
        edge = y + amp * K.noise2(1, W, 1, wide, 30 + i)[0] + 0.8 * K.noise2(1, W, 1, 5, 40 + i)[0]
        m = YY >= edge
        s.fix[m] = rgb(c)
        up = np.array(rgb(c)) + (9, 11, 14)
        g = noise2(H, W, 2.2 + i * 0.5, 16 + 5 * i, 50 + i)
        s.fix[m & (YY < edge + 2 + i) & (g > -0.1)] = up
        s.fix[m & (g > 0.62)] = np.array(rgb(c)) + (5, 6, 8)
        s.fix[m & (g < -0.62)] = np.array(rgb(c)) - (4, 5, 6)
        # Hedges and small woods lie in the folds.
        for _ in range(4 + i):
            x, n = r.uniform(0, 320), r.uniform(9, 26) * (0.7 + 0.22 * i)
            top = np.interp(x, np.arange(W), edge[0] if edge.ndim == 2 else edge) + r.uniform(2, 9 + 2 * i)
            h = (1.6 + 0.8 * i) * (1 + 0.5 * noise2(1, W, 1, 3 + i, 70 + i)[0]) * np.sqrt(np.clip(1 - ((XX - x) / n) ** 2, 0, 1))
            wood = (np.abs(YY - top) < h) & (YY <= top + 1) & m
            s.fix[wood] = np.array(rgb(c)) - (6, 6, 9)
            s.fix[wood & ~move(wood, 1, 0)] = np.array(rgb(c)) + (4, 7, 9)
    # The road goes down from the door and away; it is only a little paler than the grass.
    road = [(60, 360, 21), (98, 316, 13), (146, 284, 8), (150, 262, 5), (108, 246, 3.2), (92, 236, 2.2), (120, 226, 1.5), (152, 219, 1.1), (140, 212, 0.8)]
    line = T.spline(road, 10)
    ragged = 0.55 * noise2(H, W, 2.5, 5, 28) + 0.45 * noise2(H, W, 1.4, 2.4, 128)
    depth, across = np.full((H, W), -9.0), np.zeros((H, W))
    for (ax, ay, ar), (bx, by, br) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        k = np.clip(((XX - ax) * dx + (YY - ay) * dy * 4.8) / (dx * dx + dy * dy * 4.8 + 1e-6), 0, 1)
        rad = ar + (br - ar) * k
        off = XX - ax - dx * k
        q = 1 - np.hypot(off, (YY - ay - dy * k) * 2.2) / (rad * (1 + 0.24 * ragged * (rad > 2)))
        across = np.where(q > depth, off / rad, across)
        depth = np.maximum(depth, q)
    m = (depth > 0) & (XX < CORNER)
    close = np.clip((YY - 212) / 140, 0, 1)[:, :, None]
    earth = np.array([44, 52, 84]) * (1 - close) + np.array([27, 33, 54]) * close
    s.fix[m] = earth[m]
    g = noise2(H, W, 2, 11, 29)
    wide = m & (YY > 252)
    ruts = wide & (np.abs(np.abs(across + 0.06 * g) - 0.42) < 0.13)
    s.fix[ruts] -= (4, 5, 8)
    s.fix[wide & ~ruts & (g > 0.3)] += (6, 7, 10)
    tufts = noise2(H, W, 4, 5, 129)
    s.fix[wide & (np.abs(across + 0.1 * tufts) < 0.16) & (tufts > 0.25)] = np.array([21, 29, 46.0])  # a little grass between the ruts
    # Grass stands along the road and over the near hill, thicker and taller toward us.
    for _ in range(330):
        y = int(262 + 100 * r.random() ** 0.8)
        x = int(r.integers(0, CORNER - 6))
        if depth[min(H - 1, y), x] > 0.16:
            continue
        tall = 2 + (y - 255) / 24
        tone = np.array([17, 26, 41]) + float(r.choice([0, 5, 9, 14])) * np.array([0.8, 1.0, 1.15])
        for b in range(int(r.integers(2, 5))):
            lean_, n = r.uniform(-0.5, 0.5), int(tall * r.uniform(0.6, 1.15)) + 1
            for k in range(n):
                u, w = round(x + b * 1.6 + lean_ * k * k / n), y - k
                if 0 <= u < CORNER - 2 and 0 <= w < H:
                    s.fix[w, u] = tone + (5, 7, 9) if k == n - 1 else tone
    # Three of the others still burn, each alone at its own place in the land.
    for x, y, n in ((38, 229, 2), (171, 217, 1), (112, 251, 3)):
        lamp_far(s, x, y, n)


def lamp_far(s, x, y, n):
    """A far lamp by a far door: a point, its small house, and hardly any glow."""
    w, h = 3 + 3 * n, 1 + 2 * n
    house = (XX >= x - w) & (XX < x) & (YY > y - h) & (YY <= y + n // 2)
    roof = (YY <= y - h) & (YY > y - 2 * h - 1) & (np.abs(XX - x + w / 2 + 0.5) < w / 2 + 1.5 - (y - h - YY) * 0.8)
    s.fix[house] = rgb("1b2138")
    s.fix[roof] = rgb("141a2e")
    for q, c in ((2.4 * n, (12, 7, 0)), (1.45 * n, (26, 15, 0))):
        k = np.hypot(XX - x, (YY - y) * 1.3) < q
        s.fix[k] = np.clip(s.fix[k] + c, 0, 255)
    s.fix[y, x] = rgb("ffd98a")
    if n > 1:
        s.fix[y - 1, x] = rgb("f2ab45")
    if n > 2:
        s.fix[y, x + 1] = rgb("f2ab45")
        s.fix[y - 1, x + 1] = rgb("d5832f")
        s.fix[y + 1, x : x + 2] = rgb("a85c26")


# ---------------------------------------------------------------- the house


def draw_house(s):
    s.z = 0
    wall = (XX >= CORNER + 1.5 * noise2(H, W, 9, 9, 60)) & (YY >= 58)
    s.lay(wall, "earth", -1.7 + 0.4 * noise2(H, W, 3, 4, 61), (0, 0, 1))
    r = np.random.default_rng(64)
    y = 58
    for row, high in enumerate((36, 31, 40, 34, 43, 38, 46, 40)):
        x = CORNER - 3 + (row % 2) * 2
        while x < 540:
            w = int(r.integers(34, 66)) if x > CORNER + 4 else int((58, 40)[row % 2])
            a, b, c, d = x + 1.5, y + 1.5, x + w - 1.5, y + high - 1.5
            j = lambda n=2.4: float(r.uniform(-n, n))  # noqa: E731
            pts = [(a + 4 + j(), b + j(1)), ((a + c) / 2 + j(5), b - 0.5 + j(1.5)), (c - 5 + j(), b + 1 + j(1)), (c - 0.5, b + 7 + j()), (c - 0.5 + j(0.5), d - 8 + j()), (c - 6 + j(), d), ((a + c) / 2 + j(5), d + j(1)), (a + 5 + j(), d), (a, d - 7 + j()), (a + j(0.5), b + 7 + j())]
            tone = float(r.choice([-0.55, -0.2, 0.1, 0.45]))
            m = s.part(pts, "stone", tone, 7, tex=1.3, seed=int(r.integers(1, 60)), flat=0.55, rim=1.3, cast=(1, 2, 0.7, 1))
            pit = noise2(H, W, 2.2, 4, int(r.integers(1, 60)))
            s.tone[m] += (0.45 * (pit > 0.5) - 0.6 * (pit < -0.55))[m]
            if r.random() < 0.3:  # an old crack
                q = [(a + w * 0.4 + j(8), b + 3), (a + w * 0.45 + j(6), b + high * 0.4), (a + w * 0.5 + j(8), b + high * 0.62)]
                s.stroke(q, -1.3, m)
            x += w
        y += high
    # Lime daub over the stones, and the long sill timber between.
    cob = (XX >= CORNER + 6) & (YY < 40)
    g = noise2(H, W, 10, 26, 62)
    s.lay(cob, "cob", -0.5 + 0.5 * (g > 0.25) - 0.5 * (g < -0.35), (0, 0, 1))
    s.stroke([(420, 0), (426, 9), (422, 17), (428, 27), (425, 38)], -1.4)
    timber(s, CORNER - 4, 38, 640, 60, 63, "x")
    timber(s, CORNER + 1, 0, CORNER + 25, 39, 65, "y")
    # The doorpost, and the dark of the open door beyond it.
    s.lay((XX > 562), "void", -1, (0, 0, 1))
    timber(s, 524, 0, 566, 360, 66, "y", cast=(8, 3, 1.4, 4))
    s.dull[(XX > 562) & (XX < 566)] = 2
    door = (XX >= 621)
    s.lay(door, "wood", -1.9 + 0.35 * (noise2(H, W, 40, 2.5, 67) > 0.3), (0, 0, 1))
    s.tone[door & (XX == 621)] += 1.0


def timber(s, x0, y0, x1, y1, seed, along, cast=(1, 4, 1.2, 2)):
    """A hewn beam: long wavering grain, a lit arris, a dark one, a knot, a split."""
    wob = 1.3 * (noise2(H, W, 30, 2, seed) if along == "y" else noise2(H, W, 2, 30, seed))
    a, u = (YY, XX) if along == "y" else (XX, YY)
    lo, hi = (x0, x1) if along == "y" else (y0, y1)
    m = (XX >= x0 + (wob if along == "y" else 0)) & (XX < x1 + (wob if along == "y" else 0)) & (YY >= y0 + (wob if along == "x" else 0)) & (YY < y1 + (wob if along == "x" else 0))
    s.shadow(m, *cast)
    knot = (x0 + (x1 - x0) * 0.6, y0 + (y1 - y0) * 0.3)
    bend = 7 * np.exp(-(((XX - knot[0]) / 9) ** 2) - ((YY - knot[1]) / 9) ** 2)
    g = T.vnoise((u + bend * np.sign(u - (lo + hi) / 2)) / 1.9 + seed, a / 46, seed)
    g2 = T.vnoise(u / 5.5, a / 70, seed + 1)
    t = -0.35 + 0.5 * (g > 0.3) - 0.8 * (g < -0.42) + 0.5 * g2
    e0, e1 = u - lo - wob, hi + wob - u
    t = t + 1.3 * (e0 < 2) + 0.4 * ((e0 >= 2) & (e0 < 4)) - 1.4 * (e1 <= 2.5) - 0.5 * ((e1 > 2.5) & (e1 < 6))
    n = (-0.35, 0.1, 0.93) if along == "y" else (0, 0.3, 0.95)
    s.lay(m, "wood", t, n)


# ---------------------------------------------------------------- Ferrow

HEAD = (398, 131, 104)


def draw_body(s):
    """A broad back bent a little toward the lamp; a heavy coat, a hood lying on it."""
    s.who, s.z = 7, 40
    s.part([(330, 216), (352, 190), (400, 178), (458, 178), (500, 194), (516, 226), (500, 262), (330, 262)], "umber", -0.5, 17, [([(470, 186), (500, 220)], 4, 5), ([(440, 184), (486, 236)], 3, -4)], cast=(12, 6, 1.5, 4))
    body = [(306, 268), (318, 238), (344, 218), (392, 206), (452, 206), (500, 222), (530, 252), (544, 300), (550, 380), (300, 380), (300, 316)]
    folds = [([(356, 236), (346, 300), (336, 360)], 6, -7), ([(384, 262), (376, 360)], 5, 6), ([(468, 232), (470, 300), (458, 360)], 6, -7), ([(500, 240), (512, 300), (506, 360)], 6, 6), ([(430, 290), (428, 360)], 5, 5)]
    coat = s.part(body, "umber", 0.2, 28, folds, tex=0.6, seed=80, cast=(13, 6, 1.5, 4))
    # A leather yoke against the rain, stitched along its edge.
    yoke = s.part([(310, 266), (322, 238), (346, 219), (392, 207), (452, 207), (500, 223), (528, 252), (536, 276), (498, 268), (452, 262), (400, 266), (350, 276), (318, 284)], "leather", 0.0, 12, [([(486, 226), (506, 262)], 4, 4), ([(334, 236), (340, 270)], 4, -4)], cast=(1, 5, 1.2, 1))
    seam = T.trace(T.spline([(320, 278), (350, 270), (400, 260), (452, 256), (498, 262), (531, 270)], 9))
    for i, (x, y) in enumerate(seam):
        if i % 5 < 3:
            T.dot(s, x, y, "wool", 0.2, True)
    s.stroke(T.spline([(432, 262), (430, 310), (426, 359)], 6), -1.8, coat)
    for y in (292, 334):
        s.part([(438 - 4, y), (438, y - 4), (438 + 4, y), (438, y + 4)], "iron", 1.6, 3, cast=(1, 2, 1.0))
    del yoke


def draw_head(s, look):
    x, y, n = HEAD
    f = Head(x, y, n, 27, -5, False, wide=1.1, jaw=1.12)
    s.who, s.z = 8, 60
    p = lambda pts: f(pts)  # noqa: E731
    # Neck, then the grey hair behind the ear, down into the collar.
    s.part(p([(-0.2, 0.7), (0.4, 0.6), (0.5, 1.1), (-0.1, 1.3)]), "ruddy", -0.8, 12)
    back = s.part(p([(0.1, 0.1), (0.42, 0.1), (0.6, 0.34), (0.64, 0.66), (0.62, 0.98), (0.44, 1.1), (0.26, 1.0), (0.3, 0.5)]), "beard", -1.1, 10, cast=(6, 5, 1.3, 3))
    for i, (u, v) in enumerate(((0.34, 1.05), (0.44, 1.13), (0.54, 1.08), (0.62, 0.98), (0.66, 0.82))):
        q = [(0.38 + i * 0.03, 0.26), (0.46 + i * 0.034, 0.5), (0.45 + i * 0.045, 0.78), (u, v)]
        s.limb([(*a, b) for a, b in zip(p(q), (3, 6, 6, 1.4))], "beard", (-0.6, -0.2, -0.8, -0.3, -0.6)[i], rim=1.3, cast=(1, 1, 0.5))
    del back
    pose = {"eyes": 1.0, "gaze": -0.7, "look": 0.6, "lift": 0.0, "pinch": 1.0, **look}
    face = big_face(s, f, "ruddy", pose["eyes"], pose["gaze"], pose["look"], "wonder", "slate", "ruddy", 0.4, -0.02, 1.0, 0.8, 1.3)
    s.fix[face & (s.fix[:, :, 0] >= 0)] = rgb("dfe8f4")  # the glint in his eye is the sky's
    if pose["eyes"] < 0.1:  # shut: the lid is a smooth paler skin, and ends in one whole dark line
        for q, w, deep in ((-1, 0.074, 0.25), (1, 0.078, 0.24)):
            on = lambda pts, q=q, w=w, deep=deep: f.on([(0.18 * q + d * w, 0.478 + v) for d, v in pts], deep)  # noqa: E731
            arc = [(-1.15, 0.0), (-0.45, 0.022), (0.4, 0.024), (1.15, 0.002)]
            lid = shape(on([(-1.1, -0.012), (-0.45, -0.034), (0.4, -0.036), (1.1, -0.012), *arc[::-1]]), True) & face
            s.mat[lid], s.tone[lid], s.fix[lid] = NAMES["ruddy"], 0.7, -1
            s.stroke(T.spline(on([(-1.1, -0.014), (-0.45, -0.036), (0.4, -0.038), (1.1, -0.014)]), 5), -1.0, face)
            px, py = np.array(sorted((float(x), float(y)) for x, y in T.spline(on(arc), 9))).T
            a, b = round(px[0]), round(px[-1])
            for x in range(a, b + 1):  # column by column, so that it has no gaps
                y = round(float(np.interp(x, px, py)))
                s.fix[y, x] = rgb("1b1426")
                if 0.2 < (x - a) / (b - a) < 0.8:
                    s.fix[y + 1, x] = rgb("2e2136")
    up, inner = pose["lift"], 0.024 * pose["pinch"]
    for k in range(3):  # his brow is drawn up in the middle
        v = 0.235 + 0.028 * k - up * 0.6
        s.stroke(T.spline(f.on([(-0.25, v + 0.02), (-0.1, v - 0.004), (0.0, v + 0.006), (0.12, v - 0.006), (0.29, v + 0.022)], 0.28), 6), -0.9 if k else -0.6, face)
    nose(s, f)
    T.ear(s, f, "ruddy", False, 0.40)
    s.z = 64
    for q, deep in ((-1, 0.27), (1, 0.26)):
        a = [(q * 0.075, 0.375 - inner - up), (q * 0.15, 0.362 - inner * 0.6 - up), (q * 0.24, 0.374 - up * 0.8), (q * 0.325, 0.415 - up * 0.5)]
        m = s.limb([(*b, w) for b, w in zip(f.on(a, deep), (2.6, 4.0, 3.7, 1.3))], "beard", 0.1, rim=1.4, cast=(0, 2, 0.9))
        for d in (0.05, 0.12, 0.19, 0.26):  # hairs lie outward along it
            s.stroke(f.on([(q * d, 0.375 - inner * (1 - d * 3) - up), (q * (d + 0.055), 0.352 - inner * (1 - d * 3) - up)], deep), -0.9, m)
    draw_beard(s, f, p)
    draw_cap(s, f, p)


def nose(s, f):
    """A dwarf's nose: broad at the root, round at the end, red even in this light."""
    s.z = 78
    b = f.on([(-0.004, 0.43), (-0.004, 0.52), (0.0, 0.612)], 0.36)
    for q in (-1, 1):
        s.limb([(*f.on([(q * 0.062, 0.636)], 0.31)[0], 5.0)] * 2, "ruddy", -0.1, rim=0.9)
    m = s.limb([(*a, r) for a, r in zip(b, (3.4, 4.8, 8.2))], "ruddy", 0.35, rim=1.1, cast=(3, 2, 0.8))
    x, y = b[2]
    for d in (-1, 0):  # one pale touch of the sky
        T.dot(s, x - 4 + d, y - 3, "fair", 3.2, True)
    s.stroke([(x - 3, y + 7), (x + 4, y + 7)], -0.8, m)


def hairs(s, f, m, mid, half, wave, name, tone, seed, dome=9.0, coarse=4.6):
    """Hair as one relief: strands run down it and draw together as it narrows."""
    u, v = f.U, f.V
    a = np.clip((u - np.interp(v, *mid)) / np.interp(v, *half), -1.15, 1.15)
    b = a + 0.10 * np.sin(v * wave + 2.6 * a) + 0.05 * np.sin(v * wave * 2.1 + 5 * a)
    big = T.vnoise(b * coarse + 20, v * 1.9 + 7, seed)
    fine = T.vnoise(b * coarse * 2.7 + 30, v * 3.4 + 9, seed + 1)
    thread = T.vnoise(b * coarse * 6.5 + 10, v * 4.2 + 3, seed + 2)
    h = dome * np.sqrt(np.clip(1.3 - a * a, 0, 1.3)) + 5.2 * big + 2.3 * fine
    s.relief(m, h, name, tone, 1.1)
    s.tone[m] += (0.6 * (thread > 0.42) - 0.85 * (thread < -0.44) - 0.8 * (big < -0.42))[m]


def draw_beard(s, f, p):
    """A beard of many winters, tied at its end: he works with flames."""
    s.z = 66
    left = [(-0.42, 0.62), (-0.385, 0.70), (-0.28, 0.77), (-0.19, 0.81), (-0.05, 0.842), (0.07, 0.81), (0.17, 0.74), (0.29, 0.66), (0.375, 0.5), (0.47, 0.54)]
    right = [(0.515, 0.76), (0.50, 0.98), (0.455, 1.1), (0.47, 1.2), (0.37, 1.33), (0.33, 1.46), (0.2, 1.56), (0.1, 1.67), (0.03, 1.72), (-0.07, 1.72), (-0.15, 1.6), (-0.29, 1.5), (-0.32, 1.38), (-0.43, 1.26), (-0.42, 1.14), (-0.49, 1.0), (-0.47, 0.82)]
    m = shape(p(left + right), True)
    s.shadow(m, 6, 7, 1.5, 3)
    mid = ([0.6, 1.0, 1.4, 1.7], [0.0, 0.0, -0.01, -0.02])
    hairs(s, f, m, mid, ([0.5, 0.9, 1.2, 1.5, 1.7], [0.47, 0.5, 0.45, 0.27, 0.09]), 5.0, "beard", 0.0, 171, 13)
    # The end hangs on beyond a plain iron ring.
    s.z = 70
    tail = shape(p([(-0.07, 1.74), (0.03, 1.74), (0.085, 1.84), (0.06, 1.95), (0.0, 2.06), (-0.05, 1.99), (-0.1, 2.02), (-0.12, 1.86)]), True)
    s.shadow(tail, 4, 4, 1.2, 2)
    hairs(s, f, tail, ([1.7, 2.1], [-0.02, -0.02]), ([1.7, 1.85, 2.1], [0.06, 0.11, 0.05]), 6.0, "beard", 0.1, 181, 6, 3.0)
    s.limb([(*a, 4.2) for a in p([(-0.075, 1.735), (0.035, 1.735)])], "pewter", 0.6, rim=1.8, cast=(1, 3, 1.1))
    s.stroke(p([(-0.09, 1.71), (0.02, 1.71)]), 1.2)
    # The moustache: two broad wings from under the nose, over the corners of the mouth.
    s.z = 76
    for pts, q in (([(-0.03, 0.705), (0.07, 0.685), (0.2, 0.725), (0.29, 0.82), (0.325, 0.95), (0.29, 1.05), (0.24, 0.96), (0.17, 0.85), (0.08, 0.80), (-0.02, 0.778)], 1), ([(-0.07, 0.705), (-0.16, 0.695), (-0.27, 0.75), (-0.345, 0.85), (-0.365, 0.97), (-0.33, 1.03), (-0.29, 0.93), (-0.225, 0.835), (-0.15, 0.797), (-0.075, 0.778)], -1)):
        k = s.part(p(pts), "beard", 0.45, 6, rim=1.5, cast=(1, 3, 1.2))
        for d, w in ((0.018, -0.9), (0.036, 0.6), (0.052, -1.0), (0.066, 0.5)):
            run = [(a * (1 - d * 5) + b * d * 5, c * (1 - d * 5) + e * d * 5) for (a, c), (b, e) in zip(pts[1:5], (pts[8], pts[7], pts[6], pts[5]))]
            s.stroke(T.spline(p(run), 6), w, k)


def draw_cap(s, f, p):
    """The lamplighter's cap: soft felt, and a short leather brim that keeps off rain and sparks."""
    s.z = 72
    crown = [(-0.42, 0.14), (-0.45, -0.02), (-0.36, -0.17), (-0.12, -0.27), (0.16, -0.29), (0.42, -0.21), (0.58, -0.04), (0.6, 0.2), (0.3, 0.16), (-0.1, 0.1)]
    folds = [(p([(0.44, -0.14), (0.2, -0.08), (0.06, 0.05)]), 3.5, -5), (p([(0.28, -0.24), (0.04, -0.14), (-0.06, 0.02)]), 3, 4), (p([(-0.36, -0.1), (-0.28, 0.06)]), 3, -4), (p([(0.5, 0.02), (0.36, 0.1)]), 3, -4)]
    s.part(p(crown), "felt", 0.0, 20, folds, tex=0.6, seed=72, cast=(4, 4, 1.2, 2))
    band = shape(p([(-0.445, 0.05), (-0.2, 0.0), (0.12, 0.02), (0.42, 0.09), (0.61, 0.15), (0.615, 0.26), (0.4, 0.21), (0.12, 0.14), (-0.2, 0.115), (-0.44, 0.15)]), True)
    s.part(None, "leather", 0.2, 6, mask=band, tex=0.5, seed=73, cast=(1, 1, 0.9))
    brim = [(-0.62, 0.225), (-0.60, 0.165), (-0.44, 0.115), (-0.2, 0.085), (0.12, 0.11), (0.42, 0.18), (0.64, 0.235), (0.71, 0.30), (0.68, 0.345), (0.5, 0.315), (0.3, 0.25), (0.08, 0.195), (-0.16, 0.175), (-0.36, 0.2), (-0.5, 0.245)]
    m = s.part(p(brim), "leather", 0.35, 5, tex=0.7, seed=74, cast=(2, 5, 1.0, 1))
    s.stroke(T.spline(p([(-0.58, 0.2), (-0.4, 0.165), (-0.18, 0.14), (0.1, 0.16), (0.4, 0.235), (0.64, 0.3)]), 7), -0.8, m)
    x, y = p([(-0.2, 0.05)])[0]
    s.part([(x - 4, y - 3), (x, y - 8), (x + 4, y - 3), (x + 4, y + 5), (x - 4, y + 5)], "pewter", 1.0, 3, smooth=False, cast=(1, 1, 1.0))
    s.part([(x - 2, y - 2), (x + 2, y - 2), (x + 2, y + 3), (x - 2, y + 3)], "pewter", -2.2, 2, smooth=False, rim=0)


# ---------------------------------------------------------------- his arms and hands


def at(x, y, turn):
    """From the lamp's own measure (0, 0 at the middle of its foot) to the picture."""
    c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return FOOT[0] + x * c - y * k, FOOT[1] + x * k + y * c


def held(turn, pts):
    return [(*at(x, y, turn), *r) for x, y, *r in pts]


def draw_arms(s, turn):
    """Two heavy sleeves, elbows low and close: the lamp is no great weight, but he is careful."""
    s.who, s.z = 9, 90
    wx, wy = at(-55, 36, turn)
    folds = [([(204, 300), (236, 322), (258, 356)], 4.4, -6), ([(196, 284), (222, 296)], 3, -4), ([(180, 306), (206, 330)], 3.6, -5), ([(262, 300), (276, 344)], 4.4, -6), ([(286, 280), (306, 326)], 4.4, 5), ([(228, 326), (212, 346)], 3.4, 5)]
    s.limb([(330, 268, 30), (276, 312, 28), (228, 326, 26), (208, 314, 24), (wx, wy + 32, 19.5), (wx + 2, wy + 12, 16)], "umber", 0.2, folds, cast=(5, 7, 1.4, 3))
    s.limb([(wx - 13, wy + 10, 5.4), (wx + 1, wy + 13, 5.6), (wx + 15, wy + 10, 5.4)], "wool", -0.2, [([(wx - 4, wy + 6), (wx - 3, wy + 18)], 1.4, -2), ([(wx + 7, wy + 6), (wx + 7, wy + 18)], 1.4, -2)], rim=1.2, cast=(1, 2, 0.8))
    vx, vy = at(57, 34, turn)
    s.limb([(498, 268, 30), (470, 330, 33), (420, 352, 30)], "umber", 0.0, [([(452, 296), (500, 312)], 5, -7.5), ([(446, 318), (500, 336)], 4, 6), ([(470, 262), (516, 280)], 4, -5)], cast=(5, 9, 1.5, 4))
    s.limb([(436, 356, 30), (vx + 52, vy + 38, 24), (vx + 12, vy + 11, 17)], "umber", 0.3, [([(382, 296), (366, 346)], 4, -7), ([(352, 284), (338, 326)], 3.4, 5), ([(404, 312), (396, 356)], 4, 6), ([(334, 266), (322, 300)], 2.4, -3.6)], cast=(4, 9, 1.4, 3))
    s.limb([(vx + 10, vy - 3, 5.4), (vx + 11, vy + 10, 5.6), (vx + 3, vy + 23, 5.4)], "wool", -0.2, [([(vx + 5, vy + 3), (vx + 18, vy + 6)], 1.4, -2), ([(vx + 3, vy + 13), (vx + 17, vy + 16)], 1.4, -2)], rim=1.2, cast=(1, 2, 0.8))


# Hands in the lamp's measure. q -1 is his right hand (on the left of the picture), 1 his left.
FINGERS = {  # knuckle, middle joint, last joint, tip with radii; from the first finger to the little one
    -1: [[(-45, -9, 6.0), (-30, -11.5, 5.9), (-18, -8.5, 5.4), (-11, -4.5, 4.7)], [(-48, 1.5, 6.4), (-31, 0, 6.2), (-17, 2.5, 5.6), (-9, 5.5, 4.8)], [(-47, 12, 6.2), (-35, 11, 5.9), (-25, 12, 5.4), (-19, 13, 4.9)], [(-44, 22, 5.4), (-37, 21, 5.2), (-31, 21, 4.8), (-27, 20.5, 4.4)]],
    1: [[(46, -8, 6.0), (32, -10.5, 5.9), (21, -7, 5.4), (14.5, -2.5, 4.7)], [(49, 3, 6.4), (33, 1.5, 6.2), (20, 4, 5.6), (13, 7.5, 4.8)], [(47, 14, 6.2), (36, 13, 5.9), (27, 14, 5.4), (22, 14.5, 4.9)], [(43, 24, 5.4), (37, 23.5, 5.2), (32, 23, 4.8), (29, 22, 4.4)]],
}
# Up from the heel, out at the joint, and the tip bent in to lie on the post of the frame.
THUMB = {-1: [(-46, 8, 8), (-43.5, -7, 6.8), (-39, -19, 5.9), (-31.5, -27.5, 5.3), (-25.5, -31.5, 4.4)], 1: [(47, 9, 8), (44.5, -5, 6.8), (40, -16.5, 5.9), (32.5, -24.5, 5.3), (26, -28, 4.4)]}


def draw_palms(s, turn):
    """What of the hands lies behind the lamp: the heel and the back."""
    s.who, s.z = 10, 100
    for q in (-1, 1):
        s.limb(held(turn, [(q * 57, 38, 12), (q * 51, 22, 14)]), "ruddy", 0.0, cast=(2, 3, 1.0))
        s.part(held(turn, [(q * 40, -13), (q * 50, -10), (q * 60, 6), (q * 64, 24), (q * 60, 36), (q * 46, 34), (q * 34, 26), (q * 32, 4)]), "ruddy", 0.1, 11, [(held(turn, [(q * 56, 8), (q * 46, 24)]), 2.4, -2)], cast=(2, 3, 1.0))


def nail(s, turn, tip, way, m, wide=1.9, long=3.0):
    """A worn nail: paler, with a dark line at its root and a lit one at its end."""
    n = math.hypot(*way)
    a, b = way[0] / n, way[1] / n
    x, y = tip
    pts = held(turn, [(x + b * wide, y - a * wide), (x + a * long + b * wide * 0.8, y + b * long - a * wide * 0.8), (x + a * long - b * wide * 0.8, y + b * long + a * wide * 0.8), (x - b * wide, y + a * wide)])
    k = shape(pts, False) & m
    s.mat[k] = NAMES["fair"]
    s.tone[k] += 0.9
    s.stroke([pts[0], pts[3]], -1.0, m)


def draw_fingers(h, turn):
    """What of the hands lies before it: four fingers of each, the last two under the foot."""
    h.who, h.z = 99, 118
    for q in (-1, 1):
        # The thumb first, its tip on the post.
        m = h.limb(held(turn, THUMB[q]), "ruddy", 0.35, [(held(turn, [(q * 47, -10), (q * 38, -14)]), 1.6, -1.8)], rim=1.4, cast=(2, 2, 1.0))
        (ax, ay, _), (bx, by, _) = THUMB[q][-2:]
        nail(h, turn, (bx + q * 2.6, by + 0.6), (bx - ax, by - ay), m, 2.2, 3.4)
        for d in (0, 2.4):
            h.stroke(held(turn, [(q * 44.5, -13 - d), (q * 38.5, -12 - d * 1.5)]), -0.8, m)
        h.stroke(held(turn, [(q * 36, -28), (q * 32.6, -22.6)]), -0.6, m)
        for i in (3, 2, 1, 0):
            pts = FINGERS[q][i]
            m = h.limb(held(turn, pts), "ruddy", (0.5, 0.25, -0.15, -0.6)[i], rim=1.6, cast=(0, 2, 1.1))
            (_, _, _), (jx, jy, jr), (lx, ly, lr), (tx, ty, _) = pts
            if i > 1:  # these two go on under the foot; their ends are out of sight
                k = m & ((lamp_parts(turn)[0] * q) < abs(lx) - 1)
                h.tone[k] -= 0.8
                continue
            for d in (-1.6, 0.6):  # creases over the middle joint
                h.stroke(held(turn, [(jx + d, jy - jr * 0.55), (jx + d - q * 0.8, jy), (jx + d, jy + jr * 0.4)]), -0.75, m)
            h.stroke(held(turn, [(lx, ly - lr * 0.5), (lx + q * 0.5, ly + lr * 0.3)]), -0.6, m)
            nail(h, turn, ((lx + tx) / 2 + q * 0.4, (ly + ty) / 2 - 0.9), (tx - lx, ty - ly), m, 2.5, 4.0)
        # The back of the hand, one piece over the roots of the fingers, with its knuckles and sinews.
        knuckles = [(q * abs(x), y) for x, y, _ in (f[0] for f in FINGERS[q])]
        folds = [(held(turn, [(x - q * 3, y - 0.5), (x + q * 4, y + 1)]), 3.6, 2.6) for x, y in knuckles]
        folds += [(held(turn, [(x - q * 4, y + 5.4), (x + q * 7, y + 7)]), 1.7, -2.4) for x, y in knuckles[:3]]
        edge = [(q * 38.5, -14.5), (q * 48, -14), (q * 57, -6), (q * 63, 8), (q * 65, 24), (q * 62, 40), (q * 49, 42), (q * 42, 30), (q * 38, 24), (q * 39, 17), (q * 40, 7), (q * 39.5, -3)]
        back = h.part(held(turn, edge), "ruddy", 0.15, 12, folds, rim=0.0)
        # It runs on into the fingers without a step: no edge there for the light to catch.
        lx, ly = lamp_parts(turn)
        run = np.clip((51 - lx * q) / 9, 0, 1) * back
        flat = np.dstack([np.full((H, W), -0.12 * q - 0.16), 0.24 - 0.02 * (ly - 124), np.full((H, W), 0.95)])
        h.nrm[back] = (h.nrm * (1 - run[:, :, None]) + flat * run[:, :, None])[back]
        h.tone[back] -= (0.45 * run)[back]
        for (x, y), z in zip(knuckles, (0.8, 0.8, 0.7, 0.5)):  # each knuckle lit above, creased below
            h.stroke(held(turn, [(x + q * 3, y - 2.2), (x, y - 3.2), (x - q * 3, y - 2.6)]), z, back)
            h.stroke(held(turn, [(x + q * 2, y - 1.2), (x - q * 2, y - 1.6)]), z * 0.6, back)
        for x, y in knuckles[:3]:
            h.stroke(held(turn, [(x - q * 8, y + 5.6), (x - q * 3, y + 5.4), (x + q * 3, y + 7)]), -0.9, back)
        h.stroke(T.spline(held(turn, [(q * 53, 27), (q * 57, 14), (q * 55, 4)]), 5), -0.5, back)  # a vein


# ---------------------------------------------------------------- the lamp

IRON = [np.array(rgb(c), float) for c in ("0b0c16", "181b2b", "282d43", "414862", "64708d", "93a3c0", "c3d0e4")]
OIL = [np.array(rgb(c), float) for c in ("2b3140", "3d4650", "56605f", "727b72", "98a295", "d3dfe6")]


def lamp_parts(turn):
    """The lamp's own measure at each pixel: x from its middle, y from the top of its ring."""
    c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    dx, dy = XX - FOOT[0], YY - FOOT[1]
    return dx * c + dy * k, -dx * k + dy * c + 124


def draw_lamp(pic, turn):
    out = pic.astype(float).copy()
    x, y = lamp_parts(turn)
    ax = np.abs(x)

    def put(m, c):
        out[m] = c

    # The carrying ring has fallen a little to one side; nobody is holding it.
    a = math.radians(24)
    rx, ry = x * math.cos(a) + (y - 24) * math.sin(a), -x * math.sin(a) + (y - 24) * math.cos(a)
    e = np.hypot(rx / 11.6, (ry + 11.5) / 11.8)
    ring = (e < 1.04) & (e > 0.80)
    put(ring, IRON[2])
    put(ring & (e > 0.95) & (rx > -2), IRON[1])
    put(ring & (e > 0.93) & (rx < 1), IRON[4])
    put(ring & (e > 0.96) & (rx < -5) & (ry < -7), IRON[6])
    put(ring & (e < 0.87) & (rx > 3) & (ry > -14), IRON[4])
    put((ax < 4) & (y >= 20) & (y < 26), IRON[2])
    put((x > -4) & (x < -1.6) & (y >= 20) & (y < 26), IRON[4])
    # Vent cap and its slots.
    cap = (ax <= 9.5) & (y >= 25) & (y < 31.5)
    put(cap, IRON[2])
    put(cap & (x < -4), IRON[3])
    put(cap & (x < -7.6), IRON[5])
    put(cap & (y < 26.4), IRON[4])
    put(cap & (y < 26.4) & (x < -2), IRON[6])
    put(cap & (y >= 30.4), IRON[0])
    put((ax <= 6.5) & (y >= 31.5) & (y < 37), IRON[1])
    for q in (-4.2, 0, 4.2):
        put((np.abs(x - q) < 1.1) & (y > 31.5) & (y < 36), IRON[0])
    put((x >= -6.5) & (x < -5.3) & (y >= 31.5) & (y < 37), IRON[4])
    # The roof in three plates: seams, rivets, the marks of eleven winters, one old dent.
    half = np.minimum(7 + (y - 36.5) * 0.98 + np.clip(y - 53, 0, 9) * 0.5, 29.6)
    roof = (y >= 36.5) & (y < 58.5) & (ax <= half)
    u = x / np.maximum(half, 1)
    ix, iy = np.round(x).astype(int) + 60, np.round(y).astype(int) + 20
    marks = noise2(200, 200, 3, 5, 91)[np.clip(iy, 0, 199), np.clip(ix, 0, 199)]
    streak = noise2(200, 200, 14, 2.4, 94)[np.clip(iy, 0, 199), np.clip(ix, 0, 199)]
    put(roof, IRON[2])
    put(roof & (u < -0.38), IRON[3])
    put(roof & (u < -0.38) & (marks + streak > 0.25), IRON[4])
    put(roof & (u < -0.38) & (marks < -0.55), IRON[2])
    put(roof & (u > 0.42), IRON[1])
    mid = roof & (u >= -0.38) & (u <= 0.42)
    put(mid & (streak > 0.4), IRON[3])
    put(mid & (marks < -0.4), IRON[1])
    put(roof & (np.abs(u + 0.38) < 1.0 / half), IRON[5])
    put(roof & (np.abs(u - 0.42) < 1.0 / half), IRON[0])
    put(roof & (x <= -half + 1.5), IRON[5])
    put(roof & (y < 37.6), IRON[4])
    put(mid & (np.abs(x - 6) + np.abs(y - 47) * 1.5 < 4.4), IRON[1])
    put(mid & (np.abs(x - 6) < 3.4) & (np.abs(y - 50) < 0.6), IRON[4])
    for a_, b in ((-17, 55), (-6, 55), (5.5, 55), (18, 55), (-7, 42), (4, 42)):
        put((np.abs(x - a_) < 1.05) & (np.abs(y - b) < 0.55), IRON[6] if a_ < 0 else IRON[4])
        put((np.abs(x - a_) < 1.05) & (np.abs(y - b - 1.1) < 0.55), IRON[0])
    eave = (ax <= 28.4) & (y >= 58.5) & (y < 62)
    put(eave, IRON[2])
    put(eave & (y < 59.7), IRON[4])
    put(eave & (y < 59.7) & (x < -6), IRON[6])
    put(eave & (y >= 61), IRON[0])
    inside(out, put, x, y, ax, turn)
    # The cage: two posts, a hoop, rivets. The left post has the pale sky on it.
    post = (ax > 22.4) & (ax <= 26.6) & (y >= 62) & (y < 114.5)
    put(post & (x < 0), IRON[3])
    put(post & (x < -25.2), IRON[6])
    put(post & (x < -23.9) & (x >= -25.2), IRON[4])
    put(post & (x > 0), IRON[1])
    put(post & (x > 0) & (x < 23.7), IRON[4])
    hoop = (ax <= 25) & (np.abs(y - 77) < 1.1)
    put(hoop, IRON[2])
    put(hoop & (y < 77) & (x < 8), IRON[4])
    for a_ in (-24.6, 24.6):
        for b in (67, 77, 108):
            put((np.abs(x - a_) < 1.1) & (np.abs(y - b) < 1.1), IRON[6] if a_ < 0 else IRON[4])
    # Foot: a rolled rim, a plate, stub feet.
    rim = (ax <= 28) & (y >= 112.6) & (y < 115)
    put(rim, IRON[3])
    put(rim & (y < 113.7), IRON[5])
    put(rim & (y < 113.7) & (x < -8), IRON[6])
    plate = (ax <= 30) & (y >= 115) & (y < 120)
    put(plate, IRON[2])
    put(plate & (y < 116.2) & (x < 8), IRON[4])
    put(plate & (x > 14), IRON[1])
    put(plate & (x < -27.6), IRON[5])
    put(plate & (y >= 119), IRON[1])
    put((ax <= 27) & (y >= 120) & (y < 123), IRON[0])
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def inside(out, put, x, y, ax, turn):
    """Clean glass, so one sees all there is: a full font of oil, a collar, a white wick."""
    pane = (ax <= 23) & (y >= 62) & (y < 113)
    # The sky comes through the glass a little dimmed; the far posts stand in it.
    out[pane] = out[pane] * 0.72 + np.array([13, 17, 30])
    put(pane & (y < 65), IRON[1])
    put(pane & (y < 67) & (ax < 20) & (y >= 65), out[pane & (y < 67) & (ax < 20) & (y >= 65)] * 0.7)
    for a in (-15, 14.5):
        put(pane & (np.abs(x - a) < 1.3), IRON[1])
        put(pane & (np.abs(x - a + 0.8) < 0.5), IRON[3])
    floor = pane & (y >= 110.5)
    put(floor, IRON[1])
    # The font: a glass well with straight sides, almost as wide as the lamp.
    top, low = 91.5, 111.5
    corner = np.clip(np.maximum(top + 3 - y, y - low + 3), 0, 3)
    well = (y >= top) & (y < low) & (ax <= 18.5 - (3 - np.sqrt(np.clip(9 - corner**2, 0, 9))))
    out[well] = out[well] * 0.8 + np.array([16, 20, 28])
    # The oil stands level in the world, however the lamp is held.
    level = at(0, 95.5 - 124, turn)[1]
    depth = YY - level
    oil = well & (depth >= 0)
    glow = np.clip(2.2 - x / 15 - np.abs(depth - 7) / 9 + 0.35 * noise2(H, W, 4, 9, 96), 0, 3).astype(int)
    out[oil] = np.array(OIL)[glow][oil]
    skin = well & (depth >= 0) & (depth < 2.6)
    put(skin, OIL[3])
    put(well & (depth >= 0) & (depth < 1), OIL[5])
    put(well & (depth >= 1) & (depth < 2) & (x < 6), OIL[4])
    side = well & (ax > 17.3)
    put(side & (x < 0), IRON[5])
    put(side & (x > 0), IRON[3])
    put(well & (y >= low - 1.2), OIL[0])
    put(well & (y < top + 1.1), IRON[5])
    put(oil & (np.abs(x + 13.2) < 1.1) & (depth > 4) & (depth < 12), OIL[5])
    put(oil & (np.abs(x - 13.6) < 0.6) & (depth > 5) & (depth < 9), OIL[4])
    # The wick goes down into the oil, and comes up through its collar white and whole.
    tail = oil & (np.abs(x - 1.2 * np.sin((y - 95) / 3.0)) < 1.6) & (y < 108)
    put(tail, OIL[4])
    collar = (ax <= 6.6) & (y >= 87) & (y < 92.4)
    put(collar, IRON[3])
    put(collar & (x < -3), IRON[5])
    put(collar & (x > 3), IRON[1])
    put(collar & (y < 88.2), IRON[5])
    put(collar & (y >= 91.2), IRON[1])
    wick = (np.abs(x) <= 2.6 - np.clip(80.4 - y, 0, 2) * 0.6) & (y >= 79.2) & (y < 87)
    put(wick, np.array(rgb("b9c3d2")))
    put(wick & (x < -0.9), np.array(rgb("e6ecf2")))
    put(wick & (x > 1.4), np.array(rgb("8390a8")))
    put(wick & (np.abs((y + x * 0.8) % 2.6 - 0.6) < 0.55) & (x > -1), np.array(rgb("93a0b6")))
    # Two slant gleams on the panes.
    for a, w, c in ((-14, 2.2, 0.30), (-9.5, 0.9, 0.22), (15, 1.2, 0.16)):
        g = pane & (np.abs(x - a + (y - 80) * 0.42) < w) & (y > 66) & (y < (90 if a < 0 else 104)) & ~wick
        out[g] = out[g] * (1 - c) + np.array(rgb("a9bbd8")) * c


# ---------------------------------------------------------------- smoke


def smoke_line(k, turn):
    """The last thread: up from the wick, out at the vents, and lost. Points with strength."""
    x0, y0 = at(0, 78.5 - 124, turn)
    x1, y1 = at(1, 62 - 124, turn)
    pts = []
    n = 14
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t + 0.9 * t * math.sin(5.0 * t - k * math.pi / 2), y0 + (y1 - y0) * t, 0.62 - 0.12 * t))
    a, b = at(-3.5, 24 - 124, turn)
    up = []
    for i in range(53):  # one bend that starts at the vents, climbs a quarter of its length a cell, and is lost
        t = i / 52
        ease = min(1, t / 0.45)
        sway = 2.7 * ease * ease * (3 - 2 * ease) * math.sin(2 * math.pi * 0.85 * t - k * math.pi / 2)
        up.append((a - 8 * t * t + sway, b - 62 * t, 0.8 * (1 - t) ** 0.8))
    return pts, up


def draw_smoke(pic, k, turn):
    out = pic.astype(float).copy()
    veil = np.zeros((H, W))
    for part in smoke_line(k, turn):
        for (ax, ay, a), (bx, by, b) in zip(part, part[1:]):
            wide = 0.75 + 0.9 * max(0.0, 1 - a / 0.6)
            for t in (0, 0.5):
                x, y, w = ax + (bx - ax) * t, ay + (by - ay) * t, a + (b - a) * t
                d = np.hypot(XX - x, YY - y)
                veil = np.maximum(veil, np.where(d < wide, w, 0))
    veil = np.floor(veil * 8) / 8  # a few clear steps, no soft edge
    return np.round(out * (1 - veil[:, :, None]) + np.array(rgb("aebcd6")) * veil[:, :, None]).astype(np.uint8)


WIDE = (384, 200, 16, 59)  # place and size of a cell over the wide picture, doorsill.png with road-lamp.png


def wide_smoke(k):
    """The same thread seen from the road: one pixel wide, from the lamp's cap, thinning to nothing."""
    x0, y0, w, h = WIDE
    out = np.zeros((h, w, 4), np.uint8)
    last = None
    for j in range(h):  # j rows above the cap
        t = j / (h - 1)
        ease = min(1, t / 0.5)
        x = 392.5 - x0 - 2.6 * t * t + 2.1 * ease * ease * (3 - 2 * ease) * math.sin(2 * math.pi * 0.9 * t - k * math.pi / 2)
        x = math.floor(x)
        strong = math.ceil(6 * (1 - t) ** 0.8) / 6 * 0.62
        for q in {x} if last is None or abs(x - last) < 2 else {x, x - (1 if x > last else -1)}:
            out[h - 1 - j, q] = (*rgb("aebcd6"), round(255 * strong))
        last = x
    return Image.fromarray(out)


# ---------------------------------------------------------------- light

DAWN = np.array([-0.80, 0.22, 0.52])


def shade(s, only=None):
    """The pale edge of the sky, low on the left, and a little night from above."""
    n = s.nrm
    d = DAWN / np.linalg.norm(DAWN)
    sun = np.clip((n @ d + 0.12) / 1.12, 0, 1)
    sun = sun * np.interp(XX, [150, 330, 470, 640], [1.0, 0.95, 0.62, 0.3]) * (1 - 0.75 * s.sunless)
    top = np.clip(0.2 + 0.55 * n[:, :, 1] + 0.35 * n[:, :, 2], 0, 1)
    house = s.own == 0
    total = 1.02 * sun * np.where(house, 0.5, 1) + 0.26 * top * np.where(house, 0.8, 1)
    skin = np.isin(s.mat, [NAMES[k] for k in (*T.SKINS, "lipred")])
    level = 6.6 * np.power(total, 0.72) + 0.25 + s.tone * 0.9 - 0.75 * s.dull + 0.45 * skin
    level = np.where(level > 5.5, 5.5 + (level - 5.5) * 0.6, level)
    idx = clean(np.clip(np.floor(level), 0, 8).astype(int), EVERY, 2)
    out = cold_ramps()[s.mat, idx]
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def backdrop():
    T.LEAN[0] = None
    s = Close(0)
    draw_land(s)
    # A last soft shade of the house on nothing: the wall starts where the sky ends.
    draw_house(s)
    return s


def picture(room, tilt=0, face=0, smoke=0):
    """room is backdrop() with his body; smoke None leaves the air clear."""
    s = copy.deepcopy(room)
    turn = TILTS[tilt]
    draw_head(s, FACES[face])
    draw_arms(s, turn)
    draw_palms(s, turn)
    pic = draw_lamp(shade(s), turn)
    h = Close(0)
    draw_fingers(h, turn)
    m = h.own == 99
    # The fingers' own small shade on the iron.
    dark = (move(m, 2, 1) | move(m, 1, 1)) & ~m & (np.abs(lamp_parts(turn)[0]) < 30) & (lamp_parts(turn)[1] < 123)
    pic[dark] = (pic[dark] * 0.55).astype(np.uint8)
    pic[m] = shade(h)[m]
    return pic if smoke is None else draw_smoke(pic, smoke, turn)


def check(info):
    """Lay every pairing of cells on the still and hold it against the picture painted whole."""
    load = lambda f: np.array(Image.open(OUT / f).convert("RGBA")).astype(int)  # noqa: E731
    still = load(f"{ART}.png")

    def lay(pic, name, i, row=0):
        q = info[name]
        w, h = q["cell"]
        c = load(q["file"])[row * h : (row + 1) * h, i * w : (i + 1) * w]
        under = pic[q["y"] : q["y"] + h, q["x"] : q["x"] + w]
        under[c[:, :, 3] > 0] = c[c[:, :, 3] > 0]

    room = backdrop()
    draw_body(room)
    for t, f, k in ((0, 0, 0), (1, 1, 2), (2, 2, 3)):
        pic = still.copy()
        lay(pic, "tilt", t)
        lay(pic, "face", f)
        lay(pic, "smoke", k, t)
        off = int((pic[:, :, :3] != picture(room, t, f, k)).any(2).sum())
        print("tilt", t, "face", f, "smoke", k, "pixels off:", off)
        assert off == 0


def build(room):
    """The still and its strips. Every cell is opaque where any cell of its strip differs."""
    bare = [picture(room, i, 0, None) for i in range(3)]
    looks = [bare[0]] + [picture(room, 0, i, None) for i in (1, 2)]
    still = draw_smoke(bare[0], 0, TILTS[0])
    tx, ty, tilt_px, tilt = K.cells(bare)
    fx, fy, face_px, faces = K.cells(looks)
    assert not (tilt_px & face_px).any(), "the lamp and the face share pixels"
    air = [[draw_smoke(bare[i], k, TILTS[i]) for k in range(4)] for i in range(3)]
    smoke_px = np.any([(a != bare[i]).any(2) for i in range(3) for a in air[i]], 0)
    assert not (smoke_px & face_px).any(), "the smoke crosses the face"
    ys, xs = np.nonzero(smoke_px)
    box = np.s_[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    smoke = [[(np.dstack([p, np.full((H, W), 255, np.uint8)]) * smoke_px[:, :, None])[box].astype(np.uint8) for p in r] for r in air]
    Image.fromarray(still).save(OUT / f"{ART}.png")
    info = {
        "picture": f"{ART}.png", "size": [W, H], "layers": ["tilt", "face", "smoke"],
        "note": "Paste each cell at its x and y, in the order of layers; clear pixels leave what is under them. Cells abut: cell n starts at n * cell width, row r at r * cell height. All strips at 0 are the still itself.",
        "tilt": {
            "file": f"{ART}-tilt.png", "cell": T.sheet([tilt], OUT / f"{ART}-tilt.png"), "x": tx, "y": ty, "cells": 3, "rest": 0, "degrees": list(TILTS), "fps": 5, "order": [0, 0, 0, 0, 1, 2, 2, 2, 2, 2, 1, 0, 0, 0, 0, 0, 0, 0],
            "note": "Lamp, hands and sleeves. The lamp is righted and leaned back; the oil stays level. The smoke's row must be the cell shown here.",
        },
        "face": {
            "file": f"{ART}-face.png", "cell": T.sheet([faces], OUT / f"{ART}-face.png"), "x": fx, "y": fy, "cells": 3, "rest": 0, "names": ["into the lamp", "shut", "to the road"],
            "keys": [[0.0, 0], [1.7, 1], [1.83, 0], [4.1, 1], [4.23, 2]],
            "note": "keys are [second, cell], each held until the next. He blinks once, and on the second blink looks up, past the lamp, to the road, and stays there.",
        },
        "smoke": {
            "file": f"{ART}-smoke.png", "cell": T.sheet(smoke, OUT / f"{ART}-smoke.png"), "x": int(xs.min()), "y": int(ys.min()), "cells": 4, "rows": 3, "rest": 0, "fps": 4, "order": [0, 1, 2, 3],
            "note": "Row = the tilt cell shown, column = frame. The still has frame 0 in it. The frames loop.",
        },
    }
    strip = Image.new("RGBA", (WIDE[2] * 4, WIDE[3]))
    for k in range(4):
        strip.paste(wide_smoke(k), (k * WIDE[2], 0))
    strip.save(OUT / "first-out-smoke.png")
    info["wide_smoke"] = {
        "file": "first-out-smoke.png", "cell": list(WIDE[2:]), "at": list(WIDE[:2]), "cells": 4, "fps": 4, "order": [0, 1, 2, 3],
        "note": "For the wide view before the hands: over doorsill.png and road-lamp.png once the flame is gone. Soft: blend, do not cut. The cells loop.",
    }
    K.save_json(f"{ART}.json", info)
    check(info)


def main():
    names = [f"{ART}{q}" for q in (".png", "-tilt.png", "-face.png", "-smoke.png", ".json")] + ["first-out-smoke.png"]
    draft = "--draft" in sys.argv
    if not draft and any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    room = backdrop()
    draw_body(room)
    if draft:
        i = sys.argv.index("--draft")
        Image.fromarray(picture(room, *(int(a) for a in sys.argv[i + 2 : i + 5]))).save(sys.argv[i + 1])
        return
    build(room)


if __name__ == "__main__":
    main()

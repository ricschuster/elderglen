"""Paint the village hall at evening, old and mended (note 151): shot hall-mended.

One hall, house twelve, painted four times: old, then with its roof, its windows and its door made
good. Every pixel is a material and a step on that material's ramp first; the light of the lamp,
the windows and the door comes after, and falls along the courses, the reed and the ruts.
The overlays are what changed between one stage and the next, so laid on in order they end in the
new picture to the pixel.

Writes art-source/film/pictures/hall-mended*.png and hall-mended.json. Refuses to overwrite them without --force.
"""

import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

import paint_arrival as farm
import paint_bridge_people as pbp
import paint_farm_year as farm_year
from title_common import clean, noise1, noise2, rgb

OUT = farm.OUT
W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
XS = np.arange(W)
cols = farm.cols

# ---------------------------------------------------------------- colours: each by dusk and by lamp

DAY = {
    **{k: farm.BASE[k] for k in ("cob", "old", "new", "wood", "pale")},
    "shutter": cols("14283a 1e3a48 2f5c66 4b8184 7aa9a0 aacdb8"),
    "stone": farm.pb.LIGHTS["spring"]["stone"][:6],
    "earth": cols("5a3d34 7c5640 9c7350 b88f64 d0aa7c e4c698"),
    "grass": cols("0c3f36 1a5a38 35783a 5a9640 86b04c b4c764"),
    "moss": cols("12463a 25603a 45803c 6f9a42 98b050 c0c96c"),
    "leaf": cols("0a3a34 145038 2a6c3a 4d8a40 7aa648 a8bf5a"),
    "iron": cols("16182a 24283e 3a4058 565e78 7c86a0 a8b2c4"),
    "sail": cols("5c4a50 86706a ac9580 ccb894 e4d4ac f6ebc8"),
}
NAMES = {k: i for i, k in enumerate(DAY)}
COOL, WARM = [], []
for _c in DAY.values():
    _c = _c.astype(float)
    COOL.append(np.clip(_c * (0.47, 0.43, 0.60) + (13, 10, 34), 0, 255))
    WARM.append(np.clip(_c * (1.04, 0.80, 0.50) + (22, 8, 2), 0, 255))
COOL[list(DAY).index("new")] = cols("2a1c38 452d42 674644 85604c a37d57 bd9b6e").astype(float)  # fresh reed still holds the day
COOL, WARM = np.array(COOL), np.array(WARM)
SKY = cols("1d2148 292b5a 3b376c 56477b 7a567f a36a7c ca856f e8a56e f7c886")
FIRE = cols("6b2a1c 9a4a22 cc7628 eea23e fcc763 ffe493 fff6cf")

# ---------------------------------------------------------------- the hall's measures

X0, X1, EAVE, FOOT = 84, 556, 190, 268
RIDGE, R0, R1 = 78, 128, 512
SILL = 243
POSTS = (84, 139, 195, 247, 288, 360, 408, 463, 516, 551)
WINDOWS = ((98, "two hats"), (153, "dish"), (421, "toast"), (475, "pot"))
WIN_Y, WIN_W, WIN_H = 204, 29, 31
DOOR = (299, 197, 52)  # left, top, width
LAMP = (376, 212)


class Hall:
    def __init__(self):
        self.mat = np.full((H, W), -1)
        self.lvl = np.zeros((H, W))
        self.fix = np.zeros((H, W, 3), np.uint8)
        self.glow = np.zeros((H, W))

    def lay(self, m, name, lvl):
        lvl = np.broadcast_to(np.asarray(lvl, float), (H, W))
        self.mat[m] = NAMES[name]
        self.lvl[m] = lvl[m]

    def flat(self, m, colour):
        self.mat[m] = -1
        self.fix[m] = colour if np.ndim(colour) == 1 else colour[m]

    def put(self, x, y, name, lvl):
        x, y = math.floor(x), math.floor(y)
        if 0 <= x < W and 0 <= y < H:
            self.mat[y, x], self.lvl[y, x] = NAMES[name], lvl

    def dot(self, x, y, c):
        x, y = math.floor(x), math.floor(y)
        if 0 <= x < W and 0 <= y < H:
            self.mat[y, x], self.fix[y, x] = -1, c

    def timber(self, pts, tone, seed, along="y", name="wood"):
        m = poly(pts)
        n = noise2(H, W, *((13, 1.8) if along == "y" else (1.8, 13)), seed)
        axis = 1 if along == "y" else 0
        self.lay(m, name, tone + 0.8 * n + 0.8 * (m & ~np.roll(m, 1, axis)) - 1.0 * (m & ~np.roll(m, -1, axis)))
        return m

    def picture(self):
        a = np.clip(self.glow, 0, 1)
        grain = 0.10 * noise2(H, W, 2, 7, 11) + 0.08 * noise2(H, W, 5, 3, 12)
        a = np.where(a > 0.03, a + grain * np.minimum(1, a * 3), 0)
        m = self.mat >= 0
        idx = clean(np.clip(np.floor(self.lvl + 1.7 * a + 0.5), 0, 5).astype(int), m, 1)
        step = clean(np.clip(np.floor(a * 5.4), 0, 4).astype(int), m, 3)[..., None] / 4
        mat = np.maximum(self.mat, 0)
        out = COOL[mat, idx] * (1 - step) + WARM[mat, idx] * step
        out = np.where(m[..., None], out, self.fix)
        return np.uint8(np.clip(out, 0, 255))


def poly(pts):
    im = Image.new("L", (W * 3, H * 3))
    ImageDraw.Draw(im).polygon([(x * 3, y * 3) for x, y in pts], fill=1)
    return np.array(im).reshape(H, 3, W, 3).sum((1, 3)) >= 5


def n1(cell, seed):
    return noise1(W, cell, seed)[None, :]


def box(x, y, w, h):
    return (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + h)


# ---------------------------------------------------------------- sky and village behind


def draw_sky(s):
    v = np.interp(YY, [0, 50, 100, 150, 190, 215], [0.2, 1.3, 2.9, 4.8, 6.6, 7.8])
    v = v + 1.5 * np.exp(-(((XX - 590) / 180) ** 2) - ((YY - 180) / 60) ** 2) - 0.9 * np.clip((240 - XX) / 240, 0, 1)
    v = v + 0.42 * noise2(H, W, 5, 90, 21) + 0.18 * noise2(H, W, 3, 30, 22)
    idx = clean(np.clip(np.floor(v), 0, 8).astype(int), np.ones((H, W), bool), 3)
    s.fix[:] = SKY[idx]
    for cx, cy, wide, high, tone in ((120, 46, 190, 5, 0), (330, 30, 150, 4, 0), (560, 96, 170, 6, 1), (40, 104, 150, 5, 1), (610, 132, 120, 4, 2)):
        # Banks of different thickness that sag and rise along one drift, thin out and break off.
        up, low, way, gap = noise1(W, 13, cx), noise1(W, 21, cx + 1), noise1(W, 46, cx + 2), noise1(W, 8, cx + 5)
        for x in range(max(0, cx - wide // 2), min(W, cx + wide // 2)):
            t = 1 - ((x - cx) / (wide / 2)) ** 2
            thick = high * 2.3 * t * (0.42 + 0.75 * low[x]) + 0.8 * up[x] * t
            if thick < 0.9:
                continue
            base = cy + 3.0 * way[x] - (x - cx) * 0.018
            a, b = round(base - thick * 0.72), round(base + thick * 0.28)
            for y in range(a, b + 1):
                deep = (thick > 3.4) + (thick > 6) + (gap[x] > 0.45)  # the last light catches the full parts from below
                lit = y > b - deep and thick > 3.4 and gap[x] > -0.3
                s.dot(x, y, cols("7d567c c37a74 f0ac76")[tone] if lit else cols("332f62 5b4878 8a5a7c")[tone])
    r = np.random.default_rng(23)
    seen = []
    for _ in range(90):
        x, y = int(r.integers(4, 636)), int(80 * r.random() ** 1.6)
        if any(abs(x - a) + abs(y - b) < 26 for a, b in seen):
            continue
        seen.append((x, y))
        s.dot(x, y, cols("7d80b0 b9bcdc f0ecf0")[int(r.integers(0, 3))])


def draw_village(s):
    """Hills, trees, and three neighbours' roofs, none of them level with another."""
    for pts, seed, c, d in (
        ([(0, 158), (90, 140), (170, 152), (420, 150), (540, 134), (640, 146)], 31, "4a4270", "5d4f7c"),
        ([(0, 190), (60, 180), (110, 192), (520, 186), (580, 176), (640, 184)], 32, "2f3258", "3c3b64"),
    ):
        top = farm.pb.ridge(pts, 1.4, seed)[None, :] + 1.6 * np.abs(n1(3.4, seed + 3))
        m = YY >= top
        s.flat(m, rgb(c))
        s.fix[m & ((YY < top + 2) | (noise2(H, W, 5, 30, seed + 5) > 0.35))] = rgb(d)
    ground = YY >= 214 + 2 * n1(30, 33)
    s.lay(ground, "grass", 2.2 + 0.7 * noise2(H, W, 5, 40, 34) - 0.4)
    for x, y, w, wall, roof, lit in ((16, 226, 52, 16, 24, ((10, 1), (32, 0))), (594, 222, 58, 17, 26, ((12, 0), (38, 1)))):
        s.lay(box(x, y - wall, w, wall), "cob", 2.0 + 0.5 * noise2(H, W, 5, 9, x))
        t = np.clip((y - wall - YY + 4) / roof, 0, 1)
        half = (w / 2 + 5) * (1 - 0.42 * t**1.6)
        m = (np.abs(XX - x - w / 2) < half) & (YY > y - wall - roof) & (YY <= y - wall + 3)
        s.lay(m, "old", 2.4 + 0.8 * noise2(H, W, 9, 1.8, x + 1) + 0.8 * t - 1.0 * (XX > x + w * 0.7) - 1.3 * (YY > y - wall + 1))
        for dx, on in lit:
            for i in range(7):
                for j in range(8):
                    s.dot(x + dx + i, y - wall + 5 + j, FIRE[4 - (j < 2) - (i in (0, 6))] if on and i != 3 and j != 4 else rgb("2a2038"))
    tree(s, 604, 262, 150, 61)
    tree(s, 30, 266, 118, 62)


def tree(s, x, y, tall, seed):
    r = np.random.default_rng(seed)
    s.timber([(x - 5, y + 2), (x - 3, y - tall * 0.5), (x + 3, y - tall * 0.5), (x + 6, y + 2)], 1.8, seed)
    rag = noise2(H, W, 2.4, 3.6, seed + 1)
    spots = []
    for _ in range(56):
        a, d = r.uniform(0, 2 * math.pi), r.uniform(0, 1) ** 0.6
        spots.append((x + math.cos(a) * d * tall * 0.3, y - tall * 0.66 + math.sin(a) * d * tall * 0.27))
    for a, b in sorted(spots, key=lambda q: -q[1]):
        size = tall * r.uniform(0.06, 0.1)
        u, v = (XX - a) / (size * 1.35), (YY - b) / size
        m = u * u + v * v + 0.6 * rag < 1
        lit = 1.5 + 0.5 * u - 0.6 * v + 1.1 * (a - x) / (tall * 0.3) * (1 if x < 300 else 0.5) - 0.9 * (b - y + tall * 0.66) / (tall * 0.27) + 0.6 * rag
        s.lay(m, "leaf", np.clip(lit, 0, 4))


# ---------------------------------------------------------------- the square


def draw_square(s):
    top = 262 + 3 * n1(24, 41)
    s.lay(YY >= top, "grass", 2.6 + 0.8 * farm.deep_noise(12, 42, 5) + 0.5 * farm.deep_noise(5, 43, 5) - 0.8 * np.clip((YY - 330) / 30, 0, 1))
    wob = noise2(H, W, 4, 12, 44) + 0.5 * noise2(H, W, 2, 4, 45)
    u = ((XX - 320) / np.interp(YY, [262, 300, 360], [286, 330, 400])) ** 2 + ((YY - 312) / 56) ** 2 + 0.10 * wob
    m = (u < 1) & (YY >= top)
    v = 2.5 + 0.8 * farm.deep_noise(8, 46, 9) + 0.45 * farm.deep_noise(3, 47, 7) - 0.8 * (u > 0.93)
    s.lay(m, "earth", v)
    # Ruts, where carts have come round to the door for five hundred years.
    for a, seed in ((0.40, 48), (0.52, 49)):
        e = ((XX - 330) / 420) ** 2 + ((YY - 392) / 100) ** 2
        line = np.abs(np.sqrt(e) - (0.62 + a * 0.55) + 0.012 * noise2(H, W, 6, 40, seed))
        s.lvl[m & (line < 0.013)] -= 1.1
        s.lvl[m & (line >= 0.013) & (line < 0.022) & (YY > 270)] += 0.6
    r = np.random.default_rng(50)
    for _ in range(46):  # pebbles
        x, y = int(r.integers(20, 620)), int(r.integers(282, 352))
        if s.mat[y, x] == NAMES["earth"]:
            w = int(r.integers(2, 5))
            for i in range(w):
                s.put(x + i, y, "stone", 3.6)
                s.put(x + i, y + 1, "earth", 1)
    # Paving before the door, worn hollow.
    for j, (y, h) in enumerate(((268, 5), (273, 6), (279, 7))):
        x = 284 - j * 7
        while x < 366 + j * 7:
            w = int(r.integers(11, 21))
            for q in range(h):
                for i in range(w):
                    if (i in (0, w - 2) and q in (0, h - 2)) or i == w - 1 or q == h - 1:
                        s.put(x + i, y + q, "earth", 0.8)
                    else:
                        s.put(x + i, y + q, "stone", 2.6 + (q == 0) * 0.9 + 0.7 * math.sin(x * 3.3 + j))
            x += w
    for _ in range(150):  # tufts at the edges
        x, y = int(r.integers(0, W - 4)), int(r.integers(266, 350))
        if s.mat[y, x] == NAMES["grass"]:
            tuft(s, x, y, int(3 + (y - 260) / 14 + r.integers(0, 3)), r, "grass", 2.4)


def tuft(s, x, y, tall, r, name, tone):
    n = 3 + tall // 4
    for k in range(n):
        side = (k + 0.5) / n - 0.5
        high = tall * r.uniform(0.6, 1.1)
        for i in range(int(high) + 1):
            t = i / max(1, high)
            s.put(x + side * n * 0.9 + (0.2 + side) * high * t * t, y - i, name, tone - 1 + 2 * t)


# ---------------------------------------------------------------- the walls


def stones(s, m, seed, tone=2.6, wide=13, high=8):
    r = np.random.default_rng(seed)
    ys, xs = np.nonzero(m)
    s.lay(m, "stone", 0)
    worn = noise2(H, W, 3, 6, seed + 1)
    y = ys.min()
    while y <= ys.max():
        h, x = int(r.integers(high - 2, high + 2)), xs.min() - int(r.integers(0, wide))
        while x <= xs.max():
            w, t = int(r.integers(wide // 2 + 1, wide + 6)), tone + r.choice([-0.8, -0.3, 0, 0.3, 0.8])
            for j in range(h - 1):
                for i in range(w - 1):
                    if i in (0, w - 2) and j in (0, h - 2):
                        continue
                    px, py = x + i, y + j
                    if 0 <= px < W and 0 <= py < H and m[py, px]:
                        s.lvl[py, px] = t + 0.9 * (j == 0) - 0.8 * (j == h - 2) - 0.5 * (i == w - 2) + 0.5 * worn[py, px]
            x += w
        y += h


def draw_walls(s, st):
    wall = box(X0, EAVE - 14, X1 - X0, FOOT - EAVE + 14)
    v = 3.0 + 0.6 * noise2(H, W, 9, 17, 71) + 0.4 * noise2(H, W, 4, 5, 72)
    s.lay(wall, "cob", v)
    if not st["windows"]:  # bare laths and stones where the plaster fell
        gone = noise2(H, W, 7, 10, 73) + 0.5 * noise2(H, W, 3, 4, 74)
        for cx, cy, a, b in ((216, 226, 13, 11), (452, 236, 9, 8), (535, 212, 9, 13)):
            m = wall & (((XX - cx) / a) ** 2 + ((YY - cy) / b) ** 2 + 0.4 * gone < 1)
            s.lay(m, "wood", np.where((YY + (XX // 9) % 2) % 4 < 1, 0.2, 2.2 + 0.6 * noise2(H, W, 2, 9, 75)))
            s.lvl[wall & np.roll(m, 1, 0) & ~m] = 4
        for x, y, n in ((130, 198, 26), (266, 200, 34), (398, 214, 22)):
            for i in range(n):
                x += 0.9 * math.sin(i * 1.7 + n)
                s.put(x, y + i, "cob", 1.2)
    stones(s, box(X0 - 3, SILL + 4, X1 - X0 + 6, FOOT - SILL - 4), 76)
    s.timber([(X0 - 4, SILL - 1), (X1 + 4, SILL - 1), (X1 + 4, SILL + 5), (X0 - 4, SILL + 5)], 2.7, 77, "x")
    s.timber([(X0 - 2, EAVE + 2), (X1 + 2, EAVE + 2), (X1 + 2, EAVE + 8), (X0 - 2, EAVE + 8)], 2.4, 78, "x")
    for i, x in enumerate(POSTS):
        s.timber([(x, EAVE + 4), (x + 6, EAVE + 4), (x + 6, SILL), (x, SILL)], 2.7 - 0.3 * (i % 3 == 1), 80 + i)
    for i, (a, b, c, d) in enumerate(((201, 206, 214, SILL), (247, 206, 234, SILL), (516, 206, 500, 206), (522, 210, 541, SILL), (366, SILL, 380, SILL))):
        if i in (0, 1, 3):
            s.timber([(a, b), (a + (5 if c > a else -5) * 0, b + 8), (c, d), (c + 7, d), (a + (3 if c > a else 6), b - 2)], 2.4, 95 + i)
    # The eave's shade.
    for deep, by in ((9, 0.8), (5, 0.9)):
        s.lvl[wall & (YY < EAVE + 7 + deep + 1.2 * n1(5, 99))] -= by


def bench(s):
    s.timber([(202, 252), (242, 252), (242, 256), (202, 256)], 3.0, 101, "x")
    for x in (205, 235):
        s.timber([(x, 256), (x + 4, 256), (x + 4, 270), (x, 270)], 2.0, x)


def draw_window(s, x, scene, st, boarded, dim):
    y, w, h = WIN_Y, WIN_W, WIN_H
    s.timber([(x - 4, y - 5), (x + w + 4, y - 5), (x + w + 4, y), (x - 4, y)], 3.0, x + 1, "x")
    s.timber([(x - 4, y), (x, y), (x, y + h), (x - 4, y + h)], 2.8, x + 2)
    s.timber([(x + w, y), (x + w + 4, y), (x + w + 4, y + h), (x + w, y + h)], 2.0, x + 3)
    inside = box(x, y, w, h)
    if st["windows"]:
        supper(s, x, y, w, h, scene)
    else:
        v = np.clip(1 + ((XX - x - (YY - y) * 0.7) % 19 < 6) * 1.0 + 0.5 * noise2(H, W, 4, 4, x), 0, 3).astype(int)
        s.flat(inside, cols("181830 24284a 34406a 4a5a86")[v])
        if dim:  # somebody is in, with one candle
            candle_window(s, x, y, w, h, inside)
    for a in (14,) if st["windows"] else (9, 19):
        for j in range(h):
            s.put(x + a, y + j, "wood", 1.4)
    for i in range(w):
        s.put(x + i, y + 11, "wood", 1.6)
    s.timber([(x - 6, y + h), (x + w + 6, y + h), (x + w + 6, y + h + 4), (x - 6, y + h + 4)], 3.2, x + 4, "x")
    if boarded:
        for k, (dy, lean, tone) in enumerate(((3, 0.10, 3.0), (12, -0.13, 2.4), (22, 0.05, 3.3))):
            a, b = x - 5 - k % 2 * 2, x + w + 5 + (k == 1) * 3
            mid = (a + b) / 2
            s.timber([(a, y + dy + (a - mid) * lean), (b, y + dy + (b - mid) * lean), (b, y + dy + 7 + (b - mid) * lean), (a, y + dy + 7 + (a - mid) * lean)], tone, x + 7 + k, "x", "pale" if k == 2 else "wood")
            for nx in (a + 2, b - 3):
                s.put(nx, y + dy + 3 + (nx - mid) * lean, "iron", 4)
    if st["windows"]:  # shutters, open, in the valley's green blue
        for x0 in (x - 15, x + w + 4):
            m = s.timber([(x0, y - 1), (x0 + 11, y - 1), (x0 + 11, y + h + 1), (x0, y + h + 1)], 2.6, x0, "y", "shutter")
            for yy in (y + 5, y + h - 6):
                s.lvl[m & (YY >= yy) & (YY < yy + 2)] -= 1.0
            for j in range(3):  # a hole cut like a leaf
                for i in range(-1 + (j != 1), 2 - (j != 1)):
                    s.dot(x0 + 5 + i, y + 11 + j, rgb("2a2038"))


CANDLE = (14, 17)  # where its flame stands in the old window


def candle_window(s, x, y, w, h, inside):
    """One candle on a table by the window. Its light is caught pane by pane, and on the table."""
    i, j = XX - x, YY - y
    fx, fy = CANDLE
    pane = np.select([i < 9, i < 19], [0, 1], 2) + 3 * (j > 11)
    seen = np.array([-0.75, 0.1, -1.1, 0.0, 0.7, -0.35])[np.clip(pane, 0, 5)]  # old glass: no pane is like the next
    v = 2.5 + seen - np.hypot((i - fx) / 7.5, (j - fy) / 8.5) * 1.35
    v = v + 0.7 * noise2(H, W, 7, 2.6, 91) + 0.5 * (((i + j * 0.6) % 11) < 2.4)
    tone = cols("241c36 3c2234 5e2c2c 8a4526 b4682c")
    m = inside & (v > 0.2)
    s.flat(m, tone[clean(np.clip(np.floor(v), 0, 4).astype(int), m, 2)])
    table = inside & (j >= h - 4)
    reach = 4.3 - np.abs(i - fx) * 0.30 + 0.5 * noise2(H, W, 1.5, 4, 92) - 1.6 * (j > h - 4)
    s.flat(table, tone[np.clip(np.floor(reach), 0, 4).astype(int)])
    # A jug and the back of a chair, dark against it.
    for a, b, ww, hh in ((22, h - 10, 5, 7), (23, h - 12, 3, 2), (27, h - 9, 1, 4), (2, h - 15, 1, 12), (6, h - 15, 1, 12), (2, h - 14, 5, 2), (2, h - 9, 5, 1)):
        s.flat(inside & (i >= a) & (i < a + ww) & (j >= b) & (j < b + hh), rgb("2a1a2c"))
    for q in range(5):
        s.dot(x + 22, y + h - 9 + q, rgb("8a4526"))
        s.dot(x + 6, y + h - 12 + q, rgb("6b2a1c"))
    # Dish, stump and flame.
    for a in range(-3, 5):
        s.dot(x + fx + a, y + h - 5, FIRE[2 if a in (-3, 4) else 3])
    for q in range(fy + 4, h - 5):
        s.dot(x + fx, y + q, rgb("fff0c0") if q < fy + 8 else FIRE[4])
        s.dot(x + fx + 1, y + q, FIRE[4] if q < fy + 8 else FIRE[3])
    for q, row in enumerate((".a..", ".ba.", ".bb.", "acba", "accb", ".cb.", ".w..")):
        for a, c in enumerate(row):
            if c != ".":
                s.dot(x + fx - 1 + a, y + fy - 3 + q, {"a": FIRE[3], "b": FIRE[4], "c": FIRE[6], "w": rgb("5a2a24")}[c])


def supper(s, x, y, w, h, scene):
    """What the window shows: warm air, and people sitting down to eat."""
    i, j = XX - x, YY - y
    v = 4.6 - 2.2 * np.hypot((i - w * 0.5) / w, (j - h * 0.55) / h) + 0.35 * noise2(H, W, 6, 6, x)
    m = box(x, y, w, h)
    idx = clean(np.clip(np.floor(v), 2, 5).astype(int), m, 2)
    s.flat(m, FIRE[idx])
    dark, mid, brown = rgb("5a2a24"), rgb("8a4526"), rgb("b4682c")

    def blot(cx, cy, rx, ry, c):
        s.flat(m & (((i - cx) / rx) ** 2 + ((j - cy) / ry) ** 2 < 1), c)

    def bar(a, b, ww, hh, c):
        s.flat(m & (i >= a) & (i < a + ww) & (j >= b) & (j < b + hh), c)

    def person(cx, cy, hat=False, size=1.0, c=dark):
        blot(cx, cy, 2.7 * size, 3.1 * size, c)
        blot(cx, cy + 9 * size, 5.2 * size, 6 * size, c)
        if hat:
            blot(cx, cy - 1.8 * size, 5.4 * size, 1.5, c)
            blot(cx, cy - 3.2 * size, 2.9 * size, 2.6 * size, c)

    def candle(cx, cy):
        bar(cx, cy, 2, 5, rgb("fff0c0"))
        s.flat(m & (((i - cx - 0.5) / 2.2) ** 2 + ((j - cy + 2.4) / 3.4) ** 2 < 1), FIRE[6])

    def steam(cx, cy):
        for q in range(7):
            for k in (0, 3):
                s.flat(m & (i == cx + k + (q // 2) % 2) & (j == cy - q - k % 2), FIRE[6])

    def mug(cx, cy, c):
        bar(cx, cy, 4, 4, c)
        bar(cx, cy - 1, 4, 1, rgb("fff0c0"))

    if scene == "two hats":
        bar(0, 3, w, 1, brown)
        for a in (4, 9, 20, 25):
            blot(a, 5.4, 1.8, 2.0, brown)
        person(6, 16, True)
        person(23, 17, True, 0.9, mid)
        bar(0, 26, w, 5, mid)
        candle(11, 20)
        bar(17, 25, 6, 1, rgb("fff0c0"))
    elif scene == "dish":  # somebody carries it in, somebody small cannot wait
        person(7, 10, False, 1.1)
        bar(9, 17, 8, 3, dark)
        blot(19, 17.5, 5.4, 2.6, mid)
        steam(17, 13)
        person(23.5, 25, True, 0.85, dark)
        bar(0, 28, w, 3, mid)
    elif scene == "toast":
        person(4.5, 15, False, 1.0)
        person(24, 16, True, 0.95, mid)
        bar(8, 15, 2, 7, dark)
        mug(8, 11, dark)
        bar(19, 15, 2, 7, mid)
        mug(17, 11, mid)
        bar(0, 26, w, 5, dark)
        for a in (6, 18):
            bar(a, 25, 5, 1, rgb("fff0c0"))
    else:
        bar(7, 0, 1, 12, dark)
        blot(7.5, 17, 5.6, 5, dark)
        bar(1, 12, 13, 2, dark)
        steam(4, 9)
        person(23, 11, False, 1.1, mid)
        bar(12, 13, 9, 2, mid)
        blot(23, 6.6, 3.4, 2, mid)
        bar(0, 28, w, 3, dark)


def draw_door(s, st):
    x, y, w = DOOR
    m = box(x, y, w, FOOT - y)
    s.flat(m, rgb("120f22"))
    if st["door"]:
        # One leaf stands open: the room, the fire at its far end, the table with its cloth.
        v = 3.4 - 1.9 * np.hypot((XX - x - 14) / 26, (YY - y - 40) / 44) + 0.4 * noise2(H, W, 8, 5, 121) + 1.0 * (YY > FOOT - 14)
        inner = box(x, y, 27, FOOT - y)
        s.flat(inner, FIRE[clean(np.clip(np.floor(v), 0, 4).astype(int), inner, 2)])
        s.flat(inner & (YY < y + 6), rgb("5a2a24"))
        s.flat(inner & (np.abs(XX - x - 13) < 9) & (YY > y + 30) & (YY < y + 50), rgb("6b2a1c"))  # hearth
        for cx, tall, wide in ((10, 9, 3.4), (15, 13, 3.8), (19, 8, 3.0)):  # flames
            for k, z in ((4, 1.0), (5, 0.66), (6, 0.36)):
                rise = np.clip((y + 49 - YY) / (tall * z), 0, 1)
                s.flat(inner & (np.abs(XX - x - cx - 1.6 * rise * np.sin(rise * 3)) < wide * z * (1 - rise**1.5)) & (YY < y + 49), FIRE[k])
        s.flat(inner & (YY >= y + 49) & (YY < y + 51) & (XX > x + 1), rgb("5a2a24"))
        s.flat(inner & (YY >= y + 52) & (YY < y + 58) & (XX > x + 2), rgb("ffe9b8"))
        s.flat(inner & (YY == y + 57) & (XX > x + 2), rgb("e8b878"))
        s.flat(inner & (YY >= y + 58) & (XX > x + 18) & (XX < x + 21), rgb("8a4526"))
        s.flat(inner & (YY >= y + 58) & (YY < y + 60) & (XX > x + 2), rgb("a85c26"))
        cx, cy = x + 21, y + 37  # one guest in a hat has his back to us
        s.flat(inner & (((XX - cx) / 3.2) ** 2 + ((YY - cy) / 3.8) ** 2 < 1), rgb("4a2024"))
        s.flat(inner & (((XX - cx) / 6.2) ** 2 + ((YY - cy - 12) / 8.4) ** 2 < 1) & (YY < y + 53), rgb("4a2024"))
        s.flat(inner & (((XX - cx) / 6.8) ** 2 + ((YY - cy + 2) / 1.7) ** 2 < 1), rgb("6b3420"))
        s.flat(inner & (((XX - cx) / 3.6) ** 2 + ((YY - cy + 4) / 3.2) ** 2 < 1), rgb("6b3420"))
        for dx in (7, 12):  # a plate for him, and one more
            s.flat(inner & (np.abs(XX - x - dx) < 2) & (YY == y + 53), rgb("b4682c"))
        leaves = [(x + 27, 0.0)]
        s.timber([(x - 1, y), (x + 4, y + 3), (x + 4, FOOT + 1), (x - 1, FOOT)], 2.0, 131)  # the open leaf, edge on
    else:
        leaves = [(x + 1, 0.055), (x + 27, 0.0)]
    for n, (a, lean) in enumerate(leaves):
        for k in range(4):
            b = a + k * 6.2
            drop = 5 if lean else 0
            if not st["door"] and n == 1 and k == 2:
                pts = [(b, y + 1), (b + 6.2, y + 1), (b + 6.2, FOOT - 17), (b + 3, FOOT - 11), (b, FOOT - 14)]  # broken off short
            else:
                pts = [(b + lean * 70, y + 1 + drop - k * lean * 9), (b + 6.2 + lean * 70, y + 1 + drop - (k + 1) * lean * 9), (b + 6.2, FOOT), (b, FOOT)]
            s.timber(pts, (2.8 if st["door"] else 2.1) + 0.35 * (k % 2), 141 + n * 5 + k)
        for yy in (y + 14, y + 52):
            q = lean * (FOOT - yy)
            s.timber([(a + q, yy + (3 if lean else 0)), (a + 24 + q, yy), (a + 24 + q, yy + 3), (a + q, yy + 3 + (3 if lean else 0))], 2.6, 151 + n, "x", "iron")
    if not st["door"]:
        s.timber([(x + 28, y + 24), (x + 51, y + 40), (x + 51, y + 47), (x + 28, y + 31)], 3.2, 161, "x", "pale")
    for i, j, q in ((0, 0, 5), (1, 0, 4), (-1, 1, 4), (2, 1, 3), (-1, 2, 3), (2, 2, 2), (0, 3, 3), (1, 3, 2)):
        s.put(x + 31 + i, y + 36 + j, "iron", q)
    s.timber([(x - 8, y - 2), (x - 1, y - 2), (x - 1, FOOT), (x - 8, FOOT)], 3.1, 171)
    s.timber([(x + w, y - 2), (x + w + 7, y - 2), (x + w + 7, FOOT), (x + w, FOOT)], 2.5, 172)
    s.timber([(x - 13, y - 9), (x + w / 2, y - 12), (x + w + 13, y - 9), (x + w + 13, y - 1), (x + w / 2, y - 3), (x - 13, y - 1)], 3.0, 173, "x")
    r = np.random.default_rng(5)
    for k in range(17):  # the notches of the years, on the post
        yy = FOOT - 8 - k * 3
        for i in range(int(r.integers(2, 5))):
            s.put(x - 7 + i, yy, "wood", 0.4)


def draw_lamp(s):
    """The road lamp of the first shot, small, on an iron arm. It burns in every stage."""
    x, y = LAMP
    s.timber([(x - 9, y - 13), (x + 9, y - 13), (x + 9, y - 11), (x - 9, y - 11)], 2.6, 181, "x", "iron")
    s.timber([(x - 9, y - 17), (x - 7, y - 17), (x - 7, y - 2), (x - 9, y - 2)], 2.6, 182, "y", "iron")
    for i, j in ((-1, -10), (0, -10), (1, -10), (-2, -9), (2, -9), (-2, -8), (2, -8), (-1, -7), (1, -7)):
        s.put(x + i, y + j, "iron", 4)
    ink = cols("14152a 262a44 414864 6e7894")
    for j in range(5):
        half = 2 + j * 1.15
        for i in range(-round(half), round(half) + 1):
            s.dot(x + i, y - 6 + j, ink[3 if i < -half * 0.3 else 2 if i < half * 0.4 else 1])
    for j in range(13):
        for i in range(-5, 6):
            e = math.hypot(i / 4.4, (j - 7.4) / 7)
            q = 6 if e < 0.42 else 5 if e < 0.7 else 4 if e < 1.0 else 3
            s.dot(x + i, y - 1 + j, ink[1 if i > 0 else 2] if abs(i) == 5 else FIRE[2] if j in (0, 12) or j == 4 and e > 0.5 else FIRE[q])
    for i in range(-6, 7):
        s.dot(x + i, y + 12, ink[3 if i < -1 else 2])
        s.dot(x + i, y + 13, ink[0])


# ---------------------------------------------------------------- the roof


def roof_shape(mended):
    xl = np.where(YY < 0, 0, 62 + (R0 - 62) * np.clip((EAVE + 6 - YY) / (EAVE + 6 - RIDGE), 0, 1) ** 1.15)
    xr = 578 - (578 - R1) * np.clip((EAVE + 6 - YY) / (EAVE + 6 - RIDGE), 0, 1) ** 1.15
    top = RIDGE + 0.8 * n1(40, 201) + 3 * np.clip(1 - np.abs(XX - R0) / 10, 0, 1) ** 2 + 3 * np.clip(1 - np.abs(XX - R1) / 10, 0, 1) ** 2
    low = EAVE + 5 + 0.7 * n1(5, 202)
    if not mended:
        top = top + 9 * np.exp(-(((XX - 236) / 40) ** 2)) + 3 * np.exp(-(((XX - 420) / 26) ** 2)) + 1.2 * n1(11, 203)
        low = low + 3 * n1(13, 204) + 1.6 * n1(3, 205) + 6 * np.exp(-(((XX - 520) / 22) ** 2))
    m = (YY >= top) & (YY <= low) & (XX >= xl) & (XX <= xr)
    return m, top, low


def draw_roof(s, st):
    good = st["roof"]
    m, top, low = roof_shape(good)
    v0, up = YY - top, low - YY
    span = EAVE - RIDGE
    lean = ((XX - 320) * 0.24 * v0 / span).astype(int)  # reed lies down the slope and out toward the hips
    pick = np.clip(XX - lean, 0, W - 1)
    fine = np.take_along_axis(noise2(H, W, 15, 1.6, 211), pick, 1)
    mid = np.take_along_axis(noise2(H, W, 20, 9, 212), pick, 1)
    v = 2.5 + 0.8 * fine + 0.6 * mid + 1.2 * np.clip(1 - v0 / span * 1.5, -0.4, 1) + 0.6 * np.clip((XX - 330) / 220, -1, 1)
    for part in (0.3, 0.55, 0.79):
        d = v0 - (span * part + 3.6 * (np.take_along_axis(np.repeat(n1(2.6, 213), H, 0), pick, 1) * 0.5 + 0.5) + 2.4 * n1(17, 214))
        v = v + 0.7 * ((d >= -3) & (d < 0)) - 1.2 * ((d >= 0) & (d < 2))
    if good:  # the ridge: a cap cut in points and sewn down with hazel
        cap = 13 + 5 * np.abs(((XX + 5) % 22) / 11 - 1)
        v = np.where(v0 < cap, v + 0.7, v)
        v = np.where((v0 >= cap) & (v0 < cap + 2), v - 1.5, v)
        cross = np.minimum((XX + v0) % 14, (XX - v0) % 14)
        v = np.where((v0 > 4) & (v0 < 11) & (cross < 1), v - 1.3, v)
        v = np.where((np.abs(v0 - 4) < 0.6) | (np.abs(v0 - 11) < 0.6), v - 1.0, v)
    v = np.where(up < 9, 1.6 + 1.1 * (n1(1.7, 215) > 0) + 0.3 * fine, v)
    v = np.where(up < 2, 0.4, v)
    v = np.where((up >= 9) & (up < 11), v + 0.8, v)
    s.lay(m, "new" if good else "old", np.clip(v + (0.35 if good else -0.2), 0, 5))
    if not good:
        moss = m & (up > 11) & (noise2(H, W, 8, 17, 221) + 0.45 * noise2(H, W, 3, 4, 222) > 0.40 + 0.0012 * np.abs(XX - 200))
        s.lay(moss, "moss", np.clip(v, 0, 4))
        # Fallen in, with the rafters showing.
        e = np.hypot((XX - 236 - 0.3 * (YY - 126)) / 34, (YY - 126) / 21) + 0.2 * noise2(H, W, 6, 7, 223) + 0.1 * noise2(H, W, 2, 3, 224)
        hole = m & (e < 1)
        s.lay(m & (e >= 1) & (e < 1.14), "old", 1.4 + 1.6 * (fine > 0))
        s.flat(hole, rgb("110e20"))
        for i in range(6):
            c = XX - 208 - 12 * i + 0.1 * (YY - 126)
            s.lay(hole & (np.abs(c) < 2.1) & ~((i == 3) & (YY > 122)), "wood", np.where(c < -0.6, 3.6, 1.8))
        for y in (116, 128, 139):
            s.lay(hole & (np.abs(YY - y - 0.05 * (XX - 236)) < 1.1) & (n1(12, y) > -0.3), "wood", 2.4)
        # Patches: a sail, boards, a door somebody could spare.
        sail = poly([(384, 118), (438, 114), (446, 152), (390, 157)])
        s.lay(sail, "sail", 2.8 + 0.8 * noise2(H, W, 12, 6, 231) - 1.4 * ~np.roll(sail, -1, 0) + 0.7 * ~np.roll(sail, 1, 1))
        for x, y in ((386, 120), (412, 117), (436, 116), (443, 150), (392, 155), (418, 153)):
            s.put(x, y, "wood", 0)
            s.put(x, y - 1, "wood", 4)
        for k in range(4):
            a = 146 + k * 9
            s.timber([(a, 150 + k % 2), (a + 8.6, 149 + k % 2), (a + 9, 176 - k % 3), (a + 0.4, 177 - k % 3)], 2.6 + 0.4 * (k % 2), 241 + k, "y", "pale" if k == 1 else "wood")
        leaf = s.timber([(476, 134), (496, 130), (505, 168), (484, 172)], 2.6, 251, "y", "shutter")
        s.lvl[leaf & ((np.abs(YY - 142 + 0.2 * (XX - 476)) < 1) | (np.abs(YY - 164 + 0.2 * (XX - 476)) < 1))] -= 1.4
        s.put(498, 150, "iron", 5)


def draw_chimney(s):
    m = box(452, 50, 23, 44)
    stones(s, m, 261, 2.8, 9, 6)
    s.lvl[m & (XX > 467)] -= 0.8
    lip = box(449, 48, 29, 6)
    stones(s, lip, 262, 3.6, 12, 7)


def draw_works(s, st):
    """Bundles of reed and new boards wait on the square, and go as the work gets done."""
    if not st["roof"]:
        for k, (x, y) in enumerate(((96, 284), (116, 285), (106, 276))):
            m = ((XX - x) / 13) ** 2 + ((YY - y) / 6) ** 2 < 1
            s.lay(m, "new", 3.0 + 0.9 * noise2(H, W, 1.5, 12, 271 + k) - 0.13 * (YY - y) * 2)
            s.lay(m & (np.abs(XX - x + 3) < 1.1), "wood", 1.5)
            s.lay(((XX - x - 11) / 2.4) ** 2 + ((YY - y) / 5) ** 2 < 1, "new", 3.8 - 1.8 * ((XX + YY) % 2))
    if not st["windows"]:
        for k in range(4):
            s.timber([(520 + k * 2, 284 - k * 3), (578 - k, 286 - k * 3), (578 - k, 289 - k * 3), (520 + k * 2, 287 - k * 3)], 3.3, 281 + k, "x", "pale")


def draw_front(s):
    r = np.random.default_rng(291)
    rise = np.interp(XS, [0, 60, 130, 200, 440, 520, 590, 640], [17, 9, -3, -14, -14, -4, 8, 18]) + 3 * noise1(W, 31, 292) + 2 * noise1(W, 7, 293)
    s.lay(YY > H - rise[None, :], "grass", 0.4 + 0.6 * noise2(H, W, 4, 12, 294))
    for x in range(W):
        if H - rise[x] < H + 1 and r.random() < 0.22:
            tuft(s, x, H - rise[x] + 2, int(r.integers(6, 14)), r, "grass", 1.0)


# ---------------------------------------------------------------- the light


def add_light(s, st):
    g = s.glow
    wall = (YY > EAVE + 4) & (YY < FOOT)
    floor = YY >= FOOT - 1
    streak = 0.18 * farm.deep_noise(4, 301, 8) + 0.10 * noise2(H, W, 2, 9, 302)
    course = 0.16 * noise2(H, W, 4, 12, 303)

    def pool(x, y, rx, ry, k):
        d = np.hypot((XX - x) / rx, (YY - y) / ry)
        return k * np.clip(1 - d + streak, 0, 1) * (d < 1.1) * floor

    def on_wall(x, y, r, k):
        d = np.hypot((XX - x) / r, (YY - y) / (r * 0.9))
        return k * np.clip(1 - d + course, 0, 1) * (d < 1.15) * wall

    lx, ly = LAMP
    g = np.maximum(g, on_wall(lx, ly + 6, 44, 1.0))
    g = np.maximum(g, pool(lx - 4, 284, 82, 26, 0.72))
    eave = (YY > EAVE - 9) & (YY <= EAVE + 12)
    g = np.maximum(g, eave * 0.6 * np.clip(1 - np.abs(XX - lx) / 40 + course, 0, 1))
    if st["windows"]:
        for x, _ in WINDOWS:
            c = x + WIN_W / 2
            side = np.sign(c - 320)
            g = np.maximum(g, on_wall(c, WIN_Y + 18, 36, 0.72))
            g = np.maximum(g, pool(c + side * 6, 290, 46, 22, 0.8))
            g = np.maximum(g, eave * 0.55 * np.clip(1 - np.abs(XX - c) / 30 + course, 0, 1))
    if st["door"]:
        x = DOOR[0] + 13
        t = np.clip((YY - FOOT) / 78, 0, 1)
        mid, half = x - 14 * t, 15 + 52 * t
        beam = np.clip((half - np.abs(XX - mid)) / (6 + 16 * t) + 1.5 * streak, 0, 1) * (1.0 - 0.72 * t + streak) * floor
        g = np.maximum(g, beam * 1.05)
        g = np.maximum(g, on_wall(x, 232, 34, 0.6))
    if not st["windows"]:  # a breath of the candle on the sill and the frame
        x = WINDOWS[2][0]
        c = x + CANDLE[0]
        sill = (YY >= WIN_Y + WIN_H) & (YY < WIN_Y + WIN_H + 4)
        g = np.maximum(g, sill * 0.62 * np.clip(1 - np.abs(XX - c) / 17 + 1.4 * course, 0, 1) * (YY < WIN_Y + WIN_H + 2))
        bars = box(x, WIN_Y, WIN_W, WIN_H)
        g = np.maximum(g, bars * 0.7 * np.clip(1 - np.hypot(XX - c, YY - WIN_Y - CANDLE[1]) / 13, 0, 1))
    s.glow = g


def stage(roof, windows, door):
    st = dict(roof=roof, windows=windows, door=door)
    s = Hall()
    draw_sky(s)
    draw_village(s)
    draw_square(s)
    draw_chimney(s)
    draw_walls(s, st)
    for i, (x, scene) in enumerate(WINDOWS):
        draw_window(s, x, scene, st, not windows and i in (1, 3), i == 2)
    bench(s)
    draw_door(s, st)
    draw_roof(s, st)
    draw_lamp(s)
    draw_works(s, st)
    draw_front(s)
    r = np.random.default_rng(311)
    for _ in range(70):  # grass along the foot of the wall
        x = r.uniform(X0 - 4, X1 + 6)
        if not 278 < x < 372:
            tuft(s, x, FOOT + r.uniform(0, 3), int(r.integers(3, 8)), r, "grass", 2.2)
    add_light(s, st)
    return s.picture()


# ---------------------------------------------------------------- the people

EVENING = pbp.Light("spring", (24, 20, 46), (214, 176, 170), (0.7, -0.7), (0.12, 0.42, 0.72, 1.0), (0.14, 0.3, 0.46), (92, 80, 132), 0.42, 0.08, rim=(255, 186, 104), cast=(24, 20, 48), dark=120)


def cast_people():
    out = []

    def one(name, at, kind, poses, scale, size, order, fps, extra=None, note="", back=None, **both):
        cells = []
        for i, own in enumerate(poses):
            f = pbp.Fig(*size, EVENING).at(0, 0, both.get("way", 1), scale)
            if extra:
                extra(f, i, "under")
            pbp.person(f, kind, **{**{k: v for k, v in both.items() if k != "way"}, **own})
            if back:
                back(f, i)
            if extra:
                extra(f, i, "over")
            cells.append(f)
        out.append(dict(name=name, cells=cells, at=list(at), order=order, fps=fps, layer="front", note=note))

    # The thatcher on the ladder, beating the reed home.
    cells = []
    for i in range(2):
        f = pbp.Fig(90, 150, 40, 138, EVENING).at(0, 0, 1, 1)
        for a, b in (((-9, 0), (3, -100)), ((3, 0), (15, -100))):
            f.limb([(*a, 1.3), (*b, 1.1)], "wood", 0.5, soft=0.9)
        for k in range(11):
            y = -6 - 9 * k
            f.limb([(-8 - y * 0.12, y, 0.8), (3 - y * 0.12, y, 0.8)], "wood", 0.9, soft=0.7)
        f.at(3, -42, 1, 0.84)
        hand = ((13, -78), (10, -70))[i]
        pbp.person(f, "human", view="back", near=hand, far=(-6, -62), lean=1, look=1.6, step=(2, -2), lift=(9, 0), skin="tan", hair="dark", top="linen", low="slate", vest="moss", shoes="leather", belt="leather", gear="felt", gear_dye="umber", band="ochre", r=10.4, shadow=False)
        x, y = hand
        f.limb([(x, y, 1.0), (x + 3, y - 9, 1.0)], "wood", 0.8, soft=0.7)
        f.poly([(x, y - 9), (x + 7, y - 11), (x + 8, y - 16), (x + 1, y - 14)], "ochre", 0.6, smooth=False, soft=1)
        cells.append(f)
    out.append(dict(name="thatcher", cells=cells, at=[196, 274], order=[0, 1, 0, 0, 1], fps=4, layer="wall", until="roof", note="the ladder is in the cell; leaves when the roof is whole"))

    # A Brimmer on a box, with a hammer.
    cells = []
    for i in range(2):
        f = pbp.Fig(70, 90, 34, 80, EVENING).at(0, 0, 1, 1)
        f.cast(0, 0, 11, 2, 12)
        b = f.poly([(-10, -15), (10, -15), (10, 0), (-10, 0)], "wood", 0.3, smooth=False, soft=1.6)
        f.line([(-9, -8), (9, -8)], -1.3, b)
        f.line([(-9, -10), (9, -10)], 0.5, b)
        f.at(-1, -15, 1, 0.95)
        hand = ((8, -44), (13, -34))[i]
        pbp.person(f, "brim", view="r", near=hand, far=(9, -25), lean=0.6, look=1.2, step=(3, -3), skin="ruddy", hair="ginger", style="short", top="ochre", low="pine", vest="umber", shoes="ruddy", gear="round", gear_dye="wool", band="wine", r=10, shadow=False)
        x, y = hand
        if i:
            f.limb([(x, y, 1), (x + 7, y - 3, 1)], "wood", 0.8, soft=0.7)
            f.poly([(x + 5, y - 7), (x + 9, y - 6), (x + 8.4, y + 2), (x + 4.6, y + 1)], "slate", 0.6, smooth=False, soft=0.9)
        else:
            f.limb([(x, y, 1), (x - 3, y - 8, 1)], "wood", 0.8, soft=0.7)
            f.poly([(x - 8, y - 8), (x - 7, y - 12), (x + 1, y - 9.6), (x, y - 6)], "slate", 0.6, smooth=False, soft=0.9)
        cells.append(f)
    out.append(dict(name="hammerer", cells=cells, at=[470, 278], order=[0, 1, 0, 1, 0, 0], fps=5, layer="wall", until="windows", note="stands on a box; leaves when the windows are whole"))

    def plank(f, i, when):
        if when == "over":
            return
        f.limb([(-26, -50 - i, 2.0), (30, -58 - i, 2.0)], "ochre", 0.2, soft=1)

    one("farmer", (238, 346), "human", [dict(near=(13, -42)), dict(near=(14, -79), bow=-0.5, look=0.8), dict(near=(19.5, -61), bow=-0.2, look=0.4)], 1.24, (110, 140, 50, 126), [0, 0, 0, 2, 1, 1, 1, 1, 2, 0], 3,
        back=lambda f, i: farm_year.nape(f, (0, 0.8, 0.4)[i], -69 + (0, -0.5, -0.2)[i]),
        view="r", far=(-10, -34), skin="fair", hair="chestnut", top="blue", low="umber", shoes="leather", belt="leather", gear="round", gear_dye="straw", band="umber", r=11.6, note="points at the roof")

    def pie(f, i, when):
        if when == "over":
            f.oval(10, -19 - i, 6.6, 2.4, "ochre", 0.7, soft=1.2)
            f.oval(10, -17.6 - i, 6.8, 2.0, "umber", 0.2, soft=1, under=None)
            f.oval(10, -20 - i, 5.6, 1.7, "ochre", 1.0, soft=1)

    one("pie", (188, 340), "brim", [dict(near=(8, -16)), dict(near=(8, -17), bow=-0.4, look=0.6)], 1.22, (80, 90, 36, 78), [0, 0, 1, 1], 1.2, extra=pie,
        view="r", far=(6, -17), skin="tan", hair="dark", style="plait", top="rose", skirt="plum", apron="cream", shoes="tan", gear="flat", gear_dye="cream", band="wine", r=11, note="has brought a pie, just in case")

    def stick(f, i, when):
        if when == "under":
            pbp.staff(f, *((9, -24, 10, 0) if i == 0 else (8, -33, 25, -47)))

    one("overseer", (400, 348), "brim", [dict(near=(9, -23)), dict(near=(10, -34.6), bow=-0.4)], 1.22, (100, 96, 36, 82), [0, 1, 1, 0, 0], 1.4, extra=stick, way=-1,
        view="r", far=(-6, -15), skin="fair", hair="silver", top="moss", low="umber", shoes="fair", coat=True, hem=-7, gear="felt", gear_dye="umber", band="ochre", r=10.6, note="shows with the stick what everyone should do")

    one("neighbor", (444, 344), "human", [dict(near=(9, -33), far=(-9, -33)), dict(near=(8, -52), far=(-9, -33), look=-0.8)], 1.14, (90, 130, 44, 116), [0, 0, 1, 1, 1], 1.0, way=-1,
        view="r", skin="brown", hair="crow", style="bun", top="teal", skirt="wine", hem=-6, apron=None, scarf="ochre", shoes="leather", note="a hand to her heart when the windows light")
    return out


# ---------------------------------------------------------------- files


def main():
    names = ["old", "new", "roof", "windows", "door", "people", "smoke"]
    paths = {n: OUT / f"hall-mended-{n}.png" for n in names}
    listing = OUT / "hall-mended.json"
    if "--force" not in sys.argv and any(p.exists() for p in (*paths.values(), listing)):
        sys.exit("The files exist. Use --force to paint them again.")
    steps = [stage(*on) for on in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1))]
    Image.fromarray(steps[0]).save(paths["old"])
    Image.fromarray(steps[3]).save(paths["new"])
    check = steps[0].copy()
    for name, a, b in zip(("roof", "windows", "door"), steps, steps[1:]):
        m = (a != b).any(-1)
        Image.fromarray(np.dstack([b, np.uint8(m) * 255])).save(paths[name])
        check[m] = b[m]
    assert (check == steps[3]).all()
    smoke = Image.new("RGBA", (96 * 4, 50))
    for i, im in enumerate(farm_year.smoke_cells(False)):  # the farm's smoke, in this light
        a = np.array(im)
        lit = a[..., 0] > 225
        a[..., :3] = np.where(lit[..., None], (150, 122, 150), (104, 90, 138))
        smoke.paste(Image.fromarray(a[34:]), (i * 96, 0))
    smoke.save(paths["smoke"])
    actors = cast_people()
    sheet, entries = pbp.pack("hall", actors)
    sheet.save(paths["people"])
    for e, a in zip(entries, actors):
        if e["name"] == "farmer":  # cell 2 is the arm on its way up; the shot is 4.8 s long or more
            e["keys"] = [[0.0, 0], [1.6, 2], [1.72, 1], [4.0, 2], [4.12, 0]]
            e["keys_note"] = "[second, cell], each held until the next; use these instead of order and fps"
        if "until" in a:
            e["until"] = a["until"]
    book = dict(
        size=[W, H],
        old=paths["old"].name, new=paths["new"].name,
        overlays=[paths[n].name for n in ("roof", "windows", "door")],
        note="lay the overlays at 0, 0 over old, in this order: after the third the picture is new, to the pixel. Each may be faded in over about 0.6 s.",
        lamp=dict(at=list(LAMP), note="burns in every stage"),
        smoke=dict(file=paths["smoke"].name, cell=[96, 50], frames=4, at=[452, 0], fps=4, note="from the third overlay on"),
        people=dict(file=paths["people"].name, list=entries, note="cell is x, y, width, height of the first cell, the second follows to its right; paste is the top left corner; draw in the listed order; until names the overlay after which someone is gone"),
    )
    listing.write_text(json.dumps(book, indent=1) + "\n")


if __name__ == "__main__":
    main()

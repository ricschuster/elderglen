"""Paint the farm of the story film (note 151): shot arrival, and the view that farm-year shares.

One view: a thatched cob farmhouse on a gentle slope, its field, a fence, a big tree, the end of a
barn and the lane. view(year, state) paints it for a season and a step of the mending; the shapes
come from the same seeds every time, so the pictures lie on each other without a shift.

Writes art-source/film/pictures/arrival*.png and arrival.json. Refuses to overwrite them without --force.
"""

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
sys.path.insert(0, str(ROOT / "art-source" / "film"))
import paint_bridge as pb  # noqa: E402
import paint_bridge_people as pbp  # noqa: E402
from title_common import clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
XS = np.arange(W)
cols = pb.cols

# ---------------------------------------------------------------- colours, dark to light

_S, _F = pb.LIGHTS["spring"], pb.LIGHTS["frost"]
BASE = dict(
    cob=cols("4b3a4c 7a6266 a88d7c d0b894 ecdcb4 fbf2d4"),
    old=cols("261a28 432d34 64493f 86694c a68a5c c2a872"),
    new=cols("3a2028 6b3c2a 9a6430 c58e3e e4b858 f6dc8c"),
    wood=cols("26131f 42222a 653a33 8b5b43 b58a5c d8b484"),
    pale=cols("42222a 6b4536 96694a c0935f e0bd84 f4dcaa"),
    stone=_S["stone"],
    shutter=cols("1e3a48 2f5c66 4b8184 7aa9a0 aacdb8"),
    glass=cols("1c2438 2b3a54 48617a 86a6b4 cfe0dc"),
    soil=cols("2f1a24 4a2a2a 6a3e30 87563c a4714c c0906a"),
    weed=cols("0c4338 1d5636 3d7436 6a9040 9cae52 cdc878"),
)
FALL = dict(
    sky=cols("5f8fbe 779fc6 90b0cb a9c0ce c2ced0 d8d8cc e8dfc4 f3e4bc fbebc0"),
    cloud=cols("b9b9c6 d6cfcf efe3d2 fdf4dc"),
    far=cols("6d7da4 7f8eae 95a1b9 adb4c2 c6c6c8 e2d8c8"),
    hill=cols("6b5640 8f6a3c b38442 cd9f4c e0bc66"),
    land=cols("3c4a30 5c6032 7f7a38 a39243 bfa850 d6c066 ecdc8c"),
    slope=cols("3a3a2e 55512f 7a6f36 9a8840 b8a24c cfba60 e4d484"),
    path=cols("6b4a38 8a6248 aa7f58 c49c70 dcbc8c"),
    leaf=cols("5c1f2a 8a2f2a b5482c d86e30 ec9a42 f8c868"),
    wood=_S["wood"],
)
SUMMER = dict(
    sky=cols("3a86c8 4f98d2 68aadb 84bce2 a0cde8 bcdcec d4e9ec e8f1e4 f5f5dc"),
    land=cols("17502f 2d6a34 4f8238 779a42 a0b04c c4c662 e2de8c"),
    hill=cols("33705c 44845c 64995a 8bad5e b0c272"),
    leaf=cols("0a3a34 124f36 266a38 47843c 72a044 a4bc58"),
)


def ramps(year):
    c = {**_S, **BASE}
    if year == "summer":
        c.update(SUMMER)
    if year == "fall":
        c.update(FALL)
        c["weed"] = cols("4a4028 6b5a2e 8f7836 b39644 d0b45c e8d48c")
    if year == "winter":
        c = {**BASE, **_F}
        blue = np.array((120, 146, 192))
        for k in ("cob", "old", "new", "pale", "shutter", "soil"):
            c[k] = np.uint8(BASE[k] * 0.74 + blue * 0.26 * (0.45 + BASE[k].mean(1, keepdims=True) / 255))
        c["wood"] = cols("241f33 3e3346 5f4a52 86695f ac8f7c dfe7ee")
        c["land"] = cols("6f87ad 8a9fc0 a5b7d0 bfcdde d6e0ea e9eef2 faf8f2")
        c["snow"] = cols("6d86b0 8fa6c8 b2c3da d0dce8 e8eef3 fcfaf4")
        c["weed"] = cols("5d5a68 7d7478 a08f80 c0ad90 dccda8 f0e8d0")
    return c


class Scene(pb.Scene):
    def __init__(self, year):
        self.year = year
        self.light = "frost" if year == "winter" else "spring"
        self.cold = year == "winter"
        self.c = ramps(year)
        self.img = np.zeros((H, W, 3), np.uint8)
        self.wet = None

    def poly(self, points):
        im = Image.new("1", (W * 2, H * 2))
        ImageDraw.Draw(im).polygon([(x * 2, y * 2) for x, y in points], fill=1)
        a = np.array(im)
        return a[::2, ::2] & a[1::2, 1::2] | a[::2, 1::2] & a[1::2, ::2]

    def tint(self, mask, k, to):
        """Move what is there toward one colour: only for cast shade."""
        self.img[mask] = np.uint8(self.img[mask] * (1 - k) + np.array(to) * k)

    def board(self, pts, tone, ramp="wood", seed=1, along="y", edge=True):
        """A timber with grain, a lit edge on the left or top and a dark one opposite."""
        m = self.poly(pts)
        if not m.any():
            return m
        n = noise2(H, W, *((11, 1.7) if along == "y" else (1.7, 11)), seed)
        axis = 1 if along == "y" else 0
        v = tone + 0.5 + 0.7 * n
        if edge:
            v = v + 0.9 * (m & ~np.roll(m, 1, axis)) - 1.0 * (m & ~np.roll(m, -1, axis))
        self.paint(m, v, self.c[ramp], 1)
        return m


def n1(cell, seed):
    return noise1(W, cell, seed)[None, :]


# ---------------------------------------------------------------- the lie of the land

HORIZON = 128
VAN = (493, 184)  # where the rows of the field meet
FAR_Y, NEAR_Y = 238, 322


def field_x(u, y):
    """Across the field, u 0 to 1 from its left edge to its right, at picture row y."""
    return VAN[0] + (y - VAN[1]) * (-1.22 + 2.72 * u)


FIELD_U = ((XX - VAN[0]) / np.maximum(1, YY - VAN[1]) + 1.22) / 2.72
FIELD = (YY >= FAR_Y) & (YY <= NEAR_Y) & (FIELD_U > 0) & (FIELD_U < 1)


def lane(points):
    near = np.full((H, W), 9.0)
    for x, y, w in pb.spline(points):
        near = np.minimum(near, np.hypot((XX - x) * 0.6, YY - y) / max(w, 0.6))
    return near


LANE = lane([(120, 420, 46), (196, 366, 34), (262, 318, 23), (322, 278, 14), (380, 248, 9), (430, 232, 6.4), (462, 222, 5.4), (467, 214, 5)])
CART_ROAD = lane([(-40, 243, 7), (60, 240, 7), (150, 243, 8), (214, 254, 10), (258, 276, 14), (272, 304, 18)])
YARD = ((XX - 470) / 104) ** 2 + ((YY - 217) / 8) ** 2 + 0.3 * noise2(H, W, 3, 9, 5) < 1


def deep_noise(cell, seed, stretch=6.0):
    return pb.depth_noise(cell, seed, stretch)


def ground_top():
    return np.interp(XS, [0, 60, 150, 260, 380, 470, 560, 640], [170, 168, 172, 176, 170, 158, 150, 152]) + 0.8 * noise1(W, 14, 51)


TOP = ground_top()


def draw_sky(s):
    v = np.interp(YY, [0, 40, 80, 112, 140], [0.3, 1.5, 3.1, 4.7, 5.9])
    v = v + 1.5 * np.exp(-(((XX - 60) / 200) ** 2) - ((YY - 100) / 50) ** 2)
    v = v + 0.32 * noise2(H, W, 5, 90, 3) + 0.14 * noise2(H, W, 3, 34, 4)
    s.paint(np.ones((H, W), bool), v, s.c["sky"])
    for cx, cy, wide, high in ((254, 46, 150, 26), (400, 24, 100, 13), (560, 54, 130, 21), (330, 84, 80, 8)):
        pb.draw_cumulus(s, cx, cy, wide, high)


def draw_hills(s):
    top = pb.ridge([(0, 104), (60, 92), (120, 84), (164, 96), (214, 78), (246, 66), (276, 84), (322, 90), (360, 102), (430, 96), (500, 108), (560, 98), (640, 90)], 1.6, 121)
    deep = YY - top[None, :]
    fold = np.zeros((H, W))
    for cell, seed in ((24, 123), (10, 124)):
        wob = noise2(H, W, 14, 20, seed + 9) * cell * 0.35
        n = noise1(W + 400, cell, seed)
        for sign in (1, -1):
            pos = np.clip(XX + 200 + wob + sign * deep * 0.55, 1, W + 396).astype(int)
            fold += 0.5 * np.clip((n[pos] - n[pos + 3]) * cell / 5, -1.1, 0.9)
    lean = np.gradient(np.convolve(np.pad(top, 4, "edge"), np.ones(9) / 9, "valid"))
    v = 1.9 + 0.8 * fold - 1.0 * lean[None, :] * np.exp(-deep / 15) + np.clip(deep / 30, 0, 1.4)
    s.paint(deep >= 0, v, s.c["far"])
    lines = [
        ([(0, 124), (70, 112), (150, 120), (230, 128), (320, 120), (420, 126), (520, 118), (640, 108)], 131, 0.0, 3.2),
        ([(0, 142), (90, 146), (180, 138), (270, 146), (360, 144), (460, 134), (560, 132), (640, 124)], 141, 0.6, 4.6),
    ]
    for n, (pts, seed, add, size) in enumerate(lines):
        top = pb.ridge(pts, 0.9, seed)
        deep = YY - top[None, :]
        v = 1.2 + add + 0.8 * noise2(H, W, 7, 40, seed + 2) + 0.3 * noise2(H, W, 3, 12, seed + 3) + 1.4 * np.exp(-deep / 3)
        if n:  # old fields and hedges of the neighbours on the nearer hill
            v = v + 0.9 * (noise2(H, W, 9, 60, seed + 7) > 0.25)
        s.paint(deep >= 0, v, s.c["hill"])
        r = np.random.default_rng(seed + 5)
        groups = ((30, 90), (150, 50), (240, 100), (356, 60), (450, 80), (590, 110)) if n == 0 else ((60, 70), (214, 90), (330, 40), (420, 60), (604, 60))
        for cx, wide in groups:
            for k in range(int(wide / size)):
                x = cx + (k / (wide / size) - 0.5) * wide + r.uniform(-2, 2)
                y = top[int(np.clip(x, 0, W - 1))] + 2 + r.uniform(-1, 3 + 5 * n)
                pb.far_tree(s, x, y, size * r.uniform(0.75, 1.25), r)


def draw_ground(s, state):
    land = YY >= TOP[None, :]
    v = 3.4 + 0.9 * deep_noise(21, 241, 6) + 0.6 * deep_noise(8, 242, 6) + 0.3 * deep_noise(3, 243, 5)
    v += 1.0 * np.exp(-(YY - TOP[None, :]) / 5)
    v -= 1.1 * np.clip((YY - 318) / 42, 0, 1)
    if state == "ruin":
        v -= 0.25
    if s.cold:
        v += 0.5
    s.paint(land, v, s.c["land"])
    s.v = v
    for near, seed, rough in ((CART_ROAD, 266, 0.13), (LANE, 267, 0.13)):
        edge = 1 + rough * noise2(H, W, 3, 9, seed) + 0.08 * noise2(H, W, 2, 3, seed + 9)
        m = (near < edge) & land & (YY > 210)
        rut = 2.9 + 0.8 * deep_noise(8, seed + 2, 9) - 1.2 * (np.abs(near - 0.5) < 0.1) - 0.9 * (near > edge - 0.12)
        s.paint(m, rut, s.c["path"])
        if state == "ruin":  # a green middle: hardly anybody drove here
            mid = m & (near < 0.24 + 0.16 * noise2(H, W, 4, 7, seed + 4)) & (YY > 222)
            s.paint(mid, v + 0.3, s.c["land"])
    s.paint(YARD & ~(LANE < 1), 2.6 + 0.8 * noise2(H, W, 2, 9, 271), s.c["path"])


def draw_grass(s, state):
    r = np.random.default_rng(173)
    clump = deep_noise(14, 174, 4)
    ramp, spots = s.c["land"], []
    count = 2600 if state == "ruin" else 1500
    for _ in range(count):
        y, x = int(180 + 178 * r.random() ** 0.8), int(r.integers(2, W - 8))
        lane_ = min(LANE[y, x], CART_ROAD[y, x])
        if (y < 226 and x > HX0 - 12) or (84 < x < 116 and y < 236):
            continue
        if lane_ < 1.08 or clump[y, x] < (-0.1 if state == "ruin" else 0.05) or FIELD[y, x] or YARD[y, x] or y < TOP[x] + 4:
            continue
        gap = 5 + (y - 170) / 16
        if any(abs(x - a) < gap * 1.8 and abs(y - b) < gap * 0.7 for a, b in spots[-160:]):
            continue
        spots.append((x, y))
    for x, y in sorted(spots, key=lambda q: q[1]):
        near = (y - 170) / 190
        q = int(np.clip(s.v[y, x], 1, 5))
        if s.cold and r.random() < 0.72:
            wide = int(3 + 7 * near + r.integers(0, 3))
            for i in range(wide):
                s.put(x + i, y - (1 if 0 < i < wide - 2 else 0), ramp[min(6, q + 1)])
                s.put(x + i + 1, y + 1, ramp[max(0, q - 1)])
            continue
        tones = list(s.c["reed"][:3]) if s.cold else list(ramp[max(0, q - 1) : q + 3])
        pb.blades(s, x, y, int(3 + 8 * near + r.integers(0, 3)), r, tones)
    if s.year in ("spring", "summer"):
        petals = [rgb("fff6e0"), rgb("f6d25a"), rgb("e88aa8"), rgb("b9a2e6")]
        for _ in range(260):
            x, y = int(r.integers(0, W)), int(232 + 122 * r.random())
            patch = noise2(1, 1, 1, 1, x // 30 * 31 + y // 16)[0, 0]
            if FIELD[y, x] or patch < 0.25 or min(LANE[y, x], CART_ROAD[y, x]) < 1.2 or YARD[y, x]:
                continue
            tone = petals[(x // 30 + y // 16 * 2) % 4]
            s.put(x, y + 1, ramp[1])
            s.put(x, y, tone)
            if y > 296:
                s.put(x + 1, y, tone)
                s.put(x, y - 1, tone)


# ---------------------------------------------------------------- the big tree


def draw_tree(s, x, y, tall, seed):
    r = np.random.default_rng(seed)
    shade = ((XX - x - tall * 0.22) / (tall * 0.5)) ** 2 + ((YY - y - 1) / (tall * 0.05)) ** 2 + 0.3 * noise2(H, W, 2, 7, seed) < 1
    s.paint(shade & (YY > TOP[None, :]), s.v - 1.7 + (0.4 if s.cold else 0), s.c["land"])
    tips = []
    pb.limb(s, x, y + 1, math.pi / 2 + 0.05, tall * 0.3, tall * 0.1, r, tips)
    # The bole: bark in long plates, spreading at the foot.
    up = np.clip((y - YY) / (tall * 0.32), 0, 1)
    mid_ = x - 1 - 7 * up**1.4 + 1.2 * np.sin(up * 7)
    half = 6.4 - 1.2 * up + 7 * np.clip(1 - up * 5, 0, 1) ** 2 * (0.8 + 0.3 * noise2(H, W, 30, 3, seed + 7))
    bole = (np.abs(XX - mid_) < half) & (YY <= y + 2 + 1.5 * noise1(W, 4, seed)[None, :]) & (YY > y - tall * 0.32)
    u = (XX - mid_) / half
    plates = noise2(H, W, 11, 2.2, seed + 8)
    s.paint(bole, 2.6 - 1.1 * u + 0.9 * plates - 0.8 * (up > 0.86), s.c["wood"], 1)
    if s.cold:
        s.paint(bole & (u < -0.45) & (plates > -0.2), 5, s.c["wood"], 0)
    if s.cold:
        return
    ends = np.array([(a, b) for a, b, _ in tips if b < y - tall * 0.34])
    mid, span = ends.mean(0), np.abs(ends - ends.mean(0)).max(0) + 5
    round_ = []  # fill the crown out, so that it does not end where a bough happened to stop
    for _ in range(60):
        a, d = r.uniform(0, 2 * math.pi), r.uniform(0.3, 0.94)
        round_.append((mid[0] + math.cos(a) * d * span[0] * 1.02, mid[1] + math.sin(a) * d * span[1] * (1.0 if math.sin(a) < 0 else 0.72)))
    ends = np.vstack([ends[r.permutation(len(ends))[:60]], round_])
    order = np.arange(len(ends))
    order = order[np.argsort(-ends[order, 1])]
    rag = noise2(H, W, 2.2, 3.4, seed + 1)
    tones = s.c["leaf"]
    for n, k in enumerate(order):
        a, b = ends[k]
        size = tall * r.uniform(0.06, 0.1)
        u, v = (XX - a) / (size * 1.35), (YY - b) / size
        m = u * u + v * v + 0.6 * rag < 1
        lit = -0.4 * u - 0.6 * v - 0.55 * (a - mid[0]) / span[0] - 0.75 * (b - mid[1]) / span[1] + 0.35 * rag
        q = np.clip(np.floor((lit + 1.35) / 2.7 * len(tones)), 0, len(tones) - 1).astype(int)
        s.img[m] = tones[q[m]]
    if s.year == "fall":  # what has come down already
        for _ in range(170):
            a, b = x + r.normal(6, tall * 0.34), y + 5 + abs(r.normal(0, 9))
            if b < H and 0 <= a < W - 1:
                s.put(a, b, tones[int(r.integers(1, 5))])
                s.put(a + 1, b, tones[int(r.integers(1, 5))])


# ---------------------------------------------------------------- the farmhouse

HX0, HX1, HEAVE, HFOOT = 386, 552, 170, 216
RIDGE = 107
DORMERS = (426, 510)
MEND = {"ruin": 0, "spring": 1, "summer": 2, "fall": 3, "winter": 4}


def stones(s, m, seed, tone=3, wide=8, high=5):
    """Rough courses in a mask."""
    r = np.random.default_rng(seed)
    ys, xs = np.nonzero(m)
    if not len(ys):
        return
    y = ys.min()
    c = s.c["stone"]
    while y <= ys.max():
        x = xs.min() - int(r.integers(0, wide))
        h = int(r.integers(high - 1, high + 2))
        while x <= xs.max():
            w = int(r.integers(wide // 2 + 1, wide + 5))
            t = tone + int(r.choice([-1, 0, 0, 1]))
            for j in range(h):
                for i in range(w):
                    px, py = x + i, y + j
                    if 0 <= px < W and 0 <= py < H and m[py, px]:
                        q = 0 if j == h - 1 or i == w - 1 else t + 1 if j == 0 or i == 0 else t
                        if (i in (0, w - 2)) and j in (0, h - 2) and h > 3:
                            q = 1
                        s.img[py, px] = c[int(np.clip(q, 0, 5))]
            x += w
        y += h


def window(s, x, y, w, h, how, shutters=0, seed=1, warm=False, box=False):
    """how: whole, or broken. shutters: 0 none, 1 one hanging crooked, 2 both."""
    c = s.c
    g = c["glass"]
    if warm:
        g = cols("a8562c d8843a f4b04c fdd27a fff0b8")
    for j in range(h):
        for i in range(w):
            q = 1 + (i - j + 9) // 6 % 2 + (j < 2) * -1 if not warm else 3 + (abs(i - w / 2) + abs(j - h * 0.6) < h * 0.4) - (j < 2) - (i in (0, w - 1))
            if how == "broken" and (i > w // 2 and j < h // 2 or (i < w // 2 and j > h * 0.6)):
                q = 0
            s.put(x + i, y + j, g[max(0, min(4, q))])
    for j in range(h):
        s.put(x + w // 2, y + j, c["wood"][3 if not warm else 1])
    for i in range(w):
        if not (how == "broken" and i > w // 2):
            s.put(x + i, y + h // 2, c["wood"][3 if not warm else 1])
    for j in range(-1, h + 1):
        s.put(x - 1, y + j, c["wood"][3])
        s.put(x + w, y + j, c["wood"][1])
    for i in range(-2, w + 2):
        s.put(x + i, y - 2, c["wood"][3])
        s.put(x + i, y - 1, c["wood"][1])
        s.put(x + i, y + h, c["wood"][4])
        s.put(x + i, y + h + 1, c["wood"][1])
        if s.cold:
            s.put(x + i, y + h, c["snow"][5])
            s.put(x + i, y + h - 1, c["snow"][3])
    sh = c["shutter"]
    sw = w // 2 + 1

    def leaf(x0, drop, lean):
        fine = 1 if not lean else 0.5  # a hanging leaf is turned, so it is laid down in half steps
        for i in np.arange(0, sw, fine):
            for j in np.arange(-1, h + 1, fine):
                a, b = int(i), math.floor(j)
                q = 3 if a == 0 else 1 if a == sw - 1 else 2
                if b in (1, h - 2) and 0 < a < sw - 1:
                    q = 1
                px, py = x0 + math.floor(i + lean * j), y + drop + math.floor(j - lean * i * 1.6)
                s.put(px, py, sh[q])
                if a == sw - 1:
                    s.put(px + 1, py + 1, c["cob"][1])

    if shutters >= 2:
        leaf(x - 2 - sw, 0, 0)
    if shutters >= 2:
        leaf(x + w + 1, 0, 0)
    if shutters == 1:
        leaf(x + w + 1, 5, -0.34)
    if box:
        for i in range(-2, w + 2):
            s.put(x + i, y + h + 2, c["wood"][3])
            s.put(x + i, y + h + 3, c["wood"][1])
            s.put(x + i, y + h, c["leaf"][3 + i % 2])
            s.put(x + i, y + h + 1, c["leaf"][1 + (i // 2) % 2])
            if i % 3 != 1:
                s.put(x + i, y + h - (i % 2), rgb(("e0455a", "f6a8b8", "fff0d8")[i % 3]))


def roof_shape(k):
    """The top line, the eave and the mask of the thatch. k is 0 for the slumped roof."""
    x0, x1 = HX0 - 9, HX1 + 9
    t = np.clip((XS - x0) / (x1 - x0), 0, 1)
    e = np.minimum(t, 1 - t) * (x1 - x0)
    top = RIDGE + 52 * np.clip(1 - e / 30, 0, 1) ** 2.1
    eave = HEAVE + 3 - 3.0 * np.clip(1 - e / 14, 0, 1)
    for d in DORMERS:
        eave = eave - 13 * np.exp(-(((XS - d) / 12.5) ** 2) ** 1.4)
    if k == 0:
        top = top + 6 * np.exp(-(((XS - 478) / 24) ** 2)) + 1.0 * noise1(W, 12, 7)
        eave = eave + 11 * np.exp(-(((XS - 541) / 15) ** 2)) + 2.6 * noise1(W, 9, 8) + 1.4 * noise1(W, 3, 9)
    else:
        eave = eave + 0.5 * noise1(W, 5, 9)
    on = (XS >= x0) & (XS <= x1)
    m = (YY >= top[None, :]) & (YY <= eave[None, :]) & on[None, :]
    return top, eave, m


def draw_roof(s, state):
    k = MEND[state]
    top, eave, m = roof_shape(k)
    v0 = YY - top[None, :]
    up = eave[None, :] - YY
    span = np.maximum(1, (eave - top))[None, :]
    lean = (XX - (HX0 + HX1) / 2) * 0.10 * v0 / 60
    xi = np.clip(XX - lean, 0, W - 1).astype(int)
    fine = np.take_along_axis(noise2(H, W, 12, 1.5, 301), xi, 1)
    mid = np.take_along_axis(noise2(H, W, 16, 7, 302), xi, 1)
    side = np.clip((XX - (HX1 - 44)) / 22 + 0.5 * mid, 0, 1)  # the east end turns from the light
    west = np.clip((HX0 + 24 - XX) / 24, 0, 1)
    v = 2.95 + 0.75 * fine + 0.55 * mid + 0.5 * west - 1.25 * side - 0.25 * v0 / span
    for part in (0.36, 0.68):  # the coats of reed
        jag = 3.0 * (noise1(W, 2.4, 303)[None, :] * 0.5 + 0.5) + 2 * noise1(W, 13, 304)[None, :]
        d = v0 - (span * part + jag)
        v = v + 0.7 * ((d >= -2.4) & (d < 0)) - 1.2 * ((d >= 0) & (d < 1.6))
    cap = 9 + 2.4 * np.abs(((XX + 3) % 11) / 5.5 - 1)
    if k:
        v = np.where(v0 < cap, v + 0.7, v)
        v = np.where((v0 >= cap) & (v0 < cap + 1.3), v - 1.5, v)
        v = np.where((v0 > 4) & (v0 < 5.2) & (XX % 6 < 4), v - 1.1, v)
    v = np.where(up < 5.5, 1.3 + 1.2 * (noise1(W, 1.6, 305)[None, :] > 0) - 0.8 * side, v)
    v = np.where(up < 1.5, 0.4, v)
    v = np.where((up >= 5.5) & (up < 7), v + 0.9, v)
    if k == 0:
        v = v - 0.3
    s.paint(m, np.clip(v, 0, 5.4), s.c["old"], 1)
    if k == 0:  # moss and grass have moved in
        moss = m & (up > 8) & (noise2(H, W, 7, 13, 311) + 0.4 * noise2(H, W, 2.5, 3, 312) > 0.42 + 0.003 * (XX - 400))
        s.paint(moss, v + 0.4, s.c["weed"], 1)
    # How much of it is new reed: none, a patch over the hole, the west half and more, all.
    front = {0: -99, 1: -99, 2: 505, 3: 999, 4: 999}[k]
    fresh = m & (XX < front + 9 * noise2(H, W, 6, 40, 321) + 5 * (YY // 14 % 2) - 0.25 * (YY - 110))
    if fresh.any():
        s.paint(fresh, np.clip(v + 0.1, 0, 5.5), s.c["new"], 1)
    if k in (0, 1, 2):
        e = np.hypot((XX - 474 - 0.3 * (YY - 132)) / 19, (YY - 134) / 12) + 0.22 * noise2(H, W, 5, 6, 331) + 0.12 * noise2(H, W, 2, 3, 332)
        hole = m & (e < 1)
        if k == 0:
            s.paint(m & (e >= 1) & (e < 1.2), 1.2 + 2 * (fine > 0), s.c["old"], 1)
            s.img[hole] = rgb("1a1222")
            for i in range(5):
                c = XX - 460 - 8 * i - 0.12 * (YY - 134)
                s.paint(hole & (np.abs(c) < 1.3) & ~((i == 3) & (YY > 133)), np.where(c < 0, 3.2, 1.4), s.c["wood"], 0)
            s.paint(hole & (np.abs(YY - 130 - 0.06 * (XX - 474)) < 0.9), 2.0, s.c["wood"], 0)
        elif k == 1:  # an old sail pegged over it
            sail = s.poly([(449, 120), (499, 117), (506, 149), (454, 153)])
            f = noise2(H, W, 9, 5, 341)
            s.paint(sail, 3.4 + 0.9 * f - 0.6 * (XX > 490) - 0.9 * (YY > 148), s.c["cob"], 2)
            s.paint(sail & ~np.roll(sail, -1, 0), 1.0, s.c["cob"], 0)
            for x, y in ((451, 122), (497, 119), (504, 147), (456, 151), (478, 119), (480, 150)):
                s.put(x, y, s.c["wood"][0])
                s.put(x, y - 1, s.c["wood"][4])
            for i in range(9):  # one patch sewn on, in blue
                for j in range(8):
                    s.put(466 + i, 131 + j, s.c["shutter"][2 if 0 < i < 8 and 0 < j < 7 else 1 if (i + j) % 2 else 4])
    if s.cold:
        warp = 2.6 * n1(13, 351) + 1.4 * n1(5, 352)
        lie = m & (up > 6.5 + warp)
        w = 3.7 + 0.7 * noise2(H, W, 14, 26, 353) - 1.1 * side + 0.5 * west - 0.6 * v0 / span
        w = np.where(up < 10 + warp, w - 0.9, w)
        w = np.where(up < 8 + warp, 0.8, w)
        s.paint(lie, w, s.c["snow"], 3)
        for x in range(HX0 + 12, HX1 - 12):
            for j in range(3):
                s.put(x, top[x] - 1 - j, s.c["snow"][5 if j else 4])
        for x in range(HX0 - 4, HX1 + 6, 5):
            n = int(1 + 3 * abs(math.sin(x * 1.7)))
            for j in range(n):
                s.put(x, eave[x] + 1 + j, s.c["snow"][4])
    return top, eave


def draw_chimney(s, state):
    x, y, w, h = 522, 88, 15, 34
    m = (XX >= x) & (XX < x + w) & (YY >= y + 3) & (YY < y + h)
    stones(s, m, 401, 3, 6, 4)
    s.tint(m & (XX >= x + 10), 0.35, (52, 40, 70))
    lip = (XX >= x - 2) & (XX < x + w + 2) & (YY >= y) & (YY < y + 4)
    stones(s, lip, 402, 4, 9, 4)
    if state == "ruin":  # a jackdaw's nest instead of smoke
        r = np.random.default_rng(3)
        for _ in range(26):
            a, b = x + r.uniform(0, w), y - r.uniform(0, 4)
            for i in range(5):
                s.put(a + i - 2, b + (i - 2) * r.uniform(-0.6, 0.6), s.c["wood"][int(r.integers(0, 4))])
        for dx, dy, c in ((6, -6, 0), (7, -6, 0), (8, -6, 0), (9, -5, 0), (5, -7, 1), (6, -7, 0), (4, -7, 3), (7, -5, 0), (8, -5, 0), (10, -5, 0), (11, -4, 0)):
            s.put(x + dx, y + dy, cols("1c1c30 3a3e58 5c6484 c8a050")[c])
    if s.cold:
        for i in range(-2, w + 2):
            for j in range(4 - (i in (-2, w + 1)) * 2):
                s.put(x + i, y - 1 - j, s.c["snow"][5 if j else 3])


def draw_house(s, state):
    c, k = s.c, MEND[state]
    top, eave, roof = roof_shape(k)
    draw_chimney(s, state)
    wall = (XX >= HX0) & (XX < HX1) & (YY >= 150) & (YY < HFOOT) & (YY > top[None, :] + 20)
    v = 3.9 + 0.5 * noise2(H, W, 9, 17, 411) + 0.35 * noise2(H, W, 4, 5, 412)
    v = v - 1.2 * np.clip((XX - (HX1 - 40)) / 14 + 0.6 * noise2(H, W, 9, 6, 413), 0, 1)
    v = v - 1.4 * np.clip((YY - HFOOT + 10) / 10, 0, 1) - (0.5 if k < 2 else 0) * (noise2(H, W, 15, 4, 414) > 0.3)
    s.paint(wall, v, c["cob"])
    # Shade of the eave, following its waves.
    d = YY - eave[None, :]
    s.paint(wall & (d < 6 + 1.2 * n1(4, 415)), v - 1.6, c["cob"], 1)
    s.paint(wall & (d < 3), v - 2.7, c["cob"], 1)
    if k < 2:  # plaster gone, stone beneath, cracks
        gone = noise2(H, W, 7, 11, 421) + 0.5 * noise2(H, W, 3, 4, 422)
        for cx, cy, a, b in ((492, 197, 13, 9), (394, 206, 9, 9), (440, 178, 7, 5)) if k == 0 else ((492, 199, 9, 6),):
            m = wall & (((XX - cx) / a) ** 2 + ((YY - cy) / b) ** 2 + 0.4 * gone < 1)
            stones(s, m, cx, 2, 7, 4)
            s.paint(wall & np.roll(m, 1, 0) & ~m, 5.4, c["cob"], 0)
        x = 448.0
        for y in range(174, 205):
            x += 0.8 * math.sin(y * 1.3) + 0.2
            if k == 0 or y < 186:
                s.put(x, y, c["cob"][1])
    foot = wall & (YY >= HFOOT - 5)
    stones(s, foot, 431, 2, 9, 5)
    warm = s.cold
    how = "broken" if k == 0 else "whole"
    for i, dx in enumerate(DORMERS):
        window(s, dx - 6, 163, 11, 10, how if i else "whole", 0, i, warm)
    window(s, 411, 186, 13, 14, "whole" if k else "broken", (1, 2, 2, 2, 2)[k], 3, warm, k == 2)
    window(s, 513, 186, 13, 14, "whole", (0, 0, 2, 2, 2)[k], 4, warm, k == 2)
    draw_door(s, state)
    draw_roof(s, state)
    if k == 0:
        ivy(s, 541, 214, 26, 60, 441)
    elif k in (2, 1):
        ivy(s, 546, 214, 8, 20 + 22 * (k == 2), 442)
    if k in (2, 3):  # a rose by the door
        ivy(s, 484, 214, 7, 34, 443, rose=True)


def ivy(s, x, y, wide, tall, seed, rose=False):
    r = np.random.default_rng(seed)
    c = s.c["leaf"]
    n = int(wide * tall * (0.42 if not rose else 0.6))
    spots = []
    for _ in range(n):
        t = r.random() ** 1.2
        spots.append((x + r.normal(0, wide * 0.36 * (1 - 0.5 * t)) + 3 * math.sin(t * 7), y - t * tall, r.random()))
    for a, b, q in sorted(spots, key=lambda p: -p[1]):
        t = int(np.clip(1.4 + q * 2.6 - (a - x) / wide * 1.6, 0, 5))
        for i, j in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0)):
            s.put(a + i, b + j, c[max(0, t - (j > 0))])
    if rose:
        for a, b, q in spots:
            if q > 0.86:
                for i, j, col in ((0, 0, "f29aa8"), (1, 0, "d85a72"), (0, 1, "d85a72"), (1, 1, "a83a58")):
                    s.put(a + i, b + j, rgb(col))


def draw_door(s, state):
    k = MEND[state]
    x, y, w, h = 458, 181, 18, 34
    m = (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + h)
    s.img[m] = rgb("1a1222")
    ramp = "wood" if k < 2 else "shutter"
    for i in range(4):
        a = x + i * 4.5
        if k == 0 and i == 3:
            continue
        lean = 1.6 if k == 0 else 0
        s.board([(a + lean, y + (2 if k == 0 else 0)), (a + 4.5 + lean, y + (3 if k == 0 else 0)), (a + 4.5, y + h), (a, y + h)], 2 if k < 2 else 1.8, ramp, 451 + i)
    if s.cold:  # a wreath
        for rad in (3.0, 4.0, 4.6):
            for n, a in enumerate(np.linspace(0, 2 * math.pi, 26, endpoint=False)):
                s.put(x + 9 + rad * math.cos(a), y + 10 + rad * math.sin(a), cols("1f4a3a 2f6a48 5a9a62 c83a48")[3 if rad == 4.0 and n % 7 == 0 else 2 if math.sin(a) < -0.2 and rad > 3.5 else 1 if rad > 3.5 else 0])
    s.put(x + 14, y + 18, rgb("e8c066"))
    s.put(x + 14, y + 19, rgb("8a5a30"))
    s.board([(x - 3, y - 1), (x, y - 1), (x, y + h), (x - 3, y + h)], 3, "wood", 461)
    s.board([(x + w, y - 1), (x + w + 3, y - 1), (x + w + 3, y + h), (x + w, y + h)], 2, "wood", 462)
    s.board([(x - 5, y - 5), (x + w + 5, y - 5), (x + w + 5, y - 1), (x - 5, y - 1)], 3, "wood", 463, "x")
    for i in range(-5, w + 5):
        for j in range(3):
            s.put(x + i, y + h + j, s.c["stone"][5 if j == 0 else 3 if j == 1 else 1] if not s.cold else s.c["snow"][5 - j])


# ---------------------------------------------------------------- the barn's end


def draw_barn(s, state):
    k, c = MEND[state], s.c
    x0, x1, eave, foot, px, py = 582, 662, 172, 226, 622, 128
    wall = s.poly([(x0, eave), (px, py + 4), (x1, eave), (x1, foot), (x0, foot)])
    shade = ((XX - 640) / 70) ** 2 + ((YY - foot - 1) / 5) ** 2 < 1
    s.paint(shade & (YY > TOP[None, :]), s.v - 1.6, c["land"])
    col = np.floor((XX - x0) / 6)
    h = (np.sin(col * 12.9 + 4) * 43758.5) % 1
    v = 2.35 + 0.9 * (h - 0.5) + 0.6 * noise2(H, W, 12, 1.6, 471) - 0.7 * (YY < eave - (50 - np.abs(XX - px)) * 0 - 38 + np.abs(XX - px)) + 0.3
    v = np.where((XX - x0) % 6 < 1, 0.6, v)
    s.paint(wall, v, c["wood"], 0)
    if k < 2:
        for a, y0, y1 in ((588, 178, 198), (606, 160, 172)) if k == 0 else ((606, 160, 172),):
            m = wall & (XX >= a + 1) & (XX < a + 6) & (YY > y0 + (XX % 3)) & (YY < y1 - (XX * 7 % 4))
            s.img[m] = rgb("1a1222")
    else:
        for a, y0, y1 in ((588, 176, 202), (606, 158, 176)):
            s.board([(a, y0), (a + 6, y0), (a + 6, y1), (a, y1)], 3, "pale", a)
    stones(s, wall & (YY >= foot - 7), 473, 2, 9, 5)
    # The big door, open a hand's breadth; the tie beam and the hayloft's hatch.
    m = (XX >= 607) & (XX < 638) & (YY >= 186) & (YY < foot)
    s.img[m] = rgb("1a1222")
    for i in range(4):
        a = 607 + i * 6
        s.board([(a, 187 + (k == 0) * (3 - i)), (a + 6, 187 + (k == 0) * (2 - i)), (a + 6, foot), (a, foot)], 2.6 if k < 3 else 3, "wood", 481 + i)
    for y in (194, 216):
        s.board([(607, y), (631, y), (631, y + 3), (607, y + 3)], 3.4, "wood", y, "x")
    s.board([(604, 183), (640, 183), (640, 187), (604, 187)], 3, "wood", 491, "x")
    m = (XX >= 616) & (XX < 629) & (YY >= 148) & (YY < 162)
    s.img[m] = rgb("1a1222")
    if k >= 2:
        s.paint(m & (YY > 153 + 2 * n1(3, 492)), 3.4 + noise2(H, W, 2, 2, 493), c["new"], 0)
    for a, b in ((614, 616), (629, 631)):
        s.board([(a, 146), (b, 146), (b, 163), (a, 163)], 3, "wood", a)
    # Thatch: the two verges.
    ramp = "old" if k < 3 else "new"
    for ax, side in ((x0 - 8, 0), (x1 + 8, 1)):
        ay = eave + 7 + (4 if k == 0 and not side else 0)
        band = s.poly([(px, py - 7), (ax, ay - 8), (ax + (3 if not side else -3), ay + 3), (px, py + 6)])
        d = noise2(H, W, 1.6, 3, 495)
        under = np.roll(band, 5, 0) & wall & ~band
        s.tint(under, 0.45, (40, 24, 48))
        s.paint(band, 3.3 - 1.5 * side + 0.8 * d + 0.9 * ~np.roll(band, 2, 0) - 1.2 * ~np.roll(band, -2, 0), c[ramp], 1)
        if s.cold:
            snow = band & (~np.roll(band, 5, 0))
            s.paint(snow, 4.8 - 1.6 * side - 1.2 * ~np.roll(band, 4, 0) * 0 + 0.4 * d, c["snow"], 1)


# ---------------------------------------------------------------- fence, field and what grows


def post(s, x, foot, high, ramp="pale", lean=0.0, seed=0):
    w = max(2, round(high / 9))
    for j in range(int(high)):
        for i in range(w):
            q = 4 if i == 0 else 1 if i == w - 1 else 3
            if j > high - 2:
                q = 5 if i < w - 1 else 2
            s.put(x + i + lean * j, foot - j, s.c[ramp][q])
    if s.cold:
        for i in range(-1, w + 1):
            s.put(x + i + lean * high, foot - high, s.c["snow"][5])
            s.put(x + i + lean * high, foot - high - 1, s.c["snow"][4 if i in (-1, w) else 5])
    for i in range(1, w + 4):
        s.put(x + i, foot + 1, s.c["land"][1])


def rail(s, a, b, thick, ramp="pale", seed=0):
    (ax, ay), (bx, by) = a, b
    n = max(2, int(max(abs(bx - ax), abs(by - ay))))
    for i in range(n + 1):
        t = i / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t + 0.6 * math.sin(t * 5 + seed)
        for j in range(thick):
            s.put(x, y + j, s.c[ramp][4 if j == 0 else 1 if j == thick - 1 else 3])
            if abs(bx - ax) < abs(by - ay):
                s.put(x + 1, y + j, s.c[ramp][2])
        if s.cold:
            s.put(x, y - 1, s.c["snow"][5])


def size_at(y):
    """How large things stand at picture row y; 1 at the near edge of the field."""
    return (y - VAN[1]) / (NEAR_Y - VAN[1])


def run_of_posts(points, ys):
    return [(x, y) for x, y in zip(points, ys)]


def persp(n, a=FAR_Y - 5, b=NEAR_Y + 6):
    z = np.linspace(1 / (a - VAN[1]), 1 / (b - VAN[1]), n)
    return VAN[1] + 1 / z


def fence_far(s, state):
    y = FAR_Y - 5
    xs = np.linspace(field_x(-0.03, y), field_x(1.03, y), 11)
    k = MEND[state]
    good = 0 if k == 0 else 6 if k == 1 else 11
    for i, x in enumerate(xs):
        if i < good:
            post(s, x, y, 15)
            if i + 1 < good:
                rail(s, (x + 1, y - 12), (xs[i + 1], y - 12), 2, seed=i)
                rail(s, (x + 1, y - 6), (xs[i + 1], y - 6), 2, seed=i + 3)
        elif i in (1, 2, 5, 6, 9):
            post(s, x, y, (11, 14, 8, 14, 12)[(1, 2, 5, 6, 9).index(i)], "old", (0.3, -0.12, 0, 0.2, -0.3)[(1, 2, 5, 6, 9).index(i)])
            if i == 5:
                rail(s, (x, y - 7), (xs[7], y + 1), 2, "old")


def fence_left(s, state):
    k = MEND[state]
    ys = persp(7)
    pts = [(field_x(-0.03, y), y) for y in ys]
    good = 0 if k == 0 else 7
    for i, (x, y) in enumerate(pts):
        z = 0.32 + 0.68 * size_at(y)
        if i < good:
            if i + 1 < good:
                x2, y2 = pts[i + 1]
                z2 = 0.32 + 0.68 * size_at(y2)
                for f in (0.78, 0.4):
                    rail(s, (x, y - 36 * z * f), (x2, y2 - 36 * z2 * f), 3 if z > 0.6 else 2, seed=i)
            post(s, x, y, 36 * z)
        elif i in (0, 2, 3, 5, 6):
            j = (0, 2, 3, 5, 6).index(i)
            post(s, x, y, 36 * z * (0.9, 0.95, 0.5, 0.9, 1)[j], "old", (-0.1, 0.25, 0, -0.38, 0.1)[j])
            if i == 5:
                rail(s, (x - 8, y - 20), (pts[6][0] + 12, pts[6][1] - 4), 3, "old")
            if i == 2:
                rail(s, (x, y - 14), (pts[3][0] - 6, pts[3][1]), 2, "old")


def fence_near(s, state):
    """The front of the field, with a gap for the farmer to go in by."""
    k = MEND[state]
    y = NEAR_Y + 6
    xs = np.arange(452, 660, 41)
    if k == 0:
        post(s, 494, y, 30, "old", 0.32)
        post(s, 578, y, 34, "old", -0.12)
        rail(s, (452, y + 3), (516, y - 5), 4, "old")
        rail(s, (578, y - 24), (636, y + 4), 4, "old")
    elif k == 1:  # tomorrow's posts, and the ones that were
        post(s, 618, y, 34, "old", -0.14)
        for i in range(5):
            rail(s, (560 - i * 2, y + 6 - i * 3), (610 + i, y + 8 - i * 3), 3, seed=i)
    else:
        for i, x in enumerate(xs):
            if i + 1 < len(xs):
                rail(s, (x + 1, y - 28), (xs[i + 1], y - 28), 4, seed=i)
                rail(s, (x + 1, y - 14), (xs[i + 1], y - 14), 4, seed=i + 2)
            post(s, x, y, 38)


def draw_soil(s, state):
    edge = 0.012 * noise2(H, W, 3, 7, 501)
    m = (YY >= FAR_Y + 2 * n1(9, 502)) & (YY <= NEAR_Y + 2 * n1(9, 503)) & (FIELD_U > edge) & (FIELD_U < 1 + edge)
    if state == "ruin":
        s.paint(m & (deep_noise(9, 505, 4) > -0.1), s.v - 0.9, s.c["land"])
        return
    row = (FIELD_U * ROWS) % 1
    clod = deep_noise(3, 506, 2) * 0.5 + 0.55 * noise2(H, W, 2, 3, 507)
    v = 2.6 + 1.5 * np.cos((row - 0.42) * 2 * math.pi) + 0.7 * clod
    if s.cold:
        s.paint(m, 4.4 + 1.2 * np.cos((row - 0.42) * 2 * math.pi) + 0.5 * clod, s.c["land"], 2)
        bare = m & (row > 0.86) & (clod > 0.15)
        s.paint(bare, 2.8 + clod, s.c["soil"], 1)
        return
    s.paint(m, v, s.c["soil"], 1)


ROWS = 11


def plots(per=15):
    """Every planting spot of the field, back to front: row, x, foot, size, seed."""
    r = np.random.default_rng(521)
    ys = persp(per, FAR_Y + 3, NEAR_Y - 2)
    for j, y in enumerate(ys):
        for i in range(ROWS):
            x = field_x((i + 0.42) / ROWS, y)
            yield i, j, x + r.uniform(-1, 1) * size_at(y) * 2, y + r.uniform(-1, 1), size_at(y), int(r.integers(1, 1 << 30))


def leafy(s, x, y, wide, high, ramp, seed, n=9, droop=0.5):
    """A plant of broad leaves from one root."""
    r = np.random.default_rng(seed)
    for k in range(n):
        side = (k + 0.5) / n * 2 - 1
        side = side * (1 if k % 2 else 0.6)
        lo, hi = high * r.uniform(0.6, 1.05) * (1 - 0.45 * abs(side)), wide * side
        tone = int(np.clip(3 - side * 1.3 + r.integers(-1, 2), 1, len(ramp) - 1))
        steps = max(3, int(high))
        for i in range(steps + 1):
            t = i / steps
            px = x + hi * t
            py = y - lo * (math.sin(t * math.pi * (0.5 + droop * 0.4)))
            fat = 1 + (high > 9) * (0.25 < t < 0.8) + (high > 18) * (0.3 < t < 0.7)
            for q in range(fat):
                s.put(px, py + q, ramp[max(0, tone - (q > 0) - (t < 0.25))])


def corn(s, x, y, z, seed, ripe):
    r = np.random.default_rng(seed)
    high = (17 + 31 * z) * r.uniform(0.9, 1.08)
    ramp = s.c["weed"]
    lean = r.uniform(-0.05, 0.08)
    for k in range(6):  # long bent leaves
        side = 1 if k % 2 else -1
        root = high * (0.12 + 0.13 * k)
        reach = (3 + 9 * z) * r.uniform(0.8, 1.2)
        for i in range(int(reach) + 1):
            t = i / reach
            py = y - root - reach * 0.75 * (t * 1.5 - 1.5 * t * t * 1.1)
            tone = 3 if side < 0 else 2
            s.put(x + lean * root + side * i, py, ramp[tone + (t < 0.6)])
            if z > 0.55 and 0.1 < t < 0.75:
                s.put(x + lean * root + side * i, py + 1, ramp[tone - 1])
    for i in range(int(high)):
        s.put(x + lean * i, y - i, ramp[2])
        if z > 0.6:
            s.put(x + 1 + lean * i, y - i, ramp[1])
    for q in range(3 + int(3 * z)):  # tassel, ear
        s.put(x + lean * high + (q - 2) * 0.7, y - high - 2 + abs(q - 2) * 0.8, s.c["new"][4])
        s.put(x + lean * high, y - high - q * 0.8, s.c["new"][3])
    for i in range(int(3 + 5 * z)):
        s.put(x + 1 + (z > 0.5), y - high * 0.5 - i, s.c["new"][5 if i < 2 else 4])
        if z > 0.5:
            s.put(x + 3, y - high * 0.5 - i, s.c["new"][3])


def sunflower(s, x, y, z, seed):
    r = np.random.default_rng(seed)
    high = (20 + 36 * z) * r.uniform(0.85, 1.12)
    ramp = s.c["leaf"]
    for i in range(int(high)):
        s.put(x + 1.2 * math.sin(i / 11), y - i, ramp[3])
        s.put(x + 1 + 1.2 * math.sin(i / 11), y - i, ramp[1])
    for k in range(4):
        side, root = (1 if k % 2 else -1), high * (0.2 + 0.17 * k)
        reach = int(3 + 6 * z)
        for i in range(reach):
            t = i / reach
            for q in range(1 + int((1 - abs(t - 0.45) * 2) * (1 + 3 * z))):
                s.put(x + side * i, y - root - 2 * math.sin(t * 3) + q, ramp[4 if side < 0 and q == 0 else 3 if q == 0 else 2])
    rad = 2.6 + 4.2 * z
    cx, cy = x + 1.2 * math.sin(high / 11) - 0.5, y - high
    for yy in range(int(cy - rad - 1), int(cy + rad + 2)):
        for xx in range(int(cx - rad - 1), int(cx + rad + 2)):
            d = math.hypot(xx - cx, yy - cy)
            a = math.atan2(yy - cy, xx - cx)
            if d < rad * (0.86 + 0.16 * math.cos(a * 9 + seed % 7)):
                lit = -(xx - cx) - (yy - cy)
                if d < rad * 0.42:
                    s.put(xx, yy, cols("3a1c1e 5f3426 8a5430")[2 if lit > rad * 0.3 else 1 if d < rad * 0.3 else 0])
                else:
                    s.put(xx, yy, cols("c07820 eaa828 fbce42 ffe98c")[int(np.clip(1.9 + lit / rad, 0, 3))])


def pumpkin(s, x, y, rad, seed):
    r = np.random.default_rng(seed)
    pal = cols("6b2420 a03e22 cf6426 ee8c34 fbb458 ffdc94")
    ry = rad * r.uniform(0.7, 0.84)
    for yy in range(int(y - 2 * ry) - 1, int(y) + 1):
        for xx in range(int(x - rad) - 1, int(x + rad) + 2):
            u, v = (xx - x) / rad, (yy - y + ry) / ry
            d = u * u + v * v
            if d < 1:
                rib = math.cos(math.asin(max(-1, min(1, u / max(0.2, math.sqrt(1 - v * v * 0.8))))) * (3 if rad < 6 else 5))
                q = 2.9 - 1.0 * u - 1.4 * v - (0.8 if rib < -0.55 else 0) + (d < 0.3) * 0.3
                s.put(xx, yy, pal[int(np.clip(q, 0, 5))])
    for i in range(max(2, int(rad * 0.45))):
        s.put(x + i * 0.4, y - 2 * ry - i + 1, s.c["weed"][1])
        s.put(x + 1 + i * 0.4, y - 2 * ry - i + 1, s.c["weed"][3])
    for i in range(int(rad * 1.6)):
        s.put(x - rad * 0.5 + i, y + 1, s.c["soil"][0])


def bramble(s, x, y, wide, high, seed):
    """Arched canes over a dark heap, a few pale flowers."""
    r = np.random.default_rng(seed)
    ramp = s.c["weed"]
    rag = noise2(H, W, 2.2, 3, seed)
    big = noise2(H, W, 6, 7, seed + 1)
    u, v = (XX - x) / (wide / 2), (YY - y) / high
    m = (u * u + np.clip(-v, 0, 9) ** 2 + 0.4 * rag + 0.4 * big < 0.85) & (YY <= y)
    s.paint(m, np.clip(1.9 - 1.0 * u - 2.4 * (v + 0.5) + 1.1 * rag + 1.0 * big, 0, 3.9), ramp, 1)
    for k in range(7):
        a = r.uniform(-0.5, 0.5) * wide
        side = r.choice([-1, 1])
        reach, up = wide * r.uniform(0.3, 0.55), high * r.uniform(0.9, 1.35)
        for i in range(int(reach * 1.6)):
            t = i / (reach * 1.6)
            px, py = x + a + side * reach * t, y - up * math.sin(t * math.pi * 0.86) - 1
            if py > y:
                break
            s.put(px, py, cols("6b2f3c 8f4650")[int(t < 0.5)])
            if i % 4 == 1:
                q = int(r.integers(2, 5))
                for dx, dy in ((0, -1), (1, -1), (0, -2), (1, 1), (1, 2)):
                    s.put(px + dx * side, py + dy, ramp[q])
            if i % 9 == 5 and r.random() < 0.5:
                for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
                    s.put(px + dx, py + dy, rgb("fbeef0") if (dx or dy) else rgb("f0c860"))


def thistle(s, x, y, z, seed):
    r = np.random.default_rng(seed)
    high, ramp = (12 + 26 * z) * r.uniform(0.8, 1.2), s.c["weed"]
    for i in range(int(high)):
        s.put(x + 0.04 * i, y - i, ramp[3])
        if i % 4 == 0 and i < high * 0.8:
            for side in (-1, 1):
                for q in range(int(2 + 5 * z * (1 - i / high))):
                    s.put(x + side * (q + 1), y - i - q * 0.7, ramp[4 if side < 0 else 2])
    for dx in (0, -3 * z - 1, 3 * z + 2):
        for i in range(int(1 + 3 * z) + 1):
            for j in range(int(2 + 2 * z)):
                s.put(x + dx + i - z, y - high - j + abs(dx) * 0.8, cols("7a3f86 b565b0 e3a0d4")[min(2, j)] if j else ramp[2])


def dock(s, x, y, z, seed):
    """Tall old seed heads, rust red."""
    r = np.random.default_rng(seed)
    high = (14 + 26 * z) * r.uniform(0.8, 1.2)
    leafy(s, x, y, 4 + 8 * z, 5 + 8 * z, s.c["weed"], seed, 6)
    for i in range(int(high)):
        s.put(x + 0.06 * i, y - i, cols("6b3f34 8f5540")[0])
        if i > high * 0.4:
            for d in range(-1, 2):
                if r.random() < 0.7:
                    s.put(x + 0.06 * i + d, y - i, cols("6b2f30 9a4a3a c07450")[int(r.integers(0, 3))])


def scarecrow(s, x, y, state):
    """It fell asleep on the job; by summer it stands again. A crow is not impressed."""
    k = MEND[state]
    lean = 0.34 if k == 0 else 0.0
    w, c = s.c["wood"], s.c

    def at(a, b):
        return x + a + lean * b, y - b + lean * a * 0.8

    def blob(pts, ramp, seed, tone=2.8):
        q = [at(a, b) for a, b in pts]
        m = s.poly(q)
        mx = np.mean([a for a, _ in q])
        s.paint(m, tone - (XX - mx) / 7 + 0.8 * noise2(H, W, 4, 2, seed) - 0.8 * ~np.roll(m, -1, 0), ramp, 1)

    for i in range(52):
        for j in range(2):
            s.put(*at(j, i), w[3 - 2 * j])
    coat = cols("3a2438 63384a 8f4f52 b56e60 d49a80")
    blob([(-15, 43), (15, 43), (16, 37), (7, 36), (8, 18), (-7, 17), (-6, 36), (-16, 37)], coat, 601)
    for i in range(5):
        for side in (-1, 1):
            s.put(*at(side * (16 + i), 40 - i * side * 0.5), c["new"][4])
            s.put(*at(side * (16 + i * 0.7), 38 - i), c["new"][3])
        s.put(*at(-5 + i * 3, 16 - i % 2), c["new"][3])
        s.put(*at(-5 + i * 3, 15), c["new"][4])
    blob([(-5, 54), (5, 54), (6, 48), (4, 43), (-4, 43), (-6, 48)], c["cob"], 602, 3.4)
    for a, b in ((-3, 50), (2, 50)):
        s.put(*at(a, b), rgb("3a2030"))
    for a in range(-3, 4):
        s.put(*at(a, 46 + (abs(a) > 1) + (abs(a) > 2)), rgb("7a3a40"))
    blob([(-11, 55), (11, 54), (10, 52), (-11, 52)], c["old"], 603, 3.5)
    blob([(-6, 55), (-4, 62), (2, 63), (5, 60), (6, 54)], c["old"], 604, 3.3)
    if s.cold:
        for a in range(-10, 11):
            s.put(*at(a, 55 + (abs(a) < 6) * 8), c["snow"][5])
            s.put(*at(a, 56 + (abs(a) < 5) * 8), c["snow"][4])
    if k in (0, 2):  # the crow
        bx, by = at(-13, 45) if k == 0 else at(2, 64)
        for dx, dy, q in [(i, j, 0) for i in range(-3, 4) for j in range(0, 4) if abs(i) + j < 6] + [(-4, -1, 0), (-3, -1, 0), (-4, -2, 0), (-3, -2, 0), (-5, -1, 3), (-6, -1, 3), (4, 3, 0), (5, 4, 0), (-1, 1, 1), (0, 1, 1), (1, 2, 1), (-3, -2, 1)]:
            s.put(bx + dx, by + dy - 3, cols("1c1c30 3a4468 5c6484 c8a050")[q])


def draw_field(s, state):
    draw_soil(s, state)
    k = MEND[state]
    things = []
    r = np.random.default_rng(531)
    if k == 0:
        for _ in range(520):
            y = VAN[1] + 1 / r.uniform(1 / (NEAR_Y + 4 - VAN[1]), 1 / (FAR_Y - 2 - VAN[1]))
            u = r.uniform(-0.02, 1.02)
            x, z = field_x(u, y), size_at(y)
            q = r.random()
            seed = int(r.integers(1, 1 << 30))
            if x > W + 6:
                continue
            patch = noise2(1, 1, 1, 1, int(u * 7) * 31 + int((y - 200) / 14))[0, 0]
            if q < 0.045:
                things.append((y, lambda a=(x, y, z, seed): thistle(s, *a)))
            elif q < 0.10:
                things.append((y, lambda a=(x, y, z, seed): dock(s, *a)))
            else:
                tall = int((6 + 17 * z) * r.uniform(0.7, 1.25))
                base = 1 if patch < 0 else 2
                tones = [s.c["weed"][base - 1], s.c["weed"][base], s.c["weed"][base + 1], s.c["weed"][base + 2]]
                if r.random() < 0.2:
                    tones = list(cols("6b5a3a 9a8450 c4ac6c e4d298"))
                things.append((y, lambda a=(x, y, tall, seed, tones): pb.blades(s, a[0], a[1], a[2], np.random.default_rng(a[3]), a[4])))
        for x, y, w, h, seed in ((404, 262, 46, 17, 1), (556, 256, 60, 20, 2), (470, 282, 50, 17, 3), (364, 306, 66, 26, 4), (606, 304, 90, 32, 5), (520, 322, 74, 25, 6), (468, 246, 30, 11, 7)):
            things.append((y, lambda a=(x, y, w, h, 700 + seed * 5): bramble(s, *a)))
        things.append((274, lambda: scarecrow(s, 498, 274, state)))
    else:
        for i, j, x, y, z, seed in plots(13 if k != 3 else 11):
            if x > W + 20:
                continue
            q = np.random.default_rng(seed)
            if k == 1:
                if i < 6 and not (i == 5 and j > 7):
                    things.append((y, lambda a=(x, y, 1.5 + 4.5 * z, 2 + 5 * z, s.c["weed"][1:], seed, 5): leafy(s, *a)))
                elif i > 8 and j < 5 and q.random() < 0.55:
                    things.append((y, lambda a=(x, y, 10, q): pb.blades(s, *a, list(s.c["weed"][1:5]))))
            elif k == 2:
                if i == 0:
                    if j % 2:
                        things.append((y, lambda a=(x, y, z, seed): sunflower(s, *a)))
                elif i < 4:
                    things.append((y, lambda a=(x, y, 3 + 8 * z, 5 + 9 * z, s.c["leaf"], seed, 12, 0.8): leafy(s, *a)))
                    if i == 2:
                        things.append((y + 0.1, lambda a=(x, y, z): [s.put(a[0] + d, a[1] - 3 - 5 * a[2] + e, rgb("e0403c" if e else "f8887a")) for d, e in ((-2, 0), (-1, 0), (-2, 1), (3, 2), (4, 2), (3, 3), (4, 3), (3, 1))]))
                elif i < 7:
                    things.append((y, lambda a=(x, y, 3 + 7 * z, 4 + 7 * z, cols("16483c 2f7050 5a9a62 98c07a d4e2a8"), seed, 11, 1.0): leafy(s, *a)))
                else:
                    things.append((y, lambda a=(x, y, z, seed, False): corn(s, *a)))
            elif k == 3:
                if i < 7:
                    things.append((y - 0.5, lambda a=(x, y, 5 + 10 * z, 4 + 7 * z, cols("2f3f2c 4f5c30 747a38 9f9a48 c9b862"), seed, 9, 0.9): leafy(s, *a)))
                    if q.random() < 0.52:
                        things.append((y + 1, lambda a=(x + q.uniform(-3, 3), y + 1, (2.6 + 6.4 * z) * q.uniform(0.75, 1.3), seed): pumpkin(s, *a)))
            elif k == 4 and i > 6 and q.random() < 0.6:
                things.append((y, lambda a=(x, y, int(4 + 6 * z), q): pb.blades(s, *a, list(s.c["weed"][1:5]))))
        if k == 3:  # corn stooks
            for x, y, seed in ((548, 250, 1), (592, 262, 2), (560, 284, 3), (626, 296, 4), (600, 316, 5)):
                things.append((y, lambda a=(x, y, size_at(y), seed): stook(s, *a)))
        things.append((274, lambda: scarecrow(s, 503, 274, state)))
    for _, f in sorted(things, key=lambda q: q[0]):
        f()


def stook(s, x, y, z, seed):
    """Stalks tied together at the neck, standing on their feet."""
    r = np.random.default_rng(seed)
    high, wide, ramp = 22 + 34 * z, 6 + 12 * z, s.c["new"]
    for k in range(int(26 + 40 * z)):
        a = r.uniform(-1, 1)
        tone = int(np.clip(3 - a * 1.6 + r.uniform(-1, 1), 0, 5))
        for i in range(int(high)):
            t = i / high
            spread = abs(t - 0.66) / 0.66 if t < 0.66 else (t - 0.66) * 1.7
            s.put(x + a * wide * (0.2 + 0.8 * spread), y - i + 3 * a * a * (t < 0.1), ramp[max(0, tone - (t < 0.12))])
    for i in range(int(-wide * 0.3), int(wide * 0.3) + 1):
        for j in range(2):
            s.put(x + i, y - high * 0.66 + j, s.c["wood"][1 + j])
    for i in range(int(wide * 1.7)):
        s.put(x - wide * 0.7 + i, y + 1, s.c["soil"][0])


# ---------------------------------------------------------------- things about the yard


def ladder(s, x0, y0, x1, y1):
    n = int(abs(y1 - y0))
    for i in range(n):
        t = i / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if i % 6 == 3:
            for d in range(1, 8):
                s.put(x + d, y, s.c["pale"][4])
                s.put(x + d, y + 1, s.c["pale"][1])
        for d, q in ((0, 4), (1, 2), (8, 4), (9, 1)):
            s.put(x + d, y, s.c["pale"][q])


def washing(s):
    a, b = (296, 226), (374, 214)
    for (x, y), h in ((a, 34), (b, 30)):
        post(s, x, y, h, "wood")
    (ax, ay), (bx, by) = (a[0] + 1, a[1] - 32), (b[0] + 1, b[1] - 28)
    n = bx - ax
    line = [ay + (by - ay) * i / n + 5 * math.sin(i / n * math.pi) for i in range(n + 1)]
    for i, y in enumerate(line):
        s.put(ax + i, y, rgb("f0e4c8"))
    # A sheet, a blue shirt, two socks that are not a pair.
    for x0, w, h, ramp in ((8, 22, 19, s.c["cob"][1:]), (35, 15, 15, cols("1e2f58 34508a 4f74b0 7c9ccb a8c2e0")), (55, 4, 9, cols("6b2230 a03a40 cf5f54 e88f74")), (63, 4, 8, cols("1e4a48 34706a 5a9a88 8cc0a4"))):
        for i in range(w):
            hem = h + round(1.4 * math.sin(i / 3.2 + x0))
            for j in range(hem):
                q = len(ramp) - 1.6 - 0.9 * (math.sin(i / 2.6 + j / 11 + x0) < -0.2) - (i > w * 0.8) - 0.8 * (j < 2)
                if w == 15:
                    if 5 < j and not 3 <= i < 12:
                        continue
                    if j == 5 and not 3 <= i < 12:
                        q = 1
                if w == 4 and j > hem - 4:
                    s.put(ax + x0 + i + 2, line[x0 + i] + 1 + j, ramp[int(q)])
                s.put(ax + x0 + i, line[x0 + i] + 1 + j, ramp[max(0, int(q))])
        for i in (1, w - 2):
            s.put(ax + x0 + i, line[x0 + i] - 1, s.c["pale"][5])
            s.put(ax + x0 + i, line[x0 + i], s.c["pale"][3])
    s.paint(((XX - 344) / 34) ** 2 + ((YY - 226) / 2.6) ** 2 < 1, s.v - 1.4, s.c["land"])


def woodpile(s, x, y, w, h, full):
    if not full:
        w, h = int(w * 0.6), int(h * 0.55)
    s.img[(XX >= x) & (XX < x + w) & (YY > y - h) & (YY <= y)] = s.c["wood"][0]
    r = np.random.default_rng(7)
    j = 0
    while j * 5 < h - 2:
        i = -1 if j % 2 else 1
        while i < w - 4:
            rad = r.uniform(2.3, 3.0)
            cx, cy = x + i + 2.5, y - 2.5 - j * 5
            t = int(r.integers(0, 2))
            for yy in range(int(cy - 3), int(cy + 4)):
                for xx in range(int(cx - 3), int(cx + 4)):
                    d = math.hypot(xx - cx, yy - cy)
                    if d < rad:
                        s.put(xx, yy, s.c["pale"][1 if d > rad - 0.9 and xx + yy > cx + cy else 3 + t if d > 1 else 2 + t])
            i += 6
        j += 1
    if s.cold:
        for i in range(-1, w + 1):
            for q in range(4 - (i in (-1, w)) * 2):
                s.put(x + i, y - h - q + 1, s.c["snow"][5 if q > 1 else 3])


def footprints(s):
    """Out to the woodpile and home again, along the lane."""
    pts = list(pb.spline([(214, 356, 0), (270, 316, 0), (326, 277, 0), (382, 249, 0), (432, 233, 0), (462, 222, 0)], 200))
    last, side = None, 1
    for x, y, _ in pts:
        z = size_at(y) if y > 214 else 0.2
        z = max(0.2, z)
        if last and math.hypot(x - last[0], (y - last[1]) * 1.4) < 3 + 13 * z:
            continue
        last, side = (x, y), -side
        w, h = max(2, round(6 * z)), max(1, round(4.4 * z))
        for i in range(w):
            for j in range(h):
                if (i in (0, w - 1)) and (j in (0, h - 1)) and w > 3:
                    continue
                s.put(x + side * 5 * z + i, y + side * 2 * z + j, s.c["land"][0 if j < h * 0.6 else 1])
            s.put(x + side * 5 * z + i, y + side * 2 * z + h, s.c["land"][6])


def barrel(s, x, y):
    for j in range(17):
        half = 5.4 + 1.3 * math.sin(j / 16 * math.pi)
        for i in range(int(-half), int(half) + 1):
            q = 3 - (i > half * 0.3) - (i > half * 0.7) + (i < -half * 0.5)
            s.put(x + i, y - j, s.c["wood"][q] if j not in (3, 12) else s.c["stone"][q])
    for i in range(-5, 6):
        s.put(x + i, y - 17, s.c["glass"][3 if i < 2 else 2] if not s.cold else s.c["snow"][5])


# ---------------------------------------------------------------- the front


def draw_front(s, state):
    r = np.random.default_rng(195)
    rise = 5 + 3 * noise1(W, 31, 196) + 2 * noise1(W, 7, 197)
    edge = np.interp(XS, [0, 70, 110, 150, 290, 330, 420, 560, 640], [13, 7, -6, -18, -18, -4, 2, 8, 16])
    rise = rise + edge
    dark = s.c["slope"] if not s.cold else s.c["slope"][1:]
    s.paint(YY > H - rise[None, :], 0.6 + 0.8 * noise2(H, W, 4, 12, 198), dark)
    for x in range(-2, W + 3, 1):
        root = H - rise[int(np.clip(x, 0, W - 1))]
        if root < H + 1 and r.random() < 0.2:
            pb.blades(s, x, int(root) + 2, int(r.integers(6, 14)), r, [dark[0], dark[0], dark[1], dark[2]])
    if s.year in ("spring", "summer"):
        for x, y, hue in ((22, 352, 0), (36, 358, 0), (12, 360, 1), (606, 352, 1), (622, 346, 0), (590, 358, 1)):
            foxglove(s, x, y, int(r.integers(24, 36)), hue, r)


def foxglove(s, x, y, tall, hue, r):
    pal = cols("7a2f62 b8508a e58cb4 fbd0e0") if hue == 0 else cols("5a4a94 8470c0 b4a0e2 e4d8f8")
    for i in range(tall):
        s.put(x + 1.5 * math.sin(i / 14), y - i, s.c["slope"][2])
        t = i / tall
        if t > 0.35 and i % 3 == 0:
            for side in (-1, 1):
                n = 1 + round(3 * (1 - t))
                for q in range(n):
                    s.put(x + side * (q + 1), y - i + q // 2, pal[3 - q if side < 0 else max(0, 2 - q)])
                    s.put(x + side * (q + 1), y - i + 1 + q // 2, pal[1 if side < 0 else 0])


# ---------------------------------------------------------------- the whole view


def view(year, state):
    """The farm as an array. state is ruin, or the name of the season it has been mended to."""
    s = Scene(year)
    k = MEND[state]
    draw_sky(s)
    draw_hills(s)
    draw_ground(s, state)
    for x, y, w, h, seed in ((268, 182, 40, 13, 1), (304, 180, 30, 10, 2), (352, 178, 34, 12, 3), (574, 160, 34, 12, 4), (232, 186, 24, 8, 5), (20, 176, 60, 13, 6), (150, 180, 40, 11, 7)):
        if not s.cold:
            pb.draw_bush(s, x, y, w, h, 800 + seed)
        else:
            snowy_bush(s, x, y, w, h, 800 + seed)
    shade = ((XX - 500) / 96) ** 2 + ((YY - 219) / 7) ** 2 + 0.2 * noise2(H, W, 2, 8, 6) < 1
    s.paint(shade & (XX > 470) & (YY > 214), 1.2 + 0.5 * noise2(H, W, 2, 9, 271), s.c["path"])
    draw_barn(s, state)
    draw_house(s, state)
    if state == "summer":
        ladder(s, 500, 215, 506, 128)
        washing(s)
    if k >= 1:
        barrel(s, 394, 216)
    if k >= 3:
        woodpile(s, 556 if k == 3 else 554, 222, 32, 25, k == 4)
    draw_tree(s, 92, 226, 172, 21)
    draw_grass(s, state)
    if state == "spring":
        weed_heap(s, 250, 236)
    if state == "fall":
        haycock(s, 250, 226, 24, 36, 5)
        haycock(s, 206, 214, 16, 24, 6)
    if state == "winter":
        snowman(s, 250, 234)
    if state == "ruin":  # nettles and docks right up to the wall
        r = np.random.default_rng(61)
        for _ in range(90):
            x = r.uniform(HX0 - 12, HX1 + 26)
            if 452 < x < 480:
                continue
            pb.blades(s, x, 217 + r.uniform(0, 5), int(r.integers(5, 15)), r, list(s.c["weed"][1:5]))
        for x, w, h, seed in ((398, 26, 13, 3), (556, 34, 18, 4)):
            bramble(s, x, 221, w, h, 760 + seed)
    if s.cold:
        footprints(s)
    fence_far(s, state)
    draw_field(s, state)
    fence_left(s, state)
    fence_near(s, state)
    draw_front(s, state)
    return s


def weed_heap(s, x, y):
    """What stood in the field last week."""
    bramble(s, x, y, 56, 19, 905)
    r = np.random.default_rng(12)
    for _ in range(26):
        a = r.uniform(-24, 24)
        pb.blades(s, x + a, y - max(0, 13 - abs(a) * 0.6) * r.random(), int(r.integers(4, 9)), r, list(cols("6b5a3a 9a8450 c4ac6c e4d298")))
    for j in range(24):  # the fork, left standing in it
        for d in (0, 1):
            s.put(x + 6 + d + j * 0.25, y - 10 - j, s.c["pale"][4 - 2 * d])


def haycock(s, x, y, wide, high, seed):
    rag = noise2(H, W, 7, 1.6, seed)
    t = np.clip((y - YY) / high, 0, 1)
    half = wide * (0.86 + 0.2 * np.sin(t * 3.1)) * (1 - t**2.2) ** 0.7
    u = (XX - x) / np.maximum(half, 0.5)
    m = (YY <= y) & (YY > y - high) & (np.abs(u) + 0.12 * rag < 1)
    s.paint(((XX - x - wide * 0.5) / wide / 1.3) ** 2 + ((YY - y) / 3.4) ** 2 < 1, s.v - 1.6, s.c["land"])
    s.paint(m, 3.0 - 1.4 * u + 0.9 * rag + 0.6 * t - 1.2 * (t < 0.08), s.c["new"], 1)
    for j in range(7):
        s.put(x, y - high - j + 2, s.c["wood"][3])
        s.put(x + 1, y - high - j + 2, s.c["wood"][1])


def snowman(s, x, y):
    """Somebody lent it a good hat."""
    s.paint(((XX - x - 9) / 19) ** 2 + ((YY - y) / 3.2) ** 2 < 1, 1.4, s.c["land"])
    for cy, rad in ((y - 9, 11), (y - 25, 8), (y - 37, 5.6)):
        u, v = (XX - x) / rad, (YY - cy) / rad
        m = u * u + v * v < 1
        s.paint(m, 3.9 - 1.3 * u - 1.0 * v + 0.35 * noise2(H, W, 4, 5, 7), s.c["snow"], 1)
    for i in range(-10, 11):
        for j in range(2):
            s.put(x + i, y - 41 + j + (abs(i) > 7), s.c["new"][3 - 2 * j])
    for i in range(-5, 6):
        for j in range(5 - (abs(i) > 3)):
            s.put(x + i, y - 42 - j, s.c["new"][4 if i < -1 else 3 if i < 3 else 2])
        s.put(x + i, y - 42, rgb("8f3f44"))
    for a, b, q in ((-2, 38, "2a2438"), (2, 38, "2a2438"), (0, 36, "d8762e"), (1, 36, "e89040"), (2, 36, "d8762e"), (3, 35, "b85a24"), (0, 27, "2a2438"), (0, 23, "2a2438")):
        s.put(x + a, y - b, rgb(q))
    for i in range(-5, 6):
        s.put(x + i, y - 32 + (abs(i) < 3), rgb("a03a48"))
        s.put(x + i, y - 31 + (abs(i) < 3), rgb("7a2a40"))
    for i in range(6):
        s.put(x + 4, y - 30 + i, rgb("a03a48" if i % 3 else "e8c8b0"))
        s.put(x + 5, y - 30 + i, rgb("7a2a40"))
    for i in range(12):
        s.put(x - 7 - i * 0.8, y - 27 - i * 0.6, s.c["wood"][2])
        s.put(x + 7 + i * 0.8, y - 27 - i * 0.3, s.c["wood"][1])


def snowy_bush(s, x, y, w, h, seed):
    rag, big = noise2(H, W, 2.4, 3.6, seed), noise2(H, W, 6, 8, seed + 1)
    u, v = (XX - x) / (w / 2), (YY - y) / h
    m = (u * u + np.clip(-v, 0, 9) ** 2 + 0.3 * rag + 0.25 * big < 1) & (YY <= y)
    s.paint(m, np.clip(2.4 - 1.1 * u - 3.0 * (v + 0.5) + rag + big, 0, 5), s.c["leaf"], 2)


# ---------------------------------------------------------------- the farmer, large, from behind


def fold(f, m, pts, by):
    """A fold: a wedge that thins out at its ends, on the cloth m only."""
    n = len(pts)
    for i in range(n - 1):
        (ax, ay), (bx, by_) = pts[i], pts[i + 1]
        steps = max(2, int(2 * math.hypot(bx - ax, by_ - ay)))
        for q in range(steps):
            t = (i + q / steps) / (n - 1)
            wide = 0.4 + 1.5 * math.sin(math.pi * min(1, t * 1.15)) ** 1.5
            x, y = f.to(ax + (bx - ax) * q / steps, ay + (by_ - ay) * q / steps)
            for d in np.arange(-wide / 2, wide / 2 + 0.01, 0.5):
                px, py = math.floor(x + d), math.floor(y)
                if 0 <= px < f.w and 0 <= py < f.h and m[py, px] and (px, py) not in f.done:
                    f.done.add((px, py))
                    f.lev[py, px] += by


def farmer_cell(i):
    """0 stands, 1 has a hand at the hat, 2 is 0 with a breath in it. 3 and 4 are the hand on its way up."""
    f = pbp.Fig(110, 176, 46, 166, pbp.SPRING)
    f.done = set()
    up = -1 if i == 2 else 0
    f.cast(2, 0, 21, 3.6, 46)
    f.cast(41, -1, 18, 2.6, 12)
    # The case, with a rolled blanket strapped on.
    c = f.poly([(25, -25), (57, -25), (57, -1), (25, -1)], "leather", 0.3, smooth=False, soft=2.2)
    for x in (31, 49):
        f.poly([(x, -26), (x + 3.4, -26), (x + 3.4, -1), (x, -1)], "umber", 0.9, smooth=False, soft=1)
        f.dot(x + 1, -17, "e8c066")
        f.dot(x + 2, -17, "c49240")
    f.line([(26, -18.6), (56, -18.6)], -1.6, c)
    f.line([(26, -17.6), (56, -17.6)], 0.8, c)
    for x, y in ((25, -25), (56, -25), (25, -2), (56, -2)):
        f.dot(x, y, "a87a40")
    r = f.limb([(27, -30, 5), (55, -30, 5)], "wine", 0.2, soft=2.4)
    for x in (32, 50):
        f.line([(x, -36), (x, -25)], -1.8, r)
        f.line([(x + 1, -36), (x + 1, -25)], -1.0, r)
    f.oval(55.4, -30, 2.2, 4.6, "wine", -1.0)
    f.oval(55.4, -30, 0.9, 2.2, "wine", 0.9, contact=0)
    # Boots and trousers. The weight is on the left leg.
    for x, tone, toe in ((-9, 0, -1.6), (10.5, -0.35, 2.4)):
        f.poly([(x - 5, -17), (x + 5, -17), (x + 5.4, -4), (x + 5.8 + max(0, toe), -0.4), (x - 5.6 + min(0, toe), -0.4), (x - 5.4, -4)], "leather", tone, soft=2.2)
        m = f.poly([(x - 5.6 + min(0, toe), -2.2), (x + 5.8 + max(0, toe), -2.2), (x + 5.8 + max(0, toe), 0), (x - 5.6 + min(0, toe), 0)], "umber", -1.6, smooth=False, soft=1)
        f.line([(x - 4.5, -9), (x + 4.5, -8)], -0.9)
    legs = f.poly([(1, -78), (13, -78), (14.4, -66), (15.4, -44), (16.6, -14), (10, -11.6), (4.4, -14), (3.4, -42), (0.4, -62)], "umber", -0.35, soft=3.4)
    fold(f, legs, [(4, -44), (9, -41), (14, -42)], -0.9)
    fold(f, legs, [(5, -20), (10, -17), (15, -18)], -1.0)
    fold(f, legs, [(6, -26), (9, -23), (12, -23)], 0.9)
    fold(f, legs, [(7, -64), (9, -52), (8, -40)], -0.6)
    leg = f.poly([(-13, -78), (1, -78), (2, -64), (-1, -46), (-2.6, -14), (-9, -11.6), (-15.2, -14), (-15, -44), (-14.4, -66)], "umber", 0.1, soft=3.4)
    fold(f, leg, [(-14, -42), (-8, -39), (-2, -42)], -0.9)
    fold(f, leg, [(-13, -47), (-8, -44), (-4, -45)], 0.8)
    fold(f, leg, [(-14, -19), (-9, -16), (-3, -18)], -1.0)
    fold(f, leg, [(-5, -60), (-6, -50), (-7, -44)], -0.6)
    fold(f, leg | legs, [(1, -76), (1.4, -68), (0, -58)], -1.2)
    fold(f, leg, [(-1, -61), (-5, -62.6), (-11, -62)], -0.9)
    fold(f, legs, [(2, -61), (6, -62.6), (11, -62)], -0.9)
    p = f.poly([(5, -75), (12, -74.6), (11.6, -67), (8.6, -65.4), (5.2, -67)], "umber", 0.25, smooth=False, soft=1.2)
    f.line([(5.5, -73), (11.5, -72.6)], -0.9, p)
    q = f.poly([(-12, -41), (-5, -40), (-5.4, -32), (-12.4, -33)], "slate", 0.1, smooth=False, soft=1.4)  # a patch on the knee's back
    for x, y in ((-12, -39), (-12, -36), (-10, -34), (-7, -33), (-6, -36), (-6, -38), (-9, -41)):
        f.dot(x, y, "c8b48c")
    # Left arm, hanging; sleeve rolled above the elbow.
    f.limb([(-20.6, -98, 4.0), (-21.4, -86, 3.4), (-20.6, -78, 2.9)], "fair", -0.1, soft=2)
    f.poly([(-23.8, -78), (-18, -78), (-17.4, -72), (-19, -67.6), (-22.4, -67), (-24.4, -72)], "fair", 0.1, soft=1.6)
    f.line([(-21, -72), (-20.6, -67.5)], -1.0)
    f.line([(-18.6, -74), (-17.6, -71)], -0.8)
    a = f.limb([(-15.6, -117 + up, 6.4), (-19.6, -107 + up, 5.6), (-20.4, -99, 5.4)], "blue", 0.1, soft=2.8)
    f.limb([(-24.4, -98, 1.5), (-16.8, -97, 1.5)], "blue", 0.7, soft=1)
    fold(f, a, [(-24, -106), (-20, -103), (-16, -104)], -0.9)
    # Body.
    b = f.poly([(-5, -125 + up), (5, -125 + up), (13, -122 + up), (18.6, -115 + up), (17, -100), (14, -86), (14, -76), (0, -74.6), (-13.6, -76), (-14, -86), (-16.6, -100), (-18, -115 + up), (-12.6, -122 + up)], "blue", 0.15, soft=4.6)
    fold(f, b, [(-15, -113), (-9, -108), (-1, -107)], -0.7)
    fold(f, b, [(13, -114), (9, -106), (3, -98), (1, -88)], -0.8)
    fold(f, b, [(-13, -101), (-8, -93), (-6, -82)], -0.9)
    fold(f, b, [(-10, -101), (-6, -94), (-4, -86)], 0.7)
    fold(f, b, [(12, -98), (8, -90), (8, -82)], -0.9)
    fold(f, b, [(-12, -84), (-6, -81), (1, -83)], -0.9)
    fold(f, b, [(2, -80), (7, -83), (13, -82)], -0.8)
    f.line([(-14, -118.4 + up), (-6, -120 + up), (6, -120 + up), (14, -118.4 + up)], -0.9, b)  # the yoke
    f.line([(-13, -117.4 + up), (-6, -119 + up), (6, -119 + up), (13, -117.4 + up)], 0.6, b)
    belt = f.poly([(-13.6, -79.4), (0, -77.6), (14, -79.4), (14.2, -75.6), (0, -73.6), (-13.8, -75.6)], "leather", 0.0, smooth=False, soft=1.2)
    f.line([(-13, -78.6), (0, -77), (13, -78.6)], 0.9, belt)
    p = f.poly([(-11.6, -73.6), (-4.4, -72.8), (-4.6, -65), (-7.8, -63.4), (-11.4, -65.4)], "umber", 0.35, smooth=False, soft=1.2)
    f.line([(-11, -71.6), (-5, -71)], -0.9, p)
    # Neck and head.
    hy = up
    f.limb([(0, -124 + hy, 4.6), (0.4, -130 + hy, 4.4)], "tan", -0.5, soft=2)
    col = f.poly([(-7.4, -126 + hy), (0, -127.4 + hy), (7.6, -126 + hy), (8.4, -121.6 + hy), (0, -120.4 + hy), (-8, -121.6 + hy)], "blue", 0.7, soft=1.6)
    f.line([(-7, -122 + hy), (0, -121 + hy), (7, -122 + hy)], -1.2, col)
    f.oval(0.6, -135 + hy, 8.2, 9.6, "fair", -0.3)
    f.oval(9.2, -134 + hy, 1.7, 2.7, "fair", 0.2, contact=0)
    f.oval(-7.8, -134 + hy, 1.6, 2.7, "fair", 0.5, contact=0)
    h = f.poly([(-7.6, -141 + hy), (-8.2, -132 + hy), (-6, -127.4 + hy), (-3, -125.4 + hy), (0, -126.8 + hy), (3, -125 + hy), (6, -127.2 + hy), (8.6, -132 + hy), (8.6, -141 + hy)], "chestnut", 0.1, soft=2.4)
    for x in (-5, -1.6, 2, 5.4):
        fold(f, h, [(x, -139 + hy), (x + 0.6, -132 + hy), (x * 0.8, -126.5 + hy)], -0.9 if x > -4 else 0.8)
    big_hat(f, 0.6 + (0.8 if i == 1 else 0), -139.6 + hy - (0.8 if i == 1 else 0), {1: -4, 4: 0}.get(i, 2))
    # Right arm.
    if i == 1:  # it goes up to the brim: this will take a while
        a = f.limb([(15.4, -117, 6.4), (24, -118, 5.5), (29.6, -121.6, 5.0)], "blue", -0.2, soft=2.8)
        fold(f, a, [(19, -122), (21, -117), (20, -112)], -0.9)
        f.limb([(30, -121.6, 3.9), (26.6, -131, 3.3), (22.6, -138.4, 2.8)], "fair", 0.0, soft=2)
        f.limb([(27, -118.4, 1.5), (31.6, -125, 1.5)], "blue", 0.6, soft=1)
        f.poly([(24.8, -137), (20.4, -136.4), (17, -139.4), (16.6, -142.6), (20, -144.4), (24, -142.4)], "fair", 0.2, soft=1.6)
        f.line([(17, -141), (20.5, -140.4)], -1.0)
        f.line([(18, -139), (21, -138.4)], -0.9)
    elif i == 3:  # the hand leaves the hip
        f.limb([(30, -99, 3.9), (31.6, -91, 3.4), (31, -84.6, 2.9)], "fair", -0.3, soft=2)
        f.poly([(27.8, -86), (33.6, -86.6), (34.4, -81), (31.6, -77.4), (28, -78.6), (26.8, -82)], "fair", 0.0, soft=1.6)
        f.line([(28.4, -80), (31.4, -79)], -1.0)
        a = f.limb([(15.4, -117, 6.4), (24.4, -109, 5.6), (30, -101.6, 5.2)], "blue", -0.4, soft=2.8)
        f.limb([(25.6, -96.8, 1.5), (34, -97.8, 1.5)], "blue", 0.4, soft=1)
        fold(f, a, [(18, -107), (24, -106), (29, -109)], -0.9)
        fold(f, a, [(17, -115), (21, -111), (26, -105)], 0.6)
    elif i == 4:  # the forearm is up beside the chest
        a = f.limb([(15.4, -117, 6.4), (24, -112, 5.6), (30.6, -109.4, 5.2)], "blue", -0.3, soft=2.8)
        fold(f, a, [(19, -121), (22, -115), (21, -109)], -0.9)
        fold(f, a, [(18, -116), (24, -112), (28, -110)], 0.6)
        f.limb([(33, -115.4, 3.7), (34, -121, 3.4), (33, -126.6, 2.9)], "fair", 0.0, soft=2)
        f.limb([(28.4, -112.6, 1.6), (36.8, -113, 1.6)], "blue", 0.6, soft=1)
        f.poly([(36, -126), (30.4, -125.4), (28.8, -129.4), (29.8, -133), (33.4, -134.2), (36.4, -131)], "fair", 0.2, soft=1.6)
        f.line([(29.6, -131), (32.6, -130.4)], -1.0)
        f.line([(30, -128.6), (32.6, -128)], -0.9)
    else:  # it rests on the hip
        hx = 0.6 if i == 2 else 0
        f.limb([(28.6 + hx, -98, 3.9), (22, -89, 3.4), (16.6, -82.4, 2.9)], "fair", -0.4, soft=2)
        f.poly([(18.6, -86), (20.4, -82), (17, -77.4), (11.8, -77), (10.6, -80), (14, -83.6)], "fair", 0.0, soft=1.6)
        f.line([(11.6, -79), (16, -79.6)], -1.0)
        a = f.limb([(15.4, -117 + up, 6.4), (23 + hx, -107 + up, 5.6), (28 + hx, -99, 5.2)], "blue", -0.45, soft=2.8)
        f.limb([(24 + hx, -95, 1.5), (31.6 + hx, -100.4, 1.5)], "blue", 0.3, soft=1)
        fold(f, a, [(18, -106), (23, -106), (27, -109)], -0.9)
        fold(f, a, [(17, -115), (20, -110), (24, -104)], 0.6)
    return f


def big_hat(f, x, y, tilt):
    """The straw hat from behind and a little above, woven in rounds, one straw loose."""

    def t(pts):
        return pbp.turn(pts, x, y, tilt)

    b = f.oval(x, y, 21, 5.6, "straw", 0.35, tilt, soft=2.2, force=0.8)
    f.line(t([(-19, 1.6), (-12, 3.6), (0, 4.6), (12, 3.6), (19, 1.6)]), -1.3, b)
    f.line(t([(-17, 0.4), (-11, 2), (0, 3), (11, 2), (17, 0.4)]), -0.6, b)
    c = f.poly(t([(-11.4, 1), (-11, -6), (-8.4, -11.4), (-3, -13.6), (3, -13.6), (8.4, -11.4), (11, -6), (11.4, 1), (6, 2.6), (0, 3.2), (-6, 2.6)]), "straw", 0.1, soft=3.6)
    for q, k in ((-8.6, -0.7), (-6, -0.6)):
        f.line(t([(-10.4, q - 0.4), (-5, q + 1), (0, q + 1.4), (5, q + 1), (10.4, q - 0.4)]), k, c)
    band = f.poly(t([(-11.4, -3.4), (-6, -1.8), (0, -1.2), (6, -1.8), (11.4, -3.4), (11.4, 0.6), (6, 2.2), (0, 2.8), (-6, 2.2), (-11.4, 0.6)]), "umber", 0.1, smooth=False, soft=2)
    f.ink(t([(18, 1), (21, 2.4), (23.4, 1.6)]), "straw", 0.6)


# ---------------------------------------------------------------- the post cart


def cart_cells():
    """The cart and mule of the game's opening, turned round, with the carrier on the seat."""
    path = ROOT / "art-source" / "story" / "intro-ride.py"
    spec = importlib.util.spec_from_file_location("intro_ride", path)
    ride = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ride)
    out = []
    for i in range(4):
        cell = Image.new("RGBA", (128, 66))

        def lay(px, x, y):
            solid = (px != np.array(ride.NONE)).any(-1)
            a = np.dstack([px, np.uint8(solid) * 255])[:, ::-1]
            cell.alpha_composite(Image.fromarray(a), (x, y))

        ImageDraw.Draw(cell).ellipse((10, 59, 120, 64), fill=(*pbp.SPRING.cast, pbp.SPRING.dark))
        bob = (0, 0, 1, 0)[i]
        carrier = pbp.Fig(128, 66, 78, 38 + bob, pbp.SPRING).at(0, 0, -1)
        g = carrier
        g.limb([(2, -2, 3.4), (11, -3, 3.0), (13, 4, 2.4)], "slate", 0)
        g.limb([(-1, -14, 2.4), (4, -9, 2.2), (9.6, -9, 1.6)], "teal", -0.6)
        m = g.poly([(-5, -17), (2, -17.6), (4.4, -13), (4.6, -1), (-5.6, -1), (-6.4, -10)], "teal", 0.2, soft=2.2)
        g.line([(-3, -4), (-1, -10)], -0.9, m)
        pbp.head(g, 0.6, -23.4, dict(pbp.KIN["human"], rx=4.4, ry=5.2), "side", "tan", "silver", "short", "silver", 0, "felt", "wine", "ochre", -4, 8.4)
        g.limb([(-2, -14.4, 2.7), (2.6, -8, 2.4), (8.6, -8, 1.8)], "teal", 0.4)
        g.oval(10.2, -8.2, 1.7, 1.6, "tan", 0.4)
        lay(ride.draw_cart(i * 45 / 4 * 1.0).px, 52, 14 + bob)
        body = carrier.picture()
        # The carrier sits behind the footboard and the near side of the cart.
        keep = np.array(body)
        keep[36 + bob :, :, 3] = 0
        cell.alpha_composite(Image.fromarray(keep))
        lay(ride.draw_mule(i).px, 8, 22)
        d = ImageDraw.Draw(cell)
        for x in range(50, 68):  # the reins, slack
            t = (x - 50) / 18
            d.point((x, round(31 + (30 + bob - 31) * t + 3 * math.sin(t * math.pi))), fill=(66, 34, 42, 255))
        out.append(cell)
    return out


# ---------------------------------------------------------------- files


def strip(cells):
    w, h = cells[0].size
    im = Image.new("RGBA", (w * len(cells), h))
    for i, c in enumerate(cells):
        im.paste(c, (i * w, 0))
    return im


def main():
    names = ["arrival.png", "arrival-farmer.png", "arrival-cart.png", "arrival.json"]
    if "--force" not in sys.argv and any((OUT / n).exists() for n in names):
        sys.exit("The files exist. Use --force to paint them again.")
    Image.fromarray(view("spring", "ruin").img).save(OUT / names[0])
    farmer = [farmer_cell(i) for i in range(5)]
    strip([f.picture() for f in farmer]).save(OUT / names[1])
    carts = cart_cells()
    strip(carts).save(OUT / names[2])
    book = dict(
        size=[W, H],
        farmer=dict(file=names[1], cell=[110, 176], frames=5, at=[216 - 46, 352 - 166], feet=[216, 352],
                    names=["stands", "hand to the hat", "breath", "hand leaves the hip", "forearm up"],
                    keys=[[0.0, 0], [0.8, 2], [1.6, 0], [2.4, 2], [3.0, 0], [3.2, 3], [3.3, 4], [3.4, 1]],
                    order=[0, 2, 0, 2, 0, 1, 1, 1], fps=1.5, note="keys are [second, cell], each held until the next; the shot is 5.75 s. order and fps are the older, coarse way. Case and shadow are in the cell; it does not move"),
        cart=dict(file=names[2], cell=list(carts[0].size), frames=4, at=[52, 184], end=[-132, 184], step=2, fps=8,
                  note="rolls out to the left; x falls 2 px a cell, whole numbers only; lay it before the farmer"),
    )
    (OUT / names[3]).write_text(json.dumps(book, indent=1) + "\n")


if __name__ == "__main__":
    main()

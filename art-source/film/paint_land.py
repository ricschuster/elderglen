"""Draw the wide land picture of the story film (note 151): the whole land at late dusk, from high up.

Writes to art-source/film/pictures/: land.png, land-snow.png, land-city.png, land-lights.png and land.json.
The PNGs are the source once they have been touched by hand, so this refuses to overwrite
them without --force. The last light comes from the west (left): crowns and roofs are lit on
their left side. The same code paints the snow picture with other ramps, so nothing moves.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "title"))
from title_common import bayer, clean, noise1, noise2, rgb, smooth  # noqa: E402

OUT = HERE.parents[1] / "art-source" / "film" / "pictures"
NAMES = ("land.png", "land-snow.png", "land-city.png", "land-city-lit.png", "land-lights.png")
NAMES += ("land-light-city.png", "land.json")

W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
BAY = bayer(H, W)
CELL = 96

# Where the houses stand (their feet), house 1 (Highsill) first and house 12 (the valley) last. The lamps are
# never in a row (owner, 2026-12-28); land.json hands these places on to the film.
ROAD = [(588, 200), (520, 262), (566, 340), (436, 296), (460, 216), (384, 166), (312, 196)]
ROAD += [(346, 274), (244, 342), (206, 178), (156, 238), (48, 282)]
WAYS = [(0, 1), (0, 4), (1, 2), (1, 3), (3, 7), (4, 5), (4, 7), (5, 6), (6, 7), (6, 9), (6, 10)]
WAYS += [(7, 8), (8, 10), (10, 11)]
RIVER = [(150, 132), (128, 146), (112, 190), (88, 224), (104, 262), (92, 300), (116, 360), (122, 380)]


def cols(text):
    return [rgb(c) for c in text.split()]


# ---------------------------------------------------------------- colours, dark to light

SKY = cols("0d1233 131a42 1b2350 28305f 3a3a6c 554878 765a80 9a6c7e bd8478")
MTN = cols("1b2449 263058 353f69 4b4f79 6a6289 8f7690")
RANGE = cols("16253f 1c2f49 253c55 324c60")
GREEN = {
    "meadow": cols("0c1d2b 102a35 17383d 204844 2e5a4b 446d53 63825e"),
    "plain": cols("13212d 1c2f37 2a4140 3b534a 536653 6f7b5c 8d9069"),
    "heath": cols("15192e 1f2338 2c2d43 3b394c 504a55 6b5f62 857570"),
    "marsh": cols("0b1c2c 0f2836 16363f 1e4547 2b564e 406755 5c7a5f"),
    "fir": cols("081426 0c1e30 122c3a 1b3d45 2a5250 41685c"),
    "leaf": cols("0b1829 102636 17373d 224b43 315b48 48704e 638457"),
    "path": cols("39364a 554c55 766765 968372"),
    "water": cols("121d3e 1c2c54 2c416e 465a88 7078a0 a38ca0"),
    "soil": cols("1f1a2c 32283a 493a47"),
    "reed": cols("14232f 2c3d3d 55604d 7f7f5f"),
    "thatch": cols("1a1526 2b2234 40333f 5b484a 796254 988063"),
    "slate": cols("161b30 232a42 343d56 4a546b 667084 858c96"),
}
SNOW = {  # a deep blue night: every snow surface steps through the same few blues
    "meadow": cols("172240 202d50 2a3a60 36476e 44557d 53648b 66779c"),
    "plain": cols("1b2643 263253 313f63 3d4d71 4a5b80 596a8e 6a7a9c"),
    "heath": cols("1b2341 272f50 333d5f 3f4a6c 4b587b 596788 6a7698"),
    "marsh": cols("162240 1e2c4e 28395e 34466c 42547b 516289 627498"),
    "fir": cols("08111f 0e1a2d 172740 263858 3b4c74 53648b"),
    "leaf": cols("0f142a 1a1f36 262b45 333d5c 44557d 53648b 66779c"),
    "path": cols("171b31 23263d 30324a 3d4058"),
    "water": cols("0c1430 142145 1c2d52 2b3f62 3c4f76 55618a"),
    "soil": cols("26355a 2a3a60 31426a"),
    "reed": cols("181d31 2c3045 4b4f62 66779c"),
    "thatch": cols("13132a 201f38 2f3d62 44557d 53648b 66779c"),
    "slate": cols("111730 1c2540 2f3d62 44557d 53648b 66779c"),
}
LIME = cols("23233c 393a54 53536b 6f6d7e 8d8890")
STONE = cols("1a1e34 2b3049 40465d 5a5f72 7a7c88")
WOOD = cols("171426 2a2230 44353a 655048 866b56")
DARK = rgb("0a1020")
PANE = rgb("25355a")
FLAME = cols("8a3f24 d9782c f7b04a ffd872 fff3c4")


class Land:
    """One painting of the land; snow only changes the ramps and a few small rules."""

    def __init__(self, snow=False):
        self.snow = snow
        self.r = SNOW if snow else GREEN
        self.img = np.zeros((H, W, 3), np.uint8)
        self.part = np.zeros((H, W), np.uint8)  # 1 wall, 2 roof: used for the lights

    def put(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H:
            self.img[y, x] = c

    def rect(self, x, y, w, h, c):
        self.img[max(0, y) : max(0, y + h), max(0, x) : max(0, x + w)] = c

    def paint(self, mask, value, colours, dither=0.2, tidy=2):
        idx = np.clip(np.floor(value + (BAY - 0.5) * dither), 0, len(colours) - 1).astype(int)
        idx = clean(idx, mask, tidy)
        self.img[mask] = np.array(colours, np.uint8)[idx[mask]]


# ---------------------------------------------------------------- layout


def scale(y):
    """How large things stand at row y: small at the mountains, large at the bottom."""
    return 0.55 + (y - 150) / 260


def way(a, b):
    """The winding road between houses a and b, the same curve as the sketch."""
    (x0, y0), (x1, y1) = ROAD[a], ROAD[b]
    far = math.hypot(x1 - x0, y1 - y0)
    bend = (1 if (a + b) % 2 else -1) * far * 0.09
    k = np.linspace(0, 1, 160)
    off = bend * np.sin(k * math.pi) + far * 0.035 * np.sin(k * 3 * math.pi)
    # A little more wander than the sketch, nothing at the ends.
    off += 1.5 * np.sin(k * math.pi * 7 + a) * np.sin(k * math.pi)
    return np.stack([x0 + (x1 - x0) * k - (y1 - y0) / far * off, y0 + (y1 - y0) * k + (x1 - x0) / far * off], 1)


def spline(points, n=40):
    p = np.array([points[0], *points, points[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.array(out)


def band(points, half, flat=0.6):
    """Distance over half width (below 1 is inside) and the signed side, for a line of points."""
    best, side = np.full((H, W), 99.0), np.zeros((H, W))
    for x, y in points:
        h = half(y)
        r = int(h * 4 + 4)
        ya, yb, xa, xb = max(0, int(y) - r), min(H, int(y) + r), max(0, int(x) - r), min(W, int(x) + r)
        if ya >= yb or xa >= xb:
            continue
        dx, dy = (XX[ya:yb, xa:xb] - x) / h, (YY[ya:yb, xa:xb] - y) / max(0.8, h * flat)
        d = np.hypot(dx, dy)
        up = d < best[ya:yb, xa:xb]
        best[ya:yb, xa:xb][up] = d[up]
        side[ya:yb, xa:xb][up] = (dx + dy)[up]
    return best, side


ROADS = [way(a, b) for a, b in WAYS]
# The two eastern roads join just outside Highsill's gate and go up to the first house as one.
GATE = (556, 217)
UP = [(552, 221), (556, 214), (566, 208), (578, 204), (587, 201)]
ROADS[0] = spline([*UP[::-1], (546, 229), (537, 238), (532, 249), (521, 261)])
ROADS[1] = spline([*UP[::-1], (541, 225), (522, 224), (503, 229), (482, 225), (461, 217)])
# The last road meets the river square on, so that its bridge can lie level.
ROADS[-1] = spline([(156, 238), (140, 239), (127, 247), (114, 253), (86, 254), (70, 259), (57, 268), (49, 282)])
road_d, road_s = band(np.concatenate(ROADS), lambda y: 1.25 + max(0, y - 160) / 130)
river_d, river_s = band(spline(RIVER), lambda y: 2.2 + max(0, y - 140) / 30, 0.7)


def near(x, y, grow=0.0):
    return np.hypot((XX - x) / 1.0, (YY - y) / 0.62) - grow


# Each house: width, wall height, roof height, roof kind, wall kind, stack side, lamp side, extras.
KIND = [
    dict(w=17, wall=7, roof=8, top="thatch", side="lime", stack=1, lamp=-1),  # 1 the first house
    dict(w=21, wall=7, roof=9, top="thatch", side="wood", stack=-1, lamp=1, lean=1),
    dict(w=22, wall=8, roof=9, top="slate", side="stone", stack=1, lamp=-1),
    dict(w=22, wall=7, roof=10, top="thatch", side="wood", stack=1, lamp=1, feet=1),  # marsh, on feet
    dict(w=19, wall=6, roof=8, top="thatch", side="lime", stack=-1, lamp=1, lean=-1),
    dict(w=16, wall=6, roof=9, top="slate", side="stone", stack=1, lamp=-1),  # mountain
    dict(w=19, wall=7, roof=8, top="thatch", side="lime", stack=1, lamp=1),
    dict(w=21, wall=7, roof=9, top="slate", side="lime", stack=-1, lamp=-1, lean=1),
    dict(w=22, wall=7, roof=10, top="thatch", side="lime", stack=1, lamp=1, lean=1),
    dict(w=16, wall=6, roof=9, top="slate", side="wood", stack=-1, lamp=1),  # mountain
    dict(w=20, wall=7, roof=9, top="thatch", side="stone", stack=-1, lamp=1),
    dict(w=19, wall=6, roof=9, top="thatch", side="lime", stack=1, lamp=1),  # the valley, smallest for its row
]


def lamp_at(i):
    """The middle of house i's lantern, on a post beside the house, by the road."""
    (x, y), k = ROAD[i], KIND[i]
    lean = 5 if k.get("lean") == k["lamp"] else 0
    return x + k["lamp"] * (k["w"] // 2 + 5 + lean), y - 8 + 2


keep = (road_d < 1.35) | (river_d < 1.25)
for i, (x, y) in enumerate(ROAD):
    w = KIND[i]["w"] // 2 + 9
    keep |= ((XX - x) / (w * 1.12)) ** 2 + ((YY - y + 7) / 16) ** 2 < 1

# Low hills, far to near: centre, foot, half width, height, strength.
HILLS = [
    (60, 176, 90, 22, 1.0), (276, 176, 74, 17, 0.9), (452, 176, 70, 16, 0.9), (540, 184, 80, 18, 0.8),
    (612, 206, 92, 42, 1.5), (396, 204, 62, 14, 0.8), (228, 208, 70, 15, 0.9), (20, 226, 76, 26, 1.1),
    (340, 238, 74, 13, 0.7), (588, 262, 80, 18, 0.9), (200, 284, 70, 16, 0.9), (440, 262, 90, 10, 0.6),
    (618, 312, 86, 22, 1.0), (292, 306, 60, 10, 0.6), (30, 330, 70, 14, 0.6), (190, 352, 70, 15, 0.7),
    (520, 350, 70, 14, 0.7),
]


def rows_noise(cell, seed, stretch=6.0):
    """Ground noise in the land's own depth: thin streaks far off, broad patches close by."""
    depth = 60 * np.log((np.arange(H) + 0.0).clip(121) - 112)
    n = noise2(420, W, cell, W / round(W / (cell * stretch)), seed, wrap=True)
    i = np.clip(depth, 0, 418)
    lo = i.astype(int)
    f = (i - lo)[:, None]
    out = n[lo] * (1 - f) + n[lo + 1] * f
    # Lean and wander, so that no edge of light runs straight up and down.
    lean = (XX + (YY * 1.7 + 9 * noise1(H, 13, seed)[:, None]).astype(int)) % W
    return np.take_along_axis(out, lean, 1)


def relief():
    """Light on the ground, as steps of a seven step ramp."""
    v = 2.7 + 0.7 * rows_noise(17, 41, 8) + 0.4 * rows_noise(7, 42, 9)
    v += 0.5 * np.clip((205 - YY) / 60, 0, 1) - 0.6 * np.clip((YY - 312) / 48, 0, 1)
    v += 0.35 * np.clip((260 - XX) / 260, 0, 1) * np.clip((250 - YY) / 80, 0, 1)
    for n, (cx, foot, half, high, k) in enumerate(HILLS):
        u = (XX - cx) / half
        wob = noise1(W, 23, 300 + n)[None, :]
        top = foot - high * np.clip(1 - u * u, 0, 1) ** 1.3 * (1 + 0.16 * wob)
        d = YY - top
        rise = np.clip(1 - u * u, 0, 1) ** 0.5
        lit = (d >= 0) & (np.abs(u) < 1)
        fall = np.clip(d / (1.25 * (foot - top) + 0.5), 0, 1)
        skirt = np.clip((1 - np.abs(u)) * 3.5, 0, 1)
        v += np.where(lit, 1.25 * k * rise * skirt * (1.15 * (1 - fall) ** 1.6 - 0.75 * u * (1 - fall) - 0.1), 0)
        behind = (d < 0) & (d > -high * 0.35) & (np.abs(u) < 0.9)
        v -= np.where(behind, 0.95 * k * rise * np.clip((0.9 - np.abs(u)) * 3, 0, 1) * (1 + d / (high * 0.35)), 0)
    return v


def zones():
    """Which kind of ground lies where: 0 meadow, 1 plain, 2 heath, 3 marsh."""
    n = 9 * rows_noise(9, 51, 9) + 9 * rows_noise(3, 52, 14)
    bite = 0.24 * noise2(H, W, 2.6, 8, 84) + 0.16 * noise2(H, W, 1.3, 4, 85)
    z = np.zeros((H, W), int)
    z[((XX - 492) / 112) ** 2 + ((YY - 244) / 42) ** 2 < 1 + n * 0.045] = 1
    z[((XX - 640) / 122) ** 2 + ((YY - 340) / 66) ** 2 < 1 + n * 0.035 + bite] = 2
    z[((XX - 372) / 116) ** 2 + ((YY - 334) / 44) ** 2 < 1 + n * 0.035] = 3
    return z


def pools():
    """Marsh water: flat pools, away from roads and houses."""
    n = 0.75 * noise2(H, W, 7, 26, 61) + 0.45 * noise2(H, W, 3.2, 11, 62)
    mid = 1 - ((XX - 368) / 118) ** 2 - ((YY - 332) / 40) ** 2
    far = np.clip((road_d - 1.5) / 3, 0, 1)
    p = (n + 1.1 * mid - 0.75 > 0) & (far >= 0.35) & (YY > 288)
    for i in (3, 7, 8):
        x, y = ROAD[i]
        p &= ((XX - x) / (52 if i == 8 else 34)) ** 2 + ((YY - y + 4) / 21) ** 2 > 1.25 + 0.6 * n
    grown = sum(np.roll(p, s, a) for a in (0, 1) for s in (1, -1)) >= 2
    return grown & p & (YY > 280)


LIGHT, ZONE, POOL = relief(), zones(), pools()
keep |= POOL

BIG = [  # big old trees of the middle west: foot, width, height
    (186, 226, 25, 26), (131, 219, 29, 20), (214, 250, 27, 28), (252, 232, 22, 23), (187, 283, 30, 30),
    (142, 279, 24, 26), (232, 288, 25, 34), (270, 263, 23, 24), (137, 322, 29, 31), (283, 229, 17, 18),
    (178, 336, 28, 29), (152, 200, 18, 19),
]
FIELDS = [  # tidy fields by the valley's house: corners, row spacing, crop or soil
    ([(8, 296), (38, 293), (44, 306), (10, 310)], 3, "soil"),
    ([(43, 293), (74, 291), (78, 303), (49, 306)], 3, "crop"),
    ([(8, 314), (46, 310), (52, 325), (10, 331)], 4, "crop"),
    ([(52, 309), (80, 307), (84, 319), (58, 324)], 4, "soil"),
    ([(6, 258), (28, 256), (30, 266), (4, 269)], 3, "crop"),
]


def poly(points):
    im = Image.new("1", (W, H))
    ImageDraw.Draw(im).polygon([tuple(p) for p in points], fill=1)
    return np.array(im)


FIELD = np.zeros((H, W), bool)
for pts, _, _ in FIELDS:
    FIELD |= poly(pts)


def plant():
    """Where every tree stands. Woods gather in masses and leave roads, water and houses clear."""
    r = np.random.default_rng(7)
    wood = noise2(H, W, 26, 62, 71) + 0.5 * noise2(H, W, 11, 25, 72)
    out = []
    for x, y, w, h in BIG:
        if not keep[y - h + 5 : y, x - w // 3 : x + w // 3].any():
            out.append(("old", x, y, w, h, int(r.integers(1 << 30))))
    busy = keep | FIELD
    y = 141.0
    while y < 366:
        z = scale(y)
        x = r.uniform(-4, 4)
        while x < W + 5:
            px, py = x + r.uniform(-2, 2) * z, y + r.uniform(-1.6, 1.6) * z
            pick, size, seed = r.random(), r.uniform(0.8, 1.25), int(r.integers(1 << 30))
            x += 6.6 * z
            i, j = int(np.clip(px, 0, W - 1)), int(np.clip(py, 0, H - 1))
            north = np.clip((166 - py) / 14, 0, 1)
            t = wood[j, i] + 1.5 * north
            t += 0.35 * np.exp(-(((px - 215) / 90) ** 2) - ((py - 262) / 60) ** 2)
            t -= 0.8 * (ZONE[j, i] == 1) + 0.75 * (ZONE[j, i] == 3) + 0.25 * (ZONE[j, i] == 2) * (py > 200)
            t -= 1.2 * np.exp(-(((px - 598) / 62) ** 2) - ((py - 196) / 34) ** 2)
            t -= 0.5 * np.exp(-(((px - 48) / 60) ** 2) - ((py - 290) / 46) ** 2)
            edge = 0.42 + 0.2 * (pick - 0.5)
            if t < edge:
                continue
            fir = r.random() < (1.1 if py < 166 else 0.8 if py < 178 else 0.3 if px > 520 else 0.16)
            h = (13 if fir else 9.5) * (z + 0.12 * north) * size
            w = (6.4 if fir else 10.5) * (z + 0.12 * north) * size
            box = busy[max(0, int(py - h)) : max(1, int(py) + 1), max(0, int(px - w / 2)) : max(1, int(px + w / 2) + 1)]
            if box.size and box.any():
                continue
            if any(abs(px - bx) < bw * 0.62 and -bh * 0.75 < py - by < 9 for _, bx, by, bw, bh, _ in out[: len(BIG)]):
                continue
            out.append(("fir" if fir else "tree", px, py, w, h, seed))
        y += 3.5 * z
    # Lone trees that mark places: plains, heath and the river bank.
    for x, y, w, h in ((508, 212, 12, 12), (420, 250, 12, 12), (508, 292, 13, 13), (560, 246, 12, 13), (28, 246, 14, 15), (70, 246, 11, 12)):
        if not keep[y - h : y + 1, max(0, x - w // 2) : x + w // 2].any():
            out.append(("tree", x, y, w, h, x * 31 + y))
    return out


TREES = plant()
MASS = noise2(H, W, 7, 21, 83)
PATCH = noise2(H, W, 15, 40, 77) + 0.35 * noise2(H, W, 7, 19, 78)


# ---------------------------------------------------------------- sky and mountains


def draw_sky(p):
    base = np.interp(YY, [0, 26, 52, 76, 98, 122], [0.2, 1.0, 1.9, 2.8, 3.7, 4.5])
    glow = np.exp(-(((XX - 40) / 210) ** 2) - ((YY - 122) / 34) ** 2)
    base = base + 3.6 * glow + 0.3 * noise2(H, W, 5, 90, 3) + 0.14 * noise2(H, W, 3, 34, 4)
    p.paint(np.ones((H, W), bool), base, SKY, 0.0, 2)
    r = np.random.default_rng(12)
    taken = []
    for _ in range(420):
        x, y, k = int(r.integers(0, W)), int(102 * r.random() ** 1.35), r.random()
        if y > 40 and r.random() < glow[y, x] * 2.2:
            continue
        if any(abs(x - a) + abs(y - b) < 9 for a, b in taken):
            continue
        taken.append((x, y))
        p.put(x, y, rgb("dfe3f2") if k > 0.86 else rgb("9aa3cb") if k > 0.5 else rgb("5d679c"))
        if k > 0.965:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p.put(x + a, y + b, rgb("5d679c"))
    # Long flat clouds in the last light.
    for cx, cy, w, tones in ((70, 84, 118, (5, 6)), (150, 97, 90, (5, 7)), (20, 101, 80, (6, 8)), (262, 88, 70, (3, 4)), (330, 103, 96, (4, 5))):
        n = noise1(W, 13, cx)
        for x in range(max(0, cx - w // 2), min(W, cx + w // 2)):
            t = 1 - ((x - cx) / (w / 2)) ** 2
            up = int(round(2.4 * t * (0.7 + 0.6 * n[x])))
            for y in range(cy - up, cy + 1):
                p.put(x, y, SKY[tones[0]])
            if t > 0.25 + 0.2 * n[x]:
                p.put(x, cy + 1, SKY[tones[1]])


def ridge(points, rough, seed):
    xs, ys = zip(*points)
    line = np.interp(np.arange(W), xs, ys)
    return line + rough * noise1(W, 11, seed) + rough * 0.5 * noise1(W, 5, seed + 1)


def draw_mountains(p):
    top = ridge(
        [(0, 104), (34, 92), (70, 99), (112, 84), (134, 92), (168, 70), (186, 76), (206, 58), (230, 80), (252, 69)]
        + [(284, 88), (318, 82), (344, 64), (360, 70), (382, 48), (404, 66), (424, 56), (452, 86), (484, 71), (500, 82)]
        + [(520, 95), (548, 77), (566, 88), (584, 98), (614, 80), (640, 97)],
        1.7,
        11,
    )
    depth = YY - top[None, :]
    mask = depth >= 0
    fold = np.zeros((H, W))
    for cell, amp, seed in ((30, 1.0, 21), (12, 0.95, 22)):
        wob = noise2(H, W, 16, 22, seed + 9) * cell * 0.35
        n = noise1(W + 400, cell, seed)
        for sign in (1, -1):
            pos = np.clip(XX + 200 + wob + sign * depth * 0.55, 1, W + 396).astype(int)
            fold += 0.5 * amp * np.clip((n[pos] - n[pos + 3]) * cell / 5, -1.2, 0.9)
    slope = -np.gradient(np.convolve(np.pad(top, 4, "edge"), np.ones(9) / 9, "valid"))
    v = 1.55 + 0.95 * fold + 1.0 * slope[None, :] * np.exp(-depth / 16) + 0.75 * np.clip(depth / 42, 0, 1)
    v += 0.7 * np.exp(-(((XX - 40) / 170) ** 2))
    crest = (depth < 12 + 6 * noise1(W, 9, 25)[None, :]) & (slope[None, :] > 0.1)
    v = np.where(crest & (top[None, :] < 92), v + 0.9, np.minimum(v, 3.2))
    tone = MTN if not p.snow else cols("161e40 1f294e 2a365f 38456f 4b5882 66709a")
    p.paint(mask, v + (0.35 if p.snow else 0), tone, 0.0, 3)
    edge = mask & (depth < 1) & (slope[None, :] > 0.05)
    p.img[edge] = tone[5]

    top = ridge(
        [(0, 118), (60, 112), (110, 120), (150, 126), (196, 112), (246, 120), (300, 116), (356, 108), (400, 112)]
        + [(450, 120), (510, 112), (566, 121), (610, 115), (640, 119)],
        1.4,
        31,
    )
    depth = YY - top[None, :]
    n = noise1(W + 400, 19, 33)
    pos = np.clip(XX + 200 - depth * 0.9, 1, W + 397).astype(int)
    v = 1.1 + 2.0 * np.clip(n[pos] - n[pos + 2], -0.3, 0.2) + np.clip(depth / 20, 0, 1.3)
    tone = RANGE if not p.snow else cols("121c38 1a2745 243455 304265")
    p.paint(depth >= 0, v, tone, 0.0, 3)
    # Evening mist at the mountains' feet, in flat streaks.
    pale = cols("3d5273 56678a") if not p.snow else cols("324468 42537a")
    for cx, cy, w in ((62, 126, 96), (196, 128, 70), (262, 125, 60), (356, 127, 110), (470, 126, 84), (560, 128, 100), (420, 123, 44)):
        n = noise1(W, 11, cx)
        for x in range(max(0, cx - w // 2), min(W, cx + w // 2)):
            t = 1 - ((x - cx) / (w / 2)) ** 2
            up = int(round(1.6 * t * (0.8 + 0.7 * n[x])))
            for y in range(cy - up, cy + 1):
                p.put(x, y, pale[0])
            if t > 0.4 + 0.3 * n[x]:
                p.put(x, cy, pale[1])


# ---------------------------------------------------------------- the ground


def draw_ground(p):
    v = LIGHT.copy()
    # The woods' floor lies in shade, and each tree throws a short shade to the east.
    for kind, x, y, w, h, _ in TREES:
        reach = w * (0.75 if kind == "fir" else 0.7)
        d = ((XX - x - reach * 0.35) / reach) ** 2 + ((YY - y) / max(1.5, w * 0.2)) ** 2
        v = np.where(d < 1, np.minimum(v, LIGHT - 1.0), v)
    v = np.where(river_d < 1.9, v - 0.5, v)
    land = YY >= 130 + 3 * noise1(W, 26, 35)[None, :]
    for n, name in enumerate(("meadow", "plain", "heath", "marsh")):
        p.paint(land & (ZONE == n), v, p.r[name], 0.0, 3)

    draw_grass(p, v)

    for pts, gap, kind in FIELDS:
        m = poly(pts)
        lean = (pts[3][0] - pts[0][0]) / max(1, pts[3][1] - pts[0][1])
        u = XX - (YY - pts[0][1]) * lean
        row = np.floor(u + 0.5).astype(int) % gap
        soil, leaf = p.r["soil"], p.r["leaf"]
        p.img[m] = soil[1]
        p.img[m & (row == 0)] = soil[2 if p.snow else 0]
        if p.snow:
            continue  # two close tones only: the lamp beside these fields must win
        if kind == "crop":
            p.img[m & (row == 1)] = leaf[3]
            p.img[m & (row == 1) & (YY % 3 == 0)] = leaf[4]
        else:
            p.img[m & (row == 1)] = soil[2]

    # Marsh pools: a dark near bank, a pale far streak of sky.
    ramp = p.r["water"]
    n = noise2(H, W, 1.6, 22, 63)
    p.paint(POOL, 1.6 + 1.2 * n, ramp, 0.0, 1)
    p.img[POOL & ~np.roll(POOL, 1, 0)] = ramp[0]
    p.img[~POOL & np.roll(POOL, 1, 0) & (road_d > 1) & (YY > 200)] = p.r["marsh"][4]

    # The river: dark under its far bank, sky on the open water.
    bank, water = river_d < 1.22, river_d < 1
    p.img[bank & land] = p.r["meadow"][1]
    lip = bank & ~water & (river_s > 0)
    p.img[lip & land] = p.r["meadow"][4]
    flow = noise2(H, W, 1.7, 9, 64) + 0.5 * noise2(H, W, 1.1, 5, 65)
    v = 2.1 + 1.0 * flow + 1.7 * np.clip((215 - YY) / 70, 0, 1)
    p.paint(water & land, v, ramp, 0.0, 1)
    p.img[water & ~np.roll(water, 1, 0) & land] = ramp[0]
    p.img[water & ~np.roll(water, 1, 1) & land] = ramp[1]

    # Roads: worn into the ground, darker where the land is dark, a shaded lower edge.
    m = road_d + 0.16 * noise2(H, W, 2, 5, 66) < 1
    v = 1.9 + 0.45 * np.clip(LIGHT - 3, -1.6, 1.4) + 0.4 * noise2(H, W, 2, 8, 67) - 0.25 * road_s
    under = ~m & (np.roll(m, 1, 0) | np.roll(m, -1, 1)) & (YY > 170)
    for n, name in enumerate(("meadow", "plain", "heath", "marsh")):
        p.img[under & (ZONE == n) & ~water] = p.r[name][1 if not p.snow else 2]
    p.paint(m & ~water, v, p.r["path"], 0.0, 2)


def draw_grass(p, v):
    """Grass in small clumps, in the title picture's way; wind streaks on the plains, heather on the heath."""
    n = noise2(H, W, 5, 15, 75) + 0.35 * noise2(H, W, 1.6, 4, 76)
    tone = cols("37304a 4b3d57 65526c") if not p.snow else p.r["heath"][2:5]
    p.paint((ZONE == 2) & (n > 0.22), (n - 0.22) * 4.5 + 0.3 * (LIGHT - 2.6), tone, 0.0, 3)
    r = np.random.default_rng(73)
    clump = noise2(H, W, 10, 34, 74)
    names = ("meadow", "plain", "heath", "marsh")
    for _ in range(1900):
        y, x = int(150 + 210 * r.random() ** 0.8), int(r.integers(2, W - 14))
        k, size = r.random(), int(r.integers(3, 10))
        if y > H - 2 or clump[y, x] < (-0.1 if ZONE[y, x] == 1 else 0.12) or k < 0.35:
            continue
        ramp = p.r[names[ZONE[y, x]]]
        q = int(np.clip(v[y, x], 0, 5))
        if q < 1 or ZONE[y, x] == 2:
            continue
        if ZONE[y, x] == 1:
            for i in range(size + int((y - 190) / 14)):
                if v[y, min(W - 1, x + i)] > 1.5 and x + i < W:
                    p.put(x + i, y - (i > size // 2), ramp[min(6, q + 1)])
            continue
        p.put(x, y, ramp[q - 1])
        p.put(x + 1, y, ramp[q - 1])
        p.put(x - 1, y - 1, ramp[min(6, q + 1)])
        if y > 230:
            p.put(x + 2, y - 1, ramp[min(6, q + 1)])
            p.put(x + 3, y, ramp[q - 1])


def draw_marks(p):
    """What people left on the land: ricks on the plains, dry stone walls on the downs."""
    straw = cols("2a2632 4a4344 6d614f 8f8058") if not p.snow else cols("181b30 2b3350 4a5b80 66779c")
    for x, y in ((438, 268), (470, 246), (478, 250), (452, 262), (424, 262)):
        for j in range(6):
            half = (1, 2, 3, 3, 3, 2)[j]
            for i in range(-half, half + 1):
                q = 2 - (i > 0) - (j == 5) + (i < -half // 2 and j < 4)
                p.put(x + i, y - 5 + j, straw[max(0, q)])
        p.rect(x - 1, y + 1, 7, 1, p.r["plain"][1])
    walls = (((560, 292), (600, 283)), ((600, 283), (640, 286)), ((604, 228), (636, 236)), ((8, 208), (52, 200)))
    for n, ((x0, y0), (x1, y1)) in enumerate(walls):
        for x in range(x0, min(W, x1)):
            y = int(round(y0 + (y1 - y0) * (x - x0) / (x1 - x0) + math.sin(x / 9 + n)))
            if keep[y, x] or (x * 5 + n) % 23 < 2:
                continue
            p.put(x, y - 2, STONE[3 + (x % 5 == 0)] if not p.snow else p.r["meadow"][6])
            p.put(x, y - 1, STONE[2 - (x % 3 == 0)])
            p.put(x, y, STONE[0])


def draw_rocks(p):
    """Grey rock breaking through beside the mountain road and on the heath."""
    tone = STONE if not p.snow else cols("12172c 20273f 36476e 53648b 66779c")
    for x, y, w, h in (
        (352, 170, 13, 8), (440, 178, 15, 9), (452, 181, 9, 6), (258, 178, 13, 8), (268, 180, 8, 5), (176, 174, 11, 7), (298, 172, 9, 6),
        (606, 296, 13, 8), (622, 302, 9, 5), (538, 308, 9, 5), (598, 340, 14, 8), (628, 246, 13, 8), (548, 226, 9, 5),
    ):
        if keep[y - h : y + 2, x - w // 2 - 1 : x + w // 2 + 2].any():
            continue
        r = np.random.default_rng(x)
        peak = x + int(r.integers(-2, 1))
        for i in range(-(w // 2), w // 2 + 1):
            top = h * max(0, 1 - abs(x + i - peak) / (w / 2 + 1.5)) ** 0.6 + r.uniform(-0.6, 0.6)
            for j in range(int(top)):
                if keep[min(H - 1, y - j), min(W - 1, x + i)]:
                    continue
                q = 2.6 - 1.7 * i / w - (j < 1) + (j > top - 1.6) * 0.9 - ((i + j) % 5 == 0) * 0.8
                p.put(x + i, y - j, tone[int(np.clip(q, 0, 4))])


# ---------------------------------------------------------------- trees and reeds


# Two old trees with outlines of their own: one low and spreading, one tall with a dropped bough.
SPREAD = [(-0.45, -0.5, 0.5, 0.42), (0.35, -0.62, 0.45, 0.36), (0.7, -0.35, 0.32, 0.25), (-0.76, -0.3, 0.26, 0.22), (0, -0.34, 0.6, 0.28)]
TALL = [(-0.12, -0.74, 0.46, 0.26), (0.42, -0.52, 0.46, 0.22), (-0.5, -0.42, 0.44, 0.2), (0.12, -0.26, 0.5, 0.18), (-0.74, -0.16, 0.26, 0.13)]
OWN = {(131, 219): SPREAD, (232, 288): TALL}


def crown(p, cx, by, w, h, c, seed, own=None):
    """A leafy crown of round lobes, lit from the upper left (from the title picture)."""
    r = np.random.default_rng(seed)
    n = len(c)
    lobes = [(0, -0.45, 0.72, 0.5)]
    count = 3 if w < 12 else 6
    for k in range(count):
        a = math.pi * (k + 0.5) / count + r.uniform(-0.2, 0.2)
        lobes.append((math.cos(a) * 0.58, -0.38 - math.sin(a) * 0.3, 0.42, r.uniform(0.27, 0.34)))
    lobes += [(-0.5, -0.2, 0.45, 0.2), (0.5, -0.2, 0.45, 0.2)]
    lobes = own or lobes
    clump = r.uniform(-1, 1, (64, 64))
    for y in range(max(0, int(by - h - 2)), min(H, int(by + 2))):
        for x in range(max(0, int(cx - w / 2 - 2)), min(W, int(cx + w / 2 + 3))):
            u, v = (x + 0.5 - cx) / (w / 2), (y + 0.5 - by) / h
            best = None
            for lx, ly, rx, ry in lobes:
                du, dv = (u - lx) / rx, (v - ly) / ry
                if w >= 12:
                    du += 0.1 * clump[(y // 2) % 64, (x // 2) % 64]
                if du * du + dv * dv < 1:
                    lit = -0.55 * du - 0.75 * dv - 0.45 * u - 0.5 * (v + 0.5)
                    best = lit if best is None or lit > best else best
            if best is None:
                continue
            q = (best + 0.85) / 1.9 * n
            if w >= 12:
                q += 0.6 * clump[(y + (x // 3) % 2) // 2 % 64, x // 3 % 64]
            p.img[y, x] = c[int(np.clip(q, 0, n - 1))]


def fir(p, cx, by, h, w, c):
    """A spruce in tiers, lit on its left."""
    h, cx = max(4, int(round(h))), int(cx)
    if by < 151:
        # The rear rows melt into soft masses: one tone a tree, taken from a broad patch.
        j = int(np.clip(by, 0, H - 1))
        mass = max(1.0, 2.5 + 1.6 * MASS[j, int(np.clip(cx, 0, W - 1))])
        for i in range(h):
            half = 0.4 + (w / 2 - 0.4) * i / h
            for x in range(int(round(cx - half)), int(round(cx + half)) + 1):
                p.put(x, int(by) - h + i, c[int(np.clip(mass - (i > h - 3), 0, len(c) - 1))])
        return
    step = 3 if h < 9 else 4
    for i in range(h):
        half = 0.3 + (w / 2 - 0.6) * i / h + (i % step) / step * (0.5 + w * 0.1)
        for x in range(int(round(cx - half)), int(round(cx + half)) + 1):
            u = (x - cx) / (half + 0.5)
            s = 1 + (u < -0.1) + (u < -0.55) - (i % step == 0 and i > 2) + (i < 2)
            if h < 11 and by < 178:  # far off: a plain cone, one lit side, so the woods stay calm
                s = 1 + (u < 0.1) + (i < 2) - (i > h - 4)
            p.put(x, int(by) - h + i, c[int(np.clip(s, 0, len(c) - 1))])


def draw_tree(p, kind, x, y, w, h, seed):
    j, i = int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))
    tone = PATCH[j, i] * (0.8 if y < 172 else 1) + 0.22 * (LIGHT[j, i] - 3)
    if kind == "fir":
        c = p.r["fir"]
        if y < 151:
            fir(p, x, y, h, w, c[:-1])
            return
        c = (c[1:] if p.snow else c[:-1]) if y > 178 else c[2:] if tone > 0.3 else c[1:-1] if tone > -0.25 else c[:-1]
        fir(p, x, y, h, w, c)
        return
    c = p.r["leaf"]
    if kind == "old":
        p.rect(x - 2, y - 7, 4, 7, WOOD[1])
        p.rect(x - 2, y - 7, 1, 7, WOOD[3])
        p.rect(x - 3, y - 1, 6, 1, WOOD[1])
        p.put(x - 4, y - 1, WOOD[2])
        crown(p, x, y - 4, w, h - 4, c[1:] if tone > 0.2 else c, seed, OWN.get((x, y)))
        return
    trunk = 1 if h < 8 else 2
    p.rect(int(x), int(y) - trunk, 1 if w < 9 else 2, trunk, WOOD[1])
    c = c[1:] if tone > 0.15 else c[:-1] if tone > -0.35 else c[:-2]
    crown(p, x, y - trunk, w, h - trunk, c, seed)


def draw_hedges(p):
    """Low hedges round the tidy fields."""
    lines = [((4, 291), (76, 288)), ((4, 311), (80, 305)), ((48, 308), (55, 326)), ((4, 334), (56, 328)), ((40, 292), (46, 306)), ((3, 254), (30, 253))]
    c = p.r["leaf"]
    for n, ((x0, y0), (x1, y1)) in enumerate(lines):
        r = np.random.default_rng(200 + n)
        far = int(max(abs(x1 - x0), abs(y1 - y0)))
        for i in range(far + 1):
            x, y = x0 + (x1 - x0) * i / far, y0 + (y1 - y0) * i / far
            if road_d[int(y), int(x)] < 1.3 or river_d[int(y), int(x)] < 1.4 or i % 27 == 26:
                continue
            up = 3 + (int(r.integers(9)) + i // 4) % 2 * (i % 4 != 0)
            for j in range(up):
                p.put(x, y - j, c[min(5, 1 + j + (i // 3 % 3 > 0) * (j > 0))])


def draw_reeds(p):
    """Reed beds in clumps along the marsh pools."""
    shore = ~POOL & (np.roll(POOL, 3, 0) | np.roll(POOL, -2, 0) | np.roll(POOL, 2, 1) | np.roll(POOL, -2, 1))
    grow = noise2(H, W, 5, 12, 68)
    r, c = np.random.default_rng(69), p.r["reed"]
    ys, xs = np.nonzero(shore & (grow > 0.18) & (road_d > 2.2) & (YY > 200))
    for y, x in zip(ys, xs):
        if r.random() > 0.3 or keep[y, x]:
            continue
        h = int(r.integers(2, 6))
        for j in range(h):
            if not (road_d[max(0, y - j), x] < 1):
                p.put(x, y - j, c[1 if j < h - 2 else 2])
        if h > 4:
            p.put(x, y - h, c[3])


# ---------------------------------------------------------------- houses


def roof_row(p, x0, x1, y, t, ramp, seed, base=2.6):
    """One row of a roof: lit from the left, courses or straw by clusters."""
    n = x1 - x0
    for x in range(x0, x1):
        u = (x + 0.5 - x0) / n
        q = base + 1.0 * (0.5 - u) + 0.8 * (1 - t)
        q += 0.7 * (((x * 7 + seed) // 11 + y // 3) % 3 == 0) - 0.5 * ((x + y // 3 * 2 + seed) % 6 == 0)
        p.put(x, y, ramp[int(np.clip(q, 1, len(ramp) - 1))])
        if 0 <= x < W:
            p.part[y, x] = 2


def draw_house(p, i):
    (x, y), k = ROAD[i], KIND[i]
    w, wall, high = k["w"], k["wall"], k["roof"]
    x0 = x - w // 2
    ramp = p.r[k["top"]]
    face = {"lime": LIME, "stone": STONE, "wood": WOOD}[k["side"]]
    ground = p.r["meadow"]
    # It sits in the ground: worn earth in front, shade to the east.
    for j, a, b in ((0, -2, 4), (1, 0, 3), (-1, -1, 6), (-2, 0, 5)):
        p.rect(x0 + a, y + j, w + b, 1, ground[1])
    p.rect(x - 3, y, 7, 1, p.r["path"][1])
    if k.get("lean"):
        s = k["lean"]
        a = x0 - 6 if s < 0 else x0 + w
        for j in range(5):
            for q in range(6):
                p.put(a + q, y - 1 - j, face[int(np.clip((2 if s < 0 else 1) - (q % 3 == 2) * (face is WOOD), 0, 3))])
                p.part[y - 1 - j, a + q] = 1
        for j in range(4):
            near_wall = j * 2
            lo, hi = (a + 6 - 1 - near_wall, a + 6) if s < 0 else (a, a + 1 + near_wall)
            roof_row(p, min(lo, hi) - (s < 0), max(lo, hi) + (s > 0), y - 9 + j, j / 4, ramp, i, 2.2)
    # Front wall.
    for j in range(wall):
        for q in range(w):
            v = 2.9 - 1.1 * q / w
            if j == wall - 1:
                v = 1.0
            elif k["side"] == "stone":
                v -= 0.8 * ((q + (j // 2) * 3) % 5 == 0 or j % 3 == 2) - 0.2
            elif k["side"] == "wood":
                v -= 0.9 * (q % 4 == 0)
            if q == 0:
                v += 0.5
            if j == 0:
                v = 0.6
            p.put(x0 + q, y - wall + j, face[int(np.clip(v, 0, 4))])
            p.part[y - wall + j, x0 + q] = 1
    # Roof: overhangs the wall, ridge shorter than the eaves.
    top = y - wall - high + 1
    for j in range(high):
        t = j / (high - 1)
        out = 2 if k["top"] == "thatch" else 1
        inset = (1 - t) ** (1.7 if k["top"] == "thatch" else 1.0) * 4.2
        a, b = int(round(x0 - out + inset)), int(round(x0 + w + out - inset))
        roof_row(p, a, b, top + j, t, ramp, i * 5)
        p.put(a, top + j, ramp[-2 if j else 2])
        p.put(b - 1, top + j, ramp[1])
        if j == 0:
            p.rect(a, top, b - a, 1, ramp[-2])
        if j == high - 1:
            p.rect(a + 1, top + j, b - a - 2, 1, ramp[1])
    # Chimney.
    cx = x0 + (w - 6 if k["stack"] > 0 else 3)
    for j in range(6):
        for q in range(4):
            p.put(cx + q, top - 3 + j, STONE[max(1, 3 - q)] if (q + j // 2) % 3 or j % 2 else STONE[1])
            p.part[top - 3 + j, cx + q] = 2
    p.rect(cx, top - 4, 4, 1, STONE[4] if not p.snow else p.r["thatch"][5])
    p.rect(cx + 1, top - 5, 2, 1, STONE[2])
    # Door and windows, all dark.
    dx, dh, dw = door_at(i)
    p.rect(dx - 1, y - dh - 1, dw + 2, dh + 1, WOOD[0])
    p.rect(dx, y - dh, dw, dh, WOOD[2])
    p.rect(dx, y - dh, 1, dh, WOOD[3])
    p.rect(dx - 1, y, dw + 2, 1, STONE[3])
    for a, b, c, d in panes(i):
        p.rect(a - 1, b - 1, c + 2, d + 2, WOOD[0] if face is not WOOD else WOOD[1])
        p.rect(a, b, c, d, DARK)
        p.put(a, b, PANE)
    if k.get("feet"):
        for q in range(1, w, 5):
            p.rect(x0 + q, y, 2, 2, WOOD[1])
    # The lamp's post, by the road.
    lx, ly = lamp_at(i)
    p.rect(lx, ly + 2, 1, y - ly - 1, WOOD[3])
    p.rect(lx + 1, ly + 2, 1, y - ly - 1, WOOD[0])
    p.rect(lx - 1, ly - 1, 3, 3, WOOD[0])
    p.put(lx, ly, PANE)
    p.rect(lx - 1, ly - 2, 3, 1, STONE[3] if not p.snow else p.r["meadow"][6])
    p.put(lx, ly - 3, STONE[2])


def door_at(i):
    k = KIND[i]
    return ROAD[i][0] - 1, 5 if k["wall"] > 6 else 4, 3


def panes(i):
    """Window panes of house i: x, y, w, h."""
    (x, y), k = ROAD[i], KIND[i]
    x0, w = x - k["w"] // 2, k["w"]
    top = y - k["wall"] + 2
    return [(x0 + 3, top, 3, 2), (x0 + w - 6, top, 3, 2)]


def draw_bridge(p):
    """The stone bridge, where the last road crosses the river to the valley."""
    x0, x1, y = 86, 113, 253
    snow = p.r["meadow"]
    cap = STONE[4] if not p.snow else snow[6]
    for x in range(x0, x1 + 1):
        t = (x - x0) / (x1 - x0)
        up = int(round(3 * math.sin(math.pi * t)))
        # Two arches with a pier between them.
        u = abs(t - 0.5) * 2
        arch = 5 * math.sqrt(max(0, 1 - ((u - 0.46) / 0.32) ** 2))
        for yy in range(y - up + 2, y + 7):
            stone = STONE[2 - ((x + yy // 2 * 2) % 5 == 0) - (yy > y + 4)]
            if yy > y + 6 - arch:
                stone = p.r["water"][0]
            p.put(x, yy, stone)
        p.put(x, y - up - 3, cap)
        p.put(x, y - up - 2, STONE[1])
        for q in range(3):
            p.put(x, y - up - 1 + q, p.r["path"][2 - (q == 2)])
        p.put(x, y - up + 2, cap)
        p.put(x, y - up + 3, STONE[3])
    for x in (x0 - 1, x1):
        p.rect(x, y - 4, 2, 3, STONE[3])
        p.rect(x, y + 1, 2, 6, STONE[3])
        p.rect(x, y - 5, 2, 1, cap)
        p.rect(x, y, 2, 1, cap)


def paint_land(snow):
    p = Land(snow)
    draw_sky(p)
    draw_mountains(p)
    draw_ground(p)
    things = [(t[2], lambda t=t: draw_tree(p, *t)) for t in TREES]
    things += [(ROAD[i][1], lambda i=i: draw_house(p, i)) for i in range(12)]
    things += [(0, lambda: draw_rocks(p)), (1, lambda: draw_marks(p)), (272, lambda: draw_bridge(p)), (289, lambda: draw_hedges(p)), (290, lambda: draw_reeds(p))]
    for _, go in sorted(things, key=lambda q: q[0]):
        go()
    return p


# ---------------------------------------------------------------- lights


def paint_lights(p, houses=range(12), ground=None):
    """Twelve cells: the light each lamp lays over the picture, as clear steps of warm colour."""
    sheet = np.zeros((CELL, CELL * len(houses), 4), np.uint8)
    wob = noise2(H, W, 3, 7, 81)
    for n, i in enumerate(houses):
        x, y = ROAD[i]
        full = np.zeros((H + 2 * CELL, W + 2 * CELL, 4), np.uint8)
        lit = full[CELL : CELL + H, CELL : CELL + W]
        lx, ly = lamp_at(i)
        z = 0.72 + (y - 160) / 480
        part = np.zeros((H, W), np.uint8)
        w = KIND[i]["w"] // 2 + 9
        part[y - 24 : y + 1, max(0, x - w) : x + w] = p.part[y - 24 : y + 1, max(0, x - w) : x + w]
        # The pool, on the ground between the post and the door.
        mid = lx + (x - lx) * 0.3
        d = np.hypot((XX - mid) / (30 * z), (YY - y - 1) / (12.5 * z)) + 0.07 * wob
        air = np.hypot(XX - lx, (YY - ly) * 1.05)
        for size, colour, alpha in ((1.0, "cc6c34", 60), (0.7, "e6843a", 96), (0.4, "fba64c", 136)):
            lit[(d < size) & (part == 0)] = (*rgb(colour), alpha)
        lit[(part == 0) & (air < 8.5 * z) & (d >= 0.7)] = (*rgb("d98440"), 78)
        if ground is not None:  # in the city the pool keeps to the paved square
            lit[~ground] = 0
        wall = part == 1
        lit[wall] = (*rgb("e8974a"), 96)
        lit[wall & (np.abs(XX - lx) < 13)] = (*rgb("f7b25c"), 138)
        roof = part == 2
        edge = air + (YY // 2 % 2) * 1.5
        lit[roof & (edge < 20 * z)] = (*rgb("cc6c34"), 38)
        lit[roof & (edge < 13 * z)] = (*rgb("d98440"), 74)
        for a, b, c, h in panes(i):
            lit[b : b + h, a : a + c] = (*FLAME[2], 255)
            lit[b, a : a + c] = (*FLAME[3], 255)
        dx, dh, dw = door_at(i)
        lit[y - dh : y, dx : dx + dw] = (*FLAME[0], 255)
        lit[y - dh, dx : dx + dw] = (*FLAME[1], 255)
        # The lantern: a bright heart in a warm frame.
        halo = air < 4.6
        lit[halo] = (*rgb("f3a048"), 150)
        lit[ly - 1 : ly + 2, lx - 1 : lx + 2] = (*FLAME[3], 255)
        lit[ly, lx] = (*FLAME[4], 255)
        lit[ly - 2, lx - 1 : lx + 2] = (*FLAME[1], 255)
        lit[ly + 2, lx - 1 : lx + 2] = (*FLAME[1], 255)
        cy, cx = ly + CELL - CELL // 2, lx + CELL - CELL // 2
        sheet[:, n * CELL : (n + 1) * CELL] = full[cy : cy + CELL, cx : cx + CELL]
    return sheet


# ---------------------------------------------------------------- the city


CITY_SLATE = cols("141b32 1f2a45 2e3f59 42556b 5b6d7e 7d8a96")
CITY_TILE = cols("1e1729 33233a 4c3444 684a51 856460 a08072")
CITY_STRAW = cols("1c1728 2e2637 453a45 60504f 7d6a5b 978367")


CITY_WALL = cols("20223a 33344e 4a4962 625e72 7d7682")
CITY_LIME = cols("29273e 454156 635d6e 827a82 a0968f")
CLEAR = (255, 0, 255)
WINDOWS = []  # every window of the city, so that more of them can be lit for the last shot
EMBER = cols("9a5a34 d08a44 e8ab58")


def town_house(p, x, y, w, wall, high, roof, face, seed, front=False, stacks=1, lit=0):
    """One old house of the city: x is its left wall, y its foot."""
    r = np.random.default_rng(seed)
    p.rect(x - 1, y, w + 2, 1, CITY_WALL[0])
    for j in range(wall):
        for q in range(w):
            v = 2.9 - 1.3 * q / w - (j == 0) * 1.6 - (j == wall - 1) * 0.8
            v -= 0.7 * ((q * 3 + j // 2 * 5 + seed) % 11 == 0)
            p.put(x + q, y - wall + j, face[int(np.clip(v, 0, 4))])
    # Stacks stand behind the ridge, so they are drawn before the roof.
    top = y - wall - high
    for n in range(stacks):
        a = x + 1 + int((w - 4) * (n + 0.5) / stacks + r.integers(-1, 2))
        tall = int(r.integers(2, 5)) if stacks < 5 else 3 + (n * 2) % 3
        p.rect(a, top - tall, 3, tall + 3, CITY_WALL[2])
        p.rect(a, top - tall, 1, tall + 3, CITY_WALL[4])
        p.rect(a + 2, top - tall, 1, tall + 3, CITY_WALL[1])
        p.rect(a, top - tall - 1, 3, 1, CITY_WALL[3])
        p.put(a + 1, top - tall - 1, CITY_WALL[0])
        p.put(a + 2, top - tall - 1, CITY_WALL[2])
    if front:  # gable to the street
        mid = (w - 1) / 2
        for j in range(high + 2):
            half = (w / 2 + 1) * (j + 1) / (high + 2)
            for q in range(-1, w + 1):
                d = abs(q - mid)
                if d <= half:
                    c = face[2 if q < mid else 1]
                    if d > half - 2:
                        c = roof[4 if q < mid else 1]
                    p.put(x + q, top + j - 1, c)
        p.rect(int(x + mid), top + high - 3, 2, 2, DARK)
    else:
        for j in range(high):
            inset = int((high - 1 - j) * 0.45)
            for q in range(-1 + inset, w + 1 - inset):
                v = 3.4 - 1.5 * q / w + 0.6 * (j == 0) - 1.4 * (j == high - 1)
                v += 0.8 * (((q + seed) // 3 + j // 2 * 2) % 5 == 0) - 0.6 * (j % 3 == 2)
                p.put(x + q, top + j, roof[int(np.clip(v, 0, 5))])
            p.put(x - 1 + inset, top + j, roof[4])
    # Windows and a door; most stand dark.
    count = max(1, (w - 2) // 5)
    gap = (w - count * 2) / (count + 1)
    glow = lit
    for n in range(count):
        a = int(round(x + gap * (n + 1) + 2 * n))
        WINDOWS.append((a, y - wall + 2, 2, 3 if wall > 6 else 2))
        on = glow > 0 and (n == seed % count or glow > 1)
        p.rect(a, y - wall + 2, 2, 3 if wall > 6 else 2, EMBER[1] if on else DARK)
        if on:
            p.put(a, y - wall + 2, EMBER[2])
        elif wall > 6:
            p.put(a, y - wall + 2, PANE)
    if wall > 8:
        a = x + 2 + seed % max(1, w - 6)
        p.rect(a, y - 4, 2, 4, WOOD[1])
        p.put(a, y - 4, WOOD[2])


def paint_city():
    """Highsill, grown up its hill around the first house. An old household town: stacks, bakehouses, washing."""
    WINDOWS.clear()
    p = Land()
    p.img[:] = CLEAR
    # The hill under the town: old stone, steps and dark lanes.
    top = np.interp(np.arange(W), [538, 541, 548, 560, 574, 590, 604, 622, 639], [200, 188, 183, 172, 160, 150, 147, 150, 158])
    low = np.interp(np.arange(W), [538, 541, 549, 565, 569, 577, 590, 610, 639], [204, 210, 216, 219, 229, 236, 240, 243, 245])
    body = (XX >= 539) & (YY >= top[None, :]) & (YY <= low[None, :])
    n = noise2(H, W, 3, 9, 91)
    p.paint(body, 1.2 + 0.8 * n - 0.6 * ((XX + YY // 3 * 3) % 6 == 0), CITY_WALL, 0.0, 2)
    # The paved square before the first house stays open.
    court = (((XX - 583) / 27) ** 2 + ((YY - 203) / 10.5) ** 2 < 1) & body
    rim = court & ~(np.roll(court, 1, 0) & np.roll(court, -1, 0) & np.roll(court, 1, 1) & np.roll(court, -1, 1))
    tone = cols("383a50 4a4b60 5a596b 6a6675")
    p.paint(court, 1.7 + 0.9 * noise2(H, W, 1.6, 5, 92) - 0.02 * (XX - 583), tone, 0.0, 1)
    p.img[court & (YY % 3 == 0) & ((XX + YY // 3 * 3) % 7 > 0)] = tone[1]
    p.img[rim] = tone[3]
    laid = p.img.copy()

    S, T, Y, L, C = CITY_SLATE, CITY_TILE, CITY_STRAW, CITY_LIME, CITY_WALL
    # Left wall, foot, width, wall, roof, roof kind, wall kind, gable to the street, stacks, lit windows.
    town = [
        (578, 161, 10, 6, 5, S, L, 0, 1, 0), (626, 160, 11, 6, 5, T, C, 0, 1, 0),
        (590, 157, 33, 8, 8, T, L, 0, 5, 1),  # the great kitchen on top, five stacks and no tower
        (564, 170, 12, 6, 5, T, L, 0, 2, 0), (577, 171, 10, 7, 6, Y, C, 1, 1, 1), (588, 169, 13, 6, 5, S, L, 0, 2, 0),
        (602, 171, 10, 7, 6, T, L, 1, 1, 0), (613, 169, 14, 6, 5, Y, L, 0, 2, 0), (628, 171, 12, 7, 6, S, C, 1, 1, 1),
        (552, 181, 11, 6, 6, S, C, 0, 1, 1), (564, 182, 9, 7, 6, Y, L, 1, 1, 0), (574, 180, 13, 6, 5, S, L, 0, 1, 0),
        (588, 181, 11, 6, 5, T, C, 0, 2, 0), (602, 182, 13, 7, 6, S, L, 0, 2, 1), (616, 183, 10, 8, 6, T, L, 1, 1, 0),
        (627, 181, 13, 6, 6, T, C, 0, 2, 0),
        (544, 193, 12, 7, 6, T, L, 0, 1, 0), (557, 193, 9, 6, 6, S, C, 1, 1, 0), (566, 190, 10, 6, 4, Y, L, 0, 1, 0),
        (598, 193, 8, 6, 5, T, C, 0, 1, 0), (546, 206, 11, 6, 5, S, L, 0, 1, 0),
        (606, 195, 11, 8, 6, Y, C, 1, 1, 0), (618, 196, 14, 7, 6, S, L, 0, 2, 0), (633, 195, 8, 7, 6, T, L, 1, 0, 1),
        (611, 209, 14, 7, 7, T, L, 0, 2, 1), (626, 210, 14, 8, 6, S, C, 1, 1, 0),
        (596, 224, 13, 7, 6, S, L, 0, 1, 0), (610, 225, 11, 8, 7, Y, L, 1, 1, 1), (622, 224, 18, 7, 6, T, C, 0, 3, 0),
        (567, 228, 13, 6, 6, T, C, 0, 1, 1), (581, 230, 12, 7, 6, Y, L, 1, 1, 0),
        (592, 238, 15, 7, 6, T, L, 0, 2, 0), (609, 240, 11, 7, 6, S, C, 1, 1, 0), (621, 239, 16, 7, 6, Y, L, 0, 2, 1),
    ]
    for n, (x, y, w, wall, high, roof, face, front, stacks, lit) in enumerate(town):
        town_house(p, x, y, w, wall, high, roof, face, 400 + n * 7, front, stacks, lit)

    # Two bakehouse ovens, a washing line, and stairs between the rows.
    for x, y in ((602, 212), (559, 201)):
        for j in range(5):
            half = (1, 2, 3, 3, 3)[j]
            for i in range(-half, half + 1):
                p.put(x + i, y - 5 + j, CITY_LIME[3 - (i > 0) - (i > 1)])
        p.rect(x - 1, y - 2, 2, 2, DARK)
    for x0, x1, y in ((604, 612, 199), (584, 592, 217)):
        for x in range(x0, x1):
            p.put(x, y + (1 if x0 + 2 < x < x1 - 2 else 0), WOOD[3])
        for i, c in enumerate(cols("6a6f8c 7a5560 8d8890")):
            p.rect(x0 + 1 + i * 2 + (i > 1), y + 1 + (i == 1), 2, 2 + (i == 1), c)
    for x, y, n in ((594, 214, 7), (625, 200, 4)):
        for j in range(n):
            p.rect(x, y + j * 2, 4, 1, CITY_WALL[4 if j % 2 else 3])
            p.rect(x, y + j * 2 + 1, 4, 1, CITY_WALL[1])

    # The one lane from the gate up to the square.
    lane = (road_d < 1.05) & (XX > 553) & (XX < 588) & (YY > 199) & (YY < 218)
    stone = GREEN["path"]
    p.img[lane & ((XX + YY) % 7 > 0)] = stone[2]
    p.img[lane & ((XX + YY) % 7 == 0)] = stone[1]
    draw_town_wall(p, low)
    square = (court & (p.img == laid).all(2)) | (lane & ((p.img == stone[2]) | (p.img == stone[1])).all(2))
    # The first house itself is left open: the city lies around it.
    x, y = ROAD[0]
    gap = np.zeros((H, W), bool)
    gap[y - 21 : y + 1, x - 16 : x + 12] = True
    house = paint_first_house()
    out = np.zeros((H, W, 4), np.uint8)
    out[:, :, :3] = p.img
    out[:, :, 3] = np.where((p.img == CLEAR).all(2), 0, 255)
    out[gap & house] = 0
    # For the last shot more windows are lit; every other pixel stays the same.
    more = out.copy()
    whole = [q for q in WINDOWS if window_state(p, q) == "dark"]
    lit = sum(window_state(p, q) == "lit" for q in WINDOWS)
    np.random.default_rng(3).shuffle(whole)
    for n, (a, b, c, h) in enumerate(whole[: 31 - lit]):
        more[b : b + h, a : a + c, :3] = EMBER[1 if n % 4 else 0]
        more[b, a, :3] = EMBER[2 if n % 4 else 1]
    return out, more, square


def window_state(p, q):
    """Whether a window is whole and dark, whole and lit, or partly behind something."""
    a, b, c, h = q
    if a + c > W:
        return "hidden"
    px = {tuple(int(v) for v in k) for k in p.img[b : b + h, a : a + c].reshape(-1, 3)}
    if DARK in px and px <= {DARK, PANE}:
        return "dark"
    return "lit" if EMBER[1] in px and px <= set(EMBER) else "hidden"


def draw_town_wall(p, low):
    """A low wall all round the foot of the town, and the small open gate where the roads arrive."""
    # Round the west side, from behind the upper houses down to the gate.
    west = spline([(551, 180), (543, 184), (539, 192), (538, 201), (541, 209), (549, 215)], 24)
    for x, y in sorted(((int(round(a)), int(round(b))) for a, b in west), key=lambda q: q[1]):
        for j in range(5):
            c = CITY_WALL[4 if j == 0 else 2 - ((x + (y + j) // 2 * 2) % 4 == 0) - (j == 4)]
            p.rect(x, y - 4 + j, 2, 1, c)
    for x in range(564, W):
        y = int(round(low[x]))
        for j in range(5):
            c = CITY_WALL[3 if j == 0 else 2 - ((x + j // 2 * 2) % 5 == 0) - (j == 4)]
            p.put(x, y - 3 + j, c)
    # The gateway: a stone lintel, the lane through it, and two leaves standing open.
    gx, gy = GATE
    path = GREEN["path"]
    # Two square towers with battlements, as in the great gate.
    for x0 in (gx - 10, gx + 4):
        for j in range(10):
            for q in range(7):
                v = 3.4 - 0.36 * q - 0.8 * ((q + j // 2 * 3) % 5 == 0) - (j == 9)
                p.put(x0 + q, gy + 1 - 9 + j, CITY_LIME[int(np.clip(v, 0, 4))])
        for q in range(-1, 8):  # the platform, its shade, three merlons
            p.put(x0 + q, gy - 9, CITY_LIME[4 if q < 3 else 3])
            p.put(x0 + q, gy - 8, CITY_LIME[0])
            if q % 3 != 1:
                p.put(x0 + q, gy - 10, CITY_LIME[3 if q < 5 else 2])
                p.put(x0 + q, gy - 11, CITY_LIME[4 if q < 5 else 3])
        p.rect(x0 + 3, gy - 5, 1, 3, DARK)
        p.rect(x0 - 1, gy + 2, 8, 1, GREEN["meadow"][0])
    p.rect(gx - 3, gy - 9, 7, 1, CITY_LIME[3])
    p.rect(gx - 3, gy - 8, 7, 1, CITY_LIME[1])
    for x in (gx - 2, gx + 1):
        p.rect(x, gy - 10, 2, 1, CITY_LIME[3])
    p.rect(gx - 3, gy - 7, 7, 2, CITY_WALL[0])
    p.rect(gx - 3, gy - 5, 7, 9, path[2])
    p.rect(gx - 3, gy - 5, 7, 1, path[1])
    for x, y in ((gx - 1, gy - 2), (gx + 2, gy), (gx, gy + 2)):
        p.put(x, y, path[1])
    for k in range(4):
        for side, tone in ((-1, WOOD[4]), (1, WOOD[3])):
            x = gx + side * (3 + k)
            p.rect(x, gy - 6 + k, 1, 8, tone if k % 2 == 0 else WOOD[2 if side > 0 else 3])
            p.put(x, gy - 4 + k, WOOD[1])
            p.put(x, gy + k, WOOD[1])


def paint_first_house():
    """The pixels of house 1 and its lamp, so that the overlay can leave them alone."""
    a, b = Land(), Land()
    b.img[:] = 255
    draw_house(a, 0)
    draw_house(b, 0)
    x, y = ROAD[0]
    lx, ly = lamp_at(0)
    post = (np.abs(XX - lx) < 2) & (YY >= ly - 3) & (YY <= y)
    return (a.img == b.img).all(2) & (YY <= y) & ((a.part > 0) | post)


# ---------------------------------------------------------------- out


def main():
    if "--force" not in sys.argv and any((OUT / n).exists() for n in NAMES):
        sys.exit("art-source/film/pictures/land*.png exist and may hold hand work: use --force to paint them again")
    OUT.mkdir(parents=True, exist_ok=True)
    green = paint_land(False)
    Image.fromarray(green.img).save(OUT / "land.png")
    Image.fromarray(paint_land(True).img).save(OUT / "land-snow.png")
    city, city_lit, square = paint_city()
    Image.fromarray(city, "RGBA").save(OUT / "land-city.png")
    Image.fromarray(city_lit, "RGBA").save(OUT / "land-city-lit.png")
    Image.fromarray(paint_lights(green, [0], square), "RGBA").save(OUT / "land-light-city.png")
    Image.fromarray(paint_lights(green), "RGBA").save(OUT / "land-lights.png")
    data = {
        "size": [W, H],
        "cell": CELL,
        "city_light": {"file": "land-light-city.png", "house": 1, "note": "use in place of cell 1 whenever a city overlay is on"},
        "gate": list(GATE),
        "houses": [
            {"house": i + 1, "x": x, "y": y, "lamp": list(lamp_at(i)), "cell": [i * CELL, 0]}
            for i, (x, y) in enumerate(ROAD)
        ],
        "roads": [
            {"from": a + 1, "to": b + 1, "points": [[round(float(x)), round(float(y))] for x, y in [*pts[::12], pts[-1]]]}
            for (a, b), pts in zip(WAYS, ROADS)
        ],
    }
    (OUT / "land.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()

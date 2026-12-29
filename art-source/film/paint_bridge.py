"""Paint the river and stone bridge of the story film (note 151): shots goodbye, bridge-down, bridge-back.

One view in three lights: dawn (winter, before sunrise), frost (the next morning) and spring.
The bridge is one set of stones. Every stone is a label first, then a step on a ramp, so the
bridge has the same shape in every light. It is cut into pieces in building order; each piece
also carries its depth (the top or side that shows until a later piece covers it).

Writes art-source/film/pictures/bridge-*.png and bridge.json. Refuses to overwrite them without --force.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
from title_common import clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
XS = np.arange(W)


def cols(text):
    return np.array([rgb(c) for c in text.split()], np.uint8)


# ---------------------------------------------------------------- colours, dark to light

LIGHTS = {
    "dawn": {
        "sky": cols("0f1538 151c47 1d2556 2a3064 3d3a70 5a477b 84587f b87386 e29a8c"),
        "cloud": cols("1a2150 2e3163 55426f 8a5a7a"),
        "star": cols("5d679c 9aa3cb dfe3f2"),
        "far": cols("1b2449 253058 33406a 465078 5e5c86 86688c"),
        "hill": cols("141e3c 1a2747 223354 2e4165 3b4f75"),
        "land": cols("16203f 1e2b4d 293a60 364a72 465b84 5a6f97 7485a9"),
        "slope": cols("0e1630 141e3c 1d2a4b 28385c 35476e 455a82 5a6f97"),
        "path": cols("1a213f 252d4d 31395a 3e4768 4e5878"),
        "water": cols("0a1230 101b3e 18264f 223463 33457a 4f5a90 7f6f98"),
        "stone": cols("0c1024 1a1f3a 292f4d 3a4160 4d5474 646b8b 8087a5"),
        "cap": cols("2c3c62 3f527a 566b93 7082a8 8c9bbd"),
        "wood": cols("0a0c20 161830 252641 383853 5a6f97"),
        "leaf": cols("0c1530 152141 20304f 2f4266 41567c 566b93"),
        "reed": cols("111a36 232b49 3c4362 5a6f97"),
    },
    "frost": {
        "sky": cols("7f9cc2 93adcd a8bed7 bdcddf d0d9e3 e1e2e3 efe6dd f7ead6 fdf0d8"),
        "cloud": cols("a3b7d1 c0cddd dcdfe4 f4e9dc"),
        "star": None,
        "far": cols("8096b8 91a6c4 a3b5cf b8c6d9 cfd7e2 e9e4e0"),
        "hill": cols("6880a4 7d94b4 95a9c3 aebed1 c9d4df"),
        "land": cols("6f87ad 8a9fc0 a5b7d0 bfcdde d6e0ea e9eef2 faf8f2"),
        "slope": cols("4c6288 6379a0 7d93b6 98abc7 b4c4d8 d0dbe6 e9eef2"),
        "path": cols("7686a6 8c9bb7 a3b0c7 bac5d5 d2dae3"),
        "water": cols("23405f 305373 416a89 5c86a1 82a6ba b0c9d4 e0e8e6"),
        "stone": cols("2b3049 464c64 636980 83889a a3a7b2 c2c4c8 e0dfda"),
        "cap": cols("9fb2cf bccadd d6e0ea ecf0f3 fcfaf4"),
        "wood": cols("2a2a40 45435a 646077 8a8798 dfe7ee"),
        "leaf": cols("52688c 6e84a6 8c9fbd acbbd0 cad5e1 e6ebef"),
        "reed": cols("6b6a78 948c8a bdb09c e4e2d8"),
    },
    "spring": {
        "sky": cols("4f93cb 65a4d5 7db5dd 97c5e4 b1d4e9 c9e1ea dfebe6 eff0df faf3d8"),
        "cloud": cols("9ec4e0 c4dcea e6eff0 fdfaf0"),
        "star": None,
        "far": cols("6d8fb4 7c9ebf 8eafca a3c0d3 bdd2da dbe4e0"),
        "hill": cols("3f7f6c 4f9068 66a165 82b368 a3c474"),
        "land": cols("0f5138 1f6a38 3a833b 5f9b41 86b04b adc45f d0d782"),
        "slope": cols("0c3f36 145238 226a38 3f833b 659b41 8db04c b5c764"),
        "path": cols("7a5638 98714a b58e5e cfab77 e4c894"),
        "water": cols("1b4a68 265f80 357a99 5196ad 7bb4c0 aed3d2 e8f3e4"),
        "stone": cols("2d2836 4b4552 6c6569 8f8781 b0a795 cdc4aa e8e0c4"),
        "cap": cols("2f5a34 4b7a38 6f9641 98b050 c0c96c"),
        "wood": cols("26131f 42222a 653a33 8b5b43 b58a5c"),
        "leaf": cols("0c4338 175b38 2f7638 55913e 82ad48 b3c95f"),
        "reed": cols("1c4b3a 3a6f3c 7a9446 c0b765"),
    },
}
BLOOM = cols("b4587c d6809c efaabd fbd0d8 fff0ee")
CHALK = {"frost": rgb("fffdf4"), "spring": rgb("fffbe8")}

# ---------------------------------------------------------------- layout

CX, ENDS = 338, 250  # middle of the bridge, and how far its parapets run to each side
HALF, SPRING, RISE = 74, 308, 63  # each arch: half its width, the height it springs from, its rise
ARCHES = (CX - 92, CX + 92)
FOOT = 303  # stones below this line are the footings, which stay in the river
WATERLINE = 316
DEEP = 30  # how far the back of the bridge stands above its front in the picture


def deck(x):
    """The middle line of the old deck: feet at deck(x) - 4 to deck(x) + 20."""
    u = (np.asarray(x, float) - CX) / ENDS
    return 206 - 16 * np.clip(1 - u * u, 0, 1)


DECK = deck(XS)
# Each course steps up the hump in its own place, or the steps would line up as a seam.
STAGGER = np.array([0, 9, -7, 4, -11, 7, -3, 12, -8, 2])[(YY - DECK[None, :] + 40).astype(int) // 6 % 10]
OFF = YY - np.round(deck(XX + STAGGER)).astype(int)


def trace(points, rough, seed):
    ys, xs = zip(*points)
    k = np.hanning(9)
    line = np.convolve(np.pad(np.interp(np.arange(H), ys, xs), 4, "edge"), k / k.sum(), "valid")
    return line + rough * noise1(H, 11, seed) + rough * 0.6 * noise1(H, 4, seed + 1)


# Water's edge and the crest of the bank, west and east, by picture row.
WET_W = trace([(136, 404), (150, 372), (164, 312), (180, 268), (206, 236), (240, 216), (286, 196), (314, 171), (332, 178), (360, 192)], 1.6, 1)
WET_E = trace([(136, 412), (150, 398), (164, 408), (180, 428), (206, 446), (240, 458), (286, 480), (314, 505), (332, 516), (360, 534)], 1.6, 3)
TOP_W = trace([(136, 402), (148, 362), (160, 300), (174, 248), (190, 212), (212, 160), (242, 130), (290, 146), (330, 160), (360, 172)], 1.4, 5)
TOP_E = trace([(136, 414), (148, 408), (160, 422), (174, 444), (190, 468), (212, 514), (242, 546), (290, 560), (330, 574), (360, 586)], 1.4, 7)
WATER = (YY >= 139) & (XX > WET_W[:, None]) & (XX < WET_E[:, None])


def shore(edge):
    """How far below the crest the shore is, 0 at the crest and 1 at the water."""
    west = (XX - TOP_W[:, None]) / np.maximum(2, WET_W - TOP_W)[:, None]
    east = (TOP_E[:, None] - XX) / np.maximum(2, TOP_E - WET_E)[:, None]
    return np.clip(np.where(XX < edge, west, east), 0, 1)


DROP = np.where(YY >= 139, shore(CX + 70 * np.clip((230 - YY) / 90, 0, 1)), 0)


def depth_noise(cell, seed, stretch=6.0):
    """Noise in the ground's own depth: thin streaks far off, broad patches close by."""
    depth = 70 * np.log((np.arange(H) + 0.0).clip(130) - 118)
    n = noise2(420, W + 400, cell, cell * stretch, seed)
    i = np.clip(depth - 160, 0, 418)
    lo = i.astype(int)
    f = (i - lo)[:, None]
    out = n[lo] * (1 - f) + n[lo + 1] * f
    lean = XX + (YY * 0.7 + 9 * noise1(H, 13, seed)[:, None] + 20).astype(int)
    return np.take_along_axis(out, np.clip(lean, 0, W + 399), 1)


def spline(points, n=60):
    pts = np.array(points, float)
    pts = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1 : i + 3]
        for t in np.linspace(0, 1, n):
            yield 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (3 * p1 - p0 - 3 * p2 + p3) * t**3)


def lane(points):
    near = np.full((H, W), 9.0)
    for x, y, w in spline(points):
        near = np.minimum(near, np.hypot((XX - x) * 0.55, YY - y) / max(w, 0.6))
    return near


ROAD_W = lane([(-30, 246, 15), (10, 234, 16), (52, 224, 17), (96, 219, 18), (140, 217, 18), (180, 216, 18), (260, 216, 18)])
ROAD_E = lane([(420, 216, 18), (496, 216, 18), (540, 217, 18), (590, 219, 17), (626, 214, 14), (652, 202, 10)])
ROAD_UP = lane([(652, 200, 7), (628, 184, 4.6), (592, 176, 3), (574, 168, 2.2), (588, 159, 1.7), (606, 151, 1.3), (598, 143, 1)])


# ---------------------------------------------------------------- the picture


class Scene:
    def __init__(self, light):
        self.light = light
        self.c = LIGHTS[light]
        self.cold = light != "spring"
        self.img = np.zeros((H, W, 3), np.uint8)
        self.wet = None

    def put(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H:
            self.img[y, x] = c

    def paint(self, mask, value, colours, tidy=3):
        idx = np.clip(np.floor(value * np.ones((H, W))), 0, len(colours) - 1).astype(int)
        self.img[mask] = colours[clean(idx, mask, tidy)[mask]]


def draw_sky(s):
    if s.light == "dawn":
        v = np.interp(YY, [0, 30, 58, 82, 104, 122, 136], [0.2, 1.1, 2.1, 3.0, 4.0, 5.0, 5.8])
        v = v + 3.6 * np.exp(-(((XX - 520) / 190) ** 2) - ((YY - 126) / 17) ** 2) - 1.0 * np.clip((230 - XX) / 230, 0, 1) * (YY / 130)
    elif s.light == "frost":
        v = np.interp(YY, [0, 40, 80, 112, 136], [0.4, 1.7, 3.3, 4.9, 5.9])
        v = v + 2.8 * np.exp(-(((XX - 540) / 170) ** 2) - ((YY - 116) / 42) ** 2)
    else:
        v = np.interp(YY, [0, 40, 80, 112, 136], [0.3, 1.5, 3.1, 4.7, 5.9])
        v = v + 1.3 * np.exp(-(((XX - 560) / 200) ** 2) - ((YY - 110) / 50) ** 2)
    v = v + 0.32 * noise2(H, W, 5, 90, 3) + 0.14 * noise2(H, W, 3, 34, 4)
    s.paint(np.ones((H, W), bool), v, s.c["sky"])
    if s.light == "dawn":
        r = np.random.default_rng(12)
        taken = []
        for _ in range(420):
            x, y, k = int(r.integers(0, W)), int(92 * r.random() ** 1.4), r.random()
            if r.random() < (x / W) * (y / 80) * 1.3 or any(abs(x - a) + abs(y - b) < 11 for a, b in taken):
                continue
            taken.append((x, y))
            s.put(x, y, s.c["star"][2 if k > 0.87 else 1 if k > 0.5 else 0])
            if k > 0.96:
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    s.put(x + a, y + b, s.c["star"][0])
    clouds = {
        "dawn": [(486, 98, 190, 4, 2), (590, 84, 130, 3, 1), (410, 108, 110, 3, 2), (300, 86, 120, 2, 0), (560, 108, 120, 3, 2)],
        "frost": [(470, 62, 210, 6, 1), (150, 44, 230, 7, 0), (590, 84, 140, 4, 2), (330, 90, 130, 3, 1), (30, 78, 130, 4, 0)],
        "spring": [(196, 60, 150, 26, 9), (430, 40, 120, 20, 9), (578, 74, 120, 17, 9), (50, 84, 100, 13, 9), (330, 88, 90, 9, 9)],
    }[s.light]
    for cx, cy, wide, high, tone in clouds:
        if tone == 9:
            draw_cumulus(s, cx, cy, wide, high)
            continue
        up, low = noise1(W, 15, cx), noise1(W, 22, cx + 1)
        for x in range(max(0, cx - wide // 2), min(W, cx + wide // 2)):
            t = 1 - ((x - cx) / (wide / 2)) ** 2
            a = int(round(high * t * (0.6 + 0.6 * up[x])))
            b = int(round(high * 0.35 * t * (0.6 + 0.9 * low[x])))
            for y in range(cy - a, cy + b + 1):
                s.put(x, y, s.c["cloud"][tone])
            if a + b > 1:  # lit from below, where the sun is coming
                s.put(x, cy + b, s.c["cloud"][min(3, tone + 1)])


def draw_cumulus(s, cx, cy, wide, high):
    """A fair weather cloud: heaped puffs on a flat base, lit from the upper left."""
    r = np.random.default_rng(cx)
    puffs = []
    for k in range(9):
        u = (k + 0.5) / 9 * 2 - 1 + r.uniform(-0.08, 0.08)
        size = high * (0.34 + 0.42 * (1 - u * u)) * r.uniform(0.75, 1.15)
        puffs.append((cx + u * wide * 0.44, cy - size * 0.55 - high * 0.3 * (1 - u * u) * r.uniform(0.2, 1), size * 1.35, size))
    rag = noise2(H, W, 3, 6, cx)
    best = np.full((H, W), -9.0)
    for x, y, a, b in puffs:
        du, dv = (XX - x) / a, (YY - y) / b
        inside = du * du + dv * dv + 0.18 * rag < 1
        best = np.where(inside, np.maximum(best, -0.5 * du - 0.8 * dv), best)
    m = (best > -5) & (YY <= cy + 1.5 * noise1(W, 14, cx)[None, :])
    v = 2.1 + 1.4 * best + 0.5 * rag - 1.6 * np.clip((YY - cy + high * 0.4) / (high * 0.4), 0, 1)
    s.paint(m, np.clip(v, 0.2, 3.9), s.c["cloud"], 4)


def ridge(points, rough, seed):
    xs, ys = zip(*points)
    return np.interp(XS, xs, ys) + rough * noise1(W, 11, seed) + rough * 0.5 * noise1(W, 5, seed + 1)


def draw_far(s):
    top = ridge(
        [(0, 112), (40, 98), (74, 106), (118, 84), (140, 90), (166, 74), (190, 92), (232, 104), (268, 96), (300, 108), (350, 116)]
        + [(396, 110), (430, 117), (478, 108), (520, 114), (640, 116)],
        1.6,
        21,
    )
    deep = YY - top[None, :]
    fold = np.zeros((H, W))
    for cell, seed in ((26, 23), (11, 24)):
        wob = noise2(H, W, 14, 20, seed + 9) * cell * 0.35
        n = noise1(W + 400, cell, seed)
        for sign in (1, -1):
            pos = np.clip(XX + 200 + wob + sign * deep * 0.55, 1, W + 396).astype(int)
            fold += 0.5 * np.clip((n[pos] - n[pos + 3]) * cell / 5, -1.1, 0.9)
    lean = np.gradient(np.convolve(np.pad(top, 4, "edge"), np.ones(9) / 9, "valid"))
    v = 1.7 + 0.8 * fold + 1.0 * lean[None, :] * np.exp(-deep / 15) + np.clip(deep / 34, 0, 1.2)
    s.paint(deep >= 0, v, s.c["far"])
    s.img[(deep >= 0) & (deep < 1) & (lean[None, :] > 0.12)] = s.c["far"][5]
    # The hills of the far bank, two behind each other, climbing to the east; low swells in the west.
    lines = [
        ([(0, 124), (70, 118), (150, 126), (250, 130), (340, 132), (404, 128), (452, 116), (508, 106), (556, 111), (606, 98), (640, 96)], 31, 0.0),
        ([(0, 136), (60, 131), (130, 136), (220, 134), (330, 139), (404, 138), (470, 131), (528, 124), (574, 126), (640, 112)], 41, 0.6),
    ]
    for n, (pts, seed, add) in enumerate(lines):
        top = ridge(pts, 0.9, seed)
        deep = YY - top[None, :]
        v = 1.1 + add + 0.9 * noise2(H, W, 7, 40, seed + 2) + 0.35 * noise2(H, W, 3, 12, seed + 3) + 1.3 * np.exp(-deep / 3)
        s.paint(deep >= 0, v, s.c["hill"])
        r = np.random.default_rng(seed + 5)
        for cx, wide in (((36, 60), (182, 80), (300, 50), (440, 50), (486, 40), (590, 90)), ((96, 70), (240, 60), (500, 60), (560, 50), (628, 50)))[n]:
            for k in range(wide // 4):
                x = cx + (k / (wide / 4) - 0.5) * wide + r.uniform(-2, 2)
                size = r.uniform(3, 5) + n
                y = top[int(np.clip(x, 0, W - 1))] + 2 + r.uniform(-1, 6)
                far_tree(s, x, y, size, r)


def far_tree(s, x, y, size, r):
    c = s.c["hill"]
    rag = r.uniform(-1, 1, (8, 8))
    for yy in range(int(y - size * 1.7), int(y) + 1):
        for xx in range(int(x - size), int(x + size) + 1):
            u, w = (xx - x) / size, (yy - y + size * 0.8) / (size * 0.9)
            k = rag[yy // 2 % 8, xx // 2 % 8]
            if u * u + w * w + 0.25 * k < 1:
                up = -0.5 * u - 0.8 * w + 0.4 * k
                s.put(xx, yy, c[2 if up > 0.6 else 1 if up > 0 else 0])


LAND_LIGHT = 3.35 + 0.9 * depth_noise(21, 41, 6) + 0.6 * depth_noise(8, 42, 6) + 0.3 * depth_noise(3, 43, 5)


def draw_ground(s):
    c = s.c
    east = np.interp(XS, [0, 380, 404, 470, 540, 640], [139, 141, 141, 139, 134, 126])
    land = YY >= east + 0.8 * noise1(W, 9, 51)
    v = LAND_LIGHT.copy()
    # The far bank climbs to the east in long folds.
    for cx, foot, half, high in ((596, 176, 120, 34), (520, 160, 70, 14), (640, 214, 70, 20), (90, 172, 110, 16), (10, 196, 70, 14)):
        u = (XX - cx) / half
        top = foot - high * np.clip(1 - u * u, 0, 1) ** 1.2 * (1 + 0.15 * noise1(W, 21, cx)[None, :])
        d = (YY - top) / high
        rise = np.clip(1 - u * u, 0, 1) ** 0.6
        v += np.where((d > 0) & (d < 1.3), 1.2 * rise * np.exp(-d * 2.5), 0)
        v -= np.where((d < 0) & (d > -0.35), 0.9 * rise * (1 + d / 0.35), 0)
    v -= 0.9 * np.clip((YY - 326) / 34, 0, 1)
    if s.cold:
        v += 0.35
    s.paint(land, v, c["land"])
    # The banks, falling to the water: broken by ledges that follow the river.
    ledge = noise2(H, W, 9, 9, 61) + 0.5 * noise2(H, W, 3.5, 4, 62)
    slope = land & (DROP > np.maximum(0.015, 0.07 + 0.09 * ledge)) & ~WATER
    facing = np.where(XX < 380, -0.5, 0.5)  # the light comes from the west and falls on the east bank
    bank = 3.9 + facing - 2.6 * DROP + 0.95 * ledge + 0.6 * ((DROP < 0.2) & (noise2(H, W, 11, 16, 63) > 0.15))
    s.paint(slope, bank, c["slope"])
    # Roads.
    for near, inner in ((ROAD_W, 1), (ROAD_E, 1), (ROAD_UP, 0)):
        edge = 1 + (0.16 if inner else 0.1) * noise2(H, W, 3, 9, 66)
        m = (near < edge) & land & (DROP < 0.2 + 0.16 * ledge) & ~WATER
        rut = 2.7 + 0.8 * depth_noise(8, 67, 9) - 1.1 * (np.abs(near - 0.45) < 0.1) * inner - 0.9 * (near > edge - 0.14)
        s.paint(m, rut, c["path"])
    draw_tufts(s, v, slope)


def road_near():
    return np.minimum(np.minimum(ROAD_W, ROAD_E), ROAD_UP)


ROAD_ANY = road_near()


def draw_tufts(s, v, slope):
    r = np.random.default_rng(73)
    clump = depth_noise(14, 74, 4)
    ramp = s.c["land"]
    spots = []
    for _ in range(2600):
        y, x = int(146 + 206 * r.random() ** 0.75), int(r.integers(2, W - 8))
        if WATER[y, x] or ROAD_ANY[y, x] < 1.15 or clump[y, x] < 0.02 or DROP[y, x] > 0.9:
            continue
        gap = 5 + (y - 146) / 15
        if any(abs(x - a) < gap * 1.8 and abs(y - b) < gap * 0.7 for a, b in spots[-160:]):
            continue
        spots.append((x, y))
    for x, y in sorted(spots, key=lambda q: q[1]):
        near = (y - 146) / 200
        q = int(np.clip(v[y, x] - 3 * DROP[y, x], 1, 5))
        if s.cold and r.random() < 0.45:  # snow lies in small drifts with a blue lee side
            wide = int(3 + 7 * near + r.integers(0, 3))
            for i in range(wide):
                s.put(x + i, y - (1 if 0 < i < wide - 2 else 0), ramp[min(6, q + 1)])
                s.put(x + i + 1, y + 1, ramp[max(0, q - 1)])
            continue
        blades(s, x, y, int(3 + 9 * near + r.integers(0, 3)), r, [ramp[max(0, q - 2)], s.c["reed"][1], s.c["reed"][2]] if s.cold else ramp[max(0, q - 1) : q + 3])


def blades(s, x, y, tall, r, tones):
    """A tuft: blades from one root, leaning a little with the wind."""
    wind = r.uniform(0.0, 0.35)
    count = int(r.integers(3, 5)) + tall // 4
    for k in range(count):
        side = (k + 0.5) / count - 0.5
        high = tall * r.uniform(0.65, 1.1) * (1 - abs(side))
        for i in range(max(2, int(high) + 1)):
            t = i / max(1, high)
            s.put(round(x + side * count * 0.9 + (wind + side) * high * t * t), y - i, tones[min(len(tones) - 1, int(t * (len(tones) - 0.6)))])


# ---------------------------------------------------------------- the water

FLOW = depth_noise(5.5, 81, 9) + 0.55 * depth_noise(2.6, 82, 8)


def water_value(s):
    v = 2.35 + 0.95 * FLOW + 1.6 * np.clip((226 - YY) / 80, 0, 1) - 0.7 * np.clip((YY - 318) / 42, 0, 1)
    west, east = XX - WET_W[:, None], WET_E[:, None] - XX
    size = np.interp(YY, [139, 200, 360], [2, 12, 26])
    v -= 1.4 * np.exp(-west / size * 2) + 1.7 * np.exp(-east / size * 2)
    return v + (0.35 if s.light == "dawn" else 0) * np.exp(-(((XX - 380) / 90) ** 2)) * np.clip((260 - YY) / 80, 0, 1)


def draw_water(s):
    s.wet = water_value(s)
    s.paint(WATER, s.wet, s.c["water"], 2)
    # A thin pale line where the water touches the bank, broken.
    lip = WATER & (~np.roll(WATER, 2, 1) | ~np.roll(WATER, -2, 1)) & (YY > 170) & (noise2(H, W, 7, 5, 83) > 0.05)
    s.img[lip] = s.c["water"][5]


def draw_shore(s):
    """Rocks and reeds at the water's edge, in uneven groups."""
    r = np.random.default_rng(91)
    c = s.c
    rocks = [(176, 322, 15, 9), (190, 331, 10, 6), (170, 330, 9, 6), (198, 352, 17, 10), (212, 282, 0, 0), (207, 268, 10, 6), (214, 258, 7, 4)]
    rocks += [(462, 262, 10, 6), (472, 274, 13, 8), (512, 326, 14, 8), (520, 336, 9, 5), (536, 354, 15, 9), (243, 204, 7, 4), (440, 206, 6, 4), (268, 342, 14, 6), (283, 346, 8, 4)]
    for x, y, w, h in rocks:
        if w:
            rock(s, x, y, w, h)
    beds = [(188, 344, 11), (200, 300, 0), (222, 238, 8), (232, 224, 7), (452, 240, 8), (458, 250, 9), (526, 346, 12), (534, 346, 10), (428, 190, 5), (262, 190, 5)]
    for x, y, tall in beds:
        for k in range(9 if tall else 0):
            px, py = x + r.integers(-7, 8), y + r.integers(-2, 3)
            high = tall * r.uniform(0.7, 1.3)
            lean = r.uniform(-0.15, 0.3)
            for i in range(int(high)):
                t = i / high
                s.put(px + lean * high * t * t, py - i, c["reed"][min(3, int(t * 3.2))])
            if k % 3 == 0:
                for i in range(3 if tall > 8 else 1):
                    s.put(px + lean * high, py - int(high) - i, c["wood"][2 if not (s.cold and i == 2) else 4])


def rock(s, x, y, w, h, under=None):
    r = np.random.default_rng(x * 7 + y)
    c = s.c["stone"]
    top = np.convolve(r.uniform(-0.6, 0.6, w + 4), np.ones(3) / 3, "valid")
    peak = r.uniform(0.3, 0.55) * w
    for i in range(w):
        u = (i - peak) / (peak + 0.8 if i < peak else w - peak)
        high = h * max(0.0, 1 - abs(u) ** 2.2) ** 0.5 + top[i]
        for j in range(int(round(high))):
            lit = high - j < 2.2 and i < w * 0.8
            q = 4 if lit else 3 if i < peak else 2
            q -= (j < 1) + (i > w * 0.8)
            if s.cold and high - j < 2.2:
                s.put(x + i, y - j, s.c["cap"][3 if i < w * 0.7 else 1])
            else:
                s.put(x + i, y - j, c[max(0, q)])
    for i in range(-1, w + 2):
        s.put(x + i, y + 1, s.c["water"][0] if under is None else under)


# ---------------------------------------------------------------- trees


def limb(s, x, y, a, size, width, r, tips, depth=0):
    """One bough and what grows from it; snow or light on its upper side."""
    c = s.c["wood"]
    bend = r.uniform(-0.25, 0.25)
    for i in range(int(size)):
        a += bend / size
        x, y = x + math.cos(a), y - math.sin(a)
        w = max(1, width * (1 - 0.45 * i / size))
        flat = abs(math.cos(a)) > 0.45
        for k in range(int(round(w))):
            q = 2 - (k > w * 0.55) + (k == 0 and w > 2)
            px, py = (x, y + k - w / 2) if flat and w < 3 else (x + k - w / 2, y)
            s.put(px, py, c[q])
        if s.cold and flat and depth > 0 and (i // 3) % 4:
            s.put(x, y - w / 2 - 1, c[4])
        elif not flat and w > 3:
            s.put(x - w / 2, y, c[3])
        if depth < 4 and i > size * 0.45 and r.random() < 1.7 / size:
            limb(s, x, y, a + r.choice([-1, 1]) * r.uniform(0.5, 0.95), size * r.uniform(0.45, 0.65), width * 0.45, r, tips, depth + 1)
    tips.append((x, y, size))
    if depth < 4 and size > 5:
        for side in (-1, 1):
            limb(s, x, y, a + side * r.uniform(0.25, 0.6), size * r.uniform(0.6, 0.8), width * 0.6, r, tips, depth + 1)


def draw_tree(s, x, y, tall, seed, bloom=False, lean=0.0):
    r = np.random.default_rng(seed)
    shade = ((XX - x - tall * 0.24) / (tall * 0.5)) ** 2 + ((YY - y) / (tall * 0.055)) ** 2 + 0.25 * noise2(H, W, 2, 7, seed) < 1
    s.img[shade & ~WATER & (ROAD_ANY > 1)] = s.c["land"][1 if s.cold else 0]
    tips = []
    limb(s, x, y + 1, math.pi / 2 + lean, tall * 0.3, tall * 0.085, r, tips)
    for k in (-1, 0, 1, 2):
        s.put(x + k * 2 - 1, y + 1, s.c["wood"][0])
    if s.cold:
        return
    # Leaves in clumps round the ends of the boughs, one light over the whole crown.
    ends = np.array([(a, b) for a, b, _ in tips if b < y - tall * 0.3])
    mid, span = ends.mean(0), np.abs(ends - ends.mean(0)).max(0) + 5
    tones = BLOOM if bloom else s.c["leaf"]
    order = r.permutation(len(ends))[:46]
    order = order[np.argsort(-ends[order, 1])]
    rag = noise2(H, W, 2.2, 3.4, seed + 1)
    for k in order:
        a, b = ends[k]
        size = tall * r.uniform(0.07, 0.115)
        u, v = (XX - a) / (size * 1.3), (YY - b) / size
        m = u * u + v * v + 0.55 * rag < 1
        lit = -0.4 * u - 0.6 * v - 0.55 * (a - mid[0]) / span[0] - 0.75 * (b - mid[1]) / span[1] + 0.35 * rag
        q = np.clip(np.floor((lit + 1.35) / 2.7 * len(tones)), 0, len(tones) - 1).astype(int)
        s.img[m] = tones[q[m]]


def draw_bush(s, x, y, w, h, seed):
    c = s.c["leaf"]
    rag = noise2(H, W, 2.4, 3.6, seed)
    big = noise2(H, W, 6, 8, seed + 1)
    u, v = (XX - x) / (w / 2), (YY - y) / h
    m = (u * u + np.clip(-v, 0, 9) ** 2 + 0.3 * rag + 0.25 * big < 1) & (YY <= y)
    lit = 2.6 - 1.1 * u - 2.6 * (v + 0.5) + 1.0 * rag + 1.1 * big
    s.paint(m, np.clip(lit, 0, 5), c, 2)
    s.img[(YY == y + 1) & (np.abs(u) < 0.85)] = s.c["land"][1]


def draw_plants(s):
    """Back to front. Both banks keep clear ground for people."""
    for x, y, w, h, seed in (
        (318, 152, 26, 9, 1), (292, 155, 18, 7, 2), (250, 164, 30, 11, 3), (430, 153, 20, 8, 4), (452, 158, 28, 11, 5),
        (182, 176, 26, 11, 6), (470, 170, 18, 8, 7), (540, 158, 24, 9, 8), (116, 180, 24, 10, 9), (500, 182, 24, 10, 10),
    ):
        draw_bush(s, x, y, w, h, 300 + seed * 3)
    draw_tree(s, 148, 178, 44, 5)
    draw_tree(s, 476, 178, 40, 8, lean=0.1)
    draw_tree(s, 516, 186, 58, 13, bloom=True)
    draw_tree(s, 50, 190, 92, 21, lean=-0.06)
    draw_tree(s, 616, 190, 74, 34, bloom=True, lean=0.08)
    for x, y, w, h, seed in ((14, 196, 34, 13, 21), (82, 194, 22, 9, 22), (560, 194, 26, 11, 23)):
        draw_bush(s, x, y, w, h, 400 + seed)


def draw_front(s):
    """A dark fringe along the very front, as in the title picture; flowers in spring."""
    r = np.random.default_rng(95)
    if s.light == "spring":
        petals = [rgb("fff6e0"), rgb("f6d25a"), rgb("e88aa8"), rgb("b9a2e6")]
        for _ in range(150):
            x, y = int(r.integers(0, W)), int(248 + 100 * r.random())
            patch = noise2(1, 1, 1, 1, x // 26 * 31 + y // 14)[0, 0]
            if WATER[y, x] or DROP[y, x] > 0.55 or patch < 0.1 or ROAD_ANY[y, x] < 1.3:
                continue
            tone = petals[(x // 26 + y // 14 * 2) % 4]
            s.put(x, y + 1, s.c["land"][1])
            s.put(x, y, tone)
            if y > 300:
                s.put(x + 1, y, tone)
                s.put(x, y - 1, tone)
    rise = 5 + 3 * noise1(W, 31, 96) + 2 * noise1(W, 7, 97)
    edge = np.interp(XS, [0, 60, 150, 200, 520, 590, 640], [6, 1, -1, -16, -16, 0, 6])
    rise = rise + edge
    dark = s.c["slope"]
    s.img[YY > H - rise[None, :]] = dark[0]
    x = -2
    while x < W + 3:
        root = H - rise[int(np.clip(x, 0, W - 1))]
        if root < H + 1:
            blades(s, x, int(root) + 2, int(r.integers(5, 11)), r, [dark[0], dark[0], dark[1], dark[2]])
        x += int(r.integers(4, 11))


# ---------------------------------------------------------------- the bridge's stones

rng = np.random.default_rng(12)
WOB_X = np.round(0.9 * noise2(H, W, 4, 5, 201)).astype(int)
WOB_Y = np.round(0.8 * noise2(H, W, 5, 7, 202)).astype(int)
GRAIN = noise2(H, W, 2.6, 5, 203) + 0.5 * noise2(H, W, 1.6, 2.6, 204)
MOSS = noise2(H, W, 5, 9, 205) + 0.5 * noise2(H, W, 2, 3, 206)
TONES = rng.choice([2, 3, 3, 3, 4, 4], 4000)


def ground_line():
    """Where the bridge's ends go into the banks, by column."""
    out = np.interp(XS, [84, 104, 130, 150, 171, 172, 504, 505, 526, 546, 572, 592], [241, 243, 250, 280, 314, 400, 400, 314, 280, 250, 243, 241])
    return out + 1.5 * noise1(W, 6, 207)


GROUND = ground_line()


class Stones:
    """A layer of labels: every pixel's stone, or -1."""

    def __init__(self):
        self.label = np.full((H, W), -1)
        self.shade = np.zeros((H, W))
        self.names = []

    def add(self, name, mask):
        if mask.any():
            self.names.append(name)
            self.label[mask] = len(self.names) - 1


def widths(x0, x1, low, high, r):
    """Uneven joints between x0 and x1."""
    out = [x0]
    while x1 - out[-1] > high:
        out.append(out[-1] + int(r.integers(low, high + 1)))
    if x1 - out[-1] < low * 0.6 and len(out) > 1:
        out.pop()
    return [*out, x1]


def arch_r(a, grow=0.0):
    return np.hypot((XX + WOB_X * 0.6 - a) / (HALF + grow), (YY - SPRING) / (RISE + grow))


HOLE = np.zeros((H, W), bool)
for A in ARCHES:
    HOLE |= (np.hypot((XX - A) / HALF, (YY - SPRING) / RISE) < 1) & (YY <= SPRING)
    HOLE |= (np.abs(XX - A) < HALF) & (YY > SPRING)
PIER = (np.abs(XX - CX) <= 18) & (YY > 200)
NOSE = 15


def face_layer():
    """The river face below the string course: coursed stone, two rings of wedges, the pier's nose."""
    s = Stones()
    r = np.random.default_rng(31)
    below = (OFF >= 33) & (YY < np.minimum(GROUND, WATERLINE)[None, :]) & ~HOLE & (XX >= 90) & (XX <= 586)
    rows = [224, 238, 250, 264, 276, 290, 303, 317]
    for n, (y0, y1) in enumerate(zip(rows, rows[1:])):
        cut = widths(80 + (n % 2) * 9, 600, 17, 31, r)
        for x0, x1 in zip(cut, cut[1:]):
            m = below & (YY + WOB_Y >= y0) & (YY + WOB_Y < y1) & (XX + WOB_X >= x0) & (XX + WOB_X < x1)
            for part, side in (("w", XX < ARCHES[0]), ("m", (XX >= ARCHES[0]) & (XX < ARCHES[1])), ("e", XX >= ARCHES[1])):
                s.add((part, x0, y0), m & side)
    for k, a in enumerate(ARCHES):
        ring = below & (arch_r(a) >= 0.99) & (arch_r(a, 14) < 1) & (YY <= SPRING)
        turn = np.arctan2((SPRING - YY) / RISE, (XX - a) / HALF)
        cut = np.linspace(0, math.pi, 14) + np.array([0, *r.uniform(-0.03, 0.03, 12), 0])
        cut[-1] += 0.01
        for n in range(13):
            wide = 0.012 if n == 6 else 0
            m = (turn >= cut[n] - wide) & (turn < cut[n + 1] + wide)
            key = below & (arch_r(a) >= 0.95) & (arch_r(a, 17) < 1) & (YY <= SPRING)
            s.add(("ring", k, n), m & (key if n == 6 else ring))
    # The nose of the pier: a wedge that splits the water, with a sloped cap.
    nose = (np.abs(XX - CX) <= NOSE) & (YY >= 262) & (YY < WATERLINE)
    for n, (y0, y1) in enumerate(((272, 284), (284, 294), (294, 303), (303, 317))):
        for side in (-1, 1):
            half = nose & (YY >= y0) & (YY < y1) & ((XX < CX) if side < 0 else (XX >= CX))
            s.add(("nose", side, y0), half)
            s.shade[half] = 0.6 if side < 0 else -0.9
    for side in (-1, 1):
        cap = nose & (YY < 272) & (YY - 262 >= np.abs(XX - CX) * 0.55 - 1) & ((XX < CX) if side < 0 else (XX >= CX))
        s.add(("nose", side, 262), cap)
        s.shade[cap] = 1.2 if side < 0 else -0.2
    s.shade -= np.where((OFF >= 38) & (OFF < 41), 1.2, 0)
    s.shade -= np.where(YY > 307, 1, 0)
    return s


def narrow(o):
    """How far in the bridge's ends stand at this depth: the back is a little shorter."""
    return ENDS - np.clip((33 - o) / 41, 0, 1.4) * 22


def deck_layer():
    s = Stones()
    r = np.random.default_rng(41)
    on = np.abs(XX - CX) <= narrow(OFF)
    # Flags between the parapets. The near ones stay hidden once the near parapet stands.
    for o0, o1 in ((-8, -2), (-2, 6), (6, 15), (15, 24), (24, 33)):
        cut = widths(80 + int(r.integers(0, 14)), 600, 16, 30, r)
        for x0, x1 in zip(cut, cut[1:]):
            m = on & (OFF >= o0) & (OFF < o1) & (XX + WOB_X >= x0) & (XX + WOB_X < x1)
            s.add(("flag", x0, o0), m)
            s.shade[m] = 0.8
    s.shade[on & (OFF >= -8) & (OFF < -5)] = -0.4
    cut = widths(88, 588, 26, 40, r)
    for x0, x1 in zip(cut, cut[1:]):
        m = on & (OFF >= 33) & (OFF < 38) & (XX >= x0) & (XX < x1)
        s.add(("string", x0, 33), m)
        s.shade[m] = 0.8
    return s


def posts(o_top, o_foot, near):
    """Stout square posts at both ends of a parapet and over the pier."""
    out = []
    reach = ENDS if near else ENDS - 26
    for x, half in ((CX - reach + 8, 9), (CX, 12), (CX + reach - 8, 9)):
        flat = YY - round(float(deck(x)))
        out.append((x, (np.abs(XX - x) <= half + 1) & (flat >= o_top) & (flat < o_top + 6), (np.abs(XX - x) <= half) & (flat >= o_top + 6) & (OFF < o_foot)))
    return out


def parapet_layer(near):
    s = Stones()
    r = np.random.default_rng(51 if near else 61)
    top, foot = (8, 33) if near else (-25, -8)
    on = np.abs(XX - CX) <= (ENDS if near else ENDS - 26)
    bands = ((top + 5, top + 15), (top + 15, foot)) if near else ((top + 5, foot),)
    for o0, o1 in bands:
        cut = widths(80 + int(r.integers(0, 12)), 600, 17, 32, r)
        for x0, x1 in zip(cut, cut[1:]):
            m = on & (OFF >= o0) & (OFF < o1) & (XX + WOB_X >= x0) & (XX + WOB_X < x1)
            s.add(("wall", x0, o0), m)
            s.shade[m] = 0 if near else -0.7
    s.shade[on & (OFF >= top + 5) & (OFF < top + 7)] -= 1
    cut = widths(86, 590, 24, 42, r)
    for x0, x1 in zip(cut, cut[1:]):
        lift = int(r.integers(0, 2))
        m = on & (OFF >= top - lift) & (OFF < top + 5) & (XX >= x0) & (XX < x1)
        s.add(("coping", x0, top), m)
        s.shade[m] = 1.3
    for x, cap, body in posts(top - 5, foot, near):
        for n, (o0, o1) in enumerate(((top - 2, top + 9), (top + 9, foot))):
            m = body & (OFF >= o0) & (OFF < o1)
            s.add(("post", x, o0), m)
            s.shade[m] = 0.4 if near else -0.4
        s.add(("cap", x, top), cap)
        s.shade[cap] = 1.4
    return s


def shape(s, least=0.0):
    """Steps for every stone: a dark joint, a lit upper left edge, a shaded lower right one."""
    lab = s.label
    on = lab >= 0
    here = lambda dy, dx: np.roll(lab, (dy, dx), (0, 1)) == lab  # noqa: E731
    right, down, left, up = here(0, -1), here(-1, 0), here(0, 1), here(1, 0)
    inside_r, inside_d = np.roll(on, -1, 1), np.roll(on, -1, 0)
    joint = on & ((~right & inside_r) | (~down & inside_d))
    # Knock off some corners so that no stone is a plain box.
    corner = on & ~joint & ((~left & ~up) | (~left & np.roll(joint, -1, 0)) | (~up & np.roll(joint, -1, 1)))
    chip = corner & (noise2(H, W, 2, 2, 208) > -0.35)
    v = np.maximum(TONES[lab + 1] + s.shade, least)
    v = v + (GRAIN > 0.62) - (GRAIN < -0.66)
    top = on & ~up
    side = on & ~left & up
    v = np.where(top, v + 1, np.where(side, v + 0.5, v))
    low = on & ~joint & (np.roll(joint, -1, 0) | np.roll(joint, -1, 1))
    v = np.where(low, v - 1, v)
    v = np.clip(np.floor(v), 1, 6)
    v = np.where(joint | chip, np.where((XX // 7 + YY // 5) % 3 == 0, 1, 0), v)
    return v.astype(int), joint | chip


# ---------------------------------------------------------------- pieces

FACE, FLAGS, NEAR, BACK = face_layer(), deck_layer(), parapet_layer(True), parapet_layer(False)


def piece_of_face(name, m):
    y = YY[m].mean()
    if name[0] == "ring":
        k, n = name[1], name[2]
        # n runs from the east foot over the keystone (6) to the west foot.
        return ("ring", k, "e-low" if n < 3 else "e-high" if n < 6 else "key" if n == 6 else "w-high" if n < 10 else "w-low")
    if name[0] == "nose":
        return ("pier", "low" if name[2] >= 284 else "high")
    if name[0] == "m":
        if y > 268:
            return ("pier", "low" if name[2] >= 290 else "high")
        return ("middle", "low" if name[2] >= 250 else "high")
    return ("end", name[0], "low" if name[2] >= 264 else "mid" if name[2] >= 250 else "high")


def section(cuts):
    return lambda x: int(np.searchsorted(cuts, x))


ORDER = [
    ("pier", "low"), ("end", "w", "low"), ("end", "e", "low"), ("pier", "high"),
    ("ring", 0, "w-low"), ("ring", 1, "e-low"), ("ring", 0, "e-low"), ("ring", 1, "w-low"),
    ("end", "w", "mid"), ("end", "e", "mid"), ("middle", "low"),
    ("ring", 0, "w-high"), ("ring", 0, "e-high"), ("ring", 0, "key"),
    ("ring", 1, "e-high"), ("ring", 1, "w-high"), ("ring", 1, "key"),
    ("middle", "high"), ("end", "w", "high"), ("end", "e", "high"),
    ("deck", 0), ("deck", 4), ("deck", 1), ("deck", 3), ("deck", 2),
    ("back", 0), ("back", 3), ("back", 1), ("back", 2),
    ("near", 0), ("near", 4), ("near", 1), ("near", 3), ("near", 2),
]


def gather():
    """Which pixels each piece owns: (layer, mask) by name; and the footings."""
    parts, foot = {}, np.zeros((H, W), bool)
    for i, name in enumerate(FACE.names):
        m = FACE.label == i
        if not m.any():
            continue
        if YY[m].mean() >= FOOT:
            foot |= m
            continue
        low = m & (YY >= 290) & (np.abs(XX - CX) > 100)
        foot |= low  # the footings at the banks have one level top
        m = m & ~low
        if not m.any():
            continue
        key = piece_of_face(name, m)
        parts.setdefault(key, [FACE, np.zeros((H, W), bool)])[1][m] = True
    for layer, tag, cuts in ((FLAGS, "deck", (182, 288, 390, 494)), (BACK, "back", (218, 330, 460)), (NEAR, "near", (176, 286, 392, 498))):
        pick = section(cuts)
        for i in range(len(layer.names)):
            m = layer.label == i
            if m.any():
                parts.setdefault((tag, pick(XX[m].mean())), [layer, np.zeros((H, W), bool)])[1][m] = True
    return parts, foot


PARTS, FOOTINGS = gather()
missing = set(PARTS) ^ set(ORDER)
if missing:
    sys.exit(f"pieces do not match the order: {missing}")


def extrude(mask):
    """The depth of a piece: its top and its inner side, as pixel, step back, and source."""
    back = np.zeros((H, W), int)
    src = np.zeros((H, W, 2), int)
    ys, xs = np.nonzero(mask)
    for k in range(DEEP, 0, -1):
        tx = np.round(xs + k * 0.87 * (CX - xs) / (CX - 172)).astype(int)
        ty = ys - k
        good = (ty >= 0) & (tx >= 0) & (tx < W)
        back[ty[good], tx[good]] = k
        src[ty[good], tx[good]] = np.stack([ys[good], xs[good]], 1)
    back[mask] = 0
    return back, src


def extruded_steps(mask, flat=False):
    """Steps for a piece's depth: is it a top, and is it a mossy spot of a side."""
    back, src = extrude(mask)
    sy, sx = src[..., 0], src[..., 1]
    first = np.where(mask.any(0), np.argmax(mask, 0), 999)
    steep = np.zeros(W)
    for x in np.nonzero(mask.any(0))[0]:
        near = [first[q] for q in range(max(0, x - 3), min(W, x + 4)) if first[q] < 999]
        steep[x] = (max(near) - min(near)) / max(1, len(near) - 1)
    is_top = (steep[sx] < 2.2) & (sy - first[sx] <= np.ceil(steep[sx]))
    if flat:  # the upper stones show no dark side towards their neighbours
        is_top |= True
    course = np.searchsorted((264, 276, 290, 303), sy, side="right")
    along = back + course * 7
    side = ~is_top
    block = np.array([2.0, 2.9, 2.3, 3.1, 1.9, 2.6])[(course * 5 + along // 14 * 3) % 6]
    v = np.where(is_top, 4.0, block - 0.8 * (back > 20)) + 0.7 * (GRAIN > 0.5) - 0.8 * (GRAIN < -0.65)
    joint = np.where(is_top, (back % 10 == 0) & (steep[sx] < 0.7), np.isin(sy, (264, 276, 290, 303)) | (along % 14 == 0))
    v = np.where(joint, np.where(is_top, 1, 0), v)
    moss = side & ((joint & (MOSS > 0.15)) | (sy >= 310 - 3 * MOSS))
    return back > 0, np.clip(np.floor(v), 0, 6).astype(int), is_top, moss


STEPS = {id(layer): shape(layer, 2.5 if layer is BACK else 0) for layer in (FACE, FLAGS, NEAR, BACK)}


def snow_and_moss(s, layer, mask, v, joint):
    """Colours for a piece's own pixels in this light."""
    c = s.c
    out = c["stone"][v]
    lab = layer.label
    if layer is FLAGS:
        # Pale worn slabs with quiet joints, so that the deck does not read as one more wall.
        floor = mask & (OFF < 33)
        slab = np.array([4.1, 4.6, 5.0, 4.4, 5.2])[(lab * 7) % 5]
        q = slab + 0.35 * (GRAIN > 0.5) - 0.7 * (GRAIN < -0.75) - 1.6 * joint - 1.2 * (OFF < -6)
        out[floor] = c["stone"][np.clip(np.floor(q), 0, 5).astype(int)][floor]
    if s.cold:
        top_edge = mask & (np.roll(lab, 1, 0) != lab)
        if layer in (NEAR, BACK):
            start = 8 if layer is NEAR else -25
            crest = mask & (np.isin(lab, [i for i, n in enumerate(layer.names) if n[0] in ("coping", "cap")]))
            thick = 3 + np.round(0.9 * noise1(W, 5, 211)).astype(int)[None, :]
            first = np.argmax(crest, 0)[None, :]
            lay = crest & (YY - first < thick) & (noise1(W, 14, start + 40)[None, :] > -0.72)
            out[lay] = c["cap"][3]
            out[lay & (YY == first)] = c["cap"][4]
            out[lay & (YY - first == thick - 1)] = c["cap"][1]
        elif layer is FLAGS:
            # Long drifts lie against both parapets; feet have worn a line along the middle.
            # What the near parapet hides later is only dusted.
            away = np.where(OFF < 9, np.abs(OFF - 0.5) / 7, 0.38)
            heap = away + 0.55 * noise2(H, W, 7, 46, 212) + 0.2 * noise2(H, W, 2.5, 15, 215)
            drift = mask & (OFF < 33) & (heap > 0.42)
            out[drift] = c["cap"][2]
            out[drift & (heap > 0.85)] = c["cap"][3]
            out[drift & (heap < 0.52)] = c["cap"][1]
            out[mask & (OFF == 33) & (noise1(W, 9, 213)[None, :] > -0.3)] = c["cap"][3]
        else:
            caps = np.isin(lab, [i for i, n in enumerate(layer.names) if n[0] == "nose" and n[2] == 262])
            out[mask & caps & (GRAIN > -0.5)] = c["cap"][3]
            out[mask & caps & (XX > CX) & (GRAIN > -0.5)] = c["cap"][1]
            out[top_edge & ~joint & (MOSS > 0.35)] = c["cap"][2]
    else:
        wet = np.clip((YY - 262) / 60, 0, 1)
        grow = MOSS + 0.75 * wet + 0.35 * joint - (0.5 if layer is FLAGS else 0)
        m = mask & (grow > 0.92)
        q = np.clip(v - 1 + (GRAIN > 0.3), 0, 4)
        out[m] = c["cap"][q[m]]
    return out


GLYPH = {
    "0": "111101101101111", "1": "010110010010111", "2": "110001010100111", "3": "110001010001110", "4": "101101111001001",
    "5": "111100110001110", "6": "011100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001110",
}


def write_number(put, x, y, number):
    """Chalk numerals, three by five pixels each, with (x, y) as their middle."""
    text = str(number)
    left = round(x - (len(text) * 4 - 1) / 2)
    for n, digit in enumerate(text):
        for i, bit in enumerate(GLYPH[digit]):
            if bit == "1":
                put(left + n * 4 + i % 3, round(y) - 2 + i // 3)


def in_sight(name):
    hidden = np.zeros((H, W), bool)
    for later in ORDER[ORDER.index(name) + 1 :]:
        hidden |= PARTS[later][1]
    return ~hidden


def number_spot(name):
    """The middle of the piece's roomiest stone that stays in sight."""
    layer, mask = PARTS[name]
    seen = in_sight(name)
    best = (0, 0, 0)
    for i in np.unique(layer.label[mask]):
        if layer.names[i][0] in ("coping", "cap", "string"):
            continue
        m = (layer.label == i) & seen
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        for cy in range(ys.min() + 3, ys.max() - 2):
            for cx in range(xs.min() + 4, xs.max() - 3):
                box = m[cy - 3 : cy + 4, cx - 4 : cx + 5]
                room = box.mean() - 0.004 * (abs(cy - ys.mean()) + abs(cx - xs.mean()))
                if room > best[0]:
                    best = (room, cx, cy)
    return best


NUMBER_AT = {name: number_spot(name) for name in ORDER}


def rooted_ends(s, west):
    """What grows, lies and drifts over the foot of the bridge where it meets the bank, on clear ground."""
    t = Scene(s.light)
    t.img[:] = (1, 2, 3)
    r = np.random.default_rng(71 if west else 72)
    x0, x1 = (85, 128) if west else (549, 592)
    foot = np.round(deck(XS)).astype(int) + 38
    rag = noise1(W, 5, 216)
    for x in range(x0, x1):
        end = min(x - x0, x1 - 1 - x)
        low = foot[x] + (0 if end > 3 else -2)
        for y in range(low, low + 2 + int(rag[x] > 0) + int(rag[x] > 0.5)):
            t.put(x, y, s.c["land"][1 if y < low + 2 else 2])
    stones = ((92, 6, 11, 7), (112, 5, 8, 5)) if west else ((575, 6, 12, 7), (559, 4, 7, 5))
    for x, down, w, h in stones:
        rock(t, x, int(foot[x]) + down, w, h, s.c["land"][1])
    if s.cold:  # snow blown up against the foot, highest at the end post
        for x in range(x0 - 3, x1):
            u = (x - x0) / (x1 - x0) if west else (x1 - x) / (x1 - x0)
            up = 5.5 * (1 - u) + 3.2 * rag[x] - 1.5
            for j in range(int(round(up))):
                t.put(x, foot[x] + 1 - j, s.c["cap"][3 if j >= up - 1.6 else 2])
    spots = (86, 91, 99, 106, 110) if west else (561, 566, 570, 579, 588, 591)
    ramp = s.c["land"]
    for k, x in enumerate(spots):
        if s.cold and k % 3 != 1:
            continue
        tones = [ramp[1], s.c["reed"][1], s.c["reed"][2]] if s.cold else ramp[(1, 2)[k % 2] : 6]
        blades(t, x, int(foot[x]) + 3 + k % 3, int(r.integers(6, 11)), r, tones)
    return t.img, (t.img != (1, 2, 3)).any(-1)


def paint_pieces(s, numbers=True):
    """Each piece as an RGBA picture, in building order."""
    out = []
    built = FOOTINGS.copy()
    for n, name in enumerate(ORDER):
        layer, mask = PARTS[name]
        v, joint = STEPS[id(layer)]
        cell = np.zeros((H, W, 4), np.uint8)
        if layer is FACE:
            # One row of overlap with the footings, so that their snowy top leaves no line.
            deep, dv, is_top, moss = extruded_steps(mask | (np.roll(mask, 1, 0) & FOOTINGS), name[0] == "middle" or not name[-1].endswith("low"))
            deep &= ~built
            rgbs = s.c["stone"][dv]
            if s.cold:
                rgbs[is_top & (MOSS > 0.1)] = s.c["cap"][2]
            else:
                rgbs[moss] = s.c["cap"][0]
            cell[deep, :3] = rgbs[deep]
            cell[deep, 3] = 255
        own = snow_and_moss(s, layer, mask, v, joint)
        cell[mask, :3] = own[mask]
        cell[mask, 3] = 255
        if name in (("deck", 0), ("deck", 4), ("near", 0), ("near", 4)):
            grown, m = rooted_ends(s, name[1] == 0)
            cell[m, :3] = grown[m]
            cell[m, 3] = 255
        if numbers and name[0] != "deck":
            _, x, y = NUMBER_AT[name]

            def chalk(px, py, cell=cell):
                if cell[py, px, 3]:
                    cell[py, px, :3] = CHALK[s.light]

            write_number(chalk, x, y, n + 1)
        built |= mask
        out.append(cell)
    return out


def over(img, cell):
    m = cell[..., 3] > 0
    img[m] = cell[m, :3]


def draw_footings(s):
    deep, dv, is_top, moss = extruded_steps(FOOTINGS)
    rgbs = s.c["stone"][dv]
    if s.cold:
        rgbs[is_top & (MOSS > -0.25)] = s.c["cap"][2]
        rgbs[is_top & (MOSS > 0.4)] = s.c["cap"][3]
    else:
        rgbs[is_top & (MOSS > 0.35)] = s.c["cap"][1]
        rgbs[is_top & (MOSS > 0.35) & (GRAIN > 0.2)] = s.c["cap"][2]
        rgbs[moss] = s.c["cap"][0]
    s.img[deep] = rgbs[deep]
    v, joint = STEPS[id(FACE)]
    own = snow_and_moss(s, FACE, FOOTINGS, v, joint)
    s.img[FOOTINGS] = own[FOOTINGS]


def shade_water(s, cells):
    """What the standing stones do to the water: a broken reflection, and shade under a closed arch."""
    solid = FOOTINGS.copy()
    for cell in cells:
        solid |= cell[..., 3] > 0
    v = s.wet.copy()
    free = WATER & ~FOOTINGS
    sway = np.round(3.2 * depth_noise(3.2, 221, 5) + 1.5 * FLOW).astype(int)
    sy = np.clip(2 * WATERLINE - YY, 0, H - 1)
    sx = np.clip(XX + np.round(sway * np.clip((YY - WATERLINE) / 16, 0, 1.3)).astype(int), 0, W - 1)
    mirror = solid[sy, sx] & (YY >= WATERLINE)
    v = np.where(mirror, v - 0.9 + 0.3 * FLOW, v)
    for k, a in enumerate(ARCHES):
        if len(cells) > ORDER.index(("ring", k, "key")):
            wave = 7 * depth_noise(3.4, 223, 7) + 3 * FLOW
            wide = (np.abs(XX - a + 0.35 * np.minimum(YY - 300, 14) * np.sign(a - CX)) < HALF + 3 + wave * 0.5)
            top = np.clip((YY - 272 - wave) / 14, 0, 1)
            low = np.clip((346 + 1.6 * wave - YY) / 34, 0, 1)
            v = np.where(wide, v - 1.7 * np.minimum(top, low), v)
    ripple = noise1(W, 4, 224)[None, :]
    foot = free & np.roll(FOOTINGS, 1, 0) & (ripple > -0.45)
    foot |= free & np.roll(FOOTINGS, 2, 0) & (ripple > 0.5)
    out = np.zeros((H, W, 4), np.uint8)
    idx = np.clip(np.floor(v), 0, 6).astype(int)
    idx = clean(idx, free, 2)
    rgbs = s.c["water"][idx]
    rgbs[foot] = s.c["water"][5]
    out[free, :3] = rgbs[free]
    out[free, 3] = 255
    return out


# ---------------------------------------------------------------- the stack on the bank

STACK = (8, 236, 100, 74)  # x, y, width, height of the patch of ground that holds it
STACK_LEFT, STACK_FOOT = 15, 302
COURSES = [  # stones of the front row, from the ground up: width of each
    (19, 16, 20, 17, 13),
    (15, 20, 16, 18, 13),
    (18, 17, 15, 19),
    (16, 19, 15),
]


def draw_stack(s, left):
    """A neat pile in four courses and three rows deep; left is how many courses still lie there."""
    # The last stones built came down first and lie lowest; the even numbers are in the rows behind.
    number = 1
    high = 11
    if left:
        for y in range(STACK_FOOT - 12, STACK_FOOT + 4):
            for x in range(STACK_LEFT - 2, STACK_LEFT + 92):
                if (y < STACK_FOOT + 2 or x > STACK_LEFT + 3) and x - STACK_LEFT < 91 + (STACK_FOOT - y) // 3 and y > STACK_FOOT:
                    s.put(x, y, s.c["land"][1])
        for x in (STACK_LEFT + 6, STACK_LEFT + 40, STACK_LEFT + 74):  # two bearers of wood keep it off the ground
            for i in range(8):
                for j in range(3):
                    s.put(x + i, STACK_FOOT - 1 + j, s.c["wood"][(3, 2, 1)[j] if i else 3])
    for n, course in enumerate(COURSES[:left]):
        x = STACK_LEFT + (0, 2, 5, 12)[n]
        foot = STACK_FOOT - 1 - n * high
        for row in (2, 1, 0):  # the rows behind only show their tops
            px = x + row * 2
            for k, w in enumerate(course):
                block(s, px, foot - row * 5, w, high, 40 + n * 17 + row * 5 + k, None if row else number)
                if not row:
                    number += 1
                px += w
    return number


def block(s, x, foot, w, h, seed, number):
    """One dressed stone: a lit top, a front with worn edges, a chalk number."""
    r = np.random.default_rng(seed)
    c = s.c["stone"]
    tone = int(r.choice([2, 3, 3, 4]))
    chips = r.integers(0, 2, 4)
    for j in range(h + 5):
        y = foot - j
        for i in range(w):
            shift = max(0, j - h) // 2
            px = x + i + shift
            if j >= h:  # the top, going back
                q = 5 if j < h + 4 else 4
                q -= i == w - 1
                if j == h + 4 and i in (0, w - 1):
                    continue
                q -= GRAIN[y, px] < -0.45
                colour = c[int(q)]
                if s.cold and MOSS[(y + seed * 3) % H, (px + seed) % W] > -0.35:
                    colour = s.c["cap"][3 if j > h else 2]
                elif not s.cold and MOSS[(y + seed * 3) % H, (px + seed * 5) % W] > 0.1:
                    colour = s.c["cap"][3 if GRAIN[y, px] > 0 else 2]
            else:
                q = tone + (GRAIN[y, px] > 0.6) - (GRAIN[y, px] < -0.65)
                q += (j == h - 1) - (j == 1) - (i == w - 2)
                if j == 0 or i == w - 1:
                    q = 0
                elif (i, j) in ((0, 1), (0, h - 1), (w - 2, 1), (w - 2, h - 1)) and chips[(i > 0) + 2 * (j > 1)]:
                    q = 1
                colour = c[int(np.clip(q, 0, 6))]
                if not s.cold and MOSS[(y + seed * 3) % H, (px + seed * 5) % W] + 0.3 * (j < 3) - 0.2 * (number is not None) > 0.72:
                    colour = s.c["cap"][1 if j < 4 else 2]
            s.put(px, y, colour)
    if number and s.light != "dawn":
        write_number(lambda px, py: s.put(px, py, CHALK[s.light]), x + w / 2 - 0.5, foot - h / 2, 35 - 2 * number)


# ---------------------------------------------------------------- glints


def glints(s, frame, clear):
    """Short bright strokes that slide with the stream, one of three frames."""
    out = np.zeros((H, W, 4), np.uint8)
    r = np.random.default_rng(231)
    placed = []
    for _ in range(1500):
        y = int(143 + 213 * r.random() ** 0.8)
        x = int(r.uniform(WET_W[y] + 4, WET_E[y] - 6))
        near = (y - 139) / 220
        phase = int(r.integers(0, 3))
        gap = 5 + 22 * near
        if FLOW[y, x] < -0.1 or any(abs(x - a) < gap * 1.5 and abs(y - b) < gap * 0.32 for a, b in placed):
            continue
        placed.append((x, y))
        life = (frame + phase) % 3  # grows, is full, breaks up
        wide = (2 + 11 * near * r.uniform(0.6, 1.3)) * (0.55, 1, 0.75)[life]
        px = x + round((frame - 1) * (0.6 + 2.6 * near))
        for i in range(max(1, round(wide))):
            t = i / max(1, wide - 1)
            if life == 2 and abs(t - 0.5) < 0.16 and wide > 4:
                continue
            yy = y - (1 if wide > 5 and 0.25 < t < 0.8 else 0)
            xx = px + i
            if 0 <= xx < W and clear[yy, xx] and WATER[yy, min(W - 1, xx + 2)]:
                out[yy, xx, :3] = s.c["water"][6 if life == 1 and 0.15 < t < 0.75 else 5]
                out[yy, xx, 3] = 255
    return out


# ---------------------------------------------------------------- putting it together

SHADE_AT = [4, 11, 17, len(ORDER)]  # pieces standing for each step of the water's shade


def strip(cells):
    return np.concatenate(cells, 1)


def paint(light):
    s = Scene(light)
    draw_sky(s)
    draw_far(s)
    draw_ground(s)
    draw_plants(s)
    draw_water(s)
    draw_shore(s)
    draw_front(s)
    return s


def main():
    names = ["bridge-dawn.png", "bridge-frost.png", "bridge-spring.png", "bridge.json"]
    if "--force" not in sys.argv and any((OUT / n).exists() for n in names):
        sys.exit("art-source/film/pictures/bridge* exist and may hold hand work: use --force to paint them again")
    OUT.mkdir(parents=True, exist_ok=True)
    save = lambda a, name: Image.fromarray(a).save(OUT / name, optimize=True)  # noqa: E731
    water = []
    boxes = []
    for light in ("dawn", "frost", "spring"):
        s = paint(light)
        draw_footings(s)
        cells = paint_pieces(s, numbers=light != "dawn")
        solid = FOOTINGS.copy()
        front = np.zeros((H, W, 4), np.uint8)
        for name, cell in zip(ORDER, cells):
            solid |= cell[..., 3] > 0
            if name[0] == "near":
                front[cell[..., 3] > 0] = cell[cell[..., 3] > 0]
        rocks = (s.img[..., None, :] == s.c["water"][None, None]).all(-1).any(-1)
        if light == "dawn":
            over(s.img, shade_keep(shade_water(s, cells), rocks))
            for cell in cells:
                over(s.img, cell)
            save(s.img, "bridge-dawn.png")
        else:
            shades = [shade_keep(shade_water(s, cells[:n]), rocks) for n in SHADE_AT]
            base = shade_keep(shade_water(s, []), rocks)
            over(s.img, base)
            for cell in shades:
                cell[(cell[..., :3] == s.img).all(-1)] = 0
            save(strip(shades), f"bridge-shade-{light}.png")
            x, y, w, h = STACK
            clean_ground = s.img.copy()
            stages = []
            for left in (4, 3, 2, 1, 0):
                s.img = clean_ground.copy()
                draw_stack(s, left)
                stages.append(s.img[y : y + h, x : x + w].copy())
                if left == 4:
                    full = s.img.copy()
            save(strip(stages), f"bridge-stack-{light}.png")
            save(full, f"bridge-{light}.png")
            # Pieces packed in one row, each cut to its own box.
            if not boxes:
                at = 0
                for cell in cells:
                    ys, xs = np.nonzero(cell[..., 3])
                    boxes.append((at, int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)))
                    at += boxes[-1][3] + 1
            sheet = np.zeros((max(b[4] for b in boxes), boxes[-1][0] + boxes[-1][3], 4), np.uint8)
            for cell, (at, px, py, w, h) in zip(cells, boxes):
                sheet[0:h, at : at + w] = cell[py : py + h, px : px + w]
            save(sheet, f"bridge-stones-{light}.png")
        save(front, f"bridge-front-{light}.png")
        clear = rocks & ~solid if light == "dawn" else rocks & ~FOOTINGS
        water.append(strip([glints(s, f, clear) for f in range(3)]))
    save(np.concatenate(water, 0), "bridge-water.png")
    data = {
        "size": [W, H],
        "draw_order": ["bridge-<light>.png", "stack cell", "shade cell", "water cell", "pieces 1 to n in order", "people on the bridge", "front"],
        "pieces": {
            "files": {"frost": "bridge-stones-frost.png", "spring": "bridge-stones-spring.png"},
            "note": "draw the first n, always in this order; for frost take them away from the end",
            "list": [
                {"n": n + 1, "part": " ".join(map(str, name)), "cell": [b[0], 0, b[3], b[4]], "at": [b[1], b[2]]}
                for n, (name, b) in enumerate(zip(ORDER, boxes))
            ],
        },
        "shade": {
            "files": {"frost": "bridge-shade-frost.png", "spring": "bridge-shade-spring.png"},
            "cell": [W, H],
            "at": [0, 0],
            "from_pieces": SHADE_AT,
            "note": "reflection and shade on the water; use the last cell whose from_pieces is at most n, none before that",
        },
        "stack": {
            "files": {"frost": "bridge-stack-frost.png", "spring": "bridge-stack-spring.png"},
            "cell": [STACK[2], STACK[3]],
            "at": [STACK[0], STACK[1]],
            "from_pieces": [0, 1, 7, 15, 25],
            "cells": ["full", "three quarters", "half", "one quarter", "gone"],
            "note": "use the last cell whose from_pieces is at most n, in both lights; opaque with its ground; the first cell is what the pictures already show",
        },
        "water": {"file": "bridge-water.png", "cell": [W, H], "frames": 3, "rows": ["dawn", "frost", "spring"], "note": "draw under the pieces"},
        "front": {
            "files": {k: f"bridge-front-{k}.png" for k in LIGHTS},
            "at": [0, 0],
            "note": "the near parapet; draw over people on the finished bridge",
        },
        "deck": {
            "note": "y of feet by x on the far lane; the near lane is 14 lower, its shins hidden by the front",
            "far_lane": [[x, int(round(float(deck(x)))) + 2] for x in range(96, 581, 22)],
        },
    }
    (OUT / "bridge.json").write_text(json.dumps(data, indent=2) + "\n")


def shade_keep(cell, water):
    """Only open water takes shade: rocks, reeds and the pale lip stay as they are."""
    cell[~water] = 0
    return cell


if __name__ == "__main__":
    main()

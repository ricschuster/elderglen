"""Paint shot `notches` of the story film (note 151): five hundred years on the hall's doorpost.

Writes art-source/film/pictures/notches-spring.png, -summer, -fall and -winter (640x360, one picture in four
lights), notches-cuts.png (5 clear cells, each with all the cuts so far), notches-hand.png (2
clear cells of a hand with a knife at the newest cut) and notches.json. Refuses to overwrite
them unless given --force. With --draft PATH it only saves a sheet of the four there.

The indoor part is built with the kitchen's brushes and lit from the open door. The valley
outside is painted as steps on ramps, and each season brings its own ramps and growth.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
sys.path.insert(0, str(ROOT / "art-source" / "film"))
import paint_doorsill as door  # noqa: E402
import paint_kitchen as kit  # noqa: E402
import paint_plates  # noqa: E402,F401  (its materials)
from paint_kitchen import HOUSE, NAMES, shape, toward, trace  # noqa: E402
from paint_plates import EVERY, timber  # noqa: E402
from title_common import clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
SEASONS = ("spring", "summer", "fall", "winter")


def ramp(text):
    return np.array([rgb(c) for c in text.split()], float)


# Dark to light. The sky runs from its top to the horizon.
LOOK = {
    "spring": {
        "sky": "5a9bd0 6eabd9 86bbe0 a2cce6 bfdeec d6ebee", "cloud": "b9cfe0 d9e6ec f4f6ee fffdf4",
        "fell": "7f9bc0 91abcb a6bcd4 bccfdf", "far": "5f9277 6fa380 83b489 98c491", "mid": "3f7d4a 529150 69a457 84b75f a0c86c",
        "near": "2c6238 3e7a3e 559245 70a84f 90be5c", "leaf": "d98ba6 e8a3b8 f3bccb fbd6dd fff0ee", "wood": "2b5a3e 3a7146 4f894d 6aa156 8cb963",
        "crop": "4f7f3c 649544 7dab4d 98be5a", "earth": "6b4630 80563a 966948 ac7e58", "gold": "5d8f42 72a34b 8ab656 a4c764",
        "roof": "6d5136 86673f a2814e bd9c62", "road": "8d6a48 a78058 c19b6c d6b684",
    },
    "summer": {
        "sky": "3f8ccb 549cd4 6fafdd 90c4e4 b4d8e8 d8e8dc", "cloud": "bfd0dc e2e9e6 fbf7e6 fffdf0",
        "fell": "7894b8 8ba5c3 a2b8cd bccbd6", "far": "548468 669670 7ca97a 95ba84", "mid": "33703c 458442 5d994a 7aad52 9abf5c",
        "near": "23552f 326b34 47823a 639943 86b04c", "leaf": "1f4d2c 2e6432 437c38 5f9540 86b04c", "wood": "1f4a32 2c6038 3f783e 588f46 7ba650",
        "crop": "3a6c30 4d8338 659a42 82b04e", "earth": "4b7a36 5f8f3e 77a448 92b856", "gold": "b98a34 d1a43f e4bd52 f2d470",
        "roof": "705336 8b6b40 a98750 c6a466", "road": "9b7a4c b5945e cfaf74 e4ca90",
    },
    "fall": {
        "sky": "7d8fb4 97a0bb b5b1bd d2c0b4 e8cfa8 f4dca2", "cloud": "b49ea6 d3b8ac efd4b0 fbe9c4",
        "fell": "7c83a4 9092ac a6a3b4 bfb6b8", "far": "8a7a5c 9e8a60 b59a62 c9ab66", "mid": "6a6a38 81793c 9a8a44 b39c4e c8ae5c",
        "near": "545a30 6b6c34 847f3b 9f9445 b8a852", "leaf": "7c2f1e a34422 c65f28 dd8433 efae4c", "wood": "6d3a24 914c26 b3652a cb8535 dcab4c",
        "crop": "7d6a34 95803e ad974a c3ae5a", "earth": "4f3428 634131 78503b 8d6248", "gold": "a47c3a b9914a cca75c dcbc72",
        "roof": "6a4a34 83603e 9f7a4a ba955c", "road": "7d5a3e 966f4a ae875a c5a06e",
    },
    "winter": {
        "sky": "8398bb 95a8c6 a9b9d0 bdc9d9 d0d8e0 e2e4e2", "cloud": "a5b3c9 bfcad8 d6dde4 e9ecec",
        "fell": "8c9dbd a0afca b9c5d8 d6dee8", "far": "93a4bd a9b7cb c1ccda d9e0e8", "mid": "9aaac4 b0bed2 c7d2df dbe3ea edf1f2",
        "near": "8b9cba a4b3ca bccada d3dde6 eaf0f2", "leaf": "8b9cba a4b3ca bccada d3dde6 eaf0f2", "wood": "465266 5a677a 8394ab b7c4d3 e2e9ee",
        "crop": "a4b3ca b9c6d7 ced8e3 e2e8ed", "earth": "98a6be aebbce c4cfdc d9e1e8", "gold": "a9b6ca bec9d8 d2dbe4 e6ebee",
        "roof": "9eadc6 bac7d8 d5dee7 eef2f3", "road": "9c9fb0 b2b6c4 c9ced8 dde1e6",
    },
}
BARK = ramp("2a1c22 40292a 593a32 74503f 94705a")


class View:
    """The valley outside: colour pixels only, painted from far to near."""

    def __init__(self, season):
        self.name, self.look = season, {k: ramp(v) for k, v in LOOK[season].items()}
        self.img = np.zeros((H, W, 3))

    def lay(self, m, name, v, tidy=2):
        r = self.look[name] if isinstance(name, str) else name
        idx = clean(np.clip(np.floor(v * np.ones((H, W))), 0, len(r) - 1).astype(int), m, tidy)
        self.img[m] = r[idx[m]]


def top_of(pts, rough, seed):
    return door.line([*pts, (640, pts[-1][1])], rough, seed)[None, :]


def crown(v, blobs, name, seed, gaps=0.0):
    """Leaves in rounded clumps, each lit from the upper left."""
    rag, fine = noise2(H, W, 3.2, 3.6, seed), noise2(H, W, 1.7, 1.9, seed + 1)
    for i, (x, y, a, b) in enumerate(blobs):
        u, w = (XX - x) / a, (YY - y) / b
        d = u * u + w * w + 0.3 * rag + 0.12 * fine
        m = (d < 1) & (rag + fine * 0.6 > -1.4 + gaps)
        lit = 2.1 - 1.15 * u - 1.6 * w + 0.7 * rag + 0.55 * fine
        v.lay(m, name, np.clip(lit, 0, 4.9), 2)


def small_tree(v, x, y, size, seed, kind="wood"):
    """A field tree or hedge crown far enough off to be one clump."""
    r = np.random.default_rng(seed)
    if v.name == "winter":
        for _ in range(7):
            a = r.uniform(0.6, 2.5)
            for t in np.arange(0, size * 1.1, 0.5):
                px, py = round(x + math.cos(a) * t * 0.7), round(y - size * 0.4 - math.sin(a) * t * 0.8)
                if 0 <= px < W and 0 <= py < H:
                    v.img[py, px] = BARK[2] if t < size * 0.7 else v.look["wood"][2]
    for j in range(int(size * 0.55)):
        v.img[min(H - 1, int(y - j)), int(np.clip(x, 0, W - 1))] = BARK[1]
    if v.name != "winter":
        blobs = [(x + r.uniform(-0.45, 0.45) * size, y - size * r.uniform(0.7, 1.15), size * r.uniform(0.45, 0.65), size * r.uniform(0.4, 0.55)) for _ in range(3)]
        crown(v, blobs, kind, seed)


def house(v, x, y, w, h, seed, smoke=False):
    """One thatched house of the village: long roof, pale wall, a door or two."""
    s = v.name
    wall = ramp("a48a78 c9b195 e2cfae") if s != "winter" else ramp("8a8494 aba4ac c6bfbf")
    m = (XX >= x) & (XX < x + w) & (YY >= y - h) & (YY < y)
    v.lay(m, wall, np.where(XX < x + w * 0.72, 2.0, 1.0) - (YY > y - 2) * 1.0, 0)
    roof = shape([(x - 2, y - h + 1), (x + 2, y - h * 2.05), (x + w - 3, y - h * 2.1), (x + w + 2, y - h + 1)], False)
    v.lay(roof, "roof", 2.4 - (YY - (y - 2 * h)) / h * 1.3 + 0.7 * noise2(H, W, 2, 5, seed), 1)
    v.img[(YY == int(y - h + 1)) & (XX >= x - 1) & (XX < x + w + 1)] = v.look["roof"][0] * 0.75
    dark = BARK[1]
    for dx in (0.25, 0.62):
        px = int(x + w * dx)
        v.img[int(y - h * 0.62) : int(y - (0 if dx < 0.5 else h * 0.25)), px : px + 2] = dark
    if smoke:
        for k in range(20):
            px, py = x + w * 0.7 + 2.2 * math.sin(k * 0.33) + k * 0.55, int(y - 2.1 * h - k)
            wide, fade = 1 + k // 5, 0.75 * (1 - k / 21)
            here = v.img[py, int(px) : int(px) + wide]
            v.img[py, int(px) : int(px) + wide] = here * (1 - fade) + v.look["cloud"][1] * fade


def field(v, pts, kind, lean, gap, seed):
    """A field in perspective with its rows running up the slope."""
    m = shape(pts, False)
    ys, _ = np.nonzero(m)
    y0, y1 = ys.min(), ys.max()
    depth = np.maximum(YY - y0 + 6, 1) / (y1 - y0 + 6)
    rows = np.mod((XX - lean) / (gap * depth) + 0.25 * noise2(H, W, 9, 14, seed), 1)
    val = 2.0 + 0.7 * noise2(H, W, 4, 18, seed + 1) + 0.8 * (rows < 0.5) - 0.8 * (rows > 0.8)
    v.lay(m, kind, val, 2)


def hedge(v, pts, size, seed):
    """A line of bush and small trees between fields, uneven, with gaps."""
    r = np.random.default_rng(seed)
    p = np.array(pts, float)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = 0.0
    while t < seg[-1]:
        x, y = np.interp(t, seg, p[:, 0]), np.interp(t, seg, p[:, 1])
        a = size * r.uniform(0.6, 1.3)
        if r.random() > 0.14:
            blobs = [(x, y - a * 0.4, a, a * 0.62)]
            crown(v, blobs, "wood", int(seed + t))
        if r.random() < 0.13:
            small_tree(v, x, y, size * r.uniform(2.0, 2.8), int(seed + t * 3))
        t += a * r.uniform(0.9, 1.5)


def valley(season):
    v = View(season)
    snow = season == "winter"
    sky = np.interp(YY, [0, 34, 68, 98, 122, 146], [0.2, 1.2, 2.2, 3.3, 4.3, 5.6]) + 0.4 * noise2(H, W, 7, 74, 40) + 0.15 * noise2(H, W, 3, 25, 41)
    v.lay(EVERY, "sky", sky, 3)
    k = SEASONS.index(season)
    # Its own clouds for every season.
    heaps = [
        [(92, 44, 1.0), (246, 78, 0.6)],
        [(214, 40, 1.15), (40, 86, 0.5)],
        [(60, 60, 0.8), (206, 34, 0.7), (286, 92, 0.5)],
        [(120, 30, 1.5), (268, 58, 1.2), (14, 70, 1.0)],
    ][k]
    for i, (x, y, z) in enumerate(heaps):
        r = np.random.default_rng(50 + 10 * k + i)
        flat = 0.45 if season in ("fall", "winter") else 0.75
        blobs = [(x + dx * z, y - up * z * flat, a * z, a * z * flat) for dx, up, a in ((-34, 2, 13), (-18, 8, 17), (2, 14, 21), (22, 8, 17), (40, 3, 12))]
        rag = noise2(H, W, 5, 8, 60 + 10 * k + i)
        for bx, by, a, b in blobs:
            bx += r.uniform(-4, 4) * z
            u, w = (XX - bx) / a, (YY - by) / b
            m = (u * u + w * w + 0.25 * rag < 1) & (YY < y + 4 * z + 1.5 * rag)
            v.lay(m, "cloud", 2.5 - 0.7 * u - 1.4 * w + 0.6 * rag, 2)
    # The fells north of the valley: one long worn ridge, not a peak.
    top = top_of([(0, 118), (28, 110), (56, 113), (90, 98), (118, 102), (140, 111), (176, 104), (206, 112), (240, 108), (280, 120), (330, 116)], 1.6, 70)
    lean = lambda n: np.take_along_axis(n, (XX + np.round((YY - 90) * 0.9).astype(int)) % W, 1)  # noqa: E731
    face = 1.1 * lean(noise2(H, W, 26, 13, 71)) + 0.6 * lean(noise2(H, W, 9, 7, 72)) + 0.5 * np.gradient(-top[0])[None, :]
    v.lay(YY >= top, "fell", 1.6 + 1.5 * face - 0.02 * (YY - top) + 0.7 * (YY < top + 3), 3)
    for i, (pts, name, seed) in enumerate((
        ([(0, 140), (60, 132), (130, 141), (200, 134), (270, 142), (330, 136)], "far", 80),
        ([(0, 158), (70, 163), (150, 152), (230, 160), (330, 150)], "mid", 90),
    )):
        top = top_of(pts, 1.2, seed)
        m = YY >= top
        v.lay(m, name, 1.9 + 1.0 * noise2(H, W, 4 + i * 2, 36, seed + 1) + 0.9 * np.exp(-(YY - top) / 3) - 0.01 * (YY - top), 3)
        r = np.random.default_rng(seed + 2)
        for _ in range((44, 20)[i]):  # woods along the hills, thick and thin
            x = r.uniform(0, 326)
            if noise1(W, 30, seed + 3)[int(x)] < -0.1:
                continue
            y, a = top[0, int(x)] + r.uniform(-1, 7), r.uniform(2.6, 5.2) * (1 + 0.5 * i)
            crown(v, [(x, y, a, a * 0.75)], "far" if i == 0 and not snow else "wood", int(seed + x))
    # A stream slips through the valley floor.
    water = ramp("4f8fb4 6fa9c6 9cc7d8") if not snow else ramp("8fa3c2 aebfd4 ccd8e4")
    if season == "fall":
        water = ramp("7c8aa4 a8a4ac dcc4a4")
    bed = np.array([(340, 172, 1.2), (326, 173, 1.3), (296, 176, 1.5), (262, 175, 1.7), (238, 178, 2.0), (228, 184, 2.4), (240, 190, 2.9), (272, 192, 3.3), (302, 196, 3.8), (330, 203, 4.4), (350, 207, 5)], float)
    wet = np.zeros((H, W), bool)
    for i in range(1, len(bed) - 2):
        for q in np.linspace(0, 1, 60):
            c = 0.5 * (2 * bed[i] + (bed[i + 1] - bed[i - 1]) * q + (2 * bed[i - 1] - 5 * bed[i] + 4 * bed[i + 1] - bed[i + 2]) * q**2 + (3 * bed[i] - bed[i - 1] - 3 * bed[i + 1] + bed[i + 2]) * q**3)
            wet |= np.hypot((XX - c[0]) * 0.42, YY - c[1]) < c[2] * 0.62
    v.img[kit.move(wet, -1, 0) & ~wet] = v.look["mid"][0]
    v.lay(wet, water, 1.5 + 1.1 * noise2(H, W, 1.6, 9, 95), 1)
    # The village, no two roofs on a line.
    for x, y, w, h, seed, sm in ((150, 176, 15, 6, 100, False), (176, 182, 17, 7, 101, True), (128, 187, 18, 7, 102, False), (198, 173, 13, 5.5, 103, False), (158, 194, 21, 8, 104, True), (104, 180, 14, 6, 105, False), (196, 200, 18, 7.5, 106, False)):
        house(v, x, y, w, h, seed, sm)
    for x, y, a in ((144, 191, 9), (185, 192, 7), (120, 176, 8), (216, 178, 8), (96, 190, 9), (222, 200, 8), (190, 172, 6)):
        small_tree(v, x, y, a, int(x * 3 + y))
    # The near slope and its fields.
    top = top_of([(0, 196), (60, 203), (120, 210), (190, 214), (260, 212), (330, 207)], 1.0, 110)
    m = YY >= top
    v.lay(m, "mid", 2.2 + 1.1 * noise2(H, W, 6, 44, 111) + 0.6 * noise2(H, W, 3, 14, 112), 3)
    kinds = {"spring": ("earth", "crop", "gold", "earth"), "summer": ("gold", "crop", "earth", "gold"), "fall": ("gold", "earth", "crop", "earth"), "winter": ("earth", "crop", "gold", "crop")}[season]
    field(v, [(18, 211), (86, 215), (74, 243), (-6, 238)], kinds[0], 60, 6, 120)
    field(v, [(96, 216), (164, 219), (158, 247), (84, 244)], kinds[1], 130, 7, 122)
    field(v, [(212, 220), (292, 217), (330, 246), (226, 250)], kinds[2], 240, 7, 124)
    field(v, [(196, 262), (330, 256), (330, 300), (206, 306)], kinds[3], 250, 9, 126)
    if season == "fall":  # pumpkins left in the near field, and stooks in the first
        r = np.random.default_rng(127)
        for _ in range(20):
            x, y = r.uniform(212, 322), r.uniform(264, 298)
            q = np.hypot((XX - x) / 3.2, (YY - y) / 2.4)
            v.lay(q <= 1, ramp("8a3a1c c2621f e58a2e f6b04c"), 2.4 - (XX - x) * 0.35 - (YY - y) * 0.6, 0)
    if season in ("summer", "fall"):
        for x, y in ((24, 224), (44, 219), (58, 231), (34, 235), (66, 221)) if season == "fall" else ():
            m = shape([(x - 4, y + 4), (x, y - 5), (x + 4, y + 4)], False)
            v.lay(m, ramp("8a6428 b98c3c dcb458"), 1.6 - (XX - x) * 0.3, 0)
    # The road goes down to the houses and is worn.
    road = [(178, 366, 26), (186, 330, 19), (188, 300, 12), (180, 274, 8), (170, 252, 5.4), (178, 232, 3.6), (186, 218, 2.4), (182, 206, 1.6)]
    near = np.full((H, W), 9.0)
    for (ax, ay, aw), (bx, by, bw) in zip(road, road[1:]):
        t = np.clip((ay - YY) / (ay - by), 0, 1)
        q = t * t * (3 - 2 * t) * 0.6 + t * 0.4
        d = np.abs(XX - (ax + (bx - ax) * q)) / (aw + (bw - aw) * t)
        near = np.where((YY <= ay) & (YY >= by), np.minimum(near, d), near)
    lane = near < 1 + 0.1 * noise2(H, W, 5, 9, 130)
    val = 2.3 + 0.75 * noise2(H, W, 7, 5, 131) - 1.2 * (np.abs(near - 0.5) < 0.12) - 1.0 * (near > 0.86)
    v.lay(lane, "road", val, 2)
    mid = (near < 0.2) & (YY > 250) & (noise2(H, W, 3, 5, 132) > -0.2)
    v.lay(mid, "near", 2.4 + noise2(H, W, 2, 4, 133), 1)
    hedge(v, [(0, 206), (50, 212), (90, 215)], 3.0, 140)
    hedge(v, [(90, 216), (82, 232), (76, 246)], 3.4, 141)
    hedge(v, [(0, 242), (40, 243), (78, 248), (120, 250), (158, 250)], 4.6, 142)
    hedge(v, [(204, 218), (216, 236), (222, 254)], 3.6, 143)
    hedge(v, [(200, 258), (250, 253), (330, 249)], 4.8, 144)
    # The bank by the door: long grass or snow, with a few flowers in their time.
    top = top_of([(0, 300), (60, 306), (120, 316), (150, 334), (170, 362), (190, 362), (222, 330), (262, 312), (330, 304)], 1.6, 150)
    bank = YY >= top
    v.lay(bank, "near", 1.6 + 0.9 * noise2(H, W, 4, 13, 151) + 1.4 * np.exp(-(YY - top) / 4) - 0.02 * (YY - top), 2)
    r = np.random.default_rng(152)
    for _ in range(260 if not snow else 26):
        x, y = r.uniform(0, 328), r.uniform(0, 60)
        y = top[0, int(x)] + y
        if y > 362:
            continue
        tall, lean = r.uniform(4, 10), r.uniform(-0.3, 0.5)
        for j in range(int(tall)):
            px, py = int(x + lean * j * j / tall), int(y - j)
            if 0 <= px < W and 0 <= py < H:
                c = v.look["near"][min(4, 1 + int(4 * j / tall))] if not snow else ramp("6b6470 8d8488")[int(j > tall / 2)]
                v.img[py, px] = c
    if season in ("spring", "summer"):
        hues = ("fff3c8", "f6d24e", "f6d24e") if season == "spring" else ("d8483c", "f2efe0", "7a7fd0")
        for _ in range(34):
            x = r.uniform(4, 326)
            y = top[0, int(x)] + abs(r.normal(4, 11))
            if y < 356:
                c = rgb(hues[int(r.integers(0, 3))])
                for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    v.img[int(y) + dy, int(x) + dx] = c
    apple_tree(v)
    return v.img


def apple_tree(v):
    """The old apple tree outside the door, which tells the time of year."""
    limbs = [
        [(44, 322, 9), (47, 290, 7), (43, 262, 6.4), (50, 236, 5.6)],
        [(42, 306, 7), (36, 319, 5), (27, 327, 2)],
        [(46, 304, 7), (54, 319, 5), (64, 327, 2)],
        [(45, 258, 5), (26, 232, 3.8), (12, 206, 2.8), (6, 180, 1.8)],
        [(50, 238, 5), (62, 212, 3.8), (60, 184, 2.8), (68, 156, 1.6)],
        [(56, 226, 3.6), (82, 206, 2.8), (100, 184, 1.8), (118, 176, 1.0)],
        [(26, 232, 2.8), (32, 204, 2.2), (28, 176, 1.4)],
        [(62, 200, 2.4), (82, 176, 1.6), (88, 156, 1.0)],
        [(12, 206, 2.2), (-6, 196, 1.6)],
        [(60, 184, 2), (46, 162, 1.2), (44, 146, 0.8)],
        [(84, 205, 1.8), (104, 208, 1.2), (120, 218, 0.8)],
    ]
    r = np.random.default_rng(160)
    if v.name == "winter":
        for pts in list(limbs[3:]):
            x, y, w = pts[-1]
            for _ in range(5):
                a, far = r.uniform(0.3, 2.8), r.uniform(9, 20)
                limbs.append([(x, y, max(0.7, w * 0.6)), (x + math.cos(a) * far * 0.6, y - math.sin(a) * far * 0.5, 0.6), (x + math.cos(a) * far, y - math.sin(a) * far * 0.8 - 3, 0.5)])
    bark = np.zeros((H, W), bool)
    for pts in limbs:
        for (ax, ay, aw), (bx, by, bw) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((XX - ax) * dx + (YY - ay) * dy) / (dx * dx + dy * dy), 0, 1)
            w = aw + (bw - aw) * t
            side = ((XX - ax - dx * t) * -dy + (YY - ay - dy * t) * dx) / math.hypot(dx, dy)
            m = np.hypot(XX - ax - dx * t, YY - ay - dy * t) <= w
            grain = noise2(H, W, 9, 2.2, 161)
            v.lay(m, BARK, 1.9 - side / np.maximum(w, 1) * 1.4 + 0.9 * grain, 1)
            bark |= m
    if v.name == "winter":
        lit = bark & ~kit.move(bark, 1, 0)
        thick = lit & (noise2(H, W, 4, 7, 162) > -0.45)
        v.img[thick] = v.look["leaf"][4]
        v.img[kit.move(thick, 1, 0) & bark & kit.move(bark, 2, 0)] = v.look["leaf"][2]
    else:
        blobs = [(-2, 190, 20, 16), (14, 168, 22, 17), (108, 190, 17, 12), (92, 172, 21, 15), (118, 214, 11, 8), (72, 190, 20, 13), (34, 194, 21, 13), (44, 150, 24, 17), (74, 154, 25, 17), (22, 210, 14, 9), (58, 170, 21, 14)]
        if v.name == "fall":
            blobs = [b for i, b in enumerate(blobs) if i not in (4, 9)]
        crown(v, blobs, "leaf", 163, {"spring": 0.55, "summer": 0.25, "fall": 0.6}[v.name])
        if v.name != "spring":
            for x, y in ((10, 178), (30, 200), (48, 164), (70, 178), (92, 184), (104, 196), (58, 190), (22, 162), (84, 158), (112, 184)):
                c = ramp("8a2a24 c23c30 ee7a5c") if v.name == "fall" else ramp("5d8a36 86ae48 b4cc6c")
                q = np.hypot(XX - x, YY - y)
                v.lay(q <= 2.2, c, 1.6 - (XX - x) * 0.5 - (YY - y) * 0.6, 0)
    # Grass stands before its foot.
    if v.name != "winter":
        foot = YY > 325 + 1.6 * noise1(W, 5, 164)[None, :] - np.abs(XX - 46) * 0.12
        v.lay(foot & (YY < 340) & (XX > 14) & (XX < 76), "near", 1.5 + 0.9 * noise2(H, W, 4, 13, 151))
        for _ in range(26):
            x, tall = r.uniform(24, 68), r.uniform(3, 8)
            for j in range(int(tall)):
                v.img[int(329 + abs(x - 46) * 0.05 - j), int(x + 0.3 * j * j / tall)] = v.look["near"][min(3, 1 + int(3 * j / tall))]
    # What it has dropped.
    if v.name in ("spring", "fall"):
        for _ in range(46):
            x, y = r.uniform(2, 126), r.uniform(312, 346)
            c = v.look["leaf"][int(r.integers(2, 5))]
            v.img[int(y), int(x) : int(x) + 2] = c
    if v.name == "winter":
        m = shape([(14, 330), (24, 321), (36, 317), (44, 320), (56, 316), (68, 322), (82, 331), (46, 334)])
        v.lay(m, "leaf", 4.6 - (YY - 312) * 0.12, 1)


# ---------------------------------------------------------------- the post and the room


def edge_left(y):
    """Where the post's outer corner stands at each row."""
    return 312 - y * 0.020 + 1.3 * noise1(H, 37, 200)[np.clip(y, 0, H - 1).astype(int)]


def edge_front(y):
    return 349 - y * 0.030 + 1.5 * noise1(H, 29, 201)[np.clip(y, 0, H - 1).astype(int)] + 0.6 * noise1(H, 6, 202)[np.clip(y, 0, H - 1).astype(int)]


def edge_right(y):
    return 497 + y * 0.018 + 1.2 * noise1(H, 43, 203)[np.clip(y, 0, H - 1).astype(int)]


KNOTS = [(462, 214, 9, 15), (392, 316, 7, 11), (474, 52, 6, 10)]


def draw_post(s):
    """One squared oak, five hundred years dry: long checks, two knots, corners rubbed round."""
    a, b, c = edge_left(YY), edge_front(YY), edge_right(YY)
    front, side = (XX >= b) & (XX < c), (XX >= a) & (XX < b)
    # The grain runs upright and parts round the knots.
    bend = XX.astype(float)
    ring = np.zeros((H, W))
    for x, y, rx, ry in KNOTS:
        q = np.hypot((XX - x) / rx, (YY - y) / ry)
        bend += np.sign(XX - x) * -rx * 0.9 * np.exp(-((np.maximum(q - 0.6, 0) / 1.1) ** 2)) * np.exp(-(((XX - x) / (rx * 4)) ** 2)) * 1.0
        ring = np.where(q < 1.25, np.sin(q * 11), ring)
    bend += 2.2 * noise2(H, W, 70, 40, 204)
    u = (bend * 3).astype(int).clip(0, W * 3 - 1)

    def grain(wide, tall, seed):
        g = noise2(H, W * 3, tall, wide * 3, seed)
        return g[YY, u]

    g = 0.9 * grain(2.6, 74, 205) + 0.7 * grain(6, 120, 206) + 0.45 * grain(1.3, 30, 207)
    t = np.where(np.abs(g) > 0.35, np.sign(g) * 0.7, 0) + np.where(np.abs(g) > 0.85, np.sign(g) * 0.7, 0)
    # Adze marks: shallow scoops down the face.
    scoop = np.sin(YY / 7.5 + 2.2 * noise2(H, W, 50, 60, 208)) * noise2(H, W, 40, 34, 209)
    t = t + np.where(scoop > 0.42, 0.5, 0) - np.where(scoop < -0.42, 0.5, 0)
    s.ground, s.who = 360, 1
    zf, zs = np.dstack([XX, 360 - YY, 0 * XX + 60]).astype(float), np.dstack([0 * XX + 330, 360 - YY, 60 - (b - XX) * 1.6]).astype(float)
    s.shadow(front | side, 9, 4, 1.8, 3)
    round_l, round_r = np.clip(1 - (XX - b) / 7, 0, 1), np.clip(1 - (c - XX) / 6, 0, 1)
    nx = -0.75 * round_l + 0.7 * round_r + 0.10 * g
    n = np.dstack([nx - 0.12, 0 * XX + 0.05, np.sqrt(np.clip(1 - nx**2, 0.1, 1))])
    s.lay(front, "wood", t, n, zf)
    s.lay(side, "wood", 0.8 * t + 0.2, (-0.94, 0.05, 0.33), zs)
    s.tone[side & (XX > b - 2)] += 0.9
    s.tone[side & (XX < a + 1.5)] += 0.8
    s.tone[front & (XX > c - 2)] -= 1.6
    for x, y, rx, ry in KNOTS:
        q = np.hypot((XX - x) / rx, (YY - y) / ry)
        s.tone[front & (q < 1)] = -0.6 + 0.9 * ring[front & (q < 1)]
        s.tone[front & (q < 0.34)] = -2.6
        s.tone[front & (q >= 1) & (q < 1.16)] = -1.7
    # Checks: long cracks that follow the grain, a lit lip on the side away from the door.
    r = np.random.default_rng(210)
    for x, y0, far, wide in ((431, -4, 96, 2), (446, 128, 120, 2), (368, 232, 134, 2), (484, 254, 110, 1), (412, 178, 60, 1), (377, 12, 66, 1), (459, 292, 70, 1)):
        px = float(x)
        for i in range(far):
            y = y0 + i
            px += r.choice([0, 0, 0, 0, 0.5, -0.5])
            half = wide if far * 0.12 < i < far * 0.8 else 1
            if 0 <= y < H:
                for d in range(half):
                    s.tone[y, int(px) + d] = -3.4
                s.tone[y, int(px) + half] += 1.3
    for y0, far in ((60, 70), (210, 118)):  # one down the reveal as well
        px = 330.0
        for i in range(far):
            px += r.choice([0, 0, 0, 0.5, -0.5])
            s.tone[y0 + i, int(px)] = -2.6
    # Two pegs hold an old joint.
    for x, y in ((402, 26), (470, 118)):
        q = np.hypot(XX - x, YY - y)
        s.tone[q < 4.6] = -2.0
        s.tone[q < 3.6] = 0.8
        s.tone[(q < 3.6) & (XX + YY < x + y - 2)] = 1.6
        s.tone[(q < 1.2)] = -0.4


def draw_room(s):
    kit.BACK = 360
    door.mat[:] = 0
    m = XX >= 480
    door.fill(m, door.COB, 3.0 + 0.6 * noise2(H, W, 20, 32, 220) + 0.4 * noise2(H, W, 7, 11, 221))
    for path in ([(612, 190), (607, 203), (613, 214), (608, 228)], [(607, 203), (599, 209)], [(524, 18), (529, 30), (524, 41)]):
        for x, y in trace(path):
            door.lvl[y, x] = 1
            door.lvl[y, x + 1] = 4
    kit.borrow(s, m, HOUSE)
    timber(s, [(480, 238), (640, 240), (640, 256), (480, 254)], 222, 6, 2, "x", cast=(0, 4, 1.0))
    # The hat on its peg, as somebody left it five hundred years of evenings.
    s.who, s.ground = 2, 360
    timber(s, [(520, 46), (640, 44), (640, 60), (520, 61)], 223, 8, 2, "x", cast=(3, 5, 1.1))
    for x in (570, 632):
        s.limb([(x, 53, 3.6), (x, 53.1, 3.6)], "wood", 0.4, cast=(1, 3, 0.8))
        s.limb([(x, 55, 3.0), (x + 1, 62, 3.4)], "wood", 1.0)
    x, y = 571, 111
    brim = [(x - 43, y + 2), (x - 36, y - 27), (x - 16, y - 45), (x + 8, y - 47), (x + 32, y - 33), (x + 44, y - 6), (x + 40, y + 25), (x + 22, y + 46), (x - 4, y + 52), (x - 28, y + 38)]
    b = s.part(brim, "straw", 1.0, 9, [([(x - 30, y - 24), (x - 38, y + 8), (x - 20, y + 36)], 5, 3), ([(x + 26, y - 30), (x + 36, y + 6), (x + 16, y + 42)], 5, -3)], cast=(9, 11, 1.7, 2))
    s.pos[b, 2] = 26
    q = np.hypot((XX - x) / 43, (YY - y - 2) / 49) + 0.012 * noise2(H, W, 6, 6, 224)
    a = np.arctan2(YY - y, XX - x)
    for rad in np.arange(0.6, 1.0, 0.115):  # the plait goes round, and shows its weave
        s.tone[b & (np.abs(q - rad) < 0.011)] -= 0.7
        s.tone[b & (np.abs(q - rad - 0.045) < 0.013) & (np.sin(a * 38 + rad * 90) > 0.45)] += 0.7
    for pts in ([(x + 40, y + 24), (x + 45, y + 27)], [(x - 27, y + 38), (x - 31, y + 43)], [(x - 41, y - 6), (x - 46, y - 8)]):
        s.ink(pts, "straw", 0.6)
    # The crown stands out toward us and hangs a little low.
    x, y = x + 3, y + 6
    q = np.hypot((XX - x) / 24, (YY - y) / 27)
    s.shadow(q < 1, 9, 9, 1.9, 1)
    k = s.part([(x - 24, y), (x - 19, y - 19), (x, y - 27), (x + 19, y - 19), (x + 24, y), (x + 19, y + 19), (x, y + 27), (x - 19, y + 19)], "straw", 0.5, 9)
    s.pos[k, 2] = 44
    near = np.hypot((XX - x - 3) / 18.5, (YY - y - 3) / 21)  # the flat top, nearer and lower
    s.mat[k & (near > 1.04)] = NAMES["wine"]
    s.tone[k & (np.abs(near - 1.02) < 0.05)] -= 1.0
    s.tone[near < 0.97] = 1.1
    s.nrm[near < 0.97] = (-0.12, 0.1, 0.98)
    s.tone[(near < 0.97) & (near > 0.84) & (XX + YY < x + y)] += 0.7
    for rad in (0.36, 0.66):
        s.tone[(np.abs(near - rad) < 0.04) & (np.sin(np.arctan2(YY - y - 3, XX - x - 3) * 9 + rad * 20) > -0.5)] -= 0.6
    # The small table, and the place laid for whoever is still on the road.
    s.who = 3
    top = [(520, 292), (640, 288), (640, 332), (506, 336)]
    m = shape(top, False)
    s.shadow(m, 0, 8, 1.3, 2)
    timber(s, top, 230, 40, 2, "x", (0, 0.85, 0.3))
    for p in ([(516, 303), (640, 300)], [(511, 318), (640, 315)]):
        s.stroke(p, -1.8)
        s.stroke([(px, py + 1) for px, py in p], 0.5)
    timber(s, [(505, 336), (640, 332), (640, 343), (506, 347)], 231, 60, 2, "x")
    timber(s, [(520, 346), (534, 346), (534, 360), (520, 360)], 232, 56, 2)
    s.dull[(YY > 346) & (XX > 508) & (s.own != 1) & ((XX < 520) | (XX > 534))] = 2.2
    plate(s, 580, 312, 37, 12.5)
    # A folded cloth and a spoon to its left, a mug behind.
    s.part([(520, 311), (536, 307), (541, 318), (526, 323)], "linen", 0.4, 2, [([(523, 316), (539, 312)], 1, -1.2)], smooth=False, cast=(2, 3, 1.0))
    s.ink([(521, 313), (537, 309)], "slate", 0.6)
    s.limb([(526, 322, 1.0), (533, 307, 1.0)], "silver", 0.4, cast=(1, 2, 0.7))
    s.part([(530, 308), (532, 301), (536, 299), (538, 303), (535, 309)], "silver", 0.8, 3)
    s.part([(612, 268), (632, 268), (634, 294), (628, 298), (616, 298), (610, 294)], "slate", 0.4, 11, smooth=False, cast=(5, 4, 1.3))
    s.lay(np.hypot((XX - 622) / 10.5, (YY - 268) / 3.4) <= 1, "slate", 1.2, (0, 0.8, 0.5))
    s.lay(np.hypot((XX - 622) / 8.6, (YY - 268) / 2.3) <= 1, "slate", -2.2, (0, 0.8, 0.5))
    s.ink([(610, 279), (617, 281), (627, 281), (633, 279)], "linen", 0.4)
    s.limb([(633, 274, 1.8), (641, 278, 1.8), (640, 288, 1.8), (633, 291, 1.8)], "slate", 0)


def plate(s, x, y, rx, ry):
    q = np.hypot((XX - x) / rx, (YY - y) / ry)
    low = np.hypot((XX - x) / (rx * 0.97), (YY - y - 3) / ry) <= 1
    s.shadow(low, 3, 4, 1.5, 2)
    s.lay(low, "clay", -1.2, (0, 0.1, 1))
    n = np.dstack([-(XX - x) / rx * 0.5, 0.8 - (YY - y) / ry * 0.25, 0 * XX + 0.5])
    s.lay(q <= 1, "cream", 0.2, n)
    s.tone[(q <= 1) & (q > 0.94)] += 0.9
    s.tone[(np.abs(q - 0.68) < 0.045)] -= 1.3
    s.tone[(q < 0.62) & (YY > y)] += 0.5
    s.mat[(np.abs(q - 0.83) < 0.035)] = NAMES["slate"]


TINT = {"spring": (0.99, 1.0, 0.98), "summer": (1.07, 1.02, 0.88), "fall": (1.09, 0.95, 0.8), "winter": (0.84, 0.93, 1.1)}
POWER = {"spring": 1.0, "summer": 1.15, "fall": 0.98, "winter": 0.92}


def shade(s, season):
    """Daylight rakes in from the door on the left; the room keeps a little of its own."""
    n, p = s.nrm, s.pos
    day = 1.0 * toward(p, (120, 230, 250), 330, 0.12, n) * (1 - 0.7 * s.sunless)
    day += 0.42 * np.clip(-n[:, :, 0], 0, 1) * (s.own == 1)
    day = day * POWER[season] * np.interp(XX, [340, 420, 520, 640], [1.05, 0.86, 0.72, 0.5])
    room = 0.15 + 0.05 * n[:, :, 1] + 0.03 * n[:, :, 2]
    total = (day + room) * (1 - 0.24 * s.dull)
    total = total * np.interp(YY, [0, 60, 300, 360], [0.84, 1, 1, 0.84])
    skin = 0.8 * (s.own == 9)
    level = skin + 7.5 * np.power(np.maximum(total, 0), 0.62) - 0.5 + s.tone + 0.1 * noise2(H, W, 9, 13, 240)
    idx = clean(np.clip(np.floor(level), 0, kit.STEPS - 1).astype(int), s.own != 9, 2)
    warm = {"spring": 2, "summer": 3, "fall": 3, "winter": 1}[season]
    out = np.array(kit.RAMPS)[s.mat, warm, idx] * np.array(TINT[season])
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def build():
    s = kit.Scene()
    draw_room(s)
    draw_post(s)
    return s


def picture(s, season):
    out = shade(s, season).astype(float)
    outside = XX < edge_left(YY)
    out[outside] = valley(season)[outside]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the cuts

CUT_TOP, CUT_LOW, CELLS = 96, 352, 5


def cut_places():
    """Every cut from the lowest up: rows of three to five, no hand quite like another."""
    r = np.random.default_rng(300)
    out, y, k = [], CUT_LOW, 0
    while y > CUT_TOP:
        # Each keeper had his own way: where he began, how long, how steep, how close.
        if k % 9 == 0:
            start, long, steep, gap, step = r.uniform(357, 366), r.uniform(12, 19), r.uniform(-0.2, 0.2), r.uniform(5, 9), r.uniform(4.6, 6.4)
        x = start + r.uniform(-3, 5)
        while x < 488:
            far = long * r.uniform(0.8, 1.15)
            if x + far > 493:
                break
            clear = all(math.hypot((x + far / 2 - a) / (rx + far / 2 + 1), (y - b) / (ry + 1)) > 1 for a, b, rx, ry in KNOTS)
            if clear and r.random() > 0.06:
                out.append((x, y + r.uniform(-0.8, 0.8), far, steep + r.uniform(-0.06, 0.06)))
            x += far + gap * r.uniform(0.8, 1.3)
        y -= step + (2.5 if k % 9 == 8 else 0)
        k += 1
    return out


def cut_cell(cuts, upto):
    """All cuts up to a height. The lowest are worn shallow and dark, the last few are fresh."""
    px = np.zeros((H, W, 4))
    show = [c for c in cuts if c[1] > upto]
    n = len(show) + (upto <= CUT_TOP + 1)  # the newest one is made by the hand, see newest_cell
    return cut_pixels(px, show, n)


def newest_cell(part):
    """The one cut under the knife: half of its length, then the whole."""
    x, y, far, steep = NEWEST
    return cut_pixels(np.zeros((H, W, 4)), [(x, y, far * part, steep)], 1)


def cut_pixels(px, show, n):
    for i, (x, y, far, steep) in enumerate(show):
        fresh = max(0.0, 1 - (n - 1 - i) / 16)
        old = min(1.0, (n - 1 - i) / 230)
        for j in range(round(far)):
            t = (j + 0.5) / far
            cx, cy = round(x + j), y + steep * j
            deep = math.sin(math.pi * min(1, t * 1.5 if t < 0.5 else 0.75 + (t - 0.5) * 0.5))  # bites in at the left
            top = round(cy)
            dark, lip = 214 - 84 * old, 150 - 96 * old
            put = lambda yy, c, al: 0 <= yy < H and px.__setitem__((yy, cx), (*c, al))  # noqa: E731,B023
            if fresh > 0:
                pale = (np.array(rgb("e9c78c")) * fresh + np.array(rgb("6a3c28")) * (1 - fresh)).tolist()
                put(top - 1, rgb("3a1c1a"), 225 if deep > 0.4 else 120)
                put(top, pale, 240)
                if deep > 0.55:
                    put(top + 1, pale, 235)
                put(top + 1 + (deep > 0.55), rgb("fbe3b0"), 70 + 110 * fresh)
            else:
                put(top, rgb("1f0d14"), dark * (0.7 + 0.3 * deep))
                if deep > 0.4:
                    put(top + 1, rgb("2a1216"), dark * 0.62)
                put(top + 1 + (deep > 0.4), rgb("f0c98c"), lip * 0.6)
    return np.clip(np.round(px), 0, 255).astype(np.uint8)


NEWEST = (360.0, 97.0, 17.0, 0.05)

# ---------------------------------------------------------------- the hand


def hand_cell(k):
    """An arm reaching up from the left, the knife's edge in the newest cut."""
    s = kit.Scene()
    s.ground, s.who = 360, 9
    dx, dy = ((0, 0), (5, 1))[k]

    def p(pts):
        return [(x + dx, y + dy, *more) for x, y, *more in pts]

    # Sleeve, pushed up in thick rolls, and the bare forearm.
    s.limb([(214 + dx * 0.4, 382, 33), (252 + dx * 0.6, 292, 27), (276 + dx * 0.8, 236, 21)], "teal", 0.2, [([(202, 336), (240, 330), (276, 300)], 4, -13), ([(204, 326), (240, 319), (272, 290)], 4.5, 11), ([(292, 268), (262, 276), (232, 306)], 3.6, -12), ([(294, 258), (262, 266), (236, 292)], 4, 10), ([(246, 252), (270, 254), (290, 246)], 3, -9), ([(286, 316), (262, 330), (240, 358)], 4.5, -12)])
    s.limb(p([(276, 214, 13.5), (296, 168, 11), (309, 137, 8.6)]), "tan", 0.0, [(p([(288, 210), (310, 150)]), 4, -2.4), (p([(276, 200), (300, 146)]), 4, 1.6)])
    s.limb([(258 + dx, 224, 7.5), (294 + dx, 240, 7.5)], "teal", 0.9, [([(262 + dx, 226), (292 + dx, 239)], 1.6, -2)], cast=(1, -3, 0.8))
    s.limb([(262 + dx, 214, 6), (296 + dx, 229, 6)], "teal", 0.5, cast=(1, -3, 0.9))
    # The knife: a short worn blade in a plain wooden grip.
    blade = p([(346, 104), (366, 94.5), (374, 93), (371, 98), (349, 111)])
    s.part(blade, "silver", 0.9, 4, smooth=False, rim=0.4)
    s.stroke(p([(349, 110), (371, 98)]), 2.4)
    s.stroke(p([(347, 104), (367, 95)]), -1.0)
    s.limb(p([(306, 126, 5), (330, 115, 5.2), (347, 107, 4.4)]), "wood", 0.8)
    s.limb(p([(343, 106, 4.6), (344, 112, 4.2)]), "iron", 1.6)
    # The fist: the back of the hand below, four fingers over the grip, the thumb along it.
    s.part(p([(302, 143), (300, 130), (306, 120), (318, 113), (331, 111), (339, 117), (339, 128), (331, 138), (320, 146), (309, 149)]), "tan", 0.2, 12, [(p([(312, 146), (320, 126)]), 3, -2), (p([(304, 134), (314, 120)]), 3, 2)], rim=0.3)
    for j in range(4):
        x, y = 337 - j * 7.0, 111 + j * 3.6
        base, knuckle, tip = (x - 1.5, y - 5.5 + j * 0.3), (x + 3.4, y + 3.5), (x - 1.4, y + 11.5 - j * 0.6)
        s.limb(p([(*base, 3.7), (*knuckle, 4.1), (*tip, 3.4)]), "tan", 0.65 - (j % 2) * 0.35, rim=1.0, cast=(-1, 2, 0.8))
        s.stroke(p([(knuckle[0] - 1.6, knuckle[1] - 0.6), (knuckle[0] + 1.6, knuckle[1] + 0.8)]), -0.9)
    s.limb(p([(311, 119, 5.4), (324, 107, 4.7), (338, 101.5, 3.8)]), "tan", 1.0, rim=1.0, cast=(1, 3, 0.9))
    s.stroke(p([(323, 105), (325, 109)]), -1.0)
    s.part(p([(335, 98.6), (340, 98.2), (341.4, 101), (337, 102.4)]), "tan", 1.9, 2, rim=0.2)
    m = s.own == 9
    pic = shade(s, "spring")
    if k == 1:  # a curl of oak comes away
        for i, (x, y) in enumerate(((377, 100), (379, 101), (381, 103), (381, 105), (379, 106), (378, 104), (380, 103))):
            pic[y, x] = rgb(("f3d8a2", "e2bd80", "c4955c")[i % 3])
            m[y, x] = True
    return np.dstack([pic, m * 255]).astype(np.uint8)


# ---------------------------------------------------------------- files


def main():
    names = [f"notches-{k}.png" for k in (*SEASONS, "cuts", "newest", "hand")] + ["notches.json"]
    draft = "--draft" in sys.argv
    if not draft and any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    s = build()
    pics = [picture(s, k) for k in SEASONS]
    cuts = cut_places()
    tops = [CUT_LOW - (CUT_LOW - CUT_TOP) * (i + 1) / CELLS for i in range(CELLS)]
    cells = [cut_cell(cuts, t) for t in tops]
    newest = [newest_cell(k) for k in (0.5, 1.0)]
    hands = [hand_cell(k) for k in range(2)]
    if draft:
        sheet = Image.new("RGB", (W * 2, H * 2))
        for i, p in enumerate(pics):
            im = Image.fromarray(p).convert("RGBA")
            im.alpha_composite(Image.fromarray(cells[(1, 2, 4, 4)[i]]))
            if i >= 2:
                im.alpha_composite(Image.fromarray(newest[i - 2]))
                im.alpha_composite(Image.fromarray(hands[i - 2]))
            sheet.paste(im.convert("RGB"), (i % 2 * W, i // 2 * H))
        sheet.save(sys.argv[sys.argv.index("--draft") + 1])
        return
    for k, p in zip(SEASONS, pics):
        Image.fromarray(p).save(OUT / f"notches-{k}.png")
    info = {"pictures": [f"notches-{k}.png" for k in SEASONS], "note": "Fade through the four pictures twice. Lay the cuts over them, then the hand. The cuts are soft: blend, do not cut."}
    for name, sheet, more in (
        ("cuts", cells, {"tops": [round(t) for t in tops], "many": [sum(c[1] > t for c in cuts) for t in tops], "between": "to let the cuts climb smoothly, show the next cell only below a line that rises from one top to the next"}),
        ("newest", newest, {"names": ["half cut", "whole cut"], "note": "Over the last cell of the cuts and under the hand. Nothing until the hand is there; half with its first stroke (hand cell 1), whole with its second; then it stays."}),
        ("hand", hands, {"order": [0, 1, 0, 1], "fps": 3, "with": "the last cell of the cuts", "newest": [int(NEWEST[0]), int(NEWEST[1])]}),
    ):
        some = np.max([c[:, :, 3] for c in (*sheet, *(newest if name == "cuts" else ()))], 0) > 0
        ys, xs = np.nonzero(some)
        x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
        kit.strip([Image.fromarray(c[y0:y1, x0:x1]) for c in sheet], OUT / f"notches-{name}.png")
        info[name] = {"file": f"notches-{name}.png", "cell": [x1 - x0, y1 - y0], "x": x0, "y": y0, "cells": len(sheet), **more}
    (OUT / "notches.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()

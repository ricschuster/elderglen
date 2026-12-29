"""Paint shot `doorsill` of the story film (note 151), in the title picture's style.

Writes art-source/film/pictures/doorsill.png (unlit), doorsill-lit.png (the same pixels in the lamp's
light) and road-lamp.png (4 cells of 48x80: unlit, then three flames). Refuses to
overwrite them unless given --force.

Every pixel is first a material and a step on that material's ramp, with the way its
edge faces. The night picture looks the step up in the night ramp; the lit picture
moves it along a warm ramp by the band of lamplight it stands in, so the two pictures
always line up and are the same outside the pool.
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
from title_common import bayer, clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
LAMP = (392, 292)  # the flame; the lamp's foot stands at (392, 312)
YY, XX = np.mgrid[0:H, 0:W]
BAY = bayer(H, W)


def ramp(text):
    return [rgb(c) for c in text.split()]


SKY = ramp("0c0f27 11153a 181d49 212757 2d3266 323869")
FELLS = ramp("20264f 283060 3a4377")
LAND = [
    ramp("1b2549 223056 2c3d62"),
    ramp("151f3f 1b2b4b 253a57"),
    ramp("101a33 15263f 1e354b"),
]
STREAM = ramp("2d3a66 414a78")
FAR_TRACK = rgb("2b2f4e")

# Night ramps by material, dark to light.
STONE, COB, WOOD, THATCH, GRASS, PATH, VOID, IRON = range(1, 9)
NIGHT = {
    STONE: ramp("0d1022 191c35 272b47 373c5a 4a4f6e 636885"),
    COB: ramp("15162f 262847 373a5c 484b6f 5a5d82 6f7194"),
    WOOD: ramp("0a0a19 151328 221c35 312843 433752 584a63"),
    THATCH: ramp("0b0b1b 17152b 25203a 372f4a 4b415a 63576c"),
    GRASS: ramp("07101f 0b1a2b 112738 193746 264a55 3a6065"),
    PATH: ramp("111429 1d2039 2b2d4a 3b3c5b 4c4c6c 5f5e7d"),
    VOID: ramp("06060f 0a0a18 10101f 171629 201d33 2a2540"),
    IRON: ramp("07080f 10121f 1c1f30 2c3045 42475d 5d6278"),
}
# Warm ramps: the home palette's stone, limewash, bark, thatch, lawn and dirt under lamplight.
GLOW = {
    STONE: ramp("140f1e 2a1f2c 443235 654a3c 8a6643 b2864e d6ab60 f3d083 ffecb4"),
    COB: ramp("22182c 3d2b3a 5f4342 866048 ae8150 d0a35e ecc677 fbe09a fff3c8"),
    WOOD: ramp("10091a 230f1c 3d1a1c 5a2b1e 7b4326 9f6231 c48643 e3ad5c f8d587"),
    THATCH: ramp("12091a 260f1b 43130e 673a20 8c5f33 b08546 d1a95d ebcb7f fbe7ab"),
    GRASS: ramp("0a1420 10242a 1f3a2c 37532e 566e34 7c8a3d a7a94c d2c867 f3e595"),
    PATH: ramp("1a1326 32222f 4f3634 704e3b 956c45 bb8f55 dcb46c f4d48c ffecb6"),
    VOID: ramp("08070f 100c16 1c1219 2d1a1b 43261f 5d3724 7a4c2c 986638 b48348"),
    IRON: ramp("08080f 15121b 271e24 40302c 5f4735 84643f ac8750 d3ae68 f5d892"),
}
SPAN = [None, None, (0.72, 0.5), (0.92, 0.7), (1.14, 0.9), (1.32, 1.2)]



def dusk(m):
    """The faint outermost band: the night step on its way to the warm one."""
    out = []
    for i, cold in enumerate(NIGHT[m]):
        warm = GLOW[m][int(round(i * 0.62 + 0.5))]
        out.append(tuple(round(a * 0.5 + b * 0.5) for a, b in zip(cold, warm)))
    return out


DUSK = {m: dusk(m) for m in NIGHT}

img = np.zeros((H, W, 3), np.uint8)
mat = np.zeros((H, W), int)
lvl = np.zeros((H, W), int)
face = np.zeros((H, W, 2), int)  # which way an edge pixel looks: x, y
cell = np.dstack([XX, YY]).astype(float)  # the stone, board or tuft a pixel is part of
dim = np.zeros((H, W), int)  # bands of lamplight a pixel loses: recesses and cast shadow


# ---------------------------------------------------------------- helpers


def polymask(points):
    im = Image.new("1", (W, H))
    ImageDraw.Draw(im).polygon([tuple(p) for p in points], fill=1)
    return np.array(im)


def put(x, y, m, v, fx=0, fy=0, home=None):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        mat[y, x], lvl[y, x] = m, int(np.clip(v, 0, 5))
        face[y, x] = fx, fy
        cell[y, x] = home or (x, y)
        dim[y, x] = 0


def fill(mask, m, value):
    mat[mask] = m
    v = clean(np.clip(np.floor(value * np.ones((H, W))), 0, 5).astype(int), mask, 2)
    lvl[mask] = v[mask]
    face[mask] = 0
    dim[mask] = 0
    cell[mask] = np.dstack([XX, YY])[mask]


def sky_paint(mask, value, colours, dither=0.4, tidy=2):
    idx = np.floor(value + (BAY - 0.5) * dither)
    idx = np.clip(idx, 0, len(colours) - 1).astype(int)
    idx = clean(idx, mask, tidy)
    img[mask] = np.array(colours, np.uint8)[idx[mask]]


def line(points, rough=0.0, seed=1):
    xs, ys = zip(*points)
    out = np.interp(np.arange(W), xs, ys)
    k = np.hanning(25)
    out = np.convolve(np.pad(out, 12, mode="edge"), k / k.sum(), "valid")
    return out + rough * noise1(W, 13, seed) + rough * 0.6 * noise1(W, 5, seed + 1)


# ---------------------------------------------------------------- sky and far land


def draw_sky():
    base = np.interp(YY, [0, 50, 95, 135, 170, 198, 222], [0.4, 1.0, 2, 3, 4, 4.9, 5.7])
    base = base + 0.5 * noise2(H, W, 10, 90, 3) + 0.2 * noise2(H, W, 4, 26, 4)
    base = np.minimum(base, 4.8)
    # A pale river of stars, leaning over the land.
    axis = 60 + (YY - 10) * 0.9 + 14 * noise1(H, 34, 5)[:, None]
    away = np.abs(XX - axis - 40) / (40 + 13 * noise2(H, W, 14, 22, 6))
    river = np.clip(1.15 - away, 0, 1) * np.clip((215 - YY) / 60, 0, 1)
    base += 0.95 * river + 0.5 * river * noise2(H, W, 7, 12, 7)
    sky_paint(np.ones((H, W), bool), np.minimum(base, 5.6), SKY, 0.3)
    r = np.random.default_rng(151)
    placed = []
    tones = ramp("5a5f92 8287b4 b4b7d6 e6e6f2")
    for tries in range(1500):
        x, y = int(r.integers(2, 336)), int(2 + 204 * r.random() ** 1.25)
        thick = river[y, x] > 0.35
        gap = 5 if thick else 12
        if any((x - a) ** 2 + (y - b) ** 2 < gap * gap for a, b in placed):
            continue
        if len(placed) >= 185:
            break
        placed.append((x, y))
        t = r.random()
        img[y, x] = tones[0 if t < 0.5 else 1 if t < 0.82 else 2]
        if t > 0.93:
            img[y, x + 1] = tones[0]
    # The bright ones, set by hand.
    for x, y, big in BRIGHT:
        img[y - 2 : y + 3, x - 2 : x + 3] = img[y - 3, x - 3]
        img[y, x] = tones[3]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            img[y + dy, x + dx] = tones[1 if big else 0]
        if big:
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                img[y + dy, x + dx] = SKY[5]


BRIGHT = [(38, 41, 1), (92, 24, 0), (171, 52, 1), (233, 29, 0), (270, 88, 1)]
BRIGHT += [(24, 118, 0), (127, 112, 0), (214, 139, 0), (291, 34, 0), (66, 158, 0)]


def draw_fells():
    """One true peak, a broad shoulder beside it, and long low ridges, faces set by hand."""
    top = line(
        [(0, 199), (14, 194), (44, 192), (58, 197), (72, 190), (97, 166), (113, 181), (124, 187)]
        + [(142, 181), (166, 184), (186, 194), (208, 201), (232, 196), (262, 193), (284, 195), (300, 200)]
        + [(318, 194), (340, 186), (640, 186)],
        1.3,
        11,
    )
    mask = YY >= top[None, :]
    deep = YY - top[None, :]
    v = np.full((H, W), 1.4)
    # Faces are rock: their edges wander a little.
    wy = np.clip(YY + np.round(1.6 * noise2(H, W, 4, 6, 26)), 0, H - 1).astype(int)
    wx = np.clip(XX + np.round(3.2 * noise2(H, W, 3.5, 7, 27)), 0, W - 1).astype(int)
    for shapes, tone in ((FELL_SHADE, 0.4), (FELL_LIGHT, 2.5)):
        for pts in shapes:
            v[polymask(pts)[wy, wx]] = tone
    v = np.where(noise2(H, W, 6, 11, 25) > 0.62, v - 1, v)
    v = np.where(deep > 34, 1.4, v)
    sky_paint(mask, np.clip(v, 0, 2.9), FELLS, 0, 3)


FELL_LIGHT = [
    # The peak: a broad face to the left, broken by one gully.
    [(97, 160), (99, 174), (96, 181), (99, 188), (94, 198), (87, 204), (89, 194), (84, 196), (76, 206), (72, 206), (82, 186), (86, 176)],
    [(68, 194), (74, 190), (70, 197), (60, 206), (56, 206)],
    # The shoulder: slanted slips of a wide slope.
    [(138, 179), (150, 180), (143, 186), (131, 190)],
    [(130, 193), (145, 189), (139, 196), (124, 202)],
    [(152, 185), (163, 184), (156, 190), (148, 192)],
    # Low ridges: only their upper edge is pale.
    [(12, 192), (42, 190), (50, 194), (33, 196), (22, 195)],
    [(240, 193), (272, 191), (280, 194), (262, 196), (252, 195)],
    [(322, 191), (334, 186), (334, 193), (326, 196)],
]
FELL_SHADE = [
    [(97, 160), (114, 180), (124, 190), (121, 206), (112, 200), (108, 206), (94, 206), (99, 188), (96, 181), (99, 174)],
    [(164, 184), (188, 194), (204, 202), (180, 204), (168, 198), (158, 203), (156, 193)],
    [(44, 194), (60, 198), (54, 204), (38, 201)],
    [(12, 199), (30, 200), (20, 205), (2, 205)],
    [(272, 196), (298, 200), (290, 205), (264, 203)],
    [(214, 201), (238, 199), (226, 205), (206, 206)],
]


def grove(cx, by, n, spread, size, colours, seed):
    """A clump of round crowns on a hill, pale on the sky side."""
    r = np.random.default_rng(seed)
    clump = r.uniform(-1, 1, (40, 40))
    for k in range(n):
        x = cx + (k / max(1, n - 1) - 0.5) * spread + r.uniform(-1.5, 1.5)
        s = size * r.uniform(0.7, 1.2)
        y = by[int(np.clip(x, 0, W - 1))] + r.uniform(-0.5, 2.5) + s * 0.2
        for yy in range(int(y - s * 1.3), int(y + 2)):
            for xx in range(int(x - s), int(x + s + 1)):
                u, w = (xx - x) / s, (yy - (y - s * 0.55)) / (s * 0.75)
                rag = clump[yy // 2 % 40, xx // 2 % 40]
                d = u * u + w * w + 0.22 * rag
                if d > 1 or not (0 <= xx < W and 0 <= yy < H):
                    continue
                up = -0.35 * u - 0.85 * w + 0.4 * rag
                c = 2 if up > 0.62 else 1 if up > -0.05 else 0
                img[yy, xx] = colours[c]


def draw_land():
    tops = [
        line([(0, 214), (50, 208), (120, 217), (190, 208), (262, 215), (340, 206), (640, 206)], 1.0, 31),
        line([(0, 226), (70, 233), (140, 226), (205, 236), (270, 229), (340, 224), (640, 224)], 1.0, 41),
        line([(0, 252), (60, 246), (130, 255), (200, 250), (262, 246), (340, 254), (640, 254)], 1.0, 51),
    ]
    for i, top in enumerate(tops):
        deep = YY - top[None, :]
        mask = deep >= 0
        roll = noise2(H, W, 4 + 2 * i, 34 + 16 * i, 60 + i)
        v = 1.35 + 0.95 * roll - 0.03 * deep + 1.0 * np.exp(-deep / 2.5)
        sky_paint(mask, np.clip(v, 0, 2.9), LAND[i], 0, 3)
        if i == 1:
            # A stream in the valley floor, only as pale as the sky above it.
            bed = [(118, 262, 2.6), (150, 255, 2.4), (208, 250, 1.8), (222, 246, 1.4)]
            bed += [(188, 243, 1.2), (172, 240, 0.9), (190, 237, 0.7), (206, 236, 0.5)]
            for (ax, ay, aw), (bx, by, bw) in zip(bed, bed[1:]):
                for t in np.linspace(0, 1, 60):
                    s = t * t * (3 - 2 * t)
                    x, y, w = ax + (bx - ax) * s, ay + (by - ay) * t, aw + (bw - aw) * t
                    for xx in range(int(x - w * 1.8), int(x + w * 1.8) + 1):
                        img[int(y), xx] = STREAM[(xx // 5 + int(y)) % 3 == 0]
        if i == 2:
            # The track again, far below the brow.
            bed = [(186, 288, 1.6), (222, 275, 1.4), (240, 268, 1.0), (214, 262, 0.7), (196, 257, 0.5), (204, 252, 0.4)]
            for (ax, ay, aw), (bx, by, bw) in zip(bed, bed[1:]):
                for t in np.linspace(0, 1, 60):
                    s = t * t * (3 - 2 * t)
                    x, y, w = ax + (bx - ax) * s, ay + (by - ay) * t, aw + (bw - aw) * t
                    img[int(y), int(x - w * 1.5) : int(x + w * 1.5) + 1] = FAR_TRACK
        groves = [
            [(36, 7, 34, 3.2), (168, 9, 46, 3), (300, 8, 44, 3.2)],
            [(20, 6, 40, 5), (92, 5, 26, 4.4), (250, 9, 62, 5), (322, 5, 34, 5)],
            [(8, 5, 34, 8), (78, 3, 22, 7), (236, 4, 34, 7.5), (300, 7, 66, 8.5)],
        ][i]
        for k, (cx, n, spread, size) in enumerate(groves):
            grove(cx, top, n, spread, size, LAND[i], 100 + 10 * i + k)


# ---------------------------------------------------------------- the hilltop

CREST = line([(0, 297), (60, 290), (132, 286), (214, 287), (290, 292), (345, 300), (640, 306)], 0.7, 71)
# Middle of the track, x, y and half width: from the step, round, and over the brow.
TRACK = [(520, 322, 40), (420, 324, 36), (330, 330, 27), (262, 336, 22), (196, 330, 17), (150, 316, 12)]
TRACK += [(132, 303, 7.5), (139, 293, 4.5), (150, 286, 3)]


def track_points():
    pts = np.array(TRACK, float)
    n = len(pts)
    for i in range(n - 1):
        p0, p1 = pts[max(0, i - 1)], pts[i]
        p2, p3 = pts[i + 1], pts[min(n - 1, i + 2)]
        for t in np.linspace(0, 1, 70):
            a = 2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2
            yield 0.5 * (a + (3 * p1 - p0 - 3 * p2 + p3) * t**3)


def tuft(x, y, size, seed, tone=2):
    """Blades from one root, all leaning a little with the wind, pale at the tips."""
    r = np.random.default_rng(seed)
    count = int(r.integers(3, 5)) + size // 3
    wind = r.uniform(0.05, 0.4)
    for k in range(count):
        side = (k + 0.5) / count - 0.5
        lean = wind + side * 0.9 + r.uniform(-0.12, 0.12)
        tall = size * r.uniform(0.7, 1.1) * (1 - 1.1 * abs(side + r.uniform(-0.2, 0.2)))
        bx = x + side * count * 0.9
        for i in range(max(2, int(tall) + 1)):
            t = i / max(1, tall)
            px = round(bx + lean * tall * t * t)
            v = tone - 2 + (t > 0.25) + (t > 0.6) + (t > 0.92 and k % 2 == 0)
            put(px, y - i, GRASS, max(1, v), 0, -1 if t > 0.55 else 0, (x, y))


def draw_hilltop():
    ground = YY >= CREST[None, :]
    deep = YY - CREST[None, :]
    v = 1.7 + 0.75 * noise2(H, W, 5, 52, 81) + 0.45 * noise2(H, W, 2.6, 15, 82)
    v += 1.2 * np.exp(-deep / 2.2) - np.clip((YY - 326) / 26, 0, 1.0)
    fill(ground, GRASS, v)
    r = np.random.default_rng(83)
    # The brow is grass against the land, not a ruled line.
    x = 0
    while x < 334:
        if abs(x - 150) > 7:
            tuft(x, int(CREST[x]) + 2, int(r.integers(3, 7)), 900 + x, 3)
        x += int(r.integers(3, 13))
    near = np.full((H, W), 9.0)
    side = np.zeros((H, W))
    for px, py, w in track_points():
        d = np.hypot((XX - px), (YY - py) * 2.4) / w
        closer = d < near
        near = np.where(closer, d, near)
        side = np.where(closer, np.sign((YY - py) + (XX - px) * 0.2), side)
    edge = 1 + (0.13 + 0.22 * (XX > 400)) * noise2(H, W, 3, 11, 84)
    lane = (near < edge) & ground
    v = 2.6 + 0.7 * noise2(H, W, 2.4, 18, 85) + 0.35 * noise2(H, W, 1.8, 6, 86)
    rut = (np.abs(near - 0.52) < 0.13) & (XX < 384 + 30 * noise2(H, W, 4, 9, 89))
    v = np.where(rut, v - 1.2, v)
    v = np.where((np.abs(near - 0.72) < 0.08) & (side > 0) & (XX < 400), v + 0.8, v)
    v = np.where(near > edge - 0.12, v - 0.9, v)
    fill(lane, PATH, np.clip(v, 1, 4))
    middle = (near < 0.24) & ground & (noise2(H, W, 2.2, 7, 87) > 0.05) & (XX < 330)
    fill(middle, GRASS, 1.6 + 0.8 * noise2(H, W, 2, 6, 88))
    for x, y, w, h in PEBBLES:
        boulder(x, y, w, h, 7 + x)
    # Tufts over the ground, sparse, back to front, thicker beside the track.
    spots = []
    for _ in range(620):
        x, y = int(r.integers(0, 640)), int(r.integers(296, 352))
        if lane[y, x] or y < CREST[x] + 5 or (x > 320 and y < 322):
            continue
        if near[y, x] > 1.5 and r.random() < 0.72:
            continue
        if any(abs(x - a) < 9 and abs(y - b) < 4 for a, b in spots):
            continue
        spots.append((x, y))
    for x, y in sorted(spots, key=lambda s: s[1]):
        tuft(x, y, int(4 + (y - 290) / 14 + r.integers(0, 3)), x * 7 + y, 3)
    # A dark fringe along the very front, as in the title picture.
    rise = 5 + 4 * noise1(W, 31, 91) + 2 * noise1(W, 7, 92)
    rise += 9 * np.clip((70 - XX[0]) / 70, 0, 1) + 6 * np.clip((XX[0] - 580) / 60, 0, 1)
    fringe = YY > H - rise[None, :]
    mat[fringe], lvl[fringe] = GRASS, 0
    face[fringe] = 0
    x = -2
    while x < W + 4:
        root = int(H - rise[int(np.clip(x, 0, W - 1))]) + 3
        for k in range(int(r.integers(2, 5))):
            tall, lean = int(r.integers(4, 11)), r.uniform(-0.2, 0.7)
            for i in range(tall):
                t = i / tall
                put(round(x + k * 2 + lean * tall * t * t), root - i, GRASS, (0, 1, 2)[int(t * 2.99)] if k % 2 else int(t > 0.6), 0, -1 if t > 0.6 else 0)
        x += int(r.integers(5, 12))


PEBBLES = [(218, 344, 7, 4), (176, 332, 5, 3), (300, 318, 9, 5), (286, 322, 5, 3)]
SHADED = [(306, 341, 9, 5), (352, 341, 8, 5), (366, 325, 8, 5), (430, 342, 9, 5), (464, 338, 10, 6)]
PEBBLES += [(338, 346, 8, 4), (110, 309, 6, 4), (440, 343, 7, 4), (500, 336, 6, 3)]


def boulder(x, y, w, h, seed):
    """One half sunk stone; (x, y) is its lower left."""
    r = np.random.default_rng(seed)
    cut = [int(r.integers(1, 3)) for _ in range(2)]
    for j in range(h):
        for i in range(w):
            if (i + j < cut[0] + 1) or (w - 1 - i + j < cut[1]):
                continue
            top, left = j <= (i < 2) + (i > w - 3), i < 2
            v = 4 if top else 1 if j == h - 1 else 3 if i < w * 0.55 else 2
            put(x + i, y - h + 1 + j, STONE, v, -1 if left else 1 if i > w - 3 else 0, -1 if top else 0, (x + w / 2, y))


# ---------------------------------------------------------------- the house


def rubble(x0, x1, rows, seed, edge=None):
    """Rough courses of field stone in dark joints; no two stones alike."""
    r = np.random.default_rng(seed)
    y = rows[0]
    for k, high in enumerate(rows[1:]):
        x = x0 + (0 if edge else -int(r.integers(0, 12)))
        while x < x1:
            wide = int(r.integers(12, 32))
            if high < 12:
                wide = int(r.integers(14, 36))
            if x1 - (x + wide) < 9:
                wide = x1 - x
            if wide < 19 and high > 14 and r.random() < 0.7:
                a = int(high * r.uniform(0.42, 0.6))
                stone(x, y, wide, a, r)
                stone(x, y + a, wide, high - a, r)
            else:
                lift = int(r.integers(-1, 2)) if 0 < k < len(rows) - 2 else 0
                stone(x, y + lift, wide, high, r)
            x += wide
        y += high


def stone(x, y, w, h, r):
    x1, y1 = x + w - 1, y + h - 1  # the last column and row are the joint
    cuts = [r.uniform(0.5, min(w, h) * 0.3) for _ in range(4)]
    tone = int(r.choice([2, 2, 3, 3, 3, 1]))
    wob = [r.uniform(-0.8, 0.8, 8) for _ in range(4)]
    spot = [(r.uniform(0.2, 0.8), r.uniform(0.3, 0.8), r.uniform(1.5, 4.5), r.choice([-1, 1])) for _ in range(3)]
    home = (x + w / 2, y + h / 2)
    for py in range(y, y + h):
        for px in range(x, x + w):
            i, j = px - x, py - y
            a = i - max(0, wob[0][j * 8 // h] * 1.2)
            b = x1 - px - 1 - max(0, wob[1][j * 8 // h] * 1.2 - 0.3)
            c = j - max(0, wob[2][i * 8 // w] * 1.2)
            d = y1 - py - 1 - max(0, wob[3][i * 8 // w] * 1.2)
            gap = min(a, b, c, d, a + c - cuts[0], b + c - cuts[1], a + d - cuts[2], b + d - cuts[3])
            if gap < 0:
                # Old lime still fills some joints; the rest are open and dark.
                put(px, py, STONE, 1 if (px // 9 + py // 6 * 3) % 5 < 2 else 0, 0, 0, home)
                dim[py % H, px % W] = 1
                continue
            fx = -1 if a < 1.2 else 1 if b < 1.2 else 0
            fy = -1 if c < 1.2 or a + c - cuts[0] < 1 else 1 if d < 1.2 or b + d - cuts[3] < 1 else 0
            v = tone
            for sx, sy, size, to in spot:
                if abs(i - sx * w) / 1.7 + abs(j - sy * h) < size * 0.8:
                    v = tone + to
            if fy < 0:
                v = tone + 1
            elif fy > 0:
                v = tone - 1
            elif fx > 0:
                v = tone - 1
            put(px, py, STONE, max(1, v), fx, fy, home)


def beam(points, seed, tone=2, along="y", w=None):
    """A hewn timber: a four sided piece with grain down its length."""
    m = polymask(points)
    r = np.random.default_rng(seed)
    ys, xs = np.nonzero(m)
    grain = noise2(H, W, 26, 2.2, seed) if along == "y" else noise2(H, W, 2.2, 26, seed)
    for y, x in zip(ys, xs):
        v = tone + (grain[y, x] > 0.38) - (grain[y, x] < -0.42)
        fx = -1 if not m[y, max(0, x - 1)] else 1 if x + 1 < W and not m[y, x + 1] else 0
        fy = -1 if y and not m[y - 1, x] else 1 if y + 1 < H and not m[y + 1, x] else 0
        if fx < 0 or fy < 0:
            v = tone + 2
        elif fx > 0 or fy > 0:
            v = 0
        c = (x, y // 14 * 14 + 7) if along == "y" else (x // 14 * 14 + 7, y)
        put(x, y, WOOD, v, fx, fy, c)
    for _ in range(max(1, len(ys) // 700)):
        k = int(r.integers(0, len(ys)))
        x, y = xs[k], ys[k]
        if m[max(0, y - 3) : y + 4, max(0, x - 3) : x + 4].all():
            for dx, dy, v in ((0, 0, 0), (1, 0, 0), (0, -1, tone + 1), (1, -1, tone + 1), (-1, 0, 1), (2, 0, 1), (0, 1, 1), (1, 1, 1)):
                put(x + dx, y + dy, WOOD, v)


def draw_cob():
    m = (XX >= 336) & (YY >= 62) & (YY < 204)
    v = 3.05 + 0.5 * noise2(H, W, 13, 24, 201) + 0.35 * noise2(H, W, 5, 8, 202)
    v -= 0.9 * np.clip((YY - 176) / 26, 0, 1) * (0.8 + noise2(H, W, 8, 10, 203))
    fill(m, COB, v)
    under = 82 + 3 * noise1(W, 9, 204) + 1.5 * noise1(W, 3, 205)
    lvl[m & (YY < under[None, :] + 9)] = 2
    lvl[m & (YY < under[None, :])] = 1
    # Two places where the coat has come away and the woven laths look through.
    for pts, seed in ((HOLE_LOW, 5), (HOLE_HIGH, 6)):
        gone = polymask(pts)
        for y, x in zip(*np.nonzero(gone)):
            row, stake = y % 5, (x + 4) % 13
            over = (y // 5 + (x + 4) // 13) % 2
            if stake < 3 and (over or row == 0):
                put(x, y, WOOD, (3, 2, 0)[stake], (-1, 0, 1)[stake], 0)
            else:
                put(x, y, WOOD, (0, 3, 2, 2, 1)[row] - (stake in (3, 12)), 0, (0, -1, 0, 0, 1)[row])
        above = gone & ~np.roll(gone, 1, 0)
        above |= gone & ~np.roll(gone, 1, 1)
        mat[above], lvl[above] = VOID, 1
        rim = ~gone & (np.roll(gone, -1, 1) | np.roll(gone, 1, 0)) & (mat == COB)
        lvl[rim] = 4
    for path in CRACKS:
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            n = max(abs(bx - ax), abs(by - ay))
            for k in range(n):
                x, y = round(ax + (bx - ax) * k / n), round(ay + (by - ay) * k / n)
                if mat[y, x] == COB:
                    lvl[y, x] = 1


HOLE_LOW = [(346, 178), (352, 176), (355, 179), (361, 178), (364, 183), (370, 185), (372, 190), (377, 193), (377, 199), (346, 199)]
HOLE_HIGH = [(640, 96), (631, 97), (628, 101), (623, 102), (621, 107), (624, 111), (623, 115), (628, 117), (631, 122), (640, 124)]
CRACKS = [
    [(384, 92), (382, 101), (386, 108), (383, 117), (387, 124)],
    [(383, 117), (377, 122), (376, 127)],
    [(558, 118), (561, 127), (558, 134), (562, 142)],
    [(622, 150), (618, 160), (623, 169), (620, 178)],
    [(352, 128), (357, 135), (355, 143)],
]


def draw_shutter():
    """A small window, closed for the night."""
    for y in range(128, 183):
        for x in range(569, 611):
            put(x, y, VOID, 0)
    boards = [(571, 580), (581, 589), (591, 600), (601, 609)]
    for k, (a, b) in enumerate(boards):
        beam([(a, 130), (b, 130), (b, 180), (a, 180)], 400 + k, 2 + (k == 1))
    for y in (139, 169):
        for a, b in ((572, 588), (592, 608)):
            beam([(a, y), (b, y), (b, y + 4), (a, y + 4)], 410 + a + y, 2, "x")
    beam([(564, 124), (616, 123), (616, 129), (564, 130)], 420, 2, "x")
    beam([(565, 181), (615, 181), (617, 187), (563, 187)], 421, 3, "x")
    beam([(564, 130), (569, 130), (569, 181), (564, 181)], 422, 2)
    beam([(610, 130), (615, 130), (615, 181), (610, 181)], 423, 2)


def draw_door():
    for y in range(102, 304):
        for x in range(418, 532):
            put(x, y, VOID, 0, 0, 0)
    # What little shows inside: the floor's first flags.
    for y in range(286, 304):
        for x in range(420, 470):
            joint = y in (291, 297) or (x + (y > 291) * 9 + (y > 297) * 5 - (y - 286) // 2) % 19 == 0
            put(x, y, VOID, 1 if joint else 3 if y > 297 else 2, 0, 0)
    # The leaf stands inward on hinges at the right: its free edge is farther off.
    xs = [467, 479, 491, 503, 516, 530]
    tone = [2, 3, 2, 2, 3]
    r = np.random.default_rng(33)

    def high(x):
        t = (530 - x) / 63
        return 109 + 8 * t, 301 - 6 * t

    for k in range(5):
        a, b = xs[k], xs[k + 1]
        grain = noise2(H, W, 22, 1.9, 500 + k)
        foot = int(r.integers(0, 3))
        for x in range(a, b):
            t0, t1 = high(x)
            for y in range(round(t0), round(t1) - foot):
                g = grain[y, x]
                v = tone[k] + (g > 0.4) - (g < -0.4)
                fx = -1 if x == a else 1 if x == b - 1 else 0
                if fx < 0:
                    v = tone[k] + 1
                if fx > 0:
                    v = 0
                put(x, y, WOOD, v, fx, 0, ((a + b) / 2, y))
    t0, t1 = high(466)
    for y in range(round(t0), round(t1)):
        put(465, y, WOOD, 4, -1, 0)
        put(466, y, WOOD, 3, -1, 0)
    # Knots and one split board.
    for x, y in ((485, 158), (497, 236), (522, 205), (473, 268)):
        for dx, dy, v in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (-1, 0, 1), (-1, 1, 1), (2, 0, 1), (2, 1, 1), (0, -1, 4), (1, -1, 4), (0, 2, 1), (1, 2, 1)):
            put(x + dx, y + dy, WOOD, v)
    for i in range(26):
        put(509 + (i > 9) - (i > 19), 270 + i, WOOD, 0)
    # Strap hinges, a ring to pull.
    for y0 in (141, 262):
        for x in range(474, 531):
            t = (530 - x) / 63
            y = round(y0 + (3 if y0 < 200 else -2) * t)
            thick = 3 if x > 500 else 2
            for j in range(-1, thick + 1):
                v = 4 if j == -1 else 0 if j == thick else 2
                put(x, y + j, IRON, v, 0, -1 if j == -1 else 1 if j == thick else 0)
        y = round(y0 + (3 if y0 < 200 else -2) * 56 / 63)
        for dx, dy in ((-1, -2), (0, -2), (-2, -1), (-2, 0), (-2, 1), (-2, 2), (-1, 3), (0, 3)):
            put(474 + dx, y + dy, IRON, 3, -1, 0)
        for x in (482, 496, 510, 523):
            t = (530 - x) / 63
            y = round(y0 + (3 if y0 < 200 else -2) * t)
            put(x, y, IRON, 5, -1, -1)
            put(x + 1, y + 1, IRON, 0)
    for dx, dy, v in RING:
        put(471 + dx, 203 + dy, IRON, v, -1 if dx < 3 else 1, -1 if dy < 3 else 1)
    for x in range(473, 477):
        put(x, 211, WOOD, 0)
    # Posts, a bowed lintel.
    beam([(406, 104), (419, 104), (420, 304), (405, 304)], 601, 3)
    beam([(531, 104), (544, 104), (545, 304), (531, 304)], 602, 2)
    beam([(398, 97), (430, 94), (478, 92), (520, 94), (552, 98), (552, 111), (520, 108), (478, 106), (430, 108), (398, 111)], 603, 3, "x")
    for x in (412, 538):
        for dx, dy, v in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, -1, 5), (1, -1, 4)):
            put(x + dx, 101 + dy, WOOD, v)


RING = [(2, 0, 4), (3, 0, 4), (4, 0, 3), (2, 1, 3), (3, 1, 2), (4, 1, 1), (1, 2, 3), (5, 2, 2)]
RING += [(0, 3, 4), (6, 3, 2), (0, 4, 3), (6, 4, 2), (0, 5, 3), (6, 5, 1), (1, 6, 3), (5, 6, 2)]
RING += [(2, 7, 4), (3, 7, 3), (4, 7, 2)]


def draw_step():
    """The doorsill: one broad stone, hollowed by feet, on two rough ones."""
    for x in range(420, 531):
        for y in range(299, 304):
            put(x, y, STONE, 4 if y == 299 else 0 if y == 303 else 2, 0, -1 if y == 299 else 0, (x // 16 * 16, 301))
    back = 303 + 0 * XX[0]
    left, right = 364, 566
    dip = 2.2 * np.exp(-(((XX[0] - 474) / 46) ** 2))
    lip = np.round(314 + dip + 0.7 * noise1(W, 11, 611)).astype(int)
    foot = np.round(322 + 1.3 * noise1(W, 8, 612)).astype(int)
    for x in range(left, right):
        a, b = x - left, right - 1 - x
        slant = max(0, 9 - a, 9 - b)
        t = back[x] + min(9, max(0, slant))
        for y in range(t, lip[x]):
            n = STEPN[y, x]
            v = 3 + (n > 0.42) - (n < -0.45)
            if y == t:
                v = 1
            if y == lip[x] - 1:
                v = 5 if 372 < x < 560 else 4
            put(x, y, STONE, v, 0, -1 if y > t else 0, (x // 9 * 9 + 4, y))
        for y in range(lip[x], foot[x] - (a < 3) - (b < 3)):
            n = STEPN[y + 30 if y + 30 < H else y, x]
            v = 2 + (n > 0.5) - (n < -0.3) - (y >= foot[x] - 2)
            put(x, y, STONE, max(0, v), 0, 0, (x // 9 * 9 + 4, y))
            dim[y, x] = 2
    # Chips out of the lip and one old crack.
    for x, w in ((381, 3), (437, 5), (520, 4), (548, 2)):
        for i in range(w):
            put(x + i, lip[x + i] - 1, STONE, 2)
            put(x + i, lip[x + i], STONE, 1)
            dim[lip[x + i], x + i] = 1
    for x, y in ((497, 304), (498, 305), (498, 306), (499, 307), (501, 308), (502, 309), (502, 310), (503, 311), (504, 312), (504, 313), (504, 314), (505, 315), (505, 316), (506, 317), (506, 318)):
        put(x, y, STONE, 0)


STEPN = noise2(H, W, 2.4, 11, 613)


def draw_wheel():
    """The carter's spare wheel, leaning by the door."""
    cx, cy, rx, ry = 594, 276, 33, 39
    before = lvl.copy()
    d = np.hypot((XX - cx) / rx, (YY - cy) / ry)
    # Its shadow on the wall, down and to the right of it.
    e = np.hypot((XX - cx - 5) / rx, (YY - cy - 3) / ry)
    m = (e < 1.0) & (e > 0.84) & (YY < 313)
    lvl[m] = np.maximum(0, before[m] - 1)

    def spoke(a, dx, dy, act):
        for t in np.linspace(0.12, 0.88, 60):
            x, y = cx + dx + math.cos(a) * rx * t, cy + dy + math.sin(a) * ry * t
            act(x, y, t)

    angles = [math.radians(8 + 36 * k) for k in range(10)]
    done = set()

    def dark(x, y, t):
        p = (int(y), int(x))
        if p not in done and p[0] < 312:
            done.add(p)
            lvl[p] = max(0, lvl[p] - 1)

    for a in angles:
        spoke(a, 5, 3, dark)
    for a in angles:
        steep = abs(math.sin(a)) > 0.7

        def wood(x, y, t, steep=steep):
            for k in range(-1, 2):
                v = (4, 3, 1)[k + 1]
                if steep:
                    put(x + k, y, WOOD, v, k, 0)
                else:
                    put(x, y + k, WOOD, v, 0, k)

        spoke(a, 0, 0, wood)
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            if x >= W or not (0.84 < d[y, x] <= 1.0):
                continue
            a = math.degrees(math.atan2((y - cy) / ry, (x - cx) / rx)) % 360
            fx, fy = round(math.cos(math.radians(a))), round(math.sin(math.radians(a)))
            up = -0.5 * (x - cx) / rx - 0.8 * (y - cy) / ry
            if d[y, x] > 0.95:
                put(x, y, IRON, 4 if up > 0.45 else 2 if up > -0.3 else 1, fx, fy)
            else:
                v = 3 if d[y, x] > 0.89 else 2
                if d[y, x] < 0.865:
                    v = 4 if up < -0.3 else 1
                if (a - 26) % 72 < 2.2:
                    v = 0
                put(x, y, WOOD, v, -fx if d[y, x] < 0.89 else fx, -fy if d[y, x] < 0.89 else fy)
    for y in range(-7, 8):
        for x in range(-6, 7):
            q = math.hypot(x / 6.2, y / 7.2)
            if q <= 1:
                v = 0 if q < 0.3 else 3 if -x - y > 2 else 2 if q < 0.8 else 1
                put(cx + x, cy + y, IRON if q > 0.78 else WOOD, v + (q > 0.78 and -x - y > 4), int(np.sign(x)), int(np.sign(y)))


def draw_thatch():
    """Close thatch: long reed in three coats, a thick cut eave, loose ends."""
    r = np.random.default_rng(700)
    # Left verge of the roof, from the eave up to the frame's top.
    verge = np.round(300 + (66 - np.arange(90)) * 0.45 + 1.2 * noise1(90, 6, 702)).astype(int)
    eave = np.round(64 + 1.8 * noise1(W, 40, 703) + 1.0 * noise1(W, 9, 704)).astype(int)
    roof = (XX >= verge[np.minimum(YY, 89)]) & (YY <= eave[None, :])
    v = 2.6 + 0.75 * noise2(H, W, 16, 15, 705) + 0.45 * noise2(H, W, 12, 4.5, 706)
    fill(roof, THATCH, np.clip(v, 1, 4))
    cell[roof] = np.dstack([XX // 7 * 7 + 3, YY])[roof]
    tone = lvl.copy()
    # Single reeds, laid by the hundred, never two the same length.
    for _ in range(950):
        x, y = int(r.integers(298, W)), int(r.integers(-6, 62))
        size, to = int(r.integers(6, 21)), int(r.choice([-1, -1, 1, 1, 1]))
        drift = r.uniform(-0.09, 0.09)
        for i in range(size):
            px, py = int(x + drift * i), y + i
            if 0 <= px < W and 0 <= py < H and roof[py, px]:
                lvl[py, px] = int(np.clip(tone[py, px] + to, 1, 4))
    # The ragged lower ends of the upper coats, tips pale, shade under them.
    for low, seed in ((15, 711), (40, 712)):
        x = 296
        sag = 2.2 * noise1(W + 8, 46, seed)
        while x < W:
            wide = int(r.integers(2, 7))
            end = low + sag[x] + r.integers(-3, 4)
            for i in range(wide):
                px = x + i
                if px >= W:
                    break
                tip = int(end - (i in (0, wide - 1)) * r.integers(0, 3))
                deep = int(r.integers(2, 5))
                for y in range(tip - 3, tip + deep + 3):
                    if y < 0 or not roof[y, px]:
                        continue
                    if y <= tip:
                        up = 1 if y > tip - 2 and i < wide - 1 else 0
                        put(px, y, THATCH, min(4, lvl[y, px] + up), 0, 1 if y == tip else 0, (px // 7 * 7 + 3, y))
                    else:
                        lvl[y, px] = 0 if y <= tip + deep - 1 else max(1, lvl[y, px] - 1)
            x += wide
    # The cut face of the eave: a pale lip, then reed ends in shade, then loose straws.
    ends = noise2(8, W, 1.6, 2.6, 707)
    for x in range(verge[66] - 1, W):
        for j in range(8):
            v = (4, 1, 2, 2, 2, 1, 1, 0)[j]
            if 1 < j < 6 and ends[j, x] > 0.25:
                v -= 1
            if j == 0 and r.random() < 0.25:
                v = 3
            put(x, eave[x] + j, THATCH, v, 0, 1 if j > 1 else 0, (x // 6 * 6 + 3, 70))
        if r.random() < 0.22:
            for j in range(int(r.integers(1, 5))):
                put(x, eave[x] + 8 + j, THATCH, 2, 0, 1, (x, 74))
    for y in range(0, 72):
        x = verge[y]
        for i, v in enumerate((3, 4, 2)):
            put(x + i, y, THATCH, v, -1, 0)
        if r.random() < 0.25:
            put(x - 1, y, THATCH, 2, -1, 0)
            if r.random() < 0.4:
                put(x - 2, y + 1, THATCH, 2, -1, 0)


def draw_house():
    draw_cob()
    for y in range(200, 316):
        for x in range(334, W):
            put(x, y, STONE, 0)
            dim[y, x] = 1
    rubble(332, 660, [204, 14, 11, 17, 12, 15, 13, 16, 13], 210, edge=True)
    beam([(332, 62), (344, 62), (345, 203), (333, 203)], 604, 3)
    beam([(329, 197), (406, 196), (406, 205), (329, 206)], 605, 3, "x")
    beam([(545, 196), (640, 198), (640, 207), (545, 205)], 606, 2, "x")
    beam([(346, 152), (346, 141), (398, 187), (398, 196), (392, 196)], 607, 2, "x")
    draw_shutter()
    draw_door()
    draw_wheel()
    draw_thatch()
    draw_step()
    r = np.random.default_rng(75)
    # Grass and dock at the wall's foot, and against the step.
    for x in list(range(326, 364, 5)) + list(range(566, 642, 5)):
        tuft(x + int(r.integers(-2, 3)), 315 + int(r.integers(0, 4)), int(r.integers(5, 13)), 4000 + x, 3)
    for x in (362, 366, 430, 436, 512, 556, 561, 567):
        tuft(x, 325 + int(r.integers(0, 3)), int(r.integers(4, 8)), 4100 + x, 3)


# ---------------------------------------------------------------- lamplight


REACH = (226, 172, 124, 80, 42)


def streaks(n, low, high, seed):
    """How far the light runs along each grain line: lines 1 to 3 wide, never two alike."""
    r = np.random.default_rng(seed)
    out, last = [], 0.0
    while len(out) < n:
        far = r.uniform(low, high)
        if abs(far - last) < (high - low) * 0.3:
            continue
        out += [far] * int(r.choice([1, 2, 2, 3]))
        last = far
    return np.array(out[:n])


def follow(b, d, flat):
    """Let the edges of the pool follow what they fall on: grain, boards, slabs and ruts."""
    half = np.zeros((H, W), bool)

    def step_down(where, starts, jag, soft=6):
        """Band k + 1 begins below starts[k], broken by the grain; a mixed tone above it."""
        band = np.zeros((H, W), int)
        near = np.zeros((H, W), bool)
        for start in starts:
            edge = start + jag[None, :]
            band += YY >= edge
            near |= (YY < edge) & (YY >= edge - soft - (XX * 7 % 5)[:, :])
        b[where] = band[where]
        half[where] = near[where]

    up = streaks(W, -7, 7, 820)
    wood = mat == WOOD
    step_down(wood & (XX >= 332) & (XX <= 345) & (YY < 197), (94, 140, 184), up)
    jamb = (XX >= 405) & (XX <= 420) & (YY > 105) & (YY < 304)
    step_down(wood & jamb, (60, 126, 180, 222, 262), up)
    step_down(wood & (XX >= 531) & (XX <= 545) & (YY > 108) & (YY < 304), (128, 204), up)
    # The door: each plank keeps the light a little lower than the one before it.
    planks = [(465, 479), (479, 491), (491, 503), (503, 516), (516, 531)]
    falls = [(60, 134, 206, 268), (90, 152, 226), (112, 170, 250), (124, 190), (142, 212)]
    leaf = (wood | (mat == IRON)) & (YY > 106) & (YY < 303)
    for (x0, x1), starts in zip(planks, falls):
        slope = up + (XX[0] - x0) * 1.2
        step_down(leaf & (XX >= x0) & (XX < x1), starts, slope)
    # The lintel's light runs out in a few long streaks.
    ends = np.full(H, 482)
    for y0, y1, x in ((92, 95, 476), (95, 97, 503), (97, 100, 484), (100, 102, 516), (102, 105, 490), (105, 107, 505)):
        ends[y0:y1] = x
    lintel = wood & (YY >= 91) & (YY < 112) & (XX >= 398) & (XX < 553)
    b[lintel] = (XX < ends[:, None])[lintel]
    # The shutter only catches light on edges that look toward the lamp, and on its sill.
    shutter = (XX >= 563) & (XX < 618) & (YY >= 123) & (YY < 188)
    sill = (YY >= 181) & (XX < 588 + (YY * 5 % 7) * 2)
    b[shutter] = ((face[:, :, 0] < 0) & (YY > 138) & (XX < 595) | sill)[shutter]
    # Plaster is smooth: one plain arc.
    cob = mat == COB
    arc = np.repeat(np.repeat((d * 1.075)[::2, ::2], 2, 0), 2, 1) * (1 + 0.02 * noise2(H, W, 14, 22, 822))
    b[cob] = sum((arc < reach).astype(int) for reach in REACH)[cob]
    # Slabs and ruts: every row or two the edge shifts along.
    row = np.zeros((H, W))
    for seed, low in ((823, 0), (824, 330), (825, 470)):
        row[:, low:] = streaks(H, -9, 9, seed)[:, None]
    row += 5 * noise2(H, W, 1.6, 14, 826)
    slab = (mat == STONE) & (YY >= 299) & (YY < 317) & (XX >= 366) & (XX < 566)
    slab |= (mat == VOID) & (lvl > 0) | (mat == PATH)
    away = d + row * np.where(mat == PATH, 1.5, 1)
    b[slab] = sum((away < reach).astype(int) for reach in REACH)[slab]
    # Grass breaks the edge up into tufts.
    tufts = 1.1 * d + 24 * noise2(H, W, 1.8, 7, 827) + 30 * noise2(H, W, 4, 21, 828) + np.where(flat, (YY - 312) * 0.9, 0)
    grass = mat == GRASS
    tufts -= 26 * (cell[:, :, 1] != YY)  # standing blades catch it farther out than the turf
    rag = sum((tufts < reach).astype(int) for reach in REACH)
    b[grass] = clean(rag, grass, 3)[grass]
    b[(mat == PATH) & (XX < 176) & (YY < 304)] = 0  # the far bend stays in the dark
    return b, half


def settle(b):
    """Swallow small islands: each pixel takes the commonest band around it."""
    votes = []
    for k in range(6):
        hit = (b == k).astype(int)
        votes.append(sum(np.roll(hit, (i, j), (0, 1)) for i in range(-3, 4) for j in range(-3, 4)))
    b = np.argmax(votes, 0)
    seen = np.zeros((H, W), bool)
    for y0 in range(H):
        for x0 in range(W):
            if seen[y0, x0]:
                continue
            seen[y0, x0] = True
            patch, rim = [(y0, x0)], []
            for y, x in patch:
                for q in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if not (0 <= q[0] < H and 0 <= q[1] < W):
                        continue
                    if b[q] != b[y0, x0]:
                        rim.append(int(b[q]))
                    elif not seen[q]:
                        seen[q] = True
                        patch.append(q)
            if len(patch) < 400 and rim:
                to = max(set(rim), key=rim.count)
                for q in patch:
                    b[q] = to
    return b


def bands():
    """Which band of the pool each pixel stands in, 0 outside to 5 beside the lamp."""
    lx, ly = LAMP
    flat = (YY >= 312) | ((mat == GRASS) | (mat == PATH)) & (XX < 330)
    bx = 0.45 * XX + 0.55 * cell[:, :, 0]
    by = 0.45 * YY + 0.55 * cell[:, :, 1]
    wall = np.hypot(bx - lx, (by - ly) * 1.04)
    floor = np.hypot(bx - lx, (by - 310) * 3.1)
    d = np.where(flat, floor, wall)
    rough = np.repeat(np.repeat(noise2(H // 2 + 1, W // 3 + 1, 5, 5, 801), 2, 0), 3, 1)[:H, :W]
    plain = np.where(flat, np.hypot(XX - lx, (YY - 310) * 3.1), np.hypot(XX - lx, (YY - ly) * 1.04))
    d = d * (1 + np.where(flat, 0.24, 0.09) * rough) + np.where(flat, (YY - 312) * 0.9, 0)
    b = np.zeros((H, W), int)
    for reach in REACH:
        b += d < reach
    b = settle(b)
    b, half = follow(b, plain, flat)
    # The lamp's own roof holds the light off the wall straight above it.
    lean = np.abs(XX - lx) / np.maximum(1, ly - 30 - YY)
    b -= (YY < ly - 34) & (lean < 0.3 + 0.03 * rough) & (b > 1) & (mat == STONE)
    # Its foot stands in its own shade.
    b -= 2 * (np.hypot((XX - lx) / 15, (YY - 312) / 3.2) < 1)
    return b, half


def cast(b):
    """Shadows thrown away from the lamp: bands lost, and ramp steps lost inside a band."""
    sink = np.zeros((H, W), int)
    lx, ly = LAMP
    # The door post stands proud: a slip of shade behind it, wider away from the flame.
    for y in range(112, 300):
        w = 6 + abs(y - ly) * 0.05 + (0, 5, 2, 8, 4, 9, 1)[y // 2 % 7] * (y > 284)
        b[y, 420 : int(420 + w)] -= 2
    b[108:113, 420:531] -= 1
    # Pebbles and the bigger tufts beside the track throw long thin shades outward.
    drop = np.zeros((H, W), bool)
    for x, y, w, high in PEBBLES + SHADED:
        mx, my = x + w / 2, y - 1
        dx, dy = mx - lx, (my - 312) * 1.6
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n * 0.6
        far = high * 2 + n * 0.09
        wide = max(1.2, w * 0.36)
        side = polymask([(mx - dy * w * 0.6, my - wide), (mx + dx * far, my + dy * far), (mx + dy * w * 0.6, my + 1)])
        drop |= side & ((mat == PATH) | (mat == GRASS)) & (face[:, :, 1] == 0)
    sink[drop] = 1
    b = np.where(drop & (b > 0), np.maximum(1, b - 1), b)
    # The wheel's rim throws a second, wider rim on the wall.
    e = np.hypot((XX - 594 - 12) / 34, (YY - 276 + 1) / 40)
    ring = (e < 1.0) & (e > 0.86) & (YY < 312) & ((mat == STONE) | (mat == COB))
    b = np.where(ring & (b > 0), np.maximum(1, b - 1), b)
    sink[ring] = 2
    # The stones behind the hood, where the lamp shades its own wall.
    hood = np.hypot((XX - lx) / 21, (YY - 266) / 15) + 0.12 * noise2(H, W, 4, 5, 829) < 1
    sink[hood & (mat == STONE)] = 1
    return b, sink


def lit_step(m, v, band):
    if band == 1:
        return DUSK[m][int(np.clip(v, 0, 5))]
    span, start = SPAN[band]
    return GLOW[m][int(np.clip(round(max(0, v) * span + start), 0, 8))]


def light():
    b, half = bands()
    b, sink = cast(b)
    b = b - np.minimum(np.minimum(dim, 2), np.maximum(0, b - 1))
    b[(mat == 0) | ((mat == VOID) & (lvl == 0))] = 0
    b[(YY < 312) & (XX < 330) & (mat != GRASS) & (mat != PATH) & (mat != STONE) & (mat != THATCH)] = 0
    b[mat == THATCH] = 0  # the roof hangs clear of the pool
    b = np.clip(b, 0, 5)
    # No lone pixels along the edge of a band.
    b = clean(b, (mat > 0) & (mat != WOOD) & (mat != IRON), 2)
    out = night()
    lx, ly = LAMP
    for y, x in zip(*np.nonzero(b)):
        m, v = mat[y, x], lvl[y, x]
        fx, fy = face[y, x]
        dx, dy = lx - x, ly - y
        n = math.hypot(dx, dy) or 1
        turn = (fx * dx + fy * dy) / n
        # Edges that the sky had lit from above now answer to the lamp.
        if fx or fy:
            v = v - (1 if fy < 0 and dy > 0 and turn < 0 else 0)
            v = v + (1 if turn > 0.45 else -1 if turn < -0.45 else 0)
        v = max(0, v - sink[y, x])
        c = lit_step(m, v, b[y, x])
        if half[y, x] and b[y, x] < 5:
            up = lit_step(m, v, b[y, x] + 1)
            c = tuple((p + q) // 2 for p, q in zip(c, up))
        if m == GRASS and 1 < b[y, x] < 5:
            # Away from the step the green is dull, still half in the night.
            c = tuple(round(p * 0.66 + q * 0.34) for p, q in zip(c, NIGHT[PATH][min(5, v)]))
        out[y, x] = c
    # The dark line where the lamp stands, and one glint on the door's ring.
    out[313, 379:406] = GLOW[STONE][1]
    out[208, 471] = GLOW[IRON][8]
    # A single bright pixel on a stone is a speck: give it its brightest neighbour.
    sums = out.astype(int).sum(2)
    for y, x in zip(*np.nonzero((b > 1) & (mat == STONE))):
        near = [(y - 1, x), (y + 1, x), (y, x - 1), (y, min(W - 1, x + 1))]
        best = max(near, key=lambda q: sums[q])
        if sums[y, x] > sums[best] + 40:
            out[y, x] = out[best]
    return out


def night():
    out = img.copy()
    for m, colours in NIGHT.items():
        k = mat == m
        out[k] = np.array(colours, np.uint8)[lvl[k]]
    return out


# ---------------------------------------------------------------- the road lamp

INK = {
    ".": None,
    "k": rgb("0b0c16"),
    "d": rgb("1a1c2b"),
    "m": rgb("2b2f42"),
    "l": rgb("454a60"),
    "h": rgb("686e85"),
}
LAMPS = {}


def road_lamp(kind):
    """An iron and horn lantern, 60 tall; kind 0 is out, 1 to 3 are flames."""
    im = Image.new("RGBA", (48, 80))
    px = im.load()

    def dot(x, y, c):
        if 0 <= x < 48 and 0 <= y < 80:
            px[x, y] = (*c, 255)

    def bar(x, y, w, h, c):
        for j in range(h):
            for i in range(w):
                dot(x + i, y + j, c)

    k, d, m, l, h = (INK[c] for c in "kdmlh")
    lit = kind > 0
    warm = ramp("3d1a1c 6b3a22 a8662f e09a45 ffd079")
    # Carrying ring, a little flat at the top from hands.
    for x, y, c in RINGLET:
        dot(x, y, (k, d, m, l, h)[c])
    # Vent cap.
    bar(21, 27, 7, 1, l)
    bar(20, 28, 9, 2, m)
    bar(20, 28, 2, 1, h)
    bar(20, 30, 9, 1, k)
    bar(22, 31, 5, 2, d)
    for x in (22, 24, 26):
        dot(x, 31, warm[2] if lit else k)
        dot(x, 32, warm[1] if lit else k)
    # Roof: a hipped iron cone in three plates, bent a little on the right.
    for j in range(11):
        half = 3.5 + j * 0.98 + (j > 8) * 0.8
        x0, x1 = round(24 - half), round(24 + half)
        for x in range(x0, x1 + 1):
            u = (x - 24) / half
            c = l if u < -0.38 else m if u < 0.42 else d
            if abs(u + 0.38) < 0.55 / half or abs(u - 0.42) < 0.55 / half:
                c = h if u < 0 else k
            if j == 0:
                c = l
            if x == x0:
                c = h if j % 4 else l
            if x == x1:
                c = k
            dot(x, 33 + j, c)
    for x, y, c in ((19, 38, d), (20, 39, d), (27, 37, l), (28, 41, k), (29, 41, k), (22, 41, d), (17, 42, d)):
        dot(x, y, c)
    bar(11, 44, 27, 1, m)
    bar(11, 44, 9, 1, h)
    bar(12, 45, 25, 1, warm[1] if lit else k)
    if lit:
        bar(17, 45, 15, 1, warm[2])
    # Horn panes: a broad one before, a slim one each side, scraped thin and cloudy.
    horn = ramp("22202f 302c3b 403a47 544b53")
    fire = ramp("7a3d1e a85c26 d5832f f2ab45 ffcd68 ffe797 fff8d6")
    sway = {1: 0, 2: -1, 3: 1}.get(kind, 0)
    tall = {1: 14, 2: 12, 3: 16}.get(kind, 0)
    grain = noise2(80, 48, 9, 2.4, 901)
    for y in range(46, 73):
        for x in range(13, 36):
            side = x < 17 or x > 31
            if lit:
                e = math.hypot((x - 24 - sway * 0.6) / 1.05, (y - 61) / 1.45)
                v = 5.4 - e * 0.33 - side * 0.9 + 0.4 * grain[y, x]
                c = fire[int(np.clip(v, 0, 5))]
            else:
                v = 1.5 + 0.9 * grain[y, x] - side * 0.8 + (x + (y - 46) * 0.6 < 27) * 0.7
                c = horn[int(np.clip(v, 0, 3))]
            dot(x, y, c)
    if lit:
        # The flame seen through the horn: a leaf shape on its wick.
        for j in range(tall):
            t = j / (tall - 1)
            half = 3.1 * math.sin(math.pi * min(1, 0.22 + 0.78 * t) ** 0.8) * (1 - 0.35 * t)
            bend = sway * 2.4 * t * t
            y = 68 - j
            for x in range(18, 31):
                q = abs(x - 24 - bend)
                if q <= half + 0.2:
                    dot(x, y, fire[6] if q <= half - 1 and 0.08 < t < 0.72 else fire[5])
                elif q <= half + 1.3:
                    dot(x, y, fire[3])
        dot(24, 69, rgb("5a2b1e"))
        dot(24, 68, rgb("a85c26"))
    else:
        bar(24, 66, 1, 2, k)
        dot(23, 66, k)
    # Oil cup.
    for y, a, b in ((70, 21, 27), (71, 20, 28), (72, 20, 28)):
        bar(a, y, b - a + 1, 1, warm[1] if lit else d)
        dot(a, y, warm[2] if lit else m)
    # The cage: corner posts and one hoop, with rivets.
    post = (warm[1], warm[0]) if lit else (m, k)
    for x in (16, 32):
        bar(x, 46, 1, 27, post[0] if x == 16 else post[1])
    bar(12, 45, 2, 28, l)
    bar(13, 46, 1, 27, d)
    bar(35, 45, 2, 28, d)
    bar(36, 46, 1, 27, k)
    bar(13, 55, 23, 1, warm[0] if lit else k)
    bar(12, 55, 1, 1, h)
    # Foot: a rolled rim, a plate, three stub feet.
    bar(11, 73, 27, 1, warm[3] if lit else l)
    bar(11, 73, 8, 1, warm[2] if lit else h)
    bar(31, 73, 7, 1, warm[2] if lit else m)
    bar(10, 74, 29, 2, m)
    bar(10, 74, 9, 1, l)
    bar(31, 74, 8, 2, d)
    bar(10, 76, 29, 1, d)
    bar(11, 77, 27, 1, k)
    bar(11, 78, 27, 2, k)
    bar(12, 78, 4, 2, d)
    bar(22, 78, 5, 2, d)
    bar(33, 78, 4, 2, k)
    dot(14, 74, h)
    dot(34, 74, l)
    return im


RINGLET = [(22, 17, 3), (23, 17, 4), (24, 17, 4), (25, 17, 3), (26, 17, 2)]
RINGLET += [(20, 18, 3), (21, 18, 4), (22, 18, 2), (26, 18, 1), (27, 18, 2), (28, 18, 1)]
RINGLET += [(19, 19, 4), (20, 19, 2), (28, 19, 2), (29, 19, 1), (19, 20, 3), (29, 20, 2), (18, 21, 3), (30, 21, 1)]
RINGLET += [(18, 22, 3), (30, 22, 1), (19, 23, 2), (29, 23, 1), (19, 24, 2), (20, 25, 2), (29, 24, 1), (28, 25, 1)]
RINGLET += [(21, 26, 2), (22, 26, 3), (23, 26, 3), (24, 26, 2), (25, 26, 1), (26, 26, 1), (27, 26, 0)]
RINGLET += [(23, 25, 3), (24, 25, 3), (25, 25, 1)]


def main():
    files = [OUT / f for f in ("doorsill.png", "doorsill-lit.png", "road-lamp.png")]
    if any(f.exists() for f in files) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    draw_sky()
    draw_fells()
    draw_land()
    draw_hilltop()
    draw_house()
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(night()).save(files[0])
    Image.fromarray(light()).save(files[1])
    sheet = Image.new("RGBA", (192, 80))
    for kind in range(4):
        sheet.paste(road_lamp(kind), (48 * kind, 0))
    sheet.save(files[2])


if __name__ == "__main__":
    main()

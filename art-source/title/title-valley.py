"""Draw art/title/title-valley.png: the home valley at dawn in spring (note 148).

Frozen since the shape pass (note 148): the PNG is the source and is edited by hand;
running this refuses to overwrite it.
The sun is low on the right, so roofs and crowns are lit on their right side and
shadows fall to the left. Layers are painted from far to near.
"""

import json
import math

import numpy as np
from PIL import Image, ImageDraw

from title_common import OUT, bayer, clean, noise1, noise2, ramp, rgb

W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
BAY = bayer(H, W)
img = np.zeros((H, W, 3), np.uint8)
rng = np.random.default_rng(148)

SKY = [
    rgb(c)
    for c in "474a80 5c5990 786a9e 9a7ca6 bd90a5 d9a69e efbf98 fad79c fff0c0".split()
]
# Haze steps for the mountains and far woods, cold to warm.
MTN = [rgb(c) for c in "5d6296 7274a4 9189b0 b7a0b5 dcb8b0".split()]
RANGE = [rgb(c) for c in "46597f 556a8b 6e8197 94979c".split()]
FAR = [rgb("2f5063"), rgb("3f6570")] + [rgb("5b8279"), rgb("8fa37a")]


def dawn(colours, cold=0.24, warm=0.2):
    """Tint a ramp for first light: dark steps toward blue violet, light toward gold."""
    out, n = [], len(colours) - 1
    for i, c in enumerate(colours):
        t = i / n
        k = cold * (1 - t) if t < 0.6 else warm * t
        to = rgb("3a4a86") if t < 0.6 else rgb("ffcf80")
        out.append(tuple(round(a * (1 - k) + b * k) for a, b in zip(c, to)))
    return out


WOOD = dawn(ramp("needle", 2, 3, 4, 5) + ramp("lawn", 5))
LAWN = dawn(ramp("lawn"))
LEAF = dawn(ramp("leaf", 0, 2, 3, 4, 5, 6), 0.18, 0.16)
THATCH = ramp("thatch")
LIME = ramp("limewash")
STONE = ramp("stone")
ROOF = ramp("roof", 1, 2, 3, 4, 5)
BARK = ramp("bark", 0, 2, 3, 4)
SOIL = ramp("soil", 1, 3, 4)
WATER = ramp("water", 2, 3, 4, 6)
GLOW = ramp("wall", 4, 5)
RED = ramp("cloth", 2, 4)
BLUE = ramp("azure", 2, 3)
BLOSSOM = ramp("blossom")
PINK = ramp("root", 3) + BLOSSOM
YELLOW = ramp("bloom", 1, 2)
NIGHT = ramp("turf", 0)[0]
PATH = ramp("dirt", 1, 2, 4)


# ---------------------------------------------------------------- helpers


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        img[int(y), int(x)] = c


def rect(x, y, w, h, c):
    img[max(0, y) : max(0, y + h), max(0, x) : max(0, x + w)] = c


def paint(mask, value, colours, dither=0.5, tidy=1):
    """Fill mask with steps of a ramp; dither is how wide the mixed edge is."""
    v = value + (BAY - 0.5) * dither
    idx = np.clip(np.floor(v), 0, len(colours) - 1).astype(int)
    if tidy:
        idx = clean(idx, mask, tidy)
    img[mask] = np.array(colours, np.uint8)[idx[mask]]


def polymask(points):
    im = Image.new("1", (W, H))
    ImageDraw.Draw(im).polygon([tuple(p) for p in points], fill=1)
    return np.array(im)


def curve(points):
    """A smooth line of y over x through the points."""
    xs, ys = zip(*points)
    out = np.interp(np.arange(W), xs, ys)
    k = np.hanning(31)
    pad = np.pad(out, 15, mode="edge")
    return np.convolve(pad, k / k.sum(), "valid")


DARKER = {}
for line in (LAWN, LEAF, WOOD, PATH, SOIL, WATER, THATCH, LIME, STONE):
    for a, b in zip(line[1:], line):
        DARKER.setdefault(a, b)


def shade(mask, steps=1):
    """Cast shadow: move each colour down its own ramp."""
    for _ in range(steps):
        ys, xs = np.nonzero(mask)
        for y, x in zip(ys, xs):
            c = tuple(int(v) for v in img[y, x])
            img[y, x] = DARKER.get(c, c)


def shadow(x, y, w, length, thick):
    """Long dawn shadow of something w wide standing at (x, y), to the left."""
    length *= 1.5
    pts = [(x + w, y), (x, y - thick), (x - length, y + thick * 0.5)]
    pts += [(x - length + thick, y + thick * 1.2), (x + w * 0.6, y + thick)]
    shade(polymask(pts))
    pts = [(x + w * 0.8, y), (x, y - thick), (x - length * 0.5, y + thick * 0.2)]
    shade(polymask(pts + [(x + w * 0.4, y + thick * 0.6)]))


def crown(cx, by, w, h, colours, seed, rim=True):
    """A leafy crown: a few round lobes, lit from the upper right."""
    r = np.random.default_rng(seed)
    x0, x1 = int(cx - w / 2 - 2), int(cx + w / 2 + 3)
    y0, y1 = int(by - h - 2), int(by + 2)
    n = len(colours)
    lobes = [(0, -0.45, 0.72, 0.5)]
    count = 3 if w < 12 else 6
    for k in range(count):
        a = math.pi * (k + 0.5) / count + r.uniform(-0.2, 0.2)
        lobes.append(
            (math.cos(a) * 0.58, -0.38 - math.sin(a) * 0.3, 0.42, r.uniform(0.27, 0.34))
        )
    lobes += [(-0.5, -0.2, 0.45, 0.2), (0.5, -0.2, 0.45, 0.2)]
    clump = r.uniform(-1, 1, (64, 64))
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            u, v = (x + 0.5 - cx) / (w / 2), (y + 0.5 - by) / h
            best = None
            for i, (lx, ly, rx, ry) in enumerate(lobes):
                du, dv = (u - lx) / rx, (v - ly) / ry
                if w >= 12:
                    du += 0.1 * clump[(y // 2) % 64, (x // 2) % 64]
                d = du * du + dv * dv
                if d < 1:
                    lit = 0.55 * du - 0.75 * dv + 0.45 * u - 0.5 * (v + 0.5)
                    if best is None or lit > best:
                        best = lit
            if best is None:
                continue
            q = (best + 0.85) / 1.9 * n
            if w >= 12:
                q += 0.75 * clump[(y + (x // 3) % 2) // 2 % 64, x // 3 % 64]
            img[y, x] = colours[int(np.clip(q, 0, n - 1))]


def fir(cx, by, h, colours):
    """A small spruce, tiers lit on the right."""
    for i in range(h):
        tier = (i % 4) / 4
        half = 0.4 + i * 0.27 + tier * 0.9
        for x in range(int(round(cx - half)), int(round(cx + half)) + 1):
            u = (x - cx) / (half + 0.5)
            s = 1 + (u > 0.15) + (u > 0.6) - (i % 4 == 0 and i > 2)
            put(x, by - h + i, colours[int(np.clip(s, 0, len(colours) - 1))])


def tree(cx, by, w, h, colours, seed, trunk=4):
    tw = max(1, w // 9)
    if w > 8:
        shadow(cx - 1, by, 3, w * 1.5, max(2, w // 7))
    rect(int(cx - tw / 2), int(by - trunk - 2), tw, trunk + 2, BARK[1])
    if tw > 1:
        rect(int(cx - tw / 2) + tw - 1, int(by - trunk - 2), 1, trunk + 2, BARK[3])
    crown(cx, by - trunk, w, h - trunk, colours, seed)


# ---------------------------------------------------------------- sky

SUN = (498, 112)


def draw_sky():
    base = np.interp(
        YY,
        [0, 22, 44, 62, 78, 92, 104, 116, 130],
        [0.1, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
    )
    glow = np.exp(-(((XX - SUN[0]) / 170) ** 2) - ((YY - SUN[1]) / 46) ** 2)
    base = base + 1.7 * glow - 0.5 * np.clip((SUN[0] - XX) / 500, 0, 1)
    wisps = 0.28 * noise2(H, W, 5, 90, 3) + 0.16 * noise2(H, W, 3, 34, 4)
    paint(np.ones((H, W), bool), base + wisps, SKY, 0.5, 1)
    # The sun's disc, half risen behind the ridge.
    d = np.hypot(XX - SUN[0], YY - SUN[1])
    img[d < 24] = SKY[7]
    img[d < 14] = SKY[8]


def cloud(cx, cy, w, h, seed, tones):
    """A long flat cloud: lumpy top in shade, lit belly."""
    r = np.random.default_rng(seed)
    top = np.zeros(W)
    x = np.arange(W)
    for _ in range(max(4, w // 14)):
        px = cx + r.uniform(-0.42, 0.42) * w
        pw = r.uniform(0.09, 0.2) * w
        ph = h * r.uniform(0.5, 1) * (1 - (abs(px - cx) / (w * 0.6)) ** 2)
        top = np.maximum(top, ph * np.sqrt(np.clip(1 - ((x - px) / pw) ** 2, 0, 1)))
    span = np.abs(x - cx) < w / 2
    base = np.where(span, 2.2 * np.sqrt(np.clip(1 - ((x - cx) / (w / 2)) ** 2, 0, 1)), 0)
    lo = cy + np.round(base * (0.8 + 0.5 * noise1(W, 17, seed)))
    for i in np.nonzero(span)[0]:
        t, b = int(round(cy - top[i])), int(lo[i])
        for y in range(t, b):
            f = (y - t) / max(1, b - t)
            f += (BAY[y % H, i] - 0.5) * 0.35
            put(i, y, tones[2] if f > 0.72 else tones[1] if f > 0.38 else tones[0])


# ---------------------------------------------------------------- mountains


def ridge(points, rough, seed):
    xs, ys = zip(*points)
    line = np.interp(np.arange(W), xs, ys)
    line = line + rough * noise1(W, 11, seed) + rough * 0.5 * noise1(W, 5, seed + 1)
    return line


def draw_mountains():
    top = ridge(
        [(0, 92), (38, 74), (62, 80), (96, 56), (118, 66), (140, 62), (172, 86)]
        + [(205, 96), (238, 91), (268, 100), (310, 95), (345, 103), (385, 96)]
        + [(420, 106), (455, 101), (490, 116), (522, 112), (552, 90), (580, 72)]
        + [(600, 80), (622, 66), (640, 74)],
        1.6,
        11,
    )
    mask = YY >= top[None, :]
    depth = YY - top[None, :]
    # Spurs: ridged folds that lean away from each summit, lit on the right.
    fold = np.zeros((H, W))
    for cell, amp, seed in ((30, 1.0, 21), (12, 0.95, 22)):
        wob = noise2(H, W, 16, 22, seed + 9) * cell * 0.35
        n = noise1(W + 400, cell, seed)
        for sign, part in ((1, 0.5), (-1, 0.5)):
            pos = np.clip(XX + 200 + wob + sign * depth * 0.55, 1, W + 398).astype(int)
            fold += amp * part * np.clip((n[pos] - n[pos - 3]) * cell / 5, -1.2, 0.9)
    slope = np.gradient(np.convolve(np.pad(top, 4, "edge"), np.ones(9) / 9, "valid"))
    v = 1.7 + 1.0 * fold + 1.1 * slope[None, :] * np.exp(-depth / 16)
    v += np.clip(depth / 42, 0, 1) * 0.9
    crest = (depth < 13 + 6 * noise1(W, 9, 25)[None, :]) & (slope[None, :] > 0.12)
    v = np.where(crest & (top[None, :] < 92), v + 0.9, np.minimum(v, 2.9))
    v += 0.35 * np.exp(-(((XX - SUN[0]) / 120) ** 2))
    paint(mask, v, MTN, 0.45, 2)
    edge = mask & (depth < 1) & (slope[None, :] > 0.05)
    img[edge] = SKY[7]

    top = ridge(
        [(0, 112), (45, 104), (90, 113), (150, 103), (205, 116), (260, 113)]
        + [(320, 122), (380, 114), (430, 121), (480, 127), (540, 114), (590, 104)]
        + [(640, 112)],
        1.4,
        31,
    )
    mask = YY >= top[None, :]
    depth = YY - top[None, :]
    n = noise1(W + 400, 19, 33)
    pos = np.clip(XX + 200 + depth * 0.9, 1, W + 398).astype(int)
    v = 1.0 + 2.0 * np.clip(n[pos] - n[pos - 2], -0.3, 0.2) + np.clip(depth / 22, 0, 1.2)
    paint(mask, v, RANGE, 0.5, 2)
    edge = mask & (depth < 1)
    img[edge & (np.gradient(top)[None, :] > -0.1)] = MTN[3]


def draw_woods(top, colours, size, step, seed, firs=0.3, bottom=170):
    """A hill covered in crowns, rows from its skyline down."""
    r = np.random.default_rng(seed)
    fill = (YY >= top[None, :] + 2) & (YY < bottom)
    img[fill] = colours[1]
    y = 0.0
    while y < bottom - top.min():
        for x in np.arange(-4, W + 6, size * 0.72):
            px = x + r.uniform(-1, 1) * size * 0.3
            i = int(np.clip(px, 0, W - 1))
            by = top[i] + y + r.uniform(-0.8, 0.8) + size * 0.5
            if by > bottom + 3:
                continue
            s = size * r.uniform(0.8, 1.25)
            # Broad patches of light and shade across the hill.
            tone = PATCH[int(np.clip(by, 0, H - 1)), i]
            c = colours[1:] if tone > 0.12 else colours[:-1]
            if tone < -0.35:
                c = colours[:3]
            if r.random() < firs:
                fir(int(px), int(by), int(s * 1.5), c)
            else:
                crown(px, by, s * 1.15, s, c, int(r.integers(1 << 30)))
        y += step


PATCH = noise2(H, W, 11, 46, 77) + 0.35 * noise2(H, W, 7, 19, 78)


# ---------------------------------------------------------------- valley floor

RIVER = [
    (404, 146, 0.8),
    (420, 151, 1.2),
    (380, 157, 1.6),
    (318, 163, 2.2),
    (282, 171, 2.8),
    (312, 182, 3.8),
    (330, 194, 5.0),
    (282, 211, 6.5),
    (220, 227, 7.5),
    (160, 240, 8.5),
    (90, 248, 9.5),
    (30, 258, 10.5),
    (-30, 268, 12),
]


def river_mask(grow=0.0):
    pts = np.array(RIVER, float)
    mask = np.zeros((H, W), bool)
    n = len(pts)
    for i in range(n - 1):
        p0, p1 = pts[max(0, i - 1)], pts[i]
        p2, p3 = pts[i + 1], pts[min(n - 1, i + 2)]
        for t in np.linspace(0, 1, 60):
            a = 2 * p1 + (p2 - p0) * t
            a = a + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2
            p = 0.5 * (a + (3 * p1 - p0 - 3 * p2 + p3) * t**3)
            hh = p[2] + grow
            mask |= ((XX - p[0]) / (hh * 2.3)) ** 2 + ((YY - p[1]) / hh) ** 2 < 1
    return mask


def field(points, colours, lines, seed, tilt=0.0):
    """A distant field: plain ground with rows drawn toward the far edge."""
    m = polymask(points)
    n = noise2(H, W, 3, 14, seed) * 0.4
    row = ((XX + (YY - points[0][1]) * tilt) % lines) / lines
    paint(m, 1.0 + (row > 0.55) * 0.9 + n, colours, 0.0, 1)


def hedge(x0, y0, x1, y1, size, seed):
    r = np.random.default_rng(seed)
    steps = int(max(abs(x1 - x0) / (size * 0.6), abs(y1 - y0) / (size * 0.4), 1))
    for i in range(steps + 1):
        t = i / steps
        if r.random() < 0.1:
            continue
        s = size * r.uniform(0.75, 1.35)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        shade(polymask([(x, y), (x - s * 2, y + s * 0.5), (x, y + s * 0.4)]))
        crown(x, y + 1, s * 1.3, s, WOOD if size < 7 else LEAF[1:], seed + i)


def draw_floor():
    mask = YY >= 146
    v = 4.1 + 0.42 * noise2(H, W, 5, 90, 41) + 0.22 * noise2(H, W, 2.5, 30, 42)
    v += 0.9 * np.exp(-(((XX - 330) / 130) ** 2) - ((YY - 172) / 34) ** 2)
    v -= 0.8 * np.clip((130 - XX) / 130, 0, 1)
    v -= np.clip((YY - 238) / 45, 0, 1.5)
    v += 0.8 * np.clip((168 - YY) / 20, 0, 1)
    beam = np.sin((YY + 0.05 * XX + 3 * noise1(W, 60, 43)[None, :]) / 5.2)
    v += 0.55 * np.where(YY < 262, beam, 0) * np.clip((YY - 160) / 30, 0, 1)
    paint(mask, v, LAWN, 0.25, 2)

    gold = [LAWN[4], LAWN[5], LAWN[6]]
    green = [LAWN[2], LAWN[3], LAWN[4]]
    earth = [PATH[0], PATH[1], PATH[2]]
    field([(436, 152), (500, 150), (520, 160), (446, 163)], gold, 4, 1, 1.4)
    field([(504, 150), (560, 149), (590, 160), (524, 160)], earth, 4, 2, -1.2)
    field([(434, 166), (516, 163), (534, 178), (424, 182)], green, 5, 3, 1.0)
    field([(330, 150), (372, 150), (352, 155), (316, 157)], gold, 3, 4, 1.0)
    field([(228, 156), (282, 153), (264, 165), (212, 168)], earth, 4, 5, 1.6)
    field([(212, 172), (258, 169), (276, 182), (216, 190)], gold, 5, 6, 0.6)
    hedge(430, 164, 526, 161, 4, 51)
    hedge(500, 149, 524, 162, 4, 52)
    hedge(418, 184, 540, 179, 6, 53)
    hedge(206, 169, 268, 166, 4, 54)
    hedge(286, 152, 268, 165, 3, 55)
    hedge(300, 151, 400, 148, 3, 56)
    hedge(344, 176, 408, 172, 5, 57)
    hedge(210, 193, 262, 188, 6, 58)

    bank = river_mask(1.6)
    water = river_mask()
    img[bank] = LAWN[1]
    lip = bank & ~np.roll(water, -1, 0) & (np.roll(bank, 2, 0) == 0)
    img[lip] = LAWN[6]
    flow = noise2(H, W, 1.6, 26, 61) + 0.5 * noise2(H, W, 1.1, 9, 62)
    v = 2.6 + 1.1 * flow
    v += 2.3 * np.exp(-(((XX - 330) / 120) ** 2))
    v -= 0.7 * np.clip((120 - XX) / 120, 0, 1)
    paint(water, v, WATER + [SKY[6], SKY[7], SKY[8]], 0.0, 0)
    under = water & ~np.roll(water, 1, 0)
    img[under] = WATER[0]
    under2 = water & ~np.roll(water, 2, 0) & ~under & (YY > 190)
    img[under2] = WATER[1]


# ---------------------------------------------------------------- buildings


def window(x, y, w=3, h=3):
    """A lit window: dark frame, warm panes."""
    rect(x - 1, y - 1, w + 2, h + 2, THATCH[1])
    rect(x, y, w, h, GLOW[1])
    if h > 2:
        rect(x, y + h - 1, w, 1, GLOW[0])
    if w > 4:
        rect(x + w // 2, y, 1, h, THATCH[2])
    WINDOWS.append((x, y, w, h))


def chimney(x, y, h, w=4):
    """Stone stack; (x, y) is the top left of its cap. The mouth is the cap's middle."""
    rect(x, y + 1, w, h, STONE[2])
    rect(x, y + 1, 1, h, STONE[1])
    rect(x + w - 1, y + 1, 1, h, SKY[6])
    rect(x - 1, y, w + 2, 2, STONE[3])
    rect(x - 1, y + 1, w + 2, 1, STONE[1])
    put(x + w, y, SKY[7])
    CHIMNEYS.append((x + w // 2, y - 1))


CHIMNEYS, WINDOWS = [], []


def thatch_roof(cx, y, half, h, seed, flat=0.62, bumps=()):
    r = np.random.default_rng(seed)
    streak = r.uniform(-0.5, 0.5, (h // 4 + 2, 200))
    for i in range(h):
        t = i / max(1, h - 1)
        hw = half * (flat + (1 - flat) * math.sqrt(1 - (1 - t) ** 2))
        x0, x1 = int(round(cx - hw)), int(round(cx + hw))
        for x in range(x0, x1):
            low = 0
            for bx, bw, bh in bumps:
                d = abs(x + 0.5 - bx) / bw
                if d < 1:
                    low = max(low, bh * (1 - d * d))
            if i > h - 1 - low:
                continue
            u = (x + 0.5 - cx) / hw
            q = 4.1 + 1.5 * u + 0.6 * (1 - t) + streak[i // 4, x % 200]
            if i % 4 == 3:
                q -= 1.0
            if i < 2:
                q += 1.0
            if i >= h - 1 - low - 1:
                q = 2.0 + (u > 0)
            if x == x0:
                q = 1
            if x >= x1 - 1:
                q = 9
            img[y + i, x] = (
                GLOW[1] if q == 9 else THATCH[int(np.clip(q, 1, 7))]
            )


def cob_wall(x, y, w, h):
    for i in range(h):
        for j in range(w):
            u = j / w
            q = 3.0 + 1.9 * u if j > 1 + (i % 5 == 2) else 2
            if i < 2:
                q = 1.6 + (u > 0.8)
            if i == h - 1:
                q -= 1
            img[y + i, x + j] = LIME[int(np.clip(q, 1, 5))]
    rect(x + w - 1, y + 2, 1, h - 3, LIME[6])
    rect(x, y, 1, h, LIME[1])


def door(x, base, w, h, c=None):
    c = c or (BARK[2], BARK[3])
    rect(x - 1, base - h - 1, w + 2, h + 1, THATCH[1])
    rect(x, base - h, w, h, c[0])
    rect(x + w - 1, base - h, 1, h, c[1])


def cottage(x, base, w, wall, roof, seed, wins, doors, stack):
    """Cob and thatch, the shape of the game's cottages."""
    shadow(x, base, w, w * 1.1, 5)
    cob_wall(x, base - wall, w, wall)
    chimney(x + stack, base - wall - roof - 4, 10)
    thatch_roof(x + w / 2, base - wall - roof + 1, w / 2 + 2.6, roof + 1, seed)
    for wx in wins:
        window(x + wx, base - wall + 4)
    for dx in doors:
        door(x + dx, base, 4, 7)
    rect(x - 1, base, w + 2, 1, LAWN[0])


def hall(x, base):
    """The village hall: stone, tall arched windows, tiled hip roof, bell turret."""
    w, wall, roof = 46, 17, 17
    shadow(x, base, w, 40, 8)
    for i in range(wall):
        for j in range(w):
            u = j / w
            course = i % 4 == 3 or (j + (i // 4) * 3) % 7 == 0
            q = 1.9 + 1.4 * u - 0.8 * course
            if i < 2:
                q = 1
            img[base - wall + i, x + j] = STONE[int(np.clip(q, 1, 4))]
    for j in (0, 15, 30, w - 3):
        rect(x + j, base - wall + 1, 3, wall - 1, STONE[3])
        rect(x + j, base - wall + 1, 1, wall - 1, STONE[1])
        rect(x + j + 2, base - wall + 1, 1, wall - 1, STONE[4])
    chimney(x + 38, base - wall - roof - 7, 12)
    top = base - wall - roof
    for i in range(roof):
        inset = int(round((roof - 1 - i) * 0.72))
        x0, x1 = x - 3 + inset, x + w + 3 - inset
        for xx in range(x0, x1):
            hip = x1 - 1 - xx < (i * 0.62)
            q = 1.7 + 0.9 * (xx - x0) / (x1 - x0)
            if (xx + (i // 3) * 2) % 5 == 0 or i % 3 == 2:
                q -= 0.8
            if hip:
                q += 1.3
            if i == 0:
                q = 4
            if xx == x0:
                q = 0
            if xx == x1 - 1:
                q = 9
            img[top + i, xx] = GLOW[1] if q == 9 else ROOF[int(np.clip(q, 0, 4))]
    rect(x - 3, base - wall, w + 6, 1, ROOF[0])
    # Bell turret on the ridge.
    tx = x + 18
    rect(tx, top - 7, 9, 8, STONE[2])
    rect(tx + 7, top - 7, 2, 8, STONE[4])
    rect(tx + 3, top - 5, 3, 5, NIGHT)
    rect(tx + 4, top - 4, 1, 2, GLOW[0])
    for i in range(8):
        hw = i * 0.75
        for xx in range(int(tx + 4 - hw), int(tx + 5 + hw)):
            c = ROOF[1] if xx < tx + 4 else ROOF[3]
            put(xx, top - 15 + i, c)
        put(int(tx + 5 + hw) - 1, top - 15 + i, GLOW[1] if i > 1 else ROOF[4])
    rect(tx + 4, top - 18, 1, 3, THATCH[2])
    for wx in (7, 35):
        window(x + wx, base - 12, 4, 7)
        put(x + wx, base - 12, STONE[1])
        put(x + wx + 3, base - 12, STONE[1])
    door(x + 21, base, 5, 9)
    put(x + 20, base - 10, STONE[2])
    put(x + 26, base - 10, STONE[2])
    rect(x + 18, base - 1, 12, 1, STONE[3])
    rect(x - 1, base, w + 2, 1, LAWN[0])


def burrow(x, base, w, colours, seed):
    """A turf mound with an earth front, a round door and a round lit window."""
    shadow(x, base, w, 12, 4)
    h = 20
    n = noise1(W, 4, seed)
    clump = noise2(H, W, 2, 3, seed)
    mid = x + w / 2
    for xx in range(x - 2, x + w + 2):
        u = (xx + 0.5 - mid) / (w / 2 + 2)
        top = h * max(0, 1 - abs(u) ** 2.4) ** 0.6 + n[xx]
        for i in range(int(round(top))):
            y = base - 1 - i
            q = 1.5 + 1.2 * i / h + 1.2 * u + 0.7 * clump[y, xx]
            if i >= top - 1.5:
                q += 1.3
            c = LEAF[int(np.clip(q, 0, 5))]
            # The front is cut into the bank under a turf brow.
            brow = 13 - 7 * u * u + 0.7 * n[xx]
            if i < brow and abs(u) < 0.86:
                stone = (xx * 7 + y * 3) % 11 == 0
                c = ROOF[1] if u < 0.25 else ROOF[2]
                c = STONE[2] if stone else c
                if i > brow - 1.3:
                    c = LEAF[0]
            img[y, xx] = c
    dx, r = int(mid) - 3, 5
    for yy in range(-r - 1, 5):
        for xx in range(-r - 1, r + 2):
            d = math.hypot(xx, yy)
            if d < r + 1:
                img[base - 5 + yy, dx + xx] = THATCH[5] if xx - yy > 0 else THATCH[3]
            if d < r - 0.2:
                c = colours[1] if xx - yy > 5 else colours[0]
                img[base - 5 + yy, dx + xx] = c
    rect(dx - 4, base - 1, 9, 1, STONE[3])
    put(dx + 2, base - 5, GLOW[1])
    window(dx + 9, base - 7, 3, 3)


def mill(x, base):
    """The water mill: stone foot, boarded loft under thatch, wheel on its left."""
    w = 27
    shadow(x, base, w, 24, 4)
    for i in range(12):
        for j in range(w):
            q = 1.8 + 1.5 * j / w - 0.8 * (i % 3 == 2 or (j + i // 3 * 2) % 5 == 0)
            img[base - 12 + i, x + j] = STONE[int(np.clip(q, 1, 4))]
    for i in range(9):
        for j in range(w):
            q = 3.0 + 1.6 * j / w - 1.0 * (j % 4 == 0) - 1.2 * (i < 2)
            img[base - 21 + i, x + j] = THATCH[int(np.clip(q, 1, 6))]
    chimney(x + 19, base - 21 - 16, 9)
    thatch_roof(x + w / 2, base - 34, w / 2 + 2.6, 14, 7, 0.55)
    window(x + 11, base - 18, 4, 4)
    window(x + 19, base - 8, 3, 3)
    door(x + 11, base, 5, 8)
    # Wheel, half in the water.
    cx, cy, rad = x - 4, base - 5, 10
    for yy in range(-rad - 1, rad + 2):
        for xx in range(-rad - 1, rad + 2):
            d = math.hypot(xx, yy)
            a = math.degrees(math.atan2(yy, xx)) % 45
            spoke = min(a, 45 - a) * math.pi / 180 * d < 0.75
            if rad - 2.4 < d < rad + 0.4:
                lit = xx - yy > 3
                c = THATCH[5] if lit else THATCH[3]
                if a < 9:
                    c = THATCH[1]
            elif d <= rad - 2.4 and (spoke or d < 2):
                c = THATCH[4] if xx - yy > 0 else THATCH[2]
            elif d <= rad - 2.4:
                c = NIGHT
            else:
                continue
            put(cx + xx, cy + yy, c)


def bridge(x, y, w, h):
    """Timber bridge: planks run across, a rail on each side, posts in the water."""
    for yy in range(y, y + h):
        grow = (yy - y) // 10
        x0, x1 = x - grow, x + w + grow
        if yy < y + h - 4:
            rect(x0 - 8, yy + 3, 8, 1, WATER[0])
        for xx in range(x0, x1):
            q = 5 + (xx > x0 + w * 0.5) - 2 * ((yy - y) % 4 == 3)
            img[yy, xx] = THATCH[q]
        for xx, c in ((x0 - 2, 5), (x1, 7)):
            rect(xx, yy - 3, 2, 1, THATCH[c])
            put(xx + (2 if c == 5 else -1), yy - 3, THATCH[1])
    for k in range(4):
        yy = y + k * (h - 1) // 3
        grow = (yy - y) // 10
        for xx, c in ((x - grow - 2, 5), (x + w + grow, 7)):
            rect(xx - 1, yy - 6, 4, 8, THATCH[1])
            rect(xx, yy - 6, 2, 7, THATCH[c - 2])
            rect(xx, yy - 6, 2, 1, THATCH[c])


# ---------------------------------------------------------------- near slope and farm


def road(points, seed):
    """A cart track: (x, y, half width), two ruts and a grassy middle when wide."""
    n = noise2(H, W, 2, 7, seed)
    pts = np.array(points, float)
    ts = np.linspace(0, len(pts) - 1, 900)
    k = np.arange(len(pts))
    px, py, ph = (np.interp(ts, k, pts[:, i]) for i in range(3))
    win = np.hanning(121)
    win /= win.sum()
    px, py, ph = (np.convolve(np.pad(v, 60, "edge"), win, "valid") for v in (px, py, ph))
    best = np.full((H, W), 9.0)
    side = np.zeros((H, W))
    for cx, cy, hw in zip(px, py, ph):
        y0, y1 = int(max(0, cy - 2)), int(min(H, cy + 3))
        d = np.hypot((XX[y0:y1] - cx) / hw, (YY[y0:y1] - cy) / max(0.8, hw * 0.35))
        s = (XX[y0:y1] - cx) / hw
        upd = d < best[y0:y1]
        best[y0:y1][upd] = d[upd]
        side[y0:y1][upd] = s[upd]
    m = best + n * 0.12 < 1
    v = np.minimum(1.5 + 0.75 * n + 0.3 * side, 1.7)
    paint(m, v, PATH, 0.4, 1)
    wide = np.interp(YY, [300, 330], [0, 1]) > 0.3
    mid = m & (np.abs(side + n * 0.1) < 0.2) & wide
    img[mid] = LAWN[2]


def slope_line():
    return curve(
        [(0, 292), (90, 300), (200, 304), (300, 292), (360, 270), (410, 246)]
        + [(450, 232), (500, 222), (560, 210), (640, 196)]
    )


def draw_slope(top):
    mask = YY >= top[None, :]
    depth = YY - top[None, :]
    n = 0.7 * noise2(H, W, 9, 44, 71) + 0.45 * noise2(H, W, 3, 11, 72)
    v = 3.0 + 0.55 * n + 1.3 * np.exp(-depth / 9) - np.clip(depth - 34, 0, 90) / 45
    v += 1.0 * np.clip((XX - 380) / 160, 0, 1)
    paint(mask, v, LAWN[:7], 0.25, 2)
    # Grass tufts in small clumps, lit tips to the right.
    r = np.random.default_rng(73)
    for _ in range(230):
        x = int(r.integers(0, W))
        y = int(r.uniform(top[x] + 5, 330))
        k = [i for i, c in enumerate(LAWN) if tuple(img[min(y, H - 1), x]) == c]
        if not k or k[0] == 0:
            continue
        put(x, y, LAWN[k[0] - 1])
        put(x - 1, y - 1, LAWN[k[0] - 1])
        put(x + 1, y - 1, LAWN[min(6, k[0] + 1)])
        if y > 270:
            put(x + 2, y - 2, LAWN[min(6, k[0] + 1)])


def crop_field(corners, rows, seed, green):
    """Rows of crops: corners far left, far right, near right, near left."""
    a, b, c, d = (np.array(p, float) for p in corners)
    m = polymask(corners)
    img[m] = SOIL[1]
    r = np.random.default_rng(seed)
    for k in range(rows * 2 + 1):
        f = k / (rows * 2)
        p, q = a + (b - a) * f, d + (c - d) * f
        n = int(np.hypot(*(q - p)))
        for i in range(n * 2):
            t = i / (n * 2)
            x, y = p + (q - p) * t
            size = 1 + t
            if k % 2 == 0:
                put(int(x), int(y), SOIL[0])
                if t > 0.4:
                    put(int(x) + 1, int(y), SOIL[0])
            else:
                put(int(x) + 1, int(y), SOIL[2])
        if k % 2 == 1:
            i = 0.0
            while i < n:
                t = i / n
                x, y = p + (q - p) * t
                s = 1 + round(1.4 * t)
                x, y = int(x), int(y)
                rect(x - s, y - s, 2 * s, s + 1, green[0])
                rect(x - s + 1, y - s - (s > 1), 2 * s - 1, s, green[1])
                put(x + s - 1, y - s, green[2])
                if s > 1:
                    put(x, y - s - 1, green[2])
                i += 2.6 + 2.6 * t + r.uniform(0, 0.5)


def fence(points, size=6):
    """Post and rail fence through the points."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        for rail in (0.35, 0.72):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                t = (x - x0) / (x1 - x0)
                y = y0 + (y1 - y0) * t
                put(x, int(y - size * rail), THATCH[5])
                if size > 6:
                    put(x, int(y - size * rail) + 1, THATCH[2])
        n = max(1, round(math.hypot(x1 - x0, y1 - y0) / (size * 1.5)))
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i // n, y0 + (y1 - y0) * i // n
            rect(x, y - size, 1, size + 1, THATCH[2])
            rect(x + 1, y - size, 1, size + 1, THATCH[6])


def farmhouse(x, base):
    w, wall, roof = 50, 18, 22
    shadow(x, base, w, 44, 8)
    cob_wall(x, base - wall, w, wall)
    chimney(x + 35, base - wall - roof - 7, 16, 5)
    bumps = [(x + 13, 7, 5), (x + 38, 7, 5)]
    thatch_roof(x + w / 2, base - wall - roof + 2, w / 2 + 3.4, roof + 1, 9, 0.66, bumps)
    window(x + 11, base - wall - 1, 5, 4)
    window(x + 36, base - wall - 1, 5, 4)
    window(x + 9, base - 9, 5, 4)
    window(x + 37, base - 9, 5, 4)
    door(x + 22, base, 6, 10)
    for i in range(11):
        put(x + 31 + (i % 3 == 1), base - 1 - i, LEAF[2 + i % 2])
        if i % 4 == 2:
            put(x + 32, base - 1 - i, RED[1])
    rect(x + 20, base, 10, 1, STONE[3])
    rect(x - 1, base, 21, 1, LAWN[0])
    rect(x + 30, base, w - 29, 1, LAWN[0])


def barn(x, base):
    """The byre, gable end to us, boarded and thatched."""
    w = 27
    shadow(x, base, w, 16, 5)
    for i in range(24):
        hw = min(w / 2, 2 + i * 1.15)
        cx = x + w / 2
        for xx in range(int(round(cx - hw)), int(round(cx + hw))):
            u = (xx - x) / w
            q = 2.6 + 1.6 * u - 0.9 * (xx % 4 == 0)
            img[base - 24 + i, xx] = THATCH[int(np.clip(q, 1, 5))]
    for i in range(16):
        cx = x + w / 2
        hw = 1 + i * 1.12
        for s in (-1, 1):
            for k in range(4):
                xx = int(round(cx + s * hw)) - (s > 0) + (k - 2)
                c = THATCH[[2, 4, 4, 3][k]] if s < 0 else THATCH[[4, 5, 6, 7][k]]
                put(xx, base - 28 + i, GLOW[1] if s > 0 and k == 3 else c)
    rect(x + 8, base - 12, 11, 12, THATCH[1])
    rect(x + 9, base - 11, 9, 11, NIGHT)
    rect(x + 9, base - 3, 9, 3, THATCH[5])
    rect(x + 11, base - 19, 5, 4, THATCH[1])
    rect(x - 1, base, w + 2, 1, LAWN[0])


# ---------------------------------------------------------------- foreground


def leaf(x, y, angle, size, c, vein=None):
    ca, sa = math.cos(angle), math.sin(angle)
    r = int(size) + 1
    for yy in range(-r, r + 1):
        for xx in range(-r, r + 1):
            a, b = xx * ca + yy * sa, -xx * sa + yy * ca
            if abs(a) <= size and abs(b) <= 0.46 * size * (1 - (a / size) ** 2) + 0.25:
                put(int(x) + xx, int(y) + yy, vein if vein and abs(b) < 0.4 else c)


def limb(points, w0, w1):
    pts = np.array(points, float)
    ts = np.linspace(0, len(pts) - 1, 400)
    k = np.arange(len(pts))
    x, y = np.interp(ts, k, pts[:, 0]), np.interp(ts, k, pts[:, 1])
    win = np.hanning(61) / np.hanning(61).sum()
    x, y = (np.convolve(np.pad(v, 30, "edge"), win, "valid") for v in (x, y))
    ws = np.linspace(w0, w1, 400)
    for px, py, w in zip(x, y, ws):
        rect(int(px - w / 2), int(py - w / 2), max(1, int(w)), max(1, int(w)), BARK[0])
    for px, py, w in zip(x, y, ws):
        if w > 2.5:
            rect(int(px), int(py + w / 2) - 1, 1, 1, BARK[2])
    return list(zip(x, y))


def draw_branch():
    """An oak bough in the top left corner, dark, a few leaves lit through."""
    r = np.random.default_rng(80)
    arms = [
        ([(-10, 6), (30, 16), (78, 20), (128, 34)], 9, 2),
        ([(34, 16), (52, 34), (62, 56)], 5, 1),
        ([(84, 20), (112, 12), (152, 14)], 4, 1),
        ([(-8, 30), (12, 50), (18, 82)], 6, 1),
    ]
    spots, lines = [], []
    for pts, a, b in arms:
        line = limb(pts, a, b)
        spots += line[60::9]
        lines.append((pts, a, b))
    layers = ((NIGHT, 3, 4.6, 6), (LEAF[0], 3, 4.2, 6), (LEAF[1], 2, 3.8, 6))
    for c, per, size, spread in layers:
        for x, y in spots:
            for _ in range(per):
                leaf(
                    x + r.normal(0, spread),
                    y + r.normal(2, spread * 0.8),
                    r.uniform(0.2, 2.4),
                    size * r.uniform(0.75, 1.1),
                    c,
                )
    for pts, a, b in lines:
        limb(pts, a * 0.7, b)
    for x, y in spots:
        for _ in range(int(r.integers(0, 3))):
            c = (LEAF[2], LEAF[2], LEAF[2], LEAF[3], LEAF[3], LEAF[4])[int(r.integers(6))]
            leaf(x + r.normal(4, 5), y + r.normal(4, 5), r.uniform(0.3, 1.6), 3.4, c)


def draw_foreground():
    r = np.random.default_rng(84)
    top = curve(
        [(0, 304), (60, 316), (130, 332), (220, 344), (300, 350), (400, 350)]
        + [(470, 340), (540, 326), (600, 310), (640, 300)]
    )
    mask = YY >= top[None, :] + 4
    lane = np.abs(XX - 338) < 34
    mask &= ~lane
    img[mask] = NIGHT
    # Blades: dark at the back, some catching light at the tip.
    for layer, (dark, tip, n) in enumerate(
        ((LAWN[0], LAWN[3], 420), (NIGHT, LAWN[2], 420), (LAWN[0], LAWN[1], 520))
    ):
        for _ in range(n):
            x = r.uniform(-4, W + 4)
            i = int(np.clip(x, 0, W - 1))
            if abs(i - 338) < 36 - layer * 2:
                continue
            by = top[i] + 8 + layer * 8 + r.uniform(0, 10 + layer * 14)
            h = r.uniform(9, 19)
            lean = r.uniform(-0.35, 0.5)
            for k in range(int(h)):
                t = k / h
                px, py = x + lean * h * t * t, by - k
                put(int(px), int(py), tip if t > 0.72 and layer * 0.1 < lean else dark)
                if t < 0.45:
                    put(int(px) + 1, int(py), dark)
    for x, h in ((18, 44), (30, 34), (47, 38), (90, 26), (606, 40), (622, 50), (581, 30)):
        foxglove(x, int(top[x]) + 20, h, r)
    # Flowers of the hillside.
    heads = [(LIME[5], LIME[6], YELLOW[0]), (YELLOW[0], YELLOW[1], THATCH[4])]
    heads += [(BLUE[0], BLUE[1], YELLOW[1]), (RED[0], RED[1], NIGHT)]
    for _ in range(64):
        x = int(r.integers(4, W - 4))
        if abs(x - 338) < 40:
            continue
        kind = heads[int(r.choice(4, p=[0.4, 0.25, 0.2, 0.15]))]
        y = int(top[x] + r.uniform(0, 26))
        rect(x, y, 1, 9, LAWN[1])
        big = r.random() < 0.5
        put(x - 1, y, kind[0])
        put(x + 1, y, kind[1])
        put(x, y - 1, kind[1])
        put(x, y + 1, kind[0])
        put(x, y, kind[2])
        if big:
            for dx, dy, c in ((-2, 0, 0), (2, 0, 1), (0, -2, 1), (-1, -1, 0), (1, -1, 1)):
                put(x + dx, y + dy, kind[c])
            put(x - 1, y + 1, kind[0])
            put(x + 1, y + 1, kind[0])


# ---------------------------------------------------------------- the picture


def sheep(x, y):
    shade(polymask([(x, y), (x - 7, y + 2), (x + 3, y + 1)]))
    rect(x, y - 2, 4, 2, LIME[4])
    rect(x + 1, y - 3, 3, 1, LIME[6])
    put(x + 4, y - 2, THATCH[1])
    put(x, y, THATCH[1])
    put(x + 3, y, THATCH[1])


def mist_bank(y, depth, seed):
    """Still mist at the foot of the far woods: flat lenses, torn at the ends."""
    r = np.random.default_rng(seed)
    for k in range(24):
        cx, cy = r.uniform(-20, W + 20), y + r.uniform(-7, 2)
        half, thick = r.uniform(22, 70), r.uniform(0.6, depth / 3)
        tone = MTN[4] if k % 3 == 2 else FAR[3]
        if k % 3 == 2:
            half, thick = half * 0.6, 0.6
        for x in range(max(0, int(cx - half)), min(W, int(cx + half))):
            u = abs(x - cx) / half
            t = thick * (1 - u * u)
            for yy in range(int(round(cy - t)), int(round(cy + t * 0.6)) + 1):
                if u < 0.7 or (x // 3 + yy) % 3:
                    img[yy, x] = tone


def foxglove(x, base, h, r):
    """A spire of hanging bells, small at the top, over broad leaves."""
    rect(x, base - h, 1, h, LAWN[2])
    put(x, base - h - 1, LAWN[4])
    for k in range(5):
        a = (0.35, 2.8, 0.7, 2.45, 1.2)[k]
        leaf(x + round(4 * math.cos(a)), base - 3 - k, -a, 6, LAWN[1 + k % 2])
    for i in range(0, int(h * 0.64), 2):
        s = 1 + int(i * 3.2 / h)
        side = -1 if (i // 2) % 2 else 1
        y = base - h + i
        x0 = x + 1 if side > 0 else x - s
        rect(x0, y, s, 2, PINK[2] if side > 0 else PINK[1])
        put(x0 + (s if side > 0 else -1), y + 1, PINK[3] if side > 0 else PINK[1])
        rect(x0, y + 2, s, 1, PINK[0])


def main():
    draw_sky()
    cloud(70, 38, 150, 8, 1, (SKY[2], SKY[4], SKY[5]))
    cloud(560, 40, 190, 9, 2, (SKY[3], SKY[5], SKY[7]))
    cloud(478, 66, 96, 5, 3, (SKY[4], SKY[6], SKY[7]))
    cloud(190, 78, 80, 4, 5, (SKY[4], SKY[5], SKY[6]))
    draw_mountains()

    far = curve(
        [(0, 118), (70, 122), (150, 128), (220, 136), (300, 140), (380, 139)]
        + [(450, 135), (520, 129), (580, 121), (640, 116)]
    ) + 1.2 * noise1(W, 14, 40)
    draw_woods(far, FAR, 5, 3.2, 101, 0.35, 152)
    draw_floor()
    mist_bank(150, 4, 95)
    for x, w in ((228, 6), (237, 5), (262, 4), (290, 6), (296, 5), (424, 6), (431, 5), (470, 6), (548, 6), (541, 5), (604, 7), (612, 5), (344, 5), (384, 4)):
        crown(x, 151, w + 2, w + 1, WOOD, x)
    near = curve(
        [(0, 134), (50, 138), (100, 146), (150, 158), (190, 174), (215, 200), (640, 400)]
    )
    draw_woods(near, WOOD, 8, 4.6, 102, 0.3, 196)
    clear = polymask([(0, 196), (60, 186), (120, 180), (205, 184), (215, 200), (0, 214)])
    paint(clear, 3.2 + PATCH, LAWN, 0.3, 2)

    # The village.
    burrow(197, 197, 24, BLUE, 91)
    burrow(177, 199, 25, RED, 90)
    chimney(195, 175, 6, 3)
    road([(161, 252, 5), (161, 240, 5), (161, 230, 5), (156, 219, 7), (150, 214, 10), (152, 210, 12)], 6)
    road([(158, 217, 4), (176, 208, 3), (190, 202, 3)], 9)
    tree(118, 197, 18, 24, LEAF[1:], 5)
    hall(127, 208)
    cottage(86, 212, 27, 11, 12, 31, (4, 19), (11,), 18)
    tree(78, 217, 17, 24, LEAF[1:], 8)
    cottage(52, 229, 28, 11, 13, 33, (4, 20), (12,), 19)
    tree(103, 221, 10, 13, PINK, 14)
    cottage(110, 231, 29, 12, 13, 32, (4, 21), (12,), 6)
    mill(187, 238)
    tree(91, 236, 13, 18, LEAF[1:], 9)
    bridge(154, 231, 13, 25)
    for x, y in ((236, 200), (243, 203), (262, 196), (440, 194), (447, 197), (434, 199)):
        sheep(x, y)

    top = slope_line()
    # Trees that stand behind the slope's crest.
    for x, w, h, s in ((560, 15, 20, 4), (578, 24, 32, 1), (602, 28, 40, 2), (630, 32, 48, 3)):
        tree(x, int(top[min(x, W - 1)]) + 5, w, h, LEAF[1:], 200 + s, 7)
    hedge(372, 266, 436, 240, 7, 210)
    draw_slope(top)
    road([(338, 380, 30), (338, 350, 24), (322, 326, 17), (270, 300, 11)]
         + [(206, 282, 8), (172, 270, 6), (161, 260, 5), (161, 250, 5)], 7)
    road([(322, 322, 14), (390, 300, 10), (440, 280, 7), (465, 262, 6), (469, 240, 5)], 8)

    barn(505, 232)
    farmhouse(445, 241)
    tree(433, 244, 20, 26, PINK, 12, 7)
    crop_field([(486, 253), (546, 247), (586, 284), (490, 294)], 6, 3, LEAF[2:5])
    crop_field([(422, 262), (453, 257), (443, 284), (394, 292)], 4, 4, WOOD[1:4])
    fence([(482, 251), (550, 245), (596, 288)], 6)
    fence([(480, 298), (596, 288)], 8)
    draw_foreground()
    draw_branch()


def limit(count):
    """Merge the closest, least used colours until only count are left."""
    flat = img.reshape(-1, 3)
    cols, inv, n = np.unique(flat, axis=0, return_inverse=True, return_counts=True)
    inv, n = inv.reshape(-1), n.astype(float)
    f, to = cols.astype(float), np.arange(len(cols))
    live = list(range(len(cols)))
    while len(live) > count:
        best = None
        for i in live:
            for j in live:
                if i != j and n[i] <= n[j]:
                    d = ((f[i] - f[j]) ** 2 * (0.3, 0.59, 0.11)).sum() * n[i] ** 0.35
                    if best is None or d < best[0]:
                        best = (d, i, j)
        _, i, j = best
        to[to == i] = j
        n[j] += n[i]
        live.remove(i)
    img[:] = cols[to[inv]].reshape(H, W, 3)


if __name__ == "__main__":
    raise SystemExit(
        "title-valley.py: frozen since the shape pass of note 148. The PNG is the source;"
        " it refuses to overwrite."
    )
    main()
    limit(64)
    used = {tuple(c) for c in img.reshape(-1, 3)}
    Image.fromarray(img).quantize(256).save(OUT / "title-valley.png", optimize=True)
    back = np.array(Image.open(OUT / "title-valley.png").convert("RGB"))
    assert (back == img).all()
    (OUT / "title-valley.json").write_text(
        json.dumps({"cell": [W, H], "names": ["title-valley"]})
        .replace("{", "{ ")
        .replace("}", " }")
        + "\n"
    )
    print("colours", len(used))
    print("chimneys", CHIMNEYS)
    print("windows", WINDOWS)

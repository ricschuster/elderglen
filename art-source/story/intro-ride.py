"""Draw the cart ride of the opening (note 148): hills, road, post cart and mule.

Frozen since the shape pass (note 148): the PNG is the source and is edited by hand;
running this refuses to overwrite it.
Writes art/story/intro-{hills,road,cart,mule}.png with their name files. Uses the
title picture's colours and helpers, so the strips sit in front of it as one place.
"""

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "title"))
from title_common import ROOT, noise2, ramp  # noqa: E402

SPEC = importlib.util.spec_from_file_location(
    "title_valley", HERE.parent / "title" / "title-valley.py"
)
T = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(T)

OUT = ROOT / "art" / "story"
W = T.W
NONE = (255, 0, 255)
COAT = ramp("wool")
EARTH = ramp("dirt", 1, 2, 3, 4)


def put(x, y, c):
    """As the title's, but the strip goes round at its ends."""
    if 0 <= y < T.H:
        T.img[int(y), int(x) % W] = c


def rect(x, y, w, h, c):
    for yy in range(int(y), int(y + h)):
        for xx in range(int(x), int(x + w)):
            put(xx, yy, c)


T.put, T.rect = put, rect


def save(name, pixels, cell, names):
    """Magenta to transparent, then the sheet and its name file."""
    alpha = (pixels != np.array(NONE)).any(-1)
    out = np.dstack([pixels, alpha * 255]).astype(np.uint8)
    out[~alpha] = 0
    Image.fromarray(out).save(OUT / f"{name}.png", optimize=True)
    text = json.dumps({"cell": cell, "names": names})
    (OUT / f"{name}.json").write_text("{ " + text[1:-1] + " }\n")


def waves(parts):
    """A skyline that meets itself: (height, waves in the strip, phase)."""
    x = np.arange(W) / W * 2 * np.pi
    return sum(a * np.sin(k * x + p) for a, k, p in parts)


# ---------------------------------------------------------------- hills


def hill(top, base, seed, drop):
    """One rounded hill: light along its brow, cooler down the slope."""
    mask = T.YY >= top[None, :]
    depth = T.YY - top[None, :]
    slope = np.gradient(np.pad(top, 2, "wrap"))[2:-2]
    n = 0.42 * noise2(T.H, W, 5, 80, seed, True)
    n += 0.3 * noise2(T.H, W, 3, 20, seed + 1, True)
    v = base + n + 1.2 * np.exp(-depth / 5) + 2.2 * slope[None, :] - depth / drop
    T.paint(mask, v, T.LAWN[:7], 0.2, 2)


def hedge_row(points, size, seed):
    """A hedge over the points, crowns small enough to cross the seam."""
    r = np.random.default_rng(seed)
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, int(math.hypot(x1 - x0, (y1 - y0) * 1.5) / (size * 0.6)))
        for i in range(n):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            s = size * r.uniform(0.8, 1.3)
            k = int(r.integers(1 << 30))
            for dx in (-W, 0, W):
                if -12 < x + dx < W + 12:
                    T.crown(x + dx, y + 1, s * 1.35, s, T.WOOD, k)


def wall_run(x0, x1, line, h, seed):
    """Dry stone wall along a line of y, coping on top, lit from the right."""
    r = np.random.default_rng(seed)
    for x in range(x0, x1):
        y = int(round(line[x % W]))
        for i in range(h):
            row = i // 2
            joint = (x + row * 3 + int(line[(x // 6) % W])) % (5 + row % 2) == 0
            q = 2 + (((x // 5) * 7 + row * 5) % 4 == 0) - (joint or i == h - 1)
            if i == 0:
                q = 4 if x % 4 else 2
            put(x, y - h + i, T.STONE[q])
        put(x, y, T.LAWN[0])
        if r.random() < 0.2:
            put(x, y - 1, T.LAWN[2])


def draw_hills():
    T.img[:] = NONE
    back = 20 + waves([(5, 2, 0.4), (3.4, 3, 2.0), (1.6, 7, 1.0)])
    hill(back, 4.0, 301, 20)
    # Hedged fields on the far slope.
    for x0, x1, dy, seed in ((30, 190, 15, 1), (230, 420, 13, 2), (455, 690, 16, 3)):
        pts = [(x, back[x % W] + dy + 3 * math.sin(x / 40)) for x in range(x0, x1, 12)]
        hedge_row(pts, 5, 310 + seed)
    for x, dx, seed in ((110, 14, 1), (330, -12, 2), (560, 10, 3), (30, 8, 4)):
        y = back[x]
        hedge_row([(x, y + 3), (x + dx, y + 17)], 4, 320 + seed)
    # Copses along the brow: tall in the middle, low at the ends.
    r = np.random.default_rng(330)
    for cx, n in ((78, 6), (268, 4), (398, 7), (520, 3), (600, 4)):
        spots = [(cx + (i - (n - 1) / 2) * 9 + r.uniform(-2, 2), i) for i in range(n)]
        r.shuffle(spots)
        for x, i in spots:
            mid = 1 - abs(i - (n - 1) / 2) / n
            h = 13 + 11 * mid * r.uniform(0.7, 1)
            y = back[int(x)] + 5 + r.uniform(0, 3)
            if r.random() < 0.25:
                T.fir(int(x), int(y), int(h + 2), T.WOOD)
            else:
                T.tree(x, y, 13 + 5 * mid, h, T.LEAF[1:], int(r.integers(9999)), 4)

    front = 51 + waves([(4.5, 1, 1.2), (3.6, 4, 0.2), (1.4, 9, 2.0)])
    hill(front, 3.5, 341, 26)
    wall = front + 3
    wall_run(150, 372, wall, 7, 350)
    wall_run(468, 640, wall, 7, 351)
    hedge_row([(x, front[x % W] + 4) for x in range(372, 470, 8)], 7, 352)
    hedge_row([(x, front[x % W] + 4) for x in range(640, 790, 8)], 7, 353)
    for x, w, h, k in ((132, 24, 32, 1), (384, 20, 28, 2), (452, 27, 36, 3), (468, 17, 22, 4)):
        T.tree(x, front[x] + 6, w, h, T.LEAF[1:], 360 + k, 7)
    T.tree(226, front[226] + 5, 18, 22, T.PINK, 366, 6)
    for x, dy in ((288, 20), (297, 23), (312, 20), (548, 25), (560, 27)):
        T.sheep(x, int(back[x] + dy))
    top = (T.img[:140] != np.array(NONE)).any(-1).argmax(0)
    print("hills: lowest skyline row", int(top.max()))
    save("intro-hills", T.img[:140].copy(), [W, 140], ["intro-hills"])


# ---------------------------------------------------------------- road

WHEEL_ROW = 27  # the row of intro-road the near wheels stand on
ROAD_H = 188  # down to the foot of the tallest window, 180 below its middle


def draw_road():
    T.img[:] = NONE
    r = np.random.default_rng(400)
    edge = 6 + waves([(1.2, 3, 0.5), (0.8, 11, 1.5), (0.6, 23, 0.1)])
    low = noise2(T.H, W, 3, 32, 401, True)
    fine = noise2(T.H, W, 2, 10, 402, True)
    # Bank behind the road.
    v = 3.4 + 0.5 * low + 0.4 * fine - (T.YY - 6) / 9
    T.paint((T.YY >= edge[None, :]) & (T.YY < 20), v, T.LAWN[:6], 0.2, 1)
    for _ in range(420):
        x = int(r.integers(W))
        y = int(edge[x] + r.uniform(1, 8))
        h = int(r.integers(3, 7))
        lit = r.random() < 0.4
        for k in range(h):
            c = T.LAWN[4 if lit else 3] if k > h * 0.6 else T.LAWN[2 if lit else 1]
            put(x + (k > h * 0.7), y - k, c)
    # The road: worn earth, two ruts, a greener crown between them.
    top = 13 + waves([(0.8, 5, 0.2), (0.7, 13, 2.1)])
    bottom = 38 + waves([(0.9, 4, 1.1), (0.7, 17, 0.6)])
    road = (T.YY >= top[None, :]) & (T.YY < bottom[None, :])
    v = 1.75 + 0.42 * low + 0.35 * fine
    for y0, wide in ((17.5, 1.7), (27.5, 2.1)):
        d = np.abs(T.YY - y0 - 0.5 * low)
        v -= 1.5 * np.exp(-((d / wide) ** 2))
        v += 0.75 * np.exp(-(((T.YY - y0 - wide - 1.6) / 1.1) ** 2))
    v -= 0.9 * np.exp(-((T.YY - top[None, :]) / 1.2))
    T.paint(road, v, EARTH, 0.15, 2)
    for _ in range(150):
        x = int(r.integers(W))
        if noise2(1, W, 1, 40, 403, True)[0, x] < -0.1:
            continue
        y = int(22 + r.uniform(-1.5, 2.5))
        put(x, y, T.LAWN[2])
        put(x + 1, y - 1, T.LAWN[4])
        put(x - 1, y - 1, T.LAWN[1])
        put(x + 1, y, T.LAWN[1])
    # Puddles in the near rut hold the sky; a few stones.
    for cx, w in ((96, 17), (342, 22), (531, 14)):
        for yy, half in ((-1, 0.6), (0, 1), (1, 0.75)):
            for x in range(int(-w / 2 * half), int(w / 2 * half)):
                c = T.SKY[7] if yy < 1 and x > -w * 0.15 else T.SKY[5]
                put(cx + x, 32 + yy, c)
        rect(cx - w // 2 + 3, 30, int(w * 0.6), 1, EARTH[0])
    for _ in range(26):
        x, y = int(r.integers(W)), int(r.choice([14, 21, 24, 34, 36]))
        rect(x, y, 3, 1, T.STONE[2])
        rect(x + 1, y - 1, 2, 1, T.STONE[4])
        rect(x, y + 1, 3, 1, EARTH[0])
    # Near verge: lit grass at the lip, dark toward the bottom.
    verge = T.YY >= bottom[None, :]
    v = 3.3 + 0.4 * low + 0.3 * fine - (T.YY - 38) / 7
    T.paint(verge, v, [T.NIGHT] + T.LAWN[:5], 0.2, 1)
    for i in range(1900):
        x = r.uniform(0, W)
        y = 39 + (i / 1900) * 62
        h = r.uniform(5, 9) + (y - 39) * 0.12
        t = (y - 39) / 24
        dark = [T.LAWN[2], T.LAWN[1], T.LAWN[0], T.NIGHT][int(min(3, t * 2))]
        tip = [T.LAWN[4], T.LAWN[3], T.LAWN[2], T.LAWN[0]][int(min(3, t * 1.7))]
        lean = r.uniform(-0.3, 0.45)
        for k in range(int(h)):
            s = k / h
            put(x + lean * h * s * s, y - k, tip if s > 0.62 else dark)
    heads = [(T.LIME[5], T.LIME[6], T.YELLOW[0]), (T.YELLOW[0], T.YELLOW[1], T.THATCH[4])]
    heads += [(T.BLUE[0], T.BLUE[1], T.YELLOW[1]), (T.RED[0], T.RED[1], T.NIGHT)]
    for group in range(26):
        gx = group * W / 26 + r.uniform(-9, 9)
        kind = heads[int(r.choice(4, p=[0.4, 0.27, 0.18, 0.15]))]
        for _ in range(int(r.integers(2, 6))):
            x, y = int(gx + r.normal(0, 7)), int(r.uniform(43, 62))
            rect(x, y, 1, 6, T.LAWN[1])
            for dx, dy, k in ((-1, 0, 0), (1, 0, 1), (0, -1, 1), (0, 1, 0), (0, 0, 2)):
                put(x + dx, y + dy, kind[k])
            if y > 50:
                for dx, dy, k in ((-1, -1, 0), (1, -1, 1), (-1, 1, 0), (1, 1, 0)):
                    put(x + dx, y + dy, kind[k])
    # Nearest of all: broad leaves and long blades, nearly night.
    for i in range(64):
        x, y = r.uniform(0, W), 96 + (i / 64) * 96
        n = int(r.integers(3, 6))
        for k in range(n):
            a = math.pi * (0.2 + 0.6 * (k + 0.5) / n)
            size = 6 + (y - 92) * 0.05
            c = T.LAWN[1] if k == 0 and y < 140 else T.LAWN[0]
            tip = (x + size * math.cos(a), y - size * math.sin(a), -a)
            T.leaf(*tip, size + 1.6, T.NIGHT)
            T.leaf(*tip, size, c)
    for i in range(420):
        x, y = r.uniform(0, W), 88 + (i / 420) * 108
        h, lean = r.uniform(12, 24), r.uniform(-0.4, 0.5)
        for k in range(int(h)):
            s = k / h
            c = T.LAWN[0] if s > 0.6 else T.NIGHT
            put(x + lean * h * s * s, y - k, c)
            if s < 0.6:
                put(x + lean * h * s * s + 1, y - k, c)
    for x, h in ((58, 24), (66, 19), (251, 22), (412, 25), (421, 18), (586, 21)):
        T.foxglove(x, 66, h, r)
    save("intro-road", T.img[:ROAD_H].copy(), [W, ROAD_H], ["intro-road"])


# ---------------------------------------------------------------- small canvases

FINE = 6


class Small:
    """A little picture built from parts, each a filled outline on a fine grid."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = np.full((h, w, 3), NONE, np.uint8)

    def cover(self, points):
        im = Image.new("L", (self.w * FINE, self.h * FINE))
        ImageDraw.Draw(im).polygon([(x * FINE, y * FINE) for x, y in points], fill=1)
        a = np.array(im).reshape(self.h, FINE, self.w, FINE).mean((1, 3))
        return a > 0.5

    def bar(self, a, b, wa, wb):
        """The outline of a tapering bar from a to b."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        n = np.array([-d[1], d[0]]) / max(1e-6, np.hypot(*d))
        return [a + n * wa / 2, b + n * wb / 2, b - n * wb / 2, a - n * wa / 2]

    def fill(self, mask, tone, colours):
        ys, xs = np.nonzero(mask)
        for y, x in zip(ys, xs):
            q = tone(x + 0.5, y + 0.5) if callable(tone) else tone
            self.px[y, x] = colours[int(np.clip(q, 0, len(colours) - 1))]

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[int(y), int(x)] = c

    def box(self, x, y, w, h, c):
        self.px[y : y + h, x : x + w] = c

    def line(self, a, b, c):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
        for i in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            self.dot(round(x), round(y), c)

    def solid(self):
        return (self.px != np.array(NONE)).any(-1)

    def outline(self, c):
        """Darken the rim just outside the shape."""
        m = self.solid()
        g = m.copy()
        g[1:] |= m[:-1]
        g[:-1] |= m[1:]
        g[:, 1:] |= m[:, :-1]
        g[:, :-1] |= m[:, 1:]
        self.px[g & ~m] = c


# ---------------------------------------------------------------- cart

OAK = ramp("thatch")
SACK = ramp("cream")
SHAFT = 30  # row of the shafts in the cart's cell


def sack(s, x, y, w, h):
    """A full mail sack, its neck tied; (x, y) is its lower left."""
    for i in range(h):
        t = (i + 0.5) / h
        half = w / 2 * math.sqrt(max(0, 1 - (2 * t - 1) ** 2 * (0.75 if t > 0.5 else 0.95)))
        for xx in range(int(round(x + w / 2 - half)), int(round(x + w / 2 + half))):
            u = (xx + 0.5 - x) / w
            q = 1.3 + 2.4 * u - 1.4 * t + 0.6
            s.dot(xx, y - h + i, SACK[int(np.clip(q, 1, 4))])
    cx = x + w // 2
    s.box(cx - 1, y - h - 2, 3, 2, SACK[2])
    s.dot(cx + 1, y - h - 2, SACK[4])
    s.box(cx - 1, y - h, 3, 1, T.RED[0])


def wheel(s, cx, cy, rad, turn):
    for y in range(s.h):
        for x in range(s.w):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if d > rad:
                continue
            a = (math.degrees(math.atan2(dy, dx)) - turn) % 45
            a = min(a, 45 - a) * math.pi / 180 * d
            lit = dx - dy
            if d > rad - 1:
                c = T.STONE[3] if lit > 6 else T.STONE[1]
            elif d > rad - 3:
                c = OAK[5] if lit > 2 else OAK[3]
            elif d > rad - 4:
                c = OAK[1]
            elif d < 2.6:
                c = T.STONE[4] if lit > 1 else T.STONE[2]
            elif d < 3.6:
                c = OAK[1]
            elif a < 0.85:
                c = OAK[6] if lit > 0 else OAK[4]
            else:
                continue
            s.px[y, x] = c


def draw_cart(turn):
    s = Small(72, 48)
    # The trunk and the sacks, behind the seats.
    s.box(3, 12, 16, 11, OAK[3])
    s.box(3, 12, 16, 1, OAK[5])
    s.box(3, 15, 16, 1, OAK[1])
    for x in (5, 15):
        s.box(x, 12, 2, 11, T.STONE[2])
        s.box(x, 12, 2, 1, T.STONE[4])
    s.box(18, 13, 1, 10, OAK[5])
    s.box(10, 15, 2, 2, T.GLOW[0])
    sack(s, 2, 12, 9, 8)
    sack(s, 9, 12, 10, 9)
    # Shaft, footboard and body.
    s.box(46, SHAFT, 26, 1, OAK[6])
    s.box(46, SHAFT + 1, 26, 1, OAK[3])
    s.fill(s.cover([(50, 34), (50, 30), (55, 21), (57, 21), (53, 34)]), 4, OAK)
    s.line((56, 21), (53, 30), OAK[6])
    side = s.cover([(1, 22), (52, 22), (50.5, 34), (3, 34)])

    def board(x, y):
        plank = int(y - 22) // 4
        q = 3.4 + 1.5 * x / 52 - 1.7 * (int(y - 22) % 4 == 3)
        return q - 0.8 * ((int(x) * 5 + plank * 17) % 23 < 2)

    s.fill(side, board, OAK)
    s.box(1, 22, 51, 1, OAK[7])
    s.box(1, 23, 51, 1, OAK[2])
    for x in (4, 20, 35, 48):
        s.box(x, 23, 2, 11, OAK[2])
        s.box(x + 1, 23, 1, 11, OAK[6])
    # The post horn, painted on a red plate.
    s.box(38, 24, 9, 8, T.RED[0])
    s.box(38, 24, 9, 1, T.RED[1])
    for x, y in ((40, 27), (40, 28), (41, 29), (42, 29), (43, 28), (43, 27), (42, 26), (41, 26)):
        s.dot(x, y, T.GLOW[1])
    for x, y in ((44, 26), (45, 25), (45, 26), (45, 27), (39, 26)):
        s.dot(x, y, T.GLOW[0])
    s.box(4, 34, 46, 1, OAK[1])
    s.box(22, 34, 10, 2, OAK[2])
    s.outline(OAK[0])
    s.box(70, SHAFT, 2, 1, OAK[6])
    s.line((47, 20), (52, 16), T.BARK[0])
    # The far wheel shows as a dark rim; the near one turns.
    wheel(s, 27, 36, 12, turn)
    return s


# ---------------------------------------------------------------- mule

TRACE = SHAFT - 8  # the shaft's row in the mule's cell (40 high against 48)
LEGS = (
    # hip x, hip y, hind leg, far side, beat
    (10.5, 21.5, True, True, 0.5),
    (27.5, 21.5, False, True, 0.75),
    (9.0, 21.5, True, False, 0.0),
    (25.5, 21.5, False, False, 0.25),
)


def foot(beat):
    """Where a foot is in the walk: on the ground for 5 of 8 parts, then lifted."""
    if beat < 0.625:
        return 5.5 - 11 * beat / 0.625, 0.0
    t = (beat - 0.625) / 0.375
    return -5.5 + 11 * t, 4.2 * math.sin(math.pi * t)


def joint(hip, end, a, b, back):
    """The knee of a two part leg; the hock bends back, the knee forward."""
    d = np.array(end) - np.array(hip)
    n = min(np.hypot(*d), a + b - 0.05)
    along = (a * a - b * b + n * n) / (2 * n)
    off = math.sqrt(max(0, a * a - along * along))
    u = d / np.hypot(*d)
    side = np.array([-u[1], u[0]]) * (1 if back else -1)
    return np.array(hip) + u * along + side * off


def draw_mule(frame):
    s = Small(44, 40)
    beat = frame / 4
    nod = 1 if frame % 2 else 0

    def leg(hx, hy, hind, far, phase):
        fx, lift = foot((beat + phase) % 1)
        ground = 37.3 if far else 38.3
        end = (hx + fx + (0 if hind else 0.5), ground - lift)
        knee = joint((hx, hy), end, 8.6, 9.6, hind)
        dim = 1 if far else 0
        s.fill(s.cover(s.bar((hx, hy - 2), knee, 6.4, 3.6)), 3.2 - dim, COAT)
        s.fill(s.cover(s.bar(knee, end, 3.3, 2.4)), 3.0 - dim, COAT)
        if not far:
            s.line((knee[0] + 0.7, knee[1]), (end[0] + 0.5, end[1] - 2), COAT[4])
        x, y = int(round(end[0] - 1.4)), int(round(end[1]))
        s.box(max(0, x), y - 1, 3, 2, COAT[0])
        s.dot(x + 2, y - 1, COAT[1 if far else 2])

    for part in LEGS[:2]:
        leg(*part)
    s.outline(COAT[0])
    # Tail.
    sway = (0, 0.6, 0, -0.6)[frame]
    s.fill(s.cover(s.bar((6.5, 14), (4 + sway / 2, 22), 1.8, 1.8)), 2, COAT)
    s.fill(s.cover(s.bar((4 + sway / 2, 21), (3.6 + sway, 29), 2.6, 1.8)), 1, COAT)
    for part in LEGS[2:]:
        leg(*part)
    body = [(5.5, 17), (7, 13.6), (10.5, 12), (15, 12.6), (20, 13), (25, 11.6)]
    body += [(29, 13.5), (31, 18), (29.5, 23), (25, 25.4), (17, 26.2), (11, 24.6), (7, 22.5)]

    def coat(x, y):
        roll = (y - 12) / 14
        q = 4.0 - 2.5 * roll + 0.8 * (x - 18) / 14
        if (x - 10) ** 2 / 20 + (y - 17) ** 2 / 22 < 1:
            q += 0.45
        if 14 < x < 24 and y > 23.6:
            q += 1.3  # pale belly
        return q

    head_y = nod
    far_ear = [(33.6, 9), (35.2, 2.2), (36.6, 0.6), (37.2, 3), (36.4, 9)]
    s.fill(s.cover([(x, y + head_y) for x, y in far_ear]), 1, COAT)
    s.fill(s.cover(body), coat, COAT)
    neck = [(22.5, 12.8), (29.5, 8.5 + head_y), (34.5, 8 + head_y), (35.5, 13 + head_y)]
    neck += [(32, 15.5), (31, 20), (27, 20.5)]
    s.fill(s.cover(neck), lambda x, y: 2.5 + (x - 28) * 0.24 - (y - 12) * 0.05, COAT)
    head = [(30.6, 9), (34, 7.2), (37, 8.6), (40.4, 13), (43, 17), (42.4, 20.6)]
    head += [(38.8, 21), (35.4, 17.4), (32, 15.6)]
    head = [(x, y + head_y) for x, y in head]

    def face(x, y):
        y -= head_y
        if x + y * 0.8 > 53.6:
            return 5  # mealy muzzle
        return 3.1 + (x - y * 0.6 - 28) * 0.16

    s.fill(s.cover(head), face, COAT)
    ear = [(30.6, 10), (28.2, 3), (29, 0), (31, 1), (34, 9)]
    s.fill(s.cover([(x, y + head_y) for x, y in ear]), lambda x, y: 2.6 + (x > 30.8), COAT)
    s.line((30, 3 + head_y), (31, 7 + head_y), COAT[1])
    s.line((23, 11), (29, 8 + head_y), COAT[1])
    s.line((24, 11), (29, 9 + head_y), COAT[1])
    s.outline(COAT[0])
    # Eye half shut, nostril, mouth.
    s.box(35, 11 + head_y, 2, 1, COAT[1])
    s.box(35, 12 + head_y, 2, 1, COAT[0])
    s.dot(41, 17 + head_y, COAT[1])
    s.line((38, 19 + head_y), (40, 19 + head_y), COAT[2])
    # Harness: collar, pad and girth, breeching, shaft, bridle, rein.
    strap, shine = T.BARK[1], T.BARK[3]
    for k in range(3):
        s.line((26 + k, 11 + k // 2), (29 + k, 21), [strap, shine, T.RED[0]][k])
    s.line((17, 12), (17, 25), strap)
    s.line((18, 13), (18, 25), shine)
    s.box(15, 11, 6, 2, T.RED[0])
    s.box(15, 11, 6, 1, T.RED[1])
    s.line((6, 18), (17, 18), strap)
    s.line((10, 12), (10, 18), strap)
    s.box(0, TRACE, 30, 1, OAK[6])
    s.box(0, TRACE + 1, 30, 1, OAK[3])
    s.box(17, TRACE - 1, 2, 4, T.GLOW[0])
    s.line((36, 9 + head_y), (33, 16 + head_y), strap)
    s.line((40, 14 + head_y), (37, 18 + head_y), strap)
    s.line((34, 14 + head_y), (37, 17 + head_y), strap)
    s.dot(37, 18 + head_y, T.GLOW[0])
    s.line((36, 17 + head_y), (27, 11), T.BARK[0])
    s.line((27, 11), (0, 8), T.BARK[0])
    return s


def main():
    draw_hills()
    draw_road()
    carts = [draw_cart(t).px for t in (0, 15, 30)]
    save("intro-cart", np.hstack(carts), [72, 48], ["intro-cart", "intro-cart-1", "intro-cart-2"])
    mules = [draw_mule(f).px for f in range(4)]
    save("intro-mule", np.hstack(mules), [44, 40], [f"intro-mule-{f}" for f in range(4)])
    print("wheels stand on row", WHEEL_ROW, "of intro-road")


if __name__ == "__main__":
    raise SystemExit(
        "intro-ride.py: frozen since the shape pass of note 148. The PNG is the source;"
        " it refuses to overwrite."
    )
    main()

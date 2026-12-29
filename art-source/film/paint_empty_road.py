"""Paint shot `empty-road` of the story film (note 151): a dark house, a drifted road, one far light.

Writes art-source/film/pictures/empty-road.png (the light out), empty-road-light.png (2 cells of the far
light with its shine on snow and ice) and empty-road.json. Refuses to overwrite them
unless given --force.

The land is a height field seen from standing height on the hill, so drifts, banks and the
road's bends hide each other as they should. Everything then becomes a material and a step
on that material's ramp, as in paint_doorsill.py. Falling snow is added by the film.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
sys.path.insert(0, str(ROOT / "art-source" / "film"))
import paint_highsill as kit  # noqa: E402  (its textures and slanted faces, not its picture)
from paint_doorsill import ramp, road_lamp  # noqa: E402
from title_common import clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
kit.H = H
for name in ("img", "mat", "lvl", "own", "cellx", "celly", "hazy", "shade"):
    setattr(kit, name, getattr(kit, name)[:H])  # its canvas is taller
YY, XX = np.mgrid[0:H, 0:W]
mat, lvl, hazy = kit.mat, kit.lvl, kit.hazy
STONE, COB, WOOD, THATCH, GRASS, PATH, VOID, IRON = range(1, 9)
SNOW, ICE, FIR, SKY = 20, 21, 22, 23
NIGHT = dict(kit.NIGHT)
NIGHT[SNOW] = ramp("19254a 253357 314268 41527b 53658d 7081a6")
NIGHT[ICE] = ramp("080f26 0b142d 0f1b38 172747 4a5c84 6b7ca3")
NIGHT[FIR] = ramp("0d1530 131f3b 1a2945 253755 3b4d70 52658b")
NIGHT[SKY] = ramp("121936 18213f 202a4b 2a3558 354165 414e73")
NIGHT[GRASS] = ramp("10152a 1c2036 2d2d42 41394a 584a55 6f5d62")  # dead stalks
NIGHT[COB] = ramp("10132b 1d2140 2b3052 3a4064 4a5074 5b6184")
HAZE = np.array(rgb("35426a"), float)
HORIZON, EYE, F = 150, 3.2, 500.0


# ---------------------------------------------------------------- helpers


def poly(points):
    im = Image.new("1", (W, H))
    ImageDraw.Draw(im).polygon([tuple(p) for p in points], fill=1)
    return np.array(im)


def lay(mask, m, v):
    """Lay a material over a mask, its steps from a whole-picture array or one number."""
    ys, xs = np.nonzero(mask)
    kit.lay(ys, xs, m, np.broadcast_to(np.asarray(v, float), (H, W))[ys, xs])


def put(x, y, m, v):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        mat[y, x], lvl[y, x], hazy[y, x] = m, int(np.clip(v, 0, 5)), kit.state["haze"]


def timber(points, seed, tone=2, along="y"):
    """A hewn piece with grain down its length, pale above and left, dark below and right."""
    m = poly(points)
    g = noise2(H, W, 16, 1.8, seed) if along == "y" else noise2(H, W, 1.8, 16, seed)
    v = tone + (g > 0.36) - (g < -0.42)
    up = m & ~np.roll(m, 1, 0) | m & ~np.roll(m, 1, 1)
    low = m & ~np.roll(m, -1, 0) | m & ~np.roll(m, -1, 1)
    v = np.where(low, 0, np.where(up, tone + 1.5, v))
    lay(m, WOOD, v)


def spline(points, n=60):
    p = np.array(points, float)
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for t in np.linspace(0, 1, n, endpoint=False):
            q = 2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2
            out.append(0.5 * (q + (3 * b - a - 3 * c + d) * t**3))
    return np.array(out + [p[-1]])


# ---------------------------------------------------------------- the lie of the land, in metres

#: Middle of the road: across, away. From the house, over the brow, down to the river, up to the light.
ROAD = spline([(3.6, 6.4), (1.0, 8.4), (-1.0, 11.0), (-0.9, 15), (-2.2, 20), (-6.4, 26), (-14, 36), (-24, 50), (-30, 66), (-27, 86), (-22, 106), (-40, 130), (-78, 152), (-99, 184), (-112, 238)])
RIVER = spline([(230, 760), (90, 560), (128, 430), (-10, 330), (-6, 270), (-78, 214), (-96, 172), (-150, 150), (-260, 146)])


def along(line, x, z, squash=1.0):
    """How far each point is from a line, coarse but quick: by its nearest sample."""
    best = np.full(x.shape, 1e9)
    for px, pz in line[:: 2 if len(line) > 300 else 1]:
        best = np.minimum(best, (x - px) ** 2 + ((z - pz) * squash) ** 2)
    return np.sqrt(best)


def swell(x, z, cx, cz, seed):
    return kit.vn(x, z, cx, cz, seed)


def ease(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def height(x, z, road, river):
    h = -1.2 * ease(13, 26, z) - 13 * ease(22, 84, z) - 4.8 * ease(84, 200, z) + 7 * ease(260, 700, z)
    h = h + 0.030 * np.clip(z - 14, 0, 40) * swell(x, z, 9, 14, 3)
    h = h + (ease(60, 160, z) * 0.55 + ease(200, 330, z)) * (swell(x, z, 60, 34, 4) + 0.35 * swell(x, z, 23, 15, 5))
    h = h + ease(230, 420, z) * 6 * swell(x, z, 170, 90, 6)
    # Wind-laid drifts, long and leaning, sharp on one side.
    near = 1 - ease(26, 70, z)
    a = x * 0.8 + z * 0.55
    b = -x * 0.35 + z * 0.8
    d = kit.vn(a, b, 3.4, 1.7, 7)
    h = h + near * (0.17 * d + 0.12 * np.maximum(0, kit.vn(a, b, 5.5, 2.4, 8)) ** 0.7)
    # The road: sunk, a bank thrown up on each side, filled where the drifts cross it.
    fill = np.clip(0.5 + 1.1 * kit.vn(x, z, 5, 3.1, 9), 0.12, 1)
    half = 1.45 + 0.02 * np.maximum(0, z - 40)
    cut = 1 - ease(half * 0.55, half * 1.1, road)
    bank = np.exp(-(((road - half * 1.35) / 0.5) ** 2))
    k = 1 + 0.9 * ease(50, 110, z)
    h = h - k * 0.55 * cut * fill + k * 0.36 * bank * (0.6 + 0.6 * kit.vn(x, z, 2.7, 2.7, 10))
    # The river lies in its own bed.
    h = h - 0.9 * (1 - ease(8, 13, river))
    return h


def cast_land():
    """For every column, the ground each pixel sees."""
    n = 1500
    zs = 6.4 * (900 / 6.4) ** np.linspace(0, 1, n)
    x = (np.arange(W)[None, :] + 0.5 - 320) / F * zs[:, None]
    z = np.repeat(zs[:, None], W, 1)
    road, river = along(ROAD, x, z), along(RIVER, x, z)
    h = height(x, z, road, river)
    y = HORIZON + F * (EYE - h) / z
    top = np.minimum.accumulate(y, 0)
    dx = np.gradient(h, axis=1) / np.maximum(1e-6, np.gradient(x, axis=1))
    dz = np.gradient(h, axis=0) / np.gradient(z, axis=0)
    # Along a screen column x moves with z: take that share out again.
    dz = dz - dx * (np.arange(W)[None, :] + 0.5 - 320) / F
    out = {}
    pick = np.full((H, W), -1)
    for c in range(W):
        k = np.searchsorted(-top[:, c], -(np.arange(H) + 0.5))
        k[k >= n] = -1
        pick[:, c] = k
    seen = pick >= 0
    for name, a in (("x", x), ("z", z), ("road", road), ("river", river), ("dx", dx), ("dz", dz), ("h", h)):
        out[name] = np.where(seen, np.take_along_axis(a, np.maximum(0, pick), 0), 0)
    out["seen"] = seen
    return out


def spot(x, z, g=None):
    """Where a point on the ground stands in the picture, and pixels to a metre there."""
    a, b = np.array([[float(x)]]), np.array([[float(z)]])
    h = height(a, b, along(ROAD, a, b), along(RIVER, a, b))[0, 0]
    return 320 + F * x / z, HORIZON + F * (EYE - h) / z, F / z


# ---------------------------------------------------------------- sky, far land


def draw_sky():
    v = np.interp(YY, [0, 40, 90, 130, 152], [0.7, 1.4, 2.4, 3.5, 4.4])
    # Snow cloud: broad sagging bellies, paler where the hidden moon stands, left of the middle.
    warp = 12 * noise2(H, W, 30, 60, 21)
    yy = np.clip(YY + warp, 0, H - 1).astype(int)
    v = v + 0.95 * noise2(H, W, 13, 105, 22)[yy, XX] + 0.4 * noise2(H, W, 6, 34, 23)[yy, XX]
    v = v + 0.9 * np.exp(-(((XX - 176) / 150) ** 2) - ((YY - 78) / 44) ** 2)
    v = clean(np.clip(np.floor(v), 0, 5).astype(int), np.ones((H, W), bool), 3)
    lay(np.ones((H, W), bool), SKY, v)


PEAKS = [(0, 128), (34, 120), (58, 125), (92, 108), (120, 98), (139, 109), (158, 104), (196, 122), (238, 117), (268, 103), (296, 88), (318, 100), (338, 96), (372, 116), (420, 122), (640, 118)]


def draw_far():
    xs, ys = zip(*PEAKS)
    top = np.interp(np.arange(W), xs, ys) + 1.3 * noise1(W, 9, 31) + 0.8 * noise1(W, 4, 32)
    deep = YY - top[None, :]
    # Each summit throws a ribbed edge down its middle: pale to the left of it, dark to the right.
    v = np.full((H, W), 2.4)
    summits = [(34, 120), (120, 98), (158, 104), (296, 88), (338, 96), (420, 122)]
    for k, (px, py) in enumerate(summits):
        a = 0 if k == 0 else (summits[k - 1][0] + px) // 2
        b = W if k == len(summits) - 1 else (summits[k + 1][0] + px) // 2
        fall = YY - py
        edge = px + (0.28 if k % 2 else -0.22) * fall + 7 * kit.vn(YY, 0 * YY + k, 11, 1, 37) * np.clip(fall / 14, 0, 1)
        far = XX - edge
        rib = kit.vn(far - 0.75 * fall * np.sign(far), fall * 0.6, 8, 21, 33 + k)
        tone = np.where(far < 0, 3.1, 1.75) + 1.0 * rib - 0.012 * fall
        here = (XX >= a + 9 * kit.vn(YY, 0 * YY, 9, 1, 50 + k)) & (XX < b + 12)
        v = np.where(here, tone, v)
    kit.state["haze"] = 0.42
    m = (deep >= 0) & (YY < 200)
    v = clean(np.clip(np.floor(v), 1, 4).astype(int), m, 3)
    lay(m, SNOW, v)
    # Woods at the mountains' feet, a ragged dark line with snow on its shoulders.
    for base, high, seed, haze in ((141, 5, 35, 0.4), (150, 6, 36, 0.28)):
        kit.state["haze"] = haze
        edge = base + 5 * noise1(W, 60, seed) + 2 * noise1(W, 17, seed + 9)
        r = np.random.default_rng(seed)
        lay((YY > edge[None, :]) & (YY < 200), FIR, 1.4 + 0.8 * noise2(H, W, 2.5, 6, seed))
        x = -3
        while x < W + 3:
            t = high * r.uniform(0.6, 1.35)
            fir(x, edge[int(np.clip(x, 0, W - 1))] + 2, t, r, 0.6)
            x += int(r.integers(2, 6))


def fir(x, base, high, r, white=0.8):
    """One small fir: a stack of drooping skirts, snow on the left of each."""
    n = max(2, round(high / 4))
    for j in range(int(high) + 1):
        t = j / max(1, high)
        tier = (t * n) % 1
        half = high * 0.24 * (0.25 + 0.75 * t) * (0.66 + 0.5 * tier) + 0.3
        for i in range(-int(half), int(half) + 1):
            u = i / max(half, 0.6)
            v = 2 - (u > 0.3) - (tier > 0.75)
            if tier < 0.55 and u < 0.35 and r.random() < white:
                v = 4 if u < 0 else 3
            put(x + i, base - high + j, FIR, v)


# ---------------------------------------------------------------- the snow on the ground


def draw_ground(g):
    m = g["seen"]
    nx, ny, nz = -g["dx"], 1.0, -g["dz"]
    n = np.sqrt(nx**2 + ny**2 + nz**2)
    # A pale sky behind and to the left; what falls away to the right is in shade.
    lit = (-0.62 * nx + 0.62 * ny + 0.42 * nz) / n
    z = g["z"]
    gain = 4.2 + 2.2 * ease(40, 160, z)
    v = 2.75 + gain * (lit - 0.6)
    v = v + 0.22 * kit.vn(XX, YY * 3.0, 34, 16, 41) + 0.2 * (1 - ease(20, 60, z)) * kit.vn(g["x"] + 0.5 * z, z * 3, 1.6, 2.6, 42)
    # The sunk road lies in its own shade; the bank on the sky's side of it is pale.
    half = 1.45 + 0.02 * np.maximum(0, z - 40)
    v = v - (1.15 + 0.75 * ease(45, 80, z)) * (1 - ease(half * 0.72, half * 1.12, g["road"])) * (1 - 0.35 * np.maximum(0, kit.vn(g["x"], z, 5, 3.1, 9)))
    v = v + 0.7 * np.exp(-(((g["road"] - half * 1.4) / (0.3 + 0.006 * z)) ** 2))
    v = v - 0.9 * np.clip((YY - 322) / 42, 0, 1)
    v = v - house_shadow(g)
    # Near us the sunk road is only a step below the snow beside it, never a dark pool.
    lane = (1 - ease(1.3, 2.3, g["road"])) * (1 - ease(26, 40, z))
    v = np.where(lane > 0, np.maximum(v + 0.9 * lane, 1.15 * lane + v * (1 - lane)), v)
    v = np.clip(np.floor(v), 0, 4).astype(int)
    v = clean(v, m, 3)
    kit.state["haze"] = 0
    lay(m, SNOW, v)
    # Black water between shelves of ice.
    river = m & (g["river"] < 10.5 + 2 * kit.vn(g["x"], z, 14, 14, 43))
    lay(river, ICE, 1.4 + 1.2 * kit.vn(XX, YY * 5, 17, 8, 44))
    edge = river & ~np.roll(river, 1, 0)
    lay(edge, SNOW, 1)
    edge = m & ~river & np.roll(river, 1, 0)
    lay(edge, SNOW, 4)
    hazy[m] = (0.36 * ease(70, 520, z))[m]


#: Middle of the road as it is seen, with half the gap between its ruts: x, y, gap.
SEEN = [(352, 366, 27), (300, 344, 24), (258, 318, 19), (238, 292, 14), (236, 268, 10), (238, 252, 7), (228, 240, 4.6), (208, 230, 3), (180, 228, 2), (150, 227, 1.8), (120, 224, 1.6), (92, 220, 1.4), (68, 214, 1.2)]


def draw_ruts():
    """The road's far stretch, and two old wheel ruts all the way, broken where snow has filled them."""
    line = spline(SEEN, 90)
    step = np.gradient(line, axis=0)
    for x, y, gap in line:
        if x < 224 and y < 237:
            for j in range(-3, 4):
                broken = kit.vn(x, 0, 11, 1, 62) > 0.35
                if j == -3 and not broken:
                    put(x, y + j, SNOW, 4)
                elif abs(j) < 3:
                    put(x, y + j, SNOW, 2)
    for side in (-1, 1):
        for i, (x, y, gap) in enumerate(line):
            if kit.vn(i, side * 5, 26, 1, 47) > 0.5:
                continue
            n = math.hypot(step[i, 0], step[i, 1]) or 1
            # Seen from standing height the gap is wide across and shallow away from us.
            px = x - step[i, 1] / n * gap * side
            py = y + step[i, 0] / n * min(gap, 1.4 + gap * 0.3) * side
            wide = 3 if gap > 17 else 2 if gap > 6 else 1
            for j in range(wide):
                put(px + j, py, SNOW, 0 if gap > 2.5 else 1)
            if gap > 6:
                put(px + wide, py, SNOW, 3)


def loosen():
    """Two shelves of snow ended in ruler-straight lines: let their edges wander."""
    old = lvl.copy()
    for x0, x1, y0, y1, seed in ((256, 330, 246, 266, 48), (232, 314, 306, 320, 49)):
        for x in range(x0, x1):
            fade = min(1, (x - x0) / 8, (x1 - x) / 8)
            d = int(round(fade * (3.4 * float(kit.vn(x, 0, 24, 1, seed)) + 0.7 * float(kit.vn(x, 0, 9, 1, seed + 5)))))
            for y in range(y0, y1):
                yy = y + round(d * min(1, (y - y0) / 5, (y1 - y) / 5))
                if mat[y, x] == SNOW and mat[yy, x] == SNOW:
                    lvl[y, x] = old[yy, x]


def house_shadow(g):
    """The house keeps the pale sky off the ground before it and to its right."""
    x, z = g["x"], g["z"]
    s = ease(1.0, 3.0, x + 0.3 * (z - 9) + 0.35 * kit.vn(x, z, 1.1, 0.8, 45)) * ease(7.4, 9.6, z)
    fade = 1 - ease(10.5, 17, z + 0.5 * x + 2.2 * kit.vn(x, z, 1.7, 1.3, 46))
    return 1.25 * s * fade


def wood_at(cx, cz, n, wide, deep, seed, tall=9.0):
    """A stand of firs and bare trees out on the land, back to front."""
    r = np.random.default_rng(seed)
    trees = sorted(((cz + r.normal() * deep, cx + r.normal() * wide) for _ in range(n)), reverse=True)
    for z, x in trees:
        sx, sy, k = spot(x, z)
        if not (-10 < sx < W + 10):
            continue
        kit.state["haze"] = float(0.36 * ease(70, 520, z))
        high = tall * r.uniform(0.6, 1.25) * k
        # Its own dent of shade on the snow, to the right.
        for i in range(int(high * 0.7)):
            put(sx + i, sy + i * 0.12, SNOW, 1)
        if r.random() < 0.72:
            fir(sx, sy, high, r)
        else:
            bare(sx, sy, high, r, 1 + (k > 5))
    kit.state["haze"] = 0


def bare(x, y, high, r, thick=1, lean=0.0):
    """A leafless tree: each limb splits in two and thins, a line of snow on what lies flat."""

    def limb(x, y, a, size, w, depth):
        n = max(2, int(size))
        for i in range(n):
            a2 = a + 0.25 * math.sin(i / n * 3 + depth + x)
            x += math.cos(a2)
            y -= math.sin(a2)
            ww = max(1, round(w * (1 - 0.35 * i / n)))
            for k in range(ww):
                put(x + k - ww // 2, y, WOOD, 2 if k == 0 and ww > 1 else 1 if k < ww - 1 or ww == 1 else 0)
            if abs(math.cos(a2)) > 0.62 and (i * 7 + depth) % 5:
                put(x, y - 1, SNOW, 4)
        if depth and size > 2.5:
            for side in (-1, 1):
                limb(x, y, a + side * r.uniform(0.25, 0.62), size * r.uniform(0.62, 0.86), w * 0.66, depth - 1)
            if r.random() < 0.4:
                limb(x, y, a + r.uniform(-0.15, 0.15), size * 0.6, w * 0.5, depth - 1)

    limb(x, y, math.pi / 2 + lean, high * 0.3, thick, 5 if high > 60 else 4 if high > 24 else 3)


# ---------------------------------------------------------------- things beside the road


def stake(x, z, high, lean, seed, wide=0.13):
    """A way-post at the road's edge, leaning, capped, sunk in a small drift."""
    sx, sy, k = spot(x, z)
    w = max(1, round(wide * k))
    t = high * k
    pts = [(sx, sy + 2), (sx + w, sy + 2), (sx + w + lean * t, sy - t), (sx + lean * t, sy - t + w * 0.3)]
    if w > 2:
        timber(pts, seed, 2)
    else:
        for i in range(int(t)):
            for j in range(w):
                put(sx + j + lean * i, sy - i, WOOD, 2 - j)
    for i in range(-1, w + 1):
        cap = max(1, round(w * 0.55 * math.sin(math.pi * (i + 1.4) / (w + 1.8))))
        for j in range(cap):
            put(sx + lean * t + i, sy - t - j, SNOW, 4 if j else 3)
    mound(sx + w * 0.7, sy + 3, w * 1.7 + 2, w * 0.7 + 1)


def mound(cx, by, half, high, tone=0):
    """Snow heaped against the foot of a thing, melting into the ground on its lower side."""
    for i in range(-int(half), int(half) + 1):
        u = i / half
        top = by - high * (1 - u * u) ** 0.9
        for y in range(int(round(top)), int(round(by)) + 1):
            v = 4 if y - top < 1.2 and u < 0.55 else 3 if u + 0.9 * (y - top) / high < 0.45 + 0.1 * math.sin(y * 2.0) else 2
            put(cx + i, y, SNOW, v + tone)


def wheel(cx, cy, rx, ry, turn, gone=(), cut=None, seed=0):
    """A spoked wheel, some spokes and a stretch of rim gone, snow on its upper lines."""
    spokes = [turn + 36 * k for k in range(10)]
    for k, a in enumerate(spokes):
        if k in gone:
            continue
        a = math.radians(a)
        for t in np.linspace(0.1, 0.9, int(max(rx, ry) * 1.4)):
            x, y = cx + math.cos(a) * rx * t, cy + math.sin(a) * ry * t
            if abs(math.cos(a)) > 0.6:
                put(x, y, WOOD, 3)
                put(x, y + 1, WOOD, 0)
                if t > 0.25:
                    put(x, y - 1, SNOW, 4)
            else:
                put(x, y, WOOD, 3)
                put(x + 1, y, WOOD, 1)
    for y in range(int(cy - ry) - 3, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 2, int(cx + rx) + 3):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            a = math.degrees(math.atan2((y - cy) / ry, (x - cx) / rx)) % 360
            if cut and cut[0] < a < cut[1]:
                continue
            up = -(y - cy) / ry
            inner = 1 - 3.4 / max(rx, ry)
            if inner < d <= 1:
                put(x, y, WOOD, 3 if (up > 0.2) == (d > (1 + inner) / 2) else 1)
            elif 1 < d <= 1 + 2.4 / ry and up > 0.45:
                put(x, y, SNOW, 4)
    for y in range(-4, 5):
        for x in range(-4, 5):
            if x * x / 14 + y * y / 17 <= 1:
                put(cx + x, cy + y, WOOD, 4 if x + y < -3 else 0 if x * x + y * y < 3 else 2 if x + y < 3 else 1)


def draw_cart():
    """A carrier's cart, left where its wheel broke."""
    x0, y0 = 58, 296
    # Its shade on the snow.
    e = np.hypot((XX - x0 - 50) / 58, (YY - y0 - 14) / 8) + 0.12 * noise2(H, W, 2, 11, 55)
    lay((e < 1) & (mat == SNOW), SNOW, np.where(e < 0.8, 1, 2))
    # The far shaft and far wheel, dim behind the bed.
    wheel(x0 + 60, y0 - 9, 15, 17, 20, seed=1)
    # Two shafts stuck up into the air, the bed fallen forward onto its broken side.
    timber([(x0 + 70, y0 - 20), (x0 + 73, y0 - 17), (x0 + 112, y0 - 42), (x0 + 111, y0 - 44)], 51, 1, "x")
    bed = [(x0, y0 - 6), (x0 + 74, y0 - 25), (x0 + 76, y0 - 18), (x0 + 3, y0 + 2)]
    for k in range(3):  # side boards, one gone
        lift = 6 + 6 * k
        a, b = (0, 74) if k == 0 else (0, 74) if k == 1 else (30, 74)
        f = lambda u: y0 - 6 - 19 * u / 74 - lift  # noqa: E731, B023
        timber([(x0 + a, f(a)), (x0 + b, f(b)), (x0 + b, f(b) + 5), (x0 + a, f(a) + 5)], 53 + k, 2, "x")
    timber(bed, 52, 2, "x")
    for a in (1, 36, 70):  # standards
        y = y0 - 6 - 19 * a / 74
        timber([(x0 + a, y - 23), (x0 + a + 3, y - 23), (x0 + a + 4, y + 4), (x0 + a + 1, y + 4)], 60 + a, 2)
        put(x0 + a, y - 24, SNOW, 4)
        put(x0 + a + 1, y - 25, SNOW, 4)
        put(x0 + a + 2, y - 24, SNOW, 4)
    # A long load of snow, heaped over the boards and sagging where the board is gone.
    for i in range(2, 73):
        base = y0 - 6 - 19 * i / 74
        rim = base - (18 if i > 30 else 12)
        rise = 5.5 * math.sin(math.pi * i / 75) ** 0.6 + 1.3 * math.sin(i / 6.5)
        for y in range(int(rim - rise), int(rim) + 1 + (i % 11 < 4)):
            t = y - (rim - rise)
            put(x0 + i, y, SNOW, 5 if t < 1 and i < 52 else 4 if t < 3.2 else 3 if y < rim else 2)
    timber([(x0 + 72, y0 - 21), (x0 + 74, y0 - 17), (x0 + 119, y0 - 36), (x0 + 118, y0 - 39)], 58, 3, "x")
    for i in range(6, 42):
        if i % 13 > 1:
            put(x0 + 74 + i, y0 - 22 - i * 0.4, SNOW, 4)
    # The near wheel stands; the other lies in the drift where it rolled.
    wheel(x0 + 52, y0 - 3, 18, 20, 5, gone=(3,), seed=2)
    wheel(x0 - 25, y0 + 13, 17, 7, 12, gone=(1, 6, 7), cut=(28, 74), seed=3)
    mound(x0 + 52, y0 + 18, 27, 7)
    mound(x0 + 4, y0 + 10, 26, 13)
    mound(x0 - 33, y0 + 21, 20, 6)
    mound(x0 + 26, y0 + 16, 20, 6, -1)


def grass(x, y, size, seed):
    """Dead stalks through the snow, bent one way."""
    r = np.random.default_rng(seed)
    for k in range(int(r.integers(3, 7))):
        tall, lean = size * r.uniform(0.55, 1.1), r.uniform(0.05, 0.6)
        for i in range(int(tall)):
            t = i / tall
            put(x + k * 1.6 - 4 + lean * tall * t * t, y - i, GRASS, 2 + (t > 0.45) + (t > 0.85))
    for i in range(-4, 6):
        put(x + i, y + 1 - (abs(i) < 3), SNOW, 4 if i < 1 else 2)


# ---------------------------------------------------------------- the dark house

EAVE, BASE, LEFT, FLANK, RISE = 158, 296, 434, 66, 92  # RISE: from eave to ridge as seen
LEAN = 0.36
PEAK = (LEFT - FLANK / 2, EAVE - RISE)


def draw_walls():
    wh = BASE - EAVE
    kit.state["haze"] = 0
    f = kit.face((LEFT, EAVE), (-1, -LEAN), (0, 1), (0, FLANK, -RISE, wh), lambda u, v: v >= -(RISE - LEAN * FLANK / 2) * (1 - np.abs(u - FLANK / 2) / (FLANK / 2)))
    wall(f, wh, 201, 0.35)
    f = kit.face((LEFT, EAVE), (1, 0), (0, 1), (0, W - LEFT, 0, wh))
    wall(f, wh, 211, -0.55)


def wall(f, wh, seed, tone):
    ys, xs, u, v = f
    s = 2.7 + tone + 0.5 * kit.vn(u, v, 26, 17, seed) + 0.3 * kit.vn(u + 0.6 * v, v, 19, 5, seed + 1)
    s = s - 0.9 * np.clip((v - wh * 0.45) / (wh * 0.3), 0, 1) * (0.7 + kit.vn(u, v, 9, 12, seed + 2))
    s = np.where((v > 0) & (v < 9 + 2 * kit.vn(u, 0 * u, 9, 1, seed + 3)), s - 1, s)
    kit.lay(ys, xs, COB, np.clip(s, 0, 4))
    st, cu, cv = kit.tex_stone(u, v, seed + 4, 9.5, 19, 2.35 + tone, 0.25)
    # Bare stone at the foot, and where the coat has fallen from the corner.
    line_ = wh - 37 + 2.5 * kit.vn(u, 0 * u, 12, 1, seed + 5)
    low = v > line_
    kit.lay(ys[low], xs[low], STONE, st[low], xs[low], ys[low])


def lathed(points, seed):
    """A place where the coat came away and the woven laths look through."""
    gone = poly(points)
    ys, xs = np.nonzero(gone)
    row, col = ys % 5, (xs + seed) % 13
    v = np.where(col < 2, 3 - col, np.array([0, 3, 2, 2, 1])[row] - (col == 12))
    over = ((ys // 5 + (xs + seed) // 13) % 2 == 0) & (col < 2) & (row > 0)
    v = np.where(over, np.array([0, 3, 2, 2, 1])[row], v)
    kit.lay(ys, xs, WOOD, np.maximum(0, v - 0.5))
    lay(gone & ~np.roll(gone, 1, 0) | gone & ~np.roll(gone, 1, 1), VOID, 1)
    rim = ~gone & (np.roll(gone, -1, 1) | np.roll(gone, 1, 0)) & (mat == COB)
    lvl[rim] = 4


def shutter(x, y, w, h, seed, swing=0.0):
    """Two or three boards and a brace; swing slants it round its upper corner."""

    def at(i, j):
        c, s = math.cos(swing), math.sin(swing)
        return x + i * c - j * s, y + i * s + j * c

    n = 3
    lay(poly([at(-1, -1), at(w, -1), at(w, h), at(-1, h)]), VOID, 0)
    for k in range(n):
        a, b = w * k / n, w * (k + 1) / n - 1
        cutoff = h - (0, 3, 1)[k]
        timber([at(a, 0), at(b, 0), at(b, cutoff), at(a, cutoff)], seed + k, 2 + (k == 1))
    for j in (h * 0.17, h * 0.76):
        timber([at(0.5, j), at(w - 1.5, j), at(w - 1.5, j + 3), at(0.5, j + 3)], seed + 7, 2, "x")
        p = at(3, j + 1)
        put(*p, IRON, 5)
        p = at(w - 4, j + 1)
        put(*p, IRON, 5)


def window(x, y, w, h, seed, broken=()):
    """A dark casement of small panes, a few of them gone, frost in the corners."""
    lay(poly([(x, y), (x + w - 1, y), (x + w - 1, y + h - 1), (x, y + h - 1)]), VOID, 0)
    cols, rows = 3, 4
    for j in range(h):
        for i in range(w):
            c, q = i * cols // w, j * rows // h
            if (c, q) in broken:
                v = 0
            else:
                v = 1.7 + (i - j * 0.6 + 3 * c > 6 + 3 * kit.hash2(c, q, seed)) * 0.9 - (kit.hash2(c, q, seed + 1) > 0.6) * 0.8
                put(x + i, y + j, kit.PANE, v)
                fx, fy = i - c * w // cols, (q + 1) * h // rows - j
                if fx + fy < 5 + 2 * kit.hash2(i, j, seed + 2):
                    put(x + i, y + j, SNOW, 2 if fx + fy > 3 else 3)
    for c in range(1, cols):
        for j in range(h):
            put(x + c * w // cols, y + j, WOOD, 2)
    for q in range(1, rows):
        if (1, q) in broken and (1, q - 1) in broken:
            continue
        for i in range(w):
            put(x + i, y + q * h // rows, WOOD, 2 if i % 7 else 1)
    timber([(x - 5, y - 6), (x + w + 4, y - 6), (x + w + 4, y - 1), (x - 5, y - 1)], seed + 5, 2, "x")
    timber([(x - 4, y), (x - 1, y), (x - 1, y + h), (x - 4, y + h)], seed + 6, 2)
    timber([(x + w, y), (x + w + 3, y), (x + w + 3, y + h), (x + w, y + h)], seed + 7, 1)
    timber([(x - 6, y + h), (x + w + 5, y + h), (x + w + 5, y + h + 4), (x - 6, y + h + 4)], seed + 8, 2, "x")
    ledge(x - 6, x + w + 6, y + h, 5, seed)


def ledge(x0, x1, y, high, seed):
    """Snow lying on a sill or beam, rounded at its ends."""
    n = x1 - x0
    for i in range(n):
        t = min(1.0, (i + 0.5) / 5, (n - i - 0.5) / 5)
        top = high * math.sqrt(max(0, 1 - (1 - t) ** 2)) * (0.85 + 0.2 * math.sin(i / 5 + seed))
        for j in range(int(round(top))):
            put(x0 + i, y - 1 - j, SNOW, 5 if j == int(round(top)) - 1 and i < n * 0.7 else 2 if j == 0 else 3)


def draw_door():
    x, top, w = 532, 200, 50
    lay(poly([(x, top), (x + w, top), (x + w, BASE), (x, BASE)]), VOID, 0)
    # The leaf has sagged inward on one hinge; a hand's breadth of dark shows beside it.
    xs = [x + 13, x + 22, x + 31, x + 40, x + w]
    for k in range(4):
        a, b = xs[k], xs[k + 1] - 1
        timber([(a, top + 7 - k), (b, top + 6 - k), (b, BASE), (a, BASE)], 301 + k, 2 + (k == 2))
    for y0 in (top + 20, top + 62):
        timber([(x + 15, y0 + 2), (x + w - 1, y0), (x + w - 1, y0 + 2), (x + 15, y0 + 4)], 311, 1, "x")
        for i in range(17, w, 9):
            put(x + i, y0 + 2, IRON, 5)
    for dx, dy, v in ((0, 0, 4), (1, 0, 4), (-1, 1, 3), (2, 1, 2), (-1, 2, 3), (2, 2, 2), (0, 3, 3), (1, 3, 2)):
        put(x + 17 + dx, top + 46 + dy, IRON, v)
    timber([(x - 9, top - 2), (x - 1, top - 2), (x - 1, BASE), (x - 9, BASE)], 321, 3)
    timber([(x + w, top - 2), (x + w + 8, top - 2), (x + w + 8, BASE), (x + w, BASE)], 322, 2)
    timber([(x - 14, top - 11), (x + 22, top - 13), (x + w + 13, top - 11), (x + w + 13, top - 1), (x + 22, top - 3), (x - 14, top - 1)], 323, 3, "x")
    ledge(x - 14, x + w + 14, top - 11, 5, 4)


def roof_uv():
    """Place on the front slope for each pixel: along the eave, and down from the ridge."""
    v = YY + 0.5 - (EAVE - RISE)
    u = XX + 0.5 - (PEAK[0] + v * (FLANK / 2) / RISE)
    return u, v


def draw_roof():
    before = mat.copy(), lvl.copy(), hazy.copy()
    u, v = roof_uv()
    sag = 5.5 * np.exp(-(((u - 150) / 60) ** 2)) * (1 - v / 130)
    v = v - sag
    out = RISE + 9
    fringe = out + 2.5 * kit.vn(u, 0 * u, 5, 1, 401) + 1.5 * kit.hash2(u // 2, 0 * u, 402)
    roof = (v >= 0) & (v < fringe) & (u >= -7)
    s = kit.tex_thatch(u, v, RISE, 403, 2.2)
    s = s + 0.6 * kit.vn(u, v, 3, 22, 404)
    lay(roof, THATCH, np.clip(s, 0, 4))
    lip = roof & (v > out - 7)
    lay(lip, THATCH, np.where(v < out - 5.5 + 1.5 * kit.vn(u, 0 * u, 4, 1, 408), 1 + 1.4 * kit.hash2(u // 3, 0 * u, 409), 1 + (kit.vn(u, v, 1.6, 2, 405) > 0.2)))
    # Back verge of the gable, thick thatch seen from its end.
    a, b = PEAK, (LEFT - FLANK - 8, EAVE - LEAN * FLANK + 13)
    band = poly([(a[0], a[1] - 1), (b[0], b[1]), (b[0] + 8, b[1] + 3), (a[0] + 2, a[1] + 13)])
    lay(band, THATCH, 2 + 0.9 * noise2(H, W, 3, 2, 406))
    front = poly([(a[0], a[1]), (LEFT - 4, EAVE + 9), (LEFT + 3, EAVE + 11), (a[0] + 4, a[1] - 1)]) & (XX < W)
    lay(front, THATCH, 2 + 0.9 * noise2(H, W, 3, 2, 407))
    # Shade the verge throws on the gable.
    under = np.zeros((H, W), bool)
    for k in range(1, 6):
        under |= np.roll(band | front, k, 0)
    under &= (mat == COB) & (XX < LEFT)
    lvl[under] = np.maximum(0, lvl[under] - 1)
    hole(u, v)
    blanket(u, v, sag)
    # Nothing of the front slope may stand out beyond the line of the back verge.
    ax, ay, bx, by = PEAK[0] + 2, PEAK[1] - 8, LEFT - FLANK - 11, EAVE - LEAN * FLANK + 8
    beyond = (XX < ax + (bx - ax) * (YY - ay) / (by - ay) - 0.5) & (YY < by)
    for now, old in zip((mat, lvl, hazy), before):
        now[beyond] = old[beyond]


def hole(u, v):
    """Where the thatch has fallen in: rafters, laths and the dark."""
    e = np.hypot((u - 158 - 0.3 * (v - 50)) / 27, (v - 52) / 17) + 0.2 * noise2(H, W, 5, 6, 411) + 0.1 * noise2(H, W, 2, 3, 412)
    m = e < 1
    lay(m, VOID, 0)
    for k in range(5):  # rafters run down the slope
        c = np.abs(u - 134 - 13 * k - (3 if k == 2 else 0))
        r = m & (c < 2.1) & ~((k == 3) & (v > 50))
        lay(r, WOOD, np.where(u - 134 - 13 * k < -0.6, 3, 1))
    for y0 in (43, 55, 66):
        r = m & (np.abs(v - y0 - 0.05 * u + 8) < 1.1) & (kit.vn(u, 0 * u, 11, 1, y0) > -0.35)
        lay(r, WOOD, 2)
    rim = ~m & (e < 1.13) & (mat == THATCH)
    lay(rim, THATCH, 1 + (noise2(H, W, 3, 1.6, 413) > 0) * 2)


def blanket(u, v, sag):
    """Snow on the roof: a thick smooth coat, slid off in one place, hanging over the eave."""
    warp = 5 * kit.vn(u, v, 24, 16, 421)
    slid = np.maximum(np.abs(u - 170 + 0.16 * (v - 50) + warp) - (24 + 0.24 * v), 18 - v + 6 * kit.vn(u, 0 * u, 13, 1, 422))
    slid = slid + 3 * kit.vn(u, v, 7, 5, 423)
    low = RISE + 11 + 3.2 * kit.vn(u, 0 * u, 21, 1, 424) + 1.2 * kit.vn(u, 0 * u, 6, 1, 425)
    high = -7.5 - 1.8 * kit.vn(u, 0 * u, 26, 1, 426)
    m = (v > high) & (v < low) & (u > np.where(v < 3, 1.5, -10) - 1.5 * kit.vn(v, 0 * v, 9, 1, 427)) & (slid > 0)
    fold = 0.75 * kit.vn(u + 0.4 * v, v, 38, 15, 428) + 0.35 * kit.vn(u, v, 13, 6, 429)
    s = 3.35 + fold - 0.9 * np.clip((u - 60) / 170, 0, 1)
    s = np.where(v < 2, s + 1.1, s)
    s = np.where((v > RISE + 1) & (v <= low - 5), s + 0.8, s)  # the bulge over the eave takes the sky
    s = np.where(v > low - 5, s - 1.2, s)
    s = np.where(v > low - 2.2, 1, s)
    s = np.where(u < -5, 4.4, s)
    # Along the slide its broken edge is thick: a pale crest, then the shaded cut.
    s = np.where(slid < 5, np.minimum(s, 2), s)
    s = np.where(slid < 2.5, 1, s)
    s = np.where((slid >= 5) & (slid < 7), 4, s)
    s = clean(np.clip(np.floor(s), 0, 5).astype(int), m, 3)
    lay(m, SNOW, s)
    # Shade on the thatch beneath the slide's upper edge.
    near = (mat == THATCH) & (slid > -3.5) & (v < low) & (u > 60)
    lvl[near] = np.maximum(0, lvl[near] - 1)
    # Snow on the gable's back verge.
    a, b = (PEAK[0] + 2, PEAK[1] - 8), (LEFT - FLANK - 11, EAVE - LEAN * FLANK + 8)
    n = 90
    for i in range(n):
        t = i / n
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        thick = 7 + 1.5 * math.sin(i / 9) - 3 * max(0, t - 0.85) / 0.15
        for j in range(int(thick)):
            for d in (0, 1):
                put(x + d, y + j, SNOW, 5 if j < 2 else 4 if j < 4 else 2)
    icicles()


def icicles():
    r = np.random.default_rng(431)
    x = LEFT + 6
    while x < W:
        col = np.nonzero(mat[EAVE - 6 : EAVE + 30, x] == SNOW)[0]
        if len(col):
            y = EAVE - 6 + col[-1] + 1
            size = int(r.integers(2, 6)) + (r.random() < 0.3) * int(r.integers(3, 9))
            for i in range(size):
                put(x, y + i, ICE, 5 if i < size * 0.6 else 4)
                if size > 6 and i < size * 0.45:
                    put(x + 1, y + i, ICE, 3)
        x += int(r.choice([2, 3, 3, 5, 9, 15]))


def draw_chimney():
    x, y, w, h = 556, 30, 27, 46
    f = kit.face((x, y), (1, 0), (0, 1), (0, w, 0, h))
    s, cu, cv = kit.tex_stone(f[2], f[3], 441, 7, 12, 2.4, 0.3)
    s = np.where(f[2] > w * 0.68, s - 1, s)
    kit.lay(f[0], f[1], STONE, np.maximum(0, s))
    # A corner has fallen from the top.
    lay(poly([(x + 17, y - 1), (x + w, y - 1), (x + w, y + 11), (x + 21, y + 8), (x + 20, y + 3)]), SKY, 1)
    timber([(x - 2, y), (x + 17, y), (x + 17, y + 3), (x - 2, y + 3)], 442, 2, "x")
    lay(poly([(x - 2, y), (x + 17, y), (x + 17, y + 3), (x - 2, y + 3)]), STONE, 3)
    ledge(x - 3, x + 18, y, 7, 3)
    ledge(x + 20, x + w + 1, y + 10, 4, 5)


def draw_house():
    draw_walls()
    # Frame: corner posts, sill beam, a brace.
    f = lambda i: LEFT - i  # noqa: E731
    for i in range(FLANK + 1):
        y = round(260 - LEAN * i)
        for j, v in enumerate((3, 2, 2, 1, 1, 0)):
            put(LEFT - i, y + j, WOOD, v)
    timber([(f(FLANK), 142), (f(FLANK - 7), 142), (f(FLANK - 7), 240), (f(FLANK), 238)], 222, 2)
    timber([(LEFT, 260), (W, 260), (W, 267), (LEFT, 267)], 223, 1, "x")
    timber([(LEFT - 5, EAVE), (LEFT + 5, EAVE), (LEFT + 5, BASE - 34), (LEFT - 5, BASE - 34)], 224, 3)
    timber([(LEFT + 6, 214), (LEFT + 6, 223), (LEFT + 22, 260), (LEFT + 28, 260)], 225, 2)
    timber([(LEFT - 34, 88), (LEFT - 30, 88), (LEFT - 30, 250), (LEFT - 34, 248)], 226, 2)
    lathed([(596, 176), (612, 174), (618, 180), (630, 181), (632, 192), (624, 199), (627, 208), (612, 213), (604, 205), (595, 203), (599, 190)], 4)
    lathed([(LEFT + 7, 224), (LEFT + 12, 236), (LEFT + 18, 251), (LEFT + 21, 259), (LEFT + 6, 259)], 7)
    for path in (((500, 173), (503, 181), (499, 188), (504, 196)), ((388, 176), (384, 188), (389, 197), (386, 209)), ((636, 220), (631, 229), (635, 240))):
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            for t in np.linspace(0, 1, 14):
                x, y = round(ax + (bx - ax) * t), round(ay + (by - ay) * t)
                if mat[y, x] == COB:
                    lvl[y, x] = 1
    window(468, 188, 32, 42, 231, broken=((1, 1), (1, 2), (2, 2)))
    shutter(449, 186, 16, 45, 241)
    # The other hangs from its lower hinge, swung out of true over the wall.
    shutter(511, 194, 16, 45, 251, 0.3)
    draw_door()
    draw_chimney()
    draw_roof()


def drift(points, seed, tone=0.0, m_only=None):
    """A bank of snow with a set crest: pale along the top, folds down its face."""
    xs, ys = zip(*points)
    top = np.interp(np.arange(W), xs, ys, left=999, right=999)
    k = np.hanning(15)
    keep = top < 900
    sm = np.convolve(np.pad(np.where(keep, top, ys[0]), 7, mode="edge"), k / k.sum(), "valid")
    top = np.where(keep, sm + 0.9 * noise1(W, 14, seed), 999)
    deep = YY - top[None, :]
    slope = np.gradient(np.where(keep, sm, 0))
    m = deep >= 0
    v = 2.6 + tone - 1.5 * np.clip(slope, -0.8, 0.8)[None, :] + 1.5 * np.exp(-deep / 2.5) - 0.028 * deep
    v = v + 0.55 * kit.vn(XX + 1.6 * deep, deep, 27, 8, seed + 1) + 0.25 * kit.vn(XX + deep, deep, 9, 4, seed + 2)
    s = clean(np.clip(np.floor(v), 0, 5).astype(int), m, 3)
    # Its left end runs out into the ground.
    end = np.arange(W) - xs[0] - 0.8 * (YY - ys[0]) + 7 * noise2(H, W, 5, 14, seed + 3)
    lay(m & keep[None, :] & (end > 0), SNOW, s)


def draw_drifts():
    # Against the gable, against the front wall, and the one that has pushed the door in.
    drift([(352, 291), (366, 276), (380, 266), (396, 268), (414, 280), (432, 290), (450, 289), (474, 279), (494, 274), (504, 270), (518, 261), (532, 251), (546, 244), (560, 243), (576, 250), (594, 259), (614, 260), (640, 250)], 501, -0.35)
    # Snow that has blown through the gap lies inside, dim.
    drift([(296, 334), (340, 321), (392, 311), (440, 306), (486, 311), (530, 303), (566, 297), (600, 303), (640, 296)], 511, -0.75)


def draw_lamp_post():
    """The house's road lamp on its post, cold, with a cap of snow."""
    timber([(349, 338), (357, 338), (355, 196), (348, 196)], 601, 2)
    timber([(309, 207), (349, 204), (349, 210), (309, 212)], 602, 3, "x")
    timber([(329, 211), (333, 211), (349, 227), (349, 233)], 603, 2)
    ledge(307, 350, 206, 5, 2)
    ledge(345, 360, 196, 7, 6)
    im = np.array(road_lamp(0))
    ox, oy = 300, 197
    for y in range(80):
        for x in range(48):
            if im[y, x, 3]:
                yy, xx = oy + y, ox + x
                mat[yy, xx] = 99
                kit.img[yy, xx] = im[y, x, :3]
    # The hook it hangs from.
    for x, y in ((324, 211), (324, 212), (324, 213), (323, 214), (322, 215)):
        put(x, y, IRON, 4)
    # Snow on the hood and on the foot's rim.
    for i in range(-15, 16):
        u = i / 15.5
        top = oy + 33 + 9.2 * abs(u) ** 1.25 - 4.5 * (1 - u * u) ** 0.5
        low = oy + 34 + 9.4 * abs(u) + 2.3 * math.cos(i * 0.8) * (abs(u) < 0.95)
        if abs(i) < 4:
            low = top + 3
        for y in range(int(round(top)), int(round(low)) + 1):
            put(ox + 24 + i, y, SNOW, 5 if y < top + 1.5 and i < 7 else 2 if y >= low - 1 else 4 if i < 2 else 3)
    for i in range(13):
        put(ox + 12 + i, oy + 73, SNOW, 4)
        if 1 < i < 9:
            put(ox + 12 + i, oy + 72, SNOW, 5)
    for x, n in ((311, 5), (314, 3), (333, 4), (337, 7)):
        for i in range(n):
            put(x, oy + 45 + i, ICE, 5 if i < n - 2 else 4)
    mound(353, 341, 22, 14)
    # Its foot runs out into the drift in uneven tongues.
    for x0, x1, deep, tone in ((327, 345, 4, 3), (343, 363, 7, 2), (360, 381, 5, 2)):
        for x in range(x0, x1):
            u = (x - x0 + 0.5) / (x1 - x0) * 2 - 1
            for y in range(340, 341 + round(deep * (1 - u * u) + 0.8 * float(kit.vn(x, x0, 3, 1, 63)))):
                put(x + (y - 340) // 2, y, SNOW, tone)


# ---------------------------------------------------------------- the far house and its light

FAR = (76, 192)


def draw_far_house():
    x, y = FAR
    kit.state["haze"] = 0.12
    for j in range(7):
        for i in range(17):
            put(x - 8 + i, y - j, COB, 2 if i > 5 else 3)
    for j in range(8):
        for i in range(-1 + (7 - j) // 2, 19 - (7 - j) // 3):
            put(x - 9 + i, y - 7 - (7 - j), SNOW, 5 if j == 0 else 4 if i < 11 else 3)
    for i in range(18):
        put(x - 8 + i, y - 6, WOOD, 0)
    for j in range(5):
        for i in range(3):
            put(x + 4 + i, y - 12 - j, STONE, 3 - i)
    for j in range(5):
        for i in range(3):
            put(x + 3 + i, y - j, WOOD, 1)
    for i in range(3):
        for j in range(3):
            put(x - 4 + i, y - 4 + j, VOID, 0)
    for i in range(-12, 14):
        put(x + i, y + 1, SNOW, 4 if i < 4 else 3)
    r = np.random.default_rng(5)
    for dx, t in ((-22, 13), (-18, 17), (-14, 12), (15, 15), (19, 11), (24, 16)):
        fir(x + dx, y + 1, t, r)
    kit.state["haze"] = 0


def far_light(base, frame):
    """The lamp by the door, its window, a pool on the snow, and a thread of it in the river."""
    x, y = FAR
    w, h, ox, oy = 72, 48, x - 36, y - 20
    out = np.zeros((h, w, 4), np.uint8)
    lamp = (x + 9, y - 4)
    big = (1.0, 0.86)[frame]

    def add(px, py, colour, k):
        if 0 <= px - ox < w and 0 <= py - oy < h:
            old = out[py - oy, px - ox]
            under = old[:3].astype(float) if old[3] else base[py, px].astype(float)
            out[py - oy, px - ox] = (*np.round(under * (1 - k) + np.array(rgb(colour)) * k).astype(int), 255)

    for py in range(oy, oy + h):
        for px in range(ox, ox + w):
            m = mat[py, px]
            if m == ICE or m == SKY:
                continue
            flat = py > y
            d = math.hypot((px - lamp[0]) / 21, (py - (y + 1)) / 6.5) if flat else math.hypot((px - lamp[0]) / 15, (py - lamp[1]) / 11)
            d = d / big + 0.12 * float(kit.vn(px, py * 2, 5, 4, 71))
            k = 0.62 if d < 0.3 else 0.42 if d < 0.55 else 0.22 if d < 0.8 else 0.1 if d < 1.05 else 0
            if k:
                add(px, py, "e8a04e" if d < 0.55 else "b06a3c", k)
    for i in range(3):
        for j in range(3):
            add(x - 4 + i, y - 4 + j, ("ffcd68", "f2ab45", "d9852f")[j if i != 1 else 2], 1)
    for dx, dy, c, k in ((0, 0, "fff3c8", 1), (1, 0, "ffd982", 1), (0, -1, "ffd982", 1), (1, -1, "fff3c8", 1), (-1, 0, "f2ab45", 0.9), (2, -1, "f2ab45", 0.9), (0, 1, "f2ab45", 0.9), (1, 1, "c9762f", 0.9), (0, -2, "e09a45", 0.8), (1, -2, "e09a45", 0.8)):
        add(lamp[0] + dx, lamp[1] + dy, c, k)
    for dx, dy, k in ((-2, 0, 0.5), (3, -1, 0.5), (0, -3, 0.45), (0, 2, 0.5), (-3, 0, 0.25), (4, -1, 0.25), (0, -4, 0.2)):
        add(lamp[0] + dx, lamp[1] + dy, "e8a04e", k * big)
    # A few short dashes of it on the black water, dimmer toward us.
    c = lamp[0] + frame
    rows = [py for py in range(y + 2, oy + h) if mat[py, c] == ICE and mat[py, c - 1] == ICE]
    for k, py in enumerate(rows[::2][:4]):
        half, off, strong = ((3, 0, 0.62), (2, 1, 0.46), (1, -1, 0.34), (1, 1, 0.24))[k]
        for i in range(-half, half + 1):
            if mat[py, c + off + i] == ICE:
                add(c + off + i, py, "e8a04e", strong * (0.6 if abs(i) == half else 1))
    return Image.fromarray(out), (ox, oy)


# ----------------------------------------------------------------


def render():
    out = kit.img.astype(float).copy()
    for m, colours in NIGHT.items():
        k = mat == m
        out[k] = np.array(colours, float)[lvl[k]]
    h = np.round(hazy * 14) / 14
    h = np.where(mat == 99, 0, h)[:, :, None]
    return np.round(out * (1 - h) + HAZE * h).astype(np.uint8)


def paint():
    draw_sky()
    draw_far()
    g = cast_land()
    draw_ground(g)
    loosen()
    draw_ruts()
    for args in ((70, 520, 40, 60, 40, 91), (-150, 420, 34, 60, 26, 92), (-60, 300, 16, 14, 12, 93), (30, 250, 26, 18, 14, 94), (-176, 290, 12, 7, 8, 95), (45, 160, 15, 9, 8, 96), (-14, 150, 9, 6, 6, 97), (2, 112, 7, 4, 6, 98)):
        wood_at(*args)
    draw_far_house()
    draw_bridge()
    # Way-posts, on one side and then the other, at uneven steps.
    for k, (x, z, high, lean) in enumerate(((-8.4, 24.5, 1.4, 0.12), (-34, 92, 2.6, -0.1), (-17, 100, 2.6, 0.1), (-52, 126, 3, 0.1))):
        stake(x, z, high, lean, 700 + k)
    draw_cart()
    draw_house()
    draw_drifts()
    draw_lamp_post()
    for x, y, size in STALKS:
        grass(x, y, size, x * 3 + y)
    return g


STALKS = [(22, 322, 15), (46, 334, 19), (72, 313, 11), (118, 341, 17), (12, 346, 22), (274, 338, 16), (296, 316, 10), (404, 344, 15), (424, 336, 11), (520, 345, 14), (612, 338, 18), (628, 344, 22), (590, 348, 13), (196, 318, 9), (232, 300, 8)]


def draw_bridge():
    """The low bridge where the road meets the river."""
    cx, cy = 58, 213
    for i in range(-12, 13):
        rise = 4.4 * math.cos(i / 12 * math.pi / 2)
        top = round(cy - rise)
        put(cx + i, top - 1, SNOW, 5 if i < 4 else 4)
        put(cx + i, top, STONE, 3)
        for y in range(top + 1, round(cy) + 3):
            arch = abs(i) < 7 and y > cy - 2.2 * math.cos(i / 7 * math.pi / 2)
            put(cx + i, y, ICE if arch else STONE, 0 if arch else 2 - (y > cy))


def main():
    names = ("empty-road.png", "empty-road-light.png", "empty-road.json")
    files = [OUT / f for f in names]
    if any(f.exists() for f in files) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    paint()
    base = render()
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(base).save(files[0])
    cells = [far_light(base, k) for k in range(2)]
    w, h = cells[0][0].size
    strip = Image.new("RGBA", (2 * w, h))
    for k, (im, _) in enumerate(cells):
        strip.paste(im, (k * w, 0))
    strip.save(files[1])
    data = {
        "size": [W, H],
        "light": {"file": names[1], "cell": [w, h], "frames": 2, "at": list(cells[0][1]), "flame": [FAR[0] + 9, FAR[1] - 4]},
        "lamp": {"foot": [324, 276], "note": "the house's own road lamp, cold; it is part of the picture"},
    }
    files[2].write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()

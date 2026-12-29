"""Paint Highsill at night for the last shot of the story film (note 151).

Writes art-source/film/pictures/highsill.png (everything lit), highsill-dark.png (the same pixels with
every light out), highsill-smoke.png (3 cells of chimney smoke) and highsill.json. Refuses to overwrite them unless given --force.

The method is the doorstep's (paint_doorsill.py): every pixel is first a material and a
step on that material's ramp. The dark picture looks the step up in the night ramp; the
lit one moves it along a warm ramp by the light it stands in. Houses are drawn back to
front, each from its own line in the lists below.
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
from title_common import bayer, clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 540
YY, XX = np.mgrid[0:H, 0:W]
LAMP = (331, 374)  # the flame of the road lamp on the oldest doorsill
FLOOR = 383  # the paving at the lamp's foot
GATE = (264, 336)  # inner faces of the two towers
ramp = door.ramp

STONE, COB, WOOD, THATCH, GRASS, PATH, VOID, IRON = range(1, 9)
SLATE, TILE, GLASS, PANE, CLOTH = range(9, 14)
ROOFS = (THATCH, SLATE, TILE)
NIGHT = dict(door.NIGHT)
GLOW = dict(door.GLOW)
NIGHT[SLATE] = ramp("0d1124 171d38 232c4d 303c61 405075 58688c")
GLOW[SLATE] = ramp("15121f 26222f 3f3a45 5d5656 7f7264 a5906f cdb27f ecd69b fdf0c4")
NIGHT[TILE] = ramp("140d1d 24152b 382038 4c2b44 643b51 805465")
GLOW[TILE] = ramp("1a0b17 32121c 54201f 7d3423 a34d2c c86f3a e5964e f7bf74 fde3a8")
NIGHT[GLASS] = NIGHT[PANE] = ramp("080a17 0e1226 151b35 1e2745 2b3658 40507a")
GLOW[PANE] = ramp("0c0b16 17131f 2a1f2a 453036 6b4a40 97704e c39a62 e3c080 f7e2ab")
FIRE = ramp("6b2f1e a85c26 d9852f f2ab45 ffcd68 ffe797")
NIGHT[CLOTH] = ramp("1f2242 2f3358 444a74 62688f 8288ab a0a6c2")
GLOW[CLOTH] = ramp("251a28 443038 6e4d46 987056 bd9468 dab883 efd7a2 fbecc4 fff8e0")
HAZE = np.array(rgb("343a70"), float)

img = np.zeros((H, W, 3), np.uint8)
mat = np.zeros((H, W), int)
lvl = np.zeros((H, W), int)
own = np.zeros((H, W), int)  # which house or thing a pixel belongs to
cellx = XX.astype(float)  # the stone or board a pixel is part of
celly = YY.astype(float)
hazy = np.zeros((H, W))
shade = np.zeros((H, W))  # light a pixel loses: under eaves, behind things
lights = []
tread = np.zeros((H, W))  # light on stairs, step by step
flights = []
windows = []
smokes = []
state = {"own": 0, "haze": 0.0}


def new(haze=None):
    state["own"] += 1
    if haze is not None:
        state["haze"] = haze
    return state["own"]


# ---------------------------------------------------------------- helpers


def hash2(a, b, seed):
    """A steady random number 0..1 for whole numbers a and b."""
    n = (np.asarray(a).astype(np.int64) * 374761393 + np.asarray(b).astype(np.int64) * 668265263 + seed * 974711) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535


def vn(u, v, cu, cv, seed):
    """Smooth noise -1..1 at any place."""
    u, v = np.asarray(u) / cu, np.asarray(v) / cv
    a, b = np.floor(u), np.floor(v)
    f, g = u - a, v - b
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    p = hash2(a, b, seed) * (1 - f) + hash2(a + 1, b, seed) * f
    q = hash2(a, b + 1, seed) * (1 - f) + hash2(a + 1, b + 1, seed) * f
    return 2 * (p * (1 - g) + q * g) - 1


def lay(ys, xs, m, v, cx=None, cy=None, dark=0.0):
    if len(ys) == 0:
        return
    mat[ys, xs] = m
    lvl[ys, xs] = np.clip(np.floor(v), 0, 5).astype(int)
    own[ys, xs] = state["own"]
    hazy[ys, xs] = state["haze"]
    cellx[ys, xs] = xs if cx is None else cx
    celly[ys, xs] = ys if cy is None else cy
    shade[ys, xs] = dark


def put(x, y, m, v, dark=0.0):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        lay(np.array([y]), np.array([x]), m, np.array([v]), dark=dark)


def bar(x, y, w, h, m, v, dark=0.0):
    for j in range(int(h)):
        for i in range(int(w)):
            put(x + i, y + j, m, v, dark)


def stroke(x0, y0, x1, y1, th, m, v):
    """A straight timber or rope, th thick across its short way, pale on the upper side."""
    n = math.ceil(max(abs(x1 - x0), abs(y1 - y0), 1)) + 1
    flat = abs(x1 - x0) >= abs(y1 - y0)
    for k in range(n + 1):
        x, y = round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)
        for i in range(th):
            tone = v + (i == 0) - (i == th - 1 and th > 1)
            put(x + (0 if flat else i), y + (i if flat else 0), m, tone)


def face(o, U, V, box, cond=None):
    """Pixels of a slanted face, with their place (u, v) on it."""
    u0, u1, v0, v1 = box
    pts = [(o[0] + a * U[0] + b * V[0], o[1] + a * U[1] + b * V[1]) for a in (u0, u1) for b in (v0, v1)]
    xa, xb = max(0, int(min(p[0] for p in pts)) - 1), min(W, int(max(p[0] for p in pts)) + 2)
    ya, yb = max(0, int(min(p[1] for p in pts)) - 1), min(H, int(max(p[1] for p in pts)) + 2)
    if xa >= xb or ya >= yb:
        return (np.zeros(0, int),) * 2 + (np.zeros(0),) * 2
    ys, xs = np.mgrid[ya:yb, xa:xb]
    px, py = xs + 0.5 - o[0], ys + 0.5 - o[1]
    det = U[0] * V[1] - U[1] * V[0]
    u = (px * V[1] - py * V[0]) / det
    v = (py * U[0] - px * U[1]) / det
    k = (u >= u0) & (u < u1) & (v >= v0) & (v < v1)
    if cond is not None:
        k &= cond(u, v)
    return ys[k], xs[k], u[k], v[k]


# ---------------------------------------------------------------- what things are made of


def tex_stone(u, v, seed, high=5.0, wide=10.0, tone=2.6, lime=0.3):
    """Rough courses; no two stones alike. Returns step and the stone's own middle."""
    r = np.random.default_rng(seed)
    v = v + 0.35 * vn(u, v, 9, 9, seed + 1)
    lo, hi = float(np.min(v)) - 1, float(np.max(v)) + 1
    ul, uh = float(np.min(u)) - 1, float(np.max(u)) + 1
    out = np.zeros(len(u))
    cu, cv = np.array(u, float), np.array(v, float)
    y = lo - r.uniform(0, high)
    while y < hi:
        h = max(2.0, round(high * r.uniform(0.72, 1.3)))
        x = ul - r.uniform(0, wide)
        inrow = (v >= y) & (v < y + h)
        while x < uh:
            w = max(3.0, round(wide * r.choice([0.55, 0.75, 0.95, 1.1, 1.45]) * r.uniform(0.85, 1.15)))
            k = inrow & (u >= x) & (u < x + w)
            if k.any():
                i, j = u[k] - x, v[k] - y
                t = tone + r.choice([-1, -0.4, 0, 0, 0.4, 0.8])
                s = t + 0.45 * vn(i, j, 3.5, 2.5, int(r.integers(1, 9999)))
                s = np.where(j < 1, t + 0.9, s)
                if h > 4:
                    s = np.where(j >= h - 2, t - 0.8, s)
                s = np.where(i >= w - 2, s - 0.5, s)
                cut = [r.uniform(0.8, 1.2 + 0.18 * h) for _ in range(4)]
                a, b, c, d = i, w - 1 - i, j, h - 1 - j
                gap = (b < 0) | (d < 0) | (a + c < cut[0]) | (b + c < cut[1]) | (a + d < cut[2]) | (b + d < cut[3])
                joint = 1.0 if r.random() < lime else 0.0
                out[k] = np.where(gap, joint, np.maximum(1, s))
                cu[k], cv[k] = x + w / 2, y + h / 2
            x += w
        y += h
    return out, cu, cv


def tex_courses(u, v, seed, kind, high, wide, tone=2.5):
    """Tiles or slates: each its own tone, a dark lip under each course."""
    v = v + 0.5 * vn(u, v, 17, 30, seed + 3)
    row = np.floor(v / high)
    j = v - row * high
    off = (row % 2) * wide / 2 + hash2(row, 0 * row, seed) * 1.6
    col = np.floor((u + off) / wide)
    i = u + off - col * wide
    q = hash2(col, row, seed + 1)
    out = tone + np.where(q < 0.2, -0.8, np.where(q > 0.84, 0.9, 0.0))
    out = out + 0.8 * vn(u, v, 15, 9, seed + 2)
    out = np.where(j < 1, out - 1.35, out)
    out = np.where((j >= high - 1) & (high > 2.9), out + 0.55, out)
    if kind == TILE:
        out = np.where(i < 1, out - 0.85, out)
    else:
        out = np.where((i < 1) & (hash2(col, row, seed + 7) > 0.35), out - 0.8, out)
    out = np.where(hash2(col, row, seed + 5) > 0.988, 0, out)
    return out


def tex_thatch(u, v, deep, seed, tone=2.5):
    s = tone + 0.8 * vn(u, v, 1.7, 13, seed) + 0.6 * vn(u, v, 8, 14, seed + 1)
    col = np.floor(u / 2.6)
    jag = 3.4 * hash2(col, 0 * col, seed + 2) + 1.6 * vn(u, 0 * u, 15, 1, seed + 3)
    for part in (0.36, 0.7) if deep > 26 else (0.52,):
        d = v - (deep * part + jag)
        s = np.where((d >= -2.4) & (d < 0), s + 0.8, s)
        s = np.where((d >= 0) & (d < 1.8), s - 1.8, s)
    # The ridge: a cap of its own, sewn down.
    cap = 4 + 1.8 * np.abs(((u + seed % 7) % 9) / 4.5 - 1)
    s = np.where(v < cap, s + 0.6, s)
    s = np.where((v >= cap) & (v < cap + 1.2), s - 1.3, s)
    return np.clip(s, 0, 4.6)


def tex_boards(u, v, seed, wide=3.6, tone=2.4):
    col = np.floor(u / wide)
    i = u - col * wide
    s = tone + 1.3 * (hash2(col, 0 * col, seed) - 0.5) + 0.6 * vn(u, v, 1.3, 9, seed + 1)
    return np.where(i < 1, 0.4, s)


def tex_plaster(u, v, high, seed, tone=2.9):
    s = tone + 0.55 * vn(u, v, 17, 10, seed) + 0.35 * vn(u, v, 5, 4, seed + 1)
    s = s - 0.9 * np.clip((v - high * 0.72) / (high * 0.28), 0, 1) * (0.8 + vn(u, v, 7, 6, seed + 2))
    return np.clip(s, 1, 4.4)


def wall_paint(f, wall, high, seed, near, tone=0.0, bare=True, eave=True):
    """Dress a wall face: plaster over stone, or stone, or boards."""
    ys, xs, u, v = f
    if len(ys) == 0:
        return
    st, cu, cv = tex_stone(u, v, seed + 40, 2.6 + 2.2 * near, 4.5 + 4.5 * near, 2.5 + tone, 0.5)
    cx, cy = xs + cu - u, ys + cv - v
    if wall == STONE:
        lay(ys, xs, STONE, st, cx, cy)
    elif wall == WOOD:
        lay(ys, xs, WOOD, tex_boards(u, v, seed, 2.6 + near * 1.4, 2.5 + tone))
    else:
        s = tex_plaster(u, v, high, seed, 2.9 + tone)
        lay(ys, xs, COB, s)
        # Old coats come away: at the foot, and in one patch.
        if bare and near > 0.4:
            gone = vn(u, v, 13, 8, seed + 9) + 1.5 * np.clip((v - high * 0.74) / (high * 0.26), 0, 1) > 1.02
            lay(ys[gone], xs[gone], STONE, st[gone], cx[gone], cy[gone])
    if not eave:
        return
    # Shade under the eave.
    under = v < 2.5 + near * 2
    lvl[ys[under], xs[under]] = np.maximum(0, lvl[ys[under], xs[under]] - 1)
    deep = v < 1.4 + near
    lvl[ys[deep], xs[deep]] = np.maximum(0, lvl[ys[deep], xs[deep]] - 1)
    shade[ys[under], xs[under]] = 0.12


# ---------------------------------------------------------------- openings


def window(x, y, w, h, lit=True, near=1.0, shutters=0, slant=0.0, style=0, box=False, weak=0.0, curtain=0):
    """Frame, bars, sill, sometimes shutters. (x, y) is the upper left of the glass."""
    x, y, w, h = int(round(x)), int(round(y)), int(round(w)), int(round(h))
    m = GLASS if lit else PANE

    def sy(xx):
        return y + int(round((xx - x) * slant))

    for i in range(-1, w + 1):
        put(x + i, sy(x + i) - 1, WOOD, 3 if i % 5 else 2)
        put(x + i, sy(x + i) + h, WOOD, 1)
    for j in range(h):
        put(x - 1, sy(x - 1) + j, WOOD, 2)
        put(x + w, sy(x + w) + j, WOOD, 1)
    seed = x * 31 + y * 17
    drawn = hash2(x, y, 5) > 0.55 and w > 4
    for i in range(w):
        for j in range(h):
            e = math.hypot((i - w * (0.4 + 0.25 * hash2(x, y, 3))) / w, (j - h * 0.66) / h)
            v = 5.3 - 4.6 * e - weak if lit else 1.6 + (i - j > w - h) * 1 + (i + j < 2) * 1.2
            if lit and drawn and (i < 1 + w // 6 or i >= w - 1 - w // 6) and w > 5:
                v = 1.3  # a curtain drawn aside
            if lit and curtain and (i if curtain == 1 else w - 1 - i) < w * (0.52 - 0.16 * (j > h * 0.6)):
                v = 2.2 - (i % 2)  # half drawn, the light comes through the cloth
            put(x + i, sy(x + i) + j, m, max(0.3, v) if lit else v)
    # Bars.
    dark = 0.2 if lit else 0
    if w >= 4:
        for j in range(h):
            for c in [w // 2] if w < 8 else [w // 3, w - 1 - w // 3]:
                put(x + c, sy(x + c) + j, WOOD, 1 if near > 0.5 else dark)
    if h >= 6 and near > 0.4:
        for r in [h // 2] if h < 11 else [h // 3, 2 * h // 3]:
            for i in range(w):
                put(x + i, sy(x + i) + r, WOOD, 1)
    if style == 1 and w >= 5:  # rounded top
        for a in (0, w - 1):
            put(x + a, sy(x + a), COB if near > 0.5 else WOOD, 1)
    # Sill.
    for i in range(-2 if near > 0.4 else -1, w + (2 if near > 0.4 else 1)):
        put(x + i, sy(x + i) + h, STONE, 4 if lit else 3)
        if near > 0.55:
            put(x + i, sy(x + i) + h + 1, STONE, 1)
    if shutters:
        sw = max(2, round(w * 0.45))
        for side, x0 in ((1, x - 1 - sw), (2, x + w + 1)):
            if not shutters & side:
                continue
            for i in range(sw):
                for j in range(-1, h + 1):
                    v = 3 if i == 0 else 1 if i == sw - 1 else 2
                    if j in (1, h - 2):
                        v = 3 if i < sw - 1 else 1
                    put(x0 + i, sy(x0 + i) + j, WOOD, v)
    if box:
        for i in range(-1, w + 1):
            put(x + i, sy(x + i) + h + 1, WOOD, 3)
            put(x + i, sy(x + i) + h + 2, WOOD, 1)
            q = hash2(x + i, y, 11)
            put(x + i, sy(x + i) + h, GRASS, 4 if q > 0.5 else 2)
            if q > 0.35:
                put(x + i, sy(x + i) + h - 1, GRASS, 3 if q > 0.7 else 2)
    if lit:
        size = 0.6 + 0.4 * near
        lights.append(dict(x=x + w / 2, y=y + h * 0.6, r=(7 + w * 1.15) * size + 3, p=0.44 - weak * 0.06, own=state["own"]))
        windows.append([x, y, w, h, state["own"]])
    return seed


def doorway(x, base, w, h, seed, near=1.0, light=False, stoop=True, round_top=False):
    """A plank door in its frame, with a stoop."""
    x, base, w, h = int(round(x)), int(round(base)), int(round(w)), int(round(h))
    tone = 2 + int(seed % 2)
    for j in range(h):
        for i in range(w):
            if round_top and j < 3 and (i < 3 - j or i >= w - 3 + j):
                continue
            v = tone + (hash2(i // 3, 0, seed) > 0.6) - (vn(i, j, 1.2, 6, seed) < -0.45)
            if i % 3 == 2 and near > 0.35:
                v = 0
            put(x + i, base - h + j, WOOD, v)
    if near > 0.5:
        for j in (h // 4, h - h // 4 - 1):
            bar(x, base - h + j, w - 2, 1, IRON, 2)
        put(x + w - 2, base - h // 2, IRON, 5)
    for j in range(h + 1):
        put(x - 1, base - j, WOOD, 3)
        put(x + w, base - j, WOOD, 1)
        if near > 0.7:
            put(x - 2, base - j, WOOD, 1)
    for i in range(-2, w + 2):
        put(x + i, base - h - 1, WOOD, 4 if near > 0.5 else 3)
        if near > 0.6:
            put(x + i, base - h, WOOD, 1)
    if light:
        for i in range(1, w - 1):
            for j in range(1, 3 + (near > 0.6)):
                put(x + i, base - h + j, GLASS if i % 4 != 3 else WOOD, 4 if j > 1 else 3)
        windows.append([x + 1, base - h + 1, w - 2, 2 + (near > 0.6), state["own"]])
        lights.append(dict(x=x + w / 2, y=base - h + 2, r=11 + 7 * near, p=0.42, own=state["own"]))
    if stoop:
        bar(x - 2, base, w + 4, 1, STONE, 4)
        bar(x - 2, base + 1, w + 4, 1 + (near > 0.6), STONE, 2)


def archway(cx, base, w, h, near, seed, lit=True):
    """A passage through a house or wall, light from the yard behind it."""
    half = w / 2
    for y in range(int(base - h) - 3, int(base)):
        for x in range(int(cx - half) - 4, int(cx + half) + 5):
            dx = (x + 0.5 - cx) / half
            top = base - h + half * 0.9
            e = math.hypot(dx, min(0, y + 0.5 - top) / (half * 0.9))
            if e < 1:
                back = (y - (base - h)) / h
                far = math.hypot(dx * 1.7, max(0, 0.45 - back) * 3) < 1 and back < 0.86
                if back > 0.86:
                    put(x, y, PATH, 2 + (hash2(x // 3, y, seed) > 0.5))
                elif far and lit:
                    v = 1.2 + 1.8 * back + 0.5 * vn(x, y, 3, 3, seed)
                    put(x, y, STONE, v)
                else:
                    put(x, y, VOID, 1 + (dx < -0.7), 0.3)
            elif e < 1 + (2.6 + near) / half and near > 0.3:
                if y >= top:
                    k = int(y // 4)
                    edge = y % 4 == 0
                else:
                    a = math.degrees(math.atan2(y - top, x + 0.5 - cx))
                    k = int(a // 24)
                    edge = (a % 24) < 24 * 0.18
                put(x, y, STONE, 1 if edge else 3 + (hash2(k, int(cx), 4) > 0.6))
    if lit:
        lights.append(dict(x=cx, y=base - h * 0.3, r=w * 1.15 + 5, p=0.62, own=state["own"]))


# ---------------------------------------------------------------- houses


def chimney(x, y, w, h, near, seed, brick=False, pots=1, smoke=0):
    """A stack standing on the roof; (x, y) is its foot's left."""
    x, y = int(round(x)), int(round(y))
    ys, xs, u, v = face((x, y - h), (1, 0), (0, 1), (0, w, 0, h))
    if brick:
        s = tex_courses(u, v, seed, TILE, 3 if near > 0.5 else 2, 4, 2.5)
        lay(ys, xs, TILE, s)
    else:
        s, cu, cv = tex_stone(u, v, seed, 2.4 + 1.6 * near, 3.5 + 2.5 * near, 2.6, 0.6)
        lay(ys, xs, STONE, s, xs + cu - u, ys + cv - v)
    right = u >= w * 0.66
    lvl[ys[right], xs[right]] = np.maximum(0, lvl[ys[right], xs[right]] - 1)
    left = u < 1
    lvl[ys[left], xs[left]] = np.minimum(4, lvl[ys[left], xs[left]] + 1)
    bar(x - 1, y - h, w + 2, 1, STONE, 4)
    bar(x - 1, y - h + 1, w + 2, 1, STONE, 1)
    pw = 2 if w < 9 else 3
    for k in range(pots):
        px = x + round((k + 0.5) * w / pots - pw / 2)
        ph = 2 + (seed + k) % 2 + (near > 0.6)
        bar(px, y - h - ph, pw, ph, TILE, 3)
        bar(px + pw - 1, y - h - ph, 1, ph, TILE, 1)
        bar(px, y - h - ph, pw, 1, TILE, 0)
    if smoke:
        smokes.append((x + w / 2, y - h - 3, smoke, near, seed))


def roof_paint(f, kind, deep, near, seed, tone):
    ys, xs, u, v = f
    if len(ys) == 0:
        return
    if kind == THATCH:
        s = tex_thatch(u, v, deep, seed, 2.55 + tone)
        lay(ys, xs, THATCH, s)
    else:
        high = (2.5 + 1.5 * near) if kind == TILE else (2.2 + 1.3 * near)
        wide = (3 + 2 * near) if kind == TILE else (3.4 + 2.6 * near)
        s = tex_courses(u, v, seed, kind, max(2, round(high)), wide, 2.55 + tone)
        lay(ys, xs, kind, s)
        if near > 0.5:
            moss = vn(u, v, 7, 3.5, seed + 77) + 0.5 * v / deep > 1.0
            lay(ys[moss], xs[moss], GRASS, np.maximum(1, s[moss] - 0.2))
        ridge = v < 1.6
        lvl[ys[ridge], xs[ridge]] = np.where((u[ridge] // 4) % 4 == 0, 2, 4)


def frame_wall(X, ey, w, wh, near, kind, seed, gable=0):
    """Timbers over a front wall. X maps a place along the wall to the screen."""
    th = 2 if near > 0.55 else 1
    v = 2
    a, b = sorted((X(0), X(w)))
    b -= 1
    base = ey + wh
    mid = ey + wh * 0.5
    if kind & 1:  # posts
        n = max(2, round(w / (15 + 6 * near)))
        for k in range(n + 1):
            x = a + (b - th + 1 - a) * k / n + (0 if k in (0, n) else 2 * hash2(k, 0, seed) - 1)
            stroke(x, ey, x, base - 1, th, WOOD, v)
        stroke(a, mid, b, mid + hash2(seed, 1, 2) * 2 - 1, th, WOOD, v)
        stroke(a, ey, b, ey, th, WOOD, v)
    if kind & 2:  # braces
        s = wh * 0.42
        stroke(a + 1, mid, a + 1 + s * 0.8, ey + 1, th, WOOD, v)
        stroke(b - 1, mid, b - 1 - s * 0.8, ey + 1, th, WOOD, v)
    if gable and kind & 4:
        stroke(a + 2, ey - 1, b - 2, ey - 1, th, WOOD, v)
        c = (a + b) / 2
        plan = seed % 3
        if plan == 0:  # king post and struts
            stroke(c, ey - gable + 3, c, ey, th, WOOD, v)
            stroke(c - w * 0.24, ey - 1, c, ey - gable * 0.45, th, WOOD, v)
            stroke(c + w * 0.24, ey - 1, c, ey - gable * 0.45, th, WOOD, v)
        elif plan == 1:  # a collar on two posts
            y = ey - gable * 0.62
            stroke(c - w * 0.17, y, c + w * 0.17, y, th, WOOD, v)
            stroke(c - w * 0.2, ey - gable * 0.55, c - w * 0.2, ey, th, WOOD, v)
            stroke(c + w * 0.2, ey - gable * 0.55, c + w * 0.2, ey, th, WOOD, v)
        else:  # crossed braces low down
            stroke(c - w * 0.36, ey - gable * 0.24, c - w * 0.2, ey, th, WOOD, v)
            stroke(c + w * 0.36, ey - gable * 0.24, c + w * 0.2, ey, th, WOOD, v)
            stroke(c - w * 0.34, ey - gable * 0.27, c + w * 0.34, ey - gable * 0.27, th, WOOD, v)


def openings(x0, x1, ey, base, floors, near, seed, box=0):
    """Windows and doors by a plan: one string for each floor, one letter for each bay.

    W lit, w dark, S and s the same with shutters, B lit with a flower box, L lit and
    low, C and K lit with a curtain half drawn, D door, E door with a light over it, A lit passage, a dark passage, . nothing.
    """
    for f, plan in enumerate(floors):
        fh = (base - ey) / len(floors)
        fy = ey + f * fh
        n = len(plan)
        for k, c in enumerate(plan):
            cx = x0 + (x1 - x0) * (k + 0.5) / n + 2.4 * near * (hash2(k, f, seed) - 0.5)
            size = 0.86 + 0.3 * hash2(k, f, seed + 1)
            w = max(3, round((4.4 + 5.0 * near) * size))
            h = max(4, round(min(fh * 0.52, (4.6 + 6.2 * near) * (0.9 + 0.2 * hash2(f, k, seed)))))
            top = fy + (fh - h) * 0.46 + (f == 0) * near * 1.4
            if c in "WwSsBLCK":
                lit = c in "WSBLCK"
                if c == "L":
                    w, h = round(w * 1.5), max(4, round(h * 0.75))
                sh = 0 if c not in "Ss" else 1 + int(hash2(k, f, seed + 6) * 2.99)
                window(cx - w / 2, top, w, h, lit, near, sh, style=seed % 3 == 0, box=c == "B" and near > 0.5, weak=1.2 * hash2(k, f, seed + 8), curtain=" CK".find(c) if c in "CK" else 0)
            elif c in "DE":
                dw, dh = round(5 + 7 * near), round(min(fh * 0.8, 9 + 14 * near))
                doorway(cx - dw / 2, base - 1, dw, dh, seed + k, near, c == "E", round_top=seed % 4 == 1)
            elif c in "Aa":
                archway(cx, base, round(7 + 11 * near), round(min(fh * 0.86, 10 + 15 * near)), near, seed, c == "A")


def house(kind, x, base, w, wh, rh, roof, wall, near, side=0, floors=(), gab="", chim=(), frame=0, hip=0.0, sag=1.0, seed=1, jet=0, dorm=(), haze=0.0, flank="", tone=0.0, ftone=0.0):
    """One house. kind E has its eaves to us, G its gable; side is how much flank shows,
    to the right if above nought and to the left if below."""
    me = new(haze)
    before_own = own.copy()
    d = 1 if side >= 0 else -1
    s = abs(side)
    lean = 0.36
    ey = base - wh
    ov = 2 + round(1.6 * near)
    X = (lambda u: x + u) if d > 0 else (lambda u: x + w - u)
    lit_side = ftone + 0.25 if d < 0 else ftone - 0.75  # the sky lights what looks left
    if s:
        f = face((X(w), ey), (d, -lean), (0, 1), (0, s, 0, wh))
        wall_paint(f, wall, wh, seed + 3, near, lit_side)
        for k, c in enumerate(flank):
            ww, hh = max(3, round(3 + 3.4 * near)), max(4, round(5 + 5 * near))
            at = s * (k + 0.5) / len(flank)
            sx = X(w) + d * at - ww / 2
            sy = ey - (at - d * ww / 2) * lean + wh * 0.3
            if c in "Ww":
                window(sx, sy, ww, hh, c == "W", near, slant=-lean * d)
    def flank_timber():
        if s and (ftone or near > 0.8) and wall == COB:
            th = 2 if near > 0.55 else 1
            stroke(X(w), ey, X(w) + d * s, ey - s * lean, th, WOOD, 1)
            stroke(X(w) + d * (s - 1), ey - s * lean, X(w) + d * (s - 1), base - s * lean - 1, th if d < 0 else 1, WOOD, 1)

    if kind == "E":
        half = s / 2
        rise = rh + half * lean
        if s:
            peak = rise
            f = face(
                (X(w), ey), (d, -lean), (0, 1), (0, s, -peak - 2, 0.6),
                lambda u, v: v >= -rh * (1 - np.abs(u - half) / half) + 0.5,
            )
            wall_paint(f, wall if wall != STONE else STONE, wh, seed + 5, near, lit_side - 0.8, False, False)
            flank_timber()
        f = face((X(0), ey), (d, 0), (0, 1), (0, w, 0, wh))
        wall_paint(f, wall, wh, seed, near, tone)
        frame_wall(X, ey, w, wh, near, frame, seed)
        if jet:
            y = ey + wh * 0.5
            stroke(min(X(0), X(w)) - 1, y, max(X(0), X(w)), y, 2, WOOD, 3)
            k = (own == me) & (YY > y + 1) & (YY <= y + 3 + near * 2) & ((mat == COB) | (mat == STONE))
            lvl[k] = np.maximum(0, lvl[k] - 1)
        openings(min(X(0), X(w)), max(X(0), X(w)), ey, base, floors, near, seed)
        o = (X(0) + d * half, ey - rise)
        V = (-d * half / rise, 1)
        drop = 2 + round(1.5 * near) if roof == THATCH else 1
        dip = lambda u: sag * near * 1.8 * np.sin(np.pi * np.clip(u / w, 0, 1))  # noqa: E731
        length = rise + ov * 0.7

        def on(u, v):
            v = v - dip(u) * (1 - v / length)
            end = hip * w * (1 - v / length)
            rag = drop + (1.4 * hash2(u // 2, 0 * u, seed + 21) if roof == THATCH else 0)
            left = u >= end - ov
            right = u <= w + ov - end * (s == 0) - (0 if not s else 0)
            return (v >= 0) & (v < length + rag) & left & right

        f = face(o, (d, 0), V, (-ov - 1, w + ov + 1, -2, length + drop + 3), on)
        f = (f[0], f[1], f[2], f[3] - dip(f[2]) * (1 - f[3] / length))
        roof_paint(f, roof, rise, near, seed + 11, 0.15 + tone)
        ys, xs, u, v = f
        if len(ys):
            lip = v >= length - 0.6
            if roof == THATCH:
                q = v[lip] - length + 0.6
                lvl[ys[lip], xs[lip]] = np.where(q < 1, 4, np.where(hash2(xs[lip], ys[lip], 3) > 0.5, 1, 2))
                last = v >= length + drop - 1
                lvl[ys[last], xs[last]] = 1
            else:
                lvl[ys[lip], xs[lip]] = 1
            if s:  # the verge over the gable end
                edge = u >= w + ov - (1.6 if near > 0.5 else 1)
                lvl[ys[edge], xs[edge]] = 4 if d < 0 else 3
                e2 = (u >= w + ov - 3.2) & ~edge
                lvl[ys[e2], xs[e2]] = np.maximum(0, lvl[ys[e2], xs[e2]] - 1)
        for at, dw, c in dorm:
            dormer(X(at * w) - dw / 2 + d * half * 0.45, ey - rh * 0.22, dw, near, roof, c, seed + int(at * 90))
        ridge = lambda t: (X(t * w) + d * half, ey - rise + sag * near * 1.8 * math.sin(math.pi * t))  # noqa: E731
    else:
        apex = (X(w / 2), ey - rh)
        length = math.hypot(w / 2, rh)
        V = (d * w / 2 / length, rh / length)
        drop = 1.6 if roof == THATCH else 0.6
        over = ov * 0.8
        f = face(
            apex, (d, -lean), V, (-1.5, s + 2, 0, length + over + drop + 1),
            lambda u, v: v < length + over + drop * hash2(u // 2, 0 * u, seed + 4),
        )
        if s:
            roof_paint(f, roof, length, near, seed + 11, (0.35 if d < 0 else -0.55) + tone)
            ys, xs, u, v = f
            lip = v >= length + over - 1.2
            lvl[ys[lip], xs[lip]] = np.where(v[lip] < length + over - 0.2, 3, 1)
        flank_timber()
        slope = 2 * rh / w
        f = face((X(0), ey), (d, 0), (0, 1), (0, w, -rh, wh), lambda u, v: v >= -rh + np.abs(u - w / 2) * slope)
        wall_paint((f[0], f[1], f[2], f[3] + rh), wall, wh + rh, seed, near, tone)
        frame_wall(X, ey, w, wh, near, frame, seed, rh)
        if jet:
            stroke(min(X(0), X(w)) - 1, ey, max(X(0), X(w)), ey, 2 if near > 0.5 else 1, WOOD, 3)
            k = (own == me) & (YY > ey + 1) & (YY <= ey + 3 + near * 2) & (mat == COB) & (XX >= min(X(0), X(w))) & (XX < max(X(0), X(w)))
            lvl[k] = np.maximum(0, lvl[k] - 1)
        if gab:
            gw = max(3, round(4 + 3.6 * near))
            gh = max(4, round(5 + 4.2 * near))
            gx, gy = X(w / 2) - gw / 2, ey - rh * 0.4 - gh / 2
            if gab == "H":  # a loft door and its hoist
                doorway(gx, gy + gh + 1, gw, gh + 1, seed, near, stoop=False)
                stroke(gx + gw / 2, gy - 4, gx + gw / 2 + 5 * near, gy - 5, 1, WOOD, 3)
                for j in range(round(8 * near)):
                    put(gx + gw / 2 + 5 * near, gy - 4 + j, WOOD, 3)
            elif gab in "oO":
                rr = 1.6 + 1.5 * near
                for yy in range(int(gy), int(gy + 10)):
                    for xx in range(int(gx) - 1, int(gx + gw) + 2):
                        e = math.hypot(xx + 0.5 - X(w / 2), yy + 0.5 - gy - gh / 2)
                        if e < rr:
                            put(xx, yy, GLASS if gab == "O" else PANE, 5.2 - e if gab == "O" else 2)
                        elif e < rr + 1:
                            put(xx, yy, STONE, 3 if yy < gy + gh / 2 else 1)
                if gab == "O":
                    lights.append(dict(x=X(w / 2), y=gy + gh / 2, r=8 + 5 * near, p=0.4, own=me))
            else:
                window(gx, gy, gw, gh, gab in "WS", near, 3 if gab in "Ss" else 0)
        openings(min(X(0), X(w)), max(X(0), X(w)), ey, base, floors, near, seed)
        # The front edges of the roof, thick for thatch, a board for the rest.
        thick = (2.6 + 2.6 * near) if roof == THATCH else (1.4 + 1.2 * near)
        for q in (-1, 1):
            Vq = (q * w / 2 / length, rh / length)
            nrm = (-Vq[1] * q, Vq[0] * q)
            nrm = (0, 1)
            f = face((X(w / 2), ey - rh - 1), Vq, nrm, (-0.5, length + over, -1, thick))
            ys, xs, u, v = f
            m = THATCH if roof == THATCH else WOOD
            t = np.where(v < 0.3, 4 if q < 0 else 3, np.where(v > thick - 1.3, 1, 3 if q < 0 else 2))
            if roof == THATCH:
                t = t - (vn(u, v, 2, 3, seed + q) > 0.35) * (v > 0.3)
            lay(ys, xs, m, t)
            # Shade it throws on the wall.
            f = face((X(w / 2), ey - rh - 1), Vq, nrm, (3, length - 1, thick, thick + 1.2 + near))
            k = (own[f[0], f[1]] == me) & (mat[f[0], f[1]] != roof) & (mat[f[0], f[1]] != GLASS)
            lvl[f[0][k], f[1][k]] = np.maximum(0, lvl[f[0][k], f[1][k]] - 1)
        ridge = lambda t: (apex[0] + d * s * t, apex[1] - s * lean * t)  # noqa: E731
    for k, c in enumerate(chim):
        t, cw, ch = c[:3]
        cx, cy = ridge(t)
        chimney(cx - cw / 2, cy + 3 + 2 * near, cw, ch, near, seed + 60 + k, *c[3:])
    # Hold the house off what stands behind it.
    mine = own >= me
    rim = np.zeros((H, W), bool)
    reach = 1 + round(2 * near)
    for dx, dy in ((reach, 0), (reach, reach), (1, 0), (2, 1), (-1, 0), (0, -1)):
        rim |= np.roll(mine, (dy, dx), (0, 1))
    rim &= ~mine & (mat > 0) & (before_own > 0) & (mat != GLASS)
    lvl[rim] = np.maximum(0, lvl[rim] - 1)
    shade[rim] += 0.1
    return me


def dormer(x, y, w, near, roof, lit, seed):
    """A small gable in the roof; (x, y) is its lower left."""
    x, y, w = int(round(x)), int(round(y)), int(round(w))
    h = max(5, round(w * 0.62))
    rh = max(3, round(w * 0.5))
    for j in range(h + rh):
        half = min(w / 2, (j + 1) * (w / 2) / rh)
        for i in range(w):
            if abs(i + 0.5 - w / 2) <= half:
                put(x + i, y - h - rh + j, COB, 2)
    ww, hh = max(3, w - 5 - (w > 10)), max(4, h - 2)
    window(x + (w - ww) / 2, y - hh - 1, ww, hh, lit == "W", near)
    for i in range(-1, w // 2 + 1):
        yy = y - h - rh + round((w / 2 - i) * 0 + (w // 2 - i) * rh / (w / 2)) - 1
        for t in range(2 + (near > 0.6)):
            put(x + i, yy + t, roof, (4, 2, 1)[t])
            put(x + w - 1 - i, yy + t, roof, (3, 1, 0)[t])
    for j in range(h):
        put(x + w, y - j, roof, 0)
        put(x + w + 1, y - j + 1, roof, 1)


# ---------------------------------------------------------------- streets and small things


def terrace(base, x0, x1, near, haze, seed, wall=22, lane=6, low=60):
    """The street one row of houses stands on, and the old wall that holds it up."""
    new(haze)
    b = base[None, :]
    band = (XX >= x0) & (XX < x1)
    m = band & (YY >= b) & (YY < b + lane)
    ys, xs = np.nonzero(m)
    s, cu, cv = tex_stone(xs.astype(float), (ys - base[xs]) * 1.0, seed, 2.0, 7.0 * (0.5 + near / 2), 2.4, 0.6)
    lay(ys, xs, PATH, s, cu, ys)
    m = band & (YY >= b + lane) & (YY < b + lane + wall)
    ys, xs = np.nonzero(m)
    s, cu, cv = tex_stone(xs.astype(float), (ys - base[xs]) * 1.0, seed + 1, 3 + 2.4 * near, 6 + 5 * near, 2.0, 0.3)
    lay(ys, xs, STONE, s, cu, ys)
    top = m & (YY < b + lane + 1)
    lvl[top] = 3
    m = band & (YY >= b + lane + wall) & (YY < b + lane + wall + low)
    ys, xs = np.nonzero(m)
    lay(ys, xs, STONE, 0.6 + 0.8 * vn(xs, ys, 11, 5, seed + 2))


def stairs(x0, y0, x1, y1, w0, w1, near, haze, seed, side=True, glow=0.3):
    """Worn steps from (x0, y0) at the foot to (x1, y1) at the head; x is the middle."""
    flights.append(new(haze))
    n = max(3, round((y0 - y1) / (2.6 + 1.6 * near)))
    wall = 2 + round(2 * near)
    for k in range(n - 1, -1, -1):
        t = k / n
        cx, w = x0 + (x1 - x0) * t, w0 + (w1 - w0) * t
        top = round(y0 + (y1 - y0) * (k + 1) / n)
        low = round(y0 + (y1 - y0) * k / n)
        a, b = round(cx - w / 2), round(cx + w / 2)
        for y in range(top, low + 1):
            for x in range(a, b):
                worn = abs(x - cx) < w * 0.24
                if y == top:
                    v = 4 if hash2(x // 7, k, seed) > 0.12 else 3
                elif y == low:
                    v = 0
                else:
                    v = 2 + worn - (hash2(x // 9, k, seed + 1) < 0.18)
                put(x, y, STONE, v)
                if 0 <= x < W:
                    reach = w * (0.5 - 0.3 * k / n) + 2 * hash2(k, x // 5, seed + 3)
                    rim = np.clip((reach - abs(x - cx)) / (w * 0.16) + 0.35, 0.35, 1)
                    tread[y, x] = glow * (1 - 0.62 * k / n) * rim * (1 if y == top else 0.58)
        if side:
            for q, xx in ((0, a - wall), (1, b)):
                for i in range(wall):
                    for y in range(top - 2, low + 1):
                        v = 3 if i == 0 else 1 if i == wall - 1 else 2
                        if y == top - 2 and k == n - 1:
                            v = 4
                        if (y * 7 // 3 + q) % 5 == 0:
                            v = max(0, v - 1)
                        put(xx + i, y, STONE, v)
                        tread[y, min(W - 1, xx + i)] = glow * (1 - 0.62 * k / n) * (0.55 if i == q * 0 else 0.3)


def crown(cx, cy, rx, ry, haze, seed, trunk=0):
    """A small round tree or bush, pale on the sky side, leaves in clumps."""
    new(haze)
    if trunk:
        bar(cx - 1, cy + ry - 2, 3, trunk, WOOD, 1)
        bar(cx - 1, cy + ry - 2, 1, trunk, WOOD, 3)
    for y in range(int(cy - ry) - 2, int(cy + ry) + 3):
        for x in range(int(cx - rx) - 2, int(cx + rx) + 3):
            u, v = (x - cx) / rx, (y - cy) / ry
            rag = vn(x, y, 3.2, 2.6, seed)
            if u * u + v * v + 0.45 * rag + 0.25 * vn(x, y, 1.4, 1.4, seed + 2) > 1:
                continue
            t = 1.9 - 0.7 * u - 1.2 * v + 0.8 * rag + 0.9 * vn(x, y, 1.5, 1.2, seed + 1)
            put(x, y, GRASS, max(0, min(4, t)))


def washing(x0, y0, x1, y1, seed, near, haze, drop=5):
    """A line between two houses with the week's wash forgotten on it."""
    new(haze)
    r = np.random.default_rng(seed)

    def at(x):
        t = (x - x0) / (x1 - x0)
        return y0 + (y1 - y0) * t + drop * 4 * t * (1 - t)

    for x in range(int(x0), int(x1) + 1):
        put(x, round(at(x)), WOOD, 3)
    x = x0 + r.integers(4, 7)
    while x < x1 - 8:
        w = int(r.integers(4, 9) * (0.5 + near / 2) + 1)
        h = int(r.integers(6, 11) * (0.5 + near / 2) + 1)
        m, tone = [(CLOTH, 3), (CLOTH, 4), (TILE, 3), (SLATE, 4), (CLOTH, 3)][int(r.integers(0, 5))]
        shirt = r.random() < 0.35 and w > 4
        for i in range(w):
            top = round(at(x + i))
            hang = h - (r.random() < 0.2)
            for j in range(hang):
                if shirt and j > 2 and i in (0, w - 1):
                    continue
                v = tone - (i % 3 == 2) - (j == hang - 1) + (j == 0)
                put(x + i, top + j, m, v)
        x += w + int(r.integers(2, 6))


def tuft(x, y, size, seed, tone=2):
    r = np.random.default_rng(seed)
    n = int(r.integers(3, 5)) + size // 3
    wind = r.uniform(0.05, 0.4)
    for k in range(n):
        side = (k + 0.5) / n - 0.5
        lean = wind + side * 0.9 + r.uniform(-0.12, 0.12)
        tall = size * r.uniform(0.7, 1.1) * (1 - 1.1 * abs(side + r.uniform(-0.2, 0.2)))
        for i in range(max(2, int(tall) + 1)):
            t = i / max(1, tall)
            v = tone - 2 + (t > 0.25) + (t > 0.6) + (t > 0.92 and k % 2 == 0)
            put(round(x + side * n * 0.9 + lean * tall * t * t), y - i, GRASS, max(1, v))


# ---------------------------------------------------------------- sky and far land

SIDE = [(0, 420), (52, 420), (66, 372), (84, 326), (108, 272), (118, 250), (140, 236), (178, 204), (222, 172)]
SIDE += [(248, 142), (262, 136), (320, 132), (380, 128), (440, 131), (500, 140), (560, 158), (640, 186)]
HILL = np.interp(np.arange(W), *zip(*SIDE))
BRIGHT = [(46, 58, 1), (118, 27, 0), (186, 92, 1), (247, 40, 0), (30, 148, 0), (92, 178, 1)]
BRIGHT += [(334, 22, 1), (421, 47, 0), (508, 30, 1), (566, 84, 0), (612, 52, 1), (142, 128, 0)]


def draw_sky():
    base = np.interp(YY, [0, 60, 120, 180, 240, 290, 330], [0.5, 1.1, 2.0, 2.9, 3.8, 4.7, 5.5])
    base = base + 0.5 * noise2(H, W, 10, 90, 3) + 0.2 * noise2(H, W, 4, 26, 4)
    base = np.minimum(base, 4.8)
    axis = 150 + (150 - YY) * 1.5 + 14 * noise1(H, 34, 5)[:, None]
    away = np.abs(XX - axis) / (46 + 14 * noise2(H, W, 14, 22, 6))
    river = np.clip(1.15 - away, 0, 1) * np.clip((260 - YY) / 60, 0, 1)
    base += 0.95 * river + 0.5 * river * noise2(H, W, 7, 12, 7)
    idx = np.floor(np.minimum(base, 5.6) + (bayer(H, W) - 0.5) * 0.3)
    idx = clean(np.clip(idx, 0, 5).astype(int), np.ones((H, W), bool), 2)
    img[:] = np.array(door.SKY, np.uint8)[idx]
    r = np.random.default_rng(151)
    tones = ramp("5a5f92 8287b4 b4b7d6 e6e6f2")
    placed = [(x, y) for x, y, _ in BRIGHT]
    count = 0
    for _ in range(4000):
        x, y = int(r.integers(2, W - 3)), int(2 + 290 * r.random() ** 1.2)
        gap = 5 if river[y, x] > 0.35 else 12
        if y > HILL[x] or any((x - a) ** 2 + (y - b) ** 2 < gap * gap for a, b in placed):
            continue
        if count >= 330:
            break
        count += 1
        placed.append((x, y))
        t = r.random()
        img[y, x] = tones[0 if t < 0.5 else 1 if t < 0.82 else 2]
        if t > 0.93:
            img[y, x + 1] = tones[0]
    for x, y, big in BRIGHT:
        img[y, x] = tones[3]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            img[y + dy, x + dx] = tones[1 if big else 0]
        if big:
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                img[y + dy, x + dx] = door.SKY[5]


def draw_land():
    """What shows beyond the wall on the left: fells, dark fields, groves."""

    def paint(m, v, colours):
        idx = clean(np.clip(np.floor(v), 0, len(colours) - 1).astype(int), m, 3)
        img[m] = np.array(colours, np.uint8)[idx[m]]

    top = np.interp(np.arange(W), [0, 7, 15, 22, 28, 33, 41, 50, 60, 72, 640], [313, 309, 311, 304, 302, 307, 309, 314, 310, 316, 316])
    top += 1.1 * noise1(W, 4, 12) + 0.6 * noise1(W, 2, 13)
    u = XX + 2.6 * noise2(H, W, 2.5, 4, 26)
    v = np.full((H, W), 1.4)
    v[(u < 28) & (u > 27 - (YY - 301) * 0.8) & (YY < 312)] = 2.4
    v[(u >= 28) & (u < 28 + (YY - 300) * 1.1) & (YY < 314)] = 0.4
    v[(u < 7) & (u > 6 - (YY - 308) * 1.1) & (YY < 314)] = 2.4
    v[(u < 60) & (u > 60 - (YY - 308) * 1.8) & (YY < 314)] = 2.4
    paint(YY >= top[None, :], v, door.FELLS)
    for i, (y0, cell) in enumerate(((333, 40), (352, 50), (386, 60))):
        line = y0 + 5 * noise1(W, 38, 31 + i) + 1.0 * noise1(W, 7, 41 + i)
        deep = YY - line[None, :]
        v = 1.35 + 0.95 * noise2(H, W, 4 + 2 * i, cell, 60 + i) - 0.03 * deep + np.exp(-deep / 2.5)
        paint(deep >= 0, np.clip(v, 0, 2.9), door.LAND[i])
        r = np.random.default_rng(90 + i)
        for gx, n, spread in ((14 + 26 * i, 5, 22), (78 - 6 * i, 6, 30)):
            for k in range(n):
                size = (2.6, 3.8, 5.6)[i] * r.uniform(0.75, 1.2)
                cx = gx + (k / (n - 1) - 0.5) * spread + r.uniform(-1.5, 1.5)
                cy = line[int(np.clip(cx, 0, W - 1))] - size * 0.2 + r.uniform(0, 2)
                e = ((XX - cx) / size) ** 2 + ((YY - cy) / (size * 0.8)) ** 2 + 0.3 * noise2(H, W, 2, 2, 200 + k)
                up = -0.35 * (XX - cx) / size - 0.85 * (YY - cy) / size + 0.3 * noise2(H, W, 2, 2, 300 + k)
                img[e < 1] = np.array(door.LAND[i], np.uint8)[np.where(up > 0.45, 2, np.where(up > -0.1, 1, 0))][e < 1]


# ---------------------------------------------------------------- the city, back to front


def curve(points):
    xs, ys = zip(*points)
    out = np.interp(np.arange(W), xs, ys)
    k = np.hanning(41)
    return np.round(np.convolve(np.pad(out, 20, mode="edge"), k / k.sum(), "valid")).astype(int)


R5 = curve([(0, 300), (150, 246), (200, 208), (260, 176), (330, 166), (430, 166), (520, 178), (640, 210)])
R4 = curve([(0, 340), (120, 288), (170, 240), (240, 214), (330, 206), (450, 208), (540, 220), (640, 246)])
R3 = curve([(0, 380), (80, 330), (130, 288), (200, 264), (320, 256), (450, 258), (560, 270), (640, 288)])
R2 = curve([(0, 420), (60, 392), (110, 346), (180, 326), (300, 316), (460, 320), (560, 330), (640, 344)])


def draw_crest():
    new(0.42)
    ys, xs = np.nonzero((XX > 57) & (YY >= HILL[None, :]) & (YY > HILL[None, :] + 2 + 1.5 * noise1(W, 9, 71)[None, :]))
    lay(ys, xs, GRASS, 1.3 + 0.8 * vn(xs, ys, 20, 5, 72))
    for x, rx, ry, s in ((252, 11, 9, 1), (238, 7, 6, 2), (505, 12, 10, 3), (522, 8, 7, 4), (541, 6, 5, 5)):
        crown(x, HILL[x] - ry * 0.5, rx, ry, 0.44, s)
    hz = 0.36
    # The long hall: three buildings of three ages under one long wall, chimneys all along.
    house("E", 438, 141, 50, 18, 19, SLATE, STONE, 0.34, 0, ["WwWW"], chim=[(0.3, 5, 12, False, 2, 26), (0.78, 4, 9)], hip=0.16, seed=503, haze=hz)
    house("E", 268, 141, 52, 19, 18, THATCH, COB, 0.36, -14, ["WWw"], chim=[(0.34, 5, 11, True, 1, 30), (0.86, 4, 14)], seed=501, haze=hz, frame=1, flank="W")
    house("E", 316, 142, 128, 24, 25, TILE, STONE, 0.42, 0, ["WWWwEWWWwW"], chim=[(0.07, 5, 12), (0.24, 6, 17, False, 2, 38), (0.41, 5, 10, True), (0.58, 7, 14, False, 2, 34), (0.8, 5, 18, True), (0.94, 5, 10)], sag=3.4, seed=502, haze=hz, dorm=[(0.33, 9, "W"), (0.7, 8, "w")])


def draw_row5():
    hz = 0.32
    terrace(R5, 150, 640, 0.3, hz, 510, 12, 4)
    n = 0.4
    house("G", 188, 214, 26, 17, 17, SLATE, COB, n, -12, ["Ww"], "o", [(0.6, 4, 9)], seed=511, haze=hz, frame=4)
    house("E", 212, 199, 40, 17, 17, TILE, STONE, n, -10, ["WW"], chim=[(0.7, 5, 11, True, 1, 24)], seed=512, haze=hz)
    house("G", 254, 184, 25, 19, 19, THATCH, COB, n, 10, ["W"], "W", [(0.5, 5, 9)], seed=513, haze=hz, frame=3)
    house("E", 290, 173, 36, 14, 14, SLATE, COB, n, 0, ["wWE"], chim=[(0.2, 4, 10)], hip=0.2, seed=514, haze=hz)
    house("G", 330, 171, 24, 15, 17, TILE, STONE, n, 13, ["W"], "O", [(0.7, 4, 11, True, 1, 22)], seed=515, haze=hz)
    house("E", 384, 172, 44, 16, 15, THATCH, COB, n, 9, ["WwS"], chim=[(0.3, 5, 9, False, 1, 20)], seed=516, haze=hz, frame=1)
    house("G", 438, 175, 27, 21, 16, SLATE, COB, n, -9, ["WW", "wE"], "", [(0.4, 5, 9)], seed=517, haze=hz, frame=4, jet=1)
    house("E", 474, 180, 34, 15, 18, TILE, COB, n, 10, ["WW"], chim=[(0.5, 4, 12, True, 1, 26)], seed=518, haze=hz, dorm=[(0.5, 8, "W")])
    house("G", 524, 190, 28, 17, 21, SLATE, STONE, n, 12, ["Ww"], "W", [(0.3, 5, 8)], seed=519, haze=hz)
    house("E", 566, 200, 42, 18, 15, THATCH, COB, n, -8, ["sWW"], chim=[(0.6, 5, 10)], seed=520, haze=hz, frame=1)
    house("G", 612, 208, 26, 18, 18, TILE, COB, n, 10, ["W"], "w", [(0.6, 4, 10, True, 1, 20)], seed=521, haze=hz, frame=7)
    crown(372, 164, 6, 6, hz, 21, 4)
    crown(557, 194, 7, 7, hz, 22, 4)


def draw_row4():
    hz = 0.23
    terrace(R4, 118, 640, 0.45, hz, 410, 14, 5)
    n = 0.54
    stairs(372, 210, 366, 176, 13, 9, 0.4, hz + 0.05, 45)
    lights.append(dict(x=368, y=198, r=30, p=0.4, own=None, rise=170))
    house("E", 134, 262, 44, 24, 21, THATCH, COB, n, -14, ["WS"], chim=[(0.75, 6, 12, False, 1, 26)], seed=411, haze=hz, frame=1, flank="w", ftone=-1.7)
    house("G", 176, 246, 34, 24, 26, TILE, COB, n, -12, ["WW"], "W", [(0.5, 5, 11, True)], seed=412, haze=hz, frame=7, ftone=-1.7)
    house("E", 212, 227, 38, 20, 18, SLATE, STONE, n, 0, ["wWD"], chim=[(0.16, 5, 13, False, 1, 24)], hip=0.18, seed=413, haze=hz)
    house("E", 254, 222, 50, 26, 21, TILE, COB, n, 10, ["WWw", "WEs"], chim=[(0.36, 6, 11), (0.88, 5, 15, True, 1, 30)], seed=414, haze=hz, jet=1, frame=1)
    house("G", 318, 214, 30, 19, 23, THATCH, STONE, n, 13, ["wW"], "O", [(0.6, 6, 10, False, 1, 22)], seed=415, haze=hz)
    house("G", 386, 216, 36, 23, 20, SLATE, COB, n, 14, ["SW"], "H", [(0.7, 5, 14)], seed=416, haze=hz, frame=4)
    house("E", 440, 218, 46, 20, 24, THATCH, COB, n, -10, ["WWE"], chim=[(0.45, 7, 11, False, 2, 26)], seed=417, haze=hz, dorm=[(0.68, 11, "W")])
    house("G", 492, 224, 30, 28, 18, TILE, COB, n, 11, ["WW", "wW"], "w", [(0.4, 5, 10, True)], seed=418, haze=hz, frame=5, jet=1)
    house("E", 536, 234, 40, 19, 17, SLATE, COB, n, 0, ["WLw"], chim=[(0.72, 6, 14, False, 1, 28)], hip=0.12, seed=419, haze=hz)
    house("G", 580, 243, 33, 23, 24, THATCH, COB, n, -12, ["Ww"], "S", [(0.5, 5, 9, True)], seed=420, haze=hz, frame=3)
    house("E", 612, 250, 50, 24, 20, TILE, STONE, n, -8, ["WWW"], chim=[(0.4, 6, 12, False, 1, 22)], seed=421, haze=hz)
    crown(432, 209, 6, 7, hz, 41, 5)
    crown(250, 219, 5, 5, hz, 42)


def draw_row3():
    hz = 0.14
    terrace(R3, 82, 640, 0.6, hz, 310, 18, 6)
    n = 0.7
    stairs(306, 262, 300, 216, 17, 12, 0.55, hz + 0.04, 35)
    lights.append(dict(x=303, y=244, r=40, p=0.45, own=None, rise=212))
    house("G", 96, 316, 40, 28, 30, SLATE, COB, n, -16, ["Ww"], "W", [(0.6, 6, 13, False, 1, 30)], seed=311, haze=hz, frame=6, flank="W")
    house("E", 142, 295, 54, 27, 24, THATCH, COB, n, -10, ["WWS"], chim=[(0.3, 7, 15, True, 2, 30)], seed=312, haze=hz, frame=1)
    house("G", 200, 280, 36, 34, 24, TILE, COB, n, 14, ["WW", "wD"], "o", [(0.4, 6, 12)], seed=313, haze=hz, frame=5, jet=1)
    house("E", 248, 270, 42, 22, 20, SLATE, STONE, n, 0, ["WAw"], chim=[(0.2, 7, 14, False, 1, 26)], hip=0.14, seed=314, haze=hz)
    house("E", 326, 266, 60, 30, 26, TILE, COB, n, 13, ["WwWW", "SWE."], chim=[(0.22, 6, 16, True, 1, 34), (0.8, 7, 12)], seed=315, haze=hz, frame=1, jet=1, dorm=[(0.5, 12, "W")])
    house("G", 402, 266, 40, 25, 31, THATCH, COB, n, 17, ["WW"], "W", [(0.7, 7, 13, False, 2, 28)], seed=316, haze=hz, frame=7, ftone=-0.7, flank="w")
    house("E", 466, 270, 44, 28, 19, SLATE, COB, n, 11, ["Wsw", "LW"], chim=[(0.55, 6, 17, True, 1, 24)], seed=317, haze=hz)
    house("G", 522, 280, 36, 26, 26, TILE, STONE, n, -14, ["WW"], "H", [(0.5, 6, 12)], seed=318, haze=hz)
    house("E", 562, 290, 56, 26, 27, THATCH, COB, n, 0, ["WWBw"], chim=[(0.3, 8, 13, False, 2, 32)], hip=0.2, seed=319, haze=hz, frame=1, dorm=[(0.6, 12, "w")])
    house("G", 622, 296, 40, 32, 26, SLATE, COB, n, -9, ["W", "W"], "", [(0.4, 6, 12, True)], seed=320, haze=hz, frame=5)
    crown(394, 258, 7, 8, hz, 31, 6)
    crown(462, 262, 5, 6, hz, 32)
    washing(236, 240, 262, 243, 33, 0.7, hz, 3)
    washing(289, 238, 327, 242, 36, 0.7, hz, 3)


def draw_row2():
    hz = 0.06
    terrace(R2, 60, 640, 0.8, hz, 210, 30, 8, 90)
    n = 0.86
    stairs(456, 330, 448, 270, 24, 16, 0.75, hz + 0.03, 25, glow=0.44)
    lights.append(dict(x=452, y=302, r=50, p=0.5, own=None, rise=262))
    house("E", 72, 380, 60, 36, 30, TILE, COB, n, -16, ["Ww", "SW"], chim=[(0.7, 8, 18, False, 2, 36)], seed=211, haze=hz, frame=1, flank="W")
    house("G", 130, 354, 50, 36, 36, THATCH, COB, n, -18, ["WW"], "S", [(0.5, 8, 15, True, 1, 32)], seed=212, haze=hz, frame=7, flank="w")
    house("E", 180, 340, 58, 30, 25, SLATE, STONE, n, 13, ["WWs"], chim=[(0.2, 7, 18, False, 1, 30), (0.82, 8, 13)], seed=213, haze=hz, dorm=[(0.5, 14, "W")])
    house("G", 254, 328, 44, 42, 30, TILE, COB, n, 18, ["WW", "Ew"], "W", [(0.55, 8, 15)], seed=214, haze=hz, frame=5, jet=1)
    house("E", 322, 312, 62, 30, 30, THATCH, COB, n, 0, ["WLWw"], chim=[(0.74, 9, 18, False, 2, 34)], hip=0.22, seed=215, haze=hz, frame=1, dorm=[(0.36, 14, "W")])
    house("G", 390, 328, 42, 34, 27, SLATE, COB, n, 14, ["WS"], "O", [(0.6, 7, 17, True, 1, 28)], seed=216, haze=hz, frame=6)
    house("E", 474, 334, 56, 38, 26, TILE, COB, n, 15, ["WwW", "WE."], chim=[(0.32, 8, 14), (0.86, 7, 20, True, 1, 36)], seed=217, haze=hz, frame=3, jet=1)
    house("G", 548, 346, 46, 34, 37, SLATE, STONE, n, 17, ["wW"], "W", [(0.4, 8, 14, False, 2, 30)], seed=218, haze=hz)
    house("E", 606, 356, 64, 34, 29, THATCH, COB, n, -14, ["WWw"], chim=[(0.6, 8, 14, True)], seed=219, haze=hz, frame=1)
    washing(236, 292, 258, 296, 22, 0.85, hz, 4)
    left_foot()
    washing(431, 292, 475, 303, 24, 0.9, hz, 4)


def weeds(ys, xs):
    """Grass between the ruts, where neither wheel nor hoof goes."""
    near = np.clip((ys - 385) / 110, 0, 1.3)
    k = (np.abs(xs - 301 - 5 * vn(ys, 0 * ys, 11, 1, 70)) < 7 * near) & (ys > 438) & (vn(xs, ys, 5, 5, 71) + 0.5 * vn(xs, ys, 2, 1.5, 73) > 0.62)
    lay(ys[k], xs[k], GRASS, 2.2 + 1.1 * vn(xs[k], ys[k], 2, 1.6, 72))


def left_foot():
    """Rock and an old terrace wall under the last house on the left, and what grows there."""
    new(0.05)
    for y in range(368, 420):
        edge = 57 - (y - 368) * 0.42 + 2.2 * vn(y, 0, 5, 1, 61) + (y % 5 == 0)
        xs = np.arange(int(edge), 84)
        xs = xs[(own[y, xs] == 0) | (mat[y, xs] == STONE) | (y > 380)]
        if len(xs):
            ys = np.full(len(xs), y)
            lay(ys, xs, STONE, 1 + 0 * xs)
    ys, xs = np.nonzero(own == state["own"])
    s, cu, cv = tex_stone(xs + 0.0, ys + 0.0, 62, 5, 9, 2.3, 0.2)
    s = s - 0.6 * (xs > 66) + 0.5 * (vn(xs, ys, 9, 7, 63) > 0.4)
    lay(ys, xs, STONE, s, cu, cv)
    # Ivy climbs the corner and breaks its line; bushes hold the slope.
    for x, y, rx, ry, k in ((57, 366, 4, 9, 64), (55, 350, 2.6, 6, 65), (60, 376, 7, 5, 66), (50, 384, 8, 7, 67), (43, 393, 8, 7, 68), (68, 383, 6, 5, 69)):
        crown(x, y, rx, ry, 0.05, k)


def paving(ys, xs, seed):
    """Worn setts seen low: 2 px courses by the inn, 6 px at the gate, each course bowed
    up in the middle, with the two ruts of every cart that ever came in."""
    r = np.random.default_rng(seed)
    near = np.clip((ys - 385) / 110, 0, 1.3)
    y = ys + (0.6 + 2.6 * near) * np.clip(((xs - 300) / 42) ** 2, 0, 1.6) + 0.5 * vn(xs, ys, 9, 6, seed + 1)
    y = y + 1.4 * vn(xs, ys, 46, 16, seed) * (1 - 0.6 * np.minimum(1, near))
    out, mid = np.zeros(len(ys)), xs.astype(float)
    line = 374.0
    while line < 530:
        deep = max(0.0, (line - 385) / 110)
        h = 1.9 + 4.0 * deep
        k = (y >= line) & (y < line + h)
        x = 140.0 - r.uniform(0, 12)
        while x < 530:
            w = r.uniform(5.5, 11.5) * (0.75 + 0.95 * deep)
            tone = 2.7 + 0.35 * min(1, deep) + r.choice([-0.7, 0, 0, 0, 0.35, 0.7]) * (1 - 0.5 * min(1, deep))
            gap = 1.25 - 0.35 * min(1, deep)
            low, side, bite = r.random() < 0.75, r.random() < 0.85, r.uniform(0.6, 1.8)
            q = k & (xs >= x) & (xs < x + w)
            if q.any():
                j, i = y[q] - line, xs[q] - x
                v = tone + 0.5 * vn(xs[q], ys[q], 4, 1.5, seed + 2) + 0.6 * (j < 1)
                v = np.where((j > h - 1) & low, tone - gap, v)
                v = np.where((i < 1) & side, tone - gap, v)
                if h > 4.2:  # nearer setts are round shouldered
                    a, b, d = i - 1, w - 1 - i, h - 1 - j
                    v = np.where((a + j < bite) | (b + j < bite) | (a + d < 1.2) | (b + d < 1.2), tone - gap, v)
                out[q], mid[q] = v, x + w / 2
            x += w
        line += h
    # The ruts draw together toward the square and are gone before the inn.
    half = 4.5 + 15 * near
    # They swing with the road at the foot, and their edges follow the setts.
    across = xs - 300 + 3 * vn(ys, 0 * ys, 23, 1, seed + 5) + 0.035 * np.maximum(0, ys - 476) ** 2
    off = np.abs(np.abs(across) - half) + 0.9 * vn(xs, ys, 5, 3, seed + 8) * (0.4 + near)
    wide = 0.7 + 2.0 * near
    rut = (off < wide) & (ys > 420 + 12 * vn(xs, ys, 7, 5, seed + 6))
    out = np.where(rut, 1.75 + 0.7 * vn(xs, ys, 3, 6, seed + 7) + 0.45 * (out - 2.7), out)
    out = out + 0.7 * ((off >= wide) & (off < wide + 1.4) & (np.abs(xs - 300) > half)) * (ys > 420)
    return np.clip(out, 0.6, 4.6), mid


def draw_square():
    """The paved square, its back wall, the oldest house and its lamp."""
    new(0.0)
    m = (YY >= 378) & (YY < 492) & (XX > 150) & (XX < 520)
    ys, xs = np.nonzero(m)
    s, cx = paving(ys, xs, 901)
    lay(ys, xs, PATH, s, cx, ys)
    weeds(ys, xs)
    # The wall under the street above, with steps down on the left.
    new(0.02)
    ys, xs, u, v = face((150, 352), (1, 0), (0, 1), (0, 370, 0, 28))
    s, cu, cv = tex_stone(u, v, 902, 5.5, 11, 2.4, 0.35)
    lay(ys, xs, STONE, s, xs + cu - u, ys + cv - v)
    bar(150, 351, 370, 1, STONE, 4)
    bar(150, 352, 370, 1, STONE, 3)
    stairs(258, 384, 240, 344, 28, 22, 0.95, 0.02, 903, glow=0.66)
    stairs(462, 386, 470, 340, 30, 24, 0.95, 0.02, 904, glow=0.62)
    lights.append(dict(x=470, y=352, r=40, p=0.4, own=None, rise=335))
    # The oldest house: low walls, a great soft roof, one end sunk a little.
    me = house("E", 296, 382, 126, 33, 42, THATCH, COB, 1.0, 20, [], chim=[(0.72, 13, 20, False, 2, 46)], hip=0.0, sag=3.4, seed=905, frame=0, flank="W", tone=0.15, ftone=-0.6)
    state["own"] = me
    stone = face((296, 368), (1, 0), (0, 1), (0, 126, 0, 14), lambda u, v: v > 1.5 + 1.8 * vn(u, 0 * u, 9, 1, 8))
    ys, xs, u, v = stone
    s, cu, cv = tex_stone(u, v, 906, 4.6, 9, 2.8, 0.4)
    lay(ys, xs, STONE, s, xs + cu - u, ys + cv - v)
    for x in (296, 419):  # the corners of the frame, no porch
        stroke(x, 349, x, 381, 3, WOOD, 2)
    thatch = (own == me) & (mat == THATCH)
    for x0, x1, y0, y1, seed in ((322, 353, 310, 322, 908), (381, 415, 325, 339, 909)):  # mended with slate
        rows = (YY - y0) // 4
        ragged = (XX >= x0 + 5 * hash2(rows, seed, 3)) & (XX < x1 - 6 * hash2(rows, seed, 4))
        ys, xs = np.nonzero(thatch & (YY >= y0) & (YY < y1) & ragged)
        lay(ys, xs, SLATE, tex_courses(xs + 0.0, ys - y0 + 0.0, seed, SLATE, 4, 6, 2.5))
    stroke(296, 349, 421, 349, 2, WOOD, 2)
    window(306, 355, 13, 10, True, 1.0, 0, box=True)
    window(381, 356, 11, 10, True, 1.0, 2, weak=0.4)
    window(403, 357, 9, 9, True, 1.0, 0, weak=0.8)
    doorway(346, 381, 16, 25, 907, 1.0, False, stoop=False, round_top=True)
    # The doorsill: one broad worn stone.
    for x in range(322, 372):
        dip = round(1.3 * math.exp(-(((x - 354) / 9) ** 2)))
        end = x in (322, 371)
        for y in range(381 + end + dip, 385):
            put(x, y, STONE, 4 if y == 381 + dip else 3)
        put(x, 385, STONE, 2)
        put(x, 386, STONE, 1)
    # Bench, water butt.
    bar(379, 376, 26, 1, WOOD, 4)
    bar(379, 377, 26, 1, WOOD, 2)
    for x in (381, 401):
        bar(x, 378, 2, 6, WOOD, 2)
    barrel(412, 386, 9, 13)
    road_lamp()


def barrel(x, y, w, h):
    for j in range(h):
        b = 1 if 2 < j < h - 3 else 0
        for i in range(-b, w + b):
            v = 3 if i < w * 0.3 else 2 if i < w * 0.7 else 1
            if j in (2, h - 3):
                put(x + i, y - h + j, IRON, v)
            else:
                put(x + i, y - h + j, WOOD, v - (i % 3 == 2) + (j == 0))


#: The road lamp of the doorstep at a third of its size: r ring, i iron by step, f flame glass.
LAMP_ART = """
....211....
...3...1...
...3...1...
....321....
...43321...
....210....
...43210...
..4332110..
.433322110.
43333221100
.2abcccba0.
.2bcdddcb0.
.2bdeeedb0.
.00000000..
.2bdeeecb0.
.2bceeecb0.
.2abcdcba0.
.433332210.
.332222110.
..1.....0..
"""


def road_lamp():
    state["own"] = new()
    rows = LAMP_ART.split()
    x0, y0 = LAMP[0] - 5, FLOOR - len(rows)
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c.isdigit():
                put(x0 + i, y0 + j, IRON, int(c), 1.0)
            elif c != ".":
                put(x0 + i, y0 + j, GLASS, " abcde".index(c))


# ---------------------------------------------------------------- the front row, wall and gate

WALL = np.round(488 - 15 * (np.maximum(0, np.arange(W) - 300) / 340) ** 2 - 46 * (np.maximum(0, 300 - np.arange(W)) / 250) ** 2.4).astype(int)
WALL_HIGH = 38


def draw_front_row():
    n = 1.0
    house("E", 78, 436, 66, 44, 36, SLATE, COB, n, -14, ["CW", "Sw"], chim=[(0.4, 9, 20, False, 2, 40)], seed=111, frame=1, flank="w", jet=1)
    house("G", 146, 446, 56, 46, 41, TILE, COB, n, 17, ["WK", "wE"], "S", [(0.65, 9, 17, True, 1, 36)], seed=112, frame=7, jet=1)
    house("G", 494, 446, 54, 44, 44, THATCH, COB, n, -20, ["SK", "Ew"], "W", [(0.6, 10, 18, False, 2, 38)], seed=113, frame=5, jet=1, flank="W")
    house("E", 550, 448, 102, 46, 36, TILE, STONE, n, 0, ["CWsK", "wLEW"], chim=[(0.2, 9, 19, False, 1, 34), (0.62, 10, 23, True, 2, 40)], seed=114, dorm=[(0.42, 17, "W"), (0.82, 15, "w")], sag=2)
    # A lean-to against the thatched house and wood stacked under it.
    new(0.0)
    f = face((456, 418), (1, 0), (-0.12, 1), (0, 36, 0, 13), None)
    roof_paint(f, SLATE, 13, 1.0, 115, 0)
    ys, xs, u, v = f
    low = v > 11.8
    lvl[ys[low], xs[low]] = 1
    bar(457, 431, 33, 17, VOID, 1, 0.2)
    r = np.random.default_rng(3)
    for j in range(4):
        for k in range(7):
            x, y = 460 + k * 4 + (j % 2) * 2, 443 - j * 4
            if r.random() < 0.12:
                continue
            bar(x, y, 3, 3, WOOD, 3)
            put(x + 2, y + 2, WOOD, 1)
            put(x, y, WOOD, 4)
            put(x + 1, y + 1, WOOD, 4 if r.random() < 0.5 else 2)
    stroke(456, 431, 456, 447, 2, WOOD, 3)


def draw_square_things():
    """A well, a handcart and a small tree, each with its shadow away from the lamp."""
    new(0.0)
    cx, cy = 418, 424
    for y in range(cy - 12, cy + 5):
        for x in range(cx - 12, cx + 13):
            u = (x - cx) / 12
            rim = -4 * math.sqrt(max(0, 1 - u * u))
            if y >= cy - 8 + rim * 0.7 and y <= cy - rim:
                k = int((math.asin(max(-1, min(1, u))) + 1.6) * 5 + ((y - cy) // 4 % 2) * 0.5)
                inner = ((x - cx) / 9.5) ** 2 + ((y - cy + 8) / 2.6) ** 2 < 1
                rim_top = ((x - cx) / 12.5) ** 2 + ((y - cy + 8) / 4.2) ** 2 < 1
                joint = (y - cy + rim) % 4 < 1 or (x + ((y - cy) // 4 % 2) * 3) % 6 == 0
                v = 4 if rim_top else 0 if joint else 2 - (u > 0.55) + (hash2(k, (y - cy) // 4, 2) > 0.7)
                put(x, y, VOID if inner else STONE, 0 if inner else v, 0 if rim_top else 0.4)
    for x in (cx - 10, cx + 9):
        stroke(x, cy - 28, x, cy - 8, 2, WOOD, 2)
    stroke(cx - 9, cy - 19, cx + 9, cy - 19, 2, WOOD, 3)
    for j in range(8):
        put(cx + 1, cy - 17 + j, WOOD, 4)
    for q, tone in ((-1, 0.4), (1, -0.4)):
        f = face((cx, cy - 39), (1, 0), (q * 0.0 + 0.0001, 1), (-15, 15, 0, 12), lambda u, v, q=q: (u * q >= 0) & (np.abs(u) <= 1 + v * 1.25))
        roof_paint(f, TILE, 12, 1.0, 921 + q, tone)
    # The handcart, resting on its shafts.
    new(0.0)
    x, y = 274, 402
    bar(x, y - 9, 24, 6, WOOD, 2)
    bar(x, y - 9, 24, 1, WOOD, 4)
    bar(x, y - 6, 24, 1, WOOD, 1)
    for i in (5, 11, 17):
        bar(x + i, y - 8, 1, 5, WOOD, 0)
    stroke(x - 13, y + 3, x, y - 5, 2, WOOD, 3)
    for yy in range(-7, 8):
        for xx in range(-7, 8):
            e = math.hypot(xx, yy)
            if 5.2 < e <= 7.2:
                put(x + 14 + xx, y - 1 + yy, WOOD, 4 if xx + yy < -4 else 2 if e > 6.2 else 1)
            elif e < 1.6:
                put(x + 14 + xx, y - 1 + yy, WOOD, 1)
            elif e <= 5.2 and (abs(xx) < 0.6 or abs(yy) < 0.6 or abs(abs(xx) - abs(yy)) < 0.6):
                put(x + 14 + xx, y - 1 + yy, WOOD, 3)
    # Flour sacks, tied at the neck, one slumped on its side.
    for sx, sy, rx, ry, neck in ((x + 12.5, y - 15, 5, 5.6, 1), (x + 4.5, y - 13, 4.6, 4.4, 1), (x + 20, y - 12.6, 4.4, 4.0, 1)):
        for yy in range(int(sy - ry) - 4, y - 9):
            for xx in range(int(sx - rx) - 2, int(sx + rx) + 3):
                u, v = (xx - sx) / rx, (yy - sy) / ry
                flat = v * (0.8 if v > 0 else 1)
                e = abs(u) ** 2.4 + abs(flat) ** 2.4
                if 1 <= e < 1.75 and own[yy, xx] == state["own"] and mat[yy, xx] == CLOTH:
                    put(xx, yy, CLOTH, 0)
                if e < 1:
                    s = 3.3 - 1.5 * u - 0.7 * v - (e > 0.72 and (u > 0.2 or v > 0.4)) * 1.4
                    s -= 1.2 * (abs(u - 0.25 * v) < 0.16 and v < 0)
                    put(xx, yy, CLOTH, max(0, min(3, s - 0.4)))
        top = int(sy - ry)
        bar(round(sx) - 1, top - 1, 2, 1, WOOD, 1)
        bar(round(sx) - 1, top - 3, 3, 2, CLOTH, 2)
        put(round(sx) + 1, top - 2, CLOTH, 1)


def round_tower(cx, base, half, high, roof_high, seed, tone=0.0, lit=True, bell=1.18):
    """A squat round gate tower with a tiled cap."""
    new(0.0)
    f = face((cx, base - high), (1, 0), (0, 1), (-half, half, 0, high + 5), lambda u, v: v < high + 4 * np.sqrt(np.maximum(0, 1 - (u / half) ** 2)))
    ys, xs, u, v = f
    around = np.arcsin(np.clip(u / half, -0.999, 0.999)) * half
    bow = 4 * np.sqrt(np.maximum(0, 1 - (u / half) ** 2))
    s, cu, cv = tex_stone(around, v - bow, seed, 6.4, 12, 2.7 + tone, 0.25)
    s = s - (u > half * 0.45) * 0.8 - (u > half * 0.8) * 0.7 + (u < -half * 0.55) * 0.3
    lay(ys, xs, STONE, s, xs, ys + cv - v + bow)
    under = v < 5 + bow
    lvl[ys[under], xs[under]] = np.maximum(0, lvl[ys[under], xs[under]] - 1)
    out = half + 5

    def on(u, v):
        wide = 2 + (out - 2) * np.clip(v / roof_high, 0, 1) ** bell
        return (np.abs(u) <= wide) & (v < roof_high + 5 * np.sqrt(np.maximum(0, 1 - (u / out) ** 2)))

    f = face((cx, base - high - roof_high + 3), (1, 0), (0, 1), (-out - 1, out + 1, 0, roof_high + 6), on)
    ys, xs, u, v = f
    wide = 2 + (out - 2) * np.clip(v / roof_high, 0, 1) ** bell
    q = np.clip(u / wide, -0.999, 0.999)
    bow = 5 * np.sqrt(1 - q * q) * np.clip(v / roof_high, 0, 1)
    s = tex_courses(np.arcsin(q) * wide, v - bow, seed + 1, TILE, 4, 5, 2.6 + tone)
    s = s - (q > 0.3) * 0.7 - (q > 0.75) * 0.6 + (q < -0.45) * 0.4
    lay(ys, xs, TILE, s)
    lip = v - bow > roof_high - 1.3
    lvl[ys[lip], xs[lip]] = 1
    top = base - high - roof_high + 3
    bar(cx - 1, top - 4, 3, 5, IRON, 3)
    put(cx + 1, top - 3, IRON, 1)
    if lit:
        if bell < 1:
            window(cx - 6, base - high + 13, 8, 8, True, 1.0, 2, style=1, curtain=1)
        else:
            window(cx - 3, base - high + 12, 5, 9, True, 1.0)


def draw_wall():
    new(0.0)
    m = (XX >= 50) & ((XX < GATE[0] - 10) | (XX > GATE[1] + 10)) & (YY >= WALL[None, :] - WALL_HIGH) & (YY < WALL[None, :] + 4)
    ys, xs = np.nonzero(m)
    v = (ys - WALL[xs] + WALL_HIGH).astype(float)
    s, cu, cv = tex_stone(xs + 0.0, v, 131, 7.0, 14, 2.7, 0.25)
    patch = ((xs > 398) & (xs < 440 + 3 * vn(ys, ys, 5, 5, 3)) & (v > 5)) | ((xs > 120) & (xs < 143) & (v > 14))
    s2, cu2, cv2 = tex_stone(xs + 0.0, v, 132, 4.6, 8, 2.9, 0.6)  # mended with smaller stone
    s, cu, cv = np.where(patch, s2, s), np.where(patch, cu2, cu), np.where(patch, cv2, cv)
    lay(ys, xs, STONE, s, cu, ys + cv - v)
    # Coping: long flat stones, a little proud.
    r = np.random.default_rng(133)
    x = 48
    while x < W:
        w = int(r.integers(10, 24))
        up = int(r.integers(0, 2))
        for i in range(w):
            if x + i < W and (x + i < GATE[0] - 10 or x + i > GATE[1] + 10):
                y = WALL[x + i] - WALL_HIGH - 2 - up
                put(x + i, y, STONE, 4 if i < w - 1 else 1)
                bar(x + i, y + 1, 1, 3 + up, STONE, 3 if i < w - 1 else 0)
                bar(x + i, y + 4 + up, 1, 1, STONE, 0)
        x += w
    # Ivy over it in two places.
    for cx, cy, rx, ry, s in ((588, 446, 30, 14, 140), (612, 460, 17, 18, 141), (104, 432, 17, 9, 142), (95, 444, 9, 13, 143)):
        crown(cx, cy, rx, ry, 0.0, s)
    round_tower(56, 446, 17, 40, 24, 150, 0.0, True)


SPRING, CROWN = 463, 427  # the arch of the gate: where it leaves the jambs, and its top


def in_arch(x, y, grow=0.0):
    """Inside the opening of the gate, or of the same arch grown by some pixels."""
    half, mid = (GATE[1] - GATE[0]) / 2 + grow, (GATE[0] + GATE[1]) / 2
    dx, dy = x + 0.5 - mid, np.minimum(0, y + 0.5 - SPRING)
    return (np.abs(dx) < half) & ((dx / half) ** 2 + (dy / (SPRING - CROWN + grow)) ** 2 < 1)


def merlons(x0, x1, y, seed, tone=0.0):
    """Battlements that stand on row y."""
    x, r = x0, np.random.default_rng(seed)
    while x < x1 - 3:
        w, split = min(8, x1 - x), r.random() < 0.5
        for i in range(w):
            for j in range(8):
                v = 4 if j == 0 else 1 if j == 4 else 3 - (i > w - 3) - split * (j > 4)
                put(x + i, y - 8 + j, STONE, max(0, v + (tone if j else 0)))
        x += 13


def square_tower(x0, x1, base, top, seed):
    """A square tower of the great gate: worn blocks, a string course, battlements."""
    new(0.0)
    f = face((x0, top), (1, 0), (0, 1), (0, x1 - x0, 0, base - top))
    ys, xs, u, v = f
    s, cu, cv = tex_stone(u, v, seed, 6.0, 11, 2.75, 0.25)
    s = s - (xs >= x1 - 5) * 0.9 + (xs < x0 + 2) * 0.5 - 0.7 * np.clip((v - (base - top) + 9) / 9, 0, 1)
    lay(ys, xs, STONE, s, xs + cu - u, ys + cv - v)
    bar(x0 - 2, top, x1 - x0 + 4, 1, STONE, 4)
    bar(x0 - 2, top + 1, x1 - x0 + 4, 2, STONE, 2)
    bar(x0 - 1, top + 3, x1 - x0 + 2, 1, STONE, 0)
    bar(x0 - 1, base - 6, x1 - x0 + 2, 1, STONE, 4)
    bar(x0 - 1, base - 5, x1 - x0 + 2, 5, STONE, 2)
    for x in range(x0 + 4, x1, 9):
        bar(x, base - 5, 1, 5, STONE, 1)
    merlons(x0 - 2, x1 + 2, top, seed + 1)


def slit_window(x, y):
    """A narrow window in the thickness of a tower wall, somebody at home behind it."""
    bar(x - 1, y - 1, 5, 12, STONE, 4)
    bar(x + 3, y, 1, 11, STONE, 1)
    for j in range(10):
        bar(x, y + j, 3, 1, WOOD if j == 4 else GLASS, 1 if j == 4 else 5 if 4 < j < 8 else 3)
    lights.append(dict(x=x + 1, y=y + 5, r=15, p=0.36, own=state["own"]))
    windows.append([x, y, 3, 10, state["own"]])


def draw_gate():
    """The great gate from outside, the arch, towers and leaves of paint_gates.py at a third of their size."""
    a, b = GATE
    mid = (a + b) // 2
    # The street seen through it: it climbs away, narrower and darker, between two rows of house walls.
    inside = in_arch(XX, YY) & (YY < 489)
    mat[inside & (mat != PATH)] = PATH
    half = np.interp(YY, [436, 450, 470, 489], [6, 10, 19, 34])
    lvl[inside] = np.clip(lvl[inside] - (YY[inside] < 466) - (YY[inside] < 446), 0, 5)
    new(0.0)
    OWN["lane"] = state["own"]
    for side in (-1, 1):
        ys, xs = np.nonzero(inside & (side * (XX + 0.5 - mid) > half))
        far = side * (xs + 0.5 - mid)  # house by house, their corners upright
        house = (far > 10).astype(int) + (far > 17)
        v = 2 + (house + (side < 0)) % 2 - (far % 7 < 1) + (vn(xs, ys, 3, 2, 171) > 0.5) - 1.6 * np.clip((472 - ys) / 36, 0, 1)
        lay(ys, xs, COB, v)
    ys, xs = np.nonzero(inside & (YY < 437))
    lay(ys, xs, STONE, 1.0 + (vn(xs, ys, 3, 2, 172) > 0.3))
    # The leaves, swung in: hinged behind the jambs, their free edges farther off and up to the crown.
    new(0.0)
    for d, x0 in ((1, a + 6), (-1, b - 7)):
        for i in range(12):
            t = i / 11
            x = x0 + d * i
            low = round(488 - 6 * t)
            top = round(SPRING - 4 - 24 * math.sqrt(1 - (1 - t) ** 2))
            for y in range(top, low):
                if not in_arch(x, y):
                    continue
                v = 0 if i % 4 == 3 else 2 + (hash2(i // 4, d, 5) > 0.5) - (vn(i, y, 1.2, 8, 6 + d) < -0.4)
                v = 4 if i == 11 or y == top else v
                put(x, y, IRON if y in (457 + i // 3, 477 - i // 4) else WOOD, 3 if y in (457 + i // 3, 477 - i // 4) else v)
    # The inner side of the arch: its thickness, in the light of the square.
    new(0.0)
    OWN["reveal"] = state["own"]
    ys, xs = np.nonzero(in_arch(XX, YY) & (YY < 489) & ~(in_arch(XX, YY - 2, -6) & (YY >= CROWN)))
    turn = np.where(ys < SPRING, np.arctan2(ys - SPRING, xs - mid) * 34, ys + 0.0)
    lay(ys, xs, STONE, np.where(np.floor(turn) % 7 == 0, 1, 2.6 + (hash2(np.floor(turn) // 7, xs > mid, 9) > 0.5)))
    # The wall over it, the ring of cut stones, battlements.
    new(0.0)
    top = 416
    ys, xs = np.nonzero((XX >= a - 6) & (XX < b + 6) & (YY >= top) & (YY < 488) & ~in_arch(XX, YY))
    s, cu, cv = tex_stone(xs + 0.0, ys - top + 0.0, 161, 5.4, 10, 2.6, 0.25)
    lay(ys, xs, STONE, s, cu, top + cv)
    ys, xs = np.nonzero(in_arch(XX, YY, 6) & ~in_arch(XX, YY) & (YY < 488))
    turn = np.where(ys < SPRING, np.degrees(np.arctan2(ys + 0.5 - SPRING, xs + 0.5 - mid)) / 12, (ys - SPRING) / 6 + 40)
    k = np.floor(turn)
    lay(ys, xs, STONE, np.where(turn - k < 0.16, 1, 3.2 + 0.9 * (hash2(k, xs > mid, 12) > 0.5)))
    bar(a - 6, top, b - a + 12, 1, STONE, 4)
    bar(a - 6, top + 1, b - a + 12, 1, STONE, 2)
    bar(a - 6, top + 2, b - a + 12, 1, STONE, 0)
    merlons(a - 1, b + 2, top, 162)
    square_tower(a - 48, a - 5, 489, 406, 163)
    slit_window(a - 30, 430)
    square_tower(b + 5, b + 48, 490, 404, 165)
    slit_window(b + 29, 446)
    # The lantern of the watch, on the left of the arch.
    x, y = a - 11, 452
    bar(x - 1, y - 3, 5, 1, IRON, 3)
    bar(x, y - 2, 3, 1, IRON, 2)
    bar(x, y - 1, 3, 4, GLASS, 5)
    put(x + 1, y + 1, GLASS, 4)
    bar(x - 1, y + 3, 5, 1, IRON, 1)
    new(0.0)
    for who in (state["own"] - 1, state["own"] - 2, state["own"] - 3):
        lights.append(dict(x=x + 1, y=y + 1, r=30, p=0.62, own=who))
    # The thickness of the wall keeps the light off the first setts under it.
    for x in range(a + 6, b - 6):
        for y in range(430, 440 + int(round(1.4 * vn(x, 0, 5, 1, 14)))):
            if own[y, x] == OWN["paving"]:
                shade[y, x] = 0.14


#: The people who just came in. h hat, k hair, s skin, c coat (C lit side, d dark side), t second cloth (T lit),
#: l legs, b boots, w pale cloth, i iron, G flame.
FOLK = {
    "carrier": """
...kkk...
..kkkkk..
..kkkkk..
..skkks..
...sss...
..CCccd..
.CCttccd.
.CttTtcd.
.CttTtcdd
.CttTtc.d
.CtttttCd
.s.cccd.s
...cccd..
..Ccccdd.
..Ccccdd.
...ll.l..
...ll.ll.
..ll..ll.
..ll...l.
..bb...bb
""",
    "elf": """
....kk...
...kkkk..
...kkkk..
...kkkks.
...kkkk..
...Ckkd..
..CCkkcd.
..CckccdC
..Cccccdc
..Cccccds
..Cttttdi
...CcccdGG
...CcccdGG
...Cccd.i.
..CCcccd.
..CCcccd.
..Ccccdd.
..Ccccdd.
..Ccccdd.
.CCccccdd
.CCccccdd
.CcccccdC
...bb.b..
""",
    "hat": """
...hhh...
..hhhhh..
.hhhhhhh.
hhhhhhhhh
..skkks..
..CCccd..
.CCcccdd.
.CcTTTcd.
.CwTTTwd.
.s.ccc.s.
..tttttt.
..tttttt.
..ss.ss..
..ss..s..
""",
    "dwarf": """
....hhhh...
...hhhhhh..
...skkkks..
...kkkkk...
..CCkkkcd..
.CCcckccdd.
.CCcccccdd.
.CcccccccdC
.Cttttttd.s
.s.ccccd..i
...ccccdd.GG
...lll.ll.GG
...lll.ll.i.
..bbb..bbb.
""",
    "woman": """
...kkk...
..kkkkk..
..kkkks..
..skkks..
...ss....
..CCccd..
.CCcccdd.
.Cccccwww
.CcccwwTww
.sCcc.ww.
..ttttt..
..Tttttt.
..Tttttt.
.TTttttt.
.TTtttttt
.TTtttttt
.TTtttttt
.TttttttT
...bb.bb.
""",
    "child": """
..kkk..
.kkkkk.
.kkkks.
..sss..
.CCccd.
.CcccdC
.Ccccd.s
.s.ccd..
..lll..
..l.ll.
..l..l.
..b..b.
""",
    "coat": """
..hhhh...
.hhhhhhh.
..skkks..
..kkkks..
...sss...
..CCccdd.
.CCccccd.
.Ccccccdd
.Cccccc.d
.Ccctcc.d
.Cccccc.s
.sCcccd..
..Ccccd..
..Ccccdd.
..Cccccd.
..Ccccdd.
..Cll.ld.
...ll.ll.
...ll.ll.
...bb.bb.
""",
}


def person(kind, x, y, coat, second, hat=(WOOD, 2), flip=False, skin=3):
    """One of FOLK with the middle of the feet at (x, y), and a soft shadow away from the lamp."""
    new(0.0)
    OWN.setdefault("people", []).append(state["own"])
    rows = FOLK[kind].split()
    if flip:
        rows = [q.ljust(12, ".")[::-1] for q in rows]
    wide = max(len(q) for q in rows)
    foot = [i for i, c in enumerate(rows[-1]) if c != "."]
    x0, y0 = x - (foot[0] + foot[-1]) // 2, y - len(rows) + 1
    for i in range(-5, 6):  # on the ground
        for j in (0, 1):
            xx, yy = x + i + 1, y + j
            if abs(i) + 2 * j < 6 and mat[yy, xx] == PATH:
                lvl[yy, xx] = max(0, lvl[yy, xx] - 2)
                shade[yy, xx] = 0.3
    keys = dict(h=hat, k=(WOOD, 1), s=(COB, skin), c=(coat[0], coat[1]), C=(coat[0], coat[1] + 1), d=(coat[0], max(0, coat[1] - 2)), t=(second[0], second[1]), T=(second[0], second[1] + 1), l=(IRON, 1), b=(WOOD, 0), w=(CLOTH, 4), i=(IRON, 2), G=(GLASS, 5))
    if hat[0] != WOOD:
        keys["h"] = hat
    lit = []
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                m, v = keys[c]
                if y < 415 and own[y0 + j, x0 + i] in OWN["wall"]:  # on the square, behind the battlements
                    continue
                put(x0 + i, y0 + j, m, v)
                if c == "G":
                    lit.append((x0 + i, y0 + j))
    if lit:
        gx, gy = np.mean(lit, 0)
        lights.append(dict(x=gx, y=gy, r=32, p=0.62, own=None, rise=gy - 14))
    return wide


def draw_people():
    """Those who came in last, on the square and in the gate, going up to the lamp."""
    OWN["wall"] = set(OWN["gate"])
    person("coat", 366, 397, (IRON, 3), (WOOD, 2), (WOOD, 1))
    person("woman", 378, 398, (TILE, 3), (CLOTH, 2), flip=True)
    person("elf", 312, 401, (GRASS, 3), (CLOTH, 3))
    person("hat", 324, 403, (TILE, 2), (GRASS, 2), (WOOD, 2))
    person("child", 388, 404, (CLOTH, 3), (WOOD, 2))
    person("carrier", 338, 406, (GRASS, 2), (WOOD, 3), skin=2)
    person("dwarf", 297, 450, (TILE, 2), (WOOD, 1), (WOOD, 3))
    person("carrier", 305, 462, (IRON, 3), (WOOD, 3))
    person("hat", 313, 474, (GRASS, 3), (IRON, 2), (WOOD, 4), flip=True)
    person("elf", 287, 488, (IRON, 3), (CLOTH, 3), flip=True)
    person("woman", 304, 497, (GRASS, 3), (WOOD, 2), skin=2)
    person("dwarf", 272, 507, (WOOD, 3), (IRON, 2), (IRON, 2), flip=True)
    person("coat", 247, 514, (WOOD, 2), (PATH, 3), (WOOD, 2))
    person("child", 261, 516, (TILE, 3), (WOOD, 2), flip=True)


ROAD = [(300, 474, 30), (299, 492, 36), (284, 508, 48), (232, 520, 60), (150, 531, 70), (52, 541, 84), (-40, 549, 95)]


def draw_front():
    """The bank before the wall and the road coming in from the lower left."""
    new(0.0)
    r = np.random.default_rng(180)
    line = np.maximum(WALL, 440)
    line = np.where(np.arange(W) < 50, 442 + (50 - np.arange(W)) * 0.35, line)
    ground = (YY >= line[None, :] - 1) & ~((XX > GATE[0]) & (XX < GATE[1]) & (YY < 492))
    ys, xs = np.nonzero(ground)
    v = 1.75 + 0.75 * vn(xs, ys, 52, 5, 181) + 0.45 * vn(xs, ys, 14, 2.6, 182)
    v = v + 0.9 * np.exp(-(ys - line[xs]) / 3) - np.clip((ys - 520) / 18, 0, 1)
    lay(ys, xs, GRASS, v)
    pts = np.array(ROAD, float)
    near = np.full((H, W), 9.0)
    for (ax, ay, aw), (bx, by, bw) in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, 50):
            x, y, w = ax + (bx - ax) * t, ay + (by - ay) * t, aw + (bw - aw) * t
            near = np.minimum(near, np.hypot(XX - x, (YY - y) * 3.0) / w)
    edge = 1 + 0.16 * noise2(H, W, 3, 11, 184)
    lane = (near < edge) & (YY >= 486)
    ys, xs = np.nonzero(lane)
    v = 2.6 + 0.7 * vn(xs, ys, 18, 2.4, 185) + 0.35 * vn(xs, ys, 6, 1.8, 186)
    n = near[ys, xs]
    v = np.where(np.abs(n - 0.5) < 0.1, v - 1.1, v)
    v = np.where(n > edge[ys, xs] - 0.12, v - 0.8, v)
    lay(ys, xs, PATH, np.clip(v, 1, 4))
    # Cobbles run out of the gate a little way, then thin into the earth.
    run = (ys < 503 + 6 * vn(xs, 0 * xs, 9, 1, 187)) & (n < 0.98)
    s, cx = paving(ys[run], xs[run], 901)
    lay(ys[run], xs[run], PATH, s, cx, ys[run])
    weeds(ys[run], xs[run])
    middle = (n < 0.2) & (ys > 512) & (vn(xs, ys, 7, 2.2, 189) > 0.0)
    lay(ys[middle], xs[middle], GRASS, 1.7 + 0.8 * vn(xs[middle], ys[middle], 6, 2, 190))
    spots = []
    for _ in range(900):
        x, y = int(r.integers(0, W)), int(r.integers(446, 534))
        if y < line[x] + 3 or near[y, x] < 1.1 or (GATE[0] < x < GATE[1] and y < 500):
            continue
        if near[y, x] > 1.5 and r.random() < 0.6:
            continue
        if any(abs(x - p) < 9 and abs(y - q) < 4 for p, q in spots):
            continue
        spots.append((x, y))
    # Along the foot of the wall it grows longer.
    x = 4
    while x < W:
        if not GATE[0] - 6 < x < GATE[1] + 8:
            spots.append((x, int(line[x]) + 4 + (5 if GATE[0] - 52 < x < GATE[1] + 52 else 0)))
        x += int(r.integers(4, 13))
    for x, y in sorted(spots, key=lambda s: s[1]):
        tuft(x, y, int(4 + max(0, y - 480) / 15 + r.integers(0, 3)), x * 7 + y, 3)
    for x, y, w, h in ROCKS:
        rock(x, y, w, h)
    fence()
    crown(476, 498, 15, 9, 0.0, 191)
    crown(494, 501, 10, 7, 0.0, 192)
    crown(22, 462, 13, 9, 0.0, 193)
    # The dark fringe at the very front.
    rise = 4 + 3 * noise1(W, 31, 191) + 2 * noise1(W, 7, 192) + 7 * np.clip((XX[0] - 520) / 120, 0, 1)
    x = -2
    while x < W + 4:
        root = int(H - rise[int(np.clip(x, 0, W - 1))]) + 3
        bar(x, root - 1, 12, H - root + 1, GRASS, 0)
        for k in range(int(r.integers(2, 5))):
            tall, lean = int(r.integers(4, 10)), r.uniform(-0.2, 0.7)
            for i in range(tall):
                t = i / tall
                put(round(x + k * 2 + lean * tall * t * t), root - i, GRASS, (0, 1, 2)[int(t * 2.99)] if k % 2 else int(t > 0.6))
        x += int(r.integers(5, 10))


def fence():
    """An old rail fence beside the way, one rail down."""
    posts = [(372, 519, 15), (407, 522, 17), (445, 524, 16), (486, 527, 18), (529, 529, 17), (574, 532, 19), (622, 534, 19)]
    for k, ((ax, ay, ah), (bx, by, bh)) in enumerate(zip(posts, posts[1:])):
        for q, t in enumerate((0.8, 0.4)):
            if k == 3 and q == 0:
                stroke(ax + 1, ay - ah * 0.8, bx - 6, by - 1, 3, WOOD, 3)
                continue
            stroke(ax - 2, ay - ah * t - k % 2, bx + 3, by - bh * t + (k + q) % 2, 3, WOOD, 3)
    for k, (x, y, h) in enumerate(posts):
        lean = (0, 1, 0, -1, 0, 2, 0)[k]
        for j in range(h):
            bar(x + round(lean * j / h), y - j, 1, 1, WOOD, 4)
            bar(x + 1 + round(lean * j / h), y - j, 1, 1, WOOD, 3 - (j % 7 == 2))
            bar(x + 2 + round(lean * j / h), y - j, 1, 1, WOOD, 0)
        bar(x + lean, y - h, 3, 1, WOOD, 5)
        tuft(x - 1, y + 1, 6, x, 3)
        tuft(x + 5, y + 2, 5, x + 9, 3)


ROCKS = [(352, 500, 11, 6), (366, 503, 7, 4), (212, 499, 9, 5), (412, 512, 8, 5), (560, 508, 12, 7), (574, 510, 6, 4), (90, 498, 8, 5)]


def rock(x, y, w, h):
    for j in range(h):
        for i in range(w):
            if i + j < 2 or w - 1 - i + j < 2:
                continue
            v = 4 if j <= (i < 2) else 1 if j == h - 1 else 3 if i < w * 0.55 else 2
            put(x + i, y - h + 1 + j, STONE, v)


# ---------------------------------------------------------------- light


def lamp_light():
    """The road lamp: along the paving, up the walls that face it, out through the gate."""
    lx, ly = LAMP
    bx, by = 0.4 * XX + 0.6 * cellx, 0.4 * YY + 0.6 * celly
    rough = noise2(H, W, 9, 13, 801)
    L = np.zeros((H, W))
    floor = np.hypot(bx - lx, (by - FLOOR) * 2.2) * (1 + 0.09 * rough)
    old = own == OWN["old"]
    square = np.isin(own, OWN["square"])
    flat = (own == OWN["paving"]) | (own == OWN["front"])
    L = np.where(flat, 1.3 * np.exp(-floor / 112), L)
    wall = np.hypot(bx - lx, (by - ly) * 1.1) * (1 + 0.07 * rough)
    fall = 1.2 * np.exp(-wall / 70)
    L = np.where(old & ~np.isin(mat, (THATCH, SLATE)) & (XX < 423), fall, L)
    # Its end wall looks away: only what the paving throws back, least at the top.
    back = 0.17 + 0.12 * np.clip((YY - 352) / 24, 0, 1) - 0.05 * (XX - 423) / 18
    L = np.where(old & (mat != THATCH) & (XX >= 423), back + 0.05 * noise2(H, W, 4, 6, 804), L)
    # Under the eave the thatch is lit from below, only its cut edge.
    lip = old & (mat == THATCH) & (YY > 345)
    L = np.where(lip, 0.75 * np.exp(-wall / 55), L)
    L = np.where(square, 0.8 * np.exp(-wall / 85), L)
    # Houses round the square: only walls, not roofs, and only the part above the wall.
    ring = np.isin(own, OWN["ring"]) & ~np.isin(mat, ROOFS)
    L = np.where(ring, 0.72 * np.exp(-wall / 125), L)
    # Towers and gate are seen from the dark side; their inner cheeks catch it.
    inner = np.isin(own, OWN["gate"])
    a, b = GATE
    L = np.where(own == OWN["reveal"], 0.42 + 0.16 * np.clip((YY - CROWN) / 60, 0, 1), L)
    depth = np.clip((YY - 432) / 52, 0, 1)
    L = np.where(own == OWN["lane"], 0.1 + 0.26 * depth, L)
    L = np.where((own == OWN["paving"]) & in_arch(XX, YY) & (YY > 420), 0.0, L)
    L = np.where(inner & (mat == WOOD), 0.34 + 0.2 * (lvl > 3), L)
    L = np.where(np.isin(own, OWN["people"]), np.clip(0.95 * np.exp(-floor / 150), 0.14, 0.8) + 0.12 * (lvl > 3), L)
    # Outside, a widening slip of light on the road; the towers shut off the rest.
    out = (own == OWN["front"]) | ((own > OWN["front"]) & (YY > 488) & ~np.isin(own, OWN["people"]))
    k = np.maximum(0.1, (YY - FLOOR) / (490 - FLOOR))
    wob = 5 * noise2(H, W, 2, 16, 803)
    soft = 12 + np.maximum(0, YY - 488) * 0.6
    left, right = lx + (a + 2 - lx) * k, lx + (b - 2 - lx) * k
    slip = np.clip((XX + wob - left) / soft, 0, 1) * np.clip((right - XX - wob) / soft, 0, 1)
    beam = 0.98 * np.exp(-np.maximum(0, YY - FLOOR) / 100) * (1 + 0.1 * rough)
    L = np.where(out, beam * slip, L)
    L = np.where((own == OWN["paving"]) & (YY > 400), np.maximum(L, beam * slip * np.clip((YY - 400) / 40, 0, 1)), L)
    street = (own == OWN["paving"]) & in_arch(XX, YY) & (YY > 420)
    L = np.where(street, L * (0.4 + 0.6 * depth), L)
    # Shadows on the paving, long and soft-ended, away from the flame.
    for sx, sy, w, high in SHADOWS:
        dx, dy = sx - lx, (sy - FLOOR) * 2.5
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n
        px, py = XX - sx, (YY - sy) * 2.5
        along, across = px * dx + py * dy, np.abs(-px * dy + py * dx)
        width = w * (1 + np.maximum(0, along) / n)
        cut = np.clip((width - across) / 2.5, 0, 1) * (along > 0) * np.clip(1.15 - along / high, 0, 1)
        L = np.where(flat, L * (1 - 0.52 * cut), L)
        L = np.where(flat & (cut > 0.4), np.maximum(L, 0.17), L)
        sink[flat & (cut > 0.4)] = 2
    # The lamp's own foot, and the step's front edge.
    L = np.where(old & (YY >= 385) & (YY < 387), L * 0.6, L)
    return L


SHADOWS = [(418, 425, 12, 85), (288, 407, 9, 60), (274, 403, 5, 40)]
OWN = {}
sink = np.zeros((H, W), int)


def all_light():
    L = lamp_light()
    rough = noise2(H, W, 6, 8, 811)
    steps = np.isin(own, flights)
    L = np.where(steps, tread, L)
    for q in lights:
        d = np.hypot(0.5 * XX + 0.5 * cellx - q["x"], (YY - q["y"]) * 1.05) / q["r"] * (1 + 0.12 * rough)
        add = q["p"] * np.clip(1 - d, 0, 1) ** 1.25
        if q["own"] is None:
            add = add * ~np.isin(mat, ROOFS) * ~steps * (YY > q["rise"])
        else:
            add = add * (own == q["own"]) * np.where(np.isin(mat, ROOFS), 0.45, 1)
        L = 1 - (1 - np.clip(L, 0, 1)) * (1 - add)
    return np.clip(L - shade * 0.6, 0, 1)


SPAN = [None, (0.62, 0.45), (0.72, 0.6), (0.92, 0.75), (1.14, 0.9), (1.32, 1.2)]


def colour_tables():
    """One colour for each material, step and half band of light."""
    out = {}
    for m in NIGHT:
        if m == GLASS:
            continue
        full = [[np.array(c, float) for c in NIGHT[m]]]
        for band in range(1, 6):
            span, start = SPAN[band]
            row = [np.array(GLOW[m][int(np.clip(round(v * span + start), 0, 8))], float) for v in range(6)]
            if band < 3:
                keep = (0.5, 0.2)[band - 1]
                row = [c * (1 - keep) + np.array(NIGHT[m][v], float) * keep for v, c in enumerate(row)]
            full.append(row)
        table = np.zeros((11, 6, 3))
        for k in range(11):
            a, b = full[k // 2], full[min(5, (k + 1) // 2)]
            for v in range(6):
                table[k, v] = (a[v] + b[v]) / 2
        out[m] = table
    return out


def render(lit):
    out = img.astype(float)
    if lit:
        L = all_light()
        band = L * 10 + 0.45 * noise2(H, W, 3, 6, 812)
        band = np.where(L < 0.05, 0, band)
        b = np.clip(np.round(band), 0, 10).astype(int)
        b = clean(b, mat > 0, 2)
    else:
        b = np.zeros((H, W), int)
    step = np.where(b > 0, np.maximum(0, lvl - sink), lvl) if lit else lvl
    for m, table in colour_tables().items():
        k = mat == m
        out[k] = table[b[k], step[k]]
    hues(out, lit)
    k = mat == GLASS
    out[k] = np.array(FIRE if lit else NIGHT[GLASS], float)[lvl[k]]
    # Far houses sink into the night air; their lights less than their walls.
    h = np.round(hazy * 12) / 12 * np.where(mat == GLASS, 0.45 if lit else 1, 1 - b * 0.05)
    h = np.where(mat > 0, h, 0)[:, :, None]
    out = out * (1 - h) + HAZE * h
    return np.round(out).astype(np.uint8)


def smoke(frame):
    """Thin threads from the chimneys, all leaning the same way: one of three frames that loop."""
    turn = frame * 2 * math.pi / 3
    out = np.zeros((H, W, 4), np.uint8)
    out[:, :, :3] = rgb("7c80a8")
    for x, y, tall, near, seed in smokes:
        for i in range(tall):
            t = i / tall
            cx = x + 9 * near * t * t + (0.8 + 3.4 * t) * near * math.sin(i / 5.0 + seed - turn)
            half = (0.5 + 1.7 * near * t) * (1 if t < 0.8 else (1 - t) * 5)
            if t > 0.55 and math.sin(i / 2.4 + seed * 1.7 - turn) < -1.1 + 0.8 * t:
                continue
            for xx in range(int(cx - half), int(cx + half) + 1):
                yy = int(y - i)
                if 0 <= yy < H and 0 <= xx < W:
                    k = (0.32 if t < 0.35 else 0.22 if t < 0.7 else 0.12) * (0.55 if mat[yy, xx] else 1)
                    out[yy, xx, 3] = max(out[yy, xx, 3], round(255 * k))
    return out


def shut_slivers():
    """A window mostly hidden by a nearer roof shows as a stray bright fleck: put it out."""
    for q in list(windows):
        x, y, w, h, who = q
        box = (slice(max(0, y - 6), y + h + 6), slice(max(0, x), x + w))
        seen = (own[box] == who) & (mat[box] == GLASS)
        rows = seen.any(1).sum()
        cols = seen.any(0).sum()
        if rows < h * 0.7 or cols < w * 0.7 or seen.sum() < (0.72 if h < 4 else 0.4) * w * h:
            k = np.zeros((H, W), bool)
            k[box] = seen
            mat[k], lvl[k] = PANE, 0
            windows.remove(q)


#: Old coats of limewash and roofs of many ages: each house leans to its own hue.
WASH = [(1, 1, 1), (1.07, 0.97, 0.9), (0.94, 1.02, 0.98), (1.1, 1.05, 0.93), (1.03, 0.92, 0.98), (0.88, 0.92, 0.99)]
AGED = [(1, 1, 1), (1.1, 1.02, 0.9), (0.92, 0.98, 1.02), (1.06, 0.94, 0.94), (0.9, 1.0, 0.96)]


def hues(out, lit):
    out[mat == PATH] *= (1.04, 0.99, 0.9) if lit else (1.1, 0.98, 0.84)  # earth and worn setts, warmer than the walls
    for m, tints in ((COB, WASH), (THATCH, AGED), (TILE, AGED), (SLATE, AGED)):
        k = mat == m
        pick = (hash2(own[k], m, 77) * (len(tints) - 0.01)).astype(int)
        out[k] = np.clip(out[k] * np.array(tints)[pick], 0, 255)


def paint():
    draw_sky()
    draw_land()
    draw_crest()
    draw_row5()
    draw_row4()
    draw_row3()
    first = state["own"]
    draw_row2()
    OWN["ring"] = list(range(first + 1, state["own"] + 1))
    draw_square()
    OWN["paving"] = OWN["ring"][-1] + 1
    OWN["old"] = int(own[360, 300])
    OWN["ring"] += [OWN["paving"] + k for k in range(1, 4)]
    first = state["own"]
    draw_front_row()
    OWN["ring"] += list(range(first + 1, state["own"] + 1))
    first = state["own"]
    draw_square_things()
    OWN["square"] = list(range(first + 1, state["own"] + 1))
    draw_wall()
    first = state["own"]
    draw_gate()
    OWN["gate"] = list(range(first + 1, state["own"] + 1))
    OWN["front"] = state["own"] + 1
    draw_front()
    draw_people()
    shut_slivers()


def main():
    files = [OUT / f for f in ("highsill.png", "highsill-dark.png", "highsill.json", "highsill-smoke.png")]
    if any(f.exists() for f in files) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    paint()
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(render(True)).save(files[0])
    Image.fromarray(render(False)).save(files[1])
    frames = [smoke(k) for k in range(3)]
    ys, xs = np.nonzero(sum(f[:, :, 3].astype(int) for f in frames))
    x0, y0, x1, y1 = (int(v) for v in (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    Image.fromarray(np.concatenate([f[y0:y1, x0:x1] for f in frames], 1)).save(files[3])
    data = {
        "size": [W, H],
        "gate": {"x": (GATE[0] + GATE[1]) // 2, "y": 488, "left": GATE[0], "right": GATE[1], "top": CROWN},
        "lamp": {"flame": list(LAMP), "foot": [LAMP[0], FLOOR]},
        "smoke": {"file": files[3].name, "x": x0, "y": y0, "cell": [x1 - x0, y1 - y0], "frames": 3},
        "views": {"bottom": [0, 180, 640, 360], "top": [0, 0, 640, 360]},
    }
    files[2].write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()

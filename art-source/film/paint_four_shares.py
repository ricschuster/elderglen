"""Paint shot `four-shares` of the story film (note 151): the hall's long table, full.

Writes art-source/film/pictures/four-shares.png (640x360), one overlay for each of the four peoples
(the same pixels, a step brighter and warmer), four-shares-candles.png with three
frames for each flame, and four-shares.json with their places. Refuses to overwrite
them unless given --force. `--draft PATH` paints the picture alone, to look at.

The method is the kitchen's: every pixel has a material, a tone on its ramp, a way it
faces and a place in the room, and the candles light people, wood and wall by one rule.
The tools here also paint `extra-plate`, the end of the same table.
"""

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
sys.path.insert(0, str(ROOT / "art-source" / "film"))
import paint_doorsill as door  # noqa: E402
from title_common import clean, rgb  # noqa: E402
from title_common import noise1 as raw_noise1  # noqa: E402
from title_common import noise2 as raw_noise2  # noqa: E402

noise1, noise2 = lru_cache(400)(raw_noise1), lru_cache(400)(raw_noise2)
OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
BACK = 236  # the row where the floor meets the back wall
TABLE = 72  # how high the table top stands over the floor

# ---------------------------------------------------------------- small image tools


def move(a, dy, dx):
    """Shift a picture, filling with nothing."""
    out = np.zeros_like(a)
    h, w = a.shape
    if abs(dy) < h and abs(dx) < w:
        old = a[max(0, -dy) : h - max(0, dy), max(0, -dx) : w - max(0, dx)]
        out[max(0, dy) : h + min(0, dy), max(0, dx) : w + min(0, dx)] = old
    return out


def blur(a, sigma):
    n = max(1, math.ceil(sigma * 2.5))
    k = np.exp(-((np.arange(-n, n + 1) / sigma) ** 2) / 2)
    k /= k.sum()
    for axis in (0, 1):
        pad = [(n, n) if i == axis else (0, 0) for i in range(2)]
        big = np.pad(a, pad, mode="edge")
        a = sum(k[i] * np.take(big, np.arange(i, i + a.shape[axis]), axis) for i in range(2 * n + 1))
    return a


def grow(m):
    return m | move(m, 1, 0) | move(m, -1, 0) | move(m, 0, 1) | move(m, 0, -1)


def rim_of(m):
    return m & grow(~m)


def depth_in(m, r):
    """How far each pixel lies inside the shape, up to r."""
    n = math.ceil(r) + 1
    flat = np.where(m, float(n), 0)
    for k in range(1, n + 1):
        for d in (-k, k):
            flat = np.where(m & move(~m, 0, d), np.minimum(flat, k), flat)
    best = flat**2
    for k in range(1, n + 1):
        for d in (-k, k):
            best = np.minimum(best, move(flat**2 - n * n, d, 0) + n * n + k * k)
    return np.sqrt(best)


# ---------------------------------------------------------------- colours

STEPS = 9
SHADE_INK, SUN_INK = np.array(rgb("17101f")), np.array(rgb("ffedb8"))


def cloth_ramp(colour):
    """Nine steps from a plum shadow through the cloth's own colour to a gold light."""
    c = np.array(rgb(colour), float)
    out = []
    for i in range(STEPS):
        if i < 6:
            t = (0.05, 0.19, 0.36, 0.56, 0.78, 1.0)[i]
            out.append(SHADE_INK * (1 - t) + c * t)
        else:
            t = (0.2, 0.4, 0.62)[i - 6]
            out.append(c * (1 - t) + SUN_INK * t)
    return np.array(out)


def fire_side(r):
    lum = r @ np.array([0.3, 0.59, 0.11])
    warm = np.stack([lum * 1.42 + 6, lum * 0.93, lum * 0.52 + 4], 1)
    return np.clip(r * 0.55 + warm * 0.45, 0, 255)


def shade_side(r, k=0.32):
    lum = r @ np.array([0.3, 0.59, 0.11])
    cool = np.stack([lum * 0.86, lum * 0.82, lum * 1.2 + 5], 1)
    return np.clip(r * (1 - k) + cool * k, 0, 255)


NAMES, RAMPS = {}, []


def material(name, r, k=0.32):
    r = np.array(r, float)
    cold = shade_side(r, k)
    NAMES[name] = len(RAMPS)
    RAMPS.append(np.array([cold, (cold + r) / 2, r, (fire_side(r) + r) / 2, fire_side(r)]))


for _name, _m in (("stone", door.STONE), ("cob", door.COB), ("wood", door.WOOD), ("thatch", door.THATCH), ("iron", door.IRON), ("void", door.VOID)):
    material(_name, door.GLOW[_m])
material("flag", [rgb(c) for c in "17111f 2b2230 453742 635049 846a55 a88a62 cba972 e8cc8c fdeab8".split()])
SKINS = {"fair": "e0a37c", "tan": "c58359", "brown": "94593c", "pale": "e6b795", "ruddy": "d68c68"}
CLOTHS = {
    "linen": "d8c6a2", "wine": "8d3d3f", "moss": "687044", "slate": "5c6b80", "ochre": "b98838", "umber": "77523a",
    "grey": "8b8279", "teal": "3f6a68", "rust": "aa5a34", "plum": "6d4660", "wool": "a99474", "leather": "7d4e2f",
    "blue": "4a5f8c", "straw": "c9a45c", "check": "a8794c", "hide": "9a7350", "black": "433a42", "pewter": "9aa3b0", "crust": "b9743a", "wax": "e9d9b0", "clay": "a8603f", "glaze": "d9c59a",
}
HAIRS = {"chestnut": "7a4426", "dark": "4a3030", "silver": "c9c2b8", "blond": "cba25a", "ginger": "c26a30", "crow": "3b3140"}
for _k, _v in {**SKINS, **CLOTHS, **HAIRS}.items():
    material(_k, cloth_ramp(_v), 0.14 if _k in SKINS else 0.28)

# A coat whose lit steps stay rust: paler ones look like skin.
material("coat", [*cloth_ramp("a04c26")[:6], rgb("a9562b"), rgb("b66532"), rgb("c1763e")], 0.28)

# ---------------------------------------------------------------- the picture's layers


class Scene:
    """What stands at each pixel: material, tone, facing, place in the room, whose it is."""

    def __init__(self):
        self.mat = np.zeros((H, W), int)
        self.tone = np.zeros((H, W))
        self.nrm = np.dstack([np.zeros((H, W)), np.zeros((H, W)), np.ones((H, W))])
        self.pos = np.dstack([XX, BACK - YY, np.zeros((H, W))]).astype(float)
        self.sunless = np.zeros((H, W))
        self.dull = np.zeros((H, W))
        self.own = np.zeros((H, W), int)
        self.fix = np.full((H, W, 3), -1.0)
        self.who = 0
        self.ground = BACK
        self.table = TABLE
        self.lift = 0  # how high the thing now painted stands over the floor

    # ---- basics

    def lay(self, m, name, tone, nrm, pos=None):
        self.mat[m] = NAMES[name]
        self.tone[m] = np.broadcast_to(tone, (H, W))[m]
        self.nrm[m] = nrm[m] if isinstance(nrm, np.ndarray) and nrm.ndim == 3 else nrm
        if pos is None:
            up = self.lift + self.ground - YY
            pos = np.dstack([XX, up, np.full((H, W), self.ground - BACK + self.lift)])
        self.pos[m] = pos[m]
        self.sunless[m] = 0
        self.dull[m] = 0
        self.own[m] = self.who
        self.fix[m] = -1

    def shadow(self, m, dx, dy, sink=1.0, soft=2, spread=0):
        """The shade a shape throws on whatever is already painted, soft at its rim."""
        s = np.zeros((H, W))
        n = max(abs(dx), abs(dy), 1)
        for k in range(n + 1):
            s = np.maximum(s, move(m.astype(float), round(dy * k / n), round(dx * k / n)))
        for _ in range(spread):
            s = grow(s > 0).astype(float)
        s = np.clip(blur(s, soft) * 1.5, 0, 1)
        s[m] = 0
        self.dull = np.maximum(self.dull, sink * s)
        self.sunless = np.maximum(self.sunless, s)

    def part(self, pts, name, tone=0.0, r=8, folds=(), rim=1.2, smooth=True, tex=0.0, seed=1, cast=None, flat=1.0, mask=None):
        """A rounded shape of one material; folds are ridges (+) and hollows (-) on it."""
        m = shape(pts, smooth) if mask is None else mask
        if not m.any():
            return m
        if cast:
            self.shadow(m, *cast)
        d = np.minimum(depth_in(m, r) - 0.4, r)
        h = flat * r * np.sqrt(np.clip(1 - (1 - d / r) ** 2, 0, 1))
        for f in folds:
            h = h + ridge(*f)
        if tex:
            h = h + tex * noise2(H, W, 4, 7, seed)
        self.relief(m, h, name, tone, rim)
        return m

    def limb(self, pts, name, tone=0.0, folds=(), rim=1.0, cast=None, only=None):
        """A round limb along points of (x, y, radius)."""
        best, pts = np.full((H, W), -9.0), lean(pts)
        for (ax, ay, ar), (bx, by, br) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((XX - ax) * dx + (YY - ay) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
            rad = ar + (br - ar) * t
            q = rad * rad - (XX - ax - dx * t) ** 2 - (YY - ay - dy * t) ** 2
            best = np.maximum(best, np.sign(q) * np.sqrt(np.abs(q)))
        m = best > 0
        if only is not None:
            m &= only
        if cast:
            self.shadow(m, *cast)
        h = np.maximum(best, 0)
        for f in folds:
            h = h + ridge(*f)
        self.relief(m, h, name, tone, rim)
        return m

    def relief(self, m, h, name, tone, rim):
        low = np.where(m, h, 0)
        w = blur(m.astype(float), 0.8) + 1e-6
        soft = np.where(m, blur(low, 0.8) / w, 0)
        gy, gx = np.gradient(soft)
        # At the rim use the slope inside the shape, not the drop to what is behind.
        edge = rim_of(m)
        sy, sx = np.gradient(blur(m.astype(float), 1.2))
        gx, gy = np.where(edge, sx * 4, gx), np.where(edge, sy * 4, gy)
        gx, gy = np.clip(gx, -2.2, 2.2), np.clip(gy, -2.2, 2.2)
        n = np.sqrt(gx * gx + gy * gy + 1)
        nx, up, out = -gx / n, gy / n, 1 / n
        c, s = 0.86, 0.5  # we look a little down into the room
        nrm = np.dstack([nx, up * c + out * s, out * c - up * s])
        t = np.where(edge & (sy * 0.8 + sx * 0.5 < 0), tone - rim, tone)
        self.lay(m, name, t, nrm)

    def stroke(self, pts, by, only=None):
        """A line one pixel wide that moves the tone under it."""
        for x, y in trace(pts):
            if 0 <= x < W and 0 <= y < H and (only is None or only[y, x]):
                self.tone[y, x] += by

    def ink(self, pts, name, tone):
        """A line one pixel wide in another material, facing as what it lies on."""
        for x, y in trace(pts):
            if 0 <= x < W and 0 <= y < H:
                self.mat[y, x], self.tone[y, x] = NAMES[name], tone

    def glow(self, m, colour):
        self.fix[m] = rgb(colour)
        self.own[m] = self.who


LEAN = [None]  # foot x, foot y, turn, shift right: how the person now painted leans


def lean(pts):
    if LEAN[0] is None:
        return pts
    cx, cy, turn, dx = LEAN[0]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return [(cx + dx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c, *r) for x, y, *r in pts]


def trace(pts):
    pts, seen = lean(pts), []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, round(max(abs(bx - ax), abs(by - ay))))
        for k in range(n + 1):
            p = (round(ax + (bx - ax) * k / n), round(ay + (by - ay) * k / n))
            if p not in seen:
                seen.append(p)
    return seen


def curve(pts, steps=8):
    """A closed smooth line through the points."""
    p = np.array(pts, float)
    out = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.arange(steps) / steps:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return out


def shape(pts, smooth=True):
    """Drawn four times larger and taken where at least half a pixel is covered."""
    pts = curve(lean(pts)) if smooth else lean(pts)
    im = Image.new("L", (W * 4, H * 4))
    ImageDraw.Draw(im).polygon([(x * 4 + 2, y * 4 + 2) for x, y in pts], fill=1)
    return np.array(im).reshape(H, 4, W, 4).sum((1, 3)) >= 8


def ridge(pts, wide, amp):
    """A fold along a line, dying away toward its far end."""
    pts = lean(pts)
    far, along = np.full((H, W), 1e9), np.zeros((H, W))
    n = len(pts) - 1
    for i, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
        dx, dy = bx - ax, by - ay
        t = np.clip(((XX - ax) * dx + (YY - ay) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
        d = (XX - ax - dx * t) ** 2 + (YY - ay - dy * t) ** 2
        near = d < far
        far, along = np.where(near, d, far), np.where(near, (i + t) / n, along)
    return amp * (1 - 0.7 * along) * np.exp(-far / (wide * wide))


# ---------------------------------------------------------------- the room


def borrow(s, mask, names, z=0.0, up=(0.0, 0.0, 1.0)):
    """Bring what the doorstep's brushes have painted into this room."""
    f = door.face
    n = np.dstack([f[:, :, 0] * 0.75, -f[:, :, 1] * 0.75, np.ones((H, W))]) + np.array(up) - (0, 0, 1)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    cx, cy = door.cell[:, :, 0] * 0.6 + XX * 0.4, door.cell[:, :, 1] * 0.6 + YY * 0.4
    pos = np.dstack([cx, BACK - cy + (z > 0) * 0, np.full((H, W), z)])
    for m, name in names.items():
        k = mask & (door.mat == m)
        s.lay(k, name, (door.lvl - 2.6) * 0.85, n, pos)
    door.mat[:] = 0


HOUSE = {door.STONE: "stone", door.COB: "cob", door.WOOD: "wood", door.IRON: "iron", door.VOID: "void"}


class Frame:
    """Places a head drawn in its own measure: crown at y 0, chin at y 1, facing left."""

    def __init__(self, x, y, size, turn=0, flip=False):
        self.x, self.y, self.size, self.flip = x, y, size, flip
        self.c, self.s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def __call__(self, pts):
        out = []
        for x, y in pts:
            x, y = (-x if self.flip else x) * self.size, (y - 0.5) * self.size
            out.append((self.x + x * self.c - y * self.s, self.y + x * self.s + y * self.c))
        return out


PROFILE = [(-0.05, 0), (-0.27, 0.07), (-0.37, 0.22), (-0.4, 0.38), (-0.36, 0.45), (-0.44, 0.53), (-0.54, 0.62)]
PROFILE += [(-0.42, 0.67), (-0.45, 0.73), (-0.4, 0.76), (-0.43, 0.81), (-0.37, 0.86), (-0.38, 0.95), (-0.25, 1.0)]
PROFILE += [(0.0, 0.9), (0.13, 0.74), (0.3, 0.62), (0.43, 0.42), (0.42, 0.2), (0.24, 0.03)]
FRONT = [(0, 0), (0.27, 0.05), (0.38, 0.25), (0.39, 0.5), (0.34, 0.74), (0.18, 0.95), (0, 1), (-0.18, 0.95)]
FRONT += [(-0.34, 0.74), (-0.39, 0.5), (-0.38, 0.25), (-0.27, 0.05)]


def hand(s, x, y, skin, way, size=1.0, spread=0.5, tone=0.3):
    """A loose hand: a palm and four fingers lying the way given, in degrees."""
    a = math.radians(way)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    s.limb([(x, y, 2.4 * size), (x + ux * 3 * size, y + uy * 3 * size, 2.7 * size)], skin, tone)
    for k in range(4):
        o = (k - 1.5) * 1.35 * size
        bx, by = x + ux * 4 * size + px * o, y + uy * 4 * size + py * o
        far = (4.0, 5.0, 4.6, 3.4)[k] * size
        tip = (bx + ux * far + px * o * spread * 0.5, by + uy * far + py * o * spread * 0.5)
        s.limb([(bx, by, 0.85 * size), (*tip, 0.75 * size)], skin, tone - 0.55 * (k % 2), rim=0.7)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def toward(pos, spot, reach, wrap, nrm):
    d = np.array(spot, float) - pos
    far = np.linalg.norm(d, axis=2) + 1e-6
    turn = np.clip(((nrm * d).sum(2) / far + wrap) / (1 + wrap), 0, 1)
    return turn / (1 + (far / reach) ** 2)


# ---------------------------------------------------------------- the hall

CRACKS = [
    [(284, 48), (280, 58), (286, 66), (282, 78), (288, 88)],
    [(282, 78), (274, 84), (272, 92)],
    [(516, 60), (520, 72), (514, 83), (518, 96)],
    [(196, 40), (192, 52), (198, 60)],
]
EVERY = np.ones((H, W), bool)


def timber(s, pts, seed, z, tone=2, along="y", up=(0.0, 0.0, 1.0), cast=None):
    """One hewn beam of the hall, standing z out from the back wall."""
    if cast:
        s.shadow(shape(pts, False), *cast)
    door.beam(pts, seed, tone, along)
    borrow(s, EVERY, HOUSE, z, up)


def draw_wall(s):
    door.mat[:] = 0
    v = 2.7 + 0.5 * noise2(H, W, 13, 24, 501) + 0.4 * noise2(H, W, 5, 8, 502)
    door.fill(YY < BACK, door.COB, v)
    for path in CRACKS:
        for x, y in trace(path):
            door.lvl[y, x] = 0
            door.lvl[y, x + 1] = min(5, door.lvl[y, x + 1] + 1)
    low = (YY >= 156) & (YY < BACK)
    door.fill(low, door.STONE, np.zeros((H, W)))
    door.rubble(0, 660, [157, 15, 13, 17, 14, 16, 13], 503)
    borrow(s, EVERY, HOUSE)
    timber(s, [(0, 148), (W, 147), (W, 157), (0, 158)], 504, 4, 2, "x", cast=(2, 6, 1.0))
    draw_night(s, 334, 390, 62, 116)
    draw_door(s)
    for i, (x, w) in enumerate(((38, 14), (228, 15), (440, 14), (544, 12))):
        timber(s, [(x, 20), (x + w, 20), (x + w + 1, BACK), (x - 1, BACK)], 505 + i, 8, 2, cast=(3, 3, 1.1))
    for i, (x, d) in enumerate(((228, -1), (243, 1), (440, -1), (454, 1), (52, 1))):
        n = 44 if d > 0 else 38
        timber(s, [(x, 74), (x, 62), (x + d * n, 24), (x + d * (n + 13), 24)], 512 + i, 9, 2, "x", cast=(3, 5, 1.0))
    # The tie beam, and joists that come out of it toward us.
    timber(s, [(0, 14), (W, 12), (W, 31), (0, 33)], 520, 12, 2, "x", cast=(0, 8, 1.3))
    for i, x in enumerate((-8, 74, 160, 262, 352, 470, 566)):
        t = (x + 13 - 320) * 0.15
        timber(s, [(x + t, 0), (x + 27 + t, 0), (x + 22, 18), (x + 4, 18)], 530 + i, 26, 2, up=(0, -0.4, 0.8), cast=(4, 5, 0.9))
    draw_hanging(s)


def draw_night(s, x0, x1, y0, y1):
    """A small deep window with the night in it."""
    s.ground = BACK
    reveal = (XX >= x0 - 7) & (XX < x1 + 7) & (YY >= y0 - 6) & (YY < y1 + 7)
    s.lay(reveal, "cob", -0.4 + 0.5 * (noise2(H, W, 5, 6, 540) > 0.3), (0, 0, 1))
    s.tone[reveal & (YY < y0)] -= 1.2
    s.tone[reveal & (XX < x0)] -= 0.8
    s.tone[reveal & (YY >= y1)] += 1.0
    pane = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)
    sky = (YY - y0) / 15 + 0.5 * noise2(H, W, 5, 24, 541)
    tones = np.array([rgb(c) for c in "10142f 171c3f 20264e 2b325c".split()], float)
    idx = clean(np.clip(np.floor(sky), 0, 3).astype(int), pane, 2)
    s.fix[pane] = tones[idx[pane]]
    hill = y1 - 9 + 3 * noise1(W, 13, 542)
    s.fix[pane & (YY >= hill[None, :])] = rgb("0f1428")
    for x, y, c in ((341, 70, "8d97c4"), (352, 79, "c9d0ee"), (373, 68, "a9b2da"), (383, 86, "6f79a8"), (346, 95, "6f79a8"), (377, 97, "8d97c4")):
        s.fix[y - 62 + y0, x - 334 + x0] = rgb(c)
    mid = (x0 + x1) // 2
    for i, p in enumerate([
        [(x0 - 3, y0 - 5), (x1 + 3, y0 - 5), (x1 + 3, y0 + 1), (x0 - 3, y0 + 1)],
        [(x0 - 3, y0), (x0 + 2, y0), (x0 + 2, y1), (x0 - 3, y1)],
        [(x1 - 2, y0), (x1 + 3, y0), (x1 + 3, y1), (x1 - 2, y1)],
        [(mid - 2, y0), (mid + 3, y0), (mid + 3, y1), (mid - 2, y1)],
        [(x0, y0 + 24), (x1, y0 + 24), (x1, y0 + 28), (x0, y0 + 28)],
        [(x0 - 9, y1), (x1 + 9, y1), (x1 + 11, y1 + 7), (x0 - 11, y1 + 7)],
    ]):
        timber(s, p, 545 + i, 3, 2, "x" if i in (0, 4, 5) else "y")


DOOR = (570, 630, 88)  # left, right, top


def draw_door(s):
    """The plank door at the hall's end, shut, with its pegs beside it."""
    x0, x1, y0 = DOOR
    s.ground = BACK
    m = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < BACK)
    s.lay(m, "void", 0, (0, 0, 1))
    x = x0
    for i, w in enumerate((13, 11, 14, 10, 12)):
        timber(s, [(x, y0), (x + w - 1, y0), (x + w - 1, BACK), (x, BACK)], 560 + i, 2, 2)
        x += w
    s.tone[m] -= 0.7
    for y in (106, 196):
        s.limb([(x0 + 1, y, 1.8), (x1 - 16, y, 1.3)], "iron", 0.6, cast=(0, 2, 0.8))
    for i, p in enumerate([
        [(x0 - 9, y0 - 2), (x0, y0 - 2), (x0, BACK), (x0 - 9, BACK)],
        [(x1, y0 - 2), (x1 + 9, y0 - 2), (x1 + 9, BACK), (x1, BACK)],
        [(x0 - 13, y0 - 12), (x1 + 13, y0 - 13), (x1 + 13, y0 - 1), (x0 - 13, y0)],
    ]):
        timber(s, p, 566 + i, 5, 2, "x" if i == 2 else "y", cast=(2, 3, 1.0))


def draw_hanging(s):
    """Herbs, onions and a ham on their strings; a shelf of the hall's pewter."""
    s.ground = BACK
    timber(s, [(462, 92), (536, 91), (537, 96), (461, 97)], 570, 9, 3, "x", cast=(3, 9, 1.3))
    for x, r0, tone in ((474, 10, 0.4), (494, 8, 0.1), (511, 9, 0.6)):
        q = np.hypot((XX - x) / r0, (YY - (92 - r0)) / r0)
        m = q <= 1
        s.shadow(m, 3, 2, 0.8)
        s.lay(m, "pewter", tone - 0.6, np.dstack([(XX - x) / r0 * 0.6, (92 - r0 - YY) / r0 * 0.6, 0 * XX + 0.8]))
        s.tone[m & (np.abs(q - 0.7) < 0.08)] -= 0.9
        s.tone[m & (q > 0.88) & (XX - YY > x - 92 + r0)] -= 0.9
    jug = [(524, 76), (531, 76), (531, 79), (534, 83), (533, 91), (522, 91), (521, 83), (524, 79)]
    s.part(jug, "clay", 0.2, 6, cast=(3, 2, 0.8))
    s.lift, s.ground = 0, BACK + 10
    for x, y in ((276, 33), (281, 33), (286, 33)):  # herbs
        s.ink([(x, y), (281, y + 8)], "straw", -0.6)
    for k in range(9):
        a = -0.9 + k * 0.23
        s.limb([(281, 41, 1.3), (281 + a * 9, 55 + (k * 5) % 7, 1.5)], "moss", -0.4 + (k % 3) * 0.5, rim=0.6)
    s.ink([(420, 33), (420, 42)], "straw", -0.6)
    for k in range(7):  # onions
        x, y = 420 + (3.4 if k % 2 else -3.2), 43 + k * 4.6
        s.part([(x - 3.6, y + 1), (x, y - 3), (x + 3.6, y + 1), (x + 2, y + 4.4), (x - 2, y + 4.4)], "crust", 0.2 + (k % 3) * 0.3, 3.4, cast=(2, 2, 0.6))
    s.ink([(136, 33), (136, 45)], "straw", -0.6)
    s.part([(134, 44), (139, 44), (141, 52), (147, 60), (146, 70), (138, 75), (130, 71), (127, 62), (132, 52)], "rust", -0.3, 9, [([(138, 50), (143, 66)], 2, 1.6)], cast=(5, 4, 1.0))
    s.ink([(133, 47), (140, 47)], "linen", -0.2)


def draw_floor(s):
    rows = [236, 242, 251, 263, 279, 299, 324, 354, 390]
    r = np.random.default_rng(580)
    tone, joint = np.zeros((H, W)), np.zeros((H, W), bool)
    wob = 0.8 * noise2(H, W, 3, 17, 581)
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        row = (YY + wob >= a) & (YY + wob < b)
        px = 170 / np.maximum(1, YY - 66)
        u = (XX - 320) * px + 0.8 * noise2(H, W, 9, 40, 582 + k)
        edge = -420.0 + r.uniform(0, 40)
        while edge < 420:
            wide = r.uniform(34, 74)
            m = row & (u >= edge) & (u < edge + wide)
            tone[m] = r.choice([-0.6, -0.3, 0, 0.2, 0.5])
            side = m & ((u < edge + px) | (YY + wob < a + 1))
            joint |= side
            tone[m & ~side & (YY + wob < a + 2.1)] += 0.5
            tone[m & ~side & (YY + wob > b - 1.1)] -= 0.5
            edge += wide
    wear = 0.7 * noise2(H, W, 5, 23, 590) + 0.45 * noise2(H, W, 2.2, 8, 591)
    tone += np.where(np.abs(wear) > 0.42, np.sign(wear) * 0.5, 0)
    tone[joint] = -1.7
    s.lay(YY >= BACK, "flag", tone, (0, 1, 0.12), np.dstack([XX, 0 * XX, YY - BACK]).astype(float))


# ---------------------------------------------------------------- heads


def ear(s, f, skin, elf=False, x=0.3):
    if elf:
        pts = [(x - 0.05, 0.62), (x - 0.03, 0.42), (x + 0.1, 0.36), (x + 0.36, 0.16), (x + 0.24, 0.48), (x + 0.07, 0.65)]
        s.part(f(pts), skin, 0.5, 2, smooth=False)
        s.stroke(f([(x + 0.05, 0.52), (x + 0.2, 0.36)]), -1.3)
    else:
        pts = [(x - 0.03, 0.44), (x + 0.08, 0.41), (x + 0.12, 0.5), (x + 0.06, 0.64), (x - 0.02, 0.64)]
        s.part(f(pts), skin, 0.3, 2)
        s.stroke(f([(x + 0.04, 0.5), (x + 0.03, 0.57)]), -1.3)


def blush(s, f, m, x, y):
    cx, cy = lean(f([(x, y)]))[0]
    k = m & (np.hypot((XX - cx) / 1.25, YY - cy) < f.size * 0.08)
    s.mat[k & np.isin(s.mat, [NAMES["fair"], NAMES["pale"], NAMES["tan"]])] = NAMES["ruddy"]


def dot(s, x, y, name, tone, placed=False):
    if not placed:
        x, y = lean([(x, y)])[0]
    x, y = round(x), round(y)
    if 0 <= x < W and 0 <= y < H:
        s.mat[y, x], s.tone[y, x] = NAMES[name], tone


def eye(s, x, y, way, mood, wide=3):
    """One eye in single pixels: way is -1 looking left, 1 right."""
    x, y = lean([(x, y)])[0]
    x, y = round(x), round(y)
    if mood == "glad":  # shut with laughing
        for dx in range(wide):
            dot(s, x + dx - wide // 2, y + (0 if 0 < dx < wide - 1 else 1), "dark", -2.6, True)
        return
    if mood == "down":
        for dx in range(wide):
            dot(s, x + dx - wide // 2, y + 1, "dark", -2.2, True)
        return
    for dx in range(wide):
        dot(s, x + dx - wide // 2, y, "dark", -2.4, True)
        dot(s, x + dx - wide // 2, y + 1, "linen", -0.4, True)
    for dy in (1, 2) if wide > 2 else (1,):
        dot(s, x + (way if wide > 2 else 0), y + dy, "dark", -3, True)


def face(s, f, skin, yaw=0.5, eyes="open", mouth="smile", brow="dark", nose=0.0, old=False, broad=1.0):
    """A head turned from us by yaw (0 to 1) toward the frame's left, in its few telling pixels."""
    way = 1 if f.flip else -1
    if yaw >= 0.9:
        pts = [(x - (nose if 0.5 < y < 0.65 and x < -0.4 else 0), y) for x, y in PROFILE]
        m = s.part(f(pts), skin, 0.5, f.size * 0.42, smooth=False, rim=0.3, flat=0.5)
        blush(s, f, m, -0.2, 0.66)
        eye(s, *f([(-0.27, 0.45)])[0], way, eyes, 2)
        s.ink(f([(-0.36, 0.3), (-0.18, 0.28)]), brow, -0.9)
        s.stroke(f([(-0.42, 0.65), (-0.35, 0.6)]), -1.4, m)
        lips(s, f, m, -0.36, 0.77, mouth, True)
        return m
    pts = []
    for x, y in FRONT:
        x = x * broad - yaw * 0.13 * max(0, y - 0.25)
        if x < 0 and 0.35 < y < 0.6:
            x += yaw * 0.05  # the brow bone's hollow on the far side
        pts.append((x, y))
    m = s.part(f(pts), skin, 0.5, f.size * 0.42, rim=0.3, flat=0.5)
    c = -0.24 * yaw
    blush(s, f, m, c - 0.2 * (1 - 0.3 * yaw), 0.66)
    blush(s, f, m, c + 0.24, 0.66)
    far, near = c - 0.18 * (1 - 0.3 * yaw), c + 0.19
    eye(s, *f([(far, 0.46)])[0], way, eyes, 3 if yaw < 0.45 else 2)
    eye(s, *f([(near, 0.46)])[0], way, eyes, 3)
    if brow:  # a hat hides them
        s.ink(f([(far - 0.07, 0.31), (far + 0.07, 0.29)]), brow, -0.9)
        s.ink(f([(near - 0.08, 0.29), (near + 0.1, 0.31)]), brow, -0.9)
    # The nose: a lit ridge, its shaded side, and the wing.
    n = c - 0.05 * yaw
    s.part(f([(n - 0.02, 0.44), (n + 0.05, 0.46), (n + 0.08, 0.62), (n - 0.02, 0.68), (n - 0.09 - nose, 0.63)]), skin, 0.9, 2, rim=0)
    s.stroke(f([(n + 0.09, 0.52), (n + 0.1, 0.63)]), -1.1, m)
    s.stroke(f([(n - 0.06 - nose, 0.68), (n + 0.07, 0.68)]), -1.9, m)
    lips(s, f, m, c * 1.05, 0.8, mouth)
    if old:
        s.stroke(f([(near - 0.03, 0.62), (near + 0.0, 0.76)]), -0.9, m)
        s.stroke(f([(-0.18 + c, 0.22), (0.16 + c, 0.22)]), -0.7, m)
    return m


def lips(s, f, m, x, y, mood, side=False):
    a, b = (-0.06, 0.1) if side else (-0.1, 0.11)
    if mood == "laugh":
        s.part(f([(x + a, y - 0.03), (x + b, y - 0.04), (x + b * 0.6, y + 0.08), (x + a * 0.5, y + 0.08)]), "wine", -2.6, 1, smooth=False, rim=0)
        s.ink(f([(x + a * 0.8, y - 0.03), (x + b * 0.7, y - 0.035)]), "linen", 0.6)
    elif mood == "talk":
        s.ink(f([(x + a * 0.5, y), (x + b * 0.6, y)]), "wine", -2.6)
        s.ink(f([(x, y + 0.05), (x + 0.03, y + 0.05)]), "wine", -1.8)
    else:
        up = 0.045 if mood == "smile" else 0.0
        s.stroke(f([(x + a, y - up), (x + a * 0.5, y), (x + b * 0.5, y), (x + b, y - up)]), -2.0, m)
        s.stroke(f([(x + a * 0.4, y + 0.06), (x + b * 0.4, y + 0.06)]), 0.5, m)


def straw_hat(s, x, y, size, turn=0, tone=0.0, seen="front"):
    """The Brimmers' hat: a broad straw brim, a low crown and a wine red band."""
    f = Frame(x, y, size, turn)
    dip = 0.12 if seen == "front" else 0.06
    brim = [(-1.0, 0.5), (-0.72, 0.36), (-0.3, 0.3), (0.3, 0.3), (0.72, 0.36), (1.0, 0.5), (0.74, 0.62 + dip), (0.3, 0.68 + dip), (-0.3, 0.68 + dip), (-0.74, 0.62 + dip)]
    m = s.part(f(brim), "straw", tone + 0.3, size * 0.2, [(f([(-0.9, 0.5), (0, 0.62), (0.9, 0.5)]), 1.2, -1.0)], cast=(1, 4, 1.2))
    for k in range(5):  # rounds of plaited straw
        s.stroke(f([(-0.8 + k * 0.4, 0.62 + dip * 0.6), (-0.68 + k * 0.4, 0.63 + dip * 0.6)]), -0.7, m)
    crown = [(-0.42, 0.5), (-0.4, 0.14), (-0.26, -0.02), (0, -0.06), (0.26, -0.02), (0.4, 0.14), (0.42, 0.5), (0, 0.58)]
    k = s.part(f(crown), "straw", tone, size * 0.36, [(f([(-0.16, 0), (-0.18, 0.3)]), 1.2, -1.2)])
    for a in (0.36, 0.43, 0.5):
        s.ink(f([(-0.41, a - 0.05), (-0.2, a + 0.03), (0.2, a + 0.03), (0.41, a - 0.05)]), "wine", 0.4 - (a > 0.45) * 1.2)
    s.stroke(f([(-0.3, 0.16), (0.0, 0.2), (0.3, 0.16)]), -0.6, k)
    return m


def plait(s, x, y, dx, dy, n, name, w=3.4, tone=0.3, ring="wine"):
    for k in range(n):
        px, py, a = x + dx * k + (0.9 if k % 2 else -0.9), y + dy * k, w - k * 0.22
        s.part([(px - a, py), (px, py - a * 0.8), (px + a, py), (px + a * 0.4, py + a), (px - a * 0.4, py + a)], name, tone - (k % 2) * 0.6, 3, cast=(1, 2, 0.6))
    s.limb([(px - 1.6, py + a, 1.2), (px + 1.6, py + a, 1.2)], ring, 0.8)
    s.limb([(px, py + a + 2, 1.7), (px, py + a + 5, 0.8)], name, tone)


# ---------------------------------------------------------------- the four peoples

ELF, DWARF, HUMAN, BRIMMER = 1, 2, 3, 4
POSE = {}  # which cell of a small movement is being painted; 0 is the picture


def pose(name):
    return POSE.get(name, 0)


FAR = (0, -12, 1.1, 5)  # candles below throw their shapes up the wall


def far(s, who, ground=270, turn=0, x=0):
    """Somebody beyond the table, who leans by turn degrees over the seat at x."""
    s.who, s.lift, s.ground = who, 0, ground
    LEAN[0] = (x, 226, turn, 0)


def on_table(s, who, y, turn=0, x=0):
    s.who, s.lift, s.ground = who, TABLE, y
    LEAN[0] = (x, 226, turn, 0)


def elf_water(s):
    """She has come in from the well: a pail in one hand, and she pours with the other."""
    far(s, ELF, 262)
    f = Frame(101, 66, 25, 8, True)
    # Hair down her back, seen past both shoulders.
    s.part([(88, 60), (98, 52), (112, 56), (116, 72), (116, 96), (112, 118), (104, 112), (90, 116), (84, 98), (86, 76)], "blond", 0.1, 8, [([(90, 70), (88, 110)], 1.4, 2), ([(112, 70), (112, 108)], 1.4, 2)], cast=(-11, -8, 0.9, 3))
    gown = [(90, 90), (101, 93), (112, 90), (120, 97), (120, 116), (115, 138), (117, 170), (122, 214), (84, 214), (86, 170), (87, 138), (81, 114), (82, 97)]
    folds = [([(100, 142), (97, 176), (94, 212)], 2.6, 3.6), ([(108, 142), (110, 176), (114, 212)], 2.4, -3.2), ([(90, 142), (89, 210)], 2, -2.4), ([(92, 100), (98, 128)], 2, -1.6), ([(114, 104), (108, 130)], 2, 1.6)]
    s.part(gown, "teal", 0.1, 13, folds, cast=(-11, -8, 0.9, 3))
    s.limb([(101, 76, 5), (100, 92, 6)], "pale", -0.6)
    s.part([(92, 89), (101, 97), (111, 89), (114, 92), (101, 103), (89, 92)], "linen", 0.2, 2.5, smooth=False)
    s.limb([(87, 139, 1.7), (101, 142, 1.7), (115, 139, 1.7)], "leather", 0.6)
    s.tone[face(s, f, "pale", 0.55, "down", "smile", "chestnut")] += 0.9
    s.part(f([(-0.36, 0.34), (-0.34, 0.1), (-0.1, -0.07), (0.2, -0.06), (0.42, 0.14), (0.46, 0.5), (0.42, 0.95), (0.34, 1.1), (0.28, 0.72), (0.26, 0.4), (0.1, 0.22), (-0.14, 0.18)]), "blond", 0.4, 5, [(f([(-0.2, 0.06), (0.16, 0.12), (0.36, 0.6)]), 1.2, -2)])
    ear(s, f, "pale", True, 0.22)


def elf_pail(s):
    """Well water, set down on the board for anyone to dip from."""
    on_table(s, ELF, 226)
    m = s.part([(74, 198), (99, 198), (96, 226), (77, 226)], "wood", 0.3, 9, smooth=False, cast=(-4, 3, 1.2))
    for x in (79, 84, 89, 94):
        s.stroke([(x, 200), (x + (87 - x) * 0.12, 225)], -1.0, m)
    for y in (205, 220):
        s.limb([(75.5, y, 1), (86, y + 1.4, 1), (97.5, y, 1)], "iron", 0.7)
    q = np.hypot((XX - 86.5) / 12.6, (YY - 198) / 3.6)
    s.lay(q <= 1, "wood", 0.9, (0, 0.6, 0.8))
    s.lay(q <= 0.8, "slate", 0.8, (0, 1, 0.1))
    s.ink([(79, 198), (85, 199)], "pewter", 2.0)
    for x0, x1 in ((75, 81), (98, 85)):
        s.limb([(x0, 199, 0.9), (x1, 180, 0.9)], "hide", 0.8)
    s.limb([(78, 179, 1.4), (88, 179, 1.4)], "wood", 1.2)
    s.limb([(84, 99, 6), (77, 128, 5.4), (80, 156, 4.8)], "teal", 0.2, [([(71, 124), (83, 130)], 1.4, -2)], cast=(-3, 2, 1.0))
    s.limb([(80, 157, 5), (80, 162, 5.4)], "linen", 0.3)
    s.limb([(81, 163, 2.7), (82, 172, 2.4)], "pale", 0.2)
    hand(s, 82, 171, "pale", 90, 0.9, 0.1, 0.4)


def elf_pour(s):
    on_table(s, ELF, 222)
    # The jug tips.
    s.limb([(114, 99, 6.2), (129, 117, 5.4), (137, 128, 4.8)], "teal", 0.4, [([(120, 101), (117, 114)], 1.4, -2), ([(132, 114), (125, 124)], 1.4, -2)], cast=(-2, 5, 1.1))
    s.part([(110, 80), (115, 84), (117, 100), (114, 122), (109, 130), (107, 116), (110, 98)], "blond", 0.3, 4, [([(114, 84), (112, 116)], 1.1, -1.8)])
    s.limb([(134, 126, 4.9), (134, 129, 5.2)], "linen", 0.5)
    # Its handle is up in her hand and its lip hangs over his cup.
    jug = Frame(137, 148, 25, 62)
    s.limb([(*q, 1.6) for q in jug([(-0.2, 0.12), (-0.52, 0.12), (-0.62, 0.4), (-0.52, 0.66), (-0.33, 0.72)])], "blue", 0.9, cast=(-2, 3, 0.8))
    s.part(jug([(-0.21, 0), (0.2, 0), (0.42, -0.07), (0.27, 0.16), (0.38, 0.42), (0.36, 0.76), (0.22, 1), (-0.22, 1), (-0.36, 0.76), (-0.38, 0.42), (-0.22, 0.16)]), "blue", 0.6, 9, cast=(-3, 5, 1.0))
    s.stroke(jug([(-0.36, 0.5), (0, 0.55), (0.37, 0.5)]), 1.3)
    s.stroke(jug([(-0.36, 0.6), (0, 0.65), (0.37, 0.6)]), 1.3)
    s.ink(jug([(-0.2, 0.0), (0.18, 0.0)]), "void", 1)
    s.stroke(jug([(-0.2, 0.07), (0.2, 0.07), (0.38, -0.03)]), 1.6)
    s.limb([(133, 130, 2.7), (131, 133, 2.6)], "pale", 0.4)
    hand(s, 131, 133, "pale", 64, 0.85, 0.1, 0.6)
    k = pose("stream")
    fall = [(155, 152), (156, 156), (156, 178)]
    s.ink(fall, "slate", 1.4)
    s.ink([(x + 1, y) for x, y in fall[1:]], "slate", 0.6)
    for y in range(154 + k * 3, 178, 9):  # brighter lengths run down it
        s.ink([(156, y), (156, min(178, y + 3))], "pewter", 2.4)
    for dx, dy in (((-2, 0), (3, 0)), ((-3, -1), (2, 0)), ((-1, 0), (4, -1)))[k]:
        s.ink([(156 + dx, 178 + dy)] * 2, "pewter", 2.4)


def elf_seated(s):
    """He holds his cup up to her and tells her the end of the joke."""
    far(s, ELF, 268, -5, 180)
    f = Frame(178, 128, 25, -8)
    s.part([(168, 116), (178, 108), (190, 114), (194, 130), (193, 150), (186, 162), (172, 156), (170, 134)], "chestnut", -0.5, 7, [([(188, 122), (188, 156)], 1.3, 2)], cast=(7, -17, 0.9, 3))
    body = [(164, 151), (180, 149), (194, 151), (203, 159), (206, 182), (206, 224), (156, 224), (157, 184), (158, 160)]
    s.part(body, "moss", 0.1, 14, [([(180, 156), (182, 210)], 2.4, -2.6), ([(192, 160), (194, 210)], 2.6, 3), ([(168, 160), (168, 206)], 2.2, 2.4)], cast=(7, -17, 0.9, 3))
    s.limb([(179, 134, 5.4), (180, 146, 7)], "fair", -0.6)
    s.part([(166, 149), (180, 158), (193, 149), (197, 153), (180, 166), (162, 154)], "linen", 0.1, 3, smooth=False)
    face(s, f, "fair", 0.5, "down" if pose("blink") else "open", "smile", "dark")
    s.part(f([(-0.4, 0.3), (-0.34, 0.06), (-0.06, -0.08), (0.26, -0.04), (0.46, 0.18), (0.46, 0.5), (0.3, 0.34), (0.1, 0.2), (-0.16, 0.24)]), "chestnut", 0.3, 5, [(f([(-0.2, 0.06), (0.2, 0.14), (0.4, 0.4)]), 1.2, -2)])
    ear(s, f, "fair", True, 0.27)
    s.part([(192, 134), (195, 146), (194, 160), (189, 170), (187, 158), (189, 144)], "chestnut", 0.2, 3)


def elf_cup(s):
    on_table(s, ELF, 226, -5, 180)
    s.limb([(166, 162, 6.4), (156, 187, 5.8), (160, 206, 5)], "moss", 0.4, [([(150, 181), (164, 187)], 1.6, -2.2)], cast=(2, 5, 1.1))
    s.limb([(160, 206, 5.2), (160, 203, 5)], "linen", 0.4)
    s.limb([(160, 202, 2.8), (160, 192, 2.6)], "fair", 0.3)
    LEAN[0] = None
    s.part([(150, 179), (162, 179), (160, 194), (152, 194)], "pewter", 0.4, 5, smooth=False, cast=(1, 3, 0.9))
    s.lay(np.hypot((XX - 156) / 6, (YY - 179) / 1.9) <= 1, "slate", 0.6, (0, 1, 0.2))
    hand(s, 163, 194, "fair", 196, 0.85, 0.1, 0.5)
    LEAN[0] = (180, 226, -5, 0)
    s.limb([(202, 168, 6.4), (210, 192, 5.8), (200, 210, 5)], "moss", 0.2, [([(203, 188), (217, 190)], 1.6, -2.2)], cast=(2, 5, 1.1))
    s.limb([(200, 211, 4.8), (197, 213, 4.6)], "linen", 0.3)
    hand(s, 194, 215, "fair", 176, 0.9, 0.5)


def dwarf_laughing(s):
    """The loudest at the table, mug in the air."""
    far(s, DWARF, 268, 6, 250)
    f = Frame(250, 138, 28, -6, True)
    s.part(f([(-0.5, 0.5), (-0.46, 0.1), (-0.16, -0.12), (0.2, -0.12), (0.5, 0.12), (0.56, 0.6), (0.44, 0.9), (-0.4, 0.9)]), "ginger", -0.4, 7, tex=1.2, seed=9, cast=(7, -17, 0.9, 3))
    body = [(226, 158), (238, 152), (264, 152), (276, 159), (283, 176), (284, 226), (216, 226), (217, 176)]
    s.part(body, "wine", -0.3, 20, [([(250, 176), (250, 214)], 2.2, -3), ([(270, 164), (274, 210)], 3, 3.4), ([(230, 164), (226, 210)], 3, -3)], cast=(7, -17, 0.9, 3))
    face(s, f, "ruddy", 0.3, "glad", "laugh", "ginger", 0.06, broad=1.16)
    s.part(f([(-0.46, 0.34), (-0.4, 0.04), (-0.1, -0.1), (0.2, -0.08), (0.44, 0.1), (0.48, 0.42), (0.3, 0.2), (0, 0.17), (-0.26, 0.22)]), "ginger", 0.4, 4, [(f([(0, 0), (0.3, 0.16)]), 1.2, -1.6)], tex=0.8, seed=11)
    ear(s, f, "ruddy", False, 0.38)
    # A beard like a hearth rug, plaited at the end.
    plait(s, 243, 171, -0.5, 4.5, 5, "ginger", 4.4, -0.3, "ochre")
    plait(s, 257, 171, 0.5, 4.5, 5, "ginger", 4.4, -0.3, "ochre")
    beard = f([(-0.45, 0.62), (-0.32, 0.74), (-0.1, 0.9), (0.06, 0.9), (0.3, 0.74), (0.44, 0.56), (0.52, 0.9), (0.46, 1.28), (0.27, 1.5), (0.02, 1.3), (-0.24, 1.5), (-0.46, 1.24), (-0.5, 0.9)])
    s.part(beard, "ginger", 0.4, 9, [(f([(x, 0.9), (x * 1.1, 1.2), (x * 0.6, 1.6)]), 1.1, 2.4 if i % 2 else -2.4) for i, x in enumerate((-0.36, -0.2, -0.05, 0.12, 0.28))], cast=(1, 4, 1.2))
    s.part(f([(-0.3, 0.74), (-0.12, 0.68), (-0.02, 0.71), (0.12, 0.68), (0.32, 0.76), (0.4, 0.9), (0.2, 0.8), (-0.02, 0.77), (-0.24, 0.8), (-0.38, 0.88)]), "ginger", 1.0, 2)
    up = -2 * pose("mug")

    def at(pts):
        return [(x, y + up, *more) for x, y, *more in pts]

    s.limb([(230, 168, 9), (208, 164 + up * 0.5, 7.4), (205, 137 + up, 5.8)], "wine", 0.1, [([(214, 154), (208, 168)], 1.8, -2.6), (at([(200, 148), (214, 150)]), 1.5, -2)], cast=(4, -4, 1.0, 4))
    s.limb(at([(202, 133, 3.2), (209, 133, 3.2)]), "hide", 0.6)
    s.limb(at([(206, 132, 3.4), (206, 126, 3.2)]), "ruddy", 0.2)
    s.part(at([(200, 104), (216, 104), (215, 124), (201, 124)]), "wood", 0.6, 7, smooth=False, cast=(3, -4, 0.9, 4))
    for y in (108, 119):
        s.limb(at([(200.6, y, 0.9), (215.4, y, 0.9)]), "iron", 1.0)
    s.part(at([(199, 104), (203, 100), (208, 101), (213, 99), (217, 104), (214, 107), (203, 106)]), "linen", 0.5, 2.5)
    s.limb(at([(216, 108, 1.3), (221, 111, 1.3), (220, 119, 1.3), (216, 121, 1.3)]), "wood", 0.9)
    hand(s, 203, 121 + up, "ruddy", -14, 1.0, 0.1, 0.4)


def dwarf_fist(s):
    on_table(s, DWARF, 222, 6, 250)
    s.limb([(278, 168, 8), (286, 192, 7.4), (274, 211, 6.2)], "wine", 0.2, [([(277, 188), (294, 190)], 1.8, -2.6)], cast=(2, 5, 1.1))
    s.limb([(272, 213, 6), (269, 215, 5.8)], "hide", 0.6)
    s.part([(255, 212), (260, 208), (267, 209), (269, 216), (264, 221), (257, 220), (254, 216)], "ruddy", 0.4, 4)
    for k in range(3):
        s.stroke([(256 + k * 1.6, 213 + k * 2.4), (260 + k * 1.6, 213 + k * 2)], -1.4)


def dwarf_lamplighter(s):
    """His pole stands on the wall behind him and the lamp is never far from his hand."""
    far(s, DWARF, 250)
    s.limb([(331, 212, 1.8), (306, 50, 1.6)], "wood", 1.1, cast=(6, 2, 0.9))
    s.limb([(306, 50, 1.7), (304, 38, 1.0)], "iron", 1.0)
    s.limb([(306, 50, 1.2), (313, 48, 1.2), (316, 41, 1.1), (312, 37, 0.9)], "iron", 1.0)
    s.limb([(303, 53, 1.5), (310, 52, 1.5)], "ochre", 0.8)
    far(s, DWARF, 268, -7, 303)
    nod = pose("nod")
    f = Frame(303 - 0.5 * nod, 150 + 1.2 * nod, 27, 7 - 2 * nod)
    body = [(280, 170), (290, 164), (314, 164), (326, 171), (333, 190), (334, 226), (272, 226), (273, 190)]
    s.part(body, "slate", 0.1, 19, [([(318, 176), (322, 212)], 3, 3), ([(284, 178), (280, 214)], 3, -3)], cast=(7, -17, 0.9, 3))
    s.part([(286, 166), (302, 176), (318, 166), (324, 172), (302, 186), (280, 172)], "wool", 0.1, 5, [([(290, 172), (302, 181), (316, 172)], 1.4, -1.8)], tex=0.7, seed=22)
    face(s, f, "tan", 0.5, "open", "smile", None, 0.05, broad=1.12)
    ear(s, f, "tan", False, 0.36)
    beard = f([(-0.52, 0.6), (-0.36, 0.72), (-0.14, 0.9), (0.02, 0.88), (0.24, 0.72), (0.4, 0.5), (0.5, 0.86), (0.4, 1.24), (0.16, 1.52), (-0.12, 1.6), (-0.36, 1.4), (-0.52, 1.0)])
    s.part(beard, "dark", 0.3, 8, [(f([(x, 0.9), (x * 0.8 - 0.05, 1.45)]), 1.1, 2.2 if i % 2 else -2.2) for i, x in enumerate((-0.4, -0.24, -0.08, 0.1, 0.28))], cast=(1, 4, 1.2))
    s.part(f([(-0.4, 0.74), (-0.2, 0.69), (-0.12, 0.71), (0.02, 0.69), (0.18, 0.77), (0.24, 0.9), (0.06, 0.8), (-0.12, 0.77), (-0.3, 0.8), (-0.42, 0.88)]), "dark", 0.9, 2)
    cap = f([(-0.5, 0.3), (-0.46, -0.0), (-0.2, -0.24), (0.14, -0.26), (0.44, -0.04), (0.5, 0.32), (0.1, 0.24), (-0.2, 0.22)])
    s.part(cap, "leather", 0.3, 8, [(f([(0, -0.22), (0.06, 0.2)]), 1.1, -1.8)], cast=(0, 2, 0.8))
    s.limb([(*p, 1.8) for p in f([(-0.5, 0.29), (-0.2, 0.23), (0.14, 0.24), (0.5, 0.32)])], "hide", 0.5)


def dwarf_lamp(s):
    on_table(s, DWARF, 224, -7, 303)
    s.limb([(328, 180, 7.6), (338, 200, 7), (330, 212, 6)], "slate", 0.3, [([(330, 194), (345, 198)], 1.7, -2.4)], cast=(2, 5, 1.1))
    s.limb([(329, 212, 5.4), (326, 213, 5.2)], "hide", 0.6)
    s.limb([(278, 180, 7.6), (270, 201, 7), (282, 213, 6)], "slate", 0.0, [([(263, 198), (279, 196)], 1.7, -2.4)], cast=(2, 5, 1.1))
    s.limb([(283, 213, 5.4), (286, 214, 5.2)], "hide", 0.6)
    LEAN[0] = None
    # The lamp: a brass cap and foot, horn panes and a ring.
    s.limb([(302, 193, 1), (305, 188, 1), (309, 188, 1), (312, 193, 1)], "ochre", 0.6)
    s.part([(300, 196), (307, 191), (314, 196), (315, 199), (299, 199)], "ochre", 0.9, 3, smooth=False)
    s.lay((XX >= 301) & (XX <= 313) & (YY >= 199) & (YY <= 216), "wax", 0.6, (0, 0, 1))
    for x in (301, 313):
        s.ink([(x, 199), (x, 216)], "ochre", 0.2)
    s.part([(299, 216), (315, 216), (316, 221), (298, 221)], "ochre", 0.6, 3, smooth=False, cast=(1, 2, 1.2))
    hand(s, 322, 212, "tan", 190, 0.95, 0.2, 0.4)
    hand(s, 290, 215, "tan", -8, 0.95, 0.4, 0.4)


def human_bread(s):
    """She has the loaf and he has none, which is soon mended."""
    far(s, HUMAN, 268, -7, 385)
    f = Frame(379, 130, 25, -10)
    s.part(f([(0.12, 0.1), (0.4, -0.12), (0.7, 0.0), (0.74, 0.32), (0.5, 0.5), (0.2, 0.5)]), "dark", 0.1, 5, [(f([(0.3, 0), (0.6, 0.3)]), 1.2, -1.8)], cast=(4, -8, 0.9, 5))
    body = [(364, 152), (376, 148), (396, 148), (407, 156), (412, 178), (413, 226), (360, 226), (358, 178)]
    s.part(body, "coat", -0.7, 15, [([(386, 166), (388, 212)], 2.6, -3.4), ([(400, 160), (403, 212)], 2.8, 3.2), ([(372, 164), (372, 212)], 2.4, -2.8)], cast=(7, -17, 0.9, 3))
    # A travel cloak thrown back, its hood in folds at her neck.
    cloak = [(392, 147), (404, 150), (414, 160), (421, 184), (424, 226), (406, 226), (406, 190), (400, 166)]
    s.part(cloak, "plum", 0.1, 9, [([(406, 158), (413, 190), (415, 224)], 2.4, 3.4), ([(402, 160), (408, 200)], 1.8, -2.4)])
    s.limb([(382, 136, 5), (384, 148, 6.6)], "tan", -0.5)
    s.part([(364, 150), (374, 146), (384, 153), (396, 144), (405, 149), (400, 160), (384, 165), (369, 160)], "plum", 0.4, 6, [([(370, 154), (384, 160), (398, 152)], 1.6, -2.4)])
    face(s, f, "tan", 0.6 - 0.17 * pose("turn"), "open", "smile", "dark")
    s.part(f([(-0.38, 0.32), (-0.34, 0.08), (-0.1, -0.08), (0.24, -0.06), (0.45, 0.16), (0.44, 0.48), (0.3, 0.56), (0.24, 0.34), (0.06, 0.2), (-0.16, 0.2)]), "dark", 0.3, 5, [(f([(-0.2, 0.08), (0.12, 0.1), (0.36, 0.4)]), 1.2, -1.8)])
    ear(s, f, "tan", False, 0.24)
    dot(s, *f([(0.3, 0.7)])[0], "ochre", 2)


def human_bread_arm(s):
    on_table(s, HUMAN, 224, -7, 385)
    s.limb([(366, 162, 7), (353, 182, 6.2), (347, 193, 5)], "coat", 0.4, [([(350, 172), (364, 180)], 1.7, -2.6)], cast=(2, 6, 1.2))
    s.limb([(347, 194, 5), (345, 196, 5)], "linen", 0.4)
    s.limb([(344, 196, 2.7), (340, 199, 2.5)], "tan", 0.3)
    LEAN[0] = None
    loaf = [(316, 190), (322, 184), (332, 183), (341, 187), (343, 195), (337, 201), (324, 202), (316, 198)]
    s.part(loaf, "crust", 0.4, 7, cast=(1, 5, 1.1))
    for x in (322, 328, 334):
        s.stroke([(x, 187), (x + 3, 193)], 1.5)
        s.stroke([(x + 1, 187), (x + 4, 193)], -1.0)
    hand(s, 342, 197, "tan", 172, 0.9, 0.3, 0.6)
    s.limb([(410, 172, 6.6), (410, 196, 6), (396, 211, 5)], "coat", 0.1, [([(402, 190), (418, 194)], 1.6, -2.4)], cast=(2, 5, 1.1))
    s.limb([(395, 212, 4.8), (392, 213, 4.8)], "linen", 0.2)
    hand(s, 389, 214, "tan", 182, 0.9, 0.4)


def human_post(s):
    """The postman; his satchel stays on even at supper."""
    far(s, HUMAN, 268, 5, 445)
    f = Frame(446, 124, 26, 7, True)
    body = [(424, 148), (436, 143), (454, 143), (466, 149), (473, 168), (474, 226), (416, 226), (417, 170)]
    s.part(body, "ochre", -0.5, 16, [([(432, 158), (430, 212)], 2.8, -3), ([(462, 160), (465, 210)], 2.8, 3), ([(446, 160), (447, 214)], 2, -2.2)], cast=(7, -17, 0.9, 3))
    s.limb([(444, 130, 5.6), (442, 144, 7.4)], "brown", -0.5)
    s.part([(428, 144), (443, 152), (458, 143), (463, 150), (443, 161), (424, 151)], "blue", 0.2, 4, [([(432, 150), (443, 156), (456, 149)], 1.3, -1.8)])
    strap = s.part([(460, 150), (467, 153), (430, 214), (422, 210)], "leather", 0.3, 3, smooth=False, cast=(1, 2, 0.8))
    s.part([(443, 175), (450, 178), (446, 185), (439, 181)], "ochre", 1.6, 2, smooth=False)
    s.stroke([(463, 154), (427, 212)], -0.8, strap)
    face(s, f, "brown", 0.5, "glad", "laugh", "crow", 0.02)
    s.part(f([(-0.44, 0.62), (-0.32, 0.76), (-0.2, 0.92), (0.04, 0.92), (0.2, 0.74), (0.32, 0.5), (0.36, 0.8), (0.18, 1.06), (-0.1, 1.12), (-0.34, 1.0)]), "crow", 0.1, 4, tex=1.2, seed=31)
    s.part(f([(-0.32, 0.74), (-0.13, 0.69), (0.08, 0.74), (0.08, 0.78), (-0.13, 0.74), (-0.32, 0.79)]), "crow", 0.3, 2, smooth=False)
    s.part(f([(-0.42, 0.34), (-0.42, 0.06), (-0.16, -0.12), (0.2, -0.11), (0.45, 0.1), (0.46, 0.46), (0.32, 0.5), (0.24, 0.28), (-0.02, 0.18), (-0.24, 0.2)]), "crow", 0.1, 5, tex=1.6, seed=32)
    ear(s, f, "brown", False, 0.26)


def human_post_arms(s):
    on_table(s, HUMAN, 226, 5, 445)
    s.limb([(421, 158, 7), (411, 184, 6.2), (420, 206, 5.2)], "ochre", 0.2, [([(405, 180), (419, 182)], 1.6, -2.4)], cast=(2, 5, 1.1))
    s.limb([(421, 208, 4.8), (423, 210, 4.8)], "linen", 0.3)
    hand(s, 426, 212, "brown", 14, 0.95, 0.5, 0.5)
    # His coat falls on behind the arm, so no dark wall shows in the crook of it.
    behind = [(466, 176), (492, 178), (496, 192), (494, 212), (468, 214)]
    s.part(behind, "ochre", -0.5, 8, [([(482, 190), (480, 212)], 2, -2)], mask=shape(behind) & (YY < 210), cast=None)
    s.limb([(469, 160, 7), (484, 184, 6.6), (474, 186, 5)], "ochre", 0.3, [([(473, 172), (489, 173)], 1.6, -2.4)], cast=(2, 5, 1.1))


def brimmer_girl(s):
    """She stands on a stool to reach, and hands him the cheese."""
    far(s, BRIMMER, 268, -6, 522)
    f = Frame(521, 154, 23, -6)
    body = [(508, 172), (516, 168), (528, 168), (537, 173), (541, 190), (542, 226), (502, 226), (503, 190)]
    s.part(body, "teal", 0.1, 13, [([(532, 178), (534, 212)], 2.4, 3), ([(512, 180), (510, 212)], 2.2, -2.6)], cast=(7, -17, 0.9, 3))
    s.limb([(521, 160, 4.4), (522, 170, 5.6)], "fair", -0.5)
    s.part([(511, 170), (522, 176), (533, 169), (537, 174), (522, 184), (507, 175)], "linen", 0.3, 3.5, smooth=False)
    face(s, f, "fair", 0.45, "glad", "laugh", "chestnut", 0.02, broad=1.08)
    s.part(f([(-0.42, 0.5), (-0.44, 0.2), (-0.1, 0.04), (0.3, 0.06), (0.48, 0.3), (0.46, 0.66), (0.36, 0.6), (0.3, 0.38), (0.1, 0.27), (-0.12, 0.3), (-0.32, 0.36)]), "chestnut", 0.3, 4)
    plait(s, 511, 168, -0.6, 4.2, 6, "chestnut", 3.3)
    plait(s, 532, 167, 0.8, 4.2, 6, "chestnut", 3.3)
    straw_hat(s, 522, 143, 24, -7)


def brimmer_girl_arms(s):
    on_table(s, BRIMMER, 228, -6, 522)
    s.limb([(538, 180, 5.6), (545, 197, 5), (536, 209, 4.2)], "teal", 0.1, [([(538, 194), (551, 195)], 1.4, -2)], cast=(2, 4, 1.1))
    hand(s, 533, 211, "fair", 170, 0.8, 0.4, 0.4)
    s.limb([(507, 180, 5.6), (505, 193, 5), (500, 185, 4.4)], "teal", 0.4, [([(499, 188), (511, 190)], 1.4, -2)], cast=(2, 4, 1.1))
    s.limb([(499, 184, 4.2), (498, 183, 4.2)], "linen", 0.5)
    LEAN[0] = None
    platter = np.hypot((XX - 488) / 13, (YY - 180) / 3.6) <= 1
    s.lay(platter, "wood", 1.4, (0, 0.8, 0.6))
    s.lay(platter & ~move(platter, -1, 0), "wood", 0.3, (0, 0, 1))
    s.part([(481, 170), (491, 168), (496, 173), (495, 179), (482, 179)], "straw", 0.9, 3, smooth=False)
    s.lay(shape([(481, 170), (491, 168), (496, 173), (485, 174)], False), "wax", 0.5, (0, 0.2, 1))
    hand(s, 501, 181, "fair", 172, 0.8, 0.2, 0.6)
    s.who = HUMAN
    s.limb([(470, 184, 4.6), (472, 183, 4.6)], "linen", 0.4)
    hand(s, 474, 182, "brown", -4, 0.9, 0.2, 0.5)


# ---------------------------------------------------------------- the board

FAR_EDGE, NEAR_EDGE = 210, 251
ENDS = (28, 556)


def board(s, x0, x1, y0, y1, slant, seed, thick=9, planks=4, cap=True):
    """The table top: long planks, a cap at the end pinned with pegs, and its worn front edge."""
    k = np.clip((YY - y0) / (y1 - y0), 0, 1)
    a, b = x0 - slant * k, x1 + slant * k
    top = (YY >= y0) & (YY < y1) & (XX >= a) & (XX <= b)
    front = (YY >= y1) & (YY < y1 + thick) & (XX >= x0 - slant) & (XX <= x1 + slant)
    s.shadow(front, 0, 9, 1.6, 3)
    z = (y1 - y0) / planks
    pos = np.dstack([XX, 0 * XX + s.table, YY - BACK + s.table]).astype(float)
    grain = noise2(H, W, 1.3 + z / 14, 46, seed) + 0.5 * noise2(H, W, 1.2, 17, seed + 1)
    tone = np.zeros((H, W))
    row = np.clip(((YY - y0) / z).astype(int), 0, planks - 1)
    tone += np.array([0.1, -0.35, 0.3, -0.1, 0.25, -0.2])[row]
    tone += 0.8 * (grain > 0.42) - 0.8 * (grain < -0.45)
    seam = (YY - y0) - row * z
    tone[(seam < 1) & (row > 0)] = -2.4
    tone[(seam >= 1) & (seam < 2) & (row > 0)] += 0.8
    s.lay(top, "wood", tone, (0, 1, 0.1), pos)
    edge = 1.0 * (YY == y1) - 0.6 + 0.6 * (grain > 0.4) - 0.6 * (grain < -0.4) - 1.0 * (YY >= y1 + thick - 2)
    s.lay(front, "wood", edge, (0, 0.25, 0.97), pos)
    s.tone[top & (YY == y1 - 1)] += 1.2
    if cap:
        w = 13 + slant * 0.4
        for left in (True, False):
            band = top & ((XX < a + w) if left else (XX > b - w))
            up = noise2(H, W, 14, 2.4, seed + 5)
            s.tone[band] = (0.2 + 0.7 * (up > 0.4) - 0.7 * (up < -0.4))[band]
            line = top & (np.abs(XX - ((a + w) if left else (b - w))) < 0.7)
            s.tone[line] = -2.2
            s.tone[move(line, 0, 1) & top] += 0.7
            for i in range(3):
                y = y0 + (y1 - y0) * (0.2 + 0.3 * i)
                x = (x0 - slant * (0.2 + 0.3 * i) + w * 0.5) if left else (x1 + slant * (0.2 + 0.3 * i) - w * 0.5)
                peg = np.hypot(XX - x, (YY - y) * 1.4) < 1 + w / 16
                s.tone[peg] = 1.3
                s.tone[move(peg, 1, 0) & ~peg & top] = -1.6
    return top, front


def plate_at(s, x, y, r0=11, name="clay", food=None, seed=1):
    s.lift, s.ground = s.table, y
    q = np.hypot((XX - x) / r0, (YY - y) / (r0 * 0.4))
    m = q <= 1
    s.shadow(m, 1, 2, 1.4, 1)
    s.lay(m, name, 0.3, (0, 0.95, 0.3))
    s.tone[(q > 0.8) & m & (YY < y)] += 0.6
    s.tone[(q > 0.86) & m & (YY > y)] += 1.0
    s.tone[(q > 0.62) & (q < 0.76)] -= 0.8
    if food == "stew":
        s.lay(q < 0.62, "umber", 0.6 + 0.8 * (noise2(H, W, 2, 3, seed) > 0.2), (0, 1, 0.1))
        s.tone[(q < 0.62) & (noise2(H, W, 2, 3, seed + 1) > 0.5)] += 1.2
    elif food == "bones":
        s.ink([(x - 4, y), (x + 3, y + 1)], "linen", 0.6)
        s.ink([(x - 2, y - 1), (x + 4, y - 1)], "linen", 0.2)


def mug_at(s, x, y, name="wood", size=1.0):
    s.lift, s.ground = s.table, y
    w, h = 4.6 * size, 11 * size
    s.limb([(x + w, y - h + 2.5, 1), (x + w + 3.4 * size, y - h + 4, 1), (x + w + 3 * size, y - 4, 1), (x + w, y - 3, 1)], name, 0.4)
    s.part([(x - w, y - h), (x + w, y - h), (x + w, y - 1), (x + w * 0.6, y + 0.6), (x - w * 0.6, y + 0.6), (x - w, y - 1)], name, 0.3, 4 * size, smooth=False, cast=(2, 2, 1.3))
    s.lay(np.hypot((XX - x) / (w + 0.3), (YY - y + h) / 1.7) <= 1, name, 1.3, (0, 0.6, 0.8))
    s.lay(np.hypot((XX - x) / (w - 1), (YY - y + h) / 1) <= 1, "void", 1, (0, 1, 0))
    if name == "wood":
        s.ink([(x - w, y - h * 0.3), (x, y - h * 0.3 + 1), (x + w, y - h * 0.3)], "iron", 0.8)


# x, foot on the table, height of the wax
CANDLES = [(126, 229, 17), (232, 236, 11), (359, 221, 20), (466, 235, 13)]
LAMP = (307, 215)  # the foot of the flame in the lamplighter's lamp


def candle(s, x, y, tall, seed, size=1.0):
    """A dip in a saucer with a ring to hold it by; the wax has run."""
    s.lift, s.ground = s.table, y
    q = np.hypot((XX - x) / (8 * size), (YY - y) / (3.2 * size))
    s.shadow(q <= 1, 0, 2, 1.0, 1)
    if size < 2:
        s.limb([(x + 7 * size, y, size), (x + 11 * size, y - size, size), (x + 10 * size, y + 2 * size, size), (x + 7 * size, y + size, size)], "iron", 1.0)
    s.lay(q <= 1, "iron", 0.8, (0, 1, 0.2))
    s.tone[(q <= 1) & (q > 0.75) & (YY > y)] += 1.2
    w = 2.2 * size
    m = s.part([(x - w, y - tall), (x + w, y - tall), (x + w, y), (x - w, y)], "wax", 0.8, 3 * size, smooth=False)
    r = np.random.default_rng(seed)
    for side in (-1, 1):  # runs of wax
        n = tall * r.uniform(0.4, 0.8)
        s.limb([(x + side * w, y - tall + 1, 0.9 * size), (x + side * w * 1.1, y - tall + n, 1.2 * size)], "wax", 1.0 - (side > 0) * 0.8)
    s.fix[m & (YY <= y - tall + 2)] = rgb("ffe9b0")
    s.fix[m & (YY == round(y - tall + 3))] = rgb("f7c877")


def goods(s):
    """What twelve hungry people leave between them."""
    s.who = 0
    plate_at(s, 150, 236, 11, "clay", "stew", 3)
    plate_at(s, 206, 226, 11, "pewter", "bones")
    plate_at(s, 286, 236, 12, "clay", "stew", 5)
    plate_at(s, 390, 228, 11, "pewter", "stew", 7)
    plate_at(s, 440, 226, 10, "clay", "bones")
    plate_at(s, 532, 240, 12, "glaze")  # the one too many
    mug_at(s, 262, 240, "wood")
    mug_at(s, 415, 240, "wood")
    mug_at(s, 510, 236, "clay", 0.9)
    # A cut loaf, a cheese, three apples.
    s.ground = 244
    s.part([(320, 236), (326, 229), (342, 228), (352, 233), (353, 241), (346, 245), (324, 245)], "crust", 0.3, 8, cast=(1, 3, 1.4))
    s.lay(np.hypot((XX - 324) / 5, (YY - 238) / 6.4) <= 1, "wax", 0.4, (-0.5, 0.3, 0.8))
    for x in (334, 341):
        s.stroke([(x, 230), (x + 3, 236)], 1.4)
        s.stroke([(x + 1, 230), (x + 4, 236)], -0.9)
    s.ground = 243
    for x, y, n in ((174, 238, "wine"), (182, 241, "moss"), (178, 233, "wine")):
        s.part([(x - 4, y - 1), (x - 2, y - 4), (x, y - 3), (x + 2, y - 4), (x + 4, y - 1), (x + 3, y + 3), (x - 3, y + 3)], n, 0.8, 4, cast=(1, 2, 1.2))
        dot(s, x, y - 4, "wood", -1)
    for x, y in ((398, 238), (303, 243), (222, 246), (426, 233)):  # crumbs
        for dx, dy in ((0, 0), (3, 1), (5, -1)):
            dot(s, x + dx, y + dy, "crust", 1.6)


# ---------------------------------------------------------------- those with their backs to us


def bench(s):
    s.who, s.lift, s.ground = 0, 0, 350
    for x in (34, 236):
        timber(s, [(x, 306), (x + 9, 306), (x + 12, 354), (x + 1, 354)], 600 + x, 112, 1)
    timber(s, [(18, 299), (258, 299), (262, 306), (14, 306)], 601, 108, 3, "x", (0, 0.8, 0.3))
    timber(s, [(14, 306), (262, 306), (262, 313), (14, 313)], 602, 114, 2, "x")
    for x, y0, wide in ((398, 302, 24), (508, 286, 17)):
        for dx, lean in ((-wide + 5, -5), (wide - 5, 5), (0, 0)):
            s.limb([(x + dx, y0 + 4, 2.6), (x + dx + lean, 352, 2.4)], "wood", -0.3 + 0.3 * (lean > 0), cast=(5, 2, 1.0))
        s.part([(x - wide, y0 - 1), (x, y0 - 4), (x + wide, y0 - 1), (x + wide, y0 + 4), (x, y0 + 7), (x - wide, y0 + 4)], "wood", 0.6, 4)


def near(s, who, turn=0, x=0, shift=0, ground=348):
    s.who, s.lift, s.ground = who, 0, ground
    LEAN[0] = (x, 300, turn, shift)


def elf_back(s):
    """Silver plait down a long straight back; she has turned to listen."""
    near(s, ELF, 3, 72, -24)
    for x0, x1, k in ((58, 80, 0), (82, 60, 1)):  # ankles crossed under the bench
        s.limb([(x0, 300, 8), (x1, 334, 5.2)], "grey", -0.3 + 0.3 * k, cast=(3, 3, 1.0))
        d = 1 if x1 > 70 else -1
        s.part([(x1 - 5, 328), (x1 + 5, 328), (x1 + d * 3 + 6, 340), (x1 + d * 12, 347), (x1 + d * 3, 351), (x1 - d * 6, 348), (x1 - 6, 338)], "leather", 0.1, 5, [([(x1 - 6, 335), (x1 + 6, 335)], 1.2, -1.8)], cast=(4, 3, 1.3))
    f = Frame(72, 195, 28, 5, True)
    s.limb([(70, 206, 6), (69, 220, 8)], "pale", -0.4)
    body = [(56, 222), (70, 217), (86, 222), (94, 232), (94, 256), (90, 280), (94, 306), (88, 312), (52, 312), (45, 306), (50, 280), (46, 256), (47, 232)]
    folds = [([(60, 228), (62, 262), (56, 306)], 3, 3.4), ([(82, 230), (80, 262), (86, 306)], 3, 3.4), ([(70, 270), (68, 308)], 2.6, -3.4), ([(76, 268), (78, 306)], 2, -2.4)]
    s.part(body, "blue", 0.2, 16, folds, cast=(4, 6, 1.3))
    s.limb([(49, 274, 1.6), (70, 278, 1.6), (92, 274, 1.6)], "pewter", 0.4)
    s.limb([(90, 232, 7.4), (103, 254, 6.6), (112, 247, 5.4)], "blue", 0.4, [([(97, 236), (92, 252)], 1.8, -2.6), ([(107, 246), (100, 258)], 1.5, -2)], cast=(3, 4, 1.2))
    s.limb([(113, 246, 3), (118, 242, 2.6)], "pale", 0.3)
    hand(s, 118, 241, "pale", -22, 0.95, 0.4, 0.4)
    s.limb([(50, 232, 7.2), (38, 256, 6.4), (43, 266, 5.6)], "blue", 0.0, [([(33, 250), (46, 254)], 1.7, -2.4)], cast=(2, 4, 1.1))
    hand(s, 47, 269, "pale", 24, 0.95, 0.2)
    face(s, f, "pale", 0.95, "open", "smile", "grey")
    s.part(f([(-0.36, 0.26), (-0.3, 0.04), (-0.04, -0.08), (0.28, -0.04), (0.5, 0.16), (0.5, 0.5), (0.38, 0.82), (0.2, 0.92), (0.1, 0.78), (0.1, 0.5), (0.0, 0.32), (-0.18, 0.2)]), "silver", 0, 8, [(f([(-0.2, 0.06), (0.1, 0.16), (0.3, 0.6)]), 1.3, -2.4), (f([(0.1, 0), (0.36, 0.2), (0.36, 0.6)]), 1.3, 2)])
    ear(s, f, "pale", True, 0.08)
    plait(s, 65, 218, 0.4, 5.2, 9, "silver", 4.2, 0.1, "blue")


def dwarf_back(s):
    """As wide as the two beside him."""
    near(s, DWARF, 5, 195)
    for x in (178, 210):
        s.limb([(x, 304, 10), (x, 330, 8.4)], "umber", -0.4)
        s.part([(x - 9, 326), (x + 9, 326), (x + 11, 346), (x + 8, 352), (x - 9, 352), (x - 11, 344)], "leather", 0, 7, [([(x - 8, 334), (x + 8, 334)], 1.4, -2)], cast=(5, 3, 1.4))
    body = [(168, 236), (182, 228), (208, 228), (222, 236), (231, 254), (231, 284), (225, 312), (164, 312), (158, 284), (158, 254)]
    s.part(body, "umber", 0.2, 24, [([(195, 240), (195, 308)], 2.6, -2.6), ([(176, 244), (172, 300)], 3, 2.4), ([(214, 244), (218, 300)], 3, 2.4)], cast=(5, 6, 1.4))
    s.limb([(159, 286, 3), (195, 292, 3), (230, 286, 3)], "leather", 0.2)
    s.limb([(222, 244, 9), (240, 262, 8), (246, 250, 6.6)], "umber", 0.4, [([(230, 246), (226, 260)], 2, -2.8), ([(248, 254), (238, 264)], 1.6, -2)], cast=(3, 4, 1.2))
    s.limb([(247, 249, 6), (248, 246, 6)], "hide", 0.6)
    hand(s, 249, 243, "ruddy", -58, 1.05, 0.2, 0.3)
    s.limb([(168, 244, 9), (150, 262, 8), (150, 250, 6.4)], "umber", 0, [([(144, 256), (162, 258)], 2, -2.6)], cast=(2, 4, 1.1))
    s.limb([(150, 250, 5.8), (150, 247, 5.8)], "hide", 0.4)
    hand(s, 150, 245, "ruddy", -104, 1.0, 0.5, 0.4)
    # A sheepskin over the shoulders.
    s.part([(166, 236), (180, 225), (196, 222), (212, 225), (226, 236), (228, 248), (214, 256), (196, 258), (178, 256), (163, 248)], "wool", 0, 9, [([(180, 230), (174, 250)], 2, -2.2), ([(212, 230), (216, 250)], 2, -2.2)], tex=1.4, seed=41, cast=(1, 4, 1.2))
    f = Frame(199, 205, 29, 4, True)
    s.limb([(198, 216, 9), (197, 226, 11)], "ruddy", -0.6)
    # The hood of it lies in a thick roll round his neck.
    s.part([(181, 224), (188, 214), (200, 213), (213, 216), (219, 225), (213, 233), (199, 236), (185, 232)], "wool", 0.3, 8, [([(184, 226), (199, 230), (215, 226)], 2, -2.6)], tex=1.0, seed=43, cast=(0, 3, 1.0))
    face(s, f, "ruddy", 0.95, "glad", "smile", "silver", 0.08)
    beard = f([(-0.42, 0.7), (-0.26, 0.7), (-0.04, 0.6), (0.06, 0.44), (0.16, 0.6), (0.16, 0.94), (0.0, 1.2), (-0.26, 1.34), (-0.46, 1.2), (-0.56, 0.96)])
    s.part(beard, "silver", 0.1, 6, [(f([(-0.1, 0.74), (-0.3, 1.28)]), 1.3, 2.2), (f([(0.02, 0.7), (-0.1, 1.2)]), 1.2, -2.4)], cast=(1, 3, 1.0))
    s.part(f([(0.06, 0.44), (0.12, 0.26), (0.32, 0.16), (0.48, 0.3), (0.46, 0.6), (0.3, 0.86), (0.14, 0.84)]), "silver", -0.2, 6, [(f([(0.2, 0.3), (0.3, 0.7)]), 1.2, -2)], tex=0.8, seed=42)
    ear(s, f, "ruddy", False, 0.02)


def human_back(s):
    """Road coat, road boots, and the bag he sleeps on."""
    near(s, HUMAN, -6, 399)
    for x, k in ((388, -1), (412, 1)):
        s.limb([(x, 304, 9), (x + k * 6, 330, 6.6), (x + k * 6, 340, 6)], "umber", -0.5)
        s.part([(x + k * 6 - 7, 324), (x + k * 6 + 7, 324), (x + k * 6 + 8, 346), (x + k * 6 + 6, 352), (x + k * 6 - 6, 352), (x + k * 6 - 8, 346)], "leather", 0, 6, [([(x + k * 6 - 7, 336), (x + k * 6 + 7, 336)], 1.3, -2)], cast=(5, 3, 1.4))
    body = [(380, 224), (396, 218), (414, 222), (427, 232), (431, 256), (426, 282), (430, 314), (414, 320), (398, 316), (382, 320), (368, 314), (372, 282), (366, 256), (369, 234)]
    folds = [([(386, 232), (388, 270), (380, 316)], 3, 3.4), ([(413, 232), (410, 270), (418, 316)], 3, 3.4), ([(399, 284), (398, 316)], 2.6, -4.4), ([(405, 232), (404, 276)], 2.4, -2.4)]
    s.part(body, "slate", 0.2, 18, folds, cast=(5, 6, 1.4))
    s.limb([(373, 280, 2.2), (399, 284, 2.2), (426, 280, 2.2)], "leather", 0.3)
    tear = pose("tear")
    ax, ay = -2.5 * tear, -1.5 * tear
    if tear:  # what he has pulled off
        x, y = lean([(331 + ax, 239 + ay)])[0]
        s.part([(341, 242), (330, 235), (326, 241), (330, 248)], "wax", 0, 1, mask=np.hypot((XX - x) / (3 + tear), (YY - y) / 5) <= 1)
    s.limb([(372, 236, 8), (354, 256, 7), (346 + ax, 248 + ay, 5.8)], "slate", 0.3, [([(364, 232), (370, 250)], 2, -2.8), ([(350, 246), (360, 258)], 1.5, -2)], cast=(2, 4, 1.2))
    s.limb([(345 + ax, 247 + ay, 3.2), (341 + ax, 243 + ay, 2.8)], "fair", 0.3)
    hand(s, 341 + ax, 242 + ay, "fair", 204, 0.95, 0.5, 0.4)
    s.limb([(425, 238, 8), (438, 260, 7), (434, 252, 6)], "slate", 0.1, [([(430, 252), (446, 256)], 1.8, -2.6)], cast=(2, 4, 1.2))
    f = Frame(397, 200, 28, -6)
    s.limb([(399, 211, 6.6), (400, 220, 8)], "fair", -0.5)
    s.part([(379, 224), (388, 214), (402, 211), (415, 217), (420, 231), (400, 238), (382, 236)], "wine", 0.1, 6, [([(384, 230), (400, 232), (416, 228)], 1.6, -2.4)], cast=(0, 3, 0.9))
    s.part([(376, 230), (383, 226), (426, 280), (420, 285)], "leather", 0.5, 3, smooth=False, cast=(1, 2, 0.9))
    face(s, f, "fair", 0.95, "open", "talk", "chestnut")
    s.part(f([(-0.36, 0.28), (-0.32, 0.04), (-0.06, -0.1), (0.28, -0.06), (0.5, 0.16), (0.5, 0.52), (0.36, 0.82), (0.22, 0.86), (0.14, 0.66), (0.12, 0.42), (-0.02, 0.36), (-0.14, 0.2)]), "chestnut", 0.2, 8, [(f([(-0.2, 0.06), (0.14, 0.12), (0.38, 0.5)]), 1.3, -2.4), (f([(0.04, 0), (0.34, 0.12), (0.44, 0.44)]), 1.3, 2)])
    ear(s, f, "fair", False, 0.08)
    # The satchel, with a letter's corner out of it.
    s.part([(425, 273), (441, 277), (439, 288), (423, 284)], "linen", 0.8, 1, smooth=False)
    s.part([(414, 282), (444, 284), (447, 312), (440, 318), (416, 316), (411, 308)], "leather", 0.1, 8, cast=(5, 5, 1.5))
    s.part([(413, 281), (445, 283), (446, 298), (430, 304), (412, 297)], "leather", 0.7, 5, cast=(0, 3, 1.2))
    s.part([(426, 298), (433, 299), (432, 308), (426, 307)], "ochre", 1.0, 2, smooth=False)


def brimmer_back(s):
    """His feet do not reach the floor and have never missed it."""
    near(s, BRIMMER, 0, 507)
    for x, k in ((500, -1), (515, 1)):
        s.limb([(x, 288, 6.6), (x + k, 306, 5.4)], "umber", 0, cast=(3, 3, 1.0))
        s.limb([(x + k, 306, 3.4), (x + k * 2, 316, 3)], "tan", 0.3)
        s.part([(x + k * 2 - 4, 313), (x + k * 2 + 4, 313), (x + k * 3 + 5, 322), (x + k * 3, 326), (x + k * 3 - 5, 322)], "tan", 0.5, 4, cast=(3, 3, 1.0))
    s.limb([(503, 221, 5), (505, 230, 7)], "tan", -0.6)
    body = [(492, 232), (505, 227), (519, 232), (527, 244), (528, 266), (524, 286), (508, 291), (490, 287), (486, 266), (485, 244)]
    s.part(body, "moss", 0.3, 16, [([(507, 236), (507, 286)], 2.4, -2.8), ([(495, 240), (493, 280)], 2.4, 2.4), ([(518, 240), (521, 280)], 2.4, 2.4)], cast=(5, 6, 1.4))
    for x in (497, 516):  # braces
        s.limb([(x, 230, 1.4), (507 + (x - 507) * 0.7, 284, 1.4)], "wine", 0.4)
    s.limb([(489, 242, 6.4), (478, 256, 5.6), (480, 246, 4.8)], "moss", 0.5, [([(474, 250), (486, 252)], 1.5, -2.2)], cast=(2, 4, 1.1))
    s.limb([(480, 245, 2.6), (481, 241, 2.4)], "tan", 0.4)
    hand(s, 481, 240, "tan", -70, 0.85, 0.3, 0.5)
    s.limb([(523, 242, 6.4), (536, 256, 5.6), (538, 248, 4.8)], "moss", 0.2, [([(530, 252), (542, 252)], 1.5, -2.2)], cast=(3, 4, 1.1))
    f = Frame(503, 212, 25, -4)
    s.part(f([(-0.44, 0.4), (0.44, 0.4), (0.44, 0.74), (0.26, 0.96), (0, 1.0), (-0.26, 0.96), (-0.44, 0.74)]), "dark", 0, 8, tex=1.4, seed=51)
    s.part(f([(-0.42, 0.5), (-0.54, 0.5), (-0.52, 0.7), (-0.4, 0.72)]), "tan", 0.4, 2)
    s.part(f([(0.42, 0.5), (0.54, 0.5), (0.52, 0.7), (0.4, 0.72)]), "tan", 0.2, 2)
    straw_hat(s, 503, 202, 27, -4, 0.2, "back")


def brimmer_dish(s):
    """The house's own: she comes in with the pie, and it is heavy."""
    s.who, s.lift, s.ground = BRIMMER, 0, 338
    LEAN[0] = (594, 334, 0.8 * pose("weight"), 0)
    for x, y, k in ((602, 330, 0), (586, 336, 1)):
        s.limb([(x, 316, 4), (x - 2, y - 2, 3)], "fair", 0.1)
        s.part([(x - 12, y - 1), (x - 7, y - 5), (x + 1, y - 6), (x + 3, y), (x, y + 3), (x - 10, y + 3)], "fair", 0.4, 3.5, cast=(5, 2, 1.4))
        s.stroke([(x - 11, y + 1), (x - 8, y - 1)], -1.2)
    skirt = [(586, 268), (604, 266), (612, 274), (616, 298), (620, 322), (606, 328), (590, 326), (576, 328), (572, 320), (578, 296), (581, 276)]
    folds = [([(592, 272), (586, 300), (580, 324)], 2.6, 3.6), ([(604, 272), (610, 300), (613, 324)], 2.6, 3.4), ([(598, 276), (597, 324)], 2.4, -4), ([(586, 280), (578, 314)], 2, -2)]
    s.part(skirt, "rust", 0.1, 14, folds, cast=(7, 3, 1.3))
    body = [(584, 228), (597, 223), (609, 228), (616, 242), (613, 262), (607, 272), (588, 272), (581, 260), (580, 240)]
    s.part(body, "linen", -0.1, 12, [([(602, 232), (604, 266)], 2.2, 2.4)], cast=(6, 2, 1.1))
    s.part([(586, 230), (592, 226), (596, 240), (606, 227), (612, 232), (612, 260), (606, 271), (589, 271), (584, 258)], "umber", 0.2, 10, [([(596, 242), (596, 268)], 1.6, -2.4)])
    apron = [(582, 268), (594, 270), (597, 290), (594, 316), (578, 314), (578, 290)]
    s.part(apron, "linen", 0.3, 7, [([(586, 272), (583, 312)], 2, -2.6), ([(592, 274), (590, 312)], 1.8, 2)])
    f = Frame(596, 209, 24, -5)
    s.limb([(598, 218, 4.6), (599, 227, 6)], "fair", -0.4)
    s.part(f([(0.1, 0.3), (0.4, 0.24), (0.56, 0.5), (0.5, 0.86), (0.24, 0.94), (0.1, 0.7)]), "ginger", 0, 5, tex=0.8, seed=61)
    face(s, f, "fair", 0.6, "open", "smile", None, 0.02, broad=1.08)
    s.part(f([(-0.4, 0.44), (-0.4, 0.2), (0, 0.06), (0.4, 0.2), (0.48, 0.6), (0.34, 0.7), (0.28, 0.44), (0.08, 0.28), (-0.14, 0.3)]), "ginger", 0.4, 4, [(f([(0.2, 0.2), (0.38, 0.6)]), 1.1, -1.6)])
    straw_hat(s, 597, 198, 27, -5, 0.2)
    # Two cloths, two hands, one pie with steam at the vents.
    s.limb([(610, 236, 6), (606, 254, 5.6), (588, 256, 4.8)], "linen", 0.3, [([(600, 250), (613, 254)], 1.5, -2.2), ([(596, 250), (598, 262)], 1.3, -1.8)], cast=(1, 4, 1.2))
    dish = [(546, 246), (586, 246), (580, 258), (552, 258)]
    s.part(dish, "clay", 0.2, 6, smooth=False, cast=(3, 6, 1.2))
    s.stroke([(550, 252), (582, 252)], 1.0)
    pie = [(545, 247), (549, 240), (558, 236), (568, 235), (578, 238), (586, 243), (587, 248), (576, 250), (556, 250)]
    s.part(pie, "crust", 0.9, 8)
    for x in range(547, 587, 4):  # the crimped rim
        dot(s, x, 247, "crust", 2.2)
        dot(s, x + 1, 248, "crust", -0.8)
    for x, y in ((560, 241), (567, 239), (574, 241)):
        s.ink([(x, y), (x + 2, y + 2)], "umber", -1.4)
    hand(s, 586, 256, "fair", 186, 0.85, 0.2, 0.5)


# ---------------------------------------------------------------- light

REACH = 56


def shade(s, step=0.0, only=None):
    """Light the hall by its candles; step lifts the people numbered `only`."""
    n, p = s.nrm, s.pos
    flames = [(x, TABLE + tall + 6, y - BACK + TABLE) for x, y, tall in CANDLES] + [(LAMP[0], TABLE + 14, 224 - BACK + TABLE)]
    glow = np.zeros((H, W))
    for spot in flames:
        lit = toward(p, spot, REACH, 0.38, n)
        glow += lit * (0.95 if spot[0] != LAMP[0] else 0.6)
    glow = glow / (1 + 0.18 * glow)
    under = smoothstep(TABLE - 2, TABLE - 26, p[:, :, 1]) * smoothstep(600, 540, XX)
    glow = glow * (1 - 0.85 * under) * (1 - 0.75 * s.sunless)
    # A hearth out of the picture, behind our right shoulder, keeps the near backs from black.
    hearth = 0.52 * toward(p, (560, 90, 330), 260, 0.3, n) * (1 - 0.5 * s.sunless)
    room = 0.1 + 0.05 * n[:, :, 1] + 0.04 * n[:, :, 2]
    room = room * np.interp(YY, [0, 60, 200, 300, 360], [0.6, 0.95, 1.0, 0.9, 0.6])
    total = (glow + hearth + room) * (1 - 0.2 * s.dull)
    skin = 0.55 * np.isin(s.mat, [NAMES[k] for k in SKINS]) * (s.own > 0)
    level = skin + 7.6 * np.power(np.maximum(total, 0), 0.62) - 0.3 + s.tone + 0.12 * noise2(H, W, 7, 11, 640)
    hue = (glow * 1.3 + hearth * 0.9) / (total + 0.02) * 3.4 + 0.3 + 0.2 * noise2(H, W, 6, 9, 641)
    if only is not None:
        level, hue = level + step * (s.own == only), hue + 0.8 * (s.own == only)
    idx = np.clip(np.floor(level), 0, STEPS - 1).astype(int)
    idx = clean(idx, s.own == 0, 2)
    out = np.array(RAMPS)[s.mat, np.clip(np.floor(hue), 0, 4).astype(int), idx]
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- flames

# Half width, height, lean and curl of the three shapes one flame takes.
TONGUES = [(2.1, 11, 0.4, 0.3), (1.9, 12.6, -0.9, 0.5), (2.3, 9.6, 1.0, -0.4)]


def flame(x, y, k, size=1.0):
    """Colours of one flame standing on (x, y); clear where there is none."""
    wide, tall, lean, curl = TONGUES[k]
    wide, tall, lean = wide * size, tall * size, lean * size
    t = np.clip((y - YY) / tall, 0, 1)
    mid = x + lean * t**1.4 + curl * size * np.sin(t * 5)
    w = wide * np.sin(np.pi * np.clip(t * 0.86 + 0.14, 0, 1)) ** 0.8 * (1.12 - 0.42 * t)
    body = np.where((YY <= y) & (YY > y - tall), 1 - np.abs(XX - mid) / np.maximum(0.42, w + 0.45), -1)
    out = np.zeros((H, W, 4), np.uint8)
    heat = body * (1.1 - 0.5 * np.abs(t - 0.35))
    for edge, c in ((0.0, "e0701f"), (0.24, "f7a02f"), (0.44, "ffcb5c"), (0.68, "fff0b8")):
        out[heat > edge] = (*rgb(c), 255)
    wick = (np.abs(XX - x) <= 0.5 * size) & (YY <= y) & (YY > y - 2.4 * size)
    out[wick] = (*rgb("5a2f2a"), 255)
    return out


def flames(pic, k, places):
    out = pic.copy()
    for x, y, size in places:
        f = flame(x, y, k, size)
        out[f[:, :, 3] > 0] = f[f[:, :, 3] > 0][:, :3]
    return out


def flame_strip(pic, places, path, pad=1):
    """Rows are flames, columns are frames. Only pixels that change in some frame are solid."""
    w = 2 * max(math.ceil(5 * size) for *_, size in places) + 1
    h = max(math.ceil(14 * size) for *_, size in places) + 2
    sheet = np.zeros((h * len(places), w * 3, 4), np.uint8)
    spots = []
    for i, (x, y, size) in enumerate(places):
        x0, y0 = round(x) - w // 2, round(y) - h + 2
        every = np.any([flame(x, y, k, size)[:, :, 3] > 0 for k in range(3)], 0)
        inside = every[y0 : y0 + h, x0 : x0 + w]
        assert inside.sum() == every.sum(), "a flame reaches past its cell"
        for k in range(3):
            cell = np.zeros((h, w, 4), np.uint8)
            cell[inside, :3] = flames(pic, k, [(x, y, size)])[y0 : y0 + h, x0 : x0 + w][inside]
            cell[inside, 3] = 255
            sheet[i * h : (i + 1) * h, k * w : (k + 1) * w] = cell
        spots.append({"row": i, "x": int(x0), "y": int(y0), "flame": [round(x), round(y)]})
    Image.fromarray(sheet).save(path)
    return {"file": path.name, "cell": [int(w), int(h)], "frames": 3, "places": spots}


PLACES = [(x, y - tall, 1.0) for x, y, tall in CANDLES] + [(*LAMP, 0.85)]

# ---------------------------------------------------------------- the whole picture


def paint(**moved):
    POSE.clear()
    POSE.update(moved)
    LEAN[0] = None
    s = Scene()
    draw_wall(s)
    draw_floor(s)
    for who in (elf_water, elf_seated, dwarf_laughing, dwarf_lamplighter, human_bread, human_post, brimmer_girl):
        who(s)
    s.who, LEAN[0] = 0, None
    legs(s)
    board(s, *ENDS, FAR_EDGE, NEAR_EDGE, 10, 620)
    goods(s)
    for i, (x, y, tall) in enumerate(CANDLES):
        s.who = 0
        candle(s, x, y, tall, 630 + i)
    for who in (elf_cup, elf_pail, elf_pour, dwarf_fist, dwarf_lamp, human_bread_arm, human_post_arms, brimmer_girl_arms):
        who(s)
    LEAN[0] = None
    bench(s)
    for who in (elf_back, dwarf_back, human_back, brimmer_back, brimmer_dish):
        who(s)
    return s


def legs(s):
    """Under the board: the far bench, everybody's boots, and the trestles."""
    dark = shape([(18, 252), (566, 252), (590, 292), (560, 326), (10, 326)], False) & (s.mat == NAMES["flag"])
    s.dull = np.where(dark, np.maximum(s.dull, 2.0 * smoothstep(332, 300, YY)), s.dull)
    s.tone[dark] -= 0.9 * smoothstep(328, 296, YY)[dark]
    s.lift, s.ground = 0, 278
    s.lay((YY >= 250) & (YY < 262) & (XX > 60) & (XX < 540), "wood", -1.5, (0, 0.2, 1))
    for i, (x, name) in enumerate(((92, "teal"), (108, "teal"), (168, "moss"), (190, "umber"), (238, "leather"), (262, "leather"), (294, "umber"), (316, "leather"), (372, "rust"), (386, "rust"), (430, "umber"), (456, "umber"))):
        y = 288 + (i * 5) % 7
        s.limb([(x, 250, 7), (x + (i % 3 - 1) * 3, y - 6, 5)], name, -1.0)
        s.part([(x - 6, y - 8), (x + 6, y - 8), (x + 8, y), (x + 5, y + 3), (x - 6, y + 3), (x - 8, y)], "leather", -0.8, 5, cast=(4, 3, 1.0))
    s.ground = 330
    for x in (62, 520):
        timber(s, [(x, 256), (x + 15, 256), (x + 13, 332), (x + 2, 332)], 610 + x, 90, 2, cast=(5, 3, 1.2))
    timber(s, [(74, 302), (522, 302), (522, 312), (74, 312)], 611, 80, 1, "x")


# Movement, how many cells, and whose it is.
MOVES = {"stream": (3, "elves"), "blink": (2, "elves"), "mug": (2, "dwarves"), "nod": (3, "dwarves"), "turn": (3, "humans"), "tear": (3, "humans"), "weight": (3, "brimmers")}
DIM = (0.22, (14, 10, 22))  # how the film darkens the room while one people is named


def movement(name, still, bare, lit):
    """A strip of two rows: as in the picture, and as in the lit look of its group."""
    count, group = MOVES[name]
    who = GROUPS[group]
    owns, plain, bright = [still.own == who], [bare], [lit]
    for k in range(1, count):
        s = paint(**{name: k})
        owns.append(s.own == who)
        plain.append(shade(s))
        bright.append(shade(s, 1.6, who))
    m = np.any([(c != bare).any(2) for c in plain] + [o != owns[0] for o in owns], 0)
    for k in range(3):  # the flames are laid last and keep their own pixels
        m &= ~np.any([flame(x, y, k, size)[:, :, 3] > 0 for x, y, size in PLACES], 0)
    ys, xs = np.nonzero(m)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rows = [[], []]
    for own, a, b in zip(owns, plain, bright):
        dark = np.round(a * (1 - DIM[0]) + np.array(DIM[1]) * DIM[0]).astype(np.uint8)
        for row, c in zip(rows, (a, np.where(own[:, :, None], b, dark))):
            cell = np.dstack([c, np.where(m, 255, 0).astype(np.uint8)])
            cell[~m] = 0
            row.append(cell[y0:y1, x0:x1])
    file = f"four-shares-{name}.png"
    Image.fromarray(np.concatenate([np.concatenate(row, 1) for row in rows], 0)).save(OUT / file)
    return {"file": file, "group": group, "cell": [int(x1 - x0), int(y1 - y0)], "cells": count, "rows": 2, "x": int(x0), "y": int(y0)}


GROUPS = {"elves": ELF, "dwarves": DWARF, "humans": HUMAN, "brimmers": BRIMMER}


def main():
    names = ["four-shares.png", "four-shares-candles.png", "four-shares.json"] + [f"four-shares-{g}.png" for g in (*GROUPS, *MOVES)]
    draft = "--draft" in sys.argv
    if not draft and any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    s = paint()
    bare = shade(s)
    pic = flames(bare, 0, PLACES)
    if draft:
        Image.fromarray(pic).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    Image.fromarray(pic).save(OUT / "four-shares.png")
    info = {"picture": "four-shares.png", "note": "Paste each cell at its x and y. Clear pixels leave the picture as it is. Order: the picture, row 0 of every movement, the darkening, the named group's picture, row 1 of that group's movements at the same strength, the flames."}
    info["groups"], lights = {}, {}
    for g, k in GROUPS.items():
        lit = shade(s, 1.6, k)
        lights[g] = lit
        m = s.own == k
        flat = np.dstack([lit, np.where(m, 255, 0).astype(np.uint8)])
        flat[~m] = 0
        Image.fromarray(flat).save(OUT / f"four-shares-{g}.png")
        ys, xs = np.nonzero(m)
        info["groups"][g] = {"file": f"four-shares-{g}.png", "x": 0, "y": 0, "box": [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]}
    info["moves"] = {name: movement(name, s, bare, lights[g]) for name, (_, g) in MOVES.items()}
    info["candles"] = flame_strip(bare, PLACES, OUT / "four-shares-candles.png")
    (OUT / "four-shares.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()

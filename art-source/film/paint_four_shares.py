"""Paint shot `four-shares` of the story film (note 151): the hall's long table, full.

Writes art/film/four-shares.png (640x360), one overlay for each of the four peoples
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
OUT = ROOT / "art" / "film"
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
    "blue": "4a5f8c", "straw": "c9a45c", "check": "a8794c", "hide": "9a7350", "black": "433a42", "pewter": "9aa3b0", "crust": "b9743a", "wax": "e9d9b0", "clay": "a8603f",
}
HAIRS = {"chestnut": "7a4426", "dark": "4a3030", "silver": "c9c2b8", "blond": "cba25a", "ginger": "c26a30", "crow": "3b3140"}
for _k, _v in {**SKINS, **CLOTHS, **HAIRS}.items():
    material(_k, cloth_ramp(_v), 0.14 if _k in SKINS else 0.28)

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
        best = np.full((H, W), -9.0)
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


def trace(pts):
    seen = []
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
    pts = curve(pts) if smooth else pts
    im = Image.new("L", (W * 4, H * 4))
    ImageDraw.Draw(im).polygon([(x * 4 + 2, y * 4 + 2) for x, y in pts], fill=1)
    return np.array(im).reshape(H, 4, W, 4).sum((1, 3)) >= 8


def ridge(pts, wide, amp):
    """A fold along a line, dying away toward its far end."""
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



#PEOPLE#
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



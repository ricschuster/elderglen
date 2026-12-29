"""Tools shared by the two Evenglade pictures of the story film (note 151).

Figures, folds, faces and hands are drawn as in paint_kitchen.py and paint_four_shares.py:
every pixel is a material and a tone on that material's ramp, with a facing and a place, and
light moves it along the ramp. New here is living wood: trunks, roots and boughs whose bark
runs along their length (`wood`), moss, ferns and leaves.
"""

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
from title_common import clean, rgb, smooth  # noqa: E402
from title_common import noise2 as raw_noise2  # noqa: E402

noise2 = lru_cache(400)(raw_noise2)
OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
EVERY = np.ones((H, W), bool)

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
    "blue": "4a5f8c", "straw": "c9a45c", "check": "a8794c", "hide": "9a7350", "black": "433a42", "pewter": "9aa3b0", "crust": "b9743a", "wax": "e9d9b0", "clay": "a8603f", "copper": "c06f3c", "bark": "7a5f4c", "turf": "5f7a45", "fern": "6c8f4a", "leaf": "7c8a3c", "gold": "d09a3c", "earth": "87684e", "sap": "a8784c",
}
HAIRS = {"chestnut": "7a4426", "dark": "4a3030", "silver": "c9c2b8", "blond": "cba25a", "ginger": "c26a30", "crow": "3b3140"}
for _k, _v in {**SKINS, **CLOTHS, **HAIRS}.items():
    material(_k, cloth_ramp(_v), 0.14 if _k in SKINS else 0.28)

# A coat whose lit steps stay rust: paler ones look like skin.
material("coat", [*cloth_ramp("a04c26")[:6], rgb("a9562b"), rgb("b66532"), rgb("c1763e")], 0.28)

# ---------------------------------------------------------------- the picture's layers


class Scene:
    """What stands at each pixel: material, tone, facing, place in the room, whose it is."""

    def __init__(self, back):
        self.back = back  # the row where the floor meets the back wall
        self.fog = np.zeros((H, W))
        self.mat = np.zeros((H, W), int)
        self.tone = np.zeros((H, W))
        self.nrm = np.dstack([np.zeros((H, W)), np.zeros((H, W)), np.ones((H, W))])
        self.pos = np.dstack([XX, back - YY, np.zeros((H, W))]).astype(float)
        self.sunless = np.zeros((H, W))
        self.dull = np.zeros((H, W))
        self.own = np.zeros((H, W), int)
        self.fix = np.full((H, W, 3), -1.0)
        self.who = 0
        self.ground = back
        self.haze = 0.0  # how much mist lies before the thing now painted
        self.lift = 0  # how high the thing now painted stands over the floor

    # ---- basics

    def lay(self, m, name, tone, nrm, pos=None):
        self.mat[m] = NAMES[name]
        self.tone[m] = np.broadcast_to(tone, (H, W))[m]
        self.nrm[m] = nrm[m] if isinstance(nrm, np.ndarray) and nrm.ndim == 3 else nrm
        if pos is None:
            up = self.lift + self.ground - YY
            pos = np.dstack([XX, up, np.full((H, W), self.ground - self.back + self.lift)])
        self.pos[m] = pos[m]
        self.sunless[m] = 0
        self.dull[m] = 0
        self.own[m] = self.who
        self.fix[m] = -1
        self.fog[m] = self.haze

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


def borrow(s, mask, names, z=0.0, up=(0.0, 0.0, 1.0)):
    """Bring what the doorstep's brushes have painted into this room."""
    f = door.face
    n = np.dstack([f[:, :, 0] * 0.75, -f[:, :, 1] * 0.75, np.ones((H, W))]) + np.array(up) - (0, 0, 1)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    cx, cy = door.cell[:, :, 0] * 0.6 + XX * 0.4, door.cell[:, :, 1] * 0.6 + YY * 0.4
    pos = np.dstack([cx, s.back - cy, np.full((H, W), z)])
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


def timber(s, pts, seed, z, tone=2, along="y", up=(0.0, 0.0, 1.0), cast=None):
    """One hewn beam of the hall, standing z out from the back wall."""
    if cast:
        s.shadow(shape(pts, False), *cast)
    door.beam(pts, seed, tone, along)
    borrow(s, EVERY, HOUSE, z, up)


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
    k = m & (np.hypot((XX - cx) / 1.25, YY - cy) < f.size * 0.066)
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
        n = wide + 2
        for dx in range(n):
            dot(s, x + dx - n // 2, y + (0 if 0 < dx < n - 1 else 1), "dark", -2.6, True)
        return
    if mood == "down":
        for dx in range(wide):
            dot(s, x + dx - wide // 2, y + (1 if 0 < dx < wide - 1 else 0), "dark", -2.2, True)
        return
    for dx in range(wide):
        dot(s, x + dx - wide // 2, y, "dark", -2.4, True)
        dot(s, x + dx - wide // 2, y + 1, "linen", -0.4, True)
    for dy in (1, 2) if wide > 2 else (1,):
        dot(s, x + (way if wide > 2 else 0), y + dy, "dark", -3, True)
    if wide > 2:
        dot(s, x, y + 1, "dark", -2.6, True)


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
    s.ink(f([(far - 0.08, 0.32), (far, 0.27), (far + 0.07, 0.29)]), brow, -0.3)
    s.ink(f([(near - 0.08, 0.29), (near + 0.02, 0.27), (near + 0.12, 0.33)]), brow, -0.3)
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


def plait(s, x, y, dx, dy, n, name, w=3.4, tone=0.3, ring="wine"):
    for k in range(n):
        px, py, a = x + dx * k + (0.9 if k % 2 else -0.9), y + dy * k, w - k * 0.22
        s.part([(px - a, py), (px, py - a * 0.8), (px + a, py), (px + a * 0.4, py + a), (px - a * 0.4, py + a)], name, tone - (k % 2) * 0.6, 3, cast=(1, 2, 0.6))
    s.limb([(px - 1.6, py + a, 1.2), (px + 1.6, py + a, 1.2)], ring, 0.8)
    s.limb([(px, py + a + 2, 1.7), (px, py + a + 5, 0.8)], name, tone)


# ---------------------------------------------------------------- living wood


def vnoise(u, v, seed):
    """Smooth value noise in -1..1 at any places u, v."""
    grid = np.random.default_rng(seed).uniform(-1, 1, (64, 64))
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = smooth(u - i), smooth(v - j)
    g = lambda p, q: grid[p % 64, q % 64]  # noqa: E731
    return (g(i, j) * (1 - b) + g(i, j + 1) * b) * (1 - a) + (g(i + 1, j) * (1 - b) + g(i + 1, j + 1) * b) * a


def spline(pts, steps=7):
    """An open smooth line through points of any measure."""
    p = np.array([pts[0], *pts, pts[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for t in np.arange(steps) / steps:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.array([*out, p[-2]])


def wood(s, pts, name="bark", tone=0.0, seed=1, long=26.0, wide=4.2, deep=1.0, rough=0.05, cast=None, only=None, furrow=0.13):
    """A trunk, root or bough along points of (x, y, radius); its furrows run with it."""
    line = spline(pts)
    q, v, a, rad = np.full((H, W), -9.0), np.zeros((H, W)), np.zeros((H, W)), np.ones((H, W))
    px, py = np.zeros((H, W)), np.zeros((H, W))
    run = 0.0
    for (ax, ay, ar), (bx, by, br) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        n = math.hypot(dx, dy) + 1e-6
        x0, x1 = int(max(0, min(ax - ar, bx - br) - 9)), int(min(W, max(ax + ar, bx + br) + 9))
        y0, y1 = int(max(0, min(ay - ar, by - br) - 9)), int(min(H, max(ay + ar, by + br) + 9))
        if x0 >= x1 or y0 >= y1:
            run += n
            continue
        k = np.s_[y0:y1, x0:x1]
        t = np.clip(((XX[k] - ax) * dx + (YY[k] - ay) * dy) / (n * n), 0, 1)
        off = ((XX[k] - ax) * dy - (YY[k] - ay) * dx) / n  # signed, across the wood
        far = np.hypot(XX[k] - ax - dx * t, YY[k] - ay - dy * t)
        along = run + t * n
        r = (ar + (br - ar) * t) * (1 + rough * vnoise(along / 11, np.sign(off) * 3 + 9, seed + 7))
        r = r + 0.5 * vnoise(along / 4, np.sign(off) * 3 + 9, seed + 8)
        w = 1 - far / np.maximum(r, 0.4)
        best = w > q[k]
        for arr, val in ((q, w), (v, np.sign(off) * np.minimum(far / np.maximum(r, 0.4), 1)), (a, along), (rad, r), (px, dy / n + 0 * r), (py, -dx / n + 0 * r)):
            arr[k] = np.where(best, val, arr[k])
        run += n
    m = q > 0
    if only is not None:
        m &= only
    if not m.any():
        return m
    if cast:
        s.shadow(m, *cast)
    turn = np.arcsin(np.clip(v, -1, 1))
    across = turn * np.maximum(rad, 1)
    bend = 1.1 * vnoise(a / long * 1.3, across / 17 + 5, seed + 1)
    n1 = vnoise(a / long, across / wide + bend + 20, seed + 2)
    n2 = vnoise(a / long * 2.3, across / wide * 1.9 + bend + 40, seed + 3)
    plate = vnoise(a / long * 1.7 + 9, across / wide * 0.9 + bend + 60, seed + 4)
    groove = np.exp(-((n1 / furrow) ** 2)) + 0.45 * np.exp(-((n2 / furrow) ** 2))
    h = np.where(m, -groove * deep * 1.5 + plate * 0.8 * deep, 0)
    gy, gx = np.gradient(blur(h, 0.6))
    out = np.sqrt(np.clip(1 - v * v, 0.03, 1))
    nx, up = px * v - gx * 0.75, -(py * v) + gy * 0.75
    ln = np.sqrt(nx * nx + up * up + out * out)
    nx, up, out = nx / ln, up / ln, out / ln
    nrm = np.dstack([nx, up * 0.94 + out * 0.3, out * 0.94 - up * 0.3])
    t = tone - 1.5 * deep * np.clip(groove - 0.35, 0, 1) + 0.45 * deep * np.sign(plate) * (np.abs(plate) > 0.3)
    s.lay(m, name, t, nrm)
    s.along, s.across = a, across
    return m


def moss(s, m, seed, much=0.0, name="turf", tone=0.2):
    """Moss lies where wood looks upward, in cushions with a lit rim."""
    lie = s.nrm[:, :, 1] * 1.15 + 0.62 * noise2(H, W, 9, 12, seed) + 0.34 * noise2(H, W, 3, 4, seed + 1)
    k = m & (lie > 1.02 - much)
    k = k & (move(k, 1, 0) | move(k, -1, 0)) & (move(k, 0, 1) | move(k, 0, -1))
    fuzz = noise2(H, W, 1.7, 2.1, seed + 2)
    t = tone + 0.6 * (fuzz > 0.3) - 0.7 * (fuzz < -0.35)
    t = np.where(k & ~move(k, 1, 0), t + 0.7, t)
    t = np.where(k & ~move(k, -1, 0), t - 1.2, t)
    s.mat[k], s.tone[k] = NAMES[name], t[k]
    return k


def fern(s, x, y, size, seed, tone=0.0, name="fern", n=7):
    """Fronds that rise from one root and bow over, each with its leaflets."""
    r = np.random.default_rng(seed)
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    for i in order:
        side = (i - (n - 1) / 2) / ((n - 1) / 2)
        reach = size * (0.35 + 0.65 * abs(side)) * r.uniform(0.85, 1.1) * (1 if side >= 0 else -1)
        high = size * (1.0 - 0.45 * abs(side)) * r.uniform(0.85, 1.1)
        t0 = tone + r.choice([-0.7, 0, 0.5])
        q = [(x + reach * t * (0.6 + 0.4 * t), y - high * (1.75 * t - (0.75 + 0.35 * abs(side)) * t * t)) for t in np.linspace(0, 1, 14)]
        line = trace(q)
        for k, (u, w) in enumerate(line):
            f = k / len(line)
            leaf = max(0, round(size * 0.17 * math.sin(math.pi * min(1, f * 0.85 + 0.2)) ** 0.8)) if f > 0.15 else 0
            _spot(s, u, w, name, t0 - 0.8)
            if k % 2 == 0:
                steep = abs(q[-1][0] - x) < size * 0.4
                for d in range(1, leaf + 1):
                    if steep:
                        _spot(s, u - d, w + d // 2, name, t0 + 0.5)
                        _spot(s, u + d, w + d // 2, name, t0 - 0.3)
                    else:
                        _spot(s, u, w - d, name, t0 + 0.7)
                        _spot(s, u - (d // 2) * (1 if reach > 0 else -1), w + d, name, t0 - 0.6)


def _spot(s, x, y, name, tone, up=(0, 0.6, 0.8)):
    x, y = round(x), round(y)
    if 0 <= x < W and 0 <= y < H:
        s.mat[y, x], s.tone[y, x], s.fix[y, x], s.nrm[y, x], s.own[y, x], s.fog[y, x] = NAMES[name], tone, -1, up, s.who, s.haze
        g = s.ground + s.lift
        s.pos[y, x] = (x, g - y, s.ground - s.back)
        s.dull[y, x] *= 0.5


LEAVES = ["11 11", "110 011", "011 110", "111 010", "010 111", "10 11 01", "01 11 10", "0110 1111", "1110 0111"]


def leaves(s, places, name, tone, seed, spread=1.0):
    """Small leaves, each a stamp of a few pixels with one lit edge."""
    r = np.random.default_rng(seed)
    for x, y, dt in places:
        rows = LEAVES[int(r.integers(0, len(LEAVES)))].split()
        t = tone + dt + r.choice([-0.8, 0, 0, 0.7]) * spread
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c == "1":
                    _spot(s, x + i, y + j, name, t + (0.6 if j == 0 else -0.5), (r.uniform(-0.4, 0.4), 0.7, 0.5))


def cells_of(pics, box=None):
    """Equal cells that hold only pixels which differ in some frame, and where they go."""
    diff = np.any([(p != pics[0]).any(2) for p in pics], 0)
    ys, xs = np.nonzero(diff)
    x0, y0, x1, y1 = box or (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    out = []
    for p in pics:
        c = np.dstack([p, np.where(diff, 255, 0).astype(np.uint8)])
        c[~diff] = 0
        out.append(c[y0:y1, x0:x1])
    return int(x0), int(y0), diff, out


def sheet(rows, path):
    """Rows of frames, all cells the size of the largest."""
    h = max(c.shape[0] for r in rows for c in r)
    w = max(c.shape[1] for r in rows for c in r)
    n = max(len(r) for r in rows)
    out = np.zeros((h * len(rows), w * n, 4), np.uint8)
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            out[j * h : j * h + c.shape[0], i * w : i * w + c.shape[1]] = c
    Image.fromarray(out).save(path)
    return [int(w), int(h)]

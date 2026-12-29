"""Paint shot `kitchen` of the story film (note 151): nine sleepers and Aldith at the pot.

Writes art-source/film/pictures/kitchen.png (640x360), kitchen-fire.png, kitchen-breath.png,
kitchen-arm.png and kitchen.json, which says where each strip's cells go. Refuses to
overwrite them unless given --force.

The method is the doorstep's: every pixel is a material and a tone on that material's
ramp, and light moves it along the ramp. Walls, stones and timbers come from the
doorstep's own brushes. Here each pixel also has a place in the room and a way it
faces, so the sun from the window, the light it throws back from the floor and the fire
all fall on people and stones by the same rule. The movement strips are the same
painting done again with one thing moved, so they always fit.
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
import paint_doorsill as door  # noqa: E402
from title_common import clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
BACK = 205  # the row where the floor meets the back wall
WINDOW = (124, 208, 66, 128)  # left, right, top and bottom row of the opening
SUN = (1.18, 0.8)  # how far the light goes right, and down, for each step into the room
FIRE = (490, 12, 14)  # x, height over the floor, distance from the back wall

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
    "blue": "4a5f8c", "straw": "c9a45c", "check": "a8794c", "hide": "9a7350", "black": "433a42",
}
HAIRS = {"chestnut": "7a4426", "dark": "4a3030", "silver": "c9c2b8", "blond": "cba25a", "ginger": "c26a30", "crow": "3b3140"}
for _k, _v in {**SKINS, **CLOTHS, **HAIRS}.items():
    material(_k, cloth_ramp(_v), 0.14 if _k in SKINS else 0.28)

# A coat whose lit steps stay rust: paler ones look like skin.
material("coat", [*cloth_ramp("a04c26")[:6], rgb("a9562b"), rgb("b66532"), rgb("c1763e")], 0.28)

# ---------------------------------------------------------------- the picture's layers


class Scene:
    """What stands at each pixel: material, tone, facing, place in the room, whose it is."""

    def __init__(self, arm=0, flame=0):
        self.arm, self.flame = arm, flame
        self.mat = np.zeros((H, W), int)
        self.tone = np.zeros((H, W))
        self.nrm = np.dstack([np.zeros((H, W)), np.zeros((H, W)), np.ones((H, W))])
        self.pos = np.dstack([XX, BACK - YY, np.zeros((H, W))]).astype(float)
        self.sunless = np.zeros((H, W))
        self.dull = np.zeros((H, W))
        self.own = np.zeros((H, W), int)
        self.fix = np.full((H, W, 3), -1.0)
        self.hot = np.zeros((H, W), bool)  # inside the hearth
        self.who = 0
        self.ground = BACK
        self.low = False  # lying down: half of what looks like height is depth

    # ---- basics

    def lay(self, m, name, tone, nrm, pos=None):
        self.mat[m] = NAMES[name]
        self.tone[m] = np.broadcast_to(tone, (H, W))[m]
        self.nrm[m] = nrm[m] if isinstance(nrm, np.ndarray) and nrm.ndim == 3 else nrm
        if pos is None:
            up = (self.ground - YY) * (0.55 if self.low else 1.0)
            pos = np.dstack([XX, up, self.ground - BACK - (self.ground - YY - up)])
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


def draw_wall(s):
    door.mat[:] = 0
    wall = YY < BACK
    v = 3.0 + 0.55 * noise2(H, W, 13, 24, 301) + 0.4 * noise2(H, W, 5, 8, 302)
    v -= 0.9 * np.clip((40 - YY) / 24, 0, 1)
    door.fill(wall, door.COB, v)
    for path in CRACKS:
        for x, y in trace(path):
            door.lvl[y, x] = 1
            if door.lvl[y, x + 1] > 1:
                door.lvl[y, x + 1] = 4
    low = (YY >= 160) & (YY < BACK)
    door.fill(low, door.STONE, np.zeros((H, W)))
    door.rubble(0, 660, [161, 12, 15, 13, 14], 310)
    # Limewash still clings to some of the low stones.
    wash = low & (noise2(H, W, 9, 21, 303) + 0.35 * noise2(H, W, 3, 6, 304) > 0.42)
    door.mat[wash] = door.COB
    door.lvl[wash] = np.clip(door.lvl[wash], 1, 3)
    door.beam([(0, 153), (W, 152), (W, 161), (0, 162)], 311, 2, "x")
    door.beam([(104, 20), (116, 20), (117, 204), (103, 204)], 312, 2)
    door.beam([(340, 20), (353, 20), (352, 204), (339, 204)], 313, 2)
    door.beam([(353, 60), (353, 48), (392, 22), (405, 22)], 314, 2, "x")
    door.beam([(104, 58), (104, 46), (72, 22), (60, 22)], 315, 2, "x")
    borrow(s, np.ones((H, W), bool), HOUSE)
    # The great beam and the joists that come out of it toward us.
    door.beam([(0, 12), (W, 10), (W, 27), (0, 28)], 320, 2, "x")
    borrow(s, YY < 60, HOUSE, 10.0)
    for i, x in enumerate((14, 96, 178, 260, 342, 424, 506, 588)):
        t = (x + 12 - 320) * 0.14
        door.beam([(x + t, 0), (x + 24 + t, 0), (x + 20, 15), (x + 3, 15)], 330 + i, 2)
        m = door.mat > 0
        s.shadow(m, 4, 5, 0.9)
        borrow(s, YY < 60, HOUSE, 26.0, (0, -0.4, 0.8))
    s.shadow((YY > 12) & (YY < 28), 0, 7, 1.2, 2)


CRACKS = [
    [(238, 30), (235, 42), (240, 50), (236, 61), (241, 70)],
    [(236, 61), (229, 66), (227, 72)],
    [(300, 132), (304, 140), (299, 150)],
    [(66, 60), (62, 71), (67, 80)],
    [(608, 50), (603, 63), (609, 74), (605, 88), (611, 97)],
    [(605, 88), (598, 94), (597, 101)],
]


def draw_floor(s):
    """Worn flags, wider toward us; joints run to a point behind the wall."""
    r = np.random.default_rng(340)
    s.ground = BACK
    rows = [205, 211, 219, 230, 244, 261, 282, 307, 336, 372]
    eye = 40
    tone, joint = np.zeros((H, W)), np.zeros((H, W), bool)
    cx, cz = XX.astype(float), YY.astype(float)
    nx, nu = np.zeros((H, W)), np.ones((H, W))
    wob = 0.8 * noise2(H, W, 3, 17, 341)
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        in_row = (YY + wob >= a) & (YY + wob < b)
        u = (XX - 320) * 160 / np.maximum(1, YY - eye) + 0.8 * noise2(H, W, 9, 40, 342 + k)
        edge = -420.0 + r.uniform(0, 40)
        while edge < 420:
            wide = r.uniform(34, 74)
            m = in_row & (u >= edge) & (u < edge + wide)
            if m.any():
                t = r.choice([-0.7, -0.35, 0, 0, 0.3, 0.6])
                tone[m] = t
                cx[m], cz[m] = XX[m].mean(), YY[m].mean()
                nx[m] = r.uniform(-0.05, 0.05)
                side = m & ((u < edge + 160 / np.maximum(1, YY - eye)) | (YY + wob < a + 1))
                joint |= side
                lit = m & ~side & ((YY + wob < a + 2.1) | (u < edge + 320 / np.maximum(1, YY - eye)))
                tone[lit] += 0.55
                dark = m & ~side & ((YY + wob > b - 1.1) | (u > edge + wide - 160 / np.maximum(1, YY - eye)))
                tone[dark] -= 0.5
                if r.random() < 0.3 and b - a > 14:  # a cracked flag
                    x0 = XX[m].mean() + r.uniform(-9, 9)
                    for y in range(a + 2, b):
                        x0 += r.uniform(-1.4, 1.4)
                        xi = int(x0)
                        if 0 <= xi < W and y < H and m[y, xi]:
                            tone[y, xi] = t - 1.3
            edge += wide
    wear = 0.7 * noise2(H, W, 5, 23, 350) + 0.45 * noise2(H, W, 2.2, 8, 351)
    tone += np.where(np.abs(wear) > 0.42, np.sign(wear) * 0.55, 0)
    tone[joint] = -1.9
    nrm = np.dstack([nx, nu, np.full((H, W), 0.12)])
    zz = 0.85 * YY + 0.15 * cz - BACK
    pos = np.dstack([0.85 * XX + 0.15 * cx, np.zeros((H, W)), zz])
    floor = YY >= BACK
    s.lay(floor, "flag", tone, nrm, pos)
    s.dull[floor] = np.clip((213 - YY[floor]) / 8, 0, 1) * 1.2
    # Chopped straw underfoot, thin and in drifts.
    drift = noise2(H, W, 12, 40, 352)
    for _ in range(420):
        x, y = int(r.integers(0, W - 8)), int(r.integers(214, H))
        if drift[y, x] < 0.12:
            continue
        n, lean = int(r.integers(3, 8)), r.uniform(-0.5, 0.5)
        for i in range(n):
            yy = int(y + lean * i)
            if BACK < yy < H:
                s.mat[yy, x + i], s.tone[yy, x + i] = NAMES["straw"], -0.5 + (i == 1) * 0.7
                if yy + 1 < H and s.mat[yy + 1, x + i] == NAMES["flag"]:
                    s.tone[yy + 1, x + i] -= 0.5


def draw_window(s):
    x0, x1, y0, y1 = WINDOW
    s.ground = BACK
    reveal = (XX >= x0 - 9) & (XX < x1 + 9) & (YY >= y0 - 7) & (YY < y1 + 9)
    # The splay of the thick wall: pale on the side the sun strikes.
    n = np.zeros((H, W, 3))
    n[:] = (0, 0, 1)
    out = {"l": XX < x0, "r": XX >= x1, "b": YY >= y1}
    s.lay(reveal, "cob", 0.2 + 0.5 * (noise2(H, W, 5, 6, 360) > 0.3), n)
    s.dull[reveal & (YY < y0)] = 1.6
    s.tone[reveal & out["l"]] -= 0.6
    s.tone[reveal & out["r"] & (YY >= y0)] += 1.3
    s.tone[reveal & out["b"]] += 2.0
    pane = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)
    # A pale dawn: sky, a far hill, the near brow of the hill the house stands on.
    sky = np.interp(YY, [y0, y0 + 20, y0 + 38, y1], [0.3, 1.6, 3.2, 4.4]) + 0.55 * noise2(H, W, 4, 22, 361)
    tones = [rgb(c) for c in "b9b3ba d6c3b4 f0d5a8 fbe4ac fff2c9".split()]
    idx = clean(np.clip(np.floor(sky), 0, 4).astype(int), pane, 2)
    s.fix[pane] = np.array(tones, float)[idx[pane]]
    hill = 111 + 2.5 * noise1(W, 14, 362) + (XX[0] - x0) * 0.04
    s.fix[pane & (YY >= hill[None, :])] = rgb("c9a988")
    near = 119 - (XX[0] - x0) * 0.05 + 0.9 * noise1(W, 5, 363)
    s.fix[pane & (YY >= near[None, :])] = rgb("8c7a55")
    s.fix[pane & (YY >= near[None, :] + 4)] = rgb("6a6145")
    frame = [
        [(x0 - 3, y0 - 5), (x1 + 3, y0 - 6), (x1 + 3, y0 + 1), (x0 - 3, y0 + 1)],
        [(x0 - 3, y1 - 1), (x1 + 3, y1 - 1), (x1 + 4, y1 + 4), (x0 - 4, y1 + 4)],
        [(x0 - 3, y0), (x0 + 2, y0), (x0 + 2, y1), (x0 - 3, y1)],
        [(x1 - 2, y0), (x1 + 3, y0), (x1 + 3, y1), (x1 - 2, y1)],
        [(163, y0), (169, y0), (169, y1), (163, y1)],
    ]
    for i, p in enumerate(frame):
        door.beam(p, 370 + i, 1, "x" if i < 2 else "y")
        borrow(s, np.ones((H, W), bool), HOUSE, 2.0)
    # Bars stand dark against the sky, with a gold edge.
    for x in (136, 149, 182, 195):
        for y in range(y0 + 1, y1 - 1):
            for dx, c in ((0, "3b2a2c"), (1, "241a22"), (2, "c98f4e")):
                s.fix[y, x + dx] = rgb(c)
    for x in range(x0 + 2, x1 - 2):
        if not 163 <= x < 169:
            for dy, c in ((0, "5a3f35"), (1, "2a1d24")):
                s.fix[96 + dy, x] = rgb(c)
    sill = shape([(x0 - 13, y1 + 4), (x1 + 13, y1 + 4), (x1 + 15, y1 + 11), (x0 - 15, y1 + 11)], False)
    s.shadow(sill, 5, 8, 1.2)
    door.beam([(x0 - 13, y1 + 4), (x1 + 13, y1 + 4), (x1 + 15, y1 + 11), (x0 - 15, y1 + 11)], 379, 3, "x")
    borrow(s, np.ones((H, W), bool), HOUSE, 6.0)
    top = sill & (YY < y1 + 7)
    s.tone[top] += 1.6
    # A jug with two sprigs stands on the sill.
    jug = [(187, 119), (191, 119), (194, 124), (195, 130), (192, 134), (185, 134), (182, 130), (183, 124)]
    s.part(jug, "slate", 0.4, 6)
    s.limb([(195, 123, 1), (198, 126, 1), (195, 130, 1)], "slate", 0.2)
    for p in ([(188, 119), (186, 110), (182, 104)], [(190, 119), (192, 111), (191, 105)], [(189, 119), (196, 112), (198, 108)]):
        s.ink(p, "moss", 1.2)
        x, y = p[-1]
        for dx, dy in ((0, 0), (1, 0), (0, -1), (1, 1), (-1, 0)):
            s.ink([(x + dx, y + dy)] * 2, "plum" if dx + dy else "pale", 1.8)
    s.fix[pane & np.isin(s.mat, [NAMES["moss"], NAMES["plum"], NAMES["pale"], NAMES["slate"]]) & (YY > 100)] = -1


def draw_hearth(s):
    everywhere = np.ones((H, W), bool)
    # The chimney breast: worn plaster that stands out from the wall and narrows upward.
    breast = shape([(404, 100), (416, 28), (566, 28), (580, 100)], False)
    s.shadow(breast, 9, 4, 1.4, 3)
    s.shadow(breast, -4, 3, 0.8, 2)
    v = 2.7 + 0.5 * noise2(H, W, 14, 20, 400) + 0.45 * noise2(H, W, 5, 7, 401)
    v -= np.clip(1.5 - np.abs(XX - 492) / 38, 0, 1.3) * np.clip((YY - 48) / 45, 0, 1)
    door.fill(breast, door.COB, v)
    borrow(s, breast, HOUSE, 16.0)
    s.tone[breast & (YY < 34)] -= 1.2
    # Its two legs, of the same field stone as the walls.
    legs = ((XX >= 402) & (XX < 428) | (XX >= 554) & (XX < 582)) & (YY >= 108) & (YY < 214)
    s.shadow(legs, 8, 2, 1.4, 3)
    s.shadow(legs, -4, 2, 0.8, 2)
    door.fill(legs, door.STONE, np.zeros((H, W)))
    door.rubble(402, 428, [108, 17, 14, 19, 13, 16, 14, 15], 402, edge=True)
    door.rubble(554, 582, [108, 13, 18, 14, 16, 15, 17, 15], 403, edge=True)
    borrow(s, legs, HOUSE, 17.0)
    # The mouth: sooty stones at the back, dark at the top.
    mouth = (XX >= 428) & (XX < 554) & (YY >= 106) & (YY < 208)
    door.fill(mouth, door.STONE, np.zeros((H, W)))
    door.rubble(428, 554, [106, 16, 13, 15, 14, 17, 13, 16], 404, edge=True)
    borrow(s, mouth, HOUSE, 2.0)
    s.hot[mouth] = True
    s.tone[mouth] = s.tone[mouth] * 0.55 - 2.3 - 2.0 * np.clip((168 - YY[mouth]) / 46, 0, 1)
    side = mouth & ((XX < 436) | (XX >= 546))
    s.tone[side] -= 0.8
    s.nrm[mouth & (XX < 436)] = (0.8, 0, 0.6)
    s.nrm[mouth & (XX >= 546)] = (-0.8, 0, 0.6)
    # The hearthstone: one broad raised slab, its lip worn.
    s.ground = 226
    lip = 224 + np.round(1.0 * noise1(W, 15, 405))
    slab = (YY >= 207) & (YY < lip[None, :]) & (XX > 414 - (YY - 207) * 0.6) & (XX < 570 + (YY - 207) * 0.6)
    front = (YY >= lip[None, :]) & (YY < lip[None, :] + 6) & (XX > 404) & (XX < 581)
    s.shadow(front, 1, 5, 1.6, 2)
    nz = noise2(H, W, 3, 13, 406)
    crack = np.zeros((H, W), bool)
    for x, y in trace([(520, 207), (523, 212), (521, 217), (526, 224), (526, 230)]) + trace([(452, 207), (447, 214), (449, 224), (448, 230)]):
        crack[y, x] = True
    pos = np.dstack([XX, np.full((H, W), 6), YY - 205]).astype(float)
    s.lay(slab, "flag", (nz > 0.4) * 0.5 - (nz < -0.45) * 0.6 - crack * 2, np.dstack([0 * XX, 0 * XX + 1, 0 * XX + 0.1]).astype(float), pos)
    s.lay(front, "stone", 0.2 + (nz > 0.4) * 0.5 - (nz < -0.4) * 0.6 - crack * 2 - (YY > lip[None, :] + 4), (0, 0.1, 1.0), pos)
    s.tone[(YY == lip[None, :] - 1) & slab] += 1.0
    s.dull[slab & (YY < 209)] = 1.0
    # Ash and embers.
    ash = shape([(452, 212), (470, 205), (492, 203), (520, 205), (534, 212), (520, 217), (480, 218)])
    s.lay(ash, "wool", -0.9 + 0.8 * noise2(H, W, 2, 5, 407), (0, 0.9, 0.3), pos)
    # The mantel: one great hewn timber.
    beam = [(394, 98), (440, 96), (520, 95), (592, 97), (592, 112), (520, 110), (440, 111), (394, 113)]
    m = shape(beam, False)
    s.shadow(m, 5, 9, 1.8, 2)
    door.beam(beam, 408, 2, "x")
    borrow(s, everywhere, HOUSE, 22.0)
    # The crane: an iron arm from the left leg, and the pot's chain.
    s.ground = 219
    s.who = 0
    s.limb([(429, 117, 1.4), (504, 117, 1.4)], "iron", 0.6)
    for i in range(4):
        s.limb([(494, 118 + i * 4, 1.1), (494, 120 + i * 4, 1.1)], "iron", 1.0 + (i % 2) * 0.6)
    draw_fire(s)
    draw_pot(s)
    draw_drying(s)


def draw_fire(s):
    """A low cooking fire: crossed logs, embers, and tongues that share one body."""
    s.ground = 216
    logs = [([(454, 211, 3.6), (505, 206, 3.4)], 0), ([(530, 210, 3.8), (478, 205, 3.2)], 1), ([(464, 214, 3.4), (520, 213, 3.6)], 2)]
    for pts, k in logs:
        s.limb(pts, "wood", -1.0 - (k == 1) * 0.5, rim=0.5, cast=(0, 2, 0.8))
    for x, y, r in ((454, 211, 3.6), (530, 210, 3.8)):
        ring = np.hypot(XX - x, YY - y)
        s.tone[ring < r - 0.6] = 1.0
        s.tone[ring < r - 2] = 0.0
    s.hot |= (XX > 430) & (XX < 552) & (YY > 195) & (YY < 219)
    r = np.random.default_rng(410)
    for _ in range(34):  # embers in the cracks
        x, y = int(r.integers(466, 520)), int(r.integers(206, 215))
        c = ("a83a1a", "d2571f", "f08a2e", "ffc552")[int((r.random() + s.flame * 0.33) % 1 * 4)]
        s.glow((YY == y) & (np.abs(XX - x) <= r.integers(0, 3)), c)
    heat = np.zeros((H, W))
    for bx, wide, tall, lean, curl in FLAMES[s.flame]:
        t = np.clip((210 - YY) / tall, 0, 1)
        mid = bx + lean * t**1.5 + curl * np.sin(t * 5)
        w = wide * np.sqrt(np.clip(1 - t, 0, 1)) * (0.75 + 0.5 * np.sin(np.pi * np.clip(t * 1.6, 0, 1)))
        body = 1 - np.abs(XX - mid) / np.maximum(0.3, w)
        body = np.where((YY <= 210) & (YY > 210 - tall), np.clip(body, 0, 1) * (1.15 - 0.75 * t), 0)
        heat = np.maximum(heat, body) + 0.3 * np.minimum(heat, body)
    for x, y, h in LICKS[s.flame]:  # loose licks above the body
        heat = np.maximum(heat, 0.4 * (1 - np.abs(XX - x - (y - YY) * 0.3) / 1.6 - np.abs(YY - y) / h))
    heat = heat + 0.05 * noise2(H, W, 4, 3, 412 + s.flame) * (heat > 0.05)
    for edge, colour in ((0.06, "b8431b"), (0.2, "e0701f"), (0.38, "f7a02f"), (0.58, "ffcb5c"), (0.9, "fff0b8")):
        s.glow(heat > edge, colour)
    for x, y in SPARKS[s.flame]:
        s.glow((XX == x) & (YY == y), "f7a02f")


# Foot, half width, height, lean and curl of each tongue, one row for each cell.
FLAMES = [
    [(472, 5, 9, -2, 0.6), (481, 8, 23, -5, 1.0), (491, 11, 31, 3, -1.6), (505, 8, 15, 5, 1.0), (513, 4, 8, 2, -0.5)],
    [(473, 6, 14, 2, -0.6), (484, 11, 28, -5, 1.6), (497, 9, 20, 5, 1.0), (507, 7, 23, -2, -1.2), (514, 4, 7, -1, 0.4)],
    [(471, 5, 11, 1, 0.5), (480, 7, 17, 3, -1.0), (489, 10, 25, -4, 1.5), (501, 10, 29, 3, 1.4), (512, 5, 12, 3, -0.6)],
]
LICKS = [[(476, 186, 4), (504, 184, 3)], [(486, 181, 3), (509, 187, 4)], [(472, 190, 3), (498, 180, 3)]]
SPARKS = [[(470, 189), (521, 184)], [(468, 183), (517, 188)], [(473, 178), (524, 190)]]


def draw_pot(s):
    s.ground = 219
    s.who = 0
    body = [(472, 145), (516, 145), (519, 153), (520, 163), (515, 174), (505, 181), (494, 183), (483, 181), (473, 174), (468, 163), (469, 153)]
    m = s.part(body, "iron", 0.1, 17, rim=0.6, tex=0.3, seed=411)
    s.hot |= m
    # The fire reddens its belly; the rest keeps a dull shine.
    under = m & (YY > 173 + ((XX - 494) / 14) ** 2 * -1.0)
    s.mat[under], s.tone[under] = NAMES["rust"], s.tone[under] - 1.9
    s.stroke([(472, 157), (482, 160), (494, 161), (506, 160), (516, 157)], 1.0)
    s.stroke([(472, 158), (482, 161), (494, 162), (506, 161), (516, 158)], -1.0)
    mouth = np.hypot((XX - 494) / 24.5, (YY - 145) / 4.6) <= 1
    inner = np.hypot((XX - 494) / 21.5, (YY - 145) / 2.9) <= 1
    s.lay(mouth, "iron", 1.1, (0, 0.5, 0.85))
    s.lay(mouth & (YY > 146), "iron", 1.9, (0, 0.3, 0.95))
    s.lay(inner, "umber", -0.3 + (YY > 145) * 1.4, (0, 1.0, 0.1))
    for x in (484, 497, 505):
        s.ink([(x, 146), (x + 2, 146)], "ochre", 1.4)
    for side in (-1, 1):
        pts = [(494 + side * 23, 146), (494 + side * 20, 138), (494 + side * 11, 134), (494, 133)]
        s.ink(pts, "iron", 1.4)
        s.ink([(x + side, y) for x, y in pts[:3]], "iron", -0.6)


def draw_drying(s):
    """Wet stockings pegged along the mantel, no two a pair."""
    s.who = 0
    s.ground = 227
    s.ink([(520, 111), (536, 114), (552, 112)], "linen", 0.3)
    for x, y, size, name in ((526, 113, 1.0, "wool"), (537, 114, 0.7, "wine"), (547, 113, 0.9, "slate")):
        pts = [(x - 3, y), (x + 3, y), (x + 3, y + 13 * size), (x + 2, y + 17 * size), (x - 5, y + 20 * size), (x - 8, y + 18 * size), (x - 6, y + 15 * size), (x - 3, y + 12 * size)]
        m = s.part(pts, name, 0.3, 3, smooth=False)
        s.tone[m & (YY < y + 2)] += 0.7
        s.tone[m & (YY == round(y + 4))] -= 0.8
        s.hot[m] = False


# ---------------------------------------------------------------- things on the walls


def draw_things(s):
    s.who = 0
    # A shelf of crocks between the window and the post.
    s.ground = BACK + 9
    board = [(240, 112), (330, 111), (332, 116), (239, 117)]
    s.shadow(shape(board, False), 4, 9, 1.4)
    door.beam(board, 420, 3, "x")
    borrow(s, np.ones((H, W), bool), HOUSE, 8.0)
    for x in (250, 318):
        s.part([(x, 117), (x + 4, 117), (x + 4, 121), (x, 128)], "wood", 0.3, 2, smooth=False)
    for x, r0, tone in ((252, 10, 0.2), (270, 9, 0.6)):  # plates stood on edge
        m = np.hypot((XX - x) / r0, (YY - (111 - r0)) / r0) <= 1
        s.shadow(m, 4, 2, 0.9)
        q = np.hypot((XX - x) / r0, (YY - (111 - r0)) / r0)
        n = np.dstack([(XX - x) / r0 * 0.5, (111 - r0 - YY) / r0 * 0.5, 0 * XX + 0.85])
        s.lay(m, "linen", tone, n)
        s.tone[m & (np.abs(q - 0.68) < 0.07)] -= 0.8
        s.tone[m & (q > 0.9) & (XX + YY > x + 111 - r0)] -= 1.0
    jug = [(285, 96), (293, 96), (293, 99), (297, 103), (297, 108), (294, 111), (284, 111), (281, 108), (281, 103), (285, 99)]
    s.part(jug, "rust", 0.2, 7, cast=(4, 2, 0.9))
    s.limb([(296, 99, 1), (300, 102, 1), (297, 107, 1)], "rust", 0.1)
    s.part([(304, 104), (312, 101), (322, 102), (327, 106), (326, 111), (304, 111)], "check", 0.5, 6, cast=(3, 2, 0.8))
    for x in (309, 314, 319):
        s.stroke([(x, 104), (x + 2, 107)], 1.2)
    # Onions and herbs from the great beam.
    for x, y0, n in ((224, 28, 7), (372, 28, 6)):
        s.ink([(x, y0), (x, y0 + 6)], "straw", 0)
        for i in range(n):
            ox, oy = x + (-3, 3, 0)[i % 3], y0 + 8 + i * 4
            s.part([(ox - 3.6, oy + 0.6), (ox - 1, oy - 3.4), (ox + 1, oy - 3.4), (ox + 3.6, oy + 0.6), (ox + 1.6, oy + 3.4), (ox - 1.6, oy + 3.4)], "rust" if x < 300 else "straw", 0.5, 3.4, cast=(3, 2, 0.6))
    h = np.random.default_rng(422)
    for x, name, n in ((607, "moss", 11), (624, "teal", 9)):
        s.ink([(x, 28), (x, 34)], "straw", 0)
        for k in range(n):
            lean, far = (k - n // 2) * 1.5 + h.uniform(-0.6, 0.6), h.integers(15, 25)
            tip = (x + lean * 1.2, 34 + far)
            s.ink([(x + lean * 0.15, 34), (x + lean * 0.5, 40), tip], name, 0.2 + (k % 3) * 0.6 - 0.6)
            for a in range(44, 34 + int(far), 3):
                u = x + lean * (0.5 + 0.7 * (a - 40) / far)
                s.ink([(u, a), (u + (1 if (a + k) % 2 else -1), a + 1)], name, 0.9 if k % 2 else -0.5)
        s.ink([(x - 1, 36), (x + 1, 36)], "straw", 0.8)
    # A rail of pegs, crowded with wet coats and one good hat.
    rail = [(4, 84), (100, 83), (100, 88), (4, 89)]
    s.shadow(shape(rail, False), 2, 4, 1.0)
    door.beam(rail, 421, 2, "x")
    borrow(s, np.ones((H, W), bool), HOUSE, 4.0)
    s.ground = BACK + 6
    coat = [(14, 87), (22, 86), (31, 91), (37, 110), (39, 138), (34, 143), (24, 141), (12, 144), (4, 140), (6, 112), (9, 94)]
    s.part(coat, "umber", 0, 9, [([(21, 90), (18, 116), (16, 142)], 2.5, 4), ([(24, 90), (29, 118), (31, 142)], 2.5, 3.5), ([(22, 96), (23, 140)], 2, -3)], cast=(6, 4, 1.2))
    cloak = [(46, 86), (54, 86), (62, 96), (67, 122), (68, 146), (60, 150), (50, 147), (40, 150), (36, 146), (38, 116), (41, 96)]
    s.part(cloak, "teal", 0, 9, [([(50, 89), (46, 118), (43, 148)], 2.6, 4), ([(52, 89), (57, 118), (59, 148)], 2.6, 4), ([(50, 98), (51, 146)], 2, -3)], cast=(6, 4, 1.2))
    s.part([(44, 90), (50, 88), (57, 90), (60, 97), (55, 102), (46, 102), (41, 97)], "teal", 0.4, 6, [([(45, 98), (51, 100), (57, 97)], 1.6, -2)])
    hat = [(76, 91), (80, 84), (88, 83), (92, 90), (91, 97), (77, 98)]
    s.part(hat, "umber", 0.2, 7, cast=(5, 5, 1.1))
    s.part([(68, 97), (78, 94), (90, 93), (99, 95), (97, 99), (84, 101), (71, 101)], "umber", 0.6, 3.5)
    s.ink([(77, 94), (84, 93), (91, 92)], "wine", 0.6)
    # A birch broom in the corner by the post.
    s.ground = BACK + 8
    s.limb([(364, 112, 1.2), (371, 180, 1.4)], "wood", 0.8, cast=(4, 2, 0.9))
    for k in range(-3, 4):
        s.limb([(371, 178, 1.6), (372 + k * 2.2, 208 - abs(k), 1.2)], "straw", -0.4 - (k % 2) * 0.7)
    s.ink([(368, 183), (375, 182)], "wine", 0.4)


# ---------------------------------------------------------------- people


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


def side_face(s, f, skin, nose=0.0, lips=True, awake=False):
    pts = [(x - (nose if 0.5 < y < 0.65 and x < -0.4 else 0), y) for x, y in PROFILE]
    m = s.part(f(pts), skin, 0.7, f.size * 0.42, smooth=False, rim=0.3, flat=0.55)
    if awake:
        s.ink(f([(-0.32, 0.45), (-0.24, 0.45)]), "dark", -2.4)
        s.stroke(f([(-0.2, 0.42), (-0.2, 0.42)]), -2.0, m)
        s.ink(f([(-0.35, 0.32), (-0.18, 0.32)]), "chestnut", 0)
    else:
        s.stroke(f([(-0.32, 0.46), (-0.25, 0.49), (-0.17, 0.45)]), -3.0, m)
        s.stroke(f([(-0.34, 0.34), (-0.18, 0.33)]), -1.0, m)
    blush(s, f, m, -0.16, 0.64)
    if lips:
        s.stroke(f([(-0.4, 0.765), (-0.3, 0.76)]), -1.9, m)
    return m


def blush(s, f, m, x, y):
    cx, cy = f([(x, y)])[0]
    k = m & (np.hypot(XX - cx, YY - cy) < f.size * 0.085)
    if s.mat[k].size and s.mat[k][0] not in (NAMES["brown"], NAMES["pale"]):
        s.mat[k] = NAMES["ruddy"]


def full_face(s, f, skin, small=False):
    m = s.part(f(FRONT), skin, 0.7, f.size * 0.42, rim=0.3, flat=0.5)
    for d in (-1, 1):
        blush(s, f, m, d * 0.22, 0.67)
        s.stroke(f([(d * 0.28, 0.5), (d * 0.2, 0.54), (d * 0.1, 0.51)]), -3.0, m)
        if not small:
            s.stroke(f([(d * 0.27, 0.39), (d * 0.12, 0.38)]), -0.8, m)
    if not small:
        s.stroke(f([(-0.05, 0.68), (0.06, 0.68)]), -1.3, m)
    wide = 0.05 if small else 0.1
    s.stroke(f([(-wide, 0.81), (wide, 0.81)]), -1.9, m)
    return m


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


def boot(s, x, y, name, flip=False, size=1.0, tone=0.0, cast=(-6, 3, 1.2)):
    """An empty boot set down; (x, y) is its heel."""
    d = -1 if flip else 1
    p = lambda pts: [(x + d * a * size, y + b * size) for a, b in pts]  # noqa: E731
    s.part(p([(0, 0), (-0.6, -6), (0, -17), (8, -17), (8.4, -8), (13, -5.6), (17, -3), (17, 0)]), name, tone, 5, [(p([(1, -9), (8, -10)]), 1.2, -1.5), (p([(1, -6), (8, -6.5)]), 1.2, -1.2)], smooth=False, cast=cast)
    s.ink(p([(0, 0.4), (17, 0.4)]), name, -2.4)
    s.ink(p([(1, -17), (7, -17)]), name, -1.6)
    s.stroke(p([(0, -15), (8, -15)]), 0.8)


def elf(s):
    """1. Too tall for the bench: feet over one end, hair and a hand over the side."""
    s.ground = 221
    seat = [(12, 194), (150, 194), (154, 202), (8, 202)]
    face = [(8, 202), (154, 202), (154, 207), (8, 207)]
    legs = [[(16, 207), (23, 207), (24, 222), (17, 222)], [(136, 207), (143, 207), (145, 222), (138, 222)]]
    under = shape([(10, 200), (152, 200), (166, 218), (20, 222)], False)
    s.shadow(under, 4, 5, 1.8, 3)
    for i, q in enumerate(legs):
        door.beam(q, 430 + i, 2)
    borrow(s, np.ones((H, W), bool), HOUSE, 14.0)
    door.beam(seat, 432, 3, "x")
    borrow(s, np.ones((H, W), bool), HOUSE, 12.0, (0, 0.8, 0.3))
    door.beam(face, 433, 2, "x")
    borrow(s, np.ones((H, W), bool), HOUSE, 16.0)
    s.who, s.low = 1, True
    s.part([(8, 193), (14, 186), (30, 186), (44, 189), (46, 196), (38, 200), (14, 200), (7, 198)], "wool", 0, 6, [([(12, 191), (28, 194), (42, 192)], 1.6, -2)], cast=(3, 4, 1.2))
    f = Frame(31, 181, 21, -84, True)
    # Hair first, spilling over the edge of the bench.
    hair = [(20, 172), (29, 171), (32, 184), (32, 195), (29, 204), (30, 212), (27, 219), (22, 225), (23, 217), (19, 219), (18, 208), (15, 198), (16, 182)]
    s.part(hair, "blond", 0.2, 6, [([(22, 180), (21, 196), (25, 210), (24, 222)], 1.2, 3), ([(28, 182), (27, 198), (23, 212)], 1.0, -2.6), ([(18, 184), (18, 200), (21, 214)], 1.0, -2.4), ([(31, 186), (29, 202), (28, 216)], 1.0, 2)], cast=(3, 3, 1.0))
    # One long soft boot out over the end; the other foot is drawn up under the cloak.
    # A grey stocking shows between the hem and the boot's turned top.
    s.limb([(146, 192, 5), (160, 192, 4.6)], "grey", 0.2, cast=(3, 6, 1.4))
    boot_ = [(160, 188), (168, 188), (173, 185), (177, 177), (180, 171), (184, 169), (187, 172), (186, 179), (183, 189), (181, 197), (177, 200), (172, 198), (160, 197)]
    s.part(boot_, "leather", 0.1, 5, [([(172, 188), (174, 198)], 1.2, -2), ([(177, 181), (184, 183)], 1, -1.6)], smooth=False, cast=(5, 6, 1.4))
    s.limb([(161, 188.5, 1.5), (161, 196.5, 1.5)], "hide", 1.2)
    # The sole, and the heel that stands out from it.
    s.limb([(187, 172, 1.1), (186, 181, 1.2), (183, 191, 1.2), (180, 200, 1.4)], "black", -0.6)
    s.part([(176, 199), (182, 197), (184, 199), (182, 203), (177, 202)], "black", -0.4, 2, smooth=False)
    s.limb([(40, 186, 4.5), (50, 188, 6)], "pale", -0.4)
    body = [(42, 184), (50, 176), (66, 172), (84, 176), (98, 178), (112, 166), (124, 158), (133, 164), (140, 176), (148, 183), (151, 191), (149, 200), (143, 207), (136, 203), (120, 213), (106, 205), (92, 210), (76, 203), (60, 206), (46, 200), (42, 192)]
    folds = [([(124, 160), (116, 180), (108, 204)], 4, 5), ([(124, 160), (134, 182), (146, 204)], 3.5, 4), ([(121, 172), (122, 208)], 3, -4)]
    folds += [([(98, 180), (94, 194), (90, 208)], 2.5, -3), ([(66, 174), (72, 190), (76, 202)], 3, 3), ([(60, 178), (60, 204)], 2.2, -2.6), ([(86, 180), (84, 200)], 2.4, 2)]
    s.part(body, "moss", 0.1, 13, folds, cast=(5, 6, 1.4))
    s.stroke([(46, 199), (60, 205), (76, 202), (92, 209), (106, 204), (120, 212), (136, 202), (148, 207)], 0.8)
    m = side_face(s, f, "pale")
    s.part(f([(0.06, 0.62), (0.0, 0.5), (0.1, 0.42), (0.36, 0.2), (0.26, 0.46), (0.15, 0.62)]), "pale", 0.6, 2, smooth=False)
    s.part(f([(-0.3, 0.1), (-0.05, -0.03), (0.28, 0), (0.46, 0.2), (0.46, 0.44), (0.24, 0.36), (0.0, 0.34), (-0.18, 0.22)]), "blond", 0.5, 5, [(f([(-0.2, 0.12), (0.1, 0.18), (0.4, 0.4)]), 1.1, -1.5)])
    s.part([(44, 178), (52, 178), (58, 186), (54, 194), (46, 192)], "moss", 0.6, 5, [([(47, 180), (52, 190)], 1.4, -1.6)])
    # The arm that has slid off.
    s.limb([(58, 193, 4.8), (62, 207, 4.4), (63, 214, 4)], "linen", -0.3, [([(58, 204), (66, 206)], 1.2, -1.4), ([(59, 210), (67, 211)], 1, -1.2)], cast=(4, 3, 1.2))
    s.limb([(63, 214, 2.5), (62, 221, 2.1)], "pale", 0)
    hand(s, 62, 222, "pale", 88, 1.0, 0.9, 0.7)
    return m


def hat_man(s):
    """2. Against the wall, arms folded, his hat over his face."""
    s.who, s.low = 2, False
    s.ground = 247
    # Legs stretched out before him, crossed at the ankle.
    s.limb([(226, 226, 9), (208, 236, 7.5), (192, 244, 5.5)], "umber", -0.4, [([(214, 228), (208, 242)], 1.6, -2)], cast=(5, 5, 1.6))
    s.part([(196, 238), (196, 248), (186, 250), (182, 246), (178, 236), (182, 231), (187, 235), (190, 240)], "leather", -0.3, 5, smooth=False, cast=(4, 4, 1.4))
    s.limb([(240, 227, 9.5), (218, 241, 7.5), (200, 248, 5.8)], "umber", 0, [([(226, 230), (220, 248)], 1.6, -2.4), ([(212, 238), (211, 252)], 1.4, -1.8)], cast=(4, 5, 1.6))
    s.part([(204, 243), (204, 254), (194, 257), (189, 254), (184, 243), (187, 237), (193, 240), (197, 246)], "leather", 0.2, 5, [([(198, 245), (201, 255)], 1.2, -1.6)], smooth=False, cast=(4, 4, 1.4))
    s.ink([(184, 243), (189, 254)], "leather", -1.8)
    coat = [(218, 184), (226, 178), (240, 178), (249, 184), (254, 200), (255, 220), (251, 234), (236, 237), (218, 235), (211, 226), (212, 202)]
    s.part(coat, "coat", 0, 13, [([(233, 184), (234, 236)], 2, -3), ([(246, 208), (244, 234)], 2.6, 3), ([(220, 208), (222, 234)], 2.6, 3)], cast=(8, 4, 1.5))
    f = Frame(234, 168, 22, 6)
    s.limb([(233, 174, 6), (233, 182, 7)], "tan", -1.2)
    full_face(s, f, "tan")
    s.part(f([(-0.36, 0.62), (0.36, 0.62), (0.3, 0.86), (0.14, 1.04), (-0.12, 1.04), (-0.3, 0.86)]), "chestnut", 0.9, 6, tex=0.8, seed=5)
    s.stroke(f([(-0.12, 0.8), (0.12, 0.8)]), -1.6)
    # The coat's front: one edge over the other, and its horn buttons.
    s.stroke([(235, 184), (236, 200), (235, 236)], -2.2)
    s.stroke([(236, 184), (237, 200), (236, 236)], 0.8)
    for y in (194, 218, 227):
        s.ink([(232, y), (233, y)], "linen", 0.6)
        s.ink([(232, y + 1), (233, y + 1)], "leather", -1.4)
    # A neckcloth, then the folded arms.
    s.part([(222, 178), (234, 183), (246, 178), (244, 185), (235, 189), (225, 186)], "ochre", 0.2, 4, [([(226, 181), (235, 186)], 1.2, -1.4)])
    s.limb([(217, 189, 6), (214, 204, 5.6), (222, 211, 5.2), (240, 208, 4.4)], "coat", 0.3, [([(210, 200), (220, 204)], 1.6, -2), ([(228, 204), (230, 216)], 1.3, -1.8)], cast=(2, 3, 1.0))
    s.limb([(250, 189, 6), (254, 204, 5.6), (246, 210, 5), (228, 205, 4.2)], "coat", 0.1, [([(248, 202), (259, 201)], 1.6, -2), ([(240, 202), (238, 213)], 1.3, -1.8)], cast=(2, 3, 1.0))
    s.limb([(229, 202, 1.7), (227, 208, 1.7)], "umber", 0.3)
    hand(s, 224, 204, "tan", 200, 0.8, 0.2)
    hat = [(222, 160), (224, 150), (230, 146), (237, 146), (243, 151), (246, 162), (238, 165), (226, 164)]
    s.part(hat, "umber", 0, 10, [([(227, 150), (230, 158)], 1.6, -1.6)], cast=(3, 4, 1.0))
    s.part([(210, 160), (218, 158), (227, 161), (240, 162), (250, 162), (257, 165), (252, 169), (238, 169), (222, 167), (212, 164)], "umber", 0.6, 4, [], cast=(0, 3, 1.0))
    s.ink([(223, 157), (229, 159), (240, 160), (246, 160)], "wine", 0.6)
    s.ink([(223, 158), (229, 160), (240, 161), (246, 161)], "wine", -0.6)


def old_woman(s):
    """3. She has fallen asleep on the shoulder of a man she never met."""
    s.who = 3
    s.ground = 249
    skirt = [(258, 226), (274, 214), (296, 212), (312, 218), (321, 232), (324, 246), (314, 251), (298, 248), (282, 252), (262, 249), (256, 240)]
    s.part(skirt, "slate", -0.1, 12, [([(304, 216), (310, 232), (312, 250)], 3, 4), ([(296, 216), (296, 248)], 2.4, -3), ([(284, 218), (280, 250)], 3, 3), ([(270, 224), (268, 248)], 2.4, -2.6)], cast=(6, 5, 1.6))
    s.part([(300, 247), (312, 246), (318, 249), (317, 254), (302, 254)], "leather", 0, 3.5, cast=(4, 2, 1.2))
    body = [(258, 190), (268, 183), (280, 184), (292, 192), (299, 208), (300, 224), (288, 230), (268, 230), (257, 222), (254, 206)]
    s.part(body, "plum", 0, 12, [([(270, 188), (278, 206), (274, 228)], 2.6, 3.5), ([(286, 194), (292, 212), (288, 228)], 2.6, 3), ([(280, 190), (286, 210), (281, 228)], 2, -3)], cast=(7, 4, 1.4))
    f = Frame(262, 174, 22, -17)
    s.limb([(266, 182, 5.5), (270, 188, 7)], "fair", -1.2)
    m = s.part(f(FRONT), "fair", 0.7, 9, rim=0.3, flat=0.4)
    for d in (-1, 1):
        x, y = f([(d * 0.2, 0.52)])[0]
        s.stroke([(x - 2, y - 1), (x - 1, y), (x + 1, y), (x + 2, y - 1)], -2.6, m)
    x, y = f([(0, 0.8)])[0]
    s.stroke([(x - 2, y), (x + 1, y), (x + 2, y - 1)], -1.8, m)
    s.stroke(f([(0.17, 0.66), (0.21, 0.76)]), -0.9, m)
    s.stroke(f([(-0.02, 0.67), (0.05, 0.67)]), -1.1, m)
    # Grey hair under a kerchief knotted at the chin.
    s.part(f([(-0.3, 0.3), (-0.14, 0.16), (0.14, 0.16), (0.32, 0.32), (0.18, 0.27), (0, 0.24), (-0.18, 0.27)]), "silver", 0.3, 2, smooth=False)
    scarf = f([(-0.38, 0.36), (-0.26, 0.17), (0, 0.11), (0.26, 0.18), (0.37, 0.4), (0.36, 0.72), (0.14, 1.0), (0.3, 1.06), (0.52, 0.82), (0.56, 0.42), (0.46, 0.08), (0.2, -0.1), (-0.12, -0.12), (-0.38, 0.02), (-0.5, 0.3), (-0.46, 0.66), (-0.36, 0.84), (-0.36, 0.6)])
    s.part(scarf, "linen", 0.1, 4, [(f([(0.3, 0), (0.46, 0.4), (0.36, 0.9)]), 1.2, -1.6)], cast=(2, 3, 0.8))
    s.part([(262, 186), (270, 188), (280, 185), (288, 192), (284, 201), (276, 206), (266, 199)], "plum", 0.5, 5, [([(268, 189), (277, 203)], 1.6, -2.2), ([(280, 188), (278, 204)], 1.4, 1.8)])
    s.limb([(292, 200, 6), (296, 214, 5.4), (284, 221, 4.4)], "plum", 0.2, [([(290, 210), (301, 212)], 1.4, -2)], cast=(2, 3, 1.0))
    hand(s, 282, 221, "fair", 176, 0.85, 0.2)
    hand(s, 266, 224, "fair", 8, 0.8, 0.2, -0.1)
    s.sunless[(s.own == 3) & (YY > 184)] = 1  # she sits in his shade


def mother_and_child(s):
    """4 and 5. One blanket, two heads."""
    s.who, s.low = 4, True
    s.ground = 298
    s.part([(176, 280), (186, 270), (206, 270), (222, 276), (226, 288), (216, 296), (190, 297), (177, 291)], "wool", 0, 8, [([(182, 280), (200, 286), (220, 284)], 2, -2.6)], cast=(4, 5, 1.6))
    f = Frame(204, 268, 22, -68)
    hair = [(194, 256), (206, 255), (216, 262), (214, 274), (206, 284), (196, 290), (186, 292), (183, 284), (188, 276), (188, 264)]
    s.part(hair, "dark", 0.2, 7, [([(196, 260), (192, 276), (188, 290)], 1.6, 2.4), ([(204, 260), (198, 280)], 1.4, -2)], cast=(3, 3, 1.0))
    full_face(s, f, "tan")
    s.part(f([(-0.42, 0.5), (-0.36, 0.28), (-0.1, 0.2), (0.08, 0.14), (0.3, 0.24), (0.42, 0.46), (0.48, 0.2), (0.24, -0.06), (-0.16, -0.08), (-0.44, 0.1), (-0.52, 0.4)]), "dark", 0.3, 4)
    s.limb([(212, 271, 4), (222, 272, 6)], "tan", 0.6)
    body = [(218, 262), (228, 254), (244, 253), (260, 258), (276, 253), (292, 250), (308, 256), (326, 268), (344, 276), (352, 286), (348, 297), (326, 300), (300, 298), (272, 302), (244, 300), (226, 302), (214, 296), (214, 282), (218, 272)]
    folds = [([(292, 252), (284, 274), (270, 300)], 4, 5), ([(294, 252), (304, 276), (306, 298)], 3.6, 4), ([(290, 262), (288, 298)], 3, -4), ([(308, 258), (326, 280), (346, 292)], 3, 3.4), ([(262, 260), (258, 280), (250, 300)], 3, -3.4), ([(240, 256), (240, 276)], 3, 2.5)]
    m = s.part(body, "check", 0.1, 15, folds, cast=(6, 6, 1.6))
    woven(s, m)
    s.who = 5
    g = Frame(230, 280, 18, -34)
    s.part(g([(-0.44, 0.6), (-0.5, 0.2), (-0.24, -0.08), (0.14, -0.1), (0.46, 0.12), (0.5, 0.5), (0.4, 0.78), (-0.3, 0.8)]), "ginger", -1.0, 6, cast=(1, 3, 1.2))
    # Neck, shoulder and a small sleeve, running on under the blanket.
    smock = [(230, 291), (237, 286), (246, 285), (258, 287), (268, 292), (270, 300), (250, 303), (232, 302), (226, 297)]
    s.part(smock, "teal", 0.2, 8, [([(240, 287), (244, 300)], 1.6, -2)], cast=(2, 4, 1.4))
    full_face(s, g, "tan", True)
    s.part(g([(-0.44, 0.5), (-0.46, 0.1), (-0.1, -0.12), (0.34, 0.02), (0.47, 0.46), (0.34, 0.33), (0.1, 0.3), (-0.12, 0.27), (-0.32, 0.36)]), "ginger", -0.8, 3, [(g([(0, 0), (0.24, 0.24)]), 1, -1.4)])
    s.limb([(239, 291, 3.8), (236, 297, 3.2), (229, 298, 2.6)], "teal", 0.5, [([(234, 293), (240, 296)], 1.1, -1.5)], cast=(1, 2, 1.0))
    s.limb([(226, 298, 1.9), (223, 297, 1.6)], "tan", 0.5)
    edge = [(243, 296), (250, 291), (262, 288), (274, 290), (284, 296), (280, 303), (262, 305), (244, 304), (236, 302)]
    n = s.part(edge, "check", 0.4, 7, [([(252, 292), (262, 299), (278, 300)], 2, -2.4)], cast=(-1, -2, 1.0))
    woven(s, n)
    # Her arm lies over both.
    s.who = 4
    s.limb([(226, 262, 5.5), (246, 269, 5.4), (254, 277, 4.8)], "linen", 0.2, [([(238, 262), (240, 274)], 1.4, -1.8), ([(248, 266), (246, 276)], 1.2, -1.6)], cast=(1, 4, 1.4))
    s.limb([(254, 277, 3), (246, 285, 2.4)], "tan", 0.2, cast=(1, 2, 0.8))
    hand(s, 245, 286, "tan", 160, 0.85, 0.3)


def woven(s, m):
    """A plain check in the cloth, bent a little by the folds."""
    bend = s.nrm[:, :, 0] * 3 + 1.5 * noise2(H, W, 12, 18, 440)
    a, b = (XX + bend + YY * 0.35) % 13, (YY + bend * 1.4 - XX * 0.1) % 10
    s.tone[m & (a < 3)] -= 0.7
    s.tone[m & (b < 2.4)] -= 0.7
    k = m & (a < 3) & (b < 2.4)
    s.mat[k] = NAMES["wine"]
    s.tone[k] += 0.6


def dwarf(s):
    """6. Flat on his back, belly up, snoring."""
    s.who, s.low = 6, True
    s.ground = 322
    s.part([(22, 306), (30, 296), (50, 294), (70, 300), (74, 314), (62, 323), (34, 323), (22, 316)], "leather", 0, 8, [([(30, 304), (48, 310), (68, 306)], 2, -2.4)], cast=(5, 5, 1.7))
    # Short legs under a hide, thick stockings up.
    for x, y, t in ((160, 298, -0.5), (154, 304, 0.2)):
        s.part([(x - 10, y + 2), (x - 2, y), (x + 1, y - 11), (x + 6, y - 14), (x + 11, y - 10), (x + 11, y + 6), (x + 7, y + 17), (x - 6, y + 16)], "grey", t, 7, [([(x + 2, y - 2), (x + 10, y - 1)], 1.2, -1.6), ([(x, y + 4), (x + 9, y + 5)], 1.2, -1.4)], cast=(5, 4, 1.6))
    s.ink([(157, 292), (163, 291)], "wine", 1.0)
    body = [(62, 300), (66, 282), (76, 268), (92, 259), (108, 258), (122, 266), (130, 280), (134, 296), (134, 316), (116, 324), (86, 325), (66, 320)]
    s.part(body, "blue", 0, 26, [([(100, 260), (98, 324)], 2, -2), ([(124, 276), (118, 300)], 2.4, 2.4), ([(76, 286), (88, 304)], 2.4, -2.4)], cast=(8, 5, 1.8))
    hide = [(112, 300), (120, 284), (132, 280), (146, 288), (156, 296), (158, 310), (152, 321), (134, 326), (116, 325), (108, 314)]
    s.part(hide, "hide", 0, 10, [([(132, 284), (126, 304), (120, 322)], 2.6, 3.4), ([(140, 288), (142, 320)], 2.4, -3)], tex=0.7, seed=8, cast=(4, 4, 1.4))
    belt = [(94, 259), (103, 258), (108, 280), (109, 304), (105, 325), (95, 325), (100, 304), (100, 280)]
    s.part(belt, "leather", -0.2, 4, smooth=False)
    s.part([(98, 281), (108, 280), (109, 290), (99, 291)], "ochre", 1.2, 2, smooth=False)
    s.ink([(101, 284), (106, 284), (106, 287), (101, 287), (101, 284)], "leather", -1)
    f = Frame(51, 290, 26, -78, True)
    s.part(f([(-0.1, -0.08), (0.3, -0.06), (0.54, 0.2), (0.56, 0.56), (0.3, 0.82), (0, 0.7), (-0.3, 0.2)]), "ginger", 0, 7, tex=1, seed=9, cast=(3, 4, 1.2))
    m = side_face(s, f, "ruddy", 0.14, False)
    s.part(f([(-0.4, 0.62), (-0.42, 0.52), (-0.52, 0.5), (-0.68, 0.56), (-0.7, 0.66), (-0.56, 0.7), (-0.44, 0.68)]), "ruddy", 0.7, 3)
    s.part(f([(0.0, 0.46), (0.1, 0.4), (0.18, 0.48), (0.14, 0.62), (0.04, 0.62)]), "ruddy", 0.3, 2.4)
    beard = [(58, 281), (64, 276), (72, 272), (82, 271), (90, 274), (94, 280), (92, 287), (87, 294), (78, 300), (69, 301), (62, 296), (60, 289)]
    strands = [([(62, 284 + k * 3.4), (76, 279 + k * 4.4), (90, 277 + k * 4)], 1.1, 2.6 if k % 2 else -2.6) for k in range(5)]
    s.part(beard, "ginger", 0.7, 9, strands, cast=(2, 4, 1.4))
    for bx, by, dx, dy, n in ((91, 277, 4.6, -1.2, 5), (87, 291, 4.2, 1.2, 3)):  # two braids, ringed
        for k in range(n):
            x, y, w = bx + dx * k, by + dy * k + k * k * 0.25, 3.6 - k * 0.25
            s.part([(x - 3, y), (x, y - w), (x + 3.4, y - w * 0.3), (x + 3, y + w * 0.6), (x, y + w)], "ginger", 0.9 - (k % 2) * 0.7, 3, cast=(1, 2, 0.8))
        s.limb([(x + 3, y - 1.4, 1.5), (x + 3, y + 1.4, 1.5)], "ochre", 1.4)
        s.part([(x + 5, y - 2), (x + 9, y - 2.6), (x + 8, y + 1), (x + 9, y + 3), (x + 5, y + 2)], "ginger", 0.6, 2, smooth=False)
    # Whiskers up to the ear, a thick brow, and a moustache over an open mouth.
    s.part(f([(-0.24, 0.8), (-0.06, 0.68), (0.03, 0.5), (0.14, 0.62), (0.2, 0.84), (0.0, 1.1), (-0.26, 1.08)]), "ginger", 0.6, 4, tex=1, seed=10)
    s.ink(f([(-0.4, 0.38), (-0.26, 0.33), (-0.16, 0.37)]), "ginger", 0.2)
    s.part(f([(-0.46, 0.7), (-0.34, 0.68), (-0.1, 0.8), (-0.02, 0.96), (-0.18, 0.9), (-0.4, 0.78)]), "ginger", 1.0, 2.4)
    s.ink(f([(-0.43, 0.82), (-0.3, 0.85)]), "wine", -2.6)
    s.limb([(70, 304, 7.5), (84, 312, 7), (100, 302, 6)], "blue", 0.4, [([(78, 302), (78, 318)], 1.6, -2.4), ([(90, 302), (94, 312)], 1.4, -2)], cast=(2, 4, 1.4))
    s.limb([(100, 302, 5.2), (103, 300, 5)], "leather", 0.2)
    hand(s, 105, 298, "ruddy", -24, 1.15, 0.4)
    return m


def pedlar(s):
    """7. Young, curled round his knees, one hand under his cheek."""
    s.who, s.low = 7, True
    s.ground = 352
    pack = [(308, 330), (316, 319), (336, 315), (356, 319), (364, 332), (363, 349), (348, 356), (320, 356), (308, 348)]
    s.part(pack, "leather", -0.1, 11, [([(314, 334), (336, 330), (360, 334)], 2, -2.6), ([(336, 318), (338, 354)], 1.8, -2.2)], cast=(6, 4, 1.8))
    s.limb([(312, 318, 6), (358, 313, 6)], "wine", 0.1, [([(326, 310), (327, 324)], 1.2, -2.2), ([(346, 308), (347, 322)], 1.2, -2.2)], cast=(3, 4, 1.2))
    for x, y in ((326, 336), (350, 336)):
        s.part([(x, y), (x + 5, y), (x + 5, y + 5), (x, y + 5)], "ochre", 0.9, 1.6, smooth=False)
    s.part([(350, 334), (360, 333), (362, 340), (359, 346), (352, 346), (348, 341)], "iron", 1.4, 5, cast=(2, 2, 1.0))
    s.who = 7
    # Feet tucked behind.
    for x, y, t in ((150, 340, -0.4), (156, 346, 0.2)):
        s.part([(x, y - 6), (x + 12, y - 7), (x + 22, y - 4), (x + 22, y + 7), (x + 2, y + 8), (x - 5, y + 5), (x - 6, y - 2)], "leather", t, 5.5, [([(x + 10, y - 6), (x + 11, y + 7)], 1.2, -1.6)], cast=(4, 4, 1.6))
    f = Frame(299, 328, 22, 62)
    s.limb([(282, 332, 5.5), (290, 330, 5.5)], "brown", -0.8)
    curls = f([(-0.4, 0.44), (-0.5, 0.2), (-0.36, -0.08), (-0.1, -0.17), (0.18, -0.15), (0.44, 0.0), (0.54, 0.3), (0.48, 0.62), (0.3, 0.6), (-0.3, 0.5)])
    s.part(curls, "crow", -0.7, 7, tex=2.0, seed=12, cast=(2, 4, 1.4))
    full_face(s, f, "brown")
    s.part(f([(-0.42, 0.44), (-0.46, 0.14), (-0.2, -0.08), (0.2, -0.08), (0.46, 0.14), (0.44, 0.5), (0.34, 0.32), (0.2, 0.34), (0.08, 0.24), (-0.08, 0.34), (-0.2, 0.25), (-0.34, 0.34)]), "crow", -0.5, 3, tex=1.6, seed=13)
    body = [(286, 320), (278, 311), (264, 307), (248, 312), (232, 311), (214, 306), (200, 311), (182, 322), (168, 332), (164, 344), (172, 353), (196, 358), (226, 356), (254, 358), (276, 354), (286, 344), (290, 332)]
    folds = [([(212, 308), (202, 330), (190, 354)], 4, 5), ([(216, 308), (226, 332), (230, 354)], 3.6, 4.4), ([(212, 322), (212, 354)], 3, -4), ([(264, 309), (256, 332), (252, 356)], 3.4, 4), ([(248, 316), (240, 336), (242, 354)], 2.8, -3.6), ([(186, 324), (176, 346)], 2.6, 3), ([(272, 314), (272, 350)], 2.4, -2.8)]
    s.part(body, "teal", 0.1, 16, folds, cast=(6, 5, 1.7))
    s.part([(270, 311), (280, 312), (289, 321), (289, 332), (282, 338), (274, 330), (268, 320)], "teal", 0.6, 6, [([(274, 315), (284, 332)], 1.6, -2.2)])
    s.limb([(270, 342, 6), (282, 347, 5.4), (290, 343, 4.6)], "linen", 0, [([(276, 340), (277, 352)], 1.3, -1.8)], cast=(1, 3, 1.2))
    s.limb([(291, 342, 2.6), (294, 341, 2.8)], "brown", 0.4)
    for k in range(3):  # three plain fingers
        s.limb([(295, 338.6 + k * 2.4, 1.2), (300 - (k == 2), 336.6 + k * 2.4, 1.1)], "brown", 1.0 - (k == 1) * 0.9, rim=0.3)


def carter(s):
    """8. A mountain with its back to us; the blanket has given up at the ankles."""
    s.who, s.low = 8, True
    s.ground = 330
    s.part([(396, 312), (404, 303), (424, 303), (436, 310), (436, 324), (420, 331), (402, 330), (395, 322)], "straw", -0.4, 8, [([(402, 312), (418, 318), (434, 314)], 2, -2.4)], tex=0.8, seed=14, cast=(5, 5, 1.6))
    # Two soles side by side in one grey wool.
    for x, y, k in ((565, 312, 0.0), (556, 314, 0.7)):
        s.limb([(540, y - 2, 6), (x - 2, y, 6)], "grey", k - 0.6, cast=(4, 4, 1.5))
        sole = [(x - 3, y - 9), (x + 1, y - 10), (x + 5, y - 7), (x + 5, y - 2), (x + 3, y + 2), (x + 4, y + 6), (x + 1, y + 9), (x - 3, y + 8), (x - 4, y + 3), (x - 5, y - 3)]
        s.part(sole, "grey", k + 0.9, 3.5, cast=(3, 3, 1.3))
        for q in ([(x - 2, y - 6), (x + 3, y - 6)], [(x - 2, y - 4), (x + 2, y - 4)], [(x - 1, y + 6), (x + 1, y + 6)]):
            s.stroke(q, -1.1)  # worn thin at the ball and the heel
    body = [(438, 300), (436, 284), (443, 273), (456, 270), (472, 278), (486, 278), (500, 270), (514, 272), (526, 284), (540, 292), (548, 302), (546, 316), (536, 326), (510, 331), (478, 328), (452, 333), (438, 331), (434, 318)]
    folds = [([(506, 272), (498, 298), (488, 326)], 4.2, 5), ([(508, 272), (518, 298), (524, 326)], 3.6, 4.4), ([(504, 288), (506, 328)], 3, -4), ([(446, 272), (446, 300), (440, 328)], 4, 4.6), ([(472, 280), (464, 304), (462, 328)], 3.2, -4), ([(484, 282), (478, 310)], 2.6, 2.6), ([(530, 290), (536, 322)], 2.4, -2.6), ([(432, 290), (430, 324)], 2.4, -2.6)]
    m = s.part(body, "plum", 0.55, 20, folds, cast=(-6, 6, 1.7))
    for off, name, w in ((0, "linen", 2.4), (7, "wine", 1.2), (-52, "linen", 1.2), (-46, "wine", 1.2)):
        band = m & (np.abs(XX - (526 + off - 0.12 * (YY - 300) + 2.2 * s.nrm[:, :, 0])) < w)
        s.mat[band] = NAMES[name]
    # A patch, well sewn.
    q = s.part([(486, 304), (500, 302), (502, 316), (489, 319)], "ochre", -0.6, 2, smooth=False) & m
    s.nrm[q] = (0, 0.4, 0.9)
    s.ink([(484, 306), (486, 306)], "linen", 0)
    for x, y in ((488, 302), (494, 301), (503, 306), (504, 312), (498, 319), (492, 320), (486, 312)):
        s.ink([(x, y), (x + 1, y)], "linen", 0)
    # The face, turned to us on the pillow, a wide one with a grey beard.
    s.part([(426, 288), (436, 278), (446, 280), (448, 300), (446, 324), (434, 328), (426, 318)], "linen", -0.3, 9, [([(434, 284), (436, 322)], 1.8, -2.4)], cast=(-1, 3, 1.2))
    f = Frame(415, 301, 26, -76)
    beard = f([(-0.42, 0.56), (-0.45, 0.82), (-0.3, 1.1), (0, 1.22), (0.3, 1.1), (0.45, 0.82), (0.42, 0.56)])
    s.part(beard, "silver", -0.5, 7, [(f([(x, 0.7), (x * 0.8, 1.15)]), 1.1, -1.8) for x in (-0.25, 0, 0.25)], cast=(2, 4, 1.2))
    m = s.part(f([(-0.4, 0.3), (0.4, 0.3), (0.42, 0.6), (0.3, 0.78), (0, 0.76), (-0.3, 0.78), (-0.42, 0.6)]), "ruddy", 0.9, 8, rim=0.3, flat=0.4)
    for d in (-1, 1):
        s.stroke(f([(d * 0.28, 0.5), (d * 0.2, 0.54), (d * 0.11, 0.5)]), -3.0, m)
    s.part(f([(-0.06, 0.48), (0.06, 0.48), (0.12, 0.64), (0.05, 0.7), (-0.05, 0.7), (-0.12, 0.64)]), "ruddy", 1.6, 3, cast=(1, 1, 0.7))
    s.part(f([(-0.3, 0.76), (-0.05, 0.72), (0.05, 0.72), (0.3, 0.76), (0.2, 0.86), (0, 0.8), (-0.2, 0.86)]), "silver", 0.6, 2.4)
    cap = f([(-0.46, 0.38), (-0.46, 0.12), (-0.26, -0.1), (0, -0.16), (0.26, -0.1), (0.46, 0.12), (0.46, 0.38), (0, 0.36)])
    s.part(cap, "moss", 0.2, 10, [(f([(x, -0.1), (x * 1.3, 0.34)]), 1.0, 1.7) for x in (-0.24, 0, 0.24)], cast=(2, 3, 1.0))
    s.part(f([(-0.47, 0.26), (0, 0.24), (0.47, 0.26), (0.46, 0.42), (0, 0.4), (-0.46, 0.42)]), "moss", 0.6, 3)
    s.part(f([(-0.12, -0.14), (-0.1, -0.28), (0.08, -0.29), (0.13, -0.15), (0.0, -0.08)]), "linen", 0.5, 3, tex=1, seed=16)
    # The blanket's turned edge, pulled down to his chest.
    s.part([(438, 280), (444, 273), (450, 280), (452, 300), (450, 326), (443, 333), (436, 326), (440, 302)], "plum", 0.8, 5, [([(440, 298), (450, 304)], 1.4, -1.8)], cast=(-2, 2, 1.0))


def grandfather(s):
    """9. On the stool by the warm stones, chin on his chest, hands on his stick."""
    s.who, s.low = 9, False
    s.ground = 262
    for pts in ([(600, 232), (596, 262)], [(626, 232), (630, 262)], [(614, 234), (615, 258)]):
        s.limb([(x, y, 2.2) for x, y in pts], "wood", 0.2, cast=(6, 3, 1.4))
    s.part([(592, 229), (612, 226), (633, 229), (634, 235), (612, 238), (591, 235)], "wood", 0.6, 4, cast=(6, 6, 1.6))
    # Far leg, near leg, boots flat on the floor.
    s.limb([(606, 226, 8), (590, 221, 7), (586, 240, 5.6), (586, 254, 4.6)], "slate", -0.7, cast=(6, 4, 1.5))
    s.part([(580, 249), (592, 249), (593, 259), (570, 260), (569, 256), (576, 253)], "leather", -0.4, 4.5, smooth=False, cast=(5, 2, 1.4))
    s.limb([(616, 227, 9), (598, 225, 7.6), (596, 245, 6), (597, 259, 5)], "slate", 0, [([(604, 218), (602, 234)], 1.6, -2.2), ([(592, 236), (601, 239)], 1.5, -2)], cast=(6, 4, 1.5))
    s.part([(590, 254), (603, 254), (604, 265), (579, 266), (577, 262), (585, 258)], "leather", 0.1, 4.5, smooth=False, cast=(5, 3, 1.5))
    body = [(602, 172), (614, 166), (628, 170), (638, 184), (642, 206), (642, 236), (628, 238), (610, 236), (598, 228), (594, 210), (594, 190)]
    s.part(body, "ochre", -0.1, 14, [([(620, 172), (624, 200), (618, 234)], 3, 4), ([(610, 176), (614, 204), (606, 232)], 2.6, -3.4), ([(632, 186), (634, 234)], 2.6, -3)], cast=(6, 4, 1.5))
    f = Frame(601, 162, 22, -26)
    s.limb([(608, 168, 6), (613, 175, 8)], "fair", -1.1)
    side_face(s, f, "fair", 0.05, False)
    s.part(f([(0.02, 0.5), (0.1, 0.42), (0.17, 0.5), (0.12, 0.64), (0.04, 0.64)]), "fair", 0.4, 2.2)
    s.part(f([(-0.18, 0.12), (0.06, -0.05), (0.32, -0.02), (0.5, 0.2), (0.48, 0.5), (0.3, 0.72), (0.18, 0.62), (0.2, 0.42), (0.06, 0.36), (0.02, 0.22)]), "silver", 0.2, 5, [(f([(0.14, 0.08), (0.36, 0.4)]), 1.2, -1.8)])
    beard = f([(-0.42, 0.69), (-0.3, 0.7), (-0.06, 0.62), (0.1, 0.7), (0.12, 0.94), (0.04, 1.2), (-0.1, 1.48), (-0.26, 1.42), (-0.38, 1.14), (-0.44, 0.9)])
    s.part(beard, "silver", 0.4, 6, [(f([(-0.2, 0.75), (-0.24, 1.1), (-0.18, 1.4)]), 1.3, 2.2), (f([(-0.05, 0.75), (-0.08, 1.2)]), 1.2, -2.2)], cast=(3, 4, 1.2))
    s.stroke(f([(-0.4, 0.78), (-0.24, 0.79)]), -1.8)
    s.limb([(580, 262, 1.4), (586, 203, 1.5)], "wood", 1.0, cast=(4, 2, 1.0))
    s.limb([(626, 184, 7), (622, 204, 6.6), (602, 208, 5.4)], "ochre", 0.4, [([(616, 196), (628, 199)], 1.7, -2.6), ([(610, 200), (612, 214)], 1.4, -2)], cast=(1, 4, 1.3))
    hand(s, 596, 207, "fair", 186, 0.95, 0.15)
    hand(s, 594, 203, "fair", 170, 0.85, 0.1, 0.5)


def aldith(s):
    """Seen from behind, stirring, and looking back over her shoulder at them all."""
    s.who, s.low = 10, False
    s.ground = 252
    for x, d in ((374, -1), (398, 1)):
        s.part([(x - 6, 243), (x + 5, 243), (x + 6 + d, 250), (x + 3 + d * 2, 254), (x - 5 + d * 2, 254), (x - 7 + d, 249)], "leather", 0, 4, cast=(4, 2, 1.5))
    skirt = [(372, 160), (396, 160), (404, 170), (409, 190), (414, 220), (418, 244), (406, 248), (392, 246), (378, 249), (364, 247), (354, 243), (359, 216), (364, 188), (366, 170)]
    folds = [([(376, 166), (370, 200), (364, 246)], 3.4, 5), ([(384, 166), (384, 206), (381, 247)], 3, 4.4), ([(393, 166), (399, 204), (405, 246)], 3.4, 5), ([(380, 168), (377, 208), (373, 247)], 2.4, -4), ([(389, 168), (392, 208), (393, 246)], 2.6, -4.2), ([(400, 176), (408, 212), (412, 244)], 2.2, -2.6)]
    s.part(skirt, "wine", 0, 17, folds, cast=(6, 5, 1.6))
    s.stroke([(356, 240), (365, 244), (378, 246), (392, 243), (405, 245), (416, 241)], -0.8)
    # The stirring arm goes in front of the pot's light, so it is drawn before her back.
    lift = s.arm
    hx, hy = 449 + lift * 5, 131 + lift * 2
    ex, ey = 425 + lift, 149
    spoon = [(hx - 2, hy - 6.5), (hx + 2, hy + 1), (478 + lift * 8, 144)]
    s.limb([(*spoon[0], 1.3), (*spoon[1], 1.3), (*spoon[2], 1.5)], "straw", 0.5)
    s.limb([(ex, ey, 3.9), (hx - 4, hy + 4, 2.7), (hx - 1, hy + 1, 2.4)], "fair", 0.1)
    s.limb([(401, 132, 7), (414, 142, 6.6), (ex, ey, 5.6)], "linen", 0.2, [([(407, 128), (404, 142)], 1.8, -2.2), ([(416, 137), (412, 150)], 1.8, -2.4), ([(ex - 1, ey - 7), (ex - 6, ey + 6)], 1.4, -2)], cast=(2, 3, 1.0))
    s.limb([(ex + 1, ey - 5, 1.8), (ex + 3, ey + 4, 1.8)], "linen", 0.9)
    s.limb([(hx - 1, hy + 1, 2.9), (hx + 1, hy, 2.8)], "fair", 0.3)
    for k in range(4):
        s.limb([(hx - 2.4 + k * 1.3, hy - 2.6 + k * 1.5, 0.9), (hx + 1.4 + k * 1.1, hy - 3.2 + k * 1.6, 0.9)], "fair", 0.7 - (k % 2) * 0.7, rim=0.4)
    # Her other hand rests on her hip.
    s.limb([(368, 133, 7), (358, 146, 6.4), (352, 154, 5.4)], "linen", 0.1, [([(362, 134), (368, 146)], 1.8, -2.4), ([(353, 142), (362, 151)], 1.6, -2.2)], cast=(3, 4, 1.1))
    s.limb([(352, 155, 3.9), (360, 163, 3), (366, 167, 2.6)], "fair", -0.1)
    s.limb([(349, 151, 1.8), (357, 157, 1.8)], "linen", 0.8)
    back = [(376, 121), (392, 121), (403, 126), (407, 134), (402, 148), (398, 162), (384, 165), (370, 162), (367, 148), (362, 134), (366, 126)]
    s.part(back, "linen", 0.1, 14, [([(384, 126), (384, 160)], 2.6, -1.8)], cast=(2, 3, 1.0))
    bodice = [(371, 126), (377, 134), (392, 134), (398, 126), (402, 132), (399, 148), (398, 163), (384, 167), (370, 163), (368, 148), (366, 132)]
    s.part(bodice, "umber", 0.2, 14, [([(384, 136), (384, 162)], 2.2, -2.6), ([(375, 146), (373, 162)], 1.8, -1.6), ([(393, 146), (395, 162)], 1.8, -1.6)])
    for y in range(139, 160, 5):
        s.ink([(382, y), (386, y + 3)], "linen", 0.2)
        s.ink([(386, y), (382, y + 3)], "linen", -0.4)
    # Apron strings, tied in a plain bow.
    s.part([(368, 160), (384, 163), (399, 160), (399, 165), (384, 168), (368, 165)], "linen", 0.3, 3)
    s.part([(384, 166), (380, 172), (380, 190), (377, 204), (381, 205), (385, 190), (386, 172)], "linen", 0.2, 3, cast=(2, 2, 0.8))
    s.part([(385, 166), (389, 173), (390, 186), (394, 197), (391, 199), (386, 186), (384, 172)], "linen", 0, 3, cast=(2, 2, 0.8))
    for d in (-1, 1):
        s.part([(384, 166), (384 + d * 5, 161), (384 + d * 10, 163), (384 + d * 9, 169), (384 + d * 4, 169)], "linen", 0.5, 3.4, [([(384 + d * 3, 166), (384 + d * 8, 165)], 1.2, -1.6)])
    s.part([(382, 163), (387, 163), (387, 169), (382, 169)], "linen", 0.8, 2.4)
    hand(s, 366, 167, "fair", 20, 0.9, 0.3)
    # Head: in profile over her left shoulder, a little bowed.
    f = Frame(381, 107, 22, -8)
    s.limb([(384, 114, 5), (385, 124, 6)], "fair", -0.5)
    side_face(s, f, "fair", 0, False, True)
    s.stroke(f([(-0.43, 0.765), (-0.33, 0.765), (-0.27, 0.73)]), -1.7)
    s.part(f([(0.06, 0.5), (0.13, 0.44), (0.19, 0.51), (0.15, 0.63), (0.08, 0.63)]), "fair", 0.5, 2)
    s.part(f([(-0.36, 0.24), (-0.3, 0.06), (-0.06, -0.06), (0.24, -0.04), (0.48, 0.14), (0.52, 0.42), (0.4, 0.66), (0.24, 0.72), (0.2, 0.5), (0.12, 0.4), (0.0, 0.44), (-0.08, 0.32), (-0.22, 0.2)]), "chestnut", 0.3, 7, [(f([(-0.2, 0.1), (0.1, 0.18), (0.4, 0.5)]), 1.2, -2), (f([(0, 0), (0.3, 0.14), (0.46, 0.44)]), 1.2, 1.6)])
    # One long plait down her back.
    y = 117.0
    for k in range(8):
        w = 4.6 - k * 0.32
        x = 391 - k * 0.7 + (1.2 if k % 2 else -1.2)
        s.part([(x - w, y), (x, y - 3.4), (x + w, y), (x + w * 0.4, y + 4), (x - w * 0.4, y + 4)], "chestnut", 0.5 - (k % 2) * 0.6, 4.4, cast=(2, 2, 0.8))
        y += 5.0
    s.ink([(384, 155), (388, 155)], "linen", 0.8)
    s.limb([(386, 157, 2.2), (385, 163, 0.9)], "chestnut", 0.2)


# Set down on the flags before the fire, as near as they could get.
BOOTS = [(428, 238, "leather", False, 1.0, 0.5), (442, 241, "leather", False, 1.0, 0.9)]
BOOTS += [(478, 238, "check", False, 0.55, 0.3), (487, 240, "check", False, 0.55, 0.6)]
BOOTS += [(536, 238, "umber", True, 0.9, 0.4), (551, 241, "umber", True, 0.9, 0.8)]


def draw_floor_things(s):
    """Boots by the fire and the packs of nine roads."""
    s.who, s.low = 0, False
    for x, y, name, flip, size, tone in BOOTS:
        s.ground = y
        boot(s, x, y, name, flip, size, tone, (-5 if x < 490 else 5, 4, 1.4))
    # A satchel, a bundle and a staff beside the bench.
    s.ground = 250
    s.part([(96, 226), (110, 222), (130, 223), (138, 230), (139, 246), (130, 252), (104, 252), (95, 244)], "leather", 0.1, 8, [([(98, 238), (116, 241), (136, 237)], 1.8, -2.4)], cast=(6, 4, 1.7))
    s.part([(97, 226), (112, 223), (130, 224), (137, 230), (134, 239), (116, 242), (99, 238)], "leather", 0.5, 6)
    s.part([(113, 238), (119, 238), (119, 244), (113, 244)], "ochre", 1.2, 2, smooth=False)
    s.limb([(100, 226, 1.2), (112, 214, 1.2), (128, 214, 1.2), (134, 226, 1.2)], "leather", -0.3)
    s.part([(142, 238), (150, 232), (164, 233), (171, 241), (168, 251), (150, 253), (141, 247)], "linen", -0.2, 8, [([(156, 234), (150, 250)], 1.8, -2.4), ([(158, 234), (166, 248)], 1.8, 2)], cast=(5, 3, 1.6))
    s.part([(153, 233), (150, 226), (155, 229), (158, 224), (161, 229), (165, 227), (161, 234)], "linen", 0.3, 3, smooth=False)


# ---------------------------------------------------------------- light


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def sunlight(pos):
    """How much of the window's sun reaches each place, bars and all; soft with distance."""
    x, up, z = pos[:, :, 0], pos[:, :, 1], np.maximum(0.0, pos[:, :, 2])
    wx, wy = x - SUN[0] * z, BACK - (up + SUN[1] * z)
    soft = 1.0 + z * 0.035
    x0, x1, y0, y1 = WINDOW
    v = smoothstep(x0 - soft, x0 + soft, wx) * smoothstep(x1 + soft, x1 - soft, wx)
    v = v * smoothstep(y0 - soft, y0 + soft, wy) * smoothstep(y1 + soft, y1 - soft, wy)
    v = v * (1 - 0.9 * smoothstep(3.5 + soft, 3.0 - soft * 0.6, np.abs(wx - 166)))
    for b in (137, 150, 183, 196):
        v = v * (1 - 0.55 * smoothstep(1.2 + soft, 0.4, np.abs(wx - b)))
    v = v * (1 - 0.45 * smoothstep(1.2 + soft, 0.4, np.abs(wy - 97)))
    return v * (z > 1)


def toward(pos, spot, reach, wrap, nrm):
    d = np.array(spot, float) - pos
    far = np.linalg.norm(d, axis=2) + 1e-6
    turn = np.clip(((nrm * d).sum(2) / far + wrap) / (1 + wrap), 0, 1)
    return turn / (1 + (far / reach) ** 2)


def shade(s, flicker=None):
    """Light the scene: sun, sky from the window, light thrown back by the floor, fire."""
    n, p = s.nrm, s.pos
    sun = sunlight(p) * (1 - s.sunless)
    # Low sun from behind would leave every near side black; the splay turns it forward.
    way = np.array((-0.9, 1.1, 0.12))
    way /= np.linalg.norm(way)
    turn = np.clip(((n @ way) + 0.12) / 1.12, 0, 1)
    gold = (1.25 + 0.4 * (s.mat == NAMES["flag"])) * sun * turn
    gold += 0.62 * toward(p, (285, 6, 92), 105, 0.5, n) * (1 - 0.4 * s.dull)
    sky = 0.62 * toward(p, (166, 108, 16), 135, 0.45, n) * (1 - 0.3 * s.dull)
    # Light spills round the window's splay on to the plaster beside it.
    near = np.hypot((XX - 166) / 78, (YY - 100) / 60)
    sky += 0.16 * np.clip(1.25 - near, 0, 1) * (p[:, :, 2] < 12)
    room = 0.13 + 0.07 * n[:, :, 1] + 0.05 * n[:, :, 2] - 0.03 * n[:, :, 0]
    room = room * np.interp(YY, [0, 60, 200, 300, 360], [0.55, 0.95, 1.0, 0.95, 0.72])
    room = room * np.interp(XX, [0, 70, 560, 640], [0.72, 1, 1, 0.75])
    ember = 1.6 * toward(p, FIRE, 80, 0.22, n)
    ember = ember * ((p[:, :, 2] > 7) | s.hot) * np.where(p[:, :, 2] == 2, 0.6, 1) * np.where(s.mat == NAMES["flag"], 0.84, 1)
    if flicker is not None:
        ember = ember * flicker
    gold = np.where((p[:, :, 2] < 1) & (YY < 153), 0.6 * gold, gold)
    total = (gold + sky + room * (1 - 0.35 * s.dull) + ember) * (1 - 0.22 * s.dull)
    # A thin veil of lit dust along the sun's way.
    veil = np.zeros((H, W))
    for z in range(4, 118, 3):
        q = np.dstack([XX, BACK + z - YY, np.full((H, W), z)]).astype(float)
        veil += sunlight(q) * (BACK + z - YY >= 0) * (p[:, :, 2] <= z + 30)
    veil = np.minimum(veil / 14, 1) * smoothstep(330, 150, YY)
    wall = (p[:, :, 2] < 1) & (YY < 153)  # the window's own wall gets no sun
    veil = np.where(wall, 0.25 * veil, veil)
    level = 8.2 * np.power(np.maximum(total, 0), 0.62) - 0.35 + s.tone + 0.95 * veil
    idx = np.clip(np.floor(level), 0, STEPS - 1).astype(int)
    idx = clean(idx, s.own == 0, 2)
    warm = (ember * 1.5 + gold * 0.95 - sky * 0.38) / (total + 0.02)
    hue = np.clip(np.floor(warm * 3.4 + 0.75 + 0.18 * noise2(H, W, 6, 9, 380)), 0, 4).astype(int)
    hue = np.where(s.hot & (hue < 3), 3, hue)
    out = np.array(RAMPS)[s.mat, hue, idx]
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    s.idx = idx
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the whole picture


def paint(arm=0, flame=0):
    s = Scene(arm, flame)
    draw_wall(s)
    draw_window(s)
    draw_floor(s)
    draw_hearth(s)
    draw_things(s)
    elf(s)
    draw_floor_things(s)
    hat_man(s)
    old_woman(s)
    grandfather(s)
    aldith(s)
    mother_and_child(s)
    dwarf(s)
    carter(s)
    pedlar(s)
    return s


# ---------------------------------------------------------------- movement and files

FIRE_BOX = (424, 166, 136, 84)  # x, y, width, height of the fire's cell


def flicker(amount):
    """The fire a little stronger or weaker near itself, and no change at the cell's rim."""
    x, y, w, h = FIRE_BOX
    near = np.minimum(np.minimum(XX - x, x + w - 1 - XX) / 34, np.minimum(YY - y, y + h - 1 - YY) / 22)
    return 1 + amount * np.where(YY > 182, smoothstep(0.1, 1, near), 0)


# Middle of the chest, half its width, how deep the rise goes, and the rows to look in.
CHESTS = {
    1: (78, 26, 16, 168, 200),
    2: (233, 19, 20, 176, 215),
    3: (278, 18, 24, 181, 215),
    4: (258, 30, 14, 250, 275),
    5: (257, 18, 8, 284, 302),
    6: (106, 25, 22, 254, 290),
    7: (264, 32, 24, 302, 335),
    8: (454, 24, 24, 266, 300),
    9: (616, 16, 22, 164, 205),
}
ORDER = [0, 1, 2, 3, 9, 10, 4, 5, 6, 8, 7]


def breathe(pic, own, who):
    """One sleeper with the chest a pixel higher: (left, top, picture with clear surround)."""
    mid, half, deep, y0, y1 = CHESTS[who]
    out = np.zeros((H, W, 4), np.uint8)
    rank = np.array([ORDER.index(k) for k in range(11)])[own]
    for x in range(mid - half, min(W, mid + half + 1)):
        rows = [y for y in range(y0, y1) if own[y, x] == who]
        if not rows:
            continue
        top = rows[0]
        end = top + round(deep * math.sqrt(1 - ((x - mid) / (half + 1)) ** 2))
        # Stop where the row to be doubled is hardest to notice.
        ends = [y for y in range(end - 3, end + 3) if y > top + 1]
        if not ends:
            continue
        end = min(ends, key=lambda y: np.abs(pic[y, x].astype(int) - pic[y - 1, x]).sum() + abs(y - end))
        for y in range(top, end):
            if own[y, x] != who or rank[y - 1, x] > rank[y, x]:
                break
            out[y - 1, x] = (*pic[y, x], 255)
    ys, xs = np.nonzero(out[:, :, 3])
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1, out


def strip(cells, path):
    w, h = cells[0].size
    sheet = Image.new(cells[0].mode, (w * len(cells), h))
    for i, c in enumerate(cells):
        sheet.paste(c, (i * w, 0))
    sheet.save(path)


def movement(s, pic):
    info = {"picture": "kitchen.png", "note": "Paste each cell at its x and y. Clear pixels leave the picture as it is."}
    x, y, w, h = FIRE_BOX
    cells = [pic] + [shade(paint(flame=k), flicker(a)) for k, a in ((1, -0.16), (2, 0.14))]
    for c in cells:  # only the cell's own pixels may differ
        diff = (c != pic).any(2)
        diff[y : y + h, x : x + w] = False
        assert not diff.any(), "the fire reaches past its cell"
    strip([Image.fromarray(c[y : y + h, x : x + w]) for c in cells], OUT / "kitchen-fire.png")
    info["fire"] = {"file": "kitchen-fire.png", "cell": [w, h], "x": x, "y": y, "cells": 3}

    other = shade(paint(arm=1))
    ys, xs = np.nonzero((other != pic).any(2))
    ax, ay, aw, ah = xs.min(), ys.min(), np.ptp(xs) + 1, np.ptp(ys) + 1
    assert ay + ah <= y or ax + aw <= x, f"the arm's cell meets the fire's: {ax, ay, aw, ah}"
    strip([Image.fromarray(c[ay : ay + ah, ax : ax + aw]) for c in (pic, other)], OUT / "kitchen-arm.png")
    info["arm"] = {"file": "kitchen-arm.png", "cell": [int(aw), int(ah)], "x": int(ax), "y": int(ay), "cells": 2}

    raised = {k: breathe(pic, s.own, k) for k in range(1, 10)}
    w = max(b[2] - b[0] for b in raised.values())
    h = max(b[3] - b[1] for b in raised.values())
    cells, places = [], []
    for k, (x0, y0, x1, y1, out) in raised.items():
        x0, y0 = int(min(x0, W - w)), int(min(y0, H - h))
        cells.append(Image.fromarray(out[y0 : y0 + h, x0 : x0 + w]))
        places.append({"cell": k - 1, "who": WHO[k - 1], "x": x0, "y": y0})
    strip(cells, OUT / "kitchen-breath.png")
    info["breath"] = {"file": "kitchen-breath.png", "cell": [int(w), int(h)], "cells": 9, "places": places}
    (OUT / "kitchen.json").write_text(json.dumps(info, indent=2) + "\n")


WHO = ["elf on the bench", "man under his hat", "old woman", "mother", "child", "dwarf", "pedlar", "carter", "grandfather"]


def main():
    names = ("kitchen.png", "kitchen-fire.png", "kitchen-breath.png", "kitchen-arm.png", "kitchen.json")
    draft = "--draft" in sys.argv  # look only: the picture alone, to the path that follows
    if not draft and any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    s = paint()
    pic = shade(s)
    if draft:
        Image.fromarray(pic).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    Image.fromarray(pic).save(OUT / "kitchen.png")
    movement(s, pic)


if __name__ == "__main__":
    main()

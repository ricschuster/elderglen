"""Paint shot `the-war`, second picture (story film, note 151): "and empty chairs."

A long hall in Highsill, its table laid for many, seen from a corner. Three have come.
Writes art-source/film/pictures/the-war-table.png (640x360), the strips the-war-table-candle/-cup/-head.png
and the-war-table.json with their places. Refuses to overwrite them unless given --force;
`--draft PATH` paints the picture alone.

The room is measured in centimetres and put on the page by `P`, so every chair, plate and
flag stands where it would.
"""

import math
import sys

import evenglade_tools as T
import numpy as np
import war_tools as K
from evenglade_tools import EVERY, NAMES, OUT, H, W, XX, YY, clean, noise2, rgb, shape, toward, vnoise
from PIL import Image, ImageDraw
from war_tools import Close, Head, big_face

EYE = np.array([-165.0, 186.0, -290.0])  # where we stand: x across the hall, y up, z along it
TURN, TILT, FAR = math.radians(15), math.radians(8.5), 470.0
MID = (330, 152)
X0, X1, Z1 = -262, 250, 900  # the side walls and the far wall
TABLE = (-52, 52, 40, 720, 76)  # left, right, near end, far end, height
REST = {"cup": 0, "head": 0}


def cam(x, y, z):
    dx, dy, dz = x - EYE[0], y - EYE[1], z - EYE[2]
    a, b = dx * math.cos(TURN) - dz * math.sin(TURN), dx * math.sin(TURN) + dz * math.cos(TURN)
    u, d = dy * math.cos(TILT) + b * math.sin(TILT), b * math.cos(TILT) - dy * math.sin(TILT)
    return a, u, d


def P(x, y, z):
    a, u, d = cam(x, y, z)
    d = max(d, 12.0)
    return MID[0] + FAR * a / d, MID[1] - FAR * u / d


def scale(x, y, z):
    return FAR / max(cam(x, y, z)[2], 12.0)


def _plane(axis, at):
    """For every pixel, where its line of sight meets the plane axis = at."""
    a, u = (XX - MID[0]) / FAR, (MID[1] - YY) / FAR
    dy, b = u * math.cos(TILT) - math.sin(TILT), u * math.sin(TILT) + math.cos(TILT)
    dx, dz = a * math.cos(TURN) + b * math.sin(TURN), -a * math.sin(TURN) + b * math.cos(TURN)
    ray = np.dstack([dx, dy, dz])
    k = (at - EYE[axis]) / np.where(np.abs(ray[:, :, axis]) < 1e-6, 1e-6, ray[:, :, axis])
    return EYE + ray * k[:, :, None], k > 0


def poly(pts):
    """A polygon through places in the room, cut where it passes behind us."""
    c = [cam(*p) for p in pts]
    out = []
    for p, q in zip(c, c[1:] + c[:1]):
        if p[2] > 14:
            out.append(p)
        if (p[2] > 14) != (q[2] > 14):
            t = (14 - p[2]) / (q[2] - p[2])
            out.append(tuple(p[i] + (q[i] - p[i]) * t for i in range(3)))
    if len(out) < 3:
        return np.zeros((H, W), bool)
    im = Image.new("L", (W * 3, H * 3))
    ImageDraw.Draw(im).polygon([((MID[0] + FAR * a / d) * 3 + 1, (MID[1] - FAR * u / d) * 3 + 1) for a, u, d in out], fill=1)
    return np.array(im).reshape(H, 3, W, 3).sum((1, 3)) >= 5


class Room(Close):
    """Places are kept in centimetres of the room."""

    here = (0.0, 0.0, 0.0)

    def lay(self, m, name, tone, nrm, pos=None):
        if isinstance(nrm, np.ndarray) and nrm.ndim == 3:  # a drawn figure: its front looks at us
            nrm, pos = nrm * np.array([1, 1, -1]), None
        if pos is None:
            x, y, z = self.here
            k = scale(x, y, z)
            px, py = P(x, y, z)
            pos = np.dstack([x + (XX - px) / k, y - (YY - py) / k, np.full((H, W), float(z))])
        super().lay(m, name, tone, nrm, pos)


# ---------------------------------------------------------------- the hall


def blocks(u, v, high, wide, seed):
    """Dressed stone in courses: a tone for each block, and its joints."""
    row = np.floor(v / high)
    r = vnoise(row * 7.13 + 0.5, row * 3.7 + 0.5, seed)
    uu = u / wide + row * 0.47 + r * 0.6
    col = np.floor(uu + 0.12 * np.sin(row * 5.1 + np.floor(uu)))
    tone = vnoise(col * 5.37 + 0.5, row * 9.1 + 0.5, seed + 1) * 1.1
    fu, fv = (uu + 0.12 * np.sin(row * 5.1 + np.floor(uu))) % 1, (v / high) % 1
    return tone, fu, fv


def draw_shell(s):
    s.lay(EVERY, "void", 0, (0, 0, 1))
    best = np.full((H, W), 1e9)
    for axis, at, name, nrm, seed in ((2, Z1, "stone", (0, 0, -1), 11), (0, X0, "stone", (1, 0, 0), 12), (0, X1, "stone", (-1, 0, 0), 13), (1, 0, "flag", (0, 1, 0), 14), (1, 372, "wood", (0, -1, 0), 15)):
        pos, ok = _plane(axis, at)
        d = np.linalg.norm(pos - EYE, axis=2)
        m = ok & (d < best)
        best = np.where(m, d, best)
        near = np.clip(d / FAR, 0.3, 4)  # centimetres to a pixel
        if name == "stone":
            u, v = (pos[:, :, 0] if axis == 2 else pos[:, :, 2]), pos[:, :, 1]
            tone, fu, fv = blocks(u, v, 38, 74, seed)
            j = (fu < 1.2 * near / 74) | (fv < 1.2 * near / 38)
            tone = np.round(tone * 1.6) * 0.42 + 0.4 * (vnoise(u / 21, v / 9, seed + 5) > 0.55) - 0.35 * (vnoise(u / 17, v / 11, seed + 6) < -0.6)
            tone = np.where(fv > 1 - 2.2 * near / 38, tone + 0.55, tone)
            tone = np.where(j, -1.3, tone)
        elif name == "flag":
            u, v = pos[:, :, 0], pos[:, :, 2]
            tone, fu, fv = blocks(u, v, 66, 92, seed)
            j = (fu < 1.3 * near / 92) | (fv < 1.6 * near / 66)
            tone = np.round(tone * 1.6) * 0.4 + 0.45 * (vnoise(u / 30, v / 23, seed + 5) > 0.4) - 0.3 * (vnoise(u / 26, v / 17, seed + 6) < -0.62)
            tone = np.where(j, -1.4, tone)
        else:
            u, v = pos[:, :, 0], pos[:, :, 2]
            f = (u / 31) % 1
            tone = -0.6 + 0.4 * (vnoise(np.floor(u / 31) * 3.3 + 0.5, v / 300, seed) > 0) + 0.4 * (vnoise(u / 5, v / 90, seed + 1) > 0.4)
            tone = np.where(f < 1.4 * near / 31, -1.8, tone)
        s.lay(m, name, tone, nrm, pos)
    # Roof beams over the hall on stone corbels, each in its own place down the length.
    for z in (840, 660, 470, 270):
        face = poly([(X0, 334, z), (X1, 334, z), (X1, 372, z), (X0, 372, z)])
        low = poly([(X0, 334, z), (X1, 334, z), (X1, 334, z + 34), (X0, 334, z + 34)])
        g = vnoise(XX / 40, YY / 2.6, 20 + z)
        s.here = (0, 350, z)
        s.lay(face, "wood", 0.1 + 0.5 * (g > 0.3) - 0.5 * (g < -0.35), (0, 0, -1))
        s.lay(low, "wood", -0.9 + 0.4 * (g > 0.3), (0, -1, 0))
    # Pegs along the right wall, nearly all bare.
    for i, z in enumerate((250, 300, 350, 400, 450, 500, 550, 600)):
        s.here = (X1 - 6, 178, z)
        post(s, (X1, 176, z), (X1 - 9, 180, z), 1.8, "wood", 0.6)
        if i in (2, 3, 6):
            k = scale(X1 - 6, 120, z)
            x, y = P(X1 - 8, 176, z)
            w = 15 * k
            s.part([(x - 2, y), (x + 2, y), (x + w * 0.8, y + 26 * k), (x + w, y + 96 * k), (x + w * 0.3, y + 92 * k), (x - w * 0.4, y + 98 * k), (x - w, y + 90 * k), (x - w * 0.7, y + 26 * k)], ("dusk", "ash", "umber")[i % 3], 0.2, 8 * k, [([(x, y + 6), (x - w * 0.4, y + 80 * k)], 3 * k, -3 * k), ([(x + 1, y + 6), (x + w * 0.5, y + 84 * k)], 3 * k, 3 * k)], cast=(-4, 2, 1.2, 1))


WINDOW = (-46, 46, 92, 300)  # on the far wall: left, right, sill, spring of the arch
SKYS = [rgb(c) for c in ("6b7488", "8089a0", "98a1b4", "b2b9c6", "c9cdd2")]


def draw_window(s):
    """Tall and gray, at the far end, in a deep splay."""
    a, b, y0, y1 = WINDOW
    arch = [(b * math.cos(t), y1 + 44 * math.sin(t), Z1) for t in np.linspace(0, math.pi, 12)]
    out = [(1.42 * b * math.cos(t), y1 + 62 * math.sin(t), Z1) for t in np.linspace(0, math.pi, 12)]
    splay = poly([(1.42 * a, y0 - 20, Z1), (1.42 * b, y0 - 20, Z1), *out])
    pane = poly([(a, y0, Z1), (b, y0, Z1), *arch])
    s.here = (0, 200, Z1 - 8)
    cx = P(0, 200, Z1)[0]
    s.lay(splay, "stone", 1.6 + 0.4 * (noise2(H, W, 4, 5, 30) > 0.2), (0, 0.3, -0.9))
    s.tone[splay & (XX > cx)] -= 0.7
    s.tone[splay & (YY > P(0, y0, Z1)[1])] += 1.2
    s.tone[T.rim_of(splay)] -= 1.4
    v = np.interp(YY, [P(0, 344, Z1)[1], P(0, y0, Z1)[1]], [1.2, 4.4]) + 0.8 * noise2(H, W, 5, 24, 31)
    idx = clean(np.clip(np.floor(v), 0, 4).astype(int), EVERY, 2)
    s.fix[pane] = np.array(SKYS, float)[idx[pane]]
    lead = []
    for x in (-15, 15):
        lead.append([(x, y0, Z1), (x, y1 + 40, Z1)])
    for y in range(int(y0) + 26, 340, 27):
        w = b if y < y1 else b * math.sqrt(max(0, 1 - ((y - y1) / 44) ** 2))
        lead.append([(-w, y, Z1), (w, y, Z1)])
    for q in lead:
        for x, y in T.trace([P(*p) for p in q]):
            if y < 0:
                continue
            s.fix[y, x] = rgb("4a4f60")
    # Two narrow slits in the left wall.
    for z in (520, 760):
        m = poly([(X0, 130, z), (X0, 130, z + 30), (X0, 268, z + 30), (X0, 284, z + 15), (X0, 268, z)])
        r = poly([(X0, 118, z - 16), (X0, 118, z + 46), (X0, 278, z + 46), (X0, 306, z + 15), (X0, 278, z - 16)])
        s.here = (X0, 200, z)
        s.lay(r, "stone", 1.3, (0.9, 0.2, 0))
        s.fix[m] = rgb("98a1b4")
        s.fix[m & (YY > P(X0, 200, z)[1])] = rgb("b2b9c6")


# ---------------------------------------------------------------- table and chairs


def slab(s, pts, name, tone, nrm, long="z", seed=1):
    m = poly(pts)
    c = np.mean(pts, 0)
    s.here = tuple(c)
    axis = int(np.argmax(np.abs(nrm)))
    pos, _ = _plane(axis, c[axis])
    u, v = (pos[:, :, 0], pos[:, :, 2]) if axis == 1 else (pos[:, :, 1], pos[:, :, 2]) if axis == 0 else (pos[:, :, 1], pos[:, :, 0])
    g = vnoise(u / 3.4, v / 60, seed)
    s.lay(m, name, tone + 0.45 * (g > 0.35) - 0.45 * (g < -0.4), nrm, pos)
    return m, pos


def post(s, a, b, r, name="wood", tone=0.0, cast=True):
    """A round leg or rung between two places."""
    k0, k1 = scale(*a), scale(*b)
    s.here = tuple((np.array(a) + b) / 2)
    return s.limb([(*P(*a), max(0.7, r * k0)), (*P(*b), max(0.7, r * k1))], name, tone, rim=1.0, cast=(2, 1, 0.7) if cast else None)


def chair(s, x, z, q, seed, turn=0.0, out=0.0, name="wood", who=None):
    """A ladder-back; q is the side of the table it stands on: -1 left, 1 right, looking in."""
    r = np.random.default_rng(seed)
    turn = turn + r.uniform(-3, 3)
    c, n = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    x = x + q * out

    def at(u, y, v):  # u from the middle toward the back of the chair, v along the table
        return x + q * (u * c - v * n), y, z + u * n + v * c

    t = float(r.choice([-0.3, 0.0, 0.25]))
    high = 98 + r.uniform(-4, 6)
    foot = np.zeros((H, W), bool)
    for u in (-19, 19):
        for v in (-19, 19):
            foot |= poly([at(u - 5, 0, v - 5), at(u + 5, 0, v - 5), at(u + 5, 0, v + 5), at(u - 5, 0, v + 5)])
    under = poly([at(-24, 0, -24), at(24, 0, -24), at(24, 0, 24), at(-24, 0, 24)])
    s.shadow(foot | under, 0, 1, 1.4, 2)
    far = sorted([(u, v) for u in (-19, 19) for v in (-19, 19)], key=lambda p: -cam(*at(p[0], 40, p[1]))[2])
    back = []
    for u, v in far:
        if u > 0:
            back.append(v)
        post(s, at(u, 0, v), at(u, 45, v), 2.1, name, t - 0.2)
    for v in (-19, 19):
        post(s, at(-19, 18, v), at(19, 18, v), 1.4, name, t - 0.3)
    post(s, at(-19, 24, -19), at(-19, 24, 19), 1.4, name, t)

    def seat():
        m, _ = slab(s, [at(-22, 45, -22), at(21, 45, -21), at(21, 45, 21), at(-22, 45, 22)], "straw", -0.4, (0, 1, 0), seed=seed)
        s.tone[m & ((XX + YY * 2) % 5 < 1)] -= 0.7
        for a, b in (((-22, -22), (-22, 22)), ((21, -21), (21, 21)), ((-22, -22), (21, -21)), ((-22, 22), (21, 21))):
            post(s, at(a[0], 44, a[1]), at(b[0], 44, b[1]), 1.9, name, t + 0.1, False)

    def rest():
        for y, w in ((60, 6.5), (75, 7), (90, 8)):
            pts = [at(20 + (y - 45) * 0.12, y, -19), at(23 + (y - 45) * 0.12, y + 1.5, 0), at(20 + (y - 45) * 0.12, y, 19)]
            top = [(a, b + w, d) for a, b, d in pts][::-1]
            m = poly(pts + top)
            s.here = at(20, y, 0)
            s.shadow(m, 2, 2, 0.6, 1)
            g = vnoise(YY / 1.7, XX / 9, seed + y)
            s.lay(m, name, t + 0.35 + 0.4 * (g > 0.35) - 0.4 * (g < -0.4), (-q * 0.75, 0.2, -0.6))
            s.tone[m & ~T.move(m, 1, 0)] += 0.8
            s.tone[m & ~T.move(m, -1, 0)] -= 0.8
        for v in sorted((-19, 19), key=lambda v: -cam(*at(19, 60, v))[2]):
            post(s, at(19, 44, v), at(19 + (high - 45) * 0.13, high, v), 2.3, name, t + 0.2)
            s.here = at(26, high, v)
            px, py = P(*at(19 + (high - 45) * 0.13, high + 3, v))
            k = scale(*at(26, high, v)) * 3.1
            s.part([(px - k, py), (px, py - k), (px + k, py), (px, py + k)], name, t + 0.6, max(1.0, k))

    if q < 0:  # on our side the back stands before the seat
        seat()
        if who:
            who()
        rest()
    else:
        rest()
        seat()
    return at


def draw_table(s):
    a, b, z0, z1, y = TABLE
    for z in (z0 + 40, z0 + 340, z1 - 40):  # trestles, in the board's shade
        for x in (a + 12, b - 12):
            post(s, (x, 0, z), (x, y - 6, z), 4.4, "wood", -1.0)
        post(s, (a + 4, 3, z), (b - 4, 3, z), 5, "wood", -1.0)
        post(s, (a + 12, 34, z), (b - 12, 34, z), 3, "wood", -1.1)
    under = poly([(a, 0, z0), (b, 0, z0), (b, 0, z1), (a, 0, z1)])
    s.shadow(under, 0, 0, 1.4, 5)
    s.dull[under] = np.maximum(s.dull, 1.6)[under]


def draw_top(s):
    a, b, z0, z1, y = TABLE
    s.here = (a, y - 3, 300)
    side = poly([(a, y - 7, z0), (a, y - 7, z1), (a, y, z1), (a, y, z0)])
    end = poly([(a, y - 7, z0), (b, y - 7, z0), (b, y, z0), (a, y, z0)])
    s.shadow(side | end, 0, 6, 1.4, 3)
    g = vnoise(XX / 30, YY / 1.8, 41)
    pos, _ = _plane(0, a)
    s.lay(side, "wood", 0.0 + 0.4 * (g > 0.3) - 0.4 * (g < -0.4), (-1, 0, 0), pos)
    pos, _ = _plane(2, z0)
    s.lay(end, "wood", 0.2 + 0.4 * (g > 0.3) - 0.4 * (g < -0.4), (0, 0, -1), pos)
    m = poly([(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)])
    pos, _ = _plane(1, y)
    u, v = pos[:, :, 0], pos[:, :, 2]
    near = np.clip(np.linalg.norm(pos - EYE, axis=2) / FAR, 0.3, 4)
    board = np.floor((u - a) / 20.9)
    f = ((u - a) / 20.9) % 1
    g = vnoise(u / 2.6, v / 70 + board * 3.1, 42)
    g2 = vnoise(u / 7, v / 34 + board * 5.3, 43)
    t = 0.45 + 0.35 * np.sin(board * 2.3) + 0.5 * (g > 0.36) - 0.5 * (g < -0.4) - 0.5 * (g2 < -0.62)
    t = np.where(f < 1.3 * near / 20.9, -1.5, t)
    s.lay(m, "wood", t, (0, 1, 0), pos)
    s.tone[m & ~T.move(m, -1, 0)] += 1.0
    s.tone[m & ~T.move(m, 0, 1)] += 0.8
    s.board = m


def disc(x, y, z, r, up=0.0):
    pos, _ = _plane(1, y + up)
    return np.hypot(pos[:, :, 0] - x, pos[:, :, 2] - z) / r


def setting(s, x, z, seed, bare=True):
    """A plate turned down on nothing, a cup, a spoon: laid, and not used."""
    r = np.random.default_rng(seed)
    x, z = x + r.uniform(-2, 2), z + r.uniform(-4, 4)
    y = TABLE[4]
    s.here = (x, y, z)
    q = disc(x, y, z, 12.5)
    m = q <= 1
    s.shadow(m, 1, 1, 1.2, 1)
    s.lay(m, "pewter", 0.0, (0, 1, 0))
    s.tone[m & (q > 0.72)] += 0.7
    s.tone[m & (q > 0.6) & (q < 0.74)] -= 1.0
    side = 1 if x < 0 else -1
    cup(s, x + side * 15, z + 15 + r.uniform(-3, 3), r.uniform(-0.2, 0.3))
    a, b = P(x, y, z - 17), P(x - side * 13, y, z - 18)
    s.ink([a, b], "pewter", 0.7)


def cup(s, x, z, tone=0.0, lift=0.0, tip=0.0):
    y = TABLE[4] + lift
    k = scale(x, y, z)
    px, py = P(x, y, z)
    s.here = (x, y + 4, z)
    w, h = 4.4 * k, 10.5 * k
    d = tip * h
    s.part([(px - w + d, py - h), (px + w + d, py - h), (px + w * 0.9, py), (px, py + w * 0.35), (px - w * 0.9, py)], "clay", tone, max(1.2, w * 0.9), smooth=False, cast=(2, 1, 1.1))
    s.lay(np.hypot((XX - px - d) / (w + 0.2), (YY - py + h) / (w * 0.42)) <= 1, "clay", tone + 1.0, (0, 0.8, 0.3))
    if w > 2.4:
        s.lay(np.hypot((XX - px - d) / (w - 1.1), (YY - py + h) / (w * 0.25)) <= 1, "void", 1, (0, 1, 0))


CANDLE = (4, 238)  # x and z on the board


def candle(s):
    x, z = CANDLE
    y = TABLE[4]
    k = scale(x, y, z)
    px, py = P(x, y, z)
    s.here = (x, y + 2, z)
    q = disc(x, y, z, 8.5)
    s.shadow(q <= 1, 1, 1, 1.0, 1)
    s.lay(q <= 1, "copper", 0.6, (0, 1, 0))
    s.tone[(q <= 1) & (q > 0.78)] += 0.9
    s.here = (x, y + 12, z)
    w, h = 2.5 * k, 21 * k
    m = s.part([(px - w, py - h), (px + w, py - h), (px + w, py), (px - w, py)], "wax", 0.8, max(1.5, w), smooth=False)
    s.limb([(px - w, py - h + 2, 1.0), (px - w * 1.1, py - h * 0.45, 1.5)], "wax", 1.0)
    s.fix[m & (YY < py - h + 3)] = rgb("ffe3a0")
    s.wick = (px, py - h)


TONGUES = [(3.2, 17, 0.4, 0.4), (2.9, 19, -1.2, 0.7), (3.4, 15.5, 1.2, -0.6), (3.0, 18, 0.2, -0.7)]


def flame(pic, wick, k):
    out = pic.copy()
    x, y0 = wick
    wide, high, lean, curl = TONGUES[k]
    t = np.clip((y0 - YY) / high, 0, 1)
    mid = x + lean * t**1.4 + curl * np.sin(t * 5)
    w = wide * np.sin(np.pi * np.clip(t * 0.86 + 0.14, 0, 1)) ** 0.8 * (1.12 - 0.42 * t)
    body = np.where((YY <= y0) & (YY > y0 - high), 1 - np.abs(XX - mid) / np.maximum(0.45, w + 0.4), -1)
    glow = body * (1.1 - 0.5 * np.abs(t - 0.35))
    for edge, c in ((0.0, "e0701f"), (0.24, "f7a02f"), (0.44, "ffcb5c"), (0.66, "fff0b8")):
        out[glow > edge] = rgb(c)
    out[(np.abs(XX - x) <= 0.7) & (YY <= y0 + 1) & (YY > y0 - 4)] = rgb("5a2f2a")
    return out


# ---------------------------------------------------------------- the three who came


def widow(s, k):
    """On the far side, by the candle. She turns her cup and does not drink."""
    x, z = 74, 262
    c = scale(x, 100, z) / 1.38  # drawn at 1.62 pixels to the centimetre
    ox, oy = P(x, 46, z)

    def g(pts):
        return [(ox + a * c, oy + b * c, *(q * c for q in r)) for a, b, *r in pts]

    s.here = (x, 90, z)
    m = s.part(g([(-34, -66), (-18, -78), (16, -79), (36, -66), (42, -30), (42, 12), (-40, 12), (-40, -30)]), "dusk", 0.1, 16 * c, [(g([(20, -70), (26, 0)]), 3, -4), (g([(-20, -70), (-24, 0)]), 3, 4), (g([(2, -60), (0, 0)]), 3, -3)], cast=(6, 3, 1.2, 3))
    del m
    s.limb(g([(-3, -88, 8.5), (-1, -76, 11)]), "fair", -0.6)
    hx, hy = g([(-8, -106)])[0]
    f = Head(hx, hy, 37 * c, 26, -9)
    s.part(f([(0.0, -0.04), (0.36, 0.0), (0.56, 0.28), (0.54, 0.66), (0.36, 0.76), (0.2, 0.4)]), "silver", -0.6, 6, cast=(4, 3, 1.1, 2))
    big_face(s, f, "fair", 0.4, -0.3, 0.9, None, "slate", "ash", 1.0, 0.004, 1.0, 0.8, pinch=0.6)
    mx, my = f.on([(0.0, 0.79)], 0.3)[0]
    for d in range(-2, 3):  # so small, a mouth is one level line
        T.dot(s, round(mx) + d, round(my), "lipred", -0.4 if abs(d) < 2 else 0.4, True)
    top = s.part(f([(-0.37, 0.28), (-0.41, 0.08), (-0.22, -0.09), (0.1, -0.13), (0.42, -0.02), (0.57, 0.26), (0.55, 0.62), (0.44, 0.68), (0.36, 0.4), (0.2, 0.2), (0.0, 0.1), (-0.2, 0.13), (-0.31, 0.21)]), "silver", 0.2, 6, cast=(0, 2, 0.7))
    K.strands(s, top, [f([(-0.1, -0.02), (0.14 + d, 0.03 - d * 0.5), (0.38 + d * 0.6, 0.26), (0.48 + d * 0.5, 0.58)]) for d in (0, 0.07, 0.14)], (-1.0, 0.7), 75)
    T.ear(s, f, "fair", False, 0.31)
    s.part(f([(0.44, 0.62), (0.58, 0.56), (0.66, 0.68), (0.62, 0.84), (0.48, 0.86), (0.4, 0.74)]), "silver", -0.3, 5, cast=(2, 3, 1.0))
    s.part(g([(-24, -74), (-12, -82), (0, -72), (14, -82), (28, -74), (18, -60), (2, -48), (-14, -60)]), "ash", 0.4, 7 * c, [(g([(-18, -73), (1, -62), (22, -73)]), 2, -3)], cast=(0, 3, 1.1))


def widow_arms(s, k):
    x, z = 74, 262
    c = scale(x, 100, z) / 1.38
    s.here = (52, 84, z)
    ox, oy = P(x, 46, z)
    tx, ty = P(34, 82, z - 4)
    dx = (0, 1.5, 0, -1.5)[k]
    g = lambda pts: [(ox + a * c, oy + b * c, r * c) for a, b, r in pts]  # noqa: E731
    s.limb([*g([(-32, -58, 11), (-44, -36, 10)]), (tx - 13, ty - 2, 7 * c)], "dusk", 0.3, [([g([(-52, -40, 0)])[0][:2], g([(-34, -34, 0)])[0][:2]], 2, -3)], cast=(1, 4, 1.2, 2))
    s.limb([*g([(36, -56, 12), (34, -30, 10.5)]), (tx + 17, ty + 1, 7.5 * c)], "dusk", 0.5, [([g([(24, -36, 0)])[0][:2], g([(42, -28, 0)])[0][:2]], 2, -3)], cast=(1, 4, 1.2, 2))
    cup(s, 34, z - 6, 0.4, 0, 0.0)
    if dx:  # the cup's worn stripe goes round
        s.stroke([(tx + dx, ty - 9), (tx + dx, ty - 2)], 1.2)
    s.limb([(tx - 14, ty - 1, 4.4 * c), (tx - 8 + dx * 0.5, ty - 3, 4.2 * c)], "fair", 0.2, cast=(0, 2, 0.9))
    s.limb([(tx + 16, ty + 0, 4.6 * c), (tx + 9 + dx * 0.5, ty - 2, 4.4 * c)], "fair", 0.3, cast=(0, 2, 0.9))
    for i in range(3):
        s.limb([(tx - 8 + dx * 0.5, ty - 6 + i * 2.7, 1.6), (tx - 2.5 + dx, ty - 5 + i * 2.6, 1.3)], "fair", 0.7 - 0.4 * (i % 2), rim=0.9)
        s.limb([(tx + 9 + dx * 0.5, ty - 5 + i * 2.7, 1.6), (tx + 3 + dx, ty - 4 + i * 2.6, 1.3)], "fair", 0.8 - 0.4 * (i % 2), rim=0.9)


def lad(s, k):
    """Near us on this side, his back to us, one shoulder in the candle's light."""
    for v in (-9, 9):
        post(s, (-88, 50, 128 + v), (-50, 50, 128 + v), 8, "umber", -0.4)
        post(s, (-50, 48, 128 + v), (-54, 6, 128 + v), 6, "umber", -0.6)
        post(s, (-54, 5, 128 + v), (-40, 3, 128 + v), 4.5, "leather", -0.5)
    x, z = -90, 128
    c = scale(x, 100, z) / 1.38
    ox, oy = P(x, 46, z)
    g = lambda pts: [(ox + a * c, oy + b * c, *(q * c for q in r)) for a, b, *r in pts]  # noqa: E731
    s.here = (x, 92, z)
    s.part(g([(-36, -58), (-20, -73), (14, -74), (34, -62), (42, -34), (38, 14), (-36, 14), (-42, -28)]), "slate", 0.0, 17 * c, [(g([(-14, -66), (-20, 6)]), 3.4, -5), (g([(12, -66), (16, 6)]), 3.4, 5), (g([(-28, -52), (-32, 0)]), 3, 4), (g([(26, -56), (30, 0)]), 3, -4)], cast=(5, 4, 1.3, 3), tex=0.6, seed=76)
    s.limb(g([(28, -54, 11), (46, -34, 10), (62, -44, 7.5)]), "slate", 0.4, [(g([(40, -44), (52, -28)]), 2, -3.4)], cast=(1, 4, 1.2))
    s.limb(g([(62, -44, 6), (68, -47, 5.4)]), "brown", 0.2)
    dy = 3.5 * k
    s.limb(g([(2, -84, 8), (0, -70, 10)]), "brown", -0.4)
    s.part(g([(-20, -70), (-8, -79), (6, -76), (20, -79), (27, -70), (14, -60), (-6, -60)]), "wool", 0.1, 6 * c, [(g([(-14, -70), (4, -66), (20, -71)]), 2, -3)], cast=(0, 3, 1.0))
    hx, hy = g([(6 - 3 * k, -99 - dy)])[0]
    f = Head(hx, hy, 36 * c, 60, 12 - 7 * k, True)
    # Turned away: ear, cheek and the back of a cropped head.
    s.part(f([(-0.3, 0.1), (0.0, -0.06), (0.32, 0.04), (0.45, 0.32), (0.42, 0.62), (0.3, 0.84), (0.0, 0.96), (-0.24, 0.92), (-0.35, 0.72), (-0.37, 0.56), (-0.34, 0.4)]), "brown", 0.2, 8 * c, cast=(3, 4, 1.1))
    s.part(f([(-0.3, 0.3), (-0.33, 0.1), (-0.1, -0.09), (0.24, -0.05), (0.47, 0.2), (0.48, 0.54), (0.36, 0.76), (0.2, 0.72), (0.1, 0.52), (0.06, 0.34), (-0.14, 0.24)]), "crow", 0.3, 8 * c, tex=1.4, seed=77)
    T.ear(s, f, "brown", False, 0.02)
    # The candle is beyond him: it finds only the edge of brow, cheek, shoulder and sleeve.
    me = (s.pos[:, :, 2] == z) & np.isin(s.mat, [NAMES[q] for q in ("brown", "slate", "wool", "crow")])
    for d, t in ((2, 0.5), (1, 1.6)):
        rim = me & ~(T.move(me, 0, -d) & T.move(me, d, -d)) & (XX > ox + 4 * c)
        s.nrm[rim] = (0.68, 0.1, 0.72)
        s.tone[rim] = t
        s.sunless[rim] = 0


def far_one(s):
    """At the other end, under the window, somebody eats alone."""
    x, z = 70, 640
    c = scale(x, 100, z) / 1.38
    ox, oy = P(x, 46, z)
    g = lambda pts: [(ox + a * c, oy + b * c, *(q * c for q in r)) for a, b, *r in pts]  # noqa: E731
    s.here = (x, 90, z)
    s.part(g([(-34, -60), (-16, -74), (16, -74), (34, -60), (40, 0), (-40, 0)]), "umber", 0.2, 14 * c, [(g([(4, -66), (2, -10)]), 2, -3)], cast=(3, 2, 1.1, 2))
    hx, hy = g([(-8, -92)])[0]
    n = 36 * c
    s.part([(hx - n * 0.42, hy), (hx - n * 0.3, hy - n * 0.45), (hx + n * 0.1, hy - n * 0.52), (hx + n * 0.44, hy - n * 0.2), (hx + n * 0.4, hy + n * 0.3), (hx, hy + n * 0.5), (hx - n * 0.32, hy + n * 0.4)], "tan", 0.2, 6 * c)
    s.part([(hx - n * 0.38, hy - n * 0.12), (hx - n * 0.32, hy - n * 0.46), (hx + n * 0.1, hy - n * 0.56), (hx + n * 0.5, hy - n * 0.2), (hx + n * 0.46, hy + n * 0.34), (hx + n * 0.2, hy + n * 0.1), (hx - n * 0.05, hy - n * 0.2)], "dark", 0.2, 5 * c)
    T.dot(s, hx - n * 0.22, hy + n * 0.06, "dark", -2.4, True)
    T.dot(s, hx + n * 0.04, hy + n * 0.06, "dark", -2.4, True)
    s.limb(g([(-32, -52, 9), (-46, -34, 8), (-30, -30, 6)]), "umber", 0.4, cast=(0, 2, 1.0))


def folded(s, at):
    """A gray cloak, folded square, on a seat nobody has taken."""
    s.here = at(0, 50, 0)
    for i, (y, w) in enumerate(((47, 18), (53, 17), (58, 16))):
        m0, m1 = [at(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [at(a * w, y + 6, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        side = poly(m0) | poly([m0[0], m0[1], m1[1], m1[0]]) | poly([m0[1], m0[2], m1[2], m1[1]]) | poly([m0[3], m0[0], m1[0], m1[3]])
        s.shadow(side, 1, 1, 1.2, 1)
        s.lay(side, "dusk", -0.4 + 0.3 * i, (-0.5, 0.2, -0.8))
        top = poly(m1)
        s.lay(top, "dusk", 0.9, (0, 1, 0))
        s.tone[side & ~T.move(side, -1, 0)] -= 1.0
    a, b = [P(*at(u, 65, v)) for u, v in ((-15, 4), (15, 6))]
    s.ink([a, b], "straw", 0.6)


# ---------------------------------------------------------------- light


def shade(s):
    n, p = s.nrm, s.pos
    x, z = CANDLE
    glow = 1.5 * toward(p, (x, TABLE[4] + 32, z), 112, 0.4, n)
    glow = glow * (1 - 0.6 * s.sunless) * np.where(s.mat == NAMES["stone"], 0.55, 1)
    # The board keeps the candle off the flags before its near end.
    glow = np.where(s.mat == NAMES["flag"], glow * np.interp(YY, [284, 306], [1, 0.35]), glow)
    glow = glow / (1 + 0.25 * glow)
    day = 1.15 * toward(p, (0, 235, Z1 + 40), 420, 0.42, n)
    slit = 0.3 * toward(p, (X0 - 20, 240, 560), 300, 0.3, n)
    room = 0.115 + 0.05 * n[:, :, 1] - 0.03 * n[:, :, 2]
    # What has no window before it still gets some gray from the sky behind us.
    back = 0.2 * np.clip(-n[:, :, 2] * 0.6 - n[:, :, 0] * 0.5 + 0.3, 0, 1)
    cool = (day + slit) * (1 - 0.6 * s.sunless) + room + back
    total = (glow + cool) * (1 - 0.24 * s.dull)
    skin = np.isin(s.mat, [NAMES[q] for q in T.SKINS])
    level = 6.4 * np.power(np.maximum(total, 0), 0.66) + s.tone * 0.9 - 0.35 + 0.35 * skin
    level = np.where(level > 5.5, 5.5 + (level - 5.5) * 0.6, level)
    wall = np.isin(s.mat, [NAMES["stone"], NAMES["flag"], NAMES["wood"]])
    level = level + 0.12 * wall * noise2(H, W, 7, 13, 95)
    hue = 0.35 + 4.4 * glow / (total + 0.05)
    idx = clean(np.clip(np.floor(level), 0, 8).astype(int), EVERY, 2)
    hq = clean(np.clip(np.floor(hue), 0, 4).astype(int), EVERY, 2)
    out = np.array(T.RAMPS)[s.mat, hq, idx]
    lum = out @ np.array([0.3, 0.59, 0.11])
    gray = np.stack([lum * 0.92, lum * 0.97, lum * 1.12 + 4], 2)
    keep = np.clip(0.42 + 1.3 * glow / (total + 0.05), 0.42, 1)
    keep = np.floor(np.where(skin, np.maximum(keep, 0.8), keep) * 9) / 9
    out = out * keep[:, :, None] + gray * (1 - keep[:, :, None])
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


SEATS = [100, 168, 240, 306, 376, 440, 512, 580, 650]


def scene(pose=None):
    p = {**REST, **(pose or {})}
    s = Room(0)
    T.LEAN[0] = None
    draw_shell(s)
    draw_window(s)
    draw_table(s)
    r = np.random.default_rng(7)
    # From far to near; on the right side the chairs look at us, on the left we see their backs.
    for i, z in reversed(list(enumerate(SEATS))):
        if z == 240:
            z = 262
        push = {100: 30, 440: 20}.get(z, float(r.uniform(-2, 6)))
        turn = {100: -16, 440: 14}.get(z, 0)
        at = chair(s, 80, z, 1, 100 + i, turn, push)
        if z == 100:
            folded(s, at)
        if z == 262:
            widow(s, p["cup"])
        if z == 650:
            far_one(s)
    draw_top(s)
    for i, z in reversed(list(enumerate(SEATS))):
        setting(s, 32, 262 if z == 240 else z, 200 + i) if z not in (240,) else None
        setting(s, -32, z - 14, 230 + i)
    candle(s)
    widow_arms(s, p["cup"])
    for i, z in reversed(list(enumerate(SEATS))):
        q = z - 12
        if z == 168:
            continue
        if z == 100:
            q = 128
            lad_chair(s, q, i, p["head"])
            continue
        push, turn = ({306: (42, 30)}).get(z, (float(r.uniform(-2, 6)), 0))
        chair(s, -84, q, -1, 120 + i, turn, push)
    return s


def lad_chair(s, z, i, k):
    chair(s, -84, z, -1, 120 + i, 0, 8, who=lambda: lad(s, k))


def main():
    draft = "--draft" in sys.argv
    names = [f"the-war-table{q}" for q in (".png", "-candle.png", "-cup.png", "-head.png", ".json")]
    if not draft and any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    s = scene()
    bare = shade(s)
    rest = flame(bare, s.wick, 0)
    if draft:
        Image.fromarray(rest).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    Image.fromarray(rest).save(OUT / "the-war-table.png")
    x, y, m, row = K.cells([flame(bare, s.wick, k) for k in range(4)])
    info = {
        "picture": "the-war-table.png", "size": [W, H],
        "note": "Paste each cell at its place; column 0 is the picture at rest. No strip shares a pixel with another.",
        "layers": ["cup", "head", "candle"],
        "candle": {"file": "the-war-table-candle.png", "cell": T.sheet([row], OUT / "the-war-table-candle.png"), "at": [x, y], "frames": 4, "fps": 8, "order": [0, 1, 0, 2, 3, 0, 2, 1], "note": "loops"},
    }
    taken = m.copy()
    for name, poses, fps, order, note in (
        ("cup", [1, 2, 3], 3, [0, 1, 2, 3], "the old woman turns her cup; loops, slowly, with a rest of a second at 0"),
        ("head", [0.5, 1], 6, [0, 1, 2], "once: 0, at about 2 s 1 for two ticks (a third of a second), then 2 and stay: the young man lifts his head"),
    ):
        looks = [rest] + [flame(shade(scene({name: k})), s.wick, 0) for k in poses]
        x, y, m, row = K.cells(looks, only=~taken)
        lost = np.any([(q != rest).any(2) for q in looks], 0) & taken
        print(name, x, y, "gives way in", int(lost.sum()), "pixels", flush=True)
        taken |= m
        info[name] = {"file": f"the-war-table-{name}.png", "cell": T.sheet([row], OUT / f"the-war-table-{name}.png"), "at": [x, y], "frames": len(row), "fps": fps, "order": order, "note": note}
    K.save_json("the-war-table.json", info)


if __name__ == "__main__":
    main()

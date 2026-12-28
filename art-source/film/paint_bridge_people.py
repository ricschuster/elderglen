"""Paint the people of the three bridge shots of the story film (note 151).

Writes art/film/bridge-people-goodbye.png, -down.png and -back.png (transparent cells) and
bridge-people.json, which says where each cell goes and in what order. Refuses to overwrite
them unless given --force. With --sheet it also makes the review pictures.

Every pixel is a cloth and a step on that cloth's ramp, as in the kitchen. The ramps are mixed
for each shot's light: deep blue with a rose rim from the right before dawn, pale and cold in the
frost, warm in spring. A figure is built from rounded shapes in its own small frame, with its feet
at 0, 0 and up as minus y; facing left turns the shapes over but never the light.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "film"))
OUT = ROOT / "art" / "film"
REVIEW = ROOT / "art-source" / "build" / "film" / "review"
BIG = 4  # shapes are drawn this much larger, then taken where half a pixel is covered

# ---------------------------------------------------------------- colour and light

DYES = {
    "fair": "e2a882", "tan": "c48660", "brown": "8f5a40", "ruddy": "d8906e",
    "linen": "dccdaa", "wine": "93393f", "moss": "6f7c45", "slate": "5d6f8a", "ochre": "c49240", "umber": "7a5439",
    "grey": "8d877f", "teal": "3f7572", "rust": "b05e36", "plum": "74496a", "wool": "ad9878", "leather": "7c4c2e",
    "blue": "46669c", "straw": "dbb660", "cream": "e9dcbd", "black": "453c46", "rose": "c26f72", "pine": "3f6349",
    "chestnut": "7e4727", "dark": "4b3230", "silver": "cfcac2", "blond": "d0a75c", "ginger": "c56a30", "crow": "3c3242",
    "stone": "8f8b92", "snow": "dfe8f0", "wood": "7d5a3e", "rope": "b7986a", "paper": "eee3c4", "post": "8a4a38",
}


def rgb(t):
    return np.array([int(t[i : i + 2], 16) for i in (0, 2, 4)], float)


class Light:
    """What a cloth looks like in this shot, and where the light comes from."""

    def __init__(self, name, ink, sun, way, deep, reach, veil=(0, 0, 0), k=0.0, wash=0.0, rim=None, cast=(0, 0, 0), dark=90):
        self.name, self.ink, self.sun, self.way = name, np.array(ink, float), np.array(sun, float), way
        self.deep, self.reach, self.veil, self.k, self.wash = deep, reach, np.array(veil, float), k, wash
        self.rim, self.cast, self.dark = rim, cast, dark

    def ramp(self, dye):
        c = rgb(DYES[dye])
        lum = c @ np.array([0.3, 0.59, 0.11])
        c = c * (1 - self.wash) + lum * self.wash
        c = c * (1 - self.k) + self.veil * self.k * (0.35 + lum / 180) if self.k else c
        c = np.clip(c, 0, 255)
        out = [self.ink * (1 - t) + c * t for t in self.deep]
        out += [c * (1 - t) + self.sun * t for t in self.reach]
        return np.array(out)


SPRING = Light("spring", (40, 26, 46), (255, 244, 196), (-0.72, -0.7), (0.12, 0.42, 0.72, 1.0), (0.2, 0.42, 0.66), cast=(22, 58, 44), dark=120)
FROST = Light("frost", (38, 40, 70), (240, 246, 252), (-0.62, -0.78), (0.12, 0.42, 0.72, 1.0), (0.2, 0.42, 0.66), (150, 166, 200), 0.24, 0.18, cast=(70, 92, 142), dark=120)
DAWN = Light("dawn", (13, 15, 38), (116, 132, 186), (0.75, -0.6), (0.1, 0.36, 0.68, 1.0), (0.2, 0.4, 0.6), (58, 76, 138), 0.72, 0.1, rim=(222, 142, 152), cast=(10, 12, 34), dark=130)

# ---------------------------------------------------------------- the frame a figure is painted in


def blur(a, sigma):
    n = max(1, math.ceil(sigma * 2.5))
    k = np.exp(-((np.arange(-n, n + 1) / sigma) ** 2) / 2)
    k /= k.sum()
    for axis in (0, 1):
        big = np.pad(a, [(n, n) if i == axis else (0, 0) for i in range(2)])
        a = sum(k[i] * np.take(big, np.arange(i, i + a.shape[axis]), axis) for i in range(2 * n + 1))
    return a


def move(m, dy, dx):
    out = np.zeros_like(m)
    h, w = m.shape
    old = m[max(0, -dy) : h - max(0, dy), max(0, -dx) : w - max(0, dx)]
    out[max(0, dy) : h + min(0, dy), max(0, dx) : w + min(0, dx)] = old
    return out


def curve(pts, steps=6):
    p = np.array(pts, float)
    out = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.arange(steps) / steps:
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)))
    return out


def turn(pts, x, y, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(x + px * c - py * s, y + px * s + py * c) for px, py in pts]


class Fig:
    def __init__(self, w, h, ox, oy, light):
        self.w, self.h, self.ox, self.oy, self.light = w, h, ox, oy, light
        self.dye = np.full((h, w), -1)
        self.lev = np.zeros((h, w))
        self.fix = {}
        self.dyes = []
        self.dir, self.dx, self.dy, self.size = 1, 0.0, 0.0, 1.0
        self.casts = []
        self.norim = np.zeros((h, w), bool)

    def at(self, dx=0, dy=0, way=1, size=1.0):
        """Where the next figure stands, which way it faces and how large it is."""
        self.dx, self.dy, self.dir, self.size = dx, dy, way, size
        return self

    def to(self, x, y):
        return self.ox + self.dx + x * self.dir * self.size, self.oy + self.dy + y * self.size

    def mask(self, draw):
        im = Image.new("L", (self.w * BIG, self.h * BIG))
        draw(ImageDraw.Draw(im))
        return np.array(im).reshape(self.h, BIG, self.w, BIG).sum((1, 3)) >= BIG * BIG / 2

    def poly(self, pts, dye, tone=0.0, smooth=True, **k):
        pts = [self.to(*p) for p in (curve(pts) if smooth else pts)]
        return self.put(self.mask(lambda d: d.polygon([(x * BIG, y * BIG) for x, y in pts], fill=1)), dye, tone, **k)

    def oval(self, x, y, rx, ry, dye, tone=0.0, tilt=0, **k):
        ring = [(rx * math.cos(a), ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
        return self.poly(turn(ring, x, y, tilt), dye, tone, smooth=False, **k)

    def limb(self, pts, dye, tone=0.0, **k):
        """A round limb along points of x, y and radius."""

        def draw(d):
            for (ax, ay, ar), (bx, by, br) in zip(pts, pts[1:]):
                n = max(2, int(3 * math.hypot(bx - ax, by - ay)))
                for i in range(n + 1):
                    t = i / n
                    x, y = self.to(ax + (bx - ax) * t, ay + (by - ay) * t)
                    r = (ar + (br - ar) * t) * self.size
                    d.ellipse(((x - r) * BIG, (y - r) * BIG, (x + r) * BIG, (y + r) * BIG), fill=1)

        return self.put(self.mask(draw), dye, tone, **k)

    def put(self, m, dye, tone=0.0, soft=1.6, force=1.0, contact=1.0, under=None):
        if under is not None:
            m = m & under
        if not m.any():
            return m
        if contact:  # the shade this shape leaves on what lies right behind it
            near = (move(m, 1, 0) | move(m, 0, round(-math.copysign(1, self.light.way[0])))) & ~m
            self.lev[near] -= contact
        g = blur(m.astype(float), soft)
        gy, gx = np.gradient(g)
        n = np.hypot(gx, gy) + 1e-6
        k = np.clip(n * soft * 3.4, 0, 1)
        lit = -(gx * self.light.way[0] + gy * self.light.way[1]) / n * k
        if dye not in self.dyes:
            self.dyes.append(dye)
        self.dye[m] = self.dyes.index(dye)
        self.lev[m] = (3.05 + tone + force * 1.75 * lit * np.where(lit < 0, 1.15, 0.9))[m]
        self.norim[m] = False
        for x, y in [p for p in self.fix if m[p[1], p[0]]]:
            del self.fix[x, y]
        return m

    def line(self, pts, by, under=None):
        """A fold: a line one pixel wide that moves the tone under it."""
        for x, y in self.trace(pts):
            if under is None or under[y, x]:
                self.lev[y, x] += by

    def trace(self, pts):
        seen = []
        p = [self.to(*q) for q in pts]
        for (ax, ay), (bx, by) in zip(p, p[1:]):
            n = max(1, round(max(abs(bx - ax), abs(by - ay))))
            for i in range(n + 1):
                q = (math.floor(ax + (bx - ax) * i / n), math.floor(ay + (by - ay) * i / n))
                if q not in seen and 0 <= q[0] < self.w and 0 <= q[1] < self.h:
                    seen.append(q)
        return seen

    def ink(self, pts, dye, tone=0.0):
        """A line one pixel wide in its own cloth."""
        if dye not in self.dyes:
            self.dyes.append(dye)
        for x, y in self.trace(pts):
            self.dye[y, x], self.lev[y, x] = self.dyes.index(dye), 3 + tone
            self.fix.pop((x, y), None)

    def dot(self, x, y, colour):
        x, y = (math.floor(v) for v in self.to(x, y))
        self.fix[x, y] = colour
        self.dye[y, x] = max(self.dye[y, x], 0)

    def cast(self, x, y, rx, ry, lean=0.0):
        """The shadow on the ground, falling away from the light."""
        self.casts.append((*self.to(x, y), rx * self.size, ry * self.size, lean * self.size))

    def picture(self):
        lt = self.light
        inside = self.dye >= 0
        lev = self.lev.copy()
        away = round(-math.copysign(1, lt.way[0]))
        dark = inside & (~move(inside, 0, -away) | ~move(inside, -1, 0))
        lev[dark] -= 0.9
        lev = np.clip(np.floor(lev + 0.5), 0, 6).astype(int)
        lev[inside] = np.maximum(lev[inside], 0)
        ramps = np.array([lt.ramp(d) for d in self.dyes])
        out = np.zeros((self.h, self.w, 4), np.uint8)
        yy, xx = np.mgrid[0 : self.h, 0 : self.w]
        shade = np.zeros((self.h, self.w), bool)
        for x, y, rx, ry, lean in self.casts:
            side = -math.copysign(1, lt.way[0])
            for t in np.linspace(0, 1, 14):
                q = 1 - 0.45 * t
                shade |= ((xx + 0.5 - x - side * lean * t) / (rx * q)) ** 2 + ((yy + 0.5 - y - lean * t * 0.16) / (ry * q)) ** 2 < 1
        out[shade] = (*lt.cast, lt.dark)
        out[inside, :3] = np.clip(ramps[self.dye[inside], lev[inside]], 0, 255)
        out[inside, 3] = 255
        if lt.rim:  # one thin line of the sky's rose on the side of the sunrise
            edge = inside & ~move(inside, 0, -1) & ~self.norim & (yy < self.oy + self.dy - 5)
            c = np.array(lt.rim, float)
            base = out[..., :3].astype(float)
            k = np.where(lev >= 2, 0.62, 0.34)[..., None]
            out[..., :3] = np.where(edge[..., None], base * (1 - k) + c * k, base)
        for (x, y), c in self.fix.items():
            if inside[y, x]:
                out[y, x] = (*[int(v) for v in (lt.ramp(c)[3] if c in DYES else rgb(c))], 255)
        return Image.fromarray(out)


# ---------------------------------------------------------------- how people are made


def elbow(a, b, up, low, bend):
    """Where the joint of a limb sits between its two ends."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(0.1, math.hypot(dx, dy))
    if d >= up + low:
        return a[0] + dx * up / (up + low), a[1] + dy * up / (up + low)
    t = (up * up - low * low + d * d) / (2 * d)
    s = math.sqrt(max(0, up * up - t * t)) * bend
    return a[0] + dx * t / d - dy * s / d, a[1] + dy * t / d + dx * s / d


# hip height, shoulder height, head middle, head rx ry, half shoulder, half hip, arm upper, lower, arm radius, leg radius
KIN = {
    "brim": dict(hip=13, sh=28, head=35.0, rx=5.0, ry=5.4, bs=6.0, bh=5.6, au=7.5, al=7, ar=2.3, lr=2.6, foot=3.7),
    "human": dict(hip=35, sh=60, head=69.0, rx=4.9, ry=6.2, bs=8.4, bh=6.6, au=13, al=12, ar=2.9, lr=3.5, foot=4.6),
    "dwarf": dict(hip=15, sh=36, head=43.0, rx=5.6, ry=5.8, bs=10.2, bh=8.4, au=10, al=9, ar=3.4, lr=3.8, foot=4.8),
}


def hat(f, x, y, kind, dye, band=None, tilt=0, r=9.0, tone=0.0):
    """A hat whose brim's middle is at x, y. We look at it from a little above."""

    def t(pts):
        return turn(pts, x, y, tilt)

    if kind == "none":
        return
    if kind == "scarf":
        return
    brim = f.oval(x, y, r, r * 0.3, dye, tone + 0.5, tilt, soft=1.2, force=0.8)
    f.line(t([(-r + 1.5, r * 0.22), (0, r * 0.3 - 0.6), (r - 1.5, r * 0.22)]), -1.1, brim)
    c = r * 0.56
    if kind == "round":
        top = [(-c, 0.4), (-c * 0.98, -3.4), (-c * 0.62, -6.2), (0, -7), (c * 0.62, -6.2), (c * 0.98, -3.4), (c, 0.4), (0, 1.6)]
    elif kind == "flat":
        top = [(-c, 0.4), (-c * 0.94, -3.6), (-c * 0.7, -4.8), (0, -5.2), (c * 0.7, -4.8), (c * 0.94, -3.6), (c, 0.4), (0, 1.5)]
    elif kind == "tall":
        top = [(-c, 0.4), (-c * 0.8, -5), (-c * 0.2, -10.4), (-c * 0.9, -12.6), (c * 0.24, -12.4), (c * 0.7, -6), (c, 0.4), (0, 1.6)]
    else:  # dented felt
        top = [(-c, 0.4), (-c * 0.92, -4.6), (-c * 0.5, -6.8), (0, -5.7), (c * 0.5, -6.6), (c * 0.9, -4.4), (c, 0.4), (0, 1.6)]
    crown = f.poly(t(top), dye, tone, soft=1.6)
    if band:
        for q in (0.0, -1.0):
            f.ink(t([(-c + 0.6, q - 0.6), (0, q + 0.6), (c - 0.6, q - 0.6)]), band, -0.6 if q else -1.2)
        if kind == "tall":
            f.ink(t([(c * 0.6, -2), (c * 0.9, -7), (c * 0.6, -9)]), "cream", 0.4)
    return crown


def head(f, x, y, k, view, skin, hair, style="short", beard=None, bow=0.0, headgear=None, gear_dye="straw", band=None, tilt=0, r=None, eye=True, mouth=False):
    """A head with its middle at x, y. Views: side, q (three quarters to us), r (three quarters away), back."""
    rx, ry = k["rx"], k["ry"]
    ink = "4a2c30" if f.light.name == "spring" else "3a3450" if f.light.name == "frost" else "141630"
    if style == "long" and view in ("side", "q"):
        f.poly([(x - rx - 0.6, y - 2), (x - rx - 1.4, y + 4), (x - rx - 0.6, y + ry + 4), (x - 1, y + ry + 3), (x + 0.4, y)], hair, -0.6)
    if view == "side":
        f.oval(x, y, rx, ry, skin, 0.35)
        f.oval(x + rx - 0.1, y + 1.0, 1.25, 1.1, skin, 0.7, contact=0)
        cut = [(x + rx * 0.72, y - ry * 0.95), (x + rx * 0.5, y - ry * 0.42), (x - rx * 0.05, y - ry * 0.3), (x - rx * 0.12, y + ry * 0.45), (x - rx * 0.7, y + ry * 0.8), (x - rx * 1.15, y + ry * 0.3), (x - rx * 1.12, y - ry * 0.6), (x - rx * 0.4, y - ry * 1.14)]
        if hair:
            f.poly(cut, hair)
        f.dot(x - 0.6, y + 0.7, skin)
        if eye:
            f.dot(x + rx * 0.62, y - 0.4, ink)
            f.dot(x + rx * 0.62, y + 0.6, ink)
        if mouth:
            f.dot(x + rx * 0.7, y + ry * 0.62, "7e3438")
    elif view == "q":
        f.oval(x, y, rx, ry, skin, 0.4)
        f.oval(x + rx * 0.42, y + 1.3, 1.2, 1.0, skin, 0.9, contact=0.5)
        if hair:
            f.poly([(x + rx * 0.95, y - ry * 0.35), (x + rx * 0.3, y - ry * 0.55), (x - rx * 0.5, y - ry * 0.35), (x - rx * 0.62, y + ry * 0.35), (x - rx * 1.1, y + ry * 0.35), (x - rx * 1.12, y - ry * 0.5), (x - rx * 0.3, y - ry * 1.14), (x + rx * 0.7, y - ry * 0.95)], hair)
        if eye:
            for e in (-0.22, 0.72):
                f.dot(x + rx * e, y - 0.4, ink)
                f.dot(x + rx * e, y + 0.6, ink)
        if mouth:
            f.dot(x + rx * 0.3, y + ry * 0.66, "7e3438")
            f.dot(x + rx * 0.3 + 1, y + ry * 0.66, "7e3438")
    else:
        f.oval(x, y, rx, ry, skin, -0.1)
        side = 0.2 if view == "r" else 0
        f.oval(x + rx * 0.96, y + 0.9, 1.1, 1.5, skin, 0.2, contact=0)
        if view == "back":
            f.oval(x - rx * 0.96, y + 0.9, 1.1, 1.5, skin, 0.2, contact=0)
        f.poly([(x - rx * 1.06, y - ry * 0.4), (x - rx * 0.98, y + ry * 0.5), (x - rx * 0.6, y + ry * 0.92), (x + rx * (0.6 - side), y + ry * 0.92), (x + rx * (0.95 - side), y + ry * 0.45), (x + rx * (1.04 - side), y - ry * 0.4), (x + rx * 0.5, y - ry * 1.12), (x - rx * 0.5, y - ry * 1.12)], hair or "silver")
    if style == "bun":
        f.oval(x - (rx * 1.1 if view in ("side", "q") else 0), y - (0.5 if view in ("side", "q") else -1), 2.5, 2.3, hair, 0.2)
    if style == "plait":
        px = x - rx * 0.8 if view in ("side", "q") else x - 0.5
        for i in range(5):
            f.oval(px + (0.5 if i % 2 else -0.5), y + ry * 0.75 + i * 2.6, 1.9 - i * 0.12, 1.7, hair, 0.3 - (i % 2) * 0.8)
    if beard:
        if view == "side":
            f.poly([(x - rx * 0.1, y + 0.8), (x + rx * 0.5, y + 1.9), (x + rx * 1.0, y + 2.1), (x + rx * 0.95, y + ry * 1.2), (x + rx * 0.5, y + ry * 1.2 + bow), (x - rx * 0.2, y + ry * 1.05)], beard, 0.2)
        elif view == "q":
            f.poly([(x - rx * 0.7, y + 0.6), (x, y + 2.6), (x + rx * 0.5, y + 2.5), (x + rx * 1.0, y + 1), (x + rx * 0.95, y + ry * 1.0), (x + rx * 0.3, y + ry * 1.2 + bow), (x - rx * 0.4, y + ry * 1.05)], beard, 0.2)
    if headgear == "scarf":
        if view in ("side", "q"):
            f.poly([(x + rx * 0.66, y - ry * 1.0), (x + rx * 0.4, y - ry * 0.3), (x + rx * 0.1, y + ry * 0.4), (x + rx * 0.3, y + ry * 1.0), (x - rx * 0.5, y + ry * 1.2), (x - rx * 1.3, y + ry * 0.8), (x - rx * 1.25, y - ry * 0.5), (x - rx * 0.4, y - ry * 1.24)], gear_dye, 0.2)
        else:
            f.poly([(x - rx * 1.15, y - ry * 0.3), (x - rx * 0.9, y + ry * 0.8), (x, y + ry * 1.5), (x + rx * 0.9, y + ry * 0.8), (x + rx * 1.1, y - ry * 0.3), (x + rx * 0.5, y - ry * 1.2), (x - rx * 0.5, y - ry * 1.2)], gear_dye, 0.2)
    elif headgear == "cap":  # a dwarf's close leather cap with a rolled edge
        f.poly([(x - rx * 1.15, y - ry * 0.3), (x - rx * 0.95, y - ry * 1.0), (x - rx * 0.2, y - ry * 1.6), (x + rx * 0.7, y - ry * 1.2), (x + rx * 1.05, y - ry * 0.4), (x, y - ry * 0.35)], gear_dye)
        f.limb([(x - rx * 1.05, y - ry * 0.36, 1.2), (x, y - ry * 0.3, 1.2), (x + rx * 1.0, y - ry * 0.42, 1.2)], band or "wool", 0.4)
    elif headgear and headgear != "none":
        hat(f, x + (0.6 if view in ("side", "q") else 0), y - ry * 0.52, headgear, gear_dye, band, tilt, r or 9.4)


def person(f, kind, view="side", skin="fair", hair="chestnut", style="short", beard=None, top="linen", low="umber", shoes="leather",
           skirt=None, hem=None, vest=None, apron=None, belt=None, coat=False, scarf=None, near=None, far=None, far_front=False, hands=None,
           lean=0.0, bow=0.0, look=0.0, step=(1.6, -1.6), lift=(0, 0), gear="none", gear_dye="straw", band=None, tilt=0, r=None, kneel=0,
           pack=None, bend=(1, 1), drop=0.0, mouth=False, held=None, beardlong=0.0, shadow=True, sleeves=None, headview=None):
    """One standing person. near and far are where the hands are; None lets the arm hang."""
    k = dict(KIN[kind])
    hip, sh, hy = -k["hip"] + drop, -k["sh"] + drop + bow * 0.4, -k["head"] + drop + bow
    side = view == "side"
    broad = 0.72 if side else 0.9 if view in ("q", "r") else 1.0
    bs, bh = k["bs"] * broad, k["bh"] * (0.86 if side else 1)
    sx, hx = lean, 0.0  # where the shoulders and the hips are
    if shadow:
        f.cast(0, 0.2, k["bs"] * 1.05, 2.0 if kind != "human" else 2.4, k["head"] * 0.36)
    # Legs and feet
    bare = shoes in ("fair", "tan", "brown", "ruddy")
    gap = 0.4 if side else k["bh"] * 0.5
    for i, s in ((1, step[1]), (0, step[0])):
        fx = s + (gap if i == 0 else -gap) * (1 if not side else 0.5)
        fy = -lift[i]
        tone = -0.7 if i == 1 else 0
        toe = 1.0 if view in ("side", "q") else 0.55 if view == "r" else 0.1
        if not skirt or fy < -1 or True:
            f.limb([(hx + (gap if i == 0 else -gap) * 0.8, hip, k["lr"] + 0.6), (fx * 0.6 + hx * 0.4, (hip + fy) / 2, k["lr"]), (fx, fy - 3.0, k["lr"] * (0.62 if bare else 0.8))], low, tone)
            if bare:
                f.limb([(fx, fy - 3.6, k["lr"] * 0.6), (fx, fy - 1.6, 1.5)], shoes, tone)
        f.limb([(fx - 0.7, fy - 1.5, 1.55), (fx + k["foot"] * toe, fy - 1.15, 1.35)], shoes, tone + (0.2 if bare else 0))
    # The far arm
    au, al, ar = k["au"], k["al"], k["ar"]
    cloth = sleeves or top

    def arm(hand, shx, tone, turn_, by, on_top=True):
        a = (shx, sh + ar + 0.4)
        h = hand or (shx + 1.4, hip + ar * 0.8)
        e = elbow(a, h, au, al, turn_)
        d = math.hypot(h[0] - e[0], h[1] - e[1]) + 1e-6
        w = (h[0] - (h[0] - e[0]) / d * 2.6, h[1] - (h[1] - e[1]) / d * 2.6)
        f.limb([(*w, ar * 0.6), (*h, ar * 0.72)], skin, tone + 0.4)
        f.limb([(*a, ar + 0.35), (*e, ar), (*w, ar * 0.86)], cloth, tone)
        f.line([(e[0] - 1, e[1] - 0.5), (e[0] + 0.8, e[1] + 1)], -0.8)
        if by:
            by(f, *h)

    items = held or (None, None)
    farx = sx - bs * 0.86 if not side else sx + bs * 0.35
    nearx = sx + bs * 0.86 if not side else sx - bs * 0.1
    if view in ("q",):
        farx, nearx = sx + bs * 0.8, sx - bs * 0.8
    if not far_front:
        arm(far, farx, -0.7, bend[1], items[1])
    # Body
    if coat:
        hem_y = hem if hem is not None else hip + 6
        body = [(sx - bs * 0.55, sh - 0.6), (sx + bs * 0.55, sh - 0.6), (sx + bs, sh + 2.6), (sx * 0.5 + bh * 1.02, hip - 4), (hx + bh * 1.2, hem_y - 0.6), (hx, hem_y + 0.6), (hx - bh * 1.2, hem_y - 0.6), (sx * 0.5 - bh * 1.02, hip - 4), (sx - bs, sh + 2.6)]
    else:
        body = [(sx - bs * 0.55, sh - 0.6), (sx + bs * 0.55, sh - 0.6), (sx + bs, sh + 2.6), (hx + bh, hip - 3), (hx + bh, hip + 1.4), (hx, hip + 2), (hx - bh, hip + 1.4), (hx - bh, hip - 3), (sx - bs, sh + 2.6)]
    if skirt:
        hem_y = hem if hem is not None else -5
        m = f.poly([(hx - bh * 0.85, hip - 4), (hx + bh * 0.85, hip - 4), (hx + bh * 1.15, hip + 3), (hx + bh * 1.42, hem_y - 0.4), (hx + bh * 0.5, hem_y + 0.7), (hx - bh * 0.5, hem_y + 0.8), (hx - bh * 1.42, hem_y - 0.4), (hx - bh * 1.15, hip + 3)], skirt, soft=2.0)
        for q, by in ((-0.5, -0.9), (0.15, 0.8), (0.55, -0.9)):
            f.line([(hx + q * bh * 0.7, hip + 1), (hx + q * bh * 1.5, hem_y - 1.5)], by, m)
        f.line([(hx - bh * 1.3, hem_y - 0.9), (hx + bh * 1.3, hem_y - 0.9)], -0.6, m)
    m = f.poly(body, top, soft=2.0 if kind != "human" else 2.6)
    f.line([(sx - bs * 0.2, hip - 1), (sx + bs * 0.25, (hip + sh) / 2 + 1)], -0.8, m)
    f.line([(sx - bs * 0.55, hip - 2), (sx - bs * 0.4, (hip + sh) / 2 + 3)], -0.7, m)
    if vest:
        v = f.poly([(sx - bs * 0.62, sh), (sx + bs * (0.3 if view in ("side", "q") else 0.62), sh), (sx + bs * (0.45 if view in ("side", "q") else 0.8), hip - 4), (hx + bh * (0.4 if view in ("side", "q") else 0.98), hip + 2), (hx - bh * 0.98, hip + 2), (sx - bs * 0.86, sh + 6)], vest, soft=2.0, under=m)
        if view in ("back", "r"):
            f.line([(sx, sh + 3), (hx, hip)], -0.9, v)
    if apron:
        if view in ("side", "q"):
            f.poly([(hx + bh * 0.1, sh + 6), (hx + bh * 0.9, sh + 7), (hx + bh * 1.15, hip + 3), (hx + bh * 1.2, (hip * 0.35) - 1), (hx + bh * 0.1, hip * 0.35)], apron, 0.2)
        else:
            f.ink([(hx - bh * 0.9, hip - 2), (hx + bh * 0.9, hip - 2)], apron, 0.6)
            f.ink([(hx, hip - 1), (hx - 1.4, hip + 6)], apron, 0.4)
            f.ink([(hx + 1, hip - 1), (hx + 2, hip + 5)], apron, -0.2)
    if belt:
        f.ink([(hx - bh * 0.96, hip - 2.4), (hx, hip - 1.9), (hx + bh * 0.96, hip - 2.4)], belt, -0.6)
    if pack:
        f.poly([(sx - bs * 0.7, sh + 3), (sx + bs * 0.5, sh + 3), (sx + bs * 0.6, sh + 13), (sx - bs * 0.8, sh + 13)], pack, 0.1)
        f.line([(sx - bs * 0.6, sh + 7), (sx + bs * 0.5, sh + 7)], -1)
    # Neck and head
    hxx = sx + look + (1.0 if side else 0.6 if view == "q" else 0)
    f.limb([(sx, sh + 0.5, 2.1 if kind != "human" else 2.6), (hxx - 0.4, hy + k["ry"] * 0.6, 2.0 if kind != "human" else 2.5)], skin, -0.8)
    if far_front:
        arm(far, farx, -0.4, bend[1], items[1])
    head(f, hxx, hy, k, headview or view, skin, hair, style, beard, beardlong, gear, gear_dye, band, tilt, r, mouth=mouth)
    if scarf:
        f.limb([(sx - bs * 0.5, sh + 0.2, 1.7), (sx + 0.4, sh + 1.2, 1.8), (sx + bs * 0.5, sh + 0.2, 1.7)], scarf, 0.2)
        f.limb([(sx - bs * 0.4, sh + 1.6, 1.5), (sx - bs * 0.55, sh + 8, 1.6)], scarf, -0.1)
    arm(near, nearx, 0.1, bend[0], items[0])


# ---------------------------------------------------------------- what they carry


def digits(f, x, y, text, colour):
    """Chalk numerals, three by five pixels each, with x, y as their top left corner in the frame."""
    shapes = {"0": "757575", "1": "262227", "2": "717470", "3": "717171"}
    grid = {
        "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001",
        "5": "111100111001111", "6": "111100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001111",
    }
    del shapes
    px, py = (math.floor(v) for v in f.to(x, y))
    for i, c in enumerate(text):
        for q, on in enumerate(grid[c]):
            if on == "1":
                f.fix[px + i * 4 + q % 3, py + q // 3] = colour


def block(f, x, y, w, h, number="", dye="stone", snow=False, chalk="f2f0e6"):
    """A squared bridge stone with x, y as the middle of its lower front edge."""
    d = 4
    f.poly([(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)], dye, -0.7, smooth=False, soft=1.0, force=0.45)
    f.poly([(x - w / 2, y - h), (x - w / 2 + 3, y - h - d), (x + w / 2 + 3, y - h - d), (x + w / 2, y - h)], "snow" if snow else dye, 0.9, smooth=False, soft=1, force=0.2, contact=0)
    f.poly([(x + w / 2, y - h), (x + w / 2 + 3, y - h - d), (x + w / 2 + 3, y - 2.6), (x + w / 2, y)], dye, -1.9, smooth=False, soft=1, force=0.2, contact=0)
    f.line([(x - w / 2 + 1, y - 2), (x - w / 2 + 4, y - 2)], -0.6)
    f.line([(x + w / 2 - 5, y - h + 2), (x + w / 2 - 2, y - h + 2)], 0.6)
    if number:
        digits(f, x - (len(number) * 4 - 1) / 2, y - h + (h - 5) / 2, number, chalk)

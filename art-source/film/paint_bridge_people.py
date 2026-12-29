"""Paint the people of the three bridge shots of the story film (note 151).

Writes art-source/film/pictures/bridge-people-goodbye.png, -down.png and -back.png (transparent cells) and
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
OUT = ROOT / "art-source" / "film" / "pictures"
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
        self.rim = rim
        self.deep, self.reach, self.veil, self.k, self.wash = deep, reach, np.array(veil, float), k, wash
        self.cast, self.dark = cast, dark

    def ramp(self, dye):
        c = rgb(DYES[dye])
        lum = c @ np.array([0.3, 0.59, 0.11])
        c = c * (1 - self.wash) + lum * self.wash
        c = c * (1 - self.k) + self.veil * self.k * (0.42 + lum / 290 if self.rim is not None else 0.35 + lum / 180) if self.k else c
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
            f.poly([(x + rx * 0.4, y - ry * 1.05), (x + rx * 0.05, y - ry * 0.3), (x - rx * 0.15, y + ry * 0.4), (x + rx * 0.2, y + ry * 1.05), (x - rx * 0.5, y + ry * 1.2), (x - rx * 1.3, y + ry * 0.8), (x - rx * 1.25, y - ry * 0.5), (x - rx * 0.4, y - ry * 1.24)], gear_dye, 0.2)
        else:
            f.poly([(x - rx * 1.15, y - ry * 0.3), (x - rx * 0.9, y + ry * 0.8), (x, y + ry * 1.5), (x + rx * 0.9, y + ry * 0.8), (x + rx * 1.1, y - ry * 0.3), (x + rx * 0.5, y - ry * 1.2), (x - rx * 0.5, y - ry * 1.2)], gear_dye, 0.2)
    elif headgear == "cap":  # a dwarf's close leather cap with a rolled edge
        f.poly([(x - rx * 1.15, y - ry * 0.3), (x - rx * 0.95, y - ry * 1.0), (x - rx * 0.2, y - ry * 1.6), (x + rx * 0.7, y - ry * 1.2), (x + rx * 1.05, y - ry * 0.4), (x, y - ry * 0.35)], gear_dye)
        f.limb([(x - rx * 1.05, y - ry * 0.36, 1.2), (x, y - ry * 0.3, 1.2), (x + rx * 1.0, y - ry * 0.42, 1.2)], band or "wool", 0.4)
    elif headgear and headgear != "none":
        hat(f, x + (0.6 if view in ("side", "q") else 0), y - ry * 0.52, headgear, gear_dye, band, tilt, r or 9.4)


def person(f, kind, view="side", skin="fair", hair="chestnut", style="short", beard=None, top="linen", low="umber", shoes="leather",
           skirt=None, hem=None, vest=None, apron=None, belt=None, coat=False, scarf=None, near=None, far=None, far_front=False, hands=None,
           lean=0.0, bow=0.0, look=0.0, step=(1.6, -1.6), lift=(0, 0), gear="none", gear_dye="straw", band=None, tilt=0, r=None, elbows=(None, None), toe=None,
           pack=None, short=1.0, bend=(1, 1), drop=0.0, mouth=False, held=None, beardlong=0.0, shadow=True, sleeves=None, headview=None):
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
        ahead = toe if toe is not None else 1.0 if view in ("side", "q") else 0.55 if view == "r" else 0.1
        if not skirt or fy < -1 or True:
            f.limb([(hx + (gap if i == 0 else -gap) * 0.8, hip, k["lr"] + 0.6), (fx * 0.6 + hx * 0.4, (hip + fy) / 2, k["lr"]), (fx, fy - 3.0, k["lr"] * (0.62 if bare else 0.8))], low, tone)
            if bare:
                f.limb([(fx, fy - 3.6, k["lr"] * 0.6), (fx, fy - 1.6, 1.5)], shoes, tone)
        f.limb([(fx - 0.7, fy - 1.5, 1.55), (fx + k["foot"] * ahead, fy - (1.15 if toe is None else 0.7), 1.35)], shoes, tone + (0.2 if bare else 0))
    # The far arm
    au, al, ar = k["au"] * short, k["al"] * short, k["ar"]
    cloth = sleeves or top

    def arm(hand, shx, tone, turn_, by, joint):
        a = (shx, sh + ar + 0.4)
        h = hand or (shx + 1.4, hip + ar * 0.8)
        e = joint or elbow(a, h, au, al, turn_)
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
        arm(far, farx, -0.7, bend[1], items[1], elbows[1])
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
        arm(far, farx, -0.4, bend[1], items[1], elbows[1])
    head(f, hxx, hy, k, headview or view, skin, hair, style, beard, beardlong, gear, gear_dye, band, tilt, r, mouth=mouth)
    if scarf:
        f.limb([(sx - bs * 0.5, sh + 0.2, 1.7), (sx + 0.4, sh + 1.2, 1.8), (sx + bs * 0.5, sh + 0.2, 1.7)], scarf, 0.2)
        f.limb([(sx - bs * 0.4, sh + 1.6, 1.5), (sx - bs * 0.55, sh + 8, 1.6)], scarf, -0.1)
    arm(near, nearx, 0.1, bend[0], items[0], elbows[0])


# ---------------------------------------------------------------- what they carry


GLYPH = {  # the same hand as on the bridge
    "0": "111101101101111", "1": "010110010010111", "2": "110001010100111", "3": "110001010001110", "4": "101101111001001",
    "5": "111100110001110", "6": "011100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001110",
}


def digits(f, x, y, text, colour, upto=99):
    """Chalk numerals, three by five pixels each, with x, y as the middle of their top."""
    px, py = f.to(x, y)
    px, py = math.floor(px - (len(text) * 4 - 1) / 2 + 0.5), math.floor(py)
    spots = [(px + i * 4 + q % 3, py + q // 3) for i, c in enumerate(text) for q in range(15) if GLYPH[c][q] == "1"]
    for spot in spots[:upto]:
        f.fix[spot] = colour


def block(f, x, y, w, h, number="", dye="stone", snow=False, chalk="f2f0e6", upto=99, aside=0):
    """A squared bridge stone with x, y as the middle of its lower front edge."""
    d = 4
    f.poly([(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)], dye, -0.7, smooth=False, soft=1.0, force=0.45)
    f.poly([(x - w / 2, y - h), (x - w / 2 + 3, y - h - d), (x + w / 2 + 3, y - h - d), (x + w / 2, y - h)], "snow" if snow else dye, 0.9, smooth=False, soft=1, force=0.2, contact=0)
    f.poly([(x + w / 2, y - h), (x + w / 2 + 3, y - h - d), (x + w / 2 + 3, y - 2.6), (x + w / 2, y)], dye, -1.9, smooth=False, soft=1, force=0.2, contact=0)
    f.line([(x - w / 2 + 1, y - 2), (x - w / 2 + 4, y - 2)], -0.6)
    f.line([(x + w / 2 - 5, y - h + 2), (x + w / 2 - 2, y - h + 2)], 0.6)
    if number:
        digits(f, x + aside, y - h + (h - 5) / 2, number, chalk, upto)


def staff(f, x0, y0, x1, y1):
    f.limb([(x0, y0, 0.8), (x1, y1, 0.8)], "wood", 0.2)


def in_hand(kind, dye, band=None, tilt=0, r=8.5, up=0):
    """A hat held by its brim."""
    return lambda f, x, y: hat(f, x + 1, y - 1 - up, kind, dye, band, tilt, r)


# ---------------------------------------------------------------- shot goodbye


def queen(i):
    """Edony, three quarters from behind, walking right. One of eight cells; two steps in a round."""
    f = Fig(64, 96, 30, 88, DAWN)
    f.cast(0, 0.4, 9, 2.6, 22)

    def foot(q):
        """Five cells on the ground, sliding back 3 px a cell with the bridge, then two in the air."""
        q %= 8
        return (7.5 - 3 * q, 0) if q <= 5 else ((-3.5, 2.8), (3.5, 2.0))[q - 6]

    near, far = foot(i), foot(i + 4)
    a = 2 * math.pi * i / 8  # the near foot lands at 0
    bob = 0.0 if i % 4 in (0, 1) else -1.0
    sway = math.sin(a + 0.6)
    swing = -math.cos(a)  # the near arm goes against the near leg
    for (x, up), tone in ((far, -0.9), (near, 0.0)):
        y = -0.8 if tone else 0
        f.limb([(x * 0.55 + 0.6, -17, 3), (x, -4 - up + y, 2.6)], "crow", tone)
        tip = 1.2 if up > 2.4 else 0  # the heel leaves the ground first
        f.limb([(x - 1.2, -1.9 - up - tip + y, 1.9), (x + 4, -1.3 - up + tip * 0.6 + y, 1.5)], "leather", tone)
    f.dy = bob
    # Of the far arm only the back of a sleeve shows.
    f.limb([(-5, -54, 3), (-7.4 + swing * 0.8, -43, 3), (-7.2 + swing * 2, -33, 2.8)], "post", -1.0)
    front, back = max(near[0], far[0]), min(near[0], far[0])
    w = sway * 1.8
    coat = [(-3, -61), (4, -61.4), (8, -57), (8.4, -48), (6.8, -37.5), (9.4, -24), (10 + front * 0.36, -8.4), (5, -7 + sway * 0.6), (-1 - w, -8.2), (-6, -6.8 - sway * 0.6), (-9.6 + back * 0.3 - w * 0.5, -8.8), (-8.6, -22), (-6.4, -37.5), (-7.4, -48), (-7, -57)]
    m = f.poly(coat, "post", 0, soft=2.8)
    for x0, x1, by in ((-4.6, -7.6 - w, -0.9), (-2.6, -4.6 - w, 0.7), (-1.4, -1.8 - w, -1.3), (1.4, 2.6 - w * 0.6, 0.6), (3.2, 5.6 - w * 0.4, -1.0), (5, 8.4 + front * 0.2, 0.7)):
        f.line([(x0, -36), ((x0 + x1) / 2 - 0.4, -23), (x1, -9.8)], by, m)
    f.line([(-4.4, -50), (-3.2, -42), (-4.6, -38)], -0.9, m)
    f.ink([(-6, -38), (-1, -36.6), (6.6, -38.2)], "leather", -1.0)  # the half belt pulls the big coat in
    f.ink([(-6, -37), (-1, -35.6), (6.6, -37.2)], "post", -1.4)
    f.dot(-4.6, -37.4, "straw")
    # The post carriers' short cape, slipping off a narrow back.
    cape = f.poly([(-2.6, -62), (4.4, -62.4), (8.4, -58.4), (10, -51.4), (6, -48), (-1, -46.6), (-6.4, -48.2), (-8.4, -51.6), (-7.2, -58)], "post", 0.5, soft=2.4)
    for x0, x1 in ((-3, -5.6), (-1.6, -2.4), (3, 3.6)):
        f.line([(x0, -57), (x1, -49)], -0.8, cape)
    f.line([(-7, -51), (-1, -47.8), (9, -51.4)], 0.7, cape)
    # The near arm hangs from a shoulder that is turned forward, with the bundle she takes home.
    bx, by = 8.6 + swing * 2.6, -31.4 + abs(swing) * 0.6
    f.limb([(5.4, -54.6, 3.6), (6.6 + swing * 0.8, -44, 3.5), (bx, by - 1.4, 3.3)], "post", 0.5)
    f.line([(4.6, -46), (8, -43.4)], -1.0)
    f.line([(5.4, -50), (7.4, -47.6)], -0.7)
    f.limb([(bx - 2.6, by - 0.4, 1.1), (bx + 2.6, by - 0.6, 1.1)], "post", 1.0)
    f.limb([(bx + 0.4, by + 1.6, 1.8), (bx + 0.6, by + 2.8, 1.6)], "fair", 0.2)
    lag = swing * 0.8
    sack = f.poly([(bx - 0.8, by + 4), (bx + 1.8, by + 4), (bx + 5 + lag, by + 8), (bx + 5.2 + lag, by + 12.4), (bx + 0.6 + lag, by + 14.8), (bx - 4.2 + lag, by + 12.4), (bx - 3.8 + lag, by + 8)], "linen", 0.1, soft=2)
    f.line([(bx, by + 5), (bx - 2.2 + lag, by + 9)], -1, sack)
    f.line([(bx + 1, by + 5), (bx + 2.6 + lag, by + 10)], -1, sack)
    f.limb([(bx - 2, by + 2.8, 0.9), (bx + 0.4, by + 4, 1.1), (bx + 3, by + 2.6, 0.9)], "linen", 0.8)
    # Head: bent a little to the road. Only hair, and the edge of a cheek under the brim.
    f.limb([(1, -61, 2.7), (3, -65, 2.6)], "fair", -1.0)
    f.oval(4, -68, 4.6, 5.8, "fair", 0.1)
    f.poly([(-0.8, -71), (-1, -66), (0.6, -62.4), (3.2, -61.8), (5, -64.4), (5.6, -67), (6.6, -70), (5, -74), (1, -74)], "silver", 0.1)
    f.line([(1.4, -69), (0.6, -64)], -0.9)
    f.line([(4, -69), (2.6, -64)], -0.8)
    y = -61.8
    for q in range(8):  # the loose braid hangs down the left of her back
        z = 0.6 - q * 0.62 - sway * 0.026 * q * q
        f.oval(z + (0.8 if q % 2 else -0.6), y, 2.4 - q * 0.13, 1.9, "silver", 0.6 - (q % 2) * 0.9, 25 if q % 2 else -25)
        y += 2.7
    z = -4.6 - sway * 1.5
    f.ink([(z - 1, y - 1), (z + 1, y - 1)], "wine", 0.4)
    f.limb([(z, y + 0.4, 1.6), (z - 0.4 - sway * 0.6, y + 3.6, 0.7)], "silver", 0.2)
    hat(f, 3.8, -70.4, "round", "straw", "wine", 6, 13.6, -0.2)
    return f


def cook(i):
    """The cook of the twelfth house, bareheaded, on the road's edge."""
    f = Fig(44, 58, 24, 53, DAWN)
    up = (0, 1.2)[i]
    person(f, "brim", "q", "tan", "ginger", "bun", top="linen", skirt="moss", vest="umber", apron="cream", shoes="tan", scarf="wine",
           near=(-3.6, -15.6), far=(10.4, -27.6 - up), bend=(-1, 1), far_front=True, look=0.6, bow=-0.2 + i * 0.4)
    return f


def shot_goodbye():
    return [
        dict(name="queen", cells=[queen(i) for i in range(8)], at=[150, 200], order=[0, 1, 2, 3, 4, 5, 6, 7], fps=8, layer="deck",
             path=[[128, 203], [498, 199]], step=3,
             note="walks right; x moves 3 px a cell (24 px a second), whole numbers only, and y is deck.far_lane at that x, so the boots do not slide; pass it as people(c), under the near parapet; a shot of 6 to 7 seconds covers about 150 px, for example x 215 to 365"),
        dict(name="cook", cells=[cook(i) for i in range(2)], at=[62, 231], order=[0, 0, 0, 0, 1, 1, 0, 0], fps=2, layer="bank",
             note="stands still; the hand moves a very little"),
    ]


# ---------------------------------------------------------------- shot bridge-down


def chalker(i):
    """A Brimmer on one knee beside a stone, writing its number."""
    f = Fig(62, 54, 24, 48, FROST)
    f.cast(-3, 0, 8, 2.2, 10)
    f.cast(17, 0, 11, 2.2, 6)
    block(f, 17, 0, 21, 12, "34", snow=True, upto=(5, 9, 14, 99)[i])
    hand = [(9.4, -8.6), (11.6, -5.4), (17, -8.2), (6, -14)][i]
    lean, look = [(4.4, 1.4), (4.8, 1.4), (5.4, 1.6), (2.6, 0.6)][i]
    # Kneeling: the back leg lies along the ground, the front foot stands.
    f.limb([(-3, -9, 3.6), (-5.6, -3, 3.2), (-11, -2.4, 2.4)], "slate", -0.7)
    f.limb([(-10.8, -2.4, 1.7), (-14, -1.4, 1.4)], "leather", -0.3)
    f.limb([(-2, -9, 3.7), (4.4, -9.4, 3.3), (4, -3.4, 2.4)], "slate", 0)
    f.limb([(3.4, -1.7, 1.7), (7.4, -1.3, 1.4)], "leather", 0)
    m = f.poly([(-7, -6), (-7.2, -13), (lean - 7, -23.5), (lean - 3.4, -25.8), (lean + 2.6, -25), (lean + 4.4, -21), (3.4, -12), (2.6, -7)], "moss", 0, soft=2.2)
    f.line([(-3, -9), (lean - 3, -18)], -0.9, m)
    f.line([(0.4, -9), (lean + 0.6, -16)], -0.7, m)
    k = KIN["brim"]
    hx, hy = lean + look + 1.4, -31.4 + (0 if i == 3 else 1.4)
    f.limb([(lean, -25, 2.1), (hx - 0.4, hy + 3, 2)], "fair", -0.8)
    head(f, hx, hy, k, "side", "fair", "chestnut", "short", None, 0, "felt", "umber", "rust", 6 if i < 3 else -4, 9.6)
    f.limb([(lean - 3.6, -24.4, 1.7), (lean, -23.4, 1.9), (lean + 3, -24.4, 1.6)], "ochre", 0.4)
    f.limb([(lean - 3.4, -23, 1.6), (lean - 6.8, -17 + (i % 2), 1.4)], "ochre", 0)
    a = (lean - 1, -21.5)
    e = elbow(a, hand, 8, 7.4, -1)
    f.limb([(*a, 2.7), (*e, 2.4), (hand[0] - 1.8, hand[1] - 0.8, 2)], "moss", 0.4)
    f.limb([(hand[0] - 0.8, hand[1] - 0.3, 1.5), (*hand, 1.4)], "fair", 0.5)
    f.dot(hand[0] + 1.6, hand[1] + 0.6, "f6f6f0")
    return f


def haulers(i):
    """The tripod, the stone in its sling and the two dwarves on the rope, all in one cell."""
    f = Fig(140, 124, 48, 104, FROST)
    rise = (0, 2, 4, 7)[i]
    pull = (0, 1.4, 2.6, 4.2)[i]
    ax, ay = 0, -84
    for x, y in ((-27, -2), (13, -18), (28, 4)):
        f.cast(x, y, 3.4, 1.4, 4)
    f.cast(1, -3, 12, 2.4, 6)
    f.limb([(ax + 1, ay - 5, 1.3), (13, -18, 1.8)], "wood", -1.0)
    # Block and tackle
    f.limb([(0, ay + 4, 0.8), (0, ay + 9, 0.8)], "rope", 0)
    sy = -12 - rise
    # The rope from the sheave to the stone, and from the sheave to the hands
    f.ink([(0, ay + 11), (0, sy - 24)], "rope", 0.6)
    f.ink([(1, ay + 11), (1, sy - 24)], "rope", -1.4)
    f.ink([(0, sy - 24), (-9, sy - 12)], "rope", 0.4)
    f.ink([(1, sy - 24), (11, sy - 12)], "rope", -0.4)
    block(f, 0, sy, 22, 13, "30", snow=False)
    f.ink([(-9, sy - 15), (-9, sy), (-8, sy)], "rope", 0.6)
    f.ink([(9, sy - 14), (9, sy), (8, sy)], "rope", 0.2)
    f.limb([(ax - 2, ay - 4, 1.4), (-27, -3, 2)], "wood", 0.3)
    f.limb([(ax + 1, ay - 5, 1.4), (28, 3, 2.1)], "wood", 0.1)
    f.oval(0.5, ay + 10, 2.6, 2.8, "leather", 0.3)
    f.dot(0.5, ay + 10, "straw")
    for q in range(4):
        f.ink([(-3, ay + 1 - q), (4, ay - q)], "rope", 0.6 - (q % 2) * 1.6)
    h1 = (34 + pull, -33 + pull * 0.6)
    h2 = (51 + pull, -25 + pull * 0.4)
    f.ink([(3, ay + 9), h1], "rope", 0.5)
    for n, (x, y, hnd, dyes) in enumerate(((47, 6, h1, ("rust", "umber", "ginger", "leather", "wool")), (63, 0, h2, ("teal", "slate", "silver", "umber", "ochre")))):
        if n == 0:
            continue
        hauler(f, x, y, hnd, dyes, pull, n)
    f.at()
    f.ink([h1, h2], "rope", 0.5)
    hauler(f, 47, 6, h1, ("rust", "umber", "ginger", "leather", "wool"), pull, 0)
    f.at()
    f.ink([(h2[0], h2[1]), (h2[0] + 5, h2[1] + 6), (h2[0] + 7, -8), (h2[0] + 6, -1), (70, 3)], "rope", 0.2)
    return f


def hauler(f, x, y, hand, dyes, pull, n):
    """A dwarf leaning back on a rope, facing left."""
    top, low, hair, boots, trim = dyes
    f.at(x, y, -1)
    hx, hy = -(hand[0] - x), hand[1] - y  # the rope in his own frame
    b = -3.4 - pull * 0.8  # how far he leans back
    f.cast(-1, 0, 11, 2.4, 14)
    f.limb([(-3, -14, 4.6), (-7.6, -8, 4), (-8.4 + n, -3.6, 3.2)], low, -0.8)
    f.limb([(-9.6 + n, -1.7, 1.9), (-4.4 + n, -1.3, 1.7)], boots, -0.7)
    f.limb([(-1, -14, 4.8), (5.6, -10, 4.2), (8.4, -4, 3.3)], low, 0)
    f.limb([(7.4, -1.8, 2.1), (13, -1.4, 1.8)], boots, 0.1)
    f.limb([(6.4, -5, 2.9), (9.4, -5.6, 2.7)], trim, 0.4)
    far = (hx + 3.4, hy - 2.4)
    e = elbow((b + 3, -30), far, 10, 9.5, 1)
    f.limb([(b + 3, -30, 3.4), (*e, 3.3), (far[0] - 2, far[1], 2.6)], top, -0.9)
    f.oval(*far, 2.4, 2.1, "ruddy", -0.2)
    m = f.poly([(b - 5, -36), (b + 4, -36.4), (b + 8.4, -31), (7.4, -18), (7, -11), (0, -9.4), (-8, -11), (-9, -18), (b - 8.4, -30)], top, 0, soft=2.8)
    f.line([(-5, -13), (b - 3, -25)], -0.9, m)
    f.line([(0, -12), (b + 2, -21)], 0.6, m)
    f.line([(3, -12), (b + 4, -23)], -0.8, m)
    f.limb([(-8, -14.6, 1.3), (0, -13, 1.3), (7, -14.6, 1.3)], "leather", -0.8)
    f.dot(3.4, -13.6, "straw")
    f.limb([(b - 4, -35.6, 2), (b + 1, -34.4, 2.4), (b + 5, -35.6, 2)], trim, 0.4)
    k = KIN["dwarf"]
    head(f, b + 1.6, -43 + pull * 0.3, k, "side", "ruddy", hair, "short", hair, 4, "cap", "leather" if n == 0 else "umber", trim)
    e = elbow((b - 1.4, -30), (hx, hy), 10.4, 10, 1)
    f.limb([(b - 1.4, -30, 4), (*e, 3.6), (hx - 2.6, hy + 0.6, 2.8)], top, 0.3)
    f.line([(e[0] - 1.6, e[1] - 2), (e[0] + 1, e[1] + 1)], -1)
    f.limb([(hx - 3.6, hy + 0.8, 3), (hx - 2.4, hy + 0.4, 2.9)], trim, 0.5)
    f.oval(hx, hy, 2.6, 2.2, "ruddy", 0.4)


def carrier(i):
    """A Brimmer bringing a stone down to the pile, three quarters to us and heading left.

    Cells 0 to 3 walk: a foot on the ground moves 1 px right and 3 px up a cell, so it stands still while he
    moves 1 left and 3 down. Cell 4 sets the stone down, cell 5 stands with empty hands beside it."""
    f = Fig(56, 64, 32, 54, FROST)
    f.at(0, 0, -1)
    f.cast(1, 0, 9, 2.1, 12)
    look = dict(view="q", skin="tan", hair="dark", beard="dark", top="wool", low="umber", vest="wine", shoes="leather", gear="round", gear_dye="moss", band="straw",
                r=9.6, bend=(1, -1), far_front=True, shadow=False, toe=0.5)

    def stone(x, y):
        block(f, x, y, 15, 10, "32", aside=0.5)

    if i < 4:
        # fore and aft of each foot; aft is up the slope of the picture
        down = [(3, 0, -3, 0), (-3, 0, 3, 0)]
        up = [(0, 0, 0, 2.6), (0, 2.6, 0, 0)]
        go = [down[q][i] for q in (0, 1)]
        bob = 0 if i % 2 == 0 else -1

        def hold(g, x, y):
            stone(6.4, -13.4 + bob)

        person(f, "brim", lean=-1.0, bow=0.8 + bob, look=0.2, step=(go[0] / 3, go[1] / 3), lift=(up[0][i] - go[0], up[1][i] - go[1]), tilt=-5,
               near=(-0.6, -13 + bob), far=(12.6, -13.6 + bob), held=(None, hold), **look)
        f.limb([(-1, -13 + bob, 1.5), (1.6, -12.8 + bob, 1.3)], "tan", 0.4)
        f.limb([(11.4, -13 + bob, 1.4), (13.6, -13.6 + bob, 1.4)], "tan", 0)
    elif i == 4:
        person(f, "brim", lean=4.4, bow=4.6, look=1.4, drop=4.6, step=(2.6, -1.6), lift=(-2, 1), tilt=8, near=(6.4, -6.6), far=(16, -7.6),
               held=(lambda g, x, y: stone(13, 3), None), **look)
        for x, y in ((6.4, -6.4), (19.4, -7)):
            f.limb([(x, y, 1.5), (x + 0.4, y + 1.8, 1.3)], "tan", 0.4)
    else:
        person(f, "brim", bow=1.0, look=0.8, step=(0.6, -0.6), tilt=5, near=(-7.4, -14.6), far=(8.6, -13.6), **look)
        stone(13, 3)
    return f


def watcher(i):
    """An old Brimmer who has stopped work. He has taken his hat off, and looks east."""
    f = Fig(40, 54, 18, 49, FROST)
    person(f, "brim", "r", "tan", "silver", "short", top="plum", coat=True, hem=-7, low="umber", shoes="leather", scarf="moss",
           near=(8.6, -16), far=(-4.6, -13), bend=(1, 1), look=0.7, bow=i * 0.6, held=(in_hand("felt", "ochre", "wine", 62 + i * 4, 7.6), None))
    return f


def puff(i):
    """A breath in the frost. Four cells: small, larger, thin, gone."""
    im = Image.new("RGBA", (15, 10))
    px = im.load()
    blobs = [[(3.4, 6.4, 2.3)], [(5, 6, 2.9), (8.6, 4.8, 2.4)], [(7, 5, 2.8), (11, 3.6, 2.3)], []][i]
    for y in range(10):
        for x in range(15):
            q = max((1 - math.hypot(x + 0.5 - a, (y + 0.5 - b) * 1.2) / r for a, b, r in blobs), default=-1)
            if q > 0:
                px[x, y] = (246, 249, 253, (170, 150, 90, 0)[i]) if q > 0.35 else (158, 178, 212, (150, 120, 70, 0)[i])
    return im


def shot_down():
    breath = [puff(i) for i in range(4)]
    left = [p.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for p in breath]
    people = [
        dict(name="watcher", cells=[watcher(i) for i in range(2)], at=[62, 230], order=[0, 0, 0, 1, 1, 0], fps=1.5, layer="bank", note="stands on the road and looks east the whole time"),
        dict(name="haulers", cells=[haulers(i) for i in range(4)], at=[553, 318], order=[0, 1, 2, 3, 3, 3, 2, 1, 0, 0], fps=3, layer="bank", note="tripod, stone, rope and both dwarves in one cell"),
        dict(name="carrier", cells=[carrier(i) for i in range(6)], at=[114, 320], order=[0, 1, 2, 3], fps=6, layer="bank", path=[[136, 254], [114, 320]], step=[-1, 3], walk=22, then=[[4, 0.6], [5, 0]],
             note="plays once: 22 cells of walk (3.67 seconds), feet at the path start plus step times the cell; then at the path end cell 4 for 0.6 seconds and cell 5 until the cut"),
        dict(name="chalker", cells=[chalker(i) for i in range(4)], at=[44, 343], order=[0, 0, 1, 1, 2, 2, 3, 3, 3, 3], fps=2, layer="bank", note="play once and stay on cell 3, or start with cell 3: the number grows as he writes"),
    ]
    order = [0, 1, 2, 3, 3, 3, 3, 3]
    for name, x, y, cells, start in (("watcher", 71, 192, breath, 0), ("hauler-1", 580, 272, left, 2), ("hauler-2", 593, 274, left, 5), ("carrier", 110, 275, left, 3), ("chalker", 58, 309, breath, 6)):
        people.append(dict(name=f"breath-{name}", cells=cells, at=[x, y], order=order, fps=4, start=start, layer="bank", anchor="corner",
                           note="top left corner; start is the cell of order to begin with" + ("; moves with the carrier" if name == "carrier" else "")))
    return people


# ---------------------------------------------------------------- shot bridge-back


def back_cast():
    """Everyone on the banks. Three cells each: waiting, half raised, raised."""

    def one(name, at, kind, still, glad, size=(56, 66, 28, 58), way=1, scale=1.0, extra=None, half=None, **both):
        sh = KIN[kind]["sh"]
        low = dict(glad)
        for hand in ("near", "far"):  # on the way up a hand is lower and further out
            if hand in glad and glad[hand][1] < -sh:
                x, y = glad[hand]
                low[hand] = (x + math.copysign(3.4 if kind != "human" else 5, x), -sh + (y + sh) * 0.45)
        low["bow"] = 0.2
        low.update(half or {})
        cells = []
        for i, own in enumerate((still, low, glad)):
            f = Fig(*size, SPRING).at(0, 0, way, scale)
            if extra:
                extra(f, i, "under")
            person(f, kind, **{**both, **own})
            if extra:
                extra(f, i, "over")
            cells.append(f)
        return dict(name=name, cells=cells, at=list(at), order=[0, 1, 2], layer="bank")

    tall = (72, 112, 36, 104)

    def rider(f, i, when):
        """A child on the man's shoulders, behind his head, its shins over his chest."""
        y = -60
        if when == "under":
            f.limb([(0.6, y - 1, 2.2), (6, y - 0.5, 2), (6.6, y + 7, 1.6)], "pine", -0.8)
            f.limb([(-1, y - 13, 1.9), (6, y - 20, 1.7), (8.4, y - 26, 1.4)] if i == 2 else [(-1, y - 13, 1.9), (6.4, y - 15.4, 1.7), (10.4, y - 20.4, 1.4)] if i else [(-1, y - 13, 1.9), (2.4, y - 14, 1.6)], "ochre", -0.6)
            if i:
                f.oval(*((8.8, y - 27.6) if i == 2 else (11, y - 21.8)), 1.5, 1.6, "brown", 0)
            m = f.poly([(-6, y - 16), (0.4, y - 16), (2, y - 12), (1.6, y - 2), (-2, y + 1), (-6.4, y - 1), (-7, y - 10)], "ochre", 0.1, soft=2)
            f.line([(-4, y - 3), (-2, y - 9)], -0.9, m)
            head(f, -2.2, y - 22.6, dict(KIN["brim"], rx=4.5, ry=4.9), "side", "brown", "crow", "short", None, 0, "flat", "straw", "wine", -4, 8, mouth=i > 0)
            return
        f.limb([(-2, y - 1.4, 2.4), (4.2, y - 0.4, 2.1), (4.6, y + 7, 1.7)], "pine", 0.2)
        f.limb([(4.4, y + 9, 1.4), (6.6, y + 10, 1.4)], "brown", 0.2)
        f.oval(4.6, y + 6, 1.9, 1.7, "brown", 0.4)
        if i:
            f.limb([(-4, y - 13.4, 2), (-8.6, y - 20, 1.8), (-10.4, y - 26, 1.4)] if i == 2 else [(-4, y - 13.4, 2), (-9.6, y - 15.4, 1.8), (-12.4, y - 20.4, 1.4)], "ochre", 0.3)
            f.oval(*((-10.8, y - 27.6) if i == 2 else (-12.8, y - 21.8)), 1.6, 1.6, "brown", 0.5)
        else:
            f.limb([(-3.4, y - 13.4, 2), (-1.4, y - 10, 1.8), (1.4, y - 13.4, 1.4)], "ochre", 0.3)
            f.oval(2, y - 14, 1.5, 1.4, "brown", 0.5)

    def paper(f, i, when):
        if when != "over":
            return
        if i == 0:
            f.poly([(6.4, -30), (14, -28), (12.6, -17.6), (5, -19.8)], "paper", 0.2, smooth=False, soft=1, force=0.4)
            for q in range(3):
                f.line([(7.6, -27.2 + q * 2.4), (11.6, -26.2 + q * 2.4)], -1.1)
            f.oval(5.6, -21, 2, 1.8, "ruddy", 0.4)

    def flag(swing):
        """A blue cloth held by one corner, hanging down from her fist."""

        def by(f, x, y):
            m = f.poly([(x - 1.6, y), (x + 2.4, y - 0.6), (x + 7 + swing, y + 5), (x + 8 + swing * 2, y + 12), (x + 4 + swing, y + 10), (x + 1 + swing, y + 14), (x - 1.4, y + 7)], "blue", 0.5, soft=1.8)
            f.line([(x + 1, y + 2), (x + 3 + swing, y + 9)], -1.0, m)
            f.oval(x, y - 0.6, 2.2, 2.1, "tan", 0.7)
            f.limb([(x + 0.6, y - 2, 0.9), (x + 1.4, y - 3, 0.8)], "tan", 0.6)

        return by

    out = [
        # On the road behind, smaller.
        one("kerchief", (20, 226), "human", dict(near=(5, -39), far=(8, -39)), dict(far=(12, -76), near=(3, -38), bow=-0.6, held=(None, flag(0)), far_front=False), tall, scale=0.9,
            half=dict(far=(15, -69), held=(None, flag(-1.6))), view="side", skin="tan", hair="dark", gear="scarf", gear_dye="wine", top="linen", skirt="slate", vest="plum", shoes="leather", far_front=True),
        one("old-stick", (48, 231), "brim", dict(near=(9, -23), far=(8, -22)), dict(near=(9, -23), far=(10.4, -43.6), held=(None, in_hand("felt", "umber", "ochre", 14)), gear="none", bow=-0.5),
            half=dict(far=(15, -36.6), held=(None, in_hand("felt", "umber", "ochre", 32))),
            scale=0.95, view="side", skin="fair", hair="silver", beard="silver", top="moss", low="umber", shoes="fair", coat=True, hem=-7, gear="felt", gear_dye="umber", band="ochre",
            extra=lambda f, i, when: staff(f, 9, -24, 10, 0) if when == "under" else None),
        one("clapper", (73, 235), "brim", dict(near=(4, -16), far=(6, -16.4), elbows=((-7, -18), (8.6, -18.6))), dict(near=(3.4, -21), far=(5.2, -21.2), elbows=((-6.4, -17.4), (10, -18)), bow=-0.4, mouth=True),
            half=dict(near=(-0.4, -21), far=(9.4, -21.6), elbows=((-7.6, -18), (11, -17.4))), scale=0.96, view="q", bend=(-1, -1), far_front=True,
            skin="ruddy", hair="ginger", style="long", top="cream", skirt="rust", vest="teal", shoes="ruddy", gear="flat", gear_dye="straw", band="teal", r=10.4),
        # By the bridge end.
        one("farmer", (120, 262), "human", dict(), dict(near=(13, -80), far=(-9, -34), bow=-0.5), tall, view="r", skin="fair", hair="chestnut", top="blue", low="umber", shoes="leather", belt="leather",
            gear="round", gear_dye="straw", band="umber", r=11.6),
        # In front, larger.
        one("dwarf", (127, 318), "dwarf", dict(near=(5, -20), far=(9, -19), look=1.2, bow=1.8, tilt=0), dict(near=(-13, -54), far=(9, -53), bow=-0.4, mouth=True, held=(None, lambda f, x, y: f.poly([(x - 1, y - 1), (x + 6, y - 4), (x + 8, y - 13), (x + 1, y - 11)], "paper", 0.3, smooth=False, soft=1, force=0.4))),
            (72, 80, 36, 70), way=-1, view="q", skin="ruddy", hair="dark", beard="dark", beardlong=5, top="wine", low="slate", shoes="leather", belt="leather", vest="leather", gear="cap", gear_dye="umber", band="ochre",
            extra=paper, far_front=True, bend=(-1, -1)),
        one("shoulders", (24, 342), "human", dict(near=(4, -52), far=(7, -51)), dict(near=(4, -52), far=(7, -51), look=0.4, bow=-0.5, mouth=True), (72, 122, 36, 114), view="side", skin="brown", hair="crow", beard="crow", top="linen", low="slate",
            shoes="leather", vest="moss", belt="leather", bend=(1, 1), short=0.72, step=(3.6, -3.4), extra=rider),
        one("tall-hat", (45, 335), "brim", dict(near=(7.4, -14), lean=0.8), dict(near=(10.4, -44.6), far=(-7, -14), gear="none", held=(in_hand("tall", "wine", "straw", 16, 9), None)), half=dict(near=(12.6, -37.4), held=(in_hand("tall", "wine", "straw", 34, 9), None)), size=(56, 84, 28, 76), view="r", skin="fair", hair="chestnut",
            top="ochre", low="pine", shoes="fair", vest="umber", gear="tall", gear_dye="wine", band="straw", r=9.2),
        one("plait", (73, 345), "brim", dict(near=(6, -17), far=(-4, -16)), dict(near=(9.8, -42.6), far=(-9.4, -43.6), bow=-0.4, lean=-0.6), view="r", skin="tan", hair="dark", style="plait", top="rose", skirt="plum", apron="cream", shoes="tan",
            gear="flat", gear_dye="cream", band="wine", r=11),
        one("small-one", (103, 334), "brim", dict(near=(4, -16)), dict(near=(9, -43), far=(-8.6, -42), lift=(5, 6), drop=-6), half=dict(lift=(0, 0), drop=1.4), scale=0.72, view="r", skin="fair", hair="ginger", style="short", top="teal", low="leather", shoes="fair",
            gear="round", gear_dye="straw", band="rust", r=9.8),
        # Across the river.
        one("carter", (622, 232), "human", dict(near=(6, -40), far=(9, -52), bend=(-1, 1)), dict(near=(5, -38), far=(15, -75), held=(None, in_hand("felt", "slate", "wine", 12, 10)), gear="none", bow=-0.5), tall, half=dict(far=(20, -66), held=(None, in_hand("felt", "slate", "wine", 28, 10))), way=-1, scale=0.88, view="side",
            skin="tan", hair="silver", beard="silver", top="slate", low="umber", shoes="leather", coat=True, hem=-20, step=(3, -3), gear="felt", gear_dye="slate", band="wine", r=10.6),
        one("aproned", (592, 259), "brim", dict(near=(5, -17), far=(7, -17)), dict(near=(-8.4, -42.4), far=(10, -43), bow=-0.4, mouth=True), scale=0.95, way=-1, view="q", bend=(-1, -1), skin="brown", hair="crow", style="bun", top="ochre", skirt="pine", apron="cream",
            shoes="brown", gear="flat", gear_dye="wool", band="rust", r=10),
        one("waver", (614, 306), "brim", dict(near=(-4, -15), far=(5, -15)), dict(near=(-3, -15), far=(10.4, -43.6), held=(None, in_hand("round", "pine", "ochre", 18, 9)), gear="none", bow=-0.5), half=dict(far=(15, -36), held=(None, in_hand("round", "pine", "ochre", 34, 9))), way=-1, view="side", skin="fair", hair="blond",
            top="linen", low="rust", vest="slate", shoes="fair", gear="round", gear_dye="pine", band="ochre", size=(56, 76, 28, 68)),
        one("little-girl", (596, 316), "brim", dict(near=(4, -16)), dict(near=(9, -43), far=(-8.6, -41), bow=-0.6), half=dict(drop=0.8), scale=0.7, way=-1, view="r", skin="tan", hair="chestnut", style="plait", top="cream", skirt="wine", shoes="tan",
            gear="flat", gear_dye="straw", band="wine", r=10),
    ]
    beats = {"kerchief": 0.15, "old-stick": 0.5, "clapper": 0.1, "farmer": 0.7, "dwarf": 0.0, "shoulders": 0.2, "tall-hat": 0.3, "plait": 0.25, "little-girl": 0.6, "small-one": 0.05, "carter": 0.55, "aproned": 0.35, "waver": 0.4}
    for a in out:
        a["glad_after"] = beats[a["name"]]
    return out


# ---------------------------------------------------------------- sheets, positions and checks


def pack(shot, actors):
    """Crop each person's cells to one shared box and set them in rows on the shot's sheet."""
    rows, x, y, tall, wide, listed = [], 0, 0, 0, 720, []
    for a in actors:
        pics = [c.picture() if isinstance(c, Fig) else c for c in a["cells"]]
        if a.get("anchor") == "corner":
            box, ox, oy = (0, 0, *pics[0].size), 0, 0
        else:
            boxes = [p.getbbox() for p in pics]
            box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
            ox, oy = a["cells"][0].ox, a["cells"][0].oy
            for p, b in zip(pics, boxes):
                if b[0] == 0 or b[1] == 0 or b[2] == p.width or b[3] == p.height:
                    print("  touches its frame:", shot, a["name"], b, p.size)
        w, h = box[2] - box[0], box[3] - box[1]
        same = next((q for q in listed if q[1] is a["cells"]), None)
        if same:
            spot = same[0]
        else:
            if x + w * len(pics) > wide:
                x, y, tall = 0, y + tall + 1, 0
            spot = [x, y, w, h]
            for i, p in enumerate(pics):
                rows.append((p.crop(box), (x + i * w, y)))
            listed.append((spot, a["cells"]))
            x, tall = x + w * len(pics) + 1, max(tall, h)
        entry = dict(name=a["name"], cell=spot, cells=len(pics), feet=[ox - box[0], oy - box[1]], at=a["at"], paste=[a["at"][0] - ox + box[0], a["at"][1] - oy + box[1]])
        entry.update({q: a[q] for q in ("order", "fps", "start", "layer", "path", "step", "walk", "then", "glad_after", "note") if q in a})
        a["entry"] = entry
    sheet = Image.new("RGBA", (max(q[1][0] + q[0].width for q in rows), max(q[1][1] + q[0].height for q in rows)))
    for p, at in rows:
        sheet.paste(p, at)
    return sheet, [a["entry"] for a in actors]


def cell_of(sheet, e, i):
    x, y, w, h = e["cell"]
    return sheet.crop((x + i * w, y, x + i * w + w, y + h))


def review(sheets, book):
    import sketch as sk

    REVIEW.mkdir(parents=True, exist_ok=True)
    deck = np.array(sk.BRIDGE["deck"]["far_lane"], float)

    def scene(light, n, shot, t, pick):
        c = sk.Canvas()
        ents = book[shot]["people"]

        def lay(e, i, x=None, y=None):
            px, py = e["paste"] if x is None else (round(x) - e["feet"][0], round(y) - e["feet"][1])
            c.lay(cell_of(sheets[shot], e, i), px, py)

        def people(_):
            for e in ents:
                if e["layer"] == "deck":
                    x = 215 + 3 * round(t * 48)
                    lay(e, pick(e), x, np.interp(x, deck[:, 0], deck[:, 1]))

        sk.painted_bridge(c, light, n, t * 6, people)
        for e in ents:
            if e["layer"] != "deck":
                lay(e, pick(e))
        return c.im

    shots = {
        "goodbye": [scene("dawn", 34, "goodbye", t, lambda e, q=q: e["order"][q % len(e["order"])]) for q, t in enumerate((0, 1 / 48, 2 / 48, 3 / 48, 4 / 48, 5 / 48, 6 / 48, 7 / 48))],
        "down": [scene("frost", n, "down", t, lambda e, q=q: min(q, e["cells"] - 1)) for q, (t, n) in enumerate(((0, 34), (0.3, 24), (0.6, 14), (0.9, 6)))],
        "back": [scene("spring", n, "back", 0, lambda e, g=g: g) for n, g in ((4, 0), (22, 0), (34, 1), (34, 2))],
    }
    for name, pics in shots.items():
        for i, p in enumerate(pics):
            p.resize((1280, 720), 0).save(REVIEW / f"bridge-people-{name}-{i}.png")
    for name, sheet in sheets.items():
        bg = Image.new("RGBA", sheet.size, {"goodbye": (62, 80, 120, 255), "down": (200, 212, 226, 255), "back": (100, 158, 68, 255)}[name])
        bg.alpha_composite(sheet)
        bg.convert("RGB").resize((sheet.width * 3, sheet.height * 3), 0).save(REVIEW / f"bridge-people-cells-{name}.png")
    return shots


def child_neck(sheet, book):
    """The child on the shoulders: a neck between chin and collar, where the grass showed through."""
    x, y, w, _ = next(q for q in book["back"]["people"] if q["name"] == "shoulders")["cell"]
    rows = {13: (8, "533435 533435 72483a 72483a 533435"), 14: (9, "533435 533435 533435")}
    for n in range(3):
        for down, (right, colours) in rows.items():
            for i, c in enumerate(colours.split()):
                sheet.putpixel((x + n * w + right + i, y + down), (*bytes.fromhex(c), 255))


def main():
    force = "--force" in sys.argv
    paths = {n: OUT / f"bridge-people-{n}.png" for n in ("goodbye", "down", "back")}
    listing = OUT / "bridge-people.json"
    if not force and any(p.exists() for p in (*paths.values(), listing)):
        sys.exit("The files exist. Use --force to paint them again.")
    book, sheets = {}, {}
    for name, light, actors in (("goodbye", "dawn", shot_goodbye()), ("down", "frost", shot_down()), ("back", "spring", back_cast())):
        sheets[name], entries = pack(name, actors)
        sheets[name].save(paths[name])
        book[name] = dict(file=paths[name].name, light=light, people=entries)
    child_neck(sheets["back"], book)
    sheets["back"].save(paths["back"])
    book = dict(
        note="cell is x, y, width, height of the first cell on the sheet; the others follow to its right. paste is the top left corner for people who stay; for walkers it is the walker's x, y less feet. "
        "Draw in the listed order. layer deck goes through people(c) of painted_bridge; layer bank goes over the finished picture.",
        **book,
    )
    listing.write_text(json.dumps(book, indent=1) + "\n")
    if "--sheet" in sys.argv:
        review(sheets, book)


if __name__ == "__main__":
    main()

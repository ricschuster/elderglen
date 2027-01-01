"""Helpers for the scenery behind the track: its own folder (`scenery/`), and a canvas that wraps
round, so a strip drawn on it has no seam. Colours are written as ramp and step: `azure1`."""
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

import kit
from kit import px

SCENERY = os.path.join(kit.HERE, "scenery")
SETS = ("day", "gold", "dusk")


def C(name):
    return 0 if name in (None, "_") else px.INDEX_OF[(name[:-1], int(name[-1]))]


def path(name):
    return os.path.join(SCENERY, name + ".png")


def read(name):
    return px.read_indexed(path(name))


def save(pics):
    os.makedirs(SCENERY, exist_ok=True)
    for name, a in pics.items():
        if os.path.exists(path(name)) and "--force" not in sys.argv:
            print("kept", name)
            continue
        px.write_indexed(a, path(name))


class Pic:
    """Index canvas. `wx`, `wy`: what leaves on one side comes back on the other."""

    def __init__(self, w, h, fill=None, wx=False, wy=False):
        self.w, self.h = w, h
        self.im = Image.new("L", (w, h), C(fill))
        self.d = ImageDraw.Draw(self.im)
        self.off = [(i * w, j * h) for i in ((0, -1, 1) if wx else (0,)) for j in ((0, -1, 1) if wy else (0,))]

    def _at(self, pts):
        for ox, oy in self.off:
            yield [(round(x) + ox, round(y) + oy) for x, y in pts]

    def poly(self, c, *pts):
        for p in self._at(pts):
            self.d.polygon(p, fill=C(c))

    def rect(self, c, x, y, w, h):
        if w > 0 and h > 0:
            for p in self._at([(x, y), (x + w - 1, y + h - 1)]):
                self.d.rectangle(p, fill=C(c))

    def line(self, c, *pts, width=1):
        for p in self._at(pts):
            self.d.line(p, fill=C(c), width=width)

    def oval(self, c, x, y, w, h):
        for p in self._at([(x, y), (x + w - 1, y + h - 1)]):
            self.d.ellipse(p, fill=C(c))

    def dots(self, c, *pts):
        for p in self._at(pts):
            self.d.point(p, fill=C(c))

    def rows(self, x, y, text, key):
        """Pixels placed by hand: one character each, `key` names their colours, '.' is skipped."""
        for j, row in enumerate(text):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.dots(key[ch], (x + i, y + j))

    def swap(self, old, new, x, y, w, h):
        a = np.array(self.im)
        b = a[y:y + h, x:x + w]
        b[b == C(old)] = C(new)
        self.put(a)

    def put(self, a):
        self.im = Image.fromarray(a.astype(np.uint8), "L")
        self.d = ImageDraw.Draw(self.im)

    @property
    def a(self):
        return np.array(self.im)


def wander(n, seed, step=1, hold=(2, 5), lo=-4, hi=4):
    """An uneven edge, one value per row, that ends where it starts."""
    r = random.Random(seed)
    out, v = [], 0
    while len(out) < n:
        v = max(lo, min(hi, v + r.choice((-step, 0, step))))
        out += [v] * r.randint(*hold)
    out = out[:n]
    for k in range(min(8, n)):  # back to the start
        t = out[0]
        if abs(out[n - 1 - k] - t) > k // 2 + 1:
            out[n - 1 - k] = t + (k // 2 + 1) * (1 if out[n - 1 - k] > t else -1)
    return out


def mountain(p, x, top, left, right, body, lit, dark, seed, depth=60):
    """One peak: a lit face, a dark face, and both running out in teeth into the body colour."""
    r = random.Random(seed)
    jl, jr = wander(p.h, seed, hold=(3, 7), lo=-3, hi=3), wander(p.h, seed + 1, hold=(3, 7), lo=-3, hi=3)
    spine = wander(p.h, seed + 2, step=2, hold=(4, 8), lo=-9, hi=7)
    for y in range(top, p.h):
        k = y - top
        g = min(1, k / 8)
        p.rect(body, x - k * left + jl[k] * g, y, k * (left + right) + (jr[k] - jl[k]) * g + 1, 1)
    for side, c, run in ((-1, lit, left), (1, dark, right)):
        if not c:
            continue
        teeth, at = [], 0.0
        while at < 1:
            w = r.uniform(.14, .26)
            teeth.append((at, min(1, at + w), r.uniform(.45, 1) * depth))
            at += w
        for k in range(min(depth, p.h - top)):
            g = min(1, k / 8)
            s = x + spine[k] * g
            far = x + side * k * run + (jl if side < 0 else jr)[k] * g
            for a, b, deep in teeth:
                if k < deep:
                    shut = max(0, (k / deep - .55) / .45) * (b - a) / 2
                    u, v = s + (far - s) * (a + shut), s + (far - s) * (b - shut)
                    lo, hi = sorted((u, v))
                    p.rect(c, round(lo), top + k, round(hi) - round(lo) + 1, 1)


def pine(p, x, base, h, c, lit=None, seed=0):
    r = random.Random(seed * 97 + x)
    p.rect(c, x, base - h, 1, h)
    w, y = 0, base - h + 1
    while y < base:
        for k in range(4):
            if y < base:
                half = min(w + k, h // 3 + 1)
                p.rect(c, x - half + r.choice((0, 0, 1)), y, half * 2 + 1, 1)
                if lit and k == 2 and half > 1:
                    p.rect(lit, x - half + 1, y, max(1, half // 2), 1)
                y += 1
        w += 1


def plates(w, h, n, seed, sx=1.0, sy=1.0, jitter=3):
    """Rock faces that wrap both ways: for each pixel its plate, and how far it is from a crack."""
    r = random.Random(seed)
    pts = [(r.uniform(0, w), r.uniform(0, h)) for _ in range(n)]
    for _ in range(6):  # push plates apart
        new = []
        for i, (x, y) in enumerate(pts):
            fx = fy = 0
            for j, (u, v) in enumerate(pts):
                if i != j:
                    dx, dy = (x - u + w / 2) % w - w / 2, (y - v + h / 2) % h - h / 2
                    q = (dx * sx) ** 2 + (dy * sy) ** 2 + 40
                    fx, fy = fx + dx / q * 90, fy + dy / q * 90
            new.append(((x + max(-9, min(9, fx))) % w, (y + max(-9, min(9, fy))) % h))
        pts = new
    jx, jy = np.array(wander(h, seed + 5, hold=(3, 8), lo=-jitter, hi=jitter)), np.array(
        wander(w, seed + 6, hold=(3, 8), lo=-jitter, hi=jitter))
    yy, xx = np.mgrid[0:h, 0:w]
    xs, ys = xx + jx[:, None], yy + jy[None, :]
    dist = np.stack([np.hypot(((xs - u + w / 2) % w - w / 2) * sx, ((ys - v + h / 2) % h - h / 2) * sy)
                     for u, v in pts])
    near = np.sort(dist, 0)
    return dist.argmin(0), near[1] - near[0]


def rock(w, h, n, seed, body, crack, lit, dark, sx=1.0, sy=1.0, share=.45):
    """A wall of plates: cracks, a broken light on upper left edges, a few darker plates."""
    who, gap = plates(w, h, n, seed, sx, sy)
    r = random.Random(seed)
    a = np.full((h, w), C(body), np.uint8)
    for k in range(n):
        if r.random() < .3:
            a[who == k] = C(dark)
    edge = (who != np.roll(who, 1, 1)) | (who != np.roll(who, 1, 0))
    ok = np.array([r.random() < share for _ in range(n)])
    light = np.roll(np.roll(edge, 1, 0), 1, 1) & ok[who] & (who == np.roll(np.roll(who, -3, 0), -3, 1))
    a[light] = C(lit)
    a[edge] = C(crack)
    return a

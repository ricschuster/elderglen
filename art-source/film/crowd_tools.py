"""Tools for the two crowd pictures of the story film, `crossroads` and `gates` (note 151).

`Art` is a window on the picture. Whatever is painted keeps its cloth, a step on that cloth's ramp,
the way it faces and the spot of ground it stands on, so the same painting can be lit again by any
set of lamps: at dusk, with the fire burning, with the great lamp lit. It has the same calls as the
figure frame of paint_bridge_people.py, whose people can therefore be painted straight onto it.
"""

import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
sys.path.insert(0, str(ROOT / "art-source" / "film"))
import paint_bridge_people as pbp  # noqa: E402
from title_common import noise1, noise2  # noqa: E402, F401

OUT = ROOT / "art-source" / "film" / "pictures"
REVIEW = ROOT / "art-source" / "build" / "film" / "review"
W, H = 640, 360
BIG = 4
DYES = dict(pbp.DYES)
DYES.update(
    canvas="cdb88f", red="a8443c", bluecloth="4f6f9c", green="5f7f4c", gold="cf9b45", thatch="a08455", cob="cdb592", timber="5f4030",
    earth="94714f", grass="5b7c44", bush="446b40", iron="4c4f5e", pot="5a4c4c", bread="cd8f4c", apple="b9473a", cabbage="7fa055", bay="8a5232",
    horsegrey="a8a29c", mane="4a3430", pale="ecdcc0", deep="6d4634", olive="b87f57", elfblue="557fa6", elfgreen="5f8f78", dusk="6b6f98", tile="96503f",
    paving="96897e", wall="857d80", door="7c4f33", mossy="6b7a4a",
)
pbp.DYES.update(DYES)
pbp.KIN.update(
    elf=dict(hip=39, sh=65, head=75.0, rx=4.5, ry=6.3, bs=7.6, bh=5.8, au=14, al=13, ar=2.6, lr=3.1, foot=4.4),
    child=dict(hip=17, sh=32, head=39.4, rx=4.8, ry=5.6, bs=5.4, bh=4.8, au=8, al=7.4, ar=2.1, lr=2.5, foot=3.6),
)
KIN = pbp.KIN


def hexes(text):
    return np.array([pbp.rgb(t) for t in text.split()])


def soften(m, sigma):
    """Blur a small mask."""
    n = max(1, math.ceil(sigma * 2.5))
    k = np.exp(-((np.arange(-n, n + 1) / sigma) ** 2) / 2)
    k /= k.sum()
    a = np.apply_along_axis(np.convolve, 0, m, k, "same") if m.size < 400 else None
    if a is not None and m.shape[0] >= len(k) and m.shape[1] >= len(k):
        return np.apply_along_axis(np.convolve, 1, a, k, "same")
    p = np.pad(m, n)
    p = sum(k[i] * p[i : i + m.shape[0]] for i in range(2 * n + 1))
    return sum(k[i] * p[:, i : i + m.shape[1]] for i in range(2 * n + 1))


def shift(m, dy, dx):
    return pbp.move(m, dy, dx)


class Lamp:
    """A light: where it is in the picture, the ground under it, how far it carries, and when it burns."""

    def __init__(self, x, y, ground, reach, power=1.0, when=1, casts=False):
        self.x, self.y, self.g, self.reach, self.power, self.when, self.casts = x, y, ground, reach, power, when, casts


class Mood:
    """The light without lamps: the darkest ink, the sky's tint and the warm side."""

    def __init__(self, ink, veil, k, high, warm_ink="2a1420", fire="ffb765", top="ffe6a4", way=(-0.45, -0.8), wash=0.05, dim=1.0, deep=2.2):
        self.ink, self.veil, self.k, self.high = pbp.rgb(ink), pbp.rgb(veil), k, pbp.rgb(high)
        self.warm_ink, self.fire, self.top = pbp.rgb(warm_ink), pbp.rgb(fire), pbp.rgb(top)
        self.way, self.wash, self.dim, self.deep = way, wash, dim, deep

    def ramps(self, dye):
        c = pbp.rgb(DYES.get(dye, dye))
        lum = c @ np.array([0.3, 0.59, 0.11])
        a = (c * (1 - self.wash) + lum * self.wash) * self.dim
        a = a * (1 - self.k) + self.veil * self.k * (0.3 + lum / 200)
        cold = [self.ink * (1 - t) + a * t for t in (0.14, 0.4, 0.68, 0.92)] + [a * (1 - t) + self.high * t for t in (0.12, 0.28, 0.46)]
        w = c * self.fire / 255 * 1.12
        warm = [self.warm_ink * (1 - t) + w * t for t in (0.2, 0.46, 0.72, 0.94)] + [w * (1 - t) + self.top * t for t in (0.16, 0.38, 0.62)]
        return np.clip(np.array(cold), 0, 255), np.clip(np.array(warm), 0, 255)


class Art:
    def __init__(self, x=0, y=0, w=W, h=H):
        self.x0, self.y0, self.w, self.h = x, y, w, h
        s = (h, w)
        self.dye = np.full(s, -1)
        self.lev = np.zeros(s)
        self.nx, self.ny = np.zeros(s), np.zeros(s)
        self.gy = np.zeros(s)
        self.flat = np.zeros(s, bool)
        self.keep = np.zeros(s, int)  # 1 shines always, 2 only when the great lamp burns
        self.glow = np.zeros((*s, 3))
        self.who, self.tag = np.zeros(s, int), 0  # which person a pixel is part of, for rim light
        self.dyes = []
        self.light = SimpleNamespace(name="spring", way=(-0.6, -0.7))
        self.shadows, self.casts, self.norim = [], [], np.zeros(s, bool)
        self.at(0, 0)

    # -------------------------------------------------------- where things go

    def at(self, dx=0, dy=0, way=1, size=1.0, ground=None):
        self.dx, self.dy, self.dir, self.size = dx - self.x0, dy - self.y0, way, size
        self.ground = dy if ground is None else ground
        return self

    def to(self, x, y):
        return self.dx + x * self.dir * self.size, self.dy + y * self.size

    def index(self, dye):
        if dye not in self.dyes:
            self.dyes.append(dye)
        return self.dyes.index(dye)

    def mask(self, pts=None, circles=None):
        """Pixels at least half covered, as a small window: rows, columns, mask."""
        xs = [p[0] for p in pts] if pts else [c[0] + q * c[2] for c in circles for q in (-1, 1)]
        ys = [p[1] for p in pts] if pts else [c[1] + q * c[2] for c in circles for q in (-1, 1)]
        x0, x1 = max(0, math.floor(min(xs)) - 5), min(self.w, math.ceil(max(xs)) + 6)
        y0, y1 = max(0, math.floor(min(ys)) - 5), min(self.h, math.ceil(max(ys)) + 6)
        if x0 >= x1 or y0 >= y1:
            return None
        im = Image.new("L", ((x1 - x0) * BIG, (y1 - y0) * BIG))
        d = ImageDraw.Draw(im)
        if pts:
            d.polygon([((x - x0) * BIG, (y - y0) * BIG) for x, y in pts], fill=1)
        else:
            for x, y, r in circles:
                d.ellipse(((x - r - x0) * BIG, (y - r - y0) * BIG, (x + r - x0) * BIG, (y + r - y0) * BIG), fill=1)
        m = np.array(im).reshape(y1 - y0, BIG, x1 - x0, BIG).sum((1, 3)) >= BIG * BIG / 2
        return slice(y0, y1), slice(x0, x1), m

    # -------------------------------------------------------- shapes

    def poly(self, pts, dye, tone=0.0, smooth=True, **k):
        return self.put(self.mask([self.to(*p) for p in (pbp.curve(pts) if smooth else pts)]), dye, tone, **k)

    def oval(self, x, y, rx, ry, dye, tone=0.0, tilt=0, **k):
        ring = [(rx * math.cos(a), ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
        return self.poly(pbp.turn(ring, x, y, tilt), dye, tone, smooth=False, **k)

    def limb(self, pts, dye, tone=0.0, **k):
        dots = []
        for (ax, ay, ar), (bx, by, br) in zip(pts, pts[1:]):
            n = max(2, int(3 * self.size * math.hypot(bx - ax, by - ay)))
            for i in range(n + 1):
                t = i / n
                dots.append((*self.to(ax + (bx - ax) * t, ay + (by - ay) * t), max(0.5, (ar + (br - ar) * t) * self.size)))
        return self.put(self.mask(circles=dots), dye, tone, **k)

    def put(self, win, dye, tone=0.0, soft=1.6, force=1.0, contact=1.0, under=None):
        full = np.zeros((self.h, self.w), bool)
        if win is None:
            return full
        ys, xs, m = win
        if under is not None:
            m = m & under[ys, xs]
        if not m.any():
            return full
        full[ys, xs] = m
        if contact:
            near = (shift(m, 1, 0) | shift(m, 0, 1)) & ~m
            self.lev[ys, xs][near] -= contact
        soft = max(0.7, soft * min(1.4, self.size))
        g = soften(m.astype(float), soft)
        gy, gx = np.gradient(g)
        n = np.hypot(gx, gy) + 1e-6
        k = np.clip(n * soft * 3.4, 0, 0.98) * force
        for a, v in ((self.dye, self.index(dye)), (self.lev, 3.05 + tone), (self.gy, self.ground), (self.flat, False), (self.keep, 0), (self.who, self.tag)):
            a[ys, xs][m] = v
        self.nx[ys, xs][m] = (-gx / n * k)[m]
        self.ny[ys, xs][m] = (-gy / n * k)[m]
        return full

    def fill(self, m, dye, tone, nx=0.0, ny=0.0, flat=False, ground=None):
        """Paint a whole area whose tones were worked out elsewhere."""
        o = np.ones(m.shape)
        self.dye[m] = self.index(dye)
        self.lev[m], self.nx[m], self.ny[m] = (tone * o)[m], (nx * o)[m], (ny * o)[m]
        self.gy[m] = (np.asarray(self.ground if ground is None else ground) * o)[m]
        self.flat[m], self.keep[m] = flat, 0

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

    def line(self, pts, by, under=None):
        for x, y in self.trace(pts):
            if under is None or under[y, x]:
                self.lev[y, x] += by

    def ink(self, pts, dye, tone=0.0):
        for x, y in self.trace(pts):
            self._one(x, y, dye, 3 + tone)

    def _one(self, x, y, dye, lev):
        self.dye[y, x], self.lev[y, x], self.gy[y, x], self.flat[y, x], self.keep[y, x] = self.index(dye), lev, self.ground, False, 0
        self.nx[y, x] = self.ny[y, x] = 0

    def dot(self, x, y, colour, tone=None):
        x, y = (math.floor(v) for v in self.to(x, y))
        if 0 <= x < self.w and 0 <= y < self.h:
            eye = colour not in DYES and pbp.rgb(colour).sum() < 330
            self._one(x, y, colour, (0.6 if eye else 4) if tone is None else 3 + tone)

    def shine(self, pts, colour, when=1, smooth=True):
        """A shape that gives its own light."""
        win = self.mask([self.to(*p) for p in (pbp.curve(pts) if smooth else pts)])
        if win is None:
            return
        ys, xs, m = win
        self.keep[ys, xs][m] = when
        self.glow[ys, xs][m] = pbp.rgb(colour)
        if when == 1:
            self.dye[ys, xs][m] = np.maximum(0, self.dye[ys, xs][m])
            if not self.dyes:
                self.index("iron")

    def spark(self, x, y, colour, when=1):
        x, y = (math.floor(v) for v in self.to(x, y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.keep[y, x], self.glow[y, x] = when, pbp.rgb(colour)
            if self.dye[y, x] < 0:
                self.dye[y, x] = self.index("iron")

    def cast(self, x, y, rx, ry, lean=0.0):
        """Where something stands: the soft shade under it, and what the lamps throw behind it."""
        px, py = self.to(x, y)
        self.shadows.append((px + self.x0, py + self.y0, rx * self.size, ry * self.size, lean / 0.36 * self.size))

    # -------------------------------------------------------- light

    def shade_ground(self, shadows=None, much=1.5):
        """Darken the ground of this picture under what stands on it."""
        yy, xx = np.mgrid[0 : self.h, 0 : self.w]
        for x, y, rx, ry, _ in self.shadows if shadows is None else shadows:
            d = ((xx + 0.5 + self.x0 - x - rx * 0.15) / (rx * 1.25)) ** 2 + ((yy + 0.5 + self.y0 - y) / (ry * 1.25)) ** 2
            self.lev[self.flat & (d < 1)] -= much

    def render(self, mood, lamps=(), stage=1, casters=(), seed=5, extra=None):
        """RGBA. stage 1 is before the great lamp burns, 2 after. extra adds light by hand."""
        yy, xx = np.mgrid[0 : self.h, 0 : self.w].astype(float)
        yy, xx = yy + self.y0 + 0.5, xx + self.x0 + 0.5
        inside = self.dye >= 0
        nz = np.sqrt(np.clip(1 - self.nx**2 - self.ny**2, 0.02, 1))
        sun = self.nx * mood.way[0] + self.ny * mood.way[1]
        lev = self.lev + np.where(self.flat, 0, 1.75 * sun * np.where(sun < 0, 1.15, 0.9))
        edge = inside & ~self.flat & (~shift(inside, 0, -1) | ~shift(inside, -1, 0))
        lev = lev - 0.7 * edge
        warm = np.zeros((self.h, self.w)) if extra is None else extra.copy()
        for lamp in lamps:
            if lamp.when > stage:
                continue
            gy = np.where(self.flat, yy, self.gy)
            dx, dz = xx - lamp.x, (gy - lamp.g) * mood.deep
            dh = np.where(self.flat, lamp.g - lamp.y, yy - lamp.y)
            d = np.sqrt(dx**2 + dz**2 + dh**2) + 2
            fall = lamp.power / (1 + (d / lamp.reach) ** 2) ** 1.4
            face = (-dx * self.nx - dh * self.ny - dz * nz) / d
            face = np.where(self.flat, 0.45 + 0.55 * np.clip((lamp.g - lamp.y) / d, 0, 1), np.clip(0.42 + 0.75 * face, 0.0, 1.1))
            got = fall * face
            if lamp.casts and self.flat.any():
                got = np.where(self.flat, got * (1 - 0.72 * self._behind(lamp, casters, xx, yy, mood)), got)
            warm += got
        grain = 0.05 * noise2(self.h, self.w, 2, 5, seed) + 0.07 * noise2(self.h, self.w, 5, 14, seed + 1)
        warm = warm * (1 + 0.16 * np.clip(lev - 3, -2, 2)) + grain * np.clip(warm * 4, 0, 1)
        q = np.clip(np.floor(np.clip(1.15 * (1 - np.exp(-1.25 * np.clip(warm, 0, None))), 0, 1) * 6 + 0.35), 0, 6)
        cold_lev = np.clip(np.floor(lev + 0.5), 0, 6).astype(int)
        warm_lev = np.clip(np.floor(lev + 0.3 + q * 0.32), 0, 6).astype(int)
        both = np.array([mood.ramps(d) for d in self.dyes])  # dye, cold or warm, step, rgb
        i = np.clip(self.dye, 0, None)
        k = (q / 6)[..., None] ** 0.85
        rgb = both[i, 0, cold_lev] * (1 - k) + both[i, 1, warm_lev] * k
        lit = (self.keep > 0) & (self.keep <= max(1, stage))
        rgb = np.where(lit[..., None], self.glow, rgb)
        out = np.zeros((self.h, self.w, 4), np.uint8)
        out[inside, :3], out[inside, 3] = np.clip(rgb, 0, 255)[inside], 255
        return out

    def _behind(self, lamp, casters, xx, yy, mood):
        """How much of the ground is in the shadow of what stands there, 0 to 1."""
        out = np.zeros((self.h, self.w))
        self.rag = noise2(self.h, self.w, 2.5, 6, 91)
        for x, y, rx, _, tall in casters:
            vx, vz = x - lamp.x, (y - lamp.g) * mood.deep
            t0 = math.hypot(vx, vz)
            if t0 < 3 or t0 > lamp.reach * 3.2:
                continue
            ux, uz = vx / t0, vz / t0
            px, pz = xx - lamp.x, (yy - lamp.g) * mood.deep
            t = px * ux + pz * uz
            side = np.abs(-px * uz + pz * ux)
            high = max(1, lamp.g - lamp.y)
            far = t0 * high / (high - tall) if tall < high * 0.8 else t0 * 5
            far = min(far, t0 + tall * 2.2)
            wide = rx * (0.8 + 0.3 * (t - t0) / t0) * (1 + 0.3 * self.rag)
            out = np.maximum(out, ((t > t0 - rx * 0.3) & (t < far) & (side < wide)) * np.clip(1.15 - 0.55 * (t - t0) / max(1, far - t0), 0.4, 1))
        return out

    def rim(self, left=1.0, right=1.0, top=0.8):
        """Light from behind: the edge of every person against whatever is not that person."""
        inside = self.dye >= 0
        out = np.zeros((self.h, self.w))
        for dy, dx, much in ((0, 1, left), (0, -1, right), (1, 0, top)):
            next_ = shift(self.who + 1, dy, dx) * shift(inside, dy, dx)
            out = np.maximum(out, much * (inside & (next_ != self.who + 1)))
        return out * (self.who > 0)

    def picture(self, mood, lamps=(), stage=1, colour=(12, 12, 34), dark=110, extra=None):
        """A cut out thing with the soft shade under it."""
        out = self.render(mood, lamps, stage, extra=extra)
        yy, xx = np.mgrid[0 : self.h, 0 : self.w]
        shade = np.zeros((self.h, self.w), bool)
        for x, y, rx, ry, _ in self.shadows:
            shade |= ((xx + 0.5 + self.x0 - x - rx * 0.15) / (rx * 1.25)) ** 2 + ((yy + 0.5 + self.y0 - y) / (ry * 1.25)) ** 2 < 1
        shade &= out[..., 3] == 0
        out[shade] = (*colour, dark)
        return out


# ---------------------------------------------------------------- people of the four peoples


def folk(f, kind, view="q", ears=None, **k):
    """A person; elves get their ears."""
    pbp.person(f, kind, view, **k)
    if kind == "elf" and k.get("gear", "none") != "scarf":
        n = KIN["elf"]
        hy = -n["head"] + k.get("drop", 0) + k.get("bow", 0)
        x = k.get("lean", 0) + k.get("look", 0) + (1.0 if view == "side" else 0.6 if view == "q" else 0)
        skin = k.get("skin", "fair")
        for q in {"side": (-0.12,), "q": (-0.66,), "r": (0.95,), "back": (-0.95, 0.95)}[view]:
            away = -1 if q < 0 else 1
            f.poly([(x + q * n["rx"], hy + 2.2), (x + q * n["rx"] + away * 1.0, hy + 0.6), (x + q * n["rx"] + away * 3.4, hy - 4.6), (x + q * n["rx"] - away * 0.4, hy - 1.2)], skin, 0.8, smooth=False, soft=1)


def lantern(f, x, y, size=1.0, when=1):
    """A small carried lamp: iron cap, warm glass, iron foot."""
    s = size
    f.poly([(x - 2.4 * s, y), (x + 2.4 * s, y), (x + 1 * s, y - 2.6 * s), (x - 1 * s, y - 2.6 * s)], "iron", 0.2, smooth=False, soft=0.8)
    f.poly([(x - 2 * s, y), (x + 2 * s, y), (x + 2 * s, y + 4.6 * s), (x - 2 * s, y + 4.6 * s)], "iron", -0.6, smooth=False, soft=0.8)
    f.shine([(x - 1.5 * s, y + 0.2), (x + 1.5 * s, y + 0.2), (x + 1.5 * s, y + 4.4 * s), (x - 1.5 * s, y + 4.4 * s)], "f2a244", when, False)
    f.shine([(x - 0.7 * s, y + 1.4 * s), (x + 0.7 * s, y + 1.4 * s), (x + 0.7 * s, y + 4 * s), (x - 0.7 * s, y + 4 * s)], "fff0b8", when, False)
    f.poly([(x - 2.6 * s, y + 4.6 * s), (x + 2.6 * s, y + 4.6 * s), (x + 2.6 * s, y + 5.8 * s), (x - 2.6 * s, y + 5.8 * s)], "iron", -0.3, smooth=False, soft=0.8)


def over(low, high, x=0, y=0):
    """Lay an RGBA picture on an RGB one, whole pixels."""
    h, w = high.shape[:2]
    ya, xa, yb, xb = max(0, y), max(0, x), min(low.shape[0], y + h), min(low.shape[1], x + w)
    if ya >= yb or xa >= xb:
        return low
    p = high[ya - y : yb - y, xa - x : xb - x].astype(float)
    a = p[..., 3:] / 255
    low[ya:yb, xa:xb, :3] = np.round(low[ya:yb, xa:xb, :3] * (1 - a) + p[..., :3] * a).astype(low.dtype)
    if low.shape[2] == 4:
        low[ya:yb, xa:xb, 3] = np.maximum(low[ya:yb, xa:xb, 3], p[..., 3])
    return low


def crop_of(pic, pad=0):
    ys, xs = np.nonzero(pic[..., 3])
    return int(max(0, xs.min() - pad)), int(max(0, ys.min() - pad)), int(xs.max() + 1), int(ys.max() + 1)


def save(name, pic, force=True):
    Image.fromarray(np.asarray(pic, np.uint8)).save(OUT / name, optimize=True)


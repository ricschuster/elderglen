"""Tools shared by the pictures of the war and of house twelve (story film, note 151).

A head large enough for a close picture: the skull, brow, nose, cheeks and chin are a relief
that the light finds by itself; eyes, brows and lips are then drawn on it as small shapes.
`Close` is the Scene of evenglade_tools.py for a picture without a floor: whatever is painted
stands `z` toward us from the wall. `cells` cuts the moving strips.
"""

import json
import math

import evenglade_tools as T
import numpy as np
from evenglade_tools import EVERY, NAMES, OUT, H, W, XX, YY, Frame, Scene, blur, grow, noise2, rgb, shape
from PIL import Image

T.material("deep", T.cloth_ramp("6e4030"), 0.14)  # one more skin
T.material("olive", T.cloth_ramp("b87f57"), 0.14)
T.SKINS.update({"deep": 1, "olive": 1})
T.material("lipred", T.cloth_ramp("a9523f"), 0.14)
T.material("white", T.cloth_ramp("d9d2c4"), 0.2)
T.material("post", T.cloth_ramp("94653f"), 0.28)
T.material("cloak", T.cloth_ramp("66707f"), 0.28)
T.material("ash", T.cloth_ramp("7d7b80"), 0.28)
T.material("dusk", T.cloth_ramp("4c5d7c"), 0.28)


class Close(Scene):
    z = 0.0

    def lay(self, m, name, tone, nrm, pos=None):
        if pos is None:
            pos = np.dstack([XX, -YY, np.full((H, W), float(self.z))]).astype(float)
        super().lay(m, name, tone, nrm, pos)


def gauss(u, v, u0, v0, su, sv):
    return np.exp(-(((u - u0) / su) ** 2) - ((v - v0) / sv) ** 2)


class Head(Frame):
    """A head facing left by yaw degrees (flip for right); crown v 0, chin v 1."""

    def __init__(self, x, y, size, yaw=25, roll=0, flip=False, wide=1.0, jaw=1.0, long=0.0):
        super().__init__(x, y, size, roll, flip)
        self.sy, self.cy = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        self.k, self.wide, self.jaw, self.long = yaw / 25, wide, jaw, long
        dx, dy = XX - x, YY - y
        u = (dx * self.c + dy * self.s) / size
        self.V = (-dx * self.s + dy * self.c) / size + 0.5
        self.U = -u if flip else u

    def at(self, u, v, deep=0.25):
        """A place on the face, u from its middle line, turned with the head."""
        return (u * self.wide * self.cy - deep * self.sy, v)

    def on(self, pts, deep=0.25):
        return self([self.at(u, v, deep) for u, v in pts])

    def outline(self):
        k, j = self.k, self.jaw
        far = [(-0.16, 0.01), (-0.31, 0.12), (-0.385, 0.29), (-0.383 + 0.024 * k, 0.42), (-0.378, 0.54), (-0.36 * j, 0.68), (-0.30 * j, 0.82), (-0.13 * j - 0.055 * k, 0.965)]
        near = [(-0.055 * k, 1.0), (0.13 * j - 0.03 * k, 0.965), (0.29 * j, 0.83), (0.36 * j, 0.68), (0.385, 0.5), (0.40, 0.3), (0.33, 0.1), (0.1, 0.0)]
        return [(u * self.wide, v) for u, v in far + near]


def big_face(s, f, skin, eyes=1.0, gaze=0.0, look=0.0, mouth="smile", iris="umber", brow="dark", thick=1.0, lift=0.0, age=0.0, lip=1.0, nose=1.0, pinch=0.0, stubble=None):
    """eyes: 1 open, 0 shut; gaze -1 to 1 along the face's own way, look up or down."""
    n = f.size
    m = shape(f(f.outline()), True)
    u, v = f.U, f.V
    c = lambda p, q=0.25: f.at(p, 0, q)[0]  # noqa: E731
    base = np.sqrt(np.clip(1 - ((u + 0.05 * f.k) / 0.47) ** 2 - ((v - 0.47) / 0.62) ** 2, 0.02, 1)) * 0.34
    h = base
    fs, ns = c(-0.18), c(0.18, 0.24)
    h = h - 0.045 * gauss(u, v, fs, 0.475, 0.085, 0.052) - 0.045 * gauss(u, v, ns, 0.475, 0.09, 0.052)
    h = h + 0.022 * gauss(u, v, fs, 0.385, 0.11, 0.035) + 0.022 * gauss(u, v, ns, 0.385, 0.12, 0.035)
    t = np.clip((v - 0.4) / 0.24, 0, 1)
    mid = c(0, 0.28) * (1 - t) + c(0, 0.37) * t
    wide = (0.032 + 0.028 * t**2) * nose
    ridge = np.exp(-(((u - mid) / wide) ** 2)) * (0.02 + 0.085 * t) * np.where(v < 0.64, 1, np.exp(-(((v - 0.64) / 0.028) ** 2))) * (v > 0.36)
    h = h + ridge + 0.02 * gauss(u, v, c(-0.055, 0.32), 0.645, 0.026, 0.024) + 0.02 * gauss(u, v, c(0.055, 0.3), 0.645, 0.026, 0.024)
    h = h + 0.03 * gauss(u, v, c(-0.22, 0.2), 0.6, 0.09, 0.07) + 0.03 * gauss(u, v, c(0.22, 0.2), 0.6, 0.1, 0.075)
    h = h + 0.026 * gauss(u, v, c(0, 0.3), 0.785, 0.12, 0.075) - 0.016 * gauss(u, v, c(0, 0.3), 0.875, 0.07, 0.022)
    h = h + 0.032 * gauss(u, v, c(0, 0.28), 0.945, 0.085, 0.045)
    if age:
        for q in (-1, 1):  # the fold from nose to mouth, and tired eyes
            w = c(q * (0.09 + 0.05 * 0), 0.29) + q * 0.45 * (v - 0.66)
            h = h - 0.02 * age * np.exp(-(((u - w) / 0.016) ** 2)) * np.exp(-(((v - 0.72) / 0.06) ** 2))
            h = h - 0.010 * age * gauss(u, v, c(q * 0.17), 0.55, 0.08, 0.012)
    low = np.where(m, h * n, 0)
    gy, gx = np.gradient(blur(low, max(0.6, n / 90)))
    edge = T.rim_of(m)
    sy, sx = np.gradient(blur(m.astype(float), 1.2))
    gx, gy = np.where(edge, sx * 4, gx), np.where(edge, sy * 4, gy)
    gx, gy = np.clip(gx, -2.2, 2.2), np.clip(gy, -2.2, 2.2)
    ln = np.sqrt(gx * gx + gy * gy + 1)
    nrm = np.dstack([-gx / ln, gy / ln, 1 / ln])
    z = s.z
    pos = np.dstack([XX, -YY, z + h * n]).astype(float)
    s.lay(m, skin, 0.35, nrm, pos)
    # A little blood in cheek and nose.
    warm = (gauss(u, v, c(-0.22, 0.2), 0.62, 0.075, 0.045) + gauss(u, v, c(0.22, 0.2), 0.62, 0.1, 0.05) + 0.7 * gauss(u, v, c(0, 0.37), 0.64, 0.04, 0.03) + 0.12 * noise2(H, W, 2, 3, 7)) > 0.62
    if skin in ("fair", "pale", "tan", "olive"):
        s.mat[m & warm] = NAMES["ruddy"]
    s.tone[m & warm] -= 0.15

    P = lambda pts, name, tone, deep=0.25: _flat(s, shape(f.on(pts, deep), len(pts) > 3), m, name, tone)  # noqa: E731
    for q in (1,) if getattr(f, "profile", False) else (-1, 1):
        far = q < 0
        deep = 0.25 if far else 0.24
        e0, ev, ew, eh = 0.18 * q, 0.478, 0.078 if not far else 0.074, 0.036 * eyes
        x = lambda d: e0 + d * ew  # noqa: E731
        # Socket shade, the ball, the iris, then the lids.
        P([(x(-1.25), ev - 0.03), (x(0), ev - 0.06), (x(1.25), ev - 0.03), (x(1.2), ev + 0.018), (x(-1.2), ev + 0.018)], None, -0.7, deep)
        lid = ev - eh
        if eyes > 0.15:
            P([(x(-1), ev + 0.012), (x(-0.45), lid + 0.004), (x(0.35), lid), (x(1), ev + 0.006), (x(0.4), ev + 0.026), (x(-0.4), ev + 0.028)], "white", 0.1 if n > 60 else -0.7, deep)
            ix, iy = e0 + gaze * 0.028, ev - 0.004 + look * 0.012
            r = 0.031 if n > 60 else 0.037
            eye = shape(f.on([(ix + r * math.cos(a), iy + r * math.sin(a) * 1.05) for a in np.arange(12) * math.pi / 6], deep), True)
            keep = shape(f.on([(x(-1), ev + 0.012), (x(-0.45), lid + 0.002), (x(0.35), lid - 0.002), (x(1), ev + 0.006), (x(0.4), ev + 0.03), (x(-0.4), ev + 0.032)], deep), True)
            _flat(s, eye & keep, m, iris, 0.4)
            pr = 0.017 if n > 60 else 0.022
            pup = shape(f.on([(ix + pr * math.cos(a), iy + pr * math.sin(a)) for a in np.arange(12) * math.pi / 6], deep), True)
            _flat(s, pup & keep, m, "void", 0)
            if n > 48:
                px, py = f.on([(ix - 0.013, iy + 0.002)], deep)[0]
                T.dot(s, px, py, "white", 9, True)
                s.fix[round(py), round(px)] = rgb("ffe9b8")
            line = [(x(-1.12), ev + 0.014), (x(-0.45), lid), (x(0.35), lid - 0.004), (x(1.12), ev + 0.004)]
        else:
            line = [(x(-1.1), ev + 0.008), (x(-0.4), ev + 0.022), (x(0.4), ev + 0.022), (x(1.1), ev + 0.006)]
        ink = T.trace(T.spline(f.on(line, deep), 5))
        for i, (a, b) in enumerate(ink):
            T.dot(s, a, b, "dark", -3.2, True)
            if n > 58 and 0.2 < i / len(ink) < 0.95 and eyes > 0.15:
                T.dot(s, a, b - 1, "dark", -1.6, True)
        # The fold over the lid and the soft line under the eye.
        s.stroke(T.spline(f.on([(x(-0.9), lid - 0.02), (x(0), lid - 0.038), (x(1), lid - 0.016)], deep), 5), -0.8, m)
        s.stroke(T.spline(f.on([(x(-0.7), ev + 0.046), (x(0.1), ev + 0.055), (x(0.9), ev + 0.036)], deep), 5), -0.35 - 0.45 * age, m)
        b0 = 0.372 - lift
        w = 0.016 * thick
        P([(x(-1.3 if far else -1.15), b0 + 0.012 + pinch * (0.0 if far else -0.02)), (x(-0.3), b0 - 0.022), (x(0.6), b0 - 0.018), (x(1.35), b0 + 0.02 + pinch * (-0.02 if far else 0)), (x(0.6), b0 - 0.018 + 1.8 * w), (x(-0.3), b0 - 0.02 + 1.9 * w), (x(-1.1), b0 + 0.012 + 1.2 * w)], brow, -0.2, deep)
        if age > 0.4:
            o = x(1.45 * q)
            for d in (-0.012, 0.012):
                s.stroke(f.on([(o, ev + 0.012 + d * 0.6), (o + q * 0.035, ev + 0.014 + d * 2.2)], deep), -0.6, m)
    # Nostrils and the shade under the nose.
    s.stroke(T.spline(f.on([(-0.058, 0.668), (0, 0.688), (0.055, 0.668)], 0.33), 4), -1.0, m)
    for q in (-0.03, 0.03):
        a, b = f.on([(q, 0.674)], 0.33)[0]
        T.dot(s, a, b, "dark", -1.6, True)
        if n > 58:
            T.dot(s, a + (1 if q > 0 else -1), b, "dark", -1.0, True)
    s.stroke(f.on([(0.068, 0.635), (0.072, 0.662)], 0.3), -0.8, m)
    if mouth:
        big_mouth(s, f, m, mouth, lip)
    if n > 60:  # near to, the nose has its own light: the ball, the far edge of the bridge, the wing
        s.stroke(T.spline(f.on([(0.0, 0.47), (0.0, 0.56), (0.002, 0.60)], 0.35), 4), 0.7, m)
        for q in ((-0.006, 0.628), (0.008, 0.628), (0.0, 0.642)):
            a, b = f.on([q], 0.38)[0]
            T.dot(s, a, b, _name_at(s, a, b), 1.4, True)
        s.stroke(T.spline(f.on([(0.05, 0.615), (0.074, 0.64), (0.066, 0.672)], 0.3), 4), -0.8, m)
    if 0.6 < age <= 1.1:  # the folds that a life of weather and of smiling leaves
        for q in (-1, 1):
            s.stroke(T.spline(f.on([(q * 0.082, 0.675), (q * 0.118, 0.715), (q * 0.138, 0.765)], 0.29), 5), -0.75 * age, m)
    if age > 1.1:  # past forty: the lids have come down a little, and there is weight beside the mouth
        for q in (-1, 1):
            e = 0.18 * q
            for d in (0, 0.012):
                s.stroke(T.spline(f.on([(e - 0.06, 0.428 + d), (e + 0.01, 0.422 + d), (e + 0.075 * q + 0.01, 0.452 + d)], 0.25), 4), -0.45, m)
            s.stroke(T.spline(f.on([(e - 0.05, 0.545), (e + 0.02, 0.556), (e + 0.075, 0.535)], 0.25), 4), -0.5, m)
            # Turned from the lamp, so that it cannot wash them out on the bright side.
            for pts, t in (([(0.088, 0.66), (0.125, 0.70), (0.15, 0.75), (0.158, 0.79)], -0.8), ([(0.135, 0.835), (0.142, 0.875)], -0.8)):
                line = {(round(x), round(y)) for x, y in T.trace(T.spline(f.on([(q * u, w) for u, w in pts], 0.29), 5))}
                for x, y in line:
                    if m[y, x]:
                        s.tone[y, x] = 0.35 + t
                        q3 = s.nrm[y, x] * 0.6 + np.array([0.62, 0.5, 0.6]) * 0.4
                        s.nrm[y, x] = q3 / np.linalg.norm(q3)
    if age > 0.7:
        for k, y in enumerate((0.2, 0.25)):
            s.stroke(T.spline(f.on([(-0.17 + 0.03 * k, y + 0.012), (0, y), (0.18, y + 0.01)], 0.28), 5), -0.55, m)
    if stubble:
        k = m & (v > 0.68 + 0.5 * np.clip(0.2 - np.abs(u - c(0)), 0, 1)) & (noise2(H, W, 1.6, 1.6, 77) > -0.1)
        s.tone[k] -= stubble
    return m


def _flat(s, a, m, name, tone):
    """Colour part of a relief without changing how it faces; name None only shades it."""
    a = a & m
    if name is None:
        s.tone[a] += tone
    else:
        s.mat[a], s.tone[a] = NAMES[name], tone


MOUTHS = {  # half width, corners up, how far open, how round
    "smile": (0.104, 0.024, 0.0),
    "half": (0.094, 0.010, 0.016),
    "calm": (0.09, 0.002, 0.0),
    "small": (0.082, 0.006, 0.018),
    "open": (0.088, 0.008, 0.04),
    "round": (0.055, 0.0, 0.034),
    "wonder": (0.066, 0.004, 0.03),
    "glad": (0.115, 0.03, 0.03),
}


def big_mouth(s, f, m, mood, lip=1.0):
    w, up, gap = MOUTHS[mood]
    v0, d = 0.79, 0.3
    top = [(-w, v0 - up), (-w * 0.45, v0 - 0.016 * lip), (-0.012, v0 - 0.022 * lip), (0.012, v0 - 0.022 * lip), (w * 0.45, v0 - 0.016 * lip), (w, v0 - up)]
    low = [(w * 0.55, v0 + gap + 0.02 * lip), (0, v0 + gap + 0.031 * lip), (-w * 0.55, v0 + gap + 0.02 * lip)]
    a = shape(f.on(top + low, d), True)
    _flat(s, a & (f.V < v0 + gap * 0.5), m, "lipred", -0.5)
    _flat(s, a & (f.V >= v0 + gap * 0.5), m, "lipred", 0.35)
    if gap:
        hole = shape(f.on([(-w * 0.86, v0 - up * 0.6 + 0.002), (0, v0 - 0.004), (w * 0.86, v0 - up * 0.6 + 0.002), (w * 0.5, v0 + gap * 0.85), (0, v0 + gap), (-w * 0.5, v0 + gap * 0.85)], d), True)
        _flat(s, hole, m, "wine", -3.4)
        if gap > 0.02 and mood not in ("round", "wonder"):
            _flat(s, hole & (f.V < v0 + 0.011) & (np.abs(f.U - f.at(0, 0, d)[0]) < w * 0.62), m, "white", -1.0)
    else:
        for x, y in T.trace(T.spline(f.on([(-w, v0 - up), (-w * 0.5, v0 + 0.004), (0, v0 + 0.002), (w * 0.5, v0 + 0.004), (w, v0 - up)], d), 5)):
            T.dot(s, x, y, "wine", -2.6, True)
    for q in (-1, 1):  # the corners tuck in
        x, y = f.on([(q * (w + 0.012), v0 - up - 0.006)], d)[0]
        T.dot(s, x, y, "ruddy" if s.mat[min(H - 1, round(y)), min(W - 1, round(x))] == NAMES["ruddy"] else _name_at(s, x, y), -1.6, True)
    s.stroke(T.spline(f.on([(-0.045, v0 + gap + 0.058), (0, v0 + gap + 0.064), (0.045, v0 + gap + 0.058)], d), 4), -0.7, m)


def _name_at(s, x, y):
    k = s.mat[min(H - 1, max(0, round(y))), min(W - 1, max(0, round(x)))]
    return next(n for n, i in NAMES.items() if i == k)


def strands(s, m, lines, by, seed=1):
    """Locks: lines through hair, each a dark or a bright thread."""
    r = np.random.default_rng(seed)
    for pts in lines:
        s.stroke(T.spline(pts, 6), by if not isinstance(by, tuple) else by[int(r.integers(len(by)))], m)


def cells(frames, box=None, only=None):
    """Cells over the first frame: pixels that differ in any frame, the same in each cell."""
    diff = np.any([(p != frames[0]).any(2) for p in frames], 0)
    if only is not None:
        diff &= only
    ys, xs = np.nonzero(diff)
    x0, y0, x1, y1 = box or (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    out = []
    for p in frames:
        c = np.dstack([p, np.where(diff, 255, 0).astype(np.uint8)])
        c[~diff] = 0
        out.append(c[y0:y1, x0:x1])
    return int(x0), int(y0), diff, out


def save_json(name, info):
    (OUT / name).write_text(json.dumps(info, indent=2) + "\n")


__all__ = ["EVERY", "Image", "grow"]

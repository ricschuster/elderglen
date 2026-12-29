"""paintbox: the shared helpers of the villager portraits (note 15, decision 1).

A portrait script places flat shapes on a 64 by 64 picture, back to front: a part's
silhouette, planes of light and shade cut to that silhouette, a tinted outline, then hand
placed rows of pixels for the face. Points are pixel corners, so (32, 32) is the middle.
A tone is a palette name, `skin4`. Nothing is blended: each plane is one palette step.
"""
import contextlib
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

SIZE = 64


def tone(name):
    if name == ".":
        return 0
    ramp, step = re.fullmatch(r"([a-z]+)(\d+)", name).groups()
    return px.INDEX_OF[(ramp, int(step))]


TILT = (1.0, 0.0, 0.0, 0.0)


@contextlib.contextmanager
def tilt(degrees, x, y):
    """Shapes placed inside lean clockwise about (x, y). Rows and dots stay where they are put."""
    global TILT
    before, a = TILT, math.radians(degrees)
    TILT = (math.cos(a), math.sin(a), x, y)
    yield
    TILT = before


def leaned(x, y, back=False):
    c, s, cx, cy = TILT
    s = -s if back else s
    return cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c


def curve(points, closed=True, steps=12):
    """A smooth line through the points (Catmull-Rom). A third value, (x, y, 1), makes a sharp corner."""
    n = len(points)
    pts = [np.array(leaned(*p[:2]), float) for p in points]
    sharp = [len(p) > 2 for p in points]
    out = []
    for i in range(n if closed else n - 1):
        a, b = pts[i], pts[(i + 1) % n]
        before = pts[i - 1] if closed or i else a
        after = pts[(i + 2) % n] if closed or i + 2 < n else b
        ta = (b - a) / 2 if sharp[i] else (b - before) / 2
        tb = (b - a) / 2 if sharp[(i + 1) % n] else (after - a) / 2
        for t in np.linspace(0, 1, steps, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append((2 * t3 - 3 * t2 + 1) * a + (t3 - 2 * t2 + t) * ta
                       + (3 * t2 - 2 * t3) * b + (t3 - t2) * tb)
    if not closed:
        out.append(pts[-1])
    return np.array(out)


def shape(*points):
    """The pixels whose middle lies inside the smooth closed line through the points."""
    line = curve(points)
    ys, xs = np.mgrid[0:SIZE, 0:SIZE] + 0.5
    inside = np.zeros((SIZE, SIZE), bool)
    for (x1, y1), (x2, y2) in zip(line, np.roll(line, -1, axis=0)):
        if y1 == y2:
            continue
        crosses = (y1 > ys) != (y2 > ys)
        inside ^= crosses & (xs < (x2 - x1) * (ys - y1) / (y2 - y1) + x1)
    return inside


def oval(cx, cy, rx, ry):
    ys, xs = np.mgrid[0:SIZE, 0:SIZE] + 0.5
    xs, ys = leaned(xs, ys, back=True)
    return ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2 <= 1


def stroke(*points, width=1.0, end=None):
    """A line through the points, tapering from `width` to `end`."""
    line = curve(points, closed=False, steps=24)
    widths = np.linspace(width, width if end is None else end, len(line))
    ys, xs = np.mgrid[0:SIZE, 0:SIZE] + 0.5
    out = np.zeros((SIZE, SIZE), bool)
    for (x, y), w in zip(line, widths):
        out |= (xs - x) ** 2 + (ys - y) ** 2 <= (max(w, 1.0) / 2) ** 2
        out[min(SIZE - 1, max(0, int(y))), min(SIZE - 1, max(0, int(x)))] = True
    return out


def moved(mask, dx, dy):
    out = np.zeros_like(mask)
    h, w = mask.shape
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = \
        mask[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return out


class Portrait:
    def __init__(self):
        self.idx = np.zeros((SIZE, SIZE), np.uint8)

    def fill(self, mask, name, within=None):
        self.idx[mask if within is None else mask & within] = tone(name)

    def part(self, mask, base, planes=(), line=None, lit=None):
        """A part: its flat base, its planes in order, then its outline inside the silhouette.
        `lit` is the outline's tone where it faces the light (top left)."""
        self.fill(mask, base)
        for plane, name in planes:
            self.fill(plane, name, mask)
        if line:
            # The picture's own edge is no edge of the part: the bust runs on past the frame.
            grown = np.pad(mask, 1, mode="edge")
            out = [~grown[1:-1, :-2], ~grown[:-2, 1:-1], ~grown[1:-1, 2:], ~grown[2:, 1:-1]]
            self.fill(out[0] | out[1] | out[2] | out[3], line, mask)
            if lit:
                self.fill((out[0] | out[1]) & ~out[2] & ~out[3], lit, mask)
        return mask

    def rows(self, x, y, key, *rows):
        """Hand placed pixels: one letter a pixel, `key` gives each letter's tone, `.` leaves what is there."""
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c not in ". ":
                    self.idx[y + dy, x + dx] = tone(key[c])

    def dots(self, name, *at):
        for x, y in at:
            self.idx[y, x] = tone(name)

    def save(self, person):
        """Writes <person>.png. The PNG is the source once it is there (it may be the owner's own
        drawing), so a script writes over it only with --force."""
        path = os.path.join(HERE, person + ".png")
        if os.path.exists(path) and "--force" not in sys.argv:
            sys.exit(f"{path} is there already; --force draws over it")
        px.write_indexed(self.idx, path)
        print(path)

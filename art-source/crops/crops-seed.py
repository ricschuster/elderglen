#!/usr/bin/env python3
"""crops-seed: the crop art of note 123 (package C1, the spring vegetables), structure pass.

FROZEN: the six spring crops (FROZEN: parsnip, potato, cauliflower, green bean, kale, garlic)
carry the shape pass of 2026-12-05 (package C1b) and their PNGs are the source now; this seed
refuses to write them, even with --force. It stays as the record of the structure pass and
its primitives, for the later crop groups.

Package C3 adds the summer crops, structure pass (melon, tomato, radish, hot pepper, corn,
red cabbage, wheat, hops); with no --only it writes the crops that are not FROZEN. FROZEN
too since their shape pass (C3b, 2026-12-05): the eight summer crops.

Writes art-source/crops/ for each crop (C1: parsnip, potato, cauliflower, green bean, kale
and garlic; C3: the summer crops):

  <id>-g<k>.png   16 by 32, growth stage k (1 to the crop's stage count, ruling 5); the last
                  stage is the grown plant without produce (ruling 4)
  <id>-ripe.png   16 by 32, the ripe plant
  icon-<id>.png   16 by 16, the harvested produce (ruling 2)
  mini-<id>.png   7 by 7, the produce small, for the packet fronts (ruling 3)

Every picture is indexed on the shared palette (transparent index 0), the plant's foot on
row 29 so it lines up with the shared sown picture (objects/crop-0.png, its ridge on rows
19 to 21 of 24, bottom aligned). Foliage on CROP and SAGE, produce on the core produce
ramps (note 123 ruling 6: no land ramp, so nothing turns with the season). Light from the
top left as in the existing crop sources.

Drawn from a few primitives, back to front: each part gets its own outline (its ramp's
step 0, one pixel outside), painted over what lies behind, so overlapping leaves keep a
contour between them. The shape pass (package C1b) edited the PNGs; it refuses to overwrite
an existing PNG unless --force, and never writes a FROZEN crop.

    python3 art-source/crops/crops-seed.py [--force] [--only parsnip,kale]
"""
import argparse
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 16, 32
FROZEN = {"parsnip", "potato", "cauliflower", "green-bean", "kale", "garlic",
          "melon", "tomato", "radish", "hot-pepper", "corn", "red-cabbage", "wheat", "hops"}
STAGES = {"parsnip": 3, "potato": 4, "cauliflower": 5, "green-bean": 5, "kale": 4, "garlic": 3,
          "melon": 5, "tomato": 5, "radish": 4, "hot-pepper": 4, "corn": 5, "red-cabbage": 5,
          "wheat": 3, "hops": 5}


def I(ramp, step):
    return px.INDEX_OF[(ramp, step)]


class Pic:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.idx = np.zeros((h, w), np.uint8)
        self.ys, self.xs = np.mgrid[0:h, 0:w] + 0.5

    def put(self, mask, steps, ramp, outline=True, oramp=None):
        """Paint a part: its outline first (one pixel outside, 4-neighbour), then the fill."""
        if outline:
            d = mask.copy()
            d[1:] |= mask[:-1]
            d[:-1] |= mask[1:]
            d[:, 1:] |= mask[:, :-1]
            d[:, :-1] |= mask[:, 1:]
            self.idx[d & ~mask] = I(oramp or ramp, 0)
        lut = np.array([I(ramp, s) for s in range(len(RAMP_LEN[ramp]))], np.uint8)
        st = np.clip(steps, 1, len(lut) - 1).astype(int)
        self.idx[mask] = lut[st[mask]]

    # ---- shapes -------------------------------------------------------------------------

    def blob(self, cx, cy, rx, ry, ramp, lo, hi, **kw):
        u, v = (self.xs - cx) / rx, (self.ys - cy) / ry
        mask = u * u + v * v <= 1.0
        t = (u + 1.3 * v) / 2.3  # -1 at the lit top left, +1 at the shaded bottom right
        steps = np.rint(hi - (np.clip(t, -1, 1) + 1) / 2 * (hi - lo))
        self.put(mask, steps, ramp, **kw)
        return mask

    def leaf(self, x0, y0, x1, y1, w, ramp, lo, hi, shape="lens", ruffle=0.0, freq=2.3, rib=None, **kw):
        """A leaf from (x0, y0) to its tip (x1, y1), half width w at its widest. shape
        "lens" is pointed at both ends, "cone" widest at the base (a root), "blade" narrow
        and even. The side facing the light is a step lighter, the base a step darker."""
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1.0
        px_, py_ = self.xs - x0, self.ys - y0
        t = (px_ * dx + py_ * dy) / (L * L)
        d = (px_ * -dy + py_ * dx) / L
        tc = np.clip(t, 0, 1)
        if shape == "cone":
            hw = w * (1 - tc) ** 0.8 + 0.25
        elif shape == "blade":
            hw = w * (1 - 0.6 * tc) + 0.2
        else:
            hw = w * np.sin(math.pi * tc) ** 0.7 + 0.25
        if ruffle:
            hw = hw * (1 + ruffle * np.sin(tc * L * freq))
        mask = (t >= -0.02) & (t <= 1.02) & (np.abs(d) <= hw)
        lit = -dy - dx  # the normal's pull toward the top left
        side = np.sign(d * (1 if lit >= 0 else -1))
        steps = np.where(side > 0, hi, hi - 1) - (tc < 0.3) - (tc < 0.12)
        steps = np.maximum(steps, lo)
        self.put(mask, steps, ramp, **kw)
        if rib is not None:  # a lighter midrib from the base to near the tip
            self.line([(x0, y0), (x0 + dx * 0.8, y0 + dy * 0.8)], ramp, rib)
        return mask

    def line(self, pts, ramp, step):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            for k in range(n + 1):
                x = round(x0 + (x1 - x0) * k / n)
                y = round(y0 + (y1 - y0) * k / n)
                if 0 <= x < self.w and 0 <= y < self.h:
                    self.idx[y, x] = I(ramp, step)

    def dot(self, x, y, ramp, step):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.idx[y, x] = I(ramp, step)

    def flower(self, x, y, ramp="linen", hi=4):
        """A small open flower: a plus of petals with a crop outline and a yellow heart."""
        m = np.zeros((self.h, self.w), bool)
        for ex, ey in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + ex < self.w and 0 <= y + ey < self.h:
                m[y + ey, x + ex] = True
        self.put(m, np.full(m.shape, hi), ramp, oramp="crop")
        self.dot(x - 1, y, ramp, hi - 1)
        self.dot(x, y, "bloom", 1)


RAMP_LEN = {name: hs for name, _, hs, *_ in px.RAMPS}

# ---- the crops ------------------------------------------------------------------------------
B = 29  # the foot row


def fan(p, tips, w, ramp="crop", lo=1, hi=4, base=(8, B), **kw):
    for tx, ty in tips:
        p.leaf(base[0], base[1], tx, ty, w, ramp, lo, hi, **kw)


def parsnip(stage):
    p = Pic()
    n = 3 if stage == "ripe" else stage
    fronds = {
        1: [(5.5, 24), (10.5, 23)],
        2: [(3, 22), (6, 18.5), (10.5, 18.5), (13.5, 22)],
        3: [(1.5, 20), (4, 15.5), (7.5, 13), (11, 14), (14, 17), (15, 22)],
    }[n]
    foot = (8, B - 1) if n >= 3 else (8, B)
    for tx, ty in fronds:
        p.line([foot, (tx, ty)], "crop", 2)
        for f in ((0.45, 0.8) if n >= 2 else (0.7,)):  # feathery: leaflet pairs
            mx, my = foot[0] + (tx - foot[0]) * f, foot[1] + (ty - foot[1]) * f
            p.leaf(mx, my, mx - 1.8, my - 1.6, 0.7, "crop", 3, 5)
            p.leaf(mx, my, mx + 1.8, my - 1.6, 0.7, "crop", 3, 5)
        p.dot(int(tx), int(ty), "crop", 4)
    if stage == 3:
        p.blob(8, B + 0.3, 2.4, 1.0, "cream", 2, 4)
    if stage == "ripe":
        p.blob(8, B - 1.4, 3.8, 2.4, "cream", 2, 4)
        p.line([(6, B - 3), (10, B - 3)], "cream", 1)
    return p.idx


def bush(p, cells, lo=1, hi=4):
    for cx, cy, rx, ry, k in cells:
        p.blob(cx, cy, rx, ry, "crop", lo, hi - k)


def potato(stage):
    p = Pic()
    if stage == 1:
        fan(p, [(4.5, 25), (11.5, 25), (8, 23.5)], 1.8)
        return p.idx
    if stage == 2:
        p.line([(8, B), (8, 24)], "crop", 1)
        bush(p, [(5, 25.5, 2.6, 2, 1), (11, 25.5, 2.6, 2, 1), (8, 23, 2.6, 2.2, 0),
                 (5.5, 27.5, 2.2, 1.6, 0), (10.5, 27.5, 2.2, 1.6, 0)])
        return p.idx
    big = stage != 3
    cells = [(4, 24, 3, 2.6, 1), (12, 24, 3, 2.6, 1), (8, 20.5, 3.2, 2.6, 1),
             (3, 27.5, 2.6, 1.8, 0), (13, 27.5, 2.6, 1.8, 0), (6, 23, 2.8, 2.4, 0),
             (10.5, 22.5, 2.8, 2.4, 0), (8, 26.5, 3.2, 2.4, 0)]
    if big:
        cells = [(3.5, 21, 3, 2.6, 1), (12.5, 20.5, 3, 2.6, 1), (8, 16.5, 3.2, 2.8, 1),
                 (2.5, 25.5, 2.4, 2.4, 1), (13.5, 25, 2.4, 2.4, 1), (5.5, 19, 3, 2.6, 0),
                 (10.5, 18.5, 3, 2.6, 0), (5, 24, 3.2, 2.8, 0), (11, 24, 3.2, 2.8, 0),
                 (8, 21.5, 3, 2.6, 0), (8, 27, 4, 2.2, 1)]
    bush(p, cells)
    if stage == 4:
        for fx, fy in ((5, 16), (11, 15), (8, 13)):
            p.flower(fx, fy)
    if stage == "ripe":
        for cx, cy, rx in ((3.5, B - 0.6, 2.4), (12.5, B - 0.4, 2.3), (8, B + 0.2, 2.6)):
            p.blob(cx, cy, rx, 1.7, "cream", 2, 3)
    return p.idx


def cauliflower(stage):
    p = Pic()
    if stage == 1:
        fan(p, [(4.5, 25.5), (11.5, 25.5)], 1.6, "sage", 1, 4)
        return p.idx
    if stage == 2:
        fan(p, [(3, 25), (6, 21.5), (10, 21.5), (13, 25)], 1.9, "sage", 1, 4)
        return p.idx
    if stage == 3:
        fan(p, [(1.5, 24), (4, 19.5), (8, 17.5), (12, 19.5), (14.5, 24)], 2.3, "sage", 1, 4)
        return p.idx
    fan(p, [(1, 22), (3, 16.5), (6.5, 13.5), (9.5, 13.5), (13, 16.5), (15, 22)], 2.8,
        "sage", 1, 4)
    if stage == 4:
        fan(p, [(4.5, 21), (11.5, 21)], 2.4, "sage", 2, 4)
        return p.idx
    if stage == 5:
        p.blob(8, 20.5, 2.4, 1.8, "sage", 3, 4)
    if stage == "ripe":
        p.blob(8, 20, 5.2, 3.8, "cream", 3, 4)
        for x, y in ((6, 18), (9, 17.5), (7, 20.5), (10.5, 19.5), (4.5, 20.5), (12, 21.5)):
            p.dot(int(x), int(y), "cream", 3)
        fan(p, [(2.5, 23), (13.5, 23)], 2.2, "sage", 2, 4)
        return p.idx
    fan(p, [(2.5, 21.5), (13.5, 21.5)], 2.6, "sage", 2, 4)
    return p.idx


def stake(p, top=5):
    m = np.zeros((p.h, p.w), bool)
    m[top:B + 1, 7:9] = True
    steps = np.full(m.shape, 1)
    steps[:, 7] = 2
    p.put(m, steps, "cream")
    p.dot(7, top, "cream", 3)


def green_bean(stage):
    p = Pic()
    stake(p)
    top = {1: 26, 2: 22, 3: 16, 4: 11, 5: 7, "ripe": 7}[stage]
    # The vine twines up the stake: a line crossing it every few rows.
    pts = [(8, B)]
    y, side = B, 1
    while y - 3 >= top:
        y -= 3
        pts.append((9 if side > 0 else 6, y))
        side = -side
    if len(pts) > 1:
        p.line(pts, "crop", 2)
    leaves = []
    y, side = B - 1, -1
    while y >= top:
        leaves.append((y, side))
        y -= 4 if stage != 1 else 2
        side = -side
    for y, side in reversed(leaves):
        x = 7 if side < 0 else 8
        p.leaf(x, y, x + side * 5.5, y - 2, 1.6, "crop", 1, 3)
    if stage == 1:
        p.leaf(8, B, 8, B - 4, 1.4, "crop", 2, 4)
    if stage in (5, "ripe"):
        for fx, fy in ((3, 13), (12, 9), (13, 19)):
            if stage == 5:
                p.flower(fx, fy)
    if stage == "ripe":
        for x, y in ((3.5, 12), (12.5, 10), (4.5, 20), (11.5, 18), (10, 25)):
            p.leaf(x, y, x + 0.8, y + 6, 1.0, "crop", 4, 5, shape="lens")
    return p.idx


def kale(stage):
    p = Pic()
    sets = {
        1: ([(5, 25), (11, 24.5)], 1.7),
        2: ([(3, 23), (6.5, 20), (10, 20.5), (13, 23)], 2.0),
        3: ([(2, 21), (4, 17), (8, 15.5), (12, 17), (14.5, 21), (8.5, 22)], 2.4),
        4: ([(1.5, 19), (3.5, 14), (7, 12), (10.5, 12.5), (13, 14.5), (15, 19.5), (6, 21),
             (10.5, 21)], 2.7),
        "ripe": ([(1, 18), (3, 12.5), (6.5, 10), (10, 10), (13, 12.5), (15, 18), (5.5, 20),
                  (11, 20), (8, 16)], 2.9),
    }
    tips, w = sets[stage]
    hi = 4 if stage == "ripe" else 3
    for tx, ty in tips:
        p.leaf(8, B, tx, ty, w * 0.85, "crop", 1, hi - 1, ruffle=0.7, freq=3.4, rib=hi)
    return p.idx


def garlic(stage):
    p = Pic()
    tips = {
        1: [(6.5, 24), (9.5, 23)],
        2: [(5, 20), (7.5, 17.5), (10, 18.5), (12, 22)],
        3: [(2.5, 18), (5, 13), (8, 10.5), (11, 12.5), (13.5, 17)],
    }[3 if stage == "ripe" else stage]
    for tx, ty in tips:
        p.leaf(8, B - 1, tx, ty, 0.9, "crop", 2, 4, shape="blade")
    if stage == "ripe":
        for tx, ty in tips[::2]:  # yellowed tips
            p.dot(int(tx), int(ty) + 1, "gold", 3)
    if stage == 3:
        p.blob(8, B, 2.0, 1.2, "cream", 3, 4)
    if stage == "ripe":
        p.blob(8, B - 1.3, 3.0, 2.3, "cream", 3, 4)
        p.leaf(8, B - 3, 8, B - 5.5, 1.0, "cream", 3, 4, shape="blade")
        p.dot(9, B - 1, "root", 3)
    return p.idx


# ---- the summer crops (package C3) ----------------------------------------------------------


def curve(p, pts, w0, w1, ramp, lo, hi, **kw):
    """A curved blade or vine along the quadratic Bezier pts (three points), half width w0 at
    the base tapering to w1 at the tip. The side facing the top left is a step lighter."""
    (ax, ay), (bx, by), (cx, cy) = pts
    n = 48
    ts = np.linspace(0, 1, n)
    sx = (1 - ts) ** 2 * ax + 2 * (1 - ts) * ts * bx + ts * ts * cx
    sy = (1 - ts) ** 2 * ay + 2 * (1 - ts) * ts * by + ts * ts * cy
    tx = 2 * (1 - ts) * (bx - ax) + 2 * ts * (cx - bx)
    ty = 2 * (1 - ts) * (by - ay) + 2 * ts * (cy - by)
    dxs = p.xs[..., None] - sx
    dys = p.ys[..., None] - sy
    dist = np.hypot(dxs, dys)
    k = dist.argmin(-1)
    dmin = dist.min(-1)
    width = w0 + (w1 - w0) * ts[k]
    mask = dmin <= width
    cross = tx[k] * dys[np.arange(p.h)[:, None], np.arange(p.w)[None, :], k] - \
        ty[k] * dxs[np.arange(p.h)[:, None], np.arange(p.w)[None, :], k]
    nrm_lit = -(tx[k] * 1 - ty[k] * -1)  # sign of the left normal against the light
    side = np.sign(cross) * np.sign(nrm_lit + 1e-6)
    steps = np.where(side < 0, hi, hi - 1) - (ts[k] < 0.15)
    steps = np.maximum(steps, lo)
    p.put(mask, steps, ramp, **kw)
    return mask


def pole(p, top=1, x=7, ramp="cream", bar=False):
    m = np.zeros((p.h, p.w), bool)
    m[top:B + 1, x:x + 2] = True
    steps = np.full(m.shape, 1)
    steps[:, x] = 2
    p.put(m, steps, ramp)
    p.dot(x, top, ramp, 3)
    if bar:  # the hop string's crossbar
        m = np.zeros((p.h, p.w), bool)
        m[top, 3:13] = True
        steps = np.full(m.shape, 3)
        p.put(m, steps, ramp)


def seedling(p, ramp="crop", w=1.6, spread=3.5, h=4.0, lo=1, hi=4):
    """Stage 1: two cotyledons on a short stem, a little bigger than the sown sprouts."""
    p.line([(8, B), (8, B - 3)], ramp, 2)
    p.leaf(8, B - 3, 8 - spread, B - h - 1.5, w, ramp, lo, hi)
    p.leaf(8, B - 3, 8 + spread, B - h - 1, w, ramp, lo, hi)


def melon(stage):
    p = Pic()
    if stage == 1:
        seedling(p, w=1.8, spread=3.8, h=4.5)
        return p.idx
    n = 5 if stage == "ripe" else stage
    # Runners along the ground with broad lobed leaves standing on short stalks, gaps
    # between them so the vine reads, not a hedge.
    reach = {2: 3, 3: 6, 4: 7.5, 5: 7.5}[n]
    p.line([(8 - reach, B - 1), (6, B), (10, B), (8 + reach, B - 1)], "crop", 2)
    leaves = {
        2: [(7, 4.5, 23), (9, 11.5, 22.5)],
        3: [(6, 3.5, 22.5), (10, 12.5, 22), (3, 1.5, 25.5), (13, 14.5, 25.5)],
        4: [(6, 4.5, 20.5), (10, 11.5, 20), (3, 1, 23.5), (13, 15, 23.5), (8, 8, 23.5)],
        5: [(6, 4, 19.5), (10, 12, 19), (2.5, 0.5, 23), (13.5, 15.5, 23), (8, 8, 22.5),
            ],
    }[n]
    for x0, tx, ty in leaves:
        p.line([(x0, B - 1), ((x0 + tx) / 2, ty + 3)], "crop", 1)
        w = 2.6 if n >= 3 else 2.2
        p.leaf((x0 + tx) / 2 - 0.5 * (tx - x0) / 4, ty + 3.5, tx, ty - 1.2, w, "crop", 1, 4,
               ruffle=0.4, freq=1.6, rib=4)
    if n >= 3:  # yellow flowers along the runners
        for fx, fy in ((2, 27), (13, 27)) if n >= 4 else ((13, 27),):
            p.flower(fx, fy, "gold", 4)
    if stage == 5:  # a young melon
        p.blob(10.5, B - 1.2, 2.0, 1.6, "sage", 2, 4, oramp="crop")
    if stage == "ripe":
        p.blob(9.5, B - 2.6, 4.8, 3.4, "sage", 2, 4, oramp="crop")
        for x in (7.5, 10, 12.5):  # dark stripes along the rind
            p.line([(x - 0.5, B - 5), (x, B - 2.5), (x - 0.5, B)], "crop", 2)
        p.dot(6, B - 4, "sage", 4)
        p.dot(7, B - 5, "sage", 4)
    return p.idx


def tomato(stage):
    p = Pic()
    if stage == 1:
        seedling(p, w=1.4, spread=3.2, h=4.5)
        return p.idx
    n = 5 if stage == "ripe" else stage
    top = {2: 20, 3: 15, 4: 10, 5: 7}[n]
    pole(p, top=max(top - 5, 2), x=7)
    p.line([(8, B), (8, top + 2)], "crop", 2)
    # Pointed serrated leaves off the stem, alternating, the lower ones longer.
    ys = list(range(B - 3, top, -4 if n >= 3 else -3))
    for i, y in enumerate(reversed(ys)):
        side = 1 if i % 2 else -1
        ln = 4.0 + 2.2 * (y - top) / max(B - top, 1)
        p.leaf(8, y, 8 + side * ln, y - 2.2, 1.7, "crop", 1, 4, ruffle=0.45, freq=3.0)
        if n >= 3:
            p.leaf(8, y + 1, 8 - side * (ln - 1.5), y - 1.2, 1.4, "crop", 1, 3, ruffle=0.45,
                   freq=3.0)
    p.leaf(8, top + 2, 8, top - 1, 1.3, "crop", 2, 5)
    if stage == 5:
        for fx, fy in ((3, 14), (12, 11), (4, 21), (13, 19)):
            p.flower(fx, fy, "gold", 4)
    if stage == "ripe":
        for cx, cy in ((4, 15), (12.5, 12.5), (3.5, 21.5), (12, 20), (10, 25.5)):
            for ox, oy in ((-0.8, 0.2), (1.0, 0.6)):
                p.blob(cx + ox, cy + oy, 1.55, 1.45, "fruit", 2, 4)
            p.dot(int(cx), int(cy - 1.2), "crop", 3)
    return p.idx


def radish(stage):
    p = Pic()
    if stage == 1:
        seedling(p, w=1.5, spread=3.0, h=4.0)
        return p.idx
    n = 4 if stage == "ripe" else stage
    tips = {
        2: [(4.5, 23.5), (8, 21.5), (11.5, 23.5)],
        3: [(3, 23), (5.5, 19), (10, 18.5), (13, 22.5)],
        4: [(2, 22), (4.5, 17), (8.5, 15.5), (12, 17), (14, 21.5)],
    }[n]
    for tx, ty in tips:
        p.leaf(8, B - 1, tx, ty, 1.8 + 0.2 * n, "crop", 1, 4, ruffle=0.5, freq=2.6, rib=4)
    if stage == 4:
        p.blob(8, B + 0.2, 2.2, 1.0, "fruit", 3, 4)
    if stage == "ripe":
        p.blob(8, B - 1.3, 3.2, 2.5, "fruit", 3, 4)
        p.dot(7, B - 2, "fruit", 4)
        for tx, ty in ((5.5, 22), (10.5, 22)):
            p.leaf(8, B - 3, tx, ty, 1.6, "crop", 2, 4, ruffle=0.5, freq=2.6)
    return p.idx


def hot_pepper(stage):
    p = Pic()
    if stage == 1:
        seedling(p, w=1.3, spread=3.0, h=4.5)
        return p.idx
    n = 4 if stage == "ripe" else stage
    top = {2: 21, 3: 16, 4: 12}[n]
    p.line([(8, B), (8, top + 1)], "crop", 1)
    branches = {
        2: [(8, 26, 4, 22), (8, 25, 12, 21.5), (8, 23, 8, 20)],
        3: [(8, 25, 3, 21), (8, 24, 13, 20), (8, 21, 4.5, 16.5), (8, 20, 11.5, 16),
            (8, 18, 8, 15)],
        4: [(8, 26, 2, 23), (8, 26, 14, 22.5), (8, 23, 2.5, 18), (8, 22, 13.5, 17.5),
            (8, 19, 4.5, 13.5), (8, 18, 11.5, 13), (8, 15, 8, 11)],
    }[n]
    for x0, y0, x1, y1 in branches:
        p.leaf(x0, y0, x1, y1, 1.5, "crop", 1, 4, rib=4)
    if stage == 4:
        for fx, fy in ((3, 18), (12, 15), (6, 12), (13, 22)):
            p.flower(fx, fy, "linen", 4)
    if stage == "ripe":
        for x, y in ((3.5, 17.5), (12.5, 16.5), (5, 23), (11, 22.5)):
            p.leaf(x, y, x + 0.8, y + 5.5, 0.8, "fruit", 2, 4, shape="cone")
            p.dot(int(x), int(y) - 1, "crop", 3)
    return p.idx


def corn(stage):
    p = Pic()
    if stage == 1:
        curve(p, [(8, B), (6, 26), (4, 24.5)], 1.2, 0.3, "crop", 1, 4)
        curve(p, [(8, B), (9, 25), (11.5, 23)], 1.2, 0.3, "crop", 1, 4)
        return p.idx
    n = 5 if stage == "ripe" else stage
    top = {2: 21, 3: 13, 4: 6, 5: 3}[n]
    # The stalk, then long blades arching out and drooping at the tip.
    m = np.zeros((p.h, p.w), bool)
    m[top:B + 1, 7:9] = True
    st = np.full(m.shape, 3)
    st[:, 8] = 2
    p.put(m, st, "crop")
    span = B - top
    blades = []
    for i, f in enumerate((0.15, 0.32, 0.5, 0.68, 0.84)[: {2: 2, 3: 3, 4: 4, 5: 5}[n]]):
        y = B - span * f
        side = -1 if i % 2 == 0 else 1
        reach = 6.5 if n >= 3 else 4.5
        blades.append((y, side, reach))
    for y, side, reach in blades:
        x0 = 7 if side < 0 else 8.9
        curve(p, [(x0, y), (8 + side * reach * 0.6, y - 4.5), (8 + side * reach, y + 0.5)],
              1.3, 0.3, "crop", 1, 4)
    if n >= 4:  # the tassel
        for dx in (-2, 0, 2):
            p.leaf(8, top + 1, 8 + dx, top - 2.5, 0.6, "gold", 2, 4, shape="blade")
    if stage == "ripe":
        # The cobs lean out from the stalk: a pale husk, the gold kernels at its open
        # end, the silk hanging off the tip.
        for cx, cy, side in ((4, 15, -1), (12, 20, 1)):
            bx = 7 if side < 0 else 9
            p.leaf(bx, cy + 3, cx, cy - 4, 1.9, "sage", 2, 4)
            p.leaf(bx + side * -0.2 + (cx - bx) * 0.45, cy + 3 - 7 * 0.45, cx, cy - 4.5, 1.1,
                   "gold", 3, 4)
            p.line([(cx, cy - 5), (cx + side * 1.5, cy - 6), (cx + side * 2, cy - 4)],
                   "cream", 4)
    return p.idx


def red_cabbage(stage):
    p = Pic()
    if stage == 1:
        seedling(p, "sage", w=1.7, spread=3.4, h=4.2)
        return p.idx
    n = 5 if stage == "ripe" else stage
    sets = {
        2: ([(3.5, 25), (6.5, 22), (9.5, 22), (12.5, 25)], 2.0),
        3: ([(1.5, 24.5), (4, 20), (8, 18.5), (12, 20), (14.5, 24.5)], 2.4),
        4: ([(1, 23.5), (2.5, 18.5), (6.5, 16), (10, 16), (13.5, 18.5), (15, 23.5)], 2.7),
        5: ([(0.5, 23), (2, 17.5), (6, 14.5), (10, 14.5), (14, 17.5), (15.5, 23)], 2.9),
    }
    tips, w = sets[n]
    for tx, ty in tips:
        p.leaf(8, B, tx, ty, w, "sage", 1, 4, ruffle=0.3, freq=1.8, rib=4)
    if n >= 4:  # the inner leaves turn purple
        inner = [(4.5, 21.5), (11.5, 21.5)] if n == 4 else [(3.5, 22), (12.5, 22)]
        for tx, ty in inner:
            p.leaf(8, B, tx, ty, 2.4, "root", 2, 4, oramp="root", rib=5)
    if stage == 5:
        p.blob(8, 23, 2.6, 2.0, "root", 2, 4)
    if stage == "ripe":
        p.blob(8, 21.5, 4.4, 3.8, "root", 2, 5)
        p.line([(5.5, 19), (8, 21), (8.5, 24.5)], "root", 2)
        p.line([(10.5, 19), (9, 21.5)], "root", 3)
        for tx, ty in ((2.5, 25), (13.5, 25)):
            p.leaf(8, B, tx, ty, 2.3, "sage", 2, 4, rib=4)
    return p.idx


def wheat(stage):
    """Thin stems, each a light line with a dark line on its shaded right, so the clump
    keeps its gaps; seed heads outlined on top."""
    p = Pic()
    n = 3 if stage == "ripe" else stage
    ramp = "gold" if stage == "ripe" else "crop"
    tips = {
        1: [(5.5, 23), (8, 21.5), (10.5, 23.5)],
        2: [(2.5, 19), (5.5, 15.5), (8, 14), (10.5, 15.5), (13.5, 19)],
        3: [(1, 13), (4, 8), (7.5, 6), (11, 7.5), (14.5, 12)],
    }[n]
    for tx, ty in tips:
        bx = 7.5 + (tx - 8) * 0.25
        p.line([(bx + 1, B), (tx + 1, ty + 1)], ramp, 0 if ramp == "crop" else 1)
        p.line([(bx, B), (tx, ty)], ramp, 3)
    for tx, ty in ((2.5, 24 - 2 * n), (13.5, 23.5 - 2 * n)) if n >= 2 else ():
        p.line([(8, B - 1), ((8 + tx) / 2, ty + 1), (tx, ty + 2)], ramp, 2)  # a blade either side
    if n == 3:  # the seed heads, green then gold
        for tx, ty in tips:
            hx = tx + (tx - 8) * 0.08
            p.leaf(tx, ty + 3, hx, ty - 2, 0.6, ramp, 2, 4)
    return p.idx


def hops(stage):
    p = Pic()
    pole(p, top=1, x=7, bar=True)
    top = {1: 26, 2: 21, 3: 15, 4: 9, 5: 4, "ripe": 4}[stage]
    # The bine twines up the string, crossing it every few rows.
    pts = [(8, B)]
    y, side = B, 1
    while y - 3 >= top:
        y -= 3
        pts.append((10 if side > 0 else 5, y))
        side = -side
    if len(pts) > 1:
        p.line(pts, "crop", 2)
    if stage == 1:
        seedling(p, w=1.5, spread=3.2, h=4.5)
        return p.idx
    y, side = B - 2, -1
    leaves = []
    while y >= top:
        leaves.append((y, side))
        y -= 4
        side = -side
    for y, side in reversed(leaves):  # broad lobed leaves, the hop's three points
        x = 7 if side < 0 else 9
        p.leaf(x, y, x + side * 5.5, y - 1.5, 2.3, "crop", 1, 3, ruffle=0.5, freq=1.3, rib=4)
    if stage == "ripe":
        for x, y in ((3, 8), (12.5, 11), (3.5, 16), (12, 19), (4, 23.5), (11.5, 26)):
            for ox in (-0.9, 0.9):
                p.leaf(x + ox, y - 1.5, x + ox * 1.2, y + 2.2, 1.15, "crop", 4, 5)
            p.dot(int(x - 1), int(y - 1), "gold", 4)
    return p.idx


DRAW = {"parsnip": parsnip, "potato": potato, "cauliflower": cauliflower,
        "green-bean": green_bean, "kale": kale, "garlic": garlic,
        "melon": melon, "tomato": tomato, "radish": radish, "hot-pepper": hot_pepper,
        "corn": corn, "red-cabbage": red_cabbage, "wheat": wheat, "hops": hops}

# ---- icons and minis -------------------------------------------------------------------------


def icon(crop, size=16):
    s = size / 16
    p = Pic(size, size)

    def S(*v):
        return [x * s for x in v]

    if crop == "parsnip":
        for tx, ty in ((4, 1), (7.5, 0.5), (11, 1.5)):
            p.leaf(*S(7.5, 5, tx, ty), max(1.1 * s, 0.7), "crop", 2, 4)
        p.leaf(*S(7.5, 4, 9.5, 15), 3.4 * s, "cream", 2, 4, shape="cone")
    elif crop == "potato":
        p.blob(*S(8, 9.5, 6, 4.3), "cream", 1, 3)
        if size >= 16:
            for x, y in ((5, 8), (9, 11), (11, 8)):
                p.dot(x, y, "cream", 1)
    elif crop == "cauliflower":
        p.blob(*S(8, 7.5, 6, 4.4), "cream", 2, 4)
        if size >= 16:
            for x, y in ((6, 6), (9, 5), (10, 8), (5, 9), (7, 9)):
                p.dot(x, y, "cream", 3)
        p.leaf(*S(8, 14.5, 1.5, 9), 2.6 * s, "sage", 1, 4)
        p.leaf(*S(8, 14.5, 14.5, 9), 2.6 * s, "sage", 1, 4)
    elif crop == "green-bean":
        pods = ((2, 3, 10, 14), (5, 2, 13, 12)) if size >= 16 else ((1, 1, 5.5, 5.5),)
        for x0, y0, x1, y1 in pods:
            p.leaf(x0 * (1 if size >= 16 else 1), y0, x1, y1, max(1.5 * s, 0.9), "crop", 3, 5)
    elif crop == "kale":
        for tx, ty in ((2.5, 4), (6, 1), (10.5, 1.5), (13.5, 5)):
            p.leaf(*S(8, 15, tx, ty), 2.5 * s, "crop", 1, 3, ruffle=0.7, freq=3.4, rib=4)
    elif crop == "garlic":
        p.blob(*S(8, 10, 5.4, 4.2), "cream", 3, 4)
        p.leaf(*S(8, 6.5, 8, 1), max(1.2 * s, 0.8), "cream", 3, 4, shape="blade")
        if size >= 16:
            for x in (6, 10):
                p.line([(x, 8), (x, 12)], "cream", 2)
            p.line([(8, 7), (8, 13)], "root", 3)
    elif crop == "melon":
        p.leaf(8, 3, 8.5, 1, 0.6, "crop", 2, 3, shape="blade")
        p.blob(8, 9, 7, 5.6, "sage", 2, 4, oramp="crop")
        for x0, x1 in ((4, 3.5), (8, 8), (12, 12.5)):
            p.line([(x0 + 1, 4), (x1 - 0.5, 9), (x0 + 0.5, 13.5)], "crop", 2)
        p.dot(4, 6, "sage", 4)
        p.dot(5, 5, "sage", 4)
    elif crop == "tomato":
        p.blob(8, 9.5, 6.2, 5.4, "fruit", 2, 4)
        p.line([(4, 7), (5, 6)], "fruit", 4)
        for tx, ty in ((4.5, 5), (11.5, 5), (8, 2.5)):
            p.leaf(8, 5.2, tx, ty, 0.8, "crop", 2, 4)
        p.dot(8, 4, "crop", 3)
    elif crop == "radish":
        for tx, ty in ((4, 0.5), (8, 0.2), (12, 1)):
            p.leaf(8, 6, tx, ty, 1.4, "crop", 2, 4)
        p.leaf(8, 12, 9.5, 15.8, 1.2, "cream", 3, 4, shape="cone")
        p.blob(8, 9.5, 4.8, 3.8, "fruit", 3, 4)
        p.dot(6, 8, "fruit", 4)
        p.line([(7, 12), (9, 12)], "cream", 4)
    elif crop == "hot-pepper":
        curve(p, [(6, 5), (8, 13), (13, 15)], 1.9, 0.4, "fruit", 1, 3)
        p.line([(6, 7), (7, 10)], "fruit", 4)
        p.leaf(6.5, 4.5, 3.5, 3.5, 1.2, "crop", 2, 4)
        p.leaf(6.5, 4.5, 8.5, 2.5, 1.0, "crop", 2, 4)
        p.line([(5, 3), (4, 0)], "crop", 2)
    elif crop == "corn":
        p.leaf(4.5, 14, 11.5, 1.5, 3.2, "gold", 2, 4)
        for k in range(4):
            p.line([(5 + k * 1.7, 11 - k * 2.6), (7 + k * 1.7, 12 - k * 2.6)], "gold", 2)
        p.leaf(4, 15, 2, 4, 1.8, "sage", 2, 4)
        p.leaf(4, 15, 13, 9, 1.8, "sage", 2, 4)
    elif crop == "red-cabbage":
        p.blob(8, 8.5, 6.4, 5.8, "root", 2, 5)
        p.line([(4, 5), (7, 8), (7, 13)], "root", 2)
        p.line([(11, 4), (9, 7)], "root", 3)
        p.line([(12, 9), (10, 11)], "root", 2)
        p.leaf(8, 15, 1, 11, 2.2, "sage", 2, 4, rib=4)
        p.leaf(8, 15, 15, 11, 2.2, "sage", 2, 4, rib=4)
    elif crop == "wheat":
        for x0, x1 in ((7, 3), (8, 6.5), (8, 9.5), (9, 13)):
            p.line([(x0 + (x1 - x0) * 0.1, 15), (x1, 5)], "gold", 2)
        for tx in (3, 6.5, 9.5, 13):
            p.leaf(tx + (8 - tx) * 0.05, 6.5, tx + (tx - 8) * 0.15, 0.5, 1.2, "gold", 2, 4)
        m = np.zeros((p.h, p.w), bool)
        m[9:11, 5:11] = True
        p.put(m, np.full(m.shape, 3), "fruit")
    elif crop == "hops":
        p.leaf(8, 1, 13.5, 3, 2.0, "crop", 1, 4, ruffle=0.4, freq=1.6)
        p.line([(8, 1), (5, 5), (10, 6)], "crop", 2)
        for x, y in ((5, 5), (10, 6.5), (7, 9.5)):
            p.leaf(x, y, x + 0.3, y + 6, 2.2, "crop", 4, 5)
            for k in (2, 4):
                p.line([(x - 1, y + k), (x + 1, y + k)], "crop", 3)
            p.dot(int(x - 1), int(y + 1), "gold", 4)
    return p.idx


def mini(crop):
    p = Pic(7, 7)
    if crop == "parsnip":
        p.leaf(3, 2, 3.8, 6.6, 1.7, "cream", 2, 4, shape="cone")
        p.dot(2, 0, "crop", 3)
        p.dot(4, 0, "crop", 3)
    elif crop == "potato":
        p.blob(3.5, 3.6, 2.8, 2.1, "cream", 1, 3)
    elif crop == "cauliflower":
        p.blob(3.5, 3, 2.6, 1.8, "cream", 3, 4)
        p.line([(1, 5), (5, 5)], "sage", 2)
    elif crop == "green-bean":
        p.leaf(1, 1, 5.8, 5.8, 1.0, "crop", 3, 5)
    elif crop == "kale":
        p.leaf(3.5, 6.8, 2, 1, 1.6, "crop", 1, 3, ruffle=0.5, freq=3.4)
        p.leaf(3.5, 6.8, 5.5, 1.5, 1.4, "crop", 1, 3, ruffle=0.5, freq=3.4)
    elif crop == "garlic":
        p.blob(3.5, 4.3, 2.6, 1.9, "cream", 3, 4)
        p.dot(3, 1, "cream", 3)
    elif crop == "melon":
        p.blob(3.5, 3.6, 3.0, 2.4, "sage", 2, 4, oramp="crop")
        p.line([(3, 2), (3, 5)], "crop", 2)
    elif crop == "tomato":
        p.blob(3.5, 4, 2.8, 2.3, "fruit", 2, 4)
        p.line([(2, 1), (4, 1)], "crop", 3)
    elif crop == "radish":
        p.blob(3.5, 3.8, 2.3, 1.9, "fruit", 3, 4)
        p.dot(3, 6, "cream", 3)
        p.dot(3, 0, "crop", 3)
    elif crop == "hot-pepper":
        p.leaf(2, 1.5, 5, 6.6, 1.5, "fruit", 2, 4, shape="cone")
        p.dot(1, 0, "crop", 3)
    elif crop == "corn":
        p.leaf(1.5, 6.5, 5.5, 0.5, 1.6, "gold", 2, 4)
        p.dot(1, 5, "sage", 3)
    elif crop == "red-cabbage":
        p.blob(3.5, 3.5, 2.9, 2.6, "root", 2, 5)
    elif crop == "wheat":
        for x in (1.5, 3.5, 5.5):
            p.line([(3.5, 6), (x, 2)], "gold", 3)
            p.dot(round(x), 1, "gold", 4)
    elif crop == "hops":
        p.leaf(3.5, 0.5, 3.5, 6.5, 1.8, "crop", 4, 5)
    return p.idx


# ---- write ------------------------------------------------------------------------------------


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--force", action="store_true", help="overwrite existing PNGs")
    ap.add_argument("--only", help="comma separated crop ids")
    a = ap.parse_args()
    crops = a.only.split(",") if a.only else [c for c in STAGES if c not in FROZEN]
    frozen = [c for c in crops if c in FROZEN]
    if frozen:
        sys.exit(f"crops-seed is FROZEN for {', '.join(frozen)}: the PNGs carry the shape pass "
                 "(C1b, C3b) and are the source; not written, --force does not apply")
    out = {}
    for c in crops:
        for k in range(1, STAGES[c] + 1):
            out[f"{c}-g{k}"] = DRAW[c](k)
        out[f"{c}-ripe"] = DRAW[c]("ripe")
        out[f"icon-{c}"] = icon(c)
        out[f"mini-{c}"] = mini(c)
    clash = [n for n in out if os.path.exists(os.path.join(HERE, n + ".png"))]
    if clash and not a.force:
        sys.exit(f"refused: {len(clash)} PNGs exist ({clash[0]}, ...); --force to overwrite")
    for n, idx in out.items():
        px.write_indexed(idx, os.path.join(HERE, n + ".png"))
    print(f"wrote {len(out)} PNGs in art-source/crops/")


if __name__ == "__main__":
    main()

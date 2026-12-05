#!/usr/bin/env python3
"""crops-seed: the crop art of note 123 (package C1, the spring vegetables), structure pass.

FROZEN: the six spring crops (FROZEN: parsnip, potato, cauliflower, green bean, kale, garlic)
carry the shape pass of 2026-12-05 (package C1b) and their PNGs are the source now; this seed
refuses to write them, even with --force. It stays as the record of the structure pass and
its primitives, for the later crop groups.

Package C3 adds the summer crops, structure pass (melon, tomato, radish, hot pepper, corn,
red cabbage, wheat, hops); with no --only it writes the crops that are not FROZEN. FROZEN
too since their shape pass (C3b, 2026-12-05): the eight summer crops.

Package C4 adds the fall crops, structure pass (pumpkin, eggplant, sweet potato, beet,
cranberry, artichoke, ember berry), with the helpers seedling3 (the three leaf stage 1),
berry and trumpet. FROZEN too since their shape pass (C4b, 2026-12-05): the seven fall
crops.

Package C5 adds the flowers, structure pass (tulip, cornflower, poppy, zinnia, sunflower,
dahlia), with the helpers head (a flower head with a scalloped petal edge) and cup (the
tulip's three petals). FROZEN too since their shape pass (C5b, 2026-12-05): the six
flowers.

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
          "melon", "tomato", "radish", "hot-pepper", "corn", "red-cabbage", "wheat", "hops",
          "pumpkin", "eggplant", "sweet-potato", "beet", "cranberry", "artichoke", "ember-berry",
          "tulip", "cornflower", "poppy", "zinnia", "sunflower", "dahlia"}
STAGES = {"parsnip": 3, "potato": 4, "cauliflower": 5, "green-bean": 5, "kale": 4, "garlic": 3,
          "melon": 5, "tomato": 5, "radish": 4, "hot-pepper": 4, "corn": 5, "red-cabbage": 5,
          "wheat": 3, "hops": 5, "pumpkin": 5, "eggplant": 4, "sweet-potato": 5, "beet": 4,
          "cranberry": 4, "artichoke": 4, "ember-berry": 5, "tulip": 4, "cornflower": 4,
          "poppy": 4, "zinnia": 4, "sunflower": 4, "dahlia": 5}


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


# ---- C4, the fall crops (structure pass) -----------------------------------------------------


def seedling3(p, ramp="crop", w=1.5, spread=3.2, h=4.0, lo=1, hi=4, stem="crop", sstep=2):
    """Stage 1 since C3b: two side leaves and a small top leaf on a short stem."""
    p.line([(8, B), (8, B - 3)], stem, sstep)
    p.leaf(7, B - 3, 7.5 - spread, B - h, w, ramp, lo, hi)
    p.leaf(9, B - 3, 8.5 + spread, B - h + 0.5, w, ramp, lo, hi)
    p.leaf(8, B - 3.5, 8, B - h - 2.5, w * 0.7, ramp, lo + 1, hi)


def mask_at(p, pts):
    m = np.zeros((p.h, p.w), bool)
    for x, y in pts:
        if 0 <= x < p.w and 0 <= y < p.h:
            m[y, x] = True
    return m


def berry(p, x, y, ramp="fruit", body=3, hi=4, heart=None, oramp=None):
    """A 2 by 2 berry with its outline, the top left pixel lit (heart: ramp, step)."""
    m = mask_at(p, [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)])
    st = np.full(m.shape, body)
    p.put(m, st, ramp, oramp=oramp)
    p.dot(x, y, *(heart or (ramp, hi)))


def trumpet(p, x, y, dx=1, ramp="gold"):
    """A yellow trumpet flower: narrow at the stalk, open at the mouth (dx the way it faces)."""
    p.leaf(x + 2.2 * dx, y - 1.6, x, y, 1.5, ramp, 3, 4, shape="cone", oramp="crop")
    p.dot(int(x + 2 * dx), int(y - 2), ramp, 4)


def pumpkin(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.8, spread=3.6, h=4.0)
        return p.idx
    n = 5 if stage == "ripe" else stage
    # A sprawling vine: runners out to both sides, big round lobed leaves on stalks that
    # stand above them, gaps between, tendril curls at the ends.
    reach = {2: 3, 3: 5.5, 4: 7, 5: 7.5}[n]
    p.line([(8 - reach, B), (5, B - 1), (11, B - 1), (8 + reach, B)], "crop", 2)
    # (stalk foot x, leaf base x, y, tip x, y): each leaf leans out from its stalk.
    leaves = {
        2: [(7, 6, 25, 3, 22), (9, 10, 24, 13, 21.5)],
        3: [(6, 5, 24, 1.5, 21), (10, 11, 23, 14.5, 20), (8, 8, 21, 8.5, 17)],
        4: [(5, 4, 23, 0.5, 19.5), (11, 12, 22, 15.5, 18.5), (8, 7.5, 19, 7, 14.5),
            (3, 2.5, 27, 0, 24.5), (13, 13.5, 27, 16, 24.5)],
        5: [(5, 4, 22, 0.5, 18.5), (11, 12, 21, 15.5, 17.5), (8, 7.5, 18, 7, 13.5),
            (3, 2.5, 27, 0, 24.5), (13, 13.5, 27, 16, 24.5)],
    }[n]
    w = {2: 2.3, 3: 2.7, 4: 2.9, 5: 3.0}[n]
    for x0, bx, by, tx, ty in leaves:
        p.line([(x0, B - 1), (bx, by)], "crop", 1)
        p.leaf(bx, by, tx, ty, w, "crop", 1, 4 if stage != "ripe" else 3,
               ruffle=0.35, freq=1.4, rib=4)
    if n >= 4:  # tendril curls at the runner ends
        for x, y in ((1, B - 2), (14, B - 2)):
            p.dot(x, y, "crop", 3)
    if stage == 5:
        trumpet(p, 5, 27, 1)
        trumpet(p, 11, 27, -1)
        trumpet(p, 10, 16, 1)
    if stage == "ripe":
        # A big ribbed pumpkin at the foot: three lobes, each outlined, so the ribs show.
        for cx, rx in ((5.0, 3.0), (11.0, 3.0)):
            p.blob(cx, B - 2.6, rx, 3.0, "amber", 2, 3)
        p.blob(8, B - 2.8, 3.0, 3.4, "amber", 2, 4)
        p.line([(8, B - 6), (8, B - 7), (9, B - 8)], "crop", 1)
        p.dot(7, B - 5, "amber", 4)
    return p.idx


def eggplant(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.6, spread=3.2, h=4.2, stem="root", sstep=3)
        return p.idx
    n = 4 if stage == "ripe" else stage
    top = {2: 21, 3: 16, 4: 12}[n]
    # An upright bush: a purple stem, broad soft leaves off short purple stalks.
    p.line([(8, B), (8, top + 2)], "root", 2)
    branches = {
        2: [(25, -1, 5), (24, 1, 5), (22, 0, 3)],
        3: [(26, -1, 6), (24, 1, 6), (20, -1, 5), (19, 1, 5), (18, 0, 3)],
        4: [(26, -1, 6.5), (25, 1, 6.5), (21, -1, 6.5), (19, 1, 6), (16, -1, 5), (15, 1, 4.5),
            (14, 0, 3)],
    }[n]
    for y, side, ln in branches:
        tx, ty = 8 + side * ln, y - (2.0 if side else ln)
        p.line([(8, y + 1), (8 + side * 1.5, y)], "root", 3)
        p.leaf(8 + side * 1.5, y, tx, ty, 1.6 if side else 1.4, "crop", 1, 4, rib=4)
    if n == 4 and stage != "ripe":  # violet flowers late
        for fx, fy in ((4, 20), (12, 16), (10, 24)):
            p.flower(fx, fy, "root", 5)
    if stage == "ripe":
        for x, y0, y1 in ((3.5, 20, 26), (12.5, 17, 23), (9.5, 23, 28.5)):
            p.leaf(x, y1, x, y0 + 0.5, 1.9, "root", 1, 2, shape="cone")
            p.dot(int(x) - 1, int(y0) + 2, "root", 4)  # the gloss
            p.leaf(x, y0 - 0.5, x - 1.5, y0 + 1, 0.8, "crop", 2, 4)  # the calyx
            p.leaf(x, y0 - 0.5, x + 1.5, y0 + 1, 0.8, "crop", 2, 4)
    return p.idx


def sweet_potato(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.5, spread=3.0, h=3.6, stem="root", sstep=3)
        return p.idx
    n = 5 if stage == "ripe" else stage
    # A low trailing vine: purple runners hugging the ground, small heart shaped leaves on
    # short stalks pointing up and out, never above row 19, gaps between.
    reach = {2: 3.5, 3: 5, 4: 6, 5: 6.5}[n]
    p.line([(8 - reach, B - 1), (6, B), (10, B), (8 + reach, B - 1)], "root", 2)
    leaves = {
        2: [(6, 4.5, 25), (10, 11.5, 24.5), (8, 8, 23.5)],
        3: [(5, 3, 25.5), (11, 13, 25), (7, 6, 22.5), (9, 10.5, 22), (3, 1, 27.5)],
        4: [(4, 2.5, 24.5), (12, 13.5, 24), (7, 6, 20.5), (9, 10.5, 21.5), (2, 1, 27.5),
            (14, 15, 27.5)],
        5: [(4, 2.5, 23.5), (12, 13.5, 23), (7, 5.5, 19.5), (9, 11, 20.5), (2, 1, 27),
            (14, 15, 27), (8, 8.5, 24.5)],
    }[n]
    for x0, tx, ty in leaves:
        p.line([(x0, B - 1), (tx, ty + 2)], "root", 3)
        p.leaf(tx, ty + 2, tx + (tx - 8) * 0.12, ty - 1.6, 1.8, "crop", 2, 5, rib=None)
        p.dot(int(tx), int(ty + 1), "crop", 2)  # the heart's notch
    if stage == "ripe":
        for x0, x1, y in ((1.5, 7, B - 0.4), (9, 14.5, B - 0.2), (5, 11, B + 0.6)):
            p.leaf(x0, y, x1, y - 0.6, 1.5, "fruit", 2, 4, oramp="amber")
            p.dot(int((x0 + x1) / 2) - 1, int(y) - 1, "amber", 4)
    return p.idx


def beet(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.5, spread=3.0, h=4.0, stem="cloth", sstep=3)
        return p.idx
    n = 4 if stage == "ripe" else stage
    # A rosette of glossy smooth leaves on red stalks, red veins.
    tips = {
        2: [(4.5, 23), (8, 21), (11.5, 23)],
        3: [(2.5, 22.5), (5, 18), (10.5, 17.5), (13.5, 22)],
        4: [(1.5, 21.5), (4, 16), (8, 14), (12, 15.5), (14.5, 21)],
    }[n]
    for tx, ty in tips:
        sx, sy = 8 + (tx - 8) * 0.35, B - 1 + (ty - B + 1) * 0.35
        p.line([(8, B - 1), (sx, sy)], "cloth", 3)
        p.leaf(sx, sy, tx, ty, 1.7 + 0.2 * n, "crop", 1, 5, ruffle=0.12, freq=1.2)
        p.line([(sx, sy), (sx + (tx - sx) * 0.75, sy + (ty - sy) * 0.75)], "cloth", 3)
    if stage == 4:
        p.blob(8, B + 0.2, 2.2, 1.0, "cloth", 2, 3)
    if stage == "ripe":
        p.blob(8, B - 1.4, 3.4, 2.7, "cloth", 1, 3)
        p.dot(6, B - 3, "cloth", 4)
        p.dot(7, B - 3, "cloth", 4)
        for tx, ty in ((5, 21.5), (11, 21.5)):
            p.line([(8, B - 3), (tx + 1, ty + 2)], "cloth", 3)
    return p.idx


def cranberry(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.1, spread=2.6, h=3.4, lo=1, hi=4, stem="cream", sstep=1)
        return p.idx
    n = 4 if stage == "ripe" else stage
    # A low dense shrub of tiny leaves on wiry woody twigs, a domed top with gaps.
    twigs = {
        2: [(4.5, 24), (8, 22.5), (11.5, 24)],
        3: [(2.5, 24.5), (5, 21.5), (8, 20), (11, 21), (13.5, 24)],
        4: [(1.5, 24.5), (3.5, 21), (6, 19), (9, 18.5), (12, 20), (14.5, 23.5), (8, 23)],
    }[n]
    for tx, ty in twigs:
        p.line([(8, B), (tx, ty)], "cream", 1)
    for tx, ty in twigs:
        for f in (0.45, 0.75, 1.0):
            x, y = 8 + (tx - 8) * f, B + (ty - B) * f
            d = -1 if tx < 8 else 1
            p.leaf(x, y, x + d * 1.6, y - 1.0, 0.7, "crop", 1, 3)
            p.leaf(x, y, x - d * 0.6, y - 1.7, 0.7, "crop", 1, 3)
    if stage == "ripe":
        for x, y in ((2, 22), (5, 19), (9, 17), (12, 19), (13, 23), (4, 25), (7, 22), (10, 24)):
            berry(p, x, y, "fruit", 3, 4)
    return p.idx


def artichoke(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, "sage", w=1.4, spread=3.0, h=4.2, lo=1, hi=4)
        return p.idx
    n = 4 if stage == "ripe" else stage
    # Deeply cut silvery leaves arching from the base, a stout stem rising on the late stages.
    tips = {
        2: [(3.5, 23), (8, 20.5), (12.5, 22.5)],
        3: [(1.5, 22.5), (4, 17.5), (11.5, 17), (14.5, 22)],
        4: [(0.5, 21), (2.5, 15.5), (13.5, 15), (15.5, 20.5), (5.5, 18.5), (10.5, 18.5)],
    }[n]
    if n == 4:
        p.line([(8, B), (8, 11)], "sage", 2)
        p.line([(7, B), (7, 13)], "sage", 3)
    for tx, ty in tips:
        p.leaf(8, B - 1, tx, ty, 1.3 + 0.25 * n, "sage", 1, 4, ruffle=0.55, freq=1.7, rib=4)
    if n == 4:
        bud(p, 7.5, 10.5, 1 if stage != "ripe" else 2)
    return p.idx


def scaly(p, cx, y0, y1, w, rows):
    """A scaly bud: an egg pointed at the top, rows of pointed bracts, purple tips."""
    p.leaf(cx, y0, cx, y1, w, "crop", 2, 4)
    for k, y in enumerate(rows):
        half = w * 0.8 if k else w * 0.5
        xs = [cx] if half < 1.5 else [cx - half / 2 - 0.5, cx + half / 2 + 0.5]
        if half >= 3.2:
            xs = [cx - 2.5, cx, cx + 2.5]
        for x in xs:
            x, y_ = int(x), int(y)
            for ex, ey in ((-1, 1), (1, 1)):
                p.dot(x + ex, y_ + ey, "crop", 1)
            p.dot(x, y_, "root", 3)


def bud(p, cx, base, size):
    """The artichoke bud on its stem: small and green on stage 4, the full bud when ripe."""
    if size == 1:
        scaly(p, cx, base, base - 4, 1.8, [base - 2])
    else:
        scaly(p, cx, base + 0.5, base - 7.5, 3.4, [base - 5, base - 2.5])


def ember_berry(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.3, spread=2.8, h=4.4, lo=1, hi=3, stem="root", sstep=1)
        return p.idx
    n = 5 if stage == "ripe" else stage
    # A slender shrub: thin dark stems, narrow dark leaves held up and out.
    top = {2: 22, 3: 18, 4: 13, 5: 9}[n]
    stems = [(8, top)]
    if n >= 3:
        stems += [(4, top + 4), (12, top + 3)]
    if n >= 4:
        stems += [(2, top + 9), (14, top + 8)]
    for tx, ty in stems:
        p.line([(8, B), ((8 + tx) / 2, (B + ty) / 2 + 1), (tx, ty)], "root", 1)
    for k, (tx, ty) in enumerate(stems):
        for f in (0.35, 0.6, 0.85):
            x, y = 8 + (tx - 8) * f, B + (ty - B) * f
            if (y > B - 3):
                continue
            d = 1 if (k + int(f * 10)) % 2 else -1
            p.leaf(x, y, x + d * 2.6, y - 1.6, 0.9, "crop", 1, 3)
        p.leaf(tx, ty + 1, tx + (tx - 8) * 0.15, ty - 2, 0.8, "crop", 1, 3)
    if stage == "ripe":
        for x, y in ((3, 15), (11, 12), (7, 17), (13, 18), (5, 22), (9, 21), (1, 21)):
            berry(p, x, y, "amber", 3, 4, heart=("gold", 4), oramp="fruit")
        for x, y in ((6, 13), (14, 14), (2, 18)):
            p.dot(x, y, "gold", 4)  # the ember sparks
    return p.idx


FALL = {"pumpkin": pumpkin, "eggplant": eggplant, "sweet-potato": sweet_potato, "beet": beet,
        "cranberry": cranberry, "artichoke": artichoke, "ember-berry": ember_berry}


def fall_icon(crop):
    p = Pic(16, 16)
    if crop == "pumpkin":
        for cx in (4.5, 11.5):
            p.blob(cx, 9.5, 3.6, 4.6, "amber", 2, 3)
        p.blob(8, 9.3, 3.4, 5.2, "amber", 2, 4)
        p.leaf(8, 4.5, 9.5, 1, 1.0, "crop", 1, 2, shape="blade")
        p.leaf(9, 3, 13.5, 2.5, 1.4, "crop", 2, 4)
        p.dot(6, 7, "amber", 4)
    elif crop == "eggplant":
        p.blob(6.5, 7, 2.4, 2.6, "root", 1, 3)
        p.blob(9, 11, 4.2, 3.8, "root", 1, 3)
        m = np.zeros((16, 16), bool)
        m[6:9, 5:8] = True
        p.idx[m & (p.idx == I("root", 0))] = I("root", 2)  # one body, no seam
        p.dot(6, 9, "root", 4)
        p.dot(7, 10, "root", 4)
        p.leaf(6, 4.5, 3, 7, 1.2, "crop", 2, 4)
        p.leaf(6, 4.5, 9, 6.5, 1.2, "crop", 2, 4)
        p.line([(6, 4), (5, 1)], "crop", 2)
    elif crop == "sweet-potato":
        p.leaf(1.5, 12, 14.5, 5, 3.4, "fruit", 2, 4, oramp="amber")
        for x, y in ((5, 9), (7, 8), (9, 7)):
            p.dot(x, y, "amber", 4)
        for x, y in ((6, 12), (10, 10)):
            p.dot(x, y, "fruit", 2)
        p.line([(14, 5), (15, 4)], "amber", 1)
    elif crop == "beet":
        p.blob(8, 10, 4.6, 4.2, "cloth", 1, 3)
        p.line([(8, 14), (8, 15)], "cloth", 1)
        p.dot(6, 8, "cloth", 4)
        p.dot(6, 9, "cloth", 4)
        for tx, ty in ((3.5, 1), (8, 0.5), (12.5, 1.5)):
            p.leaf(8, 5.5, tx, ty, 1.3, "crop", 2, 5)
        p.line([(8, 6), (8, 3)], "cloth", 3)
    elif crop == "cranberry":
        p.leaf(9, 2, 14, 3, 1.3, "crop", 2, 4)
        p.line([(9, 2), (6, 5)], "cream", 1)
        for x, y, r in ((5, 7.5, 2.6), (10.5, 8, 2.6), (7.5, 11.5, 2.7), (3.5, 12, 2.3),
                        (12, 12.5, 2.3)):
            p.blob(x, y, r, r * 0.95, "fruit", 2, 3)
            p.dot(int(x - 1), int(y - 1), "fruit", 4)
    elif crop == "artichoke":
        p.line([(8, 15), (8, 13)], "sage", 2)
        scaly(p, 8, 13.5, 0.5, 5.4, [3, 6, 9])
        p.leaf(8, 13, 3, 12.5, 1.2, "sage", 2, 4)
        p.leaf(8, 13, 13, 12.5, 1.2, "sage", 2, 4)
    elif crop == "ember-berry":
        p.leaf(7, 4, 2, 1.5, 1.4, "crop", 1, 3)
        p.leaf(8, 4, 13.5, 2, 1.4, "crop", 1, 3)
        p.line([(8, 4), (5, 8), (4, 11)], "root", 1)
        p.line([(8, 4), (10, 8), (11, 11)], "root", 1)
        for x, y, r in ((4.5, 9, 2.4), (10.5, 9.5, 2.4), (7.5, 12.5, 2.5), (8, 7, 2.0)):
            p.blob(x, y, r, r, "amber", 2, 4, oramp="fruit")
            p.dot(int(x - 0.5), int(y - 0.5), "gold", 4)
        for x, y in ((1, 6), (14, 6), (13, 14)):
            p.dot(x, y, "gold", 4)
    return p.idx


def fall_mini(crop):
    p = Pic(7, 7)
    if crop == "pumpkin":
        p.blob(3.5, 4, 3.2, 2.5, "amber", 2, 4)
        p.line([(3, 4), (3, 6)], "amber", 1)
        p.dot(3, 0, "crop", 1)
    elif crop == "eggplant":
        p.leaf(4.2, 6.6, 2.5, 1.5, 2.0, "root", 1, 3, shape="cone")
        p.dot(2, 0, "crop", 3)
    elif crop == "sweet-potato":
        p.leaf(0.5, 5, 6.5, 2, 1.8, "fruit", 2, 4, oramp="amber")
    elif crop == "beet":
        p.blob(3.5, 4.2, 2.6, 2.2, "cloth", 1, 3)
        p.dot(3, 0, "crop", 4)
    elif crop == "cranberry":
        for x, y in ((1, 1), (4, 1), (2, 4)):
            berry(p, x, y, "fruit", 3, 4)
    elif crop == "artichoke":
        p.leaf(3.5, 6.8, 3.5, 0.2, 2.6, "crop", 2, 4)
        p.dot(3, 2, "root", 3)
        p.dot(2, 4, "root", 3)
        p.dot(4, 4, "root", 3)
    elif crop == "ember-berry":
        for x, y in ((1, 1), (4, 2), (2, 4)):
            berry(p, x, y, "amber", 3, 4, heart=("gold", 4), oramp="fruit")
    return p.idx


# ---- C5, the flowers (structure pass) ---------------------------------------------------------


def head(p, cx, cy, rx, ry, ramp, lo, hi, n=0, scal=0.0, phase=0.0, **kw):
    """A flower head: an ellipse whose edge is scalloped into n petals (scal the notch depth),
    lit from the top left like blob."""
    u, v = (p.xs - cx) / rx, (p.ys - cy) / ry
    r = np.hypot(u, v)
    th = np.arctan2(v, u)
    edge = 1.0 - scal * (0.5 - 0.5 * np.cos(n * th + phase)) if n else 1.0
    mask = r <= edge
    t = (u + 1.3 * v) / 2.3
    steps = np.rint(hi - (np.clip(t, -1, 1) + 1) / 2 * (hi - lo))
    p.put(mask, steps, ramp, **kw)
    return mask


def cup(p, x, y, h, w, ramp, lo=2, hi=4, **kw):
    """A tulip cup from its base (x, y), h tall: two side petals and a front one, each outlined."""
    p.leaf(x, y, x - w * 0.9, y - h * 0.9, w * 0.75, ramp, lo, hi - 1, **kw)
    p.leaf(x, y, x + w * 0.9, y - h * 0.9, w * 0.75, ramp, lo, hi, **kw)
    p.leaf(x, y + 0.3, x, y - h, w, ramp, lo, hi, **kw)


def tulip(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, "sage", w=1.5, spread=3.0, h=4.2, lo=2, hi=4)
        return p.idx
    n = 4 if stage == "ripe" else stage
    # Broad glaucous strap leaves from the foot, a single straight stem.
    leaves = {
        2: [(7, 4.5, 22, 1.6), (9, 11, 23, 1.5)],
        3: [(7, 3.5, 19.5, 1.9), (9, 12.5, 20.5, 1.8), (8, 6.5, 22.5, 1.3)],
        4: [(7, 3, 18, 2.0), (9, 13, 19, 1.9), (8, 5.5, 22, 1.4)],
    }[n]
    top = {2: None, 3: 19, 4: 14}[n]
    if top:
        p.line([(8, B - 2), (8, top)], "crop", 3)
    for x0, tx, ty, w in leaves:
        p.leaf(x0, B, tx, ty, w, "sage", 2, 4, rib=4 if w > 1.7 else None)
    if n == 3:
        p.leaf(8, top + 1, 8, top - 2, 1.0, "crop", 2, 4)
    if stage == 4:  # the closed bud, a blush at its tip
        p.leaf(8, top + 1, 8, top - 4.5, 1.5, "crop", 2, 4)
        p.dot(8, top - 4, "linen", 3)
        p.dot(7, top - 3, "linen", 2)
    if stage == "ripe":
        cup(p, 8, top, 6.5, 2.7, "linen", 1, 3)
    return p.idx


def cornflower(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.2, spread=3.0, h=4.6)
        return p.idx
    n = 4 if stage == "ripe" else stage
    # Slender branching stems with narrow grey green blades, a small fringed head on each.
    stems = {
        2: [],
        3: [((8, B), (8, 19)), ((8, 25), (5, 20)), ((8, 24), (11.5, 21))],
        4: [((8, B), (8, 10)), ((8, 22), (3.5, 14)), ((8, 20), (12.5, 12.5)),
            ((8, 25), (13, 19)), ((8, 26), (3, 21))],
    }[n]
    blades = {
        2: [(4.5, 22.5), (11.5, 23), (8, 20.5)],
        3: [(4, 25), (12, 24.5), (2.5, 27), (13.5, 27)],
        4: [(3, 26), (13, 25.5), (1.5, 28), (14.5, 28)],
    }[n]
    for tx, ty in blades:
        p.leaf(8, B, tx, ty, 0.8, "sage", 2, 4, shape="blade")
    for a, b in stems:
        p.line([a, b], "crop", 2)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        d = 1 if b[0] >= a[0] else -1
        p.leaf(mx, my, mx + d * 2.2, my - 2.4, 0.5, "sage", 3, 4, shape="blade")
    for a, (x, y) in stems:
        if stage == "ripe":
            head(p, x + 0.5, y - 1, 2.1, 1.6, "azure", 3, 4, n=6, scal=0.4)
            p.dot(int(x), int(y), "crop", 2)
            p.dot(int(x), int(y - 1), "azure", 1)
        else:
            p.blob(x + 0.5, y - 0.3, 1.1, 1.3, "sage", 2, 4, oramp="crop")
            if n == 4:
                p.dot(int(x), int(y - 1), "azure", 3)
    return p.idx


def poppy(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.4, spread=3.2, h=4.0)
        return p.idx
    n = 4 if stage == "ripe" else stage
    # A low rosette of lobed leaves; tall wiry stems above it, nodding buds, open cups.
    ros = {
        2: [(3.5, 25), (12.5, 25), (8, 23)],
        3: [(2, 25), (14, 25), (5, 22), (11, 22)],
        4: [(1.5, 25.5), (14.5, 25.5), (4.5, 22), (11.5, 22)],
    }[n]
    for tx, ty in ros:
        p.leaf(8, B, tx, ty, 1.5, "crop", 1, 4, ruffle=0.45, freq=2.6, rib=4)
    stems = {2: [], 3: [(8, 18)], 4: [(6, 9), (11, 13), (9, 17)]}[n]
    for k, (x, y) in enumerate(stems):
        p.line([(8, B - 2), ((8 + x) / 2, (B + y) / 2), (x, y)], "crop", 3)
        nod = stage != "ripe" or k == 2
        if nod:  # the nodding bud, hung from a hook
            d = -1 if x <= 8 else 1
            p.line([(x, y), (x + d, y - 1)], "crop", 3)
            p.blob(x + d * 1.5, y + 0.6, 1.0, 1.5, "sage", 2, 4, oramp="crop")
            if n == 4 and stage != "ripe" and k == 0:
                p.dot(x + d * 1 + (1 if d > 0 else 0), y + 1, "fruit", 3)
        else:
            head(p, x + 0.5, y - 1.2, 2.9, 2.1, "fruit", 2, 4, n=4, scal=0.25, phase=0.6)
            p.dot(x, y - 2, "root", 0)
            p.dot(x + 1, y - 2, "root", 0)
            p.dot(x, y - 3, "fruit", 4)
    return p.idx


def zinnia(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.6, spread=3.3, h=4.0)
        return p.idx
    n = 4 if stage == "ripe" else stage
    # An upright bush: three stems, pairs of pointed leaves held out, a flat bloom on each.
    stems = {2: [(8, 22)], 3: [(8, 15), (4.5, 19), (11.5, 18)],
             4: [(8, 8), (3.5, 13), (12.5, 12)]}[n]
    for x, y in stems:
        p.line([(8, B), (x, y)], "crop", 2)
    pairs = {2: [(26, 3.5), (23.5, 3)], 3: [(26, 4.5), (22, 4), (18.5, 3)],
             4: [(26, 5), (21.5, 4.5), (17, 4), (13.5, 3)]}[n]
    for y, ln in pairs:
        for d in (-1, 1):
            p.leaf(8, y, 8 + d * ln, y - 1.6, 1.1, "crop", 2, 4)
    for x, y in stems:
        if stage == "ripe":
            head(p, x + 0.5, y - 0.6, 2.8, 1.9, "amber", 2, 4, n=9, scal=0.3)
            p.dot(int(x), int(y - 1), "gold", 4)
            p.dot(int(x), int(y), "amber", 1)
        elif n >= 3:
            p.blob(x + 0.5, y - 0.5, 1.2, 1.1, "crop", 2, 4)
            if n == 4:
                p.dot(int(x), int(y - 1), "amber", 3)
    return p.idx


def sunflower(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.9, spread=3.6, h=4.2)
        return p.idx
    n = 4 if stage == "ripe" else stage
    # A tall thick stalk with big heart leaves on alternating sides; a big head at the top.
    top = {2: 21, 3: 13, 4: 5}[n]
    m = np.zeros((p.h, p.w), bool)
    m[top:B + 1, 7:9] = True
    st = np.full(m.shape, 2)
    st[:, 7] = 3
    p.put(m, st, "crop")
    leaves = {
        2: [(7, 24, 2.5, 21.5, 2.3), (9, 23, 13.5, 20.5, 2.3)],
        3: [(7, 25, 1.5, 22.5, 2.5), (9, 21, 14.5, 18, 2.4), (7, 17, 2.5, 14.5, 2.0)],
        4: [(7, 25, 1, 22.5, 2.6), (9, 20.5, 15, 17.5, 2.6), (7, 16, 1.5, 13, 2.4),
            (9, 12, 14, 9.5, 2.0)],
    }[n]
    for x0, y0, tx, ty, w in leaves:
        p.leaf(x0, y0, tx, ty, w, "crop", 1, 4, rib=4)
    if stage == 3:
        p.blob(8, top - 0.5, 1.4, 1.2, "crop", 2, 4)
    if stage == 4:  # the closed head, green bracts with a rim of yellow
        head(p, 8, top - 1, 3.0, 2.4, "crop", 1, 4, n=8, scal=0.35)
        p.line([(6, top - 3), (10, top - 3)], "gold", 3)
    if stage == "ripe":
        head(p, 8, top - 0.5, 6.4, 5.0, "gold", 2, 4, n=13, scal=0.3)
        p.blob(8, top - 0.5, 2.8, 2.3, "cream", 1, 1, oramp="amber")
        for x, y in ((7, top - 2), (9, top - 1), (7, top)):
            p.dot(x, y, "cream", 2)
    return p.idx


def dahlia(stage):
    p = Pic()
    if stage == 1:
        seedling3(p, w=1.7, spread=3.4, h=4.0, lo=1, hi=3)
        return p.idx
    n = 5 if stage == "ripe" else stage
    # A bushy plant on bronze stems; broad dark toothed leaves with gaps; big pompom blooms.
    stems = {2: [], 3: [(8, 19)], 4: [(8, 14), (4, 18), (12, 17)],
             5: [(6, 9), (11, 12), (3, 17), (13.5, 18)]}[n]
    for x, y in stems:
        p.line([(8, B), ((8 + x) / 2, (B + y) / 2 + 1), (x, y)], "root", 2)
    leaves = {
        2: [(4, 22), (12.5, 22.5), (8.5, 19.5)],
        3: [(2.5, 25), (13.5, 24.5), (5, 21), (11, 20.5)],
        4: [(1.5, 25.5), (14.5, 25), (3.5, 21), (12.5, 20), (6, 17.5), (10.5, 16)],
        5: [(1.5, 26), (14.5, 25.5), (2.5, 21.5), (13.5, 21), (5.5, 17), (10.5, 16.5),
            (8, 14)],
    }[n]
    for tx, ty in leaves:
        bx = 8 + (tx - 8) * 0.3
        by = B - 1 + (ty - B) * 0.3
        p.leaf(bx, by, tx, ty, 1.7, "crop", 1, 3, ruffle=0.3, freq=2.2, rib=3)
    for k, (x, y) in enumerate(stems):
        if stage == "ripe" and k < 2:
            r = 3.2 if k == 0 else 2.8
            head(p, x + 0.5, y - 1.5, r, r * 0.85, "root", 3, 4, n=10, scal=0.25)
            head(p, x + 0.3, y - 1.8, r * 0.55, r * 0.5, "root", 4, 5, oramp="root")
            p.dot(int(x), int(y - 2), "root", 5)
        elif n >= 4:
            p.blob(x + 0.5, y - 0.6, 1.3, 1.2, "crop", 2, 3)
            if n == 5 or stage == "ripe":
                p.dot(int(x), int(y - 1), "root", 4)
    return p.idx


FLOWERS = {"tulip": tulip, "cornflower": cornflower, "poppy": poppy, "zinnia": zinnia,
           "sunflower": sunflower, "dahlia": dahlia}


def flower_icon(crop):
    p = Pic(16, 16)
    if crop == "tulip":
        p.line([(8, 15), (8, 9)], "crop", 3)
        p.leaf(8, 15, 13, 8.5, 1.6, "sage", 2, 4, rib=4)
        cup(p, 8, 10, 8.5, 3.1, "linen", 1, 3)
    elif crop == "cornflower":
        p.line([(7, 15), (5, 6)], "crop", 2)
        p.line([(7, 15), (11, 9)], "crop", 2)
        p.leaf(7, 13, 2.5, 10, 0.6, "sage", 3, 4, shape="blade")
        head(p, 11.5, 7.5, 3.0, 2.6, "azure", 3, 4, n=8, scal=0.4)
        p.dot(11, 7, "azure", 1)
        head(p, 5, 4.5, 3.3, 3.0, "azure", 3, 4, n=8, scal=0.4)
        p.dot(5, 4, "azure", 1)
        p.dot(4, 5, "azure", 1)
    elif crop == "poppy":
        p.line([(9, 15), (8, 12)], "crop", 3)
        head(p, 8, 7.5, 7.0, 6.2, "fruit", 2, 4, n=4, scal=0.18, phase=0.8)
        p.blob(8, 7.5, 2.2, 2.0, "root", 0, 1, oramp="root")
        p.dot(7, 7, "sage", 3)
        p.dot(8, 7, "sage", 2)
    elif crop == "zinnia":
        head(p, 8, 8, 7.0, 6.6, "amber", 2, 4, n=12, scal=0.25)
        head(p, 8, 8, 4.2, 3.8, "amber", 2, 4, n=8, scal=0.3, phase=0.4)
        p.blob(8, 8, 1.8, 1.6, "amber", 1, 1)
        for x, y in ((7, 7), (9, 7), (8, 9)):
            p.dot(x, y, "gold", 4)
    elif crop == "sunflower":
        head(p, 8, 8, 7.6, 7.3, "gold", 2, 4, n=15, scal=0.3)
        p.blob(8, 8, 3.8, 3.6, "cream", 1, 1, oramp="amber")
        for x, y in ((6, 6), (8, 7), (10, 8), (7, 9), (9, 10), (6, 8), (9, 6)):
            p.dot(x, y, "cream", 2)
    elif crop == "dahlia":
        p.leaf(8, 14, 14, 13, 1.6, "crop", 1, 3, ruffle=0.3, freq=2.2)
        p.leaf(8, 14, 2, 13, 1.6, "crop", 1, 3, ruffle=0.3, freq=2.2)
        head(p, 8, 7, 6.8, 6.2, "root", 3, 4, n=11, scal=0.22)
        head(p, 8, 6.7, 4.3, 3.9, "root", 4, 5, n=9, scal=0.25, phase=0.3)
        head(p, 7.8, 6.5, 2.2, 2.0, "root", 4, 5, oramp="root")
    return p.idx


def flower_mini(crop):
    p = Pic(7, 7)
    if crop == "tulip":
        cup(p, 3.5, 6.2, 5.0, 1.7, "linen", 1, 3)
    elif crop == "cornflower":
        head(p, 3.5, 3.5, 3.2, 3.0, "azure", 3, 4, n=7, scal=0.4)
        p.dot(3, 3, "azure", 1)
    elif crop == "poppy":
        head(p, 3.5, 3.5, 3.3, 3.1, "fruit", 2, 4, n=4, scal=0.2, phase=0.8)
        p.dot(3, 3, "root", 0)
    elif crop == "zinnia":
        head(p, 3.5, 3.5, 3.3, 3.1, "amber", 2, 4, n=8, scal=0.25)
        p.dot(3, 3, "gold", 4)
    elif crop == "sunflower":
        head(p, 3.5, 3.5, 3.4, 3.3, "gold", 3, 4, n=9, scal=0.3)
        p.blob(3.5, 3.5, 1.5, 1.4, "cream", 1, 1, outline=False)
    elif crop == "dahlia":
        head(p, 3.5, 3.5, 3.3, 3.1, "root", 3, 4, n=8, scal=0.25)
        p.dot(3, 3, "root", 5)
    return p.idx


DRAW = {"parsnip": parsnip, "potato": potato, "cauliflower": cauliflower,
        "green-bean": green_bean, "kale": kale, "garlic": garlic,
        "melon": melon, "tomato": tomato, "radish": radish, "hot-pepper": hot_pepper,
        "corn": corn, "red-cabbage": red_cabbage, "wheat": wheat, "hops": hops, **FALL, **FLOWERS}

# ---- icons and minis -------------------------------------------------------------------------


def icon(crop, size=16):
    if crop in FALL:
        return fall_icon(crop)
    if crop in FLOWERS:
        return flower_icon(crop)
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
    if crop in FALL:
        return fall_mini(crop)
    if crop in FLOWERS:
        return flower_mini(crop)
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

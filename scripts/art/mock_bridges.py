#!/usr/bin/env python3
"""Bridge variant mock-ups for key frame 2 (note 125, BR2). Mock-ups for a choice, not art
that ships: no shape pass, no sheet export, no game change.

Writes RGBA pictures (home palette, spring) to art-source/build/mock/bridge/:
  bridge-a.png  the timber bridge (today's, BR1b), padded to the shared canvas
  bridge-b.png  a single shallow stone arch, low parapets, buttress ends; bridge-b-winter.png
  bridge-c.png  three small arches, rough field stone, cutwaters, moss at the waterline
  bridge-b2/b3/b4.png  BR3 stone arch variants (see humpback() below); b2-winter
  bridge-d.png  stone abutments on each bank, the timber deck and rails between them
All four are 128 by 108 with the anchor at the bottom centre, the same crossing as the
timber bridge (112 px of river plus half a tile of bank each side, 80 px of road): the far
parapet's top on row 2, the road rows 11 to 63, so the deck sits where bridge-road.png sits;
the south face and its water shade hang below. The key frame places them 16 px lower than
bridge-road.png's foot (see keyframe-village.mjs, KF_BRIDGE).

    python3 scripts/art/mock_bridges.py
"""
import math
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402
from PIL import Image  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "mock", "bridge")
W, H = 128, 108
I = px.INDEX_OF
WATERLINE = 96  # the last row of wall face; water below


class Pic:
    def __init__(self, seed, oy=0):
        # oy: extra rows above row 0, for the humpback bridges whose crest stands higher on
        # screen; y arguments stay in the shared B coordinates and may be negative
        self.oy = oy
        self.a = np.zeros((H + oy, W), np.uint8)
        self.rng = np.random.default_rng(seed)

    def put(self, x, y, ramp, step, over=True):
        y += self.oy
        if 0 <= x < W and 0 <= y < H + self.oy and (over or self.a[y, x] == 0):
            self.a[y, x] = I[(ramp, step)]

    def get(self, x, y):
        y += self.oy
        if not (0 <= x < W and 0 <= y < H + self.oy):
            return None, 0
        return px.RAMP_OF[self.a[y, x]], px.STEP_OF[self.a[y, x]]

    # ---- masonry ---------------------------------------------------------------------
    def masonry(self, x0, x1, y0, y1, course=6, rough=False, mask=None):
        """Courses of blocks: joint on the left and under each block, lit top row."""
        r = self.rng
        y = y0
        while y <= y1:
            ch = int(r.integers(4, 7)) if rough else course
            x = x0 - int(r.integers(0, 9))
            while x <= x1:
                bw = int(r.integers(6, 12)) if rough else int(r.integers(10, 15))
                base = int(r.choice([2, 3, 2, 3, 4, 2] if rough else [2, 3, 3, 2, 3]))
                for yy in range(y, min(y + ch, y1 + 1)):
                    for xx in range(max(x, x0), min(x + bw, x1 + 1)):
                        if mask is not None and not mask(xx, yy):
                            continue
                        s = base
                        if xx == x or yy == y + ch - 1:
                            s = 1
                        elif yy == y:
                            s = min(base + 1, 4)
                        elif xx == x + 1:
                            s = min(base + 1, 4)
                        elif rough and r.random() < 0.16:
                            s = max(1, min(4, base + int(r.choice([-1, 1]))))
                        self.put(xx, yy, "stone", s)
                x += bw
            y += ch

    def coping(self, x0, x1, y_out, rows=2, joints=13):
        """A coping course: outline, lit top rows, a shaded lip, joints between slabs."""
        for xx in range(x0, x1 + 1):
            self.put(xx, y_out, "stone", 0)
            for k in range(rows):
                self.put(xx, y_out + 1 + k, "stone", 4 if k < rows - 1 else 3)
            self.put(xx, y_out + 1 + rows, "stone", 2)
        j = x0 + 5
        while j <= x1:
            for yy in range(y_out + 1, y_out + 2 + rows):
                self.put(j, yy, "stone", 1)
            j += joints + int(self.rng.integers(-2, 3))

    # ---- shared parts ----------------------------------------------------------------
    def far_parapet(self, x0, x1, rows=2):
        """Top (coping) on rows 2 to 5, the wall's south face 6 to 9, foot shade 10."""
        self.coping(x0, x1, 2, rows=rows)
        self.masonry(x0, x1, 6, 9, course=4)
        for xx in range(x0, x1 + 1):
            self.put(xx, 10, "stone", 1)

    def road(self, x0, x1, y0=11, y1=63):
        """Packed earth, worn lighter along the middle, a few pebbles and flecks."""
        r = self.rng
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                s = 4 if r.random() < 0.55 else 3 if r.random() < 0.85 else 2
                mid = abs(yy - (y0 + y1) / 2) < 12
                if mid and r.random() < 0.3:
                    s = 4
                if yy <= y0 + 1:
                    s = 2  # shade under the far parapet
                self.put(xx, yy, "dirt", s)
        for _ in range(int((x1 - x0) * 0.5)):
            x = int(r.integers(x0, x1 + 1))
            y = int(r.integers(y0 + 3, y1))
            self.put(x, y, "stone", int(r.choice([2, 3])))
            self.put(x + 1, y, "stone", 3)

    def near_parapet(self, x0, x1, rows=2):
        """Coping rows 64 to 68, the wall's front face 70 to the waterline."""
        self.coping(x0, x1, 64, rows=rows)
        for xx in range(x0, x1 + 1):
            self.put(xx, 69, "stone", 1)
        self.masonry(x0, x1, 70, WATERLINE - 1)
        for xx in range(x0, x1 + 1):
            self.put(xx, WATERLINE, "stone", 0)

    def arch(self, cx, half, y_spring, y_crown, ring, y_water=WATERLINE, seg=8.5, tones=(4, 3)):
        """A segmental arch cut into the face: voussoir ring, dark soffit, a light sliver of
        the river seen through, jambs down to the water."""
        R = (half**2 + (y_spring - y_crown) ** 2) / (2 * (y_spring - y_crown))
        cy = y_crown + R
        idx = {}
        for yy in range(int(y_crown - ring) - 1, y_water + 1):
            for xx in range(cx - half - ring - 1, cx + half + ring + 2):
                if not (0 <= xx < W):
                    continue
                dx = xx + 0.5 - cx - 0.5
                d = math.hypot(dx, yy - cy)
                above = yy <= y_spring
                if above:
                    inside = d < R
                    in_ring = R <= d < R + ring
                else:
                    inside = abs(dx) < half
                    in_ring = half <= abs(dx) < half + ring
                if in_ring:
                    if above:
                        arc = math.atan2(dx, cy - yy) * (R + ring / 2)
                        k = int(math.floor(arc / seg + 0.5))
                    else:
                        k = 1000 + (yy // 5) * (1 if dx > 0 else -1)
                    idx[(xx, yy)] = k
                    edge = (d >= R + ring - 1) if above else (abs(dx) >= half + ring - 1)
                    inner = (d < R + 1) if above else (abs(dx) < half + 1)
                    shade = tones[k % len(tones)]
                    if k == 0 and above:
                        shade = tones[0]
                    if edge:
                        shade = 1
                    elif inner:
                        shade = 2
                    self.put(xx, yy, "stone", shade)
                elif inside:
                    depth = (d - (R - 6)) if above else -9
                    if above and d >= R - 1.5:
                        self.put(xx, yy, "stone", 0)
                    elif above and d >= R - 4:
                        self.put(xx, yy, "stone", 0)
                    elif above and d >= R - 7 and (xx + yy) % 2 == 0:
                        self.put(xx, yy, "stone", 1)
                    else:
                        low = yy >= y_water - 5
                        self.put(xx, yy, "water", 1 if low and (xx + yy) % 2 else 0)
        # voussoir joints: a dark pixel where the block index changes to the left or above
        for (xx, yy), k in idx.items():
            if (xx - 1, yy) in idx and idx[(xx - 1, yy)] != k and yy <= y_spring:
                self.put(xx, yy, "stone", 1)
        # the river's light seen through the far end of the arch
        for xx in range(cx - int(half * 0.55), cx + int(half * 0.55) + 1):
            t = 1 - ((xx - cx) / (half * 0.55)) ** 2
            h = int(round(2.4 * math.sqrt(max(t, 0))))
            for k in range(h):
                self.put(xx, y_water - 3 + k - 1, "water", 3 if k == h - 1 else 2)

    def reflect(self, cx, half, y0, depth):
        """A reflection-like shade on the water under an opening: dark core, dithered edge."""
        for xx in range(cx - half, cx + half + 1):
            t = 1 - ((xx - cx) / half) ** 2
            dx = depth * math.sqrt(max(t, 0))
            for yy in range(y0, y0 + int(dx) + 1):
                f = (yy - y0) / max(dx, 1)
                step = 0 if f < 0.4 else 1 if f < 0.7 else 2
                if step == 2 and (xx + yy) % 2:
                    continue
                self.put(xx, yy, "water", step, over=False)

    def wall_shade(self, x0, x1, depth=3):
        """A strip of shade where the wall meets the water."""
        for xx in range(x0, x1 + 1):
            for k in range(depth):
                step = 0 if k < 1 else 1
                if k == depth - 1 and (xx % 2):
                    continue
                self.put(xx, WATERLINE + 1 + k, "water", step, over=False)

    def moss(self, n, y_min, y_max, x_min=0, x_max=W):
        r = self.rng
        for _ in range(n):
            x = int(r.integers(x_min, x_max))
            y = int(r.integers(y_min, y_max))
            for dx, dy in [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (1, -1)][: int(r.integers(2, 6))]:
                if self.get(x + dx, y + dy)[0] == "stone":
                    self.put(x + dx, y + dy, "leaf", int(r.choice([2, 3, 3])))

    def snow(self):
        """Winter sibling: snow on the coping, the road's edges and the ring tops."""
        w = self.a.copy()
        for yy in range(H):
            for xx in range(W):
                ramp, step = px.RAMP_OF[w[yy, xx]], px.STEP_OF[w[yy, xx]]
                if ramp == "stone" and yy in (3, 4, 65, 66) and step >= 3:
                    w[yy, xx] = I[("lawn", 7 if yy in (3, 65) else 5)]
                elif ramp == "stone" and yy in (5, 67) and (xx // 3) % 2 == 0:
                    w[yy, xx] = I[("lawn", 3)]
                elif ramp == "dirt" and (yy in (11, 12, 62, 63) and self.rng.random() < 0.7):
                    w[yy, xx] = I[("lawn", 5 if yy in (11, 62) else 3)]
        return w


def stone_arch(seed=7):
    p = Pic(seed)
    p.far_parapet(0, W - 1)
    p.road(0, W - 1)
    p.near_parapet(0, W - 1)
    p.arch(64, 46, 89, 77, 6)
    # buttress ends: a stepped pier at each bank, its cap sloping back into the wall
    for x0, x1 in ((0, 10), (117, 127)):
        for yy in range(79, WATERLINE + 3):
            for xx in range(x0, x1 + 1):
                p.put(xx, yy, "stone", 0 if xx in (x0, x1) or yy in (79, WATERLINE + 2) else 2)
        p.masonry(x0 + 1, x1 - 1, 81, WATERLINE + 1, course=5)
        for xx in range(x0 + 1, x1):
            p.put(xx, 80, "stone", 4)
        for xx in range(x0 + 1, x1):
            p.put(xx, 81, "stone", 3)
    p.wall_shade(0, W - 1, 4)
    p.reflect(64, 52, WATERLINE + 4, 10)
    p.reflect(5, 8, WATERLINE + 4, 4)
    p.reflect(122, 8, WATERLINE + 4, 4)
    return p


def stone_triple(seed=11):
    p = Pic(seed)
    p.far_parapet(0, W - 1, rows=1)
    p.road(0, W - 1)
    # rough field stone: the near wall's masonry is redone with irregular blocks
    p.coping(0, W - 1, 64, rows=1)
    for xx in range(W):
        p.put(xx, 68, "stone", 1)
    p.masonry(0, W - 1, 69, WATERLINE - 1, rough=True)
    for xx in range(W):
        p.put(xx, WATERLINE, "stone", 0)
    arches = [(23, 15), (64, 15), (105, 15)]
    for cx, half in arches:
        p.arch(cx, half, 89, 83, 4)
    # cutwaters on the two piers: a prow standing out into the river, pointed to the south
    for cx in (43, 84):
        for yy in range(86, 102):
            hw = 5 - max(0, yy - 91) * 5.0 / 10
            for xx in range(int(cx - hw), int(cx + hw) + 1):
                edge = abs(xx - cx) >= int(hw) or yy in (86, 101)
                if edge:
                    s = 0
                elif yy == 87:
                    s = 4
                elif xx < cx:
                    s = 3 if (yy + xx) % 5 else 2
                else:
                    s = 2 if (yy + xx) % 6 else 1
                if xx == cx and not edge:
                    s = 4 if yy < 96 else 3
                p.put(xx, yy, "stone", s)
        for k in range(5):  # foam at the tip
            p.put(cx - 2 + k, 101 + (k % 2), "water", 7 if k % 2 else 6, over=False)
    p.wall_shade(0, W - 1, 3)
    for cx, half in arches:
        p.reflect(cx, half, WATERLINE + 3, 8)
    p.moss(70, 88, 97)
    p.moss(14, 64, 70)
    p.moss(10, 3, 6)
    return p


def timber_stone(seed=5):
    p = Pic(seed)
    a = px.read_indexed(os.path.join(ROOT, "art-source", "objects", "bridge-road.png"))
    p.a[: a.shape[0], : a.shape[1]] = a
    for x0, x1 in ((0, 16), (111, 127)):
        for yy in range(0, H):
            for xx in range(x0, x1 + 1):
                p.a[yy, xx] = 0
        p.far_parapet(x0, x1)
        p.road(x0, x1)
        p.near_parapet(x0, x1)
        edge = x1 if x0 == 0 else x0
        for yy in range(2, WATERLINE + 1):
            p.put(edge, yy, "stone", 1)
        # a stone paved top rather than dirt: slabs
        p.masonry(x0, x1, 12, 62, course=9, mask=lambda x, y: True)
        for k in range(WATERLINE + 1, WATERLINE + 3):
            for xx in range(x0, x1 + 1):
                p.put(xx, k, "stone", 0)
    p.wall_shade(0, 16, 4)
    p.wall_shade(111, 127, 4)
    p.reflect(8, 8, WATERLINE + 4, 4)
    p.reflect(119, 8, WATERLINE + 4, 4)
    return p


# ---- BR3: variants on the stone arch ------------------------------------------------------
# 128 by 124: sixteen rows taller than B, for the crest. y arguments stay in B's coordinates.
OY = 16


def rise(x, hmax, ramp=None):
    """Screen rise of the deck at column x, in pixels. Humpback: a parabola over the crossing.
    With ramp set: level in the middle, rising over the end `ramp` columns."""
    if ramp is None:
        u = (x - 63.5) / 64.0
        return int(round(hmax * (1 - u * u)))
    t = min(1.0, min(x, W - 1 - x) / ramp)
    return int(round(hmax * t * t * (3 - 2 * t)))


class Hump(Pic):
    def __init__(self, seed, hmax, ramp=None):
        super().__init__(seed, oy=OY)
        self.hmax, self.ramp = hmax, ramp
        self.tops = []  # coping pixels, for the winter snow

    def h(self, x):
        return rise(x, self.hmax, self.ramp)

    def column_coping(self, y_of, rows, joints=13):
        r = self.rng
        j = 5
        for x in range(W):
            y = y_of(x)
            joint = x == j
            if joint:
                j += joints + int(r.integers(-3, 4))
            self.put(x, y, "stone", 0)
            for k in range(rows):
                self.put(x, y + 1 + k, "stone", 1 if joint else (4 if k < rows - 1 else 3))
                if k == 0:
                    self.tops.append((x, y + 1))
            self.put(x, y + 1 + rows, "stone", 2)

    def road_rise(self):
        """The deck between the parapets: lighter at the crest, shaded on the ramps."""
        r = self.rng
        for x in range(W):
            h = self.h(x)
            f = h / max(self.hmax, 1)
            for y in range(11 - h, 64 - h):
                s = 4 if r.random() < 0.55 else 3 if r.random() < 0.85 else 2
                if f > 0.8 and r.random() < 0.5:
                    s = 4
                elif f < 0.45 and s > 2 and r.random() < (0.55 if f < 0.2 else 0.3):
                    s -= 1
                if y <= 12 - h:
                    s = 2
                self.put(x, y, "dirt", s)
        for _ in range(60):
            x = int(r.integers(0, W))
            y = int(r.integers(14, 62)) - self.h(x)
            self.put(x, y, "stone", int(r.choice([2, 3])))
            self.put(x + 1, y, "stone", 3)

    def face(self, top_of, y1=WATERLINE - 1):
        """Rough granite for the south face: three tones, irregular blocks."""
        self.masonry(0, W - 1, 70 - self.hmax - 8, y1, rough=True, mask=lambda x, y: y >= top_of(x))
        for x in range(W):
            self.put(x, WATERLINE, "stone", 0)

    def wing(self, side, y_top0=78, slope=0.85, wid=20):
        """A wing wall splaying out from the abutment onto the bank, its top sloping away to
        the south, rough blocks below the top, a shaded foot."""
        xs = list(range(0, wid) if side == "w" else range(W - wid, W))

        def yt(x):
            d = (wid - 1 - x) if side == "w" else (x - (W - wid))
            return int(y_top0 + d * slope)

        x0, x1 = xs[0], xs[-1]
        self.masonry(x0, x1, y_top0, 106, rough=True,
                     mask=lambda x, y: yt(x) + 3 <= y <= yt(x) + 9)
        for x in xs:
            t = yt(x)
            self.put(x, t - 1, "stone", 0)
            for k in range(3):
                self.put(x, t + k, "stone", 4 if k == 0 else 3)
            self.tops.append((x, t))
            self.put(x, t + 3, "stone", 2)
            self.put(x, t + 10, "stone", 0)
            self.put(x, t + 11, "water", 0, over=False)
        outer = x0 if side == "w" else x1
        for y in range(y_top0 - 1, 107):
            if self.get(outer, y)[0] == "stone":
                self.put(outer, y, "stone", 0)

    def fern(self, x, y):
        for dx, dy, s in [(0, 0, 2), (0, -1, 3), (0, -2, 4), (-1, -1, 3), (-2, -2, 3), (-3, -2, 4),
                          (1, -1, 3), (2, -2, 3), (3, -2, 4), (-2, 0, 2), (2, 0, 2), (-1, -3, 4), (1, -3, 4)]:
            self.put(x + dx, y + dy, "leaf", s)

    def snow_hump(self):
        w = self.a.copy()
        for x, y in self.tops:
            yy = y + OY
            for k, st in ((0, 7), (1, 5)):
                if 0 <= yy + k < w.shape[0] and px.RAMP_OF[w[yy + k, x]] == "stone" and px.STEP_OF[w[yy + k, x]] >= 3:
                    w[yy + k, x] = I[("lawn", st)]
        for x in range(W):
            h = self.h(x)
            for y, st in ((11 - h, 5), (12 - h, 3), (62 - h, 3), (63 - h, 5)):
                if px.RAMP_OF[w[y + OY, x]] == "dirt" and self.rng.random() < 0.7:
                    w[y + OY, x] = I[("lawn", st)]
        return w


def humpback(variant):
    if variant == 2:
        p = Hump(21, 16)
        p.road_rise()
        h = p.h
        # far parapet: coping rows 2..5, face 6..9, foot 10, all lifted with the crest
        p.column_coping(lambda x: 2 - h(x), 2)
        p.masonry(0, W - 1, 6 - 16, 9, course=4, rough=True, mask=lambda x, y: 6 - h(x) <= y <= 9 - h(x))
        for x in range(W):
            p.put(x, 10 - h(x), "stone", 1)
        p.column_coping(lambda x: 64 - h(x), 2)
        for x in range(W):
            p.put(x, 69 - h(x), "stone", 1)
        p.face(lambda x: 70 - h(x))
        p.arch(64, 36, 92, 64, 7, seg=11, tones=(4, 3, 2, 4, 3, 4))
        top = lambda x: 70 - h(x)  # noqa: E731
    elif variant == 3:
        p = Hump(31, 16)
        h = p.h
        p.road_rise()
        # no parapets: a low kerb of big rough blocks, a lit top and a short face
        p.column_coping(lambda x: 4 - h(x), 2)
        for x in range(W):
            for y in range(7 - h(x), 11 - h(x)):
                p.put(x, y, "dirt", 2)
        p.masonry(0, W - 1, 7 - 16, 10, rough=True, mask=lambda x, y: 7 - h(x) <= y <= 9 - h(x))
        for x in range(W):
            p.put(x, 10 - h(x), "stone", 1)
        p.column_coping(lambda x: 62 - h(x), 2)
        for x in range(W):
            p.put(x, 67 - h(x), "stone", 1)
        p.face(lambda x: 68 - h(x))
        p.arch(64, 36, 92, 66, 7, seg=11, tones=(4, 3, 2, 4, 3, 4))
        top = lambda x: 68 - h(x)  # noqa: E731
    else:
        p = Hump(41, 10, ramp=14)
        h = p.h
        p.road_rise()
        p.column_coping(lambda x: 2 - h(x), 2)
        p.masonry(0, W - 1, 6 - 10, 9, course=4, rough=True, mask=lambda x, y: 6 - h(x) <= y <= 9 - h(x))
        for x in range(W):
            p.put(x, 10 - h(x), "stone", 1)
        p.column_coping(lambda x: 64 - h(x), 2)
        for x in range(W):
            p.put(x, 69 - h(x), "stone", 1)
        p.face(lambda x: 70 - h(x))
        p.arch(64, 30, 92, 68, 6, seg=9, tones=(4, 3, 4, 2))
    p.wing("w")
    p.wing("e")
    p.wall_shade(0, W - 1, 4)
    p.reflect(64, 40 if variant != 4 else 34, WATERLINE + 4, 11)
    p.reflect(5, 7, WATERLINE + 4, 3)
    p.reflect(122, 7, WATERLINE + 4, 3)
    # moss: on the face and at the waterline, ferns at the foot of the wing walls
    p.moss(60 if variant != 4 else 85, 76, 97)
    p.moss(24, 70, 92)
    p.moss(14, -14, 6)
    for x, y in ((3, 104), (11, 99), (124, 103), (116, 98), (7, 107)):
        p.fern(x, y)
    return p


def timber():
    p = Pic(1)
    a = px.read_indexed(os.path.join(ROOT, "art-source", "objects", "bridge-road.png"))
    p.a[: a.shape[0], : a.shape[1]] = a
    return p


def write(name, idx, variant="home"):
    img = px.to_rgba(idx, px.variant_palette(variant))
    Image.fromarray(img, "RGBA").save(os.path.join(OUT, name))


def main():
    os.makedirs(OUT, exist_ok=True)
    write("bridge-a.png", timber().a)
    b = stone_arch()
    write("bridge-b.png", b.a)
    write("bridge-b-winter.png", b.snow(), "home-winter")
    write("bridge-c.png", stone_triple().a)
    write("bridge-d.png", timber_stone().a)
    b2 = humpback(2)
    write("bridge-b2.png", b2.a)
    write("bridge-b2-winter.png", b2.snow_hump(), "home-winter")
    write("bridge-b3.png", humpback(3).a)
    write("bridge-b4.png", humpback(4).a)
    print("wrote", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()

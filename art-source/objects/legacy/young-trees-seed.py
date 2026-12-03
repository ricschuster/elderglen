# Young trees and species stumps seed (note 119 step 12.9): the structure pass of the
# growth stages of the four growable trees (oak, birch, Scots pine, yew) and the stump a
# felled birch, pine or yew leaves (the oak keeps stump-felled.png from stumps-seed.py).
#
# The rules' stages (src/core/trees.ts): 1 a seed in the ground, 2 and 3 seedlings, 4 a
# young tree, 5 grown. The four looks map onto them: 1 seed, 2 sprout, 3 sapling, 4 bush.
# Writes objects/young-<art>-<seed|sprout|sapling|bush>.png and
# objects/stump-felled-<birch|pine|yew>.png, each anchored at its bottom centre.
#
# Method as the grown trees (objects/legacy/oak-grown-seed.py, birch-seed.py, pine-seed.py,
# yew-seed.py), at small sizes: the wood first, then the crown from a mass map (zones of
# light over a union of lobes) with the grown tree's own leaf stamps (stamps/oak-*,
# birch-*, pine-*, yew-*) placed on a jittered lattice bottom to top, each moved by its
# zone (px.mass_shift), then the outline. What each species keeps from its grown tree:
# - oak: a stout stem on `bark`, broad lobed clumps of mid green `leaf`, a rounded crown;
# - birch: a slim white stem on `limewash` with dark marks, small light leaf dabs, an
#   airy narrow crown whose edge hangs;
# - Scots pine: an orange brown stem on `roof`, blue green `needle` brushes in tiers, the
#   seedling a starburst of needles;
# - yew: a short red brown stem, dark dense `needle` sprays, a broad low mass, a few red
#   arils (`cloth`).
# Seeds are a small soil mound with the species' seed: an acorn, a birch catkin, a pine
# cone, a yew's red aril. Light from the upper left.
#
# Run once from the repo root: python3 art-source/objects/legacy/young-trees-seed.py
# It refuses to write over an existing PNG (the PNGs are the source once a later pass
# edits them) unless --force; --out <dir> writes a trial elsewhere.
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.dirname(HERE)
A = os.path.dirname(OBJ)
STAMPS = os.path.join(A, "stamps")
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
FORCE = "--force" in sys.argv
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else OBJ
LIGHT = (-0.55, -0.65, 0.52)
_n = math.sqrt(sum(v * v for v in LIGHT))
LIGHT = tuple(v / _n for v in LIGHT)


def top_of(ramp):
    return max(k for (r, k) in I if r == ramp)


def c(ramp, s):
    return I[(ramp, int(min(top_of(ramp), max(0, s))))]


def h2(x, y, salt=0):
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


class Pic:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = np.zeros((h, w), np.uint8)

    def put(self, x, y, ramp, s):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x] = c(ramp, s)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.a[y, x])
        return 0

    def ball(self, cx, cy, rx, ry, ramp, cuts, top=None, lo=1):
        """A lit ellipsoid, steps lo, lo + 1, ... by the cuts (light top left)."""
        for y in range(self.h):
            for x in range(self.w):
                nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                d = nx * nx + ny * ny
                if d > 1:
                    continue
                nz = math.sqrt(1 - d)
                s = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
                step = lo + sum(1 for k in cuts if s >= k)
                if top is not None:
                    step = min(step, top)
                self.put(x, y, ramp, step)

    def stem(self, pts, r0, r1, ramp, steps=(1, 3, 2), marks=None):
        """A stem along a polyline of points, radius r0 at the foot to r1 at the tip,
        lit on its left: steps (right shade, lit band, middle)."""
        segs = list(zip(pts, pts[1:]))
        total = sum(math.dist(p, q) for p, q in segs) or 1
        run = 0.0
        for p, q in segs:
            L = math.dist(p, q)
            n = max(2, int(L * 3))
            for k in range(n + 1):
                t = (run + L * k / n) / total
                x = p[0] + (q[0] - p[0]) * k / n
                y = p[1] + (q[1] - p[1]) * k / n
                r = r0 + (r1 - r0) * t
                for xx in range(int(math.floor(x - r)), int(math.ceil(x + r)) + 1):
                    u = (xx + 0.5 - x) / max(r, 0.5)
                    if abs(u) > 1.0:
                        continue
                    s = steps[1] if u < -0.2 else (steps[2] if u < 0.4 else steps[0])
                    if r < 0.9:
                        s = steps[2]
                    self.put(xx, y, ramp, s)
            run += L
        if marks:
            for x, y, rr, s in marks:
                self.put(x, y, rr, s)

    def outline(self, keep=()):
        """Edge pixels (touching transparency, 4 neighbours) go to step 0 of their ramp.
        The ramps in keep (the birch's white bark, which would go grey) are outlined only
        on their shaded right side, in step 1, and keep their light left edge."""
        a = self.a
        pad = np.pad(a, 1)
        edge = (a > 0) & ((pad[:-2, 1:-1] == 0) | (pad[2:, 1:-1] == 0)
                          | (pad[1:-1, :-2] == 0) | (pad[1:-1, 2:] == 0))
        right = (a > 0) & (pad[1:-1, 2:] == 0)
        for y, x in zip(*np.nonzero(edge)):
            r = px.RAMP_OF[int(a[y, x])]
            if r in keep:
                if right[y, x]:
                    a[y, x] = c(r, 1)
                continue
            a[y, x] = c(r, 0)


def mass_map(w, h, lobes, ramp, tilt=(0.06, 0.12), cut_bottom=None, salt=0, rough=0.0):
    """Zones 0 (deep shadow) to 6 (light cap) on `ramp` over a union of lobes (cx, cy, r),
    lit from the upper left, with the lower rim of each lobe a step darker."""
    m = np.zeros((h, w), np.uint8)
    cx0 = sum(l[0] for l in lobes) / len(lobes)
    cy0 = sum(l[1] for l in lobes) / len(lobes)
    for y in range(h):
        for x in range(w):
            inside = [l for l in lobes
                      if math.hypot(x + 0.5 - l[0], (y + 0.5 - l[1]) * l[3] if len(l) > 3 else y + 0.5 - l[1])
                      <= l[2] * (1 + rough * (h2(x, y, salt) - 0.5))]
            if not inside or (cut_bottom is not None and y >= cut_bottom):
                continue
            s = -(x - cx0) * tilt[0] - (y - cy0) * tilt[1]
            z = 6 if s > 0.75 else 5 if s > 0.35 else 4 if s > 0.0 else 3 if s > -0.35 else 2 if s > -0.75 else 1
            m[y, x] = c(ramp, z)
    return m


def body(pic, mass, under=(2, 1)):
    """The crown's base under the stamps: a step above the outline, darker in shade."""
    for y, x in zip(*np.nonzero(mass)):
        r = px.RAMP_OF[int(mass[y, x])]
        pic.a[y, x] = c(r, under[0] if px.STEP_OF[int(mass[y, x])] >= 4 else under[1])


_cache = {}


def stamp(name):
    if name not in _cache:
        _cache[name] = px.read_indexed(os.path.join(STAMPS, name + ".png"))
    return _cache[name]


def leaves(pic, mass, names, dx, dy, seed, jitter=1, shift=0):
    """Stamps on a jittered lattice, bottom to top, each moved by its mass zone; clipped
    to the mass (the mass is the silhouette)."""
    rng = random.Random(seed)
    ys = list(range(pic.h - 1, -6, -dy))
    for i, y in enumerate(ys):
        off = (i % 2) * (dx // 2)
        for x in range(-4 + off, pic.w + 2, dx):
            st = stamp(rng.choice(names))
            xx = x + rng.randint(-jitter, jitter)
            yy = y + rng.randint(-jitter, jitter) - st.shape[0] // 2
            m = px.mass_shift(mass, st, xx, yy)
            if m is None:
                continue
            z = px.zoned(st, shift, m)
            for sy in range(z.shape[0]):
                for sx in range(z.shape[1]):
                    tx, ty = xx + sx, yy + sy
                    if z[sy, sx] and 0 <= tx < pic.w and 0 <= ty < pic.h and mass[ty, tx]:
                        pic.a[ty, tx] = z[sy, sx]


def mound(pic, cx, cy, rx, ry):
    """A small heap of turned soil, lit from the upper left."""
    pic.ball(cx, cy, rx, ry, "soil", [0.15, 0.5, 0.8], lo=1)


def crumbs(pic, pts):
    for x, y, s in pts:
        pic.put(x, y, "soil", s)


# ------------------------------------------------------------------ seeds (stage 1)
def oak_seed():
    p = Pic(12, 10)
    mound(p, 6, 7.8, 5.6, 2.2)
    # an acorn half in the soil, leaning right: a lit tan nut under a dark rough cup
    p.ball(6.4, 5.6, 2.4, 2.8, "roof", [-0.1, 0.35, 0.7], lo=3)
    for x, y, s in [(5, 3, 3), (6, 3, 4), (7, 3, 3), (8, 3, 2), (4, 4, 2), (5, 4, 3),
                    (6, 4, 2), (7, 4, 3), (8, 4, 2), (9, 4, 1)]:
        p.put(x, y, "bark", s)
    p.put(6, 2, "bark", 2)
    p.put(5, 5, "roof", 5)
    p.outline()
    return p


def birch_seed():
    p = Pic(12, 9)
    mound(p, 6, 6.8, 5.6, 2.2)
    # a fallen catkin lying across the mound, its pale scales stepped, a stalk at the end
    for k, x in enumerate(range(2, 10)):
        y = 3 + (1 if x > 6 else 0)
        p.put(x, y, "bark", 6 if k % 2 else 5)
        p.put(x, y + 1, "bark", 4 if k % 2 else 3)
    p.put(10, 5, "bark", 3)
    p.put(11, 5, "bark", 3)
    p.outline()
    return p


def pine_seed():
    p = Pic(12, 10)
    mound(p, 6, 7.8, 5.6, 2.2)
    # a small cone standing in the soil, its scales in rows of fox red over dark
    p.ball(6, 4.6, 2.6, 3.4, "roof", [0.0, 0.45], lo=1)
    for x, y in [(5, 2), (7, 2), (4, 4), (6, 4), (8, 4), (5, 6), (7, 6)]:
        p.put(x, y, "roof", 4 if y < 4 else 3)
    p.put(6, 1, "bark", 2)
    p.outline()
    return p


def yew_seed():
    p = Pic(12, 8)
    mound(p, 6, 5.6, 5.6, 2.4)
    # a red aril, its open cup showing the dark seed, and a second one half buried
    p.ball(5.6, 3.6, 2.2, 2.0, "cloth", [0.1, 0.5, 0.85], lo=2)
    p.put(6, 3, "bark", 1)
    p.put(5, 2, "cloth", 5)
    p.ball(9.4, 5.2, 1.4, 1.0, "cloth", [0.3], lo=2)
    p.outline()
    return p


# ---------------------------------------------------------------- sprouts (stage 2)
def oak_sprout():
    p = Pic(13, 13)
    mound(p, 6.5, 11.4, 4.6, 1.6)
    p.stem([(6.5, 12), (6.5, 7), (6.8, 4)], 1.0, 0.6, "bark", steps=(2, 4, 3))
    # two lobed leaves on short stalks, broad and wavy edged
    leaf_l = [(1, 5), (2, 4), (3, 4), (4, 5), (2, 5), (3, 5), (1, 6), (2, 6), (3, 6), (4, 6),
              (5, 6), (2, 7), (3, 7), (4, 7), (0, 6)]
    for x, y in leaf_l:
        p.put(x, y, "leaf", 5 if y < 6 else 4 if x < 3 else 3)
    leaf_r = [(8, 2), (9, 1), (10, 2), (11, 2), (8, 3), (9, 3), (10, 3), (11, 3), (12, 3),
              (7, 4), (8, 4), (9, 4), (10, 4), (11, 4), (9, 5), (10, 5), (8, 5)]
    for x, y in leaf_r:
        p.put(x, y, "leaf", 5 if y < 3 else 4 if y < 5 else 3)
    for x, y in [(6, 3), (7, 2), (6, 2)]:
        p.put(x, y, "leaf", 4)
    p.put(3, 6, "leaf", 2)
    p.put(10, 4, "leaf", 2)
    p.outline()
    return p


def birch_sprout():
    p = Pic(12, 13)
    mound(p, 6, 11.4, 4.2, 1.6)
    p.stem([(6, 12), (5.6, 7), (6.2, 3)], 0.7, 0.5, "limewash", steps=(3, 5, 5))
    p.put(6, 9, "limewash", 1)
    # small light toothed leaves, one hanging on each side and a pair at the tip
    for x, y, s in [(2, 6, 6), (3, 6, 6), (3, 7, 5), (2, 7, 5), (4, 7, 4), (3, 8, 4),
                    (8, 5, 6), (9, 5, 6), (9, 6, 5), (8, 6, 5), (10, 6, 5), (9, 7, 4),
                    (5, 2, 6), (6, 1, 6), (7, 2, 6), (6, 2, 5), (5, 3, 5), (7, 3, 5),
                    (4, 6, 3), (7, 5, 3)]:
        p.put(x, y, "leaf", s)
    p.outline(keep=("limewash",))
    return p


def pine_sprout():
    p = Pic(13, 13)
    mound(p, 6.5, 11.4, 4.4, 1.6)
    p.stem([(6.5, 12), (6.5, 6)], 0.8, 0.6, "roof", steps=(2, 4, 3))
    # the seedling's starburst: needles radiating from the tip, the upper ones lit
    cx, cy = 6.5, 5.5
    for k in range(9):
        ang = math.pi * (0.05 + 0.9 * k / 8)
        for r in range(1, 6):
            if r == 5 and k % 2:
                continue
            x = cx - math.cos(ang) * r
            y = cy - math.sin(ang) * r * 0.85
            s = 5 if y < 2.6 else 4 if y < 4.2 else 3
            if r == 1:
                s = 2
            p.put(x, y, "needle", s)
    for x in range(3, 11):
        p.put(x, 6, "needle", 2)
    p.put(6, 1, "needle", 6)
    p.outline()
    return p


def yew_sprout():
    p = Pic(13, 12)
    mound(p, 6.5, 10.4, 4.4, 1.6)
    p.stem([(6.5, 11), (6.5, 6), (6.0, 3)], 0.8, 0.5, "roof", steps=(1, 2, 2))
    # flat dark sprays: a short leader and two side sprays with needles both sides
    for x0, y0, d in [(6, 6, -1), (7, 5, 1)]:
        for k in range(5):
            x = x0 + d * k
            y = y0 - (k // 2)
            p.put(x, y, "needle", 2)
            p.put(x, y - 1, "needle", 4 if k % 2 else 3)
            p.put(x, y + 1, "needle", 1)
    for x, y, s in [(6, 1, 4), (5, 2, 3), (7, 2, 3), (6, 2, 2), (5, 3, 2), (7, 3, 1)]:
        p.put(x, y, "needle", s)
    p.outline()
    return p


def pads(w, h, tiers, salt):
    """A Scots pine's needle pads: each tier a few flat lumps (cx, cy, rx, ry), drawn
    from the foot up so an upper pad's dark underside lies over the lit top of the one
    below; each lump a lit top over a dark underside, its edge ragged."""
    m = np.zeros((h, w), np.uint8)
    for tier in tiers:
        for cx, cy, rx, ry in tier:
            for y in range(h):
                for x in range(w):
                    nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                    if nx * nx + ny * ny > 1 + 0.5 * (h2(x, y, salt) - 0.5):
                        continue
                    z = 6 if ny < -0.6 else 5 if ny < -0.2 else 4 if ny < 0.2 else 2 if ny < 0.6 else 1
                    if nx > 0.4 and z > 1:
                        z -= 1
                    if nx < -0.5 and 1 < z < 6:
                        z += 1
                    m[y, x] = c("needle", z)
    return m


# --------------------------------------------------------------- saplings (stage 3)
def oak_sapling():
    w, h = 18, 24
    p = Pic(w, h)
    p.stem([(9, 24), (9, 16), (8.6, 12)], 1.6, 1.1, "bark", steps=(2, 4, 3))
    p.stem([(9, 16), (12.5, 12)], 0.6, 0.5, "bark", steps=(2, 3, 3))
    m = mass_map(w, h, [(9, 8, 5.4), (4.6, 11, 3.8), (13.6, 10.4, 4.0), (9, 4, 3.8)], "leaf",
                 tilt=(0.09, 0.15), cut_bottom=16, salt=3, rough=0.25)
    body(p, m)
    leaves(p, m, ["oak-a", "oak-b"], 5, 3, seed=31, shift=1)
    p.outline()
    return p


def birch_sapling():
    w, h = 16, 26
    p = Pic(w, h)
    p.stem([(8, 26), (7.8, 16), (8.4, 3)], 1.2, 0.5, "limewash", steps=(4, 6, 5),
           marks=[(8, 22, "limewash", 1), (7, 19, "limewash", 1), (8, 17, "limewash", 0),
                  (8, 13, "limewash", 1)])
    m = mass_map(w, h, [(8, 9, 4.6, 0.7), (4.6, 13, 3.0), (11.6, 12, 3.0), (8.4, 4, 3.0)],
                 "leaf", tilt=(0.08, 0.16), cut_bottom=17, salt=5, rough=0.35)
    # the edge hangs: a few dangling strands below the crown
    for x, y0, n in [(3, 14, 3), (12, 13, 3), (5, 15, 2), (13, 14, 2)]:
        for k in range(n):
            if 0 <= y0 + k < h:
                m[y0 + k, x] = c("leaf", 3)
    body(p, m, under=(5, 4))
    leaves(p, m, ["birch-a", "birch-b", "birch-c"], 3, 2, seed=52, shift=3)
    # the white stem shows through the crown
    for y in (9, 11):
        p.put(8, y, "limewash", 5)
    p.outline(keep=("limewash",))
    return p


def pine_sapling():
    w, h = 16, 26
    p = Pic(w, h)
    p.stem([(8, 26), (8, 3)], 1.2, 0.5, "roof", steps=(2, 4, 3))
    m = pads(w, h, [[(4.4, 17.6, 3.4, 2.0), (11.4, 17.2, 3.6, 2.2), (8, 16.6, 3.0, 1.8)],
                    [(5.4, 12.4, 2.8, 1.8), (10.8, 12.0, 3.0, 1.9)],
                    [(8.4, 7.6, 3.4, 1.9)], [(8, 3.4, 2.0, 2.2)]], 7)
    body(p, m, under=(3, 2))
    leaves(p, m, ["pine-a", "pine-b", "pine-c"], 3, 2, seed=73, shift=1)
    p.put(8, 1, "needle", 5)
    p.outline()
    return p


def yew_sapling():
    w, h = 18, 22
    p = Pic(w, h)
    p.stem([(9, 22), (9, 15)], 1.3, 1.0, "roof", steps=(1, 3, 2))
    m = mass_map(w, h, [(9, 10, 6.6, 1.15), (5, 13, 3.6), (13, 13, 3.6), (9, 5, 4.0)],
                 "needle", tilt=(0.08, 0.13), cut_bottom=18, salt=9, rough=0.2)
    body(p, m, under=(1, 1))
    leaves(p, m, ["yew-a", "yew-b", "yew-c"], 4, 2, seed=94)
    p.outline()
    return p


# ------------------------------------------------------------ bushes (stage 4, young)
def oak_bush():
    w, h = 28, 36
    p = Pic(w, h)
    p.stem([(14, 36), (14, 26), (12.5, 20)], 2.4, 1.6, "bark", steps=(2, 4, 3))
    p.stem([(14.2, 27), (18, 21)], 1.0, 0.7, "bark", steps=(2, 3, 3))
    for x, y, s in [(11, 35, 2), (17, 35, 2), (12, 35, 3), (16, 35, 1)]:
        p.put(x, y, "bark", s)
    m = mass_map(w, h, [(14, 13, 9.0, 1.05), (6.4, 17, 5.6), (21.4, 16, 5.8), (14, 6, 6.4),
                        (9, 9, 5.0), (19.5, 9, 5.0), (14, 19, 6.0)], "leaf",
                 tilt=(0.06, 0.1), cut_bottom=27, salt=11, rough=0.18)
    body(p, m)
    leaves(p, m, ["oak-a", "oak-b", "oak-c"], 6, 4, seed=111, shift=1)
    p.outline()
    return p


def birch_bush():
    w, h = 22, 40
    p = Pic(w, h)
    p.stem([(11, 40), (10.6, 26), (11.4, 4)], 1.6, 0.6, "limewash", steps=(4, 6, 5),
           marks=[(11, 37, "limewash", 1), (10, 37, "limewash", 1), (11, 33, "limewash", 0),
                  (10, 29, "limewash", 1), (11, 30, "limewash", 1), (12, 27, "limewash", 1),
                  (10, 24, "limewash", 1)])
    lobes = [(11, 13, 6.0, 0.62), (5.6, 18, 4.2), (16.4, 17, 4.2), (11.4, 5, 4.0), (8, 10, 4.0),
             (14.6, 10, 4.0), (11, 21, 4.6)]
    m = mass_map(w, h, lobes, "leaf", tilt=(0.07, 0.11), cut_bottom=26, salt=13, rough=0.35)
    for x, y0, n in [(2, 18, 6), (4, 21, 4), (19, 18, 6), (17, 22, 4), (7, 24, 3),
                     (15, 24, 3), (1, 17, 3), (20, 16, 3)]:
        for k in range(n):
            if 0 <= y0 + k < h and 0 <= x < w:
                m[y0 + k, x] = c("leaf", 2 if k > 2 else 3)
    body(p, m, under=(5, 4))
    leaves(p, m, ["birch-a", "birch-b", "birch-c"], 3, 2, seed=132, shift=3)
    for y in (13, 16, 19):
        p.put(11, y, "limewash", 5 if y != 16 else 1)
    p.outline(keep=("limewash",))
    return p


def pine_bush():
    w, h = 26, 38
    p = Pic(w, h)
    p.stem([(13, 38), (13, 30), (13.6, 3)], 2.0, 0.6, "roof", steps=(2, 4, 3))
    for x, y, s in [(12, 37, 1), (14, 36, 0), (12, 34, 1), (14, 33, 1)]:
        p.put(x, y, "bark", s + 1)  # grey plated bark at the foot
    m = pads(w, h, [[(4.6, 27.4, 4.4, 2.4), (21.4, 27.0, 4.4, 2.6), (13, 26.6, 4.2, 2.2)],
                    [(6.4, 21.4, 4.4, 2.5), (19.0, 20.6, 4.6, 2.6), (12.4, 21.6, 3.0, 2.0)],
                    [(9.0, 15.2, 4.0, 2.4), (17.6, 14.6, 3.8, 2.4)],
                    [(11.6, 9.4, 3.6, 2.2), (16.4, 9.8, 2.6, 2.0)],
                    [(13.8, 4.4, 2.8, 2.6)]], 17)
    # near level limbs out to the pads, seen in the gaps between them
    for a, b in [((13, 28), (5, 27)), ((13, 27), (21, 26)), ((13, 22), (7, 21)),
                 ((13.2, 21), (19, 20)), ((13.4, 15), (9, 15)), ((13.4, 15), (17.6, 14)),
                 ((13.6, 10), (16.4, 9.6))]:
        p.stem([a, b], 0.6, 0.5, "roof", steps=(2, 3, 3))
    body(p, m, under=(3, 2))
    leaves(p, m, ["pine-a", "pine-b", "pine-c"], 4, 2, seed=171, shift=1)
    p.put(13, 1, "needle", 5)
    p.outline()
    return p


def yew_bush():
    w, h = 28, 32
    p = Pic(w, h)
    p.stem([(14, 32), (14, 24)], 2.2, 1.8, "roof", steps=(1, 3, 2))
    p.put(12, 31, "roof", 1)
    p.put(16, 31, "roof", 0)
    m = mass_map(w, h, [(14, 14, 11.0, 1.05), (5.6, 19, 5.4), (22.4, 19, 5.4), (14, 6, 7.0),
                        (8, 9, 5.0), (20, 9, 5.0)], "needle", tilt=(0.06, 0.1),
                 cut_bottom=26, salt=19, rough=0.12)
    body(p, m, under=(1, 1))
    leaves(p, m, ["yew-a", "yew-b", "yew-c"], 4, 3, seed=194)
    p.outline()
    for x, y in [(8, 12), (18, 9), (20, 17), (11, 19)]:
        if p.get(x, y):
            p.put(x, y, "cloth", 4)
            if p.get(x, y + 1):
                p.put(x, y + 1, "cloth", 2)
    return p


# ------------------------------------------------------- species stumps (felled tree)
def ring_top(p, cx, cy, rx, ry, rim_ramp, rim, wood_ramp, wood, heart=None):
    """The cut top: light wood with a ring, the bark rim at the edge (rim steps
    (lit, shade), wood steps (lit, body, ring))."""
    for y in range(p.h):
        for x in range(p.w):
            nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = math.sqrt(nx * nx + ny * ny)
            if d > 1:
                continue
            if d > 0.74:
                p.put(x, y, rim_ramp, rim[0] if (nx < 0 and ny < 0.3) else rim[1])
            else:
                s = wood[0] if (nx < -0.1 and ny < -0.1) else wood[1]
                if abs(d - 0.42) < 0.12:
                    s = wood[2]
                if heart and d < 0.3:
                    p.put(x, y, heart[0], heart[1])
                    continue
                p.put(x, y, wood_ramp, s)


def felled(bark_ramp, steps, top, marks=(), splinter_ramp=None, roots_ramp=None):
    """A felled tree's stump, 16 by 14, as stump-felled.png: a short trunk, a ringed top, a
    splinter at the back right and two root flares."""
    p = Pic(16, 14)
    rr = roots_ramp or bark_ramp
    p.ball(2.6, 12.0, 2.6, 1.8, rr, [0.1, 0.5], lo=steps[0])
    p.ball(13.4, 12.2, 2.6, 1.6, rr, [0.0, 0.4], lo=steps[0])
    for y in range(5, 13):
        half = 5.2 + (0.6 if y >= 10 else 0) + (0.6 if y >= 12 else 0)
        for x in range(int(math.floor(8 - half)), int(math.ceil(8 + half))):
            u = (x + 0.5 - 8) / half
            if abs(u) > 1:
                continue
            s = steps[1] if u < -0.6 else steps[2] if u < -0.1 else steps[1] if u < 0.45 else steps[0]
            p.put(x, y, bark_ramp, s)
    for x, y, r, s in marks:
        p.put(x, y, r, s)
    top(p)
    sr = splinter_ramp or bark_ramp
    for x, y, d in [(10, 1, 1), (10, 2, 1), (11, 2, 0), (9, 3, 2), (10, 3, 1), (11, 3, 0),
                    (12, 3, 0)]:
        p.put(x, y, sr, steps[0] + d + 1)
    return p


def stump_birch():
    marks = [(5, 8, "limewash", 1), (6, 8, "limewash", 0), (9, 10, "limewash", 1),
             (10, 10, "limewash", 1), (12, 7, "limewash", 1), (4, 11, "limewash", 1),
             (7, 11, "limewash", 0)]
    p = felled("limewash", (3, 5, 6), lambda q: ring_top(q, 8, 5.0, 5.4, 2.7, "limewash",
               (5, 3), "bark", (6, 5, 4)), marks=marks, splinter_ramp="bark",
               roots_ramp="limewash")
    p.outline(keep=("limewash",))
    return p


def stump_pine():
    marks = [(4, 9, "bark", 2), (5, 10, "bark", 3), (4, 11, "bark", 2), (11, 10, "bark", 1),
             (12, 11, "bark", 1), (10, 12, "bark", 2), (6, 12, "bark", 3), (8, 11, "bark", 2),
             (9, 7, "roof", 2), (10, 8, "roof", 2), (5, 7, "roof", 2)]
    p = felled("roof", (2, 3, 4), lambda q: ring_top(q, 8, 5.0, 5.4, 2.7, "roof", (4, 2),
               "bark", (6, 5, 4)), marks=marks, roots_ramp="bark")
    p.put(7, 5, "trim", 2) if ("trim", 2) in I else None
    p.outline()
    return p


def stump_yew():
    marks = [(5, 8, "roof", 1), (6, 10, "roof", 1), (9, 9, "roof", 1), (10, 11, "roof", 1),
             (12, 8, "roof", 0), (4, 11, "roof", 1)]
    p = felled("roof", (1, 2, 3), lambda q: ring_top(q, 8, 5.0, 5.4, 2.7, "roof", (3, 1),
               "roof", (5, 4, 3), heart=("roof", 2)), marks=marks)
    p.outline()
    return p


PIECES = {
    "young-oak-seed": oak_seed, "young-oak-sprout": oak_sprout,
    "young-oak-sapling": oak_sapling, "young-oak-bush": oak_bush,
    "young-birch-seed": birch_seed, "young-birch-sprout": birch_sprout,
    "young-birch-sapling": birch_sapling, "young-birch-bush": birch_bush,
    "young-pine-seed": pine_seed, "young-pine-sprout": pine_sprout,
    "young-pine-sapling": pine_sapling, "young-pine-bush": pine_bush,
    "young-yew-seed": yew_seed, "young-yew-sprout": yew_sprout,
    "young-yew-sapling": yew_sapling, "young-yew-bush": yew_bush,
    "stump-felled-birch": stump_birch, "stump-felled-pine": stump_pine,
    "stump-felled-yew": stump_yew,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, make in PIECES.items():
        path = os.path.join(OUT, name + ".png")
        if os.path.exists(path) and not FORCE:
            print(f"skip {path} (exists; --force to rewrite)")
            continue
        px.write_indexed(make().a, path)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()

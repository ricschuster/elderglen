"""V6r2 (note 136, ruined hall key frame): the shape pass. Run once (the PNGs in `ruin/` are the source afterwards;
`seed_ruin.py` and the earlier seed and hand scripts stay FROZEN and are not rerun).

Refuses to run twice: it only runs while the 48 V6r1 pieces in `ruin/` still hash to the V6r1 result.
Edits and adds PNGs in `ruin/` from explicit rects, strokes, polygons and pixel lists (no noise), existing palette
indices only. Redrawn: `hole-big`, the cold hearths, `hang-stitch-ruin`, `tank-ruin`. New: `table-wreck` (the collapsed
Long Table, one 440 by 64 picture), dust drifts, a flag gap, board gaps, lifted tiles, debris clusters, broken stall,
ledger and crates, the roof hole.
"""
import hashlib
import importlib.util
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ruin")
_spec = importlib.util.spec_from_file_location("hseed_ruin", os.path.join(HERE, "seed_ruin.py"))
sr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sr)
px, R, LEG = sr.px, sr.R, sr.LEG
V6R1_HASH = "952a974ede7a23c8da03c7b8a42459d28addc2d12602d659f949e02016319aa8"

T0, T1, T2, T3, T4 = (R[("timber", i)] for i in range(5))
S0, S1, S2, S3, S4 = (R[("stone", i)] for i in range(5))
B0, B1, B2, B3, B4, B5 = (R[("bark", i)] for i in range(6))
D0, D1, D2, D3 = (R[("dirt", i)] for i in range(4))
G0, G1, G2, G3 = (R[("glass", i)] for i in range(4))
C0, C1, C2, C3, C4 = (R[("cream", i)] for i in range(5))
U0, U1 = R[("soil", 0)], R[("soil", 1)]


# ---------- drawing helpers (arrays of palette indices, 0 = empty) ----------
class Canvas:
    def __init__(self, w, h):
        self.im = Image.new("L", (w, h), 0)
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, fill, outline=None):
        self.d.polygon([(int(round(x)), int(round(y))) for x, y in pts], fill=int(fill), outline=None if outline is None else int(outline))

    def line(self, p, q, v, w=1):
        self.d.line([(int(round(p[0])), int(round(p[1]))), (int(round(q[0])), int(round(q[1])))], fill=int(v), width=w)

    def rect(self, x0, y0, x1, y1, v):
        self.d.rectangle([x0, y0, x1, y1], fill=int(v))

    def dots(self, lst):
        for x, y, v in lst:
            if 0 <= x < self.im.width and 0 <= y < self.im.height:
                self.im.putpixel((x, y), int(v))

    def arr(self):
        return np.array(self.im, np.uint8)


def art(rows):
    return sr.art(rows)


def cut_ends(layer, left, right):
    """Jagged broken ends: for each row, cut z[row] px in from the first and last filled column, outline the new edge."""
    a = layer
    h, w = a.shape
    for y in range(h):
        xs = np.nonzero(a[y])[0]
        if not len(xs):
            continue
        if left:
            n = left[y % len(left)]
            x0 = xs[0]
            a[y, x0:x0 + n] = 0
            if n and x0 + n < w:
                a[y, x0 + n] = T0 if a[y, x0 + n] else 0
                if x0 + n + 1 < w and a[y, x0 + n + 1]:
                    a[y, x0 + n + 1] = T3
        if right:
            n = right[y % len(right)]
            xs = np.nonzero(a[y])[0]
            x1 = xs[-1]
            a[y, x1 - n + 1:x1 + 1] = 0
            if n and x1 - n >= 0 and a[y, x1 - n]:
                a[y, x1 - n] = T0
    return a


def slab(cv, x, y, L, W, slope, T=4, left=None, right=None, seams=3, joints=(), spl=()):
    """A fallen plank top seen from the front and above: lit top face with plank seams, a dark front edge, jagged ends."""
    lay = Canvas(*cv.im.size)
    by = lambda dx: y + slope * dx  # noqa: E731
    lay.poly([(x, by(0) + W), (x + L, by(L) + W), (x + L, by(L) + W + T), (x, by(0) + W + T)], T1, T0)
    lay.poly([(x, by(0)), (x + L, by(L)), (x + L, by(L) + W), (x, by(0) + W)], T2, T0)
    for k in range(1, seams):
        o = W * k / seams
        lay.line((x + 1, by(1) + o), (x + L - 1, by(L - 1) + o), T1)
    lay.line((x + 1, by(1) + 1), (x + L - 1, by(L - 1) + 1), T3)  # lit top edge
    for k in range(seams):  # a lit streak on each plank
        o = W * k / seams + 2
        for s, e in ((L * .10, L * .22), (L * .45, L * .62), (L * .78, L * .86)):
            s += 7 * k
            lay.line((x + s, by(s) + o), (x + e, by(e) + o), T3)
    lay.line((x + 1, by(1) + W + 1), (x + L - 1, by(L - 1) + W + 1), T0)  # dark join under the lip
    for jx in joints:  # butt joints
        lay.line((x + jx, by(jx) + 1), (x + jx, by(jx) + W - 1), T1)
    a = lay.arr()
    cut_ends(a, left, right)
    for (sx, sy, ex, ey) in spl:  # splinters poking out of the broken ends
        c2 = Canvas(*cv.im.size)
        c2.line((sx, sy), (ex, ey), T0, 3)
        c2.line((sx, sy), (ex, ey), T3, 1)
        b = c2.arr()
        a = np.where(b > 0, np.where(a > 0, a, b), a)
    return a


def over(base, top):
    return np.where(top > 0, top, base)


def trestle_standing(cv, x, y, hgt, spread):
    lay = Canvas(*cv.im.size)
    lay.line((x - 3, y + hgt), (x + spread - 3, y), T0, 5)
    lay.line((x + spread + 3, y + hgt), (x + 3, y), T0, 5)
    lay.line((x - 3, y + hgt), (x + spread - 3, y), T2, 3)
    lay.line((x + spread + 3, y + hgt), (x + 3, y), T1, 3)
    lay.line((x - 4, y + hgt), (x + spread - 4, y), T3, 1)
    lay.rect(x + spread // 2 - 8, y + hgt // 2 - 1, x + spread // 2 + 10, y + hgt // 2 + 2, T0)  # cross brace
    lay.rect(x + spread // 2 - 7, y + hgt // 2, x + spread // 2 + 9, y + hgt // 2 + 1, T2)
    lay.rect(x + spread // 2 - 7, y + hgt // 2 - 1, x + spread // 2 + 9, y + hgt // 2 - 1, T3)
    return lay.arr()


def trestle_fallen(cv, x, y, length=30, up=14, flip=False):
    """A trestle on its side: the head beam on the floor, the two legs thrown up and out."""
    lay = Canvas(*cv.im.size)
    sgn = -1 if flip else 1
    lay.rect(x, y + up, x + length, y + up + 5, T0)
    lay.rect(x + 1, y + up + 1, x + length - 1, y + up + 3, T2)
    lay.rect(x + 1, y + up + 1, x + length - 1, y + up + 1, T3)
    lay.rect(x + 1, y + up + 4, x + length - 1, y + up + 4, T1)
    for lx, tx in ((x + 5, x + 5 + sgn * 10), (x + length - 6, x + length - 6 + sgn * 14)):
        lay.line((lx, y + up), (tx, y), T0, 5)
        lay.line((lx, y + up), (tx, y), T2, 3)
        lay.line((lx - 1, y + up), (tx - 1, y), T3, 1)
    lay.line((x + 8 + sgn * 5, y + up // 2), (x + length - 8 + sgn * 6, y + up // 2 + 1), T1, 2)
    return lay.arr()


def stool_side(cv, x, y):
    lay = Canvas(*cv.im.size)
    lay.poly([(x, y + 1), (x + 3, y), (x + 5, y + 4), (x + 3, y + 8), (x, y + 7)], T0)  # the seat edge-on
    lay.poly([(x + 1, y + 2), (x + 3, y + 1), (x + 4, y + 4), (x + 3, y + 7), (x + 1, y + 6)], T2)
    lay.line((x + 4, y + 2), (x + 13, y), T0, 3)
    lay.line((x + 4, y + 2), (x + 13, y), T2, 1)
    lay.line((x + 4, y + 6), (x + 14, y + 9), T0, 3)
    lay.line((x + 4, y + 6), (x + 14, y + 9), T2, 1)
    lay.dots([(x + 1, y + 2, T3), (x + 2, y + 2, T3)])
    return lay.arr()


def shadow_under(a, dx=2, dy=4):
    """A ground shadow: the union shifted down and right in stone 1, a stone 0 contact line along the bottom edges."""
    h, w = a.shape
    occ = a > 0
    sh = np.zeros_like(occ)
    for k in range(1, dy + 1):
        sh[k:, dx:] |= occ[:h - k, :w - dx] if dx else occ[:h - k, :]
        sh[k:, :] |= occ[:h - k, :]
    sh &= ~occ
    out = a.copy()
    out[sh] = S1
    contact = np.zeros_like(occ)
    contact[1:, :] = occ[:-1, :] & ~occ[1:, :]
    out[contact & ~occ] = S0
    return out


# ---------- the collapsed Long Table ----------
def table_wreck():
    W, H = 440, 64
    cv = Canvas(W, H)
    a = np.zeros((H, W), np.uint8)
    # north bench: the west half sagging on one leg, the east half dropped
    a = over(a, slab(cv, 22, 6, 96, 7, 0.07, 3, left=[0, 2, 1], right=[0, 3, 1, 4], seams=1, joints=(30, 64),
                     spl=((116, 9, 124, 7), (115, 12, 121, 15))))
    a = over(a, slab(cv, 236, 3, 112, 7, -0.05, 3, left=[0, 3, 1], right=[0, 2, 0], seams=1, joints=(40,),
                     spl=((238, 6, 231, 4),)))
    for lx, ly in ((30, 14), (84, 17), (252, 11), (338, 8)):  # bench legs, some snapped
        c = Canvas(W, H)
        c.rect(lx, ly, lx + 3, ly + 9, T0)
        c.rect(lx + 1, ly, lx + 2, ly + 8, T2)
        c.rect(lx + 1, ly, lx + 1, ly + 8, T3)
        a = over(a, c.arr())
    # south bench: split in two, the east half tipped over
    a = over(a, slab(cv, 36, 53, 100, 6, -0.03, 3, left=[0, 2, 1, 3], right=[0, 4, 1, 3], seams=1, joints=(50,),
                     spl=((135, 55, 143, 58),)))
    a = over(a, slab(cv, 292, 50, 94, 6, 0.1, 3, left=[0, 1, 2], right=[0, 2, 3], seams=1, joints=(30,)))
    for lx, ly in ((44, 58), (112, 57), (302, 56), (366, 58)):
        c = Canvas(W, H)
        c.rect(lx, ly, lx + 3, ly + 5, T0)
        c.rect(lx + 1, ly, lx + 2, ly + 4, T2)
        a = over(a, c.arr())
    # trestles: one standing under the west slab, two thrown down
    a = over(a, trestle_standing(cv, 132, 24, 30, 18))
    a = over(a, trestle_fallen(cv, 190, 4, 32, 15))
    a = over(a, trestle_fallen(cv, 366, 2, 30, 13, flip=True))
    # the fallen top: west slab propped on the standing trestle (west end on the floor), middle slab broken flat, east slab cracked
    a = over(a, slab(cv, 12, 30, 150, 15, -0.12, 5, right=[0, 3, 1, 4, 2, 6, 1, 3], seams=3, joints=(46, 98),
                     spl=((158, 14, 171, 11), (160, 22, 170, 24), (157, 30, 165, 33))))
    a = over(a, slab(cv, 176, 33, 100, 15, 0.05, 4, left=[0, 4, 2, 6, 1, 5, 3, 2], right=[0, 3, 5, 1, 4, 2, 6, 0], seams=3,
                     joints=(36, 70), spl=((174, 36, 164, 38), (275, 38, 284, 36), (274, 44, 283, 47))))
    a = over(a, slab(cv, 292, 22, 128, 15, 0.04, 5, left=[0, 3, 1, 5, 2, 4], right=[0, 1, 2, 0], seams=3, joints=(30, 80),
                     spl=((290, 26, 281, 24), (291, 34, 283, 37))))
    # a plank chunk in front, and a notch bitten out of the east slab
    a = over(a, slab(cv, 318, 46, 40, 5, -0.1, 3, left=[0, 2], right=[0, 3, 1], seams=1))
    a = over(a, slab(cv, 392, 30, 26, 6, 0.15, 3, left=[0, 2], right=[0, 3, 1, 2], seams=1))
    # stools on their sides
    a = over(a, stool_side(cv, 2, 26))
    a = over(a, stool_side(cv, 424, 42))
    # grit and crumbs by the broken ends
    c = Canvas(W, H)
    c.dots([(166, 44, S3), (168, 46, S2), (172, 47, S3), (278, 49, S3), (281, 50, S2), (286, 46, S3), (170, 12, S3), (176, 10, S2),
            (60, 24, S2), (240, 54, S3), (246, 56, S2), (150, 52, S3), (412, 52, S3), (416, 54, S2), (98, 48, S2)])
    a = over(a, c.arr())
    a = shadow_under(a, 3, 5)
    return a


# ---------- holes ----------
def hole_big():
    """A hole with broken flag edges: a ragged dark opening, chipped slabs round it, a lit lip on the far (north) side."""
    cv = Canvas(32, 22)
    cv.poly([(1, 12), (3, 5), (8, 2), (15, 1), (22, 2), (28, 4), (31, 10), (30, 16), (25, 20), (16, 21), (8, 20), (3, 17)], S2)
    cv.poly([(4, 12), (5, 7), (9, 4), (15, 3), (21, 4), (26, 6), (28, 11), (27, 15), (23, 18), (16, 19), (9, 18), (6, 15)], S1)
    cv.poly([(6, 12), (7, 8), (11, 6), (16, 5), (21, 6), (25, 8), (26, 12), (24, 16), (19, 17), (13, 17), (8, 15)], U0)
    cv.poly([(9, 12), (11, 9), (16, 8), (21, 9), (23, 12), (20, 15), (13, 15)], S0)
    a = cv.arr()
    # lit lip on the far side: a stepped light edge of broken slab
    for x, y, v in [(3, 5, S4), (4, 4, S4), (5, 3, S4), (6, 3, S4), (7, 2, S4), (8, 2, S4), (9, 2, S4), (10, 1, S3), (11, 1, S4), (12, 1, S4),
                    (13, 1, S4), (14, 1, S4), (15, 1, S3), (16, 1, S4), (17, 1, S4), (18, 2, S4), (19, 2, S4), (20, 2, S3), (21, 2, S4),
                    (22, 2, S4), (23, 3, S4), (24, 3, S3), (25, 4, S4), (26, 4, S4), (27, 4, S3), (28, 5, S4), (29, 7, S3), (30, 9, S3),
                    (5, 4, S3), (9, 3, S3), (13, 2, S3), (17, 2, S3), (21, 3, S3)]:
        a[y, x] = v
    # a dark lip under the far edge (shadow inside) and a lit inner rim on the far wall
    for x in range(8, 25):
        a[6 + (0 if 11 <= x <= 21 else 1), x] = S0
    for x, y in [(12, 8), (13, 8), (16, 8), (17, 8), (19, 9), (10, 9)]:
        a[y, x] = S1
    # broken flags: notches cut into the rim, chips thrown out, and light cracks
    for x, y in [(0, 9), (0, 10), (1, 10), (31, 14), (30, 15), (29, 18), (28, 19), (5, 19), (4, 18), (14, 21), (15, 21), (18, 21), (12, 0), (13, 0)]:
        a[y, x] = 0
    for x, y, v in [(1, 17, S3), (0, 18, S2), (2, 19, S2), (1, 20, S1), (7, 21, S1), (9, 21, S2), (22, 21, S2), (24, 21, S1), (30, 12, S3),
                    (31, 12, S2), (31, 6, S2), (30, 3, S2), (27, 1, S2), (28, 1, S3), (2, 3, S2), (1, 4, S3), (0, 6, S2), (0, 5, S3),
                    (16, 0, S2), (17, 0, S3), (20, 0, S2)]:
        a[y, x] = v
    for y in range(18, 22):  # the south rim in shade, a chunk of flag leaning in
        for x in range(10, 22):
            if a[y, x] == S2:
                a[y, x] = S1
    for x, y, v in [(23, 15, S3), (24, 15, S3), (22, 16, S3), (23, 16, S2), (24, 16, S2), (25, 16, S2), (22, 17, S1), (23, 17, S1)]:
        a[y, x] = v
    return a


# ---------- cold hearths ----------
def cold_hearth(name, restored):
    a = sr.load(restored).copy()
    base = sr.grey(a, -1)
    h, w = base.shape
    row = base[24]
    xs = np.nonzero((row == S0) | (row == S1))[0]
    x1, x2 = int(xs.min()), int(xs.max())
    out = base.copy()
    for y in range(8, h - 6):  # the soot fill stays (stone 0 and 1 only) but loses the even hatch: a stepped soot line round the mouth
        for x in range(x1, x2 + 1):
            if out[y, x]:
                out[y, x] = S0 if (x - x1 + y) % 7 else S1
    cv = Canvas(w, h)
    cx = (x1 + x2) // 2
    yb = 41  # the hearth floor
    # ash heap: a low mound, pale grey crest
    cv.poly([(x1 + 1, yb), (x1 + 3, yb - 3), (cx - 3, yb - 6), (cx + 2, yb - 7), (cx + 6, yb - 5), (x2 - 3, yb - 3), (x2 - 1, yb)], S2)
    cv.poly([(x1 + 3, yb), (x1 + 5, yb - 2), (cx - 2, yb - 5), (cx + 2, yb - 6), (cx + 5, yb - 4), (x2 - 5, yb - 2), (x2 - 3, yb)], S3)
    a2 = cv.arr()
    cv2 = Canvas(w, h)
    # charred log ends: three short stubs lying in the ash, split and black, with a grey ring at the cut
    for lx, ly, ln in ((x1 + 4, yb - 6, 9), (cx - 2, yb - 9, 8), (cx + 3, yb - 4, 9)):
        cv2.rect(lx, ly, lx + ln, ly + 3, S0)
        cv2.rect(lx + 1, ly + 1, lx + ln - 1, ly + 2, B1)
        cv2.rect(lx + 1, ly + 1, lx + 4, ly + 1, B2)
        cv2.rect(lx + ln - 1, ly + 1, lx + ln, ly + 2, S2)
        cv2.dots([(lx + ln, ly + 1, S3), (lx + 3, ly + 2, S0), (lx + 6, ly + 1, S0)])
    a3 = cv2.arr()
    res = over(over(out, a2), a3)
    # the fallen grate: three iron bars off the floor, one bent
    cv3 = Canvas(w, h)
    gx = x1 + 1
    cv3.line((gx, yb - 12), (gx + 8, yb - 1), S3, 1)
    cv3.line((gx + 3, yb - 14), (gx + 10, yb - 4), S2, 1)
    cv3.line((gx + 6, yb - 12), (gx + 12, yb - 2), S3, 1)
    cv3.line((gx, yb - 1), (gx + 12, yb - 1), S2, 1)
    res = over(res, cv3.arr())
    # the fallen pot on its side at the front: body, dark mouth, a fan of ash spilled out
    px0 = x2 - 11
    cv4 = Canvas(w, h)
    cv4.poly([(px0, yb - 1), (px0 + 2, yb - 5), (px0 + 8, yb - 5), (px0 + 10, yb - 1), (px0 + 8, yb + 1), (px0 + 2, yb + 1)], S0)
    cv4.poly([(px0 + 1, yb - 1), (px0 + 3, yb - 4), (px0 + 7, yb - 4), (px0 + 9, yb - 1), (px0 + 7, yb), (px0 + 3, yb)], B2)
    cv4.rect(px0 + 3, yb - 4, px0 + 6, yb - 4, B4)
    cv4.rect(px0 - 2, yb - 4, px0 + 1, yb, S0)
    cv4.rect(px0 - 1, yb - 3, px0 + 1, yb - 1, S1)
    cv4.dots([(px0 - 4, yb, S3), (px0 - 5, yb + 1, S2), (px0 - 3, yb + 1, S3), (px0 - 6, yb, S2), (px0 + 2, yb - 3, B4)])
    res = over(res, cv4.arr())
    # soot streaks: up the jambs and over the hood, each a stepped stroke
    cv5 = Canvas(w, h)
    for sx, sy0, sy1, v in ((x1 + 2, 4, 14, S1), (x1 + 5, 2, 10, S0), (cx, 3, 12, S1), (cx + 5, 1, 9, S0), (x2 - 4, 3, 13, S1), (x2 - 1, 5, 11, S0)):
        cv5.line((sx, sy0), (sx + (1 if sy0 % 2 else -1), sy1), v, 1)
    cv5.dots([(x1 + 3, 15, S1), (x1 - 3, 22, S1), (x1 - 3, 23, S1), (x1 - 2, 30, S1), (x2 + 3, 20, S1), (x2 + 3, 21, S1), (x2 + 2, 33, S1)])
    for jx in (x1 - 4, x2 + 4):  # soot up the stone jambs
        cv5.line((jx, 40), (jx + (1 if jx < cx else -1), 26), S1, 1)
    s5 = cv5.arr()
    s5[:, :][(base == 0)] = 0
    res = np.where((s5 > 0) & (base > 0), s5, res)
    return res


# ---------- the dark blocks ----------
def hang_stitch():
    """A torn sampler cloth on its rod: lit fold, a ragged lower edge, a corner torn away, the fish stitched half gone."""
    w, h = 32, 16
    cv = Canvas(w, h)
    cv.rect(0, 0, 31, 1, T0)  # the rod
    cv.rect(0, 1, 31, 1, T2)
    cv.dots([(0, 0, T3), (31, 0, T3), (1, 0, T2), (30, 0, T2)])
    low = [13, 14, 14, 15, 13, 12, 14, 15, 15, 13, 12, 11, 13, 14, 12, 10, 9, 11, 13, 14, 12, 9, 7, 5, 4, 3, 5, 6, 4, 3, 2, 2]
    for x in range(32):
        for y in range(2, low[x]):
            cv.dots([(x, y, C2)])
    a = cv.arr()
    for y in range(2, 14):  # shaded left and right folds, a lit fold in the middle
        for x in range(32):
            if a[y, x]:
                a[y, x] = C1 if x in (6, 7, 24, 25) else (C3 if x in (13, 14) else a[y, x])
    for y in range(2, 14):
        if a[y, 15]:
            a[y, 15] = C3 if y % 2 else C2
        if a[y, 12]:
            a[y, 12] = C1
    for x in range(32):  # the lower edge: a dark rim and a frayed thread
        yb = low[x] - 1
        if a[yb, x]:
            a[yb, x] = C1
    for x, y, v in [(3, 15, C1), (10, 15, C0), (17, 14, C1), (11, 14, C1), (20, 13, C1)]:
        a[y, x] = v
    # stitched border (dashed) and the fish, half unpicked
    for x in range(3, 22, 2):
        a[3, x] = C1
    for y in range(4, 11, 2):
        a[y, 3] = C1
    for x, y, v in [(15, 6, G1), (16, 5, G2), (17, 5, G2), (18, 6, G1), (16, 7, G1), (17, 7, G2), (14, 7, G0), (19, 5, G0), (15, 8, C1), (16, 9, C1)]:
        a[y, x] = v
    for x, y in [(17, 6), (18, 7)]:
        a[y, x] = C3
    # a hanging dark outline on the torn diagonal
    for x in range(20, 32):
        for y in range(2, 14):
            if a[y, x] and not a[min(15, y + 1), x] and a[y, x] == C2 and y == low[x] - 2:
                a[y, x] = C1
    return a


def tank_ruin():
    """A cracked empty tank: dry silt line, glass shards on the sill, a chip out of the pane."""
    a = sr.load("tank").copy()
    h, w = a.shape
    a = sr.grey(a, 0)
    # empty the inside: back panel stone 1 with a dull glass film, no water, no hatch
    for y in range(7, 33):
        for x in range(5, 30):
            a[y, x] = S1 if (x + y) % 2 == 0 else S0
    cv = Canvas(w, h)
    # dry silt at the bottom, a tide line above it
    cv.rect(5, 26, 29, 32, D1)
    for x in range(5, 30):
        cv.dots([(x, 26, D2 if x % 3 else D1), (x, 25, S2 if x % 4 < 2 else 0), ])
    cv.dots([(x, 22, S2) for x in (6, 7, 8, 10, 11, 14, 15, 16, 19, 20, 23, 24, 25, 27, 28)])
    cv.dots([(x, 23, S1) for x in (7, 8, 15, 20, 24, 28)])
    for x, y in [(9, 28), (10, 29), (11, 30), (12, 30), (17, 28), (18, 29), (24, 27), (25, 28), (26, 28)]:  # dry cracks in the silt
        cv.dots([(x, y, D0)])
    for x, y in [(7, 29), (14, 28), (21, 30), (27, 30)]:
        cv.dots([(x, y, D2)])
    a = over(a, cv.arr())
    # the left glass edge highlight stays, a crack fanning from the impact point (21, 11)
    cr = Canvas(w, h)
    for p in [((21, 11), (15, 8)), ((21, 11), (27, 7)), ((21, 11), (23, 18)), ((23, 18), (19, 24)), ((21, 11), (13, 16)), ((13, 16), (9, 20)),
              ((15, 8), (12, 7)), ((27, 7), (29, 9))]:
        cr.line(p[0], p[1], G3, 1)
    cr.dots([(21, 11, 0), (20, 11, G3), (22, 11, G3), (21, 10, G3), (21, 12, G3)])
    a = over(a, cr.arr())
    dk = Canvas(w, h)
    for p in [((22, 12), (24, 19)), ((20, 12), (14, 17)), ((22, 11), (28, 8))]:
        dk.line(p[0], p[1], S0, 1)
    a = over(a, dk.arr())
    # a chip out of the pane at the top right: dark hole, lit edge
    for (x, y) in [(27, 7), (28, 7), (29, 7), (28, 8), (29, 8), (29, 9), (28, 9), (29, 10)]:
        a[y, x] = U0
    for (x, y) in [(26, 7), (27, 8), (28, 10), (27, 9), (26, 6)]:
        a[y, x] = G3
    # shards on the sill and on the floor under the tank, a pale sliver or two
    sh = Canvas(w, h)
    for tri in [[(8, 33), (12, 32), (11, 36)], [(15, 34), (20, 33), (18, 37)], [(23, 33), (27, 34), (24, 36)], [(3, 36), (6, 35), (5, 38)],
                [(29, 36), (33, 35), (31, 38)]]:
        sh.poly(tri, G2, G0)
    sh.dots([(9, 33, G3), (16, 34, G3), (24, 34, G3), (4, 36, G3), (30, 36, G3), (13, 38, G1), (21, 38, G1)])
    s = sh.arr()
    a = np.where((s > 0), s, a)
    return a


# ---------- drifts, floor damage and debris ----------
def band(h, flecks=()):
    """A grime drift against a wall (wall at the top): the dark row at the wall, mid-dark body, a broken fringe; per-column heights."""
    w = len(h)
    a = np.zeros((max(h) + 2, w), np.uint8)
    for x, hh in enumerate(h):
        for y in range(hh):
            a[y, x] = S0 if y == 0 and hh >= 3 else S1
        if hh >= 2:
            a[hh - 1, x] = S2 if x % 3 else S1
    for x, y, v in flecks:
        a[y, x] = v
    return a


def board_gap(rows):
    return art(rows)


def lifted_tile():
    """A chequer tile lifted on one edge: a raised slab with a lit top lip, dark underside, a crack."""
    a = np.zeros((18, 18), np.uint8)
    cv = Canvas(18, 18)
    cv.poly([(0, 6), (15, 4), (17, 14), (2, 16)], S0)  # the gap under the slab
    cv.poly([(2, 7), (13, 5), (15, 13), (4, 14)], U0)
    cv.poly([(1, 1), (14, 0), (15, 5), (2, 7)], S3, S1)  # the lifted slab
    cv.line((2, 1), (13, 0), S4, 1)
    cv.line((5, 2), (9, 5), S1, 1)
    cv.line((9, 5), (8, 7), S1, 1)
    a = cv.arr()
    a[15:17, 4:15] = np.where(a[15:17, 4:15] == 0, S1, a[15:17, 4:15])
    return a


def tile_gone():
    cv = Canvas(18, 18)
    cv.poly([(1, 2), (16, 1), (17, 15), (1, 16)], S1)
    cv.poly([(3, 4), (14, 3), (15, 13), (3, 14)], U0)
    cv.poly([(5, 6), (12, 5), (13, 11), (5, 12)], S0)
    cv.line((2, 1), (15, 1), S4, 1)
    cv.dots([(1, 3, S3), (0, 6, S2), (17, 8, S3), (16, 14, S2), (8, 16, S2), (11, 16, S3), (4, 17, S1)])
    return cv.arr()


def flag_gap():
    """A whole flag missing: raw earth with a broken lip of the next slabs, a lit north edge, a few pebbles."""
    cv = Canvas(34, 26)
    cv.poly([(1, 4), (10, 1), (22, 2), (32, 5), (33, 14), (30, 22), (18, 25), (6, 24), (0, 16)], S1)
    cv.poly([(3, 6), (11, 4), (22, 4), (30, 7), (31, 14), (28, 20), (18, 23), (7, 22), (2, 15)], U0)
    cv.poly([(5, 9), (12, 7), (22, 7), (28, 10), (29, 14), (26, 19), (18, 21), (8, 20), (4, 15)], R[("soil", 2)])
    a = cv.arr()
    for x, y, v in [(11, 8, R[("soil", 3)]), (14, 9, R[("soil", 3)]), (17, 8, R[("soil", 3)]), (20, 10, R[("soil", 3)]), (9, 12, R[("soil", 3)]), (13, 14, R[("soil", 3)]), (23, 14, R[("soil", 3)]), (18, 16, R[("soil", 3)]),
                    (12, 18, U0), (16, 19, U0), (21, 18, U0), (25, 12, U0), (7, 15, U0)]:
        a[y, x] = v
    for x in range(3, 31):
        if a[3, x] == 0:
            a[3, x] = S4 if x % 5 else S3
    for x, y, v in [(2, 4, S3), (1, 5, S4), (32, 6, S3), (8, 25, S2), (14, 25, S1), (24, 24, S2), (33, 10, S2), (0, 12, S2)]:
        a[y, x] = v
    for x, y, v in [(15, 12, S3), (16, 12, S4), (16, 13, S2), (22, 13, S3), (23, 13, S2), (10, 16, S3)]:  # stones in the earth
        a[y, x] = v
    return a


def debris_beam():
    """A fallen roof beam across a heap of broken stones: a clear diagonal beam, a snapped end, stones under it."""
    cv = Canvas(46, 24)
    cv.poly([(0, 21), (44, 23), (46, 24), (0, 24)], S1)
    for k, (x, y, r) in enumerate([(30, 18, 6), (36, 20, 5), (22, 19, 4), (10, 20, 5)]):
        cv.poly([(x - r, y + 3), (x - r + 2, y - 2), (x, y - 4), (x + r - 1, y - 2), (x + r, y + 3)], S3, S0)
        cv.line((x - r + 2, y - 2), (x, y - 4), S4)
        cv.dots([(x, y - 1, S2), (x + 1, y, S2), (x - 2, y + 1, S2)])
    a = cv.arr()
    cv2 = Canvas(46, 24)
    cv2.poly([(0, 6), (36, 14), (38, 21), (2, 13)], T0)  # the beam
    cv2.poly([(1, 7), (35, 14), (36, 19), (3, 12)], T2)
    cv2.line((2, 8), (34, 15), T3, 1)
    cv2.line((3, 11), (36, 18), T1, 1)
    cv2.line((12, 9), (12, 13), T1)
    cv2.line((24, 11), (24, 16), T1)
    cv2.poly([(36, 14), (44, 10), (42, 15), (46, 18), (39, 20)], T0)  # the snapped end
    cv2.poly([(37, 15), (42, 12), (41, 16), (44, 18), (38, 19)], T3)
    b = cv2.arr()
    return shadow_under(over(a, b), 2, 2)


def pole_banner():
    """A toppled banner pole with its torn cloth trailing, pole tip brass."""
    cv = Canvas(64, 16)
    cv.line((2, 10), (58, 3), B1, 3)
    cv.line((2, 10), (58, 3), B3, 1)
    cv.line((2, 8), (58, 1), B5, 1)
    cv.poly([(56, 1), (60, 0), (62, 3), (59, 5), (56, 4)], R[("gold", 2)], B0)
    cv.dots([(58, 1, R[("gold", 4)]), (59, 2, R[("gold", 3)])])
    cv.poly([(14, 9), (34, 6), (36, 12), (31, 14), (28, 12), (22, 15), (18, 13), (14, 14)], C1, B0)
    cv.poly([(15, 10), (33, 7), (34, 11), (29, 12), (25, 11), (19, 13), (16, 12)], C2)
    cv.line((16, 10), (32, 8), C3)
    cv.dots([(24, 14, C1), (25, 15, C1), (20, 15, C1)])
    return shadow_under(cv.arr(), 1, 2)


def broken_from(name, edits, grey_n=-1, dry=False):
    a = sr.grey(sr.load(name), grey_n, dry)
    for kind, *args in edits:
        if kind == "erase":
            x0, y0, x1, y1 = args
            a[y0:y1, x0:x1] = 0
        elif kind == "dots":
            for x, y, v in args[0]:
                a[y, x] = v
        elif kind == "line":
            c = Canvas(a.shape[1], a.shape[0])
            c.line(args[0], args[1], args[2], args[3] if len(args) > 3 else 1)
            a = over(a, c.arr())
        elif kind == "poly":
            c = Canvas(a.shape[1], a.shape[0])
            c.poly(args[0], args[1], args[2] if len(args) > 2 else None)
            a = over(a, c.arr())
    return a


def herb_stall_broken():
    """The herb stall collapsed: the east leg gone, the canopy half down on the boards, a snapped board, the jars gone."""
    a = broken_from("herb-stall", [
        ("erase", 17, 0, 32, 8), ("erase", 22, 8, 32, 14), ("erase", 24, 14, 32, 32), ("erase", 14, 8, 19, 12), ("erase", 6, 14, 13, 18),
        ("erase", 12, 26, 16, 32), ("erase", 2, 0, 8, 2)])
    c = Canvas(32, 32)
    c.poly([(14, 20), (30, 17), (31, 22), (16, 26)], R[("linen", 3)], B0)  # the canopy lying across
    for x0 in (17, 22, 27):
        c.poly([(x0, 20), (x0 + 3, 19), (x0 + 3, 24), (x0, 25)], R[("emerald", 0)])
    c.line((16, 25), (30, 22), B1)
    c.poly([(2, 27), (14, 29), (13, 31), (1, 30)], T2, T0)  # the snapped board
    c.poly([(18, 28), (29, 26), (30, 29), (19, 31)], T1, T0)
    c.dots([(8, 30, S2), (10, 30, S3), (25, 31, S3), (28, 31, S2)])
    return over(a, c.arr())


def ledger_stand_broken():
    a = broken_from("ledger-stand", [("erase", 9, 0, 16, 9), ("erase", 5, 15, 11, 21)], -1)
    c = Canvas(16, 32)
    c.poly([(3, 24), (14, 22), (15, 28), (4, 30)], R[("cream", 1)], B0)  # the ledger fallen face down
    c.line((5, 25), (13, 24), R[("cream", 2)])
    c.dots([(7, 28, B2), (11, 27, B2), (1, 20, B1), (2, 21, B1), (1, 29, S2), (0, 30, S3)])
    c.line((0, 27), (3, 22), B1)
    return over(a, c.arr())


def crates_broken():
    a = broken_from("crates-c", [("erase", 18, 0, 32, 10), ("erase", 24, 10, 32, 16), ("erase", 0, 0, 5, 7)], -1)
    c = Canvas(32, 32)
    c.poly([(16, 27), (31, 25), (31, 30), (18, 31)], T1, T0)  # slats fallen
    c.poly([(1, 29), (14, 28), (15, 31), (2, 32)], T2, T0)
    c.dots([(20, 27, T3), (24, 26, T3), (5, 29, T3), (11, 29, T3), (30, 31, S2)])
    return over(a, c.arr())


def roof_hole():
    """A ragged opening in the wall head, daylight through it, broken stones on its lip."""
    cv = Canvas(34, 30)
    cv.poly([(3, 25), (1, 17), (4, 11), (3, 5), (9, 1), (16, 3), (21, 0), (28, 4), (30, 10), (33, 15), (31, 23), (27, 27), (19, 29), (9, 29)], S0)
    cv.poly([(5, 24), (4, 17), (7, 12), (6, 7), (11, 4), (16, 6), (21, 3), (26, 6), (27, 11), (30, 16), (28, 22), (25, 25), (18, 26), (10, 26)], G0)
    cv.poly([(8, 22), (7, 17), (10, 12), (10, 8), (15, 8), (20, 6), (24, 9), (24, 13), (27, 17), (25, 21), (18, 23), (12, 23)], G1)
    cv.poly([(12, 19), (12, 14), (15, 11), (19, 10), (21, 13), (22, 17), (18, 20)], G2)
    a = cv.arr()
    for x, y, v in [(4, 12, S3), (3, 11, S2), (4, 18, S3), (3, 7, S3), (5, 4, S4), (9, 2, S4), (10, 2, S3), (16, 4, S3), (21, 1, S4), (22, 1, S3), (27, 5, S4),
                    (29, 11, S3), (32, 16, S3), (31, 22, S2), (27, 26, S3), (19, 28, S2), (10, 28, S2), (3, 24, S2), (0, 20, S1), (33, 12, S1), (32, 4, S1)]:
        a[y, x] = v
    for x, y, v in [(8, 19, T2), (9, 20, T1), (14, 24, T2), (15, 25, T1), (21, 22, T2), (22, 23, T1), (6, 16, T2), (7, 15, T1)]:  # rafter stubs
        a[y, x] = v
    return a


# ---------- run ----------
def v6r1_hash():
    h = hashlib.sha256()
    for n in sorted(os.listdir(OUT)):
        if n[:-4] in V6R1_NAMES:
            h.update(n.encode())
            h.update(open(os.path.join(OUT, n), "rb").read())
    return h.hexdigest()


V6R1_NAMES = {
    "banner-hall-ruin", "banner-seat-ruin", "barrel-staves", "beam-a", "beam-b", "board-ruin", "bracket-broken", "cobweb-l", "cobweb-r",
    "crack-a", "crack-b", "crack-wall", "dust-a", "dust-b", "hang-forager-ruin", "hang-hearth-ruin", "hang-larder-ruin", "hang-stitch-ruin",
    "hearth-cold", "hearth-wide-cold", "high-seat-ruin", "hole-a", "hole-big", "hole-long", "hole-plank", "plank-a", "plank-b", "plank-c",
    "plaque-ruin", "reward-forager-ruin", "reward-guests-ruin", "reward-hearth-ruin", "reward-larder-ruin", "reward-seat-ruin",
    "reward-water-ruin", "rubble-a", "rubble-b", "rubble-c", "stool-broken", "tank-ruin", "trestle-a", "trestle-b", "vine-corner", "vine-wall",
    "wall-gap", "weed-a", "weed-b", "weed-tall"}


def main():
    if v6r1_hash() != V6R1_HASH:
        sys.exit("hand_v6r2.py: the ruin pieces are no longer the V6r1 result; this one-shot has already run")
    out = {}
    out["table-wreck"] = table_wreck()
    out["hole-big"] = hole_big()
    out["hearth-cold"] = cold_hearth("hearth-cold", "../dwarf/hearth")
    out["hearth-wide-cold"] = cold_hearth("hearth-wide-cold", "../dwarf/hearth-wide")
    out["hang-stitch-ruin"] = hang_stitch()
    out["tank-ruin"] = tank_ruin()
    # drifts: wall at the top of each picture; the compose flips and turns them
    out["drift-a"] = band([2, 3, 4, 4, 5, 4, 3, 3, 4, 5, 6, 6, 5, 4, 4, 3, 2, 2, 3, 4, 4, 5, 5, 4, 3, 2, 3, 3, 4, 4, 3, 2, 2, 3, 4, 5, 5, 4, 3, 2],
                          [(6, 6, S2), (13, 7, S2), (14, 7, S1), (23, 6, S2), (35, 6, S2), (36, 7, S1)])
    out["drift-b"] = band([1, 3, 4, 5, 5, 6, 5, 4, 4, 3, 2, 2, 3, 3, 4, 5, 4, 3, 2, 1, 2, 3, 3, 2],
                          [(6, 7, S2), (7, 7, S1), (16, 6, S2)])
    out["drift-c"] = band([2, 4, 6, 7, 8, 8, 7, 5, 4, 3, 2, 2, 3, 3, 2],
                          [(5, 9, S2), (6, 9, S1), (10, 5, S2)])
    out["drift-corner"] = band([9, 9, 8, 8, 7, 6, 6, 5, 4, 4, 3, 3, 2, 2, 1, 1],
                               [(4, 10, S2), (8, 8, S2), (10, 7, S1)])
    out["board-gap-a"] = board_gap([
        "KKKKKKKKKKKKKKKKKKKKKKKK", "KUUUUUUUUUUUUUUUUUUUUUUK", "KUUUUUUUUUUUUUUUUUUUUUUK", ".KUUUUUUUUUUUUUUUUUUUKK", "..KKUUUUUUKKKKKUUUUKK..", "...pqKKKKKK..KKKKKp..."])
    out["board-gap-b"] = board_gap([
        "KKKKKKKKKKKKKKKKKKKK.", "KUUUUUUUUUUUUUUUUUUUK", "KUUUUUUUUUUUUUUUUUUUK", ".KUUUUUUUUUKKKKUUUUK.", "..KKKKKKKKK.pqKKKKK.."])
    out["board-gap-c"] = board_gap([
        "KKKKKKKKKK", "KUUUUUUUUK", "KUUUUUUUUK", "KUUUUUUUUK", ".KUUUUUUKK", "..pqKKKK.."])
    out["tile-lift"] = lifted_tile()
    out["tile-gone"] = tile_gone()
    out["flag-gap"] = flag_gap()
    out["debris-beam"] = debris_beam()
    out["pole-banner"] = pole_banner()
    out["herb-stall-ruin"] = herb_stall_broken()
    out["ledger-stand-ruin"] = ledger_stand_broken()
    out["crates-c-ruin"] = crates_broken()
    out["roof-hole"] = roof_hole()
    for n, a in out.items():
        px.write_indexed(a, os.path.join(OUT, n + ".png"))
    print("V6r2: wrote %d ruin pieces" % len(out))


if __name__ == "__main__":
    main()

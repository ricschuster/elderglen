"""V6a (note 136, V6): the kingdom stone interior set, seed (structure pass) for the Outpost post room.

    python3 art-source/interiors/kingdom/seed.py            # first seed; refuses once PNGs exist
    python3 art-source/interiors/kingdom/seed.py --force    # reseed every PNG (loses hand work)
    python3 art-source/interiors/kingdom/seed.py --sheet    # rebuild set-sheet.png from the PNGs

FROZEN = True: a shape pass (V6b) follows. Rulings 1 and 2 (owner, 2026-12-16), on the human set's
system (note 133: 16 by 48 face strips, 3 row top walls, the rim rule, 48 by 48 floor blocks):

- **Faces** (16x48): `face-plain-0` to `-2`: the outside's rough big weathered blocks in three
  irregular courses (joints that do not line up, chipped corners, mixed tones) under an oak plate
  along the top. `face-arch-l`, `-r` (48 px, cut in three: -l, -m, -r): a tall round-arched recess with a
  dressed ring. `face-window`: a plain face with pale dressed quoins for the window to sit on.
  `door-rooms` (32x48): the internal top wall door to the steward's rooms, oak leaves in an arch.
  No pilasters: the arches are the rhythm.
- **Rims:** square rooms, a warm stone bevel (the dwarf set's `render` with the pilasters off);
  `cap-*`, `corner-out-*` are cut from a sample room.
- **Floors** (48x48): `flag-a` to `-d`, big worn flags in irregular layouts (one slab is 2 by 2
  cells), wobbly joints, chipped corners, worn polish. `rug-runner` (96x32, woven), `mat-rush`
  (64x24). `doorway`, `passage`.
- **Windows** (16x32): `window`, `window-night` (the dwarf's round headed window, as the outside's
  two windows are small and plain).
- **Lamps:** `lamp`, `lamp-lit` (16x24, the brass wall lamp; the lit picture is for the V5 ruling 4
  built-in lamp light).
- **Built-ins** (the Outpost plan, note 86): `counter-outpost` (96x32), `pigeonholes` (64x32),
  `crates-a`, `crates-b` (32x32), `notice-wall` (48x32), `board-news`, `board-orders` (24x32),
  `notice-side` (16x32), `bench` (64x28), `display-trader` (32x40).

`render` composes a map's shell (`ds.render` with the pilaster rule off).
"""
import importlib.util
import os
import sys

import numpy as np

FROZEN = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("dseed", os.path.join(HERE, "..", "dwarf", "seed.py"))
ds = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ds)
ds.pilaster = lambda face_px, c0, cols: face_px  # no pilasters in the kingdom set

TS, R = ds.TS, ds.R
I, step_down, lit, box = ds.I, ds.step_down, ds.lit, ds.box
O, O1, VOID = ds.O, ds.O1, ds.VOID
K, Lw, Wo, Sd, Au, Am, Cl, Az, Gl, Cr = ds.K, ds.Lw, ds.Wo, ds.Sd, ds.Au, ds.Am, ds.Cl, ds.Az, ds.Gl, ds.Cr


def Sg(s):
    return I("sage", s)  # the runner field


def Th(s):
    return I("thatch", s)  # rush, brown paper


def Bk(s):
    return I("bark", s)  # cord, crates


# ---------------------------------------------------------------- faces


def oak_plate(a):
    """The oak plate along the top of every face (rows 7 to 13): a lip, a lit board, grain, nails."""
    w = a.shape[1]
    a[7] = O
    a[8] = Sd(4)
    a[9:12] = Sd(3)
    a[12] = Sd(2)
    a[13] = O1
    for x in range(w):
        if (x * 7 + 3) % 11 == 0:
            a[10, x] = Sd(2)  # grain
        if x % 8 == 3:
            a[10, x] = Au(2) if x % 16 == 3 else a[10, x]  # nail heads
    return a


COURSES = ((14, 24), (25, 36), (37, 46))  # irregular heights; bed joints at the second number


def _put(a, y, x, v):
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = v


def blocks(w, seed_):
    """w by 48: three courses of big rough, weathered blocks under the oak plate (rows 14 to 47), the
    outside's kingdom stone carried in. Joints are irregular and never line up between courses;
    blocks are darker warm grey with a ragged lit arris, hand placed chips, stains and hollows."""
    rng = np.random.default_rng(seed_)
    a = np.full((48, w), K(2), np.uint8)
    prev = []
    for y0, y1 in COURSES:
        xs, x = [0], int(rng.integers(4, 22))
        while x < w - 5:
            while any(abs(x - v) < 7 for v in prev) and x < w - 5:
                x += 3
            if x < w - 5:
                xs.append(x)
            x += int(rng.integers(20, 42))
        prev = xs[1:]
        xs.append(w)
        for i in range(len(xs) - 1):
            x0, x1 = xs[i], xs[i + 1]
            r = rng.random()
            tone = K(3) if r < 0.38 else K(2)
            a[y0:y1, x0:x1] = tone
            for x in range(x0, x1):  # a ragged lit top arris, a shaded foot
                if rng.random() < 0.7:
                    a[y0, x] = lit(tone)
                    if rng.random() < 0.18:
                        _put(a, y0 + 1, x, lit(tone))
                a[y1 - 1, x] = step_down(tone) if rng.random() < 0.85 else tone
            for _ in range(max(2, (x1 - x0) * (y1 - y0) // 110)):  # tooling and weathering specks
                yy, xx = int(rng.integers(y0 + 1, y1 - 1)), int(rng.integers(x0, x1))
                a[yy, xx] = step_down(tone) if rng.random() < 0.65 else lit(tone)
            if x1 - x0 > 14 and rng.random() < 0.25:  # a darker weathered patch, dithered
                px0, py0 = int(rng.integers(x0 + 2, max(x0 + 3, x1 - 9))), int(rng.integers(y0 + 2, y1 - 5))
                for yy in range(py0, py0 + int(rng.integers(3, 5))):
                    for xx in range(px0, px0 + int(rng.integers(5, 9))):
                        if (xx + yy) % 2 == 0 and xx < x1 - 1:
                            a[yy, xx] = step_down(tone)
            if rng.random() < 0.3 and x1 - x0 > 10:  # a stain streak running down from the top
                sx, ln = int(rng.integers(x0 + 3, x1 - 3)), int(rng.integers(4, 9))
                for k in range(ln):
                    _put(a, y0 + 1 + k, sx, step_down(tone))
                    if k % 2 == 0 and k < ln - 2:
                        _put(a, y0 + 1 + k, sx + 1, step_down(tone))
            if rng.random() < 0.4 and x1 - x0 > 8:  # a pitted hollow
                hx, hy = int(rng.integers(x0 + 3, x1 - 4)), int(rng.integers(y0 + 3, y1 - 3))
                for dx, dy in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)):
                    _put(a, hy + dy, hx + dx, K(1))
                _put(a, hy + 2, hx + 1, lit(tone))
                _put(a, hy + 1, hx + 2, lit(tone))
            if i:  # the wobbly vertical joint
                wob, jx = 0, x0
                for y in range(y0, y1):
                    if rng.random() < 0.28:
                        wob = max(-1, min(1, wob + int(rng.integers(-1, 2))))
                    _put(a, y, jx + wob, K(1))
                    if rng.random() < 0.55:
                        _put(a, y, jx + wob + 1, lit(tone))  # the lit edge of the block to the right
                if rng.random() < 0.5:
                    _put(a, y0 + int(rng.integers(0, 3)), jx - 1, K(1))
            # chips: nibbled corners that show the joint shade, and a pale scar where it broke
            if rng.random() < 0.5:
                cw, ch = int(rng.integers(1, 4)), int(rng.integers(1, 3))
                a[y0:y0 + ch, x1 - 1 - cw:x1 - 1] = K(1)
            if rng.random() < 0.4:
                cw = int(rng.integers(1, 3))
                a[y1 - 2:y1 - 1, x0 + 1:x0 + 1 + cw + 1] = K(1)
                _put(a, y1 - 3, x0 + 2, lit(lit(tone)))
            if rng.random() < 0.15 and x1 - x0 > 12:  # a crack
                cx, cy = int(rng.integers(x0 + 4, x1 - 4)), y0 + 2
                for _ in range(int(rng.integers(3, 7))):
                    _put(a, cy, cx, K(1))
                    cy += 1
                    if rng.random() < 0.5:
                        cx += int(rng.integers(-1, 2))
        for x in range(w):  # the bed joint, worn gaps
            a[y1, x] = K(1) if rng.random() > 0.18 else K(2)
        for x in range(w):
            if rng.random() < 0.1:
                _put(a, y1 + 1, x, lit(K(2)))
    a[47] = O1
    return a


def face(kind):
    seed_ = {"plain-0": 21, "plain-1": 33, "plain-2": 47, "window": 58}[kind]
    return oak_plate(blocks(16, seed_))


def arch_masks(w, h, cx, spring, rad, bottom, ring):
    """Masks (inner opening, dressed ring) for a round arch: straight jambs from `spring` down to
    `bottom`, a semicircle above."""
    yy, xx = np.mgrid[0:h, 0:w]

    def inside(r):
        dx = np.abs(xx - cx)
        return np.where(yy >= spring, (dx <= r) & (yy <= bottom + 1),
                        np.hypot(dx, yy - spring) <= r + 0.5)

    inner = inside(rad)
    outer = inside(rad + ring)
    return inner, outer & ~inner


def voussoirs(a, ring_m, cx, spring, seed_=5):
    """The dressed ring: stones of alternate tone with radial joints in the head, courses in the jambs."""
    rng = np.random.default_rng(seed_)
    ys, xs = np.nonzero(ring_m)
    for y, x in zip(ys, xs):
        if y < spring:
            ang = np.arctan2(spring - y, x - cx)
            seg = ang * 9 / np.pi
            a[y, x] = K(4) if int(seg) % 2 else Lw(3)
            if seg - int(seg) < 0.17:
                a[y, x] = K(2)  # a radial joint
        else:
            a[y, x] = K(4) if (y // 6) % 2 else Lw(3)
            if y % 6 == 0:
                a[y, x] = K(2)
        if rng.random() < 0.05:
            a[y, x] = K(2)  # a worn stone


def arch_face():
    """48x48: the rough stone with a tall round-arched recess, springing at mid face, crown just under
    the oak plate, a dressed voussoir ring, a deep shaded inside (cut in three strips by the caller)."""
    a = blocks(48, 77)
    cx, spring, rad, ring = 23.5, 31, 12, 3
    inner, ring_m = arch_masks(48, 48, cx, spring, rad, 43, ring)
    back, _ = arch_masks(48, 48, cx, spring, rad - 3, 43, 0)
    voussoirs(a, ring_m, cx, spring)
    yy, xx = np.mgrid[0:48, 0:48]
    a[inner] = K(1)
    wall = inner & back
    a[wall] = K(0)
    dark = inner & ~back  # the reveal: the left jamb is lit, the head and right jamb in shade
    a[dark & (xx < cx) & (yy >= spring - 4)] = K(3)
    a[dark & (xx < cx) & (yy >= spring - 4) & (xx > cx - rad)] = K(2)
    for y in range(34, 44):  # the back wall comes up out of the dark towards the floor
        for x in range(48):
            if wall[y, x] and y > 40:
                a[y, x] = K(1)
    a[43:45, 11:37] = K(4)  # the sill step
    a[44, 11:37] = K(2)
    a[45, 11:37] = K(1)
    return oak_plate(a)


def door_rooms():
    """32x48: oak double leaves in a round arch with a dressed ring, iron straps and ring pulls."""
    a = blocks(32, 91)
    inner, ring_m = arch_masks(32, 48, 15.5, 28, 11, 47, 3)
    voussoirs(a, ring_m, 15.5, 28)
    ys, xs = np.nonzero(inner)
    for y, x in zip(ys, xs):
        a[y, x] = Sd(3) if (x % 4) else Sd(2)  # vertical planks
        if x < 16 and x % 4 == 1:
            a[y, x] = Sd(4)
    a[inner & (np.mgrid[0:48, 0:32][1] == 15)] = O  # the seam
    a[inner & (np.mgrid[0:48, 0:32][1] == 16)] = O
    for sy in (24, 34, 42):  # iron straps
        for x in range(6, 26):
            if inner[sy, x] and x not in (15, 16):
                a[sy, x] = K(0) if sy % 2 == 0 else K(1)
    a[33:36, 12:14] = Au(2)  # ring pulls
    a[33:36, 18:20] = Au(2)
    a[47, :] = O1
    return oak_plate(a)


# ---------------------------------------------------------------- floors

LAYOUTS = [  # each has one big slab (32 by 32) in a different place, and the rest irregular
    [(0, 0, 32, 32), (32, 0, 16, 20), (32, 20, 16, 28), (0, 32, 20, 16), (20, 32, 12, 16)],
    [(16, 16, 32, 32), (0, 0, 22, 16), (22, 0, 26, 16), (0, 16, 16, 20), (0, 36, 16, 12)],
    [(16, 0, 32, 32), (0, 0, 16, 26), (0, 26, 16, 22), (16, 32, 18, 16), (34, 32, 14, 16)],
    [(0, 16, 32, 32), (0, 0, 30, 16), (30, 0, 18, 16), (32, 16, 16, 32)],
]


def hollow(a, rng, x0, y0, w, h, body):
    """A worn hollow: an irregular dish, shaded on its upper left rim, lit on its lower right."""
    if w < 17 or h < 15:
        return
    cx, cy = int(rng.integers(x0 + 8, x0 + w - 8)), int(rng.integers(y0 + 7, y0 + h - 7))
    rx, ry = int(rng.integers(6, 10)), int(rng.integers(3, 5))
    ph = rng.random(6) * 0.5
    m = np.zeros(a.shape, bool)
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            ang = np.arctan2((y - cy) / ry, (x - cx) / rx)
            lim = 1.0 + 0.35 * (np.sin(ang * 3 + ph[0] * 6) * ph[1])
            if (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) < lim and x0 + 1 < x < x0 + w - 2 and y0 + 1 < y < y0 + h - 2:
                m[y, x] = True
    for y, x in zip(*np.nonzero(m)):
        if (not m[y - 1, x] or not m[y, x - 1]) and rng.random() < 0.6:
            a[y, x] = step_down(body)
        elif (not m[y + 1, x] or not m[y, x + 1]) and rng.random() < 0.6:
            a[y, x] = lit(body)


def flags(seed_, layout):
    """48x48 of big worn flags in an irregular layout: wobbly joints, nibbled corners, a ragged lit arris,
    hand placed hollows, specks, cracks. No regular dither."""
    rng = np.random.default_rng(seed_)
    a = np.zeros((48, 48), np.uint8)
    for (x0, y0, w, h) in layout:
        a[y0:y0 + h, x0:x0 + w] = Wo(4) if rng.random() < 0.4 else Wo(3)
    cover = np.zeros((48, 48), int)
    for (x0, y0, w, h) in layout:
        cover[y0:y0 + h, x0:x0 + w] += 1
    assert (cover == 1).all()
    for (x0, y0, w, h) in layout:
        body = a[y0 + h // 2, x0 + w // 2]
        for x in range(x0, x0 + w - 1):  # lit top arris (ragged)
            if rng.random() < 0.7:
                a[y0, x] = lit(body)
        for y in range(y0, y0 + h - 1):
            if rng.random() < 0.7:
                a[y, x0] = lit(body)
        for _ in range(w * h // 60):  # specks
            yy, xx = int(rng.integers(y0 + 2, y0 + h - 2)), int(rng.integers(x0 + 2, x0 + w - 2))
            a[yy, xx] = step_down(body) if rng.random() < 0.6 else lit(body)
        if w * h >= 400 and rng.random() < 0.6:
            hollow(a, rng, x0, y0, w, h, body)
        if rng.random() < 0.3:  # a crack
            cx, cy = x0 + 3, int(rng.integers(y0 + 3, y0 + h - 3))
            for _ in range(int(rng.integers(6, 14))):
                if 0 <= cx < x0 + w - 2:
                    a[cy, cx] = step_down(body)
                cx += 1
                cy = min(max(cy + int(rng.integers(-1, 2)), y0 + 2), y0 + h - 3)
    for (x0, y0, w, h) in layout:  # wobbly joints on the right and bottom of each slab
        wob = 0
        for y in range(y0, y0 + h):
            wob = max(-1, min(1, wob + int(rng.integers(-1, 2)))) if rng.random() < 0.25 else wob
            jx = x0 + w - 1 + (wob if x0 + w < 48 else 0)
            a[y, jx] = Wo(2)
        wob = 0
        for x in range(x0, x0 + w):
            wob = max(-1, min(1, wob + int(rng.integers(-1, 2)))) if rng.random() < 0.25 else wob
            jy = y0 + h - 1 + (wob if y0 + h < 48 else 0)
            a[jy, x] = Wo(2)
        for cx, cy in ((x0, y0), (x0 + w - 2, y0), (x0, y0 + h - 2), (x0 + w - 2, y0 + h - 2)):
            if rng.random() < 0.6:  # a nibbled corner
                nw, nh = int(rng.integers(1, 4)), int(rng.integers(1, 3))
                a[cy:cy + nh, cx:cx + nw] = Wo(2)
    return a


def doorway():
    a = flags(70, LAYOUTS[0])[:16, :16].copy()
    a[:, :] = np.where(a == 0, Wo(2), a)
    a[0:3] = K(4)
    a[3] = K(2)
    return a


def passage():
    blk = flags(71, LAYOUTS[1])[:16, :16]
    return np.vectorize(step_down)(blk).astype(np.uint8)


def runner(w=96, h=32, seed_=5):
    """A plain road-folk runner: a muted sage field with a fine two tone weft, a simple woven
    border (a dark binding, a thatch stripe, a thin cream line), cream fringe, a few worn threads."""
    rng = np.random.default_rng(seed_)
    a = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            e = min(y, h - 1 - y)
            if x < 2 or x >= w - 2:  # the fringe
                a[y, x] = Cr(3) if (y % 2) == 0 and rng.random() < 0.9 and 1 <= y < h - 1 else 0
                continue
            if e == 0:
                a[y, x] = Bk(1)
            elif e == 1:
                a[y, x] = Bk(3)
            elif e in (3, 4):
                a[y, x] = Sg(3) if (x // 3 + e) % 2 or e == 3 else Sg(2)  # a woven stripe
            elif e == 6:
                a[y, x] = Cr(2)
            else:
                a[y, x] = Bk(4) if (y + x // 4) % 2 else Th(4)
    for _ in range(14):  # a few worn threads and a scuff
        yy, xx = int(rng.integers(8, h - 8)), int(rng.integers(6, w - 6))
        a[yy, xx:xx + int(rng.integers(2, 5))] = Bk(3) if rng.random() < 0.6 else Bk(5)
    return a


def mat():
    """64x24: a rush mat, herringbone plaiting in `thatch`, a dark rope binding."""
    w, h = 64, 24
    a = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            e = min(x, y, w - 1 - x, h - 1 - y)
            if e == 0:
                a[y, x] = Bk(1)
            elif e == 1:
                a[y, x] = Bk(3)
            else:
                m = (x + (y // 2) * 2) % 8 if (x // 8) % 2 else (x - (y // 2) * 2) % 8
                a[y, x] = Th(4) if m < 3 else Th(3) if m < 6 else Th(2)
    return a


# ---------------------------------------------------------------- windows and lamps


def window(night):
    """16x32: a tall round headed window in a rough dressed stone surround (jamb quoins, a voussoir
    head), a deep shaded reveal and simple iron glazing bars; night glass is `azure` 0 and 1."""
    a = np.zeros((32, 16), np.uint8)
    yy, xx = np.mgrid[0:32, 0:16]

    def shape(r, cy):
        dx = np.abs(xx - 7.5)
        return np.where(yy >= cy, (dx <= r) & (yy <= 29), np.hypot(dx, yy - cy) <= r)

    outer = shape(8.0, 7.5)
    inner = shape(5.0, 8.5) & (yy >= 3) & (yy <= 26)
    glass = shape(3.5, 9.0) & (yy >= 5) & (yy <= 25)
    a[outer] = K(1)  # the outline
    pad = np.pad(outer, 1)
    sur = outer & pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    for y, x in zip(*np.nonzero(sur)):
        ang = np.arctan2(7.5 - y, x - 7.5)
        if y < 8:
            seg = ang * 6 / np.pi
            a[y, x] = K(4) if int(seg) % 2 else K(3)
            if seg - int(seg) < 0.2:
                a[y, x] = K(2)
        else:
            a[y, x] = (K(4) if x < 8 else K(3)) if (y // 5) % 2 else (K(3) if x < 8 else K(2))  # quoins
            if y % 5 == 0:
                a[y, x] = K(2)
    a[inner] = K(0)  # the deep reveal
    a[inner & (xx == 3) & (yy >= 9)] = K(2)  # the lit left reveal
    a[glass] = K(0)
    for y, x in zip(*np.nonzero(glass)):
        if night:
            a[y, x] = Az(1) if (x + y) % 5 else Az(0)
        else:
            a[y, x] = Gl(3) if (x < 8 and (x + y) % 6 != 0) else (Gl(2) if x < 8 else Gl(1))
    for y, x in zip(*np.nonzero(glass)):  # iron glazing bars: one upright, two cross bars
        if x in (7, 8):
            a[y, x] = K(0)
        if y in (13, 19):
            a[y, x] = K(0)
    a[27, 0:16] = K(1)
    a[28, 1:15] = K(4)  # the sill, a stone slab
    a[29, 1:15] = K(2)
    a[30, 2:14] = K(1)
    a[31:, :] = 0
    return a


def lamp(on):
    """16x24: a wrought iron wall lamp hung on the stone: a riveted plate, a scrolled arm with a brace,
    a lantern cage (cap, four posts, horn panes, foot); lit: a warm flame and a dithered glow."""
    a = np.zeros((24, 16), np.uint8)
    a[3:13, 2:5] = K(1)  # the wall plate and its rivets
    a[3:13, 2] = K(0)
    a[3, 2:5] = K(0)
    a[12, 2:5] = K(0)
    a[5, 3], a[10, 3] = K(3), K(3)
    a[6, 5:11] = K(0)  # the arm
    a[5, 6:10:2] = K(2)
    a[5, 10], a[5, 11] = K(0), K(0)  # the scroll curl
    a[6, 11] = K(0)
    a[7, 11] = K(0)
    for k, (y, x) in enumerate(((10, 5), (9, 6), (8, 7))):  # the brace
        a[y, x] = K(1)
    a[8, 8] = K(0)
    a[7, 11] = K(0)  # the hanging ring
    a[8, 9:14] = K(1)  # the cap
    a[8, 10:13] = K(2)
    a[9, 8:15] = K(0)
    a[9, 11] = K(1)
    for y in range(10, 18):  # the cage: posts and horn panes
        a[y, 8], a[y, 14] = K(0), K(0)
        a[y, 9:14] = (Am(4) if y < 14 else Au(4)) if on else (Th(5) if y < 14 else Th(4))
        a[y, 9] = (Am(3) if on else Th(6))
        a[y, 13] = Am(3) if on else Th(3)
    a[13, 8:15] = K(0)  # the middle band
    a[18, 8:15] = K(0)  # the foot
    a[19, 9:14] = K(1)
    a[20, 11] = K(0)
    if on:
        a[10:17, 10:13] = Au(4)  # the flame, a bright core
        a[11:16, 11] = I("bloom", 2)
        a[10, 11] = I("bloom", 1)
        a[12:15, 11] = Cr(4)
        for y in range(24):  # a dithered glow on the stone round it
            for x in range(16):
                if a[y, x] == 0:
                    d = (x - 11) ** 2 + ((y - 13) * 0.9) ** 2
                    if d < 14 and (x + y) % 2 == 0:
                        a[y, x] = Au(3)
                    elif d < 32 and (x + y) % 2 == 0:
                        a[y, x] = Am(3)
                    elif d < 56 and x % 2 == 0 and y % 2 == 0:
                        a[y, x] = Am(2)
    else:
        a[11:13, 10:12] = Cr(4)  # a glint on the horn
        a[15, 11] = K(1)  # a dark wick
    return a



# ---------------------------------------------------------------- built-ins


def paper(a, x0, y0, w, h, seed_, tone=None, lines=True):
    rng = np.random.default_rng(seed_)
    tone = tone or (Cr(4) if rng.random() < 0.6 else I("linen", 3))
    a[y0:y0 + h, x0:x0 + w] = tone
    a[y0 + h - 1, x0:x0 + w] = step_down(tone)
    if lines:
        for y in range(y0 + 2, y0 + h - 2, 2):
            a[y, x0 + 1:x0 + 1 + int(rng.integers(max(2, w // 2), max(3, w - 1)))] = Cr(2)
    a[y0, x0 + w // 2] = Au(3)  # a pin


def board(w, h, kind, seed_):
    """An oak framed notice board, w by h: slips pinned (`slips`), a broadsheet (`news`), or a
    dark special orders board with a gold header and cards (`orders`)."""
    rng = np.random.default_rng(seed_)
    a = np.zeros((h, w), np.uint8)
    box(a, 0, 0, w - 1, h - 1, Sd(1) if kind == "orders" else Th(3), O)
    a[1, 1:w - 1] = Sd(4)
    a[1:h - 1, 1] = Sd(4)
    a[h - 2, 1:w - 1] = Sd(2)
    a[1:h - 1, w - 2] = Sd(2)
    a[2:h - 2, 2:w - 2] = Th(3) if kind != "orders" else Sd(1)
    if kind == "slips":
        for _ in range(max(4, w // 5)):
            pw, ph = int(rng.integers(5, 9)), int(rng.integers(6, 10))
            paper(a, int(rng.integers(3, max(4, w - pw - 3))), int(rng.integers(3, max(4, h - ph - 3))), pw, ph,
                  int(rng.integers(0, 999)))
    elif kind == "news":
        paper(a, 4, 4, w - 8, h - 9, 3, Cr(4))
        a[5:8, 5:w - 5] = O1  # the headline
        a[9:h - 7, 5:w // 2 - 1] = Cr(2)
        a[9:h - 7, w // 2 + 1:w - 5] = Cr(2)
        for y in range(9, h - 7, 2):
            a[y, 5:w // 2 - 1] = Cr(3)
            a[y, w // 2 + 1:w - 5] = Cr(3)
        a[h - 6:h - 3, 5:9] = Au(2)  # a seal
    else:
        a[3:7, 4:w - 4] = Au(2)  # the gold header
        a[3, 4:w - 4] = Au(3)
        for i, y in enumerate((9, 17)):
            paper(a, 5, y, w - 10, 6, 40 + i, Cr(3), lines=False)
            a[y + 2, 7:w - 7] = Cr(2)
            a[y + 4, 7:w - 11] = Cr(2)
        a[25:28, 5:w - 5] = Cl(1)
    return a


def counter_outpost():
    """96x32, the 6 wide counter: a pale slab, an oak front of six sunk panels with iron straps,
    on top a brass scale, a bell, the ledger and slips, a wrapped parcel."""
    a = np.zeros((32, 96), np.uint8)
    a[0:10, :] = Lw(4)
    a[0, :] = O
    a[1, :] = Lw(5)
    a[9, :] = K(2)
    a[10, :] = O
    a[11:31, :] = Sd(3)
    a[31, :] = O
    a[0:32, 0] = O
    a[0:32, 95] = O
    for i in range(6):
        x0 = i * 16
        for y in range(13, 29):
            a[y, x0 + 3:x0 + 13] = Sd(2) if y in (13, 28) else Sd(3)
            a[y, x0 + 3] = Sd(2)
            a[y, x0 + 12] = Sd(4)
        a[16, x0 + 3:x0 + 13] = K(1) if i % 2 else Sd(3)  # an iron strap on every other panel
        if i % 2 == 0:
            a[24, x0 + 3:x0 + 13] = K(1)
        a[20, x0 + 7:x0 + 9] = Au(2)
    # the scale (a pan on a post), a bell, the ledger, slips, a parcel
    a[2:9, 9] = Au(2)
    a[2, 5:14] = Au(3)
    a[3:5, 5:8] = Au(2)
    a[3:5, 11:14] = Au(2)
    a[4:7, 5:8] = Au(1)
    a[3:6, 11:14] = Au(1)
    a[3:6, 40:44] = Au(2)
    a[3, 41:43] = Au(4)
    a[2, 41:43] = Au(1)
    a[2:8, 54:70] = Cr(4)
    a[2:8, 61:63] = Cr(3)
    for y in (3, 5):
        a[y, 56:60] = Cr(2)
        a[y, 64:68] = Cr(2)
    a[8, 54:70] = Cl(1)
    a[5:8, 74:78] = Cr(4)
    a[7, 74:78] = Cr(3)
    a[2:9, 82:94] = Th(3)  # a wrapped parcel with cord and a label
    a[2, 82:94] = Th(4)
    a[2:9, 87:89] = Bk(3)
    a[4:7, 90:93] = Cr(4)
    return a


def pigeonholes():
    """64x32: an oak frame of eight by three cubbies, each with a letter or a tied bundle."""
    rng = np.random.default_rng(12)
    a = np.zeros((32, 64), np.uint8)
    box(a, 0, 0, 63, 31, Sd(3))
    a[1, 1:63] = Sd(4)
    a[2, 1:63] = Au(2)
    for r in range(3):
        for c in range(8):
            x0, y0 = 2 + c * 7 + (1 if c else 0), 4 + r * 9
            if c == 7:
                x0 -= 1
            a[y0:y0 + 8, x0:x0 + 6] = Sd(1)
            a[y0 + 8, x0 - 1:x0 + 7] = Sd(4)
            roll = rng.random()
            if roll < 0.55:  # a standing letter
                a[y0 + 2:y0 + 8, x0 + 1:x0 + 4] = Cr(4) if rng.random() < 0.6 else I("linen", 3)
                a[y0 + 2, x0 + 1:x0 + 4] = Cr(2)
            elif roll < 0.8:  # a tied bundle
                a[y0 + 4:y0 + 8, x0:x0 + 6] = Cr(3)
                a[y0 + 5, x0:x0 + 6] = Bk(3)
    a[4:31, 1] = Sd(4)
    a[4:31, 62] = Sd(2)
    a[31, :] = O
    return a


def crates(v):
    """32x32: parcels stacked for the post: oak slat crates under brown paper bundles tied with cord."""
    a = np.zeros((32, 32), np.uint8)

    def crate(x0, y0, w, h):
        box(a, x0, y0, x0 + w - 1, y0 + h - 1, Sd(3))
        a[y0 + 1, x0 + 1:x0 + w - 1] = Sd(4)
        for x in range(x0 + 4, x0 + w - 2, 5):
            a[y0 + 1:y0 + h - 1, x] = Sd(2)
        a[y0 + h - 2, x0 + 1:x0 + w - 1] = Sd(2)

    def bundle(x0, y0, w, h):
        box(a, x0, y0, x0 + w - 1, y0 + h - 1, Th(3))
        a[y0 + 1, x0 + 1:x0 + w - 1] = Th(4)
        a[y0 + h - 2, x0 + 1:x0 + w - 1] = Th(2)
        a[y0 + 1:y0 + h - 1, x0 + w // 2] = Bk(3)
        a[y0 + h // 2, x0 + 1:x0 + w - 1] = Bk(3)
        a[y0 + 2:y0 + 5, x0 + 2:x0 + 6] = Cr(4)  # a label

    if v == 0:
        crate(1, 16, 20, 15)
        crate(20, 20, 11, 11)
        bundle(4, 6, 13, 10)
        bundle(18, 12, 12, 8)
    else:
        crate(2, 18, 28, 13)
        crate(5, 8, 14, 11)
        bundle(20, 10, 10, 8)
        a[3:8, 9:12] = Cr(4)  # a letter box lid
    return a


def bench():
    """64x28: an oak lobby bench seen from the front: a slatted back, a plank seat, legs."""
    a = np.zeros((28, 64), np.uint8)
    for y in (2, 6):  # back slats
        box(a, 1, y, 62, y + 3, Sd(3))
        a[y + 1, 2:62] = Sd(4)
    for x0 in (1, 59):  # back posts
        box(a, x0, 0, x0 + 3, 17, Sd(2))
        a[1:17, x0 + 1] = Sd(4)
    box(a, 0, 11, 63, 16, Sd(4))
    a[12, 1:63] = I("siding", 5)
    a[15, 1:63] = Sd(2)
    a[17, 1:63] = O
    for x0 in (3, 57):  # legs
        box(a, x0, 17, x0 + 3, 26, Sd(2))
        a[18:26, x0 + 1] = Sd(3)
    a[27, :] = 0
    return a


def display_trader():
    """32x40: the trader's days: a trestle table under a cream cloth with goods, a sign on a pole."""
    a = np.zeros((40, 32), np.uint8)
    a[0:6, 14:18] = Sd(3)  # the sign pole and board
    box(a, 8, 0, 23, 9, Sd(3))
    a[2:8, 10:22] = Cr(3)
    a[3:7, 14:18] = Au(2)
    a[9:22, 15:17] = Sd(2)
    box(a, 0, 20, 31, 24, Sd(4))  # the table top
    a[21, 1:31] = I("siding", 5)
    a[24:36, 1:31] = Cr(3)  # the cloth hangs in folds
    for x in range(2, 30, 4):
        a[25:36, x] = Cr(2)
    a[35, 1:31] = Cr(2)
    a[36:40, 2:5] = Sd(2)
    a[36:40, 27:30] = Sd(2)
    a[13:20, 3:8] = Cl(2)  # a bolt of cloth
    a[13, 3:8] = Cl(3)
    a[14:20, 9:13] = I("azure", 2)  # a jar and a pot
    a[14, 9:13] = Az(3)
    a[15:20, 21:27] = Au(2)
    a[15, 21:27] = Au(4)
    a[17:20, 15:19] = Am(2)
    return a


# ---------------------------------------------------------------- render and the set

SAMPLE = ds.SAMPLE


def render(grid, face_at, floor_at, tiles, door=()):
    return ds.render(grid, face_at, floor_at, tiles, door)


def sample(tiles):
    blk = tiles["flag-a"]
    out, _ = render(SAMPLE, lambda x, y: "face-plain-0" if x % 2 else "face-plain-1",
                    lambda x, y: blk[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS], tiles)
    return out


def seed_tiles(rims=True):
    t = {}
    for f in ("plain-0", "plain-1", "plain-2", "window"):
        t["face-" + f] = face(f)
    af = arch_face()
    t["face-arch-l"], t["face-arch-m"], t["face-arch-r"] = af[:, :16].copy(), af[:, 16:32].copy(), af[:, 32:].copy()
    t["door-rooms"] = door_rooms()
    for i, n in enumerate("abcd"):
        t["flag-" + n] = flags(60 + i, LAYOUTS[i])
    t["rug-runner"], t["mat-rush"] = runner(), mat()
    t["doorway"], t["passage"] = doorway(), passage()
    t["window"], t["window-night"] = window(False), window(True)
    t["lamp"], t["lamp-lit"] = lamp(False), lamp(True)
    t["counter-outpost"], t["pigeonholes"] = counter_outpost(), pigeonholes()
    t["crates-a"], t["crates-b"] = crates(0), crates(1)
    t["notice-wall"], t["notice-side"] = board(48, 32, "slips", 1), board(16, 32, "slips", 2)
    t["board-news"], t["board-orders"] = board(24, 32, "news", 3), board(24, 32, "orders", 4)
    t["pigeonholes-r"] = t["pigeonholes"][:, ::-1].copy()  # V6b2: the mirror, for the right arch
    t["bench"], t["display-trader"] = bench(), display_trader()
    if rims:
        sm = sample(t)
        for name, (cx, cy) in {"cap-top": (3, 2), "cap-left": (1, 5), "cap-right": (8, 5),
                               "cap-bottom": (3, 7), "corner-out-tl": (1, 2), "corner-out-tr": (8, 2),
                               "corner-out-bl": (1, 7), "corner-out-br": (8, 7)}.items():
            t[name] = sm[cy * TS:(cy + 1) * TS, cx * TS:(cx + 1) * TS].copy()
        t["sample-room"] = sm
    return t


SHEET_ROWS = [
    ["face-plain-0", "face-plain-1", "face-plain-2", "face-window", "face-arch-l", "face-arch-m", "face-arch-r", "door-rooms",
     "window", "window-night", "lamp", "lamp-lit"],
    ["cap-top", "cap-left", "cap-right", "cap-bottom", "corner-out-tl", "corner-out-tr", "corner-out-bl",
     "corner-out-br", "doorway", "passage"],
    ["flag-a", "flag-b", "flag-c", "flag-d", "mat-rush", "rug-runner"],
    ["counter-outpost", "pigeonholes", "pigeonholes-r", "crates-a", "crates-b", "crates-c", "notice-wall", "board-news", "board-orders",
     "notice-side", "notice-side-b", "notice-side-c"],
    ["bench", "display-trader", "sample-room"],
]
NAMES = [n for r in SHEET_ROWS for n in r]


def sheet(tiles, gap=2):
    rows = [[tiles[n] for n in r if n in tiles] for r in SHEET_ROWS]
    wd = max(sum(t.shape[1] + gap for t in r) for r in rows) + gap
    ht = sum(max(t.shape[0] for t in r) + gap for r in rows) + gap
    out = np.zeros((ht, wd), np.uint8)
    y = gap
    for r in rows:
        x = gap
        for t in r:
            out[y:y + t.shape[0], x:x + t.shape[1]] = t
            x += t.shape[1] + gap
        y += max(t.shape[0] for t in r) + gap
    return out


def load():
    """The set as drawn: every PNG in this folder, by name."""
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    if "--sheet" in sys.argv:
        px.write_indexed(sheet(load()), os.path.join(HERE, "set-sheet.png"))
        print("wrote set-sheet.png from the PNGs")
        return
    if FROZEN and "--force" in sys.argv:
        sys.exit("FROZEN: the PNGs are the source now; --force would lose hand work")
    there = [n for n in NAMES if os.path.exists(os.path.join(HERE, n + ".png"))]
    if there and "--force" not in sys.argv:
        sys.exit("%s: %d PNGs already exist and are the source now (use --force to reseed, "
                 "--sheet to rebuild set-sheet.png)" % (os.path.basename(__file__), len(there)))
    tiles = seed_tiles()
    for n, a in tiles.items():
        px.write_indexed(a, os.path.join(HERE, n + ".png"))
    px.write_indexed(sheet(tiles), os.path.join(HERE, "set-sheet.png"))
    print(f"wrote {len(tiles)} pictures and set-sheet.png to {os.path.relpath(HERE, ROOT)}")


if __name__ == "__main__":
    main()

"""V1 (note 136): the Brimmer interior set, seed (structure pass).

    python3 art-source/interiors/brimmer/seed.py            # first seed; refuses once PNGs exist
    python3 art-source/interiors/brimmer/seed.py --force    # reseed every PNG (loses hand work)
    python3 art-source/interiors/brimmer/seed.py --sheet    # rebuild set-sheet.png from the PNGs

Two looks in one set (note 136 owner rulings 1 and 3), drawn on the human set's system (note
133 I1 to I1c: 16 by 48 face strips, the rim rule, 48 by 48 floor blocks cut in ninths):

- **Shop (timber), `t*`:** `tface-plain-0`, `-plain-1`, `-post`, `-window`, `-patch` (16x48):
  upright oak boards over an oak wall plate, a low skirting, a dado rail low down so the board
  band reads tall. `plank-a` to `plank-d` (48x48): the plank floor; boards 8 px tall run across
  every block edge on the same rows, butt joints sit inside a block (never on x 0), so any
  block joins any other (the I1c join rule for planks). Square rim in oak browns (`rim_timber`);
  `tcap-*`, `tcorner-out-*` are that rim cut from the rule.
- **Burrow (plaster), `b*`:** `bface-plain-0`, `-plain-1`, `-patch`, `-window` (16x48), flat:
  an oak rib under the cap, a hairline second rib, then limewash plaster down to a low oak
  skirting (the plaster band is about three quarters of the face, MK1 had half). The barrel
  vault is applied per position by `vault` (MK1's rule, the top edge and both ribs drop toward
  each end of a room, 40 px of haunch an end, so any room 6 tiles or wider), and the rim
  corners round by a disk opening of the room (`R_ROUND`). `bvault-sample` shows a 6 wide
  room's face run. `quarry-a` to `quarry-d` (48x48): 12 px terracotta quarry tiles; the grout
  grid is the same in every block, so any block joins any other; `quarry-d` holds the odd
  dark tile. Rim: the human set's cream bevel (limewash on the earth wall top). `bcorner-*`
  (32x32) are the rounded rim corners cut from a sample room.
- **Shared:** `doorway` (planks, an oak sill, the step into the dark), `passage` (planks in
  shade), `bpassage` (quarry tiles in shade), `step` (the cell where a timber passage meets a
  burrow room: tiles on the upper level, an oak nosing and riser, planks below).
- **Built-ins:** `counter-left`, `-mid`, `-right`, `counter-scales` (16x32), `shelf-0`, `-1`
  (16x40, tall stock shelving on the back wall), `bin-0` to `-2` (16x32, produce bins:
  apples, roots, greens), `island-left`, `-mid`, `-right` (16x48, a 1 by 2 double sided shelf
  island), `display` (32x32, a 2 by 1 trestle of baskets), `crates` (32x48, 2 by 2),
  `kcounter`, `ksink` (16x32), `krange` (16x40, brick range with an iron hob), `klarder`
  (16x48, a round topped larder), `child-bed` (16x40, a 1 by 2 box bed, the core set has only
  the 3 by 2 quilt bed), `stand-human` (16x32, the human country lectern of the store's
  furniture corner, note 132 S3).

`render` composes a map's shell in both looks (the key frame calls it); the rim, the vault and
the rounded corners are rules in code, the strips, blocks and pieces are the PNGs.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("hseed", os.path.join(HERE, "..", "human", "seed.py"))
hseed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hseed)

TS, R = hseed.TS, hseed.R
I, step_down, distance = hseed.I, hseed.step_down, hseed.distance
O, O1, VOID = hseed.O, hseed.O1, hseed.VOID


def L(s):
    return I("limewash", s)


def H(s):
    return I("siding", s)  # oak


def B(s):
    return I("bark", s)


def T(s):
    return I("roof", s)  # terracotta


def K(s):
    return I("stone", s)


def C(s):
    return I("cream", s)


def D(s):
    return I("dirt", s)


DROP, RUN, R_ROUND = 14, 40, 16  # vault: px the top drops at a room's end, haunch length, corner radius
SHIFT = 15  # face rows (cap, rib, second rib) the vault moves down


# ---------------------------------------------------------------- timber faces


def tface(kind):
    rng = np.random.default_rng({"plain-0": 3, "plain-1": 11, "post": 5, "window": 7, "patch": 13}[kind])
    a = np.full((48, 16), H(4), np.uint8)
    a[0:7] = H(3)
    a[7] = H(5)  # the wall plate
    a[8:10] = H(4)
    a[10] = H(3)
    a[11] = O
    a[12] = H(2)  # the plate's shadow on the boards
    for x0, x1 in ((0, 5), (5, 11), (11, 16)):  # three upright boards
        a[13:41, x0] = H(2)
        a[13:41, x0 + 1] = H(5)
        for _ in range(3):
            gx, gy = int(rng.integers(x0 + 2, x1)), int(rng.integers(14, 38))
            a[gy:gy + int(rng.integers(3, 7)), gx] = H(3)
    a[31] = H(5)  # a low dado rail, so the upper board band reads tall
    a[32] = H(3)
    a[33] = H(2)
    a[41] = H(5)  # skirting
    a[42:46] = H(3)
    a[44, int(rng.integers(0, 16))] = H(2)
    a[46] = H(2)
    a[47] = O1
    if kind == "post":
        a[11:47, 5] = O
        a[11:47, 6] = B(5)
        a[11:47, 7:9] = B(4)
        a[11:47, 9] = B(3)
        a[11:47, 10] = O
        a[11, 6:10] = B(3)
        for y in (18, 27, 39):
            a[y, 8] = B(3)
        a[12:46, 11] = H(2)
    elif kind == "window":
        a[14:31, 1:15] = O
        a[15:30, 2:14] = H(5)
        a[16:28, 3:13] = I("glass", 2)
        a[16, 3:13] = I("glass", 3)
        a[16:28, 3] = I("glass", 3)
        a[16:28, 7:9] = H(4)  # the muntins
        a[21:23, 3:13] = H(4)
        a[18, 10] = I("glass", 3)
        a[28, 2:14] = H(5)
        a[29, 1:15] = H(6)  # the sill
        a[30, 1:15] = O
        a[31, 1:15] = H(2)
    elif kind == "patch":
        a[13:41, 6:11] = B(5)  # a newer board, two nails a row, a knot
        a[13:41, 5] = H(2)
        a[13:41, 11] = H(2)
        for y in (15, 36):
            a[y, 7] = K(1)
            a[y, 9] = K(1)
        a[24:26, 8] = B(3)
        a[25, 7] = B(3)
    return a


# ---------------------------------------------------------------- burrow faces


def bface(kind):
    rng = np.random.default_rng({"plain-0": 21, "plain-1": 23, "patch": 29, "window": 31}[kind])
    a = np.full((48, 16), L(5), np.uint8)
    a[0:7] = L(4)
    a[7] = H(5)  # the oak rib under the cap
    a[8] = H(4)
    a[9] = H(3)
    a[10] = O
    a[11] = L(3)
    a[12] = L(4)
    a[13] = H(3)  # the hairline second rib
    a[14] = L(4)
    for _ in range(5):  # soft lumps in the plaster
        cx, cy = int(rng.integers(0, 16)), int(rng.integers(17, 38))
        for dx in range(int(rng.integers(2, 4))):
            a[cy, (cx + dx) % 16] = L(4)
        a[cy - 1, cx % 16] = L(6)
    a[39] = L(4)
    a[40] = H(5)  # a low oak skirting
    a[41:45] = H(3)
    a[43, int(rng.integers(0, 16))] = H(2)
    a[45] = H(2)
    a[46] = L(3)
    a[47] = O1
    if kind == "window":
        yy, xx = np.mgrid[0:48, 0:16]
        r = np.hypot(xx - 7.5, yy - 24.5)
        a[(r <= 7.6) & (r > 6.4)] = L(3)  # the reveal
        a[(r <= 6.4) & (r > 5.2)] = H(4)  # the oak ring
        a[(r <= 6.4) & (r > 5.2) & (yy > 25) & (xx > 8)] = H(3)
        a[r <= 5.2] = I("glass", 2)
        a[(r <= 5.2) & (yy < 23) & (xx < 7)] = I("glass", 3)
        a[19:30, 7:9] = H(4)
        a[24, 3:13] = H(4)
        a[(r <= 7.6) & (yy >= 31)] = L(6)  # the lit sill
        a[33, 5:11] = L(3)
    elif kind == "patch":
        flake = ["..####..", ".#DDDD#.", "#DdddsD#", "#dsddd#.", ".##dd#..", "...##..."]
        for dy, row in enumerate(flake):
            for dx, ch in enumerate(row):
                if ch != ".":
                    a[29 + dy, 6 + dx] = {"#": L(3), "D": D(1), "d": D(2), "s": I("thatch", 5)}[ch]
        for x, y in ((4, 16), (4, 17), (5, 18), (5, 19), (4, 20), (4, 21)):
            a[y, x] = L(3)
    return a


def vault(strip, off, width):
    """The barrel vault on a face strip: column c of a strip whose left edge is `off` px into a
    room `width` px wide; the cap and both ribs move down toward each end (MK1)."""
    out = strip.copy()
    for c in range(strip.shape[1]):
        e = min(off + c + 0.5, width - (off + c + 0.5))
        d = drop(e)
        if d:
            out[d:d + SHIFT, c] = strip[0:SHIFT, c]
            out[0:d, c] = 0
    return out


def drop(e):
    return int(round(DROP * max(0.0, 1.0 - e / RUN) ** 2))


# ---------------------------------------------------------------- floors


def planks(seed_):
    rng = np.random.default_rng(seed_)
    a = np.full((48, 48), B(5), np.uint8)
    tones = [B(5), B(5), B(5), I("thatch", 5), B(4)]
    for row in range(6):
        y0 = row * 8
        butts = sorted(int(v) for v in rng.choice(np.arange(6, 43), int(rng.integers(1, 3)), replace=False))
        edges = [0] + butts + [48]
        for xa, xb in zip(edges[:-1], edges[1:]):
            tone = tones[int(rng.integers(0, len(tones)))]
            a[y0 + 1:y0 + 8, xa:xb] = tone
            a[y0 + 1, xa:xb] = px.INDEX_OF.get((px.RAMP_OF[tone], px.STEP_OF[tone] + 1), tone)
            for _ in range(2):
                gx, gy = int(rng.integers(xa, xb)), int(rng.integers(y0 + 3, y0 + 7))
                a[gy, gx:min(xb, gx + int(rng.integers(3, 8)))] = B(4) if tone != B(4) else B(3)
        a[y0] = B(3)  # the seam
        for xb in butts:
            a[y0:y0 + 8, xb] = B(3)
            a[y0 + 3, xb - 1] = K(1)  # a nail head by the joint
    return a


def quarry(seed_, odd=False):
    rng = np.random.default_rng(seed_)
    a = np.full((48, 48), T(2), np.uint8)
    for ty in range(4):
        for tx in range(4):
            y0, x0 = ty * 12, tx * 12
            tone = T(3) if rng.random() < 0.35 else T(4)
            if odd and (tx, ty) == (2, 1):
                tone = B(3)
            a[y0 + 1:y0 + 12, x0 + 1:x0 + 12] = tone
            a[y0 + 1, x0 + 2:x0 + 11] = px.INDEX_OF.get((px.RAMP_OF[tone], px.STEP_OF[tone] + 1), tone)
            a[y0 + 11, x0 + 1:x0 + 12] = step_down(tone)
            for _ in range(2):
                sx, sy = int(rng.integers(x0 + 3, x0 + 11)), int(rng.integers(y0 + 3, y0 + 10))
                a[sy, sx] = step_down(tone)
    return a


def doorway():
    a = planks(41)[0:16, 0:16].copy()
    a[5] = O
    a[6] = H(6)
    a[7] = H(5)
    a[8] = H(4)
    a[9] = O
    a[10:12] = B(1)
    for x in range(16):
        a[12, x] = B(1) if x % 2 else VOID
        a[13, x] = B(1) if x % 4 == 1 else VOID
    a[14:] = VOID
    return a


def passage(b):
    a = (quarry(43) if b else planks(43))[0:16, 0:16].copy()
    for y in range(16):
        for x in range(16):
            a[y, x] = step_down(a[y, x])
    return a


def step():
    a = np.zeros((16, 16), np.uint8)
    a[0:9] = quarry(45)[0:9, 0:16]
    a[8] = H(6)  # the oak nosing
    a[9] = H(5)
    a[10] = O
    a[11:13] = H(2)  # the riser in shade
    a[13:16] = planks(45)[1:4, 0:16]
    a[13] = B(3)
    return a


# ---------------------------------------------------------------- built-ins


def box(a, x0, y0, x1, y1, fill, line=O):
    """A filled box x0..x1, y0..y1 inclusive with an outline."""
    a[y0:y1 + 1, x0:x1 + 1] = line
    if x1 - x0 > 1 and y1 - y0 > 1:
        a[y0 + 1:y1, x0 + 1:x1] = fill


def goods(a, rng, x0, x1, y_base, h):
    """Small goods standing on a shelf top at y_base: jars, sacks, tins, bottles."""
    x = x0
    while x < x1 - 1:
        kind = int(rng.integers(0, 4))
        w = 3 if kind != 1 else 4
        if x + w > x1:
            break
        hh = min(h, int(rng.integers(3, h + 1)))
        y0 = y_base - hh
        if kind == 0:  # a jar
            col = [I("fruit", 3), I("amber", 3), I("leaf", 4), I("gold", 3)][int(rng.integers(0, 4))]
            a[y0 + 1:y_base, x:x + w] = col
            a[y0, x:x + w] = K(2)
            a[y0 + 1, x] = I("glass", 3)
        elif kind == 1:  # a sack
            a[y0 + 1:y_base, x:x + w] = I("thatch", 5)
            a[y0, x + 1:x + w - 1] = I("thatch", 4)
            a[y_base - 1, x:x + w] = I("thatch", 4)
        elif kind == 2:  # a tin
            col = [I("cloth", 3), I("azure", 3), I("sage", 3)][int(rng.integers(0, 3))]
            a[y0:y_base, x:x + w] = col
            a[y0, x:x + w] = I("silver", 4)
        else:  # a bottle
            a[y0 + 2:y_base, x:x + 2] = I("needle", 3)
            a[y0:y0 + 2, x] = I("cream", 2)
            w = 2
        x += w + int(rng.integers(0, 2))


def counter(kind):
    a = np.zeros((32, 16), np.uint8)
    a[8] = O
    a[9:14] = H(5)
    a[11, 2:9] = H(4)
    a[13, 6:14] = H(4)
    a[14] = H(6)  # the nosing
    a[15] = O
    a[16:30] = H(3)
    box(a, 2, 17, 13, 28, H(3), H(2))
    a[17, 2:14] = H(4)
    a[17:29, 2] = H(4)
    a[30] = H(2)
    a[31] = O
    if kind in ("left",):
        a[8:32, 0] = O
        a[9:30, 1] = H(4)
    if kind in ("right",):
        a[8:32, 15] = O
        a[9:30, 14] = H(2)
    if kind == "scales":  # brass scales on the top
        a[3:10, 7] = I("gold", 1)
        a[3, 3:13] = I("gold", 2)
        for cx in (3, 12):
            a[4:6, cx] = I("gold", 1)
            a[6, cx - 2:cx + 3] = I("gold", 3)
            a[7, cx - 1:cx + 2] = I("gold", 2)
        a[10, 5:10] = I("gold", 2)
    return a


def shelf(v):
    rng = np.random.default_rng(60 + v)
    a = np.zeros((40, 16), np.uint8)
    a[0:4] = O
    a[1:3, 1:15] = H(5)  # the cornice
    a[4:36, 0] = O
    a[4:36, 15] = O
    a[4:36, 1] = H(4)
    a[4:36, 14] = H(3)
    a[4:36, 2:14] = H(2)  # the dark inside
    for yb in (13, 23, 33):
        goods(a, rng, 2, 14, yb, 7)
        a[yb] = H(5)
        a[yb + 1] = H(3)
        a[yb, 0] = O
        a[yb, 15] = O
    a[36:39, 1:15] = H(3)
    a[36:40, 0] = O
    a[36:40, 15] = O
    a[39] = O
    return a


def produce_bin(v):
    rng = np.random.default_rng(70 + v)
    a = np.zeros((32, 16), np.uint8)
    box(a, 0, 14, 15, 31, B(4))
    for y in (19, 24, 29):  # slats
        a[y, 1:15] = B(3)
    a[15, 1:15] = B(5)
    a[20, 1:15] = B(5)
    a[25, 1:15] = B(5)
    a[10:15, 0] = O
    a[10:15, 15] = O
    a[10, 1:15] = B(3)  # the back board
    ramp, l_, b_, d_ = {0: ("fruit", 4, 3, 2), 1: ("amber", 3, 2, 1), 2: ("leaf", 5, 4, 3)}[v]
    for _ in range(16):  # a mound of round goods
        cx, cy = int(rng.integers(2, 14)), int(rng.integers(9, 16))
        a[cy:cy + 2, cx:cx + 2] = I(ramp, b_)
        a[cy, cx] = I(ramp, l_)
        a[cy + 2 if cy + 2 < 16 else cy + 1, cx + 1] = I(ramp, d_)
    return a


def island(kind):
    rng = np.random.default_rng({"left": 80, "mid": 81, "right": 82}[kind])
    a = np.zeros((48, 16), np.uint8)
    a[6] = O
    a[7:26] = H(4)  # the top, 2 rows deep, baskets of goods
    a[7, :] = H(5)
    for bx in (1, 9):
        box(a, bx, 11, bx + 5, 22, I("thatch", 4))
        goods(a, rng, bx + 1, bx + 5, 15, 4)
    a[26] = H(6)
    a[27] = O
    a[28:46] = H(2)
    for yb in (35, 44):
        goods(a, rng, 1, 15, yb, 6)
        a[yb] = H(5)
    a[46] = H(3)
    a[47] = O
    if kind == "left":
        a[6:48, 0] = O
    if kind == "right":
        a[6:48, 15] = O
    return a


def display():
    rng = np.random.default_rng(90)
    a = np.zeros((32, 32), np.uint8)
    a[12] = O
    a[13:18] = H(5)
    a[18] = H(6)
    a[19] = O
    a[20:23, 1:31] = H(3)
    a[23, 1:31] = O
    a[12:24, 0] = O
    a[12:24, 31] = O
    for lx in (2, 27):  # trestle legs
        a[23:31, lx:lx + 3] = H(3)
        a[23:31, lx] = O
        a[23:31, lx + 2] = O
        a[31, lx - 1:lx + 4] = O
    a[27, 5:27] = H(2)  # the stretcher
    for bx, ramp in ((2, "fruit"), (12, "gold"), (22, "crop")):
        box(a, bx, 8, bx + 8, 16, I("thatch", 4))
        a[9, bx + 1:bx + 8] = I("thatch", 5)
        for _ in range(7):
            cx, cy = int(rng.integers(bx + 1, bx + 7)), int(rng.integers(5, 10))
            a[cy:cy + 2, cx:cx + 2] = I(ramp, 3)
            a[cy, cx] = I(ramp, 4)
    return a


def crates():
    a = np.zeros((48, 32), np.uint8)

    def crate(x0, y0, w, h):
        box(a, x0, y0, x0 + w - 1, y0 + h - 1, B(4))
        a[y0 + 1, x0 + 1:x0 + w - 1] = B(5)
        for y in range(y0 + 5, y0 + h - 1, 5):
            a[y, x0 + 1:x0 + w - 1] = B(3)
        a[y0 + 1:y0 + h - 1, x0 + 2] = B(3)
        a[y0 + 1:y0 + h - 1, x0 + w - 3] = B(3)
        a[y0 + 3, x0 + 4:x0 + 9] = I("cloth", 2)  # a stencilled mark
    crate(1, 2, 16, 20)
    crate(15, 8, 16, 18)
    crate(3, 22, 18, 24)
    crate(19, 26, 12, 20)
    return a


def kitchen(kind):
    if kind == "klarder":
        a = np.zeros((48, 16), np.uint8)
        yy, xx = np.mgrid[0:48, 0:16]
        body = (yy >= 8) | (np.hypot(xx - 7.5, yy - 8) <= 7.6)
        a[body] = O
        inner = ((yy >= 9) & (xx >= 1) & (xx <= 14) & (yy <= 46)) | (np.hypot(xx - 7.5, yy - 8.5) <= 6.6)
        a[inner] = H(4)
        a[(np.hypot(xx - 7.5, yy - 10) <= 5) & (yy < 14)] = H(2)  # a round vent in the top
        a[10:13, 5:11] = H(2)
        a[15, 1:15] = O
        a[16:45, 7] = O  # two doors
        a[16:45, 1] = H(5)
        a[16:45, 8] = H(5)
        a[30, 5] = I("gold", 3)
        a[30, 10] = I("gold", 3)
        a[45:47, 1:15] = H(2)
        a[47] = O
        return a
    if kind == "krange":
        a = np.zeros((40, 16), np.uint8)
        box(a, 0, 6, 15, 39, T(3))
        for y in range(9, 38, 4):  # brick courses
            a[y, 1:15] = T(2)
            for x in range(1 + (2 if (y // 4) % 2 else 0), 15, 5):
                a[y - 3:y, x] = T(2)
        a[6] = O
        a[7:10, 1:15] = I("silver", 1)  # the iron hob
        a[7, 1:15] = I("silver", 2)
        a[2:8, 3:9] = O  # a copper pot
        a[3:7, 4:8] = I("amber", 2)
        a[3, 4:8] = I("amber", 3)
        box(a, 3, 24, 12, 33, I("silver", 1))  # the fire door, glowing
        a[26:32, 5:11] = I("amber", 3)
        a[28:31, 6:10] = I("bloom", 2)
        a[38] = T(1)
        return a
    a = np.zeros((32, 16), np.uint8)  # a worktop cupboard, round topped doors
    a[10] = O
    a[11:14] = H(5)
    a[14] = H(6)
    a[15] = O
    a[16:30, :] = H(3)
    yy, xx = np.mgrid[0:32, 0:16]
    door = (yy >= 19) & (yy <= 28) & (xx >= 3) & (xx <= 12) | (np.hypot(xx - 7.5, yy - 19) <= 4.6) & (yy >= 16)
    a[door] = H(2)
    a[door & (yy >= 20) & (xx >= 4) & (xx <= 11)] = H(4)
    a[23, 10] = I("gold", 3)
    a[30] = H(2)
    a[31] = O
    a[10:32, 0] = O
    a[10:32, 15] = O
    if kind == "ksink":
        a[11:14, 3:13] = K(1)
        a[11, 3:13] = O
        a[12:14, 4:12] = K(2)
        a[6:11, 7] = I("gold", 2)  # a brass tap
        a[6, 7:10] = I("gold", 3)
    else:
        a[9:13, 2:8] = B(5)  # a bread board and a loaf
        a[9, 2:8] = O
        a[10:12, 3:7] = I("amber", 3)
        a[10, 4:6] = I("amber", 4)
        a[8:11, 10:14] = I("cream", 3)  # a bowl
        a[8, 10:14] = O
    return a


def child_bed():
    a = np.zeros((40, 16), np.uint8)
    yy, xx = np.mgrid[0:40, 0:16]
    head = (yy >= 6) & (yy <= 14) | ((np.hypot(xx - 7.5, yy - 7) <= 7.6) & (yy < 7))
    a[head] = O
    a[head & (np.hypot(xx - 7.5, yy - 7.5) <= 6.5) | (head & (yy >= 7) & (yy <= 13) & (xx >= 1) & (xx <= 14))] = B(4)
    a[4:8, 6:10] = B(5)
    box(a, 0, 12, 15, 34, I("cloth", 3))  # the quilt in patches
    for (x0, y0, c) in ((1, 20, I("linen", 3)), (8, 20, I("sage", 3)), (1, 27, I("gold", 3)), (8, 27, I("cloth", 4))):
        a[y0:y0 + 6, x0:x0 + 7] = c
    a[13:19, 2:14] = I("linen", 4)  # the pillow
    a[18, 2:14] = I("linen", 3)
    box(a, 0, 33, 15, 39, B(4))  # the foot board
    a[34, 1:15] = B(5)
    return a


def stand_human():
    a = np.zeros((32, 16), np.uint8)
    a[28:31, 3:13] = H(3)  # the foot
    a[28, 3:13] = H(5)
    a[31, 2:14] = O
    a[28:31, 2] = O
    a[28:31, 13] = O
    a[14:28, 6:10] = H(4)  # the turned post
    a[14:28, 5] = O
    a[14:28, 10] = O
    a[14:28, 6] = H(5)
    for y in (17, 24):
        a[y, 4:12] = O
        a[y + 1, 5:11] = H(5)
    for y in range(6, 14):  # the slanted desk
        x0, x1 = 1, 14
        a[y, x0:x1 + 1] = H(4)
        a[y, x0] = O
        a[y, x1] = O
    a[5, 1:15] = O
    a[13, 1:15] = H(2)
    a[14, 1:15] = O
    a[3:10, 3:8] = I("linen", 4)  # the open catalogue
    a[3:10, 8:13] = I("linen", 3)
    a[3:10, 8] = I("cloth", 2)
    for y in (5, 7):
        a[y, 4:7] = I("linen", 2)
        a[y, 9:12] = I("linen", 2)
    a[2, 3:13] = O
    return a


# ---------------------------------------------------------------- the shell renderer


def rim_timber(d):
    if d <= 1.0:
        return H(2)
    if d <= 2.0:
        return H(3)
    if d <= R - 1.5:
        return H(4)
    if d <= R - 0.6:
        return H(5)
    return O


def disk_open(mask, r):
    outside = distance(~mask, r)
    eroded = outside > r
    return distance(eroded, r) <= r


def render(grid, info, face_at, floor_at, tiles, wallpaper_at=None):
    """The shell of a grid ('F' floor, 'W' wall, '.' void) as palette indices.
    `info(x, y)` for a floor cell gives (look 't' or 'b', room span (x0, x1) in cells or None
    for a passage, special 'door', 'step' or None). `face_at(x, y)` names the face strip,
    `floor_at(x, y)` the 16x16 floor cell, `wallpaper_at(x, y)` a covering strip or None."""
    h, w = len(grid), len(grid[0])
    k = hseed.faces_of(grid)
    HP, WP = h * TS, w * TS
    inside = {"t": np.zeros((HP, WP), bool), "b": np.zeros((HP, WP), bool)}
    passpx = np.zeros((HP, WP), bool)
    rimable = np.zeros((HP, WP), bool)
    floorpx = np.zeros((HP, WP), bool)
    noshade = np.zeros((HP, WP), bool)
    out = np.full((HP, WP), VOID, np.uint8)
    for y in range(h):
        for x in range(w):
            sl = (slice(y * TS, y * TS + TS), slice(x * TS, x * TS + TS))
            c = grid[y][x]
            if c == "F":
                look, span, special = info(x, y)
                inside[look][sl] = True
                floorpx[sl] = True
                if span is None:
                    passpx[sl] = True
                if special == "door":
                    out[sl] = tiles["doorway"]
                    noshade[sl] = True
                elif special == "step":
                    out[sl] = tiles["step"]
                    noshade[sl] = True
                elif span is None:
                    # V1c: a passage is the room floor carried on (the edge shade darkens it)
                    out[sl] = floor_at(x, y)
                else:
                    out[sl] = floor_at(x, y)
            elif c == "W" and k[y, x] >= 0:
                fy = y + 3 - k[y, x]
                look, span, _ = info(x, fy)
                strip = tiles[face_at(x, y)]
                paper = wallpaper_at(x, fy) if wallpaper_at else None
                if paper is not None:
                    strip = paper
                cell_in = np.ones((TS, TS), bool)
                band = np.zeros((TS, TS), bool)
                top = R
                if look == "b" and span is not None:
                    # a passage cuts a face into segments: each is a vault of its own
                    # (V1b), so the curve reads as that segment's end
                    s0, s1 = x, x
                    while s0 - 1 >= span[0] and grid[y][s0 - 1] == "W" and k[y, s0 - 1] >= 0:
                        s0 -= 1
                    while s1 + 1 <= span[1] and grid[y][s1 + 1] == "W" and k[y, s1 + 1] >= 0:
                        s1 += 1
                    strip = vault(strip, (x - s0) * TS, (s1 - s0 + 1) * TS)
                    offs = (x - s0) * TS + np.arange(TS) + 0.5
                    e = np.minimum(offs, (s1 - s0 + 1) * TS - offs)
                    drops = np.array([drop(v) for v in e])
                else:
                    drops = np.zeros(TS, int)
                top_cell = not (y - k[y, x] - 1 >= 0 and k[y - k[y, x] - 1, x] >= 0)
                if top_cell:
                    for cx in range(TS):
                        lim = top + drops[cx] - k[y, x] * TS
                        if lim > 0:
                            band[:min(lim, TS), cx] = True
                if x > 0 and grid[y][x - 1] == "F":
                    band[:, :R] = True
                if x < w - 1 and grid[y][x + 1] == "F":
                    band[:, TS - R:] = True
                inside[look][sl] |= cell_in & ~band
                rimable[sl] = band
                out[sl] = strip[k[y, x] * TS:(k[y, x] + 1) * TS]
            elif c == "W":
                rimable[sl] = True
    # the burrow rooms round their corners (MK1 variant A); passages join them square
    before = inside["b"].copy()
    rooms_b = inside["b"] & ~passpx
    inside["b"] = disk_open(rooms_b, R_ROUND) | (inside["b"] & passpx)
    rimable |= before & ~inside["b"]
    floorpx &= inside["t"] | inside["b"]
    dt = distance(inside["t"], R + 1)
    db = distance(inside["b"], R + 1)
    for (py, pxx) in zip(*np.nonzero(rimable)):
        dd = min(dt[py, pxx], db[py, pxx])
        if dd > R + 0.4:
            out[py, pxx] = VOID
        elif dt[py, pxx] <= db[py, pxx]:
            out[py, pxx] = rim_timber(dd)
        else:
            out[py, pxx] = hseed.rim_colour(dd)
    near = distance(~floorpx, 2)
    for (py, pxx) in zip(*np.nonzero(floorpx & (near <= 2) & ~noshade)):
        out[py, pxx] = step_down(out[py, pxx])
    return out


def sample(look, grid):
    """A small room in one look, for the cut rim pieces and the sheet."""
    tiles = seed_tiles(rims=False)
    rows = [i for i, r in enumerate(grid) if "F" in r]
    cols = [i for r in grid for i, ch in enumerate(r) if ch == "F"]
    span = (min(cols), max(cols))

    def info(x, y):
        return look, span, None

    blk = tiles["quarry-a" if look == "b" else "plank-a"]
    return render(grid, info, lambda x, y: ("bface-plain-0" if look == "b" else "tface-plain-0"),
                  lambda x, y: blk[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS],
                  tiles), rows


SAMPLE = ["........", ".WWWWWW.", ".WWWWWW.", ".WWWWWW.", ".WWWWWW.", ".WFFFFW.", ".WFFFFW.",
          ".WWWWWW.", "........"]
SAMPLE_B = ["..........", ".WWWWWWWW.", ".WWWWWWWW.", ".WWWWWWWW.", ".WWWWWWWW.", ".WFFFFFFW.",
            ".WFFFFFFW.", ".WFFFFFFW.", ".WWWWWWWW.", ".........."]


def seed_tiles(rims=True):
    t = {}
    for f in ("plain-0", "plain-1", "post", "window", "patch"):
        t["tface-" + f] = tface(f)
    for f in ("plain-0", "plain-1", "patch", "window"):
        t["bface-" + f] = bface(f)
    for i, n in enumerate("abcd"):
        t["plank-" + n] = planks(50 + i)
        t["quarry-" + n] = quarry(55 + i, odd=(n == "d"))
    t["doorway"], t["passage"], t["bpassage"], t["step"] = doorway(), passage(False), passage(True), step()
    for kd in ("left", "mid", "right", "scales"):
        t["counter-" + kd] = counter(kd)
    for v in range(2):
        t[f"shelf-{v}"] = shelf(v)
    for v in range(3):
        t[f"bin-{v}"] = produce_bin(v)
    for kd in ("left", "mid", "right"):
        t["island-" + kd] = island(kd)
    t["display"], t["crates"] = display(), crates()
    for kd in ("kcounter", "ksink", "krange", "klarder"):
        t[kd] = kitchen(kd)
    t["child-bed"], t["stand-human"] = child_bed(), stand_human()
    bv = np.zeros((48, 96), np.uint8)
    for c in range(6):
        bv[:, c * 16:(c + 1) * 16] = vault(t["bface-plain-0" if c % 2 else "bface-plain-1"], c * 16, 96)
    t["bvault-sample"] = bv
    if rims:
        tim, _ = sample("t", SAMPLE)
        for name, (cx, cy) in {"tcap-top": (3, 2), "tcap-left": (1, 5), "tcap-right": (6, 5),
                               "tcap-bottom": (3, 7), "tcorner-out-tl": (1, 2), "tcorner-out-tr": (6, 2),
                               "tcorner-out-bl": (1, 7), "tcorner-out-br": (6, 7)}.items():
            t[name] = tim[cy * TS:(cy + 1) * TS, cx * TS:(cx + 1) * TS].copy()
        bur, _ = sample("b", SAMPLE_B)
        for name, (cx, cy) in {"bcorner-tl": (1, 2), "bcorner-tr": (7, 2), "bcorner-bl": (1, 7),
                               "bcorner-br": (7, 7)}.items():
            t[name] = bur[cy * TS:(cy + 2) * TS, cx * TS:(cx + 2) * TS].copy()
        t["sample-burrow"] = bur
        t["sample-timber"] = tim
    return t


SHEET_ROWS = [
    ["tface-plain-0", "tface-plain-1", "tface-post", "tface-window", "tface-patch", "bface-plain-0",
     "bface-plain-1", "bface-patch", "bface-window", "bvault-sample"],
    ["tcap-top", "tcap-left", "tcap-right", "tcap-bottom", "tcorner-out-tl", "tcorner-out-tr",
     "tcorner-out-bl", "tcorner-out-br", "bcorner-tl", "bcorner-tr", "bcorner-bl", "bcorner-br"],
    ["plank-a", "plank-b", "plank-c", "plank-d", "quarry-a", "quarry-b", "quarry-c", "quarry-d"],
    ["doorway", "passage", "bpassage", "step", "counter-left", "counter-mid", "counter-mid-b", "counter-scales",
     "counter-right", "shelf-0", "shelf-1", "shelf-2", "shelf-3", "shelf-4", "shelf-5", "shelf-6", "shelf-7", "shelf-8",
     "bin-0", "bin-1", "bin-2", "bin-3", "bin-4"],
    ["island-left", "island-mid", "island-mid-b", "island-right", "display", "crates", "kcounter", "ksink", "krange",
     "klarder", "child-bed", "stand-human"],
    ["sample-timber", "sample-burrow"],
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

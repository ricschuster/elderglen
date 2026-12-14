"""V3b (note 136): the Brimmer trade pieces, seed (structure pass).

    python3 art-source/interiors/brimmer/seed_trades.py            # first seed; refuses once PNGs exist
    python3 art-source/interiors/brimmer/seed_trades.py --force    # reseed the trade PNGs not yet shape passed

After the V3c and V3d shape passes the trade PNGs (`SHAPED`) are the source: this script never
rewrites them, not even with `--force`.

Built-in working pieces of the smithy, hatter, inn and sawmill, in the Brimmer timber shop look
(oak `H` ramp, lit top edges, the set's `O` outline; iron is the `silver` ramp). Each is sized to
the fixture block it stands on in the map (`src/content/interior-rooms.json` `builtins`): width
the block's width, height the block's rows plus up to one cell of overhang for tall things. The
shape pass follows, so nothing here is polished.

    smithy   forge 48x48, tool-rack-3 48x40, tool-rack-2 32x40, ore-bin-0/1 16x32, anvil 32x32,
             quench-tub 32x32, grinder 32x48, bar-rack 16x48
    hatter   hat-display-0/1 32x32, sewing-table 32x32, sewing-machine 16x32, dye-pots 16x32,
             hat-table 32x48, hat-bench 48x32
    inn      bar-front-left/-mid/-mid-b/-right 16x16, bottle-rack-0/1 48x40, inn-table-0/1 64x40,
             cask-stack 32x48
    sawmill  lumber-rack-0/1 48x48, lumber-rack-side 16x48, lumber-stack 32x32, saw-bench 64x48,
             mill-gear-top 32x48, mill-gear-base 32x32, log-rack-low 48x32, log-rack-tall 32x48

Existing PNGs in this folder are never touched; `export.py` packs these into the Brimmer sheets.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("bseed", os.path.join(HERE, "seed.py"))
bs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bs)
px, I, O, H, B, K = bs.px, bs.I, bs.O, bs.H, bs.B, bs.K


def S(n):
    return I("silver", n)  # iron and steel


def fill(a, x0, y0, x1, y1, c):
    a[y0:y1 + 1, x0:x1 + 1] = c


def disc(a, cx, cy, r, ramp, mid, line=O):
    """A lit disc, light from the upper left, outlined."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
                if d <= r and d > r - 1:
                    a[y, x] = line
                elif d <= r - 1:
                    t = ((x - cx) + (y - cy)) / (2 * r)
                    a[y, x] = ramp(mid + 1) if t < -0.25 else (ramp(mid - 1) if t > 0.3 else ramp(mid))


def obox(a, x0, y0, x1, y1, mid=3, ramp=H):
    """An outlined box with a lit top and left edge and a dark bottom and right edge."""
    a[y0:y1 + 1, x0:x1 + 1] = O
    a[y0 + 1:y1, x0 + 1:x1] = ramp(mid)
    a[y0 + 1, x0 + 1:x1] = ramp(mid + 2)
    a[y0 + 1:y1, x0 + 1] = ramp(mid + 1)
    a[y1 - 1, x0 + 1:x1] = ramp(mid - 1)
    a[y0 + 1:y1, x1 - 1] = ramp(mid - 1)


def boards(a, x0, y0, x1, y1, rng, step=5):
    """Horizontal board seams and a few grain flecks inside a box."""
    for y in range(y0 + step, y1, step):
        a[y, x0:x1 + 1] = H(2)
    for _ in range(max(2, (x1 - x0) // 6)):
        gx, gy = int(rng.integers(x0, x1)), int(rng.integers(y0, y1))
        a[gy, gx:min(x1 + 1, gx + int(rng.integers(2, 5)))] = H(3)


def legs(a, xs, y0, y1, w=3):
    for x in xs:
        a[y0:y1 + 1, x:x + w] = O
        a[y0:y1, x + 1:x + w - 1] = H(3)
        a[y0:y1, x + 1] = H(4)
        a[y1, x - 1:x + w + 1] = O


def trestle(a, x0, x1, y_top, y_foot, rng):
    """A worktable: lit top y_top.., apron, legs to y_foot."""
    obox(a, x0, y_top, x1, y_top + 5, 4)
    a[y_top + 5, x0 + 1:x1] = H(6)
    a[y_top + 6:y_top + 9, x0 + 1:x1] = H(3)
    a[y_top + 9, x0 + 1:x1] = O
    legs(a, (x0 + 1, x1 - 3), y_top + 9, y_foot)
    a[y_foot - 5, x0 + 4:x1 - 3] = H(2)


def hat(a, cx, yb, kind, col):
    """A hat standing on a block, brim row at yb (resting on the head): kinds top, cap, point, straw."""
    c3, c4, c2 = col(3), col(4), col(2)
    if kind == "top":
        a[yb - 8:yb, cx - 2:cx + 3] = O
        a[yb - 7:yb, cx - 1:cx + 2] = c3
        a[yb - 7:yb - 1, cx - 1] = c4
        a[yb - 3, cx - 1:cx + 2] = c2
        a[yb, cx - 4:cx + 5] = O
        a[yb, cx - 3:cx + 4] = c3
    elif kind == "cap":
        a[yb - 4:yb, cx - 3:cx + 4] = O
        a[yb - 3:yb, cx - 2:cx + 3] = c3
        a[yb - 3, cx - 2:cx + 1] = c4
        a[yb, cx - 1:cx + 6] = O
        a[yb, cx:cx + 5] = c2
    elif kind == "point":
        for i in range(8):
            w = 1 + i // 2
            a[yb - 8 + i, cx - w:cx + w + 1] = O
            a[yb - 8 + i, cx - w + 1:cx + w] = c3
        a[yb - 6:yb, cx - 1] = c4
        a[yb, cx - 4:cx + 5] = O
        a[yb, cx - 3:cx + 4] = c2
    else:  # straw, a wide low brim
        a[yb - 3:yb, cx - 2:cx + 3] = O
        a[yb - 2:yb, cx - 1:cx + 2] = I("thatch", 4)
        a[yb - 2, cx - 1:cx + 2] = I("thatch", 5)
        a[yb, cx - 5:cx + 6] = O
        a[yb, cx - 4:cx + 5] = I("thatch", 4)
        a[yb, cx - 4:cx - 1] = I("thatch", 5)
        a[yb - 1, cx - 2:cx + 3] = I("thatch", 4) if False else a[yb - 1, cx - 2:cx + 3]
        a[yb - 1, cx - 1:cx + 2] = col(3)


def head(a, cx, y_neck, y_top):
    """A wooden hat block (a head) from neck y_neck up to y_top, 5 wide, with a peg down."""
    a[y_neck:y_neck + 2, cx] = H(2)
    for y in range(y_top, y_neck):
        a[y, cx - 2:cx + 3] = O if y in (y_top,) else H(5)
        a[y, cx - 2] = O
        a[y, cx + 2] = O
        a[y, cx - 1] = H(6)
        a[y, cx + 1] = H(4)
    a[y_neck - 1, cx - 2:cx + 3] = O


HAT_COLS = [lambda s: I("cloth", s), lambda s: I("azure", s), lambda s: I("sage", s),
            lambda s: I("fruit", s), lambda s: I("wool", s), lambda s: I("gold", s)]
HAT_KINDS = ["top", "cap", "point", "straw"]


def hat_on_block(a, cx, y_base, rng, ci, ki):
    head(a, cx, y_base, y_base - 8)
    hat(a, cx, y_base - 6, HAT_KINDS[ki % 4], HAT_COLS[ci % 6])


# ---------------------------------------------------------------- smithy


def forge():
    a = np.zeros((48, 48), np.uint8)
    rng = np.random.default_rng(31)
    # flue
    fill(a, 19, 0, 28, 14, O)
    fill(a, 20, 0, 27, 14, K(3))
    fill(a, 20, 0, 21, 14, K(4))
    fill(a, 26, 0, 27, 14, K(2))
    for y in range(3, 14, 4):
        a[y, 20:28] = K(1)
    # hood, narrowing to the flue
    for i, y in enumerate(range(14, 30)):
        x0 = 19 - int(i * 0.9)
        x1 = 28 + int(i * 0.9)
        a[y, x0:x1 + 1] = O
        a[y, x0 + 1:x1] = K(3)
        a[y, x0 + 1:x0 + 3] = K(4)
        a[y, x1 - 2:x1] = K(2)
        if (y - 14) % 4 == 3:
            a[y, x0 + 1:x1] = K(1)
    # the cavity under the hood and the coal bed
    fill(a, 8, 29, 39, 36, O)
    fill(a, 9, 30, 38, 35, K(0))
    fill(a, 12, 33, 35, 35, I("fruit", 2))
    fill(a, 14, 34, 33, 35, I("amber", 3))
    fill(a, 18, 34, 29, 35, I("gold", 3))
    for _ in range(14):
        x, y = int(rng.integers(11, 36)), int(rng.integers(31, 35))
        a[y, x] = I("amber", 2) if rng.random() < 0.5 else I("gold", 4)
    # base: stone courses with a lit top
    fill(a, 3, 36, 44, 47, O)
    fill(a, 4, 37, 43, 46, K(2))
    a[37, 4:44] = K(4)
    for y in (41, 45):
        a[y, 4:44] = K(1)
    for y, off in ((38, 0), (42, 5)):
        for x in range(4 + off, 44, 10):
            a[y:y + 3, x] = K(1)
    a[46, 4:44] = O
    # pillars either side of the cavity
    for x0 in (3, 40):
        fill(a, x0, 18, x0 + 4, 36, O)
        fill(a, x0 + 1, 19, x0 + 3, 35, K(3))
    # a pair of tongs on a peg
    a[12:19, 4] = S(3)
    a[12, 5] = S(3)
    a[15:19, 6] = S(3)
    a[8:11, 36] = H(3)
    return a


def tool_rack(width):
    rng = np.random.default_rng(40 + width)
    a = np.zeros((40, width), np.uint8)
    obox(a, 0, 0, width - 1, 27, 3)
    for x in range(8, width - 2, 8):
        a[2:27, x] = H(2)
    kinds = ["hammer", "tongs", "pliers", "chisel", "hammer"]
    x = 4
    while x < width - 5:
        k = kinds[int(rng.integers(0, 5))]
        top = 5
        if k == "hammer":
            a[top + 1:top + 15, x + 1] = H(5)
            fill(a, x - 1, top, x + 3, top + 3, O)
            fill(a, x, top + 1, x + 2, top + 2, S(3))
            a[top + 1, x:x + 2] = S(5)
        elif k == "tongs":
            for i in range(14):
                a[top + i, x + (1 if i < 6 else (i - 5) // 2)] = O
                a[top + i, x + 2 - (1 if i < 6 else (i - 5) // 2) + 2] = S(3)
            a[top:top + 3, x + 1:x + 4] = S(4)
        elif k == "pliers":
            a[top + 2:top + 14, x:x + 2] = S(3)
            a[top + 2:top + 14, x + 2:x + 4] = O
            a[top + 12:top + 15, x + 1] = H(4)
        else:  # chisel
            a[top + 2:top + 8, x + 1] = S(5)
            a[top + 8:top + 15, x:x + 3] = H(4)
            a[top + 15, x:x + 3] = O
        x += 7 + int(rng.integers(0, 2))
    # the low bench below
    obox(a, 1, 28, width - 2, 32, 4)
    a[32, 2:width - 2] = H(6)
    a[33:36, 2:width - 2] = H(3)
    a[36, 2:width - 2] = O
    legs(a, (3, width - 6), 36, 39)
    for bx in range(5, width - 8, 9):
        fill(a, bx, 24, bx + 3, 27, S(2))  # a vice or block on the shelf edge
    return a


def ore_bin(coal):
    rng = np.random.default_rng(50 + coal)
    a = np.zeros((32, 16), np.uint8)
    for _ in range(26):  # the heap
        x, y = int(rng.integers(1, 14)), int(rng.integers(3, 11))
        if y < 6 and not 4 < x < 11:
            continue
        a[y:y + 2, x:x + 2] = K(1) if coal else I("roof", 2)
        a[y, x] = K(3) if coal else I("roof", 3)
    a[7:11, 1:15] = K(1) if coal else I("roof", 2)
    for x in range(1, 15):
        if rng.random() < 0.5:
            a[7, x] = K(3) if coal else I("amber", 2)
    obox(a, 0, 9, 15, 31, 3)
    a[11:13, 1:15] = H(2)
    for x in (4, 11):
        a[13:30, x] = H(2)
    a[18:20, 1:15] = S(3)  # iron bands
    a[25:27, 1:15] = S(3)
    a[18, 1:15] = S(4)
    a[25, 1:15] = S(4)
    a[31] = O
    return a


def anvil():
    a = np.zeros((32, 32), np.uint8)
    # the stump
    fill(a, 7, 18, 24, 31, O)
    fill(a, 8, 19, 23, 30, B(3))
    a[19:30, 8:10] = B(4)
    a[19:30, 21:23] = B(2)
    a[22, 11:20] = B(2)
    a[27, 10:19] = B(2)
    fill(a, 7, 16, 24, 19, O)
    fill(a, 8, 17, 23, 18, B(5))
    a[17, 8:20] = I("thatch", 5)
    # the anvil
    fill(a, 6, 6, 26, 9, O)  # face
    fill(a, 7, 7, 25, 8, S(4))
    a[7, 7:25] = S(5)
    for i in range(6):  # horn, left
        a[6 + i // 2, 1 + i:6] = O
    fill(a, 2, 7, 5, 8, S(3))
    a[7, 2:5] = S(4)
    fill(a, 24, 8, 29, 10, O)  # heel
    fill(a, 25, 9, 28, 9, S(2))
    fill(a, 10, 10, 21, 14, O)  # waist
    fill(a, 11, 10, 20, 13, S(2))
    a[10:14, 11] = S(3)
    fill(a, 8, 14, 23, 17, O)  # foot
    fill(a, 9, 15, 22, 16, S(1))
    a[15, 9:22] = S(3)
    a[1:5, 26] = I("gold", 4)  # a spark
    a[3, 25] = I("amber", 3)
    return a


def quench_tub():
    rng = np.random.default_rng(33)
    a = np.zeros((32, 32), np.uint8)
    fill(a, 3, 8, 28, 30, O)
    fill(a, 4, 12, 27, 29, H(3))
    for x in range(6, 27, 5):
        a[12:29, x] = H(2)
    a[12:29, 4:6] = H(4)
    # rim and the water
    fill(a, 3, 6, 28, 14, O)
    fill(a, 4, 7, 27, 13, H(5))
    fill(a, 6, 8, 25, 12, O)
    fill(a, 7, 9, 24, 12, I("water", 3))
    a[9, 7:25] = I("water", 4)
    for _ in range(6):
        x = int(rng.integers(8, 23))
        a[10 + (x % 2), x:x + 2] = I("water", 5)
    for y in (17, 25):  # iron hoops
        a[y:y + 2, 4:28] = S(3)
        a[y, 4:28] = S(4)
    a[30, 4:28] = O
    a[5:8, 20:22] = S(2)  # a dipper handle over the rim
    a[3:6, 21] = H(4)
    return a


def grinder():
    a = np.zeros((48, 32), np.uint8)
    rng = np.random.default_rng(34)
    for x0 in (3, 24):  # frame posts
        fill(a, x0, 6, x0 + 4, 32, O)
        fill(a, x0 + 1, 7, x0 + 3, 32, H(3))
        a[7:32, x0 + 1] = H(5)
    disc(a, 16, 18, 10, lambda s: K(max(0, min(4, s))), 3)
    disc(a, 16, 18, 2, S, 3)
    for ang in range(0, 360, 60):  # wear marks
        x = 16 + int(6 * np.cos(np.radians(ang)))
        y = 18 + int(6 * np.sin(np.radians(ang)))
        a[y, x] = K(2)
    fill(a, 27, 17, 31, 19, O)  # the crank
    a[18, 28:31] = S(4)
    a[19:24, 30:32] = O
    a[19:23, 30] = S(3)
    fill(a, 9, 27, 22, 30, O)  # water trough
    fill(a, 10, 28, 21, 29, I("water", 3))
    trestle(a, 1, 30, 30, 47, rng)
    return a


def bar_rack():
    rng = np.random.default_rng(35)
    a = np.zeros((48, 16), np.uint8)
    for x0 in (0, 13):
        fill(a, x0, 2, x0 + 2, 47, O)
        fill(a, x0 + 1, 3, x0 + 1, 46, H(4))
    for y0 in (4, 18, 32):
        for r in range(4):
            y = y0 + r * 3
            a[y:y + 2, 3:13] = O
            a[y, 3:13] = S(4 if r % 2 == 0 else 3)
            a[y + 1, 3:13] = S(2)
        a[y0 + 12:y0 + 14, 1:15] = H(5)
        a[y0 + 13, 1:15] = H(3)
    a[44:47, 1:15] = H(2)
    a[47] = O
    return a


# ---------------------------------------------------------------- hatter


def hat_display(v):
    rng = np.random.default_rng(60 + v)
    a = np.zeros((32, 32), np.uint8)
    trestle(a, 1, 30, 16, 31, rng)
    for i, cx in enumerate((6, 13, 20, 27)):
        hat_on_block(a, cx, 15, rng, i + 2 * v, i + v)
    return a


def sewing_table():
    rng = np.random.default_rng(61)
    a = np.zeros((32, 32), np.uint8)
    trestle(a, 1, 30, 14, 31, rng)
    a[19:22, 12:20] = O  # a drawer
    a[20, 13:19] = H(5)
    a[21, 15:17] = I("gold", 3)
    # a bolt of cloth, spools, shears, a hat in the making
    for i, col in enumerate((I("cloth", 3), I("azure", 3), I("fruit", 3))):
        fill(a, 3, 12 - i * 3, 11, 14 - i * 3, O)
        fill(a, 4, 13 - i * 3, 10, 13 - i * 3, col)
    for x, col in ((16, I("fruit", 3)), (18, I("sage", 3)), (20, I("gold", 3))):
        a[10:14, x:x + 2] = col
        a[10, x:x + 2] = I("cream", 3)
    a[8:13, 25] = S(4)  # shears
    a[8:13, 27] = S(4)
    a[12:14, 24:29] = H(4)
    return a


def sewing_machine():
    a = np.zeros((32, 16), np.uint8)
    obox(a, 0, 14, 15, 18, 4)
    a[18, 1:15] = H(6)
    # cast iron stand and treadle
    for x in (2, 12):
        a[19:31, x:x + 2] = O
        a[19:30, x] = S(2)
    fill(a, 1, 28, 14, 29, O)
    a[28, 2:14] = S(3)
    fill(a, 3, 23, 12, 24, O)
    a[23, 4:12] = S(2)
    # the machine head
    fill(a, 3, 7, 13, 13, O)
    fill(a, 4, 8, 12, 12, S(1))
    a[8, 4:13] = S(3)
    fill(a, 3, 4, 6, 8, O)
    fill(a, 4, 5, 5, 8, S(2))
    a[10:13, 12:15] = O
    a[11, 13] = S(5)
    a[2:5, 8] = I("fruit", 3)  # a thread spool on its pin
    a[2:4, 7:10] = I("fruit", 3)
    a[3:6, 4] = S(4)  # the needle
    fill(a, 12, 9, 15, 12, O)  # hand wheel
    a[10:12, 13:15] = I("gold", 3)
    return a


def dye_pots():
    a = np.zeros((32, 16), np.uint8)
    fill(a, 0, 26, 15, 31, O)  # a low stand
    fill(a, 1, 27, 14, 30, H(3))
    a[27, 1:15] = H(5)
    for x0, col in ((0, I("azure", 3)), (8, I("fruit", 3))):
        fill(a, x0, 12, x0 + 7, 26, O)
        fill(a, x0 + 1, 17, x0 + 6, 25, K(2))
        a[18:25, x0 + 1] = K(3)
        fill(a, x0, 11, x0 + 7, 15, O)
        fill(a, x0 + 1, 12, x0 + 6, 14, col)
        a[12, x0 + 1:x0 + 6] = I("cream", 2)
        a[26, x0 + 1:x0 + 7] = O
    a[1:12, 3] = H(4)  # a dye stick standing in the first pot
    a[0, 3] = H(3)
    a[8:11, 12:14] = I("fruit", 2)  # a dyed rag over the second
    return a


def hat_table():
    rng = np.random.default_rng(62)
    a = np.zeros((48, 32), np.uint8)
    trestle(a, 1, 30, 24, 47, rng)
    for i, cx in enumerate((7, 16, 25)):
        hat_on_block(a, cx, 23 - (i == 1) * 0, rng, i * 2 + 1, i + 1)
    return a


def hat_bench():
    rng = np.random.default_rng(63)
    a = np.zeros((32, 48), np.uint8)
    trestle(a, 1, 46, 17, 31, rng)
    for i, cx in enumerate((6, 14, 22, 30, 38)):
        hat_on_block(a, cx, 16, rng, i + 3, i + 2)
    return a


# ---------------------------------------------------------------- inn


def bar_front(kind):
    a = np.zeros((16, 16), np.uint8)
    # the counter's panelled skirt, then a kick board
    a[0:6, :] = H(3)
    a[0] = H(2)
    box = (2, 1, 13, 5) if kind != "mid-b" else (3, 1, 12, 5)
    a[box[1]:box[3] + 1, box[0]:box[2] + 1] = H(2)
    a[box[1] + 1:box[3], box[0] + 1:box[2]] = H(3)
    a[box[1] + 1, box[0] + 1:box[2]] = H(4)
    a[6:8, :] = H(2)
    a[7, :] = O
    # the brass foot rail on its posts
    posts = {"left": (2,), "right": (13,), "mid": (8,), "mid-b": (5, 11)}[kind]
    for x in posts:
        a[8:15, x:x + 2] = I("gold", 2)
        a[8:15, x] = I("gold", 3)
        a[14, x - 1:x + 3] = O
    x0 = 1 if kind == "left" else 0
    x1 = 14 if kind == "right" else 15
    a[9:11, x0:x1 + 1] = I("gold", 2)
    a[9, x0:x1 + 1] = I("gold", 4)
    a[11, x0:x1 + 1] = O
    a[8, x0:x1 + 1] = O
    return a


def bottle_rack(v):
    rng = np.random.default_rng(70 + v)
    a = np.zeros((40, 48), np.uint8)
    obox(a, 0, 0, 47, 39, 2)
    a[1:4, 1:47] = H(4)  # cornice
    a[3, 1:47] = H(6)
    cols = [I("needle", 3), I("amber", 3), I("fruit", 2), I("azure", 3), I("cream", 3), I("sage", 3)]
    for sy in (14, 26, 38):
        x = 3
        while x < 44:
            col = cols[int(rng.integers(0, len(cols)))]
            hh = int(rng.integers(7, 10))
            a[sy - hh + 3:sy, x:x + 3] = col
            a[sy - hh:sy - hh + 3, x + 1] = col
            a[sy - hh, x + 1] = I("cream", 2)
            a[sy - hh + 3:sy, x] = I("glass", 3)
            x += 4
        a[sy, 1:47] = H(5)
        a[sy + 1, 1:47] = O
    return a


def inn_table(v):
    rng = np.random.default_rng(80 + v)
    a = np.zeros((40, 64), np.uint8)
    # back bench, seat seen from above
    obox(a, 3, 5, 60, 11, 3)
    a[7, 4:60] = H(5)
    # the table
    obox(a, 1, 12, 62, 26, 4)
    a[13:15, 2:62] = H(6)
    boards(a, 2, 14, 61, 25, rng, 5)
    a[26, 1:63] = O
    a[27:30, 2:62] = H(3)  # apron
    a[30, 2:62] = O
    # tankards and a loaf
    for x in (12 + 20 * v, 30, 47 - 10 * v):
        fill(a, x, 14, x + 3, 19, O)
        fill(a, x + 1, 15, x + 2, 18, I("amber", 3))
        a[15, x + 1:x + 3] = I("cream", 3)
    fill(a, 22 + 10 * v, 17, 28 + 10 * v, 20, I("thatch", 4))
    # front bench
    obox(a, 3, 31, 60, 36, 3)
    a[33, 4:60] = H(5)
    for x in (6, 28, 54):
        legs(a, (x,), 36, 39)
    legs(a, (2, 59), 30, 39)
    return a


def cask_stack():
    a = np.zeros((48, 32), np.uint8)

    def cask(x0, y0, w, h):
        a[y0:y0 + h, x0:x0 + w] = O
        a[y0 + 1:y0 + h - 1, x0 + 1:x0 + w - 1] = H(3)
        a[y0, x0:x0 + 2] = 0  # round the ends
        a[y0, x0 + w - 2:x0 + w] = 0
        a[y0 + h - 1, x0:x0 + 2] = 0
        a[y0 + h - 1, x0 + w - 2:x0 + w] = 0
        a[y0 + 1, x0 + 2:x0 + w - 2] = H(5)
        for yy in range(y0 + 3, y0 + h - 2, 3):
            a[yy, x0 + 1:x0 + w - 1] = H(2)
        for hx in (x0 + 3, x0 + w - 4):  # hoops
            a[y0 + 1:y0 + h - 1, hx] = S(3)
            a[y0 + 1:y0 + h - 1, hx + 1] = S(2)
    cask(0, 33, 16, 15)
    cask(16, 33, 16, 15)
    cask(8, 18, 16, 15)
    cask(11, 5, 10, 13)
    for x, y in ((8, 40), (24, 40)):  # taps
        a[y:y + 2, x] = I("gold", 3)
        a[y + 2, x - 1:x + 2] = I("gold", 2)
    return a


# ---------------------------------------------------------------- sawmill


def lumber_rack(w, h, v):
    rng = np.random.default_rng(90 + v + w)
    a = np.zeros((h, w), np.uint8)
    top = 4 if h > 32 else 3
    for x0 in (0, w // 2 - 1, w - 3):  # posts
        if w == 16 and x0 == w // 2 - 1:
            continue
        fill(a, x0, 1, x0 + 2, h - 1, O)
        a[2:h - 1, x0 + 1] = H(4)
    y = h - 8
    while y > top + 3:
        x = 3
        x_end = w - 3
        while x < x_end:
            ln = int(rng.integers(9, 22)) if w > 16 else x_end - x
            e = min(x_end, x + ln)
            tone = int(rng.integers(3, 6))
            a[y:y + 3, x:e] = H(tone) if rng.random() > 0.15 else B(3)
            a[y, x:e] = H(min(7, tone + 1))
            a[y + 2, x:e] = H(2)
            a[y:y + 3, e - 1] = O
            x = e + 1
        a[y + 3, 3:w - 3] = O
        y -= 4
    fill(a, 0, h - 6, w - 1, h - 1, O)  # base beam
    a[h - 5:h - 1, 1:w - 1] = H(3)
    a[h - 5, 1:w - 1] = H(5)
    return a


def lumber_stack():
    rng = np.random.default_rng(95)
    a = np.zeros((32, 32), np.uint8)
    y = 21
    for r in range(5):
        a[y:y + 4, 1:31] = O
        a[y + 1:y + 3, 2:30] = H(int(rng.integers(3, 5)))
        a[y + 1, 2:30] = H(5)
        for x in (int(rng.integers(6, 12)), int(rng.integers(16, 24))):
            a[y + 1:y + 3, x] = H(2)
        y -= 4
    for x in (3, 25):  # sleepers
        fill(a, x, 24, x + 3, 30, O)
        a[25:30, x + 1:x + 3] = H(3)
    a[31, 2:30] = O
    return a


def log_stack(w, h, rows, v):
    rng = np.random.default_rng(100 + v)
    a = np.zeros((h, w), np.uint8)
    fill(a, 0, h - 6, w - 1, h - 1, O)  # base beam
    a[h - 5:h - 1, 1:w - 1] = H(3)
    a[h - 5, 1:w - 1] = H(5)
    r = 5
    d = 2 * r + 1
    per = (w - 6) // d
    for row in range(rows):
        n = per if row % 2 == 0 else per - 1
        x0 = 3 + (w - 6 - n * d) // 2
        cy = h - 7 - r - row * (d - 2)
        for i in range(n):
            cx = x0 + r + i * d
            disc(a, cx, cy, r, lambda s: B(max(0, min(6, s))), 3)
            for rr, c in ((3, I("thatch", 6)), (1, I("thatch", 4))):
                for yy in range(cy - rr, cy + rr + 1):
                    for xx in range(cx - rr, cx + rr + 1):
                        if (xx - cx) ** 2 + (yy - cy) ** 2 <= rr * rr:
                            a[yy, xx] = c
            a[cy, cx] = I("thatch", 2)
    for x0 in (0, w - 3):  # uprights
        fill(a, x0, h - 6 - rows * (d - 2) - 4, x0 + 2, h - 6, O)
        a[h - 6 - rows * (d - 2) - 3:h - 6, x0 + 1] = H(4)
    return a


def saw_bench():
    rng = np.random.default_rng(110)
    a = np.zeros((48, 64), np.uint8)
    # the carriage beam and trestles
    obox(a, 2, 31, 61, 36, 4)
    a[36, 3:61] = H(6)
    a[37:41, 3:61] = H(3)
    a[41, 3:61] = O
    boards(a, 3, 38, 60, 40, rng, 3)
    legs(a, (5, 55), 41, 47, 4)
    legs(a, (26, 34), 41, 47, 4)
    # the log on the carriage
    fill(a, 8, 23, 55, 32, O)
    a[24:32, 9:55] = B(3)
    a[24, 9:55] = B(5)
    a[25, 9:55] = B(4)
    a[30:32, 9:55] = B(2)
    for x in range(12, 54, 6):
        a[26:30, x] = B(2)
    disc(a, 10, 27, 5, lambda s: B(max(0, min(6, s))), 3)
    for rr, c in ((3, I("thatch", 4)), (1, I("thatch", 3))):
        for yy in range(27 - rr, 27 + rr + 1):
            for xx in range(10 - rr, 10 + rr + 1):
                if (xx - 10) ** 2 + (yy - 27) ** 2 <= rr * rr:
                    a[yy, xx] = c
    # the frame saw standing over it
    for x0 in (22, 38):
        fill(a, x0, 1, x0 + 3, 33, O)
        fill(a, x0 + 1, 2, x0 + 2, 32, H(3))
        a[2:32, x0 + 1] = H(5)
    fill(a, 22, 1, 41, 5, O)
    fill(a, 23, 2, 40, 4, H(4))
    a[2, 23:41] = H(6)
    for x in range(27, 38, 2):  # the blade, teeth down
        a[6:30, x] = S(4)
        a[30, x] = S(2)
    a[6:30, 27] = S(5)
    fill(a, 24, 10, 25, 12, I("gold", 3))  # pivots
    fill(a, 38, 10, 39, 12, I("gold", 3))
    for _ in range(40):  # sawdust
        x, y = int(rng.integers(14, 52)), int(rng.integers(43, 47))
        a[y, x] = I("thatch", 5) if rng.random() < 0.5 else I("thatch", 4)
    return a


def mill_gear_top():
    a = np.zeros((48, 32), np.uint8)
    fill(a, 0, 0, 31, 4, O)  # bearing beam
    fill(a, 1, 1, 30, 3, H(4))
    a[1, 1:31] = H(6)
    fill(a, 14, 5, 17, 47, O)  # drive shaft
    a[5:47, 15] = H(4)
    a[5:47, 16] = H(2)
    for y in (12, 40):
        a[y:y + 2, 13:19] = S(3)
    cog(a, 17, 28, 13)
    cog(a, 5, 14, 6)
    fill(a, 14, 26, 19, 31, O)
    a[27:31, 15:18] = H(2)
    return a


def cog(a, cx, cy, r):
    """A wooden cog wheel: body, spokes, a ring of square teeth."""
    n = max(8, int(r * 1.3))
    for i in range(n):
        ang = 2 * np.pi * i / n
        tx = int(round(cx + (r + 0.5) * np.cos(ang)))
        ty = int(round(cy + (r + 0.5) * np.sin(ang)))
        for dy in (0, 1):
            for dx in (0, 1):
                y, x = ty - 1 + dy, tx - 1 + dx
                if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
                    a[y, x] = O if (dx + dy) % 2 == 0 and False else H(4)
        if 0 <= ty - 2 < a.shape[0] and 0 <= tx - 2 < a.shape[1]:
            a[ty - 2, tx - 2:tx + 1] = a[ty - 2, tx - 2:tx + 1]
    disc(a, cx, cy, r, H, 4)
    disc(a, cx, cy, max(2, r - 3), H, 3)
    for k in range(4):
        ang = np.pi * k / 4 + 0.4
        for t in range(-(r - 3), r - 2):
            x = int(round(cx + t * np.cos(ang)))
            y = int(round(cy + t * np.sin(ang)))
            if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
                a[y, x] = H(4)
    disc(a, cx, cy, 2, S, 3)


def mill_gear_base():
    a = np.zeros((32, 32), np.uint8)
    fill(a, 14, 0, 17, 12, O)  # shaft continues down into the gear box
    a[0:12, 15] = H(4)
    a[0:12, 16] = H(2)
    cog(a, 16, 14, 9)
    obox(a, 0, 16, 31, 31, 3)
    a[18:20, 1:31] = H(2)
    fill(a, 12, 22, 19, 28, O)
    fill(a, 13, 23, 18, 27, H(2))
    a[24, 13:19] = S(3)
    a[16:18, 1:31] = H(5)
    return a


PIECES = {
    "forge": forge, "tool-rack-3": lambda: tool_rack(48), "tool-rack-2": lambda: tool_rack(32),
    "ore-bin-0": lambda: ore_bin(0), "ore-bin-1": lambda: ore_bin(1), "anvil": anvil,
    "quench-tub": quench_tub, "grinder": grinder, "bar-rack": bar_rack,
    "hat-display-0": lambda: hat_display(0), "hat-display-1": lambda: hat_display(1),
    "sewing-table": sewing_table, "sewing-machine": sewing_machine, "dye-pots": dye_pots,
    "hat-table": hat_table, "hat-bench": hat_bench,
    "bar-front-left": lambda: bar_front("left"), "bar-front-mid": lambda: bar_front("mid"),
    "bar-front-mid-b": lambda: bar_front("mid-b"), "bar-front-right": lambda: bar_front("right"),
    "bottle-rack-0": lambda: bottle_rack(0), "bottle-rack-1": lambda: bottle_rack(1),
    "inn-table-0": lambda: inn_table(0), "inn-table-1": lambda: inn_table(1), "cask-stack": cask_stack,
    "lumber-rack-0": lambda: lumber_rack(48, 48, 0), "lumber-rack-1": lambda: lumber_rack(48, 48, 1),
    "lumber-rack-side": lambda: lumber_rack(16, 48, 2), "lumber-stack": lumber_stack,
    "saw-bench": saw_bench, "mill-gear-top": mill_gear_top, "mill-gear-base": mill_gear_base,
    "log-rack-low": lambda: log_stack(48, 32, 2, 0), "log-rack-tall": lambda: log_stack(32, 48, 3, 1),
}
NAMES = list(PIECES)
# shape passed (V3c, 2026-12-14): the PNGs are the source, frozen against reseeding
SHAPED = {"forge", "tool-rack-3", "tool-rack-2", "ore-bin-0", "ore-bin-1", "anvil", "quench-tub", "grinder",
          "bar-rack", "bar-front-left", "bar-front-mid", "bar-front-mid-b", "bar-front-right", "bottle-rack-0",
          "bottle-rack-1", "inn-table-0", "inn-table-1", "cask-stack", "hat-display-0", "hat-display-1",
          "sewing-table", "sewing-machine", "dye-pots", "hat-table", "hat-bench", "lumber-rack-0",
          "lumber-rack-1", "lumber-rack-side", "lumber-stack", "saw-bench", "mill-gear-top", "mill-gear-base",
          "log-rack-low", "log-rack-tall"}


def load():
    """The pieces as drawn: every trade PNG in this folder, by name."""
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    there = [n for n in NAMES if os.path.exists(os.path.join(HERE, n + ".png"))]
    if there and "--force" not in sys.argv:
        sys.exit("%s: %d PNGs already exist and are the source now (use --force to reseed)"
                 % (os.path.basename(__file__), len(there)))
    todo = {n: fn for n, fn in PIECES.items() if n not in SHAPED}
    for n, fn in todo.items():
        px.write_indexed(fn(), os.path.join(HERE, n + ".png"))
    print(f"wrote {len(todo)} trade pictures to {os.path.relpath(HERE, bs.ROOT)} "
          f"({len(SHAPED)} shape passed pieces kept)")


if __name__ == "__main__":
    main()

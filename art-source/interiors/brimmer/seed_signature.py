"""P3a (note 136): the Brimmer household signature pieces, seed (structure pass).

    python3 art-source/interiors/brimmer/seed_signature.py            # first seed; refuses once PNGs exist
    python3 art-source/interiors/brimmer/seed_signature.py --force    # reseed the signature PNGs not shape passed

Each house gets its own hearth, seating and table (P3 furnishing, owner ruling 2026-12-14). Same oak
`H` ramp, the set's `O` outline, lit top and left edges, light from the top left as the approved
furniture; iron is the `silver` ramp, brick the `roof` ramp, hearth stone the `stone` ramp. A piece
stands on its block's lower rows and the taller ones rise against the wall. The P3b shape pass
follows, so nothing here is polished. Never overwrites an existing PNG without `--force`; once a name is
in `SHAPED` it is never redrawn.

    store    diner-table-l/r 64x32 (halves of one 8 by 2 table), diner-bench-0/1 64x16
    smithy   box-bed 32x48, forge-hearth 64x48
    hatter   work-stove 48x48, sketch-desk 32x32
    inn      inglenook 48x48, settle 16x32, kitchen-table 80x32
    sawmill  carved-hearth 80x48, trestle-table 64x32, turned-chair 16x32
    gardener staging-bench-0/1 32x32, cook-hearth 32x48
    retired  round-stove 32x48
    young    window-seat 32x32, floor-cushion 16x16, cook-range 32x48
    P3f2     settle-2 32x32, kitchen-bench-5 80x16, smithy-table/hatter-table/young-table/rag-runner 48x32

`export.py` packs these (`SIGNATURE`).
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


bh = _load("bhouse_p3a", "seed_household.py")
bt = bh.bt
bs = bt.bs
px, I, O, H, K = bs.px, bs.I, bs.O, bs.H, bs.K
fill, obox, legs, disc = bt.fill, bt.obox, bt.legs, bt.disc


def I(ramp, step):  # noqa: E743  the ramps differ in length: clamp to the lightest step that exists
    step = max(step, 0)
    while (ramp, step) not in px.INDEX_OF:
        step -= 1
    return px.INDEX_OF[(ramp, step)]


S = lambda s: I("silver", s)  # noqa: E731
BR = lambda s: I("roof", s)  # noqa: E731  brick
ST = lambda s: I("stone", s)  # noqa: E731
CL = lambda s: I("cream", s)  # noqa: E731


def new(w, h):
    return np.zeros((h, w), np.uint8)


def ell(a, cx, cy, rx, ry, ramp, mid, line=O):
    """A filled, outlined ellipse lit from the upper left."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            d = ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2
            if 0 <= y < a.shape[0] and 0 <= x < a.shape[1] and d <= 1:
                inner = ((x - cx) / (rx - .5)) ** 2 + ((y - cy) / max(ry - .5, .5)) ** 2
                t = ((x - cx) / rx + (y - cy) / max(ry, 1)) / 2
                a[y, x] = line if inner > 1 else (ramp(mid + 1) if t < -.25 else ramp(mid - 1) if t > .3 else ramp(mid))


def bricks(a, x0, y0, x1, y1, ramp=BR, mid=3, sooty=False):
    """Brick courses: mortar lines and staggered joints."""
    a[y0:y1 + 1, x0:x1 + 1] = ramp(mid)
    for i, y in enumerate(range(y0, y1 + 1, 4)):
        a[y, x0:x1 + 1] = ramp(mid - 1)
        for x in range(x0 + (i % 2) * 4, x1 + 1, 8):
            a[y:y + 4, x] = ramp(mid - 1)
    if sooty:
        a[y0:y1 + 1, x0:x1 + 1][::2, ::3] = I("stone", 2)


def logs(a, x0, x1, y):
    for x in range(x0, x1 - 3, 7):
        a[y - 3:y, x:x + 8] = O
        a[y - 2:y - 1, x + 1:x + 7] = H(3)
        a[y - 2, x + 1] = H(5)
    a[y - 1, x0:x1] = I("stone", 2)  # ash bed, unlit


def table_top(a, x0, x1, ytop, h_top=11, legs_at=None, foot=31, mid=4):
    obox(a, x0, ytop, x1, ytop + h_top, mid)
    a[ytop + 2:ytop + h_top - 1, x0 + 2:x1 - 1:1][::4] = H(mid + 1)  # scrub lines
    a[ytop + h_top, x0 + 1:x1] = H(6)
    a[ytop + h_top + 1:ytop + h_top + 4, x0 + 1:x1] = H(3)  # the apron
    a[ytop + h_top + 4, x0 + 1:x1] = O
    if legs_at:
        legs(a, legs_at, ytop + h_top + 4, foot)


def diner(side):
    a = new(128, 32)
    table_top(a, 0, 127, 6, 11, (4, 56, 70, 122), 31)
    for x in range(10, 120, 18):  # board seams run on across the join
        a[8:16, x] = H(3)
    full = a
    return full[:, :64].copy() if side == 0 else full[:, 64:].copy()


def bench(v):
    a = new(64, 16)
    obox(a, 0, 3, 63, 8, 3)
    a[8, 1:63] = H(6)
    a[9:11, 1:63] = H(2)
    a[11, 1:63] = O
    legs(a, (4, 56), 11, 15)
    if v == 0:  # a cushion
        obox(a, 18, 1, 42, 5, 3, ramp=lambda s: I("cloth", min(s, 5)))
        a[2, 20:40] = I("cloth", 5)
    else:  # a worn plank: dark hollows
        a[5:7, 10:20] = H(2)
        a[5, 30:46] = H(2)
        a[4:7, 52] = H(2)
    return a


def box_bed():
    a = new(32, 48)
    obox(a, 0, 2, 31, 47, 3)  # the panelled box
    a[3:12, 1:31] = H(2)  # headboard panel
    obox(a, 2, 4, 29, 11, 3)
    obox(a, 0, 2, 31, 6, 4)
    a[13:40, 2:30] = O  # the open box, seen from above
    a[14:40, 3:29] = I("wool", 3)  # quilt
    a[14:20, 3:29] = CL(5)  # pillow end
    a[14, 3:29] = CL(6)
    for y in range(24, 40, 4):
        a[y, 3:29] = I("wool", 4)
        a[y:y + 2, 3:29:4] = I("wool", 4)
    a[40:47, 1:31] = H(3)  # footboard
    for x0 in (3, 17):
        obox(a, x0, 41, x0 + 11, 46, 3)
    a[3:30, 22:31] = I("cloth", 3)  # curtain half drawn on the right
    a[3:30, 22] = O
    for x in range(24, 31, 3):
        a[4:30, x] = I("cloth", 2)
    a[3, 22:31] = I("gold", 3)
    return a


def forge_hearth():
    a = new(64, 48)
    a[0:8, 22:42] = O  # the chimney shared with the forge, rising
    bricks(a, 23, 0, 40, 8, mid=2, sooty=True)
    a[0:8, 22] = O
    a[0:8, 41] = O
    a[8, 6:58] = O
    for y in range(9, 48):  # the breast widens down
        x0 = max(2, 22 - (y - 8) * 2)
        x1 = min(61, 41 + (y - 8) * 2)
        a[y, x0 - 1:x1 + 2] = O
        bricks(a, x0, y, x1, y, mid=3, sooty=True)
    bricks(a, 2, 22, 61, 46, mid=3, sooty=True)
    a[21, 1:63] = O
    a[22, 2:62] = ST(4)  # stone mantel
    a[47, 0:64] = O
    a[22:47, 1] = O
    a[22:47, 62] = O
    a[27:47, 14:50] = O  # the firebox
    a[28:46, 15:49] = I("stone", 2)
    a[29:46, 15:17] = I("stone", 3)
    logs(a, 18, 46, 45)
    a[44, 16:48] = I("silver", 3)  # the grate
    a[23:27, 8:56][:, ::7] = I("stone", 3)
    a[8:30, 52] = S(3)  # the pot crane: post, arm, hanging chain and kettle
    a[8:10, 40:53] = S(3)
    a[10:22, 41] = S(2)
    ell(a, 41, 25, 5, 3, S, 3)
    a[22, 38:44] = S(5)
    a[26, 46:50] = S(3)  # spout
    return a


def work_stove():
    a = new(48, 48)
    a[0:27, 20:25] = O  # pipe
    a[0:26, 21:24] = S(3)
    a[0:26, 21] = S(5)
    a[12:15, 18:27] = O
    a[13, 19:26] = S(2)
    obox(a, 3, 26, 44, 43, 3, ramp=S)  # iron box
    a[27:31, 4:43] = S(5)
    a[31, 4:43] = S(2)
    a[34:41, 8:22] = O
    a[35:40, 9:21] = S(2)
    a[36, 10:20] = I("fruit", 2)  # embers glow, unlit
    a[34:41, 26:40] = O
    a[35:40, 27:39] = S(2)
    legs(a, (5, 38), 43, 47)
    for x in (8, 20, 30):  # irons warming on top
        a[20:27, x:x + 6] = O
        a[21:26, x + 1:x + 5] = S(4)
        a[21:23, x + 1:x + 3] = S(6)
        a[19, x + 4:x + 6] = O
    return a


def sketch_desk():
    a = new(32, 32)
    for i in range(14):  # slanted top
        a[10 + i, 0:20] = O if i in (0, 13) else H(4 + (1 if i < 3 else 0) - (1 if i > 10 else 0))
    a[10:24, 0] = O
    a[10:24, 19] = O
    a[12:20, 3:17] = CL(5)  # paper with scribbles
    for y in (14, 16, 18):
        a[y, 5:14] = CL(3)
    a[12:14, 10:16] = I("azure", 3)
    a[24:27, 1:19] = H(3)
    a[27, 1:19] = O
    legs(a, (2, 15), 27, 31)
    a[3:26, 22:24] = H(3)  # the small easel: legs and a board
    a[3:26, 22] = H(5)
    a[26:31, 21:30] = O
    a[26:30, 22:29] = H(3)
    obox(a, 21, 4, 29, 15, 3)
    a[6:13, 23:28] = CL(5)
    a[8:11, 24:27] = I("sage", 3)
    return a


def inglenook():
    a = new(48, 48)
    a[0:48, 0:48] = O
    for y in range(1, 47):  # rough stone surround
        for i, x in enumerate(range(1, 47, 6)):
            off = (y // 7 % 2) * 3
            a[y, 1:47] = ST(3)
            a[y, 1 + off::6][:8] = ST(2)
    for y in range(1, 47, 7):
        a[y, 1:47] = ST(2)
    a[1:47, 1:3] = ST(4)
    a[10:12, 0:48] = H(3)  # the oak lintel
    a[10, 0:48] = H(5)
    a[12, 0:48] = O
    a[13:47, 8:40] = O  # the deep opening
    a[14:46, 9:39] = I("stone", 2)
    a[14:16, 9:39] = I("stone", 3)
    a[14:30, 27:38] = O  # the bread oven in the back wall
    a[15:29, 28:37] = I("stone", 2)
    a[18:28, 29:36] = O
    logs(a, 11, 28, 45)
    a[14:22, 18] = S(2)  # chain and big pot
    ell(a, 18, 28, 7, 5, S, 3)
    a[22:24, 12:25] = S(5)
    return a


def settle():
    a = new(16, 32)
    obox(a, 3, 0, 12, 31, 3)  # high back seen side on
    a[2:24, 4] = H(5)
    a[22:30, 3:15] = O  # the seat, side on
    obox(a, 3, 22, 15, 26, 4)
    a[26:29, 4:15] = H(3)
    a[29, 4:15] = O
    legs(a, (4, 11), 28, 31)
    a[8:18, 6:11] = H(2)
    a[9:17, 7:10] = H(3)
    return a


def kitchen_table():
    a = new(80, 32)
    table_top(a, 0, 79, 6, 11, (4, 72), 31)
    for x in range(14, 76, 16):
        a[8:16, x] = H(3)
    for x in (10, 36):  # bowls
        ell(a, x + 4, 11, 5, 2, lambda s: I("azure", min(s, 5)), 3)
    ell(a, 56, 10, 6, 3, lambda s: I("thatch", min(s, 5)), 4)  # a loaf
    a[8, 53:57] = I("thatch", 6)
    return a


def carved_hearth():
    a = new(80, 48)
    a[8:48, 0:80] = O
    a[9:47, 1:79] = ST(3)
    for y in range(9, 47, 6):
        a[y, 1:79] = ST(2)
    a[9:47, 1:3] = ST(4)
    a[0:15, 4:76] = O  # the carved oak mantel
    a[1:14, 5:75] = H(4)
    a[1:3, 5:75] = H(6)
    a[1:14, 5:7] = H(5)
    a[12:14, 5:75] = H(2)
    for x in range(10, 36, 8):  # oak leaves
        a[5:10, x:x + 4] = H(2)
        a[4:9, x + 1:x + 3] = H(3)
        a[7, x:x + 6] = H(2)
    for x in range(48, 72, 8):
        a[5:10, x:x + 4] = H(2)
        a[4:9, x + 1:x + 3] = H(3)
        a[7, x - 2:x + 4] = H(2)
    ell(a, 40, 8, 6, 4, lambda s: H(max(s - 1, 2)), 3)  # the beaver tail, scaled
    for dy in range(-2, 4, 2):
        for dx in range(-5, 6, 3):
            a[8 + dy, 40 + dx] = H(2)
    a[3:5, 39:42] = H(2)
    a[15:47, 18:62] = O  # the firebox
    a[16:46, 19:61] = I("stone", 2)
    a[16:18, 19:61] = I("stone", 3)
    logs(a, 24, 56, 45)
    return a


def trestle_table():
    a = new(64, 32)
    table_top(a, 0, 63, 6, 10, None, 31, mid=3)
    for x0 in (7, 48):  # A frame trestles
        for i in range(12):
            a[18 + i, x0 + i // 3:x0 + i // 3 + 3] = O
            a[18 + i, x0 + i // 3 + 1] = H(3)
            a[18 + i, x0 + 9 - i // 3:x0 + 9 - i // 3 + 3] = O
            a[18 + i, x0 + 10 - i // 3] = H(3)
        a[30:32, x0 - 1:x0 + 13] = O
    a[24, 12:52] = O  # the stretcher
    a[23, 12:52] = H(4)
    return a


def turned_chair():
    a = new(16, 32)
    a[2:20, 3:5] = O  # the spindle back
    a[2:20, 11:13] = O
    for x in (5, 7, 9):
        a[5:19, x:x + 1] = H(4)
    a[2:5, 3:13] = O
    a[3, 4:12] = H(5)
    obox(a, 2, 19, 13, 24, 4)
    a[24:27, 3:13] = H(3)
    legs(a, (3, 10), 26, 31, 2)
    a[28, 4:12] = H(2)
    return a


def staging_bench(v):
    a = new(32, 32)
    a[14:31, 1:31] = O
    obox(a, 0, 14, 31, 17, 4)
    for i, y in enumerate((18, 23)):  # slatted shelf: two tiers
        a[y:y + 3, 1:31] = H(3)
        a[y + 2, 1:31] = O
        a[y, 1:31:3] = H(2)
    legs(a, (1, 27), 20, 31)
    a[18:31, 4:28] = 0
    a[18:21, 1:31] = H(3)
    a[20, 1:31] = O
    cols = [(0, 3, 5), (5, 2, 4), (7, 4, 4), (2, 3, 6)] if v else [(3, 4, 5), (6, 3, 4), (1, 3, 5), (4, 2, 6)]
    kinds = ((lambda s: I("sage", s)), (lambda s: I("fruit", s)), (lambda s: I("gold", s)), (lambda s: I("azure", s)))
    for i, x in enumerate(range(2, 29, 7)):
        k = kinds[(i + v * 2) % 4]
        a[8:14, x:x + 6] = O  # clay pot
        a[9:13, x + 1:x + 5] = BR(3)
        a[9:13, x + 1] = BR(4)
        a[7, x + 1:x + 5] = BR(5)
        a[3:8, x + 2:x + 4] = I("sage", 3)  # stem
        a[1:4, x:x + 6] = k(3) if i % 2 else I("sage", 4)
        a[1, x + 1:x + 5] = k(5)
    return a


def cook_hearth():
    a = new(32, 48)
    a[0:6, 11:21] = O  # chimney stub
    bricks(a, 12, 0, 19, 6, ramp=ST, mid=3, sooty=True)
    a[6:47, 1:31] = O
    a[7:46, 2:30] = ST(3)
    for y in range(7, 46, 6):
        a[y, 2:30] = ST(2)
    a[7:46, 2:4] = ST(4)
    a[20:21, 0:32] = O
    a[21:23, 0:32] = ST(5)  # the hob shelf
    a[22, 0:32] = ST(2)
    a[22:30, 2:30] = ST(3)
    ell(a, 9, 16, 6, 2, S, 3)  # a pan on the hob, handle out
    a[16, 14:21] = S(2)
    a[24:44, 8:24] = O  # the firebox
    a[25:43, 9:23] = I("stone", 2)
    logs(a, 10, 22, 42)
    a[46:48, 0:32] = O
    return a


def round_stove():
    a = new(32, 48)
    a[0:20, 15:18] = O  # the pipe
    a[0:18, 16] = S(5)
    a[0:18, 17] = S(3)
    ell(a, 16, 40, 15, 6, ST, 3)  # round hearth stone
    ell(a, 16, 38, 11, 4, ST, 4)
    ell(a, 16, 28, 9, 9, S, 3)  # pot belly
    a[18:22, 11:22] = O
    a[19:21, 12:21] = S(5)
    ell(a, 16, 18, 4, 2, S, 4)
    a[26:32, 13:19] = O  # little door, unlit
    a[27:31, 14:18] = S(2)
    a[27:29, 15] = I("fruit", 2)
    legs(a, (9, 20), 35, 38, 2)
    return a


def window_seat():
    a = new(32, 32)
    obox(a, 0, 8, 31, 31, 3)  # the box seat in the nook
    a[24:31, 1:31] = H(3)
    a[24, 1:31] = O
    a[9:24, 1:31] = O
    a[10:23, 2:30] = I("cloth", 3)  # cushion
    a[10:13, 2:30] = I("cloth", 5)
    a[10:23, 2:4] = I("cloth", 4)
    for x in (10, 16, 22):
        a[12:22, x] = I("cloth", 2)
    a[14:30, 18:29] = O  # a throw thrown over one end
    a[15:29, 19:28] = I("wool", 3)
    a[15:29, 19:21] = I("wool", 5)
    a[28, 19:28] = I("gold", 3)
    for x in range(20, 28, 2):
        a[29, x] = I("gold", 3)
    return a


def floor_cushion():
    a = new(16, 16)
    ell(a, 8, 10, 6, 3, lambda s: I("azure", min(s, 5)), 3)
    ell(a, 8, 6, 5, 3, lambda s: I("fruit", min(s, 5)), 3)
    a[3, 7:9] = I("gold", 4)
    return a


def cook_range():
    a = new(32, 48)
    a[1:5, 2:30] = H(3)  # the hanging rail, pans and a ladle
    a[0:2, 2:30] = O
    for x, r in ((6, 4), (17, 5)):
        a[2:8, x] = S(2)
        ell(a, x, 12, r, 3, S, 3)
    a[2:14, 26] = S(3)
    ell(a, 26, 14, 2, 2, S, 4)
    obox(a, 0, 22, 31, 47, 3, ramp=S)  # the range block
    a[23:28, 1:31] = S(5)
    for x in (9, 22):  # hotplates
        ell(a, x, 25, 4, 1, S, 2)
    a[28:30, 1:31] = S(2)
    obox(a, 3, 31, 28, 44, 3, ramp=S)  # oven door
    a[34:41, 6:25] = S(2)
    a[35:40, 7:24] = S(3)
    a[32:33, 8:24] = H(4)  # towel rail
    a[36:38, 26] = I("gold", 3)
    a[44:48, 1:31] = O
    return a


# ---- P3f2 (note 136): six new pieces, structure pass ------------------------------------------------
def HC(s):
    return I("siding", s)  # oak, clamped


def WI(s):
    return I("cloth", s)  # the wine ramp


def top_planks(a, x0, x1, y0, y1, mid, ramp=HC, seam=2, every=16, off=10):
    """Lengthwise plank lines on a table top, with a few butt joints."""
    for y in range(y0 + 3, y1 - 1, 3):
        a[y, x0 + 2:x1 - 1] = ramp(mid - 1)
    for x in range(x0 + off, x1 - 2, every):
        a[y0 + 2:y1 - 1, x] = ramp(mid - seam)


def settle2():
    a = new(32, 32)
    obox(a, 0, 0, 31, 12, 3)  # the high panelled back, seen from the front
    a[1:12, 1:31][1] = HC(6)
    for x0 in (4, 17):
        a[3:11, x0:x0 + 11] = O
        a[4:10, x0 + 1:x0 + 10] = HC(2)
        a[4:10, x0 + 1] = HC(3)
        a[4, x0 + 1:x0 + 10] = HC(3)
    for x0 in (0, 27):  # arms at both ends, running front to back
        obox(a, x0, 8, x0 + 4, 27, 3)
        a[9, x0 + 1:x0 + 4] = HC(6)
    obox(a, 5, 13, 26, 23, 3, ramp=lambda s: I("cloth", min(s, 5)))  # the seat, from above
    a[14, 6:26] = WI(5)
    a[18, 7:25:3] = WI(2)  # a worn dip
    a[15:23, 15] = WI(2)  # the join of the two cushions
    a[24, 5:27] = HC(6)  # the front rail, lit
    a[25:28, 5:27] = HC(3)
    a[28, 5:27] = O
    legs(a, (1, 27), 27, 31)
    return a


def kitchen_bench5():
    a = new(80, 16)
    obox(a, 0, 3, 79, 8, 4)
    a[5, 2:78:1][::3] = HC(5)  # scrub lines
    a[8, 1:79] = HC(6)
    a[9:11, 1:79] = HC(3)
    a[11, 1:79] = O
    for x in range(14, 78, 16):
        a[4:8, x] = HC(2)
    legs(a, (4, 38, 72), 11, 15)
    return a


def smithy_table():
    a = new(48, 32)
    obox(a, 0, 6, 47, 18, 2)  # thick planks, dark oak
    top_planks(a, 0, 47, 6, 18, 2, seam=1, every=12, off=8)
    for x in (8, 38):  # iron straps with rivets
        a[7:18, x:x + 3] = O
        a[8:17, x + 1] = S(3)
        a[8:17, x + 2] = S(2)
        a[9:17:3, x + 1] = S(5)
    a[18, 1:47] = HC(4)
    a[19:23, 1:47] = HC(1)  # the deep apron
    a[19:23, 8:11] = S(2)
    a[19:23, 38:41] = S(2)
    a[23, 1:47] = O
    legs(a, (2, 42), 23, 31, w=5)
    a[24:31, 3:6] = HC(2)
    a[24:31, 43:46] = HC(2)
    a[10:12, 16:30] = O  # tongs laid across
    a[10, 17:29] = S(4)
    a[11, 17:29] = S(2)
    a[9, 28:31] = S(3)
    ell(a, 35, 12, 2, 2, lambda s: I("cream", min(s, 4)), 3)  # a mug
    a[11:13, 37:39] = O
    return a


def hatter_table():
    a = new(48, 32)
    obox(a, 0, 6, 47, 17, 5, ramp=HC)  # lighter wood
    top_planks(a, 0, 47, 6, 17, 5, seam=1, every=14, off=6)
    a[8:16, 6:42] = O  # the cloth runner, wine with cream edges and fringe
    a[9:15, 7:41] = WI(3)
    a[9, 7:41] = WI(4)
    a[9:15, 7] = WI(4)
    a[10, 8:40:2] = CL(4)
    a[13, 8:40:2] = CL(4)
    a[9:15, 3:6] = CL(3)
    a[9:15:2, 3:5] = CL(2)
    a[9:15, 42:45] = CL(3)
    a[10:15:2, 43:45] = CL(2)
    ell(a, 21, 11, 4, 2, lambda s: I("cream", min(s, 4)), 3)  # teapot body
    a[8:10, 20:23] = CL(4)
    a[10, 25:27] = CL(2)  # spout
    a[10:12, 16:18] = CL(2)  # handle
    a[11, 30:36] = I("blossom", 1)  # a ribbon, and pins
    a[12, 33:37] = I("blossom", 0)
    a[10, 37] = S(5)
    a[12, 38] = S(5)
    a[17, 1:47] = HC(7)
    a[18:22, 1:47] = HC(4)
    a[22, 1:47] = O
    legs(a, (3, 42), 22, 31)
    return a


def young_table():
    a = new(48, 32)
    pine = lambda s: I("thatch", min(s, 7))  # noqa: E731  plain pale pine
    obox(a, 0, 6, 47, 17, 5, ramp=pine)
    top_planks(a, 0, 47, 6, 17, 5, ramp=pine, seam=1, every=15, off=9)
    a[9, 20:24] = pine(3)  # scuffs and a ring stain
    a[14, 8:13] = pine(3)
    a[13, 29:35] = pine(3)
    ell(a, 11, 11, 4, 2, lambda s: I("azure", min(s, 4)), 3)  # a bowl
    ell(a, 24, 11, 2, 2, lambda s: I("cream", min(s, 4)), 3)  # a cup
    a[10:13, 27] = O
    a[9:11, 31:40] = CL(4)  # the child's drawing, with scribbles
    a[8, 31:40] = O
    a[11, 31:40] = O
    a[9, 32:35] = I("fruit", 3)
    a[10, 35:38] = I("azure", 3)
    a[13, 38:42:2] = H(6)  # crumbs
    a[15, 17:21:2] = H(6)
    a[17, 1:47] = pine(7)
    a[18:22, 1:47] = pine(3)
    a[22, 1:47] = O
    legs(a, (3, 42), 22, 31)
    return a


def rag_runner():
    a = new(48, 32)
    cols = [(WI(2), WI(3)), (CL(3), CL(4)), (WI(2), WI(3)), (I("sage", 2), I("sage", 3)), (WI(2), WI(3)),
            (CL(3), CL(4))]
    body = np.zeros((32, 48), bool)
    for y in range(4, 28):
        for x in range(4, 44):
            dx = max(11 - x, x - 36, 0)  # a rounded rectangle, corner radius 7
            dy = max(11 - y, y - 20, 0)
            if dx * dx + dy * dy <= 7.5 ** 2:
                body[y, x] = True
    a[:] = 0
    for y in range(32):
        for x in range(48):
            if body[y, x]:
                band = ((x - 4) // 4) % len(cols)
                pair = cols[band]
                a[y, x] = pair[1] if (y + x // 2) % 3 else pair[0]  # the woven weft
    edge = body & ~(np.roll(body, 1, 0) & np.roll(body, -1, 0) & np.roll(body, 1, 1) & np.roll(body, -1, 1))
    a[edge] = O
    for y in range(10, 22, 2):  # fringe on the short ends
        a[y, 1:4] = CL(3)
        a[y, 0] = CL(2)
        a[y, 44:47] = CL(3)
        a[y, 47] = CL(2)
    return a


PIECES = {
    "diner-table-l": lambda: diner(0), "diner-table-r": lambda: diner(1),
    "diner-bench-0": lambda: bench(0), "diner-bench-1": lambda: bench(1),
    "box-bed": box_bed, "forge-hearth": forge_hearth, "work-stove": work_stove, "sketch-desk": sketch_desk,
    "inglenook": inglenook, "settle": settle, "kitchen-table": kitchen_table,
    "carved-hearth": carved_hearth, "trestle-table": trestle_table, "turned-chair": turned_chair,
    "staging-bench-0": lambda: staging_bench(0), "staging-bench-1": lambda: staging_bench(1),
    "cook-hearth": cook_hearth, "round-stove": round_stove, "window-seat": window_seat,
    "floor-cushion": floor_cushion, "cook-range": cook_range,
    "settle-2": settle2, "kitchen-bench-5": kitchen_bench5, "smithy-table": smithy_table,
    "hatter-table": hatter_table, "young-table": young_table, "rag-runner": rag_runner,
}
NAMES = list(PIECES)
SHAPED = {"forge-hearth", "work-stove", "inglenook", "carved-hearth", "cook-hearth", "round-stove",
          "cook-range", "box-bed",  # P3b1
          "diner-table-l", "diner-table-r", "diner-bench-0", "diner-bench-1", "sketch-desk", "settle",
          "kitchen-table", "trestle-table", "turned-chair", "staging-bench-0", "staging-bench-1",
          "window-seat", "floor-cushion",  # P3b2: all 21 shape passed
          "settle-2", "kitchen-bench-5", "smithy-table", "hatter-table", "young-table", "rag-runner"}  # P3f3


def load():
    """The pieces as drawn: every signature PNG in this folder, by name."""
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    there = [n for n in NAMES if os.path.exists(os.path.join(HERE, n + ".png"))]
    if "--force" not in sys.argv:  # P3f2: without --force only the pictures that do not exist yet are seeded
        todo = {n: fn for n, fn in PIECES.items() if n not in there}
        if not todo:
            sys.exit("%s: %d PNGs already exist and are the source now (use --force to reseed)"
                     % (os.path.basename(__file__), len(there)))
    else:
        todo = {n: fn for n, fn in PIECES.items() if n not in SHAPED}
    for n, fn in todo.items():
        px.write_indexed(fn(), os.path.join(HERE, n + ".png"))
    print(f"wrote {len(todo)} signature pictures to {os.path.relpath(HERE, bs.ROOT)} "
          f"({len(SHAPED)} shape passed pieces kept)")


if __name__ == "__main__":
    main()

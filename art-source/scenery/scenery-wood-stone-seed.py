"""Seeds the wild areas' dead wood, stones and the giant oak (note 147, package A3a).

    python3 art-source/scenery/scenery-wood-stone-seed.py <folder>
"""
import random

import numpy as np
from scenery_lib import (c, crack, crown, curve, foot, frond, grid, h2, moss_top, mossy, new, noise, outline,
                         over, px, save, snow, stone, tufts, wood, wrap_outline)

SEED = 2470
CAP_L = grid("""
...000...
.00112w0.
0112w1110
01w111w10
000000000
..mmmmm..
...nMm...
...nMm...
..nnMm...
""", {"0": ("roof", 0), "1": ("roof", 2), "2": ("roof", 3), "w": ("linen", 4), "n": ("linen", 4),
      "m": ("linen", 1), "M": ("linen", 3)})
HONEY = grid("""
..aa...
.abca..
abcbba.
.ddddbb
..ed.abc
..ed.dda
..ed.ed.
""", {"a": ("amber", 1), "b": ("amber", 2), "c": ("amber", 4), "d": ("cream", 1), "e": ("cream", 3)})
SHELF = grid("""
.eee.
effed
.ddd.
""", {"e": ("cream", 3), "f": ("cream", 4), "d": ("cream", 1)})


def three(name, draw):
    """The spring and summer picture and its fall and winter siblings."""
    save(name, draw("green"))
    save(name + "-fall", draw("fall"))
    save(name + "-winter", draw("winter"))


def log_lying(w, h, x0, x1, y0, y1, r0, r1, seed, sag=1.0, fiss=2.2):
    """A round log from a broken near end at the left to a thinner end: flat bands of tone
    from the lit back to the dark belly, long bark splits, no grain noise."""
    pic = new(w, h)
    n = noise(w, h, 6, seed)
    top = np.zeros(w, int)
    for x in range(int(x0), int(x1) + 1):
        t = (x - x0) / (x1 - x0)
        cy = y0 + (y1 - y0) * t + sag * np.sin(t * np.pi)
        r = r0 + (r1 - r0) * t + 0.7 * (n[2, x] - 0.5) - max(0, x - x1 + 2) * 1.2
        a, b = int(round(cy - r)), int(round(cy + r))
        top[x] = a
        for y in range(a, b + 1):
            if not 0 <= y < h:
                continue
            v = (y - a) / max(1, b - a) + 0.12 * (n[y, x] - 0.5)
            s = 4 if v < 0.24 else 3 if v < 0.5 else 2 if v < 0.78 else 1
            pic[y, x] = c("bark", s)
        # bark splits: short dark runs along the log
        for k, f in enumerate((0.34, 0.55, 0.72)):
            y = int(round(a + (b - a) * (f + 0.05 * np.sin(x / 5 + k))))
            if h2((x + 5 * k) // 7, k, seed) > 0.45 and 0 <= y < h:
                pic[y, x] = c("bark", 1 if k < 2 else 0)
    return pic, top


def broken_end(pic, cx, cy, rx, ry, seed):
    """The near end: a splintered pale rim around a rotten hollow."""
    h, w = pic.shape
    for y in range(h):
        for x in range(w):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = np.hypot(u, v)
            jag = 0.16 * (h2(y, 1, seed) - 0.5)
            if d < 1 + jag:
                if d < 0.62:
                    pic[y, x] = c("bark", 0 if v < 0.25 or u > 0 else 1)
                else:
                    pic[y, x] = c("bark", 6 if v < 0 and u < 0.4 else 5 if v < 0.45 else 4)
                if d >= 0.88 + jag:
                    pic[y, x] = c("bark", 0)
    return pic


# ---------------------------------------------------------------- 3. dead wood
def side_log(kind):
    pic, _ = log_lying(64, 32, 8, 61, 17, 19, 8.6, 6.2, 5)
    stub, _, _ = wood(64, 32, [(((44, 14), (47, 8), (50, 2)), 2.4, 1.4), (((27, 12), (25, 8), (21, 5)), 1.8, 1.0)], 4)
    pic = over(stub, pic)
    # the far end: broken in splinters
    for y in range(32):
        cut = 58 + int(4 * h2(y // 2, 3, 9))
        pic[y, cut:] = 0
    broken_end(pic, 8.5, 17.5, 7, 9, 3)
    outline(pic)
    if kind != "winter":
        moss_top(pic, 7, 31, where=lambda x, y: 14 < x < 40 and y > 5, kind=kind)
        moss_top(pic, 4, 33, where=lambda x, y: 40 <= x < 57 and y > 9, kind=kind)
        over(pic, SHELF, 47, 17)
        over(pic, SHELF, 51, 20)
    else:
        moss_top(pic, 8, 31, where=lambda x, y: 16 < x < 36 and y > 5, kind=kind)
        pic = snow(pic, 4, 6, where=lambda x, y: x > 3)
    ribs = new(64, 32)
    if kind != "winter":
        for tx, ty, ax in ((17, 16, 21), (30, 16, 27), (12, 25, 18), (36, 25, 30)):
            frond(ribs, ((24, 30), (ax, 13), (tx, ty)), 1.5, 2.8, (0, 3, 4, 5))
        wrap_outline(ribs, c("leaf", 0))
    over(pic, ribs)
    tufts(pic, [(3, 13), (30, 40), (46, 58)], 2, tall=5)
    return foot(pic)


three("log-side", side_log)


def away_log(kind):
    """A log lying away from the viewer: its cut end faces us, the trunk runs up the picture."""
    w, h = 32, 56
    pic = new(w, h)
    n = noise(w, h, 7, 12)
    for y in range(3, 44):
        t = (y - 3) / 41
        cx, r = 19 - 3.5 * t, 6.6 + 3.6 * t
        a, b = int(round(cx - r)), int(round(cx + r))
        for x in range(a, b + 1):
            u = (x + 0.5 - cx) / r + 0.14 * (n[y, x] - 0.5)
            s = 3 if u < -0.62 else 4 if u < -0.1 else 3 if u < 0.32 else 2 if u < 0.72 else 1
            pic[y, x] = c("bark", s)
        for k, f in enumerate((-0.45, 0.12, 0.5)):
            x = int(round(cx + r * (f + 0.06 * np.sin(y / 4 + 2 * k))))
            if h2((y + 6 * k) // 8, k, 5) > 0.4:
                pic[y, x] = c("bark", 1 if k else 2)
    # far end in splinters
    for x in range(w):
        pic[:3 + int(5 * h2(x // 2, 8, 2)), x] = 0
    stub, _, _ = wood(w, h, [(((23, 22), (27, 18), (29, 11)), 2.4, 1.2)], 9)
    pic = over(stub, pic)
    outline(pic)
    # the sawn-free end: rings on a broken face, a rotten heart
    face = new(w, h)
    for y in range(h):
        for x in range(w):
            u, v = (x + 0.5 - 15.5) / 10.6, (y + 0.5 - 45) / 8.6
            d = np.hypot(u, v)
            if d < 1:
                face[y, x] = c("bark", 0 if d > 0.9 else 3 if d > 0.78 else
                               6 if d > 0.6 and u + v < 0.2 else 5 if d > 0.6 else
                               4 if d > 0.5 else 5 if d > 0.36 else 1 if v > -0.1 else 0)
    over(pic, face)
    if kind != "winter":
        for y in range(8, 38):
            for x in range(w):
                t = (y - 3) / 41
                cx, r = 19 - 3.5 * t, 6.6 + 3.6 * t
                u = (x + 0.5 - cx) / r
                lim = 0.05 + 0.5 * (n[y, (x * 0 + 9)] - 0.4) + 0.25 * np.sin(y / 3.2)
                if pic[y, x] and -0.96 < u < lim and px.STEP_OF[pic[y, x]] > 0:
                    pic[y, x] = mossy(kind, 3 if u < -0.6 else 4 if u < lim - 0.35 else 3
                                      if u < lim - 0.14 else 1)
                    if h2(x // 2, y // 2, 4) > 0.86 and u < lim - 0.35:
                        pic[y, x] = mossy(kind, 5)
        over(pic, HONEY, 18, 29)
    else:
        for y in range(5, 38):
            t = (y - 3) / 41
            cx, r = 19 - 3.5 * t, 6.6 + 3.6 * t
            for x in range(w):
                u = (x + 0.5 - cx) / r
                lim = 0.25 + 0.9 * (n[y, 9] - 0.5) + 0.2 * np.sin(y / 2.6)
                if pic[y, x] and px.RAMP_OF[pic[y, x]] == "bark" and px.STEP_OF[pic[y, x]] and -0.8 < u < lim:
                    pic[y, x] = c("lawn", 7 if u < lim - 0.16 else 1)
    tufts(pic, [(4, 12), (17, 27)], 4, tall=5)
    return foot(pic)


three("log-away", away_log)


def snag(kind):
    """A dead standing trunk, its top snapped off, two stubs and a woodpecker's hole."""
    w, h = 32, 64
    pic, part, side = wood(w, h, [
        (((18, 34), (24, 30), (27, 20)), 2.6, 1.5), (((15, 26), (9, 24), (6, 15)), 2.3, 1.2),
        (((16, 62), (14, 40), (17, 6)), 6.6, 4.6, 3.4),
        (((13, 57), (8, 60), (3, 64)), 3.2, 1.4), (((20, 58), (24, 60), (29, 64)), 3.0, 1.3)],
        SEED + 6, ramp="paint", fiss=2.6, mid=2.7)
    for x in range(w):  # the snapped top: long splinters, higher on the left
        cut = [13, 11, 7, 4, 6, 3, 8, 5, 9, 12, 14, 13][min(11, max(0, x - 11))]
        if 11 <= x <= 22:
            pic[:cut, x] = 0
    outline(pic)
    for x, y in ((15, 9), (16, 10), (18, 11), (14, 12), (17, 13), (15, 13)):  # pale broken wood
        if pic[y, x]:
            pic[y, x] = c("bark", 6)
            pic[y + 1, x] = c("bark", 5)
    hole = grid("""
.111.
10001
10001
10002
.222.
""", {"0": ("paint", 0), "1": ("paint", 1), "2": ("paint", 5)})
    over(pic, hole, 14, 22)
    if kind != "winter":
        over(pic, SHELF, 19, 40)
        over(pic, SHELF, 18, 45)
        moss_top(pic, 5, 9, where=lambda x, y: y > 54, kind=kind)
        for y in range(47, 62):
            for x in range(8, 15):
                if pic[y, x] and px.STEP_OF[pic[y, x]] > 0 and (x - 8) < (y - 46) * 0.45 + 2 * h2(y // 2, 1, 7):
                    pic[y, x] = mossy(kind, 3 if h2(x // 2, y // 2, 1) > 0.35 else 2)
    else:
        pic = snow(pic, 3, 7, least=3)
    tufts(pic, [(5, 13), (18, 27)], 8, tall=5)
    return foot(pic)


three("dead-trunk", snag)


def old_stump(kind):
    """An old wide stump, rotted open: a jagged low rim round a dark heart, under moss."""
    w, h = 34, 24
    pic, _, _ = wood(w, h, [(((9, 16), (4, 19), (0, 24)), 3.4, 1.4), (((25, 16), (30, 19), (34, 24)), 3.4, 1.4),
                            (((14, 18), (12, 21), (10, 25)), 3.0, 2.0), (((21, 18), (22, 21), (24, 25)), 3.0, 2.0)],
                     SEED + 9, fiss=2)
    n = noise(w, h, 5, 4)
    cx, cy, rx, ry = 17, 8, 11.5, 5
    for y in range(h):
        for x in range(w):
            u = (x + 0.5 - cx) / (rx + 0.10 * max(0, y - cy))
            d = np.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if abs(u) < 1 and cy <= y < 21:      # the wall, in flutes
                v = u + 0.25 * (n[y, x] - 0.5)
                pic[y, x] = c("bark", 4 if v < -0.35 else 3 if v < 0.2 else 2 if v < 0.65 else 1)
                if x in (9, 14, 20, 25) and y > 12 + x % 3:
                    pic[y, x] = c("bark", 1)
            if d < 1:                            # the worn top round a rotten heart
                e = np.hypot((x + 0.5 - 18.5) / 6.6, (y + 0.5 - 8.3) / 2.9)
                pic[y, x] = c("bark", 0 if e < 0.75 else 1 if e < 1 else 6 if d > 0.84 and x + y < 25 else 5
                              if d > 0.62 else 4)
    outline(pic)
    if kind != "winter":
        for x in range(5, 19):                   # a moss cushion spilling over the rim
            top = 3 + int(round(((x - 11) / 5.5) ** 2 * 1.6))
            deep = [4, 6, 9, 13, 11, 7, 6, 9, 11, 7, 4, 5, 3, 1][x - 5]
            for k in range(deep):
                if pic[top + k, x]:
                    lit = 4 if k < 4 and x < 15 else 3 if k < deep - 2 else 1
                    pic[top + k, x] = mossy(kind, 5 if lit == 4 and h2(x // 2, k // 2, 6) > 0.7 else lit)
        moss_top(pic, 4, 12, where=lambda x, y: x > 26, kind=kind)
        over(pic, HONEY, 24, 13)
    else:
        pic = snow(pic, 4, 5)
    tufts(pic, [(4, 12), (20, 30)], 6, tall=4)
    return foot(pic)


three("old-stump", old_stump)


def roots(kind):
    """A blown down tree's foot: the short trunk lies to the right, the torn plate of earth and
    roots stands up at the left."""
    w, h = 48, 36
    pic, _ = log_lying(w, h, 14, 45, 21, 25, 6.6, 5.2, 21, sag=0)
    for y in range(h):              # the far end broke off in splinters
        pic[y, 42 + int(4 * h2(y // 2, 3, 5)):] = 0
    outline(pic)
    if kind != "winter":
        moss_top(pic, 5, 14, where=lambda x, y: 20 < x < 40, kind=kind)
    back, _, _ = wood(w, h, [
        (((14, 10), (19, 6), (22, 1)), 2.2, 0.9), (((12, 7), (10, 3), (13, 1)), 2.0, 0.9),
        (((8, 9), (3, 8), (2, 3)), 2.2, 0.9), (((14, 28), (20, 30), (24, 35)), 2.6, 1.2)],
        SEED + 12, fiss=1.4)
    outline(back)
    over(pic, back)
    n = noise(w, h, 4, 21)
    plate = new(w, h)
    for y in range(h):
        for x in range(w):
            u, v = (x + 0.5 - 11.5) / 8.4, (y + 0.5 - 18.5) / 14
            d = np.hypot(u, v) + 0.24 * (n[y, x] - 0.5)
            if d < 1:
                t = 3.6 - 1.0 * u - 1.5 * v + 1.6 * (n[y, x] - 0.5)
                plate[y, x] = c("soil", max(1, min(4, int(t))))
    outline(plate)
    over(pic, plate)
    front, _, _ = wood(w, h, [      # roots across the plate, ends bent every way
        (((13, 17), (6, 14), (5, 19), (1.5, 16)), 2.6, 1.0), (((13, 19), (9, 25), (4, 23), (2.5, 28)), 2.6, 1.0),
        (((13, 20), (14, 27), (9, 29), (9, 35)), 2.6, 1.2), (((13, 16), (16, 10), (11, 8), (8, 3)), 2.4, 0.9)],
        SEED + 13, fiss=1.4, mid=3.0)
    wrap_outline(front, c("bark", 0))
    over(pic, front)
    for x, y in ((8, 11), (14, 24), (17, 14)):          # stones held in the earth
        for dx, dy, s in ((0, 0, 4), (1, 0, 3), (0, 1, 2), (1, 1, 1)):
            if px.RAMP_OF[pic[y + dy, x + dx]] == "soil":
                pic[y + dy, x + dx] = c("stone", s)
    if kind == "winter":
        pic = snow(pic, 3, 5, least=3)
    tufts(pic, [(3, 13), (20, 40)], 9, tall=4)
    return foot(pic)


three("roots", roots)


# Mushrooms on a short rotten log.
def mushroom_log(kind):
    w, h = 34, 22
    pic, _ = log_lying(w, h, 6, 31, 15, 15, 5.2, 4.4, 8, sag=0)
    broken_end(pic, 6, 15, 4.4, 5.6, 7)
    outline(pic)
    if kind != "winter":
        moss_top(pic, 4, 3, where=lambda x, y: x > 11, kind=kind)
        over(pic, HONEY, 20, 4)
        over(pic, CAP_L, 11, 3)
        over(pic, HONEY[:, ::-1], 23, 12)
        over(pic, SHELF, 14, 15)
    else:
        pic = snow(pic, 3, 9)
        over(pic, SHELF, 14, 15)
        over(pic, SHELF, 24, 14)
    tufts(pic, [(3, 12), (18, 29)], 5, tall=4)
    return foot(pic)


three("mushroom-log", mushroom_log)


# ---------------------------------------------------------------- 4. stones
def lichen(pic, spots):
    for x, y, r in spots:
        for dy in range(-r, r + 1):
            for dx in range(-r - 1, r + 2):
                if abs(dx) + abs(dy) * 1.4 < r + 1 and 0 <= y + dy < pic.shape[0] and 0 <= x + dx < pic.shape[1]:
                    if px.RAMP_OF[pic[y + dy, x + dx]] == "stone" and px.STEP_OF[pic[y + dy, x + dx]]:
                        pic[y + dy, x + dx] = c("moss", 4 if dx + dy < 0 else 3)
    return pic


def boulder(name, w, h, blocks, cracks, moss, lich, grass, seed):
    pic = new(w, h)
    for k, b in enumerate(blocks):
        stone(pic, *b[:4], seed + k, **(b[4] if len(b) > 4 else {}))
    for pts in cracks:
        crack(pic, pts)
    outline(pic)

    def draw(kind):
        q = pic.copy()
        for depth, sd, x0, x1, y1 in moss:
            moss_top(q, depth + 2 * (kind == "winter"), sd, kind=kind,
                     where=lambda x, y: x0 <= x < x1 and y < y1)
        lichen(q, lich)
        if kind == "winter":
            q = snow(q, 5 if h > 30 else 4, seed)
        return foot(tufts(q, grass, seed, tall=5))
    three(name, draw)


boulder("boulder-large", 48, 40,
        [(29, 17, 16, 15, {"flat": 2.8, "tilt": 0.12}), (13, 25, 12, 13, {"flat": 2.7}),
         (37, 30, 10, 9, {"flat": 2.5})],
        [((27, 3), (25, 10), (29, 15), (28, 24)), ((29, 15), (36, 17)), ((8, 17), (11, 24), (9, 30))],
        [(8, 21, 12, 34, 22), (7, 24, 1, 20, 28), (4, 27, 34, 47, 34)],
        [(35, 11, 2), (18, 26, 1), (38, 27, 1)], [(3, 14), (18, 30), (34, 45)], 301)
boulder("boulder-medium", 32, 28,
        [(18, 14, 13, 12.5, {"flat": 2.7, "tilt": -0.1}), (8, 20, 7, 7, {"flat": 2.4})],
        [((19, 2), (21, 9), (18, 14), (20, 20))],
        [(7, 41, 4, 22, 14), (4, 44, 1, 12, 22)], [(24, 11, 1), (15, 17, 1)], [(3, 11), (17, 28)], 322)
boulder("boulder-small", 32, 20,
        [(20, 9, 8, 8, {"flat": 2.6}), (8, 13, 7, 6, {"flat": 2.4}), (26, 15, 5, 4.5)],
        [((20, 2), (19, 8), (22, 12))],
        [(5, 51, 12, 26, 10), (4, 53, 2, 13, 14)], [(23, 7, 1)], [(4, 10), (14, 24)], 343)


# ---------------------------------------------------------------- 5. the giant oak
W, H = 112, 128
PARTS = [
    # far roots
    (((47, 112), (36, 116), (24, 122)), 5, 1.4), (((66, 112), (78, 115), (90, 121)), 5, 1.4),
    # high limbs
    (((52, 66), (44, 48), (40, 30)), 6.5, 2.4), (((60, 66), (68, 48), (76, 32)), 6.5, 2.4),
    (((56, 64), (57, 44), (56, 22)), 5.5, 2.0),
    # the great low limbs: the left one dips and lifts, the right one runs out level
    (((52, 80), (34, 70), (24, 86), (8, 62)), 7.5, 2.6),
    (((62, 78), (78, 66), (88, 76), (104, 56)), 7.2, 2.4),
    # two grown together trunks
    (((63, 124), (62, 98), (63, 64)), 13, 7.5, 6), (((48, 125), (52, 100), (47, 64)), 13, 8.5, 6),
    # near roots
    (((41, 116), (30, 121), (15, 129)), 6.5, 2.0), (((70, 116), (81, 120), (97, 129)), 6.5, 2.0),
    (((48, 118), (42, 123), (36, 130)), 5.5, 2.6), (((62, 118), (68, 123), (73, 130)), 5.5, 2.6),
]
CLUMPS = [
    (56, 14, 20, 12), (34, 20, 17, 12), (79, 21, 17, 12), (20, 33, 15, 12), (94, 34, 14, 12),
    (56, 30, 20, 13), (38, 38, 16, 12), (76, 39, 16, 12), (10, 48, 10, 10), (103, 49, 9, 10),
    (25, 52, 13, 9), (89, 53, 13, 9), (56, 47, 17, 10), (41, 57, 12, 7), (73, 57, 12, 7),
    (10, 60, 9, 7), (102, 60, 9, 6), (47, 62, 9, 7), (64, 61, 9, 6),
]
# Winter shows the frame, so the high limbs fork there.
BOUGHS = [
    (((46, 54), (34, 50), (20, 34)), 4, 1.5), (((66, 52), (80, 52), (92, 36)), 4, 1.5),
    (((42, 40), (32, 30), (30, 18)), 3, 1.3), (((73, 40), (84, 30), (84, 18)), 3, 1.3),
    (((56, 40), (64, 26), (68, 12)), 2.8, 1.2), (((57, 46), (48, 28), (46, 12)), 2.8, 1.2),
    (((22, 77), (22, 62), (27, 52)), 2.8, 1.3), (((86, 71), (86, 60), (82, 52)), 2.6, 1.2),
]
HOLES = [(33, 63, 4, 3), (82, 62, 4, 3)]


def giant(kind):
    trunk, part, side = wood(W, H, PARTS[:2] + (BOUGHS if kind == "winter" else []) + PARTS[2:], SEED + 20, fiss=5.0, mid=2.6)
    yy, xx = np.mgrid[0:H, 0:W]
    # the crown's shade on the upper trunk and limbs
    for y, x in zip(*np.nonzero(trunk)):
        lim = 74 + 4 * np.sin(x / 5)
        if y < lim and kind != "winter":
            trunk[y, x] = c("bark", max(1, px.STEP_OF[trunk[y, x]] - 1))
    # the seam where the two trunks grew together
    for y in range(74, 100):
        x = int(55 + 2 * np.sin(y / 6))
        trunk[y, x] = c("bark", 0)
        trunk[y, x + 1] = c("bark", 1)
    # the hollow a child could stand in: a split that opens downwards, one healed lip
    for y in range(92, 126):
        v = (y - 92) / 34
        mid = 57 - 3.5 * v + 1.2 * np.sin(y / 3.1)
        half = 0.8 + 6.6 * v ** 0.75 + 0.8 * np.sin(y / 2.3)
        for x in range(40, 72):
            d = (x + 0.5 - mid) / half
            if abs(d) < 1:
                deep = d < 0.55 or y < 104
                trunk[y, x] = c("bark", 0 if deep and (y < 119 or h2(x // 3, y, 2) > 0.4) else 1)
            elif -1 - 2.6 / half < d < 0:
                trunk[y, x] = c("bark", 5 if d < -1 - 1.2 / half else 4)
            elif 0 < d < 1 + 1.6 / half:
                trunk[y, x] = c("bark", 2)
    # a burr on the left trunk
    for y in range(84, 95):
        for x in range(36, 48):
            d = np.hypot((x + 0.5 - 42) / 5, (y + 0.5 - 89) / 4.5)
            if d < 1:
                trunk[y, x] = c("bark", 1 if d > 0.85 else 5 if x + y < 129 else 4 if x + y < 132 else 2)
    outline(trunk)
    if kind == "winter":
        return trunk
    leaf, m = crown(W, H, CLUMPS, SEED + 21, holes=HOLES, base=2.5)
    pic = trunk.copy()
    over(pic, leaf)
    # limbs show again below the crown
    show = (trunk > 0) & (yy > 66) & ((xx < 38) | (xx > 73) | (yy > 72) | (leaf == 0))
    pic[show] = trunk[show]
    outline(pic)
    return pic


def oak_moss(pic, kind):
    """Moss along the backs of the low limbs and roots and down the shaded trunk's foot."""
    n = noise(W, H, 5, 77)
    base = pic.copy()
    for x in range(W):
        for y in range(1, H - 1):
            if px.RAMP_OF[base[y, x]] != "bark":
                continue
            above = base[y - 1, x]
            if above == 0 or px.RAMP_OF[above] in ("leaf", "lawn"):
                if y > 66 and (x < 44 or x > 68):
                    d = int(1 + 4 * n[y, x])
                    for k in range(d):
                        if base[y + k, x] if y + k < H else False:
                            pic[y + k, x] = mossy(kind, 4 if k == 0 or k < d - 2 else 3 if k < d - 1 else 1)
    for y in range(92, 126):  # the shaded foot
        for x in range(66, 78):
            if px.RAMP_OF[pic[y, x]] == "bark" and px.STEP_OF[pic[y, x]] and n[y, x] + 0.12 * h2(x, y, 5) > 0.68:
                pic[y, x] = mossy(kind, 3 if n[y, x] > 0.66 else 1)
    return pic


def ivy(pic):
    """Ivy up the left trunk: a stem and pairs of leaves."""
    q, _, t = curve(((38, 124), (44, 108), (36, 96), (47, 76)), 80)
    for (x, y) in q:
        pic[int(y), int(x)] = c("needle", 0)
    for k in range(2, 80, 5):
        x, y = q[k].astype(int)
        s = -1 if k % 2 else 1
        for dx, dy, v in ((s, 0, 3), (2 * s, 0, 2), (s, -1, 4), (2 * s, -1, 3), (3 * s, 0, 0), (s, 1, 1),
                          (2 * s, 1, 0)):
            if pic[y + dy, x + dx]:
                pic[y + dy, x + dx] = c("needle", v + (v > 1))
    return pic


BASE = [(16, 30), (38, 48), (58, 70), (78, 92)]
for kind, name in (("green", "giant-oak"), ("fall", "giant-oak-fall")):
    oak = giant(kind)
    oak_moss(oak, kind)
    ivy(oak)
    tufts(oak, BASE, 5, tall=5)
    save(name, foot(oak))

from bare_tree import Bare, bark_to_paint  # noqa: E402

wood_only = bark_to_paint(giant("winter"))
_, m = crown(W, H, CLUMPS, SEED + 21, base=2.5)
t = Bare(wood_only, m, wood_only > 0, 2471)
for x, y, a, wd, n in ((40, 31, -110, 3, 8), (76, 33, -70, 3, 8), (56, 23, -90, 3, 7), (20, 34, -140, 2, 7),
                       (92, 36, -40, 2, 7), (30, 18, -110, 2, 6), (84, 18, -70, 2, 6), (68, 12, -75, 2, 5),
                       (46, 12, -105, 2, 5), (27, 52, -100, 2, 6), (82, 52, -80, 2, 6), (8, 62, -105, 3, 8),
                       (13, 68, -75, 2, 7), (104, 57, -80, 3, 7), (97, 65, -105, 2, 7), (33, 46, -160, 2, 8),
                       (80, 47, -20, 2, 8), (36, 32, -170, 2, 6), (79, 30, -10, 2, 6)):
    t.branch((x, y), a, wd, 0, n, 2, spread=(20, 34), lift=0.16, three=0.1, shrink=0.8)
t.tidy()
t.snow(3, 122)
win = t.pic
oak_moss(win, "winter")
ivy(win)
tufts(win, BASE, 5, tall=5)
save("giant-oak-winter", foot(win))

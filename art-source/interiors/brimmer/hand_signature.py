"""P3b1 (note 136): the shape pass on 8 of the 21 P3a signature pieces, marks placed by hand.

    python3 art-source/interiors/brimmer/hand_signature.py [NAME ...]

Redraws forge-hearth, work-stove, inglenook, carved-hearth, cook-hearth, round-stove, cook-range and
box-bed from hand coordinates (boxes, rows and small sprite maps; no scatter, no random numbers).
Sizes are the P3a ones. Iron is blackened: body `silver` 0, shade `void`, lit edges `silver` 1 and 2.
The round stove keeps the P3a hearth stone (read from the P3a commit). The PNGs are the source once
this has run; the names are in `SHAPED` of `seed_signature.py`.
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

P3A = "765f1e76"


def I(ramp, step):  # noqa: E743
    step = max(step, 0)
    while (ramp, step) not in px.INDEX_OF:
        step -= 1
    return px.INDEX_OF[(ramp, step)]


H = lambda s: I("siding", s)  # noqa: E731  oak
BR = lambda s: I("roof", s)  # noqa: E731  brick
ST = lambda s: I("stone", s)  # noqa: E731
CL = lambda s: I("cream", s)  # noqa: E731
GD = lambda s: I("gold", s)  # noqa: E731
AM = lambda s: I("amber", s)  # noqa: E731
CC = lambda s: I("cloth", s)  # noqa: E731
WO = lambda s: I("wool", s)  # noqa: E731
O = px.INDEX_OF[("siding", 0)]  # the set outline (deep brown)
VOID = px.INDEX_OF[("void", 0)]
IB, ID, IL, IH = I("silver", 0), VOID, I("silver", 1), I("silver", 2)  # blackened iron


def new(w, h):
    return np.zeros((h, w), np.uint8)


def R(a, x0, y0, x1, y1, c):
    a[y0:y1 + 1, x0:x1 + 1] = c


def sprite(a, x, y, rows, key):
    """Hand drawn pixels: each string a row from (x, y); '.' leaves the pixel, a key char sets it."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                a[y + j, x + i] = key[ch]


def OB(a, x0, y0, x1, y1, ramp, mid):
    """Outlined box lit from the top left (top row and left column one step up, bottom and right down)."""
    R(a, x0, y0, x1, y1, O)
    R(a, x0 + 1, y0 + 1, x1 - 1, y1 - 1, ramp(mid))
    R(a, x0 + 1, y0 + 1, x1 - 1, y0 + 1, ramp(mid + 1))
    R(a, x0 + 1, y0 + 1, x0 + 1, y1 - 1, ramp(mid + 1))
    R(a, x0 + 1, y1 - 1, x1 - 1, y1 - 1, ramp(mid - 1))


def bricks(a, x0, y0, x1, y1, mid=3, soot=()):
    """Brick courses: 4 rows a course, 8 wide, joints staggered; the lit top row of each course."""
    R(a, x0, y0, x1, y1, BR(mid))
    for c, y in enumerate(range(y0, y1 + 1, 4)):
        a[y, x0:x1 + 1] = BR(mid - 1)
        if y + 1 <= y1:
            a[y + 1, x0:x1 + 1] = BR(mid + 1)
        for x in range(x0 + (c % 2) * 4, x1 + 1, 8):
            a[y:min(y + 4, y1 + 1), x] = BR(mid - 1)
    for x, y in soot:
        a[y, x] = ST(1) if (x + y) % 2 else ST(0)


def stones(a, x0, y0, x1, y1, joints):
    """Dry stone blocks: a lit plane, joint lines from the hand list [(y, [x joints])]."""
    R(a, x0, y0, x1, y1, ST(3))
    for y, xs in joints:
        a[y, x0:x1 + 1] = ST(2)
        for x in xs:
            a[y + 1:y + 4, x] = ST(2)
        a[y + 1, x0:x1 + 1] = ST(4)


def blob(a, cx, cy, rx, ry):
    """A dark iron ellipse: outline, body, lit upper left, shade lower right."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            d = ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2
            if d > 1:
                continue
            inner = ((x - cx) / (rx - .5)) ** 2 + ((y - cy) / max(ry - .5, .5)) ** 2
            t = ((x - cx) / rx + (y - cy) / max(ry, 1)) / 2
            a[y, x] = ID if inner > 1 else (IL if t < -.45 else ID if t > .45 else IB)


def sheet_hearth_floor(a, x0, x1, y):
    a[y, x0:x1 + 1] = ST(4)
    a[y + 1, x0:x1 + 1] = ST(3)
    a[y + 2, x0:x1 + 1] = ST(2)


def p3a_pic(name):
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{P3A}:{rel}"], cwd=ROOT, check=True, capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)))


def logs(a, x, y):
    """Two cold logs with end rings and an ash bed (y is the lower log's bottom row)."""
    sprite(a, x, y - 5, [
        "OOOOOOOOOOOOOOOO.",
        "OhHHHHHHHHHHHHHdO",
        "OHHHHHHHHHHHHHHhO",
        ".OOOOOOOOOOOOOOO.",
    ], {"O": O, "h": H(5), "H": H(3), "d": H(2)})
    sprite(a, x + 4, y - 2, [
        ".OOOOOOOOOOOOOO.",
        "OhHHHHHHHHHHHHdO",
        "OOOOOOOOOOOOOOOO",
    ], {"O": O, "h": H(5), "H": H(3), "d": H(2)})


# ---------------------------------------------------------------- forge-hearth 64x48
def forge_hearth():
    a = new(64, 48)
    # chimney breast rising straight up, sooty brick
    R(a, 12, 0, 51, 13, O)
    bricks(a, 13, 0, 50, 13, 2, soot=[(16, 1), (17, 5), (22, 2), (28, 4), (35, 1), (40, 6), (44, 3),
                                      (19, 9), (26, 10), (33, 8), (38, 12), (46, 9), (21, 12), (30, 13),
                                      (14, 11), (49, 5), (24, 6), (42, 11), (36, 4), (47, 13)])
    R(a, 13, 0, 13, 13, BR(3))  # lit left edge
    R(a, 14, 0, 14, 13, BR(2))
    # mantel shelf
    R(a, 6, 14, 57, 19, O)
    R(a, 7, 15, 56, 15, H(6))
    R(a, 7, 16, 56, 16, H(5))
    R(a, 7, 17, 56, 17, H(4))
    R(a, 7, 18, 56, 18, H(2))
    R(a, 7, 15, 7, 18, H(6))
    a[19, 7:57] = O
    # a crock and a candlestick on the mantel
    sprite(a, 18, 9, [".OOOOO.", "OcCCCmO", "OcCCCmO", "OcCCCmO", ".OOOOO."],
           {"O": O, "c": CL(4), "C": CL(3), "m": CL(2)})
    sprite(a, 44, 6, ["..g..", "..I..", "..I..", ".III.", "..I.."], {"g": AM(4), "I": IL})
    # the hearth body, brick, with the dark opening
    R(a, 4, 20, 59, 47, O)
    bricks(a, 5, 20, 58, 44, 3)
    R(a, 5, 20, 5, 44, BR(4))
    R(a, 13, 21, 50, 45, O)
    R(a, 14, 22, 49, 44, ST(0))
    R(a, 14, 22, 49, 26, VOID)
    R(a, 14, 27, 49, 28, ST(0))
    R(a, 14, 22, 16, 44, ST(1))  # the side reveals, one step lighter
    R(a, 47, 22, 49, 44, VOID)
    for y, xs in ((30, (22, 30, 38)), (34, (26, 34, 42)), (38, (22, 30, 38))):  # soot stones in the back
        a[y, 17:47] = ST(0)
        for x in xs:
            a[y:y + 4, x] = ST(0)
    # the hearth stone and the cold fire
    sheet_hearth_floor(a, 2, 61, 45)
    R(a, 14, 44, 49, 44, ST(2))
    logs(a, 19, 44)
    for x, y in ((22, 43), (26, 44), (31, 43), (37, 44)):
        a[y, x] = AM(1)
    # pot crane and kettle, dark iron with lit edges
    R(a, 46, 24, 47, 43, IB)
    R(a, 46, 24, 46, 43, IL)
    a[43, 45:49] = IB
    a[44, 45:49] = IL
    R(a, 30, 25, 46, 25, IL)
    R(a, 30, 26, 46, 26, IB)
    sprite(a, 38, 27, ["..I", ".I.", "I.."], {"I": IL})
    sprite(a, 30, 27, ["I", "B", "I", "B", "I"], {"I": IL, "B": IB})
    sprite(a, 27, 32, [
        "....LLL.....",
        "..LLIIILL...",
        ".LIBBBBBBL..",
        "LIBBBBBBBBLL",
        "IBBBBBBBBBBLL",
        "IBBBBBBBBBBDL",
        "IBBBBBBBBBBD.",
        ".DBBBBBBBBD..",
        "..DDDDDDDD...",
    ], {"L": IL, "I": IH, "B": IB, "D": ID})
    return a


# ---------------------------------------------------------------- work-stove 48x48
def work_stove():
    a = new(48, 48)
    key = {"O": O, "I": IB, "L": IL, "H": IH, "D": ID}
    # stove pipe with a collar
    R(a, 21, 0, 26, 17, O)
    R(a, 22, 0, 25, 17, IB)
    R(a, 22, 0, 22, 17, IL)
    R(a, 25, 0, 25, 17, ID)
    R(a, 20, 8, 27, 10, O)
    R(a, 21, 9, 26, 9, IL)
    a[10, 21:27] = ID
    a[0, 21] = 0
    a[0, 26] = 0
    # flat irons warming on the top plate
    iron = [
        "..OOOOO..",
        ".OLLLLDO.",
        ".OL..DDO.",
        "OLIIIIIDO",
        "OIIIIIIDO",
        "OOOOOOOOO",
    ]
    sprite(a, 6, 10, iron, key)
    sprite(a, 31, 10, iron, key)
    sprite(a, 38, 13, ["OOOO", "OLDO", "OOOO"], key)  # a third iron, flat on its side
    # the cast iron box: top plate and body
    R(a, 4, 16, 43, 19, O)
    R(a, 5, 17, 42, 17, IH)
    R(a, 5, 18, 42, 18, IL)
    R(a, 5, 19, 42, 19, ID)
    R(a, 6, 20, 41, 39, O)
    R(a, 7, 20, 40, 38, IB)
    R(a, 7, 20, 8, 38, IL)  # lit left edge
    R(a, 7, 20, 40, 20, IL)
    R(a, 39, 21, 40, 38, ID)
    R(a, 7, 38, 40, 38, ID)
    # the fire door with its glow slot (unlit) and a latch
    R(a, 12, 23, 28, 35, O)
    R(a, 13, 24, 27, 34, IB)
    R(a, 13, 24, 27, 24, IL)
    R(a, 13, 24, 13, 34, IL)
    R(a, 15, 27, 25, 29, O)
    R(a, 16, 28, 24, 28, AM(1))
    a[28, 18] = AM(2)
    a[28, 22] = AM(2)
    sprite(a, 25, 30, ["LL", "LO"], key)
    R(a, 14, 31, 26, 31, ID)
    # a damper dial and a small side door
    sprite(a, 33, 24, [".LL.", "LDDL", "LDLL", ".LL."], key)
    R(a, 32, 30, 38, 30, ID)
    R(a, 32, 31, 38, 31, IL)
    # rivets
    for x, y in ((9, 22), (9, 36), (38, 22), (38, 36), (30, 22)):
        a[y, x] = IH
    # legs and feet
    for lx in (8, 36):
        R(a, lx, 39, lx + 2, 44, O)
        R(a, lx + 1, 39, lx + 1, 44, IB)
        R(a, lx + 1, 39, lx + 1, 41, IL)
        R(a, lx - 1, 45, lx + 3, 46, O)
        R(a, lx, 45, lx + 2, 45, IL)
    # a hearth pad of stone under it
    R(a, 2, 44, 45, 47, O)
    R(a, 3, 45, 44, 46, ST(3))
    R(a, 3, 45, 44, 45, ST(4))
    R(a, 3, 47, 44, 47, ST(1))
    R(a, 3, 47, 44, 47, O)
    for lx in (8, 36):  # the feet stand on it
        R(a, lx - 1, 43, lx + 3, 44, O)
        R(a, lx, 44, lx + 2, 44, IL)
        R(a, lx + 1, 39, lx + 1, 43, IB)
    return a


# ---------------------------------------------------------------- inglenook 48x48
def inglenook():
    a = new(48, 48)
    key = {"O": O, "I": IB, "L": IL, "H": IH, "D": ID}
    R(a, 0, 0, 47, 47, O)
    stones(a, 1, 1, 46, 12, [(3, (9, 21, 33, 44)), (7, (4, 15, 27, 39)), (11, ())])
    # the oak mantel beam, deep and lit on top
    R(a, 0, 12, 47, 18, O)
    R(a, 1, 13, 46, 13, H(6))
    R(a, 1, 14, 46, 14, H(5))
    R(a, 1, 15, 46, 15, H(4))
    R(a, 1, 16, 46, 16, H(3))
    R(a, 1, 17, 46, 17, H(2))
    for x in (7, 17, 30, 40):
        a[15, x:x + 3] = H(3)
    # jambs of dry stone
    stones(a, 1, 19, 8, 46, [(21, (4,)), (25, (6,)), (29, (3,)), (33, (5,)), (37, (3,)), (41, (6,))])
    stones(a, 39, 19, 46, 46, [(21, (43,)), (25, (41,)), (29, (44,)), (33, (42,)), (37, (45,))])
    # the deep opening: soot back, side reveals, a hint of side seats
    R(a, 8, 18, 39, 47, O)
    R(a, 9, 19, 38, 45, ST(0))
    R(a, 9, 19, 38, 23, VOID)
    R(a, 9, 19, 13, 45, ST(1))  # left reveal, slanting back
    R(a, 34, 19, 38, 45, ST(1))
    R(a, 13, 24, 13, 45, ST(0))
    R(a, 34, 24, 34, 45, VOID)
    sprite(a, 9, 19, ["1111", "111.", "11..", "1..."], {"1": VOID})
    sprite(a, 35, 19, ["1111", ".111", "..11", "...1"], {"1": VOID})
    for y, xs in ((29, (19, 27)), (35, (23, 31))):
        a[y, 14:34] = VOID
        for x in xs:
            a[y:y + 6, x] = VOID
    # the seats in the opening: an oak plank at each side
    sprite(a, 9, 37, [
        "OOOOOO",
        "OhHHHd",
        "OHHHdd",
        "OOOOOO",
        ".OHHO.",
        ".OHHO.",
    ], {"O": O, "h": H(5), "H": H(3), "d": H(2)})
    sprite(a, 33, 37, [
        "OOOOOO",
        "OhHHHd",
        "OHHHdd",
        "OOOOOO",
        ".OHHO.",
        ".OHHO.",
    ], {"O": O, "h": H(5), "H": H(3), "d": H(2)})
    # the hearth floor and a cold fire
    R(a, 9, 45, 38, 45, ST(2))
    R(a, 14, 42, 33, 44, ST(2))
    logs(a, 18, 44)
    for x, y in ((22, 43), (28, 44)):
        a[y, x] = AM(1)
    # chain and iron pot over the fire
    R(a, 23, 19, 23, 25, IB)
    for y in (20, 22, 24):
        a[y, 23] = IL
    sprite(a, 17, 26, [
        "...LLLLLLL...",
        "..LIIIIIIID..",
        ".LIIIIIIIIID.",
        "LIIIIIIIIIIID",
        "LIIIIIIIIIIID",
        ".DIIIIIIIIDD.",
        "..DDDDDDDDD..",
    ], key)
    sprite(a, 19, 25, ["L", "L"], key)
    sprite(a, 29, 25, ["L", "L"], key)
    a[25, 20:29] = IL
    # the bread oven door in the right jamb
    sprite(a, 40, 22, [
        "..OOOO..",
        ".OIIIID.",
        "OILLIIID",
        "OILIIIID",
        "OIIIIIID",
        "OIIIgIID",
        "OIIIIIID",
        "OIIIIIID",
        "OIIIIIID",
        ".OOOOOO.",
    ], {**key, "g": GD(3)})
    sprite(a, 40, 22, ["...OO..."], key)
    R(a, 1, 47, 46, 47, O)
    sheet_hearth_floor(a, 1, 46, 45)
    R(a, 9, 45, 38, 45, ST(2))
    R(a, 1, 46, 46, 46, ST(2))
    a[47, :] = O
    return a


# ---------------------------------------------------------------- carved-hearth 80x48
def carved_hearth():
    a = new(80, 48)
    # stone body
    R(a, 0, 8, 79, 47, O)
    stones(a, 1, 14, 78, 46, [(15, (10, 26, 52, 68)), (19, (6, 18, 62, 74)), (23, (12, 28, 54, 70)),
                              (27, (5, 17, 61, 75)), (31, (11, 27, 53, 69)), (35, (7, 19, 63, 73)),
                              (39, (13, 29, 51, 67)), (43, (6, 18, 62, 76))])
    # the oak mantel, deep, with the carved frieze
    R(a, 2, 0, 77, 15, O)
    R(a, 3, 1, 76, 1, H(6))
    R(a, 3, 2, 76, 2, H(5))
    R(a, 3, 3, 76, 13, H(4))
    R(a, 3, 3, 3, 13, H(5))
    R(a, 3, 13, 76, 13, H(3))
    R(a, 3, 14, 76, 14, H(2))
    # the frieze is a sunk panel: dark border, lit stem and leaves
    R(a, 6, 4, 73, 12, H(2))
    R(a, 7, 5, 72, 11, H(3))
    a[4, 7:73] = H(1)
    # a leaf trail either side of the beaver tail: stem, leaves above and below in turn, mirrored
    up = ["..LLL.", ".LLLLD", "DDDDD."]
    down = ["LLLLD.", ".LLLDD", "..DDD."]
    for x0, rows in ((9, up), (15, down), (21, up), (26, down)):
        sprite(a, x0, 5 if rows is up else 9, rows, {"L": H(6), "D": H(1)})
        sprite(a, 74 - x0, 5 if rows is up else 9, [r[::-1] for r in rows], {"L": H(6), "D": H(1)})
    R(a, 8, 8, 31, 8, H(5))
    R(a, 48, 8, 71, 8, H(5))
    sprite(a, 29, 7, ["LL", ".L"], {"L": H(5)})  # curled ends toward the tail
    sprite(a, 49, 7, ["LL", "L."], {"L": H(5)})
    # the beaver tail in the middle: a broad oval, scaled by diagonal grooves, a stalk below it
    sprite(a, 32, 3, [
        "....OOOOOOOO....",
        "..OOLLLLLLLLOO..",
        ".OLHhHhHhHhHHDO.",
        "OLHhdHhdHhdHhDDO",
        "OHhdHhdHhdHhdHDO",
        "OHdHhdHhdHhdHhDO",
        ".OHhHhHhHhHhHDO.",
        "..OODDDDDDDDOO..",
        "....OOOOOOOO....",
    ], {"O": O, "L": H(6), "H": H(4), "h": H(5), "d": H(2), "D": H(1)})
    # corbels at the ends of the mantel
    for x0 in (3, 70):
        R(a, x0, 15, x0 + 6, 17, O)
        R(a, x0 + 1, 15, x0 + 5, 16, H(3))
        R(a, x0 + 1, 15, x0 + 5, 15, H(5))
    # the opening, deep
    R(a, 17, 17, 62, 47, O)
    R(a, 18, 18, 61, 46, ST(0))
    R(a, 18, 18, 61, 22, VOID)
    R(a, 18, 18, 22, 46, ST(1))
    R(a, 57, 18, 61, 46, ST(1))
    R(a, 18, 18, 18, 46, ST(2))
    for y, xs in ((27, (28, 38, 48)), (33, (33, 43, 53)), (39, (28, 38, 48))):
        a[y, 23:57] = VOID
        for x in xs:
            a[y:y + 6, x] = VOID
    # fire bed, cold, big logs
    R(a, 18, 44, 61, 46, ST(2))
    logs(a, 26, 44)
    logs(a, 40, 44)
    for x, y in ((30, 43), (36, 44), (45, 43), (50, 44)):
        a[y, x] = AM(1)
    sheet_hearth_floor(a, 1, 78, 45)
    R(a, 18, 45, 61, 45, ST(2))
    a[47, :] = O
    return a


# ---------------------------------------------------------------- cook-hearth 32x48
def cook_hearth():
    a = new(32, 48)
    key = {"O": O, "I": IB, "L": IL, "H": IH, "D": ID}
    # a short stone chimney stack
    R(a, 9, 0, 22, 9, O)
    stones(a, 10, 0, 21, 9, [(2, (15,)), (6, (12, 18))])
    R(a, 10, 0, 10, 9, ST(4))
    # the hood and mantel ledge
    R(a, 1, 8, 30, 47, O)
    stones(a, 2, 9, 29, 16, [(10, (8, 17, 24)), (14, (12, 20))])
    R(a, 0, 15, 31, 18, O)
    R(a, 1, 16, 30, 16, H(6))
    R(a, 1, 17, 30, 17, H(4))
    a[18, 1:31] = H(2)
    R(a, 0, 19, 31, 19, O)
    stones(a, 2, 19, 29, 46, [(21, (7, 22)), (26, (5, 25)), (31, (8, 21)), (36, (6, 24)), (41, (7, 23))])
    # the opening with soot, side reveals
    R(a, 5, 20, 26, 46, O)
    R(a, 6, 21, 25, 45, ST(0))
    R(a, 6, 21, 25, 24, VOID)
    R(a, 6, 21, 8, 45, ST(1))
    R(a, 23, 21, 25, 45, VOID)
    for y, xs in ((29, (13, 19)), (35, (16,))):
        a[y, 9:23] = VOID
        for x in xs:
            a[y:y + 6, x] = VOID
    # a spit across the opening with a roast, on two iron forks
    sprite(a, 6, 26, ["LI", "II", "ID", "ID", "ID"], key)
    sprite(a, 24, 26, ["IL", "II", "DI", "DI", "DI"], key)
    a[27, 8:24] = IL
    sprite(a, 11, 26, [
        "..OOOOOOO..",
        ".OAaaaaabO.",
        "OAaaaaaaabO",
        "OAaaaaaaabO",
        ".OAaaaabbO.",
        "..OOOOOOO..",
    ], {"O": O, "A": AM(4), "a": AM(3), "b": AM(2)})
    # a cold fire and a hearth ledge
    R(a, 6, 43, 25, 45, ST(2))
    logs(a, 8, 44)
    a[44, 22] = AM(1)
    a[43, 13] = AM(1)
    sheet_hearth_floor(a, 2, 29, 45)
    R(a, 6, 45, 25, 45, ST(2))
    a[47, :] = O
    return a


# ---------------------------------------------------------------- round-stove 32x48
def round_stove():
    a = new(32, 48)
    old = p3a_pic("round-stove")
    key = {"O": O, "I": IB, "L": IL, "H": IH, "D": ID}
    a[38:47] = old[38:47]  # the round hearth stone stays
    # the stone's top row under the belly
    # pipe rising
    R(a, 13, 0, 18, 11, O)
    R(a, 14, 0, 17, 11, IB)
    R(a, 14, 0, 14, 11, IL)
    R(a, 17, 0, 17, 11, ID)
    a[0, 13] = 0
    a[0, 18] = 0
    R(a, 12, 5, 19, 6, O)
    R(a, 13, 5, 18, 5, IL)
    # neck and lid
    sprite(a, 9, 11, [
        "....OOOOOOOO....",
        "..OOLLLLLLIIOO..",
        ".OLLIIIIIIIIDDO.",
        ".OIIIIIIIIIIDDO.",
    ], {**key})
    # the round belly
    for y in range(15, 38):
        for x in range(4, 28):
            d = ((x - 15.5) / 12.0) ** 2 + ((y - 26.5) / 11.5) ** 2
            if d <= 1.0:
                inner = ((x - 15.5) / 11.0) ** 2 + ((y - 26.5) / 10.5) ** 2
                t = ((x - 15.5) / 12.0 + (y - 26.5) / 11.5) / 2
                a[y, x] = O if inner > 1.0 else (IL if t < -.42 else ID if t > .4 else IB)
    for y in (16, 17):  # the band under the neck, lit
        for x in range(9, 23):
            if a[y, x] == IB:
                a[y, x] = IL
    # the door, an arched iron panel with a glow slot (unlit) and a latch
    sprite(a, 11, 19, [
        "..OOOOOO..",
        ".OLLLLLLO.",
        "OLIIIIIIDO",
        "OLIOOOOIDO",
        "OLIOAAOIDO",
        "OLIOOOOIDO",
        "OLIIIIIIDO",
        "OLIIIIIgDO",
        "OLIIIIIIDO",
        "OLIIIIIIDO",
        ".ODDDDDDO.",
        "..OOOOOO..",
    ], {**key, "A": AM(1), "g": GD(3)})
    for x, y in ((8, 26), (23, 26), (9, 31), (22, 31), (10, 21), (21, 21)):  # rivets
        a[y, x] = IH
    # three stubby feet
    for fx in (7, 15, 23):
        R(a, fx, 37, fx + 2, 40, O)
        R(a, fx + 1, 37, fx + 1, 39, IB)
        a[37, fx + 1] = IL
    return a


# ---------------------------------------------------------------- cook-range 32x48
def cook_range():
    a = new(32, 48)
    key = {"O": O, "I": IB, "L": IL, "H": IH, "D": ID, "g": GD(3), "G": GD(2)}
    # brick surround, tall, the rail across it
    R(a, 0, 0, 31, 47, O)
    bricks(a, 1, 0, 30, 46, 3)
    R(a, 1, 0, 1, 46, BR(4))
    R(a, 30, 0, 30, 46, BR(2))
    # the rail, an iron bar on two brackets, joined to the brick
    R(a, 1, 4, 30, 6, O)
    R(a, 2, 5, 29, 5, IL)
    R(a, 2, 6, 29, 6, IB)
    for x in (3, 27):
        R(a, x, 3, x + 1, 8, O)
        R(a, x, 4, x, 7, IL)
        R(a, x + 1, 4, x + 1, 7, IB)
    # pans and a ladle hung on hooks from the rail
    for hx in (7, 16, 24):
        sprite(a, hx, 7, ["I", "L"], key)
    pan = [
        "..OOOOO..",
        ".OLLIIDO.",
        "OLIIIIIDO",
        "OLIIIIIDO",
        ".OIIIIDO.",
        "..OOOOO..",
    ]
    sprite(a, 3, 9, pan, key)
    sprite(a, 12, 9, pan, key)
    sprite(a, 24, 8, ["O", "I", "I", "I", "I", "O"], key)  # ladle handle
    sprite(a, 22, 14, [".OOOO.", "OLIIDO", "ODDDDO", ".OOOO."], key)  # ladle bowl
    # the range itself: hob, oven, firebox door, drawer
    R(a, 3, 19, 28, 46, O)
    R(a, 4, 20, 27, 22, IH)  # the hob plate, lit
    R(a, 4, 21, 27, 22, IB)
    a[20, 4:28] = IL
    for hx in (6, 17):  # two lids with rings
        sprite(a, hx, 20, ["OOOOOOO", "OLIIIID", "OOOOOOO"], key)
        a[21, hx + 3] = IH
    R(a, 4, 23, 27, 25, ID)  # the rail front below the hob
    a[23, 4:28] = IL
    R(a, 4, 26, 27, 44, IB)
    R(a, 4, 26, 5, 44, IL)
    R(a, 26, 26, 27, 44, ID)
    # oven door with a brass knob
    R(a, 7, 28, 24, 41, O)
    R(a, 8, 29, 23, 40, IB)
    R(a, 8, 29, 23, 29, IL)
    R(a, 8, 29, 8, 40, IL)
    R(a, 10, 31, 21, 38, O)
    R(a, 11, 32, 20, 37, ID)
    R(a, 11, 32, 20, 32, IB)
    R(a, 11, 32, 11, 37, IB)
    sprite(a, 21, 34, ["GO", "gG", "GO"], key)
    sprite(a, 9, 25, ["gggggggggggggggg"], key)  # brass rail along the door top
    R(a, 9, 25, 24, 25, IL)
    # ash drawer
    R(a, 7, 42, 24, 44, O)
    R(a, 8, 43, 23, 43, IB)
    R(a, 8, 43, 23, 43, IL)
    a[43, 14] = GD(3)
    a[43, 15] = GD(3)
    # feet and plinth
    R(a, 3, 45, 28, 47, O)
    R(a, 4, 45, 27, 45, ST(4))
    R(a, 4, 46, 27, 46, ST(2))
    return a


# ---------------------------------------------------------------- box-bed 32x48
def box_bed():
    a = new(32, 48)
    # frame posts with lit left edges, finials
    R(a, 0, 1, 31, 47, O)
    R(a, 1, 2, 30, 46, H(3))
    # top cornice
    R(a, 1, 2, 30, 2, H(6))
    R(a, 1, 3, 30, 3, H(5))
    R(a, 1, 4, 30, 5, H(4))
    R(a, 1, 6, 30, 6, H(2))
    a[7, 1:31] = O
    for x in (1, 28):  # posts
        R(a, x, 7, x + 2, 39, H(3))
        R(a, x, 7, x, 39, H(5))
        R(a, x + 2, 7, x + 2, 39, H(2))
    # the bed opening: dark back panel with a raised panel, the mattress
    R(a, 4, 8, 27, 38, O)
    R(a, 5, 9, 26, 22, H(1))
    R(a, 6, 10, 15, 21, H(2))
    R(a, 6, 10, 15, 10, H(3))
    R(a, 6, 10, 6, 21, H(3))
    R(a, 6, 21, 15, 21, H(1))
    # the pillow and the quilt, folds by hand rows
    R(a, 5, 22, 26, 37, WO(3))
    R(a, 5, 22, 13, 26, CL(4))  # the pillow
    R(a, 5, 22, 13, 22, CL(4))
    R(a, 6, 23, 12, 25, CL(3))
    R(a, 13, 23, 13, 26, CL(2))
    R(a, 5, 27, 26, 27, WO(5))  # the turned back sheet
    R(a, 5, 28, 26, 28, CL(3))
    a[28, 5:27] = CL(3)
    a[29, 5:27] = WO(4)
    for y, xs in ((31, range(5, 27)), (34, range(5, 27))):
        for x in xs:
            a[y, x] = WO(2)
    for x, y in ((8, 32), (13, 32), (19, 32), (24, 32), (6, 35), (11, 35), (17, 35), (22, 35)):
        a[y, x] = WO(5)
    for y, x0 in ((30, 9), (33, 14), (36, 8)):  # hand drawn quilt stitch marks
        a[y, x0:x0 + 5] = WO(4)
    R(a, 5, 37, 26, 37, WO(1))
    # the curtain, gathered to the right: folds by column
    cx = 17
    for i, (x, step) in enumerate(zip(range(cx, 27), (3, 4, 2, 3, 4, 2, 3, 4, 2))):
        R(a, x, 9, x, 33 - (x - cx) // 3, CC(step))
    R(a, 17, 8, 26, 9, O)
    R(a, 18, 9, 25, 9, CC(5))
    R(a, 18, 9, 25, 9, CC(4))
    a[34, 17:27] = O
    a[33, 17:21] = O
    # the rod and rings
    R(a, 17, 7, 27, 7, O)
    for x in (18, 21, 24):
        a[8, x] = GD(3)
    # lower drawers: two raised panels with knobs
    R(a, 4, 39, 27, 39, O)
    for x0 in (3, 17):
        R(a, x0, 40, x0 + 11, 45, O)
        R(a, x0 + 1, 41, x0 + 10, 44, H(4))
        R(a, x0 + 1, 41, x0 + 10, 41, H(6))
        R(a, x0 + 1, 41, x0 + 1, 44, H(5))
        R(a, x0 + 1, 44, x0 + 10, 44, H(2))
        R(a, x0 + 3, 42, x0 + 8, 43, H(3))
        a[42, x0 + 5] = GD(3)
        a[42, x0 + 6] = GD(2)
    # plinth
    R(a, 0, 46, 31, 46, O)
    R(a, 1, 46, 30, 46, H(2))
    R(a, 0, 47, 31, 47, O)
    return a


FUNCS = {"forge-hearth": forge_hearth, "work-stove": work_stove, "inglenook": inglenook,
         "carved-hearth": carved_hearth, "cook-hearth": cook_hearth, "round-stove": round_stove,
         "cook-range": cook_range, "box-bed": box_bed}


def main():
    names = [n for n in sys.argv[1:] if not n.startswith("--")] or list(FUNCS)
    for n in names:
        px.write_indexed(FUNCS[n](), os.path.join(HERE, n + ".png"))
    print("wrote", ", ".join(names))


if __name__ == "__main__":
    main()

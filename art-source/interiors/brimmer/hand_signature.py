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
    bricks(a, 13, 0, 50, 13, 2)
    for x, y in ((17, 2), (22, 3), (29, 2), (36, 3), (41, 2), (47, 3), (25, 6), (39, 7)):  # P3f5a: soot as
        a[y, x:x + 2] = BR(0)  # dark brick in the lit course rows, not grey and black holes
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
    sprite(a, 44, 9, ["..g..", "..I..", "..I..", ".III.", "OOOOO"], {"g": AM(4), "I": IL, "O": O})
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
    # P3f5a: a running vine either side of the beaver tail, carved in relief (lit top left, shadow
    # under), and the tail as a paddle on a stalk, set on a lighter boss so it reads at 1x
    for x0 in (8, 18, 52, 62):
        sprite(a, x0, 5, [
            ".LL.......",
            "LllD......",
            ".DSSS.....",
            "S...dSS..S",
            ".......SS.",
            "......LlD.",
            "......lDD.",
        ], {"L": H(6), "l": H(5), "S": H(5), "d": H(2), "D": H(1)})
    sprite(a, 28, 3, [
        ".....OOOOOOOOOOOOO.......",
        "...OOLLLLLLLLLLLLLOO.....",
        "..OLhhhhhhhhhhhhhhhDO....",
        ".OLhhdhhhdhhhdhhhdhhDO...",
        "OLhhhhhhhhhhhhhhhhhhhDOOO",
        ".OLhhdhhhdhhhdhhhdhhDOLLO",
        "..OhhhhhhhhhhhhhhhhDOOOO.",
        "...ODDhhhhhhhhhhhDDO.....",
        ".....OOOOOOOOOOOOOO......",
    ], {"O": O, "L": H(6), "h": H(5), "d": H(3), "D": H(2)})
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
    key = {"O": O, "I": IB, "L": IL, "H": IH, "D": ID}
    # P3f5a: the round hearth stone redrawn: outlined, mid stone, a lit back rim and a shaded front face
    for y in range(36, 48):
        for x in range(32):
            top = ((x - 15.5) / 15.0) ** 2 + ((y - 41.0) / 4.5) ** 2 <= 1.0
            face = ((x - 15.5) / 15.0) ** 2 + ((y - 43.0) / 4.5) ** 2 <= 1.0
            if top:
                a[y, x] = ST(4) if y <= 38 and x < 16 else ST(3)
            elif face:
                a[y, x] = ST(2)
    body = a != 0
    edge = body & ~(np.roll(body, 1, 0) & np.roll(body, -1, 0) & np.roll(body, 1, 1) & np.roll(body, -1, 1))
    edge[:, 0] |= body[:, 0]
    edge[:, 31] |= body[:, 31]
    a[edge] = O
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
    R(a, 5, 9, 26, 22, H(2))
    R(a, 7, 11, 15, 20, H(3))  # P3f5a: a raised back panel a step up, lit top and left, so it is not a hole
    R(a, 7, 11, 15, 11, H(4))
    R(a, 7, 11, 7, 20, H(4))
    R(a, 7, 20, 15, 20, H(1))
    R(a, 15, 11, 15, 20, H(1))
    # the pillow and the quilt, folds by hand rows
    R(a, 5, 22, 26, 37, SG(3))  # P3f5a: a sage quilt (the grey wool read as gravel)
    R(a, 5, 22, 13, 26, CL(4))  # the pillow
    R(a, 5, 22, 13, 22, CL(4))
    R(a, 6, 23, 12, 25, CL(3))
    R(a, 13, 23, 13, 26, CL(2))
    R(a, 5, 27, 26, 27, CL(4))  # the turned back sheet
    R(a, 5, 28, 26, 28, CL(3))
    a[29, 5:27] = SG(4)  # the quilt's lit fold
    for x0, x1, y in ((7, 13, 31), (15, 24, 34), (6, 10, 35)):  # soft folds by hand, a lit ridge over each
        a[y, x0:x1 + 1] = SG(2)
        a[y - 1, x0 + 1:x1] = SG(4)
    R(a, 5, 37, 26, 37, SG(1))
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



# ================================================================ P3b2: furniture shape pass
SG = lambda s: I("sage", s)  # noqa: E731
AZ = lambda s: I("azure", s)  # noqa: E731
FR = lambda s: I("fruit", s)  # noqa: E731
TH = lambda s: I("thatch", s)  # noqa: E731
CO = lambda s: I("cloth", s)  # noqa: E731


def tabletop(a, x0, x1, y0, planks, joins, grain, thick=3):
    """A table top seen from above in 3/4: back edge, planks running lengthwise with seams, butt joins
    and hand placed grain, a lit near edge and its thickness. Returns the row below the top."""
    R(a, x0, y0, x1, y0, O)
    y = y0 + 1
    for i, h in enumerate(planks):
        R(a, x0, y, x1, y + h - 1, H(4))
        R(a, x0 + 1, y, x1 - 1, y, H(5))
        a[y:y + h, x0] = O
        a[y:y + h, x1] = O
        for jx in joins[i]:
            a[y + 1:y + h, jx] = H(3)
        y += h
        if i < len(planks) - 1:
            R(a, x0 + 1, y, x1 - 1, y, H(2))
            a[y, x0] = O
            a[y, x1] = O
            y += 1
    for gx, gy, gl in grain:
        a[gy, gx:gx + gl] = H(3) if (gx + gy) % 2 else H(5)
    R(a, x0, y, x1, y, O)
    R(a, x0 + 1, y, x1 - 1, y, H(6))
    for k in range(thick - 1):
        R(a, x0, y + 1 + k, x1, y + 1 + k, O)
        R(a, x0 + 1, y + 1 + k, x1 - 1, y + 1 + k, H(4) if k == 0 and thick > 2 else H(3))
    R(a, x0, y + thick, x1, y + thick, O)
    a[y, x0 + 1:x0 + 3] = H(6)
    return y + thick + 1


def leg(a, x, y0, y1, w=4):
    R(a, x, y0, x + w - 1, y1, O)
    R(a, x + 1, y0, x + 1, y1 - 1, H(5))
    R(a, x + 2, y0, x + w - 2, y1 - 1, H(3))
    if w > 3:
        R(a, x + w - 2, y0, x + w - 2, y1 - 1, H(2))


def apron(a, x0, x1, y, rows=2):
    R(a, x0, y, x1, y + rows - 1, H(2))
    R(a, x0, y + rows, x1, y + rows, O)
    R(a, x0, y, x1, y, H(3))


BOWL = [
    ".OOOOOO.",
    "OccccccO",
    "OcAAaAcO",
    "OdAAAAdO",
    ".OddddO.",
    "..OOOO..",
]
BOWL2 = [
    ".OOOOOO.",
    "OCCCCCCO",
    "OCzzZzCO",
    "OyzzzzyO",
    ".OyyyyO.",
    "..OOOO..",
]
JUG = [
    "..OOOO..",
    "..OZzO..",
    ".OOZzOO.",
    "OZZZzzyO",
    "OZZzzzyO",
    "OZZzzzyO",
    ".OzzzyO.",
    "..OOOO..",
]
LOAF = [
    "..OOOOOO..",
    ".OtTTtTtO.",
    "OtTTtTTtdO",
    "OtTtTTtddO",
    ".OdddddO..",
    "..OOOOO...",
]
BOARD = [
    ".OOOOOOOOOO.",
    "OhhhhhhhhhHO",
    "OhHHHHHHHHdO",
    "OHHHHHHHHHdO",
    "OHHHHHHHdddO",
    ".OOOOOOOOOO.",
]
PLANE = [
    "..OOOO.......",
    ".OhhhhOOOOOO.",
    "OhHHHHHHHHHHO",
    "OIIIIIIIIIIDO",
    "OOOOOOOOOOOO.",
]
MUG = [
    "OOOO..",
    "OcCOOO",
    "OcCOdO",
    "OCdOdO",
    ".OOO..",
]
KEYS = {"O": O, "c": CL(4), "C": CL(3), "d": CL(2), "A": AM(3), "a": AM(4), "z": AZ(3), "Z": AZ(4),
        "y": AZ(2), "t": TH(6), "T": TH(5), "h": H(6), "H": H(4), "I": IL, "D": ID}
KEYS_LOAF = {**KEYS, "t": TH(6), "T": TH(5), "d": TH(3)}
KEYS_JUG = {**KEYS}


def put(a, x, y, rows, extra=None):
    sprite(a, x, y, rows, {**KEYS, **(extra or {})})


def shavings(a, x, y):
    sprite(a, x, y, ["cC.", ".cC", "Cc."], KEYS)


def diner_full():
    a = new(128, 32)
    planks = [3, 3, 3, 3]
    joins = [(21, 52, 97), (11, 40, 76, 117), (30, 63 + 0, 88, 108), (17, 45, 70, 102)]
    joins[2] = (30, 59, 88, 108)
    grain = [(6, 5, 9), (28, 5, 6), (60, 6, 10), (82, 5, 8), (104, 6, 9), (22, 9, 8), (45, 10, 12), (86, 9, 7),
             (110, 10, 6), (6, 13, 7), (33, 14, 8), (64, 13, 9), (92, 14, 10), (118, 13, 5), (14, 17, 9),
             (50, 18, 6), (79, 17, 10), (112, 18, 8)]
    yb = tabletop(a, 0, 127, 3, planks, joins, grain, 3)
    for lx in (2, 58, 66, 122):
        leg(a, lx, yb, 31)
    apron(a, 6, 121, yb, 2)
    # the board: bowls, a jug, a loaf, a spoon rest, bread, cups
    put(a, 9, 6, BOWL)
    put(a, 27, 11, BOWL2)
    put(a, 44, 5, JUG)
    put(a, 49, 12, LOAF, KEYS_LOAF)
    put(a, 76, 6, BOWL)
    put(a, 94, 11, LOAF, KEYS_LOAF)
    put(a, 100, 5, JUG)
    put(a, 112, 10, BOWL2)
    # a knife and a spoon lying on the boards
    sprite(a, 20, 8, ["IIIIOO"], KEYS)
    sprite(a, 86, 13, ["OHHHHo"], {**KEYS, "o": H(2)})
    return a


def diner(side):
    full = diner_full()
    return full[:, :64].copy() if side == 0 else full[:, 64:].copy()


def cushion(a, x0, y0, x1, y1, ramp, button=True):
    """A plump cushion: rounded outline, lit upper left, shaded lower right, a seam and buttons."""
    R(a, x0 + 1, y0, x1 - 1, y1, O)
    R(a, x0, y0 + 1, x1, y1 - 1, O)
    R(a, x0 + 1, y0 + 1, x1 - 1, y1 - 1, ramp(3))
    R(a, x0 + 1, y0 + 1, x1 - 2, y0 + 1, ramp(5))
    R(a, x0 + 1, y0 + 1, x0 + 1, y1 - 2, ramp(4))
    R(a, x0 + 3, y0 + 2, x1 - 4, y0 + 2, ramp(4))
    R(a, x0 + 2, y1 - 1, x1 - 1, y1 - 1, ramp(2))
    R(a, x1 - 1, y0 + 2, x1 - 1, y1 - 1, ramp(2))
    if button:
        cx = (x0 + x1) // 2
        cy = (y0 + y1) // 2
        a[cy, cx] = ramp(1)
        a[cy - 1, cx - 1] = ramp(4) if False else ramp(5)


def bench(v):
    a = new(64, 16)
    R(a, 0, 2, 63, 2, O)
    R(a, 0, 3, 63, 9, O)
    R(a, 1, 3, 62, 3, H(5))
    R(a, 1, 4, 62, 5, H(4))
    R(a, 1, 6, 62, 6, H(3))
    R(a, 1, 7, 62, 8, H(4))
    R(a, 1, 8, 62, 8, H(4))
    R(a, 1, 9, 62, 9, H(6))
    R(a, 0, 10, 63, 10, O)
    R(a, 1, 10, 62, 10, H(3))
    R(a, 0, 11, 63, 11, O)
    a[3:9, 0] = O
    for x in (10, 36, 55):
        a[7:9, x] = H(3)
    for gx, gy, gl in ((4, 4, 8), (22, 5, 9), (47, 4, 7), (12, 7, 8), (41, 8, 9)):
        a[gy, gx:gx + gl] = H(3) if gy % 2 else H(5)
    a[3, 1:3] = H(6)
    # legs under the near edge, with a stretcher
    for lx in (3, 57):
        leg(a, lx, 11, 15, 4)
    R(a, 7, 12, 56, 12, H(2))
    R(a, 7, 13, 56, 13, O)
    if v == 0:  # a cushion
        cushion(a, 17, 0, 44, 9, CO)
        sprite(a, 28, 3, ["CC"], {"C": CO(5)})
        a[1:9, 31] = CO(2)
        a[10, 17:45] = 0
        R(a, 17, 10, 44, 10, O)
        R(a, 18, 10, 43, 10, H(3))
    else:  # a worn plank: dark hollows, a knot, a split
        R(a, 12, 5, 21, 6, H(3))  # P3f5a: hollows one step down, the H(2) read as dirt
        R(a, 28, 5, 34, 5, H(3))
        R(a, 44, 7, 52, 8, H(3))
        R(a, 24, 4, 26, 4, H(5))
        sprite(a, 38, 4, ["OOO", "OHO", "OOO"], {"O": O, "H": H(2)})
        a[3:9, 55] = H(2)
        a[8, 3:7] = H(2)
    return a


def settle():
    a = new(16, 32)
    # the high back: a panelled board, cresting rail at the top
    R(a, 1, 0, 14, 20, O)
    R(a, 2, 1, 13, 1, H(6))
    R(a, 2, 2, 13, 3, H(4))
    a[0, 1] = 0
    a[0, 14] = 0
    R(a, 2, 4, 13, 19, H(3))
    R(a, 2, 4, 2, 19, H(5))
    R(a, 13, 4, 13, 19, H(2))
    for x0, x1 in ((4, 7), (9, 12)):  # two raised panels, a lit top left and a dark lower right
        R(a, x0, 6, x1, 17, O)
        R(a, x0 + 1, 7, x1 - 1, 16, H(4))
        R(a, x0 + 1, 7, x1 - 1, 7, H(6))
        R(a, x0 + 1, 7, x0 + 1, 16, H(5))
        a[16, x0 + 1:x1] = H(2)
    R(a, 2, 4, 13, 4, H(2))
    a[2, 7:9] = H(6)
    # arms with lit tops, scrolled ends
    for x0, lit in ((0, 1), (12, 13)):
        R(a, x0, 15, x0 + 3, 25, O)
        R(a, x0 + 1, 16, x0 + 2, 24, H(3))
        R(a, x0 + 1, 15, x0 + 2, 15, H(6))
        a[16:24, x0 + 1] = H(5)
    # the seat seen from above, a worn lit plank, then the front panel and feet
    R(a, 3, 20, 12, 22, O)
    R(a, 4, 21, 11, 21, H(6))
    R(a, 4, 22, 11, 22, H(4))
    R(a, 3, 23, 12, 23, O)
    R(a, 4, 23, 11, 23, H(5))
    R(a, 3, 24, 12, 29, O)
    R(a, 4, 24, 11, 28, H(3))
    R(a, 5, 25, 10, 27, O)
    R(a, 6, 26, 9, 26, H(4))
    R(a, 4, 24, 4, 28, H(5))
    R(a, 11, 24, 11, 28, H(2))
    for lx in (1, 11):
        R(a, lx, 26, lx + 3, 31, O)
        R(a, lx + 1, 26, lx + 2, 30, H(3))
        R(a, lx + 1, 26, lx + 1, 30, H(5))
    return a


def kitchen_table():
    a = new(80, 32)
    planks = [3, 3, 3, 3]
    joins = [(30, 66), (14, 47, 71), (24, 58), (8, 38, 62)]
    grain = [(6, 5, 8), (36, 5, 9), (52, 5, 7), (20, 9, 8), (60, 9, 6), (74, 10, 4), (8, 13, 6), (34, 14, 9),
             (66, 13, 8), (14, 17, 8), (48, 18, 10), (68, 17, 7)]
    yb = tabletop(a, 0, 79, 3, planks, joins, grain, 3)
    for lx in (2, 74):
        leg(a, lx, yb, 31)
    apron(a, 6, 73, yb, 2)
    put(a, 8, 8, BOWL2)
    put(a, 21, 12, BOWL)
    put(a, 34, 6, LOAF, KEYS_LOAF)
    put(a, 51, 6, BOARD)
    sprite(a, 53, 9, ["IIIIIO", "OIIIII"], KEYS)
    sprite(a, 59, 8, ["DDDoo"], {**KEYS, "o": H(2)})
    put(a, 66, 9, JUG)
    return a


def trestle_table():
    a = new(64, 32)
    planks = [4, 4, 4]
    joins = [(21, 49), (13, 36), (27, 55)]
    grain = [(5, 5, 7), (30, 5, 9), (52, 5, 6), (18, 10, 8), (44, 11, 9), (7, 15, 8), (36, 16, 7), (54, 15, 6)]
    yb = tabletop(a, 1, 62, 3, planks, joins, grain, 4)
    # two trestle ends, each an A of two splayed legs (outer foot one pixel further out every 4 rows)
    for cx in (11, 52):
        for k in range(9):
            for sgn, lit, dark in ((-1, 5, 3), (1, 3, 2)):
                lx = cx + sgn * (3 + k // 4) - (1 if sgn < 0 else 0)
                R(a, lx, yb + k, lx + 2, yb + k, O)
                a[yb + k, lx + 1] = H(lit)
    R(a, 9, yb + 4, 54, yb + 6, O)
    R(a, 10, yb + 4, 53, yb + 4, H(5))
    R(a, 10, yb + 5, 53, yb + 5, H(3))
    R(a, 10, yb + 6, 53, yb + 6, O)
    # a plane, shavings, a mug, a pencil mark
    put(a, 6, 7, PLANE)
    shavings(a, 20, 8)
    shavings(a, 24, 11)
    sprite(a, 28, 9, [".cC", "cC.", "Cc."], KEYS)
    put(a, 42, 6, MUG)
    sprite(a, 50, 10, ["OOOOOO", "OhHHHO", "OOOOOO"], KEYS)
    sprite(a, 33, 13, ["gg"], {"g": AM(3)})
    return a


def turned_chair():
    a = new(16, 32)
    # turned back posts with ball finials, a top rail and three spindles
    for x in (2, 11):
        R(a, x + 1, 0, x + 2, 0, O)
        R(a, x, 1, x + 3, 2, O)
        R(a, x + 1, 1, x + 2, 2, H(5))
        a[2, x + 2] = H(3)
        R(a, x + 1, 3, x + 2, 19, O)
        a[3:19, x + 1] = H(5)
        a[3:19, x + 2] = H(3)
    R(a, 3, 4, 12, 7, O)
    R(a, 4, 5, 11, 5, H(6))
    R(a, 4, 6, 11, 6, H(4))
    for x in (6, 8, 10):
        pass
    for x in (5, 7, 9):
        R(a, x, 8, x, 16, O)
        R(a, x + 1, 8, x + 1, 16, H(4))
        a[11, x + 1] = H(6)
    R(a, 4, 16, 11, 16, O)
    a[16, 5:11] = H(3)
    # the seat seen from above, with a front edge and a seat shadow behind
    R(a, 1, 18, 14, 18, O)
    R(a, 0, 19, 15, 25, O)
    R(a, 1, 19, 14, 19, H(2))
    R(a, 1, 20, 14, 22, H(4))
    R(a, 1, 20, 14, 20, H(5))
    R(a, 1, 21, 3, 21, H(5))
    R(a, 1, 23, 14, 23, H(6))
    R(a, 1, 24, 14, 24, H(3))
    a[22, 6:11] = H(3)
    R(a, 0, 26, 15, 26, 0)
    # turned front legs with a ring, and a stretcher
    for x in (1, 12):
        R(a, x, 26, x + 2, 31, O)
        R(a, x + 1, 26, x + 1, 30, H(4))
        a[26, x + 1] = H(5)
        a[28, x + 1] = H(2)
        a[29, x + 1] = H(5)
    R(a, 4, 29, 11, 29, O)
    a[28, 4:12] = H(3)
    return a


def window_seat():
    a = new(32, 32)
    # a panelled back rail with the wall behind: no window
    R(a, 0, 0, 31, 4, O)
    R(a, 1, 1, 30, 1, H(5))
    R(a, 1, 2, 30, 3, H(4))
    R(a, 1, 3, 30, 3, H(3))
    R(a, 0, 4, 31, 4, O)
    # the long cushion, plump, with piping and buttons
    R(a, 0, 5, 31, 6, O)
    cushion(a, 0, 5, 31, 17, CO, button=False)
    for x in (6, 12, 18, 24):
        a[11, x] = CO(1)
        a[10, x - 1] = CO(5)
        a[12, x] = CO(2)
    R(a, 2, 17, 29, 17, O)
    # a small pillow at the left, a throw over the right end
    sprite(a, 2, 1, [
        "OO......OO",
        "OcOOOOOOdO",
        ".OccccCCdO",
        ".OcCCCCddO",
        ".OCCCCdddO",
        "OdOOOOOOdO",
        "OO......OO",
    ], KEYS)
    sprite(a, 19, 5, [
        "OOOOOOOOOOOO",
        "OWWwWWwWWWWO",
        "OWwWWwWWwWWO",
        "OwWWwWWwWWwO",
        "OWWwWWwWWWwO",
        "OgWgWgWgWgWO",
        "OwWwWgWwWgwO",
        ".OgOOgOOgOO.",
    ], {"O": O, "W": AZ(3), "w": AZ(2), "g": CL(4)})
    a[13, 19:31] = AZ(2)
    a[13, 19:31:2] = CL(4)
    # the base: a plinth, a lit top moulding, and three panels with knobs
    R(a, 0, 18, 31, 31, O)
    R(a, 1, 18, 30, 18, H(6))
    R(a, 1, 19, 30, 19, H(4))
    R(a, 1, 20, 30, 29, H(3))
    R(a, 1, 20, 1, 29, H(5))
    for x0 in (3, 12, 21):
        R(a, x0, 21, x0 + 7, 28, O)
        R(a, x0 + 1, 22, x0 + 6, 27, H(4))
        R(a, x0 + 1, 22, x0 + 6, 22, H(6))
        R(a, x0 + 1, 22, x0 + 1, 27, H(5))
        R(a, x0 + 2, 23, x0 + 5, 26, H(3))
        a[24, x0 + 3] = GD(3)
        a[24, x0 + 4] = GD(2)
    R(a, 1, 29, 30, 29, H(2))
    R(a, 0, 30, 31, 30, O)
    R(a, 1, 30, 30, 30, H(2))
    return a


def sketch_desk():
    a = new(32, 32)
    # the slanted desk top: a lit board, a pencil ledge at the front
    R(a, 0, 6, 20, 21, O)
    R(a, 1, 7, 19, 7, H(6))
    R(a, 1, 8, 19, 16, H(5))
    R(a, 1, 17, 19, 17, H(4))
    R(a, 1, 8, 1, 17, H(6))
    R(a, 19, 8, 19, 17, H(3))
    R(a, 0, 18, 20, 20, O)
    R(a, 1, 18, 19, 18, H(6))
    R(a, 1, 19, 19, 19, H(3))
    # a sheet with a sketch (a roof and a tree in dark pencil), a curled corner
    R(a, 3, 8, 16, 16, O)
    R(a, 4, 9, 15, 15, CL(4))
    R(a, 4, 9, 15, 9, CL(4))
    R(a, 4, 15, 15, 15, CL(3))
    sprite(a, 5, 10, [
        "....d......",
        "...d.d..dd.",
        "..d...d.dd.",
        ".ddddddd.d.",
        ".d.d.d.d.d.",
    ], {"d": ST(1)})
    a[14, 5:15] = SG(3)
    a[8, 15] = 0
    a[9, 15] = CL(2)
    sprite(a, 14, 8, ["O", "O"], KEYS)
    # a pencil on the ledge, with a lead and an eraser
    sprite(a, 5, 18, ["rGGGGGGp"], {"r": FR(3), "G": GD(3), "p": ID})
    # the drawer under the top, and short legs
    R(a, 2, 21, 18, 26, O)
    R(a, 3, 22, 17, 25, H(3))
    R(a, 3, 22, 17, 22, H(4))
    R(a, 4, 23, 16, 25, O)
    R(a, 5, 24, 15, 24, H(2))
    a[24, 9:12] = GD(3)
    for lx in (2, 15):
        leg(a, lx, 26, 31, 3)
    # the easel beside: an A frame, a small canvas on a ledge
    R(a, 24, 0, 26, 2, O)
    R(a, 25, 1, 25, 2, H(5))
    for k in range(29):
        lx = 22 - (k // 8)
        a[3 + k, lx + 2:lx + 4] = O
        a[3 + k, lx + 2] = H(5) if k % 2 == 0 else H(4)
        rx = 28 + (k // 8) if False else 25 + (k // 8)
    for k in range(29):
        rx = 26 + (k // 8)
        a[3 + k, rx:rx + 2] = O
        a[3 + k, rx] = H(3)
    R(a, 27, 3, 28, 8, 0)
    R(a, 21, 4, 31, 16, O)
    R(a, 22, 5, 30, 15, H(4))
    R(a, 23, 6, 29, 14, CL(4))
    R(a, 23, 6, 29, 6, CL(5))
    R(a, 23, 11, 29, 14, SG(3))
    sprite(a, 23, 10, ["....g..", "..ggg.g", ".ggggg."], {"g": SG(3)})
    R(a, 23, 11, 29, 14, SG(3))
    R(a, 23, 12, 29, 12, SG(2))
    sprite(a, 25, 7, ["zz.", "zzz"], {"z": AZ(3)})
    sprite(a, 23, 8, ["zzz...z", ".z....."], {"z": AZ(4)})
    a[8, 28] = GD(4)
    R(a, 22, 17, 30, 18, O)
    R(a, 23, 17, 29, 17, H(6))
    sprite(a, 25, 16, ["O", "R"], {"O": O, "R": FR(3)})
    a[15, 29] = H(3)
    return a


def pot(a, x, ybot, w, h, kind=0):
    """A pot standing on its bottom row ybot: the rim a step lighter, a lit left, a shaded right."""
    ramp = {0: BR, 1: AZ, 2: H, 3: IB and (lambda s: I("silver", min(s, 5)))}[kind]
    y0 = ybot - h + 1
    R(a, x, y0, x + w + 1, y0 + 1, O)
    R(a, x + 1, y0, x + w, y0, ramp(5))
    R(a, x, y0 + 2, x + w + 1, ybot, O)
    R(a, x + 1, y0 + 2, x + w, ybot - 1, ramp(3))
    R(a, x + 1, y0 + 2, x + 1, ybot - 1, ramp(4))
    R(a, x + w, y0 + 2, x + w, ybot - 1, ramp(2))
    a[y0 + 1, x + 1:x + w + 1] = ramp(2)
    a[y0 + 1, x + 1] = ramp(4)
    if kind == 1:
        a[y0 + 3, x + 2:x + w - 1] = ramp(5)


FERN = [
    "d...G...d",
    ".dd.G.dd.",
    "..dgGgd..",
    ".dgGgGgd.",
    "dgGggGggd",
    ".ddgGgdd.",
    "...dGd...",
]
SHRUB = [
    "..dgGd..",
    ".dgGGgd.",
    "dgGgGGgd",
    "dgGGgGgd",
    ".dgGGgd.",
    "..dGGd..",
]
FLOWER = [
    "..R.R...",
    ".RrRrR..",
    "..RrR.y.",
    "d.dg.yyy",
    "dgdGg.y.",
    ".dgG.dg.",
    "..gG.g..",
]
HERB = [
    "...G.G...",
    "..GgGgG..",
    ".gGdgGdg.",
    "gd.gG.dg.",
    "...dG....",
]
SPROUT = [
    ".gG.Gg.",
    "dgGdGgd",
    ".dgGgd.",
    "..dGd..",
]


def plant(a, x, y, rows):
    sprite(a, x, y, rows, {"g": I("leaf", 3), "G": I("leaf", 4), "d": I("leaf", 2), "R": FR(3), "r": FR(4), "y": GD(4)})


def staging_bench(v):
    a = new(32, 32)
    # the bench top seen from above: back edge, boards, lit near edge
    R(a, 0, 15, 31, 15, O)
    R(a, 0, 16, 31, 22, O)
    R(a, 1, 16, 30, 16, H(5))
    R(a, 1, 17, 30, 18, H(4))
    R(a, 1, 19, 30, 19, H(3))
    R(a, 1, 20, 30, 21, H(4))
    R(a, 1, 22, 30, 22, H(6))
    R(a, 0, 23, 31, 23, O)
    R(a, 1, 23, 30, 23, H(3))
    R(a, 0, 24, 31, 24, O)
    for x in (9, 22) if v == 0 else (13, 25):
        a[17:19, x] = H(3)
    a[20:22, 6 if v == 0 else 18] = H(3)
    a[17, 3:8] = H(3)
    a[21, 17:24] = H(5)
    # legs and a low slatted shelf with a seed tray and a sack
    for lx in (1, 27):
        leg(a, lx, 25, 31, 4)
    R(a, 5, 28, 26, 29, O)
    R(a, 5, 28, 26, 28, H(4))
    R(a, 5, 29, 26, 29, H(2))
    R(a, 5, 30, 26, 30, O)
    if v == 0:
        sprite(a, 7, 24, [
            ".OOOOOOOO.",
            "OhHHHHHHdO",
            "OOOOOOOOOO",
        ], KEYS)
        sprite(a, 19, 26, [
            "..OOO..",
            ".OtTTO.",
            "OtTTtdO",
            "OtTtddO",
            "OOOOOOO",
        ], {**KEYS, "t": TH(5), "T": TH(4), "d": TH(3)})
        pot(a, 1, 21, 6, 6, 0)
        plant(a, 0, 10, FERN)
        pot(a, 10, 21, 5, 5, 1)
        plant(a, 10, 14, SPROUT)
        pot(a, 17, 21, 7, 7, 0)
        plant(a, 16, 8, FLOWER)
        pot(a, 26, 21, 4, 4, 2)
        plant(a, 25, 14, SPROUT)
    else:
        sprite(a, 8, 24, [
            ".OOOOOOO..",
            "OhHHHHHHdO",
            "OOOOOOOOOO",
        ], KEYS)
        sprite(a, 19, 26, [
            ".OOOO.",
            "OHhhHO",
            "OHhHHO",
            "OhHHdO",
            "OOOOOO",
        ], {**KEYS, "H": H(4), "h": H(5), "d": H(3)})
        pot(a, 1, 21, 4, 5, 1)
        plant(a, 0, 14, SPROUT)
        pot(a, 8, 21, 7, 7, 0)
        plant(a, 7, 8, SHRUB)
        pot(a, 18, 21, 5, 6, 2)
        plant(a, 16, 9, FERN)
        pot(a, 25, 21, 4, 5, 0)
        plant(a, 25, 15, SPROUT)
    return a


def floor_cushion():
    a = new(16, 16)
    # a round drum cushion seen from above in 3/4: lower rim, side wall, top face, dimple, button, tassels
    for y in range(7, 14):
        for x in range(1, 15):
            d = ((x - 7.5) / 7.0) ** 2 + ((y - 10.0) / 3.5) ** 2
            if d <= 1.0:
                a[y, x] = O if d > .72 else CO(2)
    for y in range(2, 11):
        for x in range(0, 16):
            d = ((x - 7.5) / 7.5) ** 2 + ((y - 6.0) / 4.4) ** 2
            if d <= 1.0:
                inner = ((x - 7.5) / 6.5) ** 2 + ((y - 6.0) / 3.5) ** 2
                t = ((x - 7.5) / 7.5 + (y - 6.0) / 4.4) / 2
                a[y, x] = O if inner > 1.0 else (CO(5) if t < -.35 else CO(2) if t > .35 else CO(3))
    sprite(a, 5, 4, ["..dd..", ".d..d.", ".d..d.", "..dd.."], {"d": CO(2)})
    a[6, 7] = GD(4)
    a[6, 8] = GD(3)
    a[5, 7] = CO(5)
    # a tassel at the lower right
    sprite(a, 13, 10, ["G.", "GG", ".G"], {"G": GD(3)})
    return a


# ---------------------------------------------------------------- P3f3: the six new pieces
def ttop(a, x0, x1, y0, planks, joins, grain, r, thick=3):
    """tabletop() with a ramp: the same 3/4 top (back edge, lengthwise planks, seams, butt joins, grain, lit
    near edge, thickness) in any wood. Returns the row below the top."""
    R(a, x0, y0, x1, y0, O)
    y = y0 + 1
    for i, h in enumerate(planks):
        R(a, x0, y, x1, y + h - 1, r(4))
        R(a, x0 + 1, y, x1 - 1, y, r(5))
        a[y:y + h, x0] = O
        a[y:y + h, x1] = O
        for jx in joins[i]:
            a[y + 1:y + h, jx] = r(3)
        y += h
        if i < len(planks) - 1:
            R(a, x0 + 1, y, x1 - 1, y, r(2))
            a[y, x0] = O
            a[y, x1] = O
            y += 1
    for gx, gy, gl in grain:
        a[gy, gx:gx + gl] = r(3) if (gx + gy) % 2 else r(5)
    R(a, x0, y, x1, y, O)
    R(a, x0 + 1, y, x1 - 1, y, r(6))
    for k in range(thick - 1):
        R(a, x0, y + 1 + k, x1, y + 1 + k, O)
        R(a, x0 + 1, y + 1 + k, x1 - 1, y + 1 + k, r(4) if k == 0 and thick > 2 else r(3))
    R(a, x0, y + thick, x1, y + thick, O)
    a[y, x0 + 1:x0 + 3] = r(6)
    return y + thick + 1


def leg2(a, x, y0, y1, w, r):
    R(a, x, y0, x + w - 1, y1, O)
    R(a, x + 1, y0, x + 1, y1 - 1, r(5))
    R(a, x + 2, y0, x + w - 2, y1 - 1, r(3))
    R(a, x + w - 2, y0, x + w - 2, y1 - 1, r(2))


def apron2(a, x0, x1, y, r):
    R(a, x0, y, x1, y + 1, r(2))
    R(a, x0, y + 2, x1, y + 2, O)
    R(a, x0, y, x1, y, r(3))


def settle2():
    a = new(32, 32)
    # the high back: a panelled board for two, a top rail with a small capping
    R(a, 1, 1, 30, 20, O)
    R(a, 3, 0, 28, 0, O)
    R(a, 2, 1, 29, 1, H(6))
    R(a, 3, 1, 28, 1, H(6))
    R(a, 2, 2, 29, 3, H(4))
    R(a, 2, 4, 29, 19, H(3))
    R(a, 2, 4, 2, 19, H(5))
    R(a, 29, 4, 29, 19, H(2))
    R(a, 2, 4, 29, 4, H(2))
    for x0, x1 in ((4, 14), (17, 27)):  # two raised panels side by side
        R(a, x0, 6, x1, 17, O)
        R(a, x0 + 1, 7, x1 - 1, 16, H(4))
        R(a, x0 + 1, 7, x1 - 1, 7, H(6))
        R(a, x0 + 1, 7, x0 + 1, 16, H(5))
        a[16, x0 + 1:x1] = H(2)
    R(a, 15, 5, 16, 19, H(4))  # the centre stile
    a[2, 14:18] = H(6)
    # arms at both ends with lit tops
    for x0 in (0, 28):
        R(a, x0, 15, x0 + 3, 25, O)
        R(a, x0 + 1, 16, x0 + 2, 24, H(3))
        R(a, x0 + 1, 15, x0 + 2, 15, H(6))
        a[16:24, x0 + 1] = H(5)
    # the seat seen from above: two plump wine cushions on a plank, a lit front edge
    R(a, 3, 20, 28, 24, O)
    R(a, 4, 21, 27, 22, H(4))
    R(a, 4, 23, 27, 23, H(6))
    R(a, 4, 24, 27, 24, H(3))
    cushion(a, 4, 18, 15, 22, CO)
    cushion(a, 16, 18, 27, 22, CO)
    # the front panel with two sunk panels, and feet
    R(a, 3, 25, 28, 29, O)
    R(a, 4, 26, 27, 28, H(3))
    a[26, 4:28] = H(4)
    a[26:29, 4] = H(5)
    a[26:29, 27] = H(2)
    for x0, x1 in ((6, 14), (17, 25)):
        R(a, x0, 26, x1, 28, O)
        R(a, x0 + 1, 27, x1 - 1, 27, H(4))
        a[27, x0 + 1] = H(5)
    for lx in (1, 27):
        R(a, lx, 26, lx + 3, 31, O)
        R(a, lx + 1, 26, lx + 2, 30, H(3))
        R(a, lx + 1, 26, lx + 1, 30, H(5))
    return a


def kitchen_bench5():
    a = new(80, 16)
    R(a, 0, 2, 79, 2, O)  # a seat with depth: back edge, three plank rows with seams, a worn spot
    R(a, 0, 3, 79, 11, O)
    for y0, y1, c in ((3, 4, 4), (6, 7, 4), (9, 9, 4)):
        R(a, 1, y0, 78, y1, H(c))
    R(a, 1, 3, 78, 3, H(5))
    R(a, 1, 6, 78, 6, H(5))
    R(a, 1, 5, 78, 5, H(2))
    R(a, 1, 8, 78, 8, H(2))
    for jx, y0, y1 in ((22, 3, 4), (57, 3, 4), (10, 6, 7), (41, 6, 7), (68, 6, 7), (30, 9, 9), (63, 9, 9)):
        a[y0:y1 + 1, jx] = H(3)
    for gx, gy, gl in ((4, 4, 9), (32, 4, 8), (46, 3, 7), (14, 7, 8), (50, 7, 9), (4, 9, 6), (40, 9, 10),
                       (70, 9, 6)):
        a[gy, gx:gx + gl] = H(3) if gy % 2 else H(5)
    R(a, 30, 6, 40, 7, H(3))  # the worn spot where most people sit
    R(a, 33, 6, 37, 7, H(2))
    a[6, 31:33] = H(4)
    R(a, 1, 10, 78, 10, H(6))  # lit near edge
    a[3:12, 0] = O
    a[3:12, 79] = O
    R(a, 1, 11, 78, 11, H(3))
    R(a, 0, 12, 79, 12, O)
    R(a, 1, 12, 78, 12, H(2))
    R(a, 0, 12, 79, 12, O)
    a[10, 1:3] = H(6)
    for lx in (4, 38, 72):  # three short legs
        leg2(a, lx, 12, 15, 4, H)
    return a


def oak_table(r, planks, joins, grain):
    a = new(48, 32)
    yb = ttop(a, 0, 47, 2, planks, joins, grain, r, 3)
    return a, yb


def smithy_table():
    D = lambda s: H(max(s - 2, 1))  # noqa: E731  the darkest oak
    a = new(48, 32)
    joins = [(20, 33), (10, 28, 42), (24, 38), (14, 31)]
    grain = [(4, 4, 8), (36, 5, 7), (18, 9, 9), (3, 14, 8), (26, 15, 10), (38, 19, 7), (12, 20, 7),
             (30, 21, 6), (16, 4, 5)]
    yb = ttop(a, 0, 47, 2, [4, 4, 4, 4], joins, grain, D, 3)
    for lx in (3, 40):
        leg2(a, lx, yb, 31, 5, D)
        R(a, lx, 29, lx + 4, 29, O)
        R(a, lx + 1, 30, lx + 3, 30, ST(2))
    apron2(a, 8, 39, yb, D)
    # riveted iron straps over the top and down the face, warm dark grey (stone 1 to 3)
    for x in (7, 35):
        R(a, x, 2, x + 4, 25, O)
        a[3:25, x + 1] = ST(3)
        a[3:25, x + 2] = ST(2)
        a[3:25, x + 3] = ST(1)
        a[22, x + 1:x + 4] = ST(4)
        for y in (5, 10, 15, 19):
            a[y, x + 2] = ST(4)
            a[y + 1, x + 2] = ST(1)
        a[24, x + 2] = ST(4)
    # a scorch mark and filings
    R(a, 14, 17, 21, 19, D(2))
    a[18, 15:20] = D(1)
    a[7, 23:26] = D(2)
    a[20, 40:42] = D(2)
    # tongs laid across (splayed handles, a pivot rivet, closed jaws) and a mug
    sprite(a, 13, 9, [
        "OO..............",
        "OLOOOOOOOOOOOOO.",
        ".OLLLLLLLLLLLLLO",
        "..OSSSSSSkSSSSSO",
        ".OLSOOOOOOOOOOO.",
        "OLOO............",
        "OO..............",
    ], {"O": O, "L": ST(3), "S": ST(2), "k": ST(4)})
    put(a, 28, 4, MUG)
    return a


def hatter_table():
    L = lambda s: H(s + 1)  # noqa: E731  the lightest oak
    a = new(48, 32)
    joins = [(18, 34), (9, 27, 41), (22, 37), (13, 30)]
    grain = [(4, 4, 8), (28, 3, 9), (38, 5, 6), (3, 19, 9), (20, 20, 8), (34, 21, 10), (10, 21, 6)]
    yb = ttop(a, 0, 47, 2, [4, 4, 4, 4], joins, grain, L, 3)
    for lx in (3, 41):
        leg2(a, lx, yb, 31, 4, L)
    apron2(a, 8, 39, yb, L)
    # the wine runner (cloth ramp) with a cream border line, woven dashes and a cream fringe
    R(a, 7, 6, 40, 18, O)
    R(a, 8, 7, 39, 17, CC(3))
    R(a, 8, 7, 39, 7, CC(4))
    R(a, 8, 17, 39, 17, CC(2))
    R(a, 8, 8, 8, 16, CC(4))
    R(a, 39, 8, 39, 16, CC(2))
    for x in range(9, 39, 2):
        a[9, x] = CL(3)
        a[15, x] = CL(3)
    for x in range(10, 38, 5):
        a[12, x:x + 2] = CC(2)
    for y in range(8, 17, 2):
        for x0, x1 in ((4, 6), (41, 43)):
            a[y, x0:x1 + 1] = CL(4) if y % 4 == 0 else CL(3)
        a[y, 4] = CL(2)
        a[y, 43] = CL(2)
    # teapot: cream body, gold lid knob, a spout and a handle
    sprite(a, 12, 9, [
        "....OGO.....",
        "...OcCCO....",
        "OOOcccCCdO.O",
        ".OcccCCCdOOO",
        "..OCCCCCddO.",
        "...OddddO...",
        "....OOOO....",
    ], {"O": O, "G": GD(4), "c": CL(4), "C": CL(3), "d": CL(2)})
    # a ribbon reel with the ribbon trailing, and a pin cushion with pins
    sprite(a, 25, 9, [
        "OOOOO.....",
        "OzZZzO....",
        "OzyyzOOOOO",
        "OzZZzyyyyO",
        "OOOOOOOOO.",
    ], {"O": O, "z": AZ(3), "Z": AZ(4), "y": AZ(2)})
    sprite(a, 34, 8, [
        "..g.s",
        "s.OOO",
        ".OCCCO",
        "OCCDDO",
        "ODDDDO",
        ".OOOO.",
    ], {"O": O, "g": GD(4), "s": ST(4), "C": CC(5), "D": CC(3)})
    return a


def young_table():
    P = lambda s: TH(min(s + 1, 7))  # noqa: E731  plain pale pine
    a = new(48, 32)
    joins = [(21, 35), (11, 30), (25, 40), (15, 33)]
    grain = [(4, 4, 7), (26, 5, 8), (3, 9, 6), (33, 9, 9), (5, 14, 9), (24, 15, 7), (36, 14, 6),
             (8, 19, 8), (30, 20, 9)]
    yb = ttop(a, 0, 47, 2, [4, 4, 4, 4], joins, grain, P, 3)
    for lx in (3, 41):
        leg2(a, lx, yb, 31, 4, P)
    apron2(a, 8, 39, yb, P)
    # scuffs, a cup ring and a gouge, by hand
    for x0, y, ln in ((14, 6, 4), (36, 4, 5), (7, 12, 3), (40, 10, 4), (17, 17, 5), (4, 20, 3)):
        a[y, x0:x0 + ln] = P(2)
    a[18, 33:35] = P(2)
    sprite(a, 31, 16, [".PP.", "P..P", ".PP."], {"P": P(2)})
    # a bowl and spoon, a cup, a child's drawing and crumbs
    put(a, 6, 7, BOWL2)
    a[9, 15:18] = O
    a[8, 17:20] = TH(6)
    a[7, 19] = O
    put(a, 24, 8, MUG)
    sprite(a, 33, 6, [
        "OOOOOOOOOO.",
        "OcccccccCcO",
        "OcgGcccffcO",
        "OcGGcdAfccO",
        "OccgccAAccO",
        "OcZZZZZZZcO",
        "OCCCCCCCCCO",
        ".OOOOOOOOOO",
    ], {"O": O, "c": CL(4), "C": CL(3), "d": FR(3), "g": GD(4), "G": GD(3), "f": FR(3), "A": AZ(3),
        "Z": SG(3)})
    for x, y in ((20, 14), (22, 15), (13, 17), (27, 19), (44, 14), (10, 20)):
        a[y, x] = CL(3)
    a[16, 38] = CL(2)
    return a


def rag_runner():
    a = new(48, 32)
    cols = [(CC(2), CC(3), CC(4)), (CL(3), CL(4), CL(4)), (CC(2), CC(3), CC(4)),
            (SG(2), SG(3), SG(4)), (CC(2), CC(3), CC(4)), (CL(3), CL(4), CL(4))]
    body = np.zeros((32, 48), bool)
    for y in range(4, 28):
        for x in range(4, 44):
            dx = max(11 - x, x - 36, 0)  # a rounded rectangle, corner radius 7
            dy = max(11 - y, y - 20, 0)
            if dx * dx + dy * dy <= 7.5 ** 2:
                body[y, x] = True
    for y in range(32):
        for x in range(48):
            if body[y, x]:
                band, c = divmod(x - 4, 4)
                dark, mid, lit = cols[band % len(cols)]
                a[y, x] = mid
                p = (y + c * 3 + band * 2) % 7  # short rag dashes along each stripe, a hand set rhythm
                if p in (0, 1):
                    a[y, x] = dark
                elif p == 4 and c % 2 == 0:
                    a[y, x] = lit
    inner = body & ~(np.roll(body, 1, 0) & np.roll(body, -1, 0) & np.roll(body, 1, 1) & np.roll(body, -1, 1))
    a[inner] = CC(1)  # a dark binding all round
    body2 = body & ~inner
    edge = inner | (np.roll(body, 1, 0) & ~body) | (np.roll(body, -1, 0) & ~body) | \
        (np.roll(body, 1, 1) & ~body) | (np.roll(body, -1, 1) & ~body)
    a[edge & ~body] = O
    a[inner] = CC(1)
    for y in range(10, 22, 2):  # fringe on the short ends
        a[y, 1:4] = CL(3)
        a[y, 0] = CL(2)
        a[y, 44:47] = CL(3)
        a[y, 47] = CL(2)
    return a


FUNCS = {"forge-hearth": forge_hearth, "work-stove": work_stove, "inglenook": inglenook,
         "carved-hearth": carved_hearth, "cook-hearth": cook_hearth, "round-stove": round_stove,
         "cook-range": cook_range, "box-bed": box_bed,
         "diner-table-l": lambda: diner(0), "diner-table-r": lambda: diner(1),
         "diner-bench-0": lambda: bench(0), "diner-bench-1": lambda: bench(1), "sketch-desk": sketch_desk,
         "settle": settle, "kitchen-table": kitchen_table, "trestle-table": trestle_table,
         "turned-chair": turned_chair, "staging-bench-0": lambda: staging_bench(0),
         "staging-bench-1": lambda: staging_bench(1), "window-seat": window_seat,
         "floor-cushion": floor_cushion, "settle-2": settle2, "kitchen-bench-5": kitchen_bench5,
         "smithy-table": smithy_table, "hatter-table": hatter_table, "young-table": young_table,
         "rag-runner": rag_runner}
P3B1 = ["forge-hearth", "work-stove", "inglenook", "carved-hearth", "cook-hearth", "round-stove", "cook-range",
        "box-bed"]
P3F3 = ["settle-2", "kitchen-bench-5", "smithy-table", "hatter-table", "young-table", "rag-runner"]


# P3e and P3f1 recoloured the PNGs by hand after these functions were written: the iron went warm dark grey
# (silver 0 to 2 became stone 1 to 3) and the firebox soot warm near-black (stone 0 became timber 0). P3f5a
# folds both into the output, so a regenerated piece matches the source PNGs.
IRONED = {"forge-hearth", "work-stove", "inglenook", "cook-hearth", "round-stove", "cook-range"}
SOOTED = {"forge-hearth", "inglenook", "carved-hearth", "cook-hearth"}


def recolour(n, a):
    a = a.copy()
    if n in SOOTED:
        keep = a[43, 29] if n == "carved-hearth" else None  # one log end P3f1 left in stone 0
        a[a == ST(0)] = px.INDEX_OF[("timber", 0)]
        if keep is not None:
            a[43, 29] = keep
    if n in IRONED:
        for k in (2, 1, 0):
            a[a == I("silver", k)] = ST(k + 1)
    return a


# ---------------------------------------------------------------- P3f5b: the hand draw round (note 136)
# Thirteen pieces get their texture marks placed one by one from the lists below, on the P3f5a pictures as
# committed (`HAND_BASE`, read with `git show`, so a rerun gives the same result and the hand edited pixels of
# P3e stay). Ops are hand_household's (`fill`, `row`, `p`, `line`, `m`) and these, coordinates in picture pixels,
# tokens as in px (`R3` brick 3, `K2` stone 2, `H4` oak 4, `u0` void, `..` leaves the pixel):
#   brk TOK X0 X1 Y H W..  one course of bricks or stones, rows Y to Y+H-1, columns X0 to X1: a mortar row, a lit
#                          row, then body; each brick W wide (`l` a lighter brick, none on stone; `d` duller), its joint down the right
#                          column. TOK is the body tone; only pixels already of its ramp are touched.
#   ro X Y TOKS            a row of marks over pixels of the same ramp only (soot, chips, cracks)
#   col X Y TOKS           a column of pixels going down from Y
#   colr X Y T N T N ..    a column in runs of token T for N rows
#   swap X0 Y0 X1 Y1 A B   the box's pixels of token A to token B
#   hl X0 X1 Y TOK / vl X Y0 Y1 TOK   a joint line over timber or void pixels only
#   wd X Y TOKS            a row of marks over wood pixels of the token's own ramp only (steps 1 and up; never an
#                          outline or a prop of another ramp): grain dashes, seams, knots
#   alt Y0 Y1 X0 X1 TOKS   one token a row down the box on oak pixels of steps 4 and 5 (a worn leg)
HAND_BASE = "7fffdc45"  # HEAD at the start of P3f5b


def base_pic(name):
    import tempfile
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        f.write(subprocess.run(["git", "show", f"{HAND_BASE}:{rel}"], cwd=ROOT, check=True,
                               capture_output=True).stdout)
        f.flush()
        return np.array(px.read_indexed(f.name))


def hand_pic(name):
    import hand_household as hh

    class SPic(hh.Pic):
        def ramp_at(self, x, y):
            return self.rs(x, y)[0]

        def op_brk(self, tok, x0, x1, y, h, *widths):
            ramp, mid = hh.RAMP[tok[0]], int(tok[1])
            x0, x1, y, h = int(x0), int(x1), int(y), int(h)
            stone = ramp == "stone"
            x = x0
            for wd in widths:
                w, mark = int(wd.rstrip("dl")), wd.lstrip("0123456789")
                body = mid + (1 if mark == "l" and not stone else 0)
                lit = mid if mark == "d" else mid + 1
                for dx in range(w):
                    xx = x + dx
                    if xx > x1:
                        break
                    for dy in range(h):
                        yy = y + dy
                        if not (0 <= yy < self.h and 0 <= xx < self.w) or self.rs(xx, yy)[0] != ramp:
                            continue
                        if dy == 0:
                            s = mid - 1
                        elif dx == w - 1 and dy >= (2 if stone else 1):
                            s = mid - 1
                        elif dy == 1:
                            s = lit
                        else:
                            s = body
                        self.set(xx, yy, ramp, s)
                x += w

        def op_ro(self, x, y, toks):
            for k in range(0, len(toks), 2):
                xx, yy = int(x) + k // 2, int(y)
                if self.rs(xx, yy)[0] == hh.RAMP[toks[k]]:
                    self.put(xx, yy, toks[k:k + 2])

        def op_col(self, x, y, toks):
            for k in range(0, len(toks), 2):
                self.put(int(x), int(y) + k // 2, toks[k:k + 2])

        def op_colr(self, x, y, *runs):
            y = int(y)
            for t, n in zip(runs[::2], runs[1::2]):
                for _ in range(int(n)):
                    self.put(int(x), y, t)
                    y += 1

        def op_swap(self, x0, y0, x1, y1, a, b):
            for yy in range(int(y0), int(y1) + 1):
                for xx in range(int(x0), int(x1) + 1):
                    r, s = self.rs(xx, yy)
                    if r is not None and (px.LETTER[r] + str(s)) == a:
                        self.put(xx, yy, b)

        def _over(self, xx, yy, tok):
            if self.rs(xx, yy)[0] in ("timber", "void"):
                self.put(xx, yy, tok)

        def op_hl(self, x0, x1, y, tok):
            for xx in range(int(x0), int(x1) + 1):
                self._over(xx, int(y), tok)

        def op_vl(self, x, y0, y1, tok):
            for yy in range(int(y0), int(y1) + 1):
                self._over(int(x), yy, tok)

        def op_wd(self, x, y, toks):
            for k in range(0, len(toks), 2):
                xx, yy = int(x) + k // 2, int(y)
                r, st = self.rs(xx, yy)
                if r == hh.RAMP[toks[k]] and st >= 1:
                    self.put(xx, yy, toks[k:k + 2])

        def op_alt(self, y0, y1, x0, x1, toks):
            for k, yy in enumerate(range(int(y0), int(y1) + 1)):
                for xx in range(int(x0), int(x1) + 1):
                    r, s = self.rs(xx, yy)
                    if r == "siding" and s in (4, 5):
                        self.put(xx, yy, toks[2 * k:2 * k + 2])

    pic = SPic(base_pic(name))
    pic.run(HAND[name])
    return pic.a



# forge hearth: sooty chimney courses of uneven bricks, soot dabs of 1 to 3 pixels, jambs of their own courses
FORGE_HEARTH = """
brk R2 15 51 0 4 7 5l 8 6d 4 9l 6
brk R2 15 51 4 5 3 9 6l 7 5d 8 8
brk R2 15 51 9 5 8d 6 4l 9 5 7 7
ro 17 2 R0R0
ro 20 3 R0
ro 33 2 R0R0R0
ro 47 3 R0R0
ro 27 6 R0R0
ro 44 7 R0
ro 21 7 R0R0R0
ro 38 8 R0R0
ro 40 12 R0R0
ro 31 11 R0
ro 17 13 R0
brk R3 6 12 20 4 4 5
brk R3 6 12 24 5 6 3
brk R3 6 12 29 4 3 5
brk R3 6 12 33 4 5 4d
brk R3 6 12 37 3 4l 5
brk R3 6 12 40 5 3 6
brk R3 51 58 20 5 5 6
brk R3 51 58 25 4 3l 7
brk R3 51 58 29 4 6d 4
brk R3 51 58 33 5 4 6
brk R3 51 58 38 3 7 3
brk R3 51 58 41 4 2 8
ro 9 22 R2
ro 55 23 R2R2
ro 8 31 R2
ro 54 41 R2R2R2
hl 17 26 30 M1
hl 29 40 30 M1
hl 17 21 34 M1
hl 24 45 34 M1
hl 17 30 38 M1
hl 33 44 38 M1
vl 20 31 33 M1
vl 41 31 33 M1
vl 25 35 37 M1
vl 43 35 37 M1
vl 19 39 41 M1
"""

# inglenook: the band and jambs in courses of their own heights and block widths; the back joints by hand
INGLENOOK = """
brk K3 1 46 0 3 9 7l 6 11d 8 5
brk K3 1 46 3 5 5 10 7d 6 9l 8 12
brk K3 1 46 8 4 12 6 8l 5 9 7d 8
fill 1 11 46 11 K2
brk K3 1 7 18 4 4 5
brk K3 1 7 22 5 6 2
brk K3 1 7 27 3 3 6
brk K3 1 7 30 5 5 3d
brk K3 1 7 35 4 2 7l
brk K3 1 7 39 4 6 3
brk K3 1 7 43 2 7
brk K3 40 46 18 4 3 5
brk K3 40 46 32 4 5 3
brk K3 40 46 36 5 2 6
brk K3 40 46 41 4 4 4
swap 12 30 34 36 u0 M0
hl 13 21 32 u0
hl 25 31 32 u0
hl 14 24 35 u0
hl 27 34 35 u0
vl 19 33 34 u0
vl 30 33 34 u0
vl 16 30 31 u0
"""

# carved hearth: two vines of their own, the paddle tail with scales placed unevenly, jambs of uneven courses
CARVED_HEARTH = """
swap 7 5 27 11 H1 H3
swap 7 5 27 11 H5 H3
swap 7 5 27 11 H6 H3
swap 7 5 27 11 H2 H3
swap 50 5 72 11 H1 H3
swap 50 5 72 11 H5 H3
swap 50 5 72 11 H6 H3
swap 50 5 72 11 H2 H3
row 11 5 H6
row 10 6 H5H6H5
row 11 7 H6
row 21 5 H6H6
row 20 6 H5H6H6H5
row 21 7 H6H6
row 7 7 H5
row 27 7 H6
row 7 8 H5H5H5H5H5H5H5H5H5H5H5H5H5H5H5H5H5H5H5H5H5
row 8 9 H1
row 13 9 H1H1
row 16 9 H5H6H5
row 17 10 H6
row 18 10 H1
row 19 9 H1
row 24 9 H1H5H6
row 26 10 H1
row 62 5 H6
row 62 6 H5H6H5
row 63 7 H6
row 52 7 H5H6H5
row 53 5 H6
row 53 6 H5H6H5
row 70 7 H6
row 69 8 H5H6H5
row 50 9 H5H5H5H5H5H5H5
row 51 10 H1
row 57 8 H5H5H5H5
row 61 7 H5H5H5H5
row 65 8 H5H5H5H5
row 69 9 H5H5H5H5
row 58 9 H5H6
row 59 10 H1
row 66 9 H5H6H5
row 67 10 H1
row 72 7 H6
row 55 10 H1
swap 31 6 47 9 H3 H5
row 34 6 H3
row 39 6 H3
row 43 6 H3
row 36 7 H3
row 41 7 H3
row 33 8 H3
row 38 8 H3
row 42 8 H3
row 45 8 H3
row 35 9 H3
row 40 9 H3
row 44 9 H3
brk K3 1 16 15 4 9 7
brk K3 1 16 19 5 4 8 6
brk K3 1 16 24 4 10 8
brk K3 1 16 28 5 6 5 7
brk K3 1 16 33 3 3 9 6
brk K3 1 16 36 5 8 10
brk K3 1 16 41 4 5 5 8
brk K3 63 78 15 3 8 8
brk K3 63 78 18 5 5 6 5
brk K3 63 78 23 4 11 7
brk K3 63 78 27 4 3 7 8
brk K3 63 78 31 5 9 9
brk K3 63 78 36 3 6 5 7
brk K3 63 78 39 6 4 9 5
swap 24 29 56 38 u0 M0
hl 24 36 29 u0
hl 40 56 29 u0
hl 24 31 34 u0
hl 34 50 34 u0
hl 53 56 34 u0
vl 33 30 33 u0
vl 46 30 33 u0
vl 53 30 32 u0
vl 28 35 38 u0
vl 40 35 38 u0
vl 50 35 38 u0
"""

# cook hearth: stack, mantel band and the two narrow jambs in courses of their own
COOK_HEARTH = """
brk K3 11 21 -1 4 6 7
brk K3 11 21 3 3 3 9
brk K3 11 21 6 3 8 5
brk K3 2 29 8 4 9 7l 8 6d
brk K3 2 29 12 3 6 8 5l 11
fill 2 14 29 14 K2
brk K3 2 4 18 5 2 4
brk K3 2 4 23 4 4
brk K3 2 4 27 5 3 3
brk K3 2 4 32 4 4
brk K3 2 4 36 4 2 4
brk K3 2 4 40 5 3 3
brk K3 27 29 18 4 3
brk K3 27 29 22 5 2 3
brk K3 27 29 27 4 3
brk K3 27 29 31 5 2 3
brk K3 27 29 36 4 3
brk K3 27 29 40 5 1 4
swap 9 32 22 38 u0 M0
vl 11 32 34 u0
vl 17 32 33 u0
vl 20 34 34 u0
hl 9 14 35 u0
hl 17 22 35 u0
vl 14 36 38 u0
vl 19 36 37 u0
"""

# cook range: the brick surround in uneven courses, the two jamb columns by hand, the pan hooks each its own
COOK_RANGE = """
brk R3 2 30 0 4 5 7 6 4l 8d 5
brk R3 2 30 7 5 7 4d 9 6 5 4l
brk R3 2 30 12 4 4 8 5l 6 9
brk R3 2 30 16 4 9 5l 7 6 4
col 2 20 R2R4R3R3R3R2R4R3R2R4R3R3R3R3R2R4R3R3R2R4R3R3R3R2R4R3R3
col 29 20 R2R4R3R3R2R4R3R2R4R3R3R3R3R2R4R3R3R3R2R4R3R3R2R4R3R3R3
row 16 9 K1
row 24 8 K1
row 7 9 K2
"""

# work stove: the rivets scattered, the right iron a lid of its own with a knob
WORK_STOVE = """
p 30 22 stone 1
p 38 22 stone 1
p 9 36 stone 1
p 21 21 stone 3
p 37 23 stone 3
p 10 29 stone 3
p 14 36 stone 3
p 28 37 stone 3
row 9 12 K1K2
row 34 9 H0H0
row 32 10 H0H0K3K2H0H0
row 32 11 H0K2K2K1K2u0H0
row 32 12 H0K2K1K1u0u0H0
row 31 13 H0K2K1K1K2K1K1H0H0H0H0
row 31 14 H0K1K1K2K1K1K1H0K2u0H0
"""

# round stove: rivets scattered, the shaded side broken up by hand, chips and a crack in the stone slab
ROUND_STOVE = """
p 21 21 stone 1
p 8 26 stone 1
p 23 26 stone 1
p 9 31 stone 1
p 22 31 void 0
p 7 25 stone 3
p 11 30 stone 3
p 22 22 stone 3
p 24 29 stone 3
p 22 27 void 0
p 21 30 void 0
p 21 29 stone 1
p 19 33 stone 1
p 18 34 void 0
p 14 35 stone 1
p 10 34 stone 2
p 8 32 stone 2
row 6 43 K2K3K3K2K3
row 21 44 K2K2K3K2
row 14 41 K4K3
row 24 41 K3K4
row 3 42 K2
row 27 43 K2K2
row 17 45 K2K2
p 9 40 stone 4
p 20 42 stone 4
p 23 44 stone 2
p 12 43 stone 4
"""

# box bed: the curtain folds drift down each column, drawer panels each their own
BOX_BED = """
colr 17 10 c3 6 c4 4 c3 7 c4 3 c3 2
colr 18 10 c4 8 c3 3 c4 6 c3 5
colr 19 10 c2 5 c3 3 c2 9 c3 2 c2 3
colr 20 10 c3 9 c4 4 c3 9
colr 21 10 c4 6 c3 4 c4 7 c3 5
colr 22 10 c2 12 c3 3 c2 7
colr 23 10 c3 4 c2 3 c3 15
colr 24 10 c4 10 c3 3 c4 9
colr 25 10 c2 7 c3 2 c2 13
row 17 32 c3c2c3c4c2c2
row 5 41 H5H6H6H6H5H6H6H6H6
row 5 42 H4H3g3g2H3H3H3H4H4
row 5 43 H4H3H3H3H3H3H4H3H4
row 5 44 H2H2H2H1H2H2H2H2H2
row 19 41 H6H6H5H6H6H6H6H6H6
row 19 42 H4H3H3H3H3g3g2H4H4
row 19 43 H4H3H3H4H3H3H3H3H4
row 19 44 H2H2H2H2H2H2H2H1H2
"""

# window seat: tufts placed by hand, the throw woven by hand, the three drawer fronts each their own
WINDOW_SEAT = """
swap 1 10 19 12 c5 c3
swap 1 10 19 12 c1 c3
swap 1 10 19 12 c2 c3
row 4 9 c5
row 4 10 c1
row 4 11 c2
row 11 10 c5
row 11 11 c1
row 11 12 c2
row 17 9 c5
row 17 10 c1
row 17 11 c2
row 20 6 b3b2b3b3b3b2b2b3b3b3
row 20 7 b3b3b2b3b3b3b2b3b2b3
row 20 8 b2b3b3b3b2b3b3b3b3b2
row 20 9 b3b3b2b3b3b2b3b3b2b2
row 20 10 b3m4b3b3m4b3b3m4b2b3
row 20 11 b2b3b2m4b3b2b3b3m4b2
row 24 12 H0
row 21 12 m4
row 23 12 m4
row 27 12 m4
row 29 12 m4
row 19 13 m4b2b2m4b2m4b2b2m4b2m4b2
row 4 22 H5H6H6H6H6H6
row 4 23 H5H3H3H3H3H4
row 4 24 H5H3g3g2H3H4
row 4 25 H5H3H3H3H3H4
row 4 26 H5H3H3H3H3H4
row 4 27 H5H4H4H4H4H4
row 13 22 H5H6H5H6H6H6
row 13 23 H5H3H4H3H3H4
row 13 24 H5H3H3g3g2H4
row 13 25 H5H3H3H4H3H4
row 13 26 H5H3H3H3H3H4
row 13 27 H5H4H4H3H4H4
row 22 22 H5H6H6H6H5H6
row 22 23 H5H3H3H3H4H4
row 22 24 H5H3H3H3g3g2
row 22 25 H5H3H3H3H3H4
row 22 26 H5H3H4H3H3H4
row 22 27 H5H4H4H4H3H4
"""

SKETCH_DESK = """
alt 19 31 20 23 H5H4H4H5H5H4H5H4H4H5H4H4H5
"""

STAGING_0 = """
row 4 22 H5H5H5
row 12 22 H5H5
row 19 22 H5H5H5H5
row 27 22 H5H5
row 7 23 H2H2H2
row 15 23 H2H2H2H2
row 24 23 H2H2
row 3 27 H4
row 12 28 H5H5H5
row 24 28 H5H5
row 10 29 H1H1
row 20 29 H1H1H1
row 29 28 H3
"""

STAGING_1 = """
row 2 22 H5H5
row 9 22 H5H5H5H5
row 17 22 H5H5
row 25 22 H5H5H5
row 5 23 H2H2
row 12 23 H2H2H2
row 21 23 H2H2H2H2
row 28 23 H2
row 4 26 H3
row 14 28 H5H5
row 26 28 H5H5H5
row 13 29 H1H1H1
row 22 29 H1H1
row 29 27 H3
"""

# floor cushion: hand placed creases running from the tuft
FLOOR_CUSHION = """
p 5 8 cloth 2
p 6 9 cloth 2
p 12 6 cloth 2
"""

HAND = {"floor-cushion": FLOOR_CUSHION, "forge-hearth": FORGE_HEARTH, "work-stove": WORK_STOVE, "inglenook": INGLENOOK,
        "carved-hearth": CARVED_HEARTH, "cook-hearth": COOK_HEARTH, "round-stove": ROUND_STOVE,
        "cook-range": COOK_RANGE, "box-bed": BOX_BED, "sketch-desk": SKETCH_DESK,
        "staging-bench-0": STAGING_0, "staging-bench-1": STAGING_1, "window-seat": WINDOW_SEAT}

# ---------------------------------------------------------------- P3f5c1: the tables (note 136)
# Each table's loop and formula marks (plank seams at a fixed spacing, grain tone by (x + y) % 2, butt joins from a
# list, strap rivets every 5 rows, runner dashes every 2 and 5, fringe every 2 rows) are cleared to the body tone
# of the plank rows and placed again by hand: seams broken and darkened here and there, grain dashes each their own
# place, length and tone, knots, joins, legs and aprons with their own nicks.
_BAND = "swap 0 {a} {w} {b} {t} {body}\n"


def _clear(w, bands, toks, body, rows=(5, 18), first=None):
    """swap lines: the one tone over the rows, others only on the body rows of each plank."""
    out = ""
    for t in toks[:1]:
        out += _BAND.format(a=rows[0], b=rows[1], w=w, t=t, body=body)
    for t in toks[1:]:
        for a, b in bands:
            out += _BAND.format(a=a, b=b, w=w, t=t, body=body)
    return out


DINER_CLEAR = _clear(63, [(5, 6), (9, 10), (13, 14), (17, 18)], ["H3", "H5"], "H4")
DINER = """
colr 18 5 H3 2
colr 55 5 H3 2
colr 90 5 H3 2
colr 123 5 H3 2
colr 14 9 H3 2
colr 38 9 H3 2
colr 72 9 H3 2
colr 109 9 H3 2
colr 23 13 H3 2
colr 44 13 H3 2
colr 83 13 H3 2
colr 108 13 H3 2
colr 12 17 H3 2
colr 40 17 H3 2
colr 74 17 H3 2
colr 118 17 H3 2
wd 3 5 H3H3H5H3
wd 55 5 H5H5H3H3H3
wd 85 5 H5H3H3H3H3H5H5H3
wd 26 6 H3H5H3H3H3H5H5H3H3H3H3
wd 70 6 H3H3H3H5H3H3H3
wd 2 9 H3H5H3H3H3H5H5
wd 36 9 H5H3H3H3H3H3H5
wd 85 9 H3H3H3H3H5H5H3H3H3
wd 9 10 H3H3H5H3H3H3
wd 73 10 H3H3H5H5H3H3H3
wd 121 10 H3H5H3H3
wd 38 13 H3H3H3H3H5H3H3H3H3
wd 67 13 H3H3H3H3H5H3
wd 110 13 H3H3H5H3H3H3H3
wd 33 14 H5H3H3H3H3H3H5H5
wd 114 14 H5H5H3H3H3
wd 20 17 H5H5H3H3H3H3H3H3H5H3
wd 56 17 H3H3H3H5
wd 80 17 H3H5H3H3H3H3H3H5
wd 8 18 H3H3H3H5H3
wd 69 18 H3H3H5H3
wd 108 18 H3H5H3H3
wd 25 7 H3H3
wd 41 7 H1
wd 75 7 H3H3
wd 110 7 H1H1H1
wd 9 11 H3H3H3
wd 33 11 H1H1
wd 52 11 H3H4
wd 84 11 H1
wd 119 11 H4H3
wd 17 15 H3H3
wd 46 15 H1
wd 58 15 H3H3H3
wd 98 15 H3H3H3
wd 116 15 H1H1
wd 30 9 H3H2H3
wd 30 10 H2H2H2
wd 97 13 H3H3
wd 96 14 H3H2H2H3
wd 101 18 H3H2H3
wd 3 26 H3
wd 4 29 H3
wd 59 24 H4
wd 60 27 H3
wd 59 30 H4
wd 67 25 H4
wd 68 28 H3
wd 67 29 H3
wd 123 24 H3
wd 124 27 H4
wd 123 30 H4
wd 14 23 H4H4
wd 31 24 H3H3
wd 47 23 H4
wd 55 24 H3H3H3
wd 78 23 H4H4H4
wd 91 24 H3H3
wd 105 23 H4
wd 114 24 H3H3
"""


def diner_hand(side):
    out = DINER_CLEAR
    for line in DINER.strip().splitlines():
        op, x, y, rest = line.split(" ", 3)
        x, n = int(x), (2 if op == "colr" else len(rest) // 2)
        w = 1 if op == "colr" else n
        if side == 0 and x + w <= 62:
            out += line + "\n"
        elif side == 1 and x >= 66:
            out += f"{op} {x - 64} {y} {rest}\n"
    return out


KITCHEN_TABLE = _clear(79, [(5, 6), (9, 10), (13, 14), (17, 18)], ["H3", "H5"], "H4") + """
colr 17 5 H3 2
colr 47 5 H3 2
colr 70 5 H3 2
colr 19 9 H3 2
colr 32 9 H3 2
colr 64 9 H3 2
colr 17 13 H3 2
colr 40 13 H3 2
colr 61 13 H3 2
colr 76 13 H3 2
colr 10 17 H3 2
colr 31 17 H3 2
colr 52 17 H3 2
colr 71 17 H3 2
wd 3 5 H3H3H5H3H3
wd 54 5 H3H3H3H5
wd 28 6 H3H3H3H3H3H5
wd 2 9 H3H3H5H3H3H3
wd 44 9 H5H3H3H3
wd 30 10 H3H5H3H3H3H3
wd 29 13 H5H3H3H3H3H3H5
wd 66 13 H3H5H3H3H3
wd 45 14 H3H3H5H5H3
wd 3 17 H3H3H5H3
wd 34 17 H5H3H3H3H3H3H5
wd 18 18 H3H3H3H5H5H3
wd 64 18 H3H3H5H3
wd 28 7 H3H3H3
wd 62 7 H1
wd 14 11 H3H3
wd 55 11 H1H1H1
wd 36 15 H3
wd 69 15 H3H3H3H4
wd 46 10 H3H2H2H3
wd 47 9 H3H3
wd 13 18 H3H2H3
wd 3 25 H4
wd 4 29 H3
wd 76 27 H3
wd 75 30 H4
wd 20 23 H4H4
wd 34 24 H3H3
wd 52 23 H4
wd 63 24 H3H3H3
"""

TRESTLE_TABLE = _clear(62, [(5, 7), (10, 12), (15, 17)], ["H3", "H5"], "H4", rows=(5, 17)) + """
colr 13 5 H3 2
colr 36 5 H3 3
colr 58 5 H3 3
colr 30 10 H3 3
colr 46 10 H3 3
colr 11 15 H3 3
colr 24 15 H3 3
colr 54 15 H3 3
wd 3 5 H3H3H5H3
wd 41 5 H3H3H5H3
wd 28 6 H3H5H3H3H3H3H5
wd 22 7 H3H3H5H3H3
wd 26 10 H3H3H3H3H5H3
wd 31 11 H3H3H3H5H3H3H3
wd 4 12 H3H3H3H3H5H3
wd 36 12 H3H3H3H3H3H5H5H3
wd 21 15 H5H3H3H3
wd 8 16 H3H3H3H3H5H3H3
wd 47 16 H3H5H3H3H3H3
wd 52 17 H5H3H3H3H3
wd 33 16 H3H2H2H3
wd 34 15 H3H3
wd 14 12 H3H2H3
wd 24 8 H3H3
wd 44 8 H1H1
wd 60 8 H3
wd 12 13 H3H3H3
wd 35 13 H1
wd 51 13 H3H3
wd 8 25 H3
wd 7 29 H2
wd 15 24 H5
wd 16 28 H4
wd 49 26 H3
wd 48 30 H4
wd 56 25 H4
wd 57 29 H5
wd 18 27 H4H4
wd 30 27 H3H3H4
wd 41 27 H4H4H4
wd 14 28 H2H2
wd 36 28 H4H4H4
wd 47 28 H2
"""

SMITHY_TABLE = _clear(46, [(4, 6), (9, 11), (14, 16), (19, 21)], ["H1", "H3"], "H2", rows=(4, 21)).replace(
    "swap 0 4 46 21 H1 H2\n", "") + "".join(
    f"swap 0 {a} 46 {b} H1 H2\n" for a, b in ((4, 6), (9, 11), (14, 16), (19, 21))) + """
wd 15 18 H3H3H3H3H3
colr 9 5 K2 2
colr 9 10 K2 2
colr 9 15 K2 2
colr 9 19 K2 2
colr 37 5 K2 2
colr 37 10 K2 2
colr 37 15 K2 2
colr 37 19 K2 2
col 9 3 K4K1
col 9 9 K4K1
col 9 14 K4K1
col 9 20 K4K1
col 37 6 K4K1
col 37 11 K4K1
col 37 17 K4K1
col 37 20 K4K1
p 8 13 stone 2
p 8 16 stone 2
p 10 7 stone 2
p 10 18 stone 2
p 36 9 stone 2
p 36 15 stone 2
p 38 13 stone 3
p 38 20 stone 3
colr 18 4 H1 3
colr 45 4 H1 3
colr 31 9 H1 3
colr 42 9 H1 3
colr 4 14 H1 3
colr 32 14 H1 3
colr 16 19 H1 3
colr 28 19 H1 3
wd 2 4 H3H3H3H3
wd 41 4 H3H3H3H3H3H3
wd 14 6 H3H3H3H3H3
wd 2 9 H3H3H3H3H3
wd 41 9 H3H3H3H3
wd 29 11 H3H3H3H3H3H3H3
wd 30 14 H3H3H3H3
wd 16 16 H3H3H3H3H3H3H3H3H3
wd 22 19 H3H3H3H3H3H3
wd 24 20 H3H3H3H3H3H3H3H3
wd 20 21 H3H1H1H1H1H1
wd 20 7 H2H2
wd 41 7 H2H3H2
wd 14 12 H2H2H2
wd 28 12 H2
wd 44 12 H2H2
wd 30 17 H2H2
wd 6 17 H2
wd 15 17 H1H1H1H1
wd 16 18 H1H1H1
wd 14 19 H1H1H1H1H1
wd 16 20 H1H1H1H1H1H1
wd 18 21 H1H1
wd 43 10 H3H3
wd 43 11 H1H1H1
wd 21 6 H3H1H1H3
wd 41 21 H3
wd 4 27 H2
wd 6 26 H3
wd 41 28 H2
wd 43 27 H3
wd 42 26 H2
wd 14 26 H2H2
wd 12 27 H2
wd 22 26 H2H2H2
wd 31 27 H2H2
"""

HATTER_TABLE = (
    "swap 1 3 46 3 H4 H6\n" + "".join(f"swap 1 {a} 46 {b} {t} H5\n" for a, b in ((4, 6), (9, 11), (14, 16), (19, 21))
                                       for t in ("H4", "H6")) + """
swap 9 9 38 9 m3 c3
swap 9 15 38 15 m3 c3
swap 9 12 38 12 c2 c3
fill 4 8 6 8 H6
fill 4 9 6 11 H5
fill 4 12 6 12 H3
fill 4 13 6 13 H6
fill 4 14 6 16 H5
fill 41 8 43 8 H6
fill 41 9 43 11 H5
fill 41 12 43 12 H3
fill 41 13 43 13 H6
fill 41 14 43 16 H5
wd 2 4 H4H4H6H4
wd 22 5 H4H4H4H4H6
wd 12 3 H5H5
wd 30 3 H5H5H5
wd 43 3 H5
colr 12 4 H4 2
colr 31 4 H4 2
colr 2 9 H4 3
colr 44 9 H4 3
colr 3 14 H4 3
colr 45 14 H4 2
wd 1 9 H4H4H6
wd 44 10 H4H4H4
wd 2 15 H4H4H4H6
wd 44 15 H4H6H4
wd 2 7 H4
wd 44 7 H2H2
wd 3 17 H2H2
wd 45 17 H4
wd 2 19 H4H4H4H6H4H4
wd 22 20 H4H4H6H4H4H4
wd 31 21 H4H6H4H4H4
colr 6 19 H4 2
colr 21 19 H4 3
colr 38 19 H4 3
row 9 9 m3m3c3m3c3c3m3
row 19 9 m3c3c3m3m3c3
row 30 9 c3m3m3c3
row 9 15 m3m3c3c3m3c3m3
row 20 15 m3m3c3m3c3c3m3m3m3c3m3c3c3c3m3m3c3m3
ro 10 12 c2c2
ro 16 12 c2
ro 9 10 c2
ro 31 10 c2c2
ro 11 14 c2
ro 20 14 c2c2
ro 29 14 c2
ro 36 14 c2c2c2
ro 11 16 c2
ro 22 16 c2c2c2
ro 33 16 c2c2
ro 15 8 c2c2
ro 24 8 c2
row 4 8 m2m3m4
row 5 10 m2m3
row 3 12 m2m3m4m3
row 4 15 m2m3m3
row 41 9 m4m3
row 41 11 m4m3m2m2
row 41 13 m3m2
row 41 14 m4
row 41 16 m3m3m2
wd 5 28 H4
wd 4 30 H5
wd 5 27 H2
wd 43 27 H4
wd 42 29 H5
wd 43 30 H2
wd 14 27 H2H2
wd 28 26 H5H5
wd 34 27 H4H4H4
""")

YOUNG_TABLE = "".join(f"swap 1 {a} 46 {b} {t} t5\n" for a, b in ((4, 6), (9, 11), (14, 16), (19, 21))
                      for t in ("t3", "t4", "t6")) + """
row 32 18 t6t6t6
colr 11 4 t4 3
colr 30 4 t4 3
colr 16 9 t4 3
colr 45 9 t4 3
colr 7 14 t4 3
colr 34 14 t4 3
colr 24 19 t4 3
colr 43 19 t4 3
wd 2 4 t4t4t6t4
wd 27 4 t4t6t4t4t4
wd 17 6 t4t4t4t4t6t4
wd 20 9 t6t4t4t4t4t4t6
wd 2 14 t4t4t4t6t4t4
wd 38 14 t4t4t6t4t4t4
wd 20 15 t4t4t4t4t4t6
wd 38 16 t4t4t4t4t6
wd 18 19 t4t4t4t6
wd 40 19 t6t4t4t4
wd 27 20 t4t6t4t4
wd 25 21 t6t4t4t4t4t4t4
wd 17 5 t4t3t3t4
wd 28 20 t3t3
wd 11 7 t4t4
wd 31 7 t4
wd 25 7 t5
wd 41 12 t4t4t4
wd 18 12 t5t5
wd 36 17 t5t5t5
wd 9 17 t4
wd 31 17 t3
wd 34 17 t3
row 32 18 t4t4
wd 40 18 t4t4t3
wd 5 27 t4
wd 4 29 t4
wd 5 30 t4
wd 42 26 t4
wd 43 28 t4
wd 42 30 t5
wd 14 27 t4t4
wd 24 26 t6t6
wd 31 27 t4t4t4
wd 20 26 t3
"""

HAND.update({"diner-table-l": diner_hand(0), "diner-table-r": diner_hand(1), "kitchen-table": KITCHEN_TABLE,
             "trestle-table": TRESTLE_TABLE, "smithy-table": SMITHY_TABLE, "hatter-table": HATTER_TABLE,
             "young-table": YOUNG_TABLE})
P3F5C1 = ["diner-table-l", "diner-table-r", "kitchen-table", "trestle-table", "smithy-table", "hatter-table",
          "young-table"]

# ---------------------------------------------------------------- P3f5c2: the seats and the runner (note 136)
# The last 7 pieces. The grain dash loops (tone by row parity), the paired panels, the 1 px spindle alternation and
# the runner's every 4 pixel stripes and (y + 3c + 2band) % 7 dashes are cleared and placed by hand. Grain is few
# and long (4 to 10 px), mid tone; dark only at joins, knots and nicks; boards left partly bare.
BENCH_CLEAR = """
swap 4 4 11 4 H5 H4
swap 47 4 53 4 H5 H4
swap 12 7 19 7 H3 H4
"""
BENCH_0 = BENCH_CLEAR + """
wd 2 5 H3H3H3H3H3H3
wd 12 7 H3H3H3H3H3
wd 3 8 H5H5H5H5
wd 49 4 H3H3H3H3H3H3H3
wd 47 5 H5H5H5H5
wd 56 7 H3H3H3H3H3H3H3
wd 52 8 H5H5H5
p 31 1 cloth 5
p 31 2 cloth 4
fill 31 3 31 7 c3
fill 30 4 30 4 c3
fill 29 3 29 3 c3
fill 32 2 32 4 c2
fill 31 5 31 6 c2
p 25 4 cloth 1
p 24 3 cloth 5
p 38 6 cloth 1
p 37 5 cloth 5
p 21 6 cloth 2
p 22 6 cloth 2
p 41 4 cloth 2
p 41 5 cloth 2
wd 4 13 H3
wd 5 14 H1
wd 58 12 H3
wd 59 13 H1
wd 58 14 H3
"""
BENCH_1 = BENCH_CLEAR + """
swap 22 5 27 5 H3 H4
swap 41 8 43 8 H5 H4
wd 2 5 H3H3H3H3H3H3H3
wd 13 8 H3H3H3H3H3H3
wd 21 4 H3H3H3H3H3H3
wd 30 8 H3H3H3H3H3H3H3
wd 43 4 H5H5H5H5
wd 57 5 H3H3H3H3H3
wd 37 5 H5
wd 41 5 H5
wd 4 12 H3
wd 5 14 H1
wd 59 12 H3
wd 58 14 H3
wd 59 13 H1
"""
KITCHEN_BENCH_5 = """
swap 4 4 12 4 H5 H4
swap 32 4 39 4 H5 H4
swap 46 3 52 3 H3 H5
swap 14 7 21 7 H3 H4
swap 50 7 58 7 H3 H4
swap 4 9 9 9 H3 H4
swap 40 9 49 9 H3 H4
swap 70 9 75 9 H3 H4
wd 6 4 H3H3H3H3H3H3H3
wd 33 4 H3H3H3H3H3
wd 62 4 H3H3H3H3H3H3H3H3
wd 12 7 H3H3H3H3H3H3
wd 47 7 H3H3H3H3H3H3H3H3
wd 72 7 H3H3H3H3H3
wd 7 9 H3H3H3H3H3H3H3
wd 44 9 H3H3H3H3H3H3
wd 66 9 H3H3H3H3
wd 16 3 H4H4H4
wd 74 7 H2H2
wd 73 7 H5
wd 76 7 H5
wd 5 13 H3
wd 6 14 H1
wd 39 14 H3
wd 40 13 H1
wd 73 12 H3
wd 74 13 H3
wd 73 14 H4
"""
SETTLE = """
wd 6 7 H5
wd 6 10 H2
wd 6 11 H3
wd 10 9 H4
wd 11 12 H2
wd 11 11 H5
wd 10 3 H3H3
wd 3 3 H5H5
wd 4 2 H3H3H3
wd 7 21 H5H5
wd 5 22 H3H3H3
wd 2 15 H5
wd 2 21 H2
wd 1 19 H4
wd 14 16 H3
wd 13 17 H2
wd 14 20 H5
wd 3 29 H2
wd 2 28 H3
wd 13 27 H4
wd 12 30 H3
wd 13 30 H2
"""
SETTLE_2 = """
wd 9 7 H5
wd 9 11 H2
wd 9 12 H2
wd 10 13 H3
wd 6 15 H3
wd 22 11 H2
wd 21 11 H5
wd 24 9 H3
wd 24 10 H3
wd 20 7 H5
col 15 9 H3H3H3H3
col 16 13 H5H5
wd 4 2 H3H3H3
wd 22 3 H3H3H3H3H3H3H3
wd 8 3 H5H5
wd 8 23 H5H5H5
wd 20 23 H5
wd 2 15 H5
wd 2 20 H2
wd 29 21 H2
wd 30 16 H3
wd 30 22 H2
wd 3 28 H2
wd 2 30 H3
wd 28 27 H3
wd 29 29 H2
wd 11 27 H3H3
wd 20 27 H3
"""
TURNED_CHAIR = """
col 6 8 H5H5H4H4H4H4H3H3
col 8 8 H4H5H6H6H5H4H4H3
col 10 8 H4H4H4H5H4H4H6H4
wd 3 1 H6
wd 12 2 H4
wd 3 9 H4H4H4
wd 4 12 H2
wd 4 5 H4
wd 12 6 H4H4
wd 13 14 H2
wd 6 5 H5H5
wd 9 6 H3H3H3
wd 11 23 H5H5
wd 2 30 H3
wd 2 27 H5
wd 13 27 H2
wd 13 28 H4
wd 13 30 H5
"""
RAG_RUNNER = """
swap 5 5 42 26 c2 c3
swap 5 5 42 26 c4 c3
swap 5 5 42 26 m3 m4
swap 5 5 42 26 k2 k3
swap 5 5 42 26 k4 k3
fill 8 13 8 16 c3
fill 12 6 12 10 m4
fill 16 15 16 19 c3
fill 19 8 19 12 c3
fill 24 18 24 22 c3
fill 27 8 27 12 c3
fill 32 14 32 18 c3
fill 35 20 35 24 c3
fill 40 14 40 17 c3
row 13 17 c2c2
row 21 6 c4c4
row 29 22 c2c2c2
row 37 9 c2c2
row 37 15 c4c4
row 29 11 m4m4
row 21 20 m4m4m4
row 37 24 k3k3
row 13 12 k3k3
row 25 10 c3c3
row 33 18 c3c3c3
row 9 6 c3c3
row 26 24 c3c3
row 9 16 m3m3
row 33 21 m3m3m3
row 17 8 k2k2
row 18 17 k4k4
row 17 23 k2
row 41 9 k4k4
row 41 20 k2k2
fill 0 9 3 21 __
fill 3 9 3 21 H0
fill 44 9 47 21 __
fill 44 9 44 21 H0
row 1 9 m2m3m3
row 0 11 m2m3m3m3
row 2 13 m2m3
row 0 15 m2m3m3m3
row 1 17 m2m3m3
row 2 19 m2m3
row 0 21 m2m3m3m3
row 44 10 m3m3m2
row 44 12 m3m3m3m2
row 44 14 m3m2
row 44 16 m3m3m3m2
row 44 18 m3m3m2
row 44 20 m3m2
"""
HAND.update({"diner-bench-0": BENCH_0, "diner-bench-1": BENCH_1, "kitchen-bench-5": KITCHEN_BENCH_5,
             "settle": SETTLE, "settle-2": SETTLE_2, "turned-chair": TURNED_CHAIR, "rag-runner": RAG_RUNNER})
P3F5C2 = ["diner-bench-0", "diner-bench-1", "kitchen-bench-5", "settle", "settle-2", "turned-chair", "rag-runner"]


def main():
    names = [n for n in sys.argv[1:] if not n.startswith("--")] or (
        list(HAND) if "--hand" in sys.argv else [n for n in FUNCS if n not in P3B1 and n not in P3F3])
    for n in names:
        if "--hand" in sys.argv:
            px.write_indexed(hand_pic(n), os.path.join(HERE, n + ".png"))
        else:
            px.write_indexed(recolour(n, FUNCS[n]()), os.path.join(HERE, n + ".png"))
    print("wrote", ", ".join(names))


if __name__ == "__main__":
    main()

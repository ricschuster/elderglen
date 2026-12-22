"""N3b (note 142): Korvi's forge, the signature pieces, drawn from hand coordinates.

    python3 art-source/interiors/dwarf/hand_forge.py [NAME ...]
    python3 art-source/interiors/dwarf/hand_forge.py --designs DIR    # both designs of each main piece

Seed and shape pass in one, as `brimmer/hand_farmstead.py`: boxes, row lists and small sprite maps with their
places written down (no scatter, no random numbers). Light from the upper left; `O` is the set outline. A
piece stands on its block's lower rows. The dropped second designs stay as `*_b` functions for the record.

    workshop   furnace 48x64 and furnace-lit, anvil-block 32x32, coal-bunker 16x40, quench-trough 16x32,
               smith-bench 32x32, ingot-stack 32x32, mat-worn 48x32 (flat)
    shop       tool-wall 64x40, ore-bins 64x32, smith-counter 64x32, arms-display 32x48,
               mat-worn-long 64x32 (flat)
    nook       bed-korvi 32x48, nook-table 16x40
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("hfarm_n3b", os.path.join(HERE, "..", "brimmer", "hand_farmstead.py"))
hb = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hb)
px, I, O, H, R, OB, new, egg, rows, line, lay = (hb.px, hb.I, hb.O, hb.H, hb.R, hb.OB, hb.new, hb.egg, hb.rows,
                                                 hb.line, hb.lay)


def ramp(name, top):
    return lambda s: I(name, max(0, min(int(s), top)))


K, SI, AM, GD, SD, CL, SG, CR, WO, LW = (ramp(n, t) for n, t in (
    ("stone", 4), ("silver", 5), ("amber", 4), ("gold", 4), ("siding", 7), ("cloth", 5), ("sage", 4), ("cream", 4),
    ("wool", 5), ("limewash", 6)))
KEY = {"O": O, "_": I("trim", 1)}
for chars, f in (("abcdef", SI), ("12345678", SD), ("stuvw", K), ("VWXYZ", GD), ("ABCDE", AM), ("GHIJKL", CL),
                 ("mnopq", CR), ("ghijk", SG)):
    for i, ch in enumerate(chars):
        KEY[ch] = f(i)


def draw(a, x, y, pic):
    hb.hs.sprite(a, x, y, pic, KEY)


def blocks(a, y0, courses, mid=3):
    """Dressed stone: per course (height, x0, x1, joints), lit along the top, a dark bed joint under it."""
    y = y0
    for n, x0, x1, joints in courses:
        R(a, x0, y, x1, y + n - 1, K(mid))
        a[y, x0:x1 + 1] = K(mid + 1)
        a[y + n - 1, x0:x1 + 1] = K(mid - 2)
        a[y + n - 2, x0:x1 + 1] = K(mid - 1)
        for j in joints:
            a[y:y + n, j] = K(mid - 2)
            if j + 1 <= x1:
                a[y:y + n - 2, j + 1] = K(mid + 1)
        a[y:y + n, x0] = a[y:y + n, x1] = O
        y += n
    return y


# ---------------------------------------------------------------- furnace 48x64
FIRE = ["..........D.............",
        "......D..DD......D......",
        ".....DD..DED....DD......",
        "..D..DED.DED.D..DED..D..",
        ".DD.DDEDDDEEDDD.DEDD.DD.",
        ".DEDDEEEDEEEDEDDDEEDDED.",
        "DDEEDEEEEEEEEEEDEEEEDEED",
        "DEEEEEEEEEEEEEEEEEEEEEED"]


def furnace(on=False):
    """A dressed stone smelter let into the rock: a stepped hood, an arched mouth with the outside's diamond
    keystone, a coal bed on a deep sill; the bellows stand on its right, the nozzle in its side."""
    a = new(48, 64)
    # the hood: courses that widen downward
    hood = [(6, 8, 27, (14, 21)), (6, 6, 29, (11, 18, 24)), (6, 4, 31, (9, 16, 22, 27))]
    y = blocks(a, 8, hood, 3)  # rows 0 to 7 stay clear: the wall's rim runs over the flue
    a[8, 8:28] = K(2)
    R(a, 0, y, 35, y + 3, O)  # the iron band under it
    R(a, 1, y + 1, 34, y + 2, SI(2))
    a[y + 1, 1:35] = SI(4)
    for x in (4, 10, 25, 31):
        a[y + 1:y + 3, x] = SI(5)
        a[y + 2, x] = SI(1)
    # the body
    y = blocks(a, 30, [(6, 0, 35, (6, 29)), (6, 0, 35, (4, 31)), (6, 0, 35, (6, 29)), (6, 0, 35, (4, 31))], 3)
    # the mouth: an arch of pale stones round a dark throat
    arch = [(12, 23), (9, 26), (7, 28), (6, 29)] + [(5, 30)] * 16
    for j, (x0, x1) in enumerate(arch):
        a[31 + j, x0:x1 + 1] = K(4)
        a[31 + j, x0] = a[31 + j, x1] = K(1)
        a[31 + j, x1 - 1] = K(3)
    for x, yy in ((9, 33), (10, 34), (26, 33), (25, 34)):
        a[yy, x] = K(2)
    for yy in (38, 43, 48):
        a[yy, 6:9] = a[yy, 27:30] = K(2)
    a[31, 12:24] = O
    for j, (x0, x1) in enumerate([(13, 22), (11, 24), (10, 25), (9, 26)] + [(9, 26)] * 12):
        a[35 + j, x0:x1 + 1] = O if j == 0 else I("trim", 1)
        a[35 + j, x0] = a[35 + j, x1] = O
    # the keystone with the outside's diamond
    R(a, 13, 26, 22, 36, O)
    R(a, 14, 27, 21, 35, LW(5))
    R(a, 14, 34, 21, 35, K(3))
    a[27:36, 21] = K(3)
    draw(a, 15, 28, ["..aa..", ".a..a.", "a....a", "a....a", ".a..a.", "..aa.."])
    # the coal bed, cold or burning
    if on:
        R(a, 10, 40, 25, 50, AM(0))
        R(a, 11, 43, 24, 50, AM(1))
        for x, h, w in ((10, 7, 3), (13, 11, 3), (16, 9, 3), (19, 13, 3), (22, 8, 3)):  # five tongues
            for j in range(h):
                yy = 50 - j
                n = w if j < h - 4 else max(1, w - 1 - (j - h + 4) // 2)
                a[yy, x:x + n] = AM(3) if j > h * .55 else AM(4)
            a[50 - h, x] = AM(2)
        for x in range(10, 26):
            a[49, x] = AM(4) if x % 4 else AM(3)
            a[50, x] = GD(4) if x % 3 else AM(4)
        for yy in range(38, 50):
            a[yy, 8] = AM(2)  # the glow on the arch's cheeks
            a[yy, 27] = AM(3) if yy > 42 else AM(2)
    else:
        for x, yy, r in ((11, 48, 3), (15, 47, 3), (20, 48, 3), (24, 48, 3), (17, 49, 3)):
            egg(a, x, yy, r, r, WO, 1)
        R(a, 9, 51, 26, 51, O)
    # the sill: one deep pale stone, then the foot with the ash door
    OB(a, 0, 51, 35, 56, K, 3)
    a[52, 1:35] = LW(5)
    blocks(a, 57, [(6, 1, 34, (9, 26))], 2)
    a[63, 1:35] = O
    R(a, 13, 57, 22, 62, O)
    R(a, 14, 58, 21, 61, AM(1) if on else SI(0))
    for x in (15, 18, 20):
        a[58:62, x] = SI(2)
    if on:
        a[52:54, 9:27] = AM(4)
        a[54, 10:26] = AM(3)
        a[61, 14:22] = AM(3)
    bellows(a)
    return a


def bellows(a):
    """The bellows stand upright beside the body: two oak boards, red leather folds between, the pole above."""
    m = {}
    line(m, [(41, 26), (41, 34)], SD(4), 2)
    line(m, [(37, 25), (45, 27)], SD(5), 2)
    lay(a, m)
    OB(a, 36, 34, 47, 37, SD, 4)  # the lifting board
    for j, (x0, x1) in enumerate([(37, 46), (36, 47), (37, 46)] * 4):  # four folds
        y = 38 + j
        a[y, x0:x1 + 1] = CL(2) if j % 3 == 1 else CL(1)
        a[y, x0 + 1:x0 + 4] = CL(3) if j % 3 == 1 else CL(2)
        a[y, x0] = a[y, x1] = O
        if j % 3 == 2:
            a[y, x0 + 1:x1] = CL(0)
    OB(a, 36, 50, 47, 53, SD, 4)
    R(a, 34, 47, 36, 49, O)  # the nozzle into the furnace's side
    a[48, 33:37] = SI(4)
    OB(a, 37, 54, 40, 62, SD, 3)
    OB(a, 43, 54, 46, 62, SD, 3)
    a[57:59, 41:43] = SD(2)


def furnace_b(on=True):
    """Dropped: a wide open hearth, a sheet iron hood on two posts over a stone table of coals."""
    a = new(48, 64)
    rows(a, 0, [(17, 30)] * 8 + [(17 - k, 30 + k) for k in range(1, 15)] + [(1, 46)] * 4, SI, 2)
    for x in (4, 40):
        OB(a, x, 25, x + 3, 44, K, 3)
    R(a, 8, 26, 39, 40, I("trim", 1))
    for x, y in ((12, 38), (18, 36), (24, 37), (30, 36), (35, 38)):
        egg(a, x, y, 5, 4, AM if on else WO, 2 if on else 1)
    OB(a, 0, 40, 47, 45, K, 3)
    blocks(a, 46, [(6, 1, 46, (12, 24, 36)), (6, 1, 46, (6, 18, 30, 42)), (6, 1, 46, (12, 24, 36))], 2)
    a[63, 1:47] = O
    return a


# ---------------------------------------------------------------- anvil-block 32x32
def anvil_block():
    """The anvil on a squared, iron bound stone block, the hammer lying on its face."""
    a = new(32, 32)
    draw(a, 1, 3, ["..........OO..................",
                   ".........O65OO................",
                   "........OdcO655OO.............",
                   "OOOOOOOOObcbOO655OOOOOOOOO....",
                   "OffffffffOOOeeeOOeffffffedO...",
                   ".OOdeeeeeeeeeeeeeeeeeeeeddO...",
                   "...OOdddddddddddddddddddcO....",
                   ".....OOcccccccccccccccbOO.....",
                   ".......OOObbccccccbOOOO.......",
                   "..........ObdccccbO...........",
                   "..........ObdccccbO...........",
                   ".........ObdccccccbO..........",
                   ".......OObddcccccccbOO........",
                   ".......OOOOOOOOOOOOOOO........"])
    OB(a, 5, 16, 26, 30, K, 3)
    a[17, 6:26] = K(4)
    a[18:30, 25] = K(1)
    a[29, 6:26] = K(1)
    R(a, 5, 21, 26, 23, O)
    a[22, 6:26] = SI(3)
    a[22, 8] = a[22, 15] = a[22, 23] = SI(5)
    for x, y, n in ((9, 26, 3), (18, 19, 3), (20, 27, 2)):
        a[y, x:x + n] = K(2)
    a[31, 6:26] = O
    return a


def anvil_block_b():
    """Dropped: the approved village smithy anvil, on its round log."""
    return px.read_indexed(os.path.join(HERE, "..", "brimmer", "anvil.png"))


# ---------------------------------------------------------------- tool-wall 64x40
HAMMER = ["OOOOOOOO", "OedddccO", "OdccccbO", "OOO54OOO", "..O54O..", "..O54O..", "..O54O..", "..O54O..", "..O54O..",
          "..O54O..", "..O43O..", "..OOOO.."]
SLEDGE = ["OOOOOOOOOO", "OfeOddOecO", "OedOccOdbO", "OedOccOdbO", "OOOO54OOOO", "...O54O...", "...O54O...",
          "...O54O...", "...O54O...", "...O54O...", "...O54O...", "...O54O...", "...O54O...", "...O43O...",
          "...OOOO..."]
TONGS = ["OeO..OdO", "OeO..OdO", "OdeOOdcO", ".OdedcO.", "..OefO..", ".OdOOcO.", ".OdO.OcO", "OdO..OcO", "OdO..OcO",
         "OdO..OcO", "OdO..OcO", "OdO..OcO", "OdO..OcO", "OcO..ObO", "OOO..OOO"]
FILE = [".OO.", "O54O", "O54O", "O54O", "OOOO", "OedO", "OdcO", "OedO", "OdcO", "OedO", "OdcO", "OedO", "OdcO", ".OO."]
AXE = ["...OOOOO..", ".OOdO54OO.", "OedcO54ddO", "OedcO54dcO", "OedcO54OO.", ".OOdO54O..", "...OO54O..", "....O54O..",
       "....O54O..", "....O54O..", "....O54O..", "....O54O..", "....O43O..", "....OOOO.."]


def tool_wall():
    """Tools on a dark oak board under an iron rail, a rough stone ledge below with horseshoes and a tin."""
    a = new(64, 40)
    OB(a, 0, 1, 63, 27, SD, 2)
    for x in (16, 32, 48):  # the board's planks
        a[6:27, x] = SD(1)
    for x, y, n in ((3, 21, 6), (20, 24, 5), (36, 22, 6), (52, 24, 6), (11, 9, 4), (41, 9, 3)):
        a[y, x:x + n] = SD(1)
    R(a, 0, 1, 63, 5, O)
    R(a, 1, 2, 62, 4, SI(2))
    a[2, 1:63] = SI(4)
    for x in (3, 32, 60):
        a[2:4, x] = SI(5)
    for x, y, pic in ((3, 6, HAMMER), (12, 6, TONGS), (22, 6, SLEDGE), (34, 7, FILE), (40, 6, AXE), (52, 7, FILE)):
        draw(a, x, y, pic)
    # the ledge: one long stone on two blocks
    OB(a, 0, 27, 63, 32, K, 3)
    a[28, 1:63] = LW(5)
    blocks(a, 33, [(6, 1, 62, (10, 22, 33, 45, 54))], 2)
    a[39, 1:63] = O
    # what lies on it: a bucket of nails, two horseshoes, an oil tin
    draw(a, 6, 22, ["OOOOOOOO", "OfOeOfdO", "O655443O", "OaaaaaaO", "O554433O", "O554433O", ".OOOOOO."])
    draw(a, 24, 24, [".OOOOO..OOOOO.", "OeddcO.OeddcO.", "OdOOdO.OdOOdO.", "OdOOcO.OdOOcO.", "OOO.OO.OOO.OO."])
    draw(a, 42, 21, ["...OO...", "...OXO..", "..OOOOO.", "..OZYXO.", "..OZYXO.", "..OYXWO.", "..OOOOO."])
    return a


def tool_wall_b():
    """Dropped: the tools on a bare iron rail, the wall showing between them."""
    a = tool_wall()
    a[6:21][(a[6:21] == SD(2)) | (a[6:21] == SD(1)) | (a[6:21] == SD(3))] = 0
    return a


# ---------------------------------------------------------------- ore-bins 64x32
# (ramp, mid tone) per bay: coal, iron, copper, gold; one lump of each on the bay's front as its mark
ORES = [(lambda s: (I("shingle", 0), I("shingle", 1), WO(1), WO(2))[max(0, min(s, 3))], 1), (SI, 3), (AM, 2), (GD, 2)]
HEAP = [(4, 8, 4, 4), (11, 8, 4, 4), (7, 4, 4, 4), (3, 12, 3, 3), (8, 11, 4, 4), (12, 12, 3, 3)]
HEAP2 = [(3, 9, 3, 4), (9, 6, 4, 4), (13, 9, 3, 4), (5, 12, 4, 3), (11, 12, 4, 3)]


def ore_bins(oak=False):
    """Four stalls of one long stone trough, an ore heaped in each, its mark cut in the front."""
    a = new(64, 32)
    R(a, 0, 6, 63, 14, O)
    for i, (col, mid) in enumerate(ORES):
        x0 = i * 16
        for x, y, rx, ry in (HEAP if i % 2 == 0 else HEAP2):
            egg(a, x0 + x, y, rx, ry, col, mid)
            a[y - 1, x0 + x - 1] = col(mid + 2)
    base = SD if oak else K
    OB(a, 0, 14, 63, 18, base, 3)  # the lip
    a[15, 1:63] = SD(5) if oak else LW(5)
    R(a, 0, 19, 63, 31, O)
    for i, (col, mid) in enumerate(ORES):
        x0 = i * 16
        OB(a, x0, 18, x0 + 15, 30, base, 3)
        R(a, x0 + 4, 21, x0 + 11, 27, base(1))
        egg(a, x0 + 7.5, 24, 3.5, 3, col, mid)
        a[23, x0 + 6] = col(mid + 2)
    for i in range(1, 4):  # the walls between the stalls stand up through the heaps
        R(a, i * 16 - 1, 5, i * 16 + 1, 14, O)
        a[6:15, i * 16] = base(4)
    R(a, 0, 5, 1, 14, O)
    R(a, 62, 5, 63, 14, O)
    return a


# ---------------------------------------------------------------- smith-counter 64x32
def smith_counter():
    """A thick worn slab on rough stone, iron at the corners: scales, a finished dagger, copper bars, a tally."""
    a = new(64, 32)
    R(a, 0, 3, 63, 14, O)
    R(a, 1, 4, 62, 13, LW(4))
    a[4, 1:63] = LW(5)
    a[12:14, 1:63] = K(3)
    a[13, 1:63] = K(2)
    for x, y, n in ((3, 10, 4), (23, 6, 3), (30, 11, 5), (47, 10, 3), (59, 7, 3)):  # wear
        a[y, x:x + n] = K(3)
    for x in (9, 38):  # chips in the front edge
        a[12:14, x:x + 3] = K(1)
    blocks(a, 15, [(8, 1, 62, (11, 25, 36, 50)), (8, 1, 62, (18, 31, 44))], 2)
    a[31, 1:63] = O
    for x in (0, 58):  # the iron corner straps
        OB(a, x, 14, x + 5, 31, SI, 2)
        for y in (17, 28):
            a[y, x + 2] = SI(5)
    # scales: a brass beam with two pans
    draw(a, 4, 0, [".......OO.......",
                   "OOOOOOOZOOOOOOOO",
                   "OZYYYYYZYYYYYXWO",
                   ".OXOOOOYOOOOXOO.",
                   ".OXO..OYO..OXO..",
                   "OXOXO.OYO.OXOXO.",
                   "ZYYYX.OYO.ZYYYX.",
                   ".OOO..OYO..OOO..",
                   ".....OZYXO......",
                   ".....OOOOO......"])
    # the dagger on a red cloth
    draw(a, 26, 5, ["GGGGGGGGGGGGGGGG",
                    "GIIIIOIIIIIIIIIG",
                    "GOOOOZOOOOOOOIIG",
                    "GO54OZfffffeeOIG",
                    "GOOOOYOOOOOOOIIG",
                    "GHHHHOHHHHHHHHHG",
                    "GGGGGGGGGGGGGGGG"])
    # copper bars and the tally slate
    draw(a, 46, 3, ["..OOOOO..", ".ODDCCBO.", "OOOOOOOOO", "ODDCODDCO", "OCCBOCCBO", "OOOOOOOOO"])
    return a


def smith_counter_b():
    """Dropped: the library's approved counter, its panels and brass too fine for the smithy."""
    return np.hstack([px.read_indexed(os.path.join(HERE, n + ".png"))
                      for n in ("counter-left", "counter-mid", "counter-mid", "counter-right")])


# ---------------------------------------------------------------- arms-display 32x48
SWORD = ["..OO..", ".OfeO.", *[".OfdO."] * 14, "OOOOOO", "OZYYXO", "OOOOOO", ".O5O..", ".O4O..", ".OYO..", ".OOO.."]


def shield(a, x, y):
    """A heater shield, blue with a pale rim and the diamond in brass."""
    spans = [(0, 13)] * 10 + [(1, 12), (1, 12), (2, 11), (3, 10), (5, 8)]
    for j, (x0, x1) in enumerate(spans):
        a[y + j, x + x0:x + x1 + 1] = O
        if 0 < j < len(spans) - 1:
            a[y + j, x + x0 + 1:x + x1] = SI(5)
            a[y + j, x + x1 - 1] = SI(3)
        if 1 < j < len(spans) - 2:
            a[y + j, x + x0 + 2:x + x1 - 1] = I("azure", 2)
            a[y + j, x + x0 + 2] = I("azure", 3)
            a[y + j, x + 7:x + x1 - 2] = I("azure", 1)
    draw(a, x + 4, y + 3, ["..ZY..", ".ZOOX.", "ZO..OW", "YO..OW", ".YOOW.", "..XW.."])


def arms_display():
    """A stone plinth with a dark back board: the shield in the middle, a sword each side, a helmet on top."""
    a = new(32, 48)
    OB(a, 0, 8, 31, 36, SD, 2)
    R(a, 1, 9, 30, 10, SD(4))
    draw(a, 2, 12, SWORD)
    draw(a, 24, 12, SWORD)
    shield(a, 9, 14)
    # the helmet: a domed iron cap, brass brow, a nose bar, cheek plates
    draw(a, 9, 0, ["....OOOOOO....",
                   "..OOfeeddcOO..",
                   ".OfeeeeddddcO.",
                   ".OeeeeedddccO.",
                   "OZZYYYYYYXXXWO",
                   "OedOOOeeOOOdcO",
                   "OedOOOeeOOOdcO",
                   "OedcOOddOOddcO",
                   "OeddcOOOOcdcbO",
                   ".OddcO..OcccO.",
                   "..OOO....OOO.."])
    OB(a, 0, 36, 31, 40, K, 3)
    a[37, 1:31] = LW(5)
    blocks(a, 41, [(6, 1, 30, (9, 21))], 2)
    a[47, 1:31] = O
    return a


def arms_display_b():
    """Dropped: a mail shirt and helmet on a post, which read as a person standing there."""
    a = new(32, 48)
    OB(a, 14, 30, 17, 42, SD, 3)
    rows(a, 14, [(8, 23), (6, 25), (5, 26), (4, 27), (4, 27), (5, 26)] + [(8, 23)] * 12, SI, 3)
    egg(a, 15.5, 8, 6, 7, SI, 3)
    OB(a, 6, 42, 25, 47, K, 3)
    return a


# ---------------------------------------------------------------- the workshop's smaller pieces
def coal_bunker():
    """An iron bound crate of coal against the side wall, the shovel stuck in the heap."""
    a = new(16, 40)
    OB(a, 0, 13, 15, 27, SD, 2)
    for x, y, rx, ry in ((4, 14, 4, 4), (11, 13, 4, 4), (7, 10, 4, 4), (4, 20, 4, 4), (11, 19, 4, 4), (7, 24, 4, 4),
                         (12, 25, 3, 3), (3, 25, 3, 3)):
        egg(a, x, y, rx, ry, ORES[0][0], 1)
        a[y - 1, x - 1] = WO(2)
    m = {}
    line(m, [(12, 2), (9, 12)], SD(5), 2)
    lay(a, m)
    draw(a, 9, 0, ["OOOOOO", "O5555O", "OOOOOO"])
    draw(a, 5, 12, ["OOOOOOO", "OedddcO", "OddddcO", ".OdccO.", "..OOO.."])
    OB(a, 0, 27, 15, 38, SD, 4)
    a[33, 1:15] = SD(2)
    for x in (2, 12):
        R(a, x, 27, x + 1, 38, SI(2))
        a[29, x] = a[36, x] = SI(5)
    a[39, 1:15] = O
    return a


def quench_trough():
    """A stone trough of water, a glowing bar end cooling in it, a wisp of steam."""
    a = new(16, 32)
    OB(a, 0, 5, 15, 22, K, 3)
    a[6, 1:15] = LW(5)
    R(a, 2, 8, 13, 20, O)
    R(a, 3, 9, 12, 19, I("water", 3))
    R(a, 3, 9, 12, 10, I("water", 2))
    for x, y, n in ((4, 12, 4), (8, 16, 4), (4, 18, 3)):
        a[y, x:x + n] = I("water", 6)
    draw(a, 7, 1, ["....OOO", "...OdcO", "..OdcO.", ".OdcO..", ".OdcO..", "OdcO...", "ODCO...", "ODCO...", "fDCf...",
                   ".fff..."])
    OB(a, 0, 22, 15, 30, K, 2)
    a[23, 1:15] = K(3)
    a[26, 1:15] = SI(1)
    a[27, 1:15] = SI(3)
    a[31, 1:15] = O
    return a


def smith_bench():
    """The heavy bench: an iron vice at the left, a blade half done, a chisel, on two stone feet."""
    a = new(32, 32)
    OB(a, 0, 8, 31, 18, SD, 4)
    a[9, 1:31] = SD(5)
    for x, y, n in ((14, 11, 6), (22, 14, 7), (3, 15, 5)):
        a[y, x:x + n] = SD(3)
    a[17, 1:31] = SD(2)
    OB(a, 0, 18, 31, 21, SD, 2)
    for x in (1, 23):
        OB(a, x, 21, x + 7, 30, K, 3)
        a[31, x:x + 8] = O
    R(a, 9, 22, 22, 27, I("trim", 1))
    OB(a, 9, 25, 22, 28, SD, 3)
    draw(a, 2, 2, ["OOOOOOOOO.", "OfeOOOfeO.", "OedOOOedO.", "OedddcccOO", ".OOedcOcdO", "..OedcOOO.", ".OedcccO..",
                   ".OOOOOOO.."])
    draw(a, 13, 10, ["OOOOOOOOOOOOOO..", "OffffffffffeeO.", "OeeeeeeeddddOO.", "OOOOOOOOOOOOO.."])
    draw(a, 19, 5, ["OOOOOOOO", "O65OedcO", "OOOOOOOO"])
    return a


def ingot_stack():
    """Cast bars stacked ends out on a low oak skid: iron below, copper on it, two of gold on top."""
    a = new(32, 32)

    def bar(x, y, col, mid):
        OB(a, x, y, x + 10, y + 7, col, mid)
        a[y + 1, x + 2:x + 9] = col(mid + 2)
        a[y + 1, x + 1] = a[y + 1, x + 9] = O
        a[y + 6, x + 2:x + 9] = col(mid - 1)
        R(a, x + 4, y + 3, x + 6, y + 4, col(mid - 1))
    for x in (0, 10, 20):
        bar(x, 20, SI, 3)
    for x in (5, 15):
        bar(x, 13, AM, 2)
    bar(10, 6, GD, 2)
    OB(a, 0, 27, 31, 30, SD, 3)
    a[31, 2:7] = a[31, 25:30] = O
    return a


# ---------------------------------------------------------------- the nook
def bed_korvi():
    """The approved dwarf bed in Korvi's colours: a slate blue wool blanket with a brass diamond, a fur at the foot."""
    a = px.read_indexed(os.path.join(HERE, "..", "..", "furniture", "dwarf", "stone-bed-0.png")).copy()
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if px.RAMP_OF[a[y, x]] == "cloth":
                s = px.STEP_OF[a[y, x]]
                a[y, x] = I("sage", max(0, min(s - 1 if s > 1 else s, 3)))
    draw(a, 12, 28, ["...ZY...", "..ZOOY..", ".ZO..OX.", ".YO..OX.", "..XOOW..", "...XW..."])
    return a


def nook_table():
    """A small slab table along the wall: a mug, a bit of bread, an open book, a candle."""
    a = new(16, 40)
    OB(a, 0, 4, 15, 29, K, 3)
    a[5, 1:15] = LW(5)
    a[6:28, 1] = K(4)
    for x, y, n in ((10, 16, 3), (3, 25, 4), (4, 12, 3)):
        a[y, x:x + n] = K(2)
    R(a, 0, 29, 15, 32, O)
    a[30:32, 1:15] = K(2)
    for x in (1, 11):
        OB(a, x, 32, x + 3, 39, SI, 2)
    draw(a, 3, 0, [".OO.", ".OZO", "OCO.", "OqpO", "OqpO", "OqpO", "XYYW", "OOOO"])
    draw(a, 8, 9, ["OOOOO.", "OqqoOO", "O654OO", "O543O.", "OOOOO."])
    draw(a, 2, 17, ["OOOOOOOOOOO", "OqqqqOqqqpO", "OqoopOqoopO", "OqqqqOqqqpO", "OqoopOqoopO", "OppppOpppoO", "GHHHHHHHHHG"])
    return a


# ---------------------------------------------------------------- the mats
def mat(w, col, s0):
    """A worn mat of plaited rag, dull stripes of `col` and grey across, the ends fringed, burnt in two places."""
    a = new(w, 32)
    R(a, 2, 2, w - 3, 29, col(s0 - 1))
    stripes = [(col, s0 - 1)] * 4 + [(WO, 2)] * 2 + [(col, s0)] * 6 + [(WO, 1)] * 2
    for x in range(3, w - 3):
        d = min(x - 3, w - 4 - x)
        f, s = stripes[d % 14]
        for y in range(3, 29):
            a[y, x] = f(s + 1) if (y + (x % 2) * 2) % 4 == 0 and f is not col else f(s)
    for y in range(3, 29, 2):  # the fringe
        a[y, 0:2] = a[y, w - 2:w] = WO(3)
    for x, y in ((w // 3, 8), (w - 12, 20)):  # spark burns
        draw(a, x, y, [".__.", "____", ".__."])
    return a


PIECES = {"furnace": furnace, "furnace-lit": lambda: furnace(True), "anvil-block": anvil_block, "tool-wall": tool_wall,
          "ore-bins": ore_bins, "smith-counter": smith_counter, "arms-display": arms_display,
          "coal-bunker": coal_bunker, "quench-trough": quench_trough, "smith-bench": smith_bench,
          "ingot-stack": ingot_stack, "bed-korvi": bed_korvi, "nook-table": nook_table, "mat-worn": lambda: mat(48, SG, 2),
          "mat-worn-long": lambda: mat(64, CL, 1)}
DROPPED = {"furnace-b": furnace_b, "anvil-block-b": anvil_block_b, "tool-wall-b": tool_wall_b,
           "ore-bins-b": lambda: ore_bins(True), "smith-counter-b": smith_counter_b, "arms-display-b": arms_display_b}
NAMES = list(PIECES)


def load():
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    args = sys.argv[1:]
    if args[:1] == ["--designs"]:
        for n, f in {**PIECES, **DROPPED}.items():
            px.write_indexed(f(), os.path.join(args[1], n + ".png"))
        return
    for n in args or NAMES:
        px.write_indexed(PIECES[n](), os.path.join(HERE, n + ".png"))
        print("wrote", n + ".png")


if __name__ == "__main__":
    main()

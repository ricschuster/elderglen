"""N3b and N3c (note 142): Korvi's forge, the signature pieces, drawn from hand coordinates.

    python3 art-source/interiors/dwarf/hand_forge.py [NAME ...]
    python3 art-source/interiors/dwarf/hand_forge.py --designs DIR    # both designs of each main piece

Seed and shape pass in one, as `brimmer/hand_farmstead.py`: boxes, row lists and small sprite maps with their
places written down (no scatter, no random numbers). Light from the upper left; `O` is the set outline. A
piece stands on its block's lower rows. The dropped second designs stay as `*_b` functions for the record.

    workshop   furnace 48x64 and furnace-lit, anvil-block 32x32, coal-bunker 16x40, quench-trough 16x32,
               smith-bench 32x32, ingot-stack 32x32
    shop       tool-wall 64x40, ore-bins 64x32, smith-counter 64x32, arms-display 32x48,
               mat-worn-long 64x32 (flat)
    nook       bed-korvi 32x48, nook-table 16x40, first-hammer 16x32 (hung), nook-sill 32x16 (flat)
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
    a[8, 8:28] = O  # the flue's top course is outlined, so it leaves the rock (N3c)
    a[9, 9:27] = K(4)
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
    draw(a, 1, 6, ["OOOOOOOOOOOOOOOOOOOOOOOOOO....",
                   "OffffffffffffffffffffffedO....",
                   ".OOdeeeeeeeeeeeeeeeeeeeddO....",
                   "...OOdddddddddddddddddddcO....",
                   ".....OOcccccccccccccccbOO.....",
                   ".......OOObbccccccbOOOO.......",
                   "..........ObdccccbO...........",
                   ".........ObdccccccbO..........",
                   ".......OObddcccccccbOO........",
                   ".......OOOOOOOOOOOOOOO........"])
    # the hammer stands on its head, the oak handle leaning out to the upper right (N3c)
    m = {}
    line(m, [(16, 3), (25, 0)], SD(5), 2)
    lay(a, m)
    draw(a, 9, 1, ["OOOOOOOO", "OaabbbbO", "OcddddcO", "ObccccbO", "ObbbbbbO", "OOOOOOOO"])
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
    OB(a, 0, 27, 63, 32, K, 2)  # a dark ledge: Korvi's head stands before it at the counter (N3c)
    a[28, 1:63] = K(3)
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
    for x, y in ((3, 12), (10, 11), (6, 8), (3, 18), (10, 17), (6, 22), (11, 24)):  # lit facets (N3c)
        a[y, x:x + 2] = SI(3)
        a[y + 1, x] = SI(2)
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
    """A low stone trough with a thick lip, dark water let into it, the tongs laid across, a little steam."""
    a = new(16, 32)
    OB(a, 0, 6, 15, 25, K, 3)  # the rim, seen from above
    a[7, 1:15] = LW(5)
    a[7:25, 1] = K(4)
    a[24, 1:15] = K(4)
    R(a, 3, 9, 12, 22, O)  # the water, the back lip's shade on it
    R(a, 4, 10, 11, 21, I("water", 3))
    R(a, 4, 10, 11, 11, I("water", 1))
    for x, y, n in ((5, 17, 4), (8, 19, 3), (4, 20, 2)):
        a[y, x:x + n] = I("water", 6)
    a[21, 4:12] = I("water", 2)
    OB(a, 0, 25, 15, 31, K, 2)  # the low front, one rough block and its chips
    a[26, 1:15] = K(3)
    a[30, 1:15] = K(1)
    for x, y, n in ((3, 28, 3), (9, 28, 4)):
        a[y, x:x + n] = K(1)
    # the tongs, laid across the back of the rim: jaws at the left, the rivet, two handles over the right lip
    m = {}
    line(m, [(6, 12), (8, 11), (14, 10)], SI(4))
    line(m, [(6, 12), (8, 13), (14, 14)], SI(4))
    line(m, [(1, 11), (4, 11), (6, 12)], SI(4))
    line(m, [(1, 13), (4, 13), (6, 12)], SI(3))
    lay(a, m)
    a[12, 6] = SI(5)
    for y in (10, 14):  # the grips, wrapped in leather
        a[y, 12:15] = SD(4)
    for x, y in ((4, 5), (3, 4), (3, 3), (4, 2), (5, 1), (9, 5), (10, 4), (10, 3), (9, 2)):  # steam
        a[y, x] = LW(6) if y > 2 else LW(4)
    return a


def smith_bench():
    """The heavy bench: a scarred oak top a hand thick, a leg vice on its front edge, the hammer lying on it."""
    a = new(32, 32)
    for x in (1, 25):  # the legs
        OB(a, x, 19, x + 5, 31, SD, 3)
    R(a, 7, 20, 24, 30, I("trim", 1))
    OB(a, 6, 25, 25, 28, SD, 3)  # the stretcher
    OB(a, 0, 7, 31, 16, SD, 5)  # the top
    a[8, 1:31] = SD(6)
    for x, y, n in ((2, 10, 5), (14, 14, 7), (24, 9, 5), (3, 14, 3), (26, 13, 4)):  # saw and chisel scars
        a[y, x:x + n] = SD(3)
    a[12, 22:24] = a[13, 24] = SD(2)
    OB(a, 0, 16, 31, 20, SD, 3)  # its front edge
    a[17, 1:31] = SD(4)
    for x, y, n in ((3, 18, 5), (20, 18, 7), (15, 19, 4)):
        a[y, x:x + n] = SD(2)
    # the leg vice: two iron jaws over the edge, the screw with its bar, the long leg to the floor
    draw(a, 5, 4, ["OOOOO.OOOO",
                   "OfeeOOOfeO",
                   "OeddOOOedO",
                   ".OdcO.OdcO",
                   ".OdcO.OdcO",
                   ".OdcOOOdcO",
                   ".OdcOOOdcO",
                   ".OedddddcO",
                   ".OOeddcOO.",
                   "OOOOedOOOO",
                   "OfeeffeedO",
                   "OOOOdcOOOO",
                   "...OdcO...",
                   "...OdcO...",
                   "...OdcO...",
                   "...OdcO...",
                   "...OdcO...",
                   "...OdcO...",
                   "...OdcO...",
                   "...OdcO...",
                   "...OdcO...",
                   "...OdcO...",
                   "...OdcO...",
                   "...OdcO...",
                   "..OOdcOO..",
                   "..OedccO..",
                   "..OOOOOO..",
                   ])
    # the hammer: an iron head, the handle in pale ash
    draw(a, 17, 8, ["OOOO.........",
                    "OfeOOOOOOOOOO",
                    "OedOqpppppooO",
                    "OdcOonnnnnnnO",
                    "OcbOOOOOOOOOO",
                    "OOOO........."])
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
# the recess: boulders round the bed (centre x, y, half width, half height, tone)
NICHE = [(5, 6, 8, 6, 2), (16, 4, 8, 5, 3), (27, 6, 7, 6, 3), (2, 16, 6, 7, 2), (30, 17, 5, 7, 3), (2, 28, 5, 7, 3),
         (30, 30, 5, 7, 2), (3, 41, 7, 6, 3), (13, 44, 7, 5, 2), (22, 44, 6, 5, 3), (30, 42, 5, 6, 2)]


def bed_korvi():
    """Korvi's own bed: a recess in the rough rock, a deep pillow, a heavy slate blue blanket with a turned down edge."""
    a = new(32, 48)
    top = [7, 5, 4, 3, 3, 3, 3, 3, 4, 3, 2, 1, 1, 0, 0, 0, 0, 0, 1, 1, 2, 3, 3, 2, 2, 2, 2, 3, 3, 4, 5, 7]  # its broken top
    own = np.full((48, 32), -1)
    for y in range(48):
        for x in range(32):
            if y >= top[x]:
                own[y, x] = min((((abs(x - s[0]) / s[2]) ** 2 + (abs(y - s[1]) / s[3]) ** 2), i)
                                for i, s in enumerate(NICHE))[1]
    for y in range(48):
        for x in range(32):
            i = own[y, x]
            if i < 0:
                continue
            t = NICHE[i][4]
            v = K(t - 1) if y > NICHE[i][1] + 2 else K(t)
            if y and own[y - 1, x] != i:
                v = K(min(t + 1, 4))
            if (y < 47 and own[y + 1, x] != i) or (x < 31 and own[y, x + 1] != i):
                v = K(1)
            if y == top[x] or x in (0, 31) or y == 47:
                v = O
            a[y, x] = v
    for x in range(1, 31):  # close the outline where the top steps
        for q in (x - 1, x + 1):
            for y in range(top[x], top[q]):
                a[y, x] = O
    # the hollow, an uneven arch
    for j, (x0, x1) in enumerate([(9, 22), (6, 25), (5, 26), (4, 27), (4, 27)] + [(4, 27)] * 26):
        a[11 + j, x0:x1 + 1] = O if j == 0 else I("trim", 1)
        a[11 + j, x0] = a[11 + j, x1] = O
    # the pillow, plump, with a dent
    rows(a, 14, [(8, 23), (6, 25), (5, 26), (5, 26), (5, 26), (5, 26), (6, 25), (7, 24)], CR, 4)
    a[15, 8:24] = I("linen", 4)
    a[19, 7:25] = CR(3)
    a[20, 8:24] = CR(2)
    for x, y, n in ((13, 17, 5), (12, 18, 2), (18, 18, 2)):
        a[y, x:x + n] = CR(3)
    # the turned down sheepskin edge, then the blanket falling over the kerb
    R(a, 5, 21, 26, 24, O)
    R(a, 5, 22, 26, 24, LW(5))
    for x in (6, 9, 13, 16, 20, 23, 25):
        a[24, x] = LW(3)
        a[22, x] = LW(6)
    R(a, 4, 25, 27, 42, O)
    R(a, 5, 25, 26, 41, SI(2))
    a[25, 5:27] = SI(0)
    a[26:41, 5] = a[26:41, 6] = SI(3)
    a[26:42, 25:27] = SI(1)
    for x, y0, y1 in ((10, 30, 40), (16, 34, 41), (21, 28, 38)):  # its heavy folds
        a[y0:y1, x] = SI(1)
        a[y0 + 1:y1, x + 1] = SI(3)
    a[38, 5:27] = AM(1)  # two woven bands near the hem
    a[40, 5:27] = GD(2)
    a[41, 5:27] = SI(1)
    return a


def nook_table():
    """A squat stone table: a shallow top, its thick front edge, two block legs. A candle and a mug, no more."""
    a = new(16, 40)
    for x in (1, 10):  # the legs
        OB(a, x, 28, x + 4, 39, K, 2)
        a[29:38, x + 1] = K(3)
    R(a, 6, 28, 9, 34, I("trim", 1))
    OB(a, 0, 15, 15, 25, K, 4)  # the top, lit
    a[16, 1:15] = LW(5)
    a[24, 1:15] = K(3)
    for x, y, n in ((9, 23, 4), (2, 22, 2), (11, 17, 3)):
        a[y, x:x + n] = K(3)
    OB(a, 0, 25, 15, 30, K, 2)  # the front edge
    a[26, 1:15] = K(3)
    a[28, 3:6] = a[27, 10:13] = K(1)
    draw(a, 1, 6, ["..O...", ".OEO..", ".ODO..", "..O...", ".OOO..", ".OqpO.", ".OqpO.", ".OqpO.", ".OqpO.", "OOOOOO",
                   "OZYYXO", ".OOOO."])
    draw(a, 8, 16, ["OOOOO..", "OwwwOO.", "O654O4O", "O654O4O", "O543OO.", "OOOOO.."])
    return a


def first_hammer():
    """Korvi's first hammer, a child's size, hung by a red cord over her shelf: a bright alloy head, a worn haft."""
    a = new(16, 32)
    a[12, 7:9] = GD(4)  # the nail
    for x, y in ((6, 13), (5, 14), (4, 15), (3, 16), (9, 13), (10, 14), (11, 15), (12, 16)):
        a[y, x] = CL(3)
    draw(a, 1, 16, ["..OOOOOOOOOO..",
                    ".OfffeYYeeddO.",
                    ".OfeeeYXedddO.",
                    ".OeeddYXddccO.",
                    "..OOOO65OOOO..",
                    ".....O65O.....",
                    ".....O54O.....",
                    ".....OIHO.....",
                    ".....OHGO.....",
                    ".....O54O.....",
                    "......OO......"])
    return a


def nook_sill():
    """The worn doorstep of the nook: two broad flat stones where the shop's flags meet the carved floor."""
    a = new(32, 16)
    Wo, ends = WO, [(0, 14), (15, 31)]
    R(a, 0, 0, 31, 15, K(1))
    for x0, x1 in ends:
        R(a, x0, 1, x1, 14, Wo(4))
        a[1, x0:x1 + 1] = LW(4)
        a[1:14, x0] = LW(4)
        a[13:15, x0:x1 + 1] = Wo(3)
        a[2:15, x1] = Wo(3)
    for x, y, n in ((5, 6, 6), (7, 8, 4), (19, 7, 7), (21, 5, 3), (20, 9, 4)):  # trodden hollows
        a[y, x:x + n] = Wo(3)
    a[14, 14:17] = a[1, 15] = K(1)
    return a


# ---------------------------------------------------------------- the mat
def mat_long():
    """The shop's worn runner, woven: a fringe at both ends, a bound hem, three stepped diamonds, trodden pale."""
    w, h = 64, 32
    a = new(w, h)
    R(a, 3, 2, w - 4, h - 3, CL(0))
    R(a, 4, 3, w - 5, h - 4, CL(0))
    for y in range(6, h - 6):  # the field, a weft dash every few threads, each row shifted by hand
        a[y, 9:w - 9] = CL(1)
        for x in range(9 + (0, 5, 2, 7)[y % 4], w - 11, 8):
            a[y, x:x + 3] = CL(0) if y % 2 else CL(2)
    for x in range(5, w - 5, 4):  # the border's stitches
        for y in (4, h - 5):
            a[y, x:x + 2] = SD(4)
    for x in (6, w - 7):
        for y in range(5, h - 5, 4):
            a[y:y + 2, x] = SD(4)
    for cx in (17, 31, 45):  # stepped diamonds
        for d in range(-7, 8):
            n = (7 - abs(d)) // 2 * 2
            a[15 + d, cx - n:cx + n + 2] = SI(1) if abs(d) < 7 else CL(0)
            if n >= 2:
                a[15 + d, [cx - n, cx - n + 1, cx + n, cx + n + 1]] = SD(4)
        a[14:17, cx:cx + 2] = CL(2)
    # wear: threads trodden pale where people stand at the counter, thinner towards the door
    for x, y, n in ((22, 7, 5), (29, 7, 4), (20, 8, 3), (25, 8, 7), (35, 8, 4), (23, 9, 4), (38, 9, 3), (36, 21, 3),
                    (41, 21, 4), (37, 22, 6), (46, 22, 3), (34, 23, 3), (39, 23, 5), (12, 22, 3), (10, 23, 4)):
        a[y, x:x + n] = I("paint", 2)
        a[y, x + n - 1] = WO(2)
    for i, y in enumerate(range(3, h - 3, 2)):  # the fringe: knotted threads of uneven length, some gone
        l, r = (3, 2, 3, 3, 1, 3, 2, 3, 0, 3, 3, 2, 3)[i], (3, 3, 2, 3, 3, 0, 1, 3, 3, 2, 3, 3, 2)[i]
        a[y, 3 - l:3] = CR(2)
        a[y, w - 3:w - 3 + r] = CR(2)
    a[h - 3, 41:46] = 0  # the hem has worn through in one place
    a[h - 4, 42:45] = CL(0)
    return a


PIECES = {"furnace": furnace, "furnace-lit": lambda: furnace(True), "anvil-block": anvil_block, "tool-wall": tool_wall,
          "ore-bins": ore_bins, "smith-counter": smith_counter, "arms-display": arms_display,
          "coal-bunker": coal_bunker, "quench-trough": quench_trough, "smith-bench": smith_bench,
          "ingot-stack": ingot_stack, "bed-korvi": bed_korvi, "nook-table": nook_table, "nook-sill": nook_sill,
          "first-hammer": first_hammer, "mat-worn-long": mat_long}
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

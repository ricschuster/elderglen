"""N4b (note 142): what stands in the hermit's tower, drawn from hand coordinates.

    python3 art-source/interiors/wizard/hand_tower.py [NAME ...]

Seed and shape pass in one, as `dwarf/hand_forge.py`: boxes, row lists and small sprite maps with their places
written down (no scatter, no random numbers). Light from the upper left; `O` is the set outline. A piece stands on
its block's lower rows. The wood is the lean-to's weathered board (`post`, lit in `cream`), the cloth takes the
plum, night blue and gold of the wizard furniture; no cell of it is copied.

    walls     window and window-night 24x24, herb-string 48x20, herb-string-b 32x20 (hung)
    hall      jar-shelf 48x48, tall-shelf 16x48, hermit-counter 64x32, bird-perch 32x56, toadstool-log 16x24,
              rug-braided 64x32 (flat)
    plants    planter-long 96x40, stone-basin 32x32, stand-wizard 16x32, rug-roll and star-cushion 16x16, potting-corner 32x32
    study     book-shelf-low 48x32, scroll-shelf 16x48, book-table 32x48, cauldron 32x48, hermit-stove 32x48,
              loose-pages 16x16 (flat)
    bedroom   bed-hermit 32x56, keepsake-shelf 48x40, night-table 32x32, book-pile 16x24
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("hfarm_n4b", os.path.join(HERE, "..", "brimmer", "hand_farmstead.py"))
hb = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hb)
px, I, O, R, new, egg, rows = hb.px, hb.I, hb.O, hb.R, hb.new, hb.egg, hb.rows


def ramp(name, top):
    return lambda s: I(name, max(0, min(int(s), top)))


K, SI, AM, GD, CR, WO, SG, AZ, MO, LE, LI, ND, FR, TH, SO, SH, GL, CP = (ramp(n, t) for n, t in (
    ("stone", 4), ("silver", 5), ("amber", 4), ("gold", 4), ("cream", 4), ("wool", 5), ("sage", 4), ("azure", 4), ("moss", 4),
    ("meadow", 7), ("limewash", 6), ("needle", 6), ("cloth", 5), ("thatch", 7), ("soil", 4), ("shoal", 4), ("glass", 3), ("crop", 5)))
RT = ramp("root", 5)
KEY = {"O": O}
for chars, f in (("0123", ramp("post", 4)), ("abcde", K), ("fghij", CR), ("klmno", GD), ("pqrst", AM), ("ABCDE", AZ),
                 ("FGHIJ", SG), ("LMNPQR", FR), ("STUVW", MO), ("XYZ", lambda s: LE(s + 2)), ("uvwxyz", LI)):
    for i, ch in enumerate(chars):
        KEY[ch] = f(i)


def wood(s):
    """The weathered board: post, then a pale worn step."""
    return CR(2) if s >= 4 else CR(3) if s > 4 else I("post", max(0, s))


def draw(a, x, y, pic):
    hb.hs.sprite(a, x, y, pic, KEY)


def box(a, x0, y0, x1, y1, col, mid):
    hb.OB(a, x0, y0, x1, y1, col, mid)


def spine(a, x, y0, y1, col, w=3, band=None):
    """A book on its foot: `w` wide with its outline on the right."""
    R(a, x, y0, x + w - 1, y1, col(2))
    a[y0:y1 + 1, x] = col(3)
    a[y0:y1 + 1, x + w - 1] = col(1)
    if band:
        a[y0 + 2, x:x + w] = GD(band)


def lying(a, x, y, w, col, pages=True):
    """A book on its side, 4 high: cover, pages, cover, seen from the fore edge."""
    R(a, x, y, x + w - 1, y + 3, O)
    a[y, x + 1:x + w - 1] = col(3)
    a[y + 1:y + 3, x + 1:x + w - 1] = CR(3) if pages else col(2)
    a[y + 1:y + 3, x + 1] = col(2)
    a[y + 2, x + 2:x + w - 1] = CR(2) if pages else col(1)


def candle(a, x, y, h, dish=True):
    """A lit candle: the flame's tip at (x+1, y), wax `h` tall, 3 wide with a drip."""
    draw(a, x, y, [".r.", ".s.", "sts", ".s."])
    R(a, x, y + 4, x + 2, y + 3 + h, CR(3))
    a[y + 4:y + 4 + h, x] = CR(4)
    a[y + 5:y + 4 + h, x + 2] = CR(2)
    if dish:
        a[y + 4 + h, x - 1:x + 4] = GD(2)
        a[y + 5 + h, x - 1:x + 4] = O


def jar(a, x, y, w, h, col, lid=None):
    """A glass jar or crock: an outlined body with a neck, lit on the left."""
    R(a, x, y + 2, x + w - 1, y + h - 1, O)
    R(a, x + 1, y + 3, x + w - 2, y + h - 2, col(2))
    a[y + 3:y + h - 1, x + 1] = col(4)
    a[y + h - 2, x + 2:x + w - 1] = col(1)
    a[y + 1, x + 1:x + w - 1] = (lid or CR)(2)
    a[y, x + 1:x + w - 1] = (lid or CR)(3)
    a[y + 1, x], a[y + 1, x + w - 1] = O, O


def leaves(a, spots, dark, mid, light):
    """Pointed leaves by hand: (x, y, lean) each a 3 px stroke with its lit tip."""
    for x, y, s in spots:
        a[y, x], a[y - 1, x], a[y - 1, x + s], a[y - 2, x + s] = dark, mid, mid, light


# ---------------------------------------------------------------- walls
def window(night=False):
    """The outside's round window: rough stones in a ring, a timber cross, small panes."""
    a = new(24, 24)
    import math
    for y in range(24):
        for x in range(24):
            dx, dy = x - 11.5, y - 11.5
            d = math.hypot(dx, dy)
            wob = .25 * math.sin(math.atan2(dy, dx) * 5 + 1)
            if d > 11.7 + wob:
                continue
            ang = (math.atan2(dy, dx) / (2 * math.pi) + .06) % 1
            stone = int((ang + .02 * math.sin(ang * 18.8)) * 9)
            lit = dx + dy < -4
            if d > 10.4 + wob:
                a[y, x] = O
            elif d > 7.7:
                a[y, x] = K(4 if lit else 2 if dx + dy > 7 else 3) if stone % 3 else K(3 if lit else 2)
                if int(((ang + .035) % 1 + .02 * math.sin(((ang + .035) % 1) * 18.8)) * 9) != stone:
                    a[y, x] = K(1)
            elif d > 6.6:
                a[y, x] = O
            else:
                a[y, x] = (AZ(1) if dx + dy < 0 else AZ(0)) if night else (GL(2) if dx + dy < 2 else GL(1))
    c = I("post", 1), I("post", 3)
    a[5:19, 11], a[5:19, 12] = c[1], c[0]
    a[11, 5:19], a[12, 5:19] = c[1], c[0]
    if not night:
        for x, y in ((7, 9), (8, 8), (9, 7), (14, 9), (15, 8), (8, 15), (9, 14)):
            a[y, x] = GL(3)
    draw(a, 1, 17, ["VV..", "UVV.", ".UTU"])  # a cushion of moss on the sill stones
    return a


def bunch(a, x, y, stems, dark, mid, light, head=None):
    """A drying bunch, heads down: bare stalks bound with red thread, then stems that part toward their ends. `stems`
    gives a row of (px right of the knot at the end, length, tone) from the back to the front."""
    R(a, x, y, x + 2, y, TH(3))
    R(a, x, y + 1, x + 2, y + 2, FR(3))
    a[y + 2, x:x + 3] = FR(1)
    for dx, n, tone in stems:
        col = (dark, mid, light)[tone]
        for j in range(n):
            c = x + 1 + round(dx * min(1, (j + 1) / (n * .7)))
            a[y + 3 + j, c:c + 2] = col
        if dx:  # a leaf stands off the stem's end, outward
            a[y + n:y + n + 2, x + 1 + dx + (2 if dx > 0 else -1)] = col
        c = x + 1 + dx
        if head:
            R(a, c, y + n, c + 1, y + 2 + n, head(2 + tone))


def herb_string():
    """The long string: rosemary, lavender and sage, each bunch as long as it dried."""
    a = new(48, 20)
    for x in range(48):
        a[1 + (x % 24 > 5) + (x % 24 > 9) - (x % 24 > 17) - (x % 24 > 21), x] = TH(3)
    bunch(a, 6, 2, ((-4, 8, 0), (4, 9, 0), (-3, 10, 0), (3, 11, 0), (-2, 12, 1), (2, 11, 1), (0, 13, 2)), ND(1), ND(3), ND(4))
    bunch(a, 21, 2, ((-5, 9, 0), (5, 10, 0), (-2, 9, 0), (3, 9, 0), (-3, 12, 1), (2, 13, 1), (0, 11, 2)), MO(1), MO(2), MO(3), RT)
    bunch(a, 38, 3, ((-4, 9, 0), (4, 7, 0), (3, 9, 0), (-3, 9, 0), (2, 10, 1), (-2, 11, 1), (0, 9, 2)), SG(1), SG(2), SG(3))
    return a


def herb_string_b():
    """The short string: yarrow gone gold and a bunch of rowan."""
    a = new(32, 20)
    for x in range(32):
        a[1 + (x % 32 > 7) + (x % 32 > 12) - (x % 32 > 21) - (x % 32 > 26), x] = TH(3)
    bunch(a, 6, 2, ((-4, 9, 0), (4, 8, 0), (-2, 9, 0), (3, 9, 0), (-2, 12, 1), (2, 11, 1), (0, 12, 2)), MO(1), MO(2), MO(3), GD)
    bunch(a, 21, 3, ((-5, 7, 0), (4, 9, 0), (-3, 8, 0), (3, 8, 0), (-2, 10, 1), (2, 11, 1), (0, 9, 2)), ND(1), ND(3), ND(4), lambda s: FR(s - 1))
    return a


# ---------------------------------------------------------------- shelves
def carcass(a, x0, x1, top, foot, boards, back=0):
    """A crooked case: uprights, a dark back, a board at every row of `boards` (its lit front edge)."""
    R(a, x0, top, x1, foot, O)
    R(a, x0 + 1, top + 1, x1 - 1, foot - 1, I("post", back))
    for x, c in ((x0 + 1, 3), (x1 - 1, 1)):
        a[top + 1:foot, x] = I("post", c)
        a[top + 1:foot, x + (1 if c == 3 else -1)] = O
    for y in boards:
        a[y, x0 + 1:x1] = CR(2)
        a[y + 1, x0 + 1:x1] = I("post", 2)
        a[y + 2, x0 + 1:x1] = O


def jar_shelf():
    """The hall's stores: three bays that step up with the round of the wall, jars, crocks and a basket of roots."""
    a = new(48, 48)
    for x0, x1, top, boards in ((0, 16, 14, (14, 27, 40)), (16, 32, 10, (10, 24, 39)), (32, 47, 7, (7, 21, 38))):
        carcass(a, x0, x1, top, 47, boards)
        a[43:47, x0 + 3:x1 - 2] = I("post", 1)  # the plinth
        a[43, x0 + 3:x1 - 2] = I("post", 2)
    jar(a, 3, 18, 5, 9, SG)
    jar(a, 9, 20, 5, 7, AM)
    jar(a, 19, 16, 5, 8, FR)
    jar(a, 25, 14, 5, 10, ND)
    jar(a, 35, 12, 5, 9, AM, GD)
    jar(a, 41, 14, 4, 7, AZ)
    # the middle row: a basket of roots, two crocks, a bundle of candles
    rows(a, 33, [(3, 13)] * 3 + [(4, 12)] * 4, TH, 4)
    a[35, 5:12:2] = TH(6)
    draw(a, 4, 30, [".OO.OOO.", "OqrOqrqO", "OrqqrqqO"])
    jar(a, 19, 30, 6, 9, CR, SO)
    jar(a, 26, 32, 4, 7, SH)
    for x in (35, 38, 41):
        R(a, x, 28, x + 1, 37, CR(3))
        a[28:38, x] = CR(4)
        a[27, x] = K(1)
    a[32:34, 35:43] = FR(3)
    # on top: a crock of spoons on the left bay, books on the right one
    jar(a, 5, 6, 6, 8, SG, SG)
    draw(a, 5, 0, ["jj..ii", "jj..ii", ".i..h.", ".i.hh.", ".ii.h.", ".ii.h."])
    lying(a, 18, 6, 12, FR)
    lying(a, 34, 3, 11, AZ)
    return a


def tall_shelf():
    """A narrow case by the stair: bottles, odd things, a candle on top."""
    a = new(16, 48)
    carcass(a, 1, 14, 13, 47, (13, 24, 35))
    candle(a, 6, 3, 5)
    jar(a, 4, 17, 4, 7, GD)
    jar(a, 9, 18, 4, 6, FR)
    draw(a, 4, 27, ["..OOOO..", ".OjjihO.", ".OjihhO.", "OOjihhOO", "OOOOOOOO", "OOOOOOOO", ".OOOOOO."])  # an egg in a nest
    a[31, 5:11], a[32, 5:11] = TH(5), TH(3)
    a[31, 6:11:2] = TH(4)
    spine(a, 4, 39, 45, SG)
    spine(a, 7, 38, 45, FR, band=3)
    spine(a, 10, 40, 45, AZ)
    return a


def book_shelf_low():
    """The study's low case under the round window: two crooked bays of books, some lying, a plant and a cup on top."""
    a = new(48, 32)
    carcass(a, 0, 25, 9, 31, (9, 20))
    carcass(a, 24, 47, 7, 31, (7, 19))
    for x, y0, y1, c, w, b in ((3, 13, 19, FR, 3, 2), (6, 14, 19, SG, 3, 0), (9, 13, 19, AZ, 4, 3), (13, 14, 19, AM, 3, 0),
                               (3, 24, 29, AZ, 3, 0), (6, 25, 29, FR, 3, 0), (15, 24, 29, SG, 4, 2), (19, 25, 29, LI, 3, 0),
                               (27, 11, 18, LI, 4, 2), (31, 12, 18, FR, 3, 0), (39, 11, 18, SG, 3, 0), (42, 12, 18, AM, 3, 3),
                               (27, 23, 29, SG, 3, 0), (30, 24, 29, FR, 4, 2), (34, 23, 29, AZ, 3, 0), (37, 24, 29, LI, 3, 0)):
        spine(a, x, y0, y1, c, w, b or None)
    for j in range(6):  # one book leans in the gap it left
        a[14 + j, 17 + (5 - j) // 2:20 + (5 - j) // 2] = FR(3)
        a[14 + j, 20 + (5 - j) // 2] = FR(1)
    lying(a, 9, 26, 6, FR)
    lying(a, 34, 15, 5, AZ)
    lying(a, 40, 26, 6, AM)
    lying(a, 3, 5, 13, LI)
    lying(a, 5, 1, 10, SG)
    rows(a, 2, [(28, 35)] * 3 + [(29, 34)] * 2, AM, 2)  # a clay pot with a sprig
    leaves(a, ((30, 2, -1), (32, 2, 1), (34, 2, 1)), ND(1), ND(3), ND(5))
    draw(a, 39, 2, ["OOOO..", "OjiOO.", "OjiO.O", "OihOO.", ".OO..."])
    return a


def scroll_shelf():
    """Rolled charts in a tall case, tied, and a star globe on its top."""
    a = new(16, 48)
    carcass(a, 1, 14, 14, 47, (14, 25, 36))
    egg(a, 7.5, 6.5, 6, 6, AZ, 2)
    for x, y in ((5, 4), (9, 6), (6, 9)):
        a[y, x:x + 2] = CR(4)
    for y, x in zip(range(1, 12), (11, 12, 13, 13, 14, 14, 14, 13, 13, 12, 11)):  # its brass meridian
        a[y, x] = GD(3 if y < 6 else 2)
    a[12, 6:10], a[13, 5:11] = GD(3), GD(1)
    for x, y, w, tie in ((3, 21, 10, FR), (4, 18, 8, AZ), (3, 32, 9, SG), (4, 29, 8, FR)):  # rolled charts, tied
        R(a, x, y, x + w - 1, y + 3, O)
        a[y + 1, x + 1:x + w - 1], a[y + 2, x + 1:x + w - 1] = CR(4), CR(2)
        a[y + 1:y + 3, x + w // 2] = tie(3)
    lying(a, 4, 42, 8, FR)
    lying(a, 4, 38, 7, SG)
    return a


def keepsake_shelf():
    """The bedroom's low case: keepsakes and letters, and Rosmarin's hat on its top."""
    a = new(48, 40)
    carcass(a, 0, 47, 17, 39, (17, 28))
    for x in (16, 31):
        a[20:39, x], a[20:39, x + 1] = I("post", 2), O
    spine(a, 3, 21, 27, LI, 4, 2)
    spine(a, 7, 22, 27, AZ)
    spine(a, 10, 21, 27, FR, 3, 3)
    draw(a, 19, 22, ["OOOOOOOOO", "OjjjNjjiO", "OhhhNhhhO", "OjjjNjjiO", "OhhhNhhhO", "OjjjNjjiO"])  # letters, tied
    jar(a, 34, 20, 5, 8, GD)
    jar(a, 41, 21, 4, 7, SG)
    lying(a, 4, 34, 11, SG)
    lying(a, 5, 31, 8, FR)
    rows(a, 31, [(19, 29)] * 6 + [(20, 28)], TH, 4)  # a wool basket
    draw(a, 20, 29, ["OOO.OOOO.", "OxwOQPPNO", "OwvOPPNMO"])
    draw(a, 35, 32, ["..OOO...", ".OedcO..", "OedccbO.", "OdccbbO.", "OOOOOOOO"])  # a round river stone
    # the hat: a wide soft brim, a tall cone whose tip has fallen over, a band with a sprig
    hat = [(9, 13), (8, 15), (8, 17), (9, 18), (10, 18), (10, 18), (9, 19), (9, 19), (8, 20), (8, 20), (7, 21)]
    for j, (p, q) in enumerate(hat):
        y = 1 + j
        a[y, p:q + 1] = O
        a[y, p + 1:q] = LI(1)
        a[y, p + 1:p + 3] = LI(2)
        a[y, q - 2:q] = LI(0)
    a[1, 9:14] = O
    a[3:6, 6:9], a[4, 7] = O, LI(2)
    a[3, 6], a[5, 6] = 0, 0
    a[9:11, 9:20] = GD(2)
    a[10, 9:20] = GD(1)
    leaves(a, ((18, 9, 1), (20, 8, 1)), ND(2), ND(3), ND(5))
    rows(a, 11, [(2, 26), (1, 27), (0, 28), (1, 27), (3, 25)], LI, 1)
    a[12, 3:14] = LI(2)
    # beside it a candle and a small mirror
    candle(a, 32, 6, 5)
    draw(a, 38, 5, ["..OOO..", ".OlmlO.", "OlEEDkO", "OmEDDkO", "OmEDCkO", "OlDDCkO", "OlDCCkO", ".OklkO.", "..OOO..", "...O...",
                    ".OlkkO.", "OOOOOOO"])
    return a


# ---------------------------------------------------------------- hall
def hermit_counter():
    """A slab of weathered wood on a boarded front, bowed toward the room, moss at its foot; on it the elderfruit
    basket, an open book of orders she has lost her place in, a candle and two bottles."""
    a = new(64, 32)
    bow = [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1]
    for x in range(64):
        b = bow[x // 4]
        y0, y1 = 9 + (x < 2 or x > 61), 18 - b
        a[y0:32 - b, x] = O
        a[y0 + 1:y1 - 2, x] = I("post", 3)
        a[y0 + 1, x] = a[y1 - 2, x] = CR(2)
        a[y1 - 1, x], a[y1, x] = I("post", 2), O
        a[y1 + 1, x] = I("post", 0)
        k = (0, 9, 17, 27, 36, 44, 54, 63)
        i = sum(x >= q for q in k) - 1
        a[y1 + 2:31 - b, x] = I("post", (2, 1, 2, 2, 1, 2, 1, 2)[i])
        if x in k[1:]:
            a[y1 + 1:31 - b, x] = O
        if x - 1 in k:
            a[y1 + 2:31 - b, x] = I("post", 3)
        a[27 - b, x] = I("post", 1)
    a[9:32, 0] = a[9:32, 63] = O
    a[9, :] = np.where(a[9, :] == 0, 0, O)
    for x, y, n in ((4, 13, 7), (24, 11, 6), (52, 13, 8), (38, 14, 5), (13, 24, 2), (30, 23, 2), (49, 25, 2)):
        a[y, x:x + n] = I("post", 1)
    # the basket of elderfruit
    rows(a, 7, [(3, 17)] * 2 + [(4, 16)] * 4 + [(5, 15)], TH, 4)
    a[9, 5:16:2] = a[11, 6:15:2] = TH(6)
    draw(a, 4, 2, ["...OOOOOO...", ".OOLMOLMLOO.", "OLMLLNMLLMLO", "OMNLMLLMNLLO", "OLLMLLMLLMLO"])
    leaves(a, ((8, 3, -1), (14, 3, 1)), ND(1), ND(3), ND(5))
    # the open book
    draw(a, 24, 8, [".OOOOOO.OOOOOO.", "OjjjjjiOjjjjjiO", "OjhhhjiOjhhjjiO", "OjjjjjiOjjjjjiO", "OjhhjjiOjhhhjiO", "ONNNNNNONNNNNNO",
                    ".OOOOOOOOOOOOO."])
    a[9:15, 34] = FR(3)  # a ribbon
    candle(a, 44, 1, 7)
    jar(a, 50, 4, 5, 10, SG)
    jar(a, 56, 6, 5, 8, AM)
    draw(a, 1, 28, ["..VV..", ".VUUV.", "VUTUUT", "UTSTTS"])
    draw(a, 55, 27, ["..VVV..", ".VUUUV.", "UUTTUUT", "TTSSTTS"])
    return a


def bird_perch():
    """A dead branch in a box of stones, for the birds she talks to: a nest, a seed cup, a bell and a ribbon."""
    a = new(32, 56)
    m = {}
    for pts, w in (([(15, 46), (14, 34), (16, 22), (13, 10), (15, 3)], 3), ([(15, 28), (24, 20), (27, 11)], 2),
                   ([(14, 33), (6, 26), (3, 17)], 2), ([(14, 14), (22, 7)], 2), ([(6, 26), (9, 18)], 1)):
        hb.line(m, pts, I("post", 2), w)
    hb.lay(a, m)
    for x, y in m:  # lit on the left, bark in shade on the right
        if (x - 1, y) not in m:
            a[y, x] = CR(2) if y < 13 or 17 < y < 28 else I("post", 3)
        elif (x + 1, y) not in m and (x - 1, y) in m:
            a[y, x] = I("post", 1)
    # the nest in the right fork, two eggs in it
    rows(a, 14, [(19, 31), (18, 31), (19, 31), (20, 30), (22, 28)], TH, 3)
    for x, y, n in ((20, 15, 4), (25, 16, 4), (22, 17, 3)):
        a[y, x:x + n] = TH(5)
    draw(a, 21, 11, [".OO.OO..", "OIIOIIO.", "OIHOIHO.", "OOOOOOOO"])
    # the seed cup hung on the left
    a[27:30, 5] = K(1)
    rows(a, 30, [(1, 9), (1, 9), (2, 8), (3, 7)], AM, 2)
    a[30, 2:9] = GD(3)
    # a small brass lantern hung from the right fork: it keeps the birds' corner lit after dark
    a[21:24, 24] = O
    draw(a, 20, 24, ["...OOO...", "..OnmlO..", ".OOOOOOO.", ".OqsssqO.", ".OqstsqO.", ".OrstsrO.", ".OqsssqO.", ".OOOOOOO.", "..OmllO..",
                     "...OOO..."])
    # the box: boards, stones and moss heaped in it
    box(a, 3, 43, 28, 55, wood, 2)
    a[49, 4:28] = I("post", 1)
    a[50, 4:28] = I("post", 3)
    for x in (4, 26):
        a[44:55, x:x + 2] = I("post", 3 if x == 4 else 1)
    egg(a, 8, 43, 5, 3.4, K, 3)
    egg(a, 22, 43, 5, 3.4, K, 2)
    egg(a, 16, 44, 5, 3, K, 3)
    draw(a, 11, 40, [".VV...", "VUUVV.", "UTUUTU"])
    a[48, 6:26] = I("post", 2)  # the stones end at the box's rim
    return a


def toadstool(a, x, y, w, col):
    """A capped toadstool, `w` wide (odd): a domed cap with pale spots, a cream stalk 4 tall."""
    m = w // 2
    for j, (p, q) in enumerate(((2, w - 3), (1, w - 2), (0, w - 1), (0, w - 1))):
        a[y + j, x + p:x + q + 1] = O if j == 0 else col(3)
        a[y + j, x + p] = a[y + j, x + q] = O
        if j:
            a[y + j, x + q - 1] = col(2)
            a[y + j, x + p + 1] = col(4)
    a[y + 1, x + m:x + m + 2] = CR(4)
    a[y + 4, x:x + w] = O
    R(a, x + m - 1, y + 4, x + m + 1, y + 8, CR(3))
    a[y + 4:y + 9, x + m - 1], a[y + 4, x + m - 1:x + m + 2] = CR(4), CR(2)
    a[y + 5:y + 9, x + m - 2] = a[y + 5:y + 9, x + m + 2] = O


def toadstool_log():
    """An old log by the way out: a toadstool grown on it, and the brass lantern she leaves burning for callers."""
    a = new(16, 24)
    rows(a, 14, [(2, 14), (1, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (1, 15), (2, 14)], lambda s: I("post", s), 1)
    egg(a, 3.5, 18.5, 3.6, 4.6, CR, 1)
    a[18:20, 3:5] = CR(0)
    toadstool(a, 0, 5, 7, FR)
    draw(a, 7, 1, ["...OOO...", "..O...O..", "..OOOOO..", ".OnnmmlO.", ".OOOOOOO.", ".OqsssqO.", ".OqstsqO.", ".OrsssrO.", ".OqrsrqO.",
                   ".OOOOOOO.", ".OnmmllO.", ".OOOOOOO."])
    draw(a, 9, 13, [".VV.VV.", "VUUTUUT", "T.T..T."])
    for x, y, n in ((8, 17, 5), (10, 20, 4)):
        a[y, x:x + n] = I("post", 0)
    return a


def rug_braided():
    """The hall's oval rag rug: five braids, plum, moss and cream."""
    a = new(64, 32)
    cols = [(LI(0), LI(1)), (LI(1), LI(2)), (MO(1), MO(2)), (LI(1), LI(2)), (CR(1), CR(2)), (MO(1), MO(2)), (MO(1), MO(2))]
    for y in range(32):
        for x in range(64):
            fx = max(abs(x - 31.5) - 16, 0)
            d = 15.6 - (fx * fx + (y - 15.5) ** 2) ** .5
            if d < 0:
                continue
            i, r = divmod(d, 2.7)
            base, tick = cols[int(i)]
            side = 1 if y < 16 else -1
            a[y, x] = tick if (x * side + int(d)) % 5 < 2 and r > .8 else base
            if r < .8 and i:
                a[y, x] = LI(0) if cols[int(i)][0] in (LI(1), LI(0)) else MO(0)
            if d < .9:
                a[y, x] = O
    return a


# ---------------------------------------------------------------- the plant room
def clump(a, tops, x0, foot, dark, mid, light, lit):
    """A plant's body: the top row of each column in `tops` (from x0), dark low down and between the shoots, and the
    leaves of `lit` (x, y, lean) placed by hand, each a 3 px stroke with a lit tip."""
    for i, top in enumerate(tops):
        x = x0 + i
        a[top:foot, x] = mid
        a[top + (foot - top) * 3 // 5:foot, x] = dark
        if i and tops[i - 1] < top - 1:
            a[top:top + 3, x] = dark
    leaves(a, lit, dark, mid, light)


def frond(a, x, y, pts, dark, mid, light):
    """An arching fern frond from (x, y): `pts` are its midrib's steps, leaflets hang from it in pairs."""
    n = len(pts)
    for k, (dx, dy) in enumerate(pts):
        r = 0 if k in (0, n - 1) else 1 if k == 1 or k > n - 3 else 2
        a[y + dy - (r > 1):y + dy + r + 1, x + dx] = mid if k % 2 else dark
        a[y + dy - (r > 1), x + dx] = light


def planter_long():
    """Three troughs in a row along the lean-to's back, no two alike: lavender and sage, a fern and chamomile, thyme,
    foxglove and a pot of toadstools."""
    a = new(96, 40)
    for x0, x1, top in ((0, 33, 24), (33, 62, 22), (62, 95, 25)):
        R(a, x0 + 2, top - 1, x1 - 2, top + 1, SO(0))
    # lavender: a low grey green bush, its stems fanned out, a spike on each
    clump(a, [22, 20, 18, 19, 17, 16, 18, 16, 17, 16, 18, 17, 19, 21], 0, 26, ND(1), ND(3), ND(5),
          ((2, 23, -1), (5, 21, -1), (8, 23, 1), (10, 20, 1), (12, 24, 1)))
    for x, y, lean in ((1, 9, -1), (4, 5, 0), (7, 2, 0), (10, 6, 0), (13, 8, 1)):
        a[y + 6:19, x - lean] = ND(2)
        a[y + 1:y + 6, x], a[y + 2:y + 7, x + 1] = RT(3), RT(2)
        a[y:y + 2, x] = RT(4)
        a[y + 4, x] = RT(4)
    # sage: broad leaves that stand up like ears
    clump(a, [23, 21, 21, 20, 21, 20, 20, 21, 20, 22], 14, 26, SG(0), SG(1), SG(2), ())
    for x, y in ((14, 17), (22, 16), (18, 12), (16, 19), (20, 19)):
        R(a, x, y, x + 2, y + 5, SG(2))
        a[y - 1, x + 1], a[y + 6, x + 1] = SG(3), SG(1)
        a[y:y + 4, x], a[y + 1:y + 6, x + 2] = SG(3), SG(1)
    # a fern, arching over its neighbours
    frond(a, 29, 24, ((0, 0), (0, -3), (-1, -6), (-2, -9), (-3, -11), (-4, -12), (-5, -12), (-6, -11)), CP(1), CP(2), CP(3))
    frond(a, 29, 24, ((0, -1), (1, -4), (2, -7), (3, -9), (4, -10), (5, -10), (6, -9), (7, -7)), CP(1), CP(2), CP(3))
    frond(a, 29, 24, ((0, -2), (0, -7), (1, -11), (1, -14), (2, -16), (3, -17), (4, -17)), CP(1), CP(2), CP(4))
    frond(a, 28, 25, ((0, 0), (-2, -3), (-3, -4), (-4, -4), (-5, -3)), CP(0), CP(1), CP(3))
    frond(a, 29, 25, ((1, -1), (2, -3), (3, -4), (4, -4)), CP(0), CP(1), CP(3))
    # chamomile: feathery and uneven, daisies on thin stalks above it
    clump(a, [22, 20, 19, 20, 18, 17, 19, 18, 16, 18, 19, 17, 19, 21, 22], 36, 24, MO(1), LE(2), LE(3),
          ((38, 22, -1), (41, 20, 1), (45, 21, -1), (48, 22, 1)))
    for x, y in ((37, 14), (41, 11), (45, 12), (49, 15)):
        a[y + 2:20, x + 1] = LE(2)
        a[y, x:x + 3] = a[y + 1, x:x + 3] = CR(4)
        a[y + 1, x + 1], a[y + 2, x + 1] = GD(3), CR(2)
    # thyme: a mat that creeps over the board
    clump(a, [22, 21, 20, 20, 19, 20, 21, 20, 21, 22], 51, 24, CP(0), CP(1), CP(2), ((53, 22, -1), (56, 21, 1), (59, 23, 1)))
    for x, y in ((53, 19), (56, 18), (59, 20)):
        a[y, x:x + 2] = RT(4)
    # marjoram: three rounded shoots of unlike height
    clump(a, [24, 22, 20, 19, 19, 21, 18, 16, 15, 15, 17, 20, 18, 19, 22], 62, 27, MO(1), MO(2), MO(3),
          ((64, 23, -1), (66, 21, 1), (69, 19, -1), (71, 18, 1), (74, 21, 1), (68, 24, 1)))
    # foxglove: two tall stems hung with bells that grow toward the foot, over a rosette of long leaves
    for x, y in ((78, 1), (85, 7)):
        a[y:26, x] = ND(2)
        a[y, x], a[y + 1, x - 1:x + 2] = RT(3), RT(4)
        for j, (b, w) in enumerate(((-2, 2), (1, 2), (-2, 2), (1, 3), (-3, 3), (1, 3))):
            yy = y + 3 + j * 2
            R(a, x + b, yy, x + b + w - 1, yy + 1, RT(4))
            a[yy + 1, x + b:x + b + w] = RT(3)
            a[yy, x + b] = RT(5)
    for x, y, s, n in ((77, 24, -1, 5), (80, 23, 1, 6), (84, 24, -1, 5), (79, 25, -1, 4), (82, 25, 1, 5)):
        for j in range(n):
            a[y - j:y - j + 3, x + s * (j // 2)] = ND(2)
            a[y - j, x + s * (j // 2)] = ND(4)
    toadstool(a, 87, 16, 7, AM)
    for x0, x1, top, tone in ((0, 33, 25, 2), (34, 61, 23, 1), (62, 95, 26, 2)):
        box(a, x0, top, x1, 39, wood, tone)
        a[top + 1, x0 + 1:x1] = CR(2)
        a[top + 2, x0 + 1:x1] = I("post", tone + 1)
        a[top + 6, x0 + 1:x1] = O
        a[top + 7, x0 + 1:x1] = I("post", tone + 1)
        for x in (x0 + 4, x1 - 5):
            a[top + 1:39, x:x + 2] = K(2)
            a[top + 1:39, x] = K(3)
    draw(a, 9, 25, [".VV...", "VUUV..", ".TUTU.", "..T..."])
    draw(a, 70, 26, ["..VV.", ".VUUV", ".TUT.", "..T.."])
    leaves(a, ((44, 26, -1), (46, 28, 1), (57, 26, 1)), CP(0), CP(1), CP(3))  # hanging sprays
    return a


def stone_basin():
    """A round stone basin on a squat foot, water lilies, a dripping spout stone; the watering can leans on it."""
    a = new(32, 32)
    # foot and bowl
    rows(a, 22, [(6, 24), (7, 23), (8, 22), (8, 22), (8, 22), (7, 23), (6, 24), (5, 25), (5, 25)], K, 2)
    rows(a, 10, [(2, 28), (1, 29), (0, 30), (0, 30), (0, 30), (0, 30), (0, 30), (0, 30), (1, 29), (1, 29), (2, 28), (4, 26), (6, 24)], K, 3)
    for y in range(6, 17):
        for x in range(32):
            e = ((x - 15) / 15.5) ** 2 + ((y - 11) / 5.4) ** 2
            f = ((x - 15) / 12.6) ** 2 + ((y - 11) / 3.6) ** 2
            if e <= 1:
                a[y, x] = O if ((x - 15) / 14.6) ** 2 + ((y - 11) / 4.5) ** 2 > 1 else K(4) if y < 12 else LI(4)
            if f <= 1:
                a[y, x] = K(1) if ((x - 15) / 12.6) ** 2 + ((y - 12) / 3.6) ** 2 > 1 else I("water", 3)
    for x, y, n in ((7, 11, 5), (17, 10, 6), (12, 13, 5)):
        a[y, x:x + n] = I("water", 5)
    draw(a, 18, 11, [".XXY.", "XYYYX", ".XXX."])
    draw(a, 9, 9, ["..Q..", ".QjQ.", "XPQPX", ".XXX."])
    for x, y0, y1 in ((8, 17, 20), (19, 17, 21), (13, 18, 20)):
        a[y0:y1, x] = K(1)
        a[y0:y1, x + 1] = K(4)
    draw(a, 0, 17, ["VV...", "UUV..", ".TUV.", "..T.."])
    # the copper watering can before it
    draw(a, 17, 17, ["....OOOO.....", "...O....O....", "..OOOOOOOOOO.", "O.OtsrrqqOOsO", "sOOsrrrqqqOrO", ".srOsrrqqpOO.", "..OOsrrqqpO..",
                     "...OsrrrqpO..", "...OsrrrqpO..", "...OsrrrqpO..", "...OsrrqqpO..", "...OOOOOOOO.."])
    return a


def stand_wizard():
    """The furniture corner's stand (note 132): a crooked little lectern with her price book, a gold star on its front."""
    a = new(16, 32)
    rows(a, 27, [(4, 11), (3, 12), (2, 13), (2, 13)], lambda s: I("post", s), 2)
    box(a, 5, 13, 10, 28, wood, 2)
    rows(a, 6, [(2, 13), (1, 14), (1, 14), (1, 14), (0, 15), (0, 15), (0, 15), (0, 15)], lambda s: I("post", s), 2)
    a[13, 1:15] = CR(2)
    draw(a, 2, 5, [".OOOOOOOOOO.", "OjjjjOjjjjiO", "OjhhjOjhhjiO", "OjjjjOjjjjiO", "OjhhjOjhjjiO", "OAAAAOAAAAAO", ".OOOOOOOOOO."])
    draw(a, 4, 16, ["...nn...", "...nn...", "nnnonnnn", ".nnonnl.", "..nnnl..", ".nmOOml.", ".l....l."])
    a[4:9, 13], a[3, 13:15], a[2, 14:16] = CR(4), CR(3), CR(4)  # a quill
    return a


def rug_roll():
    """A rolled star rug tied with cord, lying before the stand."""
    a = new(16, 16)
    rows(a, 6, [(1, 14), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (1, 14)], AZ, 1)
    a[8, 5:13] = AZ(2)
    for x in (6, 12):
        a[7:15, x:x + 2] = GD(2)
        a[12:15, x:x + 2] = GD(1)
    draw(a, 0, 6, [".OOOO", "OqwvO", "OvAwO", "OwAvO", "OvwAO", "OwvAO", "OvAvO", "OAvwO", "OwvqO", ".OOOO"])
    a[10, 9:11] = CR(4)
    return a


def star_cushion():
    """A floor cushion from the furniture corner, plum with a gold star."""
    a = new(16, 16)
    rows(a, 5, [(2, 13), (1, 14), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (1, 14), (1, 14), (2, 13)], LI, 1)
    a[6, 3:12] = a[7, 2:5] = LI(2)
    a[12, 2:14], a[13, 3:13] = LI(0), LI(0)
    draw(a, 5, 6, ["...n..", "..nn..", "nnnnmm", ".nnmm.", ".nmmm.", "nm..mm"])
    for x in (0, 14):  # tassels
        a[13:15, x:x + 2] = GD(2)
    return a


def potting_corner():
    """Stacked clay pots, a sack of leaf mould with a trowel in it, one seedling."""
    a = new(32, 32)
    for y, x, w in ((21, 1, 14), (15, 2, 12), (9, 3, 10)):  # a stack, mouths down
        rows(a, y, [(x + 1, x + w - 2)] + [(x + 1, x + w - 2)] * 5 + [(x, x + w - 1)] * 3, AM, 2)
        a[y + 6, x + 1:x + w - 1] = AM(3)
    rows(a, 29, [(1, 14), (1, 14), (2, 13)], AM, 1)
    leaves(a, ((7, 9, -1), (9, 9, 1)), CP(1), CP(2), CP(4))
    rows(a, 14, [(19, 27), (18, 28), (18, 28), (17, 29), (17, 30)] + [(16, 30)] * 4 + [(16, 31)] * 5 + [(15, 31)] * 2 + [(16, 30)], CR, 2)
    rows(a, 11, [(18, 24), (17, 28), (17, 29), (17, 29), (18, 28)], CR, 3)
    a[13:15, 19:28] = SO(0)
    a[13, 20:24] = SO(1)
    for x, y, n in ((19, 20, 4), (26, 19, 2), (22, 25, 5), (18, 27, 3)):
        a[y, x:x + n] = CR(1)
    draw(a, 21, 3, ["..OO", ".OqO", ".OrO", ".OqO", ".OdO", "OedO", "OedO", "OedO", "OecO", "OdcO"])
    return a


# ---------------------------------------------------------------- the study
def book_table():
    """Her book table: piles that have begun to lean, an open book, a cup gone cold, a candle and three pairs of
    spectacles, since she can never find one."""
    a = new(32, 48)
    box(a, 0, 18, 31, 38, wood, 3)
    a[24, 1:31] = a[31, 1:31] = I("post", 2)
    a[19, 1:31] = CR(2)
    a[36, 1:31], a[37, 1:31] = CR(2), I("post", 1)
    for x in (2, 26):
        box(a, x, 38, x + 3, 47, wood, 2)
    R(a, 6, 39, 25, 41, I("post", 0))
    # books shoved under it
    lying(a, 9, 43, 13, FR)
    lying(a, 11, 39, 10, SG)
    # the leaning piles
    for x, y, w, c in ((2, 20, 13, FR), (3, 16, 12, SG), (2, 12, 12, AZ), (4, 8, 11, AM), (3, 4, 10, LI)):
        lying(a, x, y, w, c)
    for x, y, w, c in ((20, 16, 10, AZ), (21, 12, 9, FR)):
        lying(a, x, y, w, c)
    candle(a, 24, 3, 4)
    draw(a, 6, 26, [".OOOOOO.OOOOOO.", "OjjjjjiOjjjjjiO", "OjhhhjiOjhhjjiO", "OjjjjjiOjMMjjiO", "OjhhjjiOjhhhjiO", "OjjjjjiOjjjjjiO",
                    "OCCCCCCOCCCCCCO", ".OOOOOOOOOOOOO."])
    for x, y in ((22, 21), (2, 32), (22, 32)):  # spectacles
        draw(a, x, y, ["OOO.OOO", "OEkOkEO", "OOO.OOO"])
    draw(a, 24, 26, ["OOOO..", "OqpOO.", "OjiO.O", "OjiOO.", ".OO..."])
    return a


def cauldron():
    """The iron pot on three stones over embers: the green gold broth she tends, a ladle, a sprig, soft steam."""
    a = new(32, 48)
    # steam: two soft curls
    for x, y in ((11, 9), (10, 8), (10, 7), (11, 6), (12, 5), (13, 4), (13, 3), (12, 2), (11, 1), (17, 11), (18, 10), (18, 9), (17, 8),
                 (17, 7), (18, 6)):
        a[y, x:x + 2] = LI(5 if y > 5 else 4)
    # the fire ring
    rows(a, 38, [(3, 28), (1, 30), (0, 31), (0, 31), (0, 31), (0, 31), (1, 30), (1, 30), (3, 28)], K, 1)
    R(a, 5, 38, 26, 43, I("trim", 0))
    draw(a, 6, 36, ["..r....s....r...r..", ".rs.r..sr..rs..rs..", "rssrsr.ssrrssr.rssr", "ssttssrsttssttsstts", "rsttttsstttttsttssr", "qrrssrrqrssrrqrssrq",
                    "pqqprrqpqqrqpqqrqpp"])
    for cx, cy, rx, ry, t in ((5, 43, 5.4, 4, 3), (14, 45, 5, 3, 2), (22, 45, 5, 3, 3), (28, 42.5, 3.9, 4, 2)):
        egg(a, min(cx, 26.5) if rx < 5 else cx, cy, rx, min(ry, 46 - cy + .9), K, t)
    # the belly
    belly = [(3, 28), (2, 29), (2, 29), (1, 30), (1, 30), (1, 30), (1, 30), (1, 30), (1, 30), (2, 29), (2, 29), (3, 28), (4, 27), (5, 26), (7, 24), (10, 21)]
    for j, (p, q) in enumerate(belly):
        y = 23 + j
        a[y, p:q + 1] = O
        a[y, p + 1:q] = SI(1)
        a[y, p + 2:p + 6] = SI(2)
        a[y, q - 6:q] = SI(0)
        if j > 11:
            a[y, p + 3:q - 2] = AM(1)  # the fire's glow under it
    for y, x, n in ((27, 4, 3), (28, 3, 3), (29, 3, 3), (30, 4, 2)):
        a[y, x:x + n] = SI(3)
    a[33, 2:30] = SI(0)
    a[32, 3:29] = SI(2)
    # the mouth
    for y in range(13, 26):
        for x in range(32):
            e = ((x - 15.5) / 16) ** 2 + ((y - 19) / 5.6) ** 2
            if e <= 1:
                a[y, x] = O if ((x - 15.5) / 15) ** 2 + ((y - 19) / 4.7) ** 2 > 1 else SI(3) if y < 21 and x < 22 else SI(2)
            if ((x - 15.5) / 12.6) ** 2 + ((y - 19.2) / 3.4) ** 2 <= 1:
                a[y, x] = O if ((x - 15.5) / 12.6) ** 2 + ((y - 20.2) / 3.4) ** 2 > 1 else MO(3)
    for x, y, n in ((6, 19, 5), (17, 21, 6), (12, 18, 4)):
        a[y, x:x + n] = MO(4)
    for x, y in ((9, 20), (20, 19)):  # bubbles
        draw(a, x, y, ["oo", "oV"])
    leaves(a, ((14, 21, 1), (22, 20, -1)), ND(1), ND(3), ND(4))
    # ring handles and the ladle
    draw(a, 0, 26, ["OOO.", "OdO.", "OcOO", "OdcO", ".OO."])
    draw(a, 28, 26, [".OOO", ".OcO", "OObO", "OcbO", ".OO."])
    m = {}
    hb.line(m, [(21, 18), (27, 7)], I("post", 3), 2)
    hb.lay(a, m)
    return a


def hermit_stove():
    """A squat cooking stove of the tower's stone: a kettle, a pan, the fire behind an iron door, wood stacked beside."""
    a = new(32, 48)
    R(a, 0, 17, 31, 47, O)
    R(a, 1, 18, 30, 21, SI(2))  # the iron plate
    a[18, 1:31], a[21, 1:31] = SI(3), SI(1)
    y = 23
    for n, js in ((7, (11, 21)), (6, (6, 26)), (6, (8, 24)), (5, (13, 22))):
        R(a, 1, y, 30, y + n - 1, K(3))
        a[y, 1:31], a[y + n - 1, 1:31] = K(4), K(1)
        for j in js:
            a[y:y + n, j] = K(1)
            a[y:y + n - 1, j + 1] = K(4)
        a[y:y + n - 1, 29:31] = K(2)
        y += n
    # the fire's mouth
    for j, (p, q) in enumerate(((11, 20), (9, 22), (8, 23)) + ((8, 23),) * 9):
        a[28 + j, p:q + 1] = O
        if j:
            a[28 + j, p + 1:q] = I("trim", 1)
    draw(a, 9, 31, [".....r....r...", "..r..s...rr...", ".rs.rsr..rs.r.", ".rssrssr.rssrr", "rsttssttrsttsr", "rsttttttsttttr", "qrsttttsrsttrq", "qqrrssrrqrrrqq"])
    a[38, 8:24] = SI(1)
    a[39, 7:25] = O
    for x in (10, 13, 16, 19, 22):
        a[34:38, x] = O
    # kettle and pan
    rows(a, 8, [(5, 12), (4, 13), (3, 14), (2, 15), (2, 15), (2, 15), (2, 15), (3, 14), (4, 13), (5, 12)], AM, 2)
    draw(a, 1, 2, ["...OOOOOOO....", "..OllllllkO...", ".OlO....OlO...", ".OlO.OO.OlO...", ".OlOOqqOOlO...", "..OOrrqpOO...."])
    draw(a, 14, 8, ["..OO", ".OrO", "OrqO", "rqO.", "qO.."])
    rows(a, 13, [(19, 29), (19, 29), (20, 28), (20, 28), (21, 27)], SI, 2)
    a[13, 20:29] = SI(4)
    draw(a, 20, 10, [".OOOOOOO.", "OXYtYXYtO", "OYXYXtYXO"])
    # the cook's cloth and moss at the foot
    draw(a, 24, 21, ["yxxx", "yMMM", "yxxx", "xwww", "yMMM", "yxxx", ".x.x"])
    draw(a, 1, 43, [".VV..", "VUUV.", "UTUTU", "TSTST"])
    return a


def loose_pages():
    """Pages that slid off the table and stayed there."""
    a = new(16, 16)
    draw(a, 1, 3, ["....jjj..", ".jjjjjjj.", ".jhhhjjjh", "..jjhhhjh", "..jhhjjjh", "...jjjhh.", "...hh...."])
    draw(a, 7, 9, ["jjjjjj.", "jhhhjji", ".jjjjji", ".jhhjji", ".iiiiii"])
    return a


# ---------------------------------------------------------------- the bedroom
def bed_hermit():
    """A narrow bed built of driftwood boards and a crooked headboard with a carved moon; a patchwork quilt."""
    a = new(32, 56)
    head = [(12, 19), (8, 23), (5, 26), (3, 28), (2, 29)] + [(1, 30)] * 17
    for j, (p, q) in enumerate(head):
        a[1 + j, p:q + 1] = O
        if j:
            a[1 + j, p + 1:q] = I("post", 2)
            a[1 + j, p + 1:p + 3] = CR(2)
            a[1 + j, q - 2:q] = I("post", 1)
    for x in (8, 16, 24):
        a[4 if x == 16 else 6:22, x] = I("post", 1)
        a[4 if x == 16 else 6:22, x + 1] = I("post", 3)
    draw(a, 12, 5, ["..nnn..", ".nnm...", ".nn....", ".nm...n", "..nnnm."])
    # posts with knobs
    for x in (0, 27):
        box(a, x, 8, x + 4, 55, wood, 2)
        egg(a, x + 2, 7, 2.6, 2.6, GD, 2)
    # bolster and pillow
    rows(a, 15, [(5, 26)] + [(4, 27)] * 6 + [(5, 26)], CR, 3)
    a[16, 6:18] = CR(4)
    for x, y in ((9, 18), (17, 19)):
        a[y, x:x + 4] = CR(2)
    # the turned down sheet and the quilt
    R(a, 4, 22, 27, 49, O)
    R(a, 5, 22, 26, 25, CR(3))
    a[22, 5:27], a[25, 5:27] = CR(4), CR(2)
    patch = [(SG(1), SG(2), 0), (LI(1), LI(2), 1), (MO(1), MO(2), 0), (SG(0), SG(1), 0), (LI(0), LI(1), 0), (SG(1), SG(2), 0), (CR(1), CR(2), 0)]
    for r in range(4):
        y0, y1 = 26 + r * 6, 31 + r * 6
        for c in range(4):
            x0 = 5 + c * 6 - (c == 3)
            x1 = min(x0 + 5, 26)
            dark, mid, mark = patch[(r * 5 + c * 3) % 7]
            R(a, x0, y0, x1, min(y1, 48), mid)
            a[y0:min(y1, 48) + 1, x0] = a[y0, x0:x1 + 1] = dark
            if mark == 1:
                a[y0 + 2:y0 + 4, x0 + 2:x0 + 4] = CR(3)
            elif mark == 2:
                a[y0 + 2:y0 + 4, x0 + 2:x0 + 4] = GD(2)
    a[26:49, 25:27] = np.vectorize(hb.hs.hseed.step_down if hasattr(hb.hs, "hseed") else lambda v: v)(a[26:49, 25:27])
    # the foot board
    rows(a, 47, [(3, 28), (1, 30)] + [(0, 31)] * 6 + [(0, 31)], lambda s: I("post", s), 2)
    a[48, 3:28] = CR(2)
    a[51, 2:30] = I("post", 1)
    for x in (0, 27):
        a[47:56, x:x + 5] = np.where(a[47:56, x:x + 5] == 0, O, a[47:56, x:x + 5])
    return a


def night_table():
    """A round topped table by the wall: a candle, a sprig of rosemary in a cup, tea, a book face down."""
    a = new(32, 32)
    for x in (4, 24):
        box(a, x, 20, x + 3, 31, wood, 1)
    R(a, 7, 26, 24, 27, I("post", 1))
    a[25, 7:25], a[28, 7:25] = O, O
    rows(a, 10, [(4, 27), (2, 29), (1, 30), (0, 31), (0, 31), (0, 31), (0, 31), (1, 30), (2, 29), (3, 28), (3, 28), (5, 26)],
         wood, 3)
    a[18, 3:29], a[19, 4:28] = CR(2), I("post", 1)
    a[13, 4:12], a[16, 17:26] = I("post", 2), I("post", 2)
    candle(a, 4, 2, 6)
    jar(a, 12, 7, 6, 7, SG, SG)
    leaves(a, ((13, 7, -1), (14, 5, 1), (16, 7, 1), (15, 4, -1), (16, 5, 1)), ND(1), ND(3), ND(5))
    draw(a, 20, 9, ["..OOOOO.", ".ONNNNMO", "ONNNNMMO", "OMMMMMOj", ".OOOOOO."])
    draw(a, 12, 14, ["OOOO..", "OrqOO.", "OjiO.O", "OihOO.", ".OO..."])
    return a


def book_pile():
    a = new(16, 24)
    for x, y, w, c in ((1, 20, 14, AZ), (2, 16, 12, FR), (1, 12, 13, SG), (3, 8, 10, AM)):
        lying(a, x, y, w, c)
    candle(a, 7, 0, 3)
    return a


PIECES = {
    "window": window, "window-night": lambda: window(True), "herb-string": herb_string, "herb-string-b": herb_string_b,
    "jar-shelf": jar_shelf, "tall-shelf": tall_shelf, "hermit-counter": hermit_counter, "bird-perch": bird_perch,
    "toadstool-log": toadstool_log, "rug-braided": rug_braided, "planter-long": planter_long, "stone-basin": stone_basin,
    "stand-wizard": stand_wizard, "rug-roll": rug_roll, "star-cushion": star_cushion, "potting-corner": potting_corner, "book-shelf-low": book_shelf_low,
    "scroll-shelf": scroll_shelf, "book-table": book_table, "cauldron": cauldron, "hermit-stove": hermit_stove,
    "loose-pages": loose_pages, "bed-hermit": bed_hermit, "keepsake-shelf": keepsake_shelf, "night-table": night_table,
    "book-pile": book_pile,
}

# wizard core set pieces (`art-source/furniture/wizard/`) the plan places, packed with the set by `export.py wizard`
CORE = ["wizard-wall-lamp-0", "wizard-wall-lamp-0-lit", "glass-orb-lamp-0", "glass-orb-lamp-0-lit"]

if __name__ == "__main__":
    for name in sys.argv[1:] or PIECES:
        px.write_indexed(PIECES[name](), os.path.join(HERE, name + ".png"))
    print("wrote", ", ".join(sys.argv[1:] or PIECES))

"""N3g (note 142): Maren's room behind the mine hall, her own things, drawn from hand coordinates.

    python3 art-source/interiors/dwarf/hand_maren.py [NAME ...]

Drawn as `hand_mine.py`: boxes, row lists and small sprite maps with their places written down (no scatter, no
random numbers), light from the upper left. The shell is the forge's rock and worn floor; the stove and the larder
are the dwarf set's `kstove` and `klarder`.

    on the wall   chalk-tally 32x32, crag-lantern 16x32 (on an iron arm, lit by day too)
    standing      bed-maren 32x40, chest-maren 16x32, sword-rack 48x40, water-butt 16x32, table-maren 32x40,
                  practice-post 16x32, lifting-stones 16x32
    flat          rug-maren 48x32, mat-woven 64x32
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("hmine_n3g", os.path.join(HERE, "hand_mine.py"))
hm = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hm)
hf, px, I, O, R, OB, new, egg, rows = hm.hf, hm.px, hm.I, hm.O, hm.R, hm.OB, hm.new, hm.egg, hm.rows
K, SI, AM, GD, SD, CL, CR, WO, LW, SG = (hm.K, hm.SI, hm.AM, hm.GD, hm.SD, hm.CL, hm.CR, hm.WO, hm.LW, hf.SG)
timber, put, DARK = hm.timber, hm.put, hm.DARK


def disc(a, cx, cy, rx, ry, c):
    """A flat round of one colour, no outline, inside a drawn form."""
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                a[y, x] = c


def lump(a, x, y, spans, ramp, t):
    """A round thing from its own rows (left and right end of each): an outline without corners or stray points, lit from
    the upper left, its lower right in shade."""
    n = len(spans)
    for j, (l, r) in enumerate(spans):
        a[y + j, x + l:x + r + 1] = O
    for j, (l, r) in enumerate(spans[1:-1], 1):
        lo, hi = max(l + 1, spans[j - 1][0], spans[j + 1][0]), min(r - 1, spans[j - 1][1], spans[j + 1][1])
        for q in range(lo, hi + 1):
            u, v = (q - l) / max(1, r - l), j / (n - 1)
            c = t + 1 if u + v * 1.1 < .62 else t - 1 if u + v * 1.2 > 1.5 else t
            a[y + j, x + q] = ramp(c)


# ---------------------------------------------------------------- sword-rack 48x40
def waster(n):
    """A wooden practice sword, hilt up: a wrapped grip, a short guard, `n` rows of blade."""
    return [".OOOO.", ".O65O.", ".OLKO.", ".OKJO.", ".OLKO.", "OOOOOO", "O7765O", "OOOOOO", *[".O76O."] * n, ".O66O.",
            "..OO.."]


def sword_rack():
    """Five wooden swords standing in a timber rack, cut down through the years, one slot empty: hers. A small
    round shield leans at the right, a candle stub burns on the left post."""
    a = new(48, 40)
    R(a, 4, 13, 43, 34, O)  # the dark behind the swords
    R(a, 5, 14, 42, 33, SD(1))
    for x, y, n in ((6, 4, 20), (13, 6, 18), (20, 3, 21), (31, 5, 19), (37, 7, 17)):
        put(a, x - 1, y, waster(n))
    timber(a, 0, 8, 4, 39, 3, True, ((2, 16, 5), (3, 27, 4)))
    timber(a, 43, 8, 47, 39, 3, True, ((45, 20, 6), (45, 32, 3)))
    timber(a, 2, 17, 45, 21, 4, False, ((9, 19, 5), (27, 19, 4)))
    timber(a, 1, 32, 46, 38, 4, False, ((7, 35, 6), (22, 36, 5), (38, 35, 4)))
    # the shield: boards, a rim of hide, an iron boss, two dents
    lump(a, 26, 21, [(5, 11), (3, 13), (2, 14), (1, 15), (1, 15), (0, 16), (0, 16), (0, 16), (0, 16), (0, 16), (0, 16), (1, 15),
                     (1, 15), (2, 14), (3, 13), (5, 11)], SD, 3)
    disc(a, 34, 29, 5.6, 5.6, SD(5))
    a[25:34, 31] = a[25:34, 37] = SD(4)
    disc(a, 34, 29, 3, 3, O)
    disc(a, 34, 29, 2.3, 2.3, SI(3))
    a[27, 33:35] = a[28, 32:34] = SI(5)
    a[30, 35] = a[31, 34] = SI(2)
    # a stub of candle in its own wax on the left post, to count by after dark
    put(a, 0, 0, ["..O..", ".OZO.", ".OZO.", "..O..", ".OqO.", ".OqpO", "OqqpO", "OqppO", "OOOOO"])
    return a


# ---------------------------------------------------------------- bed-maren 32x40
def bed_maren():
    """A plain oak cot made up tight as a drill bed: one pillow, a sage blanket with two cream stripes, a towel over
    the foot."""
    a = new(32, 40)
    timber(a, 2, 1, 29, 9, 4, False, ((7, 4, 6), (18, 6, 7)))
    for x in (0, 28):
        timber(a, x, 0, x + 3, 39, 3)
    R(a, 3, 8, 28, 33, O)
    R(a, 4, 9, 27, 17, CR(3))  # the sheet
    a[9, 4:28] = CR(1)
    rows(a, 9, [(7, 24), (6, 25), (6, 25), (6, 25), (6, 25), (7, 24)], CR, 3)  # the pillow
    a[10, 8:22] = a[11, 7:12] = CR(4)
    a[13, 9:24] = CR(2)
    # the blanket, its turned down edge, straight to the corners
    R(a, 4, 17, 27, 32, SG(2))
    R(a, 4, 16, 27, 18, SG(3))
    a[16, 4:27] = SG(4)
    a[19, 4:28] = SG(1)
    a[20:33, 4:6] = SG(3)
    a[20:33, 26:28] = SG(1)
    for y in (25, 29):
        R(a, 4, y, 27, y + 1, CR(3))
        a[y + 1, 4:28] = CR(2)
        a[y:y + 2, 26:28] = CR(1)
    a[20:24, 12] = SG(1)  # two pulled folds
    a[20:23, 19] = SG(1)
    timber(a, 2, 31, 29, 37, 4, False, ((6, 34, 5), (24, 35, 3)))
    # the towel
    R(a, 13, 30, 22, 38, O)
    R(a, 14, 31, 21, 37, CR(3))
    a[31, 14:21] = CR(4)
    a[31:38, 21] = CR(2)
    a[35, 14:22] = CL(3)
    return a


# ---------------------------------------------------------------- chest-maren 16x32
def chest_maren():
    """A strapped travelling chest, and on it the rolled wraps she winds round her hands."""
    a = new(16, 32)
    OB(a, 0, 19, 15, 30, SD, 3)
    rows(a, 13, [(2, 13), (1, 14), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15)], SD, 4)
    a[14, 3:12] = SD(6)
    a[24, 1:15] = SD(2)
    a[19, 1:15] = O
    for x in (2, 12):
        a[14:30, x] = SI(3)
        a[14:30, x + 1] = SI(2)
        a[15, x] = SI(5)
        a[19, x:x + 2] = O
    OB(a, 6, 18, 9, 22, GD, 2)
    a[21, 7:9] = O
    R(a, 1, 31, 14, 31, O)
    # two rolls of linen, end on, with a red thread
    hf.draw(a, 2, 8, [".OOOOOOOOO..", "OqqqqKqqppO.", "OqpppKppppO.", "OpppoKoooOO.", ".OOOOOOOOO.."])
    return a


# ---------------------------------------------------------------- water-butt 16x32
def water_butt():
    """An oak keg on a stone foot with a brass tap, a cup on its lid."""
    a = new(16, 32)
    rows(a, 9, [(2, 13), (1, 14), (1, 14), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15),
                (0, 15), (0, 15), (1, 14), (1, 14), (2, 13)], SD, 4)
    R(a, 3, 10, 12, 11, SD(6))
    for x in (5, 10):
        a[13:24, x] = SD(2)
    for y in (12, 21):
        R(a, 1, y, 14, y + 1, SI(3))
        a[y, 2:7] = SI(5)
        a[y + 1, 1:15] = SI(1)
    OB(a, 6, 16, 9, 19, GD, 3)
    a[20, 7:9] = GD(1)
    OB(a, 1, 25, 14, 31, K, 3)
    a[29, 2:14] = K(1)
    hf.draw(a, 3, 4, [".OOOO.", "OfeedO", "OeddcO", "OeddcO", "OeddcO", ".OOOO."])  # the cup
    return a


# ---------------------------------------------------------------- table-maren 32x40
def table_maren():
    """Laid for one: a wooden plate with bread and cheese, a mug, the open book she counts in; one stool pushed in."""
    a = new(32, 40)
    for x in (1, 26):
        timber(a, x, 28, x + 4, 39, 3)
    R(a, 6, 31, 25, 34, SD(0))
    OB(a, 0, 10, 31, 31, SD, 5)
    a[11, 1:31] = SD(6)
    for y in (16, 22):
        a[y, 1:31] = SD(4)
    a[13, 20:27] = a[19, 3:8] = a[25, 12:18] = SD(4)
    R(a, 1, 28, 30, 30, SD(3))
    a[27, 1:31] = SD(6)
    a[28, 1:31] = O
    # the plate
    lump(a, 2, 14, [(4, 10), (2, 12), (1, 13), (0, 14), (0, 14), (0, 14), (0, 14), (1, 13), (2, 12), (4, 10)], SD, 5)
    disc(a, 9, 19, 5, 2.4, SD(4))
    hf.draw(a, 4, 14, [".OOOO....", "ODCCBO...", "OCCCBOOO.", "OCBBAOZYO", ".OOOOOOO."])
    # the mug
    hf.draw(a, 23, 9, [".OOOO..", "OfeedOO", "OeddcOdO", "OeddcOdO", "OeddcOO", ".OOOO.."])
    # the book, a column of strokes on each page
    R(a, 17, 17, 29, 26, O)
    R(a, 18, 18, 28, 25, CR(4))
    a[25, 18:29] = CR(2)
    a[18:26, 23] = CR(1)
    for y, n, m in ((19, 4, 4), (21, 4, 3), (23, 3, 0)):
        a[y, 18:18 + n] = SD(2)
        a[y, 25:25 + m] = SD(2)
    # the stool
    for x in (10, 19):
        timber(a, x, 34, x + 3, 39, 3)
    rows(a, 30, [(10, 21), (8, 23), (8, 23), (8, 23), (9, 22), (10, 21)], SD, 5)
    a[31, 11:20] = SD(6)
    a[34, 10:22] = SD(3)
    return a


# ---------------------------------------------------------------- practice-post 16x32
def practice_post():
    """A striking post, her own height: a notched trunk with a round cut top, a rope pad where the blows land, two peg arms
    that stand clear of it, and four splayed feet."""
    a = new(16, 32)
    timber(a, 4, 2, 11, 30, 4, True, ((9, 24, 3),))
    rows(a, 0, [(5, 10), (4, 11), (4, 11), (4, 11), (5, 10)], SD, 5)  # the cut end of the trunk
    a[2, 6:10] = SD(4)
    # the arms: one high on the right, one low on the left, each a peg with a lit upper side
    for x, y, x1 in ((10, 7, 15), (0, 21, 5)):
        R(a, x, y, x1, y + 3, O)
        R(a, x + 1, y + 1, x1 - 1, y + 1, SD(6))
        R(a, x + 1, y + 2, x1 - 1, y + 2, SD(4))
    a[8:10, 10] = SD(3)
    a[22:24, 5] = SD(5)
    # the pad: one pale mass, wider than the trunk, three coils pressed into it, flattened in the middle
    rows(a, 11, [(3, 12), (2, 13), (2, 13), (2, 13), (2, 13), (2, 13), (2, 13), (2, 13), (3, 12)], CR, 3)
    a[14, 3:12] = a[17, 4:13] = CR(1)
    a[13, 5:9] = a[15, 4:8] = CR(4)
    a[16, 6:11] = CR(2)
    R(a, 9, 19, 10, 22, CR(2))  # the end of the rope hangs
    a[23, 9:11] = CR(1)
    for y, x, n in ((5, 6, 2), (26, 7, 3)):  # missed blows
        a[y, x:x + n] = SD(2)
    # the feet, spread wide on the floor
    put(a, 0, 26, ["...O........O...", "..O6O......O5O..", ".O65OO....OO54O.", "O65OO......OO54O", "O5OO........OO4O",
                   "OOO..........OOO"])
    return a


# ---------------------------------------------------------------- lifting-stones 16x32
def ring(a, x, y, w):
    """An iron ring standing up from a stone, `w` px wide."""
    m = w - 4
    hf.draw(a, x, y, [".O" + "O" * m + "O.", "Oe" + "e" * m + "cO", "Od" + "O" * m + "cO", "OdO" + "." * (m - 2) + "OcO"])


def lifting_stones():
    """Three river stones in a row going back, light to heavy, each with an iron ring to lift by and her chalk strokes: one,
    two, three. Each stands clear of the next."""
    a = new(16, 32)
    ring(a, 8, 0, 6)
    lump(a, 6, 3, [(2, 7), (1, 8), (0, 9), (0, 9), (0, 9), (1, 8), (2, 7)], K, 3)
    ring(a, 2, 8, 6)
    lump(a, 0, 11, [(2, 7), (1, 9), (0, 10), (0, 11), (0, 11), (0, 11), (1, 10), (2, 9)], WO, 3)
    ring(a, 5, 16, 7)
    lump(a, 0, 19, [(4, 11), (2, 13), (1, 14), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (1, 14), (1, 14), (2, 13),
                    (4, 11)], K, 3)
    a[5:8, 11] = LW(6)
    for x in (4, 7):
        a[13:17, x] = LW(6)
    for x in (4, 7, 10):
        a[22:28, x] = LW(6)
    return a


# ---------------------------------------------------------------- chalk-tally 32x32
def chalk_tally():
    """A flat face she has rubbed smooth in the rock and counts on: fives struck through, week over week, the last
    one not full yet."""
    a = new(32, 32)
    spans = [(6, 23), (3, 27), (2, 29), (1, 30), (1, 30), (1, 29), (2, 30), (1, 30), (1, 30), (1, 30), (2, 30), (2, 29),
             (1, 30), (1, 30), (1, 30), (2, 30), (2, 29), (4, 28), (7, 21)]
    for j, (x0, x1) in enumerate(spans):
        y = 6 + j
        a[y, x0:x1 + 1] = K(1)
        a[y, x0] = O
        a[y, x1] = K(3)
    a[6, 6:24] = O
    a[7, 3:7] = a[7, 23:28] = O
    a[24, 7:22] = a[23, 4:8] = a[23, 21:29] = K(3)
    # soft chalk: the older week half rubbed out, the newest clearer; no two strokes start on the same row
    for y, fives, c in ((9, (4, 13, 22), K(3)), (17, (4, 13), LW(4))):
        for i, x in enumerate(fives):
            for k in range(4):
                up = ((0, 1, 0, 0), (1, 0, 0, 1), (0, 0, 1, 0))[i][k]
                a[y + up:y + 5, x + 2 * k] = c
            for k in range(8):  # the fifth stroke, across
                a[y + 4 - (k + 1) // 2, x - 1 + k] = LW(3) if y == 9 else LW(5)
    a[17:22, 22] = LW(4)
    a[18:22, 24] = LW(5)  # today's
    return a


# ---------------------------------------------------------------- crag-lantern 16x32
def crag_lantern():
    """The hall's miner's lantern on a short iron arm spiked into the rock. It keeps to the lower tile, as the
    chest and the table stand right above the two rock steps it hangs on."""
    a = new(16, 32)
    R(a, 0, 16, 11, 18, O)
    a[17, 1:11] = SI(3)
    a[17, 1:5] = SI(5)
    R(a, 0, 15, 2, 21, O)
    a[16:21, 1] = SI(4)
    a[18:20, 8] = SI(4)
    a[18, 7] = a[18, 9] = O
    lamp = hm.beam_lantern()[6:17]
    for y, x in zip(*lamp.nonzero()):
        a[19 + y, x] = lamp[y, x]
    return a


# ---------------------------------------------------------------- rug-maren 48x32 (flat)
def rug_maren():
    """Her rug: thick wool in sage and cream, broad points running left to right, a red thread along both hems."""
    a = new(48, 32)
    for y in range(2, 30, 3):  # the fringe, short tufts
        a[y:y + 2, 0] = a[y:y + 2, 47] = CR(2)
    R(a, 1, 1, 46, 30, SG(0))
    R(a, 2, 2, 45, 29, SG(1))
    a[4, 3:45] = a[27, 3:45] = CL(3)
    for y in range(6, 26):
        t = abs(y - 15.5) - .5  # 0 on the middle line
        for x in range(4, 44):
            b = int(x + t) % 13
            c = SG(2) if b < 6 else CR(3) if b < 9 else SG(3) if b < 10 else SG(1)
            if y % 2 and b == 8:
                c = CR(2)
            a[y, x] = c
    return a


# ---------------------------------------------------------------- mat-woven 64x32 (flat)
def mat_woven():
    """The training mat: plaited rush bound in dark cloth, a red ring to stand in, trodden flat where her feet go."""
    a = new(64, 32)
    R(a, 0, 0, 63, 31, SG(0))
    R(a, 1, 1, 62, 30, SG(1))
    a[1, 1:62] = SG(2)
    for y in range(3, 29):
        for x in range(3, 61):
            u, v = (x - 3) % 4, (y - 3) % 4
            over = ((x - 3) // 4 + (y - 3) // 4) % 2  # a strand across, then a strand down
            a[y, x] = SD(4) if (v == 3 if over else u == 3) else SD(6) if (v == 0 if over else u == 0) else SD(5)
    # two footprints, the left behind and the right before: heel, waist and ball, rubbed pale, the weave gone from them
    left = ["..aaa....", ".aaaaa...", "aaaaaab..", "aaaaabb..", ".aaaab...", "..aab....", "..aab....", ".aaab....", ".aabb....", "..bb....."]
    for x0, y0, flip in ((22, 10, 0), (34, 13, 1)):
        for j, r in enumerate(left):
            for i, ch in enumerate(r[::-1] if flip else r):
                if ch != ".":
                    a[y0 + j, x0 + i] = SD(6) if ch == "a" else SD(4)
    for y in range(4, 28):  # the ring
        for x in range(17, 49):
            d = ((x - 32) / 13.4) ** 2 + ((y - 15.5) / 10.8) ** 2
            if .80 < d <= 1.0:
                a[y, x] = CL(2)
    for x in (4, 58):  # the stitched corners
        for y in (4, 26):
            R(a, x, y, x + 1, y + 1, SG(1))
    return a


PIECES = {"sword-rack": sword_rack, "bed-maren": bed_maren, "chest-maren": chest_maren, "water-butt": water_butt,
          "table-maren": table_maren, "practice-post": practice_post, "lifting-stones": lifting_stones,
          "chalk-tally": chalk_tally, "crag-lantern": crag_lantern, "rug-maren": rug_maren, "mat-woven": mat_woven}
NAMES = list(PIECES)


def main():
    for n in sys.argv[1:] or NAMES:
        px.write_indexed(PIECES[n](), os.path.join(HERE, n + ".png"))
        print("wrote", n + ".png")


if __name__ == "__main__":
    main()

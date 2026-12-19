#!/usr/bin/env python3
"""farmstead-hand: the hand pass on the forest farmstead (note 138, "Hand pass", 2026-12-19).

Takes the hill script's composition (outline, window, chimney, bay and gable places) and replaces
its generated texture with marks placed by hand from the lists and character grids below. The parts
are swapped into farmstead-hill.py's build(), so the joins, the dark outline and the byre's shade on
the turf are made the same way; a rerun from that script gives the same bytes. No noise and no random
numbers in any part here: fills are flat zones with edges broken per column by hand, as on the barn.

  turf     light, mid and dark zones (LIGHT, DARK), interlocking clumps each drawn once (PATCHWORK), odd
           blades (NIBS), tufts on the outline (TUFTS, TUFTS_L, TUFTS_R), the fringe over the earth, grass
           biting into its sides and the bank at its foot (FRINGE, BITES, FOOTING, SHADE)
  earth    three tones (STEPS), slabs (SLABS), layer lines (LAYERS), crumbs (CRUMBS), stones (STONES), roots (ROOTS)
  thatch   even hips (RIM), the barn's three zones (FALL_A, FALL_B), straw one by one (STRAW)
  byre     eave shade, limewash patches and a brace, stone trough, bales and loose hay (grids); the left
           bay is an empty stall: planked back wall (back_wall), hay rack (RACK), straw floor (STRAW, STALKS)
  winter   the hill's cap (CAP, FLANK, DRIFTS), the roof's blanket (ROOF_EDGE) with soft shading,
           a drift at the chimney's foot, a dip behind the ridge (DIP); smoke in puffs (PUFFS)
  overlays the red door one step brighter (both states, geometry unchanged), the bale, churn and sign props

Run from anywhere:  python3 art-source/objects/farmstead-hand.py --force
The PNGs are the source now; this overwrites them.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = True

_spec = importlib.util.spec_from_file_location("farmstead_hill", os.path.join(HERE, "farmstead-hill.py"))
h = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(h)

I = px.INDEX_OF
W, H = h.W, h.H
OLD_GABLE = h.gable


def along(pts, x):
    xs, ys = zip(*pts)
    return float(np.interp(x, xs, ys))


def rounded(pts, x):
    """The same with round tops and hollows: flat at every point."""
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if xa <= x <= xb:
            t = (x - xa) / (xb - xa)
            return ya + (yb - ya) * t * t * (3 - 2 * t)
    return float(pts[-1][1])


def stamp(c, x0, y0, rows, key, ok=None):
    """A character grid; '.' is left alone."""
    for dy, row in enumerate(rows):
        assert len(row) == len(rows[0]), (row, len(row), len(rows[0]))
        for dx, ch in enumerate(row):
            if ch != "." and (ok is None or ok(x0 + dx, y0 + dy)):
                c.put(x0 + dx, y0 + dy, *key[ch])


def ramp(name, digits="01234567"):
    return {d: (name, int(d)) for d in digits}


# ---- turf --------------------------------------------------------------------------------------

# the lit turf ends here, x then row: arms of light run down into the mid green and back
LIGHT = ((8, 158), (14, 146), (22, 132), (25, 122), (30, 112), (32, 100), (38, 98), (42, 88), (49, 91), (54, 80), (60, 78),
         (65, 85), (71, 84), (75, 74), (82, 73), (87, 77), (93, 70), (98, 63), (110, 62), (116, 69), (122, 66), (130, 70),
         (138, 64), (150, 67), (162, 65), (172, 69), (184, 66), (198, 69), (212, 66), (222, 70), (230, 60))
# deep green pockets as polygons: the far flank, the bank beside the byre
DARK = (((226, 64), (236, 74), (246, 94), (251, 118), (256, 158), (238, 158), (238, 100), (230, 80)),
        ((137, 75), (141, 72), (141, 92), (133, 106), (133, 158), (119, 158), (121, 150), (119, 143), (122, 136), (120, 128), (124, 119), (121, 110), (125, 104), (122, 96), (126, 90), (124, 85), (130, 84), (132, 79)))
# interlocking clumps, every one drawn on its own: "x y step", then its rows. 5 bright, 4 light, 3 mid, 2 deep
PATCHWORK = """
47 57 3
....##...
.######..
####.###.
..#######
...##..#.
63 54 3
..####....
#######.#.
.####..###
...#......
79 58 3
.###.....##.
#####.#####.
..#########.
...####.###.
.....##.....
60 63 3
...####..
.#######.
####.####
.###..##.
..#......
44 71 3
..##.....
.#####.#.
#########
.##.####.
.....###.
......#..
36 80 3
...##.
.####.
######
##.###
#...#.
90 53 3
..#####..#
.#########
###..###..
.#....#...
113 59 3
.###....#..
######.####
..########.
....##.##..
131 61 3
..##...##...
.##########.
####.######.
...#...##...
149 62 3
...###.....
.#######.#.
#####.####.
..#.....##.
171 63 3
.##..###..
#########.
..####.###
....#.....
191 64 3
..####...#.
.#########.
###..####..
209 65 3
.###..##..
##########
..###.####
53 84 4
..###....
.######..
####.###.
.######..
...###...
....#....
66 90 4
....##.....
.#######...
###########
..####.####
....#...##.
82 80 4
.##....
#####..
.######
.###.##
..##...
88 87 4
...###..
.#####..
####.###
..######
...##.#.
44 94 4
.###.##..
########.
.########
...###...
101 88 4
..##...
.####.#
#######
.###...
111 74 4
.###..
####.#
.#####
..###.
...#..
119 72 4
...##.
.####.
###...
.#....
76 95 4
..##..##.
.########
###.###..
.#...#...
56 72 3
.##.......
####.###..
.#########
...#####..
....##....
40 84 2
....#..
..####.
.###.##
###....
.#.....
59 92 2
.##....
####.#.
.######
...##..
72 80 2
..###.....
.######.#.
###..####.
.##....##.
...#......
85 92 2
...##..
.#####.
###.##.
.##....
94 77 2
.##..
####.
.####
..###
.###.
..#..
95 95 2
..###....
#######..
.####.###
...##..#.
42 99 2
.###...##..
###########
..###.####.
68 97 2
..##....
######..
.#######
...###..
110 83 2
...###....
.#######..
####.#####
..########
....####..
.....##...
114 93 2
..###..
.######
####.##
.#####.
...##..
106 98 2
.##...#.
########
..#####.
118 79 2
...##..
..#####
.######
####.##
.##....
105 103 3
..###..
#####..
.######
119 86 3
..##..
.####.
####..
.##...
..#...
52 98 3
.##..###.
#########
..####...
8 144 3
...##.
.####.
#####.
.###..
.#....
17 133 3
..##..
.####.
######
.####.
..#...
13 121 3
...#.
.###.
####.
.##..
.#...
22 115 3
...##.
..####
.#####
####..
.##...
20 102 3
..##..
.####.
#####.
.##...
28 92 3
...##.
.#####
#####.
.###..
..#...
31 73 3
..##.
.###.
####.
.#...
10 135 3
.##.
###.
.###
..#.
21 145 4
..##..
.#####
####..
.##...
24 138 4
.##.
####
.##.
#...
29 118 4
.#..
####
.##.
..#.
20 149 2
.##..
####.
.####
..#..
25 126 2
..#.
.###
###.
.#..
114 117 4
.##.
####
.##.
115 106 4
..##.
.####
###..
.#...
122 112 3
.##.
####
.###
..#.
123 128 3
..##
.###
###.
.#..
121 143 3
..##.
.####
####.
.##..
126 136 3
.##
###
##.
126 99 3
.##
###
.##
.#.
115 146 2
.##.
####
..##
117 125 2
..#
.##
###
.##
.#.
234 80 3
##...
####.
.####
..##.
...#.
240 90 3
.##..
####.
.####
..##.
238 101 3
##.
###
.##
..#
244 108 3
..##.
.####
####.
.###.
..##.
246 124 3
..##.
#####
.####
..##.
243 133 3
##..
###.
.###
..#.
248 141 3
.##.
####
.##.
244 148 3
..##.
.####
###..
.#...
238 92 4
##
.#
247 115 4
.#.
##.
.##
243 142 4
.#
##
#.
88 61 3
..##....
.####.#.
..######
.####.##
#######.
..#####.
...##...
66 66 3
##.......
.####....
####.##..
..######.
.####.###
...#####.
..##.###.
....##...
54 67 3
..#...
###.#.
.####.
..###.
.##...
49 78 4
..##.
.###.
####.
.####
..###
.##..
94 85 4
.#...
###..
.###.
..###
.##..
102 88 2
...##.
.####.
##.###
.###..
###...
.#....
101 93 2
.##..
###.#
.###.
..##.
63 84 2
.#...
###..
.####
..##.
78 85 2
..#..
.###.
##.##
.##..
117 63 3
.##..
####.
.####
###..
.####
..##.
137 63 3
.##....
####.#.
.#####.
..####.
155 65 3
..##.
.####
###..
.###.
178 65 3
###...
.####.
..###.
200 66 3
.##.#.
#####.
.####.
76 68 4
.#..
##.#
.###
.##.
#...
104 70 4
..##.
.###.
##.#.
.#...
38 86 3
.##..
###.#
.####
..##.
.##..
43 88 3
..#..
.###.
###..
.#...
33 100 3
.##..
####.
.##.#
..##.
27 108 3
..##
.###
##.#
.##.
12 113 3
.#.
###
.##
15 127 3
..#.
.##.
##..
.#..
65 76 3
..#.
.###
##..
.#..
48 63 3
.##..
####.
..##.
.#...
108 55 3
.##..
#####
..##.
"""
# odd blades and nibs, one or two pixels each: step, then x,y pairs; "x,y-" is two wide
NIBS = {
    5: "47,68 49,66- 55,63 61,57 65,61- 74,61 78,65- 82,66 68,79 55,77 40,82 36,86- 43,84 100,67 108,62- 115,64 22,108 19,122  56,58- 46,64- 41,70 38,76- 34,82 58,66- 70,60- 75,57 88,56 68,70- 63,75 53,77- 48,80 33,90- 27,96 25,104- 18,113 "
       "14,120- 11,132 16,128- 24,110 9,139- 13,148 84,64- 97,57- 104,59 125,62- 142,65 157,63- 182,64- 203,66 30,86 80,69",
    4: "56,90 60,86- 62,85 59,88 51,93 65,88- 73,92 78,94- 82,97 81,91 87,90 89,92- 95,89 97,92- 100,87 104,92 86,80 88,84- 72,87 70,86 "
       "113,72 115,79- 119,71 110,79 108,76- 121,77 125,71- 128,76 118,88 111,95- 114,104 121,96 45,98 48,100- 40,102 53,102 66,96- 72,99 58,64 "
       "69,70 71,68- 60,74- 63,73 48,73 81,60- 92,64- 94,59 137,66 152,65- 175,65 195,66- 213,67 58,87 74,88- 79,91 61,98- 91,96 99,84- 93,83 106,94- 109,90 98,79 117,82- 122,91 112,100 71,76- 78,86 49,97- 36,104- "
       "86,99- 103,100 124,83- 116,112- 118,133 116,139- 120,121 237,84 242,96- 241,104 249,119 245,129- 250,137 247,152- 63,88 90,74",
    3: "49,59- 55,59 60,56 69,58- 74,55 77,60 71,64 58,70- 66,73 62,77- 69,76 71,79- 46,77 52,80- 54,82 47,84- 50,86 43,93- 39,96 35,94 "
       "36,102 32,95- 29,98 26,106 21,110- 16,115 23,119 18,124- 20,128 11,130 10,142- 16,147 79,77- 81,79 84,71 88,73- 91,69 95,66- 104,61- 110,60 "
       "106,64 117,60 126,61- 141,64- 157,66 166,64 184,65- 205,67- 218,68 56,86 84,82 97,86 92,89- 70,93 46,96 112,85 108,90- 97,97 88,94 52,66- 57,62 72,64- 76,67 67,57 85,62- 92,60 100,61 41,76- 45,80 50,75 37,90 24,99- 30,106- 18,108- 22,124 15,117 12,127- "
       "19,141- 7,150- 14,152 26,132 28,100 120,62- 136,66- 145,62 160,66- 167,64 186,67- 112,88- 119,96 116,97 121,104- 127,107 "
       "124,121- 128,143 123,149- 126,124 239,87- 243,99 246,104- 242,113 240,121- 245,118 241,128 248,131- 242,138- 247,146 240,152- 251,150",
    2: "54,90- 56,93 61,91- 64,88 69,88- 71,90 76,84 79,82- 84,86 86,89- 90,90 95,82- 97,80 99,95 93,97- 103,86 107,87- 109,92 113,90- 118,84 "
       "121,82- 123,88 116,75 118,73- 124,76 126,78- 105,78 111,73- 98,100 90,99- 80,99 64,100- 50,97 45,102- 60,100 48,90 43,96 112,94 51,88 57,90- 65,95- 81,85 78,83- 92,91- 100,92 98,88 83,90 74,94- 55,96 47,93 39,95- 62,86 70,88 104,82 108,79- 113,71 "
       "89,82- 101,97 27,112 19,130 23,121- 16,138- 29,124 117,103 113,110- 120,117",
}
TUFTS = ((37, 1), (44, 1), (45, 2), (52, 1), (58, 1), (59, 2), (61, 1), (68, 1), (77, 2), (78, 1), (86, 1), (91, 1), (92, 2),
         (94, 1), (103, 1), (112, 1), (113, 2), (121, 1), (128, 2), (129, 1), (137, 1), (146, 1), (147, 2), (149, 1), (158, 1),
         (167, 2), (168, 1), (178, 1), (186, 1), (187, 2), (197, 1), (205, 1), (206, 1), (215, 1), (221, 2))
# the same tufts down both flanks: row, then shape (1 a nib, 2 a blade leaning up, 3 a pair)
TUFTS_L = ((63, 2), (69, 1), (73, 3), (81, 2), (86, 1), (90, 3), (97, 1), (101, 2), (106, 3), (114, 1), (118, 2), (123, 1), (127, 3),
           (136, 2), (140, 1), (144, 3), (152, 1))
TUFTS_R = ((72, 1), (76, 2), (83, 3), (88, 1), (92, 2), (101, 1), (105, 3), (111, 2), (115, 1), (122, 3), (129, 1), (133, 2), (141, 1),
           (146, 1), (153, 1))
TUFT = {1: ((1, 0),), 2: ((1, 0), (1, -1)), 3: ((1, 0), (1, 1), (1, -1), (2, -1))}
# blades hanging over the earth, how far past the lip, one digit a column from x 30
FRINGE = "112334263252110221432611213254465473132110121735443216221101324327516445332161112213337544365322"
FRINGE_LIT = (35, 36, 38, 49, 50, 58, 59, 60, 64, 75, 76, 77, 83, 92, 96, 98, 99, 115)  # columns in the light
# grass biting into the earth's two sides; a lit, b mid, d deep
BITES = (
    (28, 113, ("aab..", "abbb.", "bb.db", ".bd..")), (26, 121, ("ab.", "bbb", "bd.")), (22, 134, ("aab.b", "abbb.", "bbd..", ".d...")),
    (20, 143, ("ab..", "abb.", "bbdb", "bd..")), (19, 149, ("a.b..", "abb.b", "bbbbd")),
    (113, 112, (".bb", "bbb", "d.b")), (114, 121, ("..bb", "b.bb", ".bbb", "dd.b")), (116, 132, (".bb", "bbb", ".db")),
    (115, 139, ("...bb", ".bbbb", "bb.bb", "d..db")), (117, 148, ("..bb", "bbbb", ".dbb")),
)
# the bank's blades at the earth's foot, rows above BANK, one digit a column from x 3
FOOTING = "0120213201420314565345434232312102310121320121001210120132012100000000000000000000000001210132012101321012101320121342325434564565"
# how far the bank's own shade climbs between those blades, one digit a column from x 3
SHADE = "0102310012420013210014310120035210013201000241003120014200131002300000000000000000000000000132001421002310014200352100134201245320"
FLOWERS = ((34, 88, "yc"), (37, 91, "cy"), (61, 70, "cyc"), (90, 76, "yc"), (93, 79, "c"), (127, 84, "cy"), (16, 121, "yc"),
           (119, 113, "cy"), (14, 137, "c"))


def lip(x):
    """The turf's lip: the hill script's sag without its waves, so no earth climbs into the grass."""
    return LIP0 + int(round(min(12, 5 * (abs(x - h.CX) / 42) ** 2.4)))


LIP0 = h.LIP + 2
WIDEN = {y: n for y, n in zip(range(112, 141), (1, 2, 2, 3, 3, 4, 4, 5, 4, 4, 5, 5, 4, 4, 5, 4, 4, 4, 5, 4, 3, 4, 3, 3, 2, 2, 2, 1, 1))}
OLD_PATCH = h.patch_mask


def patch_mask(m, fn):
    e = OLD_PATCH(m, fn)
    for y, n in WIDEN.items():  # more earth beside the left window
        x = int(np.nonzero(e[y])[0][0])
        e[y, x - n : x] = True
    return e


def patchwork():
    block = None
    for line in PATCHWORK.strip().splitlines():
        if line[0] in "#.":
            block[3].append(line)
        else:
            if block:
                yield block
            block = [*map(int, line.split()), []]
    yield block


def turf(c, m, e, winter):
    from PIL import Image, ImageDraw

    z = np.full((H, W), 3)
    for x in range(W):
        z[: max(0, int(round(along(LIGHT, x)))), x] = 4
    for y in range(100, 158):  # down the flank the limit steps row by row
        xb = int(round(along(((100, 34), (108, 31), (126, 25), (144, 18), (158, 13)), y))) + STEPS[(y - 100) // 2] // 3
        z[y, :xb], z[y, xb:60] = 4, 3
    im = Image.new("1", (W, H))
    for poly in DARK:
        ImageDraw.Draw(im).polygon(poly, fill=1)
    z[np.array(im)] = 2
    for x0, y0, v, rows in patchwork():
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#" and x0 + dx < W:
                    z[y0 + dy, x0 + dx] = v
    for v, run in NIBS.items():
        for p in run.split():
            x, y = map(int, p.rstrip("-").split(","))
            z[y, x : x + 1 + p.endswith("-")] = v
    grass = m & ~e
    for y, x in zip(*np.nonzero(grass)):
        s = z[y, x]
        if y - h.TOPS[x] == 0 and x < 190:
            s = 5
        if y >= h.BANK + 2:
            s = 2
        c.put(x, y, "leaf", s)
    for x in range(26, 121):  # the lip, then single blades hanging from it with their shadow under them
        ch = int(FRINGE[x - 30]) if 30 <= x < 30 + len(FRINGE) else 1
        y1 = lip(x) + ch
        for y in range(h.LIP - 4, y1 + 1):
            if not e[y, x]:
                continue
            if y == y1:
                c.put(x, y, "soil", 1)
            else:
                k = y1 - 1 - y
                c.put(x, y, "leaf", 2 if (k == 0 and ch > 1) or (ch < 2 and k < 2) else 4 if x in FRINGE_LIT and 0 < k < 4 else 3)
    for x0, y0, rows in BITES:
        n = len(rows)
        for dx in range(len(rows[0])):  # a thin shadow under each
            for dy in range(n):
                if rows[dy][dx] != "." and e[min(H - 1, y0 + dy + 1), x0 + dx]:
                    c.put(x0 + dx, y0 + dy + 1, "soil", 1)
        stamp(c, x0, y0, rows, {"a": ("leaf", 4), "b": ("leaf", 3), "d": ("leaf", 2)})
    for k, ch in enumerate(FOOTING):
        x = 3 + k
        for y in range(h.BANK + 1 - int(ch), h.BANK + 2):
            if m[y, x] and x < 131:
                c.put(x, y, "leaf", 3 if y < h.BANK else 2)
        if x < 131:
            up = int(SHADE[k])
            for y in range(h.BANK - up, h.BANK + 2):
                if m[y, x] and (not e[y, x] or c.ramp_at(x, y) in ("leaf", "needle")):
                    c.put(x, y, "leaf", 2)
            if up == 0 and m[h.BANK + 2, x] and not e[h.BANK, x]:  # and where the lit grass comes down over it
                for y in range(h.BANK - 2, h.BANK + 2 + k % 2):
                    c.put(x, y, "leaf", 3)
    for tufts, side in ((TUFTS_L, -1), (TUFTS_R, 1)):
        for y, kind in tufts:
            if winter and y < 102:
                continue  # under the snow
            for n, (dx, dy) in enumerate(TUFT[kind]):
                xs = np.nonzero(m[y + min(0, dy) if dx == 1 else y])[0]
                x = (xs[0] if side < 0 else xs[-1]) + side * dx
                if 1 <= x <= 254:
                    c.put(x, y + dy, "leaf", (5 if n == 0 and kind > 1 else 4) if side < 0 else 3)
    if winter:
        return
    for x, n in TUFTS:
        for k in range(n):
            c.put(x, h.TOPS[x] - 1 - k, "leaf", 4 if x < 150 else 3)
    for x0, y0, run in FLOWERS:
        for k, ch in enumerate(run):
            x, y = x0 + 2 * k, y0 + (0, 1, -1)[k]
            c.put(x, y, *{"y": ("bloom", 2), "c": ("cream", 4)}[ch])
            c.put(x, y + 1, "leaf", 2)


# ---- earth -------------------------------------------------------------------------------------

# broken layer lines: row, first x, last x, soil step
LAYERS = (
    (108, 40, 52, 2), (109, 60, 66, 2), (109, 76, 88, 2), (110, 100, 110, 1), (111, 38, 45, 4), (112, 62, 74, 4), (112, 63, 70, 4),
    (113, 70, 84, 2), (114, 36, 42, 2), (114, 98, 108, 2), (115, 64, 69, 2), (116, 78, 87, 4), (117, 47, 60, 2), (117, 86, 97, 2),
    (118, 50, 58, 4), (119, 64, 76, 2), (120, 51, 57, 4), (120, 88, 94, 2), (121, 80, 91, 2), (122, 50, 62, 2), (123, 88, 95, 4),
    (125, 49, 55, 4), (126, 52, 60, 2), (126, 87, 94, 2), (129, 48, 56, 2), (130, 49, 53, 4), (131, 88, 95, 2), (133, 49, 57, 2),
    (135, 88, 93, 1), (137, 47, 56, 2), (138, 30, 42, 4), (139, 28, 46, 4), (139, 92, 108, 2), (140, 34, 49, 2), (141, 26, 31, 2),
    (142, 46, 55, 4), (142, 96, 103, 1), (143, 44, 52, 4), (143, 106, 116, 2), (145, 43, 54, 2), (145, 90, 100, 2), (147, 24, 27, 4),
    (148, 46, 52, 4), (149, 45, 55, 2), (149, 91, 97, 1), (151, 44, 50, 4), (151, 31, 35, 2), (152, 89, 99, 2), (152, 106, 113, 1),
)
STONE = {
    "big": (".4443..", "4443332", "4433322", ".332211", "..1111."),
    "mid": (".443.", "44332", "43321", ".211."),
    "low": (".4433.", "443322", ".22111"),
    "sm": ("443", "431", ".1."),
}
STONES = (("big", 50, 110), ("sm", 59, 113), ("sm", 46, 115),
          ("mid", 91, 111), ("sm", 97, 109),
          ("low", 31, 145), ("sm", 39, 147), ("sm", 26, 149),
          ("mid", 106, 145), ("low", 99, 149), ("sm", 113, 149))
ROOTS = (((69, 106), (69, 107), (69, 108), (69, 109), (70, 110), (70, 111), (70, 112), (70, 113)),
         ((86, 106), (86, 107), (86, 108), (86, 109), (86, 110)), ((104, 106), (104, 107), (103, 108), (103, 109), (103, 110)),
         ((44, 108), (44, 109), (44, 110), (45, 111)))
# thicker slabs under the layer lines: x, row, width, rows, step
SLABS = ((37, 111, 7, 2, 4), (62, 112, 11, 2, 4), (52, 122, 8, 3, 2), (77, 116, 12, 2, 4), (66, 118, 9, 2, 2), (48, 135, 8, 2, 4),
         (90, 124, 5, 2, 4), (92, 139, 9, 3, 2), (36, 141, 10, 2, 3), (25, 146, 5, 2, 3), (106, 150, 8, 2, 2), (44, 143, 10, 2, 4),
         (89, 130, 6, 2, 2), (78, 110, 8, 2, 2), (107, 143, 6, 2, 3), (91, 147, 7, 2, 3))
# how far each row's tone limit steps aside, from row 100
STEPS = (0, 0, 3, 4, 1, 1, 5, 5, 2, 0, 0, 4, 6, 3, 1, 1, 5, 2, 0, 3, 3, 6, 1, 0, 2, 5, 5, 2, 0, 1, 4, 4, 7, 3, 0, 0, 2, 6, 6, 3, 1, 1,
         4, 7, 4, 2, 0, 0, 5, 5, 3, 1, 4, 6, 2, 0, 0, 0, 0, 0)


UNDER = (4, 5, 5, 3, 2, 4, 6, 6, 5, 3, 3, 4, 2, 5, 7, 6, 4, 4, 3, 5, 6, 3, 2)  # the turf's shade, how deep
# crumbs and pebbles: x, row, then ramp letter and step (b bark, s soil, p stone)
CRUMBS = ((41, 116, "b3"), (48, 119, "b4"), (57, 114, "s1"), (64, 116, "b4"), (73, 112, "b3"), (81, 114, "b4"), (84, 119, "s1"),
          (88, 115, "p3"), (89, 115, "p1"), (95, 116, "b4"), (100, 113, "b3"), (108, 117, "b3"), (54, 127, "b4"), (51, 131, "p3"),
          (52, 131, "p2"), (52, 132, "s1"), (57, 139, "b3"), (89, 127, "b3"), (92, 133, "b4"), (91, 142, "p3"), (92, 142, "p1"),
          (94, 137, "s1"), (98, 141, "b4"), (104, 141, "b3"), (112, 138, "b3"), (37, 143, "b4"), (43, 150, "p3"), (44, 150, "p1"),
          (48, 140, "b4"), (50, 147, "s1"), (30, 140, "b4"), (27, 132, "b4"), (28, 125, "s2"), (55, 152, "b3"), (94, 151, "b3"),
          (103, 152, "b4"), (111, 141, "s1"), (27, 144, "s1"), (77, 115, "s1"), (68, 114, "b3"))


def earth(c, e, fn, winter):
    for y, x in zip(*np.nonzero(e)):
        k = y - lip(x)
        s = 3
        x -= STEPS[y - 100]
        if x > along(((104, 99), (124, 98), (156, 104)), y):
            s = 2  # the side away from the light
        if x < along(((104, 38), (120, 36), (138, 30), (156, 36)), y):
            s = 4
        x += STEPS[y - 100]
        if k < UNDER[x % 23]:
            s = 2 if k > 1 else 1  # under the turf's lip
        c.put(x, y, "soil", s)
    for x0, y0, w, n, s in SLABS:  # each with one corner knocked off
        for y in range(y0, y0 + n):
            for x in range(x0 + (y > y0) * 2, x0 + w - (y == y0)):
                if e[y, x] and y - h.lip_of(x) > 5:
                    c.put(x, y, "soil", s)
    for y, x0, x1, s in LAYERS:
        for x in range(x0, x1 + 1):
            if e[y, x] and y - h.lip_of(x) > 4:
                c.put(x, y, "soil", min(s, 3) if x > 101 else s)
    for x, y, k in CRUMBS:
        if e[y, x]:
            c.put(x, y, {"b": "bark", "s": "soil", "p": "stone"}[k[0]], int(k[1]))
    for kind, x0, y0 in STONES:
        rows = STONE[kind]
        n, w = len(rows), len(rows[0])
        for x in range(x0 + 1, x0 + w + 1):  # the shadow falls down and to the right
            for y in (y0 + n - 1, y0 + n):
                if e[y, x]:
                    c.put(x, y, "soil", 1)
        stamp(c, x0, y0, rows, ramp("stone"))
        if winter:
            for x in range(x0, x0 + w):
                if rows[0][x - x0] != ".":
                    c.put(x, y0, "lawn", 7)
                elif x < x0 + 2:
                    c.put(x, y0 + 1, "lawn", 4)
    for run in ROOTS:
        for k, (x, y) in enumerate(run):
            c.put(x, y, "bark", 2 if k < len(run) - 2 else 1)


# ---- the byre's roof ---------------------------------------------------------------------------

# the hips: how far in the roof's edge stands on each row from the ridge to the eave
RIM = (20, 18, 17, 16, 16, 15, 15, 14, 14, 13, 13, 12, 12, 11, 11, 10, 10, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1)
ARRIS = (3, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9)
# straw fingers at the two tone limits, one digit a column from x 127
FALL_A = ("0013020041003010240013002041001300240103002104003010420013002400103020"
          "0410030013024001030204100130024013001042003010240030")
FALL_B = ("2035104203106204105301402630104203510240631042015304201630421035024106"
          "3021450310426013052041036204105302416031042051302403")
# single straws: x, first row, length
LIT6 = ((146, 82, 3), (151, 84, 2), (156, 81, 4), (163, 83, 3), (169, 82, 2), (174, 81, 4), (179, 84, 2), (195, 82, 3), (201, 81, 3),
        (208, 84, 2), (213, 82, 3), (219, 81, 2))
LIT5 = ((141, 92, 3), (148, 94, 4), (154, 91, 3), (160, 95, 3), (166, 92, 4), (172, 95, 3), (203, 94, 3), (210, 91, 4), (216, 95, 3),
        (222, 91, 3), (227, 94, 3), (157, 98, 2), (197, 89, 3))
DIM3 = ((144, 88, 4), (150, 90, 3), (153, 87, 3), (159, 89, 4), (164, 88, 3), (170, 90, 4), (176, 88, 3), (200, 89, 4), (206, 87, 3),
        (212, 88, 4), (218, 90, 4), (224, 87, 3), (226, 90, 3), (147, 91, 2), (168, 86, 3))
LIT4 = ((139, 99, 4), (145, 101, 2), (152, 99, 3), (158, 101, 3), (163, 99, 4), (168, 101, 2), (206, 100, 3), (212, 99, 4),
        (219, 100, 3), (225, 98, 4), (229, 101, 2))
DIM2 = ((137, 101, 3), (142, 99, 4), (149, 100, 4), (155, 102, 2), (161, 100, 3), (166, 101, 3), (209, 101, 3), (215, 100, 4),
        (222, 101, 3), (228, 99, 2))
HIP_R = ((231, 82, 4), (233, 89, 4), (237, 94, 4), (241, 100, 3), (229, 78, 3))
PLANES = {}
DONE = []


# loose ends past the roof's two side edges: row, length
RAGS_L = ((80, 1), (84, 1), (85, 2), (90, 1), (94, 2), (95, 1), (99, 1), (102, 2))
RAGS_R = ((79, 1), (82, 2), (83, 1), (88, 1), (91, 2), (97, 1), (98, 2), (101, 1))


def rim(y):
    return h.EAVE[0] + RIM[y - h.RIDGE]


def thatch(c):
    plane, lhip, rhip = (np.zeros((H, W), bool) for _ in range(3))
    zone = np.zeros((H, W), int)
    for y in range(h.RIDGE, h.LT):
        xl, xr = rim(y), 2 * h.BC - rim(y)
        a = ARRIS[y - h.RIDGE]
        for x in range(xl, xr + 1):
            k = x - h.EAVE[0]
            d = (x - 187) / 100
            s = 5 if y < 84 - 6 * d + int(FALL_A[k]) else 4 if y < 94 - 4 * d + int(FALL_B[k]) else 3
            if x < xl + a:
                s = 5
                lhip[y, x] = True
            elif x > xr - a:
                s = 3
                rhip[y, x] = True
            plane[y, x], zone[y, x] = True, s
            c.put(x, y, "thatch", s)
    for group, s in ((LIT6, 6), (LIT5, 5), (DIM3, 3), (LIT4, 4), (DIM2, 2), (HIP_R, 2)):
        for x, y0, n in group:
            for y in range(y0, min(y0 + n, h.LT - 1)):
                if plane[y, x]:
                    c.put(x, y, "thatch", s)
    for y in range(h.RIDGE + 9, h.LT):  # the arrises run straight down; rims stay one tone
        xl, xr, a = rim(y), 2 * h.BC - rim(y), ARRIS[y - h.RIDGE]
        c.put(xl + a, y, "thatch", 6 if y < 92 else 5)
        if y % 9 < 6:
            c.put(xl + a - 1, y, "thatch", 6 if y < 84 else 5)
        c.put(xl, y, "thatch", 4 if y < 94 else 3)
        c.put(xr - a, y, "thatch", 2)
        c.put(xr, y, "thatch", 2)
    for rags, left in ((RAGS_L, True), (RAGS_R, False)):
        for y, n in rags:
            for k in range(1, n + 1):
                x = rim(y) - k if left else 2 * h.BC - rim(y) + k
                c.put(x, y, "thatch", (5 if y < 92 else 4) if left else 3)
    for y0, n, off in ((86, 4, 3), (93, 5, 4), (99, 4, 3), (90, 3, 6)):  # straw on the lit hip, along its slope
        for y in range(y0, y0 + n):
            c.put(rim(y) + off, y, "thatch", 4)
    # the block cut ridge: the barn's two liggers, spars and a skirt of broad scallops
    x0, x1 = rim(h.RIDGE + 1), 2 * h.BC - rim(h.RIDGE + 1)
    for y in range(h.RIDGE, h.RIDGE + 10):
        for x in range(rim(y), 2 * h.BC - rim(y) + 1):
            c.put(x, y, "thatch", (6 if y < h.RIDGE + 6 else 5) - (x > x1 - 7) - (x > x1 and y > h.RIDGE + 5))
    for ly in (h.RIDGE + 2, h.RIDGE + 5):
        for x in range(x0 + 2, x1 - 1):
            c.put(x, ly, "bark", 1 if (x - x0) % 3 == 2 else 2)
    for x in range(x0 + 6, x1 - 3, 8):
        c.put(x, h.RIDGE + 3, "thatch", 4)
        c.put(x, h.RIDGE + 4, "thatch", 4)
    for k in range(x1 - x0 - 3):  # scallops eight wide: points up between flat lobes
        x, p = x0 + 2 + k, k % 8
        y = h.RIDGE + (7 if p == 0 else 8 if p in (1, 7) else 9)
        c.put(x, y, "thatch", 3)
        if p in (2, 3, 4, 5, 6):
            c.put(x, y + 1, "thatch", 2)
        elif p == 0:
            c.put(x, y + 1, "thatch", 5)
    # the eave: a full roll, its underside and a dark line beneath
    e0, e1 = h.EAVE
    for x in range(e0 + 2, e1 - 1):
        c.put(x, h.LT - 1, "thatch", 2)
    for k, s in enumerate((6, 5, 4, 2, 1)):
        for x in range(e0 + (k in (0, 4)), e1 + 1 - (k in (0, 4))):
            t = s - 1 if x > e1 - 15 and k < 3 else s
            if k == 3 and (x - e0) in (4, 9, 11, 17, 24, 26, 33, 39, 83, 88, 90, 97, 103, 105, 112):
                t = 1  # cut straw ends
            if k == 2 and (x - e0) in (6, 7, 14, 21, 22, 30, 37, 81, 86, 87, 95, 101, 109, 110):
                t = 3
            c.put(x, h.LT + k, "thatch", t)
            plane[h.LT + k, x] = True
    PLANES.update(zone=zone, rhip=rhip)
    return plane, lhip, rhip


def gable(c, winter):
    before = c.a.copy()
    gm = OLD_GABLE(c, winter)
    for dx in range(-24, 25):  # one clean valley line and a soft shade beside it
        x = h.BC + dx
        rake = h.GAB + int(h.GAB_SL * max(0, abs(dx) - 2))
        for k in (0, 1, 2, 3, 4):
            y = rake - k
            if h.RIDGE + 11 < y < h.LT - 1 and not gm[y, x]:
                c.a[y, x] = before[y, x]
                c.put(x, y, "thatch", (3 if k < 3 else 4) if dx < 0 else (2 if k < 3 else 3))
    for x, y, s in ((181, 88, 5), (179, 91, 5), (178, 93, 5), (176, 95, 5), (174, 99, 5), (173, 100, 5),  # straw on the rakes
                    (193, 89, 3), (194, 91, 3), (197, 94, 3), (198, 96, 3), (201, 101, 3), (202, 102, 3)):
        if c.ramp_at(x, y) == "thatch" and gm[y, x]:
            c.put(x, y, "thatch", s)
    return gm


# ---- the byre's front --------------------------------------------------------------------------

OLD_FRAME = h.frame


def frame(c):
    OLD_FRAME(c)
    x0, x1 = h.WALL
    for x in range(x0 - 2, x1 + 3):  # the eave's shade falls over the plate and the heads
        for k, s in enumerate((1, 2, 3, 1)):
            c.put(x, h.BEAM + k, "siding", s)
    for x in (139, 152, 168, 204, 219, 233):  # pegs
        c.put(x, h.BEAM + 2, "siding", 1)
    for b0, b1 in h.BAYS:
        for x in range(b0, b1 + 1):
            for k, s in enumerate((2, 3, 1)):
                c.put(x, h.BEAM + 4 + k, "siding", s)
    for b0, b1 in h.BAYS:
        back_wall(c, b0, b1)
    posts = ((x0, x0 + 4), (173, 176), (198, 201), (x1 - 4, x1))
    for p0, p1 in posts:
        for y in range(h.BEAM + 4, h.PLINTH):
            for x in range(p0, p1 + 1):
                s = 5 if x == p0 else 1 if x == p1 else 3
                c.put(x, y, "siding", min(s, 2) if y < h.BEAM + 6 else s - (y < h.BEAM + 8 and s > 1))
        for y, n in ((123, 4), (136, 5), (145, 3)):  # grain
            for yy in range(y + p0 % 3, y + p0 % 3 + n):
                c.put(p0 + 2, yy, "siding", 2)
    for y in range(h.BEAM + 4, h.PLINTH):  # the middle panel
        for x in range(177, 198):
            if y not in (133, 134, 135):
                c.put(x, y, "limewash", 2 if y < h.BEAM + 6 else 3 if y == h.BEAM + 6 or x == 177 or y == 136 else 5)
    for x, y, w, n, s in ((179, 120, 5, 1, 4), (180, 121, 5, 2, 4), (188, 129, 7, 1, 4), (187, 130, 9, 2, 4), (183, 125, 2, 1, 6),
                          (192, 126, 3, 1, 6), (180, 138, 4, 1, 4), (190, 139, 5, 2, 4), (185, 141, 2, 1, 6)):
        c.rect(x, y, x + w - 1, y + n - 1, "limewash", s)
    for k in range(-1, 17):  # a corner brace let into the post and rail below and the plate above, gently bowed
        y = 132 - k
        x = 178 + k + (1 if 3 < k < 10 else 0)
        for j, s in enumerate((5, 3, 3, 1)):
            if 177 <= x + j < 198 and y < 133:
                c.put(x + j, y, "siding", s)


HAYC = {**ramp("thatch"), "t": ("thatch", 2)}
BALE_A = (".5666t6666665t555.",
          "55555t5555555t5544",
          "5566655566655t5544",
          "55555t5555555t4443",
          "44455t5554444t5543",
          "55544t444555444443",
          "44444t4444444t4433",
          "44333t4443334t3332",
          "4334443334443t3332",
          ".3333t3333333t322.")
BALE_B = (".555t6666666t6555.",
          "5554t5555555t55544",
          "5665t5556666555544",
          "5555t5555555t55443",
          "5544t4455544t44433",
          "445544554455t55443",
          "4444t4444444t44433",
          "3344t3344433t33332",
          "4443t4433344433322",
          ".333t3333333t3322.")
HEAP = (".......6.....5........",
        "....5..66.5.66..5.....",
        "...566655665566.65....",
        ".5.5556655555665555.5.",
        ".55566555566555555554.",
        "5555555445555544555544",
        "4455444444444554444443")
SPILL = ("......6.......",
         "...5.66.5.....",
         "..5566556.5...",
         ".5.55566555...",
         "55665555555.5.",
         "55555445555544",
         "44455444445544")
FLOOR = ("..5..4.55...4..5.4..55..4...5..4.55.",
         "454354345543454543454345435454354543")


def hay_bay(c):
    stamp(c, 205, 131, HEAP, HAYC)
    stamp(c, 224, 141, SPILL, HAYC)
    stamp(c, 206, 138, BALE_A, HAYC)
    stamp(c, 202, 148, BALE_B, HAYC)
    stamp(c, 220, 148, BALE_A, HAYC)
    for x, y in ((205, 147), (225, 146), (219, 150), (204, 146), (219, 155)):  # straws sticking out
        c.put(x, y, "thatch", 4)
    stamp(c, 202, 157, FLOOR, HAYC)


# the stall's floor: worn boards under straw, dark at the back (0 to 2 bark, 3 to 5 straw)
STRAW = (
    "000000000000110000000000000011000000",
    "000111000011110001110000111110000111",
    "111112211111222111111222211111122111",
    "222211112222221112222222111222221122",
    "222233322222233332222221122333322222",
    "333222222333333222233333322222333333",
    "222333333322223333333222333333332223",
    "333344433333333222333333344433333222",
    "333333333444443333333444333332233333",
    "444433222334444444443333344444444333",
    "334444444434444443333322444444433344",
    "444433444445554443444444443334455544",
    "344445554444433444455443344455544443",
    "4444334455.444433.44455544.443344445",
    "33..3333...33....33..3333....333..33",
)
FLOORC = {"0": ("bark", 0), "1": ("bark", 1), "2": ("thatch", 2), "3": ("thatch", 3), "4": ("thatch", 4), "5": ("thatch", 5)}
# loose stalks across it: x, row, run (d down a row, u up a row, - level), step
STALKS = ((142, 151, "-d--", 5), (154, 149, "--u-", 4), (163, 152, "-u--", 5), (149, 155, "-d", 5), (158, 155, "--", 2), (167, 155, "-d-", 5),
          (145, 148, "--", 3), (160, 147, "-d", 3))
# a hay rack on the back wall: s lit slat, t shaded, o its dark inside, straw 3 to 5
RACK = ("...4...5...4....",
        ".4.454.445.44.5.",
        "ssssssssssssssss",
        "t43s344s433s43.t",
        ".s34s43s34s43s..",
        ".t43s34s43s34t..",
        "..s3.s4s4s.3s...",
        "..ttttttttttt...",
        "...4..3...4.....",
        "..........3.....")
RACKC = {**FLOORC, "s": ("siding", 4), "t": ("siding", 1)}
PLANKS = (5, 11, 18, 24, 31)  # joints, from each bay's left side
GRAIN = ((2, 126, 4), (8, 133, 5), (14, 127, 3), (21, 136, 4), (27, 125, 5), (33, 134, 4), (3, 139, 3), (15, 139, 3), (28, 138, 4))
LITGRAIN = ((1, 129, 5), (7, 125, 4), (13, 133, 5), (19, 126, 6), (20, 139, 3), (26, 132, 4), (32, 127, 4), (9, 139, 3), (34, 139, 3))
TOPSHADE = "112012231120132211023112012211322101"  # the arch's shade ends unevenly, a digit a column


def back_wall(c, b0, b1):
    """Planks the light reaches, under a dark band; only the hill script's dark fill is replaced."""
    dark = {I[("siding", 0)], I[("siding", 1)]}
    cells = [(x, y) for y in range(h.HEAD, 145) for x in range(b0, b1 + 1) if c.a[y, x] in dark]
    for x, y in cells:
        k, d = x - b0, y - 122 - int(TOPSHADE[x - b0])
        if d < 0 or d < 2 or k in PLANKS:
            c.put(x, y, "siding", 0 if d < 0 else 1)
        else:
            c.put(x, y, "soil", 3 if d > 4 else 2)  # one step up from the old dark fill, duller than the frame
    ok = set(cells)
    for run, r, s in ((GRAIN, "siding", 2), (LITGRAIN, "soil", 4)):
        for k, y0, n in run:
            for y in range(y0, y0 + n):
                if (b0 + k, y) in ok and y > 125:
                    c.put(b0 + k, y, r, s)
    for k in range(b1 - b0 + 1):  # one rail across
        for y, s in ((137, 3), (138, 2), (139, 0)):
            if (b0 + k, y) in ok:
                c.put(b0 + k, y, "siding", s if k not in (8, 22, 29) or y > 137 else 1)


def stall(c, winter):
    """The left bay: an open, empty stall. The cows are sprites and walk in and out of it."""
    b0, b1 = h.BAYS[0]
    stamp(c, 147, 127, RACK, RACKC)
    c.rect(b0, 143, b1, 143, "siding", 1)
    c.rect(b0, 144, b1, h.FOOT, "thatch", 3)
    stamp(c, b0, 144, STRAW, FLOORC)
    for x, y, run, s in STALKS:
        for ch in run:
            y += {"d": 1, "u": -1, "-": 0}[ch]
            c.put(x, min(y, h.FOOT), "thatch", s)
            x += 1
    for y in range(h.HEAD + 8, h.FOOT + 1):  # the side walls, splayed a little where they meet the floor
        wl = 4 if y < 144 else max(0, 4 - (y - 143) // 3)
        wr = 3 if y < 144 else max(0, 3 - (y - 143) // 4)
        for k in range(wl):
            if y > h.HEAD + 9 - k:
                c.put(b0 + k, y, "siding", 0 if k == wl - 1 or y < 124 else 1)
        for k in range(wr):
            if y > h.HEAD + 9 - k:
                c.put(b1 - k, y, "siding", 1 if y < 126 or k == wr - 1 else 3 if k == 0 and y % 11 < 8 else 2)


TROUGH = (".000000000000000000.",
          "04444444444444444430",
          "043ccccccccccccccc20",
          "04caaabaaaaaabbaaa20",
          "04aaaaaaaabaaaaaaa20",
          "04444444444444444430",
          "04433333333333333320",
          "04333333333333333220",
          "04332233333333333220",
          "04333333333322333220",
          "03333333333333332220",
          "02222222222222222110",
          ".011110000000011110.",
          ".022210....0022210..",
          ".011100....0011100..")


def trough(c, winter):
    key = {**ramp("stone"), "a": ("water", 4), "b": ("water", 6), "c": ("water", 2)}
    c.rect(179, 157, 196, 158, "soil", 0)
    stamp(c, 178, 144, TROUGH, key)
    if winter:
        for x in range(179, 197):
            c.put(x, 145, "lawn", 7 if x < 194 else 2)
            c.put(x, 149, "lawn", 7 if x % 7 < 5 else 4)
        for x in range(181, 196):
            c.put(x, 147, "lawn", 1 if x % 5 else 4)  # ice


# ---- winter ------------------------------------------------------------------------------------

# the cap's depth along the crown, then its width across the steep left flank, row by row
CAP = ((37, 13), (42, 12), (48, 11), (55, 13), (61, 12), (67, 9), (74, 10), (81, 13), (88, 12), (94, 8), (100, 9), (108, 10),
       (115, 12), (121, 11), (127, 7), (134, 7), (142, 10), (150, 12), (160, 12), (226, 12))
FLANK = ((66, 15), (72, 12), (78, 9), (84, 8), (88, 8), (92, 6), (96, 6), (98, 5), (100, 4), (101, 3), (102, 1))
DRIFTS = ((15, 111, ("..776.", ".77642", "7642..")), (24, 104, ("..76.", ".7642", "642..")), (7, 139, ("..76", ".764", "642.")),
          (119, 94, ("..776..", ".77664.", "664422.")), (52, 88, ("..776...", ".776642.")))


# the right flank's snow, row then width in from the hill's edge
FLANK_R = ((64, 12), (72, 11), (78, 8), (84, 6), (90, 5), (95, 3), (99, 2), (101, 1))


def hill_snow(c, m, e):
    for x, y0 in h.TOPS.items():
        if x < 37 or x > 232:
            continue
        n = int(round(rounded(CAP, x)))
        if x > 224:  # the cap rounds off before the roof's hip
            n = max(0, 12 - (x - 224) * 2)
        for k in range(n):
            s = 2 if k == n - 1 else 4 if k == n - 2 else 6 if k == n - 3 else 7
            if c.ramp_at(x, y0 + k) == "needle":
                c.put(x, y0 + k, "lawn", s)
    for y in range(66, 103):
        xs = [x for x, t in h.TOPS.items() if t <= y and x < 128]
        n = int(round(along(FLANK, y)))
        for k in range(n):
            x = xs[0] + k
            if x < 38 and c.ramp_at(x, y) == "needle":
                c.put(x, y, "lawn", 2 if k == n - 1 or y == 102 else 4 if k == n - 2 else 7)
    for y in range(64, 102):
        x1 = max(x for x, t in h.TOPS.items() if t <= y)
        n = int(round(along(FLANK_R, y))) + STEPS[y - 60] // 4
        for k in range(n):
            if c.ramp_at(x1 - k, y) == "needle":
                c.put(x1 - k, y, "lawn", 0 if k == n - 1 else 1 if k == n - 2 or y > 98 else 2 if k > 2 else 4)
    for x0, y0, rows in DRIFTS:
        stamp(c, x0, y0, rows, ramp("lawn"), lambda x, y: c.ramp_at(x, y) == "needle")
    for x in (22, 23, 24, 29, 30, 31, 32, 41, 42, 47, 48, 49, 97, 98, 103, 104, 105, 111, 112, 116, 117, 118):
        for y in range(h.BANK - 6, h.FOOT):  # snow on the bank's blades, in short runs
            if c.ramp_at(x, y) == "needle":
                c.put(x, y, "lawn", 7)
                break


# the blanket's lower edge, x then row
ROOF_EDGE = ((127, 96), (131, 98), (139, 99), (144, 98), (149, 96), (154, 96), (159, 99), (166, 99), (172, 97), (176, 96),
             (198, 96), (203, 98), (211, 99), (216, 96), (221, 96), (226, 98), (233, 100), (239, 97), (247, 98))
DRIPS = {139: 1, 141: 2, 145: 1, 158: 1, 160: 2, 164: 1, 206: 2, 209: 1, 225: 1, 227: 2, 231: 1}
# soft hollows in the blanket: x, row, length; always one step under the snow round them
HOLLOW = ((147, 85, 9), (149, 86, 10), (160, 91, 8), (162, 92, 9), (204, 86, 10), (207, 87, 9), (216, 91, 8), (217, 92, 8),
          (143, 91, 5), (197, 91, 5))


def roof_snow(c, plane, rhip, gm):
    e0, e1 = h.EAVE
    for y, x in zip(*np.nonzero(plane & ~gm)):
        edge = int(round(rounded(ROOF_EDGE, x))) + DRIPS.get(x, 0)
        if y < h.LT and y <= edge:
            k = edge - y
            s = 1 if k == 0 else 2 if k == 1 else 4 if k == 2 else 7 if y < 84 else 6
            if rhip[y, x]:
                a = x - (2 * h.BC - rim(y) - ARRIS[y - h.RIDGE])
                s = min(s, 3 if a < 2 else 2 if a < 6 else 1)
            c.put(x, y, "lawn", s)
        elif y < h.LT:
            h.step(c, x, y, -1 if y <= edge + 1 else 0)
        elif y == h.LT and (x - e0) % 17 not in (3, 4, 11):
            c.put(x, y, "lawn", 6 if x < e1 - 15 else 2)
    for k in range(80):  # the ridge's skirt shows as faint scallops
        x, p = 148 + k, k % 8
        y = h.RIDGE + (7 if p == 0 else 8 if p in (1, 7) else 9)
        if c.ramp_at(x, y) == "lawn" and not gm[y, x]:
            c.put(x, y, "lawn", 3 if p else 2)
    for x0, y, n in HOLLOW:
        for x in range(x0, x0 + n):
            if c.ramp_at(x, y) == "lawn" and not gm[y, x]:
                c.put(x, y, "lawn", 4)
    for dx in range(-22, 23):  # the valleys each side of the gable
        x = h.BC + dx
        y = h.GAB + int(h.GAB_SL * max(0, abs(dx) - 2)) - 1
        for k in range(3):
            if h.RIDGE + 11 < y - k and not gm[y - k, x] and c.ramp_at(x, y - k) == "lawn":
                c.put(x, y - k, "lawn", (2, 4, 4)[k] if dx < 0 else (1, 2, 3)[k])
    for y, x in zip(*np.nonzero(gm)):
        t = (y - h.GAB) - h.GAB_SL * max(0, abs(x - h.BC) - 2)
        left = x < h.BC
        if y < h.GAB + 4 and abs(x - h.BC) < 4:
            c.put(x, y, "lawn", 7 if x < h.BC else 4 if x < h.BC + 1 else 2)
        elif c.ramp_at(x, y) == "thatch" and t < 5:
            c.put(x, y, "lawn", (7 if t < 3 else 4 if t < 4 else 2) if left else (3 if t < 2 else 2 if t < 4 else 1))


# ---- after the build ---------------------------------------------------------------------------

CHIM_FOOT = "0121002110"  # grass against the chimney's foot, one digit a column from x 100


PUFFS = ((106, 60, 2), (107, 57, 3), (105, 54, 2), (106, 51, 3), (108, 48, 2), (110, 45, 2))  # smoke: x, row, length
# the hill's snow dips behind the byre's ridge: rows 66 to 69, runs of "step x length" from x 147
DIP = {66: "......4444....44444444.......444444......44444444.....4444444.......44444..........",
       67: "..4444444444444422224444..444444224444444444222444444444422444444..44444444444.....",
       68: ".42222444222222222222222444422222222222244222222222222222222222244422222222222442..",
       69: "1100122110000112100011122110000011221100001112210001100221110000112211000011220010."}
FOOT_L = ("33432033", "33322032", "22221021", "11111111", "33124332", "22133322", "21122221", "00000000")
FOOT_R = ("32034333", "22033322", "21022221", "11111111", "34332132", "33322122", "22221121", "00000000")
FOOT_GRASS = {False: ((130, 2, 3), (131, 4, 4), (133, 1, 3), (136, 2, 3), (238, 1, 3), (242, 2, 3), (244, 4, 3)),
              True: ((130, 2, 3), (131, 3, 4), (243, 2, 3), (244, 3, 3))}


def ridge_dip(c):
    for y, run in DIP.items():
        for k, ch in enumerate(run):
            if ch != "." and (c.ramp_at(147 + k, y) == "lawn" or y == 69):
                c.put(147 + k, y, "lawn", int(ch))


def footing(c, winter):
    """The wall's end stones, square to the ground; only a few blades stand before them."""
    for x0, rows in ((130, FOOT_L), (237, FOOT_R)):
        stamp(c, x0, h.PLINTH, rows, ramp("stone"))
        for k in range(8):
            if winter and k not in (2, 6):
                c.put(x0 + k, h.PLINTH, "lawn", 7 if k % 4 else 2)
            c.put(x0 + k, h.FOOT + 1, "stone", 0)
        x = x0 - 1 if x0 < h.BC else x0 + 8
        for y in range(h.PLINTH, h.FOOT + 1):
            c.put(x, y, "stone", 0)
    for x, n, s in FOOT_GRASS[winter]:
        for y in range(h.FOOT + 1 - n, h.FOOT + 1):
            c.put(x, y, "leaf", s if y > h.FOOT + 1 - n or n < 3 else s + (s < 4))


def finish(a, winter):
    c = h.br.Canvas(W, H, 1)
    c.a = a
    c.winter = winter
    x0, _top, bot, w = h.CHIM
    for y in range(bot - 2, bot + 3):  # clear the old foot, then set the shaft back into the turf
        for x in range(x0 - 4, x0 + w + 4):
            if x0 <= x < x0 + w and y <= bot:
                k = x - x0
                c.put(x, y, "stone", 4 if k == 0 else 1 if k == w - 1 else 2 if k == w - 2 or y == bot - 1 else 3)
            else:
                c.put(x, y, "leaf", 2 if x >= x0 + w or y > bot and x > x0 + 1 else 3)
    for k, ch in enumerate(CHIM_FOOT):
        for y in range(bot + 1 - int(ch), bot + 1):
            c.put(x0 - 1 + k, y, "leaf", 3 if k < 8 else 2)
    if winter:
        stamp(c, x0 - 3, bot - 1, (".77..........", ".7764........", "77776........", "476642.4..6.."), ramp("lawn"))
        ridge_dip(c)
    footing(c, winter)
    for x, y, n in PUFFS:
        for k in range(n):
            c.put(x + k, y, "wool", (3 if k else 4) if winter else (4 if k else 5))
            if winter and n > 2 and 0 < k:
                c.put(x + k, y + 1, "wool", 2)
    return c.a


BALE_PROP = (".65666t6666666t6555.",
             "655555t5555555t55554",
             "555666t5566655t55544",
             "5555555555555t554434",
             "666555t5556665t55443",
             "555544t4455555444433",
             "445555t5554445t55443",
             "444444t4444444t44433",
             "554444t4455544t44333",
             "44433343334444t33332",
             "334444t4443334t33322",
             "333333t3333333t33322",
             ".33322t2233322t2222.")


CHURN = ("................",
         "......iiii......",
         ".....immlki.....",
         "......ikki......",
         "...iiiiiiiiii...",
         "..immmmllllkki..",
         "..ijkkkkkkkjji..",
         "...iiiiiiiiii...",
         "....imlllki.....",
         "...iimlllkii....",
         "..i.imlllki.i...",
         "..i.imlllki.i...",
         "..i.imlllki.i...",
         "...iimlllkii....",
         "...immllllkki...",
         "..immlllllkkki..",
         "..imlllllllkki..",
         ".immllllllllkki.",
         ".ijkkkkkkkkkjji.",
         ".immllllllllkki.",
         ".imlmlllllllkki.",
         ".imlmlllllllkki.",
         ".imlmlllllllkki.",
         ".imlmlllllllkki.",
         ".imllllllllkkki.",
         ".imllllllllkkki.",
         ".imllllllllkkki.",
         ".imllllllllkkki.",
         ".ijkkkkkkkkkjji.",
         ".imllllllllkkki.",
         ".ijkkkkkkkjjjji.",
         "..iiiiiiiiiiii..")
EAR = ("......s.......",
       "......as......",
       "....s.ab.s....",
       "....ba.aab....",
       ".....baab.....",
       "....s.ab.s....",
       "....ba.aab....",
       ".....baab.....",
       "......ab......")


def overlays():
    for name in ("farmstead-door-shut.png", "farmstead-door-open.png"):
        path = os.path.join(HERE, name)
        a = px.read_indexed(path)
        if not (a == I[("cloth", 4)]).any():  # once only
            out = a.copy()
            out[a == I[("cloth", 3)]] = I[("cloth", 4)]
            out[a == I[("cloth", 2)]] = I[("cloth", 3)]
            px.write_indexed(out, path)
    path = os.path.join(HERE, "farmstead-props.png")
    a = px.read_indexed(path)
    a[:, 24:48] = 0
    a[:, 48:64] = 0
    c = h.br.Canvas(64, 32, 1)
    stamp(c, 48, 0, CHURN, {"i": ("stone", 0), "j": ("stone", 1), "k": ("stone", 2), "l": ("stone", 3), "m": ("stone", 4)})
    c.rect(3, 6, 20, 14, "limewash", 4)
    stamp(c, 5, 6, EAR, {"a": ("gold", 2), "b": ("gold", 3), "s": ("gold", 3)})
    a[:, 48:64] = c.a[:, 48:64]
    a[6:15, 3:21] = c.a[6:15, 3:21]
    c = h.br.Canvas(24, 32, 1)
    stamp(c, 2, 18, BALE_PROP, HAYC)
    solid = c.a != 0
    for y in range(17, 32):  # its dark edge
        for x in range(24):
            if not solid[y, x] and any(0 <= y + dy < 32 and 0 <= x + dx < 24 and solid[y + dy, x + dx]
                                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                c.put(x, y, "thatch", 2 if y < 30 and x < 22 else 1)
    for x, y, s in ((4, 17, 5), (5, 16, 5), (11, 17, 6), (12, 16, 5), (13, 17, 5), (19, 17, 5), (20, 16, 4), (1, 22, 5), (0, 21, 5), (22, 25, 4),
                    (23, 24, 4), (1, 27, 4), (0, 31, 5), (1, 30, 5), (2, 31, 4), (21, 31, 5), (22, 30, 4), (23, 31, 4), (7, 17, 6), (17, 17, 5)):
        c.put(x, y, "thatch", s)  # loose straws
    a[:, 24:48] = c.a
    px.write_indexed(a, path)


def main():
    if FROZEN and "--force" not in sys.argv:
        sys.exit("farmstead.png exists; it is the source now (use --force to reapply the hand pass)")
    for part in (turf, earth, thatch, gable, frame, hay_bay, stall, trough, patch_mask, hill_snow, roof_snow):
        setattr(h, part.__name__, part)
    put = h.br.Canvas.put
    h.br.Canvas.put = lambda c, x, y, r, s: None if r == "wool" and not DONE else put(c, x, y, r, s)  # no thin wisp
    for name, winter in (("farmstead.png", False), ("farmstead-winter.png", True)):
        DONE.clear()
        a = h.build(winter)
        DONE.append(name)  # from here the puffs may be drawn
        px.write_indexed(finish(a, winter), os.path.join(HERE, name))
        print("wrote", name)
    overlays()


if __name__ == "__main__":
    main()

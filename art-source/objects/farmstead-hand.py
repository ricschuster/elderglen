#!/usr/bin/env python3
"""farmstead-hand: the hand pass on the forest farmstead (note 138, "Hand pass", 2026-12-19).

Takes the hill script's composition (outline, window, chimney, bay and gable places) and replaces
its generated texture with marks placed by hand from the lists and character grids below. The parts
are swapped into farmstead-hill.py's build(), so the joins, the dark outline and the byre's shade on
the turf are made the same way; a rerun from that script gives the same bytes. No noise and no random
numbers in any part here: fills are flat zones with edges broken per column by hand, as on the barn.

  turf     light, mid and dark zones (LIGHT, DARK), blades on their edges (BLADES), clumps (CLUMPS, POOLS),
           the fringe over the earth and the bank at its foot per column (FRINGE, FOOTING)
  earth    three tones (STEPS), slabs (SLABS), layer lines (LAYERS), stones in groups (STONES), roots (ROOTS)
  thatch   even hips (RIM), the barn's three zones (FALL_A, FALL_B), straw one by one (STRAW)
  byre     eave shade, limewash patches and a brace, stone trough, cow, bales and loose hay (grids)
  winter   the hill's cap (CAP, FLANK, DRIFTS), the roof's blanket (ROOF_EDGE) with soft shading,
           a drift at the chimney's foot, blue grey smoke
  overlays the red door one step brighter (both states, geometry unchanged), the bale prop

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

# the lit turf ends here, x then row: the left flank, the crown, then a thin strip over the byre
LIGHT = ((13, 158), (18, 144), (25, 126), (31, 108), (37, 93), (46, 83), (58, 78), (70, 79), (80, 73), (92, 66),
         (104, 63), (116, 68), (128, 69), (140, 66), (160, 67), (190, 68), (206, 68), (218, 70), (230, 60))
# dark pockets as polygons: the far flank, the bank beside the byre
DARK = (((226, 64), (236, 74), (246, 94), (251, 118), (256, 158), (241, 158), (240, 100), (232, 80)),
        ((127, 92), (131, 86), (131, 158), (119, 158), (121, 150), (120, 143), (123, 136), (122, 127), (125, 119), (124, 108), (127, 101)))
# drawn pools of light and shade with bladed edges: x, y, step, rows
POOLS = (
    (50, 85, 4, (".....#........", "..#..#..#.....", "..##.##.#..#..", "#.########.#..", ".#####.#####.#", "..-####-.###..", "....----...--.")),
    (83, 85, 4, ("...#....#...", "...##.#.##.#", ".#.#######.#", "#####.####..", ".-###-.##-..", "..---...--..")),
    (113, 87, 4, ("...#..#..", ".#.##.#..", ".######.#", "####.###.", ".-##-.-..")),
    (136, 73, 4, ("..#.#...", ".#####.#", "..###.#.")),
    (43, 101, 2, ("...#..#.......", ".###.####.#...", "#############.", ".#######.####.", "...###....#...")),
    (70, 98, 2, (".....#....#......", "..#.###..###.#...", ".#######.#######.", "################.", "..####.########..")),
    (96, 101, 2, ("...#..#....", ".####.##.#.", "##########.", ".######.##.")),
    (110, 77, 2, ("#...", "##..", "###.", "###.", "####", "####", "###.", "##..")),
    (60, 69, 3, ("..#...#..", ".###.###.", "#########", "..##..#..")),
)
# blades hanging off the lit zone's edge, one digit a column from x 30
BLADES = ("0132001420013100024100310000210031002410000130025200013000021003100"
          "0142000310002001300024100003100200014000210003000120003100002000130"
          "0021000120003000210001000200010000")
# clumps: h is a step up from the zone, s a step down
KINDS = {
    "fan": ("h...h", ".h.h.", ".shh.", "..ss."),
    "pair": ("h.h", "hsh", ".s."),
    "wide": ("...h..h..", "h..h.h.h.", ".h.hshh..", "..shss.s."),
    "dl": ("..h", ".hs", "hs.", "s.."),  # leaning down the left flank
    "dl2": ("...h.h", "..hshs", ".hshs.", ".s.s.."),
    "dr": ("h..", "sh.", ".sh", "..s"),
    "lay": ("hhh...", "..hhhh", "...sss"),
    "nib": ("h", "s"),
}
CLUMPS = (
    # crown: broad light, a few laid blades
    ("lay", 58, 55), ("lay", 71, 53), ("lay", 84, 55), ("pair", 79, 61), ("nib", 92, 58), ("nib", 54, 64),
    ("pair", 48, 67), ("lay", 111, 58), ("lay", 130, 61), ("pair", 144, 62), ("lay", 162, 64), ("nib", 180, 65), ("lay", 196, 65),
    # left flank: single blades lean with the slope
    ("dl", 35, 76), ("dl", 26, 98), ("dl", 29, 104), ("dl", 17, 111), ("dl", 13, 128), ("dl", 20, 133), ("dl", 8, 141),
    # the mid slope over the home, quiet between the pools
    ("pair", 45, 92), ("fan", 69, 85), ("nib", 73, 90), ("nib", 100, 92), ("pair", 91, 80), ("nib", 64, 95),
    # right shoulder, between the chimney and the byre
    ("fan", 120, 74), ("dr", 126, 80), ("pair", 119, 100), ("nib", 115, 108), ("dr", 117, 120), ("nib", 121, 112),
    # the far flank
    ("dr", 239, 86), ("dr", 245, 104), ("dr", 247, 134),
)
TUFTS = ((37, 1), (44, 1), (45, 2), (52, 1), (58, 1), (59, 2), (61, 1), (68, 1), (77, 2), (78, 1), (86, 1), (91, 1), (92, 2),
         (94, 1), (103, 1), (112, 1), (113, 2), (121, 1), (128, 2), (129, 1), (137, 1), (146, 1), (147, 2), (149, 1), (158, 1),
         (167, 2), (168, 1), (178, 1), (186, 1), (187, 2), (197, 1), (205, 1), (206, 1), (215, 1), (221, 2))
# hanging locks of grass over the earth, one digit a column from x 33
FRINGE = "23411200135320112463100121001354210001132100245310011024632012001342100123352100"
# the bank's blades at the earth's foot, rows above BANK, one digit a column from x 3
FOOTING = "0120213201420314565345434232312102310121320121001210120132012100000000000000000000000001210132012101321012101320121342325434564565"
FLOWERS = ((34, 88, "yc"), (37, 91, "cy"), (61, 70, "cyc"), (90, 76, "yc"), (93, 79, "c"), (127, 84, "cy"), (16, 121, "yc"),
           (119, 113, "cy"), (14, 137, "c"))


def turf(c, m, e, winter):
    from PIL import Image, ImageDraw

    z = np.full((H, W), 3)
    for x in range(W):
        f = int(BLADES[x - 30]) if 30 <= x < 30 + len(BLADES) else 0
        z[: max(0, int(round(along(LIGHT, x))) + f), x] = 4
    for y in range(100, 158):  # down the flank the limit steps row by row
        xb = int(round(along(((100, 34), (108, 31), (126, 25), (144, 18), (158, 13)), y))) + STEPS[(y - 100) // 2] // 3
        z[y, :xb], z[y, xb:60] = 4, 3
    im = Image.new("1", (W, H))
    for poly in DARK:
        ImageDraw.Draw(im).polygon(poly, fill=1)
    z[np.array(im)] = 2
    for x0, y0, v, rows in POOLS:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    z[y0 + dy, x0 + dx] = v
                elif ch == "-":
                    z[y0 + dy, x0 + dx] = 2  # a clump stands over its own broken shade
    grass = m & ~e
    for y, x in zip(*np.nonzero(grass)):
        s = z[y, x]
        if y - h.TOPS[x] == 0 and x < 190:
            s = 5
        if y >= h.BANK + 2:
            s = 2
        z[y, x] = s
        c.put(x, y, "leaf", s)
    for kind, x0, y0 in CLUMPS:
        rows = KINDS[kind]
        b = z[min(H - 1, y0 + len(rows) // 2), x0 + len(rows[0]) // 2]
        b = min(4, max(2, b))
        stamp(c, x0, y0, rows, {"h": ("leaf", b + 1), "s": ("leaf", max(2, b - 1))},
              lambda x, y: 0 <= x < W and grass[y, x] and y < h.BANK + 2)
    for k, ch in enumerate(FRINGE):
        x = 33 + k
        y0 = h.lip_of(x)
        for j in range(int(ch)):
            if e[y0 + j, x]:
                c.put(x, y0 + j, "leaf", 2 if j == int(ch) - 1 else 3)
    for k, ch in enumerate(FOOTING):
        x = 3 + k
        for y in range(h.BANK + 1 - int(ch), h.BANK + 2):
            if m[y, x] and x < 131:
                c.put(x, y, "leaf", 3 if y < h.BANK else 2)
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


def earth(c, e, fn, winter):
    for y, x in zip(*np.nonzero(e)):
        k = y - h.lip_of(x)
        s = 3
        x -= STEPS[y - 100]
        if x > along(((104, 99), (124, 98), (156, 104)), y):
            s = 2  # the side away from the light
        if x < along(((104, 38), (120, 36), (138, 30), (156, 36)), y):
            s = 4
        x += STEPS[y - 100]
        if k < 5 + (x * 3 % 7 in (1, 2)):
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
    for k in range(13):  # a corner brace from the post to the plate, gently bowed
        y = 132 - k
        x = 178 + k + (1 if 3 < k < 10 else 0)
        for j, s in enumerate((5, 3, 3, 1)):
            if x + j < 198:
                c.put(x + j, y, "siding", s)


COW_HEAD = (".o........o.",
            ".ho......oh.",
            "..hhbbbbhh..",
            "eeBBbwwbbbee",
            ".eBBbwwbbbd.",
            "..BBbwwbbb..",
            "..BkbwwbkB..",
            "..BBbwwbbb..",
            "...BbwwbB...",
            "..qppppppq..",
            ".ppnppppnpq.",
            ".qppppppppq.",
            "..qqqqqqqq..")
COWC = {"o": ("limewash", 3), "h": ("limewash", 5), "w": ("cream", 4), "e": ("soil", 3), "d": ("soil", 2), "B": ("soil", 4),
        "b": ("soil", 3), "k": ("void", 0), "p": ("skin", 4), "q": ("skin", 3), "n": ("skin", 1)}
COW_BODY = {127: (151, 166), 128: (149, 168), 129: (148, 169), 144: (148, 169), 145: (149, 168), 146: (151, 167), 147: (154, 165)}
PATCHES = ((149, 127, ("..BBBBBB..", ".BBBBBBBB.", "BBBBBBBBB.", "BBBBBBBBBB", "bbbbbbbbbb", "bbbbbbbbbb", "bbbbbbbbbb", "bbbbbbbbb.",
                       "bbbbbbbb..", ".bbbbbb...", "..bbb.....")),
           (161, 131, ("...bbb..", ".bbbbbb.", "bbbbbbb.", "bbbbbbbb", "bbbbbbbb", "bbbbbbbb", ".bbbbbbb", ".bbbbbb.", "..bbbb..", "...bb...")))


def cow(c):
    for lx, s, w in ((152, 1, 2), (164, 1, 2), (148, 3, 3), (166, 3, 3)):  # far legs first, then near
        c.rect(lx, 144, lx + w - 1, 155, "cream", s)
        if w == 3:
            c.rect(lx + 2, 146, lx + 2, 155, "cream", 2)
        c.rect(lx, 155, lx + w - 1, 156, "bark", 1)
    for y in range(127, 148):
        a, b = COW_BODY.get(y, (147, 170))
        for x in range(a, b + 1):
            s = 4 if y < 133 and x < 167 else 3 if y < 142 and x < 169 else 2
            c.put(x, y, "cream", s)
    for x0, y0, rows in PATCHES:
        stamp(c, x0, y0, rows, COWC)
    for y in range(130, 144):  # the tail hangs down the rump
        c.put(171 if y > 131 else 170, y, "cream", 2)
    c.rect(170, 143, 171, 147, "soil", 2)
    for y in range(130, 140):  # the head's shade on the neck
        for x in (150, 151, 152):
            if x - 150 < (3 if y > 136 else 2) and c.ramp_at(x, y) in ("soil", "cream"):
                h.step(c, x, y, -1)
    stamp(c, 140, 126, COW_HEAD, COWC)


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


def stall(c, winter):
    b0, b1 = h.BAYS[0]
    cow(c)
    stamp(c, b0, 156, FLOOR, HAYC)
    c.rect(b0, 158, b1, 158, "thatch", 3)
    for y0 in (143, 151):  # the rail, as before
        for k, s in enumerate((5, 3, 1)):
            c.rect(b0, y0 + k, b1, y0 + k, "siding", s)
    c.rect(154, 141, 156, h.FOOT, "siding", 3)
    c.rect(154, 141, 154, h.FOOT, "siding", 5)
    c.rect(156, 142, 156, h.FOOT, "siding", 1)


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
        for y, x in zip(*np.nonzero(a)):
            if px.RAMP_OF[a[y, x]] == "wool":
                c.put(x, y, "lawn", 0 if px.STEP_OF[a[y, x]] == 4 else 1)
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
    for part in (turf, earth, thatch, gable, frame, cow, hay_bay, stall, trough, hill_snow, roof_snow):
        setattr(h, part.__name__, part)
    for name, winter in (("farmstead.png", False), ("farmstead-winter.png", True)):
        px.write_indexed(finish(h.build(winter), winter), os.path.join(HERE, name))
        print("wrote", name)
    overlays()


if __name__ == "__main__":
    main()

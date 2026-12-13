"""FA1 (note 130, "Art plan: human country set"): seats, the farmhouse table, the writing desk
and the oak bed, the first pieces of the human country furniture set.

Seed for the shape pass: one character per pixel in each GRID, each KEY maps a character to a
(ramp, step) of the home palette, '.' is index 0. Grids are bottom aligned in their picture, so
the last row is the bottom edge of the footprint. FROZEN since the FA1b shape pass: the PNGs are
the source (art-source/README.md, "Who does what"), edited by hand with px; this script refuses
to overwrite an existing PNG unless given `--force`.

Materials (ruling 5): oak on `siding` (scrubbed pale on the table top), rush on `thatch`, wool
blanket in madder red on `fruit` with a woad stripe on `azure`, cream pillow and sheet on
`cream`, a glazed brown inkpot on `hair`, iron fittings on `silver`. Outline `timber` 0.
Light from the top left. Turns: 0 faces down, 1 faces left, 2 faces up (seen from behind);
turn 3 is 1 mirrored in the game.

    python3 art-source/furniture/human/hand_fa1.py [--review] [--force]

`--review` renders `art-source/build/review/fa1-seats.png` from the PNGs on disk: a furnished
plank floor at 1x with a human and a Brimmer, a 4x crop of the table set, and every picture at
4x, each standing sprite on the game's ground shadow. `--force` redraws the seed over the
hand edited PNGs (do not, unless the shape pass is to be thrown away).
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "placed-machines", "redraw"))
import draw_machines_tall as dt  # noqa: E402
import review_shadow as rs  # noqa: E402

px = dt.px
REVIEW = os.path.join(ROOT, "art-source", "build", "review", "fa1-seats.png")

OAK = {
    "O": ("timber", 0),   # outline, warm dark
    "D": ("timber", 1),   # deepest shadow, undersides
    "d": ("siding", 1),   # dark oak, form shadow
    "s": ("siding", 2),   # shade, plank seams, grain
    "b": ("siding", 3),   # oak base
    "l": ("siding", 4),   # lit oak
    "h": ("siding", 5),   # highlight
    "w": ("siding", 6),   # scrubbed pale, the brightest top
    "K": ("silver", 4),   # iron knob, lit
    "k": ("silver", 2),   # iron knob
}
RUSH = dict(OAK, **{
    "Q": ("thatch", 2),   # the weave's seams, the deepest gaps
    "q": ("thatch", 3),   # rush in shade
    "r": ("thatch", 5),   # rush base
    "R": ("thatch", 6),   # rush lit
    "T": ("thatch", 7),   # rush highlight
})
DESK = dict(OAK, **{
    "P": ("cream", 4),    # paper, quill, lit
    "p": ("cream", 3),    # paper in shade
    "i": ("timber", 1),   # ink lines
    "u": ("hair", 1),     # glazed pot, shade
    "U": ("hair", 2),     # glazed pot
    "W": ("hair", 4),     # glaze glint
})
BED = dict(OAK, **{
    "E": ("cream", 4),    # pillow, sheet, lit
    "e": ("cream", 3),    # pillow, sheet
    "c": ("cream", 2),    # sheet in shade
    "C": ("cream", 1),    # deep crease
    "X": ("fruit", 3),    # madder wool, lit
    "x": ("fruit", 2),    # madder wool base
    "z": ("fruit", 1),    # madder wool, folds and shade
    "Z": ("fruit", 0),    # madder wool, the deepest hem
    "V": ("azure", 2),    # woad stripe, lit
    "v": ("azure", 1),    # woad stripe
})

# ---------------------------------------------------------------- chairs (16x32)

RUSH_0 = [  # ladder back, two arched slats, woven rush seat (four triangles), facing down
    "..OO........OO..",  # 6 finials
    ".OhlO......ObsO.",  # 7
    ".OhlOOOOOOOObsO.",  # 8 top slat
    ".OhlhhhllllbbsO.",  # 9
    ".Ohl"+"lbbbbbss"+"bsO.",  # 10
    ".OhlOOOOOOOObsO.",  # 11
    ".OhlO......ObsO.",  # 12
    ".OlbO......ObdO.",  # 13 grain
    ".OhlOOOOOOOObsO.",  # 14 second slat
    ".Ohl"+"hhllllls"+"bsO.",  # 15
    ".Ohl"+"lbbbbbsd"+"bsO.",  # 16
    ".OhlOOOOOOOObsO.",  # 17
    ".OhlO......ObsO.",  # 18
    ".OhlOOOOOOOObsO.",  # 19 seat's back rail
    ".ORQrrrrrrrrQqO.",  # 20 rush: back triangle, cords across
    ".ORrRQqqqqQqrqO.",  # 21
    ".ORrRrRQQqrqrqO.",  # 22 the four seams meet
    ".ORrRQrRRrQqrqO.",  # 23
    ".ORQrRRrrRRrQqO.",  # 24 front triangle
    ".OhlqQqQqQqQbsO.",  # 25 rush wrapped over the front rail
    ".OhlOOOOOOOObsO.",  # 26
    ".OhlO......ObsO.",  # 27
    ".OhlOOOOOOOObsO.",  # 28 front stretcher
    ".OhllbbbbbsdbsO.",  # 29
    ".OlsOOOOOOOObdO.",  # 30
    ".OOOO......OOOO.",  # 31
]

OAK_0 = [  # plain: square posts, one solid back board with a seam, a two board seat
    ".OOOOOOOOOOOOOO.",  # 7 crest
    ".OhhhhllllllbsO.",  # 8
    ".OlbbsbbslbbsdO.",  # 9 a seam between two boards
    ".OlbbsbbslbbsdO.",  # 10 grain runs down the boards
    ".OlbbbbbslbsbdO.",  # 11
    ".OlbbbbbslbsbdO.",  # 12
    ".OlbsbbbslbsbdO.",  # 13
    ".OsssssssdsssdO.",  # 14
    ".OOOOOOOOOOOOOO.",  # 15
    ".OhlO......ObsO.",  # 16
    ".OhlO......ObsO.",  # 17
    ".OhlOOOOOOOObsO.",  # 18
    ".OhhhhllllllbsO.",  # 19 seat boards across, lit top left
    ".OhlllllbbbbbsO.",  # 20
    ".OssssssssssddO.",  # 21 the seam
    ".OlllbbbbsbbbsO.",  # 22
    ".OlbbbbbbbbbssO.",  # 23
    ".OsssssssssdddO.",  # 24 the seat's front edge
    ".OOOOOOOOOOOOOO.",  # 25
    ".OhlO......ObsO.",  # 26
    ".OhlO......ObsO.",  # 27
    ".OhlOOOOOOOObsO.",  # 28 stretcher
    ".OhlssssssddbsO.",  # 29
    ".OlsOOOOOOOObdO.",  # 30
    ".OOOO......OOOO.",  # 31
]

RUSH_1 = [  # facing left: the ladder back seen edge on at the right, the near post in front
    "...........OO...",  # 7 far finial
    "..........OhbO..",  # 8
    "..........OlsO..",  # 9
    "..........OhlO..",  # 10 a slat's edge
    "..........OlbO..",  # 11
    ".........OOsdO..",  # 12
    ".........OhlsO..",  # 13 the near post's finial in front
    ".........OhlsO..",  # 14
    ".........OhhlO..",  # 15 a slat's edge
    ".........OlbsO..",  # 16
    ".........OssdO..",  # 17
    ".........OhlsO..",  # 18
    "..OOOOOOOOhlsO..",  # 19 seat's far rail
    "..ORQrrrQqhlsO..",  # 20 rush
    "..ORRQrQqqhlsO..",  # 21
    "..ORrRQqrqhlsO..",  # 22
    "..ORRQrQqqhlsO..",  # 23
    "..ORQRRrQqhlsO..",  # 24
    "..OqQqQqQqblsO..",  # 25 the wrap on the near rail
    "..OOOOOOOOOlsO..",  # 26
    "..OhlO....OlsO..",  # 27
    "..OhlOOOOOOlsO..",  # 28 stretcher
    "..OhlbbbssOlsO..",  # 29
    "..OlsOOOOOOsdO..",  # 30
    "..OOOO....OOOO..",  # 31
]

OAK_1 = [  # facing left: the board back edge on at the right, the seat's boards run across
    "..........OOOO..",  # 7
    "..........OhsO..",  # 8
    "..........OlsO..",  # 9
    "..........OlsO..",  # 10
    "..........OlbO..",  # 11
    "..........OlsO..",  # 12
    "..........OlsO..",  # 13
    "..........OssO..",  # 14
    "..........OOOO..",  # 15
    "..........OlsO..",  # 16
    "..........OlsO..",  # 17
    "..OOOOOOOOOlsO..",  # 18
    "..OhhlsllbOlsO..",  # 19 seat, a seam down the middle
    "..OhllslbbOlsO..",  # 20
    "..OllbsbbbOlsO..",  # 21
    "..OlbbsbbsOlsO..",  # 22
    "..ObbbdbssOlsO..",  # 23
    "..OsssdsddOlsO..",  # 24 the near edge
    "..OOOOOOOOOlsO..",  # 25
    "..OhlO....OlsO..",  # 26
    "..OhlO....OlsO..",  # 27
    "..OhlOOOOOOlsO..",  # 28
    "..OhlsssddOlsO..",  # 29
    "..OlsOOOOOOsdO..",  # 30
    "..OOOO....OOOO..",  # 31
]

RUSH_2 = [  # facing up, seen from behind: the slats' backs, the rush seat between them
    "..OO........OO..",  # 11
    ".OhlO......ObsO.",  # 12
    ".OhlOOOOOOOObsO.",  # 13 top slat's back
    ".OhlhhllllsbbsO.",  # 14
    ".OhlbbbbbsddbsO.",  # 15
    ".OhlOOOOOOOObsO.",  # 16
    ".OhlORrRrqqObsO.",  # 17 the seat seen between the slats
    ".OhlOrRrqqQObsO.",  # 18
    ".OhlOOOOOOOObsO.",  # 19 second slat
    ".OhlhllllssbbsO.",  # 20
    ".OhlbbbbsddDbsO.",  # 21
    ".OhlOOOOOOOObsO.",  # 22
    ".OhlqQqQqQqQbsO.",  # 23 the rush wrapped over the back rail
    ".OhlOOOOOOOObsO.",  # 24
    ".OhlO......ObsO.",  # 25
    ".OhlO......ObsO.",  # 26
    ".OhlOOOOOOOObsO.",  # 27 stretcher
    ".OhllbbbbbsdbsO.",  # 28
    ".OhlOOOOOOOObsO.",  # 29
    ".OlsO......ObdO.",  # 30
    ".OOOO......OOOO.",  # 31
]

OAK_2 = [  # facing up: the plain back board's back, the seat's edge under it
    ".OOOOOOOOOOOOOO.",  # 11
    ".OhhhhlllllbsdO.",  # 12
    ".OlbbsbbslbbsdO.",  # 13
    ".OlbbsbbslbbsdO.",  # 14
    ".OlbbsbbslbsbdO.",  # 15
    ".OlbbbbbslbsbdO.",  # 16
    ".OlbbbbbslbsbdO.",  # 17
    ".OlbsbbbslbbbdO.",  # 18
    ".OsssssssdsssdO.",  # 19
    ".OOOOOOOOOOOOOO.",  # 20
    ".OhlOhllllbObsO.",  # 21 the seat's top between the posts
    ".OhlOssssddObsO.",  # 22 its back edge
    ".OhlOOOOOOOObsO.",  # 23
    ".OhlO......ObsO.",  # 24
    ".OhlO......ObsO.",  # 25
    ".OhlO......ObsO.",  # 26
    ".OhlOOOOOOOObsO.",  # 27 stretcher
    ".OhlssssssddbsO.",  # 28
    ".OhlOOOOOOOObsO.",  # 29
    ".OlsO......ObdO.",  # 30
    ".OOOO......OOOO.",  # 31
]

STOOL_0 = [  # low, round top with a growth ring, three splayed legs
    "....OOOOOOOO....",  # 21
    "..OOhhhllllbOO..",  # 22
    ".OhhhllllbbbsdO.",  # 23
    ".OhlsbbbbbsbsdO.",  # 24 a growth ring
    ".OlbbsssssbsddO.",  # 25
    "..OsbbbbbbbsdO..",  # 26
    "..OOssssssddOO..",  # 27 the rim's face
    "...OOOOOOOOOO...",  # 28
    "...OlO.OdO.OsO..",  # 29 two front legs, the back leg in the middle
    "..OlO..OO...OsO.",  # 30
    "..OOO.......OOO.",  # 31
]


# ---------------------------------------------------------------- tops

def planks_h(width, rows, seams, light, streaks):
    """A plank top, planks across: `seams` rows are plank joins, `light` the lit width from the
    left, `streaks` (row, x0, x1, ch) grain marks. Returns `rows` strings of `width`."""
    out = []
    for y in range(rows):
        r = []
        for x in range(width):
            if y in seams:
                r.append("d" if (x * 7 + y * 3) % 11 == 0 else "s")
            elif x < light // 3:
                r.append("w" if y in [s + 1 for s in [-1] + list(seams)] else "h")
            elif x < light:
                r.append("h")
            elif x < width - 3:
                r.append("l")
            else:
                r.append("b" if x < width - 1 else "s")
        out.append(r)
    for y, x0, x1, ch in streaks:
        for x in range(x0, x1):
            out[y][x] = ch
    return ["".join(r) for r in out]


def planks_v(width, rows, plank, streaks):
    """A plank top, planks running away from the eye: a seam every `plank` columns."""
    out = []
    for y in range(rows):
        r = []
        for x in range(width):
            if x % plank == plank - 1 and x < width - 1:
                r.append("d" if (y * 5 + x) % 13 == 0 else "s")
            elif x < width * 0.3:
                r.append("w" if y < 2 else "h")
            elif x < width * 0.8:
                r.append("l")
            else:
                r.append("b" if x < width - 1 else "s")
        out.append(r)
    for y, x0, x1, ch in streaks:
        for x in range(x0, x1):
            out[y][x] = ch
    return ["".join(r) for r in out]


def vstreaks(spec):
    """(x, y0, y1, ch) vertical marks as row-wise streaks."""
    return [(y, x, x + 1, ch) for x, y0, y1, ch in spec for y in range(y0, y1)]


def framed(rows, left=".O", right="O."):
    return [left + r + right for r in rows]


# ---------------------------------------------------------------- farmhouse table (32x48)

TOP_0 = planks_h(30, 23, seams=[5, 11, 17], light=12, streaks=[
    (1, 4, 8, "b"), (2, 16, 24, "b"), (3, 9, 13, "l"), (4, 23, 27, "b"),
    (7, 5, 9, "l"), (8, 18, 22, "b"), (9, 10, 15, "b"), (10, 24, 28, "b"),
    (13, 3, 6, "l"), (14, 10, 12, "s"), (14, 12, 13, "b"), (15, 9, 14, "b"),
    (15, 20, 26, "b"), (13, 21, 23, "b"),
    (19, 6, 11, "l"), (20, 14, 20, "b"), (21, 22, 27, "b"), (22, 3, 7, "l"),
])
TABLE_0 = (
    [".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO."]                         # 6
    + framed(TOP_0, "O", "O")                                    # 7-29
    + ["OwwwhhhhhhhhhhhllllllllllllbbbsO",                       # 30 the rounded nose
       "OlllllbbbbbbbbbbbbbbbbbbbbbsssdO",                       # 31 the thick top's face
       "ObbbbbbbbbbbsbbbbbbbbbbbsssdddDO",                       # 32
       "OsssssssssssssssssssssssddddDDDO",                       # 33
       "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",                       # 34
       "...OhlbsO..............ObbsdO...",  # 35 trestle uprights
       "...OhlbsO..............ObbsdO...",
       "...OhlbsOOOOOOOOOOOOOOOObbsdO...",  # 37 the stretcher behind
       "...OhlbsOdssssdssssssdsObbsdO...",
       "...OhbbsOOOOOOOOOOOOOOOObbsdO...",
       "...OhlbsO..............ObssdO...",
       ".OOOhlbsOO............OObbsdOOO.",  # 41 the feet run front to back
       ".OhhhllbsO............OlbbbbsdO.",
       ".OhllllbsO............ObbbbssdO.",
       ".OssssssdO............OsssssddO.",
       ".OsssssddO............OssssdddO.",
       ".OddddDDDO............OdddDDDDO.",
       ".OOOOOOOOO............OOOOOOOOO.",  # 47
       ]
)

TOP_1 = planks_v(30, 23, 6, vstreaks([
    (2, 3, 8, "b"), (8, 6, 13, "b"), (14, 2, 6, "b"), (15, 15, 21, "b"),
    (20, 9, 15, "b"), (21, 9, 10, "s"), (26, 4, 12, "b"), (25, 17, 22, "b"),
    (3, 14, 18, "l"), (9, 18, 22, "h"),
]))
TABLE_1 = (
    [".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO."]                         # 6
    + framed(TOP_1, "O", "O")                                    # 7-29
    + ["OwwwhhhhhhhhhhhllllllllllllbbbsO",                       # 30
       "OlllllbbbbbbbbbbbbbbbbbbbbbsssdO",                       # 31
       "ObbbbbbbbbbbsbbbbbbbbbbbsssdddDO",                       # 32
       "OsssssssssssssssssssssssddddDDDO",                       # 33
       "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",                       # 34
       "............OhllbbsO............",                       # 35 the near trestle's upright
       "............OhllbbsO............",                       # 36
       "............OhlbbbsO............",                       # 37
       "............OhllbsdO............",                       # 38
       "............OhllbbsO............",                       # 39
       "............OhlbbbsO............",                       # 40
       "....OOOOOOOOOhllbbsOOOOOOOOO....",                       # 41 its foot, across
       "....OhhhhhhhhllllllllbbbbssO....",                       # 42
       "....OhlllllllllllllbbbbsssdO....",                       # 43
       "....OssssssssssssssssssddddO....",                       # 44
       "....OsssssddddddddddddddDDDO....",                       # 45
       "....OddddddddddddddddDDDDDDO....",                       # 46
       "....OOOOOOOOOOOOOOOOOOOOOOOO....",                       # 47
       ]
)

# ---------------------------------------------------------------- writing desk

DTOP_0 = planks_h(28, 11, seams=[5], light=10, streaks=[
    (1, 3, 7, "b"), (2, 14, 20, "b"), (3, 22, 25, "b"), (7, 5, 9, "l"), (8, 12, 17, "b"),
    (9, 20, 24, "b"),
])
DESK_0 = (
    [".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO."]                         # 4
    + framed(DTOP_0)                                             # 5-15
    + [".OwwhhhhhhhhhhllllllllllllbbbsO.",  # 16 nose
       ".OssssssssOOOOOOOOOOOOssssssddO.",  # 17 apron, the drawer
       ".OlbbbbbbbOhhllllllbsObbbbbsddO.",
       ".OlbbsbbbbOhllllKkllsObbbbsdddO.",  # 19 the iron knob
       ".ObbbbbbbsOssssssssddObbbsddddO.",
       ".OssssssssOOOOOOOOOOOOssssddddO.",
       ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",                       # 22
       "..OhlO....................ObsO..",                       # 23 legs
       "..OhlO....................ObsO..",
       "..OhlO....................ObsO..",
       "..OhlO....................ObsO..",
       "..OhlO....................ObsO..",
       "..OhbO....................ObsO..",
       "..OhlO....................ObdO..",
       "..OlsO....................OsdO..",
       "..OOOO....................OOOO..",                       # 31
       ]
)

DTOP_1 = planks_v(12, 29, 6, vstreaks([(2, 4, 12, "b"), (8, 14, 22, "b"), (3, 20, 26, "l"),
                                       (9, 3, 8, "b")]))
DESK_1 = (
    [".OOOOOOOOOOOOOO."]                                         # 2
    + framed(DTOP_1)                                             # 3-31
    + [".OwwhhhhllllbsO.",                                       # 32 nose
       ".OsOOOOOOOOOsdO.",                                       # 33 a small drawer at the end
       ".OsOhlKkllsOsdO.",                                       # 34
       ".OsOsssssdsOsdO.",                                       # 35
       ".OsOOOOOOOOOsdO.",                                       # 36
       ".OssssssssssddO.",                                       # 37
       ".OOOOOOOOOOOOOO.",                                       # 38
       ".OhlO......ObsO.",                                       # 39 legs
       ".OhlO......ObsO.",
       ".OhlO......ObsO.",
       ".OhlO......ObsO.",
       ".OhbO......ObsO.",
       ".OhlO......ObsO.",
       ".OhlO......ObdO.",
       ".OlsO......OsdO.",
       ".OOOO......OOOO.",                                       # 47
       ]
)

INKPOT = [  # glazed brown pot, a cream quill leaning back to the right
    "......O",
    ".....PO",
    "....PpO",
    "...PpO.",
    ".OOPOO.",
    "OUWuuuO",
    "OUUuuuO",
    "OuuuuuO",
    ".OOOOO.",
]
PAPER = [  # a written sheet, lying flat
    "PPPPPPPPp",
    "PiiiiPiiP",
    "PPPPPPPPp",
    "PiiiPiiPp",
    "PPPPPPPPp",
    "ppppppppp",
]


def overlay(grid, part, x, y):
    g = [list(r) for r in grid]
    for j, row in enumerate(part):
        for i, ch in enumerate(row):
            if ch != ".":
                g[y + j][x + i] = ch
    return ["".join(r) for r in g]


DESK_0 = overlay(overlay(DESK_0, PAPER, 6, 5), INKPOT, 21, 1)
DESK_1 = overlay(overlay(DESK_1, PAPER[:5], 3, 16), INKPOT, 5, 2)

# ---------------------------------------------------------------- oak bed (32x48)


def bedrow(mid, c4="O", c27="O"):
    """Rows between the head posts / side rails: cols 0-3 left post, 4, 5-26 mid, 27, 28-31."""
    assert len(mid) == 22, (len(mid), mid)
    return ".Ohl" + c4 + mid + c27 + "bsO."


BED_0 = (
    ["..OO........................OO.."]                         # 3 knobs
    + [bedrow(".".ljust(22, "."), "O", "O")]                     # 4
    + [bedrow("......OOOOOOOOOO......")]                         # 5 the arched headboard
    + [bedrow("...OOOhhhhhlllllOOO...")]                         # 6
    + [bedrow("OOOhhhhhhllllllllbbOOO")]                         # 7
    + [bedrow(m) for m in [
        "hhhllshllllsllllbslbbs",                                # 8 boards
        "hllllsllllbslllbbsbbss",
        "hllblslllblslllbbsbbsd",
        "hllllsllllbsllbbbsbbsd",
        "llllbslbllbsllllbsbssd",
        "ssssssssssssssssssssdd",                                # 13
    ]]
    + [bedrow("O" * 22)]                                         # 14
    + [bedrow(m, "c", "c") for m in [
        "OOOOOOOOOOOOOOOOOOOOOO",                                # 15 pillow
        "OEEEEEEEEEEeeeeeeeeecO",
        "OEEEEEEEEeeeeeeeeeeccO",
        "OEEEEEeeeccceeeeeeccCO",                                # 18 a dent
        "OeeeeeeeeeeeeeeeecccCO",
        "OOOOOOOOOOOOOOOOOOOOOO",                                # 20
        "EEEEEEEEEEEeeeeeeeeecc",                                # 21 the sheet turned down
        "cccccccccccccccccccCCC",                                # 22
    ]]
    + [bedrow(m, "z", "Z") for m in [
        "XXXXXXXXXXXXxxxxxxxxxz",                                # 23 madder wool
        "XXXXXXXXXXxxxxxxxxxxzz",
        "XXXXXXxxxxxxzxxxxxxxzz",
        "XXXXxxxxxxxzzxxxxxxxzz",                                # a fold
        "XXXxxxxxxxzzxxxxxxxxzz",
        "XXxxxxxxxxzxxxxxxxxxzz",
        "XXxxxxxxxxxxxxxxxxxxzz",
        "Xxxxxxxxxxxxxxxxxxxxzz",
        "EEEEEEEEEEEEEeeeeeeecc",                                # 31 cream and woad stripes
        "VVVVVVVVVVVVVvvvvvvvvv",
        "EEEEEEEEEEEEEeeeeeeecc",
        "Xxxxxxxxxxxxxxxxxxxxzz",
        "Xxxxxxxxxxxxxxxxxxxxzz",
        "xxxxxxxxxxxxxxxxxxxzzz",                                # 36 the top's front edge
        "zzzzzzzzzzzzzzzzzzzzzZ",                                # 37 hanging over the foot
        "zzzzzzzzzzzzzzzzzzzzZZ",
        "zZzZzZzZzZzZzZzZzZzZZZ",                                # 39 the hem
    ]]
    + [bedrow("O" * 22),                                         # 40 the foot rail
       bedrow("hhhhhhhlllllllllllbbbb", "h", "s"),
       bedrow("ssssssssssssssssssdddd", "s", "d"),
       bedrow("O" * 22),
       bedrow("." * 22), bedrow("." * 22), bedrow("." * 22),
       ".OOOO......................OOOO."]                       # 47
)

# Turned: headboard on the left as a tall edge-on strip, the bed's length across.
HEAD_1 = (["..OO..", ".OhlO."] + [".Ohls" + "O"] * 7 + [".OhhsO"] + [".Ohls" + "O"] * 13
          + [".OhhsO"] + [".Ohls" + "O"] * 13 + [".OlsdO", ".OOOOO"])  # 3-47


def bed1_mid(y):
    """Cols 6-31 (26) of BED_1 at picture row y."""
    if y < 11:
        return "." * 26
    if y == 11:
        return "O" * 25 + "."
    if 12 <= y <= 35:
        if y in (13, 33):
            pil = "OOOOOc"
        elif 14 <= y <= 32:
            pil = "OEEeOc" if y < 22 else ("OEeeOc" if y < 29 else "OeecOc")
            if y == 23:
                pil = "OecCOc"
        else:
            pil = "cccccc"
        sheet = "EEc" if y < 30 else "Eec"
        k = y - 12
        wool = list("XXXXXXXXXxEVExzz" if k < 6 else "XxxxxxxxxxeveXzz")
        if k >= 6 and k - 2 < 9 and 0 <= 8 - (k - 6) < 9:
            wool[8 - (k - 6)] = "z"  # a fold running down to the left
        if k > 18:
            wool[:9] = list("xxxxxxxxx")
        return pil + sheet + "".join(wool) + "O"
    if 36 <= y <= 38:
        return ("cccccc" "ccC" + "zzzzzzzzzzeveZZZ") + "O" if y < 38 else \
               ("CCCCCC" "CCC" + "zZzZzZzZzZvvvZZZ") + "O"
    if y == 39:
        return "O" * 26
    if y == 40:
        return "hhhhhhhlllllllllllbbbbsssO"
    if y == 41:
        return "sssssssssssssssssssddddddO"
    if y == 42:
        return "O" * 26
    if y < 47:
        return "OhlO" + "." * 17 + "ObsO."
    return "OOOO" + "." * 17 + "OOOO."


BED_1 = [h + bed1_mid(y) for y, h in zip(range(3, 48), HEAD_1)]

PIECES = {
    "rush-chair-0": (RUSH_0, RUSH, 16, 32),
    "rush-chair-1": (RUSH_1, RUSH, 16, 32),
    "rush-chair-2": (RUSH_2, RUSH, 16, 32),
    "oak-chair-0": (OAK_0, OAK, 16, 32),
    "oak-chair-1": (OAK_1, OAK, 16, 32),
    "oak-chair-2": (OAK_2, OAK, 16, 32),
    "wooden-stool-0": (STOOL_0, OAK, 16, 32),
    "farmhouse-table-0": (TABLE_0, OAK, 32, 48),
    "farmhouse-table-1": (TABLE_1, OAK, 32, 48),
    "writing-desk-0": (DESK_0, DESK, 32, 32),
    "writing-desk-1": (DESK_1, DESK, 16, 48),
    "oak-bed-0": (BED_0, BED, 32, 48),
    "oak-bed-1": (BED_1, BED, 32, 48),
}


def build(rows, key, w, h):
    """The grid, bottom aligned in a w x h picture."""
    assert len(rows) <= h, len(rows)
    grid = ["." * w] * (h - len(rows)) + rows
    a = np.zeros((h, w), np.uint8)
    for y, row in enumerate(grid):
        assert len(row) == w, (y, len(row), row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = dt.I(*key[ch])
    return a


# ---------------------------------------------------------------- review

def rgba(a):
    return Image.fromarray(px.to_rgba(a, px.variant_palette("home")), "RGBA")


def figure(people):
    out = Image.new("RGBA", (16, 36))
    for name in ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                 "hair-short-front"]:
        im = Image.open(os.path.join(ROOT, "art", "people", people,
                                     f"people-{people}-{name}.png")).convert("RGBA")
        out.alpha_composite(im.crop((0, 0, 16, 36)))
    return out


def floor(w, h):
    """A plain plank floor, boards across, 16 px tiles (review only, plain RGB)."""
    im = Image.new("RGBA", (w, h))
    base = [(118, 84, 56), (126, 90, 60), (112, 80, 54)]
    for y in range(h):
        board = y // 8
        for x in range(w):
            c = base[(board + (x + board * 37) // 48) % 3]
            if y % 8 == 7:
                c = (88, 60, 42)
            elif (x + board * 37) % 48 == 0:
                c = (96, 66, 46)
            im.putpixel((x, y), (*c, 255))
    return im


def scene(built):
    """A 14x9 tile room: the table set, desk, bed, stool, a human and a Brimmer."""
    T, top = 16, 40
    W, H = 14 * T, 9 * T
    out = Image.new("RGBA", (W, H + top), (52, 44, 40, 255))
    out.alpha_composite(floor(W, H), (0, top))
    ims = {n: rgba(a) for n, a in built.items()}
    for n in ["rush-chair-1", "oak-chair-1"]:
        ims[n.replace("-1", "-3")] = ims[n].transpose(Image.FLIP_LEFT_RIGHT)
    ims["human"], ims["brimmer"] = figure("human-m"), figure("halfling-m")
    # (name, tile x, tile y of the footprint's bottom row)
    place = [
        ("writing-desk-0", 1, 1), ("oak-chair-2", 2, 2),
        ("rush-chair-0", 5, 2), ("oak-chair-0", 6, 2),
        ("rush-chair-3", 4, 4), ("farmhouse-table-0", 5, 4), ("rush-chair-1", 7, 4),
        ("rush-chair-2", 5, 5), ("oak-chair-2", 6, 5),
        ("oak-bed-0", 10, 2), ("human", 8, 3), ("brimmer", 9, 5),
        ("writing-desk-1", 0, 6), ("oak-chair-3", 1, 5),
        ("farmhouse-table-1", 3, 8), ("wooden-stool-0", 5, 8), ("oak-chair-1", 6, 7),
        ("oak-bed-1", 10, 7), ("wooden-stool-0", 12, 8),
    ]
    place.sort(key=lambda p: p[2])
    for n, tx, ty in place:
        im = ims[n]
        x, ground = tx * T, top + (ty + 1) * T
        if n in ("human", "brimmer"):
            ground += im.height - 1 - im.getbbox()[3] - 2  # feet on the tile's lower middle
            rs.under(out, x + 8, ground, rs.figure_size(), "dirt", 1)
        else:
            rs.under(out, x + im.width // 2, ground, rs.prop_size(im.width), "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    return out


def review(built):
    room = scene(built)
    crop = room.crop((48, 20, 144, 124))
    crop = crop.resize((crop.width * 4, crop.height * 4), Image.NEAREST)
    # every picture at 4x on a light floor colour, on its shadow
    ims = [rgba(a) for a in built.values()]
    k, gap = 4, 8
    strip = Image.new("RGBA", (sum(i.width * k + gap for i in ims) + gap, 52 * k),
                      (150, 118, 86, 255))
    x = gap
    for im in ims:
        ground = strip.height - 4 * k
        rs.under(strip, x + im.width * k // 2, ground, rs.prop_size(im.width), "dirt", k)
        strip.alpha_composite(im.resize((im.width * k, im.height * k), Image.NEAREST),
                              (x, ground - im.height * k))
        x += im.width * k + gap
    room2 = room.resize((room.width * 2, room.height * 2), Image.NEAREST)
    pad = 16
    w = max(room.width + room2.width + crop.width + 4 * pad, strip.width + 2 * pad)
    h = max(room2.height, crop.height) + strip.height + 3 * pad
    out = Image.new("RGBA", (w, h), (60, 60, 60, 255))
    out.alpha_composite(room, (pad, pad))
    out.alpha_composite(room2, (2 * pad + room.width, pad))
    out.alpha_composite(crop, (3 * pad + room.width + room2.width, pad))
    out.alpha_composite(strip, (pad, 2 * pad + max(room2.height, crop.height)))
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)


def main():
    paths = {n: os.path.join(HERE, n + ".png") for n in PIECES}
    frozen = [n for n, p in paths.items() if os.path.exists(p)]
    if frozen and "--force" not in sys.argv:
        print("frozen: the PNGs are the source since the FA1b shape pass; not overwriting",
              len(frozen), "pictures (--force redraws the seed)")
    else:
        for n, (g, k, w, h) in PIECES.items():
            px.write_indexed(build(g, k, w, h), paths[n])
        print("wrote", ", ".join(PIECES))
    if "--review" in sys.argv:
        built = {n: px.read_indexed(p) for n, p in paths.items()}
        review(built)
        print("review", REVIEW)


if __name__ == "__main__":
    main()

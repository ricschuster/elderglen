"""FA2 (note 130, "Art plan: human country set"): rugs, lights, storage, plant, hearth, wall
pieces and Oriel's keepsake of the human country furniture style.

Seed script in the ID5 method: one character per pixel in each GRID, `KEY` maps a character to
a (ramp, step) of the home palette, '.' is index 0. '|' in a row is only a reading aid every 8
pixels and is dropped. Rugs are woven, so their weave and braid are laid by rule over a hand
drawn colour map. Since the FA2b shape pass the PNGs are the source: the script refuses to
overwrite an existing PNG unless given `--force`, and `--review` reads the PNGs on disk.

Materials (note 130): mid oak on `siding`, pale pine on `thatch`, iron on `silver`, brass on
`gold`, brown glaze on `hair`, green glaze on `crop`, whitewash on `limewash`, hearth stone on
`wool`, madder wool on `fruit`, woad wool on `azure`, undyed wool and candles on `cream`.

    python3 art-source/furniture/human/hand_fa2.py [--review] [--force]

`--review` renders `art-source/build/review/fa2-room.png`.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "placed-machines", "redraw"))
import px  # noqa: E402

TOP = {}
for (_r, _s) in px.INDEX_OF:
    TOP[_r] = max(TOP.get(_r, 0), _s)


def I(ramp, step):
    return px.INDEX_OF[(ramp, max(0, min(TOP[ramp], step)))]


KEY = {
    "O": ("timber", 0),                       # the warm dark outline
    "0": ("siding", 1), "1": ("siding", 2), "2": ("siding", 3),   # oak: deep, shadow, shade
    "3": ("siding", 4), "4": ("siding", 5), "5": ("siding", 6),   # oak: base, lit, highlight
    "P": ("thatch", 3), "6": ("thatch", 4), "7": ("thatch", 5),   # pine: knot, shade, base
    "8": ("thatch", 6), "9": ("thatch", 7),                       # pine: lit, highlight
    "k": ("silver", 1), "j": ("silver", 2), "J": ("silver", 3), "K": ("silver", 4),  # iron
    "#": ("stone", 0),                        # soot
    "D": ("gold", 0), "C": ("gold", 1), "B": ("gold", 2), "A": ("gold", 3), "E": ("gold", 4),
    "a": ("hair", 2), "b": ("hair", 3), "c": ("hair", 4), "d": ("hair", 5),   # brown glaze
    "l": ("crop", 1), "e": ("crop", 2), "g": ("crop", 3), "i": ("crop", 4),   # green glaze
    "u": ("cream", 1), "N": ("cream", 2), "m": ("cream", 3), "M": ("cream", 4),  # candle, slip
    "v": ("limewash", 2), "w": ("limewash", 3), "W": ("limewash", 4),          # whitewash
    "x": ("limewash", 5), "X": ("limewash", 6),
    "q": ("wool", 1), "r": ("wool", 2), "s": ("wool", 3), "t": ("wool", 4), "T": ("wool", 5),
    "z": ("azure", 3), "Z": ("azure", 4), "L": ("azure", 1), "H": ("azure", 2),  # sky, woad
    "y": ("fruit", 1), "R": ("fruit", 2), "U": ("fruit", 3),                     # madder
    "o": ("needle", 2), "p": ("needle", 4), "S": ("needle", 6),                  # herbs
    "-": ("lawn", 2), "=": ("lawn", 4), "+": ("lawn", 6),                        # painted hills
    "&": ("wall", 2), "^": ("wall", 3), "h": ("wall", 4), "%": ("wall", 5),      # fire, glow
    "Y": ("bloom", 2), "@": ("gold", 4),
}
FLAME = set("&^h%Y@")  # light, kept bright in the lit review


def rows_of(rows):
    return [r.replace("|", "") for r in rows]


def build(rows, w, h, patch=None, top=False):
    """The grid bottom aligned in a w x h picture (top aligned for wall pieces, whose rows count
    from the picture's top); `patch` {picture row: text} replaces whole rows."""
    rows = rows_of(rows)
    assert len(rows) <= h, (len(rows), h)
    pad = ["." * w] * (h - len(rows))
    grid = rows + pad if top else pad + rows
    for y, t in (patch or {}).items():
        grid[y] = t.replace("|", "")
    a = np.zeros((h, w), np.uint8)
    for y, row in enumerate(grid):
        assert len(row) == w, (y, len(row), row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = I(*KEY[ch])
    return a


def put(rows, small, x0, y0):
    """Stamp a small grid onto a list of rows ('.' skipped)."""
    rows = [list(r) for r in rows_of(rows)]
    for dy, line in enumerate(small):
        for dx, ch in enumerate(line):
            if ch != ".":
                rows[y0 + dy][x0 + dx] = ch
    return ["".join(r) for r in rows]


# ---------------------------------------------------------------- small things on shelves
JUG = [  # brown glazed jug, a C handle on the right
    ".OOOO...",
    "OdddcO..",
    ".OcbaO..",
    "OdccbaOO",
    "OdMcbaO.O",
    "OdccbaOO.",
    "OdcbbaO..",
    ".OcbaO...",
    "..OOO....",
]
BOWL_G = [  # green glazed bowl
    ".OOOOO.",
    "OiellgO",
    "OigggeO",
    ".OgeeO.",
    "..OOO..",
]
BOWLS_M = [  # two cream slipware bowls stacked
    ".OOOOOO.",
    "OMNuuNmO",
    "OMmmmmNO",
    ".OOOOOO.",
    "OMNuuuNmO",
    "OMmmmmmNO",
    ".OmmmmNO.",
    "..OOOOO..",
]
CROCK = [  # brown crock
    "OOOOOOO",
    "OcaaabO",
    "OdccbaO",
    "OMcbbaO",
    "OdcbbaO",
    "OccbaaO",
    ".OOOOO.",
]
PLATE = [  # a green plate stood on its rim
    ".OOOO.",
    "OiggeO",
    "OglleO",
    "OgllеO".replace("е", "e"),
    "OeeelO",
    ".OOOO.",
]
CANDLE = [  # candle in an iron dish (unlit)
    "..u..",
    ".OMO.",
    ".OmO.",
    ".OmO.",
    ".ONO.",
    "OKjkO",
    ".OOO.",
]

# ---------------------------------------------------------------- lights, 16x32
RUSH_LAMP = [
    "................",  # 0
    "................",
    "................",
    "................",
    "................",
    "...u............",  # 5 the rush's charred tip
    "...OMO..........",
    "....OmO...OOO...",  # 7 a candle socket on the counterweight arm
    ".....OmO.OkKjO..",
    "....OKOmOOOJkO..",  # 9 the nip's jaws hold the rush
    "....OKjOmjOkO...",
    ".....OKjjjkO....",
    "......OJkO......",
    "......OJkO......",
    "......OKkO......",
    ".....O4321O.....",  # 15 iron into a turned oak stand
    "......O32O......",
    "......O32O......",
    ".....O45321O....",
    ".....O43321O....",
    "......O21O......",
    "......O32O......",
    "......O32O......",
    "......O32O......",
    "......O21O......",
    ".....O4321O.....",
    "...OOO4321OOO...",
    "..O55444332211O.",  # 27 a round foot, lit top left
    ".O5444333222110O",
    ".O3333222211100O",
    "..O00000000000O.",
    "...OOOOOOOOOOOO.",
]
RUSH_LIT = {
    1: "...%............",
    2: "..%Y%...........",
    3: "..hY@h..........",
    4: "..^@Y^..........",
    5: "...h............",
}

OIL_LAMP = [
    "................",
    "................",
    "......OOOO......",  # 2 the glass chimney
    "......OGFO......",
    "......OGFO......",
    ".....OGGFFO.....",
    ".....OGuFFO.....",
    ".....OGFFkO.....",
    "....OOCBBCOO....",  # 8 the brass collar and font
    "...OAEABBBCO....",
    "..OAEAABBBCDO...",
    "..OABBBBBCCDO...",
    "...OCBBBCCDO....",
    "....OOCDDOO.....",
    "......OCDO......",
    ".....O4321O.....",  # 15 the turned oak pole
    "......O32O......",
    "......O32O......",
    "......O21O......",
    ".....O45321O....",
    ".....O43321O....",
    "......O21O......",
    "......O32O......",
    "......O32O......",
    "......O32O......",
    "......O21O......",
    ".....O4321O.....",
    "...OO44332OO....",
    "..O5444333221O..",
    ".O54433332221O..",
    ".O0000000000O...",
    "..OOOOOOOOOO....",
]
KEY["G"] = ("glass", 3)
KEY["F"] = ("glass", 2)
OIL_LIT = {
    3: "......O%hO......",
    4: "......Oh^O......",
    5: ".....O%hY^O.....",
    6: ".....OhY@hO.....",
    7: ".....O^h^&O.....",
}

WALL_LAMP = [  # an iron sconce: a back plate, a drip pan, a tallow candle (rows from the top)
    "................",
    "................",
    "................",
    "................",
    "....OOOOOOOO....",  # 4 the back plate, lit left
    "...OKJJJjjjkO...",
    "...OJJJujjjkO...",  # 6 the wick
    "...OJJOMOjjkO...",
    "...OJJOMOjkkO...",
    "...OJJOmOjkkO...",
    "....OJOmOjkO....",
    "....OJOmOjkO....",
    "....OJONOkkO....",
    "..OOOOOOOOOOOO..",  # 13 the drip pan
    "..OKKJJJjjjjkO..",
    "...OOjjjjjkOO...",
    ".....OOjkOO.....",
    "......OjkO......",
    ".......OO.......",
]
WALL_LIT = {
    2: ".......%........",
    3: "......%Y%.......",
    4: "....OOhY@hOO....",
    5: "...OKJ^@Y^jkO...",
    6: "...OJJJhjjjkO...",
    7: "...OJJOXOjjkO...",
}

# ---------------------------------------------------------------- storage
SHELF_ROWS = [
    ".OOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOO.",  # 0 (row 3) the top board, its lit top
    "O5555554|44444444|44444443|3333332O",
    "O4444443|33343333|33333332|2222221O",
    "O3332332|22222222|22322222|2112211O",  # front edge, grain
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
    "O43O0000|00000000|00000000|0000O21O",  # 8 shadow under the board
    "O43O0111|11111111|11011111|1110O21O",
    "O43O1111|11101111|11111111|1110O21O",
    "O42O1111|11111111|11111101|1110O21O",
    "O43O1111|11111111|11111111|1110O11O",
    "O43O1101|11111111|11111111|1110O21O",
    "O42O1111|11111111|11110111|1110O21O",
    "O43O1111|11111111|11111111|1110O21O",
    "O43O1111|11111111|11111111|1110O21O",
    "O43O5555|54444444|44444444|3333O21O",  # 17 the middle shelf
    "O43O3332|22222322|22222222|2111O21O",
    "O43OOOOO|OOOOOOOO|OOOOOOOO|OOOOO21O",
    "O42O0000|00000000|00000000|0000O21O",
    "O43O1111|11111111|11011111|1110O21O",
    "O43O1111|10111111|11111111|1110O11O",
    "O43O1111|11111111|11111111|1110O21O",
    "O42O1111|11111111|11111101|1110O21O",
    "O43O1111|11111111|11111111|1110O21O",
    "O43O1111|11111111|11111111|1110O21O",
    "O43O5555|54444444|44444444|3333O21O",  # 28 the bottom board
    "O32O3332|22222222|22232222|2111O21O",
    "O21OOOOO|OOOOOOOO|OOOOOOOO|OOOOO10O",
    "OOOO....|........|........|....OOOO",
]
SHELF = put(SHELF_ROWS, JUG, 5, 8)
SHELF = put(SHELF, BOWL_G, 14, 12)
SHELF = put(SHELF, PLATE, 21, 11)
SHELF = put(SHELF, BOWLS_M, 6, 19)
SHELF = put(SHELF, CROCK, 18, 20)

BOOKS_A = [  # upright books, one leaning; 9 rows on the shelf
    "...........OO..",
    "OOO.OOO...OUyO.",
    "OUyOOHLOOOURyO.",
    "OUyOOHLOgeOUyO.",
    "OMMOOHLOgeOURO.",
    "OUyOOZLOgeOUyO.",
    "OUyOOHLOMMOUyO.",
    "OUyOOHLOgeOUyO.",
    "OOOOOOOOOOOOOO.",
]
BOOKS_B = [  # a stack lying flat
    "OOOOOOOOO.",
    "OUURRRyyO.",
    "OOOOOOOOOO",
    "OMHHHHLLLO",
    "OOOOOOOOOO",
    ".OigggeeO.",
    ".OOOOOOOO.",
]
BOOKS_C = [
    "OOOOOOO.",
    "OgeOdbO.",
    "OgeOdbOO",
    "OiMOdbOyO",
    "OgeOMMORO",
    "OgeOdbOyO",
    "OOOOOOOOO",
]
BOOKSHELF_ROWS = (
    SHELF_ROWS[0:5]
    + SHELF_ROWS[5:16]   # 8..18 first compartment (11 rows)
    + SHELF_ROWS[14:17]  # the shelf
    + SHELF_ROWS[5:16]   # second compartment
    + SHELF_ROWS[14:17]
    + SHELF_ROWS[5:13]   # third compartment (8 rows)
    + SHELF_ROWS[25:29]
)
BOOKSHELF = put(BOOKSHELF_ROWS, BOOKS_A, 5, 8)
BOOKSHELF = put(BOOKSHELF, CANDLE, 21, 9)
BOOKSHELF = put(BOOKSHELF, BOOKS_B, 6, 23)
BOOKSHELF = put(BOOKSHELF, JUG, 18, 21)
BOOKSHELF = put(BOOKSHELF, BOOKS_C, 16, 37)
BOOKSHELF = put(BOOKSHELF, CROCK, 6, 37)

CHEST = [
    ".OOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOO.",  # 0 (row 10) the lid, seen from above
    "O5554555|44444444|44444444|3333332O",
    "O5444444|44434444|43333333|3333322O",
    "O4444444|33333333|33332333|3222222O",
    "O4333333|33333233|32222222|2222221O",
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
    "O3332332|22222222|22222322|2111111O",  # 6 the lid's front edge
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
    "O4333333|33323333|33333332|2222221O",  # 8 front planks
    "O4333233|33333333|33233332|2222221O",
    "O4333333|33333333|33333332|2222211O",
    "O3222222|22222222|22222222|1111110O",
    "O1111111|11111111|11111111|1111100O",
    "O4333333|32333333|33333332|2222221O",
    "O4333333|33333333|32333332|2222221O",
    "O4332333|33333333|33333332|2222211O",
    "O3222222|22222222|22222222|1111110O",
    "O1111111|11111111|11111111|1111100O",
    "O3222222|22222222|22222212|1111110O",
    "O2111111|11111111|11111111|1000000O",
    "OO0OOOOO|OOOOOOOO|OOOOOOOO|OOOOO0OO",
    ".OOO....|........|........|....OOO.",
]
for _x in (5, 25):  # two iron bands over lid and front, rivets lit
    for _y in range(1, 20):
        if CHEST[_y][_x] == "|" or _y in (5, 7):
            continue
    CHEST = [r.replace("|", "") for r in CHEST]
    for _y in range(1, 20):
        if _y in (5, 7):
            continue
        row = list(CHEST[_y])
        row[_x], row[_x + 1] = ("K" if _y % 4 == 2 else "J"), "k"
        CHEST[_y] = "".join(row)
CHEST = put(CHEST, [  # the lock plate and hasp
    "OOOOO",
    "OKJJO",
    "OJkjO",
    "OJOjO",
    "OkjkO",
    "OOOOO",
], 14, 6)

def _door(y, right):
    """One door row, 13 wide: a frame, two raised panels lit top left, grain and a knot."""
    if y in (0, 29):
        return "O" * 13
    if y in (1, 28, 14):
        return "O9" + "8" * 5 + "7" * 4 + "6O"
    if y in (2, 13, 15, 27):
        return "O8" + "O" * 9 + "6O"
    top = y in (3, 16)
    low = y in (12, 26)
    p = list("9888776" if top else ("7666666" if low else "8777776"))
    if not top and not low and (y * 5 + (2 if right else 0)) % 7 == 0:
        p[3] = "6"
    if (y, right) in ((7, False), (21, True)):
        p[2] = "P"
    return "O8O" + "".join(p) + "O6O"


WARDROBE = [
    "..OOOOOO|OOOOOOOO|OOOOOOOO|OOOOOO..",  # 0 (row 3) the cornice, seen from above
    ".O999998|88888888|88888888|877777O.",
    ".O988888|88888888|87777777|777776O.",
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
    "O8888888|87777777|77777777|7766666O",  # 4 the cornice front
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
    ".O987777|77777777|77777777|777776O.",  # 6 the carcass top rail
    ".O877777|77777777|77777777|777776O.",
] + [".O8" + _door(y, False) + _door(y, True) + "6O." for y in range(30)] + [
    ".O877777|77777777|77777777|777776O.",
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",  # the plinth
    "O8777777|77777777|77777777|7766666O",
    "O6666666|66666666|66666666|66PPPPPO",
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
    ".OO.....|........|........|.....OO.",
]
WARDROBE = put(WARDROBE, ["OO", "KO", "jO"], 13, 25)  # iron knobs, one per door
WARDROBE = put(WARDROBE, ["OO", "OK", "Oj"], 17, 25)

# ---------------------------------------------------------------- plant, 16x32
PLANT = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "......p.........",  # 7 rosemary sprigs, needles out, a few pale blue flowers
    "......Sp..z.....",
    "...p..op.pS.....",
    "...Sp.oSpSo..p..",
    "....po.opo.zpS..",
    ".z..Sop.So.oSo..",
    "..p.oSo.oSpo.o..",
    "..Sp.ooppo.ooz..",
    "...Sopo.ooSo.p..",
    "..z.oSpopopoSo..",
    "...pSoooSoopo...",
    "....ooooooooo...",
    "...OOOOOOOOOO...",  # 19 the pot's rim, glaze lit top left
    "..OiiggggeeelO..",
    "..OOOOOOOOOOOO..",
    "...OigggggeelO..",
    "..OigMgggeeellO.",
    "..OiMggggeeellO.",
    "..OigggggeeellO.",
    "..OggggggeeellO.",
    "...OgggeeeellO..",
    "...OgeeeeellOO..",
    "....OeeellllO...",
    "....ObbbaaaaO...",  # 30 the unglazed foot
    ".....OOOOOOO....",
]

# ---------------------------------------------------------------- hearth, 32x48
HEARTH = [
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",  # 0 the chimney breast, whitewash
    "OXXWWWWW|WWWWWWWW|WWWWWWWW|WWWWWWwO",
    "OXWWWWWW|WWWWWWWW|WWWWWWWW|WWWWWWwO",
    "OXWWWWWW|WWWWWWWW|WWWWWWWW|WWWWWwwO",
    "OXWWWWWW|WWWWWWWW|WWWWWWWW|WWWWWwwO",
    "OXWWWWWW|WWWWWWWW|WWWWWWWW|WWWWWWwO",
    "OXWWWWWW|WWWWWWWW|WWWWWWWW|WWWWWwwO",
    "OXWWWWWW|WWWWWWWW|WWWWWWWW|WWWWWwwO",
    "OXWWWWWW|WWWWWWWW|WWWWWWWW|WWWWWWwO",
    "OXWWWWWW|WWWWWWWW|WWWWWWWW|WWWWWwwO",
    "OXWWWWWW|WWWWWWWW|WWWWWWWW|WWWWWwwO",
    "OXWWWWWW|WWWWWWWW|WWWWWWWW|WWWWWWwO",
    "OXWWWWWW|WWWWwWWW|WWWWWWWW|WWWWWwwO",
    "OXWWWWWW|WWWwwWwW|wWwWWWWW|WWWWWwwO",
    "OXWWWWWW|WWwwvwwv|wwwWWWWW|WWWWWwwO",
    "OWWWWWWW|Wwvwvvwv|vwvwwWWW|WWWWwwvO",
    "OvvvvvvW|vvvvvvvv|vvvvvvvv|vvvvvvvO",  # 16 shadow under the beam's lip
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
    "O5554555|55444444|44444443|4443332O",  # 18 the oak lintel beam, adze marks
    "O4444443|44444434|44433444|3333322O",
    "O3323333|33233332|33333233|2222221O",
    "O2222212|22222222|21222222|2111110O",
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
    "OTtttsOO|########|########|OOtsssrO",  # 23 the opening, stone jambs
    "OttssrO#|########|########|#OssrrqO",
    "OtsssrO#|##qq##k#|########|#OtsrrqO",
    "OOOOOOO#|#qrrq#J#|##q####q|#OOOOOOO",
    "OTtttsO#|#q##qqk#|#qrq###r|#OtsssrO",
    "OtssrrO#|##q##kJ#|##q##q##|#OssrrqO",
    "OtsssqO#|######k#|########|#OtsrrqO",
    "OOOOOOO#|##q###J#|##q#qrq#|#OOOOOOO",
    "OTttsrO#|#q#OOOOO|OOOO##q#|#OtssrrO",  # 31 the iron pot on its hook
    "OtssrqO#|#OkjjjjJ|JKjkO###|#OssrrqO",
    "OtssrqO#|#OOOOOOO|OOOOO#q#|#OtsrrqO",
    "OOOOOOO#|#OkjjjJK|KJjkO###|#OOOOOOO",
    "OTtttsO#|#OkjjJKJ|JjjkO###|#OtsssrO",
    "OtssrrO#|##OkjjjJ|jjkO####|#OssrrqO",
    "OtsrrqO#|##qOkkkk|kkOq####|#OtsrrqO",
    "OOOOOOO#|#q##OOOO|OOq#q#q#|#OOOOOOO",
    "OTttsrO#|#OO1OO12|2OO1OO##|#OtssrrO",  # 39 logs on the hearth
    "OtssrqO#|O3221O33|21O3221O|#OsrrqqO",
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
    "OTTTTTTT|TTTTTTTT|TTttttTT|ttttttsO",  # 42 the hearth stone, its lit top
    "OTtttttt|ttsttttt|tttttttt|tsssssrO",
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
    "Ottsssss|ssssrsss|ssssssrs|ssrrrrqO",  # 45 its front face
    "Osrrrrrr|rrrrrrrr|rrrqrrrr|rqqqqqqO",
    "OOOOOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
]
_H = [list(r) for r in rows_of(HEARTH)]
for _y, _x, _c in ((2, 12, "x"), (3, 5, "w"), (4, 20, "x"), (5, 26, "x"), (6, 8, "x"),
                   (7, 18, "w"), (9, 15, "x"), (10, 4, "x"), (11, 24, "x"), (12, 10, "w")):
    _H[_y][_x] = _c  # plaster texture: a few lit blots and hollows
HEARTH = ["".join(r) for r in _H]
HEARTH_LIT = {  # flames round the pot, light on the soot
    23: "OTtttsOO|########|########|OOtsssrO",
    33: "OtssrqO#|&OOOOOOO|OOOOO#&#|#OtsrrqO",
    34: "OOOOOOO#|^OkjjjJK|KJjkO&^#|#OOOOOOO",
    35: "OTtttsO#|hOkjjJKJ|JjjkO^h&|#OtsssrO",
    36: "OtssrrO&|h^OkjjjJ|jjkO^%h&|#OssrrqO",
    37: "OtsrrqO#|&^&Okkkk|kkO&^&##|#OtsrrqO",
    38: "OOOOOOO#|^h^&OOOO|OO&^h^&#|#OOOOOOO",
    39: "OTttsrO#|h%hO1OO1|2Oh%Y%h^|#OtssrrO",
    40: "OtssrqO#|%Y%1O3@3|Y@h%@YO^|#OsrrqqO",
}

# ---------------------------------------------------------------- wall pieces, 16x32
WINDOW = [
    "................",
    "................",
    "................",
    ".OOOOOOOOOOOOOO.",  # 3 the deep reveal, shaded top and left, lit right
    ".OvvvvvvvvvvvxO.",
    ".OvvvvvvvvvvxxO.",
    ".OvwOOOOOOOOxxO.",  # 6 the oak frame
    ".OvwO2ZZkZZ2OXO.",
    ".OvwO2ZkXkZ2OXO.",
    ".OvwO2kZZZk2OXO.",
    ".OvwO2zZZZz2OXO.",
    ".OvwO2ZkzkZ2OXO.",
    ".OvwO2zzkzz2OXO.",
    ".OvwO2zkzkz2OXO.",
    ".OvwO2kzzzk2OXO.",
    ".OvwO2zzzzz2OXO.",
    ".OvwO2kzkzk2OXO.",
    ".OvwOOOOOOOOOXO.",
    "OOOOOOOOOOOOOOOO",  # 18 the oak sill
    "O55554444444333O",
    "O33322222222211O",
    "OOOOOOOOOOOOOOOO",
]
PAINTING = [
    "................",
    "................",
    "................",
    "................",
    ".......O........",  # 4 a nail and cord
    "......O.O.......",
    ".....O...O......",
    "..OOOOOOOOOOOO..",  # 7 the oak frame
    "..O5544444443O..",
    "..O4OOOOOOOO2O..",
    "..O4OZZZZZZO2O..",
    "..O4OZZzZZZO2O..",
    "..O4OzZZzMzO2O..",
    "..O4O+==zzzO2O..",
    "..O4O==+=-+O2O..",
    "..O4O-=-+=-O2O..",
    "..O4Ob-=-==O2O..",
    "..O4O-b-=--O1O..",
    "..O4OOOOOOOO1O..",
    "..O3222222211O..",
    "..OOOOOOOOOOOO..",
]
KEEPSAKE = [  # a carved oak wren, tail cocked, head and beak to the right, on a turned stand
    "................",
    "................",
    "................",
    "................",
    "................",
    "..OO.......OOO..",  # 5
    "..O5O.....O554O.",
    "...O4O...O54O3OO",  # 7 the eye and the beak
    "...O4455544332O.",
    "....O443232221O.",  # 9 the wing's carved line
    ".....O3322211O..",
    "......OO1OOO....",
    ".......O2O......",
    ".....OO4321OO...",
    "....O544332210O.",
    ".....OOOOOOOOO..",
]


# ---------------------------------------------------------------- rugs
def wool_rug():
    """64x48: madder field, woad border, cream lines, a woad diamond; cream fringe each end."""
    q = rows_of([  # the top left quarter (32x24), mirrored both ways
        "...OOOOO|OOOOOOOO|OOOOOOOO|OOOOOOOO",
        "fffOBBBB|BBBBBBBB|BBBBBBBB|BBBBBBBB",
        ".e.OBBBB|BBBBBBBB|BBBBBBBB|BBBBBBBB",
        "fffOBBBc|cccccccc|cccccccc|cccccccc",
        ".e.OBBBc|RRRRRRRR|RRRRRRRR|RRRRRRRR",
        "ffeOBBBc|RRRRRRRR|RRRRRRRR|RRRRRRRR",
        ".e.OBBBc|RRRRRRcR|RRRRRRRR|RRRRRRRR",
        "fffOBBBc|RRRRRccc|RRRRRRRR|RRRBRRRR",
        ".e.OBBBc|RRRRRRcR|RRRRRRRR|RRBBBRRR",
        "fffOBBBc|RRRRRRRR|RRRRRRRR|RRRBRRRR",
        ".e.OBBBc|RRRRRRRR|RRRRRRRR|RRRRRRRR",
        "ffeOBBBc|RRRRRRRR|RRRRRRRR|RRRRRRRR",
        ".e.OBBBc|RRRRRRRR|RRRRcRRR|RRRRRRRR",
        "fffOBBBc|RRRRRRRR|RRRccRRR|RRRRRRRR",
        ".e.OBBBc|RRRRRRRR|RRRRcRRR|RRRRRRRR",
        "fffOBBBc|RRRRRRRR|RRRRRRRR|RRRRRRRc",
        ".e.OBBBc|RRRRRRRR|RRRRRRRR|RRRRRcBB",
        "ffeOBBBc|RRRRRRRR|RRRRRRRR|RRRcBBBB",
        ".e.OBBBc|RRRRRRRR|RRRRRRRR|RcBBBBBB",
        "fffOBBBc|RRRRRRRR|RRRRRRRc|BBBBBBBB",
        ".e.OBBBc|RRRRBRRR|RRRRRcBB|BBBBBBDD",
        "fffOBBBc|RRRBBBRR|RRRcBBBB|BBBBDDRR",
        ".e.OBBBc|RRRRBRRR|RcBBBBBB|BBDDRRRR",
        "fffOBBBc|RRRRRRRc|BBBBBBBB|DDRRRRcc",
    ])
    top = [r + r[::-1] for r in q]
    return top + top[::-1]


def weave(letters):
    """Colour map to indices: a twill of each wool's base and shade, fringe and outline plain."""
    tone = {"B": [("azure", 2), ("azure", 1)], "R": [("fruit", 2), ("fruit", 1)],
            "c": [("cream", 3), ("cream", 2)], "D": [("cream", 1), ("timber", 1)],
            "f": [("cream", 3), ("cream", 4)], "e": [("cream", 2), ("cream", 2)],
            "O": [("timber", 0), ("timber", 0)]}
    h, w = len(letters), len(letters[0])
    a = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            ch = letters[y][x]
            if ch == ".":
                continue
            if ch == "f":
                d = 1 if (x == 0 and y % 4 == 1) else 0
            else:
                d = 1 if (y % 3 == 1 and (x + y) % 6 < 2) else 0
            a[y, x] = I(*tone[ch][d])
    # the rug's own thickness: the bottom edge one step darker
    return a


def rotate_letters(letters):
    """Turn 1: the colour map turned a quarter (fringe to the top and bottom)."""
    arr = np.array([list(r) for r in letters])
    rot = np.rot90(arr, -1)
    return ["".join(r) for r in rot]


def rag_rug(w, h):
    """An oval braided rag rug: constant width braids round a stadium, muted mixed colours."""
    ramps = [("paint", [2, 3, 4]), ("wool", [2, 3, 4]), ("gold", [1, 1, 2]),
             ("sage", [1, 2, 3]), ("fruit", [1, 2, 3]), ("cream", [1, 2, 3]),
             ("shoal", [1, 2, 3]), ("paint", [3, 4, 5]), ("hair", [2, 3, 3])]
    cx, cy = (w - 1) / 2, (h - 1) / 2
    long = w >= h
    rad = (min(w, h) - 1) / 2
    half = (max(w, h) - min(w, h)) / 2
    a = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            u, v = (x - cx, y - cy) if long else (y - cy, x - cx)
            su = max(-half, min(half, u))
            dist = np.hypot(u - su, v)
            d = rad + 0.5 - dist
            if d <= 0:
                continue
            if d < 1.0:
                a[y, x] = I("timber", 0)
                continue
            ring = int((d - 1.0) // 2)
            sub = int((d - 1.0) % 2)
            if abs(u) <= half:
                s = u
            else:
                s = half * np.sign(u) + np.arctan2(v, abs(u) - half) * dist * np.sign(u)
            s = s if v < 0 else -s
            k = (int(np.floor(s)) + (sub if ring % 2 else 1 - sub)) % 3
            ramp, steps = ramps[ring % len(ramps)]
            a[y, x] = I(ramp, [steps[2], steps[1], steps[0]][k])
    return a


def reed_mat(w, h):
    """Woven reed: long straws, binding threads every 8, a dark cloth binding on the long edges."""
    a = np.zeros((h, w), np.uint8)
    long = w >= h
    L, S = (w, h) if long else (h, w)
    for j in range(S):
        for i in range(L):
            x, y = (i, j) if long else (S - 1 - j, i)
            if j in (0, S - 1) or i in (0, L - 1):
                c = ("timber", 0)
            elif j in (1, S - 2):
                c = ("sage", 2 if j == 1 else 1)
            elif i % 8 == 0:
                c = ("thatch", 3)
            else:
                straw = (j + (i // 8)) % 2
                c = ("thatch", 6 if straw else 5)
                if (i * 3 + j * 5) % 13 == 0:
                    c = ("thatch", 7)
                if (i + j * 7) % 17 == 0:
                    c = ("thatch", 4)
            a[y, x] = I(*c)
    return a


# ---------------------------------------------------------------- write
def pieces():
    wl = wool_rug()
    out = {
        "wool-rug-0": weave(wl),
        "wool-rug-1": weave(rotate_letters(wl)),
        "rag-rug-0": rag_rug(48, 32),
        "rag-rug-1": rag_rug(32, 48),
        "reed-mat-0": reed_mat(32, 16),
        "reed-mat-1": reed_mat(16, 32),
        "rush-lamp-0": build(RUSH_LAMP, 16, 32),
        "rush-lamp-0-lit": build(RUSH_LAMP, 16, 32, RUSH_LIT),
        "oil-lamp-0": build(OIL_LAMP, 16, 32),
        "oil-lamp-0-lit": build(OIL_LAMP, 16, 32, OIL_LIT),
        "oak-shelf-0": build(SHELF, 32, 32),
        "bookshelf-0": build(BOOKSHELF, 32, 48),
        "clothes-chest-0": build(CHEST, 32, 32),
        "pine-wardrobe-0": build(WARDROBE, 32, 48),
        "pottery-plant-0": build(PLANT, 16, 32),
        "cottage-hearth-0": build(HEARTH, 32, 48),
        "cottage-hearth-0-lit": build(HEARTH, 32, 48, HEARTH_LIT),
        "cottage-window-0": build(WINDOW, 16, 32, top=True),
        "country-painting-0": build(PAINTING, 16, 32, top=True),
        "human-wall-lamp-0": build(WALL_LAMP, 16, 32, top=True),
        "human-wall-lamp-0-lit": build(WALL_LAMP, 16, 32, WALL_LIT, top=True),
        "oriel-keepsake-0": build(KEEPSAKE, 16, 16),
    }
    return out


REVIEW = os.path.join(ROOT, "art-source", "build", "review", "fa2-room.png")
PEOPLE = os.path.join(ROOT, "art", "people")


def person(kind, layers):
    """The down-0 cell (16x36) of a people sheet set, composed in draw order."""
    out = Image.new("RGBA", (16, 36))
    for name in layers:
        im = Image.open(os.path.join(PEOPLE, kind, f"people-{kind}-{name}.png")).convert("RGBA")
        out.alpha_composite(im.crop((0, 0, 16, 36)))
    return out


def room(built, lit):
    """A 14 by 8 tile cottage room: whitewash back wall two tiles high, oak plank floor."""
    import review_shadow as rs
    pal = px.variant_palette("home")
    rgba = {n: Image.fromarray(px.to_rgba(a, pal), "RGBA") for n, a in built.items()}
    col = {k: tuple(pal[I(*v)]) for k, v in KEY.items()}
    W, H = 14 * 16, 8 * 16
    out = Image.new("RGBA", (W, H))
    rng = np.random.default_rng(3)
    for y in range(H):
        for x in range(W):
            if y < 2:
                c = col["1"] if y == 1 else col["O"]
            elif y < 30:
                c = col["x"] if rng.random() > 0.06 else col["W"]
            elif y < 32:
                c = col["2"] if y == 30 else col["1"]
            else:
                fy = y - 32
                board = fy // 6
                seam = fy % 6 == 5 or (x + board * 23) % 48 == 0
                c = col["1"] if seam else (col["3"] if (fy % 6) < 2 else col["2"])
            out.putpixel((x, y), (*c, 255))
    sfx = "-lit" if lit else ""

    def pic(n):
        return rgba.get(n + sfx, rgba[n])
    for n, cx, cy in (("wool-rug-0", 64, 64), ("rag-rug-0", 144, 80), ("reed-mat-0", 32, 48)):
        out.alpha_composite(rgba[n], (cx, cy))
    for n, c in (("cottage-window-0", 1), ("human-wall-lamp-0", 4), ("country-painting-0", 5),
                 ("cottage-window-0", 10)):
        out.alpha_composite(pic(n), (c * 16, 0))
    human = person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                               "hair-short-front"])
    brim = person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                 "boots", "hair-curls-short-front"])
    stand = [("pottery-plant-0", 0, 48), ("cottage-hearth-0", 32, 48), ("bookshelf-0", 96, 48),
             ("oak-shelf-0", 128, 48), ("clothes-chest-0", 160, 48), ("pine-wardrobe-0", 192, 48),
             ("oil-lamp-0", 80, 64), ("rush-lamp-0", 128, 80), (human, 104, 96),
             (brim, 168, 112)]
    for n, x, ground in sorted(stand, key=lambda t: t[2]):
        im = n if isinstance(n, Image.Image) else pic(n)
        size = rs.figure_size() if isinstance(n, Image.Image) else rs.prop_size(im.width)
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
        if n == "clothes-chest-0":
            out.alpha_composite(rgba["oriel-keepsake-0"], (168, 16))
    if not lit:
        return out
    a = np.array(out).astype(float)
    flame = np.zeros(a.shape[:2], bool)
    keep = {I(*KEY[c]) for c in FLAME}
    for n, x, top in (("cottage-hearth-0-lit", 32, 0), ("oil-lamp-0-lit", 80, 32),
                      ("rush-lamp-0-lit", 128, 48), ("human-wall-lamp-0-lit", 64, 0)):
        b = built[n]
        m = np.isin(b, list(keep))
        flame[top:top + b.shape[0], x:x + b.shape[1]] |= m
    a[..., :3] *= np.array([0.30, 0.30, 0.45])
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for cx, cy, r in ((48, 38, 56), (88, 39, 70), (131, 52, 60), (72, 7, 28)):
        g = np.clip(1 - np.hypot(xx - cx, (yy - cy) * 1.3) / r, 0, 1) ** 1.5
        a[..., :3] += g[..., None] * np.array([190, 120, 60]) * 0.9
    a[..., :3] = np.clip(a[..., :3], 0, 255)
    orig = np.array(out)
    a[flame] = orig[flame]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def review(built):
    pal = px.variant_palette("home")
    unlit, lit = room(built, False), room(built, True)
    k, pad = 3, 12

    def big(im, z):
        return im.resize((im.width * z, im.height * z), Image.NEAREST)
    top = [big(unlit, k), big(lit, k)]
    crop = [big(unlit.crop((0, 0, 128, 96)), 4), big(lit.crop((0, 0, 128, 96)), 4)]
    strip_ims = [Image.fromarray(px.to_rgba(a, pal), "RGBA") for a in built.values()]
    sw = sum(i.width * 2 + 8 for i in strip_ims) + 8
    strip = Image.new("RGBA", (sw, 2 * 64 + 16), (214, 206, 186, 255))
    x = 8
    for i in strip_ims:
        strip.alpha_composite(big(i, 2), (x, strip.height - 8 - i.height * 2))
        x += i.width * 2 + 8
    rows = [top, crop, [strip]]
    w = max(sum(p.width + pad for p in r) + pad for r in rows)
    h = sum(max(p.height for p in r) + pad for r in rows) + pad
    out = Image.new("RGBA", (w, h), (50, 46, 44, 255))
    y = pad
    for r in rows:
        x = pad
        for p in r:
            out.alpha_composite(p, (x, y))
            x += p.width + pad
        y += max(p.height for p in r) + pad
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)


def main():
    names = list(pieces())
    paths = {n: os.path.join(HERE, n + ".png") for n in names}
    frozen = [n for n, p in paths.items() if os.path.exists(p)]
    if frozen and "--force" not in sys.argv:
        print("frozen: the PNGs are the source since the FA2b shape pass; not overwriting",
              len(frozen), "pictures (--force redraws the seed)")
    else:
        for n, a in pieces().items():
            px.write_indexed(a, paths[n])
        print("wrote", len(names))
    if "--review" in sys.argv:
        built = {n: px.read_indexed(p) for n, p in paths.items()}
        review(built)
        print("review", REVIEW)


if __name__ == "__main__":
    main()

"""FWb (note 130): the shape pass redraws for the wizard furniture set.

The seed (`hand_fw.py`) is frozen; this script holds the redraw code used in the shape pass so
it stays in the repo. It reuses the seed's shader and helpers with the FWb colours: a deeper,
duskier indigo and plum cloth, walnut, muted brass, cyan only on glass and orbs, and stars as
small two or three pixel twinkles (a light and a mid tone).

    python3 art-source/furniture/wizard/hand_fwb.py GROUP [GROUP ...] [--view NAME ...]

Groups: colour (every piece in the seed shapes, new colours), hearth (hearth and lamps), table
(table, shelf, plant), bed (bed, rug, chairs), wall (window, painting). Each writes its PNGs over
the ones on disk; the PNGs stay the source. `--view` writes 8x crops to the scratch folder given
by `FWB_VIEW` (default `art-source/build/review/fwb-crops`).
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fw as fw  # noqa: E402
from hand_fw import fb, px, canvas, text, box, fill, put, line, orb, rot_ellipse  # noqa: E402
from hand_fb import ramp  # noqa: E402

# ---------------------------------------------------------------- FWb colours
fb.FAM.update({
    # deep dusky indigo cloth: a step darker and greyer than the seed's woad
    "W": ([("limewash", 0), ("azure", 0), ("silver", 1), ("azure", 1)], 2),
    # dusky plum cloth
    "P": ([("root", 0), ("wool", 0), ("wool", 1), ("linen", 0)], 2),
    "N": (ramp("soil", 1, 4) + [("siding", 4)], 2),          # walnut
    "X": (ramp("gold", 0, 3), 1),                            # muted brass
    "M": (ramp("gold", 0, 3), 1),
    "U": (ramp("gold", 1, 4), 2),                            # brass lit by an orb (not H: h is glow)
    "Z": ([("post", 0), ("post", 1), ("post", 2)], 0),       # dark walnut shelf back (not B: b is a star)
    "S": ([("stone", 1), ("wool", 1), ("wool", 2), ("wool", 3)], 2),   # warm dark stone
    "L": (ramp("leaf", 2, 6), 2),                            # glow-plant leaves
    "G": (ramp("crop", 1, 5), 1),
    "T": (ramp("sage", 0, 4), 1),
    "C": (ramp("cream", 1, 4), 2),
    "R": (ramp("cloth", 0, 4), 1),
    "E": (ramp("linen", 1, 4), 2),                           # pillows
})
fb.KEY.update({
    "a": ("cream", 4),       # a twinkle's light
    "b": ("gold", 2),        # a twinkle's mid tone
    "q": ("gold", 3),        # rivet
    "=": ("cream", 4), "-": ("cream", 3), "~": ("timber", 1),
    "#": ("stone", 0), "`": ("trim", 1), ",": ("cream", 2),
})
shade = fb.shade
# a material letter must not share its capital with a direct colour (shade() folds case)
assert not {k.upper() for k in fb.KEY if k.islower()} & set(fb.FAM), "letter clash"


def star(g, x, y, k=3, arm=(1, 0)):
    """A twinkle: a light centre and one or two mid-tone arms (k = 2 or 3 pixels)."""
    put(g, [(x, y)], "a")
    put(g, [(x + arm[0], y + arm[1])], "b")
    if k >= 3:
        put(g, [(x - arm[1], y + arm[0])], "b")


def mask_draw(g, m, ch, o="O"):
    """Write a boolean mask with letter ch and a one pixel outline at its edge."""
    h, w = m.shape
    for y in range(h):
        for x in range(w):
            if not m[y, x]:
                continue
            edge = any(not (0 <= y + dy < h and 0 <= x + dx < w and m[y + dy, x + dx])
                       for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            g[y][x] = o if edge else ch


def poly_mask(w, h, pts):
    from PIL import ImageDraw
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).polygon(pts, fill=1)
    return np.array(im).astype(bool)


# ---------------------------------------------------------------- brass hearth, 32x48
def flame_mask(w, h, tongues):
    """Teardrop flame tongues: (centre x, base y, half width, height)."""
    m = np.zeros((h, w), float)
    for cx, by, hw, ht in tongues:
        for y in range(h):
            t = (by - y) / ht
            if not 0 <= t <= 1:
                continue
            half = hw * math.sin(math.pi * (0.25 + 0.75 * (1 - t))) * (1 - t) ** 0.35
            lean = 0.8 * t * t
            for x in range(w):
                d = abs(x - (cx + lean)) / max(0.3, half)
                if d <= 1:
                    m[y, x] = max(m[y, x], 1 - d * 0.6 - t * 0.5)
    return m


def hearth(lit):
    g = canvas(32, 48)
    # warm dark stone surround, dressed blocks in courses
    for y in range(22, 44):
        for x in range(0, 32):
            g[y][x] = "S"
    for y in range(22, 44):
        g[y][0] = g[y][31] = "O"
    for k, y in enumerate(range(26, 44, 5)):
        for x in range(1, 31):
            g[y][x] = "O"
        off = 0 if k % 2 else 4
        for x in range(1 + off, 31, 8):
            for yy in range(y - 4, y):
                if yy > 22:
                    g[yy][x] = "O"
    for x in range(1, 31):
        g[43][x] = "O"
    # the arched firebox
    m = np.zeros((48, 32), bool)
    for y in range(28, 42):
        for x in range(7, 25):
            if y < 32 and math.hypot((x - 15.5) / 8.6, (y - 32) / 4.2) > 1:
                continue
            m[y, x] = True
    ring = np.zeros_like(m)
    for y in range(26, 42):
        for x in range(5, 27):
            if y < 32 and math.hypot((x - 15.5) / 10.6, (y - 32) / 6.0) > 1:
                continue
            ring[y, x] = True
    mask_draw(g, ring & ~m, "S")
    for x, y in ((9, 28), (12, 27), (19, 27), (22, 28)):     # voussoir joints
        g[y][x] = "O"
    for y in range(28, 42):
        for x in range(7, 25):
            if m[y, x]:
                g[y][x] = "#"
    if lit:
        f = flame_mask(32, 48, ((11.5, 40, 3.2, 9), (16, 40, 4.2, 12), (20.5, 40, 3.0, 8)))
        for y in range(48):
            for x in range(32):
                v = f[y, x]
                if v > 0 and m[y, x]:
                    g[y][x] = "%" if v > 0.72 else "*" if v > 0.5 else "^" if v > 0.25 else "&"
    for x0, x1, y in ((9, 22, 39), (11, 24, 40)):           # two logs
        for x in range(x0, x1 + 1):
            g[y][x] = "N" if g[y][x] in "#&^" or not lit else g[y][x]
        g[y][x0] = g[y][x1] = "O"
    if not lit:
        for x in range(8, 24):
            g[41][x] = "~" if x % 3 else "`"
    # walnut mantel with a lip
    fill(g, 0, 19, 31, 19, "O")
    fill(g, 0, 20, 31, 21, "N")
    put(g, [(0, 20), (31, 20), (0, 21), (31, 21)], "O")
    fill(g, 1, 22, 30, 22, "O")
    # the brass hood: tapered, a rim band with rivets
    hood = poly_mask(32, 48, [(12, 8), (19, 8), (24, 16), (24, 18), (7, 18), (7, 16)])
    mask_draw(g, hood, "X")
    for x in range(8, 24):
        g[16][x] = "m"
        g[17][x] = "m"
    g[16][7] = g[16][24] = "O"
    put(g, [(9, 17), (13, 17), (18, 17), (22, 17)], "q")
    for y in range(9, 16):                                  # a shadowed right flank
        xr = 19 + (y - 8) * 5 // 8
        put(g, [(xr - 1, y)], "x")
    # round pipe with two bands
    for y in range(0, 9):
        for x in range(13, 19):
            g[y][x] = "O" if x in (13, 18) or y == 0 else "X"
    for y in (3, 7):
        for x in range(13, 19):
            g[y][x] = "O" if x in (13, 18) else "m"
    # mantel things: a small orb on a brass stand, a stack of books with one leaning
    orb(g, 3.5, 13.5, 3.0, lit)
    box(g, 1, 17, 6, 18, "M")
    box(g, 26, 9, 28, 18, "R")
    box(g, 29, 11, 31, 18, "T")
    put(g, [(27, 12), (30, 14)], "b")
    put(g, [(27, 15), (30, 16)], "~")
    # the hearth slab
    fill(g, 0, 44, 31, 44, "O")
    for y in range(45, 48):
        for x in range(0, 32):
            g[y][x] = "O" if x in (0, 31) or y == 47 else "S"
    for x in (8, 16, 24):
        g[45][x] = g[46][x] = "O"
    return text(g)


# ---------------------------------------------------------------- wizard wall lamp, 16x32
def wall_lamp(lit):
    g = canvas(16, 32)
    b = "U" if lit else "X"
    # backplate: a tall brass shield with a twinkle
    m = poly_mask(16, 32, [(5, 1), (10, 1), (11, 3), (11, 9), (8, 12), (7, 12), (4, 9), (4, 3)])
    mask_draw(g, m, b)
    put(g, [(7, 5)], "a")
    put(g, [(8, 5), (7, 6)], "b")
    # a curled arm out to the orb
    for x, y in ((8, 12), (8, 13)):
        g[y][x] = b
    orb(g, 7.5, 18.5, 5.0, lit)
    for x, y in ((3, 22), (12, 22)):                         # brass claws
        g[y][x] = b
    box(g, 3, 23, 12, 25, b)
    box(g, 6, 26, 9, 27, b)
    put(g, [(7, 28), (8, 28)], "O")
    put(g, [(7, 29)], "O")
    put(g, [(5, 24), (10, 24)], "q")
    return text(g)


def orb_lamp(lit):
    return fw.orb_lamp(lit)


# ---------------------------------------------------------------- walnut table, 32x48
ASTROLABE = [   # a brass ring on a little stand, its rete and pointer inside
    "..OXO..",
    ".OMMMO.",
    "OMOWWMO",
    "OMWaXMO",
    "OMWXWmO",
    ".OmmmO.",
    "..OXO..",
    ".OXXXO.",
]

OPEN_BOOK = [   # an open book: two pages bowing up from the spine, a few lines of writing
    ".OO...OO..",
    "O==O.O--OO",
    "O=,,O-,,-O",
    "O===O----O",
    "O,,=O-,,-O",
    "O===O----O",
    "ORRRORRRRO",
    ".OOOOOOOO.",
]


def stamp(g, rows, x0, y0):
    for dy, r in enumerate(rows):
        for dx, c in enumerate(r):
            if c != ".":
                put(g, [(x0 + dx, y0 + dy)], c)


def astrolabe(g, x, y):
    stamp(g, ASTROLABE, x, y)


def open_book(g, x, y):
    stamp(g, OPEN_BOOK, x, y)


def table(turn):
    g = canvas(32, 48)
    for x0 in (2, 26):                                       # walnut legs, brass caps
        box(g, x0, 36, x0 + 3, 46, "N")
        box(g, x0 - 1, 44, x0 + 4, 47, "X")
    for x0 in (8, 20):
        box(g, x0, 36, x0 + 3, 40, "n")
    box(g, 0, 11, 31, 33, "N")                               # the walnut top
    for x in range(1, 31):
        g[34][x] = "N"
        g[35][x] = "n"
    put(g, [(0, 34), (31, 34), (0, 35), (31, 35)], "O")
    fill(g, 0, 36, 31, 36, "O")
    for x in range(2, 30, 7):                                # grain
        for y in range(13 + x % 3, 30, 9):
            put(g, [(x + (y // 5) % 2, y), (x + (y // 5) % 2, y + 1)], "n")
    if turn == 0:   # cloth over the right half, hanging over the front edge
        cl = poly_mask(32, 48, [(14, 11), (31, 11), (31, 41), (28, 42), (25, 41), (22, 42),
                                (19, 41), (16, 41), (15, 34), (14, 33)])
        mask_draw(g, cl, "W")
        for x in (18, 23, 28):                              # folds
            for y in range(35, 41):
                if cl[y, x] and g[y][x] == "W":
                    g[y][x] = "w"
        for x in range(15, 31):                             # hem
            for y in range(36, 43):
                if g[y][x] == "W" and y + 1 < 48 and not (cl[y + 1, x] and g[y + 1][x] != "O"):
                    pass
        for x in range(16, 31):
            ys = [y for y in range(34, 43) if g[y][x] in "Ww"]
            if ys:
                g[max(ys)][x] = "P"
        for x in range(15, 31):
            g[34][x] = "O" if g[34][x] in "Ww" and x not in (15,) else g[34][x]
        star(g, 19, 15)
        star(g, 27, 22, 2)
        star(g, 21, 29, 3, (0, 1))
        star(g, 26, 38, 2)
        line(g, 16, 27, 22, 31, "w")                        # a drape wrinkle
        open_book(g, 2, 16)
        astrolabe(g, 21, 17)
        box(g, 4, 27, 10, 29, "G")                          # a closed book
    else:           # cloth down the left side, the book on the right
        cl = poly_mask(32, 48, [(0, 11), (16, 11), (16, 33), (15, 34), (15, 41), (12, 42),
                                (9, 41), (6, 42), (3, 41), (0, 42)])
        mask_draw(g, cl, "W")
        for x in (4, 9, 13):
            for y in range(35, 41):
                if g[y][x] == "W":
                    g[y][x] = "w"
        for x in range(1, 16):
            ys = [y for y in range(34, 43) if g[y][x] in "Ww"]
            if ys:
                g[max(ys)][x] = "P"
        for x in range(1, 16):
            g[34][x] = "O" if g[34][x] in "Ww" else g[34][x]
        star(g, 4, 15)
        star(g, 11, 23, 2)
        star(g, 5, 29, 3, (0, 1))
        star(g, 10, 38, 2)
        line(g, 9, 27, 3, 31, "w")
        astrolabe(g, 5, 16)
        open_book(g, 19, 19)
        box(g, 20, 13, 27, 15, "G")                         # a closed book
    return text(g)


# ---------------------------------------------------------------- leaning book shelf, 32x48
def bk(g, x, yb, w, h, ch, lean=0):
    for r in range(h):
        s = round(lean * (h - 1 - r) / max(1, h - 1))
        for c in range(w):
            xx = x + s + c
            if 0 <= xx < 32:
                g[yb - h + 1 + r][xx] = "O" if c == w - 1 and w > 2 else ch
    if h > 5:
        put(g, [(x + round(lean / 2), yb - h // 2)], "b")


def shelf():
    g = canvas(32, 48)

    def off(y):   # a slight lean: one clean pixel jog, carried through by the outline
        return 1 if y < 24 else 0

    rows = []
    for y in range(48):
        s = off(y)
        x0, x1 = s, 29 + s
        rows.append((x0, x1))
        for x in range(x0, x1 + 1):
            g[y][x] = "O" if x in (x0, x1) or y in (0, 47) else ("N" if x <= x0 + 2 or x >= x1 - 2
                                                                 else "Z")
        for x in (x0 + 3, x1 - 3):
            g[y][x] = "O" if y > 4 else g[y][x]
    for y in range(1, 5):                                     # the crest, its top tilted
        x0, x1 = rows[y]
        for x in range(x0 + 1, x1):
            g[y][x] = "N"
    for x in range(0, 32):
        top = 2 - (x * 3) // 31
        for y in range(0, 5):
            if y < top:
                g[y][x] = "."
            elif y == top and g[y][x] != ".":
                g[y][x] = "O"
    for x in range(rows[5][0], rows[5][1] + 1):
        g[5][x] = "O"
    star(g, 15, 3, 2)
    for yb in (16, 30, 44):                                    # boards
        x0, x1 = rows[yb][0], rows[yb][1]
        for x in range(x0, x1 + 1):
            g[yb][x] = "O" if x in (x0, x1) else "N"
            g[yb + 1][x] = "O" if x in (x0, x1) else "n"
            g[yb + 2][x] = "O"
        for x in range(rows[yb + 3][0] + 4, rows[yb + 3][1] - 3):
            if yb + 3 < 47:
                g[yb + 3][x] = "`"
    for x in range(rows[6][0] + 4, rows[6][1] - 3):
        g[6][x] = "`"
    s = 1   # top shelf: books of varied heights, one leaning, a potion bottle
    for x, w, h, c, ln in ((4, 3, 9, "R", 0), (7, 2, 7, "G", 0), (9, 3, 10, "W", 0),
                           (12, 2, 8, "C", 0), (14, 3, 6, "P", 2), (19, 2, 9, "T", 0)):
        bk(g, x + s, 15, w, h, c, ln)
    rot_ellipse(g, 24.5 + s, 13, 1.8, 2.2, 0, "Y")
    put(g, [(24 + s, 10), (25 + s, 10)], "N")
    # middle shelf: a stack lying flat, a small orb, a rolled scroll
    s = 1 if True else 0
    box(g, 4 + s, 26, 12 + s, 29, "R")
    box(g, 5 + s, 23, 11 + s, 25, "W")
    box(g, 4 + s, 20, 10 + s, 22, "G")
    orb(g, 17 + s, 25.5, 2.6, False)
    box(g, 15 + s, 28, 19 + s, 29, "M")
    box(g, 20, 26, 26, 29, "C")
    put(g, [(20, 27), (20, 28), (26, 27), (26, 28)], "O")
    put(g, [(21, 27), (25, 28)], "-")
    # bottom shelf: books, one leaning on the telescope
    for x, w, h, c, ln in ((4, 3, 10, "T", 0), (7, 2, 8, "P", 0), (9, 3, 6, "G", 2)):
        bk(g, x, 43, w, h, c, ln)
    box(g, 15, 39, 24, 42, "X")                                  # a brass telescope
    box(g, 13, 40, 15, 41, "m")
    put(g, [(19, 40), (19, 41)], "m")
    box(g, 17, 43, 22, 43, "O")
    return text(g)


# ---------------------------------------------------------------- glow plant, 16x32
def leaf_mask(w, h, base, tip, width, bend):
    m = np.zeros((h, w), bool)
    (bx, by), (tx, ty) = base, tip
    nx, ny = -(ty - by), tx - bx
    ln = math.hypot(nx, ny) or 1
    nx, ny = nx / ln, ny / ln
    cx, cy = (bx + tx) / 2 + nx * bend, (by + ty) / 2 + ny * bend
    for i in range(41):
        t = i / 40
        px_ = (1 - t) ** 2 * bx + 2 * (1 - t) * t * cx + t * t * tx
        py_ = (1 - t) ** 2 * by + 2 * (1 - t) * t * cy + t * t * ty
        r = width * math.sin(math.pi * min(1, t * 1.15)) ** 0.8
        for y in range(h):
            for x in range(w):
                if math.hypot(x - px_, y - py_) <= max(0.5, r):
                    m[y, x] = True
    return m


def plant():
    g = canvas(16, 32)
    for (x0, y0, x1, y1) in ((8, 20, 8, 5), (7, 19, 4, 5), (9, 19, 12, 5)):   # stems first
        line(g, x0, y0, x1, y1, "G")
    for (b, t, wd, bend) in (((7, 19), (1, 7), 2.9, -1.6), ((9, 19), (14, 8), 2.9, 1.6),
                             ((7, 20), (0, 16), 2.5, 2.0), ((9, 20), (15, 17), 2.5, -2.0)):
        mask_draw(g, leaf_mask(16, 32, b, t, wd, bend), "L")
    for cx, cy in ((4, 3), (8.5, 3), (12.5, 3.5)):
        g2 = canvas(16, 32)
        orb(g2, cx, cy, 2.2, True)
        for y in range(32):
            for x in range(16):
                if g2[y][x] != ".":
                    g[y][x] = g2[y][x]
        put(g, [(round(cx - 0.6), round(cy - 0.6))], "a")
    # the pot: plum glaze with a brass rim, a walnut foot on the bottom row
    box(g, 3, 20, 12, 22, "X")
    m = poly_mask(16, 32, [(4, 23), (11, 23), (11, 27), (10, 30), (5, 30), (4, 27)])
    mask_draw(g, m, "P")
    box(g, 5, 29, 10, 31, "N")
    star(g, 6, 25)
    return text(g)


# ---------------------------------------------------------------- canopy bed
def bed(w, h):
    g = canvas(w, h)
    for x0 in (0, w - 4):                                    # back posts
        for y in range(6, 26):
            for x in range(x0 + 1, x0 + 3):
                g[y][x] = "N"
            g[y][x0] = g[y][x0 + 3] = "O"
    box(g, 4, 4, w - 5, 25, "P")                             # headboard, cloth panel, up
    for y in range(4, 26):                                   # under the valance (no gap)
        g[y][4] = g[y][w - 5] = "N"
    star(g, w // 2 - 1, 15)
    star(g, w // 2 - 8, 19, 2)
    star(g, w // 2 + 7, 13, 2)
    pw = (w - 14) // 2
    for x0 in (6, w - 7 - pw):                               # pillows, rounded
        m = np.zeros((h, w), bool)
        for y in range(21, 29):
            for x in range(x0, x0 + pw + 1):
                if math.hypot((x - (x0 + pw / 2)) / (pw / 2 + 0.6), (y - 24.5) / 4.2) <= 1:
                    m[y, x] = True
        mask_draw(g, m, "E")
    box(g, 3, 28, w - 4, h - 9, "W")                          # blanket
    for x in range(4, w - 4):
        g[29][x] = "P"
        g[30][x] = "P"
        g[31][x] = "p"
    for y in range(33, h - 9, 6):                             # gentle folds
        for x in range(5 + (y % 4), w - 5, 9):
            g[y][x] = "w"
    sp = [(8, 38), (20, 35), (30, 42), (13, 47), (38, 38), (24, 52), (40, 47), (9, 56)]
    for k, (fx, fy) in enumerate(sp):
        if fx < w - 7 and fy < h - 11:
            star(g, fx, fy, 3 if k % 2 == 0 else 2)
    box(g, 3, h - 9, w - 4, h - 1, "N")                       # foot board
    for x in range(4, w - 4):
        g[h - 8][x] = "M" if x not in (4, w - 5) else g[h - 8][x]
    for x0 in (0, w - 4):                                    # front posts, finials
        box(g, x0, h - 18, x0 + 3, h - 1, "N")
        m = np.zeros((h, w), bool)
        for y in range(h - 23, h - 17):
            for x in range(x0, x0 + 4):
                if math.hypot(x - (x0 + 1.5), y - (h - 20.5)) <= 2.3:
                    m[y, x] = True
        mask_draw(g, m, "X")
        box(g, x0, h - 4, x0 + 3, h - 1, "X")
    # the valance: a soft scalloped edge, one region of plum
    for y in range(0, 4):                                    # top rail and post finials
        for x in range(0, w):
            g[y][x] = "O" if y in (0, 3) or x in (0, w - 1) else "N"
    for x0 in (0, w - 4):
        for y in range(0, 3):
            for x in range(x0, x0 + 4):
                g[y][x] = "O" if y == 0 or x in (x0, x0 + 3) else "X"
    n = max(3, round((w - 2) / 8))
    sw = (w - 2) / n
    for x in range(1, w - 1):
        ph = ((x - 1) % sw) / sw
        d = 7 + round(2.2 * math.sin(math.pi * ph))
        for y in range(4, d + 1):
            g[y][x] = "P"
        g[d + 1][x] = "O"
        if 4 < d:
            g[d][x] = "p" if ph < 0.15 or ph > 0.85 else "P"
    for y in range(3, 10):
        g[y][0] = g[y][w - 1] = "O"
    for k in range(n):
        star(g, round(1 + sw * (k + 0.5)) - 1, 5, 2)
    # drapes from the valance, tied back with a brass band, folds
    for x0, sgn in ((1, 1), (w - 2, -1)):
        for y in range(8, 30):
            if y < 19:
                ww = 5
            elif y < 21:
                ww = 2
            else:
                ww = min(5, 2 + (y - 20) // 2)
            for k in range(ww + 1):
                x = x0 + sgn * k
                if k == ww:
                    g[y][x] = "O"
                elif y in (19, 20):
                    g[y][x] = "M"
                else:
                    g[y][x] = "p" if k == 2 and y < 19 else "P"
        for k in range(6):
            g[30][x0 + sgn * k] = "O"
    return text(g)


# ---------------------------------------------------------------- star rug
JIT = (1.0, 0.93, 0.97, 1.04, 0.95, 0.9, 1.02, 0.96)   # hand variation in the points


def star_px(r, th, rr):
    """The rug's eight-point star: long and short points, each lit on its top-left facet."""
    k = round(th / (math.pi / 4)) % 8
    a = k * math.pi / 4
    tip = rr * (0.86 if k % 2 == 0 else 0.52) * JIT[k]
    d = (th - a + math.pi) % (2 * math.pi) - math.pi
    w = abs(d) / (math.pi / 8)                      # 0 on the axis, 1 at the valley
    edge = tip * (1 - w) + rr * 0.2 * w
    if r > edge:
        return "W"
    side = 1 if d > 0 else -1
    n = a + side * math.pi / 2
    return "C" if -(math.cos(n) + math.sin(n)) > -0.2 else "c"


def rug(w, h):
    g = canvas(w, h)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    R = min(w, h) * 0.34
    for y in range(h):
        for x in range(w):
            d = min(x, y, w - 1 - x, h - 1 - y)
            r = math.hypot(x - cx, y - cy)
            th = math.atan2(y - cy, x - cx)
            rr = R + 0.45 * math.sin(3 * th + 0.7) + 0.3 * math.sin(7 * th)
            if d == 0:
                g[y][x] = "O"
            elif d <= 2:
                g[y][x] = "P"
            elif d == 3:
                g[y][x] = "X"
            elif abs(r - rr) < 0.85:
                g[y][x] = "M"
            elif r < rr:
                g[y][x] = star_px(r, th, rr)
            else:
                g[y][x] = "W"
    for (x0, y0) in ((4, 4), (w - 7, 4), (4, h - 7), (w - 7, h - 7)):   # corner knots
        put(g, [(x0 + 1, y0), (x0, y0 + 1), (x0 + 1, y0 + 1), (x0 + 2, y0 + 1), (x0 + 1, y0 + 2)],
            "M")
    put(g, [(round(cx), round(cy))], "a")
    for k, (x, y) in enumerate(((9, 9), (15, 38), (50, 10), (55, 35), (8, 25), (57, 22),
                                (22, 7), (42, 41), (13, 16), (52, 29), (33, 42), (30, 6),
                                (47, 17), (17, 30))):
        if 6 <= x < w - 7 and 6 <= y < h - 7 and g[y][x] == "W" and g[y][x + 1] == "W" \
                and g[y + 1][x] == "W":
            star(g, x, y, 3 if k % 3 == 0 else 2, (1, 0) if k % 2 else (0, 1))
    return text(g)


# ---------------------------------------------------------------- starry chair, 16x32
def chair(turn):
    g = canvas(16, 32)
    if turn == 0:      # front: a tall back with a cleanly tilted top and a starry panel
        m = poly_mask(16, 32, [(2, 4), (13, 1), (13, 20), (2, 20)])
        mask_draw(g, m, "N")
        inner = poly_mask(16, 32, [(4, 6), (11, 4), (11, 18), (4, 18)])
        for y in range(32):
            for x in range(16):
                if inner[y, x] and g[y][x] == "N":
                    g[y][x] = "P"
        star(g, 7, 9)
        star(g, 9, 14, 2)
        box(g, 11, 0, 14, 2, "X")
        box(g, 1, 20, 14, 24, "W")
        star(g, 5, 21, 2)
        box(g, 1, 25, 14, 27, "N")
    elif turn == 1:    # facing left: the back on the right, its top curling back
        m = poly_mask(16, 32, [(10, 3), (13, 2), (14, 3), (14, 25), (10, 25)])
        mask_draw(g, m, "N")
        for y in range(5, 19):
            g[y][12] = "P"
        box(g, 12, 0, 15, 2, "X")
        box(g, 1, 18, 10, 20, "W")                            # cushion top, lit
        for x in range(2, 10):
            g[19][x] = "W"
        box(g, 1, 21, 10, 23, "W")
        for x in range(2, 10):
            g[21][x] = "O"
            g[22][x] = "w"
        star(g, 4, 19, 2)
        box(g, 1, 24, 13, 27, "N")
    else:              # facing up: the cloth back, the seat showing at both sides
        m = poly_mask(16, 32, [(3, 4), (12, 1), (12, 25), (3, 25)])
        mask_draw(g, m, "W")
        for y in range(3, 26):
            for x in range(16):
                if g[y][x] == "W" and (g[y][x - 1] == "O" or g[y][x + 1] == "O"):
                    g[y][x] = "N"
        star(g, 6, 9)
        star(g, 9, 15, 2)
        star(g, 6, 20, 2, (0, 1))
        box(g, 10, 0, 13, 2, "X")
        for side in ((0, 3), (12, 15)):
            box(g, side[0], 20, side[1], 23, "W")
        box(g, 0, 24, 15, 27, "N")
        for y in range(4, 26):
            pass
    for x0 in (2, 11):
        box(g, x0, 28, x0 + 2, 29, "N")
        box(g, x0 - 1, 30, x0 + 3, 31, "X")
    return text(g)


# ---------------------------------------------------------------- wall pieces
def window():
    g = canvas(16, 32)
    cx = 7.5
    frame = np.zeros((32, 16), bool)
    glass = np.zeros((32, 16), bool)
    for y in range(0, 29):
        for x in range(0, 16):
            if not (y < 8 and math.hypot(x - cx, y - 8) > 7.6):
                frame[y, x] = True
            if 2 <= y <= 26 and 2 <= x <= 13 and not (y < 8 and math.hypot(x - cx, y - 8) > 5.6):
                glass[y, x] = True
    mask_draw(g, frame, "N")
    seeds = [(4, 4), (10, 4), (7, 8), (3, 11), (12, 10), (6, 14), (11, 16), (3, 19), (8, 20),
             (12, 23), (5, 24), (9, 25)]
    pane = {}
    for y in range(32):
        for x in range(16):
            if glass[y, x]:
                ds = sorted((math.hypot((x - sx) * 1.0, (y - sy) * 0.9), k)
                            for k, (sx, sy) in enumerate(seeds))
                pane[(x, y)] = ds[0][1]
                lead = ds[1][0] - ds[0][0] < 0.9
                g[y][x] = "~" if lead else ("V" if ds[0][1] in (2, 6, 9) else "Y")
    for y in range(32):                                        # leads round the glass
        for x in range(16):
            if glass[y, x] and any(not glass[y + dy, x + dx]
                                   for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                g[y][x] = "O"
    star(g, 4, 6, 2)
    put(g, [(10, 12), (5, 21)], "a")
    for y in range(27, 31):                                    # sill
        for x in range(0, 16):
            g[y][x] = "O" if y in (27, 30) or x in (0, 15) else "N"
    return text(g)


def star_map():
    g = canvas(16, 32)
    m = poly_mask(16, 32, [(1, 3), (14, 3), (14, 29), (1, 29)])
    mask_draw(g, m, "M")
    inner = poly_mask(16, 32, [(3, 5), (12, 5), (12, 27), (3, 27)])
    mask_draw(g, inner, "W")
    for x, y in ((1, 3), (14, 3), (1, 29), (14, 29)):
        put(g, [(x, y)], "O")
    put(g, [(2, 4), (13, 4), (2, 28), (13, 28)], "q")
    pts = [(5, 9), (8, 12), (7, 17), (10, 20), (6, 24)]
    for (a, b) in zip(pts, pts[1:]):
        line(g, a[0], a[1], b[0], b[1], "p")
    for k, (x, y) in enumerate(pts):
        star(g, x, y, 3 if k % 2 == 0 else 2)
    for x, y in ((10, 7), (11, 7), (11, 8), (11, 9), (10, 10)):  # a crescent
        put(g, [(x, y)], "C")
    put(g, [(9, 7), (9, 10)], "b")
    put(g, [(7, 0), (6, 1), (8, 1), (5, 2), (9, 2)], "O")      # cord and nail
    put(g, [(7, 0)], "q")
    return text(g)


GROUPS = {
    "hearth": {"brass-hearth-0": lambda: hearth(False), "brass-hearth-0-lit": lambda: hearth(True),
               "wizard-wall-lamp-0": lambda: wall_lamp(False),
               "wizard-wall-lamp-0-lit": lambda: wall_lamp(True),
               "glass-orb-lamp-0": lambda: orb_lamp(False),
               "glass-orb-lamp-0-lit": lambda: orb_lamp(True)},
    "table": {"brass-table-0": lambda: table(0), "brass-table-1": lambda: table(1),
              "book-shelf-0": shelf, "glow-plant-0": plant},
    "bed": {"canopy-bed-0": lambda: bed(48, 48), "canopy-bed-1": lambda: bed(32, 64),
            "star-rug-0": lambda: rug(64, 48),
            "star-rug-1": lambda: [r for r in map("".join, zip(*rug(64, 48)))],
            "starry-chair-0": lambda: chair(0), "starry-chair-1": lambda: chair(1),
            "starry-chair-2": lambda: chair(2)},
    "wall": {"glass-window-0": window, "star-painting-0": star_map},
}


def colour_pass():
    """Every piece in the seed's shapes with the FWb colours and twinkles."""
    out = {}
    for n, a in fw.pieces().items():
        out[n] = a
    return out


def view(names, arrs):
    d = os.environ.get("FWB_VIEW", os.path.join(fw.ROOT, "art-source", "build", "review",
                                                "fwb-crops"))
    os.makedirs(d, exist_ok=True)
    pal = px.variant_palette("home")
    ims = [Image.fromarray(px.to_rgba(arrs[n], pal), "RGBA") for n in names]
    z = 6
    W = sum(i.width * z + 8 for i in ims) + 8
    H = max(i.height * z for i in ims) + 16
    out = Image.new("RGBA", (W, H), (214, 200, 172, 255))
    x = 8
    for i in ims:
        out.alpha_composite(i.resize((i.width * z, i.height * z), Image.NEAREST), (x, 8))
        x += i.width * z + 8
    p = os.path.join(d, "-".join(n.split("-")[0] for n in names)[:60] + ".png")
    out.save(p)
    print("view", p)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for grp in args:
        if grp == "colour":
            built = colour_pass()
        else:
            built = {n: shade(f()) for n, f in GROUPS[grp].items()}
        for n, a in built.items():
            assert n in fw.NAMES, n
            old = px.read_indexed(os.path.join(HERE, n + ".png"))
            assert old.shape == a.shape, (n, old.shape, a.shape)
            px.write_indexed(a, os.path.join(HERE, n + ".png"))
        print("wrote", grp, len(built))
        if "--view" in sys.argv:
            view(list(built), built)


if __name__ == "__main__":
    main()

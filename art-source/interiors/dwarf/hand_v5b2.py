"""V5b2 (note 136): one-off hand shape pass on the dwarf library built-ins. Reads each built-in
PNG's place and size, redraws it by hand placed pieces (not seed rules), writes it back.
Run once; the PNGs are the source. seed.py stays frozen (its built-in functions are not used).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seed as ds  # noqa: E402

px = ds.px
K, Lw, Sd, Au, Am, Cl, Az, Gl, Cr, O, O1, lit, I = (ds.K, ds.Lw, ds.Sd, ds.Au, ds.Am, ds.Cl, ds.Az, ds.Gl,
                                                     ds.Cr, ds.O, ds.O1, ds.lit, ds.I)
box = ds.box
BOOKS = ds.BOOKS


def save(name, a):
    px.write_indexed(a, os.path.join(HERE, name + ".png"))


# ------------------------------------------------------------------ small things on a shelf
# every item stands on row y1 (it fills rows above y1) from x; returns the width used


def book(a, x, y1, wd, ht, col, band=True):
    for xx in range(x, x + wd):
        a[y1 - ht:y1, xx] = col
        a[y1 - ht, xx] = lit(col)
    if wd >= 2:
        a[y1 - ht:y1, x + wd - 1] = ds.step_down(col)  # the shaded back edge
    if band and ht > 4:
        a[y1 - ht + 2, x:x + wd] = Au(2)
    return wd


def lean(a, x, y1, ht, col, right=True):
    """A book leaning: its top shifts one column over three columns."""
    for k in range(3):
        top = y1 - ht + (2 - k if right else k)
        xx = x + k
        a[top:y1, xx] = col
        a[top, xx] = lit(col)
    return 3


def box_item(a, x, y1, col=None):
    col = col or I("bark", 3)
    a[y1 - 4:y1, x:x + 5] = col
    a[y1 - 4, x:x + 5] = lit(col)
    a[y1 - 3, x:x + 5] = ds.step_down(col)  # the lid line
    a[y1 - 3:y1 - 1, x + 2] = Au(3)  # the clasp
    a[y1 - 1, x:x + 5] = ds.step_down(col)
    return 5


def tube(a, x, y1):
    """An upright scroll tube, brass capped."""
    a[y1 - 7:y1, x:x + 2] = Cr(3)
    a[y1 - 7:y1, x] = Cr(4)
    a[y1 - 7, x:x + 2] = Au(3)
    a[y1 - 1, x:x + 2] = Au(2)
    a[y1 - 4, x:x + 2] = Cl(2)
    return 2


def flat_tube(a, x, y1):
    a[y1 - 2:y1, x:x + 6] = Cr(3)
    a[y1 - 2, x:x + 6] = Cr(4)
    a[y1 - 2:y1, x] = Au(2)
    a[y1 - 2:y1, x + 5] = Cl(2)
    return 6


def instrument(a, x, y1):
    """A brass armillary: a ring on a short stem and foot."""
    ring = [(1, 0), (2, 0), (3, 0), (0, 1), (4, 1), (0, 2), (4, 2), (0, 3), (4, 3), (1, 4), (2, 4), (3, 4)]
    for dx, dy in ring:
        a[y1 - 7 + dy, x + dx] = Au(3) if dx < 2 else Au(2)
    a[y1 - 7 + 2, x + 1:x + 4] = Au(1)
    a[y1 - 6, x + 1] = Au(4)
    a[y1 - 2:y1, x + 2] = Au(2)
    a[y1 - 1, x + 1:x + 4] = Au(1)
    return 5


def candle(a, x, y1):
    a[y1 - 1, x - 1:x + 2] = Au(2)
    a[y1 - 4:y1 - 1, x] = Cr(4)
    a[y1 - 5, x] = Au(4)
    return 3


def globe(a, x, y1):
    a[y1 - 5:y1 - 1, x:x + 4] = Az(2)
    a[y1 - 5, x + 1:x + 3] = Az(3)
    a[y1 - 4:y1 - 2, x + 2] = I("sage", 2)
    a[y1 - 1, x + 1:x + 3] = Au(2)
    a[y1 - 2, x + 1:x + 3] = Au(1)
    return 4


def scroll_end(a, x, y, col2=None):
    a[y - 1:y + 1, x:x + 2] = Cr(3)
    a[y - 1, x] = Cr(4)
    a[y, x + 1] = col2 or Cr(2)


def fill_row(a, y0, y1, x0, x1, plan, rng):
    """plan: a list of tokens left to right: ('b', ht, colidx) book, ('g') gap, ('lean',), ('box',),
    ('tube',), ('ftube',), ('instr',), ('candle',), ('globe',), ('pile', n, wd) flat books,
    ('scr', rows) scroll pyramid."""
    a[y0:y1, x0:x1 + 1] = Sd(1)
    x = x0
    h = y1 - y0
    for t in plan:
        if x > x1:
            break
        k = t[0]
        if k == "g":
            x += t[1] if len(t) > 1 else 1
        elif k == "b":
            n = t[1]  # a run of n books
            for _ in range(n):
                if x > x1:
                    break
                wd = 2 if rng.random() < 0.7 else 1
                ht = int(rng.integers(h - 3, h + 1))
                r, s = BOOKS[int(rng.integers(0, len(BOOKS)))]
                x += book(a, x, y1, min(wd, x1 + 1 - x), ht, I(r, s)) + 0
        elif k == "lean":
            r, s = BOOKS[int(rng.integers(0, len(BOOKS)))]
            if x + 2 <= x1:
                x += lean(a, x, y1, h - 1, I(r, s), t[1] if len(t) > 1 else True)
        elif k == "box":
            if x + 4 <= x1:
                x += box_item(a, x, y1, t[1] if len(t) > 1 else None) + 1
        elif k == "tube":
            x += tube(a, x, y1) + 1
        elif k == "ftube":
            if x + 5 <= x1:
                x += flat_tube(a, x, y1) + 1
        elif k == "instr":
            if x + 4 <= x1:
                x += instrument(a, x, y1) + 1
        elif k == "candle":
            x += candle(a, x + 1, y1) + 1
        elif k == "globe":
            if x + 3 <= x1:
                x += globe(a, x, y1) + 1
        elif k == "pile":  # flat ledgers
            n, wd = t[1], t[2]
            wd = min(wd, x1 + 1 - x)
            for j in range(n):
                r, s = BOOKS[int(rng.integers(0, len(BOOKS)))]
                yy = y1 - 1 - j * 2
                a[yy - 1:yy + 1, x:x + wd] = I(r, s)
                a[yy - 1, x:x + wd] = lit(I(r, s))
                a[yy, x + wd - 1] = Cr(4)
            x += wd + 1
        elif k == "scr":  # scrolls seen end on in a pyramid
            rows = t[1]
            for j in range(rows):
                for xx in range(x + j, x1 - j, 3):
                    yy = y1 - 2 - j * 3
                    if yy - 1 >= y0:
                        scroll_end(a, xx, yy, Cl(2) if rng.random() < 0.3 else None)
            x = x1 + 1
    return a


def case_front(a, y0, rows, seed_, wide=16):
    """A dark oak case: a stepped cornice that echoes the pilaster capital (an abacus a px wider,
    a block, a shadow row), three compartments, a plinth."""
    rng = np.random.default_rng(seed_)
    box(a, 0, y0, wide - 1, y0 + 35, Sd(3))
    a[y0 + 1, 1:wide - 1] = Sd(5)  # the abacus, lit
    a[y0 + 1, 1] = Sd(4)
    a[y0 + 2, 1:wide - 1] = Au(2)  # the brass line
    a[y0 + 2, 1:5] = Au(3)
    a[y0 + 3, 2:wide - 2] = Sd(4)  # the stepped in block
    a[y0 + 3, 1] = Sd(1)
    a[y0 + 3, wide - 2] = Sd(1)
    a[y0 + 4, 1:wide - 1] = Sd(1)  # its shadow row
    for i, plan in enumerate(rows):
        top = y0 + 5 + i * 10 - (1 if i == 2 else 0) * 0
        top = y0 + 5 + i * 10
        y1 = top + 8
        if i == 2:
            y1 = top + 7
        fill_row(a, top, y1, 2, wide - 3, plan, rng)
        a[y1, 1:wide - 1] = Sd(4)  # the shelf board
        a[y1 + 1, 1:wide - 1] = Sd(2)
    a[y0 + 5:y0 + 33, 1] = Sd(4)  # lit left post
    a[y0 + 5:y0 + 33, wide - 2] = Sd(2)
    a[y0 + 33, 1:wide - 1] = Sd(2)
    a[y0 + 34, 1:wide - 1] = Sd(1)
    a[y0:y0 + 36, 0] = O  # nothing may spill over the outline
    a[y0:y0 + 36, wide - 1] = O


CASES = {
    "shelf-books-0": [[("b", 3), ("lean",), ("b", 2), ("g", 1), ("b", 2)],
                      [("box",), ("b", 3), ("g", 2), ("b", 2)],
                      [("b", 2), ("candle",), ("b", 3), ("lean", False)]],
    "shelf-books-1": [[("b", 2), ("instr",), ("b", 3), ("lean", False)],
                      [("lean",), ("b", 3), ("g", 2), ("globe",), ("b", 1)],
                      [("tube",), ("b", 4), ("g", 1), ("b", 2)]],
    "shelf-scrolls": [[("scr", 3)],
                      [("ftube",), ("box", I("siding", 4)), ("tube",), ("g", 1), ("b", 1)],
                      [("scr", 2)]],
    "shelf-ledgers": [[("b", 3), ("g", 1), ("pile", 2, 5), ("b", 1)],
                      [("pile", 3, 5), ("pile", 2, 4), ("candle",)],
                      [("pile", 2, 4), ("box",), ("pile", 3, 5)]],
}
STACKS = {
    "stack-books-0": ("shelf-books-0", [[("b", 2), ("lean",), ("b", 3), ("g", 1)],
                                          [("b", 3), ("g", 2), ("b", 3)],
                                          [("candle",), ("b", 3), ("box",)]], "flat"),
    "stack-books-1": ("shelf-books-1", [[("tube",), ("b", 3), ("lean", False), ("b", 1)],
                                          [("b", 2), ("g", 1), ("b", 2), ("instr",)],
                                          [("b", 4), ("lean",), ("g", 1), ("b", 1)]], "globe"),
    "stack-scrolls": ("shelf-scrolls", [[("b", 3), ("g", 1), ("b", 2), ("lean",)],
                                          [("scr", 3)],
                                          [("tube",), ("ftube",), ("g", 1), ("b", 2)]], "tube"),
    "stack-ledgers": ("shelf-ledgers", [[("pile", 3, 5), ("b", 2), ("g", 1), ("b", 1)],
                                          [("b", 3), ("lean",), ("b", 2), ("g", 1)],
                                          [("pile", 2, 5), ("pile", 3, 4), ("candle",)]], "ledger"),
}


def stack_top(kind):
    """16x12: a solid oak top seen from above (no board lines): a lit front edge, a brass line,
    grain flecks, and something lying on it."""
    a = np.zeros((48, 16), np.uint8)
    rng = np.random.default_rng(len(kind))
    box(a, 0, 0, 15, 12, Sd(4))
    a[1:9, 1:15] = Sd(4)
    a[1, 1:15] = Sd(5)
    a[1:9, 1] = Sd(5)
    a[1:9, 14] = Sd(3)
    for _ in range(9):  # short grain flecks, not bars
        y, x = int(rng.integers(2, 8)), int(rng.integers(2, 11))
        a[y, x:x + int(rng.integers(2, 4))] = Sd(3)
    a[9, 1:15] = Sd(5)  # the lit front edge
    a[10, 1:15] = Au(2)
    a[10, 1:6] = Au(3)
    a[11, 1:15] = Sd(1)
    if kind == "flat":  # two books lying flat
        for (x, y, w_, c) in ((3, 5, 8, Cl(2)), (4, 3, 7, I("azure", 2))):
            a[y:y + 2, x:x + w_] = c
            a[y, x:x + w_] = lit(c)
            a[y + 1, x + w_ - 1] = Cr(4)
    elif kind == "globe":
        a[2:7, 5:10] = Az(2)
        a[2:3, 6:9] = Az(3)
        a[3:5, 8] = I("sage", 2)
        a[4:6, 6] = Az(1)
        a[7, 4:11] = Au(2)
        a[8, 5:10] = Au(1)
    elif kind == "tube":
        a[4:6, 2:12] = Cr(3)
        a[4, 2:12] = Cr(4)
        a[4:6, 2] = Au(2)
        a[4:6, 11] = Cl(2)
        a[5, 7] = Cl(2)
        a[7, 4:7] = Cr(3)
    else:  # a ledger and a brass bell
        a[4:7, 2:10] = I("bark", 3)
        a[4, 2:10] = I("bark", 4)
        a[6, 3:10] = Cr(4)
        a[3:6, 11:14] = Au(2)
        a[3, 12] = Au(4)
        a[6, 11:14] = Au(1)
    return a


def write_cases():
    for n, rows in CASES.items():
        a = np.zeros((36, 16), np.uint8)
        case_front(a, 0, rows, hash(n) % 1000 + 17 if False else sum(map(ord, n)))
        save(n, a)
    for n, (_, rows, top) in STACKS.items():
        a = stack_top(top)
        case_front(a, 12, rows, sum(map(ord, n)) + 5)
        save(n, a)
    # pantry shelves keep their jars and sacks; give them the new cornice only
    for n in ("pantry-shelf-0", "pantry-shelf-1"):
        a = px.read_indexed(os.path.join(HERE, n + ".png")).copy()
        a[1, 1:15] = Sd(5)
        a[1, 1] = Sd(4)
        a[3, 2:14] = Sd(4)
        a[3, 1] = Sd(1)
        a[3, 14] = Sd(1)
        a[4, 1:15] = Sd(1)
        save(n, a)


# ------------------------------------------------------------------ shelf side, low shelf


def shelf_side():
    a = np.zeros((32, 16), np.uint8)
    box(a, 1, 0, 14, 31, Sd(3))
    a[1, 1:15] = Sd(5)
    a[2, 1:15] = Au(2)
    a[3:31, 2:5] = Sd(4)  # the lit side panel
    a[3:31, 2] = Sd(5)
    a[3:31, 5] = Sd(2)
    rng = np.random.default_rng(9)
    for y0 in (4, 14, 23):  # spine ends peeking past the side, one shelf each, stepped
        for y in range(y0, y0 + 7):
            r, s = BOOKS[int(rng.integers(0, len(BOOKS)))]
            a[y, 6:13] = I(r, s) if y % 2 else lit(I(r, s))
            a[y, 6 + int(rng.integers(0, 3))] = Sd(1) if y % 3 == 0 else a[y, 6]
        a[y0 + 7, 6:14] = Sd(4)
        a[y0 + 8, 6:14] = Sd(2)
    a[30, 1:15] = Sd(1)
    return a


def low_shelf():
    a = np.zeros((32, 16), np.uint8)
    box(a, 0, 6, 15, 31, Sd(3))
    a[7:12, 1:15] = Sd(4)  # a solid slab top
    a[7, 1:15] = Sd(5)
    a[11, 1:15] = Au(2)
    a[12, 1:15] = Sd(1)
    fill_row(a, 14, 26, 2, 13, [("b", 2), ("lean",), ("b", 1), ("g", 1), ("b", 3)], np.random.default_rng(31))
    a[26, 1:15] = Sd(4)
    a[27:31, 1:15] = Sd(2)
    a[2:6, 4:11] = Cl(2)  # a book laid on top, a candle beside it
    a[2, 4:11] = Cl(3)
    a[5, 4:11] = Cr(4)
    a[3:6, 12] = Cr(4)
    a[2, 12] = Au(4)
    a[5, 11:14] = Au(2)
    return a


# ------------------------------------------------------------------ counter


def counter(kind):
    a = np.zeros((32, 16), np.uint8)
    a[0:10, :] = Lw(4)  # the pale stone slab
    a[0, :] = O
    a[1, :] = Lw(5)
    a[8, :] = K(3)
    a[9, :] = K(2)
    a[10, :] = O
    a[11:31, :] = Sd(3)
    a[31, :] = O
    a[11, :] = Sd(4)
    a[12, :] = Sd(2)
    for y in range(14, 29):  # a raised panel, brass cornered
        a[y, 3:13] = Sd(3)
        a[y, 3] = Sd(4)
        a[y, 12] = Sd(2)
    a[14, 3:13] = Sd(4)
    a[28, 3:13] = Sd(2)
    for (y, x) in ((14, 3), (14, 12), (28, 3), (28, 12)):
        a[y, x] = Au(3)
    a[21, 7:9] = Au(2)
    a[20, 7:9] = Au(4)
    if kind == "left":
        a[0:32, 0] = O
        a[11:31, 1] = Sd(4)
        a[3:5, 3:12] = Cr(4)  # a stack of three flat books
        a[3, 3:12] = Cr(4)
        for yy, c in ((6, Cl(2)), (4, I("azure", 2)), (2, I("sage", 2))):
            a[yy:yy + 2, 3:12 - (6 - yy) // 2 if False else 12] = c
            a[yy, 3:12] = lit(c)
        a[7, 3:12] = Cr(3)
    if kind == "right":
        a[0:32, 15] = O
        a[11:31, 14] = Sd(2)
        a[3:7, 4] = Cr(4)  # a candle in a brass holder, a slip box
        a[2, 4] = Au(4)
        a[7, 3:6] = Au(2)
        a[3:7, 8:13] = I("bark", 3)
        a[3, 8:13] = I("bark", 4)
        a[4, 8:13] = I("bark", 2)
        a[4:6, 10] = Au(3)
    if kind == "mid":  # a brass bell, a quill pot and a stack of slips
        a[2, 5:7] = Au(4)  # the knob
        a[3, 4:8] = Au(3)
        a[4, 3:9] = Au(2)
        a[3, 4] = Au(4)
        a[5, 2:10] = Au(2)
        a[5, 2] = Au(3)
        a[6, 2:10] = Au(1)  # the rim
        a[7, 3:9] = K(2)  # its shadow on the slab
        a[3:7, 11] = O1  # the pot
        a[4:8, 11:14] = I("bark", 3)
        a[7, 11:14] = I("bark", 2)
        a[1:5, 12] = Cr(4)  # the quill
        a[1, 13] = Cr(3)
        a[2, 13] = Cr(2)
    if kind == "mid-b":  # the lending ledger open on the slab, text lines, a ribbon
        a[1:8, 1:15] = Cl(1)  # the cover
        a[2:7, 2:14] = Cr(4)
        a[2:7, 7:9] = Cr(3)
        a[2, 7:9] = Cr(2)
        for y in (3, 5):
            a[y, 3:7] = Cr(2)
            a[y, 9:13] = Cr(2)
        a[4, 3:6] = Cr(2)
        a[4, 10:13] = Cr(2)
        a[6, 2:14] = Cr(3)
        a[7, 8] = Cl(3)  # a ribbon
        a[8, 8] = Cl(2)
    return a


# ------------------------------------------------------------------ hearth


def hearth(w, on):
    a = np.zeros((48, w), np.uint8)
    a[:, :] = K(3)
    a[0] = O
    a[1:4] = Lw(4)  # the mantel shelf
    a[1, :] = Lw(5)
    a[3] = K(2)
    a[4] = O
    a[5:11] = K(2)  # a clean carved lintel: a pale frame, a sunk panel, one lamp rune boss
    a[5, 1:w - 1] = Lw(4)
    a[10, 1:w - 1] = K(1)
    a[6:10, 1] = Lw(4)
    a[6:10, w - 2] = K(1)
    a[6:10, 2:w - 2] = K(3)
    a[6, 2:w - 2] = K(2)
    cx = w // 2
    for dy, (x0, x1) in enumerate(((cx - 1, cx), (cx - 2, cx + 1), (cx - 2, cx + 1), (cx - 1, cx))):
        a[6 + dy, x0:x1 + 1] = Au(2)
    a[7:9, cx - 1:cx + 1] = Au(4)
    for x in (cx - 6, cx + 5):  # two small studs
        a[7:9, x] = Lw(4)
    if w > 32:
        for x in (cx - 14, cx + 13):
            a[7:9, x] = Lw(4)
    a[11] = Au(2)  # the brass rail
    a[12] = Au(1)
    fx0, fx1 = 5, w - 5
    for y in range(13, 44):
        a[y, 0] = O
        a[y, w - 1] = O
        a[y, 1:fx0] = Lw(4) if y % 6 else K(2)
        a[y, fx1:w - 1] = K(3) if y % 6 else K(2)
        a[y, fx0 - 1] = K(1)
        a[y, fx1] = K(2)
        a[y, fx0:fx1] = O if y < 28 else O1  # soot: warm near black (timber 0 and 1)
    for x in range(fx0, fx1):  # the arched back
        for y in range(13, 17):
            if abs(x - (w - 1) / 2) > (w / 2 - 5) - (17 - y) * 1.5:
                a[y, x] = K(1)
    for y in range(13, 22):  # soot streaks up the box sides
        a[y, fx0] = K(0)
        a[y, fx1 - 1] = K(0)
    # andirons and logs
    for y in range(38, 42):
        a[y, fx0 + 2:fx1 - 2] = I("bark", 2) if y % 2 else I("bark", 3)
    a[38, fx0 + 2:fx1 - 2] = I("bark", 4)
    for x in range(fx0 + 3, fx1 - 3, 6):
        a[39:41, x] = I("bark", 1)
    a[37:42, fx0 + 1] = K(0)  # iron dogs
    a[37:42, fx1 - 2] = K(0)
    a[36, fx0 + 1] = Au(2)
    a[36, fx1 - 2] = Au(2)
    if on:
        cx = (w - 1) / 2
        n = 3 if w <= 32 else 5
        span = (fx1 - fx0 - 4)
        a[39:42, fx0 + 2:fx1 - 2] = np.where(a[39:42, fx0 + 2:fx1 - 2] == I("bark", 3), Am(1),
                                              a[39:42, fx0 + 2:fx1 - 2])
        for k in range(n):  # flame tongues, tallest in the middle
            tx = fx0 + 3 + int(round((k + 0.5) * span / n))
            tall = 17 - abs(k - (n - 1) / 2) * 3 - (k % 2) * 2
            for y in range(int(38 - tall), 38):
                t = (38 - y) / tall  # 0 at the base, 1 at the tip
                half = max(0, int(round(2.4 * (1 - t) ** 0.8 + 0.2)))
                lean_ = int(round(np.sin(k * 2.0 + t * 3.0)))
                for x in range(tx - half + lean_, tx + half + 1 + lean_):
                    d = abs(x - tx - lean_)
                    if fx0 <= x < fx1:
                        if t < 0.35 and d <= max(half - 1, 0):
                            a[y, x] = I("bloom", 2)
                        elif t < 0.65 and d <= max(half - 1, 0):
                            a[y, x] = Au(4)
                        elif t < 0.9 and d <= half - 1 or d == 0:
                            a[y, x] = Au(3)
                        else:
                            a[y, x] = Am(3)
        a[37:39, fx0 + 2:fx1 - 2] = np.where(a[37:39, fx0 + 2:fx1 - 2] == I("bark", 4), Am(3),
                                              a[37:39, fx0 + 2:fx1 - 2])
        for x in range(fx0 + 3, fx1 - 3, 4):  # embers under the logs, stepped
            a[41, x] = Am(2)
            a[42, x + 1] = Am(1)
        for x in range(fx0 + 4, fx1 - 4, 7):
            a[40, x] = Am(3)
        for y in range(17, 37):  # a glow on the box sides, dithered
            if y % 2 == 0:
                a[y, fx0] = Am(1)
                a[y, fx1 - 1] = Am(1)
        a[13, fx0 + 3] = Am(1)
    else:
        a[41:43, fx0 + 1:fx1 - 1] = I("wool", 3)  # cold ash
        a[42, fx0 + 3:fx1 - 5] = I("wool", 2)
    a[43, fx0:fx1] = np.where(a[43, fx0:fx1] == O1, O, a[43, fx0:fx1])
    a[43, 1:w - 1] = Au(2)  # the brass fender
    a[44, 1:w - 1] = Au(1)
    a[43, 2:7] = Au(3)
    a[44:47, 0:w] = K(2)
    a[44, 0:w] = K(4)
    a[44, 1:w - 1] = Au(1)
    a[47] = O
    a[44:48, 0] = O
    a[44:48, w - 1] = O
    return a


# ------------------------------------------------------------------ kitchen


def kitchen(kind):
    if kind == "klarder":
        a = np.zeros((48, 16), np.uint8)
        box(a, 0, 0, 15, 47, Sd(3))
        a[1, 1:15] = Sd(5)
        a[2, 1:15] = Au(2)
        a[3, 2:14] = Sd(4)
        a[4, 1:15] = Sd(1)
        for y0, y1 in ((5, 22), (27, 44)):
            a[y0:y1 + 1, 2:14] = Sd(1)  # the door frame in shade
            a[y0 + 1:y1, 3:13] = Sd(3)
            a[y0 + 1, 3:13] = Sd(4)
            a[y0 + 1:y1, 3] = Sd(4)
            a[y0 + 1:y1, 12] = Sd(2)
            a[y1 - 1, 3:13] = Sd(2)
            a[y0 + 3:y1 - 2, 5:11] = Sd(2)  # the raised inner panel
            a[y0 + 3:y1 - 2, 5] = Sd(4)
            a[y0 + 3, 5:11] = Sd(4)
            a[y0 + 4:y1 - 3, 6:10] = Sd(3)
            for hy in (y0 + 3, y1 - 5):  # brass hinges on the left
                a[hy:hy + 2, 2:5] = Au(2)
                a[hy, 2:5] = Au(3)
            a[(y0 + y1) // 2 + 1:(y0 + y1) // 2 + 4, 11] = Au(3)  # a brass pull
            a[(y0 + y1) // 2 + 1, 11] = Au(4)
        for x in range(4, 12, 2):  # the vent slots in the rail between the doors
            a[23:26, x] = O
        a[23, 3:13] = Sd(4)
        a[26, 3:13] = Sd(1)
        a[45, 1:15] = Sd(2)
        a[46, 1:15] = Sd(1)
        return a
    a = np.zeros((32, 16), np.uint8)
    a[0:10, :] = K(3) if kind != "kstove" else K(1)
    a[1, :] = K(4) if kind != "kstove" else K(2)
    a[0, :] = O
    a[9, :] = K(2)
    a[10, :] = O
    a[11:31, :] = Sd(3)
    a[31, :] = O
    a[11, :] = Sd(4)

    def door(y0, y1, handle_x=10):
        a[y0:y1 + 1, 3:13] = Sd(2)
        a[y0 + 1:y1, 4:12] = Sd(3)
        a[y0 + 1:y1, 4] = Sd(4)
        a[y0 + 1, 4:12] = Sd(4)
        a[y1 - 1, 4:12] = Sd(2)
        a[y0 + 3, 3:6] = Au(2)  # hinges
        a[y1 - 4, 3:6] = Au(2)
        a[(y0 + y1) // 2:(y0 + y1) // 2 + 3, handle_x] = Au(3)  # handle
        a[(y0 + y1) // 2, handle_x] = Au(4)
    if kind == "kcounter":
        a[12:15, 3:13] = Sd(2)  # a drawer with a brass pull
        a[13, 3:13] = Sd(4)
        a[14, 7:9] = Au(3)
        door(16, 29)
        a[3:7, 3:8] = I("bark", 3)  # a bread board and a loaf
        a[3, 3:8] = I("bark", 4)
        a[2:5, 4:7] = Am(2)
        a[2, 5] = Am(3)
        a[5, 9:13] = K(2)
        a[4:6, 10:12] = Cr(3)
    elif kind == "ksink":
        a[2:8, 2:14] = K(2)
        a[3:7, 3:13] = I("water", 3)
        a[3, 3:13] = I("water", 5)
        a[6, 3:13] = I("water", 2)
        a[0:3, 8] = Au(3)  # the brass tap, a spout over the basin
        a[0, 8:11] = Au(2)
        a[1:3, 10] = Au(2)
        a[12:15, 3:13] = Sd(2)
        a[13, 3:13] = Sd(4)
        a[14, 7:9] = Au(3)
        door(16, 29)
    elif kind == "kstove":  # an iron range: pipe, hob, oven door with hinges and handle, ash drawer
        a[0:10, :] = K(1)
        a[0, :] = O
        a[1:3, 9:13] = K(3)  # the flue pipe into the wall
        a[1:3, 9] = K(4)
        a[0, 9:13] = O
        a[3, 8:14] = Au(2)  # brass collar
        a[3:5, 8:14] = np.where(a[3:5, 8:14] == Au(2), Au(2), K(2))
        a[3, 8] = Au(3)
        a[4:9, 2:7] = O  # hot plates
        a[4, 3:6] = K(2)
        a[8, 3:6] = K(2)
        a[5:8, 2] = K(2)
        a[5:8, 6] = O
        a[5:7, 4] = K(3)  # lit plate centre
        a[5, 9:14] = K(2)  # a kettle seat
        a[6:9, 9:14] = O
        a[6, 10:13] = K(2)
        a[9, :] = K(3)  # lit front edge of the hob
        a[10, :] = O
        a[11:31, :] = K(1)
        a[11, :] = Au(2)  # towel rail
        a[11, 2:5] = Au(3)
        a[12, 1:15] = K(2)
        a[13:27, 3:13] = K(2)  # oven door frame
        a[14:26, 4:12] = O
        a[14, 4:12] = K(1)
        a[14:26, 4] = K(1)
        a[17:22, 6:10] = K(2)  # a small glass in the door
        a[18:21, 7:9] = Gl(0) if False else O
        a[18, 7] = Au(3)
        a[15, 3:6] = Au(2)  # hinges
        a[24, 3:6] = Au(2)
        a[15, 3] = Au(3)
        a[16:19, 11] = Au(3)  # door handle
        a[16, 11] = Au(4)
        a[27, 1:15] = K(2)
        a[28:30, 3:13] = O  # ash drawer
        a[28, 3:13] = K(2)
        a[29, 7:9] = Au(3)
        a[11:30, 1] = K(2)
        a[11:30, 14] = O
    return a


# ------------------------------------------------------------------ display case, stand


def display_case():
    a = np.zeros((44, 32), np.uint8)
    ds.box(a, 0, 0, 31, 22, Gl(2), Au(1))
    a[1, 1:31] = Au(3)
    a[2:20, 1:31] = Gl(1)
    for y in range(2, 20):
        for x in range(1, 31):
            if (x - y) % 11 in (0, 1):
                a[y, x] = Gl(3)
    # the cloth at the bottom of the case, a lit top edge and folds
    a[14:20, 1:31] = Cl(2)
    a[14, 1:31] = Cl(3)
    for x in range(3, 30, 5):
        a[16:19, x] = Cl(1)
    a[19, 1:31] = Cl(1)
    # a gem, faceted, on the cloth
    a[10:14, 4:8] = Az(3)
    a[10, 5:7] = Az(4)
    a[11, 4] = Az(4)
    a[12:14, 6:8] = Az(2)
    a[13, 4:6] = Az(1)
    a[14, 5:8] = O1
    # a shard of pottery
    for (y, x0, x1) in ((9, 12, 15), (10, 11, 17), (11, 11, 18), (12, 12, 18), (13, 13, 17)):
        a[y, x0:x1 + 1] = Am(2)
        a[y, x0] = Am(3)
    a[10, 12:15] = Am(3)
    a[11, 13:17:2] = Au(2)  # a painted band
    a[12, 16:18] = Am(1)
    a[14, 13:18] = O1
    # a coin: a gold disc with a ring
    a[9:14, 22:26] = Au(3)
    a[9, 23:25] = Au(4)
    a[10:13, 22] = Au(4)
    a[13, 23:25] = Au(2)
    a[10:13, 25] = Au(2)
    a[11, 23:25] = Au(2)
    a[14, 23:26] = O1
    # a fossil: an ammonite spiral on a pale stone
    a[6:12, 26:30] = Cr(3)
    a[6, 27:29] = Cr(4)
    a[7:11, 27:29] = Cr(2)
    a[8:10, 28] = Cr(4)
    a[9, 27] = Cr(4)
    a[11, 27:29] = Cr(1)
    a[12, 26:30] = O1
    a[20, 1:31] = Au(2)
    a[21, 1:31] = Au(1)
    ds.box(a, 1, 22, 30, 43, K(3))
    a[23, 2:30] = Lw(4)
    for y in range(26, 41):
        a[y, 4:28] = K(2) if y in (26, 40) else K(3)
        a[y, 4] = K(2)
        a[y, 27] = Lw(4)
    a[32:35, 13:19] = Au(2)  # a brass plate with a rune
    a[32, 13:19] = Au(3)
    a[33, 15:17] = Au(4)
    return a


def stand_dwarf():
    a = np.zeros((32, 16), np.uint8)
    ds.box(a, 2, 18, 13, 31, K(3))
    a[19, 3:13] = Lw(5)
    a[20, 3:13] = K(4)
    a[21:30, 3] = K(4)
    a[21:30, 12] = K(2)
    a[22, 3:13] = Au(2)  # a brass band
    a[22, 3:6] = Au(3)
    a[25:28, 7:9] = Au(2)  # a lamp rune
    a[24, 7:9] = Au(3)
    a[28, 4:12] = K(2)
    a[12:18, 7:9] = Au(2)  # the brass post
    a[12:18, 7] = Au(3)
    a[17, 5:11] = Au(1)  # a collar
    for y in range(4, 12):  # the slanted lectern and the open catalogue
        x0, x1 = 2 + (11 - y) // 3, 13 - (11 - y) // 3
        a[y, x0 - 1:x1 + 2] = Au(1)
        a[y, x0:x1 + 1] = Cr(4) if y > 4 else Cr(3)
        a[y, 7:9] = Cr(3)
    a[11, 1:15] = Au(2)
    a[11, 1:5] = Au(3)
    a[6, 3:6] = Cr(2)
    a[8, 10:13] = Cr(2)
    a[7, 3:5] = Cr(2)
    a[9, 11:13] = Cr(2)
    a[10, 6] = Cl(2)  # a ribbon
    return a


def main():
    write_cases()
    save("shelf-side", shelf_side())
    save("low-shelf", low_shelf())
    for k in ("left", "mid", "mid-b", "right"):
        save("counter-" + k, counter(k))
    for w, n in ((32, "hearth"), (48, "hearth-wide")):
        save(n, hearth(w, False))
        save(n + "-lit", hearth(w, True))
    for k in ("kcounter", "ksink", "kstove", "klarder"):
        save(k, kitchen(k))
    save("display-case", display_case())
    save("stand-dwarf", stand_dwarf())
    px.write_indexed(ds.sheet(ds.load()), os.path.join(HERE, "set-sheet.png"))
    print("done")


if __name__ == "__main__":
    main()

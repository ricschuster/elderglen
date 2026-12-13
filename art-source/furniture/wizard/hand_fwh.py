"""FWh (note 130): the hand draw round on the wizard furniture set.

The same method as the Brimmer and dwarf hand rounds (`../brimmer/hand_fbh.py`, whose `Pic` and
ops are imported here, and `../dwarf/hand_fdh.py`): every texture mark is placed one by one
from a hand written list and judged at 8x, in place of the seed's procedural texture (the
evenly spaced star pairs, the repeating valance scallops, the even stone blocks, the upright
book row). Shapes, silhouettes and palette ramps are kept from the FWr reviewer pass pictures
as committed (`FWR`, read with `git show`), so a rerun gives the same result. The PNGs are the
source again afterwards; this script keeps the method in the repo.

    python3 art-source/furniture/wizard/hand_fwh.py [NAME ...] [--view] [--review]

With no names it redraws every piece in `LISTS`. One shape fix comes first: the walnut table
(`table_base`) is redrawn so its top reads as a wide horizontal surface seen from above (the
FWr top read as an upright board): a deeper top face with lit back and left rims, a thin
front lip, the runner lying on it and rolling over the lip, the open book lying flat, the
turned legs and brass feet as FWr drew them. Ops besides FBh's (`on`, `flat`, `line`, `m`,
`p`, `dash`, `dashv`), coordinates in picture pixels:

- `ink RAMP STEP X,Y X,Y ...`: a hand placed line of one colour through the points, touching
  only pixels whose ramp is in the `on` set (a fold, a crease, a lit edge);
- `rect X0 Y0 X1 Y1 RAMP STEP`: every drawn pixel in the box that is not an outline set to one
  colour;
- `unstar X0 Y0 X1 Y1`: the seed's star pairs in the box taken out (a cream pixel with at most
  one cream neighbour, the brass pixels touching it and the dark glow pixels round it), each
  filled from its neighbours, so the twinkles can be placed by hand;
- `tw X Y SHAPE RAMP STEP`: a hand placed twinkle, a light centre (cream 4) with mid tone arms
  in RAMP STEP: `1` a lone mid pixel, `2` light with an arm to the right, `3` light with arms
  above and below, `4` light with arms left and right;
- `course Y H X0 X1 W ...`: one course of hearth stones from column X0, rows Y to Y+H-1, each W
  a block width (`c` a chipped top right corner, `d` a darker block, `l` a lighter one): lit
  top row and left column, shaded right column and bottom row, an outline joint after each
  block, stopped at column X1;
- `block NAME X Y`: hand drawn rows from `BLOCKS` (`.` leaves the pixel).

After the list, FBh's orphan sweep. The turned rug is the hand drawn rug on its side
(`star-rug-1` is the transpose of `star-rug-0`, light still from the top left).

`--view` writes 8x crops to `FWH_VIEW` (default `art-source/build/review/fwh-crops`).
`--review` writes `art-source/build/review/fwh-room.png` (every piece and turn on the floor,
unlit and lit, a human and a Brimmer) and `fwh-before-after.png` (3x, FWr above FWh).
"""
import os
import sys
from collections import Counter

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fw as fw  # noqa: E402  (puts the Brimmer folder on the path)
import hand_fwr as fwr  # noqa: E402
import hand_fbh as fbh  # noqa: E402
from hand_fw import px, I  # noqa: E402

FWR = "6405ce6d"  # the commit holding the FWr reviewer pass pictures
REVIEW_DIR = fwr.REVIEW_DIR
VIEW = os.environ.get("FWH_VIEW", os.path.join(REVIEW_DIR, "fwh-crops"))
O = fbh.OUTLINE


def fwr_pic(name):
    old, fwr.FWB = fwr.FWB, FWR
    try:
        return fwr.fwbpic(name)
    finally:
        fwr.FWB = old


class Pic(fbh.Pic):
    def drawn(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h and self.a[y, x] not in (0, O)

    def op_ink(self, r, s, *points):
        p = fbh.pts(points)
        for a, b in zip(p, p[1:] or p):
            for x, y in fbh.segment(a, b):
                if self.drawn(x, y) and self.rs(x, y)[0] in self.ramps:
                    self.set(x, y, r, int(s))

    def op_rect(self, x0, y0, x1, y1, r, s):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                if self.drawn(x, y):
                    self.set(x, y, r, int(s))

    def op_unstar(self, x0, y0, x1, y1):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        cream = {I("cream", 3), I("cream", 4)}
        brass = {I("gold", 2), I("gold", 3)}
        inbox = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)
                 if 0 <= x < self.w and 0 <= y < self.h]
        near = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
        hit = set()
        for x, y in inbox:
            if self.a[y, x] in cream:
                n = sum(1 for dx, dy in near if 0 <= x + dx < self.w and 0 <= y + dy < self.h
                        and self.a[y + dy, x + dx] in cream)
                if n <= 1:
                    hit.add((x, y))
        for x, y in list(hit):
            for dx, dy in near:
                xx, yy = x + dx, y + dy
                if (xx, yy) in inbox and self.a[yy, xx] in brass:
                    hit.add((xx, yy))
        halo = {I("azure", 0), I("limewash", 0), I("wool", 0), I("linen", 0)}
        ring = set()
        for x, y in hit:
            for dx, dy in near:
                xx, yy = x + dx, y + dy
                if (xx, yy) in inbox and (xx, yy) not in hit and self.a[yy, xx] in halo:
                    ring.add((xx, yy))
        hit |= ring
        for x, y in sorted(hit, key=lambda q: (q[1], q[0])):
            c = Counter(int(self.a[y + dy, x + dx]) for dx, dy in near
                        if 0 <= x + dx < self.w and 0 <= y + dy < self.h
                        and (x + dx, y + dy) not in hit
                        and self.a[y + dy, x + dx] not in (0, O))
            if c:
                self.a[y, x] = c.most_common(1)[0][0]

    def op_tw(self, x, y, shape, r, s):
        x, y, s = int(x), int(y), int(s)
        arms = {"1": [], "2": [(1, 0)], "3": [(0, -1), (0, 1)], "4": [(-1, 0), (1, 0)]}[shape]
        if shape == "1":
            self.set(x, y, r, s)
            return
        self.set(x, y, "cream", 4)
        for dx, dy in arms:
            if self.drawn(x + dx, y + dy):
                self.set(x + dx, y + dy, r, s)

    def op_course(self, y, h, x0, x1, *blocks):
        y, h, x, x1 = int(y), int(h), int(x0), int(x1)
        for b in blocks:
            w = int(b.rstrip("cdl"))
            mark = b.lstrip("0123456789")
            k = mark.count("l") - mark.count("d")
            lit, body, shd = 3 + k, 2 + k, 1 + k
            for dx in range(w):
                for dy in range(h):
                    xx = x + dx
                    if xx > x1:
                        continue
                    if (dx == 0 and dy < h - 1) or (dy == 0 and dx < w - 1):
                        st, r = lit, "wool"
                    elif dx == w - 1 or dy == h - 1:
                        st, r = shd, "wool"
                    else:
                        st, r = body, "wool"
                    if dy == h - 1 and dx >= w // 2:
                        r, st = "stone", 1
                    self.set(xx, y + dy, r, st)
            if "c" in mark and x + w - 1 <= x1:
                self.a[y, x + w - 1] = O
            if x + w <= x1:
                for dy in range(h):
                    self.a[y + dy, x + w] = O
            x += w + 1

    def op_block(self, name, x0, y0):
        key, rows = BLOCKS[name]
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                x, y = int(x0) + dx, int(y0) + dy
                if 0 <= x < self.w and 0 <= y < self.h:
                    if ch == "#":
                        self.a[y, x] = O
                    else:
                        self.set(x, y, *key[ch])


# ---------------------------------------------------------------- the table's shape fix
def table_base(turn):
    """The walnut table redrawn as a horizontal top seen from above: the top face fills rows 9
    to 31 (four rows deeper than FWr), lit along its back and left rims, shaded on the right,
    a one row lit lip and one row of edge under it; the apron, the turned legs and the brass
    feet as FWr drew them. The runner lies on the top from just inside the back rim (a plum
    band and a fringe at its back end), rolls over the lip in a lit fold and hangs over the
    front to a brass hem and tassel. Turn 1 lays it on the left. Grain, folds and twinkles
    follow in the mark lists."""
    wd = [I("post", 0), I("post", 1), I("post", 2), I("post", 3), I("siding", 4)]
    az = [I("azure", k) for k in range(4)]
    br = [I("gold", k) for k in range(5)]
    a = np.zeros((48, 32), np.uint8)
    a[9, 1:31] = O
    a[10:34, 0] = O
    a[10:34, 31] = O
    a[10:31, 1:31] = wd[3]
    a[10, 1:31] = wd[4]
    a[11:31, 1] = wd[4]
    a[11:31, 30] = wd[2]
    a[31, 1:31] = wd[4]            # the front lip catching the light
    a[32, 1:31] = wd[1]            # the edge, one row
    a[32, 1] = wd[2]
    a[33, 1:31] = O
    # the apron under the overhang and the turned legs, as FWr
    a[34:37, 3] = O
    a[34:37, 28] = O
    a[34:36, 4:28] = wd[1]
    a[34, 4:28] = wd[0]
    a[36, 4:28] = O
    prof = [(37, 1), (38, 0), (39, 1), (40, 1), (41, 1), (42, 0), (43, 0), (44, 1), (45, 0)]
    for lx in (6, 25):
        a[34:37, lx - 2] = O
        a[34:37, lx + 2] = O
        a[34:36, lx - 1:lx + 2] = [wd[4], wd[3], wd[2]]
        for y, hw in prof:
            a[y, lx - hw - 1] = O
            a[y, lx + hw + 1] = O
            a[y, lx - hw:lx + hw + 1] = wd[3]
            if hw:
                a[y, lx - 1] = wd[4]
                a[y, lx + 1] = wd[2]
        a[46, lx - 2:lx + 3] = [O, br[3], br[2], br[1], O]
        a[47, lx - 2:lx + 3] = O
    # the runner: on the top rows 12 to 30, over the lip 31 to 32, hanging 33 to 43
    cx = 19 if turn == 0 else 12
    cm = np.zeros((48, 32), bool)
    cm[12:31, cx - 6:cx + 7] = True
    cm[31:41, cx - 7:cx + 8] = True
    for y, k in ((41, 6), (42, 4), (43, 2)):
        cm[y, cx - k:cx + k + 1] = True
    for y in range(12, 44):
        for x in range(32):
            if not cm[y, x]:
                continue
            edge = any(not cm[y + dy, x + dx] for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
                       if 0 <= y + dy < 48 and 0 <= x + dx < 32)
            if edge:
                a[y, x] = O
            elif y < 31:
                a[y, x] = az[1]    # dusky indigo lying in the light
            elif y == 31:
                a[y, x] = az[3]    # the fold rolling over the lit lip
            elif y == 32:
                a[y, x] = az[2]
            else:
                a[y, x] = az[0]    # the hanging part in its own shade
    a[13:31, cx - 5] = az[2]       # lit left edge lying on the top
    a[13:31, cx + 5] = az[0]
    a[33:41, cx - 6] = az[1]       # lit left edge of the hanging part
    a[13:31, cx + 7] = wd[2]       # the cloth's thin shadow on the wood
    for x in range(cx - 5, cx + 6, 2):   # the fringe at its back end
        a[11, x] = az[1]
    for x in range(32):            # a brass hem along the hanging edge
        ys = [y for y in range(33, 44) if cm[y, x] and a[y, x] != O]
        if ys:
            a[max(ys), x] = br[2]
    a[44, cx - 1:cx + 2] = [O, br[3], O]      # the tassel
    a[45, cx - 1:cx + 2] = [O, br[2], O]
    a[46, cx] = O
    return a


# ---------------------------------------------------------------- hand drawn blocks
OBJ_KEY = {"W": ("cream", 4), "w": ("cream", 3), "v": ("cream", 2), "k": ("cream", 1),
           "r": ("cloth", 3), "R": ("cloth", 2), "q": ("cloth", 1), "S": ("post", 1),
           "s": ("post", 2), "G": ("gold", 3), "g": ("gold", 2), "h": ("gold", 1),
           "H": ("gold", 4), "K": ("crop", 4), "j": ("crop", 3), "J": ("crop", 2),
           "z": ("crop", 1), "a": ("azure", 0), "c": ("azure", 1)}
# an open book lying flat, seen from above: the pages dip to the spine in a light V, two
# lines of writing a page, the madder cover showing below the pages, its shadow lower right
OPEN_BOOK = [
    ".###.....###..",
    "#WWW#...#www#.",
    "#WWWW###wwww#s",
    "#WvvWvkvwvvw#s",
    "#WWWWvkvwwww#s",
    "#WWvvvkvwvwv#s",
    "#rRRRRqRRRRq#s",
    ".###########ss",
    "..ssssssssssss",
]
# a closed book lying flat: green cover lit on its top left, a brass band across the spine,
# the page block showing along its front
CLOSED_BOOK = [
    "#######.",
    "#KKjjjJ#",
    "#gggggg#s",
    "#jjjjJz#s",
    "#wwwwwv#s",
    "########s",
    ".sssssss",
]
# the brass astrolabe lying on the runner: a ring with its pin, a shadow on the cloth
ASTROLABE = [
    ".###..",
    "#HGg#.",
    "#G#h#a",
    "#ghh#a",
    ".###aa",
]
BOOK_KEY = {"R": ("cloth", 3), "r": ("cloth", 2), "A": ("azure", 2), "a": ("azure", 1),
            "C": ("cream", 4), "c": ("cream", 3), "K": ("crop", 4), "k": ("crop", 3),
            "E": ("sage", 3), "e": ("sage", 2), "P": ("root", 3), "p": ("root", 2),
            "g": ("gold", 2), "b": ("post", 0), "m": ("trim", 1)}
# the top shelf's books by hand: a tall madder book with brass bands, a blue one, a short
# cream one, a green book leaning on a tall teal one, a gap, a plum book
SHELF_BOOKS = [
    "Rr#mmmmmmmmmm#Ee#mmmmm",
    "Rr####bbbbb###Ee#bbbbb",
    "gg#Aa#bbbb#Kk#Ee#bbbbb",
    "Rr#Aa####b#Kk#Ee#####b",
    "Rr#Aa#Cc##Kk##Ee##Pp#b",
    "Rr#Aa#Cc##Kk##Ee##Pp#b",
    "Rr#Aa#gg##Kk##Ee##gg#b",
    "gg#Aa#Cc#Kk#b#Ee##Pp#b",
    "Rr#Aa#Cc#Kk#b#Ee##Pp#b",
    "Rr#Aa#Cc#Kk#b#Ee##Pp#b",
]
BLOCKS = {
    "open-book": (OBJ_KEY, OPEN_BOOK),
    "closed-book": (OBJ_KEY, CLOSED_BOOK),
    "astrolabe": (OBJ_KEY, ASTROLABE),
    "shelf-books": (BOOK_KEY, SHELF_BOOKS),
}

# ---------------------------------------------------------------- the mark lists
# the walnut top: boards running across (two joints), hand placed grain and two knots, a few
# lit streaks; the runner's plum bands and soft folds, twinkles light and mid
TABLE_0 = """
on post
line -2 2,16 12,16
line -2 26,16 29,16
line -2 2,24 12,24
line -2 26,23 29,23
line -1 3,12 7,12 10,13
line -1 4,19 8,19 11,20
line -1 3,22 6,22
line -1 2,28 6,28 9,27 12,27
line -1 27,13 29,13
line -1 27,19 29,20
line -1 26,27 29,27
m knot-s 10 21
m knot-s 27 29
line 1 3,18 6,18
line 1 6,26 10,26
line 1 27,25 29,25
on azure
ink root 3 14,13 24,13
ink root 2 14,14 24,14
ink root 2 13,38 25,38
ink root 1 13,39 25,39
ink azure 0 17,18 18,22 18,26
ink azure 2 16,19 17,23
ink azure 0 22,24 21,28
ink limewash 0 15,34 15,37
ink azure 1 14,34 14,36
ink limewash 0 20,33 20,37
ink azure 1 19,34 19,36
ink limewash 0 24,34 24,37
tw 16 27 3 azure 3
tw 22 18 2 azure 3
tw 21 35 4 azure 2
tw 17 40 1 azure 2
tw 24 31 1 cream 3
block open-book 2 13
block closed-book 3 24
block astrolabe 17 16
"""

TABLE_1 = """
on post
line -2 2,15 5,15
line -2 19,15 29,15
line -2 2,23 5,23
line -2 19,23 29,23
line -1 20,12 24,12 27,13
line -1 21,18 25,18 28,19
line -1 19,21 22,21
line -1 21,26 24,27
line -1 2,13 4,13
line -1 2,19 4,19
line -1 2,28 4,28
m knot-s 25 21
line 1 20,17 23,17
line 1 22,25 26,25
on azure
ink root 3 7,13 17,13
ink root 2 7,14 17,14
ink root 2 6,38 18,38
ink root 1 6,39 18,39
ink azure 0 10,17 11,21 11,24
ink azure 2 9,18 10,22
ink azure 0 15,25 14,29
ink limewash 0 8,34 8,37
ink azure 1 7,34 7,36
ink limewash 0 13,33 13,37
ink azure 1 12,34 12,36
ink limewash 0 17,34 17,37
tw 9 27 3 azure 3
tw 15 19 2 azure 3
tw 10 35 4 azure 2
tw 15 40 1 azure 2
tw 7 31 1 cream 3
block astrolabe 11 23
block open-book 17 12
block closed-book 21 22
"""

# the chairs: a lit seat top, a twisted plum piping along the seat front, the seed's star
# pairs taken off the cloth back and twinkles placed by hand
CHAIR_0 = """
unstar 3 4 13 19
on wool,linen,root
tw 7 8 3 linen 2
tw 10 14 2 linen 1
tw 5 16 1 linen 1
tw 11 6 1 linen 2
on azure,silver,limewash
rect 2 21 13 21 azure 2
rect 2 21 3 21 azure 3
p 13 21 azure 1
p 2 22 root 4
p 3 22 root 3
p 4 22 root 4
p 5 22 root 3
p 6 22 root 4
p 7 22 root 3
p 8 22 root 4
p 9 22 root 3
p 10 22 root 4
p 11 22 root 3
p 12 22 root 3
p 13 22 root 2
rect 2 23 13 23 azure 1
p 13 23 azure 0
tw 6 21 2 azure 3
"""

CHAIR_1 = """
on azure,silver,limewash
rect 2 19 9 19 azure 2
p 2 19 azure 3
p 3 19 azure 3
p 2 22 root 4
p 3 22 root 3
p 4 22 root 4
p 5 22 root 3
p 6 22 root 4
p 7 22 root 3
p 8 22 root 3
p 9 22 root 2
tw 5 19 2 azure 3
"""

CHAIR_2 = """
unstar 4 3 12 22
on azure,silver,limewash
tw 6 7 3 azure 3
tw 9 12 2 azure 3
tw 5 16 1 azure 3
tw 10 18 3 azure 3
tw 7 21 1 azure 2
p 1 21 azure 2
p 2 21 azure 2
p 13 21 azure 2
p 14 21 azure 2
p 1 22 root 4
p 2 22 root 3
p 13 22 root 4
p 14 22 root 3
"""

# the canopy bed: the seed's star rows taken off the valance, the curtain and the cover, soft
# pleats in the valance at uneven spacing, two folds in the curtain, folds across the cover
# from the turned down sheet, twinkles by hand
BED_0 = """
unstar 1 4 46 20
unstar 4 32 43 38
on wool,linen,root
ink wool 0 9,5 9,7
ink linen 1 8,5 8,6
ink wool 0 16,6 16,8
ink linen 1 15,6 15,7
ink wool 0 27,5 27,7
ink linen 1 26,5 26,6
ink wool 0 35,6 35,8
ink linen 1 34,6 34,7
ink wool 0 41,5 41,7
ink wool 0 12,12 13,17 13,19
ink linen 0 11,13 12,17
ink wool 0 34,12 33,16 34,19
ink linen 0 33,12 32,16
tw 20 6 2 linen 2
tw 38 5 1 linen 2
tw 23 15 3 linen 2
tw 39 13 2 linen 1
tw 17 18 1 linen 1
tw 29 11 1 linen 2
on azure,silver,limewash
ink azure 1 12,33 14,35 15,37
p 16 37 azure 0
p 15 36 azure 0
ink azure 1 24,33 23,35 23,37
p 22 37 azure 0
ink azure 1 33,33 35,35 36,37
p 37 37 azure 0
p 36 36 azure 0
ink azure 2 5,32 12,32
ink azure 2 18,32 21,32
tw 8 35 3 azure 3
tw 19 34 2 azure 3
tw 29 36 1 azure 3
tw 40 34 2 azure 2
"""

BED_1 = """
unstar 1 4 30 20
unstar 4 32 27 53
on wool,linen,root
ink wool 0 9,5 9,7
ink linen 1 8,5 8,6
ink wool 0 18,6 18,8
ink linen 1 17,6 17,7
ink wool 0 25,5 25,7
ink wool 0 11,12 12,17 12,19
ink linen 0 10,13 11,17
tw 20 6 2 linen 2
tw 17 15 3 linen 2
tw 22 11 1 linen 2
on azure,silver,limewash
ink azure 2 5,32 10,32
ink azure 2 15,32 19,32
ink azure 1 9,34 11,40 11,46 10,51
p 12 41 azure 0
p 12 42 azure 0
p 11 51 azure 0
ink azure 1 19,35 18,41 19,47
p 19 42 azure 0
p 20 47 azure 0
tw 6 38 3 azure 3
tw 15 36 2 azure 3
tw 22 44 1 azure 3
tw 13 50 2 azure 2
tw 7 46 1 azure 3
"""

# the star rug: a woven border (over and under, lit and shaded dashes offset row by row), the
# ring's lit arc on its upper left and four brass beads on it, the seed's stray stars taken off
# the field and twinkles placed by hand
RUG = """
on linen,wool,root
dash 1 1 3-4 9-10 15-16 21-22 27-28 33-34 39-40 45-46 51-52 57-58
dash -1 2 6-7 12-13 18-19 24-25 30-31 36-37 42-43 48-49 54-55
dash 1 45 5-6 11-12 17-18 23-24 29-30 35-36 41-42 47-48 53-54
dash -1 46 8-9 14-15 20-21 26-27 32-33 38-39 44-45 50-51 56-57
dashv 1 1 4-5 10-11 16-17 22-23 28-29 34-35 40-41
dashv -1 2 7-8 13-14 19-20 25-26 31-32 37-38
dashv -1 62 5-6 11-12 17-18 23-24 29-30 35-36 41-42
unstar 3 4 19 43
unstar 45 4 60 43
unstar 19 4 45 6
unstar 19 36 45 43
on silver,azure,limewash
tw 8 9 3 azure 3
tw 14 15 2 azure 3
tw 6 26 1 azure 3
tw 11 34 4 azure 3
tw 16 39 1 azure 2
tw 52 8 2 azure 3
tw 57 17 1 azure 3
tw 50 28 3 azure 3
tw 55 36 2 azure 3
tw 47 41 1 azure 2
tw 24 5 1 azure 3
tw 40 41 1 azure 3
on gold
ink gold 3 21,12 23,9 26,7 29,6
ink gold 3 18,19 17,22 17,27
p 28 6 gold 4
p 17 24 gold 4
p 45 22 gold 4
p 32 39 gold 4
"""

# the brass hearth: the lintel course and the base course relaid with uneven blocks, chips
# and worn nicks on the piers by hand
HEARTH = """
course 23 3 1 30 5 8c 6d 3 5
course 45 2 1 30 7 4d 9 5c 3
on wool
p 5 27 timber 0
m nick 3 29
p 30 32 timber 0
m nick 27 29
m nick 2 34
m nick 28 38
m nick 4 39
line -1 27,33 28,34
"""

SHELF = """
block shelf-books 5 6
"""

LISTS = {
    "brass-table-0": TABLE_0,
    "brass-table-1": TABLE_1,
    "starry-chair-0": CHAIR_0,
    "starry-chair-1": CHAIR_1,
    "starry-chair-2": CHAIR_2,
    "canopy-bed-0": BED_0,
    "canopy-bed-1": BED_1,
    "star-rug-0": RUG,
    "star-rug-1": None,  # the transpose of star-rug-0
    "brass-hearth-0": HEARTH,
    "brass-hearth-0-lit": HEARTH,
    "book-shelf-0": SHELF,
}


def draw(name):
    if LISTS[name] is None:
        return draw("star-rug-0").T.copy()
    if name.startswith("brass-table-"):
        base = table_base(int(name[-1]))
    else:
        base = fwr_pic(name)
    pic = Pic(base)
    pic.run(LISTS[name])
    return pic.a


def review(built):
    unlit, lit = fw.room(built, False), fw.room(built, True)
    stand = list(fw.NAMES)
    half = len(stand) // 2 + 1
    rows = [[fwr.big(unlit, 3), fwr.big(lit, 3)]]
    for part in (stand[:half], stand[half:]):
        rows.append([fwr.big(fwr.floor_strip(built, part, 420), 3)])
    pad = 12
    W = max(sum(p.width + pad for p in r) + pad for r in rows)
    H = sum(max(p.height for p in r) + pad for r in rows) + pad
    out = Image.new("RGBA", (W, H), (50, 46, 44, 255))
    y = pad
    for r in rows:
        x = pad
        for p in r:
            out.alpha_composite(p, (x, y))
            x += p.width + pad
        y += max(p.height for p in r) + pad
    os.makedirs(REVIEW_DIR, exist_ok=True)
    out.save(os.path.join(REVIEW_DIR, "fwh-room.png"))
    names = list(LISTS)
    before = {n: fwr_pic(n) for n in names}
    wid = sum(before[n].shape[1] + 4 for n in names) + 50
    strips = [fwr.floor_strip(before, names, wid), fwr.floor_strip(built, names, wid)]
    ba = Image.new("RGBA", (wid * 3 + 24, 96 * 6 + 36), (50, 46, 44, 255))
    ba.alpha_composite(fwr.big(strips[0], 3), (12, 12))
    ba.alpha_composite(fwr.big(strips[1], 3), (12, 24 + 288))
    ba.save(os.path.join(REVIEW_DIR, "fwh-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, "fwh-room.png"), "and fwh-before-after.png")


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(LISTS)
    built = {}
    for n in names:
        a = draw(n)
        path = os.path.join(HERE, n + ".png")
        old = px.read_indexed(path)
        assert old.shape == a.shape, (n, old.shape, a.shape)
        px.write_indexed(a.astype(old.dtype), path)
        built[n] = a
    print("wrote", len(built))
    if "--view" in sys.argv:
        fwr.VIEW = VIEW
        fwr.view(built)
    if "--review" in sys.argv:
        review({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fw.NAMES})


if __name__ == "__main__":
    main()

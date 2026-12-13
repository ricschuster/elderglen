"""FEh (note 130): the hand draw round on the elf furniture set.

The same method as the Brimmer, dwarf and wizard hand rounds (`../brimmer/hand_fbh.py`, whose
`Pic`, ops and orphan sweep are imported here, and `../wizard/hand_fwh.py`, whose `ink` and
`rect` ops are reused): every texture mark is placed one by one from a hand written list and
judged at 8x, in place of the seed's procedural texture (the reed weave's even period, the
evenly spaced table rings, the rug's repeating sprigs and border, the hearth dome's stone
noise). Shapes, silhouettes and palette ramps are kept from the FEr reviewer pass pictures as
committed (`FER`, read with `git show`), so a rerun gives the same result. The PNGs are the
source again afterwards; this script keeps the method in the repo.

    python3 art-source/furniture/elf/hand_feh.py [NAME ...] [--view] [--review]

Two shape fixes come first: the grown bed's side turn (`bed_side`) and the window bench's side
turn (`bench_side`) still read as tall framed cabinets at 1x. Both are redrawn whole from hand
written rows (`BED_1_ROWS`, `BENCH_1_ROWS`, elf seed key letters) as the piece seen from above: the top
fills the picture, one low grown end (the headboard, the bench back rail) along one side, the
near side a thin rail with the cover or the near scroll arm showing, short legs.

Ops besides FBh's (`on`, `flat`, `line`, `m`, `p`, `dash`, `dashv`) and FWh's (`ink`, `rect`),
coordinates in picture pixels:

- `row Y X0 LETTERS`: one hand drawn row from column X0, elf seed key letters (`hand_fe.KEY`,
  FEb tones; `.` leaves the pixel, `?` is crop 0, `@` limewash 6, `%` limewash 3);
- `fill X Y RAMP STEP`: the area joined to X,Y inside the outline set to one colour (clears
  the table top before the rings go on by hand);
- `stones Y H X0 W ...`: one course of dome stones from column X0, rows Y to Y+H-1, each W a
  stone width (`d` a darker stone, `l` a lighter one, `c` a chipped top left corner) with a
  dark joint column after it; only stone (silver) pixels are touched, so the arch, the ribs and
  the fire are kept; stones right of column 21 sit a step darker, away from the light;
- `joint Y X0 X1`: a mortar row between courses, stone pixels only;
- `block NAME X Y`: hand drawn rows from `BLOCKS` (elf key letters).

After the list, FBh's orphan sweep. The turned rug is the hand drawn rug on its side
(`leaf-rug-1` is the transpose of `leaf-rug-0`, light still from the top left).

`--view` writes 8x crops to `FEH_VIEW` (default `art-source/build/review/feh-crops`).
`--review` writes `art-source/build/review/feh-room.png` (every piece and turn on the floor,
unlit and lit, a human and a Brimmer, the ground shadow under each standing sprite) and
`feh-before-after.png` (3x, FEr above FEh, the changed pictures).
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "wizard"))
import hand_fe as fe  # noqa: E402
import hand_fer as fer  # noqa: E402  (sets the FEb ash tones on the seed's key)
import hand_fwh as fwh  # noqa: E402  (puts the Brimmer folder on the path)
import hand_fbh as fbh  # noqa: E402
from hand_fe import px, I  # noqa: E402

FER = "af5aa9c0"  # the commit holding the FEr reviewer pass pictures
REVIEW_DIR = fer.REVIEW_DIR
VIEW = os.environ.get("FEH_VIEW", os.path.join(REVIEW_DIR, "feh-crops"))
O = fbh.OUTLINE
EXTRA = {"?": ("crop", 0), "@": ("limewash", 6), "%": ("limewash", 3)}


def L(ch):
    """The palette index of an elf key letter (FEb tones) or one of `EXTRA`."""
    return I(*EXTRA[ch]) if ch in EXTRA else I(*fe.KEY[ch])


def fer_pic(name):
    old, fer.FEB = fer.FEB, FER
    try:
        return fer.feb(name)
    finally:
        fer.FEB = old


def grid(rows, w):
    a = np.zeros((len(rows), w), np.uint8)
    for y, r in enumerate(rows):
        assert len(r) == w, (y, len(r), r)
        a[y] = [0 if c == "." else L(c) for c in r]
    return a


class Pic(fwh.Pic):
    def op_row(self, y, x0, letters):
        for dx, ch in enumerate(letters):
            if ch != ".":
                self.a[int(y), int(x0) + dx] = L(ch)

    def op_fill(self, x, y, r, s):
        m = fer.flood(self.a, (int(y), int(x)))
        self.a[m] = I(r, int(s))

    def stone(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h and self.rs(x, y)[0] == "silver"

    def op_stones(self, y, h, x0, *widths):
        y, h, x = int(y), int(h), int(x0)
        for b in widths:
            w, mark = int(b.rstrip("cdls")), b.lstrip("0123456789")
            k = mark.count("l") - mark.count("d") - (1 if x + w / 2 > 21 else 0)
            hh = h - 1 if "s" in mark else h
            for dx in range(w):
                for dy in range(h):
                    xx, yy = x + dx, y + dy
                    if not self.stone(xx, yy):
                        continue
                    if dy == hh:
                        st = 1
                    elif dx == 0 and dy == 0:
                        st = 5 + k
                    elif dy == 0 or (dx == 0 and dy < hh - 1):
                        st = 4 + k
                    elif dy == hh - 1 or dx == w - 1:
                        st = 2 + k
                    else:
                        st = 3 + k
                    self.set(xx, yy, "silver", max(2, st) if st > 1 else 1)
            if w >= 3 and hh >= 2:  # rounded: the three corners away from the light worn off
                for cx, cy in ((x + w - 1, y), (x, y + hh - 1), (x + w - 1, y + hh - 1)):
                    if self.stone(cx, cy):
                        self.set(cx, cy, "silver", 1)
            if "c" in mark and self.stone(x, y):
                self.set(x, y, "silver", 1)
            for dy in range(h):
                if self.stone(x + w, y + dy):
                    self.set(x + w, y + dy, "silver", 1)
            x += w + 1

    def op_joint(self, y, x0, x1):
        for x in range(int(x0), int(x1) + 1):
            if self.stone(x, int(y)):
                self.set(x, int(y), "silver", 1)

    def op_block(self, name, x0, y0):
        for dy, row in enumerate(BLOCKS[name]):
            for dx, ch in enumerate(row):
                x, y = int(x0) + dx, int(y0) + dy
                if ch != "." and 0 <= x < self.w and 0 <= y < self.h:
                    self.a[y, x] = L(ch)


# ---------------------------------------------------------------- the two shape fixes
# the grown bed's side turn, head on the left: a low grown headboard (its lit top edge seen
# from above, rising three rows over the mattress, a sprout on its tip), the bolster lying
# along it, the turned back sheet, the leaf green cover filling the top and rolling over the
# near edge, a two row ash rail under the hem, short legs; no footboard (the cover rounds off)
BED_1_ROWS = [
    ".OO...OO........................",
    "OedO.OdcO.......................",
    "OdcbOcbaO.......................",
    ".ObaObaO........................",
    "..OO4O..........................",
    ".O542O..........................",
    ".O542O..........................",
    ".O432O..........................",
    ".O432OOOOOOOOOOOOOOOOOOOOOOOOO..",
    ".O432OBBBBBBBBjjjjjjjjjjjjjjjiO.",
    ".O432OBOOBBBCVhjiiiiiiiiiiiiiihO",
    ".O432OBBBCVBCVhiiiiiiiiiiiiiiihO",
    ".O432OBBCCVBCVhiiiiiiiiiiiiiihhO",
    ".O432OBBCCVBCVhiiiiiiiiiiiiiihfO",
    ".O432OBCCCVBCVhiiiiiiiiiiiiiihfO",
    ".O432OBCCCVBCVhiiiiiiiiiiiiiihfO",
    ".O432OBCCCVBCVhiiiiiiiiiiiiiihfO",
    ".O432OBCCCVBCVhiiiiiiiiiiiiiihfO",
    ".O432OBCCCVBCVhiiiiiiiiiiiiiihfO",
    ".O432OBCCCVBCVhiiiiiiiiiiiiiihfO",
    "OO432OBCCCVBCVhiiiiiiiiiiiiiihfO",
    "OeO32OBCCCVBCVhiiiiiiiiiiiiiihfO",
    "OdcO2OBCCCVBCVhiiiiiiiiiiiiihhfO",
    ".ObO2OBCCCVBCVhiiiiiiiiiiiiihhfO",
    ".OOO2OBCCCVBCVhiiiiiiiiiiiiihhfO",
    ".O432OBCCCVBCVhiiiiiiiiiiiiihhfO",
    ".O432OBCCCVBCVhiiiiiiiiiiiiihhfO",
    ".O432OBCCCVBCVhiiiiiiiiiiiihhhfO",
    ".O432OBCCCVBCVhiiiiiiiiiiiihhhfO",
    ".O432OBCCCVBCVhiiiiiiiiiiihhhhfO",
    ".O432OBCCCVBCVhiiiiiiiiiiihhhhfO",
    ".O432OBCCCVBCVhiiiiiiiiiihhhhhfO",
    ".O432OBCCCVBCVhiiiiiiiiiihhhhhfO",
    ".O432OCCVCVBCVhiiiiiiiiihhhhhhfO",
    ".O432OCOOCCBCVhiiiiiiiihhhhhhhfO",
    ".O432OCCCCCBCVhiiiiiiiihhhhhhhfO",
    ".O432OCCCCVBCVhiiiiiiihhhhhhhhfO",
    ".O443OVVVVVVCVhhhhhhhhhhhhhhhhfO",
    ".O321OCCCCCCCCjjjjjjjjjjjjjjjjiO",
    ".O321OCCCCCCCCiiiiiiiiiiiiiiiihO",
    ".O321OVVVVVVVVhhhhhhhhhhhhhhhhfO",
    ".O321OVVVVVVVVffffffffffffffffhO",
    ".O321OOOOOOOOOOOOOOOOOOOOOOOOOOO",
    ".O321O33333333333333333333333O..",
    ".O21OOOOOOOOOOOOOOOOOOOOO42OO...",
    ".O21O....................O21O...",
    ".O10O....................O10O...",
    ".OOOO....................OOOO...",
]

# the window bench's side turn, back rail on the right: the far scroll arm's lit top, the reed
# seat with two moss cushions lying along it, the near scroll arm's face with its curl, the
# low back rail's lit top edge down the right side, short legs
BENCH_1_ROWS = [
    "..........OO.OO.",
    ".........OedOdcO",
    ".........OdcObaO",
    "..........ObOOO.",
    "...........OO4O.",
    "...........O542O",
    "...........O542O",
    ".OOOOOOOOOOO432O",
    "O5444444443O432O",
    "O4333333332O432O",
    "OOOOOOOOOOOO432O",
    "O8888888887O432O",
    "O878OOOO877O432O",
    "O87OIMMMO77O432O",
    "O7OIKKKKMO7O432O",
    "O7OKKKKKbO7O432O",
    "O7OKKMKKbO7O432O",
    "O7OKKKKbbO7O432O",
    "O7OKKbabbO7O432O",
    "O7OKKKKbbO7O432O",
    "O7ObKKbbaO7O432O",
    "O76ObbbaO66O432O",
    "O766OOOO666O432O",
    "O8777777776O432O",
    "O778OOOO877O432O",
    "O77OIMMMO77O432O",
    "O7OIKKKKMO7O432O",
    "O7OKKKKKbO7O432O",
    "O7OKKMKKbO7O432O",
    "O7OKKKKbbO7O432O",
    "O7OKKbabbO6O432O",
    "O7OKKKKbbO6O432O",
    "O6ObKKbbaO6O432O",
    "O66ObbbaO66O432O",
    "O666OOOO666O432O",
    "OOOOOOOOOOOO432O",
    "O5444444444O432O",
    "O3OOO333332O321O",
    "O3O4O222221O321O",
    "O2OO1222211O321O",
    "OO111111111O321O",
    "OOOOOOOOOOOOOOOO",
    ".O42O......O42O.",
    ".O42O......O42O.",
    ".O31O......O31O.",
    ".O31O......O31O.",
    ".O21O......O21O.",
    ".OOOO......OOOO.",
]

# ---------------------------------------------------------------- hand drawn blocks
BLOCKS = {
    # the rug's middle leaf: tip to the right, a pale midrib, three veins a side, the upper half
    # in the light, the lower half and its lower right edge in shade, a stem to the left
    "rug-leaf": [
        "......???????.......",
        "....??eeeeddd??.....",
        "...?eeddcddddcd??...",
        "..?edddcddddcdddc?..",
        ".?ddddcddddcdddcdd?.",
        "?ddddcddddcdddcdddd?",
        "beeeeeeeeeeeeeeeedd?",
        ".?ccccbccccbcccbcc?.",
        "..?ccccbccccbcccb?..",
        "...?ccccbccccbb??...",
        "....??ccccbbb??.....",
        "......???????.......",
    ],
    "sprig-r": [".de", "dc."],      # a two leaf sprig leaning right
    "sprig-l": ["ed.", ".cd"],      # leaning left
    "sprig-u": [".e.", "dbc"],      # a bud opening upward
    "sprig-d": ["cbd", ".c."],      # hanging
}

# ---------------------------------------------------------------- the mark lists
# the curved table: the top cleared to a warm pale birch (linen 3 in the light, cream 3 in the
# lower right), a lit rim on the upper left, a shaded rim lower right, growth rings placed by
# hand round an off centre heart, uneven and opening at the right, one knot
TABLE_0 = """
fill 16 18 linen 3
on linen,cream,limewash
ink cream 3 27,16 28,18 28,21 26,24 24,26 21,27 17,28 12,28
ink cream 3 26,17 27,20 25,23 22,25 18,26
ink cream 3 24,20 24,22 21,24
ink limewash 6 10,12 8,13 6,14 4,16 3,17 2,19
ink limewash 5 12,12 18,12
ink limewash 3 28,18 29,20 29,21
ink limewash 3 28,25 26,27 24,28 21,29 11,29 9,29
ink limewash 4 16,19 18,19 19,20 18,22 16,22 15,21 16,19
ink limewash 4 13,17 17,16 21,17 22,19 22,22 20,24 16,25 12,24 11,22 11,19 13,17
ink limewash 4 9,15 14,14 20,14 24,15 26,17
ink limewash 4 8,24 11,26 17,27 22,26
ink limewash 4 6,17 5,20 6,23
ink limewash 4 25,22 23,24
p 17 20 cream 2
p 18 20 limewash 3
p 17 21 limewash 3
p 8 19 cream 2
p 9 19 limewash 4
p 8 20 limewash 4
"""

TABLE_1 = """
fill 16 15 linen 3
on linen,cream,limewash
ink cream 3 26,13 26,18 25,23 23,26 20,28 15,29 11,29
ink cream 3 25,15 25,20 23,24 20,26 16,27
ink cream 3 23,18 22,22
ink limewash 6 7,9 6,11 5,13 5,16
ink limewash 5 9,8 15,8
ink limewash 3 26,13 26,17
ink limewash 3 25,24 24,27 22,29 20,30 12,30
ink limewash 4 16,17 18,17 19,18 18,20 16,20 15,19 16,17
ink limewash 4 13,14 17,13 21,14 22,17 22,20 20,22 16,23 13,22 12,19 12,16 13,14
ink limewash 4 10,11 15,10 20,10 23,12
ink limewash 4 8,15 8,19 9,23
ink limewash 4 9,25 13,27 19,27
p 17 18 cream 2
p 18 18 limewash 3
p 17 19 limewash 3
p 21 25 cream 2
p 22 25 limewash 4
p 21 26 limewash 4
"""

# the grown bed: the seed's leaf flecks taken off the cover, soft folds laid by hand (a shade
# line with a lit ridge above it, curving down from the sheet), three small leaves worked on
# the cover, a lit roll and two dips in the hem of the near fall
BED_0 = """
on crop
flat 6 27 25 39 3 3,4,5
ink crop 2 8,28 9,31 11,34 12,37
ink crop 2 15,27 15,30 17,33
ink crop 2 21,28 20,31
ink crop 2 9,38 13,39
p 10 30 crop 5
p 7 28 crop 4
p 14 28 crop 4
p 20 28 crop 4
p 17 36 crop 4
p 18 35 crop 5
p 16 37 crop 2
p 22 32 crop 4
p 23 31 crop 5
p 21 33 crop 3
p 7 33 crop 4
p 6 34 crop 5
ink crop 1 13,40 13,41
ink crop 1 20,40 19,41
"""

BED_1 = """
on crop
ink crop 2 15,13 18,15 21,16 24,16
ink crop 2 15,21 19,22 23,24 25,27
ink crop 2 16,30 20,31 22,33
ink crop 2 19,38 19,40 18,41
ink crop 2 26,38 26,41
p 25 19 crop 4
p 16 12 crop 4
p 16 20 crop 4
p 17 29 crop 4
p 26 18 crop 5
p 24 20 crop 3
p 21 35 crop 4
p 22 34 crop 5
p 18 26 crop 4
p 17 25 crop 5
on limewash
p 7 15 limewash 4
p 8 16 limewash 2
p 7 27 limewash 4
p 8 28 limewash 2
"""

# reed seats: the seed's even weave replaced row by row, strands lit where they cross over,
# gaps dark where they dip under, at uneven steps
CHAIR_0 = """
row 18 2 898888798888
row 19 2 777686777867
row 20 2 666667666666
"""

CHAIR_1 = """
row 18 3 98887988
row 19 3 76777686
row 20 3 8PP6PPPP
"""

CHAIR_2 = """
row 17 5 988798
row 18 5 878887
row 19 5 776777
"""

BENCH_0 = """
row 9 11 9888798889
row 10 8 8877677787767778
row 11 8 8878887988878887
row 12 7 76777677786777677
row 13 13 87886
"""

BENCH_1 = """
row 11 1 898888798
row 12 1 8
row 12 9 9
row 22 10 7
row 23 1 8797778767
row 34 10 7
"""

BENCH_2 = """
row 14 11 9887988898
row 15 8 8878887988878887
row 16 8 7767776877767776
row 17 7 86888687888688868
row 18 5 77677787776777666666
row 19 5 8788878887886666666
row 20 5 7767777677766666666
"""

WINDOW = """
row 10 4 99899779
row 11 4 88968896
row 12 4 77667767
row 13 4 96889688
row 14 4 67776777
row 15 4 89688968
row 16 4 77677667
row 17 4 68896889
row 18 5 6777677
"""

# the leaf rug: field cleared, an inner frame line laid by hand with knots at uneven spots,
# the middle leaf drawn whole, sprigs placed one by one, the reed border's over and under
# stitches at uneven steps
RUG = """
rect 7 5 40 26 crop 2
on crop
ink leaf 3 9,7 38,7
ink leaf 3 9,24 38,24
ink leaf 3 9,7 9,24
ink leaf 3 38,7 38,24
p 9 7 leaf 5
p 38 7 leaf 4
p 9 24 leaf 4
p 38 24 leaf 2
p 15 7 leaf 2
p 22 7 leaf 5
p 31 7 leaf 2
p 13 24 leaf 2
p 26 24 leaf 5
p 33 24 leaf 2
p 9 13 leaf 2
p 9 19 leaf 5
p 38 11 leaf 5
p 38 18 leaf 2
block rug-leaf 14 10
p 13 16 leaf 3
p 12 16 leaf 3
p 11 17 leaf 4
block sprig-r 11 9
block sprig-l 34 9
block sprig-u 18 5
block sprig-d 27 5
block sprig-r 25 8
block sprig-u 12 20
block sprig-l 31 21
block sprig-d 20 25
block sprig-r 35 14
block sprig-l 10 13
block sprig-u 7 5
block sprig-d 39 25
block sprig-r 39 5
block sprig-l 7 25
on thatch
row 1 3 888778888877888788887788888788778888877888788
row 28 3 888778888788887788888778887888877888887788878
dashv -1 3 7-8 15-16 22-22 26-26
dashv -1 44 5-6 12-13 19-20 24-24
"""

# the grown hearth's dome laid in courses of uneven stones, joints between, the far right in
# shade, a few chipped and darker stones, the base slab's nicks by hand
HEARTH = """
stones 3 2 11 3 4d 4
joint 5 4 28
stones 6 3 8 4 5s 3l 4
joint 9 4 28
stones 10 4 5 3 6 4s 3d 5 4
joint 14 3 28
stones 15 3 3 5 3l 6s 4 3c 5
joint 18 3 28
stones 19 2 3 3 5 4 5 4d 4
joint 21 3 28
stones 22 4 3 4s 3d 6 5 4 4s
joint 26 3 28
stones 27 3 3 3 4c 6 4l 5s
joint 30 3 28
stones 31 4 3 4 3s 6 5 3d 5
joint 35 3 28
stones 36 3 3 3l 4s 6 4 5
joint 39 3 28
stones 40 3 3 4 3d 5 4s 4c 5
row 45 1 rrrrrrrrrrrrrrrrrrrrrrrrrrrrrr
p 6 45 silver 1
p 7 45 silver 1
p 19 45 silver 1
p 26 45 silver 1
p 13 46 silver 2
"""

LISTS = {
    "curved-table-0": TABLE_0,
    "curved-table-1": TABLE_1,
    "grown-bed-0": BED_0,
    "grown-bed-1": BED_1,
    "grown-chair-0": CHAIR_0,
    "grown-chair-1": CHAIR_1,
    "grown-chair-2": CHAIR_2,
    "window-bench-0": BENCH_0,
    "window-bench-1": BENCH_1,
    "window-bench-2": BENCH_2,
    "woven-screen-window-0": WINDOW,
    "leaf-rug-0": RUG,
    "leaf-rug-1": None,  # the transpose of leaf-rug-0
    "grown-hearth-0": HEARTH,
    "grown-hearth-0-lit": HEARTH,
}
BASES = {"grown-bed-1": (BED_1_ROWS, 32), "window-bench-1": (BENCH_1_ROWS, 16)}


def draw(name):
    if LISTS[name] is None:
        return draw("leaf-rug-0").T.copy()
    if name in BASES:
        base = grid(*BASES[name])
    else:
        base = fer_pic(name)
    pic = Pic(base)
    pic.run(LISTS[name])
    return pic.a


def review(built):
    unlit, lit = fe.room(built, False), fe.room(built, True)
    names = list(fe.NAMES)
    half = len(names) // 2 + 1
    rows = [[fer.big(unlit, 3), fer.big(lit, 3)]]
    for part in (names[:half], names[half:]):
        rows.append([fer.big(fer.floor_strip(built, part, 420), 3)])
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
    out.save(os.path.join(REVIEW_DIR, "feh-room.png"))
    names = list(LISTS)
    before = {n: fer_pic(n) for n in names}
    wid = sum(before[n].shape[1] + 4 for n in names) + 50
    strips = [fer.floor_strip(before, names, wid), fer.floor_strip(built, names, wid)]
    ba = Image.new("RGBA", (wid * 3 + 24, 96 * 6 + 36), (50, 46, 44, 255))
    ba.alpha_composite(fer.big(strips[0], 3), (12, 12))
    ba.alpha_composite(fer.big(strips[1], 3), (12, 24 + 288))
    ba.save(os.path.join(REVIEW_DIR, "feh-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, "feh-room.png"), "and feh-before-after.png")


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
        fer.VIEW = VIEW
        fer.view(built)
    if "--review" in sys.argv:
        review({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fe.NAMES})


if __name__ == "__main__":
    main()

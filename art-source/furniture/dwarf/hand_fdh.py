"""FDh (note 130): the hand draw round on the dwarf furniture set.

The same method as the Brimmer hand round (`../brimmer/hand_fbh.py`, whose `Pic` and ops are
imported here): every texture mark is placed one by one from a hand written list and judged
at 8x, in place of the seed's procedural texture (the even block grid, the lattice weave, the
plain slab top). Shapes, silhouettes and palette ramps are kept from the FDr reviewer pass
pictures as committed (`FDR`, read with `git show`), so a rerun gives the same result. The
PNGs are the source again afterwards; this script keeps the method in the repo.

    python3 art-source/furniture/dwarf/hand_fdh.py [NAME ...] [--view] [--review]

With no names it redraws every piece in `LISTS`. Ops besides FBh's (`on`, `flat`, `line`,
`m`, `p`, `dash`, `dashv`), coordinates in picture pixels:

- `rect X0 Y0 X1 Y1 RAMP STEP`: every drawn pixel in the box (inclusive) that is not an
  outline set to one colour (a slab's top face, a joint, a mortar row);
- `ash Y H X BLOCK ...`: one course of hand laid dressed stone from column X, rows Y to
  Y+H-1. Each BLOCK is a width with optional marks: `y` slate (`shoal`), `w` warm grey stone
  (`wool`), plain grey stone otherwise; `d` or `s` a step darker (`ss` two), `l` a step
  lighter; `c` a chipped top right corner. A block is lit along its top row and left column
  and shaded along its right column and bottom row, square and exact; a one pixel mortar
  joint (`timber` 1) follows each block. Only stone, slate, warm stone and mortar pixels are
  touched, so iron, brass, cloth and outlines under the course are kept;
- `block NAME X Y`: hand drawn rows from `BLOCKS` (pillows, rune plates, the rug's motif).

After the list, FBh's orphan sweep. The turned rug is the hand drawn rug on its side
(`forged-rug-1` is the transpose of `forged-rug-0` in FDr, light still from the top left).

`--view` writes 8x crops to `FDH_VIEW` (default `art-source/build/review/fdh-crops`).
`--review` writes `art-source/build/review/fdh-room.png` (every piece and turn on the floor,
unlit and lit, a human and a Brimmer) and `fdh-before-after.png` (3x, FDr above FDh).
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fd as fd  # noqa: E402  (puts the Brimmer folder on the path)
import hand_fdr as fdr  # noqa: E402
import hand_fbh as fbh  # noqa: E402
from hand_fd import px  # noqa: E402

FDR = "0fa039eb"  # the commit holding the FDr reviewer pass pictures
REVIEW_DIR = fdr.REVIEW_DIR
VIEW = os.environ.get("FDH_VIEW", os.path.join(REVIEW_DIR, "fdh-crops"))
STONE = {"stone": (4, 3, 2), "shoal": (4, 3, 2), "wool": (5, 4, 3)}  # lit, body, shade
MORTAR = ("timber", 1)


def fdr_pic(name):
    old, fdr.FDB = fdr.FDB, FDR
    try:
        return fdr.fdb(name)
    finally:
        fdr.FDB = old


class Pic(fbh.Pic):
    def drawn(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h and self.a[y, x] not in (0, fbh.OUTLINE)

    def op_rect(self, x0, y0, x1, y1, r, s):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                if self.drawn(x, y):
                    self.set(x, y, r, int(s))

    def op_ash(self, y, h, x, *blocks):
        y, h, x = int(y), int(h), int(x)

        def put(xx, yy, r, st):
            if self.drawn(xx, yy) and (self.rs(xx, yy)[0] in STONE or self.rs(xx, yy) == MORTAR):
                self.set(xx, yy, r, st)
        for b in blocks:
            w = int(b.rstrip("ywdslc"))
            mark = b.lstrip("0123456789")
            r = "shoal" if "y" in mark else "wool" if "w" in mark else "stone"
            k = mark.count("l") - mark.count("d") - mark.count("s")
            lit, body, shd = (max(1, v + k) for v in STONE[r])
            for dx in range(w):
                for dy in range(h):
                    if (dx == 0 and dy < h - 1) or (dy == 0 and dx < w - 1):
                        st = lit
                    elif dx == w - 1 or dy == h - 1:
                        st = shd
                    else:
                        st = body
                    put(x + dx, y + dy, r, st)
            if "c" in mark:
                put(x + w - 1, y, *MORTAR)
                put(x + w - 2, y, r, shd)
            for dy in range(h):
                put(x + w, y + dy, *MORTAR)
            x += w + 1

    def op_block(self, name, x0, y0):
        key, rows = BLOCKS[name]
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    self.set(int(x0) + dx, int(y0) + dy, *key[ch])


# ---------------------------------------------------------------- hand drawn blocks
STONE_KEY = {"#": ("timber", 0), "j": MORTAR, "4": ("stone", 4), "3": ("stone", 3),
             "2": ("stone", 2), "1": ("stone", 1), "E": ("silver", 4), "D": ("silver", 3),
             "C": ("silver", 2), "B": ("silver", 1), "r": ("gold", 3), "R": ("gold", 2)}
# a wool pillow, plump and rounded, a dent pressed into it and a stitched seam along its foot
PILLOW_KEY = {"L": ("linen", 4), "e": ("linen", 3), "n": ("cream", 4), "o": ("cream", 3),
              "p": ("cream", 2), "k": ("cream", 1)}
_PA = ["LooooooooL", "onnnnnnnnp", "onnnnonnnp", "onnnoonnop", "oonnnnnoop", "LpkpkpkppL",
       "eeeeeeeeee"]
_PB = ["LoooooooL", "onnnnnnnp", "onnnonnnp", "onnoonnop", "oonnnnoop", "LpkpkpkpL", "eeeeeeeee"]
PILLOWS = ["L" + a + "L" + b + "L" for a, b in zip(_PA, _PB)]
# the forged rug's centre: a stepped lozenge, square and exact, a brass square at its heart
# with a hammer mark; lit on its upper left edges and shaded on the lower right
RUG_KEY = {"k": ("cloth", 0), "c": ("cloth", 1), "r": ("cloth", 2), "R": ("cloth", 3),
           "L": ("cloth", 4), "G": ("gold", 3), "g": ("gold", 2), "M": ("gold", 4),
           "h": ("gold", 1), "x": ("shoal", 2)}
MOTIF = [
    "......kk......",
    "....kkLRkk....",
    "..kkLRMGRrkk..",
    "kkLRMGhhGgRrck",
    "kkLRGGhGggrrck",
    "..kkRrGgrrck..",
    "....kkrrck....",
    "......kc......",
]
BLOCKS = {
    "pillows": (PILLOW_KEY, PILLOWS),
    "motif": (RUG_KEY, MOTIF),
    # turn 0's rune plate: brass rivets either side of a bound X rune cut into the iron
    "table-plate": (STONE_KEY, ["########",
                                "#EjEEjE#",
                                "#rDjjDr#",
                                "#CjCCjC#",
                                "########"]),
}

# ---------------------------------------------------------------- the mark lists
# the slab table: a lighter, cooler top than the warm floor (stone 4, a cool lit rim), three
# dressed slabs running front to back on turn 0 with their joints carried down the front face
TABLE_TOP = """
rect 2 17 29 31 stone 4
rect 1 16 30 16 silver 5
rect 1 17 1 31 silver 5
rect 30 17 30 31 stone 3
rect 1 32 30 32 silver 5
"""

TABLE_0 = TABLE_TOP + """
rect 9 17 9 31 stone 2
rect 10 17 10 31 silver 5
rect 21 17 21 31 stone 2
rect 22 17 22 31 silver 5
p 9 32 stone 3
p 21 32 stone 3
rect 9 33 9 36 timber 1
rect 21 33 21 36 timber 1
block table-plate 12 33
on stone
line -1 4,19 5,20
line -1 6,24 7,25
line -1 3,28 4,29
line -1 13,18 14,19
line -1 17,22 18,23
line -1 12,27 13,28
line -1 18,29 19,30
line -1 25,19 26,20
line -1 24,25 25,26
line -1 27,29 28,30
m nick 7 29
m nick 15 24
m nick 27 22
line -1 4,35 5,35
line 1 14,35 15,35
line -1 25,34 26,34
"""

# turned: the slabs run across (two joints across the top), iron corner straps wrap over the
# front corners from the top, each with a brass rivet, two rivets on each front strap
TABLE_1 = TABLE_TOP + """
rect 1 22 30 22 stone 2
rect 2 23 29 23 silver 5
rect 1 27 30 27 stone 2
rect 2 28 29 28 silver 5
rect 1 29 4 32 silver 3
rect 1 29 4 29 silver 4
rect 4 30 4 32 silver 2
rect 27 29 30 32 silver 3
rect 27 29 30 29 silver 4
rect 30 30 30 32 silver 2
p 2 30 gold 3
p 28 30 gold 3
p 2 35 silver 3
p 28 35 silver 3
p 2 34 gold 3
p 3 36 gold 3
p 28 34 gold 3
p 29 36 gold 3
on stone
line -1 5,18 6,19
line -1 13,19 14,20
line -1 23,18 24,19
line -1 9,25 10,26
line -1 18,24 19,25
line -1 4,25 5,26
line -1 26,24 27,25
line -1 10,30 11,31
line -1 21,30 22,31
m nick 15 29
m nick 27 20
line -1 9,35 10,35
line 1 18,34 19,34
"""

# the bed: hand laid headboard courses under the cap, posts with courses of their own heights,
# two wool pillows in place of the ringed ovals, a base block of two courses
BED_0 = """
ash 2 2 7 7 10d
ash 4 3 2 5 7y 4 5wc 3d
ash 8 3 2 7 3d 5 5w 4c
ash 12 3 2 4w 8 6 7d
block pillows 5 17
ash 16 3 1 3
rect 1 19 3 19 timber 1
ash 20 4 1 3w
rect 1 24 3 24 timber 1
ash 25 5 1 3
rect 1 30 3 30 timber 1
ash 31 3 1 3d
rect 1 34 3 34 timber 1
ash 35 5 1 3y
ash 16 2 28 3
rect 28 18 30 18 timber 1
ash 19 5 28 3
rect 28 24 30 24 timber 1
ash 25 4 28 3y
rect 28 29 30 29 timber 1
ash 30 4 28 3w
rect 28 34 30 34 timber 1
ash 35 5 28 3d
ash 41 3 1 8 6w 9 4d
rect 1 44 30 44 timber 1
ash 45 2 1 5c 8 8y 6
"""

# the side turn: the post and the head and foot blocks relaid by hand
BED_1 = """
ash 2 2 2 5
ash 5 4 1 3 3c
ash 10 4 1 4 2d
rect 1 14 7 14 timber 1
ash 15 4 1 7w
rect 1 19 7 19 timber 1
ash 20 4 1 2 4
rect 1 24 7 24 timber 1
ash 25 4 1 7y
rect 1 29 7 29 timber 1
ash 30 4 1 3 3wc
rect 1 34 7 34 timber 1
ash 35 4 1 4d 2
rect 1 39 7 39 timber 1
ash 40 5 1 2 4c
ash 11 5 9 6 5w 9
ash 38 4 9 5 7 8w
ash 43 4 9 2 8y 5 4
"""

# the chairs: the back's courses, a tooled seat slab, the shaded front face of the seat in two
# blocks, a brass rivet on each iron foot band
CHAIR_0 = """
ash 10 3 3 6 3d
ash 16 3 3 3 6c
ash 24 2 2 5s 6ss
on stone
line -1 4,21 5,21
line -1 9,20 10,20
line -1 7,22 8,22
m nick 12 21
p 4 30 gold 3
p 11 30 gold 3
"""

CHAIR_1 = """
ash 9 3 11 3
ash 15 4 11 3c
ash 24 2 2 7s 4ss
on stone
line -1 3,21 4,21
line -1 7,20 8,20
p 4 30 gold 3
p 11 30 gold 3
"""

# from behind: the back's lower panel one dressed block with an algiz rune cut into it, the
# cut lit along its lower edge
CHAIR_2 = """
ash 10 3 4 3 4d
ash 16 3 4 5c 2
ash 19 6 4 8
p 6 20 timber 1
p 8 20 timber 1
p 7 21 timber 1
p 7 22 timber 1
p 7 23 timber 1
p 6 21 stone 4
p 8 21 stone 4
p 8 22 stone 4
p 8 23 stone 4
p 4 30 gold 3
p 11 30 gold 3
"""

# the forge hearth: chimney, lintel, piers and hearth stone relaid by hand
FORGE = """
ash 1 2 12 5 2d
ash 4 2 12 2 5w
ash 7 2 12 4c 3
ash 23 3 2 6 5w 6 3d 4
ash 27 2 2 2 2
rect 2 29 6 29 timber 1
ash 30 3 2 5y
rect 2 33 6 33 timber 1
ash 34 4 2 5c
rect 2 38 6 38 timber 1
ash 39 2 2 2 2w
ash 27 3 25 5
rect 25 30 29 30 timber 1
ash 31 2 25 5w
rect 25 33 29 33 timber 1
ash 34 3 25 5d
rect 25 37 29 37 timber 1
ash 38 3 25 5
ash 42 5 1 7 11w 10d
on stone,wool
m nick 4 44
m nick 25 43
line -1 13,44 14,45
"""

# the hearth with the iron screen: the same by hand, the rune lintel left as drawn
SCREEN = """
ash 1 2 11 6 3w
ash 4 2 11 3 6d
ash 8 4 8 5w 4 5
ash 13 3 1 9 11 8
ash 23 3 2 5 7 5w 8
ash 27 2 2 4
rect 2 29 5 29 timber 1
ash 30 4 2 4w
rect 2 34 5 34 timber 1
ash 35 3 2 4d
rect 2 38 5 38 timber 1
ash 39 3 2 4
ash 27 2 26 4w
rect 26 29 29 29 timber 1
ash 30 5 26 4
rect 26 35 29 35 timber 1
ash 36 2 26 4c
rect 26 38 29 38 timber 1
ash 39 3 26 4d
ash 43 4 1 6 12 10
on stone,wool
m nick 14 45
m nick 26 44
"""

# the iron shelf: brass rivets where the slabs meet the posts (the seed's even rivets gone),
# each stone shelf's joints moved by hand, one darker slab
SHELF = """
p 1 6 silver 4
p 1 13 silver 4
p 1 22 silver 4
p 1 30 silver 4
p 29 6 silver 4
p 29 13 silver 4
p 29 22 silver 4
p 29 30 silver 4
p 1 4 gold 3
p 1 12 gold 3
p 1 21 gold 3
p 1 29 gold 3
p 29 4 gold 3
p 29 12 gold 3
p 29 21 gold 3
p 29 29 gold 3
on stone,timber
rect 10 13 10 13 stone 2
rect 21 13 21 13 stone 2
rect 15 12 15 13 timber 1
rect 10 22 10 22 stone 2
rect 21 22 21 22 stone 2
rect 8 21 8 22 timber 1
rect 19 21 19 22 timber 1
rect 9 22 18 22 stone 1
rect 10 30 10 30 stone 2
rect 21 30 21 30 stone 2
rect 13 29 13 30 timber 1
rect 24 29 24 30 timber 1
"""

# the forged rug: the lattice cleared, rows of weave picked out by hand (shaded and lit
# dashes, never lined up), the hand drawn lozenge in the middle
RUG = """
on shoal
rect 5 5 41 26 shoal 3
dash -1 6 7-9 14-15 21-23 31-32 37-39
dash -1 8 5-6 11-13 18-19 26-28 34-35 40-41
dash 1 9 9-10 23-24 36-37
dash -1 10 8-9 15-17 30-32 38-39
dash -1 12 5-7 12-13 34-35 40-41
dash 1 13 9-10 37-38
dash -1 14 7-8 14-15 33-35
dash -1 16 5-6 10-12 36-37 40-41
dash 1 17 7-8 38-39
dash -1 18 8-10 14-15 33-34 38-40
dash -1 20 5-7 12-13 18-19 28-30 35-36 40-41
dash 1 21 9-10 24-25 32-33
dash -1 22 7-9 15-17 22-23 32-33 38-39
dash -1 24 5-6 11-12 19-21 27-28 35-37 40-41
dash 1 25 14-15 30-31
block motif 17 12
"""

# the wall lamp, unlit: one wick, the candle's top lit and a drip down its side, a glint
# down the glass; lit: a glint on the pane above the flame
LAMP = """
p 8 7 glass 0
p 7 4 glass 3
p 7 5 glass 2
p 7 6 glass 1
p 7 8 cream 4
p 8 8 cream 4
p 8 9 cream 3
p 7 10 cream 3
p 8 10 cream 2
"""
LAMP_LIT = """
p 7 3 silver 4
p 7 4 silver 4
p 8 5 silver 3
"""

LISTS = {
    "slab-table-0": TABLE_0,
    "slab-table-1": TABLE_1,
    "stone-bed-0": BED_0,
    "stone-bed-1": BED_1,
    "stone-chair-0": CHAIR_0,
    "stone-chair-1": CHAIR_1,
    "stone-chair-2": CHAIR_2,
    "forge-hearth-0": FORGE,
    "forge-hearth-0-lit": FORGE,
    "stone-hearth-screen-0": SCREEN,
    "stone-hearth-screen-0-lit": SCREEN,
    "iron-shelf-0": SHELF,
    "forged-rug-0": RUG,
    "forged-rug-1": None,  # the transpose of forged-rug-0
    "dwarf-wall-lamp-0": LAMP,
    "dwarf-wall-lamp-0-lit": LAMP_LIT,
}


def draw(name):
    if LISTS[name] is None:
        return draw("forged-rug-0").T.copy()
    pic = Pic(fdr_pic(name))
    pic.run(LISTS[name])
    return pic.a


def review(built):
    unlit, lit = fd.room(built, False), fd.room(built, True)
    stand = list(fd.NAMES)
    half = len(stand) // 2 + 1
    rows = [[fdr.big(unlit, 3), fdr.big(lit, 3)]]
    for part in (stand[:half], stand[half:]):
        rows.append([fdr.big(fdr.floor_strip(built, part, 420), 3)])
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
    out.save(os.path.join(REVIEW_DIR, "fdh-room.png"))
    names = list(LISTS)
    before = {n: fdr_pic(n) for n in names}
    wid = sum(before[n].shape[1] + 4 for n in names) + 50
    strips = [fdr.floor_strip(before, names, wid), fdr.floor_strip(built, names, wid)]
    ba = Image.new("RGBA", (wid * 3 + 24, 96 * 6 + 36), (50, 46, 44, 255))
    ba.alpha_composite(fdr.big(strips[0], 3), (12, 12))
    ba.alpha_composite(fdr.big(strips[1], 3), (12, 24 + 288))
    ba.save(os.path.join(REVIEW_DIR, "fdh-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, "fdh-room.png"), "and fdh-before-after.png")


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
        fdr.VIEW = VIEW
        fdr.view(built)
    if "--review" in sys.argv:
        review({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fd.NAMES})


if __name__ == "__main__":
    main()

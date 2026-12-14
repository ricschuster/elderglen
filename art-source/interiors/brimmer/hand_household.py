"""H5 (note 136): the hand draw round on the 14 Brimmer household pieces.

The method of the furniture round FBh (`art-source/furniture/brimmer/hand_fbh.py`): every texture
mark is placed one by one from a hand written list and judged at 8x, in place of what still read as
procedural or repeated (alike pantry shelves, even book stripes, flat wood with no grain, matching
pots and sprout tufts). Shapes, silhouettes and palette ramps are kept from the H4 pictures as
committed (`H4`, read with `git show`), so a rerun gives the same result. The px cleanup after the
8x read back is in the lists as `p` ops.

    python3 art-source/interiors/brimmer/hand_household.py [NAME ...] [--view]

With no names it redraws every piece in `LISTS`. Ops are FBh's (`on`, `flat`, `line`, `m`, `p`;
see its docstring) and three more, coordinates in picture pixels:

- `fill X0 Y0 X1 Y1 TOKEN`: the box (inclusive) to one px token (`H1`, `__` for transparent);
  clears a shelf's old goods before they are drawn again;
- `row X Y TOKENS`: hand drawn pixels from X along row Y, two characters a pixel in px's tokens
  (`a4` amber step 4, `..` leaves the pixel, `__` transparent);
- `floor Y`, then `book X W TOP RAMP [BAND]`: a book spine W pixels wide (1 or 2) from row TOP
  down to the floor row, lit left column step 4, right column step 3, the foot row step 2, a
  gold band across row BAND if given.

`--view` writes 8x crops to `art-source/build/review/h5-crops/`.
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "furniture", "brimmer"))
import hand_fbh as fbh  # noqa: E402
from hand_fb import px  # noqa: E402

H4 = "d3f71e6d"  # the commit holding the H4 pictures (after the independent review)
VIEW = os.path.join(ROOT, "art-source", "build", "review", "h5-crops")
RAMP = {px.LETTER[r]: r for r in px.LETTER}


def h4_pic(name, commit=H4):
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)))


class Pic(fbh.Pic):
    floor = 0

    def put(self, x, y, tok):
        if tok == "..":
            return
        if tok == "__":
            self.a[y, x] = 0
        else:
            self.set(x, y, RAMP[tok[0]], int(tok[1]))

    def op_fill(self, x0, y0, x1, y1, tok):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.put(x, y, tok)

    def op_row(self, x, y, toks):
        for k in range(0, len(toks), 2):
            self.put(int(x) + k // 2, int(y), toks[k:k + 2])

    def op_floor(self, y):
        self.floor = int(y)

    def op_book(self, x, w, top, r, band=None):
        x, w, top = int(x), int(w), int(top)
        for y in range(top, self.floor + 1):
            for dx in range(w):
                s = 2 if y == self.floor else (4 if dx == 0 else 3)
                tok = r + str(s)
                if band is not None and y == int(band):
                    tok = "g4" if dx == 0 else "g3"
                self.put(x + dx, y, tok)


# ---------------------------------------------------------------- pantry shelves
# One frame shared by the three; each variant its own goods, fill lines at their own heights.
_PANTRY_CLEAR = """
fill 2 5 13 5 H0
fill 2 6 13 11 H1
fill 2 13 13 19 H1
fill 2 21 13 27 H1
"""

# onions on a string, a honey jar under a cloth, a lidded crock; a burlap sack slumped over the
# lip with a cheese wheel; a loaf, a green bottle, a herb bunch hung head down
PANTRY_0 = _PANTRY_CLEAR + """
row 2 5 H0t4H0H0H0H0H0H0H0H0H0H0
row 2 6 ..t4......c4c3..........
row 2 7 g4g3....c4c3c3c2........
row 2 8 g3g2....Q3a4a3a2....M2..
row 2 9 ..g4g3..a4a4a3a2..R5R4R3
row 2 10 ..g2g2..a4a3a3a2..R5R4R2
row 2 11 ........a3a2a2a1..R3R3R2
row 2 14 ..t6t5..................
row 2 15 ..c3c2..................
row 2 16 t6t7t6t5......g4g4g4....
row 2 17 t7t6t6t5t4..g4g4g4g3g3..
row 2 18 t6t6t5t5t4..a3a3a3a2a2..
row 2 19 t5t5t5t4t3..a3a2a2a2a1..
row 2 20 t5t4t4t3
row 2 21 ..t3t3..............t4..
row 2 22 ..........M3........c3..
row 2 23 ..........k4......L5L4L3
row 2 24 ..........k4k3....L4L3L2
row 2 25 ..t7t6....Q3k3....L3..L2
row 2 26 t7t6t5t5..k4k3..........
row 2 27 t5t5t4t3..k3k2..........
"""

# a blue banded stoneware jug, a green bottle, a honey pot, garlic on a string; a jam jar and a
# pickle jar, a cheese wedge; a basket of potatoes and a stamped flour sack
PANTRY_1 = _PANTRY_CLEAR + """
row 2 5 H0H0H0H0H0H0H0H0H0H0t4H0
row 2 6 ..........M2........m4m3
row 2 7 ..m4m3....k3........m3m2
row 2 8 m4m4m3m2..k4k3........t4
row 2 9 m4m3m3m2..Q3k3c4c3..m4m3
row 2 10 b3b3b2b2..k4k2a4a3..m2m2
row 2 11 m3m2m2m1..k3k2a3a2......
row 2 15 c4c3c2v4v3..............
row 2 16 Q3r4r3Q3k3..............
row 2 17 r4r3r2k4k3....a3g4......
row 2 18 r4r3r2k4k2....a3g4g4g3..
row 2 19 r3r2r2k3k2....a2g3g3g2..
row 2 22 ................n4n3....
row 2 23 ................c3c3....
row 2 24 ..t6t5t6t5....n4n4n3n3..
row 2 25 t6t5t4t5t4t5..n4n3n3n2n2
row 2 26 M3M2M3M2M3M2..n4n3b3n2n2
row 2 27 M2M3M2M3M2M1..n3n2n2n2n1
"""

# dried sage hung head down, eggs in a footed blue bowl, a tall crock with a cream band; a cob
# loaf, a brown bottle, a jar of beans; a cut cheese in red wax, a small crock, apples in a basket
PANTRY_2 = _PANTRY_CLEAR + """
row 2 5 H0t4H0H0H0H0H0H0H0H0H0H0
row 2 6 ..c3................M2..
row 2 7 k4k3k4............M3M3M2
row 2 8 k3k4k2............R5R4R3
row 2 9 k2..k3..m4m3m4m3..R4R4R2
row 2 10 ........b4b3b3b2..m3m3m2
row 2 11 ..........b2b2....R3R3R2
row 2 14 ..........M2............
row 2 15 ..........a3............
row 2 16 ..........a4a3..v4v4v3..
row 2 17 ..t7t6....Q3a2..Q3Z4Z3..
row 2 18 t7t6t5t5..a4a2..Z4Z3Z2..
row 2 19 t5t5t4t3..a3a2..Z3Z2Z2..
row 2 24 ..g4g4g4....M3M2........
row 2 25 g4g4g4m4g3..m4m3..r4r3r4
row 2 26 g3g3g2m3g2..m4m2..M3M2M3
row 2 27 c3c3c2c2c1..m3m2..M2M3M1
"""

# ---------------------------------------------------------------- bookcases
_BOOK_CLEAR = """
fill 2 6 13 15 H1
fill 2 18 13 30 H1
fill 2 33 13 43 H1
"""

BOOKCASE_0 = _BOOK_CLEAR + """
floor 15
book 2 2 7 Z 9
book 4 1 8 c
book 5 2 6 b
book 7 1 9 k
book 8 2 8 n 10
row 10 9 r4
row 10 10 r4r3
row 10 11 r4r3
row 10 12 ..r4r3
row 10 13 ..r4r3
row 10 14 ....r4r3
row 10 15 ....r2r2
floor 30
row 2 25 ..m4g4g4g3
row 2 26 ..m3g3g2g2
row 2 27 b4b4b4b4m4
row 2 28 b3b3b3b2m3
row 2 29 m4Z4Z4Z4Z4Z3
row 2 30 m3Z3Z3Z3Z2Z2
book 9 2 19 a 21
book 11 1 22 Z
book 12 2 20 c 22
floor 43
book 2 1 36 b
book 3 2 35 r 37
book 5 2 37 g
book 7 1 36 k
book 8 2 34 Z 36
row 10 40 c4c4c3..
row 10 41 c3c2c2..
row 10 42 m4n4n4n3
row 10 43 m3n3n2n2
"""

BOOKCASE_1 = _BOOK_CLEAR + """
floor 15
row 2 9 ....L5
row 2 10 ..L5L3L4
row 2 11 ..R5R4R3
row 2 12 g4g4g4m4
row 2 13 g3g2g2m3
row 2 14 m4c4c4c4c3
row 2 15 m3c3c3c2c2
book 8 1 8 b
book 9 2 7 Z 9
row 11 9 ....k4
row 11 10 ..k4k3
row 11 11 ..k4k3
row 11 12 k4k3
row 11 13 k4k3
row 11 14 k4k3
row 11 15 k2k2
floor 30
book 2 2 20 n 22
book 4 1 22 c
book 5 2 19 k
book 7 1 23 a
book 8 1 21 b
row 11 27 Z4Z4Z3
row 11 28 g4g3g3
row 11 29 Z4Z3Z2
row 11 30 Z3Z2Z2
floor 43
book 2 2 34 Z 36
book 4 2 37 b
book 6 1 35 r
book 7 2 36 m
row 9 37 c4
row 9 38 c4c3
row 9 39 c4c3
row 9 40 ..c4c3
row 9 41 ..c4c3
row 9 42 ....c4c3
row 9 43 ....c2c2
"""

# ---------------------------------------------------------------- sun shelf and display
SUN_SHELF = """
row 4 7 g4H4b4
row 4 8 g3m4b3
row 4 9 g2m3b2
fill 9 6 13 11 H1
row 9 6 ....L5
row 9 7 ..L4L3..L5
row 9 8 L5..L2L4L3
row 9 9 ..L3L4L2..
row 9 10 ..R5R4R4R3
row 9 11 ....R3R3R2
fill 2 14 13 17 H1
fill 12 18 13 19 H1
row 2 15 ......L5......L4
row 2 16 ..L4..L3L5....L3
row 2 17 ..L3..L2L3..L4L2..L5
row 12 17 R5R4
row 12 18 R4R3
row 12 19 R3R2
fill 2 22 13 27 H1
row 2 23 ..L5
row 2 24 L4L3
row 2 25 R5R5R3
row 2 26 R4R4R2
row 2 27 ..R3R2
row 6 23 ..g4
row 6 24 m4g4..c4
row 6 25 m3g3b4c3
row 6 26 M3M3M3M2
row 6 27 M2M2M1M1
row 11 26 g4g3g3
row 11 27 m4m3m2
row 13 23 n4
row 13 24 n3
row 13 25 n3
"""

SUN_DISPLAY = """
row 5 9 m4c4
row 5 10 L3m4
row 10 9 b4m4
row 10 10 m4L3
row 20 9 g4g4
row 20 10 L4L3
row 23 9 L4L5Q1
row 23 10 L5L3L4
row 23 11 R5R4R3
row 4 19 Q1Q1Q1L5Q2Q1Q1L4Q1
row 4 20 L3L5Q1L3L4Q1Q1L3Q1
row 18 19 m4m3Q1Q1Q1L5L4Q1
row 18 20 m4c4g4g3b4b4b3b2
row 18 21 m2m2g2g2Q1b4b2Q1
row 22 22 Q1b3b2Q1
"""

# ---------------------------------------------------------------- potting benches
POTTING_0 = """
row 12 13 m4m4m3m3m2
p 9 15 soil 3
p 18 15 soil 2
on siding
line -1 3,18 8,18
line -1 13,19 17,19
line -1 20,18 22,18 24,19 28,19
m nick 11 18
line -1 23,16 26,16
line -1 9,25 13,25
line -1 19,25 22,25
line -1 3,26 3,29
"""

POTTING_1 = """
fill 2 10 11 12 __
p 7 10 leaf 5
row 3 11 L4....L5L3....L5
row 3 12 L3L5..L2L4..L4L3
row 4 14 S2S3S2S1S2S2
p 18 20 timber 0
p 19 20 timber 0
row 16 21 ..t6S2S1t4..
row 16 22 t6t6t5t5t4t4
row 16 23 t5t5t4t4t3t3
on siding
line -1 2,18 5,18 7,19 11,19
line -1 16,18 21,18
line -1 24,19 29,19
m nick 14 19
line -1 4,16 8,16
line -1 8,25 10,25
line -1 16,25 21,25
line -1 28,21 28,24
"""

# ---------------------------------------------------------------- cabinets and the shed: grain
DRESSER = """
row 14 13 m4m4m3
row 14 14 m4k4m3
row 14 15 k3m3m3
row 12 20 c4c3c3H1
row 12 21 c4c3c2c3
row 12 22 c2c2c2H1
on siding
line -1 3,5 7,5
line -1 20,4 23,4
line -1 11,6 16,6
line -1 23,6 27,6
line -1 5,28 11,28
line -1 18,28 21,28 23,27 25,27
line -1 8,35 8,37
line 1 10,36 10,38
line -1 22,35 22,38
line 1 24,35 24,36
line -1 4,45 9,45
line -1 19,45 22,45
line -1 1,12 1,15
line -1 1,34 1,37
"""

GUEST_CABINET = """
on siding
line -1 4,9 10,9
line -1 18,9 23,9
line -1 7,16 7,21
line 1 10,18 10,20
line -1 23,17 23,23
line 1 21,16 21,18
line -1 8,32 8,36
m knot-s 10 34
line -1 21,33 21,37
line 1 25,32 25,34
line -1 4,28 9,28
line -1 21,27 26,27
line -1 6,45 12,45
line -1 20,45 24,45
"""

DRAWERS = """
on siding
line -1 4,17 7,17
line -1 11,18 17,18 19,17 21,17
line -1 24,18 27,18
line -1 5,24 8,24
line -1 11,23 14,23
line -1 15,24 20,24
m nick 26 23
line -1 13,13 16,13
line -1 1,18 1,21
line -1 30,22 30,24
"""

TOY_CRATE = """
on siding
line -1 6,15 10,15 12,16
line -1 20,16 25,16
m nick 24 15
line -1 5,21 9,21
line -1 11,20 15,20 17,21 20,21
m knot 22 20
line -1 7,26 13,26
line -1 16,25 19,25
line -1 21,26 26,26
line -1 2,15 2,19
line -1 2,24 2,27
line -1 29,21 29,25
"""

GARDEN_SHED = """
row 14 4 R2R4R3R2
row 13 5 R3R3R2R3R3R3
row 11 6 R4R2R2R4R3R2R2R2R4R2
row 10 7 R3R3R3R2R3R3R3R3R3R3R2R3
row 8 8 R2R4R3R2R2R4R2R4R3R3R2R2R4R2R2R2
row 7 9 R3R3R2R3R3R3R3R3R3R2R3R3R3R3R3R2R3R3
row 5 10 R4R2R2R2R4R3R2R4R2R2R2R2R4R3R2R2R4R2R2R4R3R2
row 4 11 R3R3R3R3R3R2R3R3R3R3R3R3R3R2R3R3R3R3R3R3R3R3R2R3
on siding
line -1 4,20 4,26 5,30
line -1 9,19 9,24
line -1 10,28 10,36
m knot-s 8 32
line -1 4,34 4,37
line -1 15,22 15,29
line -1 18,33 18,38
line -1 23,22 23,28 24,32
line -1 29,22 29,30
line -1 24,38 24,43
"""

LISTS = {
    "pantry-shelf-0": PANTRY_0,
    "pantry-shelf-1": PANTRY_1,
    "pantry-shelf-2": PANTRY_2,
    "bookcase-0": BOOKCASE_0,
    "bookcase-1": BOOKCASE_1,
    "sun-shelf": SUN_SHELF,
    "sun-display": SUN_DISPLAY,
    "potting-bench-0": POTTING_0,
    "potting-bench-1": POTTING_1,
    "dresser": DRESSER,
    "guest-cabinet": GUEST_CABINET,
    "drawers": DRAWERS,
    "toy-crate": TOY_CRATE,
    "garden-shed": GARDEN_SHED,
}


def draw(name):
    pic = Pic(h4_pic(name))
    pic.run(LISTS[name])
    return pic.a


def view(built):
    os.makedirs(VIEW, exist_ok=True)
    for n, a in built.items():
        im = Image.new("RGBA", (a.shape[1], a.shape[0]), (120, 40, 34, 255))
        im.alpha_composite(fbh.fbr.rgba(a))
        im.resize((im.width * 8, im.height * 8), Image.NEAREST).save(os.path.join(VIEW, n + ".png"))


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
        view(built)


if __name__ == "__main__":
    main()

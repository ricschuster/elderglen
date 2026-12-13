"""FBh (note 130): the hand draw round on the Brimmer furniture set.

Like the fruit tree leaves (`art-source/plants/leaves_hand.py`), every texture mark is placed
one by one from a hand written list and judged at 8x, in place of the procedural texture the
seed laid (even plank stripes, dashes, quilt patch columns). Shapes, silhouettes and palette
ramps are kept from the FBr reviewer pass pictures as committed (`FBR`, read with `git show`),
so a rerun gives the same result. The PNGs are the source again after the px cleanup that
follows (`px lint`, read back at 8x); this script keeps the method in the repo.

    python3 art-source/furniture/brimmer/hand_fbh.py [NAME ...] [--view] [--review]

With no names it redraws every piece in `LISTS`. The mark lists are inline (`LISTS`), one
block per picture, drawn in order. Ops, coordinates in picture pixels:

- `on RAMP[,RAMP]`: the ramps the marks that follow may touch (others are left alone, so a
  mark never paints over an outline or another material);
- `flat X0 Y0 X1 Y1 STEP FROM[,FROM]`: inside the box (inclusive), pixels of those ramps on a
  FROM step that touch no outline or empty pixel go to STEP (clears the seed's stripes and
  dashes, keeps the rim shading);
- `line D X,Y X,Y ...`: a hand placed grain line or seam through the points, each pixel moved
  D steps along its own ramp (-1 a grain line, +1 a lit streak), clamped to the ramp;
- `m MARK X Y`: a small mark from `MARKS` with its top left at X,Y (`-` and `=` one and two
  steps darker, `+` one lighter, `.` untouched): knots, tufts, stitches;
- `p X Y RAMP STEP`: one pixel set by hand (any ramp; the cleanup);
- `patch X0 Y0 X1 Y1 RAMP`: one quilt patch, filled with its ramp's body, a lit top row and left
  column, a shaded bottom row with a stitched seam (every other pixel a step darker) and a
  shaded right column;
- `fall X0 X1 Y`: the rolled edge where the quilt hangs, from row Y down to the hem: each
  column takes the ramp of the patch above it, lit on the roll (over the hard outline
  the seed drew there), then its body, then its shade.

After the list, an orphan sweep: a pixel a relative mark changed that touches no other changed
pixel is put back, unless an `m` or `p` op placed it (knots, tufts and stitches are meant to
stand alone; a lone bit of a line is not).

`--fbh2` points `--view` and `--review` at the FBh2 pictures (`fbh2-crops`, `fbh2-room.png`,
`fbh2-before-after.png`, FBh part 1 as the before row). `--view` writes 8x crops to `FBH_VIEW` (default `art-source/build/review/fbh-crops`).
`--review` writes `art-source/build/review/fbh-room.png` (every piece and turn on the floor,
unlit and lit, a human and a Brimmer) and `fbh-before-after.png` (3x, FBr above FBh).
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fb as fb  # noqa: E402
import hand_fbr as fbr  # noqa: E402
from hand_fb import px  # noqa: E402

FBR = "26b83996"  # the commit holding the FBr reviewer pass pictures
FBH = "5b9ae40a"  # the commit holding the FBh part 1 pictures (the FBh2 before row)
REVIEW_DIR = fbr.REVIEW_DIR
VIEW = os.environ.get("FBH_VIEW", os.path.join(REVIEW_DIR, "fbh-crops"))
INV = {v: k for k, v in px.INDEX_OF.items()}
TOP = {}
for (r, s) in px.INDEX_OF:
    TOP[r] = max(TOP.get(r, 0), s)
OUTLINE = px.INDEX_OF[("timber", 0)]

# a patch's body, lit, shade and seam steps on its ramp
PATCH = {"paint": (3, 4, 2, 1), "thatch": (4, 5, 3, 2), "needle": (4, 5, 3, 2),
         "azure": (1, 2, 1, 0), "cream": (2, 3, 1, 1)}

MARKS = {
    "knot": [".-.", "-=-", ".--"],  # a small knot, its shade to the lower right
    "knot-s": ["-.", "=-"],
    "tuft": ["+.", ".="],  # a button tuft: a dimple, lit on its upper left
    "dot": ["="],
    "nick": ["-"],
}


def fbr_pic(name, commit=FBR):
    old, fbr.FBB = fbr.FBB, commit
    try:
        return fbr.fbb(name)
    finally:
        fbr.FBB = old


def pts(args):
    return [tuple(int(v) for v in a.split(",")) for a in args]


def segment(p, q):
    (x0, y0), (x1, y1) = p, q
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)) for k in range(n + 1)]


class Pic:
    def __init__(self, a):
        self.a = a.copy()
        self.h, self.w = a.shape
        self.ramps = set()
        self.moved = {}  # (x, y) -> original index, for relative marks
        self.keep = set()
        self.patch_of = {}  # x -> ramp of the last patch drawn over that column

    def rs(self, x, y):
        return INV.get(int(self.a[y, x]), (None, None))

    def set(self, x, y, r, s):
        self.a[y, x] = px.INDEX_OF[(r, max(0, min(TOP[r], s)))]

    def shift(self, x, y, d, keep=False):
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        r, s = self.rs(x, y)
        if r not in self.ramps:
            return
        self.moved.setdefault((x, y), int(self.a[y, x]))
        self.set(x, y, r, max(1, s + d))
        if keep:
            self.keep.add((x, y))

    def inner(self, x, y):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if not (0 <= xx < self.w and 0 <= yy < self.h):
                return False
            if self.a[yy, xx] in (0, OUTLINE):
                return False
        return True

    def run(self, ops):
        for ln in ops.strip().split("\n"):
            p = ln.split()
            if not p or p[0].startswith("#"):
                continue
            getattr(self, "op_" + p[0])(*p[1:])
        self.sweep()

    def op_on(self, ramps):
        self.ramps = set(ramps.split(","))

    def op_flat(self, x0, y0, x1, y1, step, frm):
        frm = {int(v) for v in frm.split(",")}
        hit = []
        for y in range(int(y0), min(int(y1), self.h - 1) + 1):
            for x in range(int(x0), min(int(x1), self.w - 1) + 1):
                r, s = self.rs(x, y)
                if r in self.ramps and s in frm and self.inner(x, y):
                    hit.append((x, y, r))
        for x, y, r in hit:
            self.set(x, y, r, int(step))

    def op_line(self, d, *points):
        p = pts(points)
        done = set()
        for a, b in zip(p, p[1:] or p):
            for q in segment(a, b):
                if q not in done:
                    done.add(q)
                    self.shift(*q, int(d))

    def op_m(self, name, x, y):
        for dy, row in enumerate(MARKS[name]):
            for dx, ch in enumerate(row):
                d = {"-": -1, "=": -2, "+": 1}.get(ch)
                if d:
                    self.shift(int(x) + dx, int(y) + dy, d, keep=True)

    def op_p(self, x, y, r, s):
        self.set(int(x), int(y), r, int(s))

    def op_patch(self, x0, y0, x1, y1, r):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        body, lit, shade, seam = PATCH[r]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                s = body
                if y == y1:
                    s = seam if (x - x0) % 2 else shade
                elif x == x1:
                    s = shade
                elif y == y0 or x == x0:
                    s = lit
                self.set(x, y, r, s)
        for x in range(x0, x1 + 1):
            self.patch_of[x] = r

    def op_fall(self, x0, x1, y):
        y = int(y)
        for x in range(int(x0), int(x1) + 1):
            r = self.patch_of.get(x)
            if r is None:
                continue
            body, lit, shade, seam = PATCH[r]
            for k, s in enumerate((lit, body, shade, seam)):
                yy = y + k
                if yy < self.h and self.a[yy, x] != 0 and self.rs(x, yy)[0] != "fruit" \
                        and (k == 0 or self.a[yy, x] != OUTLINE):
                    self.set(x, yy, r, s)

    def op_block(self, name, x0, y0):
        """Hand drawn rows from `BLOCKS`, one character a pixel (`.` leaves the pixel)."""
        key, rows = BLOCKS[name]
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                x, y = int(x0) + dx, int(y0) + dy
                if ch == " ":
                    self.a[y, x] = 0
                else:
                    self.set(x, y, *key[ch])

    def depth(self, geom, x, y):
        """Depth in from the rug's edge and the arc length round it, for a round or oval rug."""
        cx, cy = (self.w - 1) / 2, (self.h - 1) / 2
        u, v = (x - cx, y - cy) if self.w >= self.h else (y - cy, x - cx)
        A, B = max(self.w, self.h) / 2, min(self.w, self.h) / 2
        if geom == "braid":
            dist = np.hypot(u, v)
            return B - dist, np.arctan2(v, u) * max(dist, 1)
        rr = np.hypot(u / A, v / B)
        return (1.0 - rr) * B, np.arctan2(v / B, u / A) * ((A + B) / 2 - (1.0 - rr) * B)

    def op_coil(self, geom, d0, d1, r, lo, mid, hi, lay, phase):
        """One coil of braid between depths D0 and D1: slanted strand marks along it, lit, body,
        shade, three pixels a strand, leaning LAY (the next coil leans the other way), the
        shade dropping a step on the coil's inner row where strands meet (the gap)."""
        d0, d1, lo, mid, hi = float(d0), float(d1), int(lo), int(mid), int(hi)
        lay, phase = float(lay), float(phase)
        for y in range(self.h):
            for x in range(self.w):
                c = self.a[y, x]
                if c in (0, OUTLINE) or (geom == "oval" and self.rs(x, y)[0] != r):
                    continue
                d, s = self.depth(geom, x, y)
                if not d0 <= d < d1:
                    continue
                u = (d - d0) / (d1 - d0)
                t = (s + lay * u * 2 + phase) % 3
                st = hi if t < 1.1 else mid if t < 2.1 else lo
                if st == lo and u > 0.62:
                    st = lo - 1
                self.set(x, y, r, st)

    def op_dash(self, d, y, *spans):
        """Hooked loops on row Y: short dashes X0-X1, each pixel moved D steps."""
        for sp in spans:
            a, b = (int(v) for v in sp.split("-"))
            for x in range(a, b + 1):
                self.shift(x, int(y), int(d), keep=True)

    def op_dashv(self, d, x, *spans):
        for sp in spans:
            a, b = (int(v) for v in sp.split("-"))
            for y in range(a, b + 1):
                self.shift(int(x), y, int(d), keep=True)

    def op_course(self, y, h, x, *bricks):
        """A course of bricks from column X, row Y, H rows tall: each brick a width (its mortar
        joint included) with an optional mark: `d` a darker brick, `l` a lighter one, `c` a
        chipped top corner. Mortar under the course. Only roof and dirt pixels are touched."""
        y, h, x = int(y), int(h), int(x)
        steps = {2: (3, 1), 3: (3, 2, 1)}[h]

        def put(xx, yy, r, st):
            if 0 <= xx < self.w and 0 <= yy < self.h and self.rs(xx, yy)[0] in ("roof", "dirt"):
                self.set(xx, yy, r, st)
        for b in bricks:
            w, mark = int(b.rstrip("dlc")), b.lstrip("0123456789")
            k = -1 if "d" in mark else 1 if "l" in mark else 0
            for dx in range(w):
                for dy in range(h + 1):
                    if dy == h:
                        put(x + dx, y + dy, "dirt", 3 if dx < w - 1 else 2)
                    elif dx == w - 1:
                        put(x + dx, y + dy, "dirt", 2)
                    else:
                        put(x + dx, y + dy, "roof", max(1, steps[dy] + k))
            if "c" in mark:
                put(x + w - 2, y, "dirt", 3)
            x += w

    def sweep(self):
        for (x, y), old in list(self.moved.items()):
            if (x, y) in self.keep or self.a[y, x] == old:
                continue
            if not any((x + dx, y + dy) in self.moved for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                       if (dx or dy)):
                self.a[y, x] = old


# ---------------------------------------------------------------- the mark lists
WOOD_BURROW_0 = """
on hair
flat 3 15 28 30 4 3,4
line -1 6,18 10,18 13,19 19,19 23,18 26,18
line -1 3,21 9,21 12,22 15,22
line -1 19,21 24,21 28,22
line -1 5,24 11,24 14,23 17,23 19,24 24,24 27,25
m knot 15 25
line -1 3,27 10,27 13,28 15,28 18,27 20,27 25,28 28,28
line -1 19,30 23,30
line 1 6,17 9,17
line 1 4,20 8,20
line 1 20,26 24,26
"""

WOOD_BURROW_1 = """
on hair
flat 6 7 25 32 4 3,4
line -1 10,9 10,13 9,17 9,22 10,26 10,29
line -1 14,8 14,12 13,15 13,17
m knot 13 19
line -1 14,23 15,27 15,31
line -1 18,9 18,15 17,18 17,22 18,26 18,30
line -1 22,12 22,17 21,22 22,27
line 1 8,12 8,16
line 1 12,9 12,12
line 1 16,24 16,28
"""

WOOD_WALNUT = """
on soil
flat 3 17 28 31 4 3,4
line -1 5,19 10,19 14,20 20,20 24,19 27,19
line -1 3,22 9,22 13,23 16,23
line -1 21,22 28,22
line -1 5,25 12,25 15,25 17,24 20,24 22,25 27,26
m knot 17 25
line -1 4,29 11,29 15,28 17,29 21,30 26,29
line 1 7,18 10,18
line 1 4,21 8,21
line 1 20,28 23,28
"""

ARMCHAIR_0 = """
on gold
m tuft 5 14
m tuft 8 15
m tuft 6 17
p 1 14 gold 4
p 1 15 gold 4
p 1 16 gold 4
p 2 13 gold 4
p 3 13 gold 4
p 1 23 gold 4
p 2 23 gold 4
p 13 23 gold 3
line -1 4,21 4,21
p 2 27 gold 4
p 3 27 gold 4
p 4 27 gold 4
p 5 27 gold 4
p 6 22 fruit 4
p 7 22 fruit 4
p 8 22 fruit 4
p 5 23 fruit 3
p 6 23 fruit 3
p 7 23 fruit 3
p 8 23 fruit 3
p 9 23 fruit 3
p 10 23 fruit 2
p 11 23 fruit 2
p 4 24 fruit 2
p 9 24 fruit 1
p 10 24 fruit 1
p 11 24 fruit 0
"""

ARMCHAIR_1 = """
on gold
m tuft 11 15
m tuft 11 19
p 6 15 gold 4
p 6 16 gold 4
p 7 14 gold 4
p 10 13 gold 4
p 1 23 gold 4
p 2 23 gold 4
p 3 23 gold 4
p 1 27 gold 4
p 2 27 gold 4
p 3 21 fruit 4
p 4 21 fruit 4
p 5 21 fruit 4
p 8 21 fruit 2
"""

ARMCHAIR_2 = """
on gold
p 1 14 gold 4
p 1 15 gold 4
p 1 16 gold 4
p 3 13 gold 4
p 4 13 gold 4
p 5 13 gold 4
line -1 7,14 7,15 8,17 8,20
line 1 6,15 6,17
p 1 22 gold 4
p 2 22 gold 4
p 1 26 gold 4
p 2 26 gold 4
p 3 26 gold 4
"""

# the front bed: irregular rows of differently sized patches (nearer rows a little taller),
# two soft folds, the quilt rolled over the foot where it hangs
BED_0 = """
patch 4 29 9 31 thatch
patch 10 29 14 31 azure
patch 15 29 21 31 paint
patch 22 29 25 31 needle
patch 26 29 31 31 cream
patch 32 29 36 31 thatch
patch 37 29 43 31 needle
patch 4 32 7 35 paint
patch 8 32 14 35 needle
patch 15 32 19 35 cream
patch 20 32 25 35 azure
patch 26 32 29 35 thatch
patch 30 32 36 35 paint
patch 37 32 43 35 azure
patch 4 36 10 39 azure
patch 11 36 15 39 thatch
patch 16 36 21 39 needle
patch 22 36 26 39 paint
patch 27 36 33 39 needle
patch 34 36 37 39 cream
patch 38 36 43 39 thatch
fall 4 43 40
on paint,thatch,needle,azure,cream
line -1 11,30 12,32 14,34 15,36 17,38
line 1 10,30 11,32 13,34 14,36 16,38
line -1 34,29 33,31 32,33 32,35 30,38
line 1 33,29 32,31 31,33 31,35 29,38
"""

# the side turn's pillow end, drawn by hand (FBh2): two soft pillow lumps on the sheet, no
# boxes round them; the sheet turned down over the quilt; a low frame under the near side
_PIL = ["vwuuuuww", "vuWWWwuw", "uWWWwwvu", "uWWwwwvu", "uWwwwwvu", "uWwwvwvu", "uWwvvwvu",
        "uWwwvwvu", "uWwwwwvu", "uWwwwwvu", "uWwwwvvu", "uwwwwvvO", "vuwwvvvO", "vuvvvvOw",
        "vvOOOOvw"]
_PIL2 = [_PIL[i] for i in (0, 1, 2, 5, 6, 7, 3, 4, 8, 9, 10, 11, 12, 13, 14)]
_SHEET, _SHADOW = "vwwwwwwwWwu", "vwvvvvvwWwu"
BED_KEY = {"O": ("timber", 0), "W": ("cream", 4), "w": ("cream", 3), "v": ("cream", 2),
           "u": ("cream", 1), "F": ("fruit", 2), "f": ("fruit", 1), "r": ("paint", 2),
           "q": ("paint", 1)}
BLOCKS = {
    "bed1-head": (BED_KEY, ["vvvvvvvvvWu", _SHEET] + [r + "Wwu" for r in _PIL] + [_SHADOW]
                  + [_SHEET] * 3 + [r + "Wwu" for r in _PIL2] + [_SHADOW] + [_SHEET] * 5
                  + ["vvvvvvvvWvu", "vvvvvvvvvvu", "uuuuuuuuuuu", "F" * 11]),
    "bed1-foot": (BED_KEY, ["rO."] + ["rqO"] * 45),
}

# the side turn: the quilt's rows run down the bed (head on the left); squares of three to five
# with seams that never line up, two folds across, the near edge rolled over the side
BED_1 = """
block bed1-head 6 15
block bed1-foot 29 15
patch 19 16 21 20 thatch
patch 22 16 26 20 needle
patch 19 21 23 24 paint
patch 24 21 26 24 azure
patch 19 25 22 29 needle
patch 23 25 26 29 cream
patch 19 30 23 33 azure
patch 24 30 26 33 thatch
patch 19 34 21 38 cream
patch 22 34 26 38 paint
patch 19 39 23 42 thatch
patch 24 39 26 42 needle
patch 19 43 22 47 paint
patch 23 43 26 47 azure
patch 19 48 23 51 needle
patch 24 48 26 51 cream
patch 19 52 21 56 azure
patch 22 52 26 56 thatch
p 17 56 paint 2
p 18 56 paint 2
p 27 56 paint 1
p 28 56 paint 1
fall 19 26 57
p 17 57 paint 3
p 18 57 paint 2
p 27 57 paint 1
p 28 57 paint 1
# the hem: a madder binding hanging below the frame, dipping twice
p 17 61 paint 2
p 18 61 paint 1
p 19 61 paint 1
p 20 61 paint 1
p 21 61 paint 1
p 22 61 paint 1
p 23 61 paint 1
p 24 61 paint 1
p 25 61 paint 1
p 26 61 paint 1
p 27 61 paint 1
p 28 61 paint 1
p 29 61 paint 1
p 30 61 paint 1
p 17 62 timber 0
p 18 62 timber 0
p 19 62 timber 0
p 20 62 timber 0
p 21 62 timber 0
p 22 62 timber 0
p 23 62 timber 0
p 24 62 timber 0
p 25 62 timber 0
p 30 62 timber 0
p 18 62 paint 1
p 19 62 paint 1
p 20 62 paint 1
p 22 62 paint 1
p 23 62 paint 1
p 18 63 timber 0
p 19 63 timber 0
p 20 63 timber 0
p 22 63 timber 0
p 23 63 timber 0
p 31 61 timber 0
on paint,thatch,needle,azure,cream
line -1 19,27 22,28 26,30
line 1 19,26 22,27 26,29
line -1 19,45 23,44 26,43
line 1 19,44 23,43 26,42
"""

# the braided rug: one braid coiled round, each coil its own strand colour, strand marks
# leaning one way on a coil and the other on the next (FBh2, in place of the dithered rings)
BRAID_RUG = """
coil braid 1 4 paint 2 3 4 1 0
coil braid 4 7 cream 1 2 3 -1 1
coil braid 7 10 hair 1 2 3 1 0.5
coil braid 10 13 thatch 3 4 5 -1 2
coil braid 13 16 paint 2 3 4 1 1.5
coil braid 16 19 needle 2 3 4 -1 0
coil braid 19 22 cream 1 2 3 1 2.5
coil braid 22 25 hair 2 3 4 -1 0
"""

# the burrow rug: the woad border plaited, the madder field hooked in rows of loops placed by
# hand (FBh2, in place of the checker weave); the turn is the same list on its side
BURROW_RUG = """
coil oval 1.4 3.4 azure 1 2 3 1 0
on fruit
flat 0 0 47 47 2 1,2,3
dash -1 5 14-15 18-20 24-25 29-31
dash -1 7 8-9 12-14 17-18 22-24 28-29 33-35 38-39
dash -1 9 6-8 11-12 15-17 30-31 35-37 40-41
dash -1 11 5-6 9-11 14-15 33-34 37-39 42-43
dash -1 13 4-5 8-9 12-13 35-37 40-41
dash -1 15 5-7 10-11 37-38 41-43
dash -1 17 4-5 8-10 36-38 41-42
dash -1 19 5-6 9-10 13-14 34-35 38-40 43-44
dash -1 21 6-8 11-12 16-17 31-33 36-37 40-41
dash -1 23 8-9 12-14 18-19 23-25 28-29 33-34 38-39
dash -1 25 11-12 15-17 21-22 26-28 32-33 36-37
dash -1 27 16-18 22-23 28-30
dash 1 6 10-10 25-25
dash 1 12 7-7
dash 1 20 39-39
dash 1 24 20-20 30-30
"""


def on_side(ops):
    """The same marks for the rug turned on its side: rows become columns."""
    out = []
    for ln in ops.strip().split("\n"):
        p = ln.split()
        if p[0] == "dash":
            p[0] = "dashv"
        elif p[0] == "flat":
            p[1:5] = [p[2], p[1], p[4], p[3]]
        out.append(" ".join(p))
    return "\n".join(out)


# the hearth: courses of hand laid bricks, each its own width, some darker, lighter or chipped,
# courses two and three rows tall; the chimney plaster's specks cleared for a crack, trowel
# sweeps and nicks (FBh2, in place of the even brick grid and the seed's specks)
HEARTH = """
course 20 2 2 5 4 6d 3 5 6c
course 23 2 2 3 6 4l 5 6 5d
course 26 3 2 6c 4 5 5d 4 5
course 30 2 2 4 5d 3 6 4 7
course 33 3 2 5 4l 6 4 5c 5
course 37 2 2 3 6 5d 4 6 5
course 40 2 2 6 4 5 3l 6 5
on dirt
flat 7 1 26 14 3 1,2
line -1 22,2 21,4 22,6 21,7
line 1 9,6 13,5
line 1 16,9 20,8
line 1 10,3 12,3
m nick 12 11
m nick 25 5
m nick 18 3
m nick 15 12
"""

# the burrow chair: grain on the back and rails, the seat cushion of odd sized patches
CHAIR_0 = """
patch 2 20 6 22 thatch
patch 7 20 9 21 azure
patch 10 20 13 22 needle
patch 7 22 9 24 paint
patch 2 23 6 24 cream
patch 10 23 13 24 azure
on hair
line -1 4,15 4,17
line -1 11,13 11,15
line -1 6,13 8,13
line -1 3,27 5,27
p 10 26 hair 4
"""

CHAIR_1 = """
patch 2 20 5 21 needle
patch 6 20 9 22 thatch
patch 2 22 5 24 paint
patch 6 23 9 24 azure
on hair
line -1 10,14 10,17
line -1 10,22 10,24
line -1 3,27 5,27
"""

CHAIR_2 = """
on hair
line -1 6,18 6,20 7,22 7,24
line -1 9,19 9,21 10,23
line 1 5,19 5,22
line -1 4,15 4,17
line -1 11,13 11,15
"""

SHELF = """
on hair
line -1 3,15 7,15
line -1 18,15 23,15
m nick 12 15
line -1 4,27 9,27
line -1 20,27 26,27
line -1 2,19 2,22
line -1 29,19 29,23
line 1 17,14 20,14
"""

PLANT = """
on hair
line -1 3,26 6,26 8,27 11,27
line -1 5,25 8,25
m knot-s 11 25
line 1 9,26 12,26
"""

LISTS = {
    "round-burrow-table-0": WOOD_BURROW_0,
    "round-burrow-table-1": WOOD_BURROW_1,
    "round-table-0": WOOD_WALNUT,
    "armchair-0": ARMCHAIR_0,
    "armchair-1": ARMCHAIR_1,
    "armchair-2": ARMCHAIR_2,
    "quilt-bed-0": BED_0,
    "quilt-bed-1": BED_1,
    "braided-rug-0": BRAID_RUG,
    "braided-rug-1": BRAID_RUG.replace(" 1 0\n", " -1 0\n", 1),
    "burrow-rug-0": BURROW_RUG,
    "burrow-rug-1": on_side(BURROW_RUG),
    "burrow-hearth-0": HEARTH,
    "burrow-hearth-0-lit": HEARTH,
    "burrow-chair-0": CHAIR_0,
    "burrow-chair-1": CHAIR_1,
    "burrow-chair-2": CHAIR_2,
    "favour-shelf-0": SHELF,
    "burrow-plant-0": PLANT,
}
FBH2 = ("quilt-bed-1", "braided-rug-0", "braided-rug-1", "burrow-rug-0", "burrow-rug-1",
        "burrow-hearth-0", "burrow-hearth-0-lit", "burrow-chair-0", "burrow-chair-1",
        "burrow-chair-2", "favour-shelf-0", "burrow-plant-0")


def draw(name):
    pic = Pic(fbr_pic(name))
    pic.run(LISTS[name])
    return pic.a


def review(built, tag="fbh", names=None, before_commit=FBR):
    """<tag>-room.png and <tag>-before-after.png, as FBr's (fbr.review): FBh against FBr, or
    with `--fbh2` the FBh2 pictures against FBh part 1."""
    names = list(names or LISTS)
    unlit, lit = fb.room(built, False), fb.room(built, True)
    stand = list(fb.NAMES)
    half = len(stand) // 2 + 1
    rows = [[fbr.big(unlit, 3), fbr.big(lit, 3)]]
    for part in (stand[:half], stand[half:]):
        rows.append([fbr.big(fbr.floor_strip(built, part, 448), 3)])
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
    out.save(os.path.join(REVIEW_DIR, tag + "-room.png"))
    before = {n: fbr_pic(n, before_commit) for n in names}
    wid = 6 + sum(built[n].shape[1] + 4 for n in ["armchair-0"] * 2 + names)
    strips = [fbr.floor_strip(before, names, wid), fbr.floor_strip(built, names, wid)]
    ba = Image.new("RGBA", (wid * 3 + 24, 96 * 6 + 36), (50, 46, 44, 255))
    ba.alpha_composite(fbr.big(strips[0], 3), (12, 12))
    ba.alpha_composite(fbr.big(strips[1], 3), (12, 24 + 288))
    ba.save(os.path.join(REVIEW_DIR, tag + "-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, tag + "-room.png"), "and the before-after")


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
    two = "--fbh2" in sys.argv
    if "--view" in sys.argv:
        fbr.VIEW = os.path.join(REVIEW_DIR, "fbh2-crops") if two else VIEW
        fbr.view(built)
    if "--review" in sys.argv:
        now = {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fb.NAMES}
        if two:
            review(now, "fbh2", [n for n in FBH2 if not n.endswith("-lit")], FBH)
        else:
            review(now)


if __name__ == "__main__":
    main()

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

`--view` writes 8x crops to `FBH_VIEW` (default `art-source/build/review/fbh-crops`).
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


def fbr_pic(name):
    old, fbr.FBB = fbr.FBB, FBR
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
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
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

# the side turn: the quilt's rows run down the bed (head on the left); squares of three to five
# with seams that never line up, two folds across, the near edge rolled over the side
BED_1 = """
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
on paint,thatch,needle,azure,cream
line -1 19,27 22,28 26,30
line 1 19,26 22,27 26,29
line -1 19,45 23,44 26,43
line 1 19,44 23,43 26,42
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
}


def draw(name):
    pic = Pic(fbr_pic(name))
    pic.run(LISTS[name])
    return pic.a


def review(built):
    """fbh-room.png and fbh-before-after.png, as FBr's (fbr.review) with the FBh names."""
    names = list(LISTS)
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
    out.save(os.path.join(REVIEW_DIR, "fbh-room.png"))
    before = {n: fbr_pic(n) for n in fb.NAMES}
    wid = 6 + sum(built[n].shape[1] + 4 for n in ["armchair-0"] * 2 + names)
    strips = [fbr.floor_strip(before, names, wid), fbr.floor_strip(built, names, wid)]
    ba = Image.new("RGBA", (wid * 3 + 24, 96 * 6 + 36), (50, 46, 44, 255))
    ba.alpha_composite(fbr.big(strips[0], 3), (12, 12))
    ba.alpha_composite(fbr.big(strips[1], 3), (12, 24 + 288))
    ba.save(os.path.join(REVIEW_DIR, "fbh-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, "fbh-room.png"), "and fbh-before-after.png")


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
        fbr.VIEW = VIEW
        fbr.view(built)
    if "--review" in sys.argv:
        review({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fb.NAMES})


if __name__ == "__main__":
    main()

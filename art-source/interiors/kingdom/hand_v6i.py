"""V6i (note 136, V6): fixes from the V6h review. Run once (the PNGs are the source afterwards).
Writes: `part-cap-a/b/c` (one continuous plaster and timber partition seen from above: plaster flanks,
one oak plate, oak studs in the post cells), `part-leaf` (a full cell wide waist high slatted gate leaf on
a jamb post, with a latch bar), `mat-rush-steward` (a calmer, browner copy of the rush floor tile for the
steward's bedroom only), `kcounter-open` and `kcounter-latch` (cupboard variants), `face-pier-s` (the pier
face in the wall rows 8 to 10 with toothed blocks at the seams), and edits `sack-stack` (no outline on the
red box, a soft dithered contact shadow under the sacks).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6g as g  # noqa: E402

px, ks, h = g.px, g.ks, g.h
Sd, Au, K, Bk, O, O1, I = g.Sd, g.Au, g.K, g.Bk, g.O, g.O1, g.I
load, save, put, pts, new = g.load, g.save, g.put, g.pts, g.new
BROWN = os.path.join(HERE, "..", "brimmer")
L = lambda s: I("limewash", s)  # noqa: E731


# ------------------------------------------------------------------ partition caps (16x16)
def cap_base():
    """Plaster flanks (lit on the west, shaded on the east) with one oak plate down the middle. The edge
    rows are the same in every piece, so the plate and the plaster run on without a cut."""
    a = new(16, 16)
    a[:, 0] = L(4)
    a[:, 1] = L(6)
    a[:, 2:4] = L(5)
    a[:, 4] = L(4)
    a[:, 5] = Sd(2)
    a[:, 6] = Sd(4)
    a[:, 7:9] = Sd(3)
    a[:, 9] = Sd(3)
    a[:, 10] = Sd(2)
    a[:, 11] = L(3)
    a[:, 12] = L(4)
    a[:, 13:15] = L(5)
    a[:, 15] = L(3)
    return a


def cap_b():
    a = cap_base()
    pts(a, Sd(2), [(7, 2), (7, 3), (8, 6), (8, 7), (7, 11), (8, 12), (7, 13)])
    pts(a, Sd(4), [(7, 5), (8, 9), (7, 15)])
    pts(a, L(4), [(2, 9), (2, 10), (3, 11), (13, 4), (13, 5)])
    return a


def cap_c():
    a = cap_base()
    pts(a, Sd(2), [(7, 4), (8, 4), (8, 5), (7, 9), (7, 10), (8, 10), (7, 14)])  # a knot
    pts(a, Sd(1), [(7, 7)])
    pts(a, Sd(4), [(6, 8), (8, 12)])
    pts(a, L(4), [(2, 3), (3, 4), (3, 5), (2, 6), (13, 10), (13, 11), (14, 12)])  # a hairline crack
    return a


def cap_a():
    """A stud cell: the oak plate runs on, with an oak stud block either side tied to it."""
    a = cap_base()
    for x0, x1 in ((1, 4), (11, 14)):
        a[3, x0:x1 + 1] = Sd(4)
        a[4:11, x0:x1 + 1] = Sd(3)
        a[11, x0:x1 + 1] = Sd(2)
        a[12, x0:x1 + 1] = L(3)
    a[4:11, 1] = Sd(4)
    a[4:11, 14] = Sd(2)
    a[4:11, 4] = Sd(2)
    a[4:11, 11] = Sd(4)
    pts(a, Au(3), [(2, 5), (13, 5), (2, 9), (13, 9)])
    pts(a, Sd(2), [(3, 7), (12, 8), (3, 8)])
    return a


# ------------------------------------------------------------------ the gate leaf (16x18)
def leaf():
    """A waist high slatted gate leaf in oak, standing open off the wall on a jamb post (west edge) with
    brass hinge straps; a latch bar and a brass keeper at the free end. Dark edges so it holds on the
    cream floor; the floor shows between the pickets."""
    a = new(16, 22)
    # the jamb post, 4 wide, a cap and a dark foot
    a[0, 0:4] = O
    a[1, 0:4] = Sd(4)
    a[2:20, 0] = Sd(4)
    a[2:20, 1:3] = Sd(3)
    a[2:20, 3] = Sd(2)
    a[20:22, 0:4] = Sd(1)
    pts(a, Sd(2), [(2, 6), (1, 12), (2, 15)])
    # top rail (rows 5 to 8) and foot rail (rows 15 to 18), the leaf runs from the post to the free end
    for y0 in (5, 15):
        a[y0 - 1, 4:16] = O
        a[y0, 4:16] = Sd(4)
        a[y0 + 1:y0 + 3, 4:16] = Sd(3)
        a[y0 + 3, 4:16] = Sd(2)
        a[y0 + 4, 4:16] = O
    # pickets between the rails: 3 wide, 2 apart, dark sides
    for x in (5, 8, 11):
        a[9:15, x - 1] = O if x == 5 else a[9:15, x - 1]
        a[9:15, x] = Sd(4)
        a[9:15, x + 1] = Sd(3)
        a[9:15, x + 2] = Sd(2)
        a[9:15, x + 3] = O
    # the latch post at the free end, a dark latch bar across and a brass keeper
    a[4:20, 14] = Sd(3)
    a[4:20, 15] = O
    a[4:20, 13] = Sd(4)
    a[11:13, 6:16] = Bk(3)
    a[11, 6:16] = Bk(2)
    a[12, 6:16] = Bk(1)
    a[11:13, 12:15] = Au(3)
    put(a, 11, 13, Au(4))
    put(a, 12, 14, Au(2))
    # brass hinge straps from the post across the rails
    for y in (5, 15):
        a[y:y + 2, 3:8] = Au(3)
        put(a, y, 3, Au(4))
        put(a, y + 1, 7, Au(2))
    # a soft contact shadow under the leaf and the post
    a[21, 4:16] = 0
    for x in range(4, 16, 2):
        a[21, x] = K(2)
    return a


# ------------------------------------------------------------------ the calmer rush floor tile (48x48)
def mat_rush_steward():
    pal = px.variant_palette("home")
    src = px.read_indexed(os.path.join(HERE, "..", "coverings", "floor-rush.png"))
    cand = set(int(v) for v in np.unique(src) if v)
    for n in "abcd":
        cand |= set(int(v) for v in np.unique(px.read_indexed(os.path.join(BROWN, "plank-%s.png" % n))) if v)
    for s in range(1, 7):
        if ("siding", s) in px.INDEX_OF:
            cand.add(I("siding", s))
    cand = sorted(c for c in cand if c)
    col = np.array([pal[c][:3] for c in cand], float)
    plank = np.array([pal[int(c)][:3] for c in px.read_indexed(os.path.join(BROWN, "plank-a.png")).ravel() if c], float).mean(0)
    mean = np.array([pal[int(v)][:3] for v in src.ravel()], float).mean(0)
    out = np.zeros_like(src)
    for y in range(48):
        for x in range(48):
            c = np.array(pal[int(src[y, x])][:3], float)
            c = mean + (c - mean) * 0.62  # the weave contrast cut by a third and a bit
            c = c * 0.76 + plank * 0.24  # a step toward the plank brown
            out[y, x] = cand[int(np.abs(col - c).sum(1).argmin())]
    return out


# ------------------------------------------------------------------ cupboard variants (16x32)
def cup_open():
    a = load("../brimmer/kcounter") if False else px.read_indexed(os.path.join(BROWN, "kcounter.png")).copy()
    a[18:29, 8:14] = I("timber", 0)  # the dark inside
    a[22, 8:12] = I("siding", 2)  # a shelf
    a[23, 8:12] = I("siding", 1) if True else 0
    pts(a, I("cream", 4), [(9, 20), (10, 20), (11, 20), (9, 21), (10, 21), (11, 21)])  # a stack of plates
    pts(a, I("cream", 3), [(9, 21), (10, 21), (11, 21)])
    pts(a, I("amber", 3), [(9, 25), (10, 25), (9, 26), (10, 26), (9, 27), (10, 27)])  # a jar
    pts(a, I("amber", 4), [(9, 25), (10, 26)])
    a[18:29, 12:14] = I("siding", 3)  # the door leaf swung out, seen edge on
    a[18, 12:14] = I("siding", 4)
    a[18:29, 12] = I("siding", 4)
    put(a, 22, 12, I("gold", 3))
    a[28, 12:14] = I("siding", 2)
    return a


def cup_latch():
    a = px.read_indexed(os.path.join(BROWN, "kcounter.png")).copy()
    a[21, 2:14] = Bk(3)
    a[22, 2:14] = Bk(2)
    a[23, 2:14] = Bk(1)
    put(a, 22, 6, I("gold", 3))
    put(a, 22, 9, I("gold", 3))
    put(a, 21, 1, I("gold", 3))
    put(a, 21, 14, I("gold", 3))
    pts(a, Bk(2), [(8, 24), (8, 25)])  # the peg the bar drops over
    return a


# ------------------------------------------------------------------ the pier face in the wall rows (16x48)
def pier_s():
    """Plaster top, the oak post, and toothed blocks at the two seams: timber blocks bite into the plaster
    on the west, plaster blocks on the east, in alternating bands so the cut is not a straight line."""
    tiles_b = px.read_indexed(os.path.join(BROWN, "bface-plain-0.png")).copy()
    pier = px.read_indexed(os.path.join(HERE, "face-pier.png"))
    tf = px.read_indexed(os.path.join(BROWN, "tface-post.png"))
    bf = px.read_indexed(os.path.join(BROWN, "bface-plain-0.png"))
    a = tiles_b
    a[7:, 5:11] = pier[7:, 5:11]
    a[7:14, :] = pier[7:14, :]
    left = [(14, 20, 3), (21, 27, 0), (28, 34, 2), (35, 41, 0), (42, 47, 3)]
    right = [(14, 20, 0), (21, 27, 3), (28, 34, 0), (35, 41, 3), (42, 47, 0)]
    for y0, y1, n in left:
        for y in range(y0, y1 + 1):
            for x in range(n):
                a[y, x] = tf[y, 16 - n + x]
        if n:
            a[y0, 0:n] = Sd(4)
            a[y1, 0:n] = Sd(2)
            a[y0:y1 + 1, n] = np.where(a[y0:y1 + 1, n] == 0, 0, L(3))
    for y0, y1, n in right:
        for y in range(y0, y1 + 1):
            for x in range(n):
                a[y, 15 - x] = bf[y, x]
        if n:
            a[y0, 16 - n:] = L(6)
            a[y1, 16 - n:] = L(3)
            a[y0:y1 + 1, 15 - n] = L(3)
    return a


# ------------------------------------------------------------------ the sack stack edits (32x32)
def sack_edit():
    a = load("sack-stack")
    ramp = lambda r: {px.INDEX_OF[(r, s)] for s in range(0, 8) if (r, s) in px.INDEX_OF}  # noqa: E731
    wool = ramp("wool")
    boxc = ramp("siding") | ramp("cloth")
    dark = I("timber", 0)
    hh, ww = a.shape
    redo = []
    for y in range(hh):
        for x in range(ww):
            if a[y, x] != dark:
                continue
            nb4 = [(y + dy, x + dx) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= y + dy < hh and 0 <= x + dx < ww]
            nb8 = [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and 0 <= y + dy < hh and 0 <= x + dx < ww]
            if any(a[p] in wool for p in nb8):
                continue
            bn = [p for p in nb4 if a[p] in boxc]
            if bn:
                redo.append((y, x, bn))
    for y, x, bn in redo:
        a[y, x] = I("siding", 4) if bn[0][0] > y else a[bn[0]]
    # corner specks of the old rim: transparent so the box has soft corners
    for y in range(hh):
        for x in range(ww):
            if a[y, x] == dark and x >= 18 and y <= 19:
                n8 = [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and 0 <= y + dy < hh and 0 <= x + dx < ww]
                if not any(a[p] in wool for p in n8) and sum(a[p] in boxc for p in n8) <= 2:
                    a[y, x] = 0
    # a soft contact shadow: the hard bottom rim becomes a stippled stone shadow
    for x in range(ww):
        if a[31, x] == dark:
            a[31, x] = K(2) if x % 2 == 0 else 0
    for x in range(1, ww - 1):
        if a[31, x] == 0 and a[30, x] == dark and x % 2 == 1:
            a[31, x] = K(1)
    return a


def main():
    for n, a in (("part-cap-a", cap_a()), ("part-cap-b", cap_b()), ("part-cap-c", cap_c()), ("part-leaf", leaf()),
                 ("mat-rush-steward", mat_rush_steward()), ("kcounter-open", cup_open()),
                 ("kcounter-latch", cup_latch()), ("face-pier-s", pier_s()), ("sack-stack", sack_edit())):
        save(n, a)
    print("V6i pieces written")


if __name__ == "__main__":
    main()

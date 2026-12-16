"""V6g (note 136, V6): the hand shape pass on the steward's rooms. Run once (the PNGs are the source
afterwards). Writes: `part-cap-a/b/c` (the top of a Brimmer timber and plaster partition, 16x16),
`part-sill` (a doorway threshold, 16x32), `part-leaf` (a low half gate leaf, 16x12), `hang-stitch`
(a framed embroidered panel, 32x16, no letters), a redrawn `sack-stack` (soft undyed sacks) and a
reworked `face-pier` (stone toothing where the plaster partition meets the stone wall).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6d1 as d1  # noqa: E402

h, ks, px = d1.h, d1.ks, d1.px
K, Sd, Au, Cl, Cr, Th, Bk, O, O1, I = h.K, h.Sd, h.Au, h.Cl, h.Cr, h.Th, h.Bk, h.O, h.O1, h.I
Sg = ks.Sg
Wl = lambda s: I("wool", s)  # noqa: E731
load, save, put = d1.load, d1.save, h.put


def pts(a, v, coords):
    for x, y in coords:
        put(a, y, x, v)


def new(w, hh):
    return np.zeros((hh, w), np.uint8)


# ------------------------------------------------------------------ partition caps (16x16)
def cap_base():
    a = new(16, 16)
    a[:, 0] = O
    a[:, 15] = O
    a[:, 1] = Sd(4)  # the lit edge
    a[:, 2] = Sd(4)
    a[:, 3:13] = Sd(3)
    a[:, 13] = Sd(2)
    a[:, 14] = Sd(1)
    a[:, 8] = Sd(2)  # the seam between two plates
    a[:, 9] = Sd(3)
    return a


def cap_a():
    """A post joint: a square oak post head across the cap, two nails, a dark joint either side."""
    a = cap_base()
    a[0:3, 1:15] = Sd(2)
    a[3, 1:15] = O1
    a[11, 1:15] = O1
    a[12:16, 1:15] = Sd(2)
    a[4:11, 2:14] = Sd(3)
    a[4, 2:14] = Sd(4)
    a[5:10, 2] = Sd(4)
    a[10, 2:14] = Sd(2)
    a[4:11, 13] = Sd(2)
    a[7, 5:11] = Sd(2)  # the cross grain of the post head
    pts(a, Au(3), [(4, 6), (11, 6), (4, 9), (11, 9)])
    pts(a, Au(2), [(4, 7), (11, 7), (4, 10), (11, 10)])
    return a


def cap_b():
    a = cap_base()
    pts(a, Sd(2), [(5, 2), (6, 2), (5, 3), (11, 4), (12, 4), (4, 8), (4, 9), (5, 9), (10, 11), (11, 11), (11, 12)])
    pts(a, Sd(4), [(5, 6), (6, 6), (11, 9), (10, 14), (6, 13)])
    a[4:6, 11:13] = Sd(2)  # a small knot
    put(a, 4, 11, Sd(1))
    return a


def cap_c():
    """A scarf joint where two plates meet, one nail; plain grain."""
    a = cap_base()
    a[7, 3:13] = O1
    a[8, 3:13] = Sd(4)
    a[6, 3:13] = Sd(4)
    pts(a, Au(3), [(5, 4), (10, 11)])
    pts(a, Sd(2), [(4, 12), (5, 12), (6, 13), (11, 2), (12, 2), (12, 3), (4, 1), (4, 2)])
    pts(a, Sd(4), [(7, 12), (11, 5)])
    return a


# ------------------------------------------------------------------ the doorway sill (16x32) and leaf
def sill():
    a = new(16, 32)
    a[:, 3] = O
    a[:, 12] = O
    a[:, 4] = Sd(4)
    a[:, 5:10] = Sd(3)
    a[:, 10] = Sd(2)
    a[:, 11] = Sd(1)
    for y in (0, 31):
        a[y, 3:13] = O
    a[15:17, 4:12] = Sd(2)  # the plank joint
    a[14, 4:12] = Sd(4)
    pts(a, Au(3), [(5, 3), (10, 3), (5, 28), (10, 28)])
    # worn: pale centre where feet cross, dark dips at the joint
    pts(a, Sd(4), [(7, 8), (8, 8), (7, 9), (8, 9), (6, 10), (7, 10), (8, 10), (7, 20), (8, 20), (7, 21), (8, 22), (6, 23), (7, 23)])
    pts(a, Sd(2), [(6, 5), (9, 6), (6, 25), (9, 26), (7, 29), (8, 18)])
    # the north jamb foot: a dark socket for the hinge, the south jamb a latch plate
    a[0:2, 4:12] = Sd(1)
    put(a, 2, 4, Au(3))
    put(a, 29, 11, Au(2))
    return a


def leaf():
    """A low half gate leaf standing open, hinged at its left: top rail, pickets, foot rail."""
    a = new(16, 12)
    a[0, 1:15] = O
    a[1, 1:15] = Sd(4)
    a[2, 1:15] = Sd(3)
    a[3, 1:15] = Sd(2)
    a[4, 1:15] = O1
    for x in (2, 5, 8, 11, 13):
        a[4:10, x] = Sd(3)
        a[4:10, x + 1] = Sd(2)
        a[10, x:x + 2] = O
        a[4, x] = O1
    a[8, 1:15] = Sd(2)
    a[9, 1:15] = Sd(3)
    a[10, 1:15] = O
    a[9, 1:15] = Sd(1)
    a[0:11, 0] = O
    a[0:11, 15] = O
    put(a, 2, 1, Au(3))
    put(a, 8, 1, Au(3))
    a[1:3, 0] = Au(2)
    a[7:9, 0] = Au(2)
    return a


# ------------------------------------------------------------------ the framed embroidered panel (32x16)
def hang():
    a = new(32, 16)
    box = ks.box
    box(a, 0, 0, 31, 15, Sd(3))
    a[1, 1:31] = Sd(4)
    a[1:15, 1] = Sd(4)
    a[14, 1:31] = Sd(2)
    a[1:15, 30] = Sd(2)
    a[2:14, 2:30] = Cr(3)  # the cloth
    a[2, 2:30] = Cr(2)
    a[2:14, 2] = Cr(2)
    # a stitched border: dashes in red, a gap at the corners
    for x in range(4, 28, 2):
        a[3, x] = Cl(3)
        a[12, x] = Cl(3)
    for y in range(5, 11, 2):
        a[y, 4] = Cl(3)
        a[y, 27] = Cl(3)
    # a tree of green stitches in a diamond, grey trunk, three red berries
    pts(a, Sg(3), [(15, 4), (16, 4), (14, 5), (15, 5), (16, 5), (17, 5), (13, 6), (14, 6), (15, 6), (16, 6), (17, 6), (18, 6),
                   (14, 7), (15, 7), (16, 7), (17, 7), (15, 8), (16, 8)])
    pts(a, Sg(4), [(15, 4), (14, 5), (13, 6), (14, 6)])
    pts(a, Sg(2), [(17, 7), (18, 6), (16, 8), (17, 6)])
    pts(a, Cl(3), [(15, 6), (17, 5), (14, 7)])
    pts(a, Sd(2), [(15, 9), (16, 9), (15, 10), (16, 10), (15, 11), (16, 11)])
    pts(a, Th(3), [(13, 11), (14, 11), (17, 11), (18, 11)])
    # two small gold diamonds either side
    for cx in (8, 23):
        pts(a, Au(3), [(cx, 6), (cx - 1, 7), (cx + 1, 7), (cx, 8)])
        put(a, 7, cx, Au(4))
        pts(a, Sg(3), [(cx, 10), (cx, 11)])
    # the hanging cord and rings
    pts(a, O1, [(4, 0), (27, 0)])
    return a


# ------------------------------------------------------------------ soft undyed sacks (32x32)
def sack_stack():
    a = new(32, 32)

    def sack(cx, y1, w, hgt, lean, shade=0):
        """One sack: base row y1, total width w, height hgt, the neck leaning by `lean` px."""
        y0 = y1 - hgt + 1
        rows = {}
        for y in range(y0, y1 + 1):
            t = (y - y0) / (hgt - 1)
            if t < 0.14:
                hw = 1.5
            elif t < 0.3:
                hw = 1.5 + (w / 2 - 1.5) * ((t - 0.14) / 0.16) ** 0.8 * 0.55
            else:
                hw = w / 2 * (0.62 + 0.38 * min(1, (t - 0.3) / 0.35) ** 0.6)
            if t > 0.92:
                hw -= 1.2
            off = lean * max(0, 1 - t / 0.5) ** 1.5
            rows[y] = (cx + off - hw, cx + off + hw)
        for y, (xa, xb) in rows.items():
            xa, xb = int(round(xa)), int(round(xb))
            for x in range(xa, xb + 1):
                t = (y - y0) / (hgt - 1)
                u = (x - xa) / max(1, xb - xa)
                v = Wl(4)
                if u > 0.62 or t > 0.82:
                    v = Wl(3)
                if u > 0.86 or t > 0.93:
                    v = Wl(2)
                if u < 0.22 and 0.25 < t < 0.7:
                    v = Wl(5)
                put(a, y, x, v)
            put(a, y, xa, O)
            put(a, y, xb, O)
        xa, xb = rows[y1]
        a[y1, int(round(xa)):int(round(xb)) + 1] = O
        xa, xb = rows[y0]
        a[y0, int(round(xa)):int(round(xb)) + 1] = O
        ny = y0 + 2
        xa, xb = rows[ny]
        a[ny, int(round(xa)) + 1:int(round(xb))] = Th(3)  # the tied cord
        put(a, ny + 1, int(round(xb)), Th(2))
        # the ears of the slumped top: two tufts either side of the cord
        put(a, y0 - 1, int(round(rows[y0][0])) - 1, O)
        put(a, y0 - 1, int(round(rows[y0][1])) + 1, O)
        put(a, y0, int(round(rows[y0][0])) - 1, Wl(4))
        put(a, y0, int(round(rows[y0][1])) + 1, Wl(3))
        # fold shadows run down from the neck, and one slump fold across the belly
        for k in range(1, int(hgt * 0.55)):
            y = y0 + 3 + k
            x = int(round(cx + lean * max(0, 1 - (y - y0) / (hgt * 0.5)) ** 1.5)) - 1 + (k // 3)
            if y in rows and rows[y][0] + 2 < x < rows[y][1] - 2:
                put(a, y, x, Wl(2))
        yb = y0 + int(hgt * 0.62)
        xa, xb = rows[yb]
        for x in range(int(xa) + 3, int(xb) - 3):
            put(a, yb + (x % 2), x, Wl(2))
        put(a, y0 + int(hgt * 0.45), int(rows[y0 + int(hgt * 0.45)][0]) + 2, Wl(5))
        put(a, y1 - 2, int(rows[y1 - 2][0]) + 2, Wl(5))

    box = ks.box
    box(a, 19, 8, 29, 18, Cl(2))  # the lidded crock, as before but darker
    a[9, 20:29] = Sd(3)
    a[10, 20:29] = Sd(4)
    a[11:13, 20:29] = Cl(3)
    a[12:16, 20] = Cl(3)
    a[16:18, 21:28] = Cl(1)
    sack(11, 22, 15, 15, 1)  # tall leaning sack behind, left
    sack(9, 31, 17, 14, -2)  # front left, slumped
    sack(24, 31, 15, 12, 2)  # front right
    return a


# ------------------------------------------------------------------ the north pier: plaster and stone
def face_pier():
    a = px.read_indexed(os.path.join(HERE, "face-plain-0.png")).copy()
    base = px.read_indexed(os.path.join(HERE, "..", "brimmer", "bface-plain-0.png")).copy()
    old = load("face-pier")
    a[14:48, :] = base[14:48, :]
    a[7:14, :] = old[7:14, :]  # the oak plate
    a[14:48, 5:11] = old[14:48, 5:11]  # the post
    # toothing: stone course ends that bite into the plaster, different on each side
    left = {(14, 24): 3, (25, 36): 2, (37, 46): 4}
    right = {(14, 24): 2, (25, 36): 4, (37, 46): 3}
    for (y0, y1), n in left.items():
        for y in range(y0, y1 + 1):
            for x in range(0, n):
                a[y, x] = K(3)
            a[y, n] = K(1)
            put(a, y, 0, K(4) if y % 5 else K(3))
        a[y0, 0:n] = K(4)
        a[y1, 0:n + 1] = K(2)
        a[y1 + 1, 0:n + 1] = K(1) if y1 < 47 else a[y1 + 1, 0:n + 1]
    for (y0, y1), n in right.items():
        for y in range(y0, y1 + 1):
            for x in range(16 - n, 16):
                a[y, x] = K(3)
            a[y, 15 - n] = K(1)
            put(a, y, 15, K(2))
        a[y0, 16 - n:] = K(4)
        a[y1, 15 - n:] = K(2)
        a[y1 + 1, 15 - n:] = K(1) if y1 < 47 else a[y1 + 1, 15 - n:]
    # a few plaster crumbs at the join
    pts(a, Cr(2), [(4, 26), (3, 38), (12, 18), (11, 31), (12, 42)])
    a[46:48, 4:12] = Sd(1)
    return a


def main():
    save("part-cap-a", cap_a())
    save("part-cap-b", cap_b())
    save("part-cap-c", cap_c())
    save("part-sill", sill())
    save("part-leaf", leaf())
    save("hang-stitch", hang())
    save("sack-stack", sack_stack())
    save("face-pier", face_pier())
    print("V6g pieces written")


if __name__ == "__main__":
    main()

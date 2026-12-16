"""V6d3 (note 136, V6): plain side faces get their block structure back (full course vertical joints,
one darker block per face, hand placed chips and one stain), and three different stacked side notice
pieces (notice-side, notice-side-b, notice-side-c). Run once (the PNGs are the source afterwards)."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6d2 as d2  # noqa: E402

d1, h, ks, px = d2.d1, d2.h, d2.ks, d2.px
K, Cr, Th, I = d2.K, d2.Cr, d2.Th, d2.I
load, save, put = d2.load, d2.save, d2.put

COURSES = ((14, 22), (25, 34), (37, 44))  # body rows of the three courses (bed joints between)

# per face: a vertical joint x per course (full course height, 1 px, wobbling once), one darker block
# (course, x0, x1), a stain (x, y, w, h) of K2 on K3, and chips (x, y)
PLAN = {
    "face-plain-0": dict(j=(9, 4, 11), dark=(1, 4, 8), stain=(10, 28, 3, 4), chips=[(2, 20), (13, 38)]),
    "face-plain-1": dict(j=(5, 11, 7), dark=(0, 5, 10), stain=(2, 27, 4, 3), chips=[(12, 16), (4, 42), (13, 30)]),
    "face-plain-2": dict(j=(12, 6, 3), dark=(2, 3, 5), stain=(8, 17, 3, 3), chips=[(1, 30), (10, 20)]),
    "face-window": dict(j=(7, 12, 5), dark=(1, 8, 11), stain=(1, 16, 4, 3), chips=[(14, 20), (3, 41), (11, 29)]),
}


def structure(n, p):
    a = load(n)
    for c, x in enumerate(p["j"]):
        y0, y1 = COURSES[c]
        wob = y0 + 3 + c
        for y in range(y0, y1 + 1):
            xx = x + (1 if y > wob else 0)
            put(a, y, xx, K(1) if (y + c) % 4 else K(2))
            put(a, y, min(xx + 1, 15), K(4))
    c, x0, x1 = p["dark"]
    y0, y1 = COURSES[c]
    for y in range(y0 + 1, y1):
        for x in range(x0, x1):
            if a[y, x] == K(3) or a[y, x] == K(4):
                a[y, x] = K(2) if (x + y) % 5 else K(3)
    sx, sy, sw, sh = p["stain"]
    for y in range(sy, sy + sh):
        for x in range(sx, sx + sw):
            if a[y, x] in (K(3), K(4)) and (x + y) % 4:
                a[y, x] = K(2)
    for x, y in p["chips"]:
        d2.chip(a, x, y)
    save(n, a)


def notices():
    side_a = [(2, 4, 11, 14, Cr(4), "head"), (7, 16, 7, 8, I("linen", 3), "text"), (2, 21, 5, 6, Cr(3), "text")]
    side_b = [(3, 3, 10, 9, I("linen", 3), "text"), (2, 13, 6, 7, Cr(3), "text"), (9, 14, 5, 6, Cr(4), "blank"),
              (4, 22, 8, 6, Th(4), "text")]
    side_c = [(1, 5, 8, 12, Cr(4), "text"), (9, 4, 5, 5, I("linen", 4), "blank"), (6, 19, 8, 8, Cr(3), "head")]
    save("notice-side", d2.notice(16, side_a))
    b = d2.notice(16, side_b)
    for i in range(0, 4):  # a folded corner on the top sheet
        put(b, 3 + i, 12 - i, K(1))
    save("notice-side-b", b)
    c = d2.notice(16, side_c)
    for dy in range(4):  # a parcel tag: a small buff tag on a cord, hung from a nail
        for dx in range(3):
            put(c, 12 + dy, 11 + dx, Cr(3))
    put(c, 11, 12, Th(4))
    put(c, 12, 12, K(1))
    put(c, 15, 12, K(1))
    save("notice-side-c", c)


def main():
    for n, p in PLAN.items():
        structure(n, p)
    notices()
    px.write_indexed(ks.sheet(ks.load()), os.path.join(HERE, "set-sheet.png"))
    print("V6d3 hand edits written")


if __name__ == "__main__":
    main()

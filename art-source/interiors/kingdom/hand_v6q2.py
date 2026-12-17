"""V6q2 (note 136, V6): the hand shape pass on the Long Table pieces of the restored hall key frame. Run once
(the PNGs are the source afterwards; `seed_long_table.py` stays FROZEN). Rewrites in this folder:

- `long-table-l/-m/-ml/-mc/-r` (32x32): an oak back border with a lit edge, the red runner cloth on top with
  its gold threads, a lit crest where it turns over the front edge and a hanging drape in folds with a gold
  hem, a dark underside with a dithered ground shadow, trestle legs on `l`, `r` and `ml`, a brass candlestick
  (cup, cream candle, lit flame) on `mc`; the right cap is the left cap flipped (no stray corner);
- `long-bench-l/-m/-ml/-r` (16x16, the south row): a plank seat with a lit nosing, a shadowed face, short legs
  and a dithered ground shadow; `long-bench-n-*` (the north row, seen from behind): sits lower, in the table's
  shade, with a lit back edge toward the viewer; `long-stool`: a round red pad on three legs;
- `mat-stall` (44x18): the herb stall's mat with soft, ragged rush edges and rounded corners.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6n2 as n2  # noqa: E402

px, ks, K, Sd, Au, O, O1, I, new, load, save = n2.px, n2.ks, n2.K, n2.Sd, n2.Au, n2.O, n2.O1, n2.I, n2.new, n2.load, n2.save
Rd, Cm = n2.Cl, n2.Cr  # Cl is the red cloth in the seed, Cr the cream (hand_v6n2 names)
SH1, SH2 = K(1), K(2)


def box(a, x0, y0, x1, y1, v):
    a[y0:y1, x0:x1] = v


def table(kind):
    a = new(32, 32)
    box(a, 0, 2, 32, 3, O)  # back edge
    box(a, 0, 3, 32, 4, Sd(4))  # lit top edge
    box(a, 0, 4, 32, 6, Sd(3))
    for x in (5, 19):
        a[5, x] = Sd(2)
    a[4, 11] = Sd(2)
    box(a, 0, 6, 32, 16, Rd(3))  # the runner cloth on top
    box(a, 0, 6, 32, 7, Rd(4))
    box(a, 0, 14, 32, 16, Rd(2))
    box(a, 0, 8, 32, 9, Au(2))
    box(a, 0, 13, 32, 14, Au(2))
    for x in range(1, 32, 4):
        a[10, x] = Au(3)
        a[11, x + 1] = Au(2)
    box(a, 0, 16, 32, 17, Rd(4))  # the crest where the cloth turns over the front edge
    for x in range(32):  # the hanging drape in folds, a gold hem
        f = x % 8
        c = (Rd(2), Rd(3), Rd(3), Rd(4), Rd(4), Rd(3), Rd(2), Rd(1))[f]
        end = 24 if 1 <= f <= 5 else 23
        for y in range(17, end):
            a[y, x] = c if y < end - 3 or f in (3, 4) else Rd(2) if f != 7 else Rd(1)
        a[end, x] = Au(3) if f in (2, 4) else Au(2)
    for x in range(32):  # the dark underside and the ground shadow
        for y in range(24, 28):
            if a[y, x] == 0:
                a[y, x] = O1 if y == 24 or (y == 25) else (SH1 if (x + y) % 2 == 0 else 0) if y == 26 else (SH2 if (x + y) % 2 == 0 else 0)
    for x in range(32):
        if a[27, x] == 0 and (x % 2 == 1):
            a[27, x] = SH2
        if a[28, x] == 0 and x % 4 == 0:
            a[28, x] = SH2
    if kind == "mc":  # a brass candlestick on the cloth: base, cup, cream candle, lit flame
        box(a, 12, 13, 21, 15, O)
        box(a, 13, 13, 20, 14, Au(3))
        box(a, 13, 14, 20, 15, Au(2))
        box(a, 15, 11, 18, 13, Au(3))
        a[12, 17] = Au(2)
        box(a, 14, 10, 19, 11, Au(4))
        box(a, 15, 6, 18, 10, Cm(4))
        a[6:10, 17] = Cm(3)
        a[5, 16] = O
        a[4, 16] = Au(4)
        a[3, 16] = I("amber", 3)
        a[2, 16] = I("amber", 2)
        box(a, 21, 14, 24, 15, Rd(1))  # its shadow on the cloth
        box(a, 26, 9, 30, 12, O)  # a small bowl
        box(a, 27, 9, 30, 11, Sd(3))
        a[9, 27] = Sd(4)
    if kind in ("l", "ml"):  # the trestle legs under the drape
        x0 = {"l": 4, "ml": 12}[kind]
        box(a, x0, 25, x0 + 8, 32, O)
        box(a, x0 + 1, 25, x0 + 7, 31, Sd(2))
        box(a, x0 + 1, 25, x0 + 3, 31, Sd(3))
        box(a, x0 + 6, 25, x0 + 7, 31, Sd(1))
        box(a, x0 + 1, 28, x0 + 7, 29, Sd(1))  # a stretcher
    if kind == "l":  # the cap: a rounded end, wood edge showing past the cloth
        a[2:4, 0] = 0
        a[3, 1] = O
        box(a, 0, 4, 1, 25, O)
        box(a, 1, 4, 2, 6, Sd(4))
        a[24, 0] = 0
        a[25, 0] = 0
        box(a, 1, 6, 2, 25, Rd(1))
        a[23:26, 1] = O
        a[5, 0] = O
    return a


def bench(kind, north=False):
    a = new(16, 16)
    r = 1 if north else 0
    box(a, 0, 3 + r, 16, 4 + r, O)
    box(a, 0, 4 + r, 16, 5 + r, Sd(4))  # lit nosing (north: lit back edge toward the viewer)
    top = Sd(2) if north else Sd(3)  # the north seat sits in the table's shade
    box(a, 0, 5 + r, 16, 8 + r, top)
    for x in (4, 12):
        a[6 + r, x] = Sd(1) if north else Sd(2)
    box(a, 0, 8 + r, 16, 9 + r, Sd(4) if not north else Sd(3))  # the front edge catches light
    box(a, 0, 9 + r, 16, 10 + r, Sd(2))  # the shadowed face
    box(a, 0, 10 + r, 16, 11 + r, Sd(1))
    box(a, 0, 11 + r, 16, 12 + r, O)
    for x in range(16):  # the shadow under the seat
        if (x + r) % 2 == 0:
            a[12 + r, x] = SH2
            a[13 + r, x] = SH1 if x % 4 == 0 else 0
    if kind in ("l", "r", "ml"):
        x0 = {"l": 2, "r": 11, "ml": 6}[kind]
        box(a, x0 - 1, 11 + r, x0 + 4, 15 + r, O)
        box(a, x0, 11 + r, x0 + 3, 15 + r, Sd(2))
        box(a, x0, 11 + r, x0 + 1, 15 + r, Sd(3))
    if kind == "l":
        a[3 + r, 0] = 0
        a[4 + r, 0] = O
        a[11 + r, 0] = 0
        box(a, 0, 5 + r, 1, 11 + r, O)
    return a


def stool():
    a = new(16, 16)
    for y, (xl, xr) in {3: (5, 10), 4: (3, 12), 5: (2, 13), 6: (2, 13), 7: (2, 13), 8: (3, 12), 9: (5, 10)}.items():
        a[y, xl:xr + 1] = O
    for y, (xl, xr) in {4: (5, 10), 5: (3, 12), 6: (3, 12), 7: (3, 12), 8: (5, 10)}.items():
        a[y, xl:xr + 1] = Rd(3)
    box(a, 5, 4, 9, 5, Rd(4))
    box(a, 3, 5, 6, 7, Rd(4))
    a[5, 6:8] = Rd(4)
    box(a, 8, 7, 13, 8, Rd(2))
    box(a, 5, 8, 11, 9, Rd(2))
    a[6, 7:9] = Rd(2)  # a button
    box(a, 5, 9, 11, 10, Sd(3))  # the seat rim
    box(a, 5, 10, 11, 11, O1)
    for x in (4, 7, 10):  # three legs, the outer two straight, the middle one in front
        box(a, x, 11, x + 2, 15, Sd(2))
        box(a, x, 11, x + 1, 15, Sd(3))
        box(a, x, 15, x + 2, 16, O)
    for x in range(3, 14):
        if x % 2 == 0 and a[15, x] == 0:
            a[15, x] = SH2
    return a


def mat_stall():
    a = load("mat-stall")
    h, w = a.shape
    keep = a.copy()
    for y in range(h):
        for x in range(w):
            d = min(x, y, w - 1 - x, h - 1 - y)
            rnd = (x * 7 + y * 13 + x * y) % 5
            if d == 0 and rnd < 2:  # ragged outer rim
                a[y, x] = 0
            if d <= 1 and (x in (0, w - 1) or x in (1, w - 2)) and y in (0, 1, h - 2, h - 1):
                a[y, x] = 0  # round the corners
            elif d == 1 and rnd == 0 and keep[y, x]:
                a[y, x] = n2.dn(keep[y, x])
    tan = keep[h // 2, w // 2]
    for y in range(1, h - 1):  # the green bands break up into the tan, no hard stripes
        for x in range(1, w - 1):
            if a[y, x] and px.RAMP_OF[a[y, x]] in ("lawn", "grass", "meadow", "leaf", "olive", "sage") and (x + y) % 2 == 0:
                a[y, x] = tan
    return a


def main():
    t = {"long-table-" + k: table(k) for k in ("l", "m", "ml", "mc")}
    t["long-table-r"] = table("l")[:, ::-1].copy()
    for k in ("l", "m", "ml"):
        t["long-bench-" + k] = bench(k)
        t["long-bench-n-" + k] = bench(k, True)
    t["long-bench-r"] = bench("l")[:, ::-1].copy()
    t["long-bench-n-r"] = bench("l", True)[:, ::-1].copy()
    t["long-stool"] = stool()
    t["mat-stall"] = mat_stall()
    for n, a in t.items():
        save(n, a)
    print("V6q2 saved:", ", ".join(t))


if __name__ == "__main__":
    main()

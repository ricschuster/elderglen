"""V6q1 (note 136 V6, note 40 decision 9): the Long Table of the restored hall, drawn as tiling pieces.

    python3 art-source/interiors/kingdom/seed_long_table.py          # first seed; refuses once PNGs exist
    python3 art-source/interiors/kingdom/seed_long_table.py --force  # reseed (loses hand work)

FROZEN = True once the shape pass (a separate package) starts. The table is 26 by 2 tiles (416x32) with a
bench row above and below (26 by 1 tile) and a stool at each end (tiles 13 and 40 of the map):

- `long-table-l`, `long-table-r` (32x32 end caps with a trestle), `long-table-m` (32x32 plain),
  `long-table-ml` (32x32 with a trestle leg), `long-table-mc` (32x32 with a brass candlestick): lay l, then
  eleven m pieces (`ml` every third, `mc` every third offset by one), then r.
- `long-bench-l`, `long-bench-r`, `long-bench-m`, `long-bench-ml` (16x16, the last with a leg): one row each
  side, 26 tiles.
- `long-stool` (16x16): the end seat, an oak stool with a red pad.

Same oak (siding ramp) and brass as the hub counters; a red runner cloth with a gold thread down the middle.
"""
import os
import sys

import numpy as np

FROZEN = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6n2 as n2  # noqa: E402

px, Sd, Au, Cl, O, O1, new = n2.px, n2.Sd, n2.Au, n2.Cl, n2.O, n2.O1, n2.new
NAMES = ["long-table-l", "long-table-m", "long-table-ml", "long-table-mc", "long-table-r",
         "long-bench-l", "long-bench-m", "long-bench-ml", "long-bench-r", "long-stool"]


def box(a, x0, y0, x1, y1, v):
    a[y0:y1, x0:x1] = v


def table(kind):
    """32x32: top rows 2 to 21, apron 22 to 26, a leg below on l, r and ml."""
    a = new(32, 32)
    box(a, 0, 2, 32, 3, O)  # back edge
    box(a, 0, 3, 32, 22, Sd(3))
    box(a, 0, 3, 32, 4, Sd(4))
    box(a, 0, 21, 32, 22, Sd(2))
    for y in (6, 19):  # long plank seams, hand placed breaks
        box(a, 0, y, 32, y + 1, Sd(2))
    for y, x in ((6, 9), (6, 22), (19, 3), (19, 17)):
        a[y, x] = Sd(3)
    for y, x in ((4, 20), (12, 5), (20, 26)):  # a few knots
        a[y, x] = Sd(2)
    box(a, 0, 8, 32, 17, Cl(3))  # the runner cloth
    box(a, 0, 8, 32, 9, Cl(4))
    box(a, 0, 16, 32, 17, Cl(2))
    box(a, 0, 10, 32, 11, Au(2))  # a gold thread each side
    box(a, 0, 14, 32, 15, Au(2))
    for x in range(1, 32, 4):
        a[12, x] = Au(3)  # a dotted line down the middle
    box(a, 0, 22, 32, 23, O1)  # the apron
    box(a, 0, 23, 32, 25, Sd(2))
    box(a, 0, 25, 32, 26, Au(3))  # the brass strip
    box(a, 0, 26, 32, 27, Au(2))
    box(a, 0, 27, 32, 28, O)
    if kind == "mc":  # a brass candlestick and a small bowl
        box(a, 13, 12, 20, 15, Au(2))
        box(a, 14, 12, 19, 14, Au(3))
        box(a, 15, 7, 18, 12, Au(3))
        a[7:12, 17] = Au(2)
        box(a, 15, 5, 18, 7, Au(4))
        a[4, 16] = Au(4)
        box(a, 26, 11, 30, 14, O)
        box(a, 27, 11, 30, 13, Sd(3))
    if kind in ("l", "r", "ml"):  # the trestle leg
        x0 = {"l": 3, "r": 22, "ml": 12}[kind]
        box(a, x0, 28, x0 + 7, 32, O)
        box(a, x0 + 1, 28, x0 + 6, 31, Sd(2))
        box(a, x0 + 1, 28, x0 + 2, 31, Sd(3))
    if kind == "l":
        for y, w in ((2, 2), (3, 1), (4, 1), (21, 1), (22, 1), (23, 1)):
            a[y, 0:w] = 0
        a[2:4, 2] = O
        a[3, 1] = O
        box(a, 0, 5, 1, 22, O)
        box(a, 1, 22, 2, 27, O)
        box(a, 0, 5, 3, 7, Sd(4))
    return a


def bench(kind):
    """16x16: the seat top rows 3 to 11, the face 12 to 13, legs on l, r and ml."""
    a = new(16, 16)
    box(a, 0, 2, 16, 3, O)
    box(a, 0, 3, 16, 12, Sd(3))
    box(a, 0, 3, 16, 4, Sd(4))
    box(a, 0, 11, 16, 12, Sd(2))
    box(a, 0, 7, 16, 8, Sd(2))
    a[7, 5] = Sd(3)
    a[5, 11] = Sd(2)
    box(a, 0, 12, 16, 13, O1)
    box(a, 0, 13, 16, 14, Sd(2))
    box(a, 0, 14, 16, 15, O)
    if kind in ("l", "r", "ml"):
        x0 = {"l": 2, "r": 11, "ml": 6}[kind]
        box(a, x0, 14, x0 + 3, 16, O)
        a[14, x0 + 1] = Sd(2)
    if kind == "l":
        for y in (2, 14):
            a[y, 0] = 0
        a[3, 0] = O
        a[13, 0] = O
        a[4:13, 0] = O
    return a


def stool():
    a = new(16, 16)
    box(a, 3, 3, 13, 4, O)
    box(a, 2, 4, 14, 10, O)
    box(a, 3, 4, 13, 9, Cl(3))  # the red pad
    box(a, 3, 4, 13, 5, Cl(4))
    box(a, 3, 8, 13, 9, Cl(2))
    box(a, 3, 9, 13, 11, Sd(3))  # the seat rim
    box(a, 3, 9, 13, 10, Sd(4))
    box(a, 3, 10, 13, 11, Sd(2))
    for x in (3, 11):  # legs
        box(a, x, 11, x + 2, 15, Sd(2))
    box(a, 3, 15, 5, 16, O)
    box(a, 11, 15, 13, 16, O)
    box(a, 3, 11, 13, 12, O1)
    return a


def build():
    t = {"long-table-" + k: table(k) for k in ("l", "m", "ml", "mc")}
    t["long-table-r"] = table("l")[:, ::-1].copy()
    t.update({"long-bench-" + k: bench(k) for k in ("l", "m", "ml")})
    t["long-bench-r"] = bench("l")[:, ::-1].copy()
    t["long-stool"] = stool()
    return t


def main():
    force = "--force" in sys.argv
    paths = {n: os.path.join(HERE, n + ".png") for n in NAMES}
    if not force and any(os.path.exists(p) for p in paths.values()):
        sys.exit("long table PNGs exist; the shape pass owns them. Use --force to reseed (loses hand work).")
    for n, a in build().items():
        px.write_indexed(a, paths[n])
    print("long table seeded:", ", ".join(NAMES))


if __name__ == "__main__":
    main()

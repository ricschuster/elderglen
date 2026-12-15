"""V5d2 (note 136, V5): floor calm, hand placed. Run once; the PNGs stay the source.

    python3 art-source/interiors/dwarf/hand_v5d2.py

After V5d1 nearly every flag carried a crack, stain or chip. A library floor is dressed and kept:
each block keeps one crack (one flag in nine) and one softly polished flag (its lit flecks only,
no dark lip); every other flag is wiped back to its body and gets the few specks listed here by
hand. Arrises, joints, the arris chips and the warm catches are untouched. `doorway` and `passage`
are wiped and re-marked the same way.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import px  # noqa: E402

O2, O3, O4, K1, M1, M2 = 208, 209, 210, 66, 228, 229
T = {"d": O2, "l": O4, "w": M1}

# per block: the crack flag, the polished flag, then specks for every other flag: (cy, cx): [(y, x, tone)]
PLAN = {
    "a": ((2, 0), (0, 0), {(0, 1): [(9, 4, "d")], (0, 2): [(4, 10, "l"), (11, 6, "d")],
                           (1, 0): [(6, 8, "w")], (1, 1): [(3, 3, "d"), (10, 11, "l")],
                           (1, 2): [], (2, 1): [(7, 5, "l")], (2, 2): [(5, 9, "d"), (12, 3, "w")]}),
    "b": ((1, 2), (0, 1), {(0, 0): [(5, 6, "d")], (0, 2): [(10, 4, "l")],
                           (1, 0): [(3, 10, "w"), (11, 7, "d")], (1, 1): [],
                           (2, 0): [(8, 3, "l")], (2, 1): [(4, 11, "d"), (6, 4, "l")], (2, 2): [(11, 10, "d")]}),
    "c": ((1, 2), (2, 0), {(0, 0): [(7, 9, "l")], (0, 1): [(4, 4, "d"), (12, 11, "w")],
                           (0, 2): [], (1, 0): [(10, 5, "d")], (1, 1): [(3, 8, "l"), (9, 12, "d")],
                           (2, 1): [(6, 6, "w")], (2, 2): [(4, 3, "d"), (11, 9, "l")]}),
    "d": ((0, 2), (1, 0), {(0, 0): [(8, 11, "d")], (0, 1): [(3, 5, "l"), (10, 8, "d")],
                           (1, 1): [(6, 3, "w")], (1, 2): [], (2, 0): [(12, 6, "d"), (5, 10, "l")],
                           (2, 1): [(8, 8, "d")], (2, 2): [(4, 6, "l")]}),
}


def wipe(a, y0, x0, body, keep=()):
    s = a[y0 + 1:y0 + 14, x0 + 1:x0 + 14]
    s[~np.isin(s, keep)] = body


def mark(a, y0, x0, specks):
    for y, x, t in specks:
        a[y0 + y, x0 + x] = T[t]


def main():
    for n, (crack, polish, specks) in PLAN.items():
        p = os.path.join(HERE, f"flag-{n}.png")
        a = px.read_indexed(p)
        wipe(a, crack[0] * 16, crack[1] * 16, O3, (K1, M1))  # the crack line and its two lit points
        wipe(a, polish[0] * 16, polish[1] * 16, O3, (O4,))  # soft polish, no dark lip
        for (cy, cx), sp in specks.items():
            wipe(a, cy * 16, cx * 16, O3)
            mark(a, cy * 16, cx * 16, sp)
        px.write_indexed(a, p)
    p = os.path.join(HERE, "doorway.png")  # threshold rows 0 to 3 kept; the flag below it calm
    a = px.read_indexed(p)
    a[4:14, 1:14] = O3
    mark(a, 0, 0, [(6, 10, "l"), (11, 4, "d")])
    px.write_indexed(a, p)
    p = os.path.join(HERE, "passage.png")  # one step under the flags
    a = px.read_indexed(p)
    a[1:14, 1:14] = O2
    a[5, 9] = 207  # o1: a dark speck
    a[10, 4] = O3
    px.write_indexed(a, p)
    print("V5d2 floor calm: flag-a to -d, doorway, passage")


if __name__ == "__main__":
    main()

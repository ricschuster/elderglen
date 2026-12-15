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


def floor():
    for n, (crack, polish, specks) in PLAN.items():
        p = os.path.join(HERE, f"flag-{n}.png")
        a = px.read_indexed(p)
        wipe(a, crack[0] * 16, crack[1] * 16, O3, (K1, M1))  # the crack line and its two lit points
        wipe(a, polish[0] * 16, polish[1] * 16, O3, (O4,))  # soft polish, no dark lip
        py, pxx = polish[0] * 16, polish[1] * 16  # thinned to every other fleck, so it reads as sheen
        s = a[py + 1:py + 14, pxx + 1:pxx + 14]
        yy, xx = np.indices(s.shape)
        s[(s == O4) & ((yy + xx) % 3 == 0)] = O3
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


def t(tok):
    return px.TOKEN_INDEX[tok]


# the wall case compartments (rows) and their inner columns
COMP = ((5, 13), (15, 23), (25, 32))
IN = (2, 14)


def comp(name, k, flip=False):
    a = px.read_indexed(os.path.join(HERE, name + ".png"))
    c = a[COMP[k][0]:COMP[k][1], IN[0]:IN[1]].copy()
    return c[:, ::-1] if flip else c


def cases():
    """Three more wall case pictures, composed by hand from the drawn compartments plus new marks:
    a mixed case, a half empty case with a leaning book, a case with a closed oak cupboard below."""
    base = px.read_indexed(os.path.join(HERE, "shelf-books-0.png"))
    made = {
        "shelf-mixed": [comp("shelf-scrolls", 0), comp("shelf-books-0", 2, True), comp("shelf-ledgers", 1)],
        "shelf-half": [comp("shelf-books-1", 1, True), None, comp("shelf-scrolls", 2, True)],
        "shelf-door": [comp("shelf-ledgers", 0, True), comp("shelf-books-0", 0), None],
    }
    for name, parts in made.items():
        a = base.copy()
        for k, c in enumerate(parts):
            if c is not None:  # a 7 row compartment sits under a row of shelf shade; an 8 row one drops its top
                h = COMP[k][1] - COMP[k][0]
                if len(c) < h:
                    c = np.vstack([np.full((h - len(c), c.shape[1]), t("B2"), np.uint8), c])
                a[COMP[k][0]:COMP[k][1], IN[0]:IN[1]] = c[len(c) - h:]
        if name == "shelf-half":  # all but empty: a lying pair and one book leaning on the right post
            y0 = COMP[1][0]
            a[y0, 2:14] = t("B2")
            a[y0 + 1:y0 + 8, 2:14] = t("B3")
            a[y0 + 4, 3] = t("a1")  # a grain fleck
            a[y0 + 5, 2:7] = t("b1")
            a[y0 + 6, 2:7] = t("m4")
            a[y0 + 6, 6] = t("b1")
            a[y0 + 7, 2:7] = t("b2")
            for y, x in ((7, 8), (6, 8), (5, 9), (4, 9), (3, 10), (2, 10), (1, 11)):
                a[y0 + y, x] = t("r1")
                a[y0 + y, x + 1] = t("r0")
            a[y0 + 2, 10] = t("g2")  # the gilt band on the spine
        if name == "shelf-door":  # a closed oak cupboard under the books, two leaves, a brass knob
            y0, y1 = COMP[2]
            a[y0:y1, 2:14] = t("H3")
            a[y0, 2:14] = t("H4")
            a[y0:y1, 2] = t("H4")
            a[y0:y1, 8] = t("H4")
            a[y0:y1, 7] = t("H1")
            a[y1 - 1, 2:14] = t("H2")
            for x0 in (4, 10):  # sunk panels
                a[y0 + 2, x0:x0 + 2] = t("H2")
                a[y0 + 2:y1 - 2, x0] = t("H2")
            a[y0 + 3, 6] = t("g4")
            a[y0 + 3, 9] = t("g4")
            a[y0 + 4, 6] = t("g2")
            a[y0 + 4, 9] = t("g2")
            a[y1 - 3, 12] = t("H4")  # a scuff on the right leaf
        px.write_indexed(a, os.path.join(HERE, name + ".png"))
    print("V5d2 cases: " + ", ".join(made))


def runner():
    """A 14 px runner for the aisle under the north case run, cut by hand from `rug-long`: its
    border rows, a two row field with the gold lozenge row, the border again; the left end, the
    field columns repeated, the right end."""
    src = px.read_indexed(os.path.join(HERE, "rug-long.png"))
    rows = list(range(0, 6)) + [8, 9] + list(range(26, 32))
    band = src[rows]
    length = 192
    mid = band[:, 6:74]
    reps = int(np.ceil((length - 12) / mid.shape[1]))
    a = np.hstack([band[:, :6], np.hstack([mid] * reps)[:, :length - 12], band[:, 74:]])
    px.write_indexed(a, os.path.join(HERE, "rug-runner.png"))
    print("V5d2 runner:", a.shape)


def main():
    steps = sys.argv[1:] or ["floor", "cases", "runner"]
    for s in steps:
        {"floor": floor, "cases": cases, "runner": runner}[s]()


if __name__ == "__main__":
    main()

"""FL (note 130) elf leftovers: the potted fern's leaflets and the leaf rug's tassels.

Hand placed marks only, existing ramps only (leaf for the fern, thatch for the rug fringe).
Starts from the pictures as committed at HEAD, so running it again gives the same result.

    python3 art-source/furniture/elf/hand_fel.py [--view] [--review]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import fl_common as fl  # noqa: E402

STYLE = "elf"
L = lambda s: fl.I("leaf", s)  # noqa: E731
T = lambda s: fl.I("thatch", s)  # noqa: E731

# Five fronds, each a hand placed stem (x, y points, bottom first) that arches out and droops at the
# tip, with leaflet pairs as (stem point index, reach) stepping smaller to the tip. A leaflet is a
# run of L4 across the stem (horizontal where the stem climbs, vertical where it runs sideways) with
# a lit L5 tip and a step darker L2 under it. The gaps between fronds get a deeper L1, and the whole
# silhouette gets the timber outline round it (the pot rim below is left alone).
FRONDS = [
    ([(8, y) for y in range(21, 1, -1)] + [(9, 2), (9, 3)],
     [(2, 3), (4, 3), (6, 3), (8, 2), (10, 2), (12, 2), (14, 1), (16, 1), (18, 1)]),
    ([(6, 21), (5, 20), (5, 19), (4, 18), (4, 17), (3, 16), (3, 15), (2, 14), (2, 13), (1, 12), (0, 12),
      (0, 13)], [(2, 2), (5, 2), (8, 2), (10, 1)]),
    ([(10, 21), (11, 20), (11, 19), (12, 18), (12, 17), (13, 16), (13, 15), (14, 14), (14, 13), (15, 12),
      (15, 13)], [(2, 2), (5, 2), (8, 2), (9, 1)]),
    ([(5, 21), (4, 20), (3, 20), (2, 20), (1, 20), (0, 21)], [(1, 1), (3, 2), (4, 1)]),
    ([(11, 21), (12, 20), (13, 20), (14, 20), (15, 20)], [(1, 1), (3, 2), (4, 1)]),
]


def fern(a):
    a = a.copy()
    out = fl.I("timber", 0)
    a[0:22, :] = 0
    for stem, pairs in FRONDS:
        for x, y in stem:
            a[y, x] = L(3)
        a[stem[-1][1], stem[-1][0]] = L(5)
        for i, n in pairs:
            x, y = stem[i]
            px_, py_ = stem[i - 1]
            vertical = py_ == y  # the stem runs sideways here, so the leaflets run up and down
            for sd in (-1, 1):
                for k in range(1, n + 1):
                    last = k == n
                    if vertical:
                        xx, yy = x + (1 if last and x > 7 else 0), y + sd * k
                        if last:
                            xx = x + (1 if x > 7 else -1)
                    else:
                        xx, yy = x + sd * k, y - (1 if last else 0)
                    if not (0 <= xx < 16 and 0 <= yy < 22):
                        continue
                    a[yy, xx] = L(5) if last else L(4)
                    if not last and yy + 1 < 22 and a[yy + 1, xx] == 0:
                        a[yy + 1, xx] = L(2)
    mass = a[0:22] != 0
    for y in range(4, 22):  # deeper step in the gaps between fronds
        for x in range(16):
            if a[y, x] == 0 and mass[y, max(0, x - 2):x].any() and mass[y, x + 1:x + 3].any():
                a[y, x] = L(1)
    mass = a[0:22] != 0
    for y in range(22):
        for x in range(16):
            if a[y, x] == 0 and any(
                    0 <= y + dy < 22 and 0 <= x + dx < 16 and mass[y + dy, x + dx]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                a[y, x] = out
    return a


# Rug tassels: small evenly spaced tassels, lit thatch on the top row, a step darker under each.
def rug0(a):
    a = a.copy()
    for cols in ((0, 1), (46, 47)):
        a[1:31, list(cols)] = 0
        end = cols[0] == 0
        for k in range(7):
            y = 2 + 4 * k
            c0, c1 = (0, 1) if end else (47, 46)  # c1 is the root column beside the outline
            a[y, c0], a[y, c1] = T(7), T(6)
            a[y + 1, c0], a[y + 1, c1] = T(6), T(6)
            a[y + 2, c0], a[y + 2, c1] = T(4), T(4)
    return a


def rug1(a):
    a = a.copy()
    for rows in ((0, 1), (46, 47)):
        a[rows[0]:rows[1] + 1, 0:32] = 0
        top = rows[0] == 0
        r0, r1 = (0, 1) if top else (47, 46)  # r1 is the root row beside the border
        for k in range(7):
            x = 2 + 4 * k
            for dx, (tip, root) in enumerate(((T(7), T(6)), (T(6), T(6)), (T(4), T(4)))):
                a[r0, x + dx], a[r1, x + dx] = tip, root
    return a


EDITS = {"potted-fern-0": fern, "leaf-rug-0": rug0, "leaf-rug-1": rug1}


def main():
    items = []
    for name, f in EDITS.items():
        before = fl.committed(STYLE, name)
        after = f(before)
        fl.save(STYLE, name, after)
        items.append((STYLE, name, before, after))
    print("wrote", len(items))
    if "--view" in sys.argv:
        fl.view(items, "fel-crops")
    if "--review" in sys.argv:
        fl.review(items, "fel-before-after.png")


if __name__ == "__main__":
    main()

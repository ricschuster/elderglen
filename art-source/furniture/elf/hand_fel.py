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

# Each frond: its stem as the column at each row (a lean outward every few rows), the top row,
# then the leaflet pairs from the bottom up as (row, reach). A leaflet is a run of L4 along the row
# with its tip one row higher in lit L5 and a step darker L2 under the run, so the pairs read as
# small leaflets stepping smaller to the tip. The side fronds lean out and are shorter.
def lean(x0, step, every, top):
    return {y: x0 + step * ((21 - y) // every) for y in range(top, 22)}


FRONDS = [
    (lean(4, -1, 4, 8), 8, [(18, 2), (15, 2), (12, 1), (10, 1)]),
    (lean(12, 1, 4, 6), 6, [(19, 2), (16, 2), (13, 2), (11, 1), (9, 1)]),
    (lean(8, 0, 1, 0), 0, [(20, 2), (18, 2), (16, 2), (14, 2), (12, 2), (10, 1), (8, 1), (6, 1), (4, 1), (2, 1)]),
]


def fern(a):
    a = a.copy()
    a[0:22, :] = 0
    for stem, top, pairs in FRONDS:
        for y, x in stem.items():
            a[y, x] = L(3)
        a[top, stem[top]] = L(5)
        a[21, stem[21]] = L(2)
        for y, n in pairs:
            x = stem[y]
            for s in (-1, 1):
                for k in range(1, n + 1):
                    xx = x + s * k
                    if not 0 <= xx < 16:
                        continue
                    last = k == n
                    a[y - 1 if last else y, xx] = L(5) if last else L(4)
                    if not last and a[y + 1, xx] == 0:
                        a[y + 1, xx] = L(2)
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

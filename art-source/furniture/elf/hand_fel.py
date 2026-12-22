"""FL (note 130) elf leftovers: the leaf rugs' tassels (the ferns are in `hand_fern.py`).

Hand placed marks only, existing ramps only (thatch for the rug fringe).
Starts from the pictures as committed at HEAD, so running it again gives the same result.

    python3 art-source/furniture/elf/hand_fel.py [--view] [--review]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import fl_common as fl  # noqa: E402

STYLE = "elf"
T = lambda s: fl.I("thatch", s)  # noqa: E731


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


EDITS = {"leaf-rug-0": rug0, "leaf-rug-1": rug1}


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

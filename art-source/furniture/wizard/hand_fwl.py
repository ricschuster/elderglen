"""FL (note 130) wizard leftovers: canopy bed pleats and books on the book shelf's lower shelves.

Hand placed marks only, existing ramps only. Starts from the pictures as committed at HEAD.

    python3 art-source/furniture/wizard/hand_fwl.py [--view] [--review]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import fl_common as fl  # noqa: E402

STYLE = "wizard"
O = lambda s: fl.I("wool", s)  # noqa: E731


def pleats(a, folds):
    """Soft vertical folds on the drape: a lit step column and a shadow step column beside it.
    folds: (lit column, top row, bottom row, shadow side). Only plain drape (wool 1) changes."""
    a = a.copy()
    for x, y0, y1, side in folds:
        for y in range(y0, y1 + 1):
            if a[y, x] == O(1) and y <= y0 + (y1 - y0) * 2 // 3:
                a[y, x] = O(2)
            xs = x + side
            if a[y, xs] == O(1) and y <= y1 - (1 if y1 - y0 > 4 else 0):
                a[y, xs] = O(0)
    return a


# bed 0 (48 wide): valance rows 5 to 7, back drape rows 11 to 19. Irregular spacing and lengths.
VAL0 = [(9, 5, 7, 1), (16, 5, 6, 1), (23, 5, 7, 1), (30, 5, 6, 1), (36, 5, 7, 1)]
DRAPE0 = [(9, 12, 19, 1), (17, 11, 18, 1), (21, 13, 19, 1), (29, 11, 17, 1), (35, 12, 19, 1)]
# bed 1 (32 wide): the same hand in a narrower canopy
VAL1 = [(9, 5, 7, 1), (15, 5, 6, 1), (21, 5, 7, 1)]
DRAPE1 = [(9, 12, 19, 1), (14, 11, 18, 1), (20, 12, 19, 1)]


def bed0(a):
    return pleats(a, VAL0 + DRAPE0)


def bed1(a):
    return pleats(a, VAL1 + DRAPE1)


# ---- book shelf: standing books on the middle and bottom shelves, in the top shelf's style (a dark
# outline on each side and over the top, a lit spine column and a shade column, an odd gold band).
def sample(a):
    return {
        "out": int(a[5, 2]),
        "red": (int(a[6, 5]), int(a[6, 6])), "blue": (int(a[9, 8]), int(a[9, 9])),
        "green": (int(a[9, 16]), int(a[9, 17])), "sage": (int(a[9, 19]), int(a[9, 20])),
        "plum": (int(a[10, 23]), int(a[10, 24])), "cream": (int(a[10, 11]), int(a[10, 12])),
        "band": int(a[8, 5]),
    }


def book(a, k, x, floor, h, colour, band=None, lean=0):
    """A book: body columns x and x+1 rising h rows to `floor`; a lean shifts the top half one
    column. The outline goes round the left, right and top."""
    lit, shade = k[colour]
    top = floor - h + 1
    for i, y in enumerate(range(top, floor + 1)):
        dx = lean if y < top + h // 2 else 0
        for col, c in ((x + dx, lit), (x + 1 + dx, shade)):
            a[y, col] = c
        a[y, x - 1 + dx] = k["out"] if a[y, x - 1 + dx] != k["out"] else k["out"]
        a[y, x + 2 + dx] = k["out"]
    for col in (x, x + 1):
        a[top - 1, col + (lean if h // 2 else 0)] = k["out"]
    if lean:
        a[top - 1, x + lean + 2] = k["out"]
    if band is not None:
        for col in (x, x + 1):
            a[band, col + (lean if band < top + h // 2 else 0)] = k["band"]


def shelf(a):
    a = a.copy()
    k = sample(a)
    # middle shelf: one on the floor between the lying books and the orb, two on the scroll
    book(a, k, 14, 29, 6, "blue", band=26)
    book(a, k, 21, 25, 4, "sage")
    book(a, k, 24, 25, 3, "plum", lean=0)
    # bottom shelf: a short row on the lying gold book, with a gap and one leaning
    book(a, k, 14, 38, 4, "plum", band=36)
    book(a, k, 17, 38, 3, "sage")
    book(a, k, 21, 38, 4, "red", lean=1)
    return a


EDITS = {"canopy-bed-0": bed0, "canopy-bed-1": bed1, "book-shelf-0": shelf}


def main():
    items = []
    for name, f in EDITS.items():
        before = fl.committed(STYLE, name)
        after = f(before)
        fl.save(STYLE, name, after)
        items.append((STYLE, name, before, after))
    print("wrote", len(items))
    if "--view" in sys.argv:
        fl.view(items, "fwl-crops")
    if "--review" in sys.argv:
        fl.review(items, "fwl-before-after.png")


if __name__ == "__main__":
    main()

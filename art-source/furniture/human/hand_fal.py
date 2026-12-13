"""FL (note 130) human leftovers: break the wool rug border's side dot rhythm.

The side dots of the border repeated every 6 rows. They are cleared (azure 1 back to the border's
azure 2) and laid again by hand with varied spacing, an occasional missing and doubled dot, the
corner marks left alone. Starts from the pictures as committed at HEAD.

    python3 art-source/furniture/human/hand_fal.py [--view] [--review]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import fl_common as fl  # noqa: E402

STYLE = "human"
B1, B2 = fl.I("azure", 1), fl.I("azure", 2)

# wool-rug-0 (64 wide, 48 tall): side border columns 4 to 6 (left) and 57 to 59 (right).
# Dots are (column, row). Rows 7 to 43 only; the corners (rows 1 to 6 and 44 to 46) stay.
LEFT0 = [(5, 7), (6, 7), (6, 12), (5, 17), (5, 22), (6, 22), (6, 25), (5, 31), (6, 35), (5, 36),
         (5, 41), (6, 43)]
RIGHT0 = [(59, 8), (58, 11), (59, 11), (57, 16), (59, 20), (58, 26), (59, 27), (57, 32), (59, 32),
          (58, 37), (59, 41), (57, 43)]

# wool-rug-1 (48 wide, 64 tall) keeps its irregular side dots; its top and bottom border rows 5 and
# 6 and 57 and 59 carried the same every-6 rhythm (columns 4, 10, 16 ...), laid again by hand.
TOP1 = [(4, 5), (9, 5), (9, 6), (17, 5), (22, 6), (27, 5), (28, 5), (34, 6), (38, 5), (43, 6)]
BOT1 = [(4, 59), (11, 57), (16, 59), (17, 59), (24, 57), (29, 59), (35, 57), (36, 57), (41, 59)]


def rhythm(a, clear_cols, rows, dots):
    a = a.copy()
    for x in clear_cols:
        for y in rows:
            if a[y, x] == B1:
                a[y, x] = B2
    for x, y in dots:
        a[y, x] = B1
    return a


def rug0(a):
    a = rhythm(a, (5, 6, 57, 58, 59), range(7, 44), LEFT0 + RIGHT0)
    return a


def rug1(a):
    cols = range(4, 44)
    a = rhythm(a, cols, (5, 6, 57, 59), TOP1 + BOT1)
    return a


EDITS = {"wool-rug-0": rug0, "wool-rug-1": rug1}


def main():
    items = []
    for name, f in EDITS.items():
        before = fl.committed(STYLE, name)
        after = f(before)
        fl.save(STYLE, name, after)
        items.append((STYLE, name, before, after))
    print("wrote", len(items))
    if "--view" in sys.argv:
        fl.view(items, "fal-crops")
    if "--review" in sys.argv:
        fl.review(items, "fal-before-after.png")


if __name__ == "__main__":
    main()

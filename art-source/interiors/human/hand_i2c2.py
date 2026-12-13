"""I2c2 (note 135): the shape pass on the farm house fixtures.

Redraws `stove.png`, `crib.png` and `child-bed.png` from the structure pass (the three quarter
top down view of the approved oak bed: head at the wall, foot at the bottom) and gives
`fridge.png` and `divorce-chest.png` a light bevel and brass pass. Run once; the PNGs are the
source after it (it overwrites them, so keep it for the record only).

    python3 art-source/interiors/human/hand_i2c2.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import px  # noqa: E402

I = lambda r, s: px.INDEX_OF[(r, s)]  # noqa: E731
O = I("timber", 0)
OAK = lambda s: I("siding", s)  # noqa: E731
BR = lambda s: I("gold", s)  # noqa: E731
FE = lambda s: I("stone", s)  # noqa: E731
CR = lambda s: I("cream", s)  # noqa: E731
BL = lambda s: I("azure", s)  # noqa: E731
GR = lambda s: I("sage", s)  # noqa: E731


def R(a, x0, y0, x1, y1, v):
    a[y0:y1 + 1, x0:x1 + 1] = v


def post(a, x0, y0, y1):
    """A 4 wide oak post as the oak bed has: outline, lit, shaded, outline."""
    R(a, x0, y0, x0 + 3, y1, O)
    R(a, x0 + 1, y0 + 1, x0 + 1, y1 - 1, OAK(4))
    R(a, x0 + 2, y0 + 1, x0 + 2, y1 - 1, OAK(2))


def panel(a, x0, y0, x1, y1, fill, hi, lo):
    R(a, x0, y0, x1, y1, O)
    R(a, x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
    R(a, x0 + 1, y0 + 1, x1 - 1, y0 + 1, hi)
    R(a, x0 + 1, y1 - 1, x1 - 1, y1 - 1, lo)


def child_bed():
    a = np.zeros((32, 32), np.uint8)
    # Posts (28 wide, narrower than the oak bed), with caps.
    for x0 in (2, 26):
        post(a, x0, 2, 31)
        a[1, x0 + 1:x0 + 3] = O
        a[2, x0 + 1] = OAK(5)
    # Headboard against the wall: arched top, a carved panel.
    R(a, 7, 3, 24, 3, O)
    panel(a, 6, 4, 25, 11, OAK(4), OAK(5), OAK(3))
    R(a, 8, 6, 23, 9, O)
    R(a, 9, 7, 22, 8, OAK(2))
    R(a, 9, 7, 22, 7, OAK(3))
    for x in (12, 19):
        a[7, x] = BR(2)
    # Pillow, then the sheet fold.
    R(a, 7, 12, 24, 17, O)
    R(a, 8, 13, 23, 16, CR(3))
    R(a, 8, 13, 23, 13, CR(4))
    R(a, 8, 16, 23, 16, CR(2))
    R(a, 15, 14, 16, 15, CR(2))
    R(a, 6, 18, 25, 18, O)
    R(a, 7, 18, 24, 18, CR(4))
    # The quilt: blue and green patches.
    R(a, 6, 19, 25, 28, O)
    for y in range(19, 28):
        for x in range(7, 25):
            on = ((x - 7) // 3 + (y - 19) // 3) % 2 == 0
            a[y, x] = BL(3) if on else GR(3)
    for x in range(7, 25):
        a[19, x] = BL(4) if ((x - 7) // 3) % 2 == 0 else GR(4)
        a[27, x] = BL(2) if ((x - 7) // 3) % 2 == 1 else GR(2)
    for x in (9, 15, 21):
        a[22, x] = BL(4)
        a[25, x - 3] = GR(4)
    # Foot board, low, between the posts.
    panel(a, 6, 28, 25, 30, OAK(4), OAK(5), OAK(3))
    R(a, 6, 31, 25, 31, O)
    return a


def crib():
    a = np.zeros((32, 32), np.uint8)
    # The hood at the head: a curved oak canopy over the top rows.
    for y, (x0, x1) in enumerate([(10, 21), (7, 24), (6, 25), (6, 25), (6, 25)]):
        R(a, x0, 1 + y, x1, 1 + y, O)
    R(a, 11, 2, 20, 2, OAK(5))
    R(a, 8, 3, 23, 3, OAK(4))
    R(a, 7, 4, 24, 5, OAK(4))
    R(a, 7, 4, 24, 4, OAK(5))
    R(a, 7, 5, 24, 5, OAK(3))
    R(a, 7, 6, 24, 6, OAK(2))
    # Cream lining under the hood, the head of the pillow.
    R(a, 8, 7, 23, 10, O)
    R(a, 9, 8, 22, 10, CR(3))
    R(a, 9, 8, 22, 8, CR(4))
    # Side rails: slatted oak columns either side of the mattress.
    for x0 in (4, 24):
        R(a, x0, 6, x0 + 3, 27, O)
        R(a, x0 + 1, 7, x0 + 2, 26, OAK(3))
        a[7:27:3, x0 + 1] = OAK(5)
        a[8:27:3, x0 + 2] = OAK(2)
    # Mattress with a quilted blanket: green with a cream trim.
    R(a, 8, 11, 23, 11, O)
    R(a, 8, 12, 23, 22, CR(3))
    R(a, 8, 12, 23, 12, CR(4))
    R(a, 8, 13, 23, 13, CR(2))
    R(a, 8, 14, 23, 24, O)
    R(a, 9, 15, 22, 23, GR(3))
    R(a, 9, 15, 22, 15, GR(4))
    R(a, 9, 23, 22, 23, GR(2))
    for x in range(10, 22, 4):
        for y in range(17, 22, 2):
            a[y, x] = GR(4)
            a[y + 1, x + 2 if x + 2 < 22 else x] = GR(2)
    # Foot board and the rockers showing under it.
    R(a, 4, 25, 27, 25, O)
    panel(a, 4, 24, 27, 27, OAK(4), OAK(5), OAK(3))
    R(a, 5, 26, 26, 26, OAK(3))
    for x in range(2, 30):
        d = (x - 15.5) / 13.5
        y = 28 + round(2.0 * d * d)
        a[y, x] = OAK(4) if x % 5 else OAK(5)
        a[y + 1, x] = O
        if y > 28:
            a[y - 1:y, x] = OAK(4)
    R(a, 4, 28, 5, 29, O)
    R(a, 26, 28, 27, 29, O)
    return a


def stove():
    a = np.zeros((32, 16), np.uint8)
    # Black flue pipe up the wall face, a collar and an elbow into the wall.
    R(a, 6, 0, 9, 12, O)
    R(a, 7, 0, 7, 12, FE(2))
    R(a, 8, 0, 8, 12, FE(1))
    R(a, 7, 4, 7, 5, FE(3))
    R(a, 5, 1, 10, 2, O)
    R(a, 6, 1, 9, 1, FE(2))
    R(a, 6, 2, 9, 2, FE(1))
    R(a, 5, 10, 10, 12, O)
    R(a, 6, 10, 9, 10, FE(2))
    R(a, 6, 11, 9, 12, FE(1))
    R(a, 6, 11, 6, 11, FE(2))
    # The hob: a lit iron top seen from above, two round plates.
    R(a, 0, 13, 15, 19, O)
    R(a, 1, 14, 14, 18, FE(3))
    R(a, 1, 14, 14, 14, FE(4))
    R(a, 1, 18, 14, 18, FE(2))
    for cx in (4, 11):
        R(a, cx - 2, 15, cx + 2, 17, O)
        R(a, cx - 1, 15, cx + 1, 16, FE(1))
        a[15, cx - 1:cx + 1] = FE(3)
        a[16, cx - 1:cx + 1] = FE(2)
        a[17, cx - 1:cx + 2] = FE(0)
    # Body front: oven door, brass rail, handle, kick plate, feet.
    R(a, 0, 19, 15, 29, O)
    R(a, 1, 20, 14, 28, FE(2))
    R(a, 1, 20, 14, 20, FE(3))
    R(a, 1, 20, 1, 28, FE(3))
    R(a, 14, 20, 14, 28, FE(1))
    R(a, 1, 28, 14, 28, FE(1))
    R(a, 1, 21, 14, 21, BR(3))  # the brass rail across the front
    R(a, 1, 22, 14, 22, BR(1))
    R(a, 3, 23, 12, 27, O)
    R(a, 4, 24, 11, 26, FE(1))
    R(a, 4, 24, 11, 24, FE(2))
    R(a, 5, 25, 7, 25, FE(2))
    R(a, 4, 23, 11, 23, BR(2))
    a[23, 5:7] = BR(4)
    R(a, 1, 30, 2, 31, O)
    R(a, 13, 30, 14, 31, O)
    return a


def fridge(a):
    a[5, 0] = 0
    a[5, 15] = 0
    a[6, 0] = O
    a[6, 15] = O
    # Brass knob: a lit ring, a shaded underside.
    a[22, 10] = BR(4)
    a[23, 10] = BR(2)
    a[24, 10] = BR(1)
    a[22, 9] = BR(3)
    return a


def chest(a):
    a[17, 1] = 0
    a[17, 14] = 0
    a[18, 1] = O
    a[18, 14] = O
    # Brass lock plate: lit top, mid, shaded foot.
    a[20, 6:8] = BR(4)
    a[21, 6:8] = BR(3)
    a[22, 6:8] = BR(2)
    a[23, 6:8] = BR(2)
    a[24, 7] = BR(1)
    a[20, 6] = BR(3)
    return a


def main():
    for name, fn in (("stove", stove), ("crib", crib), ("child-bed", child_bed)):
        path = os.path.join(HERE, name + ".png")
        old = px.read_indexed(path)
        px.write_indexed(fn().astype(old.dtype), path)
    for name, fn in (("fridge", fridge), ("divorce-chest", chest)):
        path = os.path.join(HERE, name + ".png")
        px.write_indexed(fn(px.read_indexed(path).copy()), path)


if __name__ == "__main__":
    main()

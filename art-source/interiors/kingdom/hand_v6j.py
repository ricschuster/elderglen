"""V6j (note 136, V6): fixes after V6i. Run once (the PNGs are the source afterwards).
Writes `part-sill` (the doorway of the partition: two post heads at the jambs and a worn oak threshold
across the opening, floor showing either side), `part-leaf` (the gate leaf standing half open into the
bedroom, hinged on the north jamb post, 24x24, placed at the door cell) and edits `ledger-desk` (a worn,
lighter front edge where hands rest).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6i as g  # noqa: E402

Sd, Au, O, O1, I = g.Sd, g.Au, g.O, g.O1, g.I
load, save, pts, new = g.load, g.save, g.pts, g.new


def sill():
    a = new(16, 32)
    for y0, y1 in ((0, 4), (28, 32)):  # the jamb post heads (the plate of the partition ends on them)
        a[y0:y1, 4:12] = Sd(3)
        a[y0:y1, 4] = O
        a[y0:y1, 11] = O
        a[y0 if y0 == 0 else y1 - 1, 4:12] = O
        a[y0 + 1 if y0 == 0 else y1 - 2, 5:11] = Sd(4)
        pts(a, Au(3), [(7, y0 + 2 if y0 == 0 else y1 - 3)])
    # the threshold: a worn oak sill across the opening along the line of the partition
    a[4:28, 6] = Sd(2)
    a[4:28, 7] = Sd(4)
    a[4:28, 8] = Sd(3)
    a[4:28, 9] = Sd(1)
    pts(a, Sd(3), [(7, 10), (7, 11), (7, 18), (7, 19), (7, 20), (7, 24)])  # worn hollows
    pts(a, Sd(4), [(8, 8), (8, 14), (8, 22)])
    pts(a, Au(3), [(8, 6), (7, 26)])  # two nail heads
    pts(a, Sd(1), [(6, 4), (9, 4), (6, 27), (9, 27)])
    return a


def leaf():
    """A gate leaf seen from above, half open: hinged at the north jamb (top left), swung toward the
    south east into the bedroom. A plank 4 wide with a lit north edge, a dark south edge, slat joints,
    a brass hinge pin and a latch at the free end; a soft stipple shadow on the floor under it."""
    a = new(24, 24)
    mask = np.zeros((24, 24), bool)
    n = 21
    for t in range(n):
        cx, cy = 2 + t * 0.78, 2 + t * 0.78
        for k in (-1.5, -0.5, 0.5, 1.5):  # across the plank (perpendicular: x + k, y - k)
            x, y = int(round(cx + k * 0.7)), int(round(cy - k * 0.7))
            for dx, dy in ((0, 0), (1, 0), (0, 1)):
                if 0 <= x + dx < 24 and 0 <= y + dy < 24:
                    mask[y + dy, x + dx] = True
    for y in range(24):
        for x in range(24):
            if mask[y, x]:
                up = y == 0 or not mask[y - 1, x]
                left = x == 0 or not mask[y, x - 1]
                down = y == 23 or not mask[y + 1, x]
                right = x == 23 or not mask[y, x + 1]
                a[y, x] = O if (down and right) else Sd(4) if (up or left) else Sd(3)
    for t in (5, 10, 15):  # slat joints
        cx, cy = 2 + t * 0.78, 2 + t * 0.78
        for k in (-1, 0, 1):
            x, y = int(round(cx + k * 0.7)), int(round(cy - k * 0.7))
            if mask[y, x]:
                a[y, x] = Sd(2)
    # the shadow under the leaf: stipple on every other pixel just south east of the plank
    for y in range(24):
        for x in range(24):
            if not mask[y, x] and (x + y) % 2 == 0 and ((y >= 2 and mask[y - 2, x - 1] if x >= 1 else False)
                                                      or (x >= 2 and mask[y - 1, x - 2])):
                a[y, x] = Sd(1)
    pts(a, Au(3), [(2, 2)])  # the hinge pin
    pts(a, Au(3), [(18, 18), (19, 18)])  # the latch keeper at the free end
    a[1, 1] = O
    a[1, 2] = O
    a[2, 1] = O
    return a


def desk_edit():
    a = load("ledger-desk")
    a[15, 7:14] = Sd(4)  # the worn, lighter front edge
    pts(a, Sd(4), [(5, 15), (14, 15), (8, 16), (9, 16)])
    pts(a, Sd(2), [(6, 15), (13, 16), (12, 17)])
    a[16, 9:11] = Sd(3)
    return a


def main():
    save("part-sill", sill())
    save("part-leaf", leaf())
    save("ledger-desk", desk_edit())
    print("V6j pieces written")


if __name__ == "__main__":
    main()

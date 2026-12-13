"""I2e2 shape pass record (note 135, 2026-12-13): the edits made on the seeded cellar stone set.

Kept as the record of what was drawn, like `../coverings/hand_i2d2.py`. The PNGs in this folder are
the source now; running this again rewrites eight of them, so it refuses without `--apply`.

Drawn: calmer flags (a few large irregular flags a block, joints one step darker than the stone,
the odd lighter flag), ashlar faces in three courses of large dressed blocks, and the stairs up
(`doorway`, `stair-tread`) as clean treads with lit noses and shaded risers, darker toward the top.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import px  # noqa: E402


def K(s):
    return px.INDEX_OF[("stone", s)]


O = px.INDEX_OF[("timber", 0)]
VOID = px.INDEX_OF[("void", 0)]


def jog_line(n, base, jogs):
    """Coordinate along a joint: `base`, stepping by one at each (pos, delta); ends stay on base
    (three pixels straight at each end) so every block joins every other on every edge."""
    c = [base] * n
    cur = base
    for pos, d in sorted(jogs):
        cur += d
        for i in range(pos, n):
            c[i] = cur
    for i in range(n - 3, n):
        c[i] = base
    return c


def flag_block(variant):
    n = 48
    a = np.full((n, n), K(2), np.uint8)
    joint = np.zeros((n, n), bool)
    rng = np.random.default_rng(310 + variant)

    def line(base, horizontal, jogs):
        c = jog_line(n, base, jogs)
        for i in range(n):
            j = c[i]
            if horizontal:
                joint[j, i] = True
            else:
                joint[i, j] = True
        for i in range(1, n):
            lo, hi = sorted((c[i - 1], c[i]))
            if horizontal:
                joint[lo:hi + 1, i] = True
            else:
                joint[i, lo:hi + 1] = True

    # horizontal joints cross the left and right edges at y 14 and 35: a gentle step or two
    hj = [[(14, 2), (32, -2)], [(18, -2), (34, 2)], [(12, 1), (26, -1)], [(20, 1), (35, -1)]]
    for base, off in ((14, 0), (35, 1)):
        line(base, True, hj[(variant + off) % 4])
    # vertical joints cross the top and bottom edges at x 8 and 29
    vj = [[(8, [(6, 2)]), (29, [(41, -2)])], [(8, [(42, -2)]), (29, [(6, 2)])],
          [(8, [(8, -2)]), (29, [(42, 1)])], [(8, [(40, 2)]), (29, [(7, -2)])]]
    for x0, jg in vj[variant]:
        line(x0, False, jg)
    # band B (y 15 to 34) has its own vertical joints, staggered against the wrap band
    bx = [[19, 40], [14, 24, 38], [22, 44], [16, 33, 43]][variant]
    for x0 in bx:
        joint[14:36, x0] = True
    a[joint] = K(1)
    # label the flags (wrap in both axes) and light one a block
    lab = -np.ones((n, n), int)
    cur = 0
    for sy in range(n):
        for sx in range(n):
            if joint[sy, sx] or lab[sy, sx] >= 0:
                continue
            st = [(sy, sx)]
            lab[sy, sx] = cur
            while st:
                y, x = st.pop()
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = (y + dy) % n, (x + dx) % n
                    if not joint[yy, xx] and lab[yy, xx] < 0:
                        lab[yy, xx] = cur
                        st.append((yy, xx))
            cur += 1
    sizes = [(lab == i).sum() for i in range(cur)]
    big = [i for i in range(cur) if sizes[i] > 150]
    pick = big[(variant * 2 + 1) % len(big)]
    ys, xs = np.nonzero(lab == pick)
    for y, x in zip(ys, xs):  # the lighter flag: a lit upper edge, two rows, broken
        if joint[(y - 1) % n, x] and x % 2 == 0:
            a[y, x] = K(3)
        elif joint[(y - 2) % n, x] and not joint[(y - 1) % n, x] and x % 4 == 1:
            a[y, x] = K(3)
    for _ in range(4):  # very little speckle, well clear of the joints
        x, y = int(rng.integers(3, 45)), int(rng.integers(3, 45))
        if not joint[max(0, y - 2):y + 3, max(0, x - 2):x + 3].any():
            a[y, x] = K(1)
    return a


def face(variant):
    rng = np.random.default_rng(40 + variant)
    a = np.full((48, 16), K(2), np.uint8)
    a[0:6] = K(1)
    a[6, ::2] = K(1)
    cuts = [[3, 11], [12], [6]] if variant == 0 else [[9], [2, 10], [14]]
    for course, y0 in enumerate((7, 19, 31)):
        a[y0] = K(1)  # bed joint
        for jx in cuts[course]:
            a[y0 + 1:y0 + 12, jx] = K(1)
        for x in range(16):
            if a[y0 + 1, x] == K(2):
                a[y0 + 1, x] = K(3) if (x + course) % 3 else K(2)  # lit top edge
            if a[y0 + 11, x] == K(2) and x % 2 == (course + variant) % 2:
                a[y0 + 11, x] = K(1)  # shaded block bottom, dithered so the joint stays soft
        for _ in range(2):
            x, y = int(rng.integers(0, 16)), y0 + int(rng.integers(4, 9))
            if a[y, x] == K(2) and all(a[y, (x + d) % 16] != K(1) for d in (-1, 1)):
                a[y, x] = K(1) if rng.random() < 0.6 else K(3)
    a[43] = K(1)
    a[44:47] = K(1)
    a[47] = O
    return a


def stair_tread():
    a = np.zeros((16, 16), np.uint8)
    for y0, (tr, nose, ri) in ((0, (K(2), K(3), K(1))), (8, (K(3), K(4), K(1)))):
        a[y0:y0 + 3, 2:14] = tr
        a[y0 + 3, 2:14] = nose
        a[y0 + 4:y0 + 8, 2:14] = ri
    a[11, 2:14] = K(4)
    a[15, 2:14] = K(1)  # the foot
    a[:, 0] = O
    a[:, 15] = O
    a[:, 1] = K(1)
    a[:, 14] = K(1)
    a[:, 2] = np.where(a[:, 2] == K(1), K(1), a[:, 2])
    return a


def doorway():
    a = np.full((16, 16), VOID, np.uint8)
    a[4:8, 2:14] = VOID  # the riser, lost in the dark
    a[8:11, 2:14] = K(1)
    a[11, 2:14] = K(2)
    a[12:16, 2:14] = K(1)
    a[4:, 1] = K(1)
    a[4:, 14] = K(1)
    a[:, 0] = O
    a[:, 15] = O
    return a


if __name__ == "__main__":
    if "--apply" not in sys.argv:
        sys.exit("hand_i2e2.py is a record; the PNGs are the source (--apply rewrites them)")
    for i, n in enumerate(("flag-a", "flag-b", "flag-c", "flag-d")):
        px.write_indexed(flag_block(i), os.path.join(HERE, n + ".png"))
    px.write_indexed(face(0), os.path.join(HERE, "face-plain-0.png"))
    px.write_indexed(face(1), os.path.join(HERE, "face-plain-1.png"))
    px.write_indexed(stair_tread(), os.path.join(HERE, "stair-tread.png"))
    px.write_indexed(doorway(), os.path.join(HERE, "doorway.png"))

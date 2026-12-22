"""N5a (note 142): the shell of Thalwen's cottage, one picture of the whole map (`elf-shell`, 224x256).

    python3 art-source/interiors/shore/shell.py

The healer's grown shell on the shore: her ribs, her round arches and her silver rim, bleached to driftwood, with
reed screens woven between the ribs as on the approved outside. No cell rule can follow a round wall, so the shell is
one picture (`shell` in `interior-rooms.json`), as the tower's. The back wall is the inside of a cylinder: curved
foot, bays that narrow toward the sides, the left side in shade and the right in the light. Every mark has its place
written down. Light from the upper left.
"""
import os

import numpy as np

from hand_shore import CR, DR, HERE, K, LW, O, SI, WO, I, R, new, px

W, H = 224, 256
CX, HALF, SQUARE = 111.5, 96, 3
VOID = I("void", 0)
RIBS = (-88, -62, -30, 30, 62, 88)


def s_of(x):
    d = min(abs(x - CX) / HALF, 1)
    return np.sqrt(1 - d * d)


def foot(x):
    return 46 + 52 * (1 - s_of(x))


def crown(x):
    return 8 + 45 * (1 - s_of(x))


def front(x):
    """The front edge, squarer than an ellipse: feet on the lowest open tiles stood up to 6 px over the wall (N8)."""
    d = min(abs(x - CX) / HALF, 1)
    return 192 - 45 * (1 - (1 - d ** SQUARE) ** (1 / SQUARE))


def arch(x):
    """How far the arch between two ribs comes down at x: nothing in the middle of a bay, 9 px at a rib."""
    d = x - CX
    edges = (-96, *RIBS, 96)
    for a, b in zip(edges, edges[1:]):
        if a <= d <= b:
            u = abs((d - (a + b) / 2) / ((b - a) / 2))
            return (1 - np.sqrt(max(0, 1 - u * u))) * min(9, (b - a) * .3)
    return 0


def dist(mask, n):
    """Chebyshev-round distance rings outside the mask, up to n px."""
    out = np.full(mask.shape, 99.0)
    ys, xs = np.mgrid[:H, :W]
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            r = np.hypot(dx, dy)
            if r <= n:
                y, x = ys + dy, xs + dx
                ok = (y >= 0) & (y < H) & (x >= 0) & (x < W)
                hit = np.zeros_like(mask)
                hit[ok] = mask[y[ok], x[ok]]
                out = np.where(hit, np.minimum(out, r), out)
    return out


# the floor: y of each seam, then the butts, then the tone of each board between them (0 grey, 1 plain, 2 pale)
BOARDS = [(44, (92, 150), (1, 1, 1)), (53, (70, 131), (1, 1, 2)), (61, (108, 176), (1, 2, 1)), (71, (48, 139), (2, 1, 1)),
          (80, (86, 168), (1, 0, 1)), (88, (33, 121), (2, 1, 1)), (98, (74, 157, 190), (1, 2, 1, 1)), (107, (55, 112), (1, 1, 2)),
          (115, (97, 181), (0, 1, 1)), (125, (41, 146), (1, 1, 2)), (134, (79, 128, 196), (1, 2, 1, 1)), (142, (60, 163), (2, 1, 1)),
          (152, (104, 185), (2, 1, 1)), (161, (46, 137), (0, 1, 1)), (169, (88, 152), (1, 2, 1)), (179, (118,), (1, 0)),
          (187, (103,), (1, 2)), (196, (117,), (1, 1)), (205, (109,), (2, 0)), (215, (115,), (1, 1))]
# grain, board by board and no two alike: x, y, then steps of (how many px along, how far up or down after them)
GRAIN = [(96, 57, ((7, 0),)), (142, 66, ((4, 1), (9, 0), (3, 0))), (152, 75, ((13, 0),)), (108, 84, ((5, -1), (4, 0))),
         (48, 93, ((3, -1), (11, 0))), (128, 103, ((6, 0),)), (166, 110, ((8, 1), (5, 1), (4, 0))), (22, 119, ((5, 0),)),
         (62, 130, ((10, -1), (6, 0))), (176, 129, ((4, 1), (3, 0))), (150, 148, ((17, 0),)), (118, 157, ((3, 1), (3, 0))),
         (70, 164, ((9, 0), (5, 1), (3, 0))), (124, 182, ((11, 0),))]
# knots: x, y and the shape, the grain bending round them
KNOTS = [(41, 101, (".oooo.", "o.xx.o", ".oooo.")), (186, 118, ("..ooo...", "oo.xxoo.", "..ooo..o")), (90, 146, ("ooo.....", ".xx.oooo", "ooo....."))]
# splits that run in from a butt: x of the butt, y, length to the right (or left)
SPLITS = [(139, 75, -7), (121, 92, 6), (55, 111, -9), (163, 146, 5), (137, 164, -6)]
# the stretches of reed that catch the light: x from the middle, which reed, length
GLINTS = [(-84, 6, 7), (-54, 9, 12), (-42, 5, 8), (-22, 10, 14), (-14, 6, 9), (4, 8, 16), (10, 4, 7), (35, 7, 11), (48, 9, 9), (44, 4, 8), (67, 6, 10),
          (74, 3, 7)]
# drifts of sand: left x, right x and height of each, lying along the wall's foot
DRIFTS = [(-88, -52, 9), (57, 84, 7), (-33, -14, 5)]


def run(x, y, steps):
    """The pixels of one grain line."""
    out = []
    for n, dy in steps:
        out += [(x + i, y) for i in range(n)]
        x, y = x + n, y + dy
    return out


def shell():
    a = new(W, H)
    a[:] = VOID
    ys, xs = np.mgrid[:H, :W]
    fo, cr, fr, ar = (np.array([f(x) for x in range(W)]) for f in (foot, crown, front, arch))
    inside = np.abs(xs - CX) <= HALF
    whole = inside & (ys >= cr[None, :]) & (ys <= fr[None, :])
    whole |= (xs >= 96) & (xs < 128) & (ys > 180) & (ys < 224)
    whole |= (xs >= 96) & (xs < 112) & (ys >= 224) & (ys < 240)
    floor = whole & (ys >= fo[None, :])
    face = whole & ~floor

    # ---- the rim: a grown lip of driftwood, bleached on top
    d = dist(whole, 8)
    for lo, hi, c in ((0, 1, SI(2)), (1, 2.3, SI(3)), (2.3, 6.2, LW(4)), (6.2, 7.3, LW(5))):
        a[(d > lo) & (d <= hi)] = c
    low = (xs > CX) & (ys > 120) | (ys > 150)
    a[(d > 6.2) & (d <= 7.3) & low] = LW(3)
    a[(d > 2.3) & (d <= 3.3) & ~low] = SI(4)
    a[(d > 2.3) & (d <= 3.3) & low] = LW(5)
    # cracks along the lip, long and few
    for x0, x1 in ((38, 52), (74, 83), (126, 141), (170, 180)):
        for x in range(x0, x1):
            a[int(crown(x)) - 4, x] = SI(3)
    for x, y, n in ((11, 74, 11), (11, 118, 7), (212, 92, 13), (211, 131, 6), (91, 200, 9), (132, 206, 8)):
        a[y:y + n, x] = SI(3)

    # ---- the reed screens: each reed a lit line, a body and a shadow, bent with the wall; a cord round every few
    v = np.floor(fo[None, :] - ys).astype(int)
    screen = {0: LW(3), 1: LW(4), 2: LW(4), 3: LW(4)}
    for k, c in screen.items():
        a[face & (v % 4 == k)] = c
    dx = xs - CX
    shade = face & (dx < -62)
    a[shade & (v % 4 == 2)] = LW(4)
    a[shade & (v % 4 == 1)] = LW(3)
    a[shade & (v % 4 == 3)] = LW(3)
    a[shade & (v % 4 == 0)] = I("timber", 3)
    for x, j, n in GLINTS:
        for X in range(int(CX + x), int(CX + x) + n):
            y = int(np.floor(fo[X])) - 4 * j - 2
            if face[y, X]:
                a[y, X] = LW(5) if X > CX - 62 else LW(4)
    # the cords that tie the reeds: x from the middle, first reed, number of reeds
    for x, j0, n in ((-81, 3, 6), (-73, 2, 7), (-54, 2, 8), (-39, 3, 8), (-20, 2, 9), (-8, 4, 7), (6, 2, 9), (19, 3, 8), (38, 2, 8),
                     (55, 3, 7), (70, 2, 7), (81, 3, 5)):
        for j in range(j0, j0 + n):
            X = int(CX + x) + (j % 2)
            for q in (1, 2):
                y = int(np.floor(fo[X])) - 4 * j - q
                if face[y, X] and y > cr[X] + ar[X] + 3:
                    a[y, X] = LW(3) if X > CX - 62 else I("timber", 3)
    # a broken reed or two, and one mended with a pale new one
    for x, j, n in ((-49, 5, 6), (11, 7, 7), (47, 3, 5), (73, 6, 6)):
        for i in range(n):
            X = int(CX + x) + i
            a[int(np.floor(fo[X])) - 4 * j - 2, X] = LW(5)
    # ---- the sill log along the foot
    a[face & (v <= 6)] = SI(3)
    a[face & (v == 6)] = SI(5)
    a[face & (v == 5)] = SI(4)
    a[face & (v <= 1)] = SI(2)
    for x, n in ((-70, 8), (-44, 11), (-16, 9), (9, 12), (44, 7), (66, 10)):
        for X in range(int(CX + x), int(CX + x) + n):
            a[int(np.floor(fo[X])) - 3, X] = SI(2)
    # ---- the arches between the ribs: lip above, a dark hollow and a pale trim under it, as the healer's
    t = np.where(np.abs(dx) > 89, 99, ys - (cr + ar)[None, :])  # the last hand's breadth is seen edge on: no arch
    a[face & (t < 0)] = LW(4)
    a[face & (t < 0) & (ys - cr[None, :] < 1)] = SI(3)
    a[face & (t >= 0) & (t < 1)] = SI(4)
    a[face & (t >= 1) & (t < 3)] = SI(1)
    a[face & (t >= 3) & (t < 4)] = SI(3)
    a[face & (t >= 4) & (t < 6) & (v > 7)] = LW(3)  # the shadow the arch throws on the reeds
    # ---- the ribs: bowed driftwood, root flare below, forked into the two arches above
    for r in RIBS:
        w = 6 if abs(r) < 80 else 4
        x0 = CX + r
        yb, yt = int(foot(x0)), int(crown(x0))
        n = yb - yt
        for y in range(yt, yb + 1):
            u = (y - yt) / n
            bow = (2.2 if r > 0 else -2.2) * np.sin(np.pi * u) * (1 if abs(r) < 80 else .4)
            flare = 3.4 * max(0, u - .82) / .18 + 4.5 * max(0, .2 - u) / .2
            l, h = int(round(x0 + bow - w / 2 - flare * .8)), int(round(x0 + bow + w / 2 + flare * .8))
            for x in range(l, h + 1):
                if not (0 <= x < W) or not face[min(y, H - 1), x] and y < fo[x] - 1:
                    continue
                k = x - l
                c = SI(1) if x in (l, h) else LW(5) if k in (1, 2) else SI(3) if x >= h - 2 else LW(4)
                a[y, x] = c
        for y, m in ((yt + int(n * .35), 7), (yt + int(n * .62), 9)):  # weathered splits
            for j in range(m):
                a[y + j, int(round(x0 + (2 if r > 0 else -2)))] = SI(3)

    # ---- the floor: bleached deck boards
    # a step darker than her pale things, so that they stand off it (note 142 N8)
    seam = WO(2)
    tones = (I("timber", 3), K(3), WO(4))
    for i, (y0, butts, tone) in enumerate(BOARDS):
        y1 = BOARDS[i + 1][0] if i + 1 < len(BOARDS) else 224
        ends = (0, *butts, W)
        for (xa, xb), tn in zip(zip(ends, ends[1:]), tone):
            m = floor & (ys >= y0) & (ys < y1) & (xs >= xa) & (xs < xb)
            a[m] = tones[tn]
            a[m & (ys == y0)] = WO(4) if tn != 2 else LW(3)
            a[m & (ys == y1 - 1)] = seam
        for b in butts:
            a[floor & (ys >= y0) & (ys < y1) & (xs == b)] = seam
            for bx in (b - 3, b + 3):  # the trenails either side of a butt
                if floor[y0 + 3, bx] and floor[y0 + 5, bx]:
                    a[y0 + 3:y0 + 5, bx] = seam
    marks = [(X, Y) for x, y, steps in GRAIN for X, Y in run(x, y, steps)]
    marks += [(b + (i if n > 0 else -i), y) for b, y, n in SPLITS for i in range(1, abs(n))]
    marks += [(x + i, y + j) for x, y, pic in KNOTS for j, r in enumerate(pic) for i, ch in enumerate(r) if ch != "."]
    for x, y in marks:
        if floor[y, x]:
            a[y, x] = seam
    # the wall's shadow on the boards, deeper on the left under the shaded side
    v2 = ys - fo[None, :]
    a[floor & (v2 < 2)] = WO(1)
    a[floor & (v2 >= 2) & (v2 < 4 + 2 * (dx < -40)) & (ys < 180)] = WO(2)
    a[floor & (xs < 18) & (ys < 150)] = WO(2)
    # ---- sand
    for l, r, h in DRIFTS:
        for x in range(int(CX + l), int(CX + r) + 1):
            u = (x - CX - l) / (r - l)
            up = h * max(0, np.sin(np.pi * u)) ** .8 * (1 + .18 * np.sin(x / 3.1))
            base = fr[x]
            for y in range(int(base - up) - 4, int(base) + 1):
                if y < base - up or not floor[y, x]:
                    continue
                k = y - (base - up)
                a[y, x] = CR(4) if k < 1 else DR(4)
            y = int(base - up)
            if up > 2:
                a[y + 1 + int(up * .55), x] = DR(3) if (x // 5) % 3 else DR(4)
    # sand trodden in at the door, thin tongues between the boards
    for y, xa, xb in ((198, 97, 103), (199, 97, 106), (200, 97, 104), (209, 97, 108), (210, 97, 113), (211, 97, 117), (212, 97, 114),
                      (213, 97, 109), (217, 118, 127), (218, 113, 127), (219, 110, 127), (220, 112, 127), (221, 104, 127), (222, 98, 127),
                      (223, 97, 127), (186, 121, 127), (187, 119, 126), (176, 62, 70), (177, 64, 74), (178, 69, 80)):
        a[y, xa:xb] = DR(4)
    for y, xa, xb in ((201, 97, 102), (214, 98, 107), (188, 120, 125), (179, 72, 78)):
        a[y, xa:xb] = DR(3)
    # ---- the way out: two driftwood treads, sand on the lower one
    for y, x0, x1, c in ((224, 96, 111, LW(4)), (232, 96, 111, WO(4))):
        R(a, x0, y, x1, y + 7, c)
        a[y, x0:x1 + 1] = LW(6) if y == 224 else LW(5)
        a[y + 6:y + 8, x0:x1 + 1] = WO(2)
    a[228, 99:106] = a[236, 103:109] = WO(3)
    for y, xa, xb in ((233, 96, 99), (234, 96, 101), (235, 96, 102), (236, 96, 100)):
        a[y, xa:xb] = DR(4)
    return a


if __name__ == "__main__":
    px.write_indexed(shell(), os.path.join(HERE, "elf-shell.png"))
    print("wrote elf-shell.png")

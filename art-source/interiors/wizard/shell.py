"""N4b (note 142): the shell of the hermit's tower, one picture of the whole map.

    python3 art-source/interiors/wizard/shell.py

Writes `tower-shell.png` (368x576, the size of map `hermit-tower`). The rooms are round, so walls and floors are
drawn along curves and not by cells: every room is a pair of half ellipses that pass through the steps of its tiles,
the back wall is the inside of a cylinder (courses follow its curved foot, stones narrow toward the sides), and
the floor is laid in rings along the wall. Every joint, tone and cushion of moss has its place in the tables below:
no random numbers. Light from the upper left, so the right side of a round wall is lit and the left in shade.
The furniture is `hand_tower.py`.
"""
import importlib.util
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("dseed_tower", os.path.join(HERE, "..", "dwarf", "seed.py"))
ds = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ds)
px, I, VOID = ds.px, ds.I, ds.VOID
O = I("stone", 0)
W, H, FACE, RIM = 368, 576, 48, 7


def ramp(name, top):
    return lambda s: I(name, max(0, min(int(s), top)))


K, WO, CR, MO, SG, AZ, PO, LI, LE, GD, SO = (ramp(n, t) for n, t in (
    ("stone", 4), ("wool", 5), ("cream", 4), ("moss", 4), ("sage", 4), ("azure", 4), ("post", 4), ("limewash", 6),
    ("meadow", 7), ("gold", 4), ("soil", 4)))

# centre x, half width, the wall foot (centre y, rise), the front edge (centre y, drop)
ROOMS = {"bed": (280, 72, 83, 36, 126, 35), "study": (264, 88, 247, 40, 298, 39), "hall": (232, 88, 423, 40, 474, 39)}
# the front edges are squarer than an ellipse, so that no walkable tile's lower corner lies on the wall top (N4c)
SQUARE = 2.6
# passages: x0, y0, x1, y1 (exclusive), the room whose back wall they pierce
STAIRS = {"study": (272, 154, 304, 212), "hall": (240, 330, 272, 388)}
PLANT = (16, 400, 128, 496)
WAYOUT = (208, 500, 240, 544)
DOOR = (208, 544, 224, 560)
SIDE = (128, 432, 146, 464)


def distance(inside, reach=9):
    """Px to the nearest inside pixel (exact), up to `reach`."""
    return ds.distance(inside, reach)


def half(room, x):
    cx, h, *_ = ROOMS[room]
    t = (x + .5 - cx) / h
    return math.sqrt(max(0, 1 - t * t)) if abs(t) < 1 else None


def foot(room, x):
    e = half(room, x)
    return None if e is None else round(ROOMS[room][2] - ROOMS[room][3] * e)


def bulge(t):
    """How far the front edge stands out at `t` (-1 to 1 across the room)."""
    return max(0, 1 - abs(t) ** SQUARE) ** (1 / SQUARE)


def front(room, x):
    cx, h, _, _, y1, r1 = ROOMS[room]
    t = (x + .5 - cx) / h
    return None if abs(t) >= 1 else round(y1 + r1 * bulge(t))


# ---------------------------------------------------------------- walls
# per room: course edges down the face, each with its tilt (px up over the half width) and its bow
COURSES = {"bed": [(7, 0), (14, 2), (21, -2), (28, 1), (35, 3), (42, -1), (49, 0)],
           "study": [(7, 0), (13, -3), (21, 2), (27, -2), (35, -3), (42, 2), (49, 0)],
           "hall": [(7, 0), (15, 3), (22, -2), (30, 2), (36, -3), (42, 1), (49, 0)]}
WIDTHS = [19, 13, 22, 16, 11, 20, 15, 24, 12, 18, 14, 21, 17, 10, 23]
TONES = [3, 3, 2, 3, 4, 3, 3, 2, 3, 3, 4, 2, 3, 3, 3, 2, 4, 3]


# where each course gives out as the wall turns edge on
EDGE = [.01, -.015, .012, -.02, .005, -.01, .015]


def joints(h, course, start):
    """The upright joints of a course, in px off the centre: even on the wall, so narrow toward its sides."""
    out, u, n = [], -math.pi / 2 * h + start, course * 4
    while u < math.pi / 2 * h:
        x = h * math.sin(u / h)
        if not out or x - out[-1] >= 5:
            out.append(x)
        u += WIDTHS[n % len(WIDTHS)]
        n += 1
    return out


def wall(a, room):
    cx, h, *_ = ROOMS[room]
    edges = COURSES[room]
    stones = [joints(h, i + len(room), 4 + 7 * i % 13) for i in range(len(edges))]
    own = {}
    for x in range(cx - h, cx + h):
        f, t = foot(room, x), (x + .5 - cx) / h
        for v in range(FACE):
            c = sum(v >= e + tilt * t for e, tilt in edges[1:])
            j = sum(x - cx >= q for q in stones[c])
            own[x, v] = (c, j)
    for (x, v), k in own.items():
        t, y = (x + .5 - cx) / h, foot(room, x) - FACE + v
        tone = TONES[(k[0] * 7 + k[1] * 5) % len(TONES)]
        if t < -.62 or t > .9:
            tone -= 1
        col = K(max(tone, 2))
        up, lf = own.get((x, v - 1)), own.get((x - 1, v))
        dn, rt = own.get((x, v + 1)), own.get((x + 1, v))
        if up != k and up is not None or (lf != k and lf is not None and abs(t) < .8) and t > -.9:
            col = LI(4) if tone >= 4 else K(tone + 1)
        if dn != k and dn is not None or rt != k and rt is not None and abs(t) < .93:
            col = K(1)
        if abs(t) > .965 + EDGE[k[0]] and v < FACE - 2:  # the last stones turn edge on: a line of shade
            col = K(1) if t < 0 else K(2)
        if v < RIM + 4:
            col = K(1) if v < RIM + 2 or col == K(1) else ds.step_down(col)  # the shade under the wall top
        if v >= FACE - 2:
            col = O if v == FACE - 1 else K(1)
        if y >= 0:
            a[y, x] = col


BOARDS = [16, 25, 36, 45, 54, 66, 75, 86, 95, 106, 117, 128]


def lean_to(a):
    """The plant room's back: old boards on a rubble foot, a beam under the wall top, three posts."""
    x0, y1, x1, _ = PLANT
    y0 = y1 - FACE
    for i, (b0, b1) in enumerate(zip(BOARDS, BOARDS[1:])):
        tone = (2, 1, 2, 2, 1, 2, 1, 2, 2, 1, 2)[i]
        a[y0:y1, b0:b1] = PO(tone)
        a[y0:y1, b0] = PO(tone + 1)
        a[y0:y1, b1 - 1] = PO(0)
        for y, n in (((18, 7), (27, 4)), ((22, 5),), ((15, 4), (30, 6)))[i % 3]:
            a[y0 + y:y0 + y + n, b0 + 3 + i % 3] = PO(tone - 1)
    a[y0 + 7:y0 + 14, x0:x1] = PO(3)
    a[y0 + 7:y0 + 9, x0:x1] = PO(1)
    a[y0 + 9, x0:x1] = CR(2)
    a[y0 + 13, x0:x1], a[y0 + 14:y0 + 16, x0:x1] = O, PO(0)
    for x, y, n in ((22, 11, 9), (47, 12, 7), (70, 11, 12), (97, 11, 6), (112, 12, 8)):
        a[y0 + y, x:x + n] = PO(2)
    for x in (16, 69, 121):
        a[y0 + 14:y1, x:x + 7] = PO(3)
        a[y0 + 14:y1, x] = CR(2)
        a[y0 + 14:y1, x + 5], a[y0 + 14:y1, x + 6] = PO(1), O
        a[y0 + 14:y0 + 17, x:x + 6] = PO(1)
    # the rubble foot: rounded stones, uneven tops
    for x, w, up, tone in ((16, 13, 10, 3), (29, 10, 8, 2), (39, 15, 11, 3), (54, 11, 9, 4), (65, 13, 11, 2),
                           (78, 9, 8, 3), (87, 14, 10, 3), (101, 11, 9, 2), (112, 16, 11, 3)):
        for v in range(up):
            cut = (3, 1, 1)[v] if v < 3 else 0
            y = y1 - up + v
            a[y, x:x + w] = O if v == 0 or v == up - 1 else K(tone)
            if v < 3:
                a[y, x:x + cut], a[y, x + w - cut:x + w] = O, O
            if v == 1:
                a[y, x + 2:x + w - 2] = K(tone + 1)
            if 1 < v < up - 1:
                a[y, x + 1], a[y, x + w - 2] = K(tone + 1), K(tone - 1)
            if v:
                a[y, x + w - 1] = O


# ---------------------------------------------------------------- floors
def inner(room):
    """Px to the wall from every floor pixel of a round room (its passages left out), and the floor itself."""
    m = np.zeros((H, W), bool)
    cx, h, *_ = ROOMS[room]
    for x in range(cx - h, cx + h):
        m[foot(room, x):front(room, x), x] = True
    # exact and unbounded over the room's own box: the least over the boundary pixels of each column
    ys, xs = np.nonzero(m)
    edge = [(x, y) for x in range(cx - h - 1, cx + h + 1) for y in
            ((foot(room, x) - 1, front(room, x)) if foot(room, x) is not None else (ROOMS[room][2], ROOMS[room][4]))]
    edge += [(x, y) for x in (cx - h - 1, cx + h) for y in range(ROOMS[room][2], front(room, cx - h) + 1)]
    ex, ey = np.array(edge).T
    d = np.zeros((H, W))
    d[ys, xs] = np.sqrt(((xs[:, None] - ex) ** 2 + (ys[:, None] - ey) ** 2).min(1))
    return d, m


def reach(room, x, y):
    """How far out a floor pixel lies, 0 at the room's middle to 1 at its wall: rings that keep the room's shape."""
    cx, h, y0, r0, y1, r1 = ROOMS[room]
    cy = (y0 - r0 + y1 + r1) / 2
    dx, dy, lo, hi = x + .5 - cx, y + .5 - cy, 1e-3, 1.0
    for _ in range(12):  # the scale at which the pixel would touch the wall
        t = (lo + hi) / 2
        u, v = dx / t / h, cy + dy / t
        e = math.sqrt(max(0, 1 - u * u))
        lo, hi = (lo, t) if abs(u) < 1 and y0 - r0 * e <= v <= y1 + r1 * bulge(u) else (t, hi)
    return hi


def ring_joint(room, x, y, ring, count, turn):
    cx, _, y0, r0, y1, r1 = ROOMS[room]
    cy = (y0 - r0 + y1 + r1) / 2
    ang = (math.atan2((y + .5 - cy) * 1.35, x + .5 - cx) / (2 * math.pi) + turn) % 1
    # uneven stones: the angle runs a little fast and slow round the ring
    return int((ang + .012 * math.sin(ang * 6 * math.pi + ring)) * count) % count


def edged(own, tone_of, light, mid, dark, joint):
    """Fill a map of stone ids: a lit top and left edge, a dark joint below and right."""
    out = {}
    for (x, y), k in own.items():
        t = tone_of(k)
        c = (dark, mid, light)[t]
        if own.get((x, y - 1), k) != k or own.get((x - 1, y), k) != k:
            c = (mid, light, light)[t]
        if own.get((x, y + 1), k) != k or own.get((x + 1, y), k) != k:
            c = joint
        out[x, y] = c
    return out


def lay(a, cells):
    for (x, y), c in cells.items():
        a[y, x] = c


def hall_floor(a):
    _, m = inner("hall")
    own = {}
    rings = [(.8, 26, .02), (.61, 21, .05), (.4, 14, .01), (.2, 8, .06), (0, 1, 0)]
    for y, x in zip(*np.nonzero(m)):
        r = next(i for i, q in enumerate(rings) if reach("hall", x, y) >= q[0])
        own[int(x), int(y)] = (r, ring_joint("hall", x, y, r, rings[r][1], rings[r][2]))
    lay(a, edged(own, lambda k: (1, 1, 1, 2, 1, 1, 0, 1, 1, 1, 0, 1, 2)[(k[0] * 5 + k[1] * 3) % 13], WO(4), WO(3), I("wool", 2),
                 K(1)))
    for x, y, run in ((178, 440, "rrdrrd"), (262, 456, "ddrdr"), (206, 487, "rrdr"), (290, 418, "drdr"), (232, 400, "rdrr")):
        for c in run:
            a[y, x] = WO(2)
            x, y = x + (c == "r"), y + (c == "d")


# the study's boards: the top row of each and its butt joints
PLANKS = [(200, (232, 300)), (217, (214, 268, 322)), (227, (240, 306)), (236, (206, 282)), (247, (252, 318)),
          (256, (222, 290)), (266, (208, 264, 330)), (276, (238, 300)), (285, (218, 276)), (296, (256, 312)),
          (305, (226, 288)), (315, (244, 300)), (325, (266,)), (340, ())]


def study_floor(a):
    d, m = inner("study")
    own, ring = {}, {}
    for y, x in zip(*np.nonzero(m)):
        x, y = int(x), int(y)
        if d[y, x] <= 11:
            ring[x, y] = (9, ring_joint("study", x, y, 1, 27, .03))
        else:
            r = max(i for i, (q, _) in enumerate(PLANKS) if y >= q)
            own[x, y] = (r, sum(x >= j for j in PLANKS[r][1]))
    lay(a, edged(own, lambda k: (1, 2, 1, 0, 1, 1, 2, 1, 0)[(k[0] * 4 + k[1] * 3) % 9], CR(2), I("post", 3), PO(2), PO(1)))
    lay(a, edged(ring, lambda k: (1, 1, 2, 1, 0, 1, 1)[k[1] % 7], WO(4), WO(3), WO(2), K(1)))
    for x, y in ring:  # the dark seam where the boards were cut round
        if any((x + i, y + j) in own for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            a[y, x] = K(0)
    grain = ((196, 251, 14), (228, 241, 9), (262, 251, 16), (300, 241, 11), (321, 261, 9), (232, 271, 12), (199, 281, 8),
             (268, 281, 15), (311, 291, 10), (236, 290, 13), (276, 301, 12), (215, 310, 9), (250, 320, 10),
             (244, 222, 12), (284, 222, 10), (330, 251, 8), (290, 311, 9))
    for x, y, n in grain:
        if (x, y) in own and (x + n, y) in own:
            a[y, x:x + n] = PO(2)
            a[y + 1, x + n - 3:x + n + 2] = PO(2)
    for x, y in ((221, 243), (287, 262), (246, 281), (304, 296), (262, 231)):  # knots
        a[y:y + 2, x:x + 3] = PO(1)
        a[y, x + 1] = PO(2)


# the bedroom's boards: the top row of each and its butt joints
LOFT = [(40, (262, 312)), (62, (236, 298)), (72, (270, 326)), (83, (222, 290)), (92, (250, 316)), (103, (232, 334)), (113, (268,)),
        (122, (218, 330)), (133, (246, 306)), (142, (276,)), (170, ())]
# the rings of its rug from the edge inward: colour, and the colour of its braid
BRAID = [(LI(1), LI(2)), (SG(1), SG(2)), (SG(2), SG(3)), (SG(1), SG(2)), (LI(1), LI(2)), (SG(1), SG(2)), (SG(1), SG(2)), (SG(1), SG(2))]
RUG = (279, 117, 44, 26)  # centre and half sizes
MOON = ["..cccc.", ".ccc...", "ccc....", "ccc....", "ccb....", "ccb....", "bcc....", ".bcc..c", "..bbcb."]
STARS = [(261, 107), (296, 107), (293, 128), (263, 127)]


def bed_floor(a):
    """The bedroom: boards inside a curb of stone, and before the bed a round braided rug, night green in a plum
    edge, with a small moon among stars."""
    d, m = inner("bed")
    own, ring = {}, {}
    for y, x in zip(*np.nonzero(m)):
        x, y = int(x), int(y)
        if d[y, x] <= 7:
            ring[x, y] = (9, ring_joint("bed", x, y, 1, 23, .02))
        else:
            r = max(i for i, (q, _) in enumerate(LOFT) if y >= q)
            own[x, y] = (r, sum(x >= j for j in LOFT[r][1]))
    lay(a, edged(own, lambda k: (1, 0, 1, 1, 2, 1, 0, 1, 1)[(k[0] * 5 + k[1] * 2) % 9], CR(2), I("post", 3), PO(2), PO(1)))
    lay(a, edged(ring, lambda k: (1, 2, 1, 0, 1, 1, 1)[k[1] % 7], WO(4), WO(3), WO(2), K(1)))
    for x, y in ring:
        if any((x + i, y + j) in own for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            a[y, x] = K(0)
    for x, y, n in ((224, 118, 9), (236, 146, 12), (304, 147, 10), (330, 128, 7), (323, 76, 9), (262, 78, 8)):
        a[y, x:x + n] = PO(2)
        a[y + 1, x + n - 3:x + n + 2] = PO(2)
    cx, cy, rx, ry = RUG
    for y in range(cy - ry, cy + ry + 2):
        for x in range(cx - rx, cx + rx):
            e = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry)
            if e > 1:
                if math.hypot((x + .5 - cx) / rx, (y - 1.5 - cy) / ry) <= 1:
                    a[y, x] = ds.step_down(a[y, x])  # its thickness on the boards
                continue
            ring_, into = divmod((1 - e) * 36, 4.5)
            n = min(int(ring_), len(BRAID) - 1)
            base, braid = BRAID[n]
            turn = math.atan2((y - cy) * rx / ry, x - cx) * (46 - 5.7 * n) / 5
            a[y, x] = O if e > .975 else (LI(0) if base in (LI(1), LI(2)) else SG(0)) if into >= 3.7 else base
            if .6 <= into < 3 and (turn + into * .45) % 2 < .5 and n < 7:
                a[y, x] = braid
    for x, y in STARS:
        a[y - 1:y + 2, x] = a[y, x - 1:x + 2] = CR(2)
        a[y, x] = CR(4)
    for j, r in enumerate(MOON):
        for i, ch in enumerate(r):
            if ch != ".":
                a[cy - 4 + j, cx - 3 + i] = CR(4 if ch == "c" else 2)


# her birds' mat of plaited rushes round the perch's box, and what they drop on it: centre and half sizes
MAT = (298, 461, 29, 14)
FEATHER = ["....ll", "..lllm", ".lllmm", ".llmm.", ".lmm..", "d....."]


def bird_corner(a, on):
    cx, cy, rx, ry = MAT
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx):
            if not on[y, x]:
                continue
            e = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry)
            if e > 1:
                if math.hypot((x + .5 - cx) / rx, (y - .5 - cy) / ry) <= 1:
                    a[y, x] = ds.step_down(a[y, x])
                continue
            r, into = divmod((1 - e) * 24, 4)
            turn = math.atan2((y - cy) * rx / ry, x - cx) * (31 - 5 * r) / 4
            a[y, x] = PO(1) if e > .93 else PO(2) if into >= 3 else CR(2) if (turn + r * .7) % 3 < 1.6 else PO(3)
    for x, y, c in ((266, 442, (WO(5), LI(4), K(2))), (280, 471, (AZ(3), AZ(2), AZ(1)))):
        for j, row in enumerate(FEATHER):
            for i, ch in enumerate(row):
                if ch != ".":
                    a[y + j, x + i] = c["lmd".index(ch)]
    for x, y in ((272, 463), (276, 459), (279, 465), (298, 473), (303, 471), (308, 474)):  # spilled husks
        a[y, x:x + 2] = CR(3)
        a[y + 1, x:x + 2] = PO(1)


# the shade each case throws to its right, on the wall and on the floor: x, top, foot row (exclusive)
SHADES = [(224, 366, 400), (287, 368, 400), (256, 200, 224), (319, 180, 224), (320, 43, 64)]


def shades(a, on):
    for x, top, bottom in SHADES:
        for y in range(top, bottom):
            for i in range(4 if y > top + 2 else 2):
                if on[y, x + i]:
                    a[y, x + i] = ds.step_down(a[y, x + i])


def plant_floor(a):
    """Trodden earth with sunk flags: the beds and pots stand on the earth, the flags make the path."""
    x0, y0, x1, y1 = PLANT
    a[y0:y1, x0:x1] = I("cream", 1)
    for x, y, w in ((22, 409, 11), (60, 404, 9), (98, 412, 13), (30, 470, 10), (66, 476, 14), (104, 480, 9), (18, 441, 8),
                    (54, 487, 12), (92, 489, 10), (40, 424, 8), (110, 423, 9), (25, 456, 7), (88, 466, 8)):
        a[y:y + 2, x:x + w] = CR(0) if w % 3 == 0 else PO(3)
        a[y + 2, x + 2:x + w - 3] = PO(3)
    flags = [(103, 435, 27, 14), (104, 450, 25, 14), (81, 431, 20, 16), (82, 449, 19, 13), (92, 416, 17, 13), (59, 448, 21, 15),
             (69, 417, 20, 12), (38, 450, 19, 14), (43, 416, 22, 13), (20, 420, 20, 15), (19, 446, 17, 14), (45, 466, 20, 13),
             (68, 465, 18, 13), (50, 481, 16, 11), (90, 464, 17, 14), (110, 466, 14, 12), (71, 480, 17, 12)]
    for i, (x, y, w, h) in enumerate(flags):
        for j in range(h):
            cut = {0: 3, 1: 1, h - 2: 1, h - 1: 3}.get(j, 0)
            p, q = x + cut + (i + j // 5) % 2, x + w - cut
            if j == h - 1:
                a[y + j, p:q] = K(1)
                continue
            a[y + j, p:q] = WO(3) if i % 4 else WO(4)
            if j == 0:
                a[y + j, p:q] = WO(5) if i % 3 == 0 else WO(4)
            a[y + j, p], a[y + j, q - 1] = WO(4), K(1)


def steps(a, rect, tilt):
    """Stone stairs up to the next room: worn treads, each a little out of line."""
    x0, y0, x1, y1 = rect
    for n, y in enumerate(range(y1 - 8, y0 - 8, -8)):
        for x in range(x0, x1):
            q = y + round(tilt[n % len(tilt)] * (x - x0 - 16) / 16)
            for j, c in enumerate((LI(4), WO(4), WO(4), WO(3), WO(3), WO(3), K(1), K(1))):
                if y0 <= q + j < y1:
                    a[q + j, x] = c
        w = 9 + n * 5 % 8
        for j in (2, 3):
            if y0 <= y + j < y1:
                a[y + j, x0 + w:x0 + w + 9] = WO(3)  # the hollow trodden in the tread


# cushions of moss: x, y, half width, half height
MOSS = [(152, 402, 5, 4), (160, 394, 6, 3), (209, 379, 6, 3), (199, 381, 4, 2), (291, 386, 5, 2), (314, 410, 3, 5),
        (281, 372, 4, 2), (223, 362, 5, 2), (188, 368, 4, 3), (339, 226, 5, 3), (345, 234, 3, 4),
        (196, 212, 4, 3), (334, 206, 4, 3), (187, 206, 3, 3), (333, 62, 4, 3), (26, 389, 6, 2), (60, 391, 5, 2), (92, 389, 5, 2),
        (118, 390, 6, 2), (150, 484, 5, 3), (158, 490, 4, 2), (308, 487, 5, 3), (20, 490, 4, 3), (123, 407, 3, 3),
        (214, 536, 4, 2), (236, 519, 3, 3)]
# cushions on the wall tops
TOPS = [(140, 380, 6, 3), (147, 372, 4, 3), (322, 392, 4, 5), (323, 503, 4, 4), (315, 509, 5, 3), (150, 507, 6, 3), (11, 430, 3, 8),
        (12, 444, 3, 4), (40, 499, 9, 3), (52, 500, 5, 2), (300, 344, 7, 3), (354, 214, 4, 6), (172, 300, 4, 7), (177, 320, 4, 3),
        (203, 90, 3, 5), (346, 152, 5, 3), (96, 355, 8, 3), (108, 356, 5, 2), (243, 524, 3, 6), (356, 292, 3, 5)]


def cushions(a, spots, on):
    for n, (cx, cy, rx, ry) in enumerate(spots):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                bump = .16 if (x + n) % 4 == 0 else 0
                e = ((x - cx) / (rx + .4)) ** 2 + ((y - cy) / (ry + .4)) ** 2 + bump
                if e > 1 or not on[y, x]:
                    continue
                s = (x - cx) / rx * .5 + (y - cy) / ry
                a[y, x] = MO(3) if s < -.55 else MO(1) if s > .4 else MO(2)
        for k in range(-1, max(rx - 3, 1)):  # a lit tuft
            if on[cy - ry + 1, cx - 1 + k]:
                a[cy - ry + 1, cx - 1 + k] = LE(3)


def tower():
    a = np.full((H, W), VOID, np.uint8)
    ins = np.zeros((H, W), bool)
    floor = np.zeros((H, W), bool)
    hall_floor(a), study_floor(a), bed_floor(a), plant_floor(a)
    for room, (cx, h, *_) in ROOMS.items():
        wall(a, room)
        for x in range(cx - h, cx + h):
            f = foot(room, x)
            ins[max(f - FACE + RIM, 0):front(room, x), x] = True
            floor[f:front(room, x), x] = True
    lean_to(a)
    x0, y0, x1, y1 = PLANT
    ins[y0 - FACE + RIM:y1, x0:x1] = floor[y0:y1, x0:x1] = True
    for room, (p0, q0, p1, q1) in STAIRS.items():
        f = foot(room, (p0 + p1) // 2)
        # the wall beside a stair keeps a jamb of wall top, as beside every passage
        ins[f - FACE:f, p0 - RIM:p0] = ins[f - FACE:f, p1:p1 + RIM] = False
        steps(a, (p0, q0, p1, f + 1), (1, 0, -1, 1, 0, -1, 1))
        ins[q0:q1, p0:p1] = floor[q0:q1, p0:p1] = True
    for p0, q0, p1, q1 in (WAYOUT, DOOR, SIDE):
        ins[q0:q1, p0:p1] = floor[q0:q1, p0:p1] = True
    # the way out: long flags, then the door's sill in daylight
    for n, (y, joint, tone) in enumerate(((507, 225, 3), (519, 219, 4), (531, 229, 3))):
        for x in range(208, 240):
            top = max(y, front("hall", x) if n == 0 else 0)
            a[top:y + 12, x] = WO(tone)
            a[top, x], a[y + 11, x] = WO(tone + 1), K(1)
        a[y:y + 12, joint] = K(1)
        a[y + 1:y + 11, joint + 1] = WO(tone + 1)
    for y in range(DOOR[1], DOOR[3]):
        a[y, DOOR[0]:DOOR[2]] = LI(5) if y < 547 else LI(4) if y < 552 else WO(4)
    a[543, 208:240] = a[559, 208:224] = K(1)
    # the side door: two flags over the earth
    a[432:464, 128:146] = WO(3)
    for y, j in ((432, 139), (448, 134)):
        a[y, 128:146], a[y + 15, 128:146] = WO(4), K(1)
        a[y:y + 16, j] = K(1)
        a[y + 1:y + 15, j + 1] = WO(4)
    cushions(a, MOSS, ins)
    bird_corner(a, floor)
    shades(a, ins)
    # contact shade along every wall
    near = distance(~floor)
    for y, x in zip(*np.nonzero(floor)):
        if near[y, x] <= 4 and not (y >= 500 and 208 <= x < 240 and y > 540):
            a[y, x] = ds.step_down(a[y, x])
    # the wall tops: the set's bevel in tower stone, joints across it, moss
    d = distance(ins)
    for y in range(H):
        for x in range(W):
            q = d[y, x]
            if ins[y, x]:
                continue
            a[y, x] = (VOID if q > 7.01 else O if q > 6.01 else K(4) if q > 5.01 else K(2) if q > 2.01 else K(3) if q > 1.01
                       else K(1))
    cushions(a, TOPS, (~ins) & (d <= 6.01))
    return a


if __name__ == "__main__":
    px.write_indexed(tower(), os.path.join(HERE, "tower-shell.png"))
    print("wrote tower-shell")

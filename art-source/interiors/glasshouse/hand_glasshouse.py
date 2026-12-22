"""N7a (note 142): the greenhouse from the inside, drawn from hand coordinates.

    python3 art-source/interiors/glasshouse/hand_glasshouse.py [NAME ...]

The approved outside (`objects/greenhouse-v2.png`) turned round: a low stone base, iron glazing bars, a gable of glass.
The map keeps one row of wall at the back, so the glass rises four rows over the map's edge: `glass-shell` 320x288 is
the map itself, `glass-shell-over` 320x64 the part above it (`over` in `interior-rooms.json`). Behind the glass is only
haze and far hills, so the picture holds in every season. Light from the upper left.

    shell         glass-shell, glass-shell-over; glass-shell-day (the sun on the floor) and glass-shell-night (the side
                  panes after dark), laid over the shell with the light: `drawRoomLight` in `farm-draw.ts`
    window        window-wall 320x64 (the glass, cut from the shell) and window-wall-night
    standing      pot-shelf 64x48, stone-trough 48x40, tool-hooks 32x40, fern-pots 32x40, house-lamp 16x48,
                  door-lamp 16x40, each on a solid cell
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("htent_n7a", os.path.join(HERE, "..", "tent", "hand_tent.py"))
ht = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ht)
px, I, O, R, OB, new, egg, rows, disc, near = (ht.px, ht.I, ht.O, ht.R, ht.OB, ht.new, ht.egg, ht.rows, ht.disc, ht.near)
K, SI, AM, GD, SD, CR, WO, LW, SG, timber = ht.K, ht.SI, ht.AM, ht.GD, ht.SD, ht.CR, ht.WO, ht.LW, ht.SG, ht.timber


def ramp(name):
    return lambda s: I(name, s)


AZ, GL, PO, MO, LF, RF, FN, WA = (ramp(n) for n in ("azure", "glass", "post", "moss", "leaf", "roof", "needle", "water"))
VOID = I("void", 0)
W, OVER, H = 320, 64, 288
FULL = OVER + H
F0, F1 = OVER + 16, OVER + 272  # the floor's first row and the row under its last
BED = (64, OVER + 64, 255, OVER + 223)  # x0, y0, x1, y1 of the soil (the map's `soil` layer)
EAVE = 40


def gable(x):
    return 8 + .2 * abs(x - 159.5)


# ---------------------------------------------------------------- the floor
# course heights of the flags from the back, and the slab widths of each, laid by hand so no joint runs on
COURSES = [(19, (37, 26, 44, 31, 22, 40, 28, 35, 25)), (23, (22, 41, 29, 36, 45, 24, 33, 27, 31)),
           (17, (45, 27, 34, 21, 39, 30, 25, 42, 25)), (24, (30, 35, 24, 43, 28, 37, 22, 40, 29)),
           (20, (40, 23, 38, 29, 33, 25, 44, 26, 30)), (22, (25, 34, 42, 24, 30, 41, 28, 23, 41)),
           (18, (36, 29, 23, 40, 26, 35, 31, 43, 25)), (25, (28, 39, 30, 26, 44, 22, 37, 25, 37)),
           (19, (43, 24, 36, 33, 21, 42, 27, 34, 28)), (21, (24, 37, 28, 45, 29, 32, 23, 39, 31)),
           (24, (38, 27, 41, 22, 35, 28, 40, 30, 27)), (24, (31, 42, 25, 34, 27, 39, 24, 36, 30))]
WARM = {(0, 3), (3, 8), (6, 0), (9, 7), (10, 6), (2, 0)}


def flags(a):
    y = F0
    for r, (h, ws) in enumerate(COURSES):
        x = 16
        for c, w in enumerate(ws):
            x1, y1 = min(x + w, 304), min(y + h, F1)
            base = WO(3) if (r, c) in WARM else K(3)
            a[y:y1, x:x1] = base
            a[y1 - 1, x:x1] = a[y:y1, x1 - 1] = K(2)
            a[y, x + 1:x1 - 3] = LW(3)  # the worn, lit edge
            a[y + 1:y1 - 4, x] = LW(3)
            a[y1 - 2, x1 - 2] = K(2)
            x = x1
        y += h
    # cracks and chips, each placed
    for pts in (((30, 100), (33, 101), (35, 104), (39, 105)), ((282, 120), (279, 123), (279, 127)), ((24, 212), (28, 213), (30, 216)),
                ((288, 236), (291, 239), (296, 240)), ((112, 314), (116, 312), (121, 313)), ((236, 100), (240, 98), (245, 99)),
                ((210, 322), (214, 325), (220, 325)), ((40, 268), (43, 271), (43, 275))):
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            n = max(abs(xb - xa), abs(yb - ya))
            for i in range(n + 1):
                a[round(ya + (yb - ya) * i / n), round(xa + (xb - xa) * i / n)] = K(2)


BRICK = "abacabbacaabcababbacabcaabacbabca"


def bricks(a, x0, y0, x1, y1, seed=0):
    """A walk of worn bricks in running bond, tones read off a hand list."""
    tone = {"a": I("bark", 4), "b": CR(1), "c": RF(3)}
    k = seed
    for r, y in enumerate(range(y0, y1 + 1, 5)):
        x = x0 - (5 if r % 2 else 0)
        while x <= x1:
            c = tone[BRICK[(k * 7 + r * 3) % 33]]
            for yy in range(y, min(y + 5, y1 + 1)):
                for xx in range(max(x, x0), min(x + 10, x1 + 1)):
                    joint = yy == y + 4 or xx == x + 9
                    a[yy, xx] = WO(2) if joint else c
            if y + 4 <= y1 and k % 4 == 0 and x >= x0 and x + 5 <= x1:  # some are worn pale at the top edge
                a[y, x + 1:x + 6] = I("bark", 5)
            x += 10
            k += 1


def kerb(a):
    """The stone edge of the bed: long blocks, their inner lip dark against the soil."""
    x0, y0, x1, y1 = BED
    R(a, x0 - 7, y0 - 7, x1 + 7, y1 + 7, K(1))
    lens = (31, 24, 37, 28, 22, 34, 26, 39, 23, 30, 27, 35)

    def block(xa, ya, xb, yb):
        R(a, xa, ya, xb, yb, K(3))
        a[ya, xa:xb + 1] = K(4)
        a[ya:yb + 1, xa] = K(4)
        a[yb, xa + 1:xb + 1] = K(2)
    for yk, k in ((y0 - 6, 0), (y1 + 2, 5)):
        x = x0 - 6
        while x <= x1 + 6:
            n = lens[k % 12]
            e = min(x + n - 2, x1 + 6)
            if x1 + 6 - e < 9:
                e = x1 + 6
            block(x, yk, e, yk + 4)
            x, k = e + 2, k + 1
    for xk, k in ((x0 - 6, 3), (x1 + 2, 8)):
        y = y0
        while y <= y1:
            n = lens[k % 12] - 4
            e = min(y + n - 2, y1)
            if y1 - e < 9:
                e = y1
            block(xk, y, xk + 4, e)
            y, k = e + 2, k + 1


def soil(a):
    """Loam, darker than a dug dry tile and lighter than a wet one: clods and crumbs, each placed."""
    x0, y0, x1, y1 = BED
    R(a, x0, y0, x1, y1, PO(2))
    clods = [["..11..", ".1221.", "122220", ".0000."], [".111.", "12220", "000.."], ["..111...", "11222211", "02222220", ".000000."],
             [".11..", "1221.", "02221", "..00."]]
    tone = {"1": CR(1), "2": I("timber", 2), "0": PO(1)}
    for i, (x, y) in enumerate(((78, 150), (103, 138), (131, 152), (165, 140), (187, 160), (226, 146), (243, 163), (70, 186), (108, 181),
                                (136, 200), (160, 178), (204, 194), (234, 199), (88, 216), (122, 220), (176, 214), (216, 221), (76, 262),
                                (104, 247), (150, 240), (182, 252), (232, 246), (92, 272), (124, 268), (158, 279), (198, 274), (228, 268),
                                (246, 240), (68, 232), (212, 164))):
        for j, r in enumerate(clods[(i * 3 + i // 4) % 4]):
            for k, c in enumerate(r):
                if c != ".":
                    a[y + j, x + k] = tone[c]
    for i, (x, y) in enumerate(((74, 137), (112, 141), (146, 135), (196, 151), (240, 139), (82, 171), (140, 165), (180, 174),
                                (218, 183), (99, 205), (150, 211), (246, 214), (72, 246), (120, 236), (196, 233), (92, 256),
                                (142, 262), (214, 266), (166, 258), (246, 280), (76, 280), (170, 192), (228, 224), (118, 158),
                                (212, 134), (132, 283), (200, 250), (68, 200))):
        a[y, x:x + 4] = CR(1)
        a[y + 1, x:x + 5] = PO(1)
        if i % 3 == 0:
            a[y - 2, x + 5:x + 8] = CR(1)
            a[y - 1, x + 5:x + 8] = PO(1)
    for y, n in ((y0, 3), (y1 - 0, 1)):  # the kerb's shade
        a[y:y + n, x0:x1 + 1] = PO(0)
    a[y0:y1 + 1, x0:x0 + 2] = PO(0)
    a[y0:y1 + 1, x1] = PO(1)


def grate(a, x0, y0, n):
    """An iron grille let into the floor over the old water channel."""
    R(a, x0, y0, x0 + 11, y0 + n, K(1))
    R(a, x0 + 1, y0 + 1, x0 + 10, y0 + n - 1, SI(2))
    a[y0 + 1, x0 + 1:x0 + 11] = SI(3)
    a[y0 + 1:y0 + n, x0 + 1] = SI(3)
    for y in range(y0 + 3, y0 + n - 2, 4):
        R(a, x0 + 3, y, x0 + 8, y + 1, SI(0))
        a[y + 2, x0 + 3:x0 + 9] = SI(3)


SUN = {K(3): WO(4), WO(3): WO(4), LW(3): WO(5), K(4): LW(5), K(2): WO(3), I("bark", 4): I("bark", 5), CR(1): I("bark", 5), RF(3): I("roof", 4),
       WO(2): CR(1), I("bark", 5): I("bark", 6), PO(2): CR(1), I("timber", 2): CR(1), PO(1): PO(2)}
SUN[PO(2)] = I("timber", 2)  # on the bare soil only half a step, so a light never looks like a dug square


def sun(a):
    """Day through the roof: slanting lights cut by the glazing bars, one colour step up, broad falls set by hand."""
    yy, xx = np.mgrid[:FULL, :W]
    u, v = xx - .45 * (yy - F0), yy
    for u0, v0, lights, n in ((20, 88, (17, 17, 17), 76), (196, 84, (18, 18, 18, 18), 58), (-62, 226, (17, 17), 78),
                              (128, 246, (18, 18, 18), 72), (72, 150, (17, 17, 17), 56)):
        x = u0
        for w in lights:
            m = (u >= x) & (u < x + w - 3) & (v >= v0) & (v < v0 + n) & ((v - v0) % 28 < 26)
            m &= (xx >= 19) & (xx < 301) & (yy >= F0 + 3) & (yy < F1 - 2)
            a[m] = np.vectorize(lambda c: SUN.get(c, c), otypes=[np.uint8])(a[m]) if m.any() else a[m]
            x += w


def moss(a):
    """Moss and small ferns in the joints, by the damp spots only."""
    for x, y, n in ((18, 82, 9), (17, 118, 4), (296, 84, 6), (292, 332, 9), (18, 329, 10), (54, 121, 5), (262, 295, 5), (298, 190, 4),
                    (17, 246, 4), (60, 296, 6)):
        a[y, x + 2:x + n - 1] = MO(2)  # a low cushion, thinning out along the joint
        a[y + 1, x:x + n] = MO(1)
        a[y + 1, x + 2:x + 2 + n // 3] = MO(2)
        a[y + 2, x + 1:x + n + 3] = MO(1)
        a[y + 3, x + 2:x + n // 2 + 2] = MO(0)


def old_stone(a):
    """The quiet old detail: a waystone of the kingdom's road, laid flat as a flag before the bed's back edge. A
    sprig with three leaves grows out of a road; feet have worn one side away."""
    x, y = 150, 91
    R(a, x, y, x + 21, y + 20, K(1))
    R(a, x + 1, y + 1, x + 20, y + 19, K(3))
    a[y + 1, x + 1:x + 21] = K(4)
    a[y + 1:y + 20, x + 1] = K(4)
    pic = ["......22......", ".....2332.....", ".22..2332.....", "2332.2332..2..", "23332.22.233..", ".2333222.333..", "..222.22.33...",
           "......22......", "......22......", "222222222222..", "..............", "2222222.22222."]
    for j, r in enumerate(pic):
        for i, c in enumerate(r):
            if c != ".":
                a[y + 4 + j, x + 4 + i] = K(2) if c == "2" else WO(3)


# ---------------------------------------------------------------- the glass and its iron
BARS = [27, 49, 71, 93, 115, 138, 181, 204, 226, 248, 270, 292]
POSTS = (12, 71, 138, 181, 248, 307)


def sky(night):
    """What shows through the panes: haze and far hills, the same all year."""
    yy, xx = np.mgrid[:80, :W]
    d = np.hypot((xx - 96) / 2.3, yy - 10)
    if night:
        out = np.where(yy < 34, SI(0), AZ(0)).astype(np.uint8)
        out[(np.hypot((xx - 216) / 1.6, yy - 27) < 25)] = AZ(1)
        hills, near_ = I("shingle", 1), SI(0)
    else:
        out = np.where((d < 26) | (yy + 2 * np.sin(xx / 21.0) > 46), GL(3), AZ(4)).astype(np.uint8)
        hills, near_ = GL(2), GL(1)
    far = 53 - 5 * np.sin(xx / 37.0 + .6) - 2.5 * np.sin(xx / 15.0)
    low = 60 - 2.4 * np.sin(xx / 9.0 + 2) - 2 * np.sin(xx / 23.0)
    out[yy > far] = hills
    out[yy > low] = near_
    if night:
        for x, y in ((60, 30), (84, 45), (107, 24), (126, 34), (152, 19), (190, 22), (258, 44), (283, 40), (40, 46), (170, 46)):
            out[y, x] = AZ(4)
        disc(out, 216, 28, 5.2, 5.2, LW(6))
        disc(out, 218, 30, 2.4, 2, LW(4))
    return out


def glass(night=False):
    """The back wall over its stone base: 320x80, clear outside the gable."""
    a = new(W, 80)
    yy, xx = np.mgrid[:80, :W]
    g = gable(xx)
    inside = (xx >= 12) & (xx < 308) & (yy >= g)
    a[inside] = sky(night)[inside]
    if not night:  # a sheen here and there, long strokes leaning with the light
        for x, y, n in ((36, 58, 9), (60, 38, 6), (84, 57, 11), (104, 31, 8), (152, 57, 10), (149, 33, 7), (194, 58, 8), (216, 36, 9),
                        (240, 57, 10), (283, 58, 8), (262, 37, 5)):
            for i in range(n):
                a[y - i, x + i:x + i + 2] = I("linen", 4)
                if i < n - 3:
                    a[y - i, x + i + 4] = GL(3)
    iron, lit, dark = (SI(1), SI(2), SI(0)) if night else (SI(2), SI(3), SI(1))
    for x in BARS:  # thin glazing bars
        m = inside[:, x]
        a[m, x] = iron
        a[m, x + 1] = dark
    for x0, x1 in ((14, 138), (182, 306)):  # the purlin half way up the gable, following its slope
        for x in range(x0, x1):
            y = int(gable(x)) + 15
            if y < EAVE:
                a[y, x] = iron
    for x in POSTS:  # the posts
        t = int(np.ceil(gable(x)))
        R(a, x - 1, t, x + 2, 79, O)
        a[t:80, x] = lit
        a[t:80, x + 1] = iron
    # the arched fan, the twin of the one over the door
    cx, cy = 160, EAVE
    for r, c in ((20, O), (19, lit), (18, iron), (17, O)):
        m = (np.abs(np.hypot(xx + .5 - cx, yy - cy) - r) < .6) & (yy < cy)
        a[m] = c
    for ang in (30, 60, 90, 120, 150):
        for r in np.arange(6, 17, .5):
            x, y = cx - .5 + r * np.cos(np.radians(ang)), cy - r * np.sin(np.radians(ang))
            a[int(round(y)), int(round(x))] = iron
    m = (np.hypot(xx + .5 - cx, yy - cy) < 6) & (yy < cy)
    a[m] = iron
    a[m & (np.hypot(xx + 1.5 - cx, yy + 1 - cy) < 4)] = lit
    # the eaves beam with its rivets
    R(a, 11, EAVE, 308, EAVE + 5, O)
    R(a, 12, EAVE + 1, 307, EAVE + 1, SI(4) if not night else lit)
    R(a, 12, EAVE + 2, 307, EAVE + 3, lit)
    R(a, 12, EAVE + 4, 307, EAVE + 4, iron)
    for x in (27, 49, 93, 115, 159, 204, 226, 270, 292):
        a[EAVE + 2:EAVE + 4, x:x + 2] = dark
    for x in range(9, 311):  # the rafters of the gable
        y = int(round(gable(x)))
        for j, c in enumerate((O, SI(4) if (x < 160 and not night) else lit, lit if x < 160 else iron, iron, O)):
            a[y - 2 + j, x] = c
    hf = ["...O...", "..OaO..", ".OabcO.", "OabbccO", ".ObbcO.", "..ObO..", ".OabcO."]  # a leaf bud in iron on the ridge
    for j, r in enumerate(hf):
        for i, c in enumerate(r):
            if c != ".":
                a[1 + j, 156 + i] = {"O": O, "a": SI(4), "b": lit, "c": iron}[c]
    return a


def base_stones(a):
    """Two courses and a coping under the glass; `a` is the full picture."""
    y = 62
    R(a, 12, y, 307, 79, K(1))
    R(a, 9, y - 1, 310, y + 3, O)
    R(a, 10, y, 309, y + 1, LW(4))
    R(a, 10, y + 2, 309, y + 2, K(3))
    for x in (43, 88, 127, 171, 209, 260, 289):
        a[y:y + 3, x] = K(2)
    widths = (21, 16, 26, 18, 23, 14, 28, 19, 24, 17, 22, 15, 27, 20)
    tones = (3, 3, 2, 3, 3, 3, 2, 3, 3, 2, 3, 3, 3, 2)
    for yk, h, k, x in ((66, 6, 0, 12), (73, 6, 6, 4)):
        while x < 308:
            n = widths[k % 14]
            xa, xb = max(x, 12), min(x + n - 2, 307)
            if xb > xa:
                t = tones[k % 14]
                R(a, xa, yk, xb, yk + h - 1, K(t))
                a[yk, xa:xb] = K(t + 1) if t == 3 else K(3)
                a[yk + h - 1, xa + 1:xb + 1] = K(t - 1)
                if k % 5 == 2 and xb - xa > 12:  # a dressed face, chipped
                    a[yk + 2, xa + 4:xa + 8] = K(t - 1)
                    a[yk + 3, xa + 9:xa + 11] = K(t - 1)
            x, k = x + n, k + 1
    for x, n in ((22, 6), (120, 5), (241, 7), (300, 5)):
        a[77:79, x:x + n] = MO(1)
        a[77, x + 1:x + n - 1] = MO(2)
    a[79, 12:308] = O


PANE = {"g": GL(3), "b": AZ(4), "h": GL(2), "s": I("linen", 4)}
DARK = {"g": AZ(0), "b": SI(0), "h": AZ(1), "s": AZ(1)}
# five looks of a pane five deep, read across and repeated along it: haze, sky, a sheen that leans with the light
LOOKS = ["ggggggggggggggggbbbbbbbbbbbbbbggggggggggg", "gggggssgggggggggggggggggggggggggggggggggg", "bbbbbbbbbbbbbbgggggggggggggggggssgggggggg",
         "gggggggggghhhhhhhhhhhhhhhhggggggggggggggg", "ggggggggbbbbbbbbbbbbbbbbbbbbbbbbggggggggg"]


def pane(n, k, night):
    """A strip of glass `n` long and 5 deep; its marks shift a pixel a row, so they lean."""
    look = LOOKS[k % 5]
    return np.array([[(DARK if night else PANE)[look[(i + j) % 41]] for i in range(n)] for j in range(5)], np.uint8)


def sides(a, night=False):
    """The walls to the left, the right and the front, seen from above: the coping of the low stone base, then the glass
    that stands on it in its iron, up to the eaves rail. The ribs are bolted through to the coping."""
    lens = (29, 38, 24, 33, 41, 27, 35, 22, 39, 30)
    bars = (21, 26, 19, 24, 22, 27, 20, 25, 23, 18)
    y0, y1 = 73, F1 + 11
    for x0, k in ((5, 0), (304, 4)):
        R(a, x0 - 1, 72, x0 + 11, y1, O)
        left = x0 < 100
        rail, gl, sill, cop = (x0, x0 + 2, x0 + 7, x0 + 8) if left else (x0 + 9, x0 + 4, x0 + 3, x0)
        a[y0:y1, rail], a[y0:y1, rail + 1] = SI(3), SI(1)
        y, j = y0, k
        while y < y1:
            e = min(y + bars[j % 10], y1)
            p = pane(e - y, j, night).T
            a[y:e, gl:gl + 5] = p if left else p[:, ::-1]
            a[e - 1, gl:gl + 5] = SI(2)
            y, j = e, j + 1
        a[y0:y1, sill] = SI(2)
        R(a, cop, y0, cop + 2, y1 - 1, K(3))
        a[y0:y1, cop] = K(4)
        a[y0:y1, cop + 2] = K(2)
        y = y0
        while y < y1 - 1:
            y += lens[k % 10]
            if y < y1 - 6:
                a[y, cop:cop + 3] = K(1)
                a[y + 1, cop:cop + 3] = K(4)
            k += 1
        for yb in (112, 176, 240, 304):
            R(a, x0 - 1, yb, x0 + 11, yb + 6, O)
            R(a, x0, yb + 1, x0 + 10, yb + 5, SI(2))
            a[yb + 1, x0:x0 + 11] = SI(4)
            a[yb + 5, x0:x0 + 11] = SI(1)
            a[yb + 3, x0 + 2] = a[yb + 3, x0 + 8] = SI(0)
    for xa, xb, k in ((4, 143, 2), (160, 315, 7)):  # the front
        R(a, xa, F1, xb, F1 + 11, O)
        R(a, xa + 1, F1 + 1, xb - 1, F1 + 3, K(3))
        a[F1 + 1, xa + 1:xb] = K(4)
        a[F1 + 3, xa + 1:xb] = K(2)
        a[F1 + 4, xa + 1:xb] = SI(2)
        a[F1 + 10, xa + 1:xb] = SI(3)
        x, j = xa + 1, k
        while x < xb:
            e = min(x + bars[j % 10] + 2, xb)
            a[F1 + 5:F1 + 10, x:e] = pane(e - x, j + 1, night)
            a[F1 + 5:F1 + 10, e - 1] = SI(2)
            x, j = e, j + 1
        x = xa + 1
        while x < xb:
            x += lens[k % 10]
            if x < xb - 6:
                a[F1 + 1:F1 + 4, x] = K(1)
                a[F1 + 1:F1 + 4, x + 1] = K(4)
            k += 1
        for x in ((60, 104) if xa < 100 else (212, 260)):
            R(a, x, F1, x + 6, F1 + 11, O)
            R(a, x + 1, F1 + 1, x + 5, F1 + 10, SI(2))
            a[F1 + 1, x + 1:x + 6] = SI(4)
            a[F1 + 1:F1 + 11, x + 1] = SI(3)
    for x, y in ((4, F1 + 11), (315, F1 + 11)):
        a[y, x] = VOID
    # the way out: jambs, a worn sill, the step beyond
    R(a, 139, F1 - 1, 143, FULL - 1, O)
    R(a, 160, F1 - 1, 164, FULL - 1, O)
    a[F1:FULL, 140:143] = SI(2)
    a[F1:FULL, 140] = SI(4)
    a[F1:FULL, 161:164] = SI(2)
    a[F1:FULL, 161] = SI(3)
    R(a, 144, F1, 159, FULL - 1, K(3))
    a[F1, 144:160] = LW(5)
    a[F1 + 1, 144:160] = LW(4)
    a[F1 + 7, 144:160] = O
    a[F1 + 8, 144:160] = K(4)
    a[F1 + 3, 148:155] = K(2)
    a[FULL - 1, 144:160] = K(1)


def full(day=False, night=False):
    a = new(W, FULL)
    a[:] = VOID
    flags(a)
    x0, y0, x1, y1 = BED
    bricks(a, x0 - 21, y0 - 21, x1 + 21, y0 - 8, 0)  # the walk round the bed
    bricks(a, x0 - 21, y1 + 8, x1 + 21, y1 + 21, 11)
    bricks(a, x0 - 21, y0 - 7, x0 - 8, y1 + 7, 5)
    bricks(a, x1 + 8, y0 - 7, x1 + 21, y1 + 7, 17)
    bricks(a, 136, y1 + 22, 167, F1 - 1, 23)  # and to the door
    for xa, ya, xb, yb in ((x0 - 22, y0 - 22, x1 + 22, y0 - 22), (x0 - 22, y1 + 22, 135, y1 + 22), (168, y1 + 22, x1 + 22, y1 + 22),
                           (x0 - 22, y0 - 22, x0 - 22, y1 + 22), (x1 + 22, y0 - 22, x1 + 22, y1 + 22), (135, y1 + 22, 135, F1 - 1),
                           (168, y1 + 22, 168, F1 - 1)):
        R(a, xa, ya, xb, yb, K(2))
    kerb(a)
    soil(a)
    old_stone(a)
    for x, y, n in ((23, 144, 46), (23, 232, 50), (285, 132, 50), (285, 222, 46)):
        grate(a, x, y, n)
    moss(a)
    if day:
        sun(a)
    a[F0:F0 + 2, 16:304] = K(2)  # the walls' shade
    a[F0:F1, 16:18] = K(2)
    g = glass()
    a[:80][g > 0] = g[g > 0]
    base_stones(a)
    sides(a, night)
    return a


_full = {}


def whole(**kw):
    k = tuple(kw)
    if k not in _full:
        _full[k] = full(**kw)
    return _full[k]


def change(**kw):
    """Only what the day or the night changes on the shell, clear elsewhere."""
    lit = whole(**kw)
    return np.where(lit != whole(), lit, 0)[OVER:]


def window(night=False):
    """The glass by itself, from the ridge to the coping, with the iron before it."""
    return glass(night)[:64] * (np.arange(64)[:, None] < 61)


def pot(a, x, y, w, h, tone=2):
    """A clay pot: a rolled rim, a body that narrows."""
    R(a, x, y, x + w - 1, y + 3, O)
    R(a, x + 1, y + 1, x + w - 2, y + 2, AM(tone))
    a[y + 1, x + 1:x + w // 2] = AM(tone + 1)
    for j in range(h - 3):
        i = 1 + (j * 2) // max(h - 3, 1)
        a[y + 3 + j, x + i:x + w - i] = O
        if j < h - 4:
            a[y + 3 + j, x + i + 1:x + w - i - 1] = AM(tone)
            a[y + 3 + j, x + i + 1:x + i + 3] = AM(tone + 1)
            a[y + 3 + j, x + w - i - 2] = AM(tone - 1)


def sprout(a, x, y, pic):
    """A seedling leaf by leaf: d stem and shade, m leaf, l its lit tip."""
    for j, r in enumerate(pic):
        for i, c in enumerate(r):
            if c != ".":
                a[y + j, x + i] = {"d": LF(2), "m": LF(3), "l": LF(5)}[c]


# ---------------------------------------------------------------- pot-shelf 64x48
def pot_shelf():
    """An iron staging of two shelves on the back wall: old clay pots in stacks, two seedlings, a riddle, a clay jug."""
    a = new(64, 48)
    for x in (2, 30, 58):  # the legs
        R(a, x, 12, x + 3, 47, O)
        a[13:47, x + 1], a[13:47, x + 2] = SI(3), SI(1)
    for y in (17, 34):  # oak boards on them
        R(a, 0, y, 63, y + 4, O)
        a[y + 1, 1:63], a[y + 2, 1:63], a[y + 3, 1:63] = SD(6), SD(4), SD(3)
        a[y + 1:y + 4, 24] = a[y + 1:y + 4, 45] = SD(2)
    pot(a, 4, 8, 10, 9)
    sprout(a, 4, 0, ["....l.....", "...lm..ll.", ".ll.m.lm..", ".mmlm.m...", "...mdmd...", "....dm....", "....d.....", "....d....."])
    for j in range(3):  # a stack of three, rims showing
        pot(a, 18, 11 - 3 * j, 10, 6 if j == 0 else 4)
    OB(a, 34, 7, 45, 16, SD, 4)  # a seed box, labels standing in it
    for x, c in ((36, LW(6)), (40, LW(5)), (43, LW(6))):
        R(a, x - 1, 3, x + 1, 8, O)
        a[4:8, x] = c
    a[11, 36:44] = SD(3)
    pot(a, 50, 9, 9, 8, 1)
    sprout(a, 50, 3, ["..ll.....", ".lm..ll..", "..md.ml..", "...dmd...", "...dd....", "....d...."])
    # the lower shelf: a wide pan, a jug, pots lying on their sides
    R(a, 5, 27, 20, 33, O)
    R(a, 6, 28, 19, 29, AM(3))
    R(a, 7, 30, 18, 32, AM(2))
    a[30:33, 16:19] = AM(1)
    a[28, 14:20] = AM(2)
    egg(a, 38.5, 28.5, 5.6, 5.6, CR, 2)
    R(a, 36, 21, 41, 24, O)
    R(a, 37, 22, 40, 24, CR(2))
    a[22, 37:39] = CR(3)
    a[24:27, 44] = a[23, 41:44] = O
    for x in (49, 23):
        w = 9 if x == 49 else 6
        R(a, x, 27, x + w - 1, 33, O)
        R(a, x + 1, 28, x + w - 2, 32, AM(2))
        a[28, x + 1:x + w - 1] = AM(3)
        R(a, x + 2, 29, x + 4, 31, AM(0))
    # sacks of leaf mould and a trug on the ground
    egg(a, 13, 42.5, 8, 5.5, WO, 3)
    a[39, 9:13] = WO(5)
    R(a, 12, 36, 14, 38, WO(2))
    R(a, 35, 41, 54, 47, O)
    R(a, 36, 42, 53, 46, SD(4))
    a[42, 36:54], a[46, 36:54] = SD(6), SD(3)
    a[42:47, 42] = a[42:47, 48] = SD(2)
    return a


# ---------------------------------------------------------------- stone-trough 48x40
def stone_trough():
    """The kingdom's stone trough, a bronze spout over it that still runs, a dipping can on the rim."""
    a = new(48, 40)
    OB(a, 15, 3, 32, 22, K, 3)  # the back stone, arched
    a[3, 15:18] = a[3, 30:33] = a[4, 15] = a[4, 32] = 0
    a[4, 16:18] = a[4, 30:32] = O
    a[5, 16] = a[5, 31] = O
    a[7, 19:29] = K(2)
    a[8, 19:29] = K(4)
    R(a, 21, 10, 26, 13, O)  # the spout
    R(a, 22, 11, 25, 12, GD(2))
    a[11, 22:24] = GD(3)
    R(a, 22, 13, 25, 15, O)
    a[14, 23:25] = GD(1)
    a[16:22, 23], a[16:22, 24] = WA(7), WA(6)
    R(a, 0, 20, 47, 39, O)  # the trough
    R(a, 1, 21, 46, 25, K(4))
    R(a, 4, 22, 43, 25, O)
    R(a, 5, 23, 42, 25, WA(4))
    a[23, 5:43] = WA(3)
    a[24, 8:16] = a[25, 28:38] = WA(6)
    a[23, 20:28] = WA(6)
    a[24, 21:27] = WA(7)
    R(a, 1, 26, 46, 38, K(3))
    a[26, 1:47] = LW(4)
    a[27, 1:47] = K(4)
    a[27:38, 1] = K(4)
    R(a, 1, 37, 46, 38, K(2))
    a[28:39, 46] = K(2)
    R(a, 15, 29, 32, 35, K(2))  # a sunk panel, a leaf in it
    R(a, 16, 30, 32, 35, K(3))
    for j, r in enumerate(("......1.....", "11...111..11", ".111.111.111", "..1111.111..", ".....11.....")):  # the same three leaves
        for i, c in enumerate(r):
            if c == "1":
                a[30 + j, 18 + i] = K(1)
    for x, y, n in ((3, 34, 6), (4, 35, 8), (38, 36, 7), (40, 35, 4)):  # damp moss
        a[y, x:x + n] = MO(1)
    a[33, 4:7] = a[34, 41:43] = MO(2)
    R(a, 35, 12, 44, 21, O)  # the can
    R(a, 36, 13, 43, 20, SI(3))
    a[13:21, 36:38], a[13:21, 42:44], a[13, 36:44] = SI(4), SI(2), SI(4)
    a[16, 36:44] = SI(2)
    a[8, 37:43] = O
    a[9:12, 36] = a[9:12, 43] = O
    return a


# ---------------------------------------------------------------- tool-hooks 32x40
def tool_hooks():
    """An iron rail bolted to a glazing bar: a rake, a hoe with a worn haft, a hank of twine."""
    a = new(32, 40)
    R(a, 0, 2, 31, 5, O)
    a[3, 1:31], a[4, 1:31] = SI(4), SI(2)
    for x in (4, 13):  # hafts
        R(a, x, 4, x + 3, 38, O)
        a[5:38, x + 1], a[5:38, x + 2] = SD(6), SD(4)
        a[2:5, x + 1:x + 3] = SI(3)
    R(a, 0, 29, 11, 32, O)  # the rake's head
    a[30, 1:11], a[31, 1:11] = SI(4), SI(2)
    for x in (1, 4, 7, 10):
        a[33:37, x] = SI(3)
        a[33:38, x + 1] = O
        a[37, x] = O
    for j, (x0, x1) in enumerate(((13, 16), (13, 17), (13, 20), (14, 22), (14, 22), (14, 22), (15, 21))):  # the hoe, its blade to the right
        R(a, x0, 30 + j, x1, 30 + j, O)
        if 0 < j < 6:
            a[30 + j, x0 + 1:x1] = SI(3) if j < 5 else SI(5)
    a[31, 14:17] = a[32, 14:19] = SI(4)
    egg(a, 25.5, 13.5, 5.4, 7.2, SD, 5)  # the twine, hung as a hank
    egg(a, 25.5, 13.5, 2.8, 4.4, SD, 2)
    a[8, 22:29] = a[18, 22:29] = SD(7)
    R(a, 24, 4, 26, 7, O)
    a[5:8, 25] = SI(3)
    return a


# ---------------------------------------------------------------- fern-pots 32x40
def fern_pots():
    """A stone urn of hart's tongue with a small pot beside it."""
    a = new(32, 40)

    def blade(x, y, x1, y1, bend, tones):
        n = max(abs(x1 - x), abs(y1 - y)) * 2
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append((x + (x1 - x) * t, y + (y1 - y) * t - bend * np.sin(np.pi * t), t))
        for r, c in ((2.4, O), (1.5, tones[1])):
            for cx, cy, t in pts:
                rr = r * (1 - .45 * t)
                for yy in range(int(cy - 3), int(cy + 4)):
                    for xx in range(int(cx - 3), int(cx + 4)):
                        if 0 <= xx < 32 and 0 <= yy < 40 and np.hypot(xx - cx, yy - cy) <= rr:
                            a[yy, xx] = c
        for cx, cy, t in pts:
            if .1 < t < .85:
                a[int(cy - .4), int(cx - .2)] = tones[2]
    G, D = (LF(2), LF(3), LF(5)), (LF(1), LF(2), LF(3))
    blade(11, 23, 13, 3, 0, D)
    blade(10, 23, 5, 6, 2, G)
    blade(13, 23, 20, 7, 2, G)
    blade(9, 24, 1, 15, 5, G)
    blade(14, 24, 23, 17, 5, G)
    blade(12, 24, 12, 11, 0, G)
    rows(a, 22, [(4, 19), (3, 20), (3, 20), (5, 18), (6, 17), (6, 17), (6, 17), (7, 16), (7, 16), (8, 15), (9, 14), (9, 14), (8, 15), (6, 17),
                 (5, 18), (5, 18), (5, 18)], K, 3)
    a[23, 5:19] = LW(5)
    a[27, 8:15] = K(2)
    pot(a, 21, 28, 10, 11)
    sprout(a, 21, 20, [".ll...l...", ".mml.lm...", "..md.m.ll.", "...dmdmm..", "...mdd....", "..m.dm....", "....d.....", "....d....."])
    return a


# ---------------------------------------------------------------- the two lamps
def lantern(a, x, y):
    """A six sided iron lantern, 11 wide and 15 tall, lit."""
    for j, r in enumerate((".....O.....", "....OaO....", "...OabbO...", "..OabbbbO..", ".OOOOOOOOO.", ".OyyOyyOgO.", ".OywOwyOgO.",
                           ".OywOwyOyO.", ".OywOwyOgO.", ".OyyOyyOgO.", ".OyyOyyOgO.", ".OOOOOOOOO.", "..OabbbbO..", "...OOOOO...")):
        for i, c in enumerate(r):
            if c != ".":
                a[y + j, x + i] = {"O": O, "a": SI(4), "b": SI(2), "y": GD(3), "w": LW(6), "g": GD(2)}[c]


def house_lamp():
    """Hung on a chain from the eaves beam."""
    a = new(16, 48)
    R(a, 5, 0, 9, 2, O)
    a[1, 6:9] = SI(3)
    for y in range(3, 17, 4):  # links
        a[y:y + 3, 6] = a[y:y + 3, 8] = SI(1)
        a[y, 7] = SI(3)
        a[y + 3, 7] = SI(1)
    lantern(a, 2, 18)
    return a


def door_lamp():
    """On an iron post by the way out, its foot on the coping."""
    a = new(16, 40)
    lantern(a, 2, 1)
    R(a, 6, 14, 9, 36, O)
    a[15:36, 7], a[15:36, 8] = SI(3), SI(1)
    R(a, 4, 19, 11, 21, O)
    a[20, 5:11] = SI(3)
    R(a, 3, 34, 12, 38, O)
    R(a, 4, 35, 11, 37, SI(2))
    a[35, 4:12] = SI(4)
    return a


PIECES = {"pot-shelf": pot_shelf, "stone-trough": stone_trough, "tool-hooks": tool_hooks, "fern-pots": fern_pots,
          "house-lamp": house_lamp, "door-lamp": door_lamp}
SHELL = {"glass-shell": lambda: whole()[OVER:], "glass-shell-over": lambda: whole()[:OVER],
         "glass-shell-day": lambda: change(day=True), "glass-shell-night": lambda: change(night=True), "window-wall": window,
         "window-wall-night": lambda: window(True)}
NAMES = [*SHELL, *PIECES]


def load():
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


if __name__ == "__main__":
    for n in sys.argv[1:] or NAMES:
        px.write_indexed({**SHELL, **PIECES}[n]().astype(np.uint8), os.path.join(HERE, n + ".png"))
        print("wrote", n + ".png")

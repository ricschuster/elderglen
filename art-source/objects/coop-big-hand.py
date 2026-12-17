#!/usr/bin/env python3
"""coop-big-hand: the F2h hand draw round on the big coop (note 137), reproducible.

Starts from the F2r pictures as committed (`F2R`, read with `git show`), so a rerun gives the
same result and the round is never applied twice. Every procedural texture is replaced with
marks placed one by one from the hand written lists below: no dither, no noise fills, no
generated streaks. Size 96 by 100, anchor (48, 99), footprint, door (x 17 to 31, rows 63 to
95), hatch and every F2b/F2r shape unchanged; the ridge capping, finial, verges, bargeboard,
flashing, fascia, egg flaps, window, vent and ramp are kept as F2r drew them.

  1. Shingle roof: each plane is laid in courses along the eave. COURSE lines (the shadow under
     the butt above) wander by hand (row, x) and break at LINE_GAPS; each course has hand
     placed joints (rows at the line; the joint runs down the fall line, parallel to the
     rake, shown as a two pixel tick) and one tone letter per shingle: warm oak, lit oak,
     weathered silver, old dark, newer. LIFT marks a few lifted shingles (a lit butt and a
     deeper shadow under it). The rim along the verges and the eave edge columns are kept.
  2. Lean-to roof: LEAN, a hand drawn grid of the back edge (unequal steps, one lifted butt,
     a lit rim along it) and the plane's courses, so it no longer reads as a fence.
  3. Plinth: two courses of unequal stones from hand width and tone lists (PLINTH), plus
     CHIPS; the stones under the ramp no longer repeat.
  4. Limewash, posts, door, yard: every limewash panel tone flattened to one base (the checker
     gone), then hand shade runs (SHADE) and daubs (DAUB); grain ticks on the posts and door
     planks (GRAIN); the yard strip from hand grids (YARD, WYARD) with straw and hen tracks.
  5. Winter: the eave courses show under a hand written ragged snow edge per row (EL, ER),
     drips down the fall line (DRIPS), lumps stamped by hand (LUMPS), the lean-to's snow from
     a hand grid (WLEAN) over its hand drawn shingles.

Run from art-source/:  python3 objects/coop-big-hand.py
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

F2R = "a0e8392b"  # the commit holding the F2r review fix pictures
W, H = 96, 100


def f2r(name):
    raw = subprocess.run(["git", "show", f"{F2R}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(HERE, "..", "build", f"f2r-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path)


def c(ramp, s):
    return px.NAMES.index(f"{ramp} {s}")


def rs(img, x, y):
    if not (0 <= x < W and 0 <= y < H):
        return (None, -1)
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


# ================================================================= 1: shingle roof
# course lines: (from row, x); the left plane's courses run from the ridge (x 33) to the eave
# (x 1), the right plane's from the ridge (x 41) to the eave columns (x 72 on, kept)
LINES_L = [[(0, 33)], [(0, 29), (19, 30), (33, 29)], [(0, 25), (24, 24), (36, 25)],
           [(0, 20), (15, 21), (30, 20)], [(0, 16), (26, 15), (41, 16)],
           [(0, 12), (22, 11), (38, 12)], [(0, 7), (34, 8), (46, 7)], [(0, 4), (40, 3), (52, 4)],
           [(0, 1)]]
LINES_R = [[(0, 41)], [(0, 45), (20, 44), (36, 45)], [(0, 49), (28, 50)],
           [(0, 54), (18, 53), (40, 54)], [(0, 58), (32, 59)], [(0, 62), (24, 63), (44, 62)],
           [(0, 66), (40, 67)], [(0, 70)], [(0, 72)]]
# per course: joint rows (at the course line) and one tone per shingle, top first.
# left (lit): g lit oak, f warm oak, s weathered silver, d old dark, n newer
COURSES_L = [([9, 15, 20, 26], "gfsgf"), ([12, 17, 24, 29], "fgfsf"),
             ([14, 20, 25, 31, 36], "fsfgfd"), ([18, 23, 28, 35, 40], "gfdfsf"),
             ([26, 30, 37, 42, 46], "fsfgfd"), ([29, 34, 40, 45, 50], "dfsfgf"),
             ([33, 38, 44, 51, 54], "fsfnfd"), ([37, 43, 47, 53, 57], "fdfsfd")]
# right (shade): a shade oak, f warm oak, s weathered silver, d old dark, n newer
COURSES_R = [([8, 14, 19, 25], "fafsa"), ([13, 18, 24, 30], "afsaa"),
             ([15, 22, 27, 33, 38], "asafad"), ([20, 26, 31, 37, 42], "fasada"),
             ([24, 29, 36, 41, 46], "asafad"), ([28, 36, 40, 46, 51], "anasad"),
             ([33, 38, 45, 50, 55], "asadaf"), ([36, 42, 47, 53, 58], "adasad")]
LIFT_L = {(1, 1), (3, 3), (5, 4)}             # (course, shingle) lifted: lit butt, deep shadow
LIFT_R = {(2, 3), (4, 1), (6, 2)}
LINE_GAPS_L = {(2, 28), (2, 29), (4, 33), (5, 44), (3, 24), (6, 49)}   # (course, row) closed
LINE_GAPS_R = {(3, 30), (3, 31), (5, 40), (2, 20), (6, 52)}
TONE_L = {"g": ("bark", 6), "f": ("bark", 5), "s": ("timber", 3), "d": ("timber", 2),
          "n": ("siding", 5)}
TONE_R = {"a": ("timber", 2), "f": ("bark", 5), "s": ("timber", 3), "d": ("timber", 1),
          "n": ("siding", 4)}


def line_x(spec, y):
    return [x for (r, x) in spec if r <= y][-1]


def plane_masks(img):
    """The repainted shingle pixels per plane: oak, bark and newer siding shingles, not the
    rim along the verges (three pixels in front of the verge's siding), not the eave columns."""
    left = np.zeros((H, W), bool)
    right = np.zeros((H, W), bool)
    for y in range(0, 64):
        for x in range(2, 34):
            r, s = rs(img, x, y)
            ok = (r == "timber" and s >= 1) or r == "bark" or \
                 (r == "siding" and 3 <= x <= 6 and 44 <= y <= 50)
            rim = y >= 27 and any(rs(img, x + k, y)[0] == "siding" for k in (1, 2, 3))
            left[y, x] = ok and not rim
        for x in range(41, 72):
            r, s = rs(img, x, y)
            ok = (r == "timber" and s >= 1) or r == "bark" or \
                 (r == "siding" and 64 <= x <= 68 and 29 <= y <= 36)
            rim = y >= 27 and any(rs(img, x - k, y)[0] == "siding" for k in (1, 2, 3))
            right[y, x] = ok and not rim
    return left, right


def shingles(img, mask, lines, courses, tone, lift, gaps, side):
    """side -1: left plane (high side at larger x), +1: right plane."""
    def course_of(x, y):
        for k in range(len(courses)):
            a, b = line_x(lines[k], y), line_x(lines[k + 1], y)
            if (side < 0 and b < x <= a) or (side > 0 and a <= x < b):
                return k, a
        return None, None

    def shingle_of(k, a, x, y):
        u = y - abs(a - x)                          # joints run down the fall line
        joints, _ = courses[k]
        return sum(1 for j in joints if j <= u), u

    dark_line = ("timber", 2) if side < 0 else ("timber", 1)
    for y, x in zip(*np.nonzero(mask)):
        k, a = course_of(x, y)
        if k is None:
            continue
        joints, tones = courses[k]
        j, u = shingle_of(k, a, x, y)
        body = tone[tones[min(j, len(tones) - 1)]]
        out = body
        if x == a and (k, y) not in gaps:
            out = ("timber", 1) if body == ("timber", 2) else dark_line
        elif u in joints and 1 <= abs(a - x) <= 2:
            out = ("timber", 1) if body == ("timber", 2) else dark_line
        # a lifted shingle: its butt (the low side column) catches light
        b = line_x(lines[k + 1], y)
        if (k, j) in lift and x == (b + 1 if side < 0 else b - 1) and x != a:
            out = ("bark", 6) if side < 0 or body[0] == "bark" else ("bark", 5)
        img[y, x] = c(*out)
    # the deeper shadow under a lifted butt: the next course's line beside it
    for y, x in zip(*np.nonzero(mask)):
        k, a = course_of(x, y)
        if k is None or k == 0 or x != a:
            continue
        nx = x + (1 if side < 0 else -1)            # the course above, up the slope
        if not mask[y, nx]:
            continue
        j, _ = shingle_of(k - 1, line_x(lines[k - 1], y), nx, y)
        if (k - 1, j) in lift:
            img[y, x] = c("timber", 1)


# ================================================================= 2: lean-to roof
# x 77 to 95 from row 55; 0 1 2 3 timber steps, f g bark 5 and 6, " " open, "." kept
LEAN_X0, LEAN_Y0 = 77, 55
LEAN = [
    "000    0           ",
    "1gf0000g0          ",
    "1ffggfgfg00        ",
    "1ffff2fffgg00000   ",
    "122ff2ffff2gfggf000",
    "133332ff221222ffgg0",
    "133332ffff22221fff0",
    "133331fffg2ff2ffff0",
    ".......fff2fffff2f.",
    "........ff2ffff2f1.",
    "........fffff2fff2.",
    ".............ff2f2.",
]


def grid(img, x0, y0, rows, table, keep_ramps=None):
    for dy, row in enumerate(rows):
        assert len(row) == 19, (dy, row, len(row))
        for dx, ch in enumerate(row):
            x, y = x0 + dx, y0 + dy
            if ch == ".":
                continue
            if keep_ramps and rs(img, x, y)[0] in keep_ramps:
                continue
            img[y, x] = 0 if ch == " " else c(*table[ch])


LEAN_T = {"0": ("timber", 0), "1": ("timber", 1), "2": ("timber", 2), "3": ("timber", 3),
          "f": ("bark", 5), "g": ("bark", 6)}


# ================================================================= 3: plinth
# per course: rows (top, face, foot) and from a start x a hand list of (width, face tone);
# a stone: lit top (stone 4), its face, a shaded foot (stone 1); joints darker
PLINTH = [
    ((89, 90, 91), 3, [(5, 2), (7, 3)]),
    ((92, 93, 94), 3, [(3, 3), (6, 2), (3, 3)]),
    ((89, 90, 91), 34, [(4, 2), (6, 3), (5, 2), (8, 3), (3, 1), (7, 3), (5, 2), (9, 3), (4, 2),
                        (6, 3), (5, 2), (6, 3)]),
    ((92, 93, 94), 34, [(7, 3), (4, 2), (9, 3), (5, 2), (6, 3), (3, 2), (8, 3), (5, 1), (7, 2),
                        (6, 3), (2, 2)]),
]
CHIPS = [(40, 90, 4), (12, 93, 4), (71, 93, 4), (85, 90, 1), (63, 90, 4), (90, 93, 1),
         (47, 93, 4), (78, 90, 4), (5, 90, 4), (56, 93, 4)]


def plinth(img):
    for (yt, yf, yb), x, stones in PLINTH:
        for w, t in stones:
            for dx in range(w):
                xx = x + dx
                if xx > 94:
                    break
                joint = dx == w - 1
                for y, s in ((yt, 3 if joint else 4), (yf, 1 if joint else t),
                             (yb, 0 if joint else 1)):
                    if rs(img, xx, y)[0] == "stone":
                        img[y, xx] = c("stone", s)
            x += w
    for x, y, s in CHIPS:
        if rs(img, x, y)[0] == "stone":
            img[y, x] = c("stone", s)


# ================================================================= 4: limewash, oak, yard
def lime_base(x, y):
    return 4 if x >= 72 else 5                       # the lean-to wall sits in shade


# (x, y, length, step): vertical shade runs beside the posts and under the eaves
SHADE = [(7, 66, 6, 4), (7, 74, 4, 4), (8, 79, 3, 4), (7, 83, 4, 4), (34, 66, 5, 4),
         (34, 76, 4, 4), (35, 80, 2, 4), (34, 84, 3, 4), (48, 66, 21, 4), (49, 66, 7, 4),
         (49, 77, 4, 4), (49, 84, 3, 4), (50, 67, 4, 4), (50, 78, 2, 4), (74, 72, 5, 3),
         (85, 73, 3, 3), (62, 70, 3, 4)]
# (x, y, length, step): horizontal daubs
DAUB = [(10, 69, 2, 4), (12, 76, 1, 6), (9, 81, 3, 4), (11, 85, 2, 4), (13, 72, 2, 4),
        (38, 78, 3, 4), (41, 82, 2, 4), (37, 85, 2, 6), (42, 67, 1, 4), (63, 70, 2, 4),
        (65, 74, 1, 4), (62, 79, 2, 4), (66, 83, 1, 6), (64, 85, 2, 4), (61, 67, 1, 6),
        (55, 77, 1, 6), (57, 78, 1, 6), (20, 52, 3, 4), (28, 47, 2, 4), (45, 50, 3, 4),
        (52, 55, 2, 4), (31, 56, 3, 4), (40, 57, 2, 6), (24, 56, 2, 6), (48, 54, 1, 6),
        (16, 57, 2, 4), (36, 41, 2, 4), (58, 58, 2, 4), (12, 58, 2, 6), (27, 52, 1, 6),
        (76, 73, 2, 5), (80, 75, 1, 3), (87, 74, 2, 3), (89, 76, 1, 5), (79, 72, 1, 5)]
# (x, y, length, step): vertical grain ticks on oak (siding 3 only)
GRAIN = [(18, 70, 3, 2), (23, 76, 2, 2), (26, 84, 3, 2), (19, 90, 2, 2), (27, 72, 2, 2),
         (22, 86, 3, 2), (30, 66, 2, 2), (5, 70, 3, 2), (4, 80, 2, 2), (5, 88, 2, 4),
         (46, 66, 3, 2), (45, 81, 2, 2), (69, 72, 2, 2), (70, 82, 3, 2), (69, 66, 2, 4),
         (4, 74, 1, 4), (46, 84, 2, 4)]


def limewash(img):
    for y in range(30, 90):
        for x in range(W):
            r, s = rs(img, x, y)
            if r == "limewash" and s >= 3:
                img[y, x] = c("limewash", lime_base(x, y))
    for x, y0, n, st in SHADE:
        for y in range(y0, y0 + n):
            if rs(img, x, y)[0] == "limewash" and rs(img, x, y)[1] >= 3:
                img[y, x] = c("limewash", st)
    for x0, y, n, st in DAUB:
        for x in range(x0, x0 + n):
            if rs(img, x, y)[0] == "limewash" and rs(img, x, y)[1] >= 3:
                img[y, x] = c("limewash", st)
    for x, y0, n, st in GRAIN:
        for y in range(y0, y0 + n):
            if rs(img, x, y) == ("siding", 3):
                img[y, x] = c("siding", st)


# the yard strip, x 34 to 95, rows 96 to 99: 2 3 4 soil steps, h H straw (thatch 5, 6),
# " " open, "." kept (the ramp)
YARD = [
    "    3" + "22223222222232222223" + "." * 9 + "2223222222232222222232222232",
    "     " + "3443334h33343343Hh3343" + "." * 7 + "4433hH3343344443334h33344434",
    "      4    3343h4  3433" + "33 4" + " 43" + "." * 4 + "  4443  3   434443h3  433 4 ",
    " " * 17 + "34     h4 3    " + ".." + "            3433433    4    ",
]
# winter: lawn steps; tracks are small v marks in 3
WYARD = [
    "    4" + "44344444434444443444" + "." * 9 + "4443444444434444444434444434",
    "     " + "6663666666636666663666" + "." * 7 + "6636666663666666366666636666",
    "      6    6636666  6666" + "66 6" + " 6" + "." * 4 + "  6663  6   663666666  666 6",
    " " * 17 + "66     66 6    " + ".." + "            6666666    6    ",
]


def yard(img, rows, winter):
    for dy, row in enumerate(rows):
        assert len(row) == 62, (dy, len(row))
        for dx, ch in enumerate(row):
            x, y = 34 + dx, 96 + dy
            if ch == ".":
                continue
            r = rs(img, x, y)[0]
            if r not in (None, "soil", "thatch", "lawn"):
                continue
            if ch == " ":
                img[y, x] = 0
            elif winter:
                img[y, x] = c("lawn", int(ch))
            elif ch in "hH":
                img[y, x] = c("thatch", 5 if ch == "h" else 6)
            else:
                img[y, x] = c("soil", int(ch))


# hen tracks in the winter yard: (x, y) of a small v (two prints and the toe)
TRACKS = [(44, 97), (51, 98), (72, 97), (79, 98), (86, 97), (92, 98)]


def tracks(img):
    for x, y in TRACKS:
        for dx, dy in ((0, 0), (2, 0), (1, 1)):
            if rs(img, x + dx, y + dy)[0] == "lawn":
                img[y + dy, x + dx] = c("lawn", 2)


# ================================================================= 5: winter
# snow on the left plane for x >= EL[row], on the right for x <= ER[row]; rows not listed:
# all snow above, none below (hand written, ragged)
EL = {27: 10, 28: 9, 29: 10, 30: 8, 31: 9, 32: 7, 33: 10, 34: 8, 35: 9, 36: 11, 37: 8, 38: 9,
      39: 10, 40: 7, 41: 9, 42: 10, 43: 8, 44: 11, 45: 9, 46: 8, 47: 10, 48: 9, 49: 7, 50: 9,
      51: 8, 52: 6, 53: 8, 54: 7, 55: 6, 56: 7, 57: 5, 58: 6, 59: 5, 60: 4}
ER = {29: 64, 30: 63, 31: 65, 32: 62, 33: 64, 34: 63, 35: 61, 36: 64, 37: 62, 38: 65, 39: 63,
      40: 62, 41: 64, 42: 61, 43: 63, 44: 65, 45: 62, 46: 63, 47: 64, 48: 62, 49: 65, 50: 63,
      51: 66, 52: 64, 53: 65}
# drips down the fall line past the edge: (row, length)
DRIPS_L = [(33, 2), (39, 3), (44, 2), (50, 3), (56, 2)]
DRIPS_R = [(32, 2), (37, 3), (43, 2), (48, 3)]
# lump stamps: lawn steps, "." skip; painted over snow only
STAMP = {
    "A": [".7777.", "776667", "166661", "211112", ".2222."],
    "B": [".777.", "16661", "21112", ".222."],
    "RA": [".5555.", "554445", "144441", "011110", ".1111."],
    "RB": [".555.", "14441", "01110", ".111."],
}
LUMPS = [(27, 12, "B"), (20, 21, "A"), (12, 31, "B"), (24, 30, "A"), (15, 40, "A"),
         (9, 46, "B"), (46, 14, "RB"), (52, 22, "RA"), (60, 31, "RB"), (55, 38, "RA"),
         (61, 46, "RB")]
# the lean-to's snow over its shingles, x 77 to 95 from row 54: lawn steps, o outline,
# " " open, "." the shingles show
WLEAN_Y0 = 54
WLEAN = [
    "ooo                ",
    "777oooooo          ",
    "577776777oo        ",
    "56667666777ooooo   ",
    "4666676666667777ooo",
    "366656666566666777o",
    "155166515665666666.",
    ".11.551.1551566565.",
    "....11...11.155151.",
    ".............11.1..",
    "..66...............",
    "......6............",
    ".........676.......",
    "..............6....",
]


def winter_roof(wimg, summer, left, right):
    snow = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if left[y, x]:
                e = EL.get(y, 0 if y < 27 else 99)
                snow[y, x] = x >= e
            elif right[y, x]:
                e = ER.get(y, 99 if y < 29 else -1)
                snow[y, x] = x <= e
    for side, drips, mask in ((-1, DRIPS_L, left), (1, DRIPS_R, right)):
        for y0, n in drips:
            xs = [x for x in range(W) if snow[y0, x] and mask[y0, x]]
            if not xs:
                continue
            x0 = min(xs) if side < 0 else max(xs)
            for i in range(1, n + 1):
                x, y = x0 + side * i, y0 + i
                if mask[y, x]:
                    snow[y, x] = True
    plane = left | right
    for y, x in zip(*np.nonzero(plane)):
        if not snow[y, x]:
            wimg[y, x] = summer[y, x]
            continue
        lit = left[y, x]
        body = 6 if lit else 4
        if right[y, x] and x <= 42:
            body = 2 if x == 41 else 3              # the shadow under the ridge capping
        n4 = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        top = any(rs(wimg, nx, ny) == ("timber", 0) or rs(wimg, nx, ny)[0] is None
                  for nx, ny in ((x, y - 1), (x - 1 if lit else x + 1, y)))
        edge = any(0 <= ny < H and 0 <= nx < W and not snow[ny, nx] and
                   rs(summer, nx, ny)[0] in ("timber", "bark", "siding") and
                   rs(summer, nx, ny)[1] > 0 for nx, ny in n4)
        if edge:
            img_s = 5 if lit else 3
        elif top:
            img_s = 7 if lit else 5
        else:
            img_s = body
        wimg[y, x] = c("lawn", img_s)
    for x0, y0, k in LUMPS:
        for dy, row in enumerate(STAMP[k]):
            for dx, ch in enumerate(row):
                x, y = x0 + dx, y0 + dy
                if ch != "." and snow[y, x]:
                    wimg[y, x] = c("lawn", int(ch))


def winter_lean(wimg, summer):
    # the lean-to as the summer hand drew it, then its snow
    for dy in range(len(LEAN)):
        for dx in range(19):
            x, y = LEAN_X0 + dx, LEAN_Y0 + dy
            if LEAN[dy][dx] != ".":
                wimg[y, x] = summer[y, x]
    for dx in range(19):
        x = LEAN_X0 + dx
        first = next(dy for dy, row in enumerate(WLEAN) if row[dx] not in ". ")
        for y in range(48, WLEAN_Y0 + first):
            wimg[y, x] = 0
    for dy, row in enumerate(WLEAN):
        for dx, ch in enumerate(row):
            x, y = LEAN_X0 + dx, WLEAN_Y0 + dy
            if ch == ".":
                continue
            wimg[y, x] = 0 if ch == " " else c("timber", 0) if ch == "o" else c("lawn", int(ch))


def main():
    summer = f2r("coop-big.png")
    wint = f2r("coop-big-winter.png")
    left, right = plane_masks(summer)
    shingles(summer, left, LINES_L, COURSES_L, TONE_L, LIFT_L, LINE_GAPS_L, -1)
    shingles(summer, right, LINES_R, COURSES_R, TONE_R, LIFT_R, LINE_GAPS_R, 1)
    grid(summer, LEAN_X0, LEAN_Y0, LEAN, LEAN_T)
    for img in (summer, wint):
        plinth(img)
        limewash(img)
    yard(summer, YARD, False)
    yard(wint, WYARD, True)
    tracks(wint)
    winter_roof(wint, summer, left, right)
    winter_lean(wint, summer)
    px.write_indexed(summer, os.path.join(HERE, "coop-big.png"))
    px.write_indexed(wint, os.path.join(HERE, "coop-big-winter.png"))
    print("wrote objects/coop-big.png and objects/coop-big-winter.png")


if __name__ == "__main__":
    main()

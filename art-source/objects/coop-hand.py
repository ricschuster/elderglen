#!/usr/bin/env python3
"""coop-hand: the F1h hand draw round on the base coop (note 137), reproducible.

Starts from the F1r pictures as committed (`F1R`, read with `git show`), so a rerun gives the
same result and the round is never applied twice. Every texture on the roof, the pen floor and
the limewash is replaced with marks placed one by one from the hand written lists below; the
remaining fills are flat bases (one tone per zone) that the marks break up. No dither, no
noise, no generated streaks. Shapes, footprint, anchor, door, hatch, ramp and size unchanged;
the ridge roll, bargeboard, moss, posts, plinth and hurdles are kept as F1r drew them.

  1. Roof planes: a flat base per zone (lit near the ridge, darker toward the eaves, one step
     darker than F1r on the right plane), then straw streaks down the slope from STREAKS_L and
     STREAKS_R, each (s, y, length, step) along the fall line (parallel to the rake).
  2. Verge lip: one hand chosen profile per row (LIP_L, LIP_R), so the light roll and the dark
     underside step in a Bayer like rhythm, as on the cottage's eave lip.
  3. Pen floor: PEN, a hand drawn grid (rows 71 to 96, x 63 to 93) of a straw mat with
     ragged edges, bare earth, scratches and a ragged foot, painted only over floor pixels.
  4. Limewash: lone checker pixels cleared to the panel tone, then hand daub marks (DAUB).
  5. Winter: the summer roof with its bright straw dulled (wet), snow over the ridge side with a hand
     written ragged edge per row (SNOW_L, SNOW_R), drips down the slope (DRIPS), lump shadows
     (LUMPS) and snow on the verge lip's top; the winter pen floor from WPEN;
     the F1r plinth and hurdles kept.

Run from art-source/:  python3 objects/coop-hand.py
"""
import importlib.util
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("coop_review_fix", os.path.join(HERE, "coop-review-fix.py"))
rf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rf)

F1R = "2a368c1c"  # the commit holding the F1r reviewer pictures
W, H, APX = rf.W, rf.H, rf.APX
RIDGE_BOT = rf.RIDGE_BOT


def f1r(name):
    raw = subprocess.run(["git", "show", f"{F1R}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(HERE, "..", "build", f"f1r-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path)


def c(ramp, s):
    return px.NAMES.index(f"{ramp} {s}")


def rs(img, x, y):
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


# ================================================================= 1: roof planes
# left plane: s = x + y is constant down the slope; right plane: d = x - y.
# Each streak (s, y, length, step) runs from (s - y, y) toward the eave.
STREAKS_L = [
    # light straw near the ridge
    (34, 8, 6, 5), (37, 10, 5, 5), (41, 12, 4, 5), (41, 18, 2, 5), (44, 16, 5, 5), (47, 19, 6, 5),
    (50, 22, 4, 5), (36, 14, 4, 5), (39, 17, 6, 5), (43, 22, 5, 5), (46, 26, 4, 5),
    # the middle: shadowed straw and a few lit tufts
    (35, 16, 4, 3), (35, 22, 3, 3), (38, 22, 6, 3), (42, 25, 4, 3), (42, 31, 3, 3), (45, 30, 5, 3), (49, 28, 4, 3),
    (33, 20, 5, 3), (33, 27, 2, 3), (40, 31, 4, 5), (48, 34, 5, 5), (37, 28, 5, 5), (44, 35, 6, 3),
    (51, 30, 6, 3),
    # toward the eave: grooves and odd lit ends
    (34, 25, 4, 2), (36, 30, 6, 4), (39, 32, 7, 2), (41, 36, 5, 4), (43, 38, 6, 2),
    (46, 40, 6, 4), (48, 44, 4, 2), (50, 42, 4, 2), (38, 35, 3, 4), (45, 44, 3, 2),
    (33, 30, 3, 4), (40, 42, 4, 2), (35, 38, 4, 2),
]
# Each streak (d, y, length, step) runs from (d + y, y) toward the eave.
STREAKS_R = [
    (30, 8, 5, 3), (27, 11, 4, 5), (24, 14, 6, 3), (21, 17, 5, 5), (18, 20, 7, 3),
    (15, 23, 4, 5), (12, 26, 6, 3), (25, 16, 8, 2),
    (29, 16, 9, 4), (26, 22, 8, 2), (23, 24, 10, 4), (20, 28, 7, 2), (17, 30, 9, 4),
    (14, 33, 6, 2), (11, 36, 8, 4), (28, 26, 6, 2), (22, 34, 5, 2), (19, 38, 6, 4),
    (16, 42, 5, 2), (13, 44, 6, 4), (25, 32, 5, 4), (30, 22, 5, 2),
    (24, 36, 6, 2), (27, 34, 5, 4), (21, 42, 4, 4), (18, 46, 6, 2), (12, 48, 5, 4),
    (15, 50, 4, 2),
]


def base_tone(x, y):
    if x < APX:
        return 5 if x >= 24 else 4 if x >= 14 else 3
    return 4 if x <= APX + 9 else 3


def ridge_kept(x, y):
    return y <= RIDGE_BOT and APX - 6 <= x <= APX + 5


def roof(img, plane, lip):
    full = plane | lip
    for y in range(H):
        for x in range(W):
            r, s = rs(img, x, y)
            if not plane[y, x] or r != "thatch" or s == 0 or ridge_kept(x, y):
                continue
            b = base_tone(x, y)
            # the rim: a pixel touching the outline or the open sky is one step darker
            n4 = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
            if any(not (0 <= nx < W and 0 <= ny < H) or not full[ny, nx] or img[ny, nx] == c("thatch", 0)
                   for nx, ny in n4):
                b -= 1
            # a dark line just above the lip roll
            if y + 1 < H and lip[y + 1, x]:
                b -= 1
            img[y, x] = c("thatch", max(2, b))

    def paint(x, y, st):
        if 0 <= x < W and 0 <= y < H and plane[y, x] and not ridge_kept(x, y):
            r, s = rs(img, x, y)
            if r == "thatch" and s > 0:
                img[y, x] = c("thatch", st)

    for s_, y0, n, st in STREAKS_L:
        for i in range(n):
            paint(s_ - y0 - i, y0 + i, st)
    for d, y0, n, st in STREAKS_R:
        for i in range(n):
            paint(d + y0 + i, y0 + i, st)


# ================================================================= 2: verge lip
# profiles from the gable side (the dark underside) out to the roof, one letter per row from
# row 27 down; extra pixels on a wider lip continue with 5
PROFILES = {"A": (0, 2, 4, 5, 6, 6), "B": (0, 2, 4, 4, 5, 6), "C": (0, 1, 3, 5, 6, 6),
            "D": (0, 2, 3, 5, 5, 6)}
LIP_L = "ABACABDAABCABADBACABABDACAB"   # rows 27 to 53
LIP_R = "BAACBADABACABDAABCABADBACABA"  # rows 27 to 54


def lip_paint(img, lip):
    for side, seq in ((0, LIP_L), (1, LIP_R)):
        for k, ch in enumerate(seq):
            y = 27 + k
            xs = [x for x in range(W) if lip[y, x] and (x < APX if side == 0 else x >= APX)]
            xs = [x for x in xs if rs(img, x, y)[0] == "thatch"]
            if not xs:
                continue
            order = sorted(xs, reverse=(side == 0))  # gable side first
            prof = PROFILES[ch]
            for j, x in enumerate(order):
                img[y, x] = c("thatch", prof[j] if j < len(prof) else 5)


# ================================================================= 3: pen floor
# a = earth in shade, b = bare earth, c = a scratch (thatch 2, 3, 4: brown, not orange), digits = straw (thatch step),
# space = open ground (transparent); only floor pixels (thatch, dirt, lawn) are painted
PEN_X0, PEN_Y0 = 63, 71
PEN = """
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
aa3a3aaa3aaa3aaaaa3aaabaabaaaba
33443343344433434433bbbbbbbcbbb
4444554444446644443bbbaabbbbbbb
45544444555444444443bbbbbbbcbbb
444446654444445554443bbbbabbbbb
4455444444455444446643bbbbbbbbb
444444455444444444444443bbbbbbb
4554444444445544455543bbbbbcbbb
444445544444444664443bbaabbbbbb
4466544444554444444553bbbbbbbbb
34444444554444665444443bbbbcbbb
4445544444444444445543bbbbbbbbb
3444466544455444443bbbbbaabbbbb
444444445544444553bbbbbbbbbbbbb
3455444444446644443bbcbbbbbbbbb
44444554444444443bbbbbbbbbabbbb
3444444445544443bbbbbbbbbbbbbbb
3443344444433443bbbbbbbbbbbcbbb
b3343334433b33bbbbcbbbbaabbbbbb
bb3b33bb3bbbbbbbbbbbbbbbbbbbbbb
bbbbbbbbbbbbcbbbbbabbbbbbcbbbbb
bbcbbbbaabbbbbbbbbbbbbbbbbbbbbb
bbbbbbbbbbbbbbbbbbbbbcbbbbbbbbb
bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
 bbb  b bb  bb b  b bbb b  bb  
"""


def pen(img):
    rows = PEN.strip("\n").split("\n")
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            x, y = PEN_X0 + dx, PEN_Y0 + dy
            if rs(img, x, y)[0] not in ("thatch", "dirt", "lawn"):
                continue
            if ch == " ":
                img[y, x] = 0
            elif ch in "abc":
                img[y, x] = c("thatch", "abc".index(ch) + 2)
            else:
                img[y, x] = c("thatch", int(ch))


# ================================================================= 4: limewash
# hand daubs (x, y, length, step), painted only over the panel tone (limewash 5)
DAUB = [
    (9, 66, 2, 4), (11, 74, 3, 4), (8, 81, 2, 4), (10, 85, 2, 4), (12, 70, 1, 6), (9, 78, 2, 6),
    (50, 66, 3, 4), (55, 70, 2, 4), (38, 72, 2, 4), (53, 75, 3, 4), (57, 80, 2, 4),
    (52, 84, 3, 4), (46, 68, 2, 6), (56, 77, 2, 6), (34, 83, 2, 4),
    (30, 40, 3, 4), (38, 44, 2, 4), (26, 50, 3, 4), (44, 52, 3, 4), (34, 55, 2, 6),
    (40, 38, 2, 6), (48, 56, 3, 4),
]


def limewash(img):
    src = img.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            r, s = rs(src, x, y)
            if r != "limewash" or s not in (4, 6):
                continue
            nb = [rs(src, x - 1, y), rs(src, x + 1, y), rs(src, x, y - 1), rs(src, x, y + 1)]
            other = [q for q in nb if q[0] == "limewash"]
            if len(other) == 4 and all(q[1] != s for q in other) and \
                    sum(q[1] == 5 for q in other) >= 3:
                img[y, x] = c("limewash", 5)
    for x0, y, n, st in DAUB:
        for x in range(x0, x0 + n):
            if rs(img, x, y) == ("limewash", 5):
                img[y, x] = c("limewash", st)


# ================================================================= 5: winter roof
# the snow's edge per row from row 0: left plane snow for x >= 11 + digit, right plane snow
# for x <= 52 - digit (hand written, ragged)
SNOW_L = "0000000000000000000000102132012310213201230121032101203"
SNOW_R = "0000000000000000000000210312023102131032012310230120130"
# drips: snow tongues down the slope past the edge, (side, row, length)
DRIPS = [("L", 30, 2), ("L", 35, 3), ("L", 41, 2), ("L", 47, 3), ("L", 52, 2),
         ("R", 28, 2), ("R", 33, 3), ("R", 39, 2), ("R", 44, 3), ("R", 50, 2)]
# lump shadows: (x, y) of the lump's foot, a short shadow arc below it
LUMPS = [(22, 14, 5), (16, 24, 5), (26, 30, 5), (14, 38, 5), (18, 46, 5),
         (40, 12, 5), (46, 22, 5), (42, 32, 5), (49, 40, 5), (44, 47, 5)]


def winter(img, plane, lip, summer):
    for y in range(H):
        for x in range(W):
            if not (plane[y, x] or lip[y, x]):
                continue
            r, s = rs(summer, x, y)
            if r == "leaf":
                s, r = 3, "thatch"
            if r != "thatch":
                continue
            # wet thatch: no bright straw below the snow
            img[y, x] = c("thatch", min(s - 1, 4) if (plane[y, x] and s >= 4) else s)

    def snowy(x, y):
        if not plane[y, x]:
            return False
        if x < APX:
            return x >= 11 + int(SNOW_L[min(y, len(SNOW_L) - 1)])
        return x <= 52 - int(SNOW_R[min(y, len(SNOW_R) - 1)])

    snow = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if snowy(x, y) and img[y, x] != c("thatch", 0):
                snow[y, x] = True
    for side, y0, n in DRIPS:
        row = [x for x in range(W) if snow[y0, x] and ((x < APX) if side == "L" else (x >= APX))]
        if not row:
            continue
        x0 = min(row) if side == "L" else max(row)
        for i in range(1, n + 1):
            x, y = (x0 - i, y0 + i) if side == "L" else (x0 + i, y0 + i)
            if plane[y, x] and img[y, x] != c("thatch", 0):
                snow[y, x] = True
    for y in range(H):
        for x in range(W):
            if not snow[y, x]:
                continue
            body = 7 if x < APX else 6
            nb = [(x + 1, y), (x - 1, y), (x, y + 1)]
            edge = any(plane[ny, nx] and not snow[ny, nx] and img[ny, nx] != c("thatch", 0)
                       for nx, ny in nb)
            img[y, x] = c("lawn", 5 if edge else body)
    # the ridge roll under snow: its shadow side
    for y in range(1, RIDGE_BOT + 1):
        if snow[y, APX + 1]:
            img[y, APX + 1] = c("lawn", 5)
    for x, y, st in LUMPS:
        for dx, dy in ((0, 0), (1, 0), (2, 0), (3, 1)):
            if snow[y + dy, x + dx]:
                img[y + dy, x + dx] = c("lawn", st)
    # snow along the lip's top where the roof above it is snow
    for y in range(H):
        for x in range(W):
            if lip[y, x] and y > 0 and snow[y - 1, x] and rs(img, x, y)[0] == "thatch":
                img[y, x] = c("lawn", 6)


# the winter pen floor, rows 71 to 96 from x 63: digits are snow (lawn step in the winter
# palette, mapped through WSTEP), space open ground, "." kept (the trough); only snow pixels are painted. Shade under
# the back hurdle with a ragged foot, soft lumps (7 over 5), hen tracks (3), the trough's
# shadow, a ragged edge into the front hurdle and the ground.
WPEN = """
1111111111111111111111111111111
1311131113311131111311131131113
3433343334433343433343334433343
5545455554545555455554555455545
6665666566666656666665666656666
6677766666...........6667776666
6555566666...........6665556666
6666666666...........6363666666
6636366666...........6636666666
6663666666...........6666663636
6666666666611111111111166666636
6677766666663333333333666666666
6555566636666666666666666777666
6666663636666666666666665556666
6666666366666677766666666666366
6677666666666655566666366663636
6555666666666666666663636677766
6666667776666666666666666555666
6666665556666666776666666666666
6666666666666666555666666666666
5666666366666666666666667776665
5666663636666666666666665556665
5566666666666666666666666666655
4556666666666677766666666666554
4455666666666655566666666665544
 445 55 456  55 44 5 545 54  4 
"""


# the winter snow ramp is pale from step 2 up, so the grid's digits map onto the steps that
# still read at 3x: the shadow under the hurdle, tracks and lump undersides go to 0 to 2
WSTEP = {"1": 0, "3": 1, "4": 1, "5": 2, "6": 5, "7": 7}


def winter_pen(img):
    rows = WPEN.strip("\n").split("\n")
    for dy, row in enumerate(rows):
        assert len(row) == 31, (dy, len(row))
        for dx, ch in enumerate(row):
            x, y = 63 + dx, 71 + dy
            if ch == "." or rs(img, x, y)[0] not in ("lawn", "thatch"):
                continue
            img[y, x] = 0 if ch == " " else c("lawn", WSTEP[ch])


# F1h2: the winter pen broken up by hand. LEFTBAND: lawn steps per row from x 63 (the blue grey
# shade along the wall side, ragged, "." skips); HOLLOWS (x, y, length, step) darker scoops in the
# open field and TRACKS (x, y) hen prints (a small v); RAILSNOW lumps heaped on the bottom hurdle
# rail (x, y, step), painted over bark; EDGE a few dips in the snow where it meets the hurdles.
LEFTBAND = {75: "1221", 76: "12.", 77: "122", 78: "1221", 79: "12", 80: "1221", 81: "122", 82: "12.",
            83: "1221", 84: "12", 85: "122", 86: "1221", 87: "12", 88: "122"}
HOLLOWS = [(67, 74, 3, 2), (86, 74, 4, 2), (70, 83, 5, 1), (78, 83, 3, 2), (86, 80, 3, 2), (88, 82, 2, 1),
           (66, 79, 2, 2), (71, 86, 3, 1), (80, 85, 2, 2), (85, 87, 3, 1), (68, 82, 1, 1), (90, 78, 2, 2),
           (74, 82, 2, 2), (82, 78, 1, 1), (77, 86, 2, 2), (89, 85, 2, 1), (69, 78, 2, 1)]
TRACKS = [(68, 80), (86, 83), (72, 84), (79, 87), (88, 77), (66, 85)]
RAILSNOW = [(64, 89, 7), (65, 89, 7), (66, 89, 5), (73, 89, 5), (74, 89, 7), (75, 89, 7), (76, 89, 5),
            (83, 89, 7), (84, 89, 7), (85, 89, 5), (89, 89, 5), (90, 89, 7), (91, 89, 7)]
EDGE = [(70, 88, 1), (71, 88, 2), (81, 88, 1), (87, 88, 2), (91, 87, 2), (92, 86, 1), (92, 84, 2),
        (92, 81, 1), (92, 78, 2), (91, 75, 2), (92, 76, 1), (68, 90, 1), (80, 90, 2)]
# the one pixel column x 62 between the wall and the pen, y 71 to 87: floor tones by hand
SEAM_S = "22323322323322323"   # summer: thatch steps (brown earth and straw)
SEAM_W = "11251215122152121"   # winter: lawn steps (shade and snow)


def winter_pen2(img):
    for y, row in LEFTBAND.items():
        for dx, ch in enumerate(row):
            if ch != "." and rs(img, 63 + dx, y)[0] == "lawn":
                img[y, 63 + dx] = c("lawn", int(ch) - 1)
    for x0, y, n, st in HOLLOWS:
        for x in range(x0, x0 + n):
            if rs(img, x, y)[0] == "lawn" and rs(img, x, y)[1] >= 5:
                img[y, x] = c("lawn", st - 1)
    for x, y in TRACKS:
        for dx, dy in ((0, 0), (1, 1), (2, 0)):
            if rs(img, x + dx, y + dy) == ("lawn", 5):
                img[y + dy, x + dx] = c("lawn", 1)
    for x, y, st in RAILSNOW:
        if rs(img, x, y)[0] == "bark":
            img[y, x] = c("lawn", st)
    for x, y, st in EDGE:
        if rs(img, x, y)[0] == "lawn":
            img[y, x] = c("lawn", st)


def seam(img, winter):
    for k, ch in enumerate(SEAM_W if winter else SEAM_S):
        y = 71 + k
        if img[y, 62] == 0:
            img[y, 62] = c("lawn" if winter else "thatch", int(ch))


def main():
    plane, lip = rf.masks()
    summer = f1r("coop.png")
    wint = f1r("coop-winter.png")
    roof(summer, plane, lip)
    lip_paint(summer, lip)
    pen(summer)
    limewash(summer)
    limewash(wint)
    winter(wint, plane, lip, summer)
    winter_pen(wint)
    winter_pen2(wint)
    seam(summer, False)
    seam(wint, True)
    px.write_indexed(summer, os.path.join(HERE, "coop.png"))
    px.write_indexed(wint, os.path.join(HERE, "coop-winter.png"))
    print("wrote objects/coop.png and objects/coop-winter.png")


if __name__ == "__main__":
    main()

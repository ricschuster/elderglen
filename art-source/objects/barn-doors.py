#!/usr/bin/env python3
"""barn-doors: the base barn's people door and animal gate, closed and open (note 137 F2bg).

Owner rulings 4 and 5 (2026-12-17g, Stardew checked in the F0 base screenshot): one person size
door on the 2nd tile (door tile (1, 3)) and a wide animal gate centred under the front gable's
tie beam; the gate gets an open picture as well as the closed one.

Starts from the F2bh pictures as committed (`F2BH`, read with `git show`), so a rerun gives the
same result. Writes objects/barn.png, barn-winter.png (gate closed) and barn-open.png,
barn-open-winter.png (gate open; the people door stays closed). The roof, gable, right bay and
window are untouched. Every mark is placed by hand from the lists below: no dither, noise or
generated streaks.

  1. Left bay: the two vent slits, the long brace and the old hat peg go; the bay is limewash
     again with a short knee brace from the corner post to the plate (BRACE), the plate shade
     kept, hand daubs (DAUB). A stud and a lintel frame the people door; the hat hangs on a peg
     left of it (HAT). Room is kept round the door for the deluxe's stone end wall.
  2. People door: the base coop's door (planks, ledges, strap hinges, latch) copied from
     objects/coop.png, x 15 to 33, rows 91 to 123, and its stone threshold below.
  3. Animal gate: two ledged and braced oak leaves, x 41 to 70 (15 each), rows 82 to 123, under
     the tie beam between the gable posts; jambs x 39 to 40 and 71 to 73; braces drawn per row
     from hand lists, both rising from the lower left a plank short of the meeting stiles; long
     strap hinges, a latch bar on the middle ledge; a wide stone step below.
  4. Open: the leaves swung in against the barn's inside (about 60 degrees), each seen through
     the opening as a narrow foreshortened leaf at its jamb (COLS), its ledges and strap hinges
     stepping up toward the free stile (the braces left off, they tangle at half width); a dark interior, a straw floor fading into the dark (FLOOR, by hand),
     a timber sill. Outward leaves would cover the people door and the window, or need rows
     below the picture, so they swing in.
  5. Winter: the F2bh winter with the new wall; foot snow and caps on the lintel, the hat and the
     rail stub. Open winter: a little blown snow on the first straw row and a trodden step.

Run from art-source/:  python3 objects/barn-doors.py
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

F2BH = "5e139e07"      # the commit holding the F2bh hand round pictures
COOP = "6b7918fc"      # a commit holding the finished base coop (door style source)
W, H = 112, 128


def committed(rev, name):
    raw = subprocess.run(["git", "show", f"{rev}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(HERE, "..", "build", f"f2bg-src-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path)


def c(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def rs(img, x, y):
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


# ================================================================= 1: left bay
# x 7 to 34, rows 86 to 99 cleared to the bay base (rows 83 to 85 keep the plate shade)
BAY_X0, BAY_X1 = 7, 34
# post shade on the bay's left edge (column x 7, then a few in x 8), rows 86 to 99
POST7 = "44444444444444"
POST8 = "..4...4....4.."
# knee brace from the corner post up to the plate: (row, x of the lit pixel); face to its right
BRACE = [(83, 12), (84, 11), (85, 10), (86, 9), (87, 8), (88, 7)]
# daubs on the bay: (x, row, length, limewash step)
DAUB = [(19, 85, 3, 4), (27, 86, 2, 6), (22, 87, 2, 4), (30, 85, 2, 4), (9, 90, 2, 6),
        (11, 104, 2, 6), (8, 110, 3, 4), (12, 112, 2, 4), (34, 94, 1, 4), (34, 107, 1, 6)]
# the hat on its peg, x 7 to 14, rows 91 to 98: 0 c0, 2 c2, 3 c3, n linen 3, p peg (siding 1),
# s shadow (limewash 4), "." kept
HAT_X, HAT_Y = 7, 91
HAT = """
...p....
..000...
.02320s.
.02320s.
.0nnn0s.
2222222.
0000000.
.sssss..
"""
HAT_CODE = {"0": ("cloth", 0), "2": ("cloth", 2), "3": ("cloth", 3), "n": ("linen", 3),
            "p": ("siding", 1), "s": ("limewash", 4)}


def left_bay(img):
    for y in range(86, 100):
        for x in range(BAY_X0, BAY_X1 + 1):
            img[y, x] = c("limewash", 5)
    for k, ch in enumerate(POST7):
        img[86 + k, 7] = c("limewash", int(ch))
    for k, ch in enumerate(POST8):
        if ch != ".":
            img[86 + k, 8] = c("limewash", int(ch))
    for y, x in BRACE:
        img[y, x] = c("siding", 4)
        img[y, x + 1] = c("siding", 3)
        if y + 1 < 100 and rs(img, x + 1, y + 1)[0] == "limewash":
            img[y + 1, x + 1] = c("limewash", 3)            # shade under the brace
        if rs(img, x + 2, y)[0] == "limewash" and y > 83:
            img[y, x + 2] = c("limewash", 4)
    # the post where the old hat peg hung (x 35 to 38, rows 90 to 96): the post's own columns
    for y in range(90, 97):
        img[y, 35:39] = img[y + 14, 35:39]
    for x, y, n, st in DAUB:
        for k in range(n):
            if rs(img, x + k, y) == ("limewash", 5):
                img[y, x + k] = c("limewash", st)


def door_frame(img):
    # a stud from the plate down the door's left side, and a lintel to the post
    for y in range(83, 89):
        img[y, 15] = c("siding", 5)
        img[y, 16] = c("siding", 2)
    img[83, 17] = c("limewash", 2)                         # plate shade into the corner
    for x in range(15, 35):
        img[89, x] = c("siding", 4 if x not in (21, 29) else 5)
        img[90, x] = c("siding", 2)
    img[89, 15], img[90, 15] = c("siding", 5), c("siding", 2)
    img[89, 34], img[90, 34] = c("siding", 3), c("siding", 1)


def people_door(img, coop):
    # coop door x 15 to 33, rows 63 to 95, and its threshold rows 96 to 99
    img[91:124, 15:34] = coop[63:96, 15:34]
    img[124:127, 15:34] = coop[96:99, 15:34]
    img[127, 15:34] = c("stone", 0)
    # the rail stub between the door jamb and the post, the sole plate stub
    for y, s in ((100, 5), (101, 3), (102, 1)):
        img[y, 34] = c("siding", s)


# ================================================================= 3: gate
GX0, GX1, GY0, FOOT_Y = 41, 70, 82, 123
MID = 56
LEDGES = (87, 100, 114)
# brace lit edge per row (top to bottom of each panel, rows 91 to 99 and 104 to 113): the column
# from the leaf's left edge; three pixels (lit, face, shadow); both leaves rise from the lower left
BRACE_L = ((9, 8, 8, 7, 6, 5, 5, 4, 3), (9, 9, 8, 7, 6, 6, 5, 4, 3, 2))
BRACE_R = ((11, 11, 10, 9, 8, 8, 7, 6, 5), (11, 10, 10, 9, 8, 7, 6, 6, 5, 4))
GRAIN = [(43, 84, 2), (46, 93, 3), (49, 106, 2), (52, 119, 2), (44, 117, 3), (50, 95, 2),
         (53, 84, 3), (47, 109, 3), (58, 96, 2), (61, 85, 3), (64, 108, 2), (67, 118, 2),
         (59, 106, 3), (65, 94, 2), (62, 120, 2), (68, 88, 2)]
KNOTS = [(45, 97), (66, 109), (52, 121), (60, 92)]
# the gate step, x 38 to 73, rows 124 to 127: joints in rows 125 and 126 ("j"), "." plain
STEP_J = ("......j......j.......j......j.......", ".........j.......j......j......j....")


def gate(img):
    for y in range(GY0, FOOT_Y + 1):
        img[y, 39], img[y, 40] = c("siding", 5), c("siding", 2)
        img[y, 71], img[y, 72], img[y, 73] = c("siding", 3), c("siding", 2), c("siding", 1)
    for li, (x0, x1, dk, braces) in enumerate(((GX0, MID - 1, 0, BRACE_L), (MID, GX1, 1, BRACE_R))):
        for pi in range(5):
            p0 = x0 + 3 * pi
            for y in range(GY0, FOOT_Y + 1):
                for x in range(p0, p0 + 3):
                    s = (1, 4, 3)[x - p0] - dk
                    if x == x0:
                        s = 0
                    if y < GY0 + 2:
                        s -= 1
                    if y == FOOT_Y:
                        s = min(s, 1)
                    img[y, x] = c("siding", max(0, s))
        for x, y0, n in GRAIN:
            if x0 <= x <= x1:
                for y in range(y0, y0 + n):
                    s = px.STEP_OF[img[y, x]]
                    if s >= 2:
                        img[y, x] = c("siding", s - 1)
        lx0, lx1 = x0 + 1, x1 - 1
        for ry in LEDGES:
            img[ry, lx0:lx1 + 1] = c("siding", 6 - dk)
            img[ry + 1, lx0:lx1 + 1] = c("siding", 4 - dk)
            img[ry + 2, lx0:lx1 + 1] = c("siding", 3 - dk)
            img[ry + 1:ry + 3, lx0] = c("siding", 5 - dk)
            img[ry + 1:ry + 3, lx1] = c("siding", 1)
            for x in range(lx0, lx1 + 1):
                img[ry + 3, x] = c("siding", max(0, px.STEP_OF[img[ry + 3, x]] - 2))
        for ya, cols in zip((LEDGES[0] + 4, LEDGES[1] + 4), braces):
            for k, col in enumerate(cols):
                y, bx = ya + k, x0 + col
                img[y, bx] = c("siding", 5 - dk)
                img[y, bx + 1] = c("siding", 4 - dk)
                img[y, bx + 2] = c("siding", 1)
    for kx, ky in KNOTS:
        img[ky, kx] = c("siding", 2)
        img[ky + 1, kx] = c("siding", 1)
    for ry in (LEDGES[0], LEDGES[2]):                       # long strap hinges and pintles
        for x0, d in ((GX0, 1), (GX1, -1)):
            for kk in range(12):
                x = x0 + d * kk
                if kk < 11:
                    img[ry, x] = c("stone", 3 if kk in (2, 6, 10) else 1)
                img[ry + 1, x] = c("stone", 0)
            img[ry + 2, x0 + d] = c("stone", 0)
            jx = GX0 - 1 if d == 1 else GX1 + 1
            img[ry, jx] = c("stone", 2)
            img[ry + 1, jx] = c("stone", 0)
            img[ry + 2, jx] = c("stone", 0)
    ly = LEDGES[1]                                          # the latch bar on the middle ledge
    for x in range(MID - 4, MID + 4):
        img[ly - 1, x] = c("siding", 6)
        img[ly, x] = c("siding", 5)
        img[ly + 1, x] = c("siding", 3)
        img[ly + 2, x] = c("siding", 1)
        img[ly + 3, x] = c("siding", 0)
    img[ly - 2, MID + 1:MID + 3] = c("stone", 1)
    img[ly - 1:ly + 3, MID + 3] = c("stone", 0)
    # the wide stone step
    img[124:128, 38:74] = 0
    for x in range(38, 74):
        k = x - 38
        edge = x in (38, 73)
        img[124, x] = c("stone", 0 if edge else (3 if x == 72 else 4))
        for r, row in ((125, STEP_J[0]), (126, STEP_J[1])):
            img[r, x] = c("stone", 0 if edge else (2 if row[k] == "j" or x == 72 else 3))
        img[127, x] = c("stone", 0)


# ================================================================= 4: open gate
# straw floor rows 112 to 121, x 41 to 70: thatch steps in flat runs with straw dashes, "u" the
# dark (void); lighter toward the sill where the daylight falls in
FLOOR = [
    "uuuuuuuuuuuu00uuuuuuuuuuuuuuuu",
    "uuuu00uuuuuuuuuuuuu000uuuuuuuu",
    "uu000000uu00000u00000000u000uu",
    "00001110000000110000000111000u",
    "111111111001111111111111100111",
    "111222111111111222111111111221",
    "222222233322222222223332222222",
    "333322333333334433333333322333",
    "344333333444444443334444333344",
    "444554444444455444444444554444",
]
SILL = ("444445444444444544444444445444", "222122222212222222122222222122")
# the open leaves, column k = 0 at the hinge to 7 at the free stile: plank tones (the left leaf
# faces away from the light, the right leaf toward it)
COLS = ("23132132", "34243243")
EDGE = (3, 5)                             # the free stile's tone
LEDGE = ((4, 2, 0), (5, 3, 1))            # ledge rows: lit top, face, shadow under


def lift(k):
    return int(round(0.866 * (2 * k + 1)))   # how far a leaf line steps up into the barn


def open_gate(img):
    out = img.copy()
    for y in range(GY0, 122):
        for x in range(GX0, GX1 + 1):
            out[y, x] = c("void", 0)
    out[GY0, GX0:GX1 + 1] = c("siding", 0)                  # the head's underside
    for r, row in enumerate(FLOOR):
        for k in range(GX1 - GX0 + 1):
            ch = row[k]
            out[112 + r, GX0 + k] = c("void", 0) if ch == "u" else c("thatch", int(ch))
    for k in range(GX1 - GX0 + 1):
        out[122, GX0 + k] = c("siding", int(SILL[0][k]))
        out[123, GX0 + k] = c("siding", int(SILL[1][k]))
    # the leaves swung in about 60 degrees: each shows half its width, every line on it stepping
    # up into the barn toward the free stile
    for side in (0, 1):
        for k in range(8):
            x = GX0 + k if side == 0 else GX1 - k
            bottom = min(121, FOOT_Y - lift(k))
            tone = EDGE[side] if k == 7 else int(COLS[side][k])
            for y in range(GY0 + 1, bottom + 1):
                out[y, x] = c("siding", tone - 1 if y < GY0 + 3 else tone)
            out[bottom, x] = c("siding", 0 if side == 0 else 1)    # the leaf's foot
            for li, ry in enumerate(LEDGES):
                y0 = ry - lift(k)
                for d, st in enumerate(LEDGE[side]):
                    if GY0 + 1 <= y0 + d < bottom:
                        out[y0 + d, x] = c("siding", st)
                if li != 1 and k <= 4 and GY0 + 1 <= y0 and y0 + 1 < bottom:   # strap hinges
                    out[y0, x] = c("stone", 3 if k in (1, 4) else 1)
                    out[y0 + 1, x] = c("stone", 0)
            if bottom + 1 <= 121:                           # the leaf's shadow on the straw
                out[bottom + 1, x] = c("thatch", 0)
                if bottom + 2 <= 121 and rs(out, x, bottom + 2)[0] == "thatch":
                    out[bottom + 2, x] = c("thatch", max(0, rs(out, x, bottom + 2)[1] - 1))
    return out


# ================================================================= 5: winter
FOOT = "1222111" + "." * 19 + "121"       # snow at the plinth foot, x 7 to 35 (as F2bh), rows up
CAPS = [(8, 99, 4), (34, 99, 1), (16, 88, 19), (9, 91, 3)]
BLOWN = [44, 45, 51, 58, 59, 66]          # blown snow on the first straw row (open)
# the trodden gate step, x 38 to 73: S snow 7, s snow 5, g slush (snow 3), "." stone kept
TROD = ("SSSSs..g...s....gg....s...g...sSSSSS", ".SSs.g...gg..s...g..gg..s....g.sSS..",
        "..S.....g.......g.......g.......S...")


def winter(summer, wint):
    out = wint.copy()
    out[82:128, 7:74] = summer[82:128, 7:74]
    for k, ch in enumerate(FOOT):
        x = 7 + k
        if ch == ".":
            continue
        for d in range(int(ch)):
            y = 123 - d
            if rs(out, x, y)[0] == "stone":
                out[y, x] = c("lawn", 7 if d == int(ch) - 1 else 5)
    for x0, y, n in CAPS:
        for x in range(x0, x0 + n):
            out[y, x] = c("lawn", 7)
            if rs(out, x, y + 1)[0] == "limewash" and rs(out, x, y + 1)[1] >= 3:
                out[y + 1, x] = c("lawn", 2)
    return out


def winter_open(opened, wclosed):
    out = wclosed.copy()
    out[82:124, GX0:GX1 + 1] = opened[82:124, GX0:GX1 + 1]
    for x in BLOWN:
        out[121, x] = c("lawn", 6)
    for r, row in enumerate(TROD):
        for k, ch in enumerate(row):
            x = 38 + k
            if ch != "." and x not in (38, 73):
                out[124 + r, x] = c("lawn", {"S": 7, "s": 5, "g": 3}[ch])
    return out


def main():
    summer = committed(F2BH, "barn.png")
    wint = committed(F2BH, "barn-winter.png")
    coop = committed(COOP, "coop.png")
    assert summer.shape == (H, W)
    assert all(len(r) == 30 for r in FLOOR) and all(len(r) == 30 for r in SILL)
    assert all(len(r) == 36 for r in TROD + STEP_J)
    left_bay(summer)
    for dy, row in enumerate(HAT.strip("\n").split("\n")):
        for dx, ch in enumerate(row):
            if ch != ".":
                summer[HAT_Y + dy, HAT_X + dx] = c(*HAT_CODE[ch])
    door_frame(summer)
    people_door(summer, coop)
    gate(summer)
    opened = open_gate(summer)
    w_closed = winter(summer, wint)
    w_open = winter_open(winter(opened, wint), w_closed)
    for img, name in ((summer, "barn.png"), (w_closed, "barn-winter.png"),
                      (opened, "barn-open.png"), (w_open, "barn-open-winter.png")):
        px.write_indexed(img, os.path.join(HERE, name))
    print("wrote objects/barn.png, barn-winter.png, barn-open.png, barn-open-winter.png")


if __name__ == "__main__":
    main()

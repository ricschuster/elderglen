#!/usr/bin/env python3
"""barn-deluxe-seed: the deluxe barn (note 137, F2Da), the third barn tier, grown from the big barn.

Writes objects/barn-deluxe.png, barn-deluxe-winter.png (gate closed), barn-deluxe-open.png and
barn-deluxe-open-winter.png (gate open), 112 by 128, anchor (56, 127), footprint 7 by 4, the
big barn's size and palette. The big barn as drawn by its F2Bh hand round (read with `git show`
at REV, so a rerun gives the same picture) is the body: the oak shingle hip roof, the cross
gable with its loft door and hoist, the right bay and window, the people door and its hat peg.
The deluxe adds the top tier's three marks (owner rulings 2 and 4):

  1. A wider double animal gate (ruling 4: the planned second door became a wider gate), still
     centred under the cross gable's tie beam: x 38 to 73 (two leaves of 18, six planks each)
     against the big barn's 41 to 70. The gable posts move out to the tie beam's ends and become
     the jambs (x 34 to 37 and 74 to 78); the cross gable itself is unchanged, the right bay's
     window still fits. A wider stone step below.
  2. A stone end wall in the left bay (x 3 to 33, rows 83 to 116, over the old plinth): coursed
     rubble in the cottage chimney's and plinth's stone ramp, courses of hand widths (COURSES),
     dressed quoins at the corner, long and short in turn (QUOIN), the people door (x 17 to 31,
     rows 91 to 123, door tile (1, 3), unchanged) in a dressed stone surround (JAMB_L, JAMB_R)
     under a long lintel stone. The hat still hangs on its peg left of the door.
  3. A louvred cupola on the ridge with a small iron arrow vane, centred over the gate (x 49 to
     62, cap from row 3, vane rows 0 to 2). The big barn's silhouette is a long flat ridge; a
     vertical mark in its middle breaks it the way the deluxe coop's third gable did, reads at
     game zoom from across the farm, and stacks gate, loft door and cupola on one axis. It is
     also what a big hay barn needs (ventilation over the loft). Only 8 rows sit above the ridge,
     so the cupola's body stands on the front plane below the ridge capping and its cap and vane
     fill the rows above; a second cross gable or dormers were weighed and do not change the
     silhouette or do not fit beside the people door.

Open: the barn-doors.py open gate redrawn for 36 wide (leaves swung in, a half width leaf at
each jamb with ledges and strap hinges stepping up, a dark interior, a straw floor, a sill).
Winter: the big barn's winter roof (F2Bh planes) with snow on the cupola cap and louvre sill,
foot snow on the stone wall, caps on the lintel, the hat and the quoins' top; the open winter
keeps the base barn's blown snow and trodden step.

Structure pass only (F2Da); a shape pass, review and hand round follow, then the PNGs are the
source. Run from art-source/:  python3 objects/barn-deluxe-seed.py
(refuses to overwrite once FROZEN, --force)
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = False
REV = "a660ebaa"            # the F2Bh big barn commit
W, H = 112, 128
NAMES = ("barn-deluxe.png", "barn-deluxe-winter.png", "barn-deluxe-open.png",
         "barn-deluxe-open-winter.png")
for _n in NAMES:
    if FROZEN and os.path.exists(os.path.join(HERE, _n)) and "--force" not in sys.argv:
        sys.exit(f"{_n} exists; it is the source now (use --force to reseed)")


def c(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def rs(img, x, y):
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


def committed(name):
    blob = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                          check=True, capture_output=True).stdout
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        f.write(blob)
        f.flush()
        return px.read_indexed(f.name).copy()


# ================================================================= 2: stone end wall
WX0, WX1, WY0, WY1 = 4, 33, 83, 116      # rubble field (x 3 is the corner outline)
# courses top to bottom: (height incl. the mortar row under it, stone widths from x 4)
COURSES = [
    (5, [6, 4, 7, 5, 6, 5]),
    (4, [3, 7, 5, 6, 4, 8]),
    (5, [5, 6, 4, 7, 5, 6]),
    (4, [7, 4, 6, 5, 7, 4]),
    (4, [4, 6, 7, 4, 6, 6]),
    (5, [6, 5, 4, 7, 5, 6]),
    (4, [3, 6, 6, 5, 7, 6]),
    (3, [5, 7, 4, 6, 6, 5]),
]
DARK = {(1, 2), (3, 4), (4, 1), (6, 3), (2, 5), (5, 0)}   # (course, stone) one step darker
QUOIN = (6, 3)                           # corner quoin lengths, long and short in turn
# door surround: jamb stone blocks (top row, bottom row, x0) left of the door, right x 32 to 33
JAMB_L = [(91, 95, 13), (96, 100, 14), (101, 106, 13), (107, 111, 14), (112, 116, 13)]
JAMB_R = [(91, 96), (97, 102), (103, 108), (109, 116)]
LINTEL = (12, 33, 86, 90)                # x0, x1, top (mortar) row, bottom row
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
            "p": ("stone", 0), "s": ("stone", 1)}


def dressed(img, x0, x1, y0, y1):
    """A dressed block: mortar line round it, lit top row, face, shade bottom row."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y == y1 or x == x1:
                v = c("stone", 1)
            elif y == y0:
                v = c("stone", 4)
            elif y == y1 - 1:
                v = c("stone", 3)
            else:
                v = c("stone", 4) if x == x0 else c("stone", 3)
            img[y, x] = v


def stone_wall(img, src):
    y = WY0
    for ci, (h, widths) in enumerate(COURSES):
        x = WX0
        for si, wd in enumerate(widths * 2):
            dk = 1 if (ci, si) in DARK else 0
            for xx in range(x, min(x + wd, WX1 + 1)):
                for yy in range(y, y + h):
                    last_col = xx == x + wd - 1
                    if yy == y + h - 1 or last_col:
                        v = 1                       # mortar
                    elif yy == y:
                        v = 2 if ci == 0 else 3 - dk   # the plate's shadow on the top course
                    elif xx == x and not dk:
                        v = 3
                    else:
                        v = 2 - dk                  # rubble a step under the dressed stone
                    img[yy, xx] = c("stone", v)
            x += wd
            if x > WX1:
                break
        y += h
    assert y == WY1 + 1, y
    # quoins at the corner, aligned with the courses
    y = WY0
    for ci, (h, _) in enumerate(COURSES):
        dressed(img, WX0, WX0 + QUOIN[ci % 2], y, y + h - 1)
        y += h
    for yy in range(WY0, WY1 + 1):
        img[yy, 3] = c("stone", 0)
    # the door surround and lintel
    for y0, y1, x0 in JAMB_L:
        dressed(img, x0, 16, y0, y1)
    for y0, y1 in JAMB_R:
        dressed(img, 32, 33, y0, y1)
        img[y0:y1, 33] = c("stone", 2)
    lx0, lx1, ly0, ly1 = LINTEL
    img[ly0, lx0 - 1:lx1 + 1] = c("stone", 1)
    dressed(img, lx0, lx1, ly0 + 1, ly1 + 1)
    img[ly1 + 1, lx0:lx1 + 1] = c("stone", 0)     # the lintel's shadow on the door head
    # the door itself, unchanged
    img[ly1 + 1:124, 17:32] = src[ly1 + 1:124, 17:32]
    for dy, row in enumerate(HAT.strip("\n").split("\n")):
        for dx, ch in enumerate(row):
            if ch != ".":
                img[HAT_Y + dy, HAT_X + dx] = c(*HAT_CODE[ch])


# ================================================================= 1: wide gate
GX0, GX1, GY0, FOOT_Y = 38, 73, 82, 123
MID = 56
LEAF = 18
LEDGES = (87, 100, 114)
# brace lit column per row from the leaf's left edge, panels rows 91 to 99 and 104 to 113
BRACE_L = ((11, 10, 9, 8, 7, 6, 6, 5, 4), (11, 10, 10, 9, 8, 7, 6, 5, 4, 3))
BRACE_R = ((13, 13, 12, 11, 10, 9, 8, 7, 6), (13, 12, 12, 11, 10, 9, 8, 7, 6, 5))
GRAIN = [(40, 84, 2), (43, 93, 3), (47, 106, 2), (51, 119, 2), (41, 117, 3), (48, 95, 2),
         (53, 84, 3), (45, 109, 3), (59, 96, 2), (62, 85, 3), (66, 108, 2), (70, 118, 2),
         (60, 106, 3), (68, 94, 2), (64, 120, 2), (71, 88, 2), (57, 116, 2), (54, 104, 2)]
KNOTS = [(44, 97), (69, 109), (51, 121), (61, 92)]
STEP_X0, STEP_X1 = 35, 76
STEP_J = ("......j......j.......j......j.......j.....",
          ".........j.......j......j......j.......j..")


def gate(img):
    for y in range(GY0, FOOT_Y + 1):
        # left gable post and jamb, right jamb and gable post
        for x, s in ((34, 5), (35, 3), (36, 5), (37, 2), (74, 3), (75, 2), (76, 1), (77, 5)):
            img[y, x] = c("siding", s)
        if y == FOOT_Y:
            img[y, 34] = img[y, 77] = c("siding", 1)    # post feet
        if rs(img, 78, y)[0] == "limewash":
            img[y, 78] = c("siding", 2)
    for li, (x0, x1, dk, braces) in enumerate(((GX0, MID - 1, 0, BRACE_L),
                                               (MID, GX1, 1, BRACE_R))):
        for pi in range(LEAF // 3):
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
            for kk in range(14):
                x = x0 + d * kk
                if kk < 13:
                    img[ry, x] = c("stone", 3 if kk in (2, 7, 12) else 1)
                img[ry + 1, x] = c("stone", 0)
            img[ry + 2, x0 + d] = c("stone", 0)
            jx = GX0 - 1 if d == 1 else GX1 + 1
            img[ry, jx] = c("stone", 2)
            img[ry + 1, jx] = c("stone", 0)
            img[ry + 2, jx] = c("stone", 0)
    ly = LEDGES[1]                                          # the latch bar on the middle ledge
    for x in range(MID - 5, MID + 5):
        img[ly - 1, x] = c("siding", 6)
        img[ly, x] = c("siding", 5)
        img[ly + 1, x] = c("siding", 3)
        img[ly + 2, x] = c("siding", 1)
        img[ly + 3, x] = c("siding", 0)
    img[ly - 2, MID + 1:MID + 3] = c("stone", 1)
    img[ly - 1:ly + 3, MID + 4] = c("stone", 0)
    img[124:128, STEP_X0 - 3:STEP_X1 + 1] = 0               # the big barn's step goes
    img[124:128, 15:34] = SRC_STEP                           # the doorstep kept
    for x in range(STEP_X0, STEP_X1 + 1):
        k = x - STEP_X0
        edge = x in (STEP_X0, STEP_X1)
        img[124, x] = c("stone", 0 if edge else (3 if x == STEP_X1 - 1 else 4))
        for r, row in ((125, STEP_J[0]), (126, STEP_J[1])):
            img[r, x] = c("stone", 0 if edge else (2 if row[k] == "j" or x == STEP_X1 - 1
                                                   else 3))
        img[127, x] = c("stone", 0)


# ================================================================= 1b: open gate
# straw floor rows 112 to 121, x 38 to 73 (36): the base barn's hand rows with six columns added
_FLOOR30 = [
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
FLOOR = [r[:15] + r[9:15] + r[15:] for r in _FLOOR30]
_SILL30 = ("444445444444444544444444445444", "222122222212222222122222222122")
SILL = tuple(r[:15] + r[9:15] + r[15:] for r in _SILL30)
COLS = ("231321321", "342432432")       # open leaf plank tones, hinge to free stile
EDGE = (3, 5)
LEDGE = ((4, 2, 0), (5, 3, 1))
HALF = 9


def lift(k):
    return int(round(0.866 * (2 * k + 1) * 0.9))


def open_gate(img):
    out = img.copy()
    for y in range(GY0, 122):
        for x in range(GX0, GX1 + 1):
            out[y, x] = c("void", 0)
    out[GY0, GX0:GX1 + 1] = c("siding", 0)
    for r, row in enumerate(FLOOR):
        for k in range(GX1 - GX0 + 1):
            ch = row[k]
            out[112 + r, GX0 + k] = c("void", 0) if ch == "u" else c("thatch", int(ch))
    for k in range(GX1 - GX0 + 1):
        out[122, GX0 + k] = c("siding", int(SILL[0][k]))
        out[123, GX0 + k] = c("siding", int(SILL[1][k]))
    for side in (0, 1):
        for k in range(HALF):
            x = GX0 + k if side == 0 else GX1 - k
            bottom = min(121, FOOT_Y - lift(k))
            tone = EDGE[side] if k == HALF - 1 else int(COLS[side][k])
            for y in range(GY0 + 1, bottom + 1):
                out[y, x] = c("siding", tone - 1 if y < GY0 + 3 else tone)
            out[bottom, x] = c("siding", 0 if side == 0 else 1)
            for li, ry in enumerate(LEDGES):
                y0 = ry - lift(k)
                for d, st in enumerate(LEDGE[side]):
                    if GY0 + 1 <= y0 + d < bottom:
                        out[y0 + d, x] = c("siding", st)
                if li != 1 and k <= 5 and GY0 + 1 <= y0 and y0 + 1 < bottom:
                    out[y0, x] = c("stone", 3 if k in (1, 5) else 1)
                    out[y0 + 1, x] = c("stone", 0)
            if bottom + 1 <= 121:
                out[bottom + 1, x] = c("thatch", 0)
                if bottom + 2 <= 121 and rs(out, x, bottom + 2)[0] == "thatch":
                    out[bottom + 2, x] = c("thatch", max(0, rs(out, x, bottom + 2)[1] - 1))
    return out


# ================================================================= 3: cupola and vane
CX = 55                     # the cupola's axis (the gable apex column)
BX0, BX1 = 49, 62           # body outline columns
BY0, BY1 = 10, 19           # body rows: under the cap to the base outline
CAP_TOP, CAP_EAVE = 3, 9    # cap rows
LOUVRES = (12, 14, 16)      # slat rows (the row under each is its shadow)


def cupola(img, winter):
    O = c("timber", 0)
    # cast shadow on the roof to the right of the body and under its base
    for y in range(BY0, BY1 + 3):
        for x in range(BX1 + 1, BX1 + 3) if y <= BY1 else range(BX0 + 1, BX1 + 3):
            r, s = rs(img, x, y)
            if r == "lawn":
                img[y, x] = c("lawn", min(s, 3))
            elif r in ("bark", "timber", "siding"):
                img[y, x] = c(r, max(0, s - 2))
    for y in range(BY0, BY1 + 1):
        for x in range(BX0, BX1 + 1):
            if x in (BX0, BX1) or y == BY1:
                v = O
            elif x == BX0 + 1:
                v = c("siding", 5)                 # lit corner post
            elif x == BX1 - 1:
                v = c("siding", 2)
            elif y == BY0:
                v = c("siding", 1)                 # under the cap's eave
            elif y == BY0 + 1:
                v = c("siding", 3)                 # head rail
            elif y == BY1 - 1:
                v = c("lawn", 7) if winter else c("siding", 5)   # sill
            elif y in LOUVRES:
                v = c("siding", 4) if x < BX1 - 3 else c("siding", 3)
            else:
                v = c("void", 0) if (y - 1) in LOUVRES else c("siding", 1)
            img[y, x] = v
    # the cap: a little hipped roof of oak shingle, wider than the body
    for y in range(CAP_TOP, CAP_EAVE + 1):
        hw = 1 + (y - CAP_TOP) * 9 // (CAP_EAVE - CAP_TOP)
        x0, x1 = CX - hw, CX + 1 + hw
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == CAP_TOP:
                v = O
            elif y == CAP_EAVE:
                v = c("timber", 1)                 # the cap's eave edge
            elif winter:
                v = c("lawn", 7) if x <= CX else c("lawn", 5)
            else:
                lit = x <= CX
                v = c("bark", 5 if lit else 3)
                if (y - CAP_TOP) % 2 == 0:
                    v = c("bark", 4 if lit else 2)   # courses
            img[y, x] = v
    for y in range(CAP_TOP + 1, CAP_EAVE):          # outline the cap's stepped rakes
        for x in range(CX - 10, CX + 12):
            if img[y, x] and img[y - 1, x] == 0:
                img[y, x] = O
    if winter:
        for x in range(CX - 8, CX + 10):            # the eave's shingle edge under the snow
            if rs(img, x, CAP_EAVE - 1)[0] == "lawn" and x % 3 == 0:
                img[CAP_EAVE - 1, x] = c("lawn", 4)
    # the iron vane: a spindle, a ball, the arrow with its fletch
    IRON = c("silver", 1)
    img[CAP_TOP - 1, CX:CX + 2] = IRON              # ball
    img[CAP_TOP - 2, CX] = IRON
    img[1, CX - 4:CX + 5] = IRON                    # arrow shaft
    img[0, CX + 3] = IRON                           # head
    img[2, CX + 3] = IRON
    img[0, CX - 4] = IRON                           # fletch
    img[2, CX - 4] = IRON
    img[0, CX] = IRON


# ================================================================= winter
FOOT = "12221112211"                     # snow on the plinth top, x 4 to 14 (rows up from 116)
CAPS = [(12, 86, 22), (9, 91, 3), (4, 83, 3)]


def winter_lower(summer, wint):
    out = wint.copy()
    out[82:128, 3:79] = summer[82:128, 3:79]
    for k, ch in enumerate(FOOT):
        x = 4 + k
        for d in range(int(ch)):
            y = 116 - d
            out[y, x] = c("lawn", 7 if d == int(ch) - 1 else 5)
    for x0, y, n in CAPS:
        for x in range(x0, x0 + n):
            out[y, x] = c("lawn", 7)
    return out


BLOWN = [41, 42, 48, 55, 60, 61, 68]
TROD = ("SSSSs..g...s....gg....s...g...sSSSSSs..gS",
        ".SSs.g...gg..s...g..gg..s....g.sSS...g.S.",
        "..S.....g.......g.......g.......S....g...")


def winter_open(opened, wclosed):
    out = wclosed.copy()
    out[82:124, GX0:GX1 + 1] = opened[82:124, GX0:GX1 + 1]
    for x in BLOWN:
        out[121, x] = c("lawn", 6)
    for r, row in enumerate(TROD):
        for k, ch in enumerate(row):
            x = STEP_X0 + k
            if ch != "." and x not in (STEP_X0, STEP_X1):
                out[124 + r, x] = c("lawn", {"S": 7, "s": 5, "g": 3}[ch])
    return out


SRC_STEP = None


def main():
    global SRC_STEP
    src = committed("barn-big.png")
    wint = committed("barn-big-winter.png")
    assert src.shape == (H, W)
    assert all(len(r) == 36 for r in FLOOR + list(SILL))
    assert all(len(r) == STEP_X1 - STEP_X0 + 1 for r in STEP_J)
    assert all(len(r) <= STEP_X1 - STEP_X0 + 1 for r in TROD)
    SRC_STEP = src[124:128, 15:34].copy()
    summer = src.copy()
    stone_wall(summer, src)
    gate(summer)
    opened = open_gate(summer)
    cupola(summer, False)
    cupola(opened, False)
    w_closed = winter_lower(summer, wint)
    cupola(w_closed, True)
    w_open = winter_open(opened, w_closed)
    for img, name in zip((summer, w_closed, opened, w_open), NAMES):
        px.write_indexed(img, os.path.join(HERE, name))
        print("wrote", os.path.join("objects", name))


if __name__ == "__main__":
    main()

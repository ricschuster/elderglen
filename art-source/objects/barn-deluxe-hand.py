#!/usr/bin/env python3
"""barn-deluxe-hand: the F2Dh hand draw round on the deluxe barn (note 137), reproducible.

Reads the F2Dr pictures at commit f64ad7e5 with `git show` (so a rerun never applies the round
twice) and writes objects/barn-deluxe.png, barn-deluxe-winter.png, barn-deluxe-open.png and
barn-deluxe-open-winter.png. Size 112 by 128, anchor (56, 127), palette, the people door (x 17
to 31, rows 91 to 123), the gate rect (x 38 to 73), the roof and the cross gable unchanged.
Every mark is placed by hand from the lists below; no dither, noise or generated streaks.

  1. Rubble: the short quoins (x 4 to 5) and the short jamb stones (x 15 to 16) are 2 px
     wide, not 3, so the long and short reads stronger (5 against 2) and the rubble between
     them widens to 4 px; each rubble stone is redrawn by hand as a rounded stone (joint
     corners, a lit top and left edge, a dark foot), so it reads as rubble against the square
     dressed quoins. The rubble course over the lintel gets longer, uneven stones.
  2. Right jamb: no room for long and short against the gable post, so a clean dressed edge: a
     lit arris down the door side of every stone (x 32), body and shade as before.
  3. Winter cupola: the cap's lit left hip met the ridge snow at rows 7 and 8; the ridge snow
     against the cap drops to a shade (5, then 6), so the cap stands off it.
  4. Vane: a solid arrow head (5 px, pointing west) and a larger tail flag with a lit middle and
     a swallowtail notch, so it reads as arrow and tail at 1x, not as one dark row.
  5. Hand accents: moss low on the wall's joints and the plinth (leaf 2 and 3); a worn lip and a
     chip on the gate step, a worn middle on the door step; on the gate a crack and a damp dark
     plank foot on the left leaf and a nailed patch board on the right, so the leaves differ.

Winter takes every summer change where the winter pixel was the summer pixel (snow kept);
the open pictures take every closed change outside the gate rect where their pixel matched,
so they share everything but the gate (the open leaves are untouched).
Run from art-source/:  python3 objects/barn-deluxe-hand.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 112, 128
NAMES = ("barn-deluxe.png", "barn-deluxe-winter.png", "barn-deluxe-open.png",
         "barn-deluxe-open-winter.png")
BUILD = os.path.join(HERE, "..", "build")
REV = "f64ad7e5"            # the F2Dr pictures
GATE = (38, 73, 82, 123)


def c(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def rs(img, x, y):
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


def load(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(BUILD, f"f2Dh-src-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path).copy()


def put(img, x, y, ramp, s):
    img[y, x] = c(ramp, s)


# ================================================================= 1: rubble, by hand
# Stone end wall x 4 to 16 between the quoin and the left jamb, rows 98 to 116. One hand grid:
# digits are stone steps (1 the joint), '.' keeps the pixel (the long quoins, the long jamb).
WALL_X0, WALL_Y0 = 4, 98
WALL = [
    # x 4    9   14
    "1111111111111",    # 98  joint
    ".....113311..",    # 99  quoin long | x 9 joint | rubble x 10 to 13 | jamb short x 15 to 16
    ".....132221..",    # 100
    ".....132211..",    # 101
    ".....112111..",    # 102
    "1111111111111",    # 103 joint
    "..113311.....",    # 104 quoin short x 4 to 5 | rubble x 7 to 10 | jamb long x 12 to 16
    "..132221.....",    # 105
    "..132221.....",    # 106
    "..122211.....",    # 107
    "..112111.....",    # 108
    "1111111111111",    # 109 joint
    ".....113311..",    # 110 quoin long | rubble x 10 to 13 | jamb short
    ".....132221..",    # 111
    ".....132221..",    # 112
    ".....122221..",    # 113
    ".....122211..",    # 114
    ".....112111..",    # 115
]
# the 2 px short stones: (x0, y0, y1) dressed, a lit top and arris of 4, body 3, foot 2
SHORT = [(4, 104, 108), (15, 99, 102), (15, 110, 115)]
# rubble course over the lintel, rows 84 and 85 (x 10 to 34): uneven stones, rounded ends
STRIP_X0 = 10
STRIP = [  # stones x 10 to 15, 17 to 20, 22 to 28, 30 to 34, joints between
    "133333" + "1" + "1333" + "1" + "1333333" + "1" + "1333" + "2",    # 84
    "222221" + "1" + "2221" + "1" + "2222221" + "1" + "2222" + "2",    # 85
]
STRIP_W = 25


def rubble(img):
    for dy, row in enumerate(WALL):
        assert len(row) == 13
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, WALL_X0 + dx, WALL_Y0 + dy, "stone", int(ch))
    for x0, y0, y1 in SHORT:
        for y in range(y0, y1 + 1):
            for x in (x0, x0 + 1):
                s = 3
                if y == y0:
                    s = 4 if x == x0 else 3
                elif x == x0 and x0 == 4:
                    s = 4                       # the quoin's lit arris on the corner
                elif y == y1:
                    s = 2
                put(img, x, y, "stone", s)
    for dy, row in enumerate(STRIP):
        assert len(row) == STRIP_W
        for dx, ch in enumerate(row):
            put(img, STRIP_X0 + dx, 84 + dy, "stone", int(ch))


# ================================================================= 2: right jamb edge
def right_jamb(img):
    for y in range(91, 123):
        r, s = rs(img, 32, y)
        if r == "stone" and s == 3 and rs(img, 32, y + 1)[1] != 1:
            put(img, 32, y, "stone", 4)


# ================================================================= 3: winter cupola
CAP_SNOW_SHADE = [(47, 8, 5), (48, 8, 5), (46, 9, 6), (47, 9, 6)]


def cap_separate(img):
    for x, y, s in CAP_SNOW_SHADE:
        if rs(img, x, y)[0] == "lawn":
            put(img, x, y, "lawn", s)


# ================================================================= 4: vane
VX0 = 47
VANE = [
    #  47   52   57   62
    "...vv.......vvvvvv",    # 0  head, tail flag
    ".vvVvvvvvvvvvVVv..",    # 1  point at x 48, the shaft, the flag lit, the notch x 63 to 64
    "...vv...vv..vvvvvv",    # 2  head, spindle, tail flag
    ".......vVvv.......",    # 3  ball
]
VANE_CODE = {"v": ("silver", 1), "V": ("silver", 3)}


def vane(img):
    for y in range(0, 4):
        for x in range(44, 68):
            if rs(img, x, y)[0] == "silver":
                img[y, x] = 0
    for dy, row in enumerate(VANE):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, VX0 + dx, dy, *VANE_CODE[ch])


# ================================================================= 5: hand accents
MOSS = [  # (x, y, leaf step): two small clumps in the low joints and the plinth corner
    (5, 116, 3), (6, 116, 2), (7, 116, 2), (6, 115, 3),
    (3, 122, 3), (4, 122, 2), (5, 122, 2), (4, 121, 3),
    (13, 122, 2),
]
STEP_WEAR = (
    [(x, 124, 3) for x in range(51, 61)]          # gate step: the lip worn in the middle
    + [(x, 125, 2) for x in (54, 55, 56, 57)]
    + [(43, 124, 2), (44, 124, 3), (43, 125, 2)]  # a chip
    + [(x, 124, 3) for x in range(22, 27)]        # door step: a worn middle
)
GATE_MARKS = (
    # left leaf: a crack from the top ledge down plank x 39 to 40
    [(40, 91, "siding", 1), (40, 92, "siding", 1), (39, 93, "siding", 2)]
    # left leaf: the plank foot dark with damp, rows 110 to 113
    + [(39, y, "siding", 3) for y in range(110, 114)]
    + [(40, y, "siding", 2) for y in range(110, 114)]
    # right leaf: a patch board nailed across x 57 to 61, its shadow under it
    + [(x, 106, "siding", 5) for x in range(57, 62)]
    + [(x, 107, "siding", 4) for x in range(57, 62)]
    + [(57, 107, "stone", 1), (61, 107, "stone", 1)]
    + [(x, 108, "siding", 1) for x in range(58, 62)]
)


def accents(img):
    for x, y, s in MOSS:
        if rs(img, x, y)[0] == "stone":
            put(img, x, y, "leaf", s)
    for x, y, s in STEP_WEAR:
        put(img, x, y, "stone", s)
    for x, y, r, s in GATE_MARKS:
        put(img, x, y, r, s)


def carry(new, base, dst_old, skip_gate=False):
    """dst_old plus every pixel where new differs from base and dst_old matched base."""
    out = dst_old.copy()
    diff = (new != base) & (dst_old == base)
    if skip_gate:
        x0, x1, y0, y1 = GATE
        diff[y0:y1 + 1, x0:x1 + 1] = False
    out[diff] = new[diff]
    return out


def main():
    os.makedirs(BUILD, exist_ok=True)
    old = [load(n) for n in NAMES]

    summ = old[0].copy()
    rubble(summ)
    right_jamb(summ)
    vane(summ)
    accents(summ)

    wint = carry(summ, old[0], old[1])
    cap_separate(wint)

    opened = carry(summ, old[0], old[2], skip_gate=True)
    w_open = carry(wint, old[1], old[3], skip_gate=True)

    x0, x1, y0, y1 = GATE
    for o, n in ((old[2], opened), (old[3], w_open)):
        assert (o[y0:y1 + 1, x0:x1 + 1] == n[y0:y1 + 1, x0:x1 + 1]).all(), "open gate touched"

    for img, name in zip((summ, wint, opened, w_open), NAMES):
        px.write_indexed(img, os.path.join(HERE, name))
    print("wrote objects/" + ", ".join(NAMES))


if __name__ == "__main__":
    main()

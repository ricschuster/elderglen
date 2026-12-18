#!/usr/bin/env python3
"""barn-deluxe-shape-pass: the deluxe barn's shape pass (note 137, F2Db).

Starts from the F2Da seed output (kept as build/barn-deluxe-f2Da.png, -winter, -open and
-open-winter; copied there on the first run) and writes objects/barn-deluxe.png,
barn-deluxe-winter.png, barn-deluxe-open.png and barn-deluxe-open-winter.png. After it the PNGs
are the source and barn-deluxe-seed.py is frozen. The roof planes, the cross gable, the right
bay, the gate leaves (closed) and the people door are the seed's pixels; redrawn here:

  1. Stone end wall (x 3 to 34, rows 83 to 123) from one hand grid (WALL): dressed stone (quoins,
     door jambs, lintel, base blocks) in faces of stone 4 with a shade column and row of 3 and
     clean joints of 1; coursed rubble in faces of stone 2 with a lit corner of 3, so the two
     read two steps apart. A straight shadow row under the wall plate (row 83), then the top
     rubble course; the lintel cut into three blocks with joints so it reads as stone, not a
     plank. Quoins long and short, the left jamb long and short against them (both short only
     in the hat's course), the jambs carried down to the ground as base blocks.
  2. The right jamb takes the gable post's outer column (x 34): 3 px of dressed stone, the post
     now x 35 to 37. The hat moves left (x 7 to 13) between a short quoin and a short jamb stone,
     so both jambs show.
  3. Cupola (CUPOLA grid): a clean hipped cap (1 px a row on the silhouette, arrises at half
     that, lit left hip, coursed front, shade right hip, a dark eave), a louvre of two thick
     slats (lit top, shade underside) between corner posts, a lit sill, and an iron arrow vane of
     four rows (a barbed head, a fletch, a spindle and a ball). One row lower than the seed's so
     the vane gets a row; the cast shadow follows.
  4. Open: the leaves narrowed to 8 columns and foreshortened toward the barn's depth: the free
     edge both drops at the top and lifts at the foot, ledges and hinges follow the leaf's
     perspective, the far columns a step darker.
  5. Winter: snow as shape on the cupola (the big barn's three planes: lit left hip 7, front 5
     and 6, right hip 2, a crest, three lobes over the dark eave with two drips, snow on the sill) and
     on the wall's ledges (a cap on the lintel, a drift on the plinth against the wall, caps on
     the base blocks and the hat brim).

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/barn-deluxe-shape-pass.py
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 112, 128
NAMES = ("barn-deluxe.png", "barn-deluxe-winter.png", "barn-deluxe-open.png",
         "barn-deluxe-open-winter.png")
BUILD = os.path.join(HERE, "..", "build")
SEED = [os.path.join(BUILD, n.replace("barn-deluxe", "barn-deluxe-f2Da")) for n in NAMES]
REV = "a660ebaa"            # the F2Bh big barn (the roof under the cupola)


def c(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def rs(img, x, y):
    if not (0 <= x < W and 0 <= y < H):
        return (None, -1)
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


def committed(name):
    blob = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                          check=True, capture_output=True).stdout
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        f.write(blob)
        f.flush()
        return px.read_indexed(f.name).copy()


# ================================================================= 1, 2: stone end wall
# x 2 to 34, rows 83 to 123. '.' transparent, digits stone steps, D the door (kept), P the
# plinth (kept). Quoins x 4 to 8 long / 4 to 6 short, left jamb 12 to 16 long / 14 to 16
# short, right jamb 32 to 34, lintel x 10 to 34 rows 87 to 89 in three blocks.
WX0, WY0 = 2, 83
D15 = "D" * 15
WALL = [
    ".0" + "1" * 31,                                              # 83 the plate's shadow
    ".0" "44443" "1" "32221" "322221" "2221" "322221" "3222",     # 84 top rubble course
    ".0" "44443" "1" "22221" "222221" "2111" "222221" "2222",     # 85
    ".0" "44443" "1" + "1" * 25,                                  # 86
    ".0" "44443" "1" "44444441" "444444441" "44444443",           # 87 lintel
    ".0" "33333" "1" "44444431" "444444431" "44444443",           # 88
    ".0" "11111" "1" "33333331" "333333331" "33333333",           # 89
    ".0" "443" "1" "11" + "1" * 25,                               # 90
    ".0" "443" "1" "32222" "1" "443" + D15 + "443",               # 91 the hat's course
    ".0" "443" "1" "22222" "1" "443" + D15 + "443",
    ".0" "333" "1" "22221" "1" "443" + D15 + "443",
    ".0" "111" "1" "11111" "1" "443" + D15 + "443",
    ".0" "443" "1" "32212" "1" "443" + D15 + "443",               # 95
    ".0" "443" "1" "22212" "1" "443" + D15 + "443",
    ".0" "333" "1" "22111" "1" "333" + D15 + "333",
    ".0" "111" "1" "11111" "1" "111" + D15 + "111",
    ".0" "44443" "1" "322" "1" "443" + D15 + "443",               # 99 quoin long
    ".0" "44443" "1" "222" "1" "443" + D15 + "443",
    ".0" "44443" "1" "222" "1" "443" + D15 + "443",
    ".0" "33333" "1" "221" "1" "333" + D15 + "333",
    ".0" "11111" "1" "111" "1" "111" + D15 + "111",
    ".0" "443" "1" "322" "1" "44443" + D15 + "443",               # 104 quoin short
    ".0" "443" "1" "221" "1" "44443" + D15 + "443",
    ".0" "443" "1" "111" "1" "44443" + D15 + "443",
    ".0" "443" "1" "322" "1" "44443" + D15 + "443",
    ".0" "333" "1" "221" "1" "33333" + D15 + "333",
    ".0" "111" "1" "111" "1" "11111" + D15 + "111",
    ".0" "44443" "1" "322" "1" "443" + D15 + "443",               # 110 quoin long
    ".0" "44443" "1" "222" "1" "443" + D15 + "443",
    ".0" "44443" "1" "221" "1" "443" + D15 + "443",
    ".0" "44443" "1" "111" "1" "443" + D15 + "443",
    ".0" "44443" "1" "222" "1" "443" + D15 + "443",
    ".0" "33333" "1" "211" "1" "333" + D15 + "333",
    ".0" "11111" "1" "111" "1" "111" + D15 + "111",
    "PPPPPPPPP" "1" "44444" + D15 + "444",                        # 117 plinth, base blocks
    "PPPPPPPPP" "1" "44443" + D15 + "443",
    "PPPPPPPPP" "1" "44443" + D15 + "443",
    "PPPPPPPPP" "1" "44443" + D15 + "443",
    "PPPPPPPPP" "1" "44443" + D15 + "443",
    "PPPPPPPPP" "1" "33333" + D15 + "333",
    "PPPPPPPPP" "0" "00000" + D15 + "000",                        # 123
]
HAT_X, HAT_Y = 7, 91
HAT = """
...p...
..000..
.02320s
.02320s
.0nnn0s
2222222
0000000
.sssss.
"""
HAT_CODE = {"0": ("cloth", 0), "2": ("cloth", 2), "3": ("cloth", 3), "n": ("linen", 3),
            "p": ("stone", 0), "s": ("stone", 1)}
POST = ((35, 5), (36, 3), (37, 2))       # the left gable post, now 3 wide


def stone_wall(img):
    seed = img.copy()
    for dy, row in enumerate(WALL):
        assert len(row) == 33, (WY0 + dy, len(row))
        for dx, ch in enumerate(row):
            x, y = WX0 + dx, WY0 + dy
            if ch == ".":
                img[y, x] = 0
            elif ch in "DP":
                img[y, x] = seed[y, x]
            else:
                img[y, x] = c("stone", int(ch))
    for dy, row in enumerate(HAT.strip("\n").split("\n")):
        for dx, ch in enumerate(row):
            if ch != ".":
                img[HAT_Y + dy, HAT_X + dx] = c(*HAT_CODE[ch])
    img[82, 34] = c("siding", 1)             # the plate's underside over the new jamb column
    for y in range(82, 124):
        for x, s in POST:
            img[y, x] = c("siding", 1 if y == 123 else s)


# ================================================================= 3: cupola and vane
CX0, CY0 = 45, 0
CUPOLA = [
    #          45   50   55   60   65
    "......v.......vvv.....",   # 0  vane: barb, swallowtail
    ".....vvvvvvvvvvv......",   # 1  shaft, the tip at x 50
    "......v...vv..vvv.....",   # 2  barb, spindle, swallowtail
    ".........vVvv.........",   # 3  ball
    "........oooooo........",   # 4  cap ridge
    ".......olFFFFro.......",   # 5
    "......oLlFFFFrRo......",   # 6
    ".....oLlccccccrRo.....",   # 7
    "....oLLlFFFFFFrRRo....",   # 8
    "...oLLlccccccccrRRo...",   # 9
    "..offffffffffffffffo..",   # 10 eave
    "....okkkkkkkkkkkko....",   # 11 shadow under the eave
    "....oPhhhhhhhhhhpo....",   # 12 head rail
    "....oPuuuuuuuuuupo....",   # 13 louvre
    "....oPssssssstuupo....",   # 14 slat, lit top
    "....oPttttttttuupo....",   # 15 slat underside
    "....oPuuuuuuuuuupo....",   # 16
    "....oPssssssstuupo....",   # 17
    "....oPttttttttuupo....",   # 18
    "....SSSSSSSSSSSSSS....",   # 19 sill
    "....oooooooooooooo....",   # 20 base
]
CUP_CODE = {"o": ("timber", 0), "f": ("timber", 2), "L": ("bark", 5), "l": ("bark", 6),
            "F": ("bark", 4), "c": ("bark", 3), "R": ("bark", 2), "r": ("bark", 1),
            "v": ("silver", 1), "V": ("silver", 3), "k": ("siding", 1), "P": ("siding", 5),
            "p": ("siding", 2), "h": ("siding", 3), "s": ("siding", 5), "t": ("siding", 3),
            "u": ("void", 0), "S": ("siding", 5)}
SNOW_CODE = {"L": 7, "l": 7, "F": 6, "c": 5, "R": 2, "r": 1}
# winter extras: (x, y, snow step); the crest, the lip over the eave with drips, the sill
SNOW_EXTRA = ([(x, 4, 7) for x in range(54, 58)]
              + [(x, 10, 5) for x in (48, 49, 50, 55, 56, 61, 62, 63)]
              + [(50, 11, 5), (61, 11, 5)]
              + [(x, 19, 7) for x in range(49, 63)]
              + [(52, 18, 7), (53, 18, 7), (57, 18, 6)])
BOX = (44, 68, 0, 24)       # x0, x1, y0, y1: the seed's cupola and its shadow, restored


def cupola(img, base, winter):
    x0, x1, y0, y1 = BOX
    img[y0:y1, x0:x1] = base[y0:y1, x0:x1]
    # cast shadow: right of the body, under the eave's ends and under the base
    shade = ([(x, y) for y in range(11, 21) for x in (63, 64)]
             + [(x, 11) for x in (47, 48)]
             + [(x, y) for y in (21, 22) for x in range(50, 65)])
    for x, y in shade:
        r, s = rs(img, x, y)
        if r in ("bark", "timber", "siding", "lawn"):
            img[y, x] = c(r, max(0, s - 2))
    for dy, row in enumerate(CUPOLA):
        assert len(row) == 22, dy
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            v = c(*CUP_CODE[ch])
            if winter and ch in SNOW_CODE:
                v = c("lawn", SNOW_CODE[ch])
            img[CY0 + dy, CX0 + dx] = v
    if winter:
        for x, y, s in SNOW_EXTRA:
            img[y, x] = c("lawn", s)


# ================================================================= 4: open gate
GX0, GX1, GY0, FOOT_Y = 38, 73, 82, 123
LEDGES = (87, 100, 114)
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
FLOOR = [r[:15] + r[9:15] + r[15:] for r in _FLOOR30]      # the seed's floor, 36 wide
HALF = 8
COLS = ("23132132", "34243243")         # leaf plank tones, hinge to free stile
EDGE = (3, 5)
LEDGE = ((4, 2, 0), (5, 3, 1))
LIFT = (1, 2, 4, 5, 7, 8, 10, 12)       # the foot rises as the leaf goes in
DROP = (0, 0, 1, 1, 2, 2, 3, 4)         # the head drops under the gate's head beam


def open_leaves(img):
    for y in range(GY0 + 1, 112):
        img[y, GX0:GX1 + 1] = c("void", 0)
    for r, row in enumerate(FLOOR):
        for k, ch in enumerate(row):
            img[112 + r, GX0 + k] = c("void", 0) if ch == "u" else c("thatch", int(ch))
    span = FOOT_Y - GY0
    for side in (0, 1):
        for k in range(HALF):
            x = GX0 + k if side == 0 else GX1 - k
            top, bottom = GY0 + 1 + DROP[k], min(121, FOOT_Y - LIFT[k])
            tone = EDGE[side] if k == HALF - 1 else int(COLS[side][k])
            if k >= 5:
                tone -= 1                     # the far columns in the barn's shade
            for y in range(top, bottom + 1):
                img[y, x] = c("siding", max(0, tone - 1 if y < top + 2 else tone))
            img[top, x] = c("siding", 1)
            img[bottom, x] = c("siding", 0 if side == 0 else 1)

            def at(ry):
                return top + round((ry - GY0) * (bottom - top) / span)
            for li, ry in enumerate(LEDGES):
                y0 = at(ry)
                for d, st in enumerate(LEDGE[side]):
                    if top < y0 + d < bottom:
                        img[y0 + d, x] = c("siding", max(0, st - (k >= 5)))
                if li != 1 and k <= 4 and top < y0 and y0 + 1 < bottom:
                    img[y0, x] = c("stone", 3 if k in (1, 4) else 1)
                    img[y0 + 1, x] = c("stone", 0)
            if bottom + 1 <= 121:
                img[bottom + 1, x] = c("thatch", 0)
                r, s = rs(img, x, bottom + 2)
                if bottom + 2 <= 121 and r == "thatch":
                    img[bottom + 2, x] = c("thatch", max(0, s - 1))


# ================================================================= 5: winter, the wall
DRIFT = {4: 3, 5: 3, 6: 2, 7: 2, 8: 2, 9: 3, 10: 2, 11: 2, 12: 1, 13: 1, 14: 1,
         15: 1, 16: 1}                    # snow on the plinth against the wall, rows up from 116
LINTEL_SNOW = ([(x, 86, 7) for x in range(10, 35)]
               + [(x, 85, 7) for x in (12, 13, 14, 21, 22, 23, 24, 30, 31)]
               + [(x, 85, 6) for x in (11, 15, 20, 25, 29, 32)])
LEDGE_SNOW = ([(x, 116, 7) for x in (32, 33, 34)] + [(7, 95, 7), (13, 95, 6)]
              + [(9, 91, 6), (11, 91, 7)])


def winter_wall(img):
    for x, h in DRIFT.items():
        for d in range(h):
            img[116 - d, x] = c("lawn", 7 if d == h - 1 else 5)
    for x, y, s in LINTEL_SNOW + LEDGE_SNOW:
        img[y, x] = c("lawn", s)


BLOWN = [41, 42, 48, 55, 60, 61, 68]


def main():
    os.makedirs(BUILD, exist_ok=True)
    for name, keep in zip(NAMES, SEED):
        if not os.path.exists(keep):
            shutil.copyfile(os.path.join(HERE, name), keep)
    seed = [px.read_indexed(p) for p in SEED]
    big, big_w = committed("barn-big.png"), committed("barn-big-winter.png")

    summ = seed[0].copy()
    stone_wall(summ)
    cupola(summ, big, False)

    opened = summ.copy()
    opened[GY0:124, GX0:GX1 + 1] = seed[2][GY0:124, GX0:GX1 + 1]
    open_leaves(opened)

    wint = seed[1].copy()
    wint[82:128, 3:79] = summ[82:128, 3:79]
    winter_wall(wint)
    cupola(wint, big_w, True)

    w_open = wint.copy()
    w_open[GY0:124, GX0:GX1 + 1] = opened[GY0:124, GX0:GX1 + 1]
    w_open[124:128, 35:77] = seed[3][124:128, 35:77]          # the trodden step
    for x in BLOWN:
        if rs(w_open, x, 121)[0] == "thatch":
            w_open[121, x] = c("lawn", 6)

    for img, name in zip((summ, wint, opened, w_open), NAMES):
        px.write_indexed(img, os.path.join(HERE, name))
    print("wrote objects/" + ", ".join(NAMES))


if __name__ == "__main__":
    main()

"""V6r11 (note 136, ruined hall key frame): the V6r10 fixes. Run once (`marks-v6r11.json` and the PNGs in `ruin/` are the source afterwards;
`hand_v6r9.py` and earlier scripts stay FROZEN).

Refuses to run twice: it stops when `ruin/bh-q.png` already exists. Everything is written out: explicit spans, rectangles and polylines
(a polyline is a list of corner points joined by straight pixel lines), no noise, no random, existing palette steps only.

Writes `marks-v6r11.json`: the Larder slate marks (cracked flags, two flags with a missing corner, one sunk flag, grime in the joints
near the walls) as [x, y, op] floor marks (d one step down, s two steps down, k crack, u one step up), and the Last Seat chequer marks.
The slate itself is the restored slate pattern run through the ruin dim in `keyframe_hall_ruined.py` (`SLATE_LEVEL`, `FLOORMAP`).
"""
import json
import os
import sys

import numpy as np

import hand_v6r7 as h7

R, px, sr, GL = h7.R, h7.px, h7.sr, h7.GL
OUTS = {}

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ruin")
MARKS = []
COUNT = {}
LX, LY = 560, 336  # the Larder floor top left


def line(p, q):
    (x0, y0), (x1, y1) = p, q
    n = max(abs(x1 - x0), abs(y1 - y0))
    return [(x0 + round((x1 - x0) * i / n), y0 + round((y1 - y0) * i / n)) for i in range(n + 1)] if n else [p]


def poly(pts, op, ox, oy, kind):
    for p, q in zip(pts, pts[1:]):
        for x, y in line(p, q):
            MARKS.append([ox + x, oy + y, op])
    COUNT[kind] = COUNT.get(kind, 0) + 1


def spans(rows, op, ox, oy, kind):
    for y, x0, x1 in rows:
        for x in range(x0, x1 + 1):
            MARKS.append([ox + x, oy + y, op])
    COUNT[kind] = COUNT.get(kind, 0) + 1


def rect(x0, y0, x1, y1, op, ox, oy, kind):
    spans([(y, x0, x1) for y in range(y0, y1 + 1)], op, ox, oy, kind)


def art(rows, name):
    a = np.zeros((len(rows), max(len(r) for r in rows)), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                a[y, x] = R[GL[ch]]
    OUTS[name] = a


# the Last Seat chequer: 7 columns by 10 rows of 16 px checks from (736, 112)
SX, SY = 736, 112


def check(c, r):
    return SX + 16 * c, SY + 16 * r


def main():
    if os.path.exists(os.path.join(OUT, "bh-q.png")):
        sys.exit("hand_v6r11 already ran")
    # ---- 1. Larder slate (room coordinates from the floor top left) ----
    # five cracks across flags (with a short branch on the first)
    poly([(10, 64), (13, 68), (12, 72), (17, 75), (19, 80)], "k", LX, LY, "slate cracks")
    poly([(13, 68), (9, 70), (5, 70)], "k", LX, LY, "slate crack branches")
    poly([(8, 84), (12, 88), (11, 94), (16, 99), (15, 104), (20, 110)], "k", LX, LY, "slate cracks")
    poly([(100, 15), (103, 20), (101, 25), (106, 31)], "k", LX, LY, "slate cracks")
    poly([(98, 80), (101, 86), (100, 93), (104, 98)], "k", LX, LY, "slate cracks")
    poly([(50, 2), (52, 7), (51, 12), (55, 16)], "k", LX, LY, "slate cracks")
    # a missing corner on the flag at the lower right of the left aisle strip, one at the upper left of the right flag (bare dark, dim ring)
    spans([(74, 34, 35), (75, 33, 35), (76, 32, 35), (77, 31, 35), (78, 30, 35), (79, 29, 34), (80, 28, 33)], "s", LX, LY, "missing corners")
    spans([(73, 32, 34), (74, 31, 33), (75, 30, 32), (76, 29, 31), (77, 28, 30), (78, 27, 29), (79, 26, 28)], "d", LX, LY, "missing corner rims")
    spans([(80, 94, 99), (81, 94, 98), (82, 94, 97), (83, 94, 96), (84, 94, 95)], "s", LX, LY, "missing corners")
    spans([(80, 100, 101), (81, 99, 100), (82, 98, 99), (83, 97, 98), (84, 96, 97), (85, 94, 95)], "d", LX, LY, "missing corner rims")
    # one sunk flag: stepped down, a dark rim on its top and left
    rect(48, 19, 61, 28, "d", LX, LY, "sunk flags")
    rect(47, 18, 62, 18, "s", LX, LY, "sunk flag rims")
    rect(47, 19, 47, 29, "s", LX, LY, "sunk flag rims")
    # grime in the joints near the walls
    for r in ((36, 2, 42, 13), (85, 2, 92, 13), (37, 112, 45, 125), (82, 112, 91, 125), (133, 16, 141, 30), (133, 66, 142, 79), (2, 38, 12, 60),
              (132, 112, 140, 125), (0, 100, 3, 124), (140, 2, 143, 14)):
        rect(*r, "d", LX, LY, "joint grime")
    # ---- 3. the Last Seat chequer: five checks sunk to bare joint (dark core, dim ring), two cracks across checks ----
    for c, r in ((2, 2), (4, 4), (3, 6), (1, 8), (0, 5)):
        x, y = check(c, r)
        rect(2, 2, 13, 13, "s", x, y, "sunk checks")
        spans([(1, 1, 14), (14, 1, 14)] + [(i, 1, 1) for i in range(2, 14)] + [(i, 14, 14) for i in range(2, 14)], "d", x, y, "sunk check rims")
    x, y = check(5, 3)
    poly([(1, 0), (4, 4), (3, 8), (9, 11), (12, 15)], "k", x, y, "check cracks")
    x, y = check(2, 7)
    poly([(0, 2), (5, 6), (4, 10), (11, 13), (15, 14)], "k", x, y, "check cracks")
    json.dump(sorted(MARKS), open(os.path.join(HERE, "marks-v6r11.json"), "w"))
    # ---- 4/5. plank gaps: two for the Shelf (bh-q, bh-r), a long one and a slanted one for the Hearth room (bh-s, bh-t), a turned copy of bh-g ----
    art([".opqqpppqppqqppqpppqppqo",
         "otjjjjjjtjjjjjjjjjjjjjjjppo",
         "ojjjtjjjjjjjjjjtjjjjjjjjjjpo",
         ".ojjjjjjjjtjjjjjjjjjjjtjjjoo",
         "..ooootpoooojjjjoooootoooo",
         "........t.....o.....t...."], "bh-q")
    art(["..opqqppo.........",
         ".otjjjjjjpo.......",
         "ojjtjjjjjjjppo....",
         ".ooojjjjjtjjjjpo..",
         "....ooojjjjjjjjjpo",
         "........ooojjjjjjo",
         "...........ooooooo"], "bh-r")
    art([".opqqppqpppqqpppqppqqpppqpppqqppqpppqpo",
         "otjjjjjjjtjjjjjjjjjjjjtjjjjjjjjjjjjjjppo",
         "ojjjtjjjjjjjjjjjjjjjtjjjjjjjjjjjjjtjjjjjpo",
         ".ojjjjjjjjtjjjjjjjjjjjjjjjjjjjjjjjjjjjoo.",
         "..ooootpoooojjjjoooooootooooooooooojjoo..",
         "..........t.....o.....t............t...."], "bh-s")
    art(["...opqqppo..........",
         "..otjjjjjjpo........",
         ".ojjjtjjjjjjppo.....",
         "ojjjjjjjjjjjjjjppo..",
         ".ooojjjjjtjjjjjjjppo",
         ".....ooojjjjjjjjjjjo",
         "........ooojjjtjjjjo",
         "...........oootoooo."], "bh-t")
    t = sr.load_all()
    OUTS["bh-g-t"] = t["bh-g"].T.copy()
    for n, a in OUTS.items():
        px.write_indexed(a, os.path.join(OUT, n + ".png"))
    COUNT["pieces"] = len(OUTS)
    print(len(MARKS), "marks", COUNT)


if __name__ == "__main__":
    main()

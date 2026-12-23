#!/usr/bin/env python3
"""story-hall-seed: the props of the six hall scenes (note 143 A1, note 144 "Built: C2").

One indexed picture per prop kind, objects/story-<kind>.png, at about the size of the stand-in
rectangles in src/scenes/story-props.ts, so the scenes' marks still fit. The long table's
plates are fourteen places a side of the one plate. The shape pass (story-hall-shape-pass.py)
follows. Run from art-source/:
    python3 objects/story-hall-seed.py --force && python3 objects/story-hall-shape-pass.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402


def ramp(name, chars, first=0):
    return {c: px.INDEX_OF[(name, first + i)] for i, c in enumerate(chars)}


INK = {".": 0}
INK.update(ramp("stone", "kKsSW"))  # k the outline, W the lit stone
INK.update(ramp("timber", "tTuUv"))  # weathered grey brown wood
INK.update(ramp("siding", "hijmnopq"))  # warm wood
INK.update(ramp("cream", "ABCDE"))  # linen, paper, cheese rind
INK["F"] = px.INDEX_OF[("cream", 4)]
INK.update({"r": px.INDEX_OF[("cloth", 1)], "R": px.INDEX_OF[("cloth", 3)], "P": px.INDEX_OF[("cloth", 5)]})
INK.update(ramp("gold", "01234"))
INK.update({"V": px.INDEX_OF[("amber", 2)], "X": px.INDEX_OF[("amber", 3)], "Y": px.INDEX_OF[("amber", 4)]})
INK.update(ramp("leaf", "xyz", 1))
INK.update({"l": px.INDEX_OF[("silver", 1)], "L": px.INDEX_OF[("silver", 3)], "M": px.INDEX_OF[("silver", 5)]})
INK.update({"g": px.INDEX_OF[("glass", 1)], "G": px.INDEX_OF[("glass", 2)], "Z": px.INDEX_OF[("glass", 3)]})
INK.update({"a": px.INDEX_OF[("water", 2)], "b": px.INDEX_OF[("water", 3)],
            "c": px.INDEX_OF[("water", 5)], "d": px.INDEX_OF[("water", 7)]})


def pic(rows):
    width = max(len(r) for r in rows)
    a = np.zeros((len(rows), width), np.uint8)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            a[y, x] = INK[c]
    return a


def lines(w, h, painted):
    """A picture built from a list of (x, y, row) strokes."""
    rows = [["."] * w for _ in range(h)]
    for x, y, run in painted:
        for i, c in enumerate(run):
            if c != " " and 0 <= x + i < w and 0 <= y < h:
                rows[y][x + i] = c
    return ["".join(r) for r in rows]


def hat(dark, mid, light):
    return [
        "...kkkkk...",
        "..k" + light * 3 + mid * 2 + "k..",
        "..k" + mid * 4 + dark + "k..",
        "..k11111k..",
        ".kk" + mid * 4 + dark + "kk.",
        "k" + light * 3 + mid * 4 + dark * 2 + "k",
        ".kkkkkkkkk.",
    ]


def jar(filling):
    return [
        "..CED..",
        ".CEEDC.",
        "..hmh..",
        ".kZGgk.",
        *["kZ" + row + "gk" for row in filling],
        ".kgggk.",
        "..kkk..",
    ]


# The peg rail stands on two uprights, its pegs up; the bent iron nail is driven in its end.
PEGS = [(1, 4, "k" * 62), (1, 5, "k" + "m" * 60 + "k"), (1, 6, "k" + "j" * 60 + "k"), (1, 7, "k" * 62)]
for n in range(11):
    PEGS += [(3 + n * 5, 0, "kk"), (3 + n * 5, 1, "kok"), (3 + n * 5, 2, "kok"), (3 + n * 5, 3, "knk")]
for x in (3, 58):
    PEGS += [(x, y, "kmjk") for y in range(8, 18)] + [(x - 3, 18, "kmmmmmmmk"), (x - 3, 19, "k" * 9)]
PEGS += [(62, 0, "kkk"), (61, 1, "kLSk"), (60, 2, "kLk"), (60, 3, "kLk"), (60, 4, "kl")]

PROPS = {
    # The doorstop is the crown stone: a wedge, broad at the top, narrow at the foot.
    "doorstop": [
        "..........kkk",
        ".......kkkWWk",
        "....kkkWWWWWk",
        ".kkkWWWWWWWSk",
        "kWWWWSSSSSSsk",
        "kSSSSSSSSSssk",
        "kSSSSSSSsssKk",
        "kkkkkkkkkkkkk",
    ],
    "cheese": [
        "....kkkkk....",
        "..kk11111kk..",
        ".k113333311k.",
        ".k134444431k.",
        "k13444443331k",
        "k13444444331k",
        "k13344443331k",
        "k13334433331k",
        "k13333333321k",
        ".k133333321k.",
        ".k112333211k.",
        "..kk11111kk..",
        "....kkkkk....",
    ],
    "crate": [
        "...y..z.y.....",
        "..xyzxyzzyx...",
        ".xyzzyxyyzyx..",
        "kkkkkkkkkkkkkk",
        "kqppppppppppok",
        "kpkkkkkkkkkkmk",
        "kpknnnnnnnnkmk",
        "kpkkkkkkkkkkmk",
        "kpkmmmmmmmmkmk",
        "kpkkkkkkkkkkmk",
        "kpjjjjjjjjjjmk",
        "kjjjjjjjjjjjjk",
        "kkkkkkkkkkkkkk",
    ],
    "broom": [
        "...kk...",
        "...pmk..",
        "...pmk..",
        "...pmk..",
        "...pmk..",
        "...pmk..",
        "...pmk..",
        "...pmk..",
        "...pmk..",
        "...pmk..",
        "...pmk..",
        "..krRk..",
        "..k32k..",
        ".k3232k.",
        ".k3432k.",
        "k343232k",
        "k343231k",
        "k242231k",
        "k2.21.1k",
        ".k.k..k.",
    ],
    "jar-garlic": jar(["EFEg", "DEDC", "EDEF", "CFDE"])[:],
    "jar-mint": jar(["yzyx", "zyxz", "xzzy", "yxyx"])[:],
    "shelf": lines(72, 7, [(0, 0, "k" * 72), (0, 1, "k" + "p" * 70 + "k"), (0, 2, "k" + "n" * 70 + "k"),
                           (0, 3, "k" * 72)]
                   + [(x, 4, "kmjk") for x in (7, 34, 61)] + [(x, 5, "kjk") for x in (7, 34, 61)]
                   + [(x, 6, "kk") for x in (7, 34, 61)]),
    "hooks": lines(64, 11, [(0, 0, "k" * 64), (0, 1, "k" + "n" * 62 + "k"), (0, 2, "k" + "j" * 62 + "k"),
                            (0, 3, "k" * 64)]
                   # a J each: a two pixel stem, a round curl to one side and a pointed tip turned up
                   + [(3 + n * 7, y, run) for n in range(9) for y, run in
                      ((3, "  kMk "), (4, "  kMk "), (5, "  kMk "), (6, "k kMk "), (7, "Lk kMk"),
                       (8, "kMkkMk"), (9, " kMMk "), (10, "  kk  "))]),
    "apron": [
        "..r....r..",
        "..r....r..",
        "..kkkkkk..",
        "..kEEEDk..",
        "..kEEEDk..",
        "rrkRRRrkrr",
        ".kEEEEEDk.",
        ".kEEEEEDk.",
        "kEEkkkkEDk",
        "kEEkDDkEDk",
        "kEEEEEEEDk",
        "kDDDDDDDCk",
        ".kkkkkkkk.",
    ],
    "water": lines(24, 20, [(0, y, "a" * 24) for y in range(2)] + [(0, y, "b" * 24) for y in range(2, 20)]
                   + [(0, 0, "d" * 24), (0, 1, "c" * 7), (10, 1, "c" * 9)]
                   + [(x, y, run) for x, y, run in ((3, 5, "ccc"), (14, 4, "cccc"), (8, 9, "ccccc"),
                                                    (17, 11, "cc"), (2, 13, "cccc"), (12, 15, "ccc"), (6, 18, "aaaa"),
                                                    (16, 17, "aaaaa"), (1, 8, "aaa"), (18, 7, "aaaa"))]),
    "fish": [
        "....................",
        "..kkkk..............",
        "k.kYXXk.............",
        "kXkXXkXk............",
        "kk.kVVk.............",
        "....kk.....kkkk.....",
        "..........k4333k.k..",
        "..........k3k32kk3k.",
        "...kkkk....k222k.kk.",
        "..kLMMMk....kkk.....",
        "k.kLkLLk............",
        "kLkLLLk.............",
        "kk.kkk..............",
    ],
    "chain": [
        ".LLL.",
        "L...l",
        "L...l",
        ".lll.",
        "..L..",
        "..l..",
        ".LLL.",
        "L...l",
        "L...l",
        ".lll.",
        "..L..",
        "..l..",
        ".LLL.",
        "L...l",
        ".lll.",
        ".YYY.",
        "Y...X",
        "Y...X",
        ".XXX.",
    ],
    "rivermarks": [
        "kkkkkkkkk",
        "kWWWWWWSk",
        "kWSSSSSsk",
        "kWkkkkSsk",
        "kWSSSSSsk",
        "kWkkSSSsk",
        "kWSSSSSsk",
        "kWkkSSSsk",
        "kWSSSSSsk",
        "kWkkkkSsk",
        "kWSSSSSsk",
        "kWkkSSSsk",
        "kWSSSSSsk",
        "kWkkSSSsk",
        "kbSSSSSsk",
        "kbkkkkbsk",
        "kbbbbbbak",
        "kbkkbbbak",
        "kbbbbbbak",
        "kbkkbbbak",
        "kaaaaaaak",
        "kaaaaaaak",
        "kaaaaaaak",
        "kkkkkkkkk",
    ],
    "bellows": [
        "kk..............",
        "kqkk............",
        ".kkqkkkk........",
        "...kppppkkk.....",
        "..kppqqpppnkk...",
        "..kpqppppppnnkkk",
        "..kpppppppnnkLLk",
        "..knnnnnnnnkkkkk",
        "..khththhthk....",
        "...kkkkkkkk.....",
        ".kkmkk..........",
        "kmkk............",
        "kk..............",
    ],
    "soot": [
        "....sss.......",
        "..ssKKKs..ss..",
        ".sKKkkKKssKKs.",
        ".KKkkkkKKKkkKs",
        "sKkkkkkkkkkkkK",
        "KKkkkkkkkkkkKK",
        ".KkkkKkkkkkKK.",
        "..KKKKKkkKKK..",
        ".s....KKK...s.",
        ".........s....",
    ],
    "fire": [
        "...........V..........",
        "..........VXV.........",
        "..........VXV.........",
        ".....V...VXXV.........",
        "....VXV..VXYXV...V....",
        "....VXXV.VXYXV..VXV...",
        "...VXYXVVXY4YXVVXXV...",
        "..VXXY4XVXY44YXVXYXV..",
        "..VXY44YXY4444YXY4XV..",
        ".VVXY44444444444YXVV..",
        "..khVXY4444444YXVhhk..",
        ".knnnhhVXXXXVhhnnnnjk.",
        "khjjjjjnnhhnnjjjjjjhhk",
        ".kkkkkkkkkkkkkkkkkkkk.",
    ],
    "ladder": lines(12, 30, [(1, y, "kpjk") for y in range(30)] + [(8, y, "kpjk") for y in range(30)]
                    + [(4, y + dy, run) for y in (3, 9, 15, 21, 26) for dy, run in ((0, "kkkk"), (1, "pppp"), (2, "jjjj"), (3, "kkkk"))]
                    + [(1, 0, " kk "), (8, 0, " kk "), (1, 29, "kkkk"), (8, 29, "kkkk")]),
    "leaf": [
        "kkkkk..",
        "kFFFEk.",
        "kFuuFEk",
        "kFFFFDk",
        "kFuuuDk",
        "kFFFFDk",
        "kEuuDDk",
        "kkkkkkk",
    ],
    "paper": [
        "kkkkkkkk.",
        "kFFFFFFEk",
        "kFuuuuFEk",
        "kFFFFFFEk",
        "kFuuuFFkk",
        "kFFFFFkDk",
        "kkkkkkkk.",
    ],
    "pencil": [
        "kkkkkkk..",
        "kP4444Ek.",
        "kR3333DEk",
        "kkkkkkkk.",
    ],
    "pegs": lines(67, 20, PEGS),
    "hat-red": hat("r", "R", "P"),
    "hat-blue": ["...kkkkk...", "..kccbbbk..", "..kbbbbak..", "..k11111k..", ".kkbbbbakk.", "kcccbbbbaak", ".kkkkkkkkk."],
    "hat-green": hat("x", "y", "z"),
    "plate": [
        "..kkkkk..",
        ".kMMMMLk.",
        "kMLLLLMLk",
        "kLMMMMMlk",
        ".kkkkkkk.",
    ],
    "spoon": [
        ".kkk.....",
        "kMLlkkkkk",
        "kLLlLLLLk",
        ".kkkkkkk.",
    ],
    "chair": [
        ".........kkk",
        ".........kpk",
        ".........kpk",
        ".........kpk",
        ".........kpk",
        ".........kpk",
        ".........kpk",
        "kkkkkkkkkkpk",
        "kqqqqqqqqqqk",
        "kmmmmmmmmmmk",
        "kkkkkkkkkkkk",
        ".kpk....kpk.",
        ".kpk....kpk.",
        ".kkk....kkk.",
    ],
    "stool": [
        ".kkkkkkkk.",
        "kPPPPPPRRk",
        "kRRRRRRRrk",
        "kkkkkkkkkk",
        ".kpk.kkpk.",
        ".kpk.kmpk.",
        "kpk..kk.pk",
        "kkk....kkk",
    ],
    # Something small making its way along under the table cloth.
    "bulge": [
        "........kkkkk.........",
        "......kkPPPPRkk.......",
        "....kkPPPRRRRRRkk.....",
        "...kPPRRRRRRRRrRRk....",
        "..kPRRRrRRRRRRRrRRkk..",
        ".kPRRRrRRRRRRRRRrRRRk.",
        "kRRRRrRRRRRRRRRRRrRRrk",
        "4343434343434343434343",
    ],
}

if __name__ == "__main__":
    if "--force" not in sys.argv:
        sys.exit("the story-*.png are the source after the shape pass; --force to reseed")
    for name, rows in PROPS.items():
        px.write_indexed(pic(rows), os.path.join(HERE, f"story-{name}.png"))
    plate = pic(PROPS["plate"])
    table = np.zeros((22, 386), np.uint8)
    # The far row lies on the table's far edge, not on the bench behind it.
    for i in range(14):
        for y in (10, 17):
            table[y : y + plate.shape[0], i * 29 : i * 29 + plate.shape[1]] = plate
    px.write_indexed(table, os.path.join(HERE, "story-plates.png"))
    print("wrote", len(PROPS) + 1, "hall props")

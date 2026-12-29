"""F154c (note 154): the five small ornaments and the two keepsake lamps, drawn by hand.

Nine pictures into `ornaments/`. Every letter is one pixel; `#` is the shared warm outline and
each piece names its other letters as palette tokens (`tools/px.py`). The lit lamps are the
same rows as the unlit ones: only the letters of flame, glass and near glow change colour.
`export.py` packs the pictures. The PNGs are the source once the shape pass has edited them,
so a picture that exists is left alone unless `--force` is given.

    python3 art-source/furniture/hand_f154c.py [--force]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

OUT = os.path.join(HERE, "ornaments")
OAK = {"1": "H1", "2": "H2", "3": "H3", "4": "H4", "5": "H5", "6": "H6"}
BRASS = {"a": "g4", "b": "g3", "c": "g2", "d": "g1", "e": "g0"}
IRON = {"A": "v4", "B": "v3", "C": "v2", "D": "v1"}

# Pim's prize for crossing the stones: a child's painted top at rest, leaning on its point.
# Oak peg, red shoulder, yellow band, blue belly, brass tip.
TOP = """
..........##....
.........#54#...
.........#43#...
......####32##..
....##rrrs###s#.
...#rRrrrsssst#.
..#rRrrrrssssst#
..#yyyrrrssssst#
..#xyyyyyyssstt#
..#ppxxyyyyzzz#.
...#pPppqxxzzz#.
...#ppppqqqqw#..
....##pqqqww#...
......##qw##....
.....#bc##......
.....###........
"""
TOP_COLOURS = {**OAK, **BRASS, "r": "c3", "R": "c5", "s": "c2", "t": "c1", "y": "g4", "x": "g3",
               "z": "g2", "p": "b3", "P": "b4", "q": "b2", "w": "b1"}

# The dish Toby's unseen shell sat on, empty now: a scallop, ribbed, pink where the shell lay.
SHELL_DISH = """
................
.....######.....
...##mm##mm##...
..#mmqpmmqpml#..
.#mqppmqqpmqpl#.
.#mqpqmqppmqpl#.
#mmpqqmqqpmqqpl#
#mqmpqpmqpqqpml#
#mqpmqqmqmqpmrl#
#lmqpmqmqmqmrrk#
.#lmqqmqmqmrrk#.
.#llmrrmmmrrlk#.
..##llrrrrrlk#..
...###llllk###..
...#mml##lkkk#..
....####.####...
"""
SHELL_COLOURS = {"m": "m4", "l": "m3", "k": "m2", "q": "A4", "p": "A5", "r": "A3"}

# The bowl the tide brought Thalwen: sea blue glaze, a pale wave round it, water still in it.
TIDE_BOWL = """
................
....########....
..##wwwwwwvv##..
.#ww########vu#.
#ww#kkkjjjjk#vu#
#wv#jjiiiijj#vu#
#wvv########vuu#
#qwwwvvvvvuuuss#
#qqpqqqqrrrrrss#
.#qffqqrffrrst#.
.#fggfffggfffg#.
.#rrrggrrrggst#.
..#rrrrrrssst#..
...##rrrsst##...
....#wvvuus#....
....########....
"""
BOWL_COLOURS = {"w": "X7", "v": "X6", "u": "X5", "h": "X7", "i": "X6", "j": "X5", "k": "X4",
                "p": "X6", "q": "X5", "r": "X4", "s": "X3", "t": "X2", "f": "m4", "g": "m3"}

# Wren's jar for fallen feathers, with the first one in: a wide necked glass jar, red thread
# round the neck, one long russet feather with a cream shaft and dark bars.
FEATHER_JAR = """
...........###..
.........##66#..
........#66n5#..
.......#665n4#..
......#665n44#..
......#33n333#..
.....#666n554#..
.....#66n554#...
.....#33n333#...
.....#6n5544#...
.....#5n554#....
......#n##......
......#n#.......
...###n######...
..#wg#n##gghh#..
...##########...
...#rrrsssst#...
...##########...
..#wgmggggghh#..
.#wwgmgggggghh#.
.#wggmggggggwh#.
.#wggmggggggwh#.
.#wgmggggggghh#.
.#wgmggggggghh#.
.#ggmgggggghhi#.
.#ggggggggwhhi#.
.#ghggggghhhii#.
..#hhhhhhhiii#..
...##########...
"""
JAR_COLOURS = {"n": "m4", "m": "M2", "6": "H5", "5": "H4", "4": "H3", "3": "M1",
               "w": "Q3", "g": "Q2", "h": "Q1", "i": "Q0", "r": "c3", "s": "c2", "t": "c1"}

# Thistle's reading stand: an open violet book leaning on a turned oak stand, one verse of four
# lines on it, a brass clip on each page and a ribbon hanging down.
BOOK_STAND = """
..#####..#####..
.#ppppq##ppppq#.
#vppppq##ppppqu#
#vpiiiq##piiiqu#
#vppppq##ppppqu#
#vpiipq##piipqu#
#vppppq##ppppqu#
#vppppq##ppppqu#
#vpppbq##pbppqu#
#vqqqbc##qbcqqu#
#vvvv##uu##uuuu#
################
#665555rs444433#
################
......#rs#......
......#rs#......
.....#5r443#....
.....###s##.....
......#543#.....
......#543#.....
.....#65443#....
......#543#.....
......#432#.....
....##54432##...
...#6655444332#.
...#5444333322#.
...############.
"""
STAND_COLOURS = {**OAK, **BRASS, "p": "m4", "q": "m3", "i": "Z1", "v": "Z3", "u": "Z1",
                 "r": "c3", "s": "c2"}

# The lamp makers' brass storm lamp: a carrying ring, a cap with vents, a round clear globe held
# by two side bars and an oil tank. The flame stands straight up.
STEADFAST = """
.....######.....
....#aaabbc#....
...#a######c#...
...#b#....#c#...
...#b######c#...
...#b#abbd#c#...
..####abcd####..
..#aabbbbccdd#..
.##############.
.#b#gghhhhii#d#.
.#b#gghffhhi#d#.
#ab#ghhffhhi#cd#
#b#gghhffhhhi#d#
#b#ghhfFFfhhi#d#
#b#ghhfFFfhhi#d#
#b#ghhfFFfhii#d#
#ab#hhhffhii#cd#
.#b#hhhkkhii#d#.
.##############.
..#aabbbbccdd#..
.#aabbbbbcccdd#.
.#abbbbbccccdd#.
.#bcccccccddde#.
.##############.
.#abbbbbcccccd#.
.##############.
"""
STEADFAST_COLOURS = {**BRASS, "k": "M1"}
STEADFAST_GLASS = (
    {"g": "Q3", "h": "Q2", "i": "Q1", "f": "Q2", "F": "Q2"},
    {"g": "w6", "h": "g4", "i": "W5", "f": "F6", "F": "y2"},
)

# Old Greencoat's small lantern: a worn iron frame with a peaked roof and a carrying loop, one wide
# pane of thick green glass and a stub of candle behind it.
GREEN_LANTERN = """
......####......
.....#ABBC#.....
.....#A##C#.....
.....#B##C#.....
.....##BC##.....
....#AABCCD#....
...#AABBCCCD#...
..#AABBBCCCDD#..
.##############.
..#AwgghhhiiC#..
..#AwggffhiiC#..
..#BgghffhiiC#..
..#BgghFFhijC#..
..#BghfFFfijD#..
..#BghfFFfijD#..
..#ChhhkkhijD#..
..#ChhikkiijD#..
.##############.
.#AABBBBCCCCDD#.
.##############.
"""
GREEN_COLOURS = {**IRON, "k": "m3"}
GREEN_GLASS = (
    {"w": "C5", "g": "C4", "h": "C3", "i": "C2", "j": "C1", "f": "C3", "F": "C3"},
    {"w": "y2", "g": "C5", "h": "C5", "i": "C4", "j": "C3", "f": "y2", "F": "w6"},
)


def picture(text, colours, h):
    """The letter rows as palette indices, 16 wide, standing on the bottom row."""
    rows = text.strip("\n").split("\n")
    colours = {"#": "M0", ".": "..", **colours}
    out = np.zeros((h, 16), np.uint8)
    for y, row in enumerate(rows):
        assert len(row) == 16, (y, row)
        for x, letter in enumerate(row):
            out[h - len(rows) + y, x] = px.TOKEN_INDEX[colours[letter]]
    return out


def pictures():
    yield "spinning-top-0", picture(TOP, TOP_COLOURS, 16)
    yield "shell-dish-0", picture(SHELL_DISH, SHELL_COLOURS, 16)
    yield "tide-bowl-0", picture(TIDE_BOWL, BOWL_COLOURS, 16)
    yield "feather-jar-0", picture(FEATHER_JAR, JAR_COLOURS, 32)
    yield "poetry-book-stand-0", picture(BOOK_STAND, STAND_COLOURS, 32)
    for lit, end in enumerate(("-0", "-0-lit")):
        yield "steadfast-lamp" + end, picture(
            STEADFAST, {**STEADFAST_COLOURS, **STEADFAST_GLASS[lit]}, 32)
        yield "green-glass-lantern" + end, picture(
            GREEN_LANTERN, {**GREEN_COLOURS, **GREEN_GLASS[lit]}, 32)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, idx in pictures():
        path = os.path.join(OUT, name + ".png")
        if os.path.exists(path) and "--force" not in sys.argv:
            print(name, "exists, left alone (the PNG is the source)")
            continue
        px.write_indexed(idx, path)
        print(name, idx.shape[1], idx.shape[0])


if __name__ == "__main__":
    main()

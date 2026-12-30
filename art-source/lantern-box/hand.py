"""The hand pass on the lantern box drafts: pixels placed by hand over the seed's PNGs.

Cabinet frames start from the draft as committed at SEED (read with `git show`); the pieces
redrawn whole are grids here. A run always gives the same result. After this pass the PNGs
are the source and `seed.py` stays frozen.

    python3 art-source/lantern-box/hand.py
"""
import io
import math
import os
import subprocess

import numpy as np
from PIL import Image

from kit import IDX, ROOT, canvas, dot, grid, layer, path, rect, write

SEED = "3d5fa8a5"


def draft(name):
    rel = os.path.relpath(path(name), ROOT)
    data = subprocess.run(["git", "show", f"{SEED}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)), np.uint8)


# ---------------------------------------------------------------- the cabinet
WALKER = [  # one lamplighter in a brimmed hat, the lantern hung from an outstretched arm
    "..###.....",
    ".#####....",
    "..##......",
    ".####.....",
    ".########.",
    ".###....#.",
    ".###......",
    ".###......",
]
LANTERN = ["###", "#F#", "###"]  # apart from the body, so it reads as a thing held
STEPS = (  # two rows: stride, weight, passing
    [".#..#.", "##..##"], [".#..#.", ".#..##"], ["..##..", "..###."],
)


def cabinet(frame):
    a = draft(f"lantern-box-{frame}")
    breath = (0, 1, 2, 3, 2, 1)[frame]
    # an amber paper screen in a brass bezel with a dark inner line
    rect(a, "i", 6, 20, 24, 34)
    rect(a, "o", 6, 20, 24, 20)
    rect(a, "o", 6, 21, 6, 33)
    rect(a, "u", 24, 21, 24, 34)
    dot(a, "p", (6, 20), (7, 20), (6, 21))
    # the light pools round the lantern, the only bright thing on the paper
    for y in range(21, 34):
        for x in range(7, 24):
            d = (x - 16) ** 2 + (y - 29) ** 2
            a[y, x] = IDX["g" if d < 8 + breath * 3 else "y" if d < 30 + breath * 6 else "A"]
    rect(a, "#", 7, 32, 23, 33)
    layer(a, [".#.", "###", "#z#", "###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"], 20, 22)
    bob = 1 if frame in (1, 4) else 0
    layer(a, WALKER, 8, 22 + bob)
    layer(a, LANTERN, 15, 28 + bob)
    legs = STEPS[frame % 3]
    layer(a, legs[1:] if bob else legs, 8, 30 + bob)
    # the glow spills on the bezel and the chimney slot as it breathes
    if breath >= 2:
        dot(a, "p", (15, 20), (14, 20), (16, 20), (6, 27), (6, 28))
    if breath == 3:
        dot(a, "p", (13, 20), (17, 20), (6, 26), (6, 29))
    write(f"lantern-box-{frame}", a)


def icon():
    write("icon-lantern-box", grid(16, 16, [
        "......OOOO......",
        ".....OoppiO.....",
        "...OOOOrrOOOO...",
        "..OttrreeeewwO..",
        ".OoooooooooooiO.",
        "..OiyyyyZyyygiO.",
        "..OiyyyZZyyygiOO",
        "..OiyyZzzZyygi4O",
        "..OiyZzaazZygi2O",
        "..OiyZagFaZygiKO",
        "..OiyZzggzZygiKO",
        "..OiyyZZZZyygiO.",
        ".OT##########rO.",
        ".OTTTTTTTTTTrrO.",
        ".OJeeeoioeeeeJO.",
        ".ObbOOOOOOOObbO.",
    ]))


# ---------------------------------------------------------------- the hero
# 24 by 24, facing right. The hit box is x 6..12; the feet stand on row 23.
BODY = [  # rows 3..16: a brimmed travel hat, a long nose, a coat, the near arm held out
    "........####............",
    ".......######...........",
    ".......######...........",
    ".....###########........",
    "........####............",
    "........#####...........",
    "........####............",
    ".......ZZZZ.............",
    "......######............",
    "......#######...........",
    "......#####.##..........",
    "......#####...#.........",
    "......######............",
    ".....########...........",
]


def _spans(*rows):
    """(y, x0, x1) spans as points."""
    return [(x, y) for y, x0, x1 in rows for x in range(x0, x1 + 1)]


CAPE = {  # the short tail of the scarf trailing behind, with the body at rest
    "down": _spans((10, 5, 6), (11, 5, 5), (12, 4, 5)),
    "flat": _spans((10, 4, 6), (11, 3, 4)),
    "up": _spans((8, 3, 3), (9, 4, 5), (10, 5, 6)),
    "high": _spans((7, 4, 4), (8, 4, 5), (9, 5, 6), (10, 6, 6)),
}
POLE = [(14, 14), (15, 13), (14, 13), (15, 12), (16, 11), (16, 10), (17, 9), (17, 8), (18, 7),
        (18, 6), (19, 5), (20, 5), (21, 5)]
LIT = ["..#..", "#####", "#gFg#", "#yFy#", "#yyy#", "#####"]
OUT = ["..#..", ".###.", "#...#", "#.#.#", "#...#", ".###."]


def hero(legs, dy=0, swing=0, cape="down", lit=True):
    """`legs` hang from row 17 + `dy`, as the body and lantern do."""
    a = canvas(24, 24)
    layer(a, BODY, 0, 3 + dy)
    for x, y in CAPE[cape]:
        dot(a, "Z", (x, y + dy))
    layer(a, legs, 0, 17 + dy)
    for x, y in POLE:
        dot(a, "#", (x, y + dy))
    layer(a, LIT if lit else OUT, 19 + swing, 6 + dy)
    if not lit:  # no flame, and a thread of smoke
        dot(a, "#", (22, 5), (22, 4), (21, 3), (22, 2), (23, 1), (23, 0))
    return a


HIP = ".......####............."
# `#` is the near leg, `f` the far leg, one step lighter
STRIDE = [HIP, "......ff.##.............", ".....ff...##............",
          "....ff.....##...........", "...ff......##...........",
          "..ff........##..........", "..f.........###........."]
DOWN = [HIP, "......ff.###............", ".....ff...##............",
        "..ffff....##............", "..f.......##............", ".........###............"]
PASS = [HIP, "........##ff............", "........##.ff...........",
        "........##..ff..........", "........##.ff...........", "........##ff............",
        "........##..............", "........###............."]


def far_leads(rows):
    """The same step with the far leg in front."""
    return [rows[0]] + [r.translate(str.maketrans("#f", "f#")) for r in rows[1:]]


RUN = [STRIDE, DOWN, PASS, far_leads(STRIDE), far_leads(DOWN), far_leads(PASS)]


def heroes():
    for i, (dy, swing, cape) in enumerate(((0, 0, "flat"), (1, -1, "up"), (-1, -1, "flat"),
                                           (0, 0, "flat"), (1, -1, "up"), (-1, -1, "flat"))):
        write(f"hero-run-{i}", hero(RUN[i], dy, swing, cape))
    write("hero-rise", hero([HIP, "......ff.####...........", ".....ff...#####.........",
                             "....ff......##..........", "...ff.......##..........",
                             "..ff.......###.........."], -1, -1, "down"))
    write("hero-fall", hero([HIP, "......ff.###............", ".....ff....##...........",
                             ".....ff.....##..........", "....ff......##..........",
                             "....fff.....###........."], -1, 0, "high"))
    write("hero-land", hero([".....fff####............", "...fff.....###..........",
                             "...ff........##.........", "..fff.......###........."],
                            3, 0, "up"))
    stand = [".......ff.##............"] * 6 + [".......fff###..........."]
    write("hero-idle-0", hero(stand, 0, 0, "down"))
    write("hero-idle-1", hero(stand[1:], 1, -1, "down"))
    write("hero-out", hero(stand[1:], 1, 0, "down", lit=False))


# ---------------------------------------------------------------- pickups and road
def rim(rows):
    """A light edge along the top and sides of a shape, so it reads against the dark ground."""
    def empty(x, y):
        return y < 0 or x < 0 or x >= len(rows[0]) or rows[y][x] == "."
    return ["".join("A" if c != "." and (empty(x, y - 1) or empty(x - 1, y) or empty(x + 1, y))
                    else c for x, c in enumerate(row)) for y, row in enumerate(rows)]


def moths():
    wings = (  # four round lobes held up, two feelers, a thin body
        [".....#....#.....", "......#..#......", ".###...##...###.", "#FFF#..##..#FFF#",
         "#FFFF#.##.#FFFF#", "#FFgFF####FFgFF#", ".#FFFF####FFFF#.", "..####.##.####..",
         "..#yyy####yyy#..", "..#yyy#..#yyy#..", "...###....###..."],
        [".....#....#.....", "..##..#..#..##..", ".#FF#..##..#FF#.", ".#FFF#.##.#FFF#.",
         ".#FgFF####FFgF#.", ".#FFFF####FFFF#.", "..#FFF####FFF#..", "...###.##.###...",
         "...#yy####yy#...", "...#yy#..#yy#...", "....##....##...."],
        [".....#....#.....", "....#.#..#.#....", "..#FF#.##.#FF#..", "..#FFF####FFF#..",
         "..#FgF####FgF#..", "..#FFF####FFF#..", "...#FF####FF#...", "....##.##.##....",
         "...#yy#..#yy#...", "...#yy#..#yy#...", "....##....##...."],
    )
    for i, w in enumerate(wings):
        write(f"moth-{i}", grid(16, 14, w, 0, 1))
    a = grid(16, 14, wings[0], 0, 1)
    pad = np.pad(a > 0, 1)
    inner = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    a[inner] = 0
    a[a > 0] = IDX["#"]
    a[6:11, 7:9] = IDX["#"]  # the body stays, so the empty place still reads as a moth
    a[a == IDX["#"]] = IDX["f"]  # a thinner line than a caught one
    write("moth-empty", a)
    caught = ["".join({"F": "z", "g": "a", "y": "a"}.get(c, c) for c in row) for row in wings[0]]
    write("moth-caught", grid(16, 14, caught, 0, 1))


def small():
    write("flame-icon", grid(9, 12, [
        "....#....", "...##....", "...#z#...", "..#zz#.#.", ".#zzz##z#", ".#zzazzz#",
        "#zzaaazz#", "#zaayaaz#", "#zayygaz#", "#zagFgaz#", ".#agFga#.", "..#####..",
    ]))
    write("oil-flask", grid(12, 12, [
        ".....##.....", "....####....", ".....##.....", "....#..#....", "...#....#...",
        "..#......#..", ".#gggggggg#.", ".#gFyyyyyy#.", ".#gyyyyyyy#.", ".#yyyyyyya#.",
        "..########..",
    ]))
    stones = (  # solid boulders about 10 high, one dim facet each so no edge breaks up
        ["....####....", "..########..", ".###ZZ#####.", ".##Z########", "############",
         "############", "############", "############", "############", "############"],
        ["...####.....", "..#######...", ".##ZZ#####..", ".#Z########.", ".##########.",
         "###########.", "############", "############", "############", "############"],
        ["......####..", ".....######.", "..#####ZZ##.", ".###########", "##ZZ########",
         "#Z##########", "############", "############", "############", "############"],
    )
    for i, s in enumerate(stones):
        write(f"stone-{i}", grid(12, 10, rim(s)))
    # cracked road: a broken light rim, light crack lines and blunt crumbs under it, no points
    slabs = (
        ["AAAAAAA.AAAAAA", "######A#######", "#####A########", "#####AA#######",
         "#######A######", "######A####AA#", "###..#A###..##", "##....####....",
         "..............", "...##.....##..", "...##........."],
        ["AAA#AAA.AAAAAA", "###A##.A##A###", "##A##.A###.A##", "##A##.AA###A##",
         "###A###.A##A##", "##.A##.A###.A#", "##..#..A##..##", "#.....###.....",
         "..............", "..##.....##...", "..##.....##.##", ".......##...##"],
        ["..............", "AAA.......AAA.", "####..AAA.####", "###...####..##",
         "......####....", ".AA...........", ".###......AA..", ".###.....####.",
         "..........###.", "....AA........", "....##....##..", "..........##.."],
    )
    for i, s in enumerate(slabs):
        write(f"crumble-{i}", grid(14, 12, s))
    # a raft: two logs seen from the side, lashed with rope, the sawn ends showing their rings
    left = ["..############", ".#ZZ##ii######", "#Z##Z#ii######", ".#ZZ##iiZZ####",
            "..ZZZZiiZZZZZZ", ".#ZZ##ii######", "#Z##Z#ii##ZZ##", ".#ZZ##ii######",
            "..############"]
    write("board-left", grid(14, 12, left))
    write("board-mid", grid(14, 12, [
        "##############", "######ii######", "######ii######", "##ZZ##ii######",
        "ZZZZZZiiZZZZZZ", "######ii######", "######ii##ZZ##", "######ii######",
        "##############"]))
    right = grid(14, 12, left)[:, ::-1].copy()
    write("board-right", right)


def water():
    """The river the raft floats on: ink and light, drawn see through over the backdrop. The
    ripples move 14 pixels in three frames, so the strip tiles and loops."""
    rows = ["..###.........", "#######...####", "##############", "####FF########",
            "##############", "##############", "##############", "##########FF##"]
    a = grid(14, 8, rows)
    for i, shift in enumerate((0, 5, 9)):
        write(f"water-{i}", np.roll(a, shift, axis=1))


def flags():
    """A long pennant that ripples outwards."""
    for f in range(3):
        a = canvas(20, 48)
        rect(a, "#", 2, 3, 3, 47)
        layer(a, [".##.", "####", ".##."], 1, 0)
        for i in range(15):
            wave = round(1.3 * math.sin(i / 3.0 - f * 2.0944) * min(1, i / 5))
            h = max(1, 11 - (i * 2 + 1) // 3)
            top = 4 + wave + (11 - h) // 2
            rect(a, "#", 4 + i, top, 4 + i, top + h - 1)
        rect(a, "#", 1, 46, 4, 47)
        write(f"flag-right-{f}", a)
        write(f"flag-left-{f}", a[:, ::-1].copy())


def far():
    write("far-milestone", grid(16, 24, [  # a square waymark with an arrow cut through it
        "..############..",
        "..############..",
        "...##########...",
        "...#####.####...",
        "...#####..###...",
        "...##......##...",
        "...#####..###...",
        "...#####.####...",
        "...##########...",
        "...##########...",
        "...##########...",
        "..############..",
        ".##############.",
    ], 0, 11))
    # two road pillars and the broken wall between them
    a = canvas(40, 40)
    for x0, top in ((3, 6), (29, 15)):  # shaft, necking and a square cap
        rect(a, "#", x0, top + 5, x0 + 7, 39)
        rect(a, "#", x0 + 1, top + 4, x0 + 6, top + 4)
        rect(a, "#", x0 - 2, top, x0 + 9, top + 3)
        rect(a, ".", x0, top + 14, x0 + 7, top + 14)
    rect(a, ".", 36, 15, 38, 16)  # the shorter cap has lost a corner
    rect(a, ".", 38, 17, 38, 17)
    for x0, y0, x1 in ((11, 27, 13), (14, 29, 17), (18, 33, 20), (21, 31, 23), (24, 35, 26)):
        rect(a, "#", x0, y0, x1, 39)
    rect(a, "#", 27, 37, 28, 39)
    rect(a, ".", 11, 34, 17, 34)
    rect(a, "#", 0, 39, 39, 39)
    write("far-stones", a)
    write("far-cairn", grid(20, 24, [  # fat stones set off centre, each resting on a narrow seat
        ".........####.......",
        "........######......",
        "........######......",
        "..........##........",
        "......########......",
        "....###########.....",
        "....###########.....",
        "......########......",
        "..........###.......",
        ".......##########...",
        ".....#############..",
        "....##############..",
        ".....############...",
        ".......###..........",
        "...######...######..",
        ".########..########.",
        "#########.##########",
        "#########.##########",
        ".########..########.",
        "...#####.....#####..",
    ], 0, 4))


def main():
    for i in range(6):
        cabinet(i)
    icon()
    heroes()
    moths()
    small()
    water()
    flags()
    far()


if __name__ == "__main__":
    main()

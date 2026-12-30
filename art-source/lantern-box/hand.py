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
WALKER = [  # 10 wide: a hooded figure, its lantern hung from the tip of a short stick
    "..##......",
    ".###y.....",
    "..##...##.",
    ".###..#.#.",
    "#####..###",
    "####...#F#",
    ".##....###",
]
STEPS = (  # two rows: stride, weight, passing
    [".##.##.", "##...##"], [".##.#..", ".#..##."], ["..##...", "..###.."],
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
    for y in range(21, 34):
        for x in range(7, 24):
            d = ((x - 15) / 1.3) ** 2 + (y - 26) ** 2
            a[y, x] = IDX["g" if d < 4 + breath * 4 else "y" if d < 22 + breath * 6
                          else "A" if d < 52 + breath * 6 else "a"]
    rect(a, "#", 7, 32, 23, 33)
    for x in range(7, 24):
        if (x + frame) % 6 == 0:
            dot(a, "#", (x, 31))
    layer(a, [".#.", "###", "#z#", "###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"], 20, 22)
    bob = 1 if frame in (1, 4) else 0
    layer(a, WALKER, 9, 23 + bob)
    legs = STEPS[frame % 3]
    layer(a, legs[1:] if bob else legs, 9, 30 + bob)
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
        "......OKJO......",
        "...OOOOrrOOOO...",
        "..OttrreeeewwO..",
        ".OoooooooooooiO.",
        "..OiiiiiiiiiiO..",
        "..OiA##AAAAAiOOO",
        "..OiA##yAA#AiO4O",
        "..OiA###A#gAiO2O",
        "..Oi###A#gFgiOKO",
        "..OiA#A#AAgAiOKO",
        "..Oi########iOO.",
        ".OTTTTTTTTTTrrO.",
        ".OJeeeoioeeeeJO.",
        ".ObbOOOOOOOObbO.",
    ]))


# ---------------------------------------------------------------- the hero
# 24 by 24, facing right. The hit box is x 6..12; the feet stand on row 23.
BODY = [  # rows 3..16
    ".....##.................",
    "......#####.............",
    ".......#####............",
    "......########..........",
    "......######g...........",
    "......#####gg...........",
    "......######g...........",
    ".......#####............",
    "........###.............",
    "......######............",
    "....##########..........",
    "....##########..........",
    "......######............",
    "......######............",
]
def _spans(*rows):
    """(y, x0, x1) spans as points."""
    return [(x, y) for y, x0, x1 in rows for x in range(x0, x1 + 1)]


CAPE = {  # the cloak trailing behind the back, with the body at rest
    "down": _spans((13, 5, 5), (14, 4, 5), (15, 4, 5), (16, 3, 5), (17, 3, 4)),
    "flat": _spans((13, 4, 5), (14, 3, 6), (15, 2, 5), (16, 1, 3)),
    "up": _spans((11, 1, 2), (12, 1, 4), (13, 2, 5), (14, 4, 6)),
    "high": _spans((8, 1, 2), (9, 2, 3), (10, 2, 5), (11, 3, 5), (12, 4, 5), (13, 5, 5)),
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
        dot(a, "#", (x, y + dy))
    layer(a, legs, 0, 17 + dy)
    for x, y in POLE:
        dot(a, "#", (x, y + dy))
    layer(a, LIT if lit else OUT, 19 + swing, 6 + dy)
    if lit:
        dot(a, "g", (21 + swing, 13 + dy))
    else:  # no flame, no light on the face, and a thread of smoke
        for x, y in ((12, 7), (11, 8), (12, 8), (12, 9)):
            dot(a, ".", (x, y + dy))
        dot(a, "#", (11, 8 + dy), (22, 5), (22, 4), (21, 3), (22, 2), (23, 1), (23, 0))
    return a


HIP = "......#####............."
RUN = [
    # near leg: stride, weight coming down with the back foot kicked up, passing
    [HIP, ".....###.###............", "....##.....##...........", "...##.......##..........",
     "..##........##..........", ".##.........##..........", ".#..........###........."],
    [HIP, ".....###..###...........", "...###.....##...........", ".###.......##...........",
     ".#........##............", "..........###..........."],
    [HIP, "........####............", "........##.###..........", "........##...##.........",
     "........##..##..........", "........##.##...........", "........##..............",
     "........###............."],
    # the far leg leads: it is drawn thinner
    [HIP, ".....###.##.............", "....##.....#............", "...##.......#...........",
     "..##........#...........", ".##.........#...........", ".#..........##.........."],
    [HIP, ".....###..##............", "...###.....#............", ".###.......#............",
     ".#........#.............", "..........##............"],
    [HIP, "........####............", "........##..##..........", "........##....#.........",
     "........##...#..........", "........##..#...........", "........##..............",
     "........###............."],
]


def heroes():
    for i, (dy, swing, cape) in enumerate(((0, 0, "flat"), (1, -1, "up"), (-1, -1, "flat"),
                                           (0, 0, "down"), (1, 0, "up"), (-1, -1, "flat"))):
        write(f"hero-run-{i}", hero(RUN[i], dy, swing, cape))
    write("hero-rise", hero([HIP, ".....###.####...........", "....##....#####.........",
                             "...##.......##..........", "..##.......##...........",
                             ".##........###.........."], -1, -1, "down"))
    write("hero-fall", hero([HIP, "......##.###............", ".....##....##...........",
                             ".....##.....##..........", "....##......##..........",
                             "....###.....###........."], -1, 0, "high"))
    write("hero-land", hero(["....#####.#####.........", "..####......###.........",
                             "..##.........##.........", ".###.........###........"], 3, 0, "up"))
    stand = [".......##.##............"] * 6 + [".......###.###.........."]
    write("hero-idle-0", hero(stand, 0, 0, "down"))
    write("hero-idle-1", hero(stand[1:], 1, -1, "down"))
    write("hero-out", hero(stand[1:], 1, 0, "down", lit=False))


# ---------------------------------------------------------------- pickups and road
def moths():
    wings = (
        [".....#....#.....", "......#..#......", ".###...##...###.", "#FFF#..##..#FFF#",
         "#FgFF#.##.#FFgF#", ".#FFFF####FFFF#.", "..##FFg##gFF##..", "....#Fg##gF#....",
         ".....##..##....."],
        ["................", ".....#....#.....", "..###.#..#.###..", ".#FFF#.##.#FFF#.",
         "#FFgFF####FFgFF#", ".#FFFFg##gFFFF#.", "..####F##F####..", "....#FF##FF#....",
         ".....##..##....."],
        ["................", ".....#....#.....", "......#..#......", "....##.##.##....",
         "..##FF####FF##..", ".#FgFF####FFgF#.", "#FFFF#g##g#FFFF#", "#FF##..##..##FF#",
         ".##..........##."],
    )
    for i, w in enumerate(wings):
        write(f"moth-{i}", grid(16, 14, w, 0, 2))
    a = grid(16, 14, wings[1], 0, 2)
    pad = np.pad(a > 0, 1)
    inner = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    a[inner] = 0
    a[a > 0] = IDX["#"]
    a[7:11, 7:9] = IDX["#"]  # the body stays, so the empty place still reads as a moth
    write("moth-empty", a)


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
    stones = (  # a trip stone stands about 8 high over the road, its lit edge to the upper left
        ["....####....", "...#aa###...", "..#a######..", ".#a########.", ".#a########.",
         "#a#########.", "#a##########", "############", "############"],
        ["...###......", "..#aa##.....", ".#a#####....", ".#a######...", "#a#######...",
         "#a########..", "#a#####.#aa#", "########a###", "############"],
        [".....###....", "....#aa##...", "...#a####...", "...#a#####..", ".##.#a####..",
         "#aa#.#a###..", "#a###.##aa#.", "#a####.#a###", "############"],
    )
    for i, s in enumerate(stones):
        write(f"stone-{i}", grid(12, 10, s, 0, 1))
    slabs = (
        [".############.", ".############.", ".######a#####.", ".#####a######.", ".######a#####.",
         ".############.", "..##########..", "...###..###...", "....#....#...."],
        [".#####.######.", ".####a.a#####.", ".#####a.a####.", ".####a..a####.", ".####a.a####..",
         "..##a..a###...", "..###..a.##...", "...#.....##...", "..........#..."],
        [".####.........", ".#####...####.", "..##a#...#a###", "...##.....###.", "......##...#..",
         ".....#a##.....", "......##...#..", "..#.......##..", "...........#..", ".#....#......."],
    )
    for i, s in enumerate(slabs):
        write(f"crumble-{i}", grid(14, 12, s))
    # a plank carried on struts down to a shoe that slides on the rail
    left = [".#############", "#a############", "#a############", "##############",
            ".#############", "..##....##....", "...##..##.....", "....####......",
            ".....##.......", ".....##.......", "...######.....", "..########...."]
    write("board-left", grid(14, 12, left))
    write("board-mid", grid(14, 12, ["##############", "##############", "###aa#####a###",
                                     "##############", "##############"]))
    r = grid(14, 12, left)[:, ::-1].copy()
    write("board-right", r)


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
    write("far-milestone", grid(16, 24, [  # a leaning waymark, a notch for every mile
        ".....###........",
        "....######......",
        "....########....",
        "....#########...",
        ".....########...",
        "...##########...",
        ".....########...",
        "....#########...",
        "...#.########...",
        ".....#########..",
        "...##########...",
        "....##########..",
        "#..##########..#",
        ".#.##########.#.",
        "################",
    ], 0, 9))
    a = canvas(20, 24)
    yy, xx = np.mgrid[0:24, 0:20]
    for cx, cy, rx, ry in ((9.5, 20.5, 9.5, 3.6), (9, 15.5, 7, 2.8), (10.5, 11.5, 5, 2.4),
                           (9.5, 8, 4, 1.9), (10, 5, 2.4, 1.7)):
        gap = ((xx - cx) / (rx + 1)) ** 2 + ((yy - cy) / (ry + 1)) ** 2 <= 1
        stone = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
        a[gap & ~stone & (yy > cy)] = 0
        a[stone] = IDX["#"]
    write("far-cairn", a)


def main():
    for i in range(6):
        cabinet(i)
    icon()
    heroes()
    moths()
    small()
    flags()
    far()


if __name__ == "__main__":
    main()

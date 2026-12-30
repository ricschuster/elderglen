"""Seed (draft) pictures of the lantern box cabinet, its icon and the shadow play.

    python3 art-source/lantern-box/seed.py [--force]

After the hand pass (`hand.py`) the PNGs are the source: the script refuses to overwrite a
picture unless given `--force`.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from kit import IDX, canvas, dot, grid, layer, outline, over, path, rect, write

PICS = {}


# ---------------------------------------------------------------- the cabinet
def screen(a, frame):
    """The paper screen, x 7..23, y 21..33, with the walking shadow."""
    breath = (0, 1, 2, 3, 2, 1)[frame]
    for y in range(21, 34):
        for x in range(7, 24):
            d = ((x - 15) / 1.25) ** 2 + (y - 25.5) ** 2
            ch = "g" if d < 14 + breath * 6 else "y" if d < 40 + breath * 8 else "a"
            a[y, x] = IDX[ch]
    rect(a, "#", 7, 31, 23, 33)
    for x in range(7, 24):  # tufts run backwards under the walker
        if (x + frame) % 6 == 0:
            dot(a, "#", (x, 30))
    # the roadside lamp
    layer(a, [".#.", "###", "#F#", "###", ".#.", ".#.", ".#.", ".#.", ".#."], 20, 22)
    legs = (
        [".#..#", "#...#"], ["..##.", ".#.#."], ["..#..", "..##."],
        [".#..#", "#...#"], ["..##.", ".#.#."], ["..#..", "..##."],
    )[frame]
    bob = 1 if frame in (1, 4) else 0
    layer(a, [".##...", "####..", ".##..#", ".##.#F", "####.#", "###..."], 9, 23 + bob)
    layer(a, legs, 9, 29)
    rect(a, "#", 9, 29, 13, 28 + bob) if bob else None


def cabinet(frame):
    a = canvas(32, 48)
    breath = (0, 1, 2, 3, 2, 1)[frame]
    # chimney cap
    layer(a, ["..iooi..", ".ioppoiu", "uuuuuuuu", "..JKLJ..", "..JzaJ..", "..JKLJ.."], 11, 8)
    if breath >= 2:
        rect(a, "A", 14, 12, 15, 12)
    # hood
    for k, (x0, x1) in enumerate(((10, 20), (8, 22), (6, 24), (4, 26))):
        rect(a, "e", x0, 14 + k, x1, 14 + k)
        dot(a, "r", (x0, 14 + k), (x0 + 1, 14 + k))
        dot(a, "w", (x1, 14 + k), (x1 - 1, 14 + k))
    rect(a, "t", 10, 14, 20, 14)
    for x in (10, 15, 20):
        rect(a, "w", x, 15, x, 17)
    rect(a, "o", 3, 18, 27, 18)
    dot(a, "u", (26, 18), (27, 18))
    rect(a, "q", 4, 19, 26, 19)
    # screen housing
    rect(a, "e", 4, 20, 26, 34)
    rect(a, "r", 4, 20, 4, 34)
    rect(a, "w", 26, 20, 26, 34)
    rect(a, "i", 6, 20, 24, 34)
    rect(a, "o", 6, 20, 24, 20)
    rect(a, "o", 6, 20, 6, 34)
    rect(a, "u", 24, 21, 24, 34)
    screen(a, frame)
    # ledge
    rect(a, "T", 3, 35, 27, 35)
    rect(a, "r", 3, 36, 27, 36)
    rect(a, "w", 3, 37, 27, 37)
    # front with the gear
    rect(a, "e", 5, 38, 25, 44)
    rect(a, "q", 5, 38, 25, 38)
    for x in (5, 24):
        rect(a, "J", x, 38, x + 1, 44)
        dot(a, "p", (x, 39), (x, 43))
    for x in (9, 21):
        rect(a, "w", x, 39, x, 44)
    layer(a, ["...o...", ".oopou.", ".opiiu.", "opi.iuu", ".oiiiu.", ".uiuuu.", "...u..."], 12, 38)
    dot(a, "q", (15, 41))
    # dwarf stone feet
    for x in (4, 21):
        layer(a, ["bbbbbm", "nnnnnm"], x, 45)
    rect(a, "q", 10, 45, 20, 45)
    a = outline(a)
    # lever and red knob, over the case
    lever = grid(32, 48, ["43", "32"], 28, 27)
    layer(lever, [".K", "KI", "K.", "I."], 27, 29)
    layer(lever, ["io", "uu"], 27, 33)
    over(a, outline(lever))
    return a


# ---------------------------------------------------------------- the icon
def icon():
    return grid(16, 16, [
        "......OOOO......",
        ".....OoppiO.....",
        "......OKJO......",
        "...OOOOrrOOOO...",
        "..OttrreeeewwO..",
        ".OoooooooooooiO.",
        "..OeiiiiiiiiwOOO",
        "..Oeigg#yyaiwO4O",
        "..Oei###y#aiwO2O",
        "..Oeig#gy#aiwOKO",
        "..Oei######iwOKO",
        ".OTTTTTTTTTTroO.",
        ".OwwwwwwwwwwwqO.",
        "..OeJeoioeJeO...",
        "..OeJeeueeJeO...",
        "..ObbOOOOObbO...",
    ])


# ---------------------------------------------------------------- the hero
BODY = [  # rows 3..16 of a 24 wide frame: a pointed hood, a lit face, a short cloak
    "......##................",
    ".....#..###.............",
    ".......#####............",
    "......#######...........",
    "......#######...........",
    "......#####ya...........",
    "......#####ya...........",
    ".......####y............",
    "......######............",
    ".....########...........",
    "....#########...........",
    "...##########...........",
    "..###.#######...........",
    "..#...######............",
]
RUN = [  # rows 17..23: the near leg two wide, the far leg one
    [".......####", "......##..##", ".....#.....##", "....#.......##", "...#........##", "..##........##", "..#.........###"],
    [".......####", "......##.###", "....##.....##", "..##......##", "..........##", "..........###"],
    [".......####", "........###", "........##.##", "........##...#", "........##..#", "........##", "........###"],
    [".......####", "......##..#", ".....##....#", "....##......#", "...##.......#", "..##........#", "..#.........##"],
    [".......####", "......###.#", "....###....#", "..###.....#", "..#.......##", "..........##"],
    [".......####", "........##", "........#.###", "........#...##", "........#..##", "........#..##", "........##.###"],
]
LANTERN = ["..#..", ".###.", "#yFy#", "#FFF#", "#yFy#", ".###."]
DARK = ["..#..", ".###.", "#...#", "#.#.#", "#...#", ".###."]


def held(a, dy=0, swing=0, lit=True):
    """The arm, the short pole and the lantern hanging from its tip."""
    for x, y in ((12, 12), (13, 12), (14, 12), (12, 13), (13, 13), (14, 11), (15, 11),
                 (15, 12), (16, 10), (16, 9), (17, 8), (17, 7), (18, 6), (19, 5), (20, 5)):
        dot(a, "#", (x, y + dy))
    lx = 18 + swing
    dot(a, "#", (20, 6 + dy))
    layer(a, LANTERN if lit else DARK, lx, 6 + dy)
    if lit:
        dot(a, "g", (lx - 2, 9 + dy), (lx + 6, 9 + dy), (lx + 2, 13 + dy))


def hero(legs, dy=0, swing=0, lit=True, body=BODY, legs_y=17, tail=0):
    a = canvas(24, 24)
    layer(a, body, 0, 3 + dy)
    if tail:
        dot(a, ".", (2, 18 + dy), (2, 17 + dy))
        dot(a, "#", (1, 16 + dy), (2, 16 + dy), (1, 15 + dy))
    layer(a, legs, 0, legs_y + dy)
    held(a, dy, swing, lit)
    return a


def heroes():
    for i, (dy, swing, tail) in enumerate(((0, 0, 0), (1, -1, 1), (-1, -1, 1), (0, 0, 0), (1, 1, 1), (-1, 1, 1))):
        PICS[f"hero-run-{i}"] = hero(RUN[i], dy, swing, tail=tail)
    PICS["hero-rise"] = hero([".......####", "......##..###", ".....##.....##", "....##.....##", "...##"], -1, -1)
    fall = BODY[:9] + ["..##.########", ".###########", "..##########", "......#######", "......######"]
    PICS["hero-fall"] = hero([".......####", "......##..#", "......##...#", ".....##.....#", ".....##.....#", ".....###....##"], -1, 1, body=fall)
    PICS["hero-land"] = hero([".....#######", "...###....###", "...##......##", "...###.....###"], 3, 0, body=BODY[:-1], legs_y=17)
    stand = [".......####", ".......##.#", ".......##.#", ".......##.#", ".......##.#", ".......##.#", ".......###.##"]
    PICS["hero-idle-0"] = hero(stand)
    b = hero(stand)
    top = b[:17].copy()
    b[1:17] = top[:16]
    b[0] = 0
    PICS["hero-idle-1"] = b
    out = hero(stand, lit=False)
    dot(out, ".", (9, 8), (9, 9), (10, 10), (11, 8), (11, 9))
    dot(out, "#", (21, 5), (21, 4), (20, 3), (20, 2), (21, 1), (22, 0))
    PICS["hero-out"] = out


# ---------------------------------------------------------------- lamps and pickups
def lamp(state):
    """24 by 48. `state`: unlit, catch-0..2, lit."""
    a = canvas(24, 48)
    layer(a, ["..##..", "..##.."], 9, 2)
    layer(a, [".....####.....", "...########...", ".############.", "##############"], 5, 4)
    rect(a, "#", 7, 8, 16, 20)
    glass = {"unlit": "Z", "catch-0": "Z", "catch-1": "z", "catch-2": "g", "lit": "y"}[state]
    rect(a, glass, 8, 9, 15, 18)
    if state == "unlit":
        rect(a, "#", 11, 15, 12, 18)
    if state == "catch-0":
        rect(a, "#", 11, 16, 12, 18)
        layer(a, ["g.", ".F", "gg"], 11, 13)
    if state == "catch-1":
        layer(a, [".y..", ".gy.", "yFgy", "yFFy", ".yy."], 10, 12)
        rect(a, "#", 11, 17, 12, 18)
    if state in ("catch-2", "lit"):
        layer(a, ["..g..", ".gF..", ".FFg.", "gFFFg", "gFFFg", ".gFg."], 9, 11)
        rect(a, "g" if state == "lit" else "F", 8, 17, 15, 18)
        layer(a, ["F..F", "FFFF"], 10, 16)
    rect(a, "#", 6, 19, 17, 20)
    rect(a, "#", 9, 21, 14, 21)
    rect(a, "#", 11, 22, 12, 43)
    rect(a, "#", 10, 27, 13, 28)
    layer(a, ["..##..", ".####.", ".####.", "######"], 9, 41)
    rect(a, "#", 6, 45, 17, 47)
    dot(a, ".", (6, 45), (17, 45))
    if state == "catch-2":
        for x, y in ((3, 13), (2, 13), (20, 13), (21, 13), (4, 7), (3, 6), (19, 7), (20, 6), (4, 20), (3, 21), (19, 20), (20, 21), (11, 0), (12, 0)):
            dot(a, "g", (x, y))
    if state == "lit":
        for x, y in ((4, 13), (3, 13), (19, 13), (20, 13), (5, 8), (18, 8), (5, 18), (18, 18)):
            dot(a, "g", (x, y))
    return a


def pickups():
    PICS["oil-flask"] = grid(12, 12, [
        "....####....",
        "....####....",
        ".....##.....",
        ".....##.....",
        "...##gy##...",
        "..#gy#####..",
        ".#gF#######.",
        ".#g########.",
        ".#y#######y.",
        ".##yyyyyy##.",
        "..########..",
        "............",
    ])
    wings = (
        ["..##........##..", ".#FF#..##..#FF#.", ".#FFF#.##.#FFF#.", "..#FFF####FFF#..",
         "...#FFg##gFF#...", "....##g##g##....", ".....#g##g#.....", "......#..#......"],
        ["................", "......#..#......", "..###..##..###..", ".#FFFF####FFFF#.",
         ".#FFFFg##gFFFF#.", "..#FFgg##ggFF#..", "...####..####...", "................"],
        ["................", "................", ".......##.......", "....###..###....",
         "..##Fg####gF##..", ".#FFg#.##.#gFF#.", ".#FF#..##..#FF#.", "..##........##.."],
    )
    for i, w in enumerate(wings):
        PICS[f"moth-{i}"] = grid(16, 14, w, 0, 3)
    a = PICS["moth-1"].copy()
    a[(a == IDX["F"]) | (a == IDX["g"])] = 0
    PICS["moth-empty"] = a
    PICS["flame-icon"] = grid(9, 12, [
        "....#....",
        "...##....",
        "...#z#...",
        "..#za#.#.",
        ".#zaa###.",
        ".#zayaz#.",
        "#zayyaaz#",
        "#zayFyaz#",
        "#zagFgaz#",
        ".#ayFya#.",
        "..#ayy#..",
        "...###...",
    ])
    stones = (
        ["....####....", "..###aa##...", ".##aa#####..", ".#a########.", "###########.", "############", "############"],
        ["......###...", ".....#aa##..", "..###a#####.", ".#aa#######.", ".#a########.", "############", "############"],
        ["..###.......", ".#aa##..##..", "##a###.#aa#.", "############", "###########.", "############", ".##########."],
    )
    for i, s in enumerate(stones):
        PICS[f"stone-{i}"] = grid(12, 10, s, 0, 3)


def road():
    tufts = (
        ["..............", "...#......#...", "...#..#...#...", ".#.##.#..##.#.", "##############"],
        ["..............", ".......#......", "..#....#....#.", "..##.#.##..##.", "##############"],
        ["..............", "..............", ".#......#.....", ".##..#.##...#.", "##############"],
    )
    for i, t in enumerate(tufts):
        PICS[f"tuft-{i}"] = grid(14, 5, t)
    slabs = (
        [".############.", "##############", "##############", "##############", "######a#######",
         "#######a######", ".############.", "..####..###...", "...##....##...", "..........."],
        [".#####.######.", "######a#######", "#####a########", "#####aa#######", "###.###a######",
         "####.##a#.####", ".####.a######.", "..##...a.###..", "...##.....#...", ".........."],
        ["..............", ".####.........", "######...####.", "######..######", "#####...######",
         ".###..#.#####.", "......##.###..", "..##...#......", "..#.......##..", "...........#.."],
    )
    for i, s in enumerate(slabs):
        PICS[f"crumble-{i}"] = grid(14, 12, s)
    PICS["board-left"] = grid(14, 12, [".#############", "#a############", "##############", "##############",
                                       ".#############", "......##......", "......##......", "......##......",
                                       "......##......", "......##......", ".....#..#.....", "......##......"])
    PICS["board-mid"] = grid(14, 12, ["##############", "aaaa#aaaaaa#aa", "##############", "##############",
                                      "##############"])
    PICS["board-right"] = PICS["board-left"][:, ::-1].copy()


def flags():
    cloths = (
        ["###..........", "######....##.", "#############", "###########..", "#######......", "..##........."],
        [".....###.....", "#########....", "###########..", "####..#######", ".........###.", "............."],
        ["..........##.", "####.....####", "############.", "##########...", "###..####....", "............."],
    )
    for i, c in enumerate(cloths):
        a = canvas(20, 48)
        rect(a, "#", 2, 3, 3, 47)
        layer(a, [".##.", "####", ".##."], 1, 0)
        layer(a, c, 4, 4)
        rect(a, "#", 1, 46, 4, 47)
        PICS[f"flag-right-{i}"] = a
        PICS[f"flag-left-{i}"] = a[:, ::-1].copy()


# ---------------------------------------------------------------- far silhouettes
def shape(w, h, draw):
    im = Image.new("1", (w, h))
    draw(ImageDraw.Draw(im))
    a = canvas(w, h)
    a[np.array(im)] = IDX["#"]
    return a


def far():
    def tree(d):
        d.polygon([(17, 55), (19, 46), (18, 34), (20, 28), (22, 34), (22, 46), (25, 55)], fill=1)
        for seg, wd in (([(19, 36), (11, 27), (9, 18)], 3), ([(21, 32), (29, 24), (30, 14)], 3),
                        ([(20, 29), (19, 18), (22, 8)], 2), ([(11, 27), (3, 24), (2, 19)], 1),
                        ([(9, 18), (4, 12)], 1), ([(10, 22), (14, 14), (13, 9)], 1),
                        ([(29, 24), (37, 21), (38, 16)], 1), ([(30, 14), (35, 8)], 1),
                        ([(30, 18), (26, 10), (27, 5)], 1), ([(19, 18), (15, 8), (16, 3)], 1),
                        ([(22, 8), (25, 2)], 1)):
            d.line(seg, fill=1, width=wd)

    def stone(d):
        d.polygon([(3, 23), (3, 7), (5, 3), (8, 2), (11, 3), (13, 7), (13, 23)], fill=1)
        d.rectangle([1, 21, 14, 23], fill=1)
        for y in (9, 12):
            d.line([(6, y), (10, y)], fill=0)

    def stones(d):
        d.polygon([(4, 39), (6, 14), (10, 9), (14, 12), (15, 39)], fill=1)
        d.polygon([(21, 39), (20, 20), (23, 17), (28, 18), (27, 39)], fill=1)
        d.polygon([(31, 39), (33, 27), (37, 25), (39, 29), (38, 39)], fill=1)
        d.rectangle([0, 37, 39, 39], fill=1)

    def arch(d):
        d.rectangle([4, 16, 14, 47], fill=1)
        d.rectangle([33, 24, 43, 47], fill=1)
        d.pieslice([4, 2, 43, 40], 180, 318, fill=1)
        d.pieslice([14, 12, 33, 36], 180, 360, fill=0)
        d.rectangle([15, 24, 32, 47], fill=0)
        d.rectangle([2, 44, 16, 47], fill=1)
        d.rectangle([31, 44, 46, 47], fill=1)
        for seg in ([(4, 30), (9, 30)], [(9, 38), (14, 38)], [(36, 33), (43, 33)]):
            d.line(seg, fill=0)

    def pine(d):
        d.polygon([(10, 39), (13, 30), (17, 20), (23, 13), (25, 15), (19, 23), (16, 31), (16, 39)], fill=1)
        for box in ((16, 6, 34, 13), (23, 12, 39, 18), (8, 15, 22, 20), (18, 2, 29, 9)):
            d.ellipse(box, fill=1)

    def cairn(d):
        for box in ((1, 17, 18, 23), (3, 12, 15, 18), (5, 7, 13, 13), (7, 3, 12, 8)):
            d.ellipse(box, fill=1)
        d.line([(10, 0), (10, 3)], fill=1)

    def tower(d):
        d.polygon([(5, 63), (7, 18), (17, 18), (19, 63)], fill=1)
        d.rectangle([4, 13, 20, 18], fill=1)
        d.polygon([(6, 13), (12, 2), (18, 13)], fill=1)
        d.line([(12, 0), (12, 3)], fill=1)
        d.rectangle([11, 24, 12, 29], fill=0)
        d.rectangle([11, 39, 12, 43], fill=0)
        d.rectangle([2, 60, 22, 63], fill=1)

    def bridge(d):
        d.rectangle([0, 8, 40, 13], fill=1)
        for x in (0, 18, 36):
            d.rectangle([x, 8, x + 6, 31], fill=1)
        for x in (6, 24):
            d.rectangle([x, 13, x + 12, 16], fill=1)
            d.ellipse([x + 1, 13, x + 11, 27], fill=0)
        d.rectangle([54, 14, 61, 31], fill=1)
        d.polygon([(54, 14), (50, 16), (54, 19)], fill=1)
        d.polygon([(41, 8), (45, 10), (41, 14)], fill=1)
        for x in range(2, 40, 8):
            d.rectangle([x, 5, x + 1, 7], fill=1)

    for name, w, h, fn in (("far-tree", 40, 56, tree), ("far-milestone", 16, 24, stone),
                           ("far-stones", 40, 40, stones), ("far-arch", 48, 48, arch),
                           ("far-pine", 40, 40, pine), ("far-cairn", 20, 24, cairn),
                           ("far-tower", 24, 64, tower), ("far-bridge", 64, 32, bridge)):
        PICS[name] = shape(w, h, fn)


def build():
    for i in range(6):
        PICS[f"lantern-box-{i}"] = cabinet(i)
    PICS["icon-lantern-box"] = icon()
    heroes()
    for s in ("unlit", "catch-0", "catch-1", "catch-2", "lit"):
        PICS[f"lamp-{s}"] = lamp(s)
    pickups()
    road()
    flags()
    far()
    return PICS


if __name__ == "__main__":
    for name, a in build().items():
        if os.path.exists(path(name)) and "--force" not in sys.argv:
            sys.exit(f"{name}.png exists; the PNG is the source. --force to overwrite.")
        write(name, a)
    print(len(PICS), "pictures")

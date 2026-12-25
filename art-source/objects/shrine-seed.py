#!/usr/bin/env python3
"""shrine-seed: the ancestors' shrine (note 83, comment G27 of note 146), objects/shrine-*.png.

The family stone (four states), the four candle stands (dark and lit), the candle flame's
frames and the ring of sunk slabs, each with a winter sibling where snow lies on it. The
first half drafts each picture from its outline; the hand pass (HAND_*) then sets single
pixels: chips, cracks, moss, lichen and wax, none at a regular step.

    python3 art-source/objects/shrine-seed.py && python3 scripts/art/export_shrine.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

INK = {".": 0, " ": 0}
for chars, ramp, first in (
    ("abcde", "stone", 0),  # outline to lit
    ("1234", "leaf", 1),  # moss
    ("xyz567", "meadow", 2),  # tufts x y z, lichen 5 6 7
    ("pqrst", "cream", 0),  # wax and the paper note
    ("ABCD", "amber", 1),  # flame rim and body
    ("GHI", "gold", 2),  # flame heart
    ("Uuvw", "azure", 1),  # the silver inlay's blue
    ("no", "linen", 3),  # inlay's white, flowers
    ("S", "lawn", 6),
    ("W", "lawn", 7),
):
    for i, c in enumerate(chars):
        INK[c] = px.INDEX_OF[(ramp, first + i)]


def grid(rows):
    w = max(len(r) for r in rows)
    return np.array([[INK[c] for c in r.ljust(w, ".")] for r in rows], np.uint8)


def put(a, marks):
    """Hand marks: (x, y, letters) sets letters to the right from x; `_` leaves a pixel."""
    for x, y, s in marks:
        for i, c in enumerate(s):
            if c != "_":
                a[y, x + i] = INK[c]
    return a


def save(name, a):
    px.write_indexed(a, os.path.join(HERE, f"shrine-{name}.png"))


# ---- The family stone, 26 by 38, foot on the last row ----
# Left and right edge of each row of the slab: a rough standing stone, not a headstone. Its peak
# is left of the middle, the top falls away to the right and a lump broke off the shoulder.
SLAB = [(8, 10), (7, 12), (6, 13), (6, 15), (5, 16), (5, 16), (5, 16), (4, 18), (4, 19), (4, 20),
        (3, 20), (3, 20), (3, 20), (4, 21), (4, 21), (4, 21), (3, 21), (3, 21), (3, 22), (3, 22),
        (3, 22), (2, 21), (2, 21), (3, 21), (3, 22), (2, 22), (2, 22), (2, 23), (2, 23)]
FOOT = [
    ".aaaaaaaaaaaaaaaaaaaaaaaa.",
    "aeeeeeeeeeeddeeeeeddddddca",
    "aeddddddddccccccccddddddba",
    "aeddddddcbbbbbbbbbbcddddba",
    "aedddddddeeeeeeeeeedddccba",
    "abccccccccccccccbccccccbba",
    "aedddddddddddcaedddddddcba",
    "aeddddddddddccbaeddddccbba",
    ".aaaaaaaaaaaaaaaaaaaaaaaa.",
]


def stone():
    a = np.zeros((38, 26), np.uint8)
    for y, (l, r) in enumerate(SLAB):
        up = SLAB[y - 1] if y else (99, -1)
        for x in range(l, r + 1):
            if x in (l, r) or x < up[0] or x > up[1] or y == 0:
                c = "a"
            elif x == l + 1 or y == 1 or x < SLAB[y - 1][0] + 1 or (y > 1 and x > SLAB[y - 2][1]):
                c = "e"
            elif x >= r - 1:
                c = "b"
            elif x >= r - 3:
                c = "c"
            else:
                c = "d"
            a[y, x] = INK[c]
    foot = grid(FOOT)
    a[29:38][foot > 0] = foot[foot > 0]
    return a


# The Thimblemoss sign: a sprig with leaves by turns left and right (two leaves level read as an anchor).
SIGN = (6, 6, [
    "....##...",
    "....##...",
    ".##.#....",
    ".####....",
    "...##.##.",
    "....####.",
    ".##.#....",
    "..###....",
    "....#....",
])
# One mark for each of the three: Hester's spade, Fenwick's ear of seed, Bram's key.
NAMES = [(5, 17, "###...#...##."), (5, 18, ".#...#.#.#..#"), (5, 19, ".#...###..##."), (5, 20, "###..#.#..#.."),
         (5, 21, "###...#...##."), (5, 22, ".#....#...#.."), (5, 23, "..........##.")]


def cut(a, sign="b", names="b"):
    x0, y0, rows = SIGN
    for y, row in enumerate(rows):
        put(a, [(x0, y0 + y, row.replace(".", "_").replace("#", sign))])
    for x, y, row in NAMES:
        put(a, [(x, y, row.replace(".", "_").replace("#", names))])
    return a


HAND_STONE = [
    # the broken shoulder: a flaked facet, darker under its lip
    (12, 3, "ec"), (13, 4, "dc"), (14, 5, "cb"), (13, 6, "dcb"), (16, 7, "ee"), (15, 8, "dee"), (17, 9, "ed"),
    # a crack running down from it, forking once
    (16, 8, "b"), (16, 9, "a"), (17, 10, "b"), (17, 11, "b"), (18, 12, "a"), (18, 13, "b"), (17, 14, "b"), (19, 14, "c"),
    (18, 15, "b"), (17, 12, "d"), (16, 10, "d"),
    # chips on the lit edge
    (5, 13, "e"), (5, 14, "e"), (4, 11, "d"), (4, 18, "d"), (4, 20, "d"), (3, 23, "a"), (4, 23, "e"), (3, 26, "d"),
    # lichen: one large patch on the left shoulder, small ones low down
    (8, 2, "56"), (7, 3, "5675"), (6, 4, "5665"), (6, 5, "565"), (6, 6, "55"), (5, 7, "5"),
    (19, 18, "56"), (19, 19, "5"), (3, 24, "a55"), (3, 25, "565"), (4, 26, "5"),
    # moss: over the crown and the slope, down the shaded side, on the ledge and in the foot's joint
    (8, 0, "23"), (8, 1, "344"), (11, 1, "32"), (10, 2, "4332"), (13, 3, "432"), (15, 4, "2"),
    (19, 9, "32"), (19, 10, "2"), (20, 14, "32"), (20, 15, "3"), (20, 16, "42"), (21, 18, "2"),
    (20, 24, "23"), (19, 25, "233"), (18, 26, "2343"), (18, 27, "34332"), (16, 28, "23343322"),
    (2, 27, "2"), (3, 27, "3"), (2, 28, "243"), (1, 30, "343"), (2, 31, "3"), (18, 30, "443"), (20, 31, "32"),
    (22, 30, "3"), (24, 33, "2"), (23, 34, "23"), (14, 34, "2"), (15, 35, "2"), (1, 35, "2"),
    # wear on the foot
    (6, 32, "c"), (5, 33, "cc"), (11, 35, "b"), (10, 36, "bb"), (20, 35, "c"), (4, 36, "c"),
    # grass at the foot
    (0, 35, "y"), (0, 36, "zy"), (0, 37, "xyyx"), (3, 36, "y"), (5, 37, "x"), (8, 37, "yx"), (9, 36, "y"),
    (14, 37, "x"), (17, 37, "yzx"), (18, 36, "z"), (22, 37, "xyyx"), (24, 36, "yz"), (25, 35, "y"),
]
# Snow on what faces up; the moss on the crown goes under it.
SNOW_STONE = [
    (8, 0, "WWW"), (7, 1, "WWWWWW"), (6, 2, "WWSWWWWW"), (6, 3, "WS__SWWWWW"), (5, 4, "W_______SSWW"), (15, 5, "SW"),
    (16, 7, "WWW"), (17, 8, "SWW"), (19, 9, "SW"), (4, 8, "S"),
    (1, 29, "WW"), (0, 30, "WWS"), (1, 31, "S"), (24, 29, "W"), (21, 30, "SWWSW"), (22, 31, "SS"),
    (3, 30, "WWSS"), (0, 36, "WW"), (0, 37, "WWSW"), (8, 37, "SW"), (17, 37, "WSW"), (22, 37, "WWWW"),
    (24, 36, "WW"),
]
# The paper note pinned low on the stone until the first evaluation, one corner curling.
NOTE = [(9, 23, "pppppppp"), (9, 24, "psttattp"), (9, 25, "pttttttp"), (9, 26, "ptqqqqtp"), (9, 27, "pttttttp"),
        (9, 28, "ptqqqtsp"), (9, 29, "pttttsrp"), (9, 30, "pstssrp"), (9, 31, "pppppp")]
# At four candles the cuts fill with Hearthsilver, and white flowers open at the foot.
GLINT = [(9, 7, "o"), (7, 10, "o"), (13, 11, "o"), (5, 17, "o"), (11, 17, "o"), (15, 18, "o"), (6, 21, "o")]
OPEN = [(1, 34, "o"), (0, 35, "oGo"), (1, 36, "o"), (22, 33, "o"), (21, 34, "oGo"), (22, 35, "o"),
        (6, 35, "o"), (5, 36, "oGo"), (6, 37, "o"), (16, 36, "o")]
# The day's ore, heaped in the hollow of the foot.
ORE = [(12, 26, "aaa"), (11, 27, "awova"), (9, 28, "aaawvuUa"), (8, 29, "awovuvUUaa"), (7, 30, "awvvuUawovua"),
       (7, 31, "avvuuUavvuuUa"), (7, 32, "avuuUUavuuUUa"), (8, 33, "aaaaaaaaaaa")]

# ---- The candle stands, 16 by 26, foot on the last row: four rough pillars, no two alike ----
STANDS = [
    [  # 1, back left: the tallest candle, a square cap
        "................", "................", "................",
        ".......p........", "......psr.......", ".....pttsq......", ".....ptssq......", ".....ptssq......",
        ".....ptsrq......", ".....ptsrqp.....", "..aaapttrqraaa..", ".aeeeesssrreeca.", ".aeddddddddddca.",
        ".abcccccccccbba.", "..aaaaaaaaaaaa..", "....aeddddca....", "....aedddcba....", "....aeddddba....",
        "...aedddddcba...", "...aeddddccba...", "...aedddddcba...", "..aeddddddccba..", ".aeeedddddddcca.",
        ".aeddddddddccba.", ".abccccccccbbba.", "..aaaaaaaaaaaa..",
    ],
    [  # 2, back right: a shorter candle, a round cap, the pillar leaning
        "................", "................", "................", "................", "................",
        "........p.......", ".......psr......", "......pttsq.....", "......ptssq.....", "......ptsrq.....",
        "...aaapttrqaa...", "..aeeeesssrreca.", ".aeedddddddddca.", ".aeddddddddccba.", "..abccccccccba..",
        "...aaaaaaaaaa...", "....aedddcba....", "....aeddddba....", "....aedddcba....", "...aeddddcba....",
        "...aeddddccba...", "..aedddddccba...", ".aeeddddddddca..", ".aedddddddccbba.", ".abcccccccbbbba.",
        "..aaaaaaaaaaaa..",
    ],
    [  # 3, front left: a middling candle, a cap chipped at the left
        "................", "................", "................", "................", ".......p........",
        "......psr.......", ".....pttsq......", ".....ptssq......", ".....ptssq......", "....pstsrq......",
        "...aptttrqraaa..", "..aeessssrreeca.", "..aedddddddddca.", ".abcddddddddcba.", ".aabccccccccba..",
        "...aaaaaaaaaaa..", "....aeddddca....", "....aeddddba....", "....aedddcba....", "....aeddddcba...",
        "...aedddddcba...", "...aeddddccba...", "..aeedddddddca..", ".aedddddddddcba.", ".abcccccccccbba.",
        "..aaaaaaaaaaaa..",
    ],
    [  # 4, front right: burnt low, wax over the cap's edge
        "................", "................", "................", "................", "................",
        "................", "................", "........p.......", ".......psr......", "......pttsqp....",
        "..aaaaptssrqraa.", ".aeeeestssrrqca.", ".aedddddtsrddca.", ".aeddddddsddcba.", ".abcccccccccbba.",
        "..aaaaaaaaaaaa..", "....aedddcba....", "...aeddddcba....", "...aeddddba.....", "...aeddddcba....",
        "...aedddddcba...", "..aedddddccba...", "..aeeddddddcba..", ".aeddddddddccba.", ".abccccccccbbba.",
        "..aaaaaaaaaaaa..",
    ],
]
WICK = [(7, 3), (8, 5), (7, 4), (8, 7)]
HAND_STANDS = [
    [(9, 15, "2"), (9, 16, "23"), (10, 18, "32"), (3, 22, "43"), (2, 23, "3"), (12, 12, "2"), (12, 13, "32"),
     (6, 17, "c"), (7, 18, "b"), (3, 12, "56"), (4, 11, "5"), (0, 24, "y"), (0, 25, "xzyx"), (11, 25, "yx"), (14, 24, "zy"), (13, 25, "yyx")],
    [(5, 17, "c"), (6, 18, "bc"), (2, 12, "3"), (1, 13, "23"), (2, 14, "2"), (11, 21, "2"), (10, 22, "332"), (11, 23, "43"),
     (8, 13, "56"), (9, 12, "5"), (0, 25, "yx"), (3, 25, "x"), (12, 25, "yzyx"), (14, 24, "y")],
    [(8, 17, "b"), (8, 18, "b"), (7, 19, "c"), (11, 13, "3"), (10, 14, "232"), (12, 12, "2"), (4, 20, "2"), (3, 21, "32"), (3, 22, "343"),
     (2, 23, "23"), (9, 22, "5"), (9, 23, "65"), (0, 24, "z"), (0, 25, "yyzx"), (7, 25, "xy"), (13, 25, "yx")],
    [(6, 18, "c"), (5, 17, "b"), (2, 13, "56"), (2, 12, "5"), (9, 20, "3"), (9, 21, "32"), (10, 22, "432"), (10, 23, "33"),
     (12, 13, "2"), (3, 24, "2"), (0, 25, "xy"), (5, 25, "yx"), (13, 24, "y"), (12, 25, "xzyy")],
]
SNOW_STANDS = [
    [(2, 10, "WWW"), (1, 11, "WWSS"), (11, 10, "WWW"), (10, 11, "SSWWW"), (1, 22, "WWS"), (0, 25, "WWSW"), (11, 25, "SW"), (13, 25, "WWW"), (12, 22, "SWW")],
    [(3, 10, "WWW"), (2, 11, "WWSS"), (1, 12, "WS"), (11, 10, "WW"), (11, 11, "SWWW"), (1, 22, "WSS"), (0, 25, "WW"), (12, 25, "WSWW"), (11, 22, "SSW")],
    [(3, 10, "W"), (2, 11, "WWS"), (11, 10, "WWW"), (10, 11, "SSSWW"), (2, 22, "WWS"), (1, 23, "WS"), (0, 25, "WWWS"), (12, 22, "WW"), (13, 25, "WW")],
    [(2, 10, "WWWW"), (1, 11, "WWSSS"), (13, 10, "WW"), (13, 11, "WW"), (2, 22, "WWS"), (0, 25, "WW"), (12, 25, "WWSW"), (11, 22, "SWW")],
]
# The flame, 9 by 11, standing on the wick (bottom middle).
FLAMES = [
    ["....B....", "....C....", "...BDB...", "...CIC...", "..BDIDB..", "..CIIDC..", "..CIIIC..", "..BDIDB..", "...CDC...", "....q...."],
    [".........", "...B.....", "...CB....", "...DC....", "..BIDB...", "..CIIC...", "..CIIDB..", "..BIIIC..", "...DDB...", "....q...."],
    [".........", ".....B...", "....CC...", "...BDC...", "...CIDB..", "..BIIIC..", "..CIIIC..", "..BDIDB..", "...CDC...", "....q...."],
    [".........", ".........", "....B....", "...BDC...", "...CIDB..", "..BIIIC..", "..CIIIC..", "..CDIDC..", "...BDB...", "....q...."],
]

# ---- The ring of sunk slabs, 90 by 58, its middle on the stone's tile ----
SLABS = {
    "a": ["..ccccccc..", ".ceeedddcb.", "ceddddddccb", "cdddddddcbb", ".bbccccbbb.", "...bbbb...."],
    "b": ["..cccccc", ".ceeeddb", "ceddddcb", "cddddccb", ".bcccbb.", "..bbb..."],
    "c": [".ccccccccc...", "ceeeddddddcb.", "cddddddddddcb", "bcddddddccbb.", ".bbbcccbbb...", "....bbb......"],
    "d": ["..cccc.", ".ceeddb", "cedddcb", "cdddccb", "cddccb.", ".bbbb.."],
    "e": [".cccc.", "ceeddb", "cdddcb", ".bbbb."],
}
RING = [("e", 19, 10), ("d", 67, 12), ("d", 4, 19), ("b", 79, 21),
        ("e", 1, 29), ("d", 81, 31), ("a", 4, 36), ("e", 78, 40), ("b", 17, 45), ("d", 68, 44), ("c", 28, 50),
        ("e", 44, 52), ("a", 54, 49)]
HAND_RING = [
    (69, 14, "c"), (71, 15, "3"), (71, 16, "3"), (67, 17, "y"),
    (6, 22, "b"), (4, 23, "32"), (5, 24, "2"), (81, 23, "56"), (84, 25, "3"), (79, 24, "y"), (3, 31, "2"), (83, 33, "c"),
    (84, 34, "b"), (81, 35, "yx"), (8, 38, "b"), (9, 39, "b"), (12, 37, "3"), (12, 38, "33"), (5, 40, "xy"), (80, 42, "3"),
    (19, 47, "c"), (22, 47, "2"), (21, 48, "32"), (17, 49, "zy"), (71, 46, "56"), (70, 47, "5"), (32, 52, "b"), (33, 53, "b"),
    (34, 52, "c"), (38, 52, "3"), (37, 53, "33"), (28, 53, "yx"), (46, 54, "2"), (57, 51, "5"), (58, 52, "56"), (62, 52, "b"),
    (63, 51, "2"), (54, 53, "xz"), (18, 13, "y"), (2, 34, "y"),
]
RING_GONE_IN_WINTER = {(19, 10), (1, 29), (78, 40)}


def ring(winter):
    a = np.zeros((58, 90), np.uint8)
    for n, x, y in RING:
        if winter and (x, y) in RING_GONE_IN_WINTER:
            continue
        s = grid(SLABS[n])
        h, w = s.shape
        a[y:y + h, x:x + w][s > 0] = s[s > 0]
    keep = a > 0
    b = put(a.copy(), HAND_RING)
    if winter:
        b[~keep] = 0  # no tufts through the snow
        for n, x, y in RING:  # the upper half of each slab carries snow, unevenly
            h, w = grid(SLABS[n]).shape
            for i in range(w):
                deep = 1 + ((x * 7 + i * i * 3 + y) % 5 > 2) + (i < 3)
                col = b[y:y + h, x + i]
                on = np.flatnonzero(col)[:deep]
                col[on] = INK["W"]
                col[on[-1:]] = INK["S"]
    return b


def main():
    for winter in (False, True):
        tail = "-winter" if winter else ""
        bare = put(cut(stone()), HAND_STONE)
        lit = put(put(cut(stone()), HAND_STONE), OPEN)
        put(cut(lit, "w", "v"), GLINT)
        for name, a, extra in (("stone", bare, []), ("stone-note", bare, NOTE), ("stone-open", lit, []), ("stone-ore", lit, ORE)):
            a = a.copy()
            if winter:
                put(a, SNOW_STONE)
            save(name + tail, put(a, extra))
        for i, rows in enumerate(STANDS):
            a = put(grid(rows), HAND_STANDS[i])
            if winter:
                put(a, SNOW_STANDS[i])
            save(f"stand-{i + 1}{tail}", a)
            x, y = WICK[i]
            glow = {"t": "I", "s": "D"}
            for yy in range(y, y + 5):  # the wax glows under the flame
                for xx in range(16):
                    for c, g in glow.items():
                        if a[yy, xx] == INK[c]:
                            a[yy, xx] = INK[g] if yy < y + 3 else INK["t"]
            save(f"stand-{i + 1}-lit{tail}", a)
        save("ring" + tail, ring(winter))
    for i, rows in enumerate(FLAMES):
        save(f"flame-{i}", grid(rows))


if __name__ == "__main__":
    main()

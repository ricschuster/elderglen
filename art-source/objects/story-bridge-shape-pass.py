#!/usr/bin/env python3
"""story-bridge-shape-pass: the hand pass over the King's bridge (note 143 A1).

Takes story-bridge-seed.py's draft and edits it by hand: the dressed tablet with its carving
(map tile 109, 60), the bare crown stone, cracks, chipped copes,
ivy, earth in the joints, water under the arch, the big pieces lying in the river and the
snow. Every state comes from the one whole picture, so they match pixel for pixel. It also
cuts the crown stone, story-keystone.png, out of the finished bridge. Run from art-source/:
    python3 objects/story-bridge-shape-pass.py
"""
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("seed", os.path.join(HERE, "story-bridge-seed.py"))
seed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seed)
px, I, W, H, GAP = seed.px, seed.I, seed.W, seed.H, seed.GAP

# one letter a tone: 0..4 stone, abc leaf 1..3, d e dirt, W X Y Z water, S s snow, ~ clear
TONE = {str(n): I[("stone", n)] for n in range(5)}
TONE.update(a=I[("leaf", 1)], b=I[("leaf", 2)], c=I[("leaf", 3)], d=I[("dirt", 1)], e=I[("dirt", 2)],
            W=I[("water", 0)], X=I[("water", 1)], Y=I[("water", 3)], Z=I[("water", 5)],
            S=I[("lawn", 7)], s=I[("lawn", 6)])
STONE = [TONE[str(n)] for n in range(5)]


def put(a, x, y, rows, on=None):
    for dy, row in enumerate(rows):
        for dx, c in enumerate(row):
            if c == "." or not (0 <= y + dy < a.shape[0] and 0 <= x + dx < a.shape[1]):
                continue
            if on is None or a[y + dy, x + dx] in on:
                a[y + dy, x + dx] = 0 if c == "~" else TONE[c]


TABLET = [
    "000000000000000000",
    "044444444444444440",
    "043333333333333310",
    "043313011310103310",
    "043d13101011113310",
    "04d4d3010310111310",
    "043d33333333333310",
    "043113011013011310",
    "043313101113110310",
    "043333333333333310",
    "011111111111111110",
    "000000000000000000",
]
# The crown stone: cope and course run on from the parapet, its face a shade paler and bare
# (its number is on the underside, note 144). Sixteen wide with the joint at each side.
CROWN = [
    "0000000000000000",
    "0144444444444430",
    "0144444444444430",
    "0144444344444430",
    "0133333333333330",
    "0111111111111110",
    "0144444444444430",
    "0144444444444430",
    "0144444444443430",
    "0144444444444430",
    "0144344444444430",
    "0144444444444430",
    "0133333333333330",
]
CRACKS = [
    (34, 27, ["1.......", ".12.....", "...1....", "...21...", ".....1.."]),
    (71, 41, ["....1", "...1.", ".21..", "1...."]),
    (122, 18, ["11......", "..1.....", "...11...", ".....2.."]),
    (150, 43, ["1...", ".1..", ".12.", "...1"]),
    (97, 52, ["111...", "...21."]),
    (55, 16, ["2...", "12..", "..1."]),
    (131, 30, [".1", "1.", "1.", ".2"]),
]
# Where five hundred years of feet have polished the way: ragged pale patches, no two alike.
WORN = [
    (38, 33, ["..444...", "44444444", ".4444...", "...44..."]),
    (58, 36, ["4444.......", "..444444444", ".....4444..."]),
    (84, 31, ["...44444.", ".44444444", "4444.....", ".44......"]),
    (103, 38, ["44444...", ".4444444", "....444."]),
    (124, 34, [".444", "4444", "444.", ".4.."]),
    (143, 41, ["....4444", "44444444", "..444..."]),
    (33, 45, ["444..", "4444.", "..444"]),
    (70, 26, [".44.", "4444"]),
    (112, 45, ["4444444.", "...44444"]),
    (157, 28, ["..44", "4444", ".44."]),
]
CHIPS = [(47, 37), (88, 22), (104, 45), (137, 50), (63, 52), (158, 20), (41, 55), (117, 53), (78, 18)]
# Earth and grit washed into the joints by the banks.
EARTH = [
    (13, 26, ["ee...", "eeee.", ".dee.", "..d.."]),
    (10, 41, [".eee....", "eeeeee..", "deeeeeee", ".ddeed..", "....d..."]),
    (26, 46, ["ee.", ".de"]),
    (15, 55, ["eeee.", ".deee"]),
    (172, 27, ["..ee", "eeee", ".dd."]),
    (166, 38, ["....eee.", "..eeeeee", "eeeeeed.", ".dddd..."]),
    (158, 52, [".ee", "eed"]),
]
# Chipped and shifted coping: (x, y, rows) over the north and south copes.
COPES = [
    (33, 4, ["00", "41", "1."]),
    (131, 4, ["000", "410", ".1."]),
    (46, 62, ["000", ".10", "..1"]),
    (119, 62, ["00000", "11111", "4444."]),
    (152, 63, ["00", "0.", "1."]),
]
TUFT_A = [".c.c.", "cbcbc", "abbba"]
TUFT_B = ["c..", "bcc", "aba"]
TUFTS = [(21, 13, TUFT_B), (58, 13, TUFT_A), (131, 13, TUFT_B), (167, 13, TUFT_A),
         (28, 59, TUFT_A), (101, 60, TUFT_B), (160, 59, TUFT_B), (9, 30, TUFT_B), (181, 47, TUFT_B)]
# Ivy, as old as the village bridge's: over the south cope and down the face.
IVY_HANG = [
    "..cc.b.....",
    ".cbbcbcc...",
    "cbabbabbc..",
    ".ab.cb.ab..",
    "..a.bcc.a..",
    "....ab.....",
    "...cb......",
    "...a.c.....",
    ".....a.....",
]
IVY_CLIMB = [
    "......c..",
    "....c.b..",
    "...cba...",
    "....bc...",
    "..cbab.c.",
    ".cbbcbcb.",
    "..abbab..",
    ".cbacbbc.",
    "cbbbabba.",
    ".aabaaa..",
]
IVY = [(34, 62, IVY_HANG), (137, 74, IVY_HANG), (19, 92, IVY_CLIMB), (163, 97, IVY_CLIMB), (158, 63, IVY_HANG[:6])]
# The water seen under the arch: dashes of different lengths, none in line.
DASHES = [
    (60, 101, "XXXX"), (71, 96, "XX"), (79, 103, "XXXXXXX"), (93, 99, "XXX"), (112, 102, "XXXXX"),
    (125, 98, "XX"), (64, 105, "XXXXXXXXX"), (88, 105, "YYYY"), (66, 99, "Y"), (108, 99, "YY"), (101, 104, "XXXXXX"), (118, 106, "XXXX"),
    (85, 94, "XXXX"), (104, 93, "XX"), (73, 101, "YY"), (133, 104, "XXX"), (97, 101, "Y"), (55, 106, "XXX"),
]


def details(a):
    """Everything that is on the whole bridge."""
    a = a.copy()
    put(a, 16, 2, TABLET)
    for x, y, rows in CRACKS:
        put(a, x, y, rows, on=STONE)
    for x, y, rows in WORN:
        put(a, x, y, rows, on=[TONE["3"]])
    for x, y in CHIPS:
        put(a, x, y, ["114", ".4."], on=STONE)
    for x, y, rows in EARTH:
        put(a, x, y, rows, on=STONE)
    for x, y, rows in COPES:
        put(a, x, y, rows)
    for x, y, rows in TUFTS:
        put(a, x, y, rows)
    for x, y, rows in OVER_W + OVER_E + BLADES:
        put(a, x, y, rows)
    for x, y, rows in IVY:
        put(a, x, y, rows)
    put(a, GAP[0] - 1, 2, CROWN)
    a[0:2, GAP[0] : GAP[1]] = 0
    water = [TONE["W"], TONE["X"]]
    for x, y, run in DASHES:
        put(a, x, y, [run], on=water)
    return a


# Fallen masonry, each a list of dressed stones lying tipped: (corners of the top face, top
# tone, how thick the side shows).
FALLEN_RUN = [
    ([(61, 101), (70, 93), (76, 98), (67, 105)], 3, 4),
    ([(70, 93), (80, 90), (83, 96), (76, 98)], 4, 4),
    ([(80, 90), (91, 92), (89, 98), (83, 96)], 3, 4),
]
FALLEN_SLAB = [
    ([(111, 75), (126, 70), (128, 75), (113, 80)], 4, 3),
    ([(118, 69), (124, 66), (131, 74), (125, 77)], 3, 3),
]
SMALL = [(58, 68, [".00000.", "0444430", "0333210", ".00000."]),
         (68, 100, [".0000.", "044330", "032210", ".0000."]),
         (101, 75, [".000.", "04320", ".000."]),
         (126, 96, ["..000..", ".04430.", "0333210", ".00000."]),
         (103, 108, ["..00000..", ".0444430.", "033322210", "000000000"])]
# Water breaking round what lies in it: short strokes, staggered.
RIPPLES = [
    (56, 72, "ZZ"), (63, 73, "XXX"), (66, 104, "XX"), (72, 105, "Z"), (99, 79, "Z"), (103, 80, "XX"),
    (58, 108, "ZZZ"), (64, 111, "XXXX"), (74, 108, "YY"), (83, 103, "ZZ"), (88, 101, "XXX"),
    (108, 84, "ZZ"), (115, 86, "XXX"), (123, 82, "ZZZZ"), (127, 87, "YY"), (123, 100, "ZZ"),
    (130, 102, "XX"), (101, 112, "ZZ"), (108, 113, "XXX"),
]


def inside(poly, x, y):
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def block(a, poly, tone, deep):
    """A squared stone: its top face, the side under it, a dark line round both."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    top = {(x, y) for y in range(min(ys), max(ys) + 1) for x in range(min(xs), max(xs) + 1)
           if inside(poly, x + 0.5, y + 0.5)}
    side = {(x, y + k) for x, y in top for k in range(1, deep + 1)} - top
    for x, y in side:
        a[y, x] = TONE[str(max(tone - 2, 1))]
    for x, y in top:
        lit = (x, y - 1) not in top or (x - 1, y) not in top
        a[y, x] = TONE[str(min(tone + 1, 4) if lit else tone)]
    whole = top | side
    for x, y in whole:
        if any(n not in whole for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
            a[y, x] = TONE["0"]
    for x, y in side:
        if (x, y - 1) in top:
            a[y, x] = TONE["1"]


# Road grit and grass lapping over the ends: (x, y, rows), "~" lets the map through.
OVER_W = [(4, 17, ["~~", "~"]), (6, 28, ["~~~", "~~", "~"]), (4, 35, ["~"]), (7, 43, ["~~", "~"]),
          (5, 52, ["~~~", "~"]), (4, 58, ["~~"])]
OVER_E = [(185, 19, [".~", "~~"]), (187, 27, ["~", "~"]), (184, 34, ["..~", "~~~", ".~~"]),
          (186, 45, ["~", "~"]), (182, 52, ["..~", ".~~"]), (184, 59, ["..~"])]
BLADES = [(4, 37, ["c.", "bc", "ab"]), (6, 47, ["c", "b"]), (5, 56, [".c", "cb", "ba"]),
          (185, 41, [".c", "cb"]), (183, 50, ["c.", "ba"]), (184, 56, ["c.c", "bab"])]


def break_down(a):
    a = seed.broken(a)
    for x, y, rows in SMALL:
        put(a, x, y, rows)
    for poly, tone, deep in FALLEN_SLAB + FALLEN_RUN:
        block(a, poly, tone, deep)
    for x, y, run in RIPPLES:
        put(a, x, y, [run], on=[0])
    return a


# Snow: how deep it lies along a line, by hand: (from column, depths, one digit a column).
# A 0 is a bare break; the pillar columns (0 to 17 and 175 to 191) are never in these runs.
NORTH_COPE = [(34, "1222233222221100122223333222"), (62, "111222222333210001222"), (83, "222111"),
              (104, "12233332222111000012222333322221100112222232221"), (151, "0012223332221110122221")]
NORTH_FOOT = [(18, "4566666555555443333333221111"), (55, "12333222"), (71, "000111222222222333344555665421"),
              (106, "112"), (117, "2223333333333322222221111100"), (152, "1346666665444443332211")]
SOUTH_FOOT = [(19, "55544433332222222111"), (45, "1122"), (58, "0012222222333333333333222221111111"),
              (101, "23455421"), (123, "111111222233444444444443332"), (162, "12233344455")]
SOUTH_COPE = [(18, "122222333222211100122222223333"), (48, "2221100001122222333322221111"),
              (76, "0012223333222222110012222233"), (104, "3322221100000122223333332222"),
              (132, "211100122222333322222110012222233332221100")]
LEDGE = [(20, "0111111100000"), (38, "11111"), (58, "001111111111100"), (118, "011111111"), (146, "1111111111111100000111")]
PIER_SNOW = [
    (0, 54, ["......sSSSSs......", "..sSSSSSSSSSSSSs..", ".SSSSSSSSSSSSSSSS.", "sSSSSsssSSSSSSSSSs",
             ".ss....s..ssss...."]),
    (0, 0, ["......SSSSSS......", "...sSSSSSSSSSSs...", ".sSSSSSSSSSSSSSSs.", ".SSSSss..sSSSSSSs.",
            "..ss.......ss....."]),
]


def snow_line(a, runs, row, down=True):
    for x0, depths in runs:
        for dx, ch in enumerate(depths):
            x, d = x0 + dx, int(ch)
            if not d or not 17 <= x < W - 17 or GAP[0] - 1 <= x <= GAP[1]:
                continue
            ys = range(row(x), row(x) + d) if down else range(row(x) - d + 1, row(x) + 1)
            for n, y in enumerate(ys):
                if a[y, x]:
                    edge_pixel = n == (d - 1 if down else 0)
                    a[y, x] = TONE["s"] if edge_pixel and d > 1 else TONE["S"]


def snow(a):
    a = a.copy()
    snow_line(a, NORTH_COPE, lambda x: 2 + seed.hump(x))
    snow_line(a, NORTH_FOOT, lambda x: seed.DECK_TOP)
    snow_line(a, SOUTH_FOOT, lambda x: seed.SOUTH - 1, down=False)
    snow_line(a, SOUTH_COPE, lambda x: seed.SOUTH + 1)
    snow_line(a, LEDGE, lambda x: 74)
    for x, y, rows in PIER_SNOW:
        put(a, x, y, rows)
        put(a, W - len(rows[0]) - x, y, [r[::-1] for r in rows])
    # grit under the snow shows as bare stone, weeds wear a little of it
    for n, tone in ((1, "2"), (2, "3")):
        a[a == I[("dirt", n)]] = TONE[tone]
    for y in range(seed.WATER - 10, H):
        for x in range(W):
            if a[y, x] == TONE["c"] and a[y - 1, x] != TONE["S"]:
                a[y, x] = TONE["S"]
    return a


FALLEN_SNOW = [
    (64, 94, ["......SSSS....", "...sSSSSSSSs..", ".sSSS...sSSSSS", "SSs.......sSs."]),
    (113, 70, [".....sSSSSS..", "..SSSSSSSs...", "sSSSs........"]),
    (119, 66, [".SSS..", "sSSSS.", "...sSS"]),
]


def broken_snow(a):
    for x, y, rows in FALLEN_SNOW:
        put(a, x, y, rows, on=STONE)
    for x, y, rows in SMALL:
        put(a, x + 1, y + 1, ["S" * (len(rows[0]) - 3), ".s" + "S" * (len(rows[0]) - 6)], on=STONE)
    # the hanging ring stones: snow on their upper faces only
    for x in list(range(40, 63)) + list(range(130, 153)):
        ys = [y for y in range(70, 100) if a[y, x] in STONE]
        if ys and (x * 5) % 11 > 2:
            y = ys[0]
            a[y : y + 1 + (x % 7 > 3), x] = TONE["S"]
    return a


def save(name, a):
    px.write_indexed(a, os.path.join(HERE, f"story-{name}.png"))


if __name__ == "__main__":
    whole = details(seed.whole())
    white = snow(whole)
    save("bridge-whole", whole)
    save("bridge-whole-winter", white)
    save("bridge-mended", seed.mended(whole))
    save("bridge-mended-winter", seed.mended(white))
    save("bridge-broken", break_down(whole))
    save("bridge-broken-winter", broken_snow(break_down(white)))
    save("keystone", whole[2:15, GAP[0] - 1 : GAP[1] + 1].copy())
    print("wrote story-bridge-*.png and story-keystone.png")

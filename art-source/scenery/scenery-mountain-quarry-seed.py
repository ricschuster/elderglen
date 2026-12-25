"""Seed for package A4's Mountain and Quarry pieces (note 147): boulders, landmarks, plants, the
rockfall, the stonekeeper's yard and the quarry's gear. Frozen: the PNGs had a hand pass.
`python3 scenery-mountain-quarry-seed.py <folder>` writes a trial."""
import math
import random

import numpy as np

from scenery_lib import (bare, blade, c, crack, crown, foot, grid, h2, new, noise, outline, over,
                         remap, save, snow, stone, tufts, wood)
from scenery_shapes import beam, block, dot, line, pebbles, poly, rect, rooted

S = {k: c("stone", k) for k in range(5)}


def pair(name, pic, depth=4, seed=1, where=None, least=4, ledges=0):
    """The picture and its winter sibling. `ledges`: snow this deep on the inner stones too."""
    save(name, pic)
    out = snow(pic, depth, seed, where=where, least=least)
    h, w = pic.shape
    lit = {S[3], S[4]}
    for y in range(8, h - 8):
        for x in range(1, w - 1):
            if ledges and pic[y, x] == S[0] and all(pic[y + j, x] in lit for j in (1, 2, 3, 4)):
                d = int(ledges * (0.4 + 0.9 * h2(x // 4, y // 6, seed)))
                for j in range(1, d + 1):
                    out[y + j, x] = c("lawn", 7 if j < d or d == 1 else 1)
    save(name + "-winter", out)


# ---------------------------------------------------------------- grey boulders, no moss
def boulder(name, w, h, blocks, cracks, bits, seed, depth=4):
    pic = new(w, h)
    for k, b in enumerate(blocks):
        stone(pic, *b[:4], seed + k, **(b[4] if len(b) > 4 else {}))
    for pts in cracks:
        crack(pic, pts)
    outline(pic)
    pic = foot(pic)
    pebbles(pic, bits)
    pair(name, pic, depth, seed, ledges=3)


boulder("grey-boulder-large", 48, 42,
        [(20, 18, 16, 17, {"flat": 3.0, "tilt": -0.14}), (36, 27, 11, 13, {"flat": 2.8}),
         (10, 32, 9, 9, {"flat": 2.6})],
        [((22, 3), (19, 11), (24, 17), (21, 27)), ((19, 11), (11, 14)), ((37, 16), (39, 24), (36, 31))],
        [(1, 1), (24, 2), (30, 1), (46, 1)], 402, 5)
boulder("grey-boulder-medium", 32, 30,
        [(14, 15, 13, 14, {"flat": 3.0, "tilt": 0.12}), (25, 22, 6.5, 7, {"flat": 2.6})],
        [((12, 2), (15, 9), (12, 15), (14, 22)), ((15, 9), (21, 11))],
        [(1, 1), (17, 1), (30, 1)], 425)
boulder("grey-boulder-cluster", 48, 26,
        [(15, 10, 8, 9, {"flat": 2.8}), (31, 12, 10, 9, {"flat": 2.8, "tilt": 0.1}),
         (7, 18, 6.5, 6, {"flat": 2.5}), (22, 19, 6, 5.5, {"flat": 2.5}), (41, 19, 6, 5.5, {"flat": 2.6})],
        [((31, 4), (29, 10), (33, 15)), ((15, 3), (17, 9))],
        [(14, 1), (30, 2), (34, 1), (0, 1)], 446)


# ---------------------------------------------------------------- the leaning rock stack
def rock_stack():
    pic = new(48, 72)
    slabs = [(21, 63, 18, 8, 3.4, 0), (20, 52, 12, 7, 3.2, 0.1), (24, 42, 13, 6, 3.4, -0.1),
             (25, 33, 9, 6, 3.0, 0.1), (29, 23, 14, 6.5, 3.4, -0.18), (31, 13, 9, 5.5, 3.0, 0.15),
             (34, 6, 6, 4.5, 2.6, 0)]
    for k, (x, y, rx, ry, fl, ti) in enumerate(slabs):
        stone(pic, x, y, rx, ry, 460 + 3 * k, flat=fl, tilt=ti)
        # the shade the slab above will throw on it
        if k + 1 < len(slabs):
            ux, uy, ur = slabs[k + 1][0], slabs[k + 1][1], slabs[k + 1][2]
            for yy in range(int(uy + slabs[k + 1][3]), int(uy + slabs[k + 1][3]) + 3):
                for xx in range(int(ux - ur + 1), int(ux + ur + 2)):
                    if 0 <= yy < 72 and 0 <= xx < 48 and pic[yy, xx] in (S[4], S[3]):
                        pic[yy, xx] = S[2]
    for pts in (((14, 57), (17, 62), (15, 68)), ((28, 59), (31, 65)), ((22, 38), (25, 43), (23, 46)),
                ((33, 18), (30, 23), (33, 27)), ((29, 9), (32, 13))):
        crack(pic, pts)
    stone(pic, 39, 67, 6, 5, 490)
    stone(pic, 5, 67.5, 4, 3.8, 491)
    outline(pic)
    pic = foot(pic)
    return pebbles(pic, [(30, 1), (46, 1)])


pair("rock-stack", rock_stack(), 4, 46, ledges=2)


# ---------------------------------------------------------------- the wind bent pine
def bent_pine(snowy):
    w, h = 64, 88
    trunk, part, side = wood(w, h, [
        (((12, 87), (5, 85), (2, 88)), 2.2, 1), (((18, 87), (25, 85), (29, 88)), 2.4, 1),
        (((14, 86), (10, 62), (22, 48), (26, 34)), 4.6, 2.8, 2.5),
        (((26, 36), (30, 26), (42, 20)), 2.6, 1.3), (((29, 28), (30, 20), (35, 11)), 1.7, 1.0),
        (((20, 50), (30, 46), (40, 46)), 2.0, 1.0),
        (((13, 63), (8, 58), (5, 52)), 1.4, 0.7),
        (((26, 38), (36, 34), (50, 34)), 1.9, 0.9)], 71, fiss=2.4, mid=2.8)
    outline(trunk)
    pic = new(w, h)
    pads = [[(42, 49, 10, 4.5), (50, 47, 8, 3.8), (35, 49, 6, 3.4)],
            [(48, 35, 12, 5), (57, 33, 6.5, 3.6), (38, 36, 8, 4)],
            [(28, 24, 9, 4.6), (40, 21, 13, 6), (52, 19, 10, 4.6)],
            [(26, 13, 7, 4), (36, 9, 11, 5.4), (47, 8, 8, 4)]]
    over(pic, trunk)
    for k, pad in enumerate(pads):
        lay, m = crown(w, h, pad, 80 + k, ramp="needle", kinds="eff", base=3.0, fall=1.0, hi=6)
        for y, x in zip(*np.nonzero(m)):                   # flat undersides, tips blown east
            if y + 1 < h and not m[y + 1, x]:
                lay[y, x] = c("needle", 0)
        outline(lay)
        # the pad's shade on the wood under it
        for y, x in zip(*np.nonzero(m)):
            if y + 3 < h and trunk[y + 3, x] and not m[y + 3, x]:
                pic[y + 3, x] = c("bark", 1)
        over(pic, lay)
        for sx, sy in ((pad[-1][0] + pad[-1][2] - 1, pad[-1][1] - 1), (pad[-1][0] + pad[-1][2] - 2, pad[-1][1] + 2)):
            for j in range(3):
                dot(pic, int(sx + j), int(sy - j // 2), c("needle", 1 + (j == 1)))
    if snowy:
        need = {c("needle", k) for k in range(7)}
        pic = snow(pic, 3, 5, where=lambda x, y: pic[y, x] in need, least=3)
    return tufts(rooted(foot(pic)), [(3, 9), (18, 26)], 7, tall=5)


save("bent-pine", bent_pine(False))
save("bent-pine-winter", bent_pine(True))


# ---------------------------------------------------------------- low plants
def heather(w, h, mounds, seed, season):
    """Low rounded clumps of upright sprigs: dark wiry foot, green stems, bells on top."""
    rng = random.Random(seed)
    pic = new(w, h)
    tone = {"spring": ("lawn", (1, 2, 3, 5)), "bloom": ("leaf", (2, 3, 3, 4)), "winter": ("leaf", (2, 3, 4, 5)), "fall": ("moss", (0, 1, 1, 2))}[season]
    for cx, rx, top in mounds:
        for k in range(int(rx * 4)):
            u = rng.uniform(-1, 1)
            x = cx + u * rx
            ht = max(3, (h - 1 - top) * math.sqrt(max(0.05, 1 - u * u * 0.85)) - rng.uniform(0, 3))
            blade(pic, int(x), h - 1 - rng.choice((0, 0, 1)), int(round(u * 3)), int(ht), tone[0],
                  list(tone[1]), bend=1.3)
        if season == "winter":
            continue
        for k in range(int(rx * 4.2)):
            u = rng.uniform(-0.95, 0.95)
            y0 = h - 1 - (h - 1 - top) * math.sqrt(max(0.05, 1 - u * u * 0.85))
            x, y = int(cx + u * (rx + 2)), int(y0 + rng.uniform(-1, (h - top) * 0.4))
            if season in ("bloom", "fall"):
                lit = u < 0.25 and y < y0 + 4
                for j, t in enumerate((5 if lit else 4, 4 if lit else 3, 3 if lit else 2)):
                    dot(pic, x, y + j, c("root", t))
                if lit:
                    dot(pic, x + 1, y + 1, c("root", 3))
            elif k % 3 == 0:
                dot(pic, x, y, c("leaf", 5))
    if season == "winter":
        out = pic.copy()
        for x in range(w):
            ys = np.nonzero(pic[:, x])[0]
            if len(ys) and h2(x // 3, 1, seed) > 0.3:
                out[ys[0], x] = c("lawn", 7)
                out[ys[0] + 1, x] = c("lawn", 6 if x % 3 else 1)
        pic = out
    return pic


for nm, w, h, md, sd in (("heather-a", 32, 18, [(9, 8, 5), (22, 9, 2), (16, 7, 7)], 5),
                         ("heather-b", 20, 14, [(8, 7, 2), (14, 5, 5)], 6)):
    save(nm, heather(w, h, md, sd, "bloom"))
    save(nm + "-fall", heather(w, h, md, sd, "fall"))
    save(nm + "-spring", heather(w, h, md, sd, "spring"))
    save(nm + "-winter", heather(w, h, md, sd, "winter"))


def alpine():
    pic = new(28, 15)
    for x in range(2, 26):                                 # a low cushion of leaves
        top = 9 - 2.5 * math.sin((x - 2) / 23 * math.pi) + 1.5 * h2(x // 2, 1, 4)
        for y in range(int(top), 15):
            if h2(x // 2, y, 6) > 0.5 and y > 12:
                continue
            pic[y, x] = c("leaf", 5 if y < top + 1.5 and x % 3 else 4 if y < 12 and (x + y) % 3 else 3 if y < 13 else 2)
    fl = {"w": ("linen", 4), "v": ("linen", 3), "y": ("bloom", 1), "b": ("azure", 3), "B": ("azure", 4),
          "d": ("azure", 2), "g": ("leaf", 1)}
    white = grid(".ww.\nwyyw\nwyyv\n.vv.\n", fl)
    blue = grid(".B.\nByb\n.b.\n.d.\n", fl)
    for p, spots in ((white, ((3, 5), (12, 2), (20, 6))), (blue, ((8, 5), (17, 4), (24, 7), (10, 9), (15, 9)))):
        for x, y in spots:
            over(pic, p, x, y)
            dot(pic, x + 1, y + 4, c("leaf", 1))
    return pic


save("alpine-flowers", alpine())


def dry_shrub(kind):
    rng = random.Random(9)
    w, h = 30, 24
    pic = new(w, h)
    tips = []
    for k in range(9):
        f = (k - 4) / 4
        x0, y0 = 15 + f * 2.5, h - 1
        a = -math.pi / 2 + f * 1.05 + rng.uniform(-0.1, 0.1)
        ln = (19 - 5 * abs(f)) * rng.uniform(0.85, 1)
        x, y = x0, y0
        for s in range(int(ln)):
            dot(pic, int(x), int(y), c("bark", 2 if s < 4 else 4 if k % 2 else 3))
            if s < 6:
                dot(pic, int(x) + 1, int(y), c("bark", 1))
            if s in (7, 11, 15):
                b = a + (0.75 if (s + k) % 2 else -0.75)
                for j in range(1, 5):
                    dot(pic, int(x + j * math.cos(b)), int(y + j * math.sin(b)), c("bark", 3))
                tips.append((x + 4.5 * math.cos(b), y + 4.5 * math.sin(b)))
            x, y = x + math.cos(a), y + math.sin(a)
            a += 0.02 * f
        tips.append((x, y))
    if kind != "winter":
        for i, (x, y) in enumerate(tips):                  # small grey green leaves in pairs
            for dx, dy, t in ((0, 0, 3), (1, 0, 2), (0, -1, 4), (-1, 1, 2)):
                if (i + dx) % 4 != 3:
                    dot(pic, int(x) + dx, int(y) + dy, c("moss", t))
        return foot(pic)
    for i, (x, y) in enumerate(tips):
        if i % 2:
            for dx in (-1, 0, 1):
                dot(pic, int(x) + dx, int(y), c("lawn", 7 if dx < 1 else 1))
    return foot(pic)


save("dry-shrub", dry_shrub("green"))
save("dry-shrub-winter", dry_shrub("winter"))


# ---------------------------------------------------------------- dwarven waymark, cairn
def waymark():
    pic = new(24, 32)
    block(pic, 1, 25, 22, 7, 2, 3)                         # the plinth
    rect(pic, 4, 6, 16, 20, S[0])                          # the shaft
    rect(pic, 5, 6, 14, 20, S[3])
    rect(pic, 5, 6, 1, 20, S[4])
    rect(pic, 16, 6, 3, 20, S[2])
    rect(pic, 18, 6, 1, 20, S[1])
    rect(pic, 5, 6, 14, 2, S[1])
    poly(pic, [(3, 6), (3, 3), (6, 0), (17, 0), (20, 3), (20, 6)], S[0])   # the hipped cap
    poly(pic, [(4, 5), (4, 3), (6, 1), (17, 1), (19, 3), (19, 5)], S[3])
    rect(pic, 6, 1, 11, 2, S[4])
    rect(pic, 4, 5, 16, 1, S[2])
    over(pic, grid("""
bbbbbbbbbbb
bw.bwwwb.wb
b..bbwbb..b
...........
.....b.....
....bwb....
...bwbwb...
..bwb.bwb..
...bwbwb...
....bwb....
.....b.....
...........
bbb.b.b.bbb
.b.bbbbb.b.
""", {"b": ("stone", 1), "w": ("stone", 4)}), 6, 9)
    dot(pic, 4, 6, 0), dot(pic, 19, 6, 0)
    # chipped corner
    dot(pic, 19, 1, 0), dot(pic, 18, 1, S[0]), dot(pic, 17, 2, S[2])
    return pic


pair("waymark-stone", waymark(), 3, 12)


def cairn():
    pic = new(32, 34)
    for k, (x, y, rx, ry) in enumerate(((7, 27, 6.5, 5.5), (25, 27, 6.5, 5.5), (8, 19, 5.5, 4.4), (24, 19, 5.5, 4.4),
                                        (16, 13, 11, 4), (16, 7, 6.5, 3.6), (16, 2.8, 3.4, 2.6))):
        stone(pic, x, y, rx, ry, 520 + k, flat=2.9)
    rect(pic, 11, 17, 10, 14, S[0])                        # the niche
    rect(pic, 12, 17, 8, 12, c("void", 0))
    stone(pic, 16, 31, 13, 3, 530, flat=3.4)
    outline(pic)
    over(pic, grid("""
...f...
..fFf..
...f...
.oFFfo.
.oOOOo.
..ooo..
""", {"f": ("amber", 3), "F": ("gold", 4), "o": ("amber", 1), "O": ("amber", 2)}), 12, 22)
    # a faded wool ribbon tied round the cap stone
    for x, y in ((12, 11), (13, 11), (14, 12), (15, 12), (16, 12), (17, 12), (18, 11), (19, 11)):
        dot(pic, x, y, c("cloth", 3 if x % 3 else 4))
    for j in range(5):
        dot(pic, 20 + (j > 2), 11 + j, c("cloth", 3 - j // 2))
    return foot(pic)


pair("cairn-shrine", cairn(), 3, 14, least=4)


# ---------------------------------------------------------------- the rockfall over the mine
def rockfall():
    w, h = 112, 88
    pic = new(w, h)
    rows = [  # back to front: blocks (x, y, rx, ry), great ones among small, none in a course
        [(45, 19, 9, 8), (62, 14, 15, 13), (79, 24, 8, 7), (33, 29, 8, 7)],
        [(23, 42, 9, 8), (47, 34, 15, 11), (70, 36, 10, 12), (86, 38, 10, 9), (99, 47, 6, 5)],
        [(12, 57, 8, 7), (31, 54, 10, 12), (52, 55, 12, 9), (76, 55, 15, 12), (97, 60, 10, 9), (60, 45, 6, 5)],
        [(8, 74, 7, 7), (23, 70, 12, 13), (42, 70, 8, 7), (60, 72, 15, 14), (82, 73, 9, 8), (99, 75, 10, 10)],
        [(37, 80, 9, 6), (12, 82, 6, 4), (78, 82, 7, 4.5), (88, 84, 4, 3), (50, 84, 4, 3), (107, 84, 4, 3)]]
    k = 0
    for r, row in enumerate(rows):
        for x, y, rx, ry in row:
            stone(pic, x, y, rx, ry, 610 + 7 * k, flat=2.5 + 1.1 * h2(k, 1), tilt=0.7 * (h2(k, 2) - 0.5),
                  lift=-1 if r < 2 and rx < 11 or h2(k, 9) > 0.8 else 0)
            if rx >= 12:
                a = 1 if h2(k, 5) > 0.5 else -1
                q = int(3 * h2(k, 6))
                crack(pic, [(int(x - (2 + q) * a), int(y - ry + 3)), (int(x + (2 - q) * a), int(y - 2 + q)),
                            (int(x + 5 * a), int(y + 2)), (int(x + 4 * a), int(y + ry * 0.6))])
            k += 1
        if r == 1:                                         # the mine's own timbers, snapped
            beam(pic, (30, 20), (52, 44), (4, 3, 3, 2, 1), rim=True, grain=4)
        if r == 2:
            beam(pic, (72, 62), (101, 34), (5, 4, 3, 2, 1), rim=True, grain=5)
            beam(pic, (7, 47), (24, 64), (4, 3, 2, 1), rim=True, grain=6)
    for x0, y0, dx, dy in ((30, 20, -1, -1), (101, 34, 1, -1), (7, 47, -1, -1)):   # splintered ends
        for j, (ax, ay) in enumerate(((0, 0), (1, 1), (0, 2), (2, 0))):
            dot(pic, x0 + dx * ax, y0 + dy * ay, c("siding", 5 if j % 2 else 3))
    outline(pic, skip=("siding",))
    pic = foot(pic)
    return pebbles(pic, [(1, 1), (40, 2), (52, 1), (66, 2), (75, 1), (90, 1), (109, 1)])


pair("rockfall", rockfall(), 4, 61, least=6, ledges=4)


# ---------------------------------------------------------------- the stonekeeper's yard
def iron(pic, x, y, w, h):
    rect(pic, x, y, w, h, c("water", 1))
    rect(pic, x, y, w, 1, c("shoal", 3))


def bench():
    pic = new(48, 32)
    for x in (4, 38):                                      # legs and brace
        beam(pic, (x + 2, 16), (x + 2, 31), (4, 3, 2, 1))
    beam(pic, (8, 26), (38, 26), (3, 2, 1))
    rect(pic, 1, 10, 46, 10, c("siding", 0))               # the thick top
    rect(pic, 2, 11, 44, 5, c("siding", 5))
    rect(pic, 2, 11, 44, 1, c("siding", 6))
    rect(pic, 2, 14, 44, 1, c("siding", 4))
    rect(pic, 2, 16, 44, 3, c("siding", 3))
    rect(pic, 2, 18, 44, 1, c("siding", 2))
    for x in (13, 29):
        rect(pic, x, 16, 1, 3, c("siding", 1))
    block(pic, 5, 1, 17, 13, 4, 8)                         # the block in work, a leaf half cut
    over(pic, grid("..b..\n.bwb.\nbwbwb\n.bbb.\n", {"b": ("stone", 1), "w": ("stone", 4)}), 11, 7)
    over(pic, grid("""
..........pppp.
.........pPPPPp
.k..k....pPPPPp
kKk.kK...pppppp
kKk.kK.....sS..
.S...S.....sS..
.S...S.....sS..
.s...s......s..
""", {"k": ("shoal", 0), "K": ("shoal", 4), "S": ("siding", 6), "s": ("siding", 2), "p": ("siding", 1),
      "P": ("siding", 4)}), 25, 5)
    for x, y in ((24, 13), (23, 14), (39, 13)):
        dot(pic, x, y, S[4])
    pebbles(pic, [(14, 1), (20, 2), (27, 1), (31, 1)])
    return pic


pair("yard-bench", bench(), 2, 7, least=3)

p = new(32, 24)
block(p, 7, 0, 17, 13, 4, 3)
block(p, 1, 10, 15, 14, 4, 4)
block(p, 16, 11, 15, 13, 4, 5, tone=3)
pair("cut-blocks-small", p, 3, 15)

p = new(48, 40)
block(p, 14, 0, 20, 14, 4, 11)
block(p, 5, 11, 19, 15, 4, 12)
block(p, 24, 12, 18, 14, 4, 13)
block(p, 0, 24, 16, 16, 4, 14)
block(p, 16, 23, 17, 17, 4, 15)
block(p, 33, 25, 15, 15, 4, 16)
rect(p, 3, 38, 8, 2, c("siding", 2)), rect(p, 21, 38, 8, 2, c("siding", 2)), rect(p, 37, 38, 7, 2, c("siding", 2))
pair("cut-blocks-large", p, 3, 16)


def sledge():
    pic = new(56, 28)
    beam(pic, (3, 25), (47, 25), (5, 4, 2, 1), grain=2)     # the near runner, turned up in front
    beam(pic, (47, 25), (53, 18), (5, 4, 2, 1))
    beam(pic, (6, 20), (46, 20), (5, 3, 2), grain=3)
    for x in (9, 24, 39):
        beam(pic, (x, 20), (x, 25), (4, 3, 2))
    block(pic, 11, 0, 29, 20, 6, 21)
    for x in (18, 32):                                     # ropes over the block
        for y in range(1, 19):
            dot(pic, x, y, c("cream", 3 if y % 3 else 1))
            dot(pic, x + 1, y, c("cream", 2 if y % 3 else 1))
    pts = [(50, 19), (52, 22), (54, 25), (55, 26), (53, 27)]   # the drag rope
    for a, b in zip(pts, pts[1:]):
        line(pic, *a, *b, c("cream", 2))
    return pic


pair("stone-sledge", sledge(), 3, 17, least=3)


def lintel():
    pic = new(56, 28)
    for x in (5, 43):                                      # two trestles
        block(pic, x, 17, 9, 11, 2, 40 + x)
    rect(pic, 0, 2, 56, 17, S[0])
    rect(pic, 1, 3, 54, 4, S[4])
    rect(pic, 1, 7, 54, 11, S[3])
    rect(pic, 1, 7, 54, 1, S[2])
    rect(pic, 1, 17, 54, 1, S[2])
    rect(pic, 53, 8, 2, 10, S[2])
    # the carved half: the old portal's teeth and lozenge
    rect(pic, 2, 9, 29, 7, S[2])
    for k in range(2):
        x = 3 + 18 * k
        for j in range(5):
            rect(pic, x + j, 10 + j, 9 - 2 * j, 1, S[4] if j < 4 else S[3])
        rect(pic, x, 9, 10, 1, S[1])
    over(pic, grid("...b...\n..bwb..\n.bwbwb.\n..bwb..\n...b...\n", {"b": ("stone", 1), "w": ("stone", 4)}), 13, 10)
    # the rough half: drawn line, chisel strokes, a broken edge
    for x in range(32, 52, 3):
        dot(pic, x, 10 + x % 4, S[2]), dot(pic, x + 1, 9 + x % 4, S[2]), dot(pic, x + 2, 12 + x % 3, S[4])
    rect(pic, 33, 15, 19, 1, S[4])
    for x, y in ((55, 2), (54, 2), (55, 3), (55, 18), (0, 2), (0, 18)):
        dot(pic, x, y, 0)
    rect(pic, 53, 3, 1, 2, S[2])
    return pebbles(pic, [(18, 1), (24, 2), (30, 1), (35, 1), (38, 2)])


pair("carved-lintel", lintel(), 2, 18, least=5)


# ---------------------------------------------------------------- the quarry's gear
def derrick():
    w, h = 64, 96
    pic = new(w, h)
    beam(pic, (22, 10), (4, 93), (3, 2, 1), grain=2)        # stays
    beam(pic, (24, 10), (40, 88), (3, 2, 1), grain=3)
    beam(pic, (6, 90), (38, 90), (4, 3, 2), grain=4)        # sill
    beam(pic, (22, 6), (22, 92), (6, 5, 4, 3, 2), grain=5)  # the mast
    beam(pic, (25, 74), (58, 12), (6, 5, 3, 2), grain=6)    # the boom
    rope = c("cream", 2)
    line(pic, 23, 7, 58, 10, rope)
    line(pic, 23, 9, 45, 34, c("cream", 1))
    for y in range(13, 47):
        dot(pic, 59, y, c("cream", 3 if y % 3 else 1))
    line(pic, 26, 80, 33, 66, rope)
    for x, y in ((22, 7), (57, 11)):                       # sheaves
        over(pic, grid(".kk.\nkKKk\nkKdk\n.kk.\n", {"k": ("shoal", 0), "K": ("shoal", 3), "d": ("water", 1)}), x - 1, y - 2)
    over(pic, grid(".kk.\nkKKk\n.kk.\n.K..\n.KK.\n", {"k": ("shoal", 0), "K": ("shoal", 3)}), 57, 46)
    line(pic, 58, 51, 52, 57, c("cream", 2)), line(pic, 59, 51, 62, 57, c("cream", 2))
    block(pic, 48, 56, 16, 13, 4, 9)
    # the winch
    rect(pic, 13, 74, 20, 11, c("siding", 0))
    for x in range(14, 32):
        for j, t in enumerate((4, 5, 4, 3, 3, 2, 2, 1, 1)):
            pic[75 + j, x] = c("cream", max(1, t - 1)) if 17 < x < 28 and x % 2 else c("siding", t)
    rect(pic, 12, 72, 3, 16, c("siding", 1)), rect(pic, 12, 72, 1, 16, c("siding", 5))
    rect(pic, 31, 72, 3, 16, c("siding", 1)), rect(pic, 31, 72, 1, 16, c("siding", 4))
    for x, y in ((34, 79), (35, 79), (36, 78), (36, 77), (36, 76), (36, 75), (37, 74), (38, 74), (39, 74)):
        dot(pic, x, y, c("shoal", 1)), dot(pic, x, y + 1, c("water", 0))
    for y in (16, 40, 60):                                 # iron bands on the mast
        rect(pic, 20, y, 5, 2, c("shoal", 0)), dot(pic, 20, y, c("shoal", 3))
    stone(pic, 5, 91.5, 5, 4, 540), stone(pic, 38, 92, 5, 3.8, 541), stone(pic, 21, 93, 7, 3, 542)
    return outline(pic, skip=("cream", "shoal", "water"))


pair("derrick", derrick(), 3, 22, least=4, where=lambda x, y: not (y > 12 and x > 57 and y < 56))


def cart(load):
    pic = new(28, 25)
    if load:
        for k, (x, y, rx, ry) in enumerate(((9, 5, 5, 4.5), (18, 4.5, 5.5, 4.5), (14, 7, 5, 4), (22, 7.5, 3.6, 3))):
            stone(pic, x, y, rx, ry, 560 + k)
    body = [(1, 7), (26, 7), (23, 19), (4, 19)]
    poly(pic, body, c("water", 0))
    poly(pic, [(2, 8), (25, 8), (22, 18), (5, 18)], c("shoal", 1))
    for y in range(9, 18):                                 # sheet iron, lit on the left
        for x in range(28):
            if pic[y, x] == c("shoal", 1):
                pic[y, x] = c("shoal", 2 if x < 9 else 1 if x < 18 else 0)
    rect(pic, 1, 7, 26, 3, c("water", 0)), rect(pic, 2, 8, 24, 1, c("shoal", 3)), rect(pic, 2, 9, 24, 1, c("shoal", 1))
    for x in (4, 13, 22):
        rect(pic, x, 10, 2, 8, c("water", 0)), rect(pic, x, 10, 1, 8, c("shoal", 3)), dot(pic, x, 14, c("amber", 2))
    rect(pic, 4, 18, 20, 2, c("siding", 1)), rect(pic, 4, 18, 20, 1, c("siding", 3))
    wheel = grid(".kkkk.\nkKKKkk\nkKddKk\nkKdkKk\nkkKKkk\n.kkkk.\n", {"k": ("water", 0), "K": ("shoal", 2), "d": ("shoal", 0)})
    over(pic, wheel, 4, 19), over(pic, wheel, 18, 19)
    return pic


pair("mine-cart", cart(True), 2, 23, least=4)


def rail(kind):
    pic = new(16, 16)
    tie = lambda x, y, w, h: (rect(pic, x, y, w, h, c("siding", 1)), rect(pic, x, y, w, h - 1, c("siding", 3)),  # noqa: E731
                              rect(pic, x, y, w, 1, c("siding", 4)))
    if kind == "h":
        for x in (2, 10):
            tie(x, 1, 4, 14)
            rect(pic, x + 3, 1, 1, 14, c("siding", 1))
        for y in (3, 10):
            rect(pic, 0, y, 16, 1, S[4]), rect(pic, 0, y + 1, 16, 1, S[2]), rect(pic, 0, y + 2, 16, 1, S[0])
    elif kind == "v":
        for y in (2, 10):
            tie(1, y, 14, 4)
        for x in (3, 10):
            rect(pic, x, 0, 1, 16, S[4]), rect(pic, x + 1, 0, 1, 16, S[2]), rect(pic, x + 2, 0, 1, 16, S[0])
    else:
        oy = 16 if kind == "down" else 0                   # joins the east side to the south or north
        for an in (0.28, 0.79, 1.3):                            # fanned sleepers
            a = math.pi + an if kind == "down" else math.pi - an
            for r in np.arange(2.5, 15.5, 0.2):
                for q in np.arange(-1.2, 1.3, 0.2):
                    x = 16 + r * math.cos(a) - q * math.sin(a)
                    y = oy + r * math.sin(a) + q * math.cos(a)
                    if 0 <= x < 16 and 0 <= y < 16:
                        pic[int(y), int(x)] = c("siding", 1 if q > 0.4 else 3)
        # The rails meet the straight pieces' lit rows 3 and 10 and their lit columns 3 and 10.
        for yy in range(64):
            for xx in range(64):
                fx, fy = (xx + 0.5) / 4, (yy + 0.5) / 4
                for a_, b_ in ((12.5, 12.5), (5.5, 5.5)) if kind == "down" else ((12.5, 10.5), (5.5, 3.5)):
                    if abs((math.hypot((16 - fx) / a_, (oy - fy) / b_) - 1) * (a_ + b_) / 2) < 0.4:
                        pic[int(fy), int(fx)] = S[4]
        lit = pic == S[4]
        for y in range(15, -1, -1):
            for x in range(15, -1, -1):
                if lit[y, x]:
                    for dx, dy, t in ((1, 1, 0), (0, 1, 2)):
                        if x + dx < 16 and y + dy < 16 and not lit[y + dy, x + dx]:
                            pic[y + dy, x + dx] = S[t]
    return pic


def rail_snow(pic):
    out, wood_ = pic.copy(), {c("siding", k) for k in range(8)}
    for y in range(16):
        for x in range(16):
            if pic[y, x] in wood_ and h2(x // 2, y // 2, 3) > 0.45:
                out[y, x] = c("lawn", 6 if h2(x, y, 4) > 0.2 else 1)
    return out


for kind, name in (("h", "rail-across"), ("v", "rail-down"), ("down", "rail-bend-down"), ("up", "rail-bend-up")):
    p = rail(kind)
    save(name, p)
    save(name + "-winter", rail_snow(p))

p = new(20, 24)
over(p, rail("h")[:, :10], 0, 8)
stone(p, 16, 21, 4, 3, 550)
beam(p, (13, 6), (13, 22), (5, 4, 2, 1))
beam(p, (17, 9), (17, 20), (4, 3, 1))
rect(p, 8, 9, 5, 13, c("siding", 0)), rect(p, 9, 10, 3, 11, c("cloth", 2)), rect(p, 9, 10, 1, 11, c("cloth", 3))
rect(p, 9, 14, 3, 3, c("shoal", 3)), rect(p, 11, 14, 1, 3, c("shoal", 1))
pair("rail-buffer", p, 2, 25, least=5)


def rack():
    pic = new(40, 32)
    for x in (3, 34):
        beam(pic, (x + 1.5, 9), (x + 1.5, 31), (5, 4, 2, 1))
    beam(pic, (1, 16), (39, 16), (4, 3, 2), grain=5)
    leg = {"k": ("shoal", 0), "K": ("shoal", 3), "L": ("shoal", 4), "S": ("siding", 5), "s": ("siding", 2),
           "o": ("water", 0)}
    pick = grid("""
..kkkkk..
.kLKKKkk.
kLksSkkKk
kk.sS..kk
k..sS...k
...sS....
...sS....
...sS....
...sS....
...sS....
...sS....
...sS....
...sS....
...sS....
...sS....
...sS....
...sS....
...sS....
...ss....
""", leg)
    spade = grid("""
.ssss.
.s..s.
.ssss.
..sS..
..sS..
..sS..
..sS..
..sS..
..sS..
..sS..
..sS..
..sS..
.kkkk.
kLKKKk
kLKKKk
kLKKKk
kLKKKk
.kLKk.
..kk..
""", leg)
    sledge_ = grid("""
okkkkko
kLKKKKk
kLKKKkk
okkkkko
...sS..
...sS..
...sS..
...sS..
...sS..
...sS..
...sS..
...sS..
...sS..
...sS..
...sS..
...sS..
...sS..
...ss..
""", leg)
    over(pic, pick, 6, 6), over(pic, spade[::-1], 17, 3), over(pic, sledge_, 25, 5)
    beam(pic, (6, 26), (34, 25), (5, 4, 2), grain=6)
    return pic


pair("tool-rack", rack(), 2, 26, least=3)

p = new(48, 36)
for k, (x, y, w_) in enumerate(((17, 0, 16), (9, 9, 16), (25, 10, 15), (1, 19, 15), (16, 20, 16), (32, 19, 15))):
    block(p, x, y + 1, w_, 16, 5, 60 + k)
for x in (4, 20, 37):
    rect(p, x, 35, 7, 1, c("siding", 2))
rect(p, 21, 3, 8, 3, S[2]), rect(p, 22, 4, 7, 2, S[1])       # a lewis hole for the crane's hook
pair("stone-stack", p, 3, 27)


def props():
    pic = new(48, 28)
    for r, (n, x0) in enumerate(((3, 11), (4, 6), (5, 1))):
        for k in range(n):
            x, y = x0 + 9 * k + (k % 2), 1 + 8 * r
            rect(pic, x, y, 10, 10, c("bark", 0))
            for yy in range(8):
                for xx in range(8):
                    d = math.hypot(xx - 3.5, yy - 3.5)
                    t = 3 if d > 3.2 else 6 if d > 2.4 else 5 if d > 1.4 else 4 if d > 0.8 else 3
                    if d < 4.4:
                        pic[y + 1 + yy, x + 1 + xx] = c("bark", t + (1 if xx + yy < 5 and 0.8 < d < 2.5 else 0))
            for qx, qy in ((0, 0), (9, 0), (0, 9), (9, 9)):
                pic[y + qy, x + qx] = 0 if r == 0 and qy == 0 else c("bark", 0)
    for x in (0, 45):                                      # stakes hold the pile
        beam(pic, (x + 1.5, 10), (x + 1.5, 27), (4, 3, 2)[:2 + (x == 0)])
    return pic


pair("timber-props", props(), 3, 28)


def spoil():
    w, h = 48, 32
    pic = new(w, h)
    n = noise(w, h, 5, 8)
    for x in range(w):
        u = abs((x + 0.5 - 23) / 24)
        top = 4 + 25 * (u * (1.12 if x < 23 else 0.92)) ** 2.1 + 6 * (n[4, x] - 0.5)
        for y in range(int(top), h):
            slope = (x - 23) / 24
            v = 2.9 - 1.5 * slope - 0.6 * (y - top) / h + 1.1 * (n[y, x] - 0.5) + 0.7 * (h2(x // 2, y // 2, 8) - 0.5)
            pic[y, x] = S[int(max(1, min(4, round(v))))]
    out = pic.copy()
    for k in range(34):                                    # single stones lie on the slope
        x, y = int(h2(k, 1, 8) * w), int(h2(k, 2, 8) * h)
        if 1 < x < w - 4 and y + 2 < h and pic[max(0, y - 1), x] and pic[y, min(w - 1, x + 3)]:
            r = 1 if k % 3 else 2
            rect(out, x, y, r + 1, r, S[4]), rect(out, x, y + r, r + 1, 1, S[1])
            dot(out, x + r + 1, y, S[2])
    for k, (x, y, rx, ry) in enumerate(((7, 28, 4.5, 3.6), (38, 27.5, 5, 4), (28, 29, 3.4, 2.6))):
        stone(out, x, y, rx, ry, 570 + k)
    outline(out)
    out[h - 1, :] = 0                                      # it runs out in loose stones, not a line
    for x in range(1, w - 1):
        if 9 < x < 34 and h2(x // 2, 9, 8) > 0.35:
            out[h - 1, x] = S[1 if x % 4 else 2]
    return out


pair("spoil-heap", spoil(), 4, 29)


def pit_lantern(lit):
    pic = new(20, 38)
    beam(pic, (5, 2), (5, 37), (5, 4, 2, 1), grain=3)
    beam(pic, (3, 6), (17, 6), (5, 3))
    line(pic, 7, 13, 12, 8, c("siding", 2))
    g = {"k": ("water", 0), "K": ("shoal", 2), "L": ("shoal", 4)}
    g.update({"a": ("amber", 3), "g": ("gold", 3), "w": ("gold", 4)} if lit else
             {"a": ("shoal", 0), "g": ("shoal", 1), "w": ("shoal", 2)})
    over(pic, grid("""
...k...
..kKk..
.kLKKk.
kkkkkkk
.kagak.
.kgwgk.
.kgwgk.
.kagak.
kKKKKKk
.kkkkk.
""", g), 12, 8)
    stone(pic, 5, 34.5, 5, 3, 580)
    for x in range(20):                                    # its dark rim
        for y in range(30, 38):
            if pic[y, x] in (S[1], S[2], S[3], S[4]) and (y > 36 or not pic[y + 1, x] or x in (0, 9) or not pic[y - 1, x]):
                pic[y, x] = S[0]
    return pic


for nm, lit in (("pit-lantern", False), ("pit-lantern-lit", True)):
    pair(nm, pit_lantern(lit), 2, 30, least=3)


def ladder():
    pic = new(20, 60)
    for y in range(6, 58, 6):
        x = 3 + (58 - y) * 0.03
        rect(pic, int(x) + 2, y, 12, 3, c("siding", 0)), rect(pic, int(x) + 2, y, 12, 1, c("siding", 5))
        rect(pic, int(x) + 2, y + 1, 12, 1, c("siding", 3))
    beam(pic, (5.5, 1), (3, 59), (5, 4, 2), grain=2)
    beam(pic, (14.5, 1), (17, 59), (5, 4, 2), grain=3)
    for y in (7, 49):
        for x in (4, 15):
            rect(pic, x + (y > 40) * (x > 9), y, 2, 2, c("cream", 2))
    return pic


pair("ladder", ladder(), 1, 31, least=99)

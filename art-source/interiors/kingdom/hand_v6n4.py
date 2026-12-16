"""V6n4 (note 136, V6): fixes from review V6n3 and the hand placed marks round on the restored hall key
frame. Run once (the PNGs are the source afterwards; `seed_hall.py` stays FROZEN). Writes into this folder:

- `counter-hub-a`, `counter-hub-b` (64x32 stone plinth counters with oak tops and a brass strip: a ledger
  on one, baskets on the other), `lectern` (16x32), `pennant-pole` (16x48), `ladder` (16x32), `mat-stall`
  (44x18), `crates-hub` (32x32 stack), `bench-b` (the second hub bench, red seat pad), `settle-b`,
  `seat-step` (40x8);
- the six `scroll-*` redrawn as wall scrolls on an oak rail with rolled ends (16x20, ribbon in the room's
  colour, one small mark each, no letters);
- `floor-seat` (32x32, a chequer of two dressed stones), `floor-hall-slate` (no dark streaks, one step
  lighter), `floor-hall-planks` (one step lighter), `floor-hall-rush` (a step darker, calmer);
- `chimney-breast` (darker, pilasters, a stepped flue taper, soot) and `recess-*` (five 48x18 fills for the
  black arch recesses: statue niche, pot, bundle, shelf of jars, bench);
- `marks-v6n4.json`: the hand placed marks, explicit pixels [x, y, op] on the 768x400 key frame: chips,
  cracks, scuffs, a worn path from the door to the plaque and from the hub to each room, soot over every
  lamp and the hearths. Op u: one step lighter, d: one step darker, k: stone 1 (a crack), s: soot (stone 1
  or darker by one on stone and walls).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6n2 as n2  # noqa: E402

g, h, ks, px = n2.g, n2.h, n2.ks, n2.px
K, Sd, Au, Cl, Cr, Th, Bk, O, O1, I = n2.K, n2.Sd, n2.Au, n2.Cl, n2.Cr, n2.Th, n2.Bk, n2.O, n2.O1, n2.I
Cl, Cr = Cr, Cl  # here Cl is the cream ramp and Cr the red cloth (hand_v6n2 names them the other way)
put, new, load, save, up, dn, art = n2.put, n2.new, n2.load, n2.save, n2.up, n2.dn, n2.art
INT = n2.INT


def box(a, x0, y0, x1, y1, v):
    a[y0:y1, x0:x1] = v


# ------------------------------------------------------------------ counters
def counter(variant):
    a = new(64, 32)
    box(a, 0, 14, 64, 31, O)
    box(a, 1, 14, 63, 21, Sd(3))  # the oak top
    box(a, 1, 14, 63, 15, Sd(4))
    box(a, 1, 20, 63, 21, Sd(2))
    for x in (9, 23, 37, 51):  # plank joints, hand placed offsets
        box(a, x, 15, x + 1, 20, Sd(2))
    put(a, 17, 14, Sd(2))
    put(a, 17, 15, Sd(2))
    put(a, 16, 44, Sd(4))
    put(a, 18, 30, Sd(2))
    box(a, 1, 21, 63, 23, Au(2))  # the brass strip
    box(a, 1, 21, 63, 22, Au(3))
    for x in (6, 22, 40, 57):
        put(a, 22, x, Au(2))
    box(a, 2, 23, 62, 30, K(2))  # the dressed stone plinth
    for (x0, x1) in ((2, 17), (18, 34), (35, 47), (48, 62)):
        box(a, x0, 23, x1, 24, K(4))
        box(a, x0, 24, x0 + 1, 30, K(3))
        box(a, x0 + 1, 24, x1 - 1, 29, K(3) if (x0 // 3) % 2 else K(2))
        box(a, x1 - 1, 24, x1, 30, K(1))
    box(a, 2, 29, 62, 30, K(1))
    box(a, 0, 23, 3, 31, K(3))  # end piers, a step proud
    box(a, 61, 23, 64, 31, K(3))
    box(a, 0, 23, 1, 31, K(4))
    box(a, 63, 23, 64, 31, K(1))
    box(a, 0, 30, 64, 31, K(1))
    if variant == "a":  # an open ledger, an ink pot and a quill, a stack of tally sheets
        box(a, 10, 8, 26, 15, O)
        box(a, 11, 9, 18, 14, Cl(4))
        box(a, 18, 9, 25, 14, Cl(3))
        box(a, 17, 9, 18, 14, O1)
        for y in (10, 12):
            box(a, 12, y, 16, y + 1, O1)
            box(a, 19, y, 23, y + 1, O1)
        put(a, 11, 20, Au(3))
        put(a, 11, 21, Au(3))
        put(a, 13, 13, Cr(3))
        box(a, 32, 11, 36, 15, O)
        box(a, 33, 12, 35, 14, Th(2))
        put(a, 10, 34, Cl(4))
        put(a, 9, 35, Cl(4))
        put(a, 8, 36, Cl(3))
        box(a, 42, 11, 54, 15, O)
        box(a, 43, 12, 53, 14, Cl(3))
        box(a, 43, 11, 53, 12, Cl(4))
        put(a, 13, 47, Cr(3))
        box(a, 44, 13, 52, 14, Cl(2))
    else:  # two baskets: apples and greens
        for bx, fill in ((8, Cr(3)), (30, I("leaf", 3))):
            box(a, bx, 7, bx + 14, 15, O)
            box(a, bx + 1, 8, bx + 13, 14, I("thatch", 4))
            for y in (9, 11, 13):
                for x in range(bx + 1, bx + 13, 2):
                    put(a, y, x, I("thatch", 3))
            for x in range(bx + 2, bx + 12, 3):  # the fruit and greens heaped over the rim
                box(a, x, 5, x + 3, 8, fill)
                put(a, 5, x, up(fill))
        box(a, 48, 9, 58, 15, O)  # a folded cloth and a small scale
        box(a, 49, 10, 57, 14, I("azure", 3))
        box(a, 49, 10, 57, 11, I("azure", 4))
        put(a, 12, 53, Au(3))
        put(a, 12, 52, Au(3))
    return a


# ------------------------------------------------------------------ hub standing pieces
def lectern():
    rows = [
        "................",
        "................",
        "..ooooooooooo...",
        ".oCCCCCCCCCCCo..",
        ".oCrrrrCrrrrCo..",
        ".oCCCCCCCCCCCo..",
        ".oCrrrCCCrrrCoR.",
        ".oCCCCCCCCCCCoR.",
        "ooSSSSSSSSSSSoo.",
        "oSSSSSSSSSSSSSo.",
        ".ooooooooooooo..",
        "...oSssssssSo...",
        "...oSssssssSo...",
        "...oSssssssSo...",
        "...oSssssssSo...",
        "...oSssssssSo...",
        "...oSssssssSo...",
        "...oSssssssSo...",
        "...oSssssssSo...",
        "...oSssssssSo...",
        "...oSssssssSo...",
        "...oSssssssSo...",
        "..ooSssssssSoo..",
        "..oSSSSSSSSSSo..",
        ".oSSssssssssSSo.",
        ".oSsssssssssssO.",
        ".oooooooooooooo.",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    lg = {"o": O, "C": Cl(4), "r": O1, "S": Sd(4), "s": Sd(3), "R": Cr(3)}
    a = art(rows, lg)
    a[24, 2:14] = Sd(3)
    a[25, 2:14] = Sd(2)
    put(a, 3, 12, Cl(3))
    put(a, 4, 12, Cl(3))
    put(a, 2, 5, Au(3))
    put(a, 2, 6, Au(4))
    put(a, 6, 14, Cr(3))
    put(a, 7, 14, Cr(2))
    put(a, 8, 14, Cr(2))
    return a


def pennant_pole():
    a = new(16, 48)
    box(a, 7, 3, 9, 44, O)
    box(a, 7, 3, 8, 44, Sd(4))
    box(a, 8, 3, 9, 44, Sd(2))
    box(a, 6, 0, 10, 4, O)  # a brass finial
    box(a, 7, 1, 9, 3, Au(3))
    put(a, 1, 7, Au(4))
    box(a, 2, 7, 14, 9, O)  # a cross bar
    box(a, 3, 7, 13, 8, Sd(4))
    # three swallow-tail pennants hang from the bar: maroon, gold, azure
    for x0, col, band in ((2, Cr(3), Au(3)), (6, Au(3), Cr(2)), (10, I("azure", 3), Au(3))):
        for y in range(9, 28):
            for x in range(x0, x0 + 4):
                if y >= 25 and x in (x0 + 1, x0 + 2) and y > 25 + (x == x0 + 2):
                    continue
                put(a, y, x, col)
            put(a, y, x0, up(col))
            put(a, y, x0 + 3, dn(col))
        for y in (13, 17, 21):
            a[y, x0 + 1:x0 + 3] = band
    box(a, 4, 44, 12, 48, O)  # a stone base
    box(a, 5, 44, 11, 47, K(3))
    box(a, 5, 44, 11, 45, K(4))
    box(a, 5, 46, 11, 47, K(2))
    return a


def ladder():
    a = new(16, 32)
    for x0 in (2, 11):
        box(a, x0, 0, x0 + 3, 31, O)
        box(a, x0 + 1, 0, x0 + 2, 30, Sd(4))
        box(a, x0 + 2, 0, x0 + 3, 30, Sd(2))
    for y in (4, 10, 16, 22, 28):
        box(a, 4, y, 12, y + 2, O)
        box(a, 4, y, 12, y + 1, Sd(3))
        box(a, 4, y + 1, 12, y + 2, Sd(2))
    put(a, 1, 3, Sd(2))
    put(a, 17, 12, Sd(2))
    put(a, 8, 3, Sd(3))
    put(a, 24, 13, Sd(3))
    return a


def mat_stall():
    a = new(44, 18)
    box(a, 1, 1, 43, 17, O)
    box(a, 2, 2, 42, 16, I("thatch", 4))
    for y in range(2, 16):  # woven weave, hand set bands in lawn and cream
        for x in range(2, 42):
            if (x + y) % 4 == 0:
                a[y, x] = I("thatch", 3)
    box(a, 2, 4, 42, 6, I("lawn", 3))
    box(a, 2, 12, 42, 14, I("lawn", 3))
    box(a, 2, 8, 42, 10, I("thatch", 5))
    for x in range(0, 44, 2):  # fringe
        put(a, 0, x, I("thatch", 4))
        put(a, 17, x, I("thatch", 4))
    box(a, 0, 1, 1, 17, I("thatch", 3))
    box(a, 43, 1, 44, 17, I("thatch", 3))
    return a


def bench_b():
    a = load("bench").copy()  # the seat rows get a red pad
    for y in range(4, 14):
        for x in range(6, 60):
            if a[y, x] and px.RAMP_OF[a[y, x]] == "siding" and px.STEP_OF[a[y, x]] in (2, 3):
                a[y, x] = Cr(3) if px.STEP_OF[a[y, x]] == 3 else Cr(2)
    box(a, 6, 4, 60, 5, Cr(4))
    return a


def settle_b():
    a = px.read_indexed(os.path.join(INT, "brimmer", "settle-2.png")).copy()
    for i in set(a.flatten().tolist()):
        if i and px.RAMP_OF[i] == "cloth":
            a[a == i] = I("azure", min(px.STEP_OF[i], 4))
    return a


def seat_step():
    a = new(32, 8)
    box(a, 0, 0, 32, 8, O)
    box(a, 1, 1, 31, 5, K(3))
    box(a, 1, 1, 31, 2, K(4))
    box(a, 1, 5, 31, 7, K(2))
    for x in (11, 22):
        box(a, x, 2, x + 1, 5, K(1))
    return a


# ------------------------------------------------------------------ scrolls
MARKS = {  # one 5x5 mark per room, no letters
    "forager": ["..l..", ".lll.", "..l..", "..l..", "..l.."],
    "larder": [".l.l.", "lllll", ".lll.", "..l..", "..l.."],
    "hearth": ["..l..", ".lll.", "llll.", "lllll", ".lll."],
    "seat": ["l.l.l", "lllll", "lllll", ".lll.", "....."],
    "water": ["l.l.l", ".l.l.", "l.l.l", ".l.l.", "....."],
    "guests": [".ll..", "l..l.", ".ll..", "..l..", "..lll"],
}
RIBBON = {"forager": ("lawn", 3), "larder": ("azure", 3), "hearth": ("amber", 3), "seat": ("cloth", 2),
          "water": ("water", 4), "guests": ("blossom", 1)}


def scroll(room):
    rib = I(*RIBBON[room])
    a = new(16, 20)
    box(a, 0, 0, 16, 2, O)  # the oak rail with knobs at the ends
    box(a, 1, 0, 15, 1, Sd(4))
    box(a, 1, 1, 15, 2, Sd(2))
    box(a, 0, 0, 1, 2, Au(3))
    box(a, 15, 0, 16, 2, Au(3))
    box(a, 1, 2, 15, 5, O)  # the top roll
    box(a, 2, 2, 14, 4, Cl(4))
    box(a, 2, 4, 14, 5, Cl(2))
    box(a, 1, 2, 2, 5, Cl(3))
    box(a, 14, 2, 15, 5, Cl(3))
    box(a, 2, 5, 14, 15, O)  # the open sheet
    box(a, 3, 5, 13, 15, Cl(4))
    box(a, 3, 5, 4, 15, Cl(3))
    box(a, 12, 5, 13, 15, Cl(3))
    for y in (6, 13):
        for x in range(5, 11):
            if (x + y) % 3:
                put(a, y, x, O1)
    for dy, row in enumerate(MARKS[room]):
        for dx, c in enumerate(row):
            if c == "l":
                put(a, 7 + dy, 5 + dx, rib)
    box(a, 1, 15, 15, 18, O)  # the lower roll, ends showing
    box(a, 2, 15, 14, 17, Cl(4))
    box(a, 2, 17, 14, 18, Cl(2))
    box(a, 1, 15, 2, 18, Cl(3))
    box(a, 14, 15, 15, 18, Cl(3))
    put(a, 16, 1, Cl(2))
    put(a, 16, 14, Cl(2))
    box(a, 7, 3, 9, 7, 0)  # the ribbon: a tie round the roll and two tails
    box(a, 7, 2, 9, 19, 0)
    box(a, 7, 4, 9, 5, rib)
    box(a, 7, 17, 9, 18, rib)
    box(a, 6, 18, 8, 20, rib)
    box(a, 9, 18, 11, 20, dn(rib))
    return a


# ------------------------------------------------------------------ floors
def seat_floor():
    a = new(32, 32)
    for cy in (0, 1):
        for cx in (0, 1):
            dark = (cx + cy) % 2 == 1
            face, lit_, shade = (K(3), K(4), K(1)) if dark else (K(4), K(4), K(2))
            x0, y0 = cx * 16, cy * 16
            box(a, x0, y0, x0 + 16, y0 + 16, face)
            box(a, x0, y0, x0 + 16, y0 + 1, shade)
            box(a, x0, y0, x0 + 1, y0 + 16, shade)
            box(a, x0 + 1, y0 + 1, x0 + 16, y0 + 2, lit_)
            box(a, x0 + 1, y0 + 1, x0 + 2, y0 + 16, lit_)
    # hand placed chips and a hairline crack on each stone
    for x, y, v in ((5, 6, K(2)), (6, 6, K(2)), (22, 5, K(2)), (23, 6, K(2)), (4, 24, K(1)), (5, 25, K(1)),
                    (27, 21, K(3)), (26, 20, K(3)), (10, 10, K(1)), (11, 11, K(1)), (12, 11, K(1)),
                    (20, 26, K(2)), (21, 27, K(2)), (9, 22, K(1)), (25, 11, K(3))):
        put(a, y, x, v)
    return a


def covering(name):
    return px.read_indexed(os.path.join(INT, "coverings", "floor-%s.png" % name)).copy()


def floors():
    n2.floors()  # the V6n2 rush from the covering (a rerun starts clean)
    s = covering("slate")  # no dark streaks: only one soft light worn patch, a step lighter overall
    s2 = np.array([[up(v) for v in r] for r in s], np.uint8)
    for y in range(48):
        for x in range(48):
            q = ((x - 30) / 9) ** 2 + ((y - 14) / 2.2) ** 2
            if q < 1 and s2[y, x]:
                s2[y, x] = up(s2[y, x])
    s2 = np.array([[up(v) for v in r] for r in s2], np.uint8)  # lifted two steps so the Larder is not the dim room
    save("floor-hall-slate", s2)
    p = covering("planks")
    p2 = np.array([[up(v) for v in r] for r in p], np.uint8)
    save("floor-hall-planks", p2)
    r = covering("rush")  # calm: the lit weave drops to the body tan, no dips; the dark plait stays, stained as before
    r[r == I("thatch", 6)] = I("thatch", 5)
    r = n2.stain(r, n2.STAIN["rush"])
    save("floor-hall-rush", r)


# ------------------------------------------------------------------ chimney breast
def breast():
    a = n2.breast()  # from the V6n2 drawing every time, so a rerun gives the same picture
    for y in range(48):
        for x in range(96):
            if a[y, x] and px.RAMP_OF[a[y, x]] == "stone" and 17 <= y:
                a[y, x] = K({4: 2, 3: 2, 2: 1, 1: 1, 0: 0}[px.STEP_OF[a[y, x]]])
    # stepped flue taper: the body narrows going up, 2 px a step on each side below the plaque
    for y0, y1, inset in ((17, 28, 3), (28, 38, 1)):
        for y in range(y0, y1):
            a[y, 0:inset] = 0
            a[y, 96 - inset:96] = 0
    # chamfered pilasters: outer edges and a pair flanking the hearth
    for xs in ((3, 9), (87, 93)):
        for y in range(17, 48):
            if xs[0] == 3 and y < 28 or xs[0] == 87 and y < 28:
                pass
            x0, x1 = xs
            a[y, x0:x1] = K(3)
            a[y, x0] = K(4)
            a[y, x0 + 1] = K(4)
            a[y, x1 - 1] = K(1)
            a[y, x1 - 2] = K(2)
    for xs in ((22, 29), (67, 74)):
        for y in range(17, 48):
            a[y, xs[0]:xs[1]] = K(3)
            a[y, xs[0]] = K(4)
            a[y, xs[1] - 1] = K(1)
            a[y, xs[1] - 2] = K(2)
        a[17:19, xs[0] - 1:xs[1] + 1] = K(4)  # a capital
        a[19, xs[0] - 1:xs[1] + 1] = K(1)
    a[44:48, 22:29] = K(4)  # a plinth
    a[44:48, 67:74] = K(4)
    # soot rising from the hood: hand set dark dabs, narrowing upward
    soot = [(31, 20), (32, 20), (33, 21), (31, 23), (32, 24), (34, 22), (35, 26), (33, 27), (36, 24), (30, 29), (31, 31),
            (62, 20), (63, 20), (64, 21), (65, 23), (63, 24), (66, 22), (61, 26), (62, 27), (60, 24), (65, 29), (64, 31),
            (47, 19), (48, 19), (49, 19), (48, 20), (47, 21), (49, 21), (46, 22), (48, 23), (50, 24), (47, 25),
            (30, 25), (66, 26), (45, 20)]
    for x, y in soot:
        if a[y, x]:
            a[y, x] = K(1)
    for x, y in ((31, 22), (32, 22), (63, 22), (64, 22), (48, 22)):
        if a[y, x]:
            a[y, x] = K(0)
    # a projecting hearthstone course at the foot
    a[46:48, 30:66] = K(4)
    a[47, 30:66] = K(2)
    return a


# ------------------------------------------------------------------ arch recesses (48x18, bottom aligned)
def recess_base():
    a = np.full((18, 48), K(1), np.uint8)
    a[0:2, :] = K(0)  # the lintel shadow
    a[2, :] = O1
    for x in (7, 21, 36):  # joints of the back wall, a step apart
        a[3:15, x] = K(0)
    for y, xs in ((7, (0, 14, 29, 43)), (11, (6, 21, 35))):
        for x in xs:
            a[y:y + 4, x] = K(0)
        a[y, :] = np.where(a[y, :] == K(1), K(0), a[y, :])
    a[16:18, :] = K(2)  # the floor of the recess
    a[16, :] = K(3)
    return a


def paste(base, rows, lg, x0, y1):
    obj = art(rows, lg)
    for y in range(obj.shape[0]):
        for x in range(obj.shape[1]):
            if obj[y, x]:
                put(base, y1 - obj.shape[0] + y, x0 + x, obj[y, x])


def recess_statue():
    a = recess_base()
    box(a, 14, 3, 34, 16, K(0))  # a deeper niche
    box(a, 15, 3, 33, 4, O1)
    rows = [
        "....aa....",
        "...aAAa...",
        "...aAAa...",
        "...aaaa...",
        "..aAAAAa..",
        ".aAAaaAAa.",
        ".aAaaaaAa.",
        ".aAAaaAAa.",
        "..aAAAAa..",
        "..aAAAAa..",
        "..aAAAAa..",
        ".bbbbbbbb.",
        ".bBBBBBBb.",
        ".bbbbbbbb.",
    ]
    paste(a, rows, {"a": K(3), "A": K(4), "b": K(2), "B": K(3)}, 19, 16)
    return a


def recess_pot():
    a = recess_base()
    rows = [
        "...l....l...l...",
        "..ll.l..ll.lll..",
        ".llll.llllllll..",
        "..llllllllllll..",
        "...oooooooooo...",
        "..oRRRRRRRRRRo..",
        "..oRrrrrrrrrRo..",
        "..oRRRRRRRRRRo..",
        "...oRRRRRRRRo...",
        "...oRRRRRRRRo...",
        "....oRRRRRRo....",
        "....oooooooo....",
    ]
    lg = {"l": I("leaf", 3), "o": O, "R": I("amber", 2), "r": I("amber", 3)}
    paste(a, rows, lg, 16, 16)
    put(a, 9, 12, I("leaf", 4))
    put(a, 8, 17, I("leaf", 4))
    paste(a, ["..oooo..", ".oRRRRo.", ".oRRRRo.", "..oooo.."], lg, 36, 16)  # a small pot beside it
    return a


def recess_bundle():
    a = recess_base()
    rows = [
        "...oooooooo...",
        "..oSSSSSSSSo..",
        ".oSssssssssSo.",
        ".oSSSSSSSSSSo.",
        "oTTTTTTTTTTTTo",
        "oSsSsSsSsSsSSo",
        "oSSSSSSSSSSSSo",
        "oTTTTTTTTTTTTo",
        "oSsSsSsSsSsSSo",
        ".oSSSSSSSSSSo.",
        "..oooooooooo..",
    ]
    lg = {"o": O, "S": Sd(4), "s": Sd(3), "T": I("thatch", 4)}
    paste(a, rows, lg, 12, 16)
    cl = ["oooooo", "oCCCCo", "oAAAAo", "oCCCCo", "oooooo"]
    paste(a, cl, {"o": O, "C": I("azure", 3), "A": I("azure", 4)}, 30, 16)  # folded cloth beside it
    return a


def recess_shelf():
    a = recess_base()
    box(a, 8, 8, 40, 10, Sd(3))  # two oak shelves
    box(a, 8, 8, 40, 9, Sd(4))
    box(a, 8, 14, 40, 16, Sd(3))
    box(a, 8, 14, 40, 15, Sd(4))
    for x0, col in ((10, I("amber", 3)), (17, I("glass", 3) if False else I("azure", 3)), (24, I("leaf", 3)),
                    (31, Cr(3))):
        box(a, x0, 3, x0 + 5, 8, O)
        box(a, x0 + 1, 4, x0 + 4, 8, col)
        put(a, 4, x0 + 1, up(col))
        box(a, x0 + 1, 2, x0 + 4, 3, Cl(3))
    for x0, col in ((12, Cl(3)), (22, I("amber", 2)), (33, I("azure", 2))):
        box(a, x0, 10, x0 + 6, 14, O)
        box(a, x0 + 1, 11, x0 + 5, 14, col)
    return a


def recess_bench():
    a = recess_base()
    box(a, 8, 9, 40, 16, O)
    box(a, 9, 10, 39, 12, K(4))
    box(a, 9, 12, 39, 15, K(2))
    box(a, 9, 12, 39, 13, K(3))
    box(a, 11, 15, 14, 16, K(1))
    box(a, 34, 15, 37, 16, K(1))
    box(a, 14, 4, 34, 10, 0)
    cl = ["oooooooooo", "oCCCCCCCCo", "oAAAAAAAAo", "oooooooooo"]
    paste(a, cl, {"o": O, "C": Cr(3), "A": Cr(4)}, 19, 11)  # a folded blanket on the bench
    box(a, 20, 3, 28, 8, O)  # a small wall hanging above
    box(a, 21, 4, 27, 8, I("lawn", 3))
    put(a, 5, 23, Au(3))
    put(a, 6, 24, Au(3))
    return a


# ------------------------------------------------------------------ the hand placed marks
# Bitmaps (x = a mark on a pixel) placed by explicit pixel x, y. Floor marks lift the flag a step; chips
# and cracks drop it to stone 1; soot drops stone and wall pixels a step.
BM = {
    "p": ["..xx.xx...", ".xxxxxxx..", "xx.xxxxxx.", ".xxx.xxx..", "..x..xx..."],
    "q": [".xx..xx.", "xxxxxxxx", ".xx.xxx.", "..xxx..."],
    "s": ["x.xx.x.", ".x..xx."],
    "t": ["xx.x.xx", ".xxx..x"],
    "w": ["x.x", ".x.", "x.x"],  # a worn dab of the path
    "c": ["xx", ".x"],  # a chip
    "k": ["x..", ".x.", ".xx", "..x"],  # a hairline crack
    "l": ["xxx", "x.x"],
}
# (bitmap, x, y, op)
PATH = [  # door (376, 376) to the plaque (368, 150), along the runner edges, then hub to the four rooms
    ("w", 360, 372, "u"), ("w", 382, 364, "u"), ("q", 359, 352, "u"), ("w", 380, 346, "u"), ("q", 360, 336, "u"),
    ("w", 378, 326, "u"), ("p", 356, 314, "u"), ("w", 383, 306, "u"), ("q", 359, 296, "u"), ("w", 381, 288, "u"),
    ("p", 355, 278, "u"), ("w", 376, 270, "u"), ("q", 360, 260, "u"), ("w", 383, 252, "u"), ("p", 356, 240, "u"),
    ("w", 380, 230, "u"), ("q", 358, 220, "u"), ("w", 376, 212, "u"), ("p", 355, 202, "u"), ("w", 384, 192, "u"),
    ("q", 359, 182, "u"), ("w", 379, 174, "u"), ("p", 356, 164, "u"),
    # the hub to the Foragers' Shelf: west along the corridor, then north through the room door
    ("q", 330, 216, "u"), ("t", 300, 222, "u"), ("p", 262, 214, "u"), ("s", 232, 226, "u"), ("q", 198, 216, "u"),
    ("t", 170, 224, "u"), ("p", 138, 216, "u"), ("s", 112, 222, "u"), ("w", 106, 198, "u"), ("w", 108, 188, "u"),
    ("q", 102, 176, "u"), ("w", 108, 168, "u"),
    # the hub to the Larder: the same corridor, then south
    ("w", 104, 238, "u"), ("q", 100, 248, "u"), ("w", 106, 260, "u"), ("w", 102, 270, "u"), ("q", 104, 282, "u"),
    # the hub to the Hearth: east and north
    ("q", 410, 214, "u"), ("t", 446, 224, "u"), ("p", 484, 216, "u"), ("s", 526, 226, "u"), ("q", 566, 216, "u"),
    ("t", 600, 224, "u"), ("p", 636, 216, "u"), ("s", 662, 222, "u"), ("w", 650, 198, "u"), ("w", 652, 188, "u"),
    ("q", 648, 176, "u"), ("w", 650, 166, "u"),
    # the hub to the Last Seat: east, then south
    ("w", 664, 240, "u"), ("q", 660, 250, "u"), ("w", 666, 262, "u"), ("w", 662, 272, "u"), ("q", 664, 284, "u"),
]
CHIPS = [  # chips (stone 1) at the flag joints and at the corners of the main room
    ("c", 262, 112, "d"), ("c", 270, 280, "d"), ("c", 288, 330, "d"), ("c", 301, 246, "d"), ("c", 316, 152, "d"),
    ("c", 322, 338, "d"), ("c", 345, 258, "d"), ("c", 412, 342, "d"), ("c", 438, 296, "d"), ("c", 452, 202, "d"),
    ("c", 466, 252, "d"), ("c", 478, 330, "d"), ("c", 495, 170, "d"), ("c", 497, 118, "d"), ("c", 142, 215, "d"),
    ("c", 188, 232, "d"), ("c", 226, 212, "d"), ("c", 286, 214, "d"), ("c", 540, 238, "d"), ("c", 592, 214, "d"),
    ("c", 624, 232, "d"), ("c", 78, 226, "d"), ("c", 210, 222, "d"), ("c", 72, 160, "d"), ("c", 120, 292, "d"),
    ("c", 674, 116, "d"), ("c", 640, 120, "d"), ("c", 628, 292, "d"), ("c", 700, 260, "d"), ("c", 60, 140, "d"),
]
CRACKS = [  # hairline cracks, stone 1
    ("k", 300, 118, "d"), ("k", 304, 122, "d"), ("k", 462, 262, "d"), ("k", 466, 266, "d"), ("k", 280, 300, "d"),
    ("k", 284, 304, "d"), ("k", 440, 330, "d"), ("k", 444, 334, "d"), ("k", 396, 346, "d"), ("k", 484, 150, "d"),
    ("k", 160, 218, "d"), ("k", 164, 222, "d"), ("k", 556, 230, "d"), ("k", 560, 234, "d"), ("k", 258, 232, "d"),
    ("k", 424, 200, "d"), ("k", 428, 204, "d"), ("k", 338, 126, "d"), ("k", 90, 226, "d"), ("k", 612, 226, "d"),
]
SCUFFS = [  # lighter scuffs where people stand: the stall, the benches, the counters, the tank, the board
    ("p", 320, 212, "u"), ("q", 334, 204, "u"), ("s", 300, 266, "u"), ("t", 310, 292, "u"), ("s", 436, 266, "u"),
    ("t", 452, 294, "u"), ("p", 290, 312, "u"), ("q", 344, 318, "u"), ("p", 440, 312, "u"), ("s", 472, 322, "u"),
    ("q", 414, 134, "u"), ("t", 448, 140, "u"), ("s", 436, 150, "u"), ("p", 520, 198, "u"), ("q", 548, 206, "u"),
    ("s", 560, 196, "u"), ("p", 678, 114, "u"), ("s", 604, 120, "u"), ("q", 70, 120, "u"), ("t", 128, 124, "u"),
]
# soot: a dark streak above each lamp (the lamp tops, see LAMPS in keyframe_hall.py) and above the hearths
SOOT = [(144, 30), (272, 94), (496, 94), (224, 174), (146, 270), (704, 270), (672, 254)]
SOOT_ARMS = [("o", 14, 4), ("o", 14, 4), ("o", 14, 4)]
HEARTH_SOOT = [(664, 20), (672, 16), (680, 18), (668, 12), (676, 10)]  # above the wide hearth's hood


def marks():
    out = []
    for lst in (PATH, CHIPS, CRACKS, SCUFFS):
        for name, x0, y0, op in lst:
            for dy, row in enumerate(BM[name]):
                for dx, c in enumerate(row):
                    if c == "x":
                        out.append([x0 + dx, y0 + dy, op])
    for lx, ly in SOOT:  # a streak above the lantern: 7 tall, tapering, offset by hand
        for k, (dx0, dx1) in enumerate(((0, 2), (0, 2), (0, 1), (0, 1), (1, 1), (0, 0), (0, 0))):
            for x in range(lx + 7 + dx0, lx + 7 + dx1 + 1):
                out.append([x, ly + 8 - k * 2, "s"])
    for x, y in HEARTH_SOOT:
        for k in range(4):
            out.append([x + k % 2, y - k, "s"])
    return out


def main():
    save("counter-hub-a", counter("a"))
    save("counter-hub-b", counter("b"))
    save("lectern", lectern())
    save("pennant-pole", pennant_pole())
    save("ladder", ladder())
    save("mat-stall", mat_stall())
    save("bench-b", bench_b())
    save("settle-b", settle_b())
    save("seat-step", seat_step())
    for r in MARKS:
        save("scroll-" + r, scroll(r))
    save("floor-seat", seat_floor())
    floors()
    save("chimney-breast", breast())
    for n, f in (("statue", recess_statue), ("pot", recess_pot), ("bundle", recess_bundle), ("shelf", recess_shelf),
                 ("bench", recess_bench)):
        save("recess-" + n, f())
    with open(os.path.join(HERE, "marks-v6n4.json"), "w") as fh:
        json.dump(marks(), fh)
    print("V6n4 hand pass done")


if __name__ == "__main__":
    main()

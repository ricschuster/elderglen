"""N5a (note 142): the things in Thalwen's cottage on the dunes, drawn from hand coordinates.

    python3 art-source/interiors/shore/hand_shore.py [NAME ...]

The healer's joinery (pale round arches, woven panels) bleached by salt: limewash, cream and silver in place of her
brown reed and leaf green. The room says "I've packed the cups. I have unpacked but one": strapped sea chests, a trunk
with one empty nest among the cups, and that cup on the table. Boxes, row lists and small sprite maps, no scatter, no
random numbers; light from the upper left; a piece stands on its block's lower rows.

    on the wall   glass-float 24x32 (lit by day too), shell-lamp 12x22, door-float 16x24, window and window-night 18x28,
                  gull-names 18x26, shell-string 20x20
    standing      pin-display 32x48, pin-counter 64x32, finds-shelf 16x56, cup-table 32x40, bed-thalwen 32x50,
                  sea-chests 32x48
    flat          mat-seagrass 64x32
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("hmaren_n5a", os.path.join(HERE, "..", "dwarf", "hand_maren.py"))
hn = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hn)
hf, px, I, O, R, new, rows = hn.hf, hn.px, hn.I, hn.O, hn.R, hn.new, hn.rows
K, SI, GD, CR, WO, LW, SG = hn.K, hn.SI, hn.GD, hn.CR, hn.WO, hn.LW, hn.SG
TH, DR, BK, WA, AZ, GL, SH, BL = (hf.ramp(n, t) for n, t in (
    ("thatch", 7), ("dirt", 4), ("bark", 6), ("water", 7), ("azure", 4), ("glass", 3), ("shoal", 4), ("blossom", 2)))
KEY = {"O": O, "_": I("trim", 1), "!": BL(0), "@": BL(1), "#": BL(2)}
for chars, f in (("0123456", LW), ("abcdef", SI), ("ghijk", SG), ("mnopq", CR), ("rstuvwxy", TH), ("ABCDEFGH", WA), ("RSTUV", K),
                 ("JKLMN", GD), ("WXYZ", GL), ("[]{}", lambda i: AZ(i + 1))):
    for i, ch in enumerate(chars):
        KEY[ch] = f(i)


def put(a, x, y, pic):
    hf.hb.hs.sprite(a, x, y, pic, KEY)


def weave(a, x0, y0, x1, y1, t=6):
    """A basket panel: strands of three, over and under in turn, each lit on its upper or left thread."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            i, j = x - x0, y - y0
            k = j % 3 if (i // 3 + j // 3) % 2 == 0 else i % 3
            a[y, x] = TH((t + 1, t, t - 1)[k])


def arch_frame(a, x0, y0, x1, y1, t=4):
    """A round headed driftwood frame, 3 px, over whatever it holds."""
    w = x1 - x0
    for y in range(y0, y1 + 1):
        j = y - y0
        inset = {0: 4, 1: 2, 2: 1}.get(j, 0)
        for x in range(x0 + inset, x1 - inset + 1):
            ed = min(x - x0 - inset, x1 - inset - x)
            if ed == 0 or j == 0:
                a[y, x] = O
            elif ed < 3 or j < 3:
                a[y, x] = LW(t + 1) if x - x0 - inset < 2 or j == 1 else LW(t - 1) if x > x0 + w - 3 else LW(t)
        if j == 3:
            a[y, x0 + 3:x1 - 2] = O


# ---------------------------------------------------------------- glass-float 24x32
def glass_float():
    """A fisherman's glass float in its cord net, hung from the crown, a small light burning in it."""
    a = new(24, 40)
    for y in range(0, 16):
        a[y, 11] = LW(5) if y % 4 < 2 else LW(3)
        a[y, 12] = LW(3) if y % 4 < 2 else LW(2)
        a[y, 10] = a[y, 13] = O
    cx, cy = 11.5, 25
    for y in range(40):
        for x in range(24):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** .5
            if d <= 11:
                a[y, x] = O
            if d <= 10:
                g = ((x - cx - 1) ** 2 + (y - cy - 2) ** 2) ** .5
                a[y, x] = (I("bloom", 2) if g < 2.2 else CR(4) if g < 4 else WA(7) if g < 6.2 else WA(6) if g < 8.6 else WA(5)) \
                    if d <= 9 else WA(4)
    # the net: two sets of cords round the ball, knots where they cross
    for x0, bend in ((11.5, -8), (11.5, -3.2), (11.5, 3.2), (11.5, 8)):
        for y in range(15, 36):
            u = (y - cy) / 10
            if abs(u) <= 1:
                x = int(round(x0 + bend * (1 - u * u) ** .5))
                a[y, x] = LW(4) if bend < 0 else LW(3)
    for y0 in (21, 29):
        for x in range(3, 21):
            u = (x - cx) / 10
            y = int(round(y0 + 1.8 * (1 - u * u)))
            if ((x - cx) ** 2 + (y - cy) ** 2) ** .5 <= 9.4:
                a[y, x] = LW(4) if x < 14 else LW(3)
    for x, y in ((4, 22), (8, 23), (14, 23), (18, 22), (4, 30), (8, 31), (14, 31), (18, 30)):
        a[y, x] = LW(6)
    a[18:20, 6] = a[18, 7] = CR(4)
    R(a, 9, 13, 14, 16, O)  # the collar and the knot below, with its tassel
    R(a, 10, 14, 13, 15, LW(4))
    a[14, 10:12] = LW(6)
    put(a, 9, 34, ["OO66OO", ".O54O.", "..OO.."])
    return a[6:38].copy()


# ---------------------------------------------------------------- shell-lamp 12x22, door-float 16x24
def shell_lamp():
    """A scallop on a driftwood peg, hollow side up, a stub of candle standing in it."""
    a = new(12, 22)
    put(a, 0, 0, [".....O......", "....OMO.....", "....OMO.....", "...OMNMO....", "...OMNMO....", "....OLO.....", "....O6O.....",
                  "....O65O....", "OOO.O54O.OOO", "O65OO54OO54O", "O6545454543O", "O6456465453O", ".O64565453O.", ".O6456454O..",
                  "..O64543O...", "...O543O....", "....O4O.....", "....O3O.....", "...O543O....", "...OOOO....."])
    return a


def door_float():
    """A little float on a driftwood arm by the way out, so she finds the door in the dark."""
    a = new(16, 24)
    put(a, 1, 0, ["OO............", "O5OOOOOOOO....", "O55555544O....", "O4333334O.....", "O4OOOOO3O.....", "O4O...O5O.....", "O4O...O3O.....",
                  "O4O..OOOOO....", "O4O.OG6HHGO...", "O3OOGHN6HHGO..", "O3OOGNqqN5FO..", "O3OO6NqqNG5O..", "OOOOG6NNGHFO..", "...OFG5GG5EO..",
                  "....OFG5FEO...", ".....OOOOO....", "......O4O.....", "......O3O.....", ".......O......"])
    return a


# ---------------------------------------------------------------- window, window-night 18x28
SPAN = [(7, 10), (5, 12), (4, 13), (3, 14), (2, 15), (2, 15), (1, 16), (1, 16), (0, 17), (0, 17), (0, 17), (0, 17), (0, 17), (0, 17)]


def window(night=False):
    """The outside's round bellied leaf window in driftwood; the sea stands in its lower half."""
    a = new(18, 28)
    span = SPAN + SPAN[::-1]
    for y, (l, r) in enumerate(span):
        for x in range(l, r + 1):
            pl, pr = span[max(0, y - 1)], span[min(27, y + 1)]
            edge = x in (l, r) or y in (0, 27) or not (pl[0] <= x <= pl[1]) or not (pr[0] <= x <= pr[1])
            a[y, x] = O if edge else LW(6) if x < 9 and y < 15 else LW(4)
    for y in range(3, 25):
        l, r = span[y]
        for x in range(l + 3, r - 2):
            if night:
                c = AZ(1) if y < 14 else AZ(0)
            else:
                c = GL(3) if y < 9 else GL(2) if y < 15 else WA(5) if y < 20 else WA(4)
            a[y, x] = c
    if night:
        for y, x in ((7, 6), (11, 12)):
            a[y, x:x + 1] = a[y + 1, x] = AZ(3)
        a[17, 9:14] = a[19, 11:13] = AZ(2)  # the moon's path
        a[16, 10:13] = AZ(3)
    else:
        a[15, 3:15] = WA(6)
        a[18, 4:8] = a[21, 10:13] = WA(6)
        a[11, 11:14] = a[10, 12] = CR(4)  # a sail a long way off
    m = LW(4)
    a[3:25, 8], a[3:25, 9] = LW(5), LW(3)
    a[13, 3:15] = m
    a[14, 3:15] = LW(3)
    a[13, 8:10] = LW(6)
    for y in range(4, 24):  # the frame's shade on the glass
        l, _ = span[y]
        a[y, l + 3] = AZ(0) if night else GL(1) if y < 15 else WA(3)
    return a


# ---------------------------------------------------------------- gull-names 18x26, shell-string 20x20
def gull_names():
    """A strip of sailcloth with three gulls drawn on it, a name under each in red."""
    a = new(18, 26)
    R(a, 0, 1, 17, 25, O)
    R(a, 1, 2, 16, 24, CR(3))
    a[2, 1:17] = CR(4)
    a[24, 1:17] = a[2:25, 16] = CR(2)
    a[0, 8:10] = SI(5)
    a[1, 8:10] = SI(3)
    for x, y, u, n in ((2, 4, 3, 5), (8, 11, 9, 6), (3, 18, 4, 4)):  # each gull: wings up, a body
        for i, j in ((0, 1), (1, 0), (2, 0), (3, 1), (4, 0), (5, 0), (6, 1)):
            a[y + j, x + i] = AZ(0)
        a[y + 2, x + 2:x + 5] = SI(3)
        a[y + 4, u:u + n] = CL2
    return a


CL2 = I("cloth", 1)


def shell_string():
    """A shell, a stone with a hole in it and a pink cockle, strung on cord between two pegs."""
    a = new(20, 20)
    pts = [(0, 1), (3, 3), (6, 5), (9, 6), (12, 5), (16, 3), (19, 1)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for i in range(x1 - x0 + 1):
            y = round(y0 + (y1 - y0) * i / (x1 - x0))
            a[y, x0 + i], a[y + 1, x0 + i] = LW(6), WO(1)
    put(a, 1, 4, [".OOO.", "O656O", "O565O", "O454O", ".O4O.", "..O.."])
    put(a, 7, 7, ["..O...", ".OUO..", "OVUUO.", "OUOTO.", "OUUTO.", ".OOO.."])
    put(a, 13, 5, ["..O..", ".O#O.", "O#@#O", "O@#@O", "O@@!O", ".OOO."])
    return a


# ---------------------------------------------------------------- pin-display 32x48
def pin_display():
    """The stall's back board: a grown arch over faded sea blue cloth, pins on cords, a drawer case below."""
    a = new(32, 48)
    R(a, 3, 9, 28, 29, SH(1))
    R(a, 4, 10, 27, 28, SG(2))
    a[10:12, 4:28] = SG(1)
    a[12:29, 4:6] = SG(1)
    for x, y0, n in ((17, 13, 14), (22, 12, 15)):  # soft folds in the cloth
        a[y0:y0 + n, x] = SG(1)
    arch_frame(a, 0, 5, 31, 47, 4)
    # the pins: a road, a gate, a gull, a star, each on its cord
    for x, y, pic in ((5, 12, ["NML", ".L.", ".L.", ".K."]), (10, 12, [".NM.", "NOOL", "MOOL", "L..K"]), (18, 12, ["N...N", ".NMN.", "..L.."]),
                      (24, 12, [".N.", "NML", ".L."]), (6, 21, ["NMML", "M..K", ".ML."]), (13, 21, [".NM..", "NMML.", ".LLK.", "..K.."]),
                      (21, 20, ["N.M.N", ".MNM.", "N.L.K"])):
        for j, r in enumerate(pic):
            for i, ch in enumerate(r):
                if ch != ".":
                    a[y + j + 1, x + i] = SG(0)
        put(a, x, y, pic)
    # the case under it, three drawers with shell knobs
    R(a, 1, 29, 30, 47, O)
    R(a, 2, 30, 29, 32, LW(5))
    a[30, 2:30] = LW(6)
    a[32, 2:30] = LW(3)
    a[33, 2:30] = O
    for x0, x1 in ((2, 10), (12, 20), (22, 29)):
        R(a, x0, 34, x1, 43, LW(4))
        a[34, x0:x1 + 1] = LW(5)
        a[34:44, x1] = a[43, x0:x1 + 1] = LW(3)
        mx = (x0 + x1) // 2
        a[38, mx:mx + 2] = CR(4)
        a[39, mx:mx + 2] = WO(2)
    a[36, 3:7] = a[41, 14:18] = a[36, 24:27] = WO(3)
    R(a, 1, 44, 30, 45, SI(3))
    a[44, 1:31] = SI(4)
    a[46, 1:31] = O
    a[47, :] = 0
    for x in (1, 27):
        R(a, x, 45, x + 3, 47, O)
        a[45:47, x + 1:x + 3] = SI(3)
    # on the crown of it a carved gull, looking out
    put(a, 3, 0, ["...OOO........", "..O66OOO......", "OOO5665OOOOO..", "OMO66655554OO.", "OOO56665ddcbbO", "..O4555ddcbOO.", "...OO44OOO...."])
    return a


# ---------------------------------------------------------------- pin-counter 64x32
def pin_counter():
    """One long driftwood slab, its edge left as the sea made it, on a front of woven panels under round arches."""
    a = new(64, 32)
    R(a, 1, 14, 62, 30, O)
    R(a, 2, 15, 61, 29, LW(3))
    for x0, x1 in ((3, 16), (18, 31), (33, 46), (48, 60)):
        weave(a, x0 + 2, 18, x1 - 2, 27)
        R(a, x0, 16, x1, 17, LW(4))
        a[16, x0:x1 + 1] = LW(5)
        a[18, x0 + 2:x1 - 1] = O
        a[18:28, x0:x0 + 2] = LW(5)
        a[18:28, x1 - 1:x1 + 1] = LW(4)
        for y, n in ((18, 3), (19, 2), (20, 1)):  # the round of the arch
            a[y, x0 + 2:x0 + 2 + n] = LW(5)
            a[y, x1 - 1 - n:x1 - 1] = LW(4)
            a[y, x0 + 2 + n] = a[y, x1 - 2 - n] = O
        a[28, x0:x1 + 1] = LW(4)
        a[29, x0:x1 + 1] = WO(3)
        a[16:30, x1 + 1] = WO(1)
    # the slab: its outline wanders by a pixel or two
    lip = [15] * 9 + [16] * 11 + [15] * 7 + [14] * 9 + [15] * 12 + [16] * 8 + [15] * 8
    back = [6] * 14 + [5] * 17 + [6] * 9 + [5] * 13 + [6] * 11
    for x in range(64):
        ins = {0: 3, 1: 1, 62: 1, 63: 3}.get(x, 0)
        for y in range(back[x] + ins, lip[x] + 1 - ins // 2):
            top = y == back[x] + ins or y == lip[x] - ins // 2 or x in (0, 63)
            a[y, x] = O if top else LW(6) if y == back[x] + 1 else LW(3) if y >= lip[x] - 2 else LW(5)
    for x, y, n in ((5, 9, 9), (24, 12, 11), (30, 7, 8), (47, 10, 10), (56, 8, 5), (13, 11, 5)):
        a[y, x:x + n] = LW(4)
    # sea glass in a shell dish, the one pin on its cushion, the price card, a feather in an ink pot
    put(a, 3, 2, ["...OOOO...", "..OGH@GO..", ".OGF#GXYO.", "OO6GYFG4OO", "O654565 43O".replace(" ", "")[:10], ".O654443O.", "..OOOOOO.."])
    put(a, 25, 1, ["....OOOO.....", "..OONkNiOO...", ".OkNMNMNiiO..", ".OkjNMMjihO..", "OkjjjMjiihhO.", "OjjiiiihhhgO.", ".OOhhhggggO..", "...OOOOOO...."])
    put(a, 42, 3, ["..OOOOOOO", "..O6M6MpO", "..O66M6pO", ".O66666pO", ".O6bbb6O.", ".O66666O.", ".OOOOOOO."])
    put(a, 53, 0, ["......OO", ".....O6O", "....O66O", "....O65O", "...O66O.", "...O5O..", "..OO4OO.", ".OSbObSO", ".OTTTSSO", ".OTTSSRO", "..OOOOO."])
    return a


# ---------------------------------------------------------------- finds-shelf 16x56
def finds_shelf():
    """What the tide brought, and above it what it never does: a flat grey stone from inland under a glass bell."""
    a = new(16, 56)
    arch_frame(a, 0, 11, 15, 55, 4)
    R(a, 3, 15, 12, 53, WO(1))
    a[15:54, 3] = WO(0)
    for y in (27, 40, 52):  # the boards
        R(a, 1, y, 14, y + 1, LW(5))
        a[y + 1, 1:15] = LW(3)
        a[y + 2 if y < 52 else 54, 1:15] = O
    for x in (0, 15):
        a[15:56, x] = O
    a[55, :] = O
    # on top: the bell, and the stone on a blue cushion under it
    put(a, 1, 0, [".....OOOO.....", "...OOZZZYOO...", "..OZZYYYYYXO..", "..OZYYYYYYXO..", ".OZYYYYYYYYXO.", ".OZYOOOOOYYXO.", ".OYOUUUTTOYXO.",
                  ".OYOTTTSSOYXO.", ".O%jjjjjiihWO.".replace("%", "Y"), ".OiiiiihhhhhO.", "O656555554443O", "OOOOOOOOOOOOOO"])
    # first board: a second stone, white veined, with its own small card
    put(a, 3, 18, ["...OOO....", "..OUUTO...", ".OUT6TSO..", ".OT6TTSO..", ".OTTTSSO..", "OjiiiihhO.", "OiihhhhgO.", ".OOOOOOO.."])
    put(a, 10, 22, ["666", "6O5", "555", ".O."])
    # second: sea glass in a jar and a whelk
    put(a, 3, 31, [".OOOO.", "O6554O", ".OHGO.", "OHXGFO", "OGHYXO", "OFGXEO", "OYFGFO", "OGXFEO", ".OOOO."])
    put(a, 9, 33, [".6..", "565.", "6545", "5454", "4543", ".543", "..3."])
    # third: a corked bottle with a letter in it, not hers and not opened, and an urchin
    put(a, 3, 42, ["..vu.", ".OOO.", ".OHO.", ".OHO.", "OHGFO", "Oq6GO", "OqpFO", "OGGEO", "OFFEO", "OOOOO"])
    put(a, 8, 46, [".OOO.", "O#@#O", "@#@!@", "@@!@!", "O!@!O", ".OOO."])
    return a


# ---------------------------------------------------------------- cup-table 32x40
def cup_table():
    """A small grown table: the one cup, glazed sea blue, her kettle over a spirit flame, the book the gulls go in; a stool pushed in."""
    a = new(32, 40)
    # legs first, bowed out from one root
    for x0, dx in ((8, -1), (22, 1)):
        for j in range(9):
            x = x0 + int(round(dx * j * .55))
            y = 30 + j
            a[y, x - 2:x + 3] = O
        for j in range(8):
            x = x0 + int(round(dx * j * .55))
            y = 30 + j
            a[y, x - 1:x + 2] = LW(4) if dx < 0 else LW(3)
            a[y, x - 1] = LW(5) if dx < 0 else LW(4)
    # the top: an uneven oval of one plank, edge below
    top = [(9, 22), (6, 26), (4, 28), (2, 29), (1, 30), (1, 30), (0, 31), (0, 31), (0, 31), (0, 31), (1, 30), (1, 30), (2, 29), (4, 28), (6, 26), (9, 23)]
    for d in (3, 2, 1):
        for j, (l, r) in enumerate(top):
            a[11 + j + d, l:r + 1] = O if d == 3 or j == 15 else WO(3)
    for j, (l, r) in enumerate(top):
        y = 11 + j
        a[y, l:r + 1] = LW(5)
        a[y, l] = a[y, r] = O
        a[y, l + 1:l + 3] = LW(6)
        a[y, r - 2:r] = LW(4)
        for q in (j - 1, j + 1):
            if 0 <= q < 16:
                a[y, l:top[q][0]] = O
                a[y, top[q][1] + 1:r + 1] = O
    a[11, 9:23] = a[26, 9:24] = O
    a[12, 9:22] = LW(6)
    a[27, 9:24] = WO(3)
    a[28, 9:24] = O
    for x, y, n in ((3, 21, 6), (12, 24, 9), (24, 17, 5), (13, 13, 6)):
        a[y, x:x + n] = LW(4)
    # the kettle on its little stand, a blue flame under it
    put(a, 2, 2, ["....OOOO....", "...ObOOcO...", "..OcO..ObO..", "..OOOOOOOOO.", "OOOeddddcO..", "OeOedddccbO.", ".OeeddddcbO.", "..OedddccbO.",
                  "..OdddccbbO.", "...OOOOOOO..", "...O.%^.O...".replace("%", "H").replace("^", "Z"), "...O.ZH.O...", "..OOOOOOOO.."])
    # the cup, with its steam
    put(a, 18, 8, [".OOOOOO....", "O666666O...", "O6nmmn6OOO.", "O}6666{O]O.", "O}{{{]]O.]O", "O}{{{]]O]O.", "O]{{]]]OO..", ".O]]][O....",
                   "..OOOO....."])
    for x, y in ((21, 7), (21, 6), (22, 5), (22, 4), (21, 3), (21, 2), (24, 6), (24, 5), (25, 4), (25, 3)):
        a[y, x] = CR(4)
    # the gull book, open, a stroke for each
    put(a, 12, 17, ["OOOOOOOOOOOOO", "OqqqqqOqqqqpO", "OqbbqqOqbqbpO", "OqqbbqOqbqbpO", "OqqqqqOqqqqpO", "OppppoOpppooO", "OOOOOOOOOOOOO"])
    return a


# ---------------------------------------------------------------- bed-thalwen 32x50
def bed_thalwen():
    """A grown bed, high at the head like a boat's stem, made up to be left and slept in all the same."""
    a = new(32, 56)
    head = [(13, 18), (10, 21), (8, 23), (6, 25), (5, 26), (4, 27), (3, 28), (2, 29), (2, 29), (1, 30), (1, 30), *[(0, 31)] * 12]
    for j, (l, r) in enumerate(head):
        y = 1 + j
        a[y, l:r + 1] = O
        if j:
            a[y, l + 1:r] = LW(5)
            a[y, l + 1:l + 3] = LW(6)
            a[y, r - 2:r] = LW(3)
    a[2, 11:21] = LW(6)
    inner = head[4:]
    for j, (l, r) in enumerate(inner[:15]):
        y = 5 + j
        a[y, l + 2:r - 1] = O if j == 0 else a[y, l + 2:r - 1]
        for x in range(l + 3, r - 2) if j else ():
            u, w = x - 3, j - 1
            k = w % 3 if (u // 3 + w // 3) % 2 == 0 else u % 3
            a[y, x] = O if x in (l + 3, r - 3) else TH((7, 6, 5)[k])
    put(a, 13, 1, ["..OO..", ".O6@O.", "O6#@!O", "O#6@!O", ".O@!O."])  # the shell set in the stem
    # rails and foot
    R(a, 0, 20, 31, 55, O)
    R(a, 1, 20, 2, 53, LW(5))
    a[20:54, 1] = LW(6)
    R(a, 29, 20, 30, 53, LW(3))
    # the sheet and one pillow, dented
    R(a, 4, 19, 27, 28, CR(4))
    a[19:21, 4:28] = CR(2)
    a[21:29, 26:28] = CR(3)
    rows(a, 18, [(7, 24), (6, 25), (5, 26), (5, 26), (5, 26), (6, 25), (7, 24)], CR, 3)
    a[20, 8:16] = a[21, 7:11] = CR(4)
    a[21, 14:19] = a[22, 13:15] = CR(2)
    # the quilt: tide lines in washed blue greens, each running its own way
    R(a, 4, 27, 27, 49, SG(3))
    a[27, 4:28] = O
    R(a, 4, 28, 27, 30, CR(3))
    a[28, 4:28] = CR(4)
    a[31, 4:28] = SG(1)
    bands = [(35, SG(4), (0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, 0, -1, -1, 0, 0, 1, 1, 1, 0, 0, -1, -1, 0)),
             (38, SG(2), (1, 1, 1, 0, 0, 0, 1, 1, 2, 2, 1, 1, 0, 0, 0, 0, 1, 1, 2, 2, 1, 1, 0, 0)),
             (42, CR(3), (0, 1, 1, 2, 2, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1, 1, 1, 2, 2, 1, 1, 0, 0, 0)),
             (45, SG(2), (0, 0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 2, 2, 1, 1))]
    for y, c, off in bands:
        for i, o in enumerate(off):
            a[y + o, 4 + i] = c
            if y in (35, 42):
                a[y + o + 1, 4 + i] = SG(2) if y == 42 else SG(4)
    a[32:50, 27] = SG(1)
    a[32:50, 4] = SG(4)
    a[49, 4:28] = SG(1)
    # the foot board, low and curved, with the driftwood's own crack
    R(a, 0, 48, 31, 54, O)
    R(a, 1, 49, 30, 53, LW(4))
    a[49, 1:31] = LW(6)
    a[50, 1:31] = LW(5)
    a[53, 1:31] = LW(3)
    a[51, 6:15] = a[52, 19:26] = WO(3)
    for x in (1, 27):
        R(a, x, 54, x + 3, 55, O)
    a[55, 5:27] = 0
    return np.delete(a, slice(12, 18), 0)  # six rows (one turn of the weave) lower than first drawn


# ---------------------------------------------------------------- sea-chests 32x48
def sea_chests():
    """Ready to sail: one chest strapped and labelled, the trunk before it open with the cups in straw, one nest empty;
    the mooring rope coiled beside, dry for years."""
    a = new(32, 48)
    # the strapped chest behind: a rounded lid, front, two straps with buckles, a tag
    lid = [(4, 27), (2, 29), (1, 30), (0, 31), (0, 31), (0, 31), (0, 31)]
    for j, (l, r) in enumerate(lid):
        a[5 + j, l:r + 1] = O
        if j:
            a[5 + j, l + 1:r] = LW(5) if j < 3 else LW(4)
            a[5 + j, r - 2:r] = LW(3)
    a[6, 4:26] = LW(6)
    R(a, 0, 12, 31, 27, O)
    R(a, 1, 13, 30, 26, LW(4))
    a[13, 1:31] = LW(3)
    a[14:27, 1:3] = LW(5)
    a[14:27, 29:31] = LW(3)
    for x, y, n in ((9, 9, 7), (17, 8, 6), (10, 18, 8), (18, 21, 5)):
        a[y, x:x + n] = WO(3)
    for x in (5, 23):
        R(a, x - 1, 6, x + 3, 26, O)
        R(a, x, 6, x + 2, 26, TH(4))
        a[6:27, x] = TH(5)
        put(a, x - 1, 13, ["OOOOO", "OMMLO", "OMuLO", "OLLKO", "OOOOO"])
    put(a, 12, 10, ["OOOOOOO", "OMMMMLO", "OMOOMLO", "OMLOLKO", "OOOOOOO"])
    put(a, 14, 0, ["..OOOOOOOOO...", ".OkkjjjjjiiO..", "OjiiiiiiiihhO.", "OhhhhhhhhhhgO.", "OkjjjjjjiiihO.", "OOOOOOOOOOOOO."])  # her folded shawl
    # the open trunk: the lid leans back, blue paper inside it
    R(a, 0, 19, 19, 27, O)
    R(a, 1, 20, 18, 26, LW(5))
    a[20, 1:19] = LW(6)
    R(a, 3, 22, 16, 26, SH(3))
    a[22, 3:17] = SH(1)
    a[24, 5:9] = a[25, 11:15] = SH(4)
    R(a, 0, 27, 19, 46, O)
    R(a, 1, 28, 18, 35, TH(4))
    a[28, 1:19] = TH(2)
    for x, y, n in ((1, 34, 4), (6, 30, 1), (8, 34, 3), (15, 35, 3), (4, 35, 5), (11, 30, 1), (17, 30, 2), (11, 35, 3), (1, 30, 1)):
        a[y, x:x + n] = TH(6)
    for x in (1, 7):  # two cups in the straw, the same blue as the one on her table, and the third nest pressed round and empty
        put(a, x, 29, [".OOOO.", "O6666O", "O6nn6O", "O}{{]O", "O{{]]O", ".OOOO."])
    for y, l, r in ((29, 14, 17), (30, 13, 18), (31, 13, 18), (32, 13, 18), (33, 13, 18), (34, 14, 17)):
        a[y, l:r + 1] = TH(6)
    a[30:33, 14:18] = TH(0)
    a[33, 14:18] = TH(2)
    R(a, 1, 37, 18, 45, LW(4))
    a[36, 0:20] = O
    a[37, 1:19] = LW(6)
    a[38:46, 1] = LW(5)
    a[38:46, 17:19] = a[45, 1:19] = LW(3)
    a[41, 1:19] = WO(3)
    a[42, 2:17] = LW(5)
    for x in (1, 16):
        for y in (38, 43):
            R(a, x, y, x + 2, y + 1, GD(2))
            a[y, x:x + 2] = GD(3)
    put(a, 7, 37, ["OOOOO", "OMMLO", "OLOKO", ".OOO."])
    a[47, 1:4] = a[47, 16:19] = O
    # the rope: a round coil seen from above its rim, the hole in the middle, its end laid in front
    put(a, 19, 31, ["...OOOOOOO...", "..OxywxywxO..", ".OxwvuuuvwxO.", ".OwvOOOOOvwO.", ".OywvOOOvwuO.", ".OuxywvxywuO.", ".OwuuuuuuuvO.",
                    ".OyxwyxwyxuO.", ".OwuuuuuuuvO.", ".OxywxywxyuO.", ".OwuuuuuuuvO.", ".OyxwyxwyxuO.", "OOwvwvwvwvO..", "OywOOOOOOOO..", ".OxywO.......",
                    "..OOOO......."])
    return a


# ---------------------------------------------------------------- mat-seagrass 64x32 (flat)
def mat_seagrass():
    """Hers alone: sea grass plaited in long strands that lap like the edge of a tide, knotted at both ends."""
    a = new(64, 32)
    def edge(y):
        return 4 + {0: 3, 1: 1, 30: 1, 31: 3}.get(y, 0) + (1 if y in (9, 10, 11, 20, 21) else 0)
    for y in range(32):
        l = edge(y)
        a[y, l:64 - l] = SG(1)
    # five tides, each its own line: the y of its crest per 7 px
    tides = [(1, SG(3), (1, 1, 2, 2, 1, 1, 1, 2, 2, 1)), (6, SG(2), (6, 7, 8, 7, 6, 6, 7, 7, 6, 6)), (11, DR(4), (11, 12, 13, 13, 11, 10, 11, 12, 12, 11)),
             (16, SG(3), (15, 16, 17, 18, 16, 15, 15, 16, 17, 16)), (21, SG(2), (20, 20, 21, 22, 22, 20, 19, 20, 21, 21)),
             (26, DR(4), (25, 24, 25, 26, 27, 26, 24, 24, 25, 26))]
    def crest(t, x):
        u = x / 7.0
        i = min(int(u), 8)
        p = t[2]
        return p[i] + (p[i + 1] - p[i]) * (u - i)
    light = {SG(3): SG(4), SG(2): SG(3), DR(4): CR(4)}
    dark = {SG(3): SG(2), SG(2): SG(1), DR(4): DR(3)}
    for y in range(1, 31):
        l = edge(y)
        for x in range(l + 1, 63 - l):
            hit = None
            for t in tides:
                if y >= round(crest(t, x)):
                    hit = t
            if hit is None:
                hit = tides[0]
            k = y - round(crest(hit, x))
            base = hit[1]
            c = light[base] if k == 0 else base
            if k in (2, 4) and (x + 3 * k + hit[0]) % 9 < 6:  # the plait: long strands, passing under
                c = dark[base]
            a[y, x] = c
        a[y, l + 1] = SG(2)
        a[y, 62 - l] = SG(1)
    a[30, 7:57] = SG(1)
    for y, n in ((3, 3), (7, 4), (12, 3), (16, 4), (20, 3), (25, 4), (28, 3)):  # the knotted ends
        for x0, s in ((edge(y) - 1, -1), (64 - edge(y), 1)):
            for i in range(n):
                X = x0 + s * i
                if 0 <= X < 64:
                    a[y, X] = DR(4) if i else CR(4)
                    a[y + 1, X] = DR(2) if i else SG(1)
    return a


PIECES = {"glass-float": glass_float, "shell-lamp": shell_lamp, "door-float": door_float, "window": window,
          "window-night": lambda: window(True), "gull-names": gull_names, "shell-string": shell_string, "pin-display": pin_display,
          "pin-counter": pin_counter, "finds-shelf": finds_shelf, "cup-table": cup_table, "bed-thalwen": bed_thalwen,
          "sea-chests": sea_chests, "mat-seagrass": mat_seagrass}
NAMES = [*PIECES, "elf-shell"]


def load():
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    for n in sys.argv[1:] or PIECES:
        px.write_indexed(PIECES[n](), os.path.join(HERE, n + ".png"))
        print("wrote", n + ".png")


if __name__ == "__main__":
    main()

"""N1b (note 142): the shape pass on the seven fisher pieces, marks placed by hand.

    python3 art-source/interiors/brimmer/hand_fisher.py [NAME ...]

N1d redrew parts of all seven from the N1c review; N1e put the net tub in place of the net on a frame.

Redraws fish-counter, rod-rack, fish-tank, loft-ladder, net-tub, creel-stack and sea-chest from hand
coordinates (boxes, rows and small sprite maps; no scatter, no random numbers). Sizes are the N1a ones and
a piece stands on its block's lower rows. Light from the upper left. The fish counter is built on the
approved counter pictures. The PNGs are the source once this has run; the names are in `SHAPED` of
`seed_fisher.py`.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


hs = _load("hsig_n1b", "hand_signature.py")
px, I, O, H, ST, CL, GD = hs.px, hs.I, hs.O, hs.H, hs.ST, hs.CL, hs.GD
new, R, OB, sprite = hs.new, hs.R, hs.OB, hs.sprite

# the sprite map key: O the set outline, digits the oak ramp
KEY = {"O": O, **{str(i): H(i) for i in range(1, 8)}}
for chars, ramp in (("abcdef", "silver"), ("pqrst", "linen"), ("ABCDEFGH", "thatch"), ("uvwxyz", "water"),
                    ("JKLMN", "azure"), ("ghi", "leaf"), ("VWXYZ", "gold"), ("RSTU", "fruit"),
                    ("jklmn", "cream"), ("PQ", "stone")):
    base = {"ghi": 2, "RSTU": 1}.get(chars, 0)
    for k, ch in enumerate(chars):
        KEY[ch] = I(ramp, base + k)
KEY["_"] = hs.VOID


def draw(a, x, y, rows):
    sprite(a, x, y, rows, KEY)


# ---------------------------------------------------------------- fish-counter 64x32
# three caught fish on the ice, head left: a dark back, a pale belly, an eye, a gill line, a forked tail
FISH_BLUE = [
    "...OOOO.....",
    ".OOJKKKOO.OO",
    "OcbJLLKKKOKO",
    "OObeccbbbKLO",
    "OeeeeeeeeOKO",
    ".OOeeeOOO.OO",
    "...OOOO.....",
]
FISH_BROWN = [
    "...OOOO.....",
    ".OOCDDDOO.OO",
    "OGCODDDDDODO",
    "OOCGEDDDDEDO",
    "OGGGGGGGGODO",
    ".OOGGGOOO.OO",
    "...OOOO.....",
]
# the long silver one: its tail droops over the tray's front lip
FISH_LONG = [
    "...OOOOO.....",
    ".OOKKKKKOO...",
    "OeOdeeeeKKO..",
    "OeedeeeeeeKO.",
    ".OOcccccccKO.",
    "...OOOOOOcKOO",
    ".........OKcO",
    ".........OOOO",
]


def fish_counter():
    parts = [px.read_indexed(os.path.join(HERE, n + ".png"))
             for n in ("counter-left", "counter-mid", "counter-mid", "counter-right", "counter-scales")]
    a = np.hstack(parts[:4]).copy()
    scales, mid = parts[4], parts[1]
    diff = (scales[:14] != mid[:14]) & (scales[:14] != 0)
    a[:14, 46:62][diff] = scales[:14][diff]
    # the tray: an oak lip round a bed of crushed ice, sunk into the top; the counter's lit edge and lip
    # (rows 14 down) run on unbroken in front of it
    R(a, 3, 4, 43, 13, O)
    R(a, 4, 5, 42, 11, KEY["e"])  # white ice
    R(a, 4, 5, 42, 5, KEY["c"])  # the shade of the back edge
    R(a, 4, 12, 42, 12, H(6))  # the front lip
    for x, y in ((19, 6), (31, 5), (39, 6), (17, 11), (5, 5), (28, 6), (5, 10), (41, 9)):
        draw(a, x, y, ["ff", "Nf"])  # lumps of ice
    for x, y in ((11, 5), (23, 11), (34, 5), (14, 5), (42, 7)):
        draw(a, x, y, ["N"])
    draw(a, 5, 6, FISH_BLUE)
    draw(a, 17, 6, FISH_BROWN)
    draw(a, 29, 6, FISH_LONG)
    # wear: a knife nick or two in the top, grain and scuffs on the front
    for x, y, n in ((45, 15, 4), (53, 13, 3), (8, 29, 3), (37, 28, 4)):
        a[y, x:x + n] = H(3)
    for x, y in ((17, 27), (50, 28)):
        a[y, x] = H(2)
    return a


# ---------------------------------------------------------------- rod-rack 32x32
REEL = [
    ".OOO.",
    "OedcO",
    "OdObO",
    "OcbaO",
    ".OOO.",
]
RED_FLOAT = [
    ".O.",
    "OUO",
    "OTO",
    "OfO",
    ".O.",
]
HOOK = [  # curls left, clear of the third rod
    "e.e",
    "eee",
]


def rod(a, foot_x, top_y):
    """One rod leaning right from (foot_x, 27) to its tip: a cork grip, a thinning pole, a reel."""
    n = 27 - top_y
    for k in range(n + 1):
        y = 27 - k
        x = foot_x + (k * 7 + n // 2) // n
        if k < 9:  # the grip
            draw(a, x - 1, y, ["OGECO" if k % 3 else "OEDCO"])
        elif k < n - 9:  # the thick half
            draw(a, x - 1, y, ["O62O"])
        else:  # the tip
            draw(a, x, y, ["6O"])
    a[top_y - 1, foot_x + 7] = O
    ry = 27 - 11
    rx = foot_x + (11 * 7 + n // 2) // n
    draw(a, rx + 1, ry - 1, REEL)
    return foot_x + 7


def rod_rack():
    a = new(32, 32)
    for x in (1, 28):  # the two uprights, pegged caps
        OB(a, x, 17, x + 2, 28, H, 3)
        OB(a, x, 15, x + 2, 17, H, 4)
    OB(a, 2, 19, 29, 22, H, 4)  # the back rail
    tips = [rod(a, x, t) for x, t in ((5, 1), (13, 4), (20, 0))]
    for tip, (top, length, end) in zip(tips, ((1, 11, RED_FLOAT), (4, 4, HOOK), (0, 12, RED_FLOAT))):
        a[top:top + length, tip + 2] = KEY["e"]
        a[top, tip + 1] = KEY["e"]
        draw(a, tip + (1 if end is RED_FLOAT else 0), top + length, end)
    # the front plank with a socket for every butt
    OB(a, 0, 26, 31, 31, H, 3)
    R(a, 1, 27, 30, 27, H(5))
    for x in (5, 13, 20):
        draw(a, x - 2, 26, ["OOOOOOO", "O.....O"])
        draw(a, x - 1, 26, ["OGECO", "O444O"])
    for x, y, n in ((8, 29, 4), (17, 30, 3), (25, 29, 3)):
        a[y, x:x + n] = H(2)
    return a


# ---------------------------------------------------------------- fish-tank 32x32
TANK_FISH = [  # head left: a dark back, a silver belly, a forked tail
    "...OOOOO....O",
    ".OObbbbbOO.OO",
    "ObObccccccOcO",
    "OfOddddcbddcO",
    "OeeefffffdOcO",
    ".OOeeeeeOO.OO",
    "...OOOOO....O",
]
TANK_FRY = [
    "..OOO..O",
    ".ObbbOOO",
    "OfOcccbO",
    ".OeeeOOO",
    "..OOO..O",
]


def fish_tank():
    a = new(32, 32)
    OB(a, 1, 25, 30, 28, H, 3)  # the stand
    R(a, 2, 26, 29, 26, H(5))
    for x in (3, 26):
        OB(a, x, 28, x + 2, 31, H, 3)
    a[29, 6:26] = O  # the apron under the top
    R(a, 2, 7, 29, 25, O)
    R(a, 3, 9, 28, 24, KEY["x"])
    R(a, 3, 9, 28, 11, KEY["b"])  # the air over the water
    R(a, 3, 9, 28, 9, KEY["a"])
    R(a, 3, 12, 28, 12, KEY["z"])  # the waterline
    R(a, 3, 13, 28, 13, KEY["y"])
    R(a, 3, 19, 28, 24, KEY["w"])  # deeper water
    for x in (4, 9, 15, 22):
        a[19, x:x + 3] = KEY["x"]
    R(a, 3, 22, 28, 24, ST(2))  # gravel
    for x, y in ((3, 22), (8, 23), (12, 22), (17, 23), (21, 22), (26, 23)):
        draw(a, x, y, ["QQ", "PQ"] if y == 23 else ["QQQ", ".QP"])
    draw(a, 24, 15, [".h.", "ih.", ".hi", ".h.", "ih.", ".h.", ".hg"])  # one tuft of weed
    draw(a, 4, 14, TANK_FISH)
    draw(a, 18, 17, TANK_FRY)  # clear water between the two
    for x, y in ((4, 17), (5, 16), (6, 15), (4, 20), (5, 19)):  # glints on the glass
        a[y, x] = KEY["z"]
    for x, y in ((25, 11), (26, 10), (27, 9), (23, 11), (24, 10)):
        a[y, x] = KEY["e"]
    a[14, 3] = a[15, 20] = KEY["z"]  # a bubble
    R(a, 2, 13, 2, 24, O)
    OB(a, 1, 5, 30, 8, H, 4)  # the wooden rim
    R(a, 2, 6, 29, 6, H(6))
    for x in (1, 29):  # corner posts
        R(a, x, 8, x + 1, 25, O)
        R(a, x + (x == 1), 9, x + (x == 1), 24, H(5 if x == 1 else 2))
    return a


# ---------------------------------------------------------------- loft-ladder 32x48
def loft_ladder():
    a = new(32, 48)
    # the hatch in the wall face, below its rim: an oak frame round the dark loft, a lamp alight up there
    OB(a, 4, 13, 27, 25, H, 4)
    R(a, 6, 15, 25, 22, hs.VOID)
    R(a, 13, 15, 18, 17, GD(2))
    R(a, 5, 24, 8, 24, H(2))
    R(a, 23, 24, 26, 24, H(2))
    for x, y in ((5, 14), (26, 14), (5, 23), (26, 23)):  # pegs
        a[y, x] = H(1)
    a[23:26, 13:19] = 0  # no lip between the rails: the ladder passes down out of the hatch
    # two straight rails from the hatch to the floor
    for x in (9, 19):
        R(a, x, 16, x + 3, 47, O)
        R(a, x + 1, 16, x + 1, 46, H(5))
        R(a, x + 2, 16, x + 2, 46, H(3))
    # six even rungs
    for y in (19, 24, 29, 34, 39, 44):
        a[y, 13:19] = H(6)
        a[y + 1, 13:19] = H(3)
        a[y + 2, 13:19] = O
        a[y + 1, 11] = a[y + 1, 21] = H(2)  # the pegged joint
    return a


# ---------------------------------------------------------------- net-tub 16x32
def net_tub():
    """A landing net stood in a stave tub, its bag hanging over the rim, a cork float on a line beside it."""
    a = new(16, 32)
    draw(a, 10, 6, ["OO65O"] + [".O65O"] * 13)  # the handle, down behind the rim
    draw(a, 0, 18, [".OOOOOOOOOOOOOO.",  # the tub: a lit rim, staves, one iron hoop, drawn in at the foot
                    "O77777766666655O",
                    "O44444433333333O",
                    ".OOOOOOOOOOOOOO.",
                    ".O554244424332O.",
                    ".O554244424332O.",
                    ".O554244424332O.",
                    ".O554244424332O.",
                    ".OddddccccbbbbO.",
                    ".OaaaaaaaaaaaaO.",
                    ".O554244424332O.",
                    "..O5424442433O..",
                    "..O4424442432O..",
                    "...OOOOOOOOOO..."])
    # the bag, first and last column of each row from y 8: open diamonds 6 px across, drawn in to a tip
    bag = ((0, 12), (0, 12), (0, 12), (1, 12), (1, 12), (1, 11), (2, 11), (2, 11), (2, 10), (2, 10), (3, 10),
           (3, 9), (3, 9), (4, 8))
    for y, (x0, x1) in enumerate(bag, 8):
        for x in range(x0, x1 + 1):
            cord = (x + y) % 6 == 2 or (x - y) % 6 == 4
            a[y, x] = KEY[("n" if x < 7 else "l") if cord else "v"]
        a[y, x0] = a[y, x1] = O
    a[22, 5:8] = O
    draw(a, 0, 0, ["...OOOOOOO...",  # the hoop seen a little from above, the far side of the bag inside it
                   "..O7777666O..",
                   ".O7OOOOOOO5O.",
                   "O7OlvvvvvlO5O",
                   "O6OvlvvvlvO4O",
                   "O66OvlvlvO44O",
                   ".O66OOOOO44O.",
                   "..O6665544O.."])
    R(a, 11, 19, 11, 20, KEY["n"])  # the float's line over the rim
    draw(a, 9, 21, [".OOO.", "OnTTO", "OTTTO", "OTTSO", ".OOO."])
    return a


# ---------------------------------------------------------------- creel-stack 16x32
def weave(a, rows, cx):
    """A wicker belly from (y, half width) rows: stakes every 4 px, the weft passing over and under them
    in 2 px bands, lit on the left and shaded on the right."""
    top = rows[0][0]
    for y, h in rows:
        x0, x1 = cx - h, cx + h - 1
        band, line = divmod(y - top, 2)
        for x in range(x0 + 1, x1):
            over = ((x - cx + 8 + 2 * (band % 2)) // 2) % 2 == 0
            tone = (6 if line == 0 else 5) if over else (4 if line == 0 else 3)
            if x < x0 + 3:
                tone += 1 if over else 0
            elif x > x1 - 3:
                tone -= 2 if over else 1
            a[y, x] = I("thatch", tone)
        a[y, x0] = a[y, x1] = O


def creel_stack():
    a = new(16, 32)
    weave(a, [(20, 6), (21, 7), (22, 8), (23, 8), (24, 8), (25, 8), (26, 8), (27, 8), (28, 7), (29, 7),
              (30, 6)], 8)
    a[31, 3:13] = O
    draw(a, 1, 18, [".OOOOOOOOOOOO.",  # the lower lid: a bound rim
                    "OGGFGFGFGFEFEO",
                    ".OOOOOOOOOOOO."])
    weave(a, [(10, 5), (11, 6), (12, 7), (13, 7), (14, 7), (15, 7), (16, 6), (17, 5)], 8)
    draw(a, 1, 7, ["...OOOOOOOO...",  # the top lid, a little domed
                   ".OOGHGGGFFFOO.",
                   "OGGFGFGFFEFEEO",
                   ".OOOOOOOOOOOO."])
    # the day's catch laid across the lid: a silver fish, dark back, its forked tail over the right edge
    draw(a, 3, 2, ["..OOOOO....",
                   ".OKKKKKO.OO",
                   "OeOeeeeKOKO",
                   "OeeeeeeeKKO",
                   ".OcccccOOKO",
                   "..OOOOO..OO"])
    # the leather strap: a shoulder loop down the side of the top creel and a tie over the lower one
    draw(a, 12, 9, ["OO..", ".3O.", ".O3O", "..3O", "..3O", "..2O", ".O2O", ".2O.", "OO.."])
    for y in range(20, 31):
        draw(a, 6, y, ["O32O"])
    draw(a, 6, 22, ["OYYO", "OW.O", "OWWO"])
    return a


# ---------------------------------------------------------------- sea-chest 32x32
def sea_chest():
    a = new(32, 32)
    # the domed lid, three boards
    draw(a, 2, 10, ["...OOOOOOOOOOOOOOOOOOOOOO...",
                    ".OO6666666666666666666655OO.",
                    "O66555555555555555555555444O"])
    for y in range(13, 19):
        draw(a, 1, y, ["O" + "5" + "4" * 26 + "33" + "O"])
    R(a, 3, 14, 28, 14, H(2))  # board seams
    R(a, 3, 15, 28, 15, H(5))
    OB(a, 1, 18, 30, 21, H, 4)  # the lid's lip
    R(a, 2, 19, 29, 19, H(6))
    OB(a, 1, 21, 30, 30, H, 3)  # the body, two boards
    R(a, 3, 25, 28, 25, H(1))
    R(a, 3, 26, 28, 26, H(4))
    for x, y, n in ((10, 12, 4), (17, 17, 5), (11, 16, 3), (10, 23, 5), (16, 28, 4), (19, 24, 2),
                    (12, 27, 2)):  # grain
        a[y, x:x + n] = H(2 if y > 20 else 3)
    for x, y in ((3, 28), (27, 23), (28, 17), (14, 29), (15, 29)):  # knocks
        a[y, x] = H(1)
    # iron straps over lid and body, riveted
    for x in (5, 23):
        for y in range(11, 30):
            draw(a, x, y, ["OcbaO"])
        for y in (13, 23, 28):
            a[y, x + 1] = KEY["e"]
            a[y, x + 2] = KEY["a"]
        draw(a, x, 18, ["OOOOO", "OddcO"])
    # the brass hasp and lock
    draw(a, 13, 17, ["OOOOOO",
                     "OZYYXO",
                     "OOYXOO",
                     "OZOOXO",
                     "OYOOXO",
                     "OXXXWO",
                     "OOOOOO"])
    # a coil of rope and a net float left on the lid, between the straps
    draw(a, 10, 7, ["..OOOOO..",  # seen from above: the hole in the middle, the end hanging over the lid
                    ".OGGGGGO.",
                    "OGGOOOGEO",
                    "OEGGGGEEO",
                    ".OOOOOGO.",
                    "......OEO",
                    ".......O."])
    draw(a, 18, 7, [".OOO.",
                    "OnTTO",
                    "OnnmO",
                    "OTTSO",
                    ".OOO."])
    # rope handles looped from an iron eye on each end
    draw(a, 0, 21, ["OOO", "OcO", "OFO", "F.O", "F.O", "OFO", ".OF"])
    draw(a, 29, 21, ["OOO", "OaO", "OEO", "O.E", "O.E", "OEO", "EO."])
    R(a, 3, 31, 6, 31, O)
    R(a, 25, 31, 28, 31, O)
    return a


PIECES = {"fish-counter": fish_counter, "rod-rack": rod_rack, "fish-tank": fish_tank,
          "loft-ladder": loft_ladder, "net-tub": net_tub, "creel-stack": creel_stack, "sea-chest": sea_chest}


def main():
    for n in sys.argv[1:] or PIECES:
        px.write_indexed(PIECES[n](), os.path.join(HERE, n + ".png"))
    print(f"wrote {len(sys.argv[1:] or PIECES)} fisher pictures")


if __name__ == "__main__":
    main()

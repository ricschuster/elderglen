"""N1b (note 142): the shape pass on the seven fisher pieces, marks placed by hand.

    python3 art-source/interiors/brimmer/hand_fisher.py [NAME ...]

Redraws fish-counter, rod-rack, fish-tank, loft-ladder, net-post, creel-stack and sea-chest from hand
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


def fish_counter():
    parts = [px.read_indexed(os.path.join(HERE, n + ".png"))
             for n in ("counter-left", "counter-mid", "counter-mid", "counter-right", "counter-scales")]
    a = np.hstack(parts[:4]).copy()
    scales, mid = parts[4], parts[1]
    diff = (scales[:14] != mid[:14]) & (scales[:14] != 0)
    a[:14, 46:62][diff] = scales[:14][diff]
    # the tray: an oak lip round a bed of crushed ice, its front lip resting on the counter top
    OB(a, 3, 4, 43, 17, H, 3)
    R(a, 5, 6, 41, 14, KEY["e"])  # white ice
    R(a, 5, 6, 41, 6, KEY["c"])  # the shade of the back lip
    R(a, 4, 15, 42, 15, H(6))
    R(a, 4, 16, 42, 16, H(3))
    for x, y in ((6, 13), (19, 7), (31, 13), (39, 7), (17, 13), (6, 7), (28, 7), (39, 13)):
        draw(a, x, y, ["ff", "Nf"])  # lumps of ice
    for x, y in ((11, 14), (23, 14), (34, 6), (14, 6), (40, 10)):
        draw(a, x, y, ["N"])
    draw(a, 6, 7, FISH_BLUE)
    draw(a, 18, 8, FISH_BROWN)
    draw(a, 30, 7, FISH_BLUE)
    # wear: a knife nick or two in the top, grain and scuffs on the front
    for x, y, n in ((45, 15, 4), (53, 13, 3), (8, 29, 3), (37, 28, 4)):
        a[y, x:x + n] = H(3)
    for x, y in ((9, 22), (9, 23), (25, 25), (41, 21), (41, 22), (56, 24), (17, 27), (50, 28)):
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
HOOK = [
    "e..",
    "e..",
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
    for tip, (top, length, end) in zip(tips, ((1, 11, RED_FLOAT), (4, 8, HOOK), (0, 12, RED_FLOAT))):
        a[top:top + length, tip + 2] = KEY["e"]
        a[top, tip + 1] = KEY["e"]
        draw(a, tip + (1 if end is RED_FLOAT else 2), top + length, end)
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
    "..OOOO..O",
    ".ObbbbOOO",
    "OfOccccbO",
    ".OeeeeOOO",
    "..OOOO..O",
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
    draw(a, 5, 14, TANK_FISH)
    draw(a, 17, 17, TANK_FRY)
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
    # the opening in the wall face, below its rim: an oak frame round the dark loft
    OB(a, 4, 13, 27, 25, H, 4)
    R(a, 6, 15, 25, 23, O)
    R(a, 7, 16, 24, 22, hs.VOID)
    R(a, 7, 17, 24, 17, H(1))  # a rafter up in the loft
    R(a, 5, 24, 26, 24, H(2))
    for x, y in ((5, 14), (26, 14), (5, 23), (26, 23)):  # pegs
        a[y, x] = H(1)
    # the rails lean in: wide at the foot, narrow where they pass into the dark
    for y in range(18, 47):
        lean = (46 - y) // 9  # 0 at the foot, 3 at the top
        for x in (6 + lean, 22 - lean):
            draw(a, x, y, ["O532O" if y > 23 else ("O32_O" if y > 20 else "O21_O")])
    for y in (20, 27, 33, 39):  # rungs, dim where they are inside the opening
        lean = (46 - y) // 9
        x0, x1 = 10 + lean, 22 - lean
        lit, low = (H(3), H(1)) if y < 23 else (H(6), H(3))
        a[y - 1, x0:x1] = O
        a[y, x0:x1] = lit
        a[y + 1, x0:x1] = low
        a[y + 2, x0:x1] = O
        if y > 23:
            a[y, x0 - 2:x0] = H(2)  # the pegged joint
            a[y, x1:x1 + 2] = H(2)
    draw(a, 5, 46, ["OO532OO", "OOOOOOO"])
    draw(a, 21, 46, ["OO532OO", "OOOOOOO"])
    return a


# ---------------------------------------------------------------- net-post 16x32
def net_post():
    a = new(16, 32)
    for x in (1, 12):  # two posts on their feet
        OB(a, x, 3, x + 2, 29, H, 3)
        OB(a, x - 1, 28, x + 3, 31, H, 3)
    # the net: a draped mesh, open between the cords, gathered from the full rail into a hanging tail so
    # the posts show beside it; (x0, x1) its edges on every row
    edges = {6: (1, 14), 7: (1, 14), 8: (1, 14), 9: (1, 14), 10: (2, 14), 11: (2, 13), 12: (3, 13),
             13: (3, 13), 14: (3, 13), 15: (4, 13), 16: (4, 13), 17: (4, 12), 18: (4, 12), 19: (4, 11),
             20: (4, 11), 21: (4, 11), 22: (3, 10), 23: (3, 10), 24: (3, 10), 25: (4, 10), 26: (4, 9),
             27: (5, 8)}
    for y, (x0, x1) in edges.items():
        a[y, x0 - 1:x1 + 2] = 0  # the post passes behind the drape
        for x in range(x0, x1 + 1):
            if (x + y) % 6 == 0 or (x - y) % 6 == 0:
                a[y, x] = KEY["F" if x < 8 else "E"]
            elif y < 10:
                a[y, x] = KEY["B"]  # doubled over the rail
        a[y, x0] = KEY["G"]  # the edge rope
        a[y, x1] = KEY["E"]
        a[y, x0 - 1] = a[y, x1 + 1] = O
    # one thin fold running down into the tail
    for y, x in enumerate((3, 4, 4, 5, 5, 6, 6, 7, 7, 7, 8, 8, 8, 8, 7, 7, 7, 6, 6, 6), 7):
        draw(a, x, y, ["GB"])
    draw(a, 5, 28, ["OOOO"])
    # the peg rail with the head rope lashed over it
    OB(a, 0, 2, 15, 5, H, 4)
    for x in (3, 7, 11):
        draw(a, x, 2, ["GF", ".G", ".F", "E."])
    draw(a, 0, 1, ["OO"])
    draw(a, 14, 1, ["OO"])
    # round cork floats on the edge
    float_red = [".OO.", "OUTO", "OTSO", ".OO."]
    float_pale = [".OO.", "OnmO", "OmlO", ".OO."]
    draw(a, 1, 11, float_red)
    draw(a, 11, 15, float_pale)
    draw(a, 2, 22, float_pale)
    draw(a, 8, 24, float_red)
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
    # one fish tail caught under the lid
    draw(a, 7, 1, ["OO...OO",
                   "OMO.OKO",
                   "OMLOKKO",
                   ".OLLKO.",
                   "..OLO..",
                   "..OKO..",
                   ".OOKOO."])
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
    # rope handles looped from an iron eye on each end
    draw(a, 0, 21, ["OOO", "OcO", "OFO", "F.O", "F.O", "OFO", ".OF"])
    draw(a, 29, 21, ["OOO", "OaO", "OEO", "O.E", "O.E", "OEO", "EO."])
    R(a, 3, 31, 6, 31, O)
    R(a, 25, 31, 28, 31, O)
    return a


PIECES = {"fish-counter": fish_counter, "rod-rack": rod_rack, "fish-tank": fish_tank,
          "loft-ladder": loft_ladder, "net-post": net_post, "creel-stack": creel_stack, "sea-chest": sea_chest}


def main():
    for n in sys.argv[1:] or PIECES:
        px.write_indexed(PIECES[n](), os.path.join(HERE, n + ".png"))
    print(f"wrote {len(sys.argv[1:] or PIECES)} fisher pictures")


if __name__ == "__main__":
    main()

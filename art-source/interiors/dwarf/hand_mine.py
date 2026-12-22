"""N3d (note 142): the mine's entrance hall, the pieces its map holds, drawn from hand coordinates.

    python3 art-source/interiors/dwarf/hand_mine.py [NAME ...]
    python3 art-source/interiors/dwarf/hand_mine.py --designs DIR    # both designs of each main piece

Drawn as `hand_forge.py`: boxes, row lists and small sprite maps with their places written down (no scatter, no
random numbers), light from the upper left, `O` the set outline. The shell is the forge's (`seed_forge.py`).
The dropped second designs stay as `*_b` functions for the record.

    on the wall   prop-set 48x48 (timber prop and beam at the end of the masonry), slayer-board 16x32,
                  pick-peg 16x32
    standing      mine-lift 32x64, mine-stairs 32x48, trainer-bench 32x48, ore-cart 16x32,
                  practice-dummy 16x32
    flat          rail-run 32x80 (from the door to the cart), side-sill 16x16,
                  floor-slab-a and -b 32x16 (a joint of the floor painted over)

N3f redrew the lift's cage, the stairs, the dummy and both floor slabs and added beam-lantern 16x32 (hung).
"""
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("hforge_n3d", os.path.join(HERE, "hand_forge.py"))
hf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hf)
px, I, O, R, OB, new, egg, rows = hf.px, hf.I, hf.O, hf.R, hf.OB, hf.new, hf.egg, hf.rows
K, SI, AM, GD, SD, CL, CR, WO, LW = hf.K, hf.SI, hf.AM, hf.GD, hf.SD, hf.CL, hf.CR, hf.WO, hf.LW
draw, blocks = hf.draw, hf.blocks
DARK = I("trim", 1)


def timber(a, x0, y0, x1, y1, mid=3, upright=True, nicks=()):
    """A hewn baulk: lit along its left or top edge, in shade on the other, with hand placed adze marks."""
    R(a, x0, y0, x1, y1, O)
    R(a, x0 + 1, y0 + 1, x1 - 1, y1 - 1, SD(mid))
    if upright:
        R(a, x0 + 1, y0 + 1, x0 + 2, y1 - 1, SD(mid + 1))
        R(a, x1 - 1, y0 + 1, x1 - 1, y1 - 1, SD(mid - 1))
    else:
        R(a, x0 + 1, y0 + 1, x1 - 1, y0 + 2, SD(mid + 1))
        R(a, x0 + 1, y1 - 1, x1 - 1, y1 - 1, SD(mid - 1))
    for x, y, n in nicks:
        if upright:
            a[y:y + n, x] = SD(mid - 1)
        else:
            a[y, x:x + n] = SD(mid - 1)


# ---------------------------------------------------------------- prop-set 48x48
def prop_set():
    """The timbering where the masonry stops: one stout prop on a stone foot, a beam from it into the far corner."""
    a = new(48, 48)
    # the prop, wedged under the beam
    timber(a, 1, 14, 9, 42, 3, True, ((5, 20, 5), (6, 30, 6), (4, 36, 3)))
    OB(a, 0, 41, 10, 47, K, 3)
    timber(a, 0, 8, 47, 15, 3, False, ((8, 11, 5), (19, 12, 7), (33, 11, 4), (40, 12, 5)))
    # an iron strap over the joint, spiked twice
    R(a, 3, 8, 7, 18, O)
    R(a, 4, 9, 6, 17, SI(2))
    a[9:18, 4] = SI(4)
    a[11, 5] = a[15, 5] = SI(5)
    return a


# ---------------------------------------------------------------- mine-lift 32x64
TOOTH = ["...ab...", "..aabb..", "..aabb..", ".aaabbb.", "aaaabbbb"]


def shaft(a, x0, x1, y0, y1):
    R(a, x0, y0, x1, y1, DARK)


def cage(a, x0, x1, top, bot):
    """An iron lift cage seen from the front, its gate folded open: a rounded crown on a ring, a stout post at
    each corner, two bars beside it, and between them the boards of the far side in the light of a brass lamp."""
    c = (x0 + x1) // 2
    R(a, c - 1, top - 3, c + 2, top, O)
    R(a, c, top - 2, c + 1, top - 1, GD(3))
    R(a, x0, top + 3, x1, bot, O)
    R(a, x0 + 3, top, x1 - 3, top + 3, O)
    R(a, x0 + 1, top + 2, x1 - 1, top + 3, O)
    R(a, x0 + 4, top + 1, x1 - 4, top + 1, SI(5))
    R(a, x0 + 2, top + 2, x1 - 2, top + 2, SI(4))
    R(a, x0 + 1, top + 3, x1 - 1, top + 4, SI(3))
    a[top + 3, x0 + 1:x0 + 7] = SI(5)
    a[top + 5, x0 + 1:x1] = SI(1)
    R(a, x0 + 1, top + 6, x1 - 1, bot - 6, DARK)
    # the boards of the far side, brightest behind the lamp
    R(a, x0 + 6, top + 7, x1 - 6, bot - 6, SD(1))
    for y0, y1, tone in ((top + 9, bot - 9, 2), (top + 11, bot - 14, 3)):
        R(a, x0 + 6, y0, x1 - 6, y1, SD(tone))
    for x in (c - 1, c + 2):
        a[top + 7:bot - 5, x] = SD(0)
    a[bot - 6, x0 + 6:x1 - 5] = SD(0)
    draw(a, c - 1, top + 5, [".OO.", ".OO.", "OYYO", "OZZO", "OZZO", "OYXO", ".OO."])
    for x in (x0 + 4, x1 - 4):  # the folded gate, one bar a side with room to see past it
        a[top + 6:bot - 4, x] = SI(3)
        a[top + 6:top + 12, x] = SI(4)
    for x, u, v in ((x0 + 1, 4, 3), (x1 - 2, 3, 2)):  # the corner posts
        a[top + 6:bot - 4, x] = SI(u)
        a[top + 6:bot - 4, x + 1] = SI(v)
    for u, v in ((x0 + 1, x0 + 5), (x1 - 5, x1 - 1)):  # the hand rail
        a[top + 17, u:v + 1] = SI(5)
        a[top + 18, u:v + 1] = SI(2)
        a[top + 19, u + (u == x0 + 1) * 2:v + 1 - (v == x1 - 1) * 2] = DARK
    # the plank floor
    R(a, x0 + 1, bot - 4, x1 - 1, bot - 2, SD(4))
    a[bot - 4, x0 + 1:x1] = SD(5)
    R(a, x0 + 6, bot - 4, x1 - 6, bot - 4, SD(6))
    R(a, x0 + 1, bot - 1, x1 - 1, bot - 1, SI(2))
    for x in (x0 + 5, c + 1, x1 - 4):
        a[bot - 3:bot - 1, x] = SD(2)


def mine_lift():
    """The shaft in the portal's own stone: jambs, a lintel with the outside's white teeth, the cage before it."""
    a = new(32, 64)
    R(a, 3, 20, 28, 47, O)
    shaft(a, 8, 23, 20, 47)
    for x0, x1 in ((3, 8), (23, 28)):  # the jambs, four long blocks each, one thin joint between them
        OB(a, x0, 20, x1, 47, K, 3)
        for y in (27, 33, 41):
            a[y, x0 + 1:x1] = K(0)
            a[y + 1, x0 + 1:x1 - 1] = K(4)
    # the lintel
    OB(a, 1, 8, 30, 20, K, 3)
    R(a, 3, 11, 28, 17, K(1))
    for x in (4, 20):  # one white tooth a side, as over the portal
        hf.hb.hs.sprite(a, x, 12, TOOTH, {"a": LW(5), "b": K(4)})
    R(a, 12, 11, 19, 17, LW(5))
    draw(a, 12, 11, ["...OO...", "..OZYO..", ".OZOOXO.", ".OYOOXO.", "..OYXO..", "...OO..."])
    # the chain, over a dark shaft
    for y in range(21, 28):
        a[y, 15:17] = (SI(5), SI(3)) if y % 3 else (SI(1), SI(1))
    cage(a, 7, 24, 29, 63)
    return a


def mine_lift_b():
    """Second design: a timber headframe with a winding wheel, a plank platform on two chains."""
    a = new(32, 64)
    shaft(a, 7, 24, 24, 47)
    timber(a, 3, 14, 8, 47, 3, True, ((5, 22, 5), (6, 34, 4)))
    timber(a, 23, 14, 28, 47, 3, True, ((25, 26, 6), (26, 38, 4)))
    timber(a, 1, 22, 30, 27, 3, False, ((10, 24, 5), (20, 25, 4)))
    egg(a, 15.5, 16, 8, 8, SI, 3)
    egg(a, 15.5, 16, 5, 5, WO, 0)
    R(a, 15, 11, 16, 21, SI(4))
    R(a, 11, 16, 20, 16, SI(3))
    OB(a, 14, 14, 17, 17, GD, 3)
    for x in (10, 21):
        for y in range(28, 52):
            a[y, x] = SI(4) if y % 2 else SI(2)
    OB(a, 7, 51, 24, 63, SD, 4)
    for x in (12, 18):
        a[52:58, x] = SD(2)
    R(a, 8, 58, 23, 59, SI(3))
    a[59, 8:24] = SI(1)
    return a


# ---------------------------------------------------------------- mine-stairs 32x48
def treads(a, steps):
    """Steps going down away from the player: each tread's far edge lit, then its worn top, then the shade the
    step above throws on it. Darker and narrower the deeper they go."""
    for y0, y1, x0, x1, tone in steps:
        R(a, x0, y0, x1, y1, K(tone))
        a[y0, x0:x1 + 1] = K(tone + 1)
        a[y1, x0:x1 + 1] = K(max(tone - 2, 0))


def mine_stairs():
    """The way down: a rough arch cut in the rock and standing on the floor as the lift's jambs do, broad steps
    sinking into the dark between its walls. All of the flight lies inside the arch."""
    a = new(32, 48)
    arch = [(12, 19), (10, 21), (8, 23), (7, 24)] + [(6, 25)] * 40  # rows 4 to 47
    for j, (x0, x1) in enumerate(arch):
        y = 4 + j
        a[y, x0:x1 + 1] = K(3)
        a[y, x0] = a[y, x1] = O
        a[y, x0 + 1] = K(4)
        a[y, x1 - 1] = K(2)
    a[4, 12:20] = O
    a[5, 11:21] = K(4)
    a[6, 9:12] = a[6, 20:23] = K(4)
    for y in (13, 21, 28, 36):  # the joints, not level with each other
        a[y, 7:9] = K(1)
    for y in (11, 18, 27, 34):
        a[y, 23:25] = K(1)
    for x, y in ((9, 7), (22, 7)):
        a[y:y + 3, x] = K(1)
    for j, (x0, x1) in enumerate([(13, 18), (11, 20), (10, 21)] + [(9, 22)] * 37):
        a[8 + j, x0:x1 + 1] = DARK
    OB(a, 13, 3, 18, 9, K, 4)  # the keystone
    a[4, 14:18] = LW(5)
    # the treads, near to far, and the stair's walls coming together beside them: a lit far edge, the worn top, the
    # shade of the step above; the right end lies out of the light
    for y0, y1, x0, x1, tone in ((39, 43, 9, 22, 3), (35, 38, 10, 21, 3), (31, 34, 11, 20, 2), (28, 30, 12, 19, 1)):
        R(a, 9, y0, 22, y1, K(1))
        R(a, x0, y0, x1, y1, K(tone))
        a[y0, x0:x1 - 1] = K(tone + 1)
        a[y0 + 1:y1, x1] = K(tone - 1)
        a[y1, x0:x1 + 1] = K(max(tone - 2, 0))
    R(a, 12, 26, 19, 27, K(0))
    # the threshold, level with the floor, and a foot stone under each side
    R(a, 9, 44, 22, 47, K(4))
    a[44, 9:23] = LW(5)
    a[45, 13:18] = a[46, 15:20] = K(3)  # trodden hollow
    a[47, 9:23] = K(1)
    OB(a, 5, 41, 9, 47, K, 3)
    OB(a, 22, 41, 26, 47, K, 3)
    return a


def mine_stairs_b():
    """Second design: a round shaft in the floor with the head of a ladder standing out of it."""
    a = new(32, 48)
    rows(a, 32, [(12, 19), (10, 21), (9, 22)] + [(8, 23)] * 10 + [(9, 22), (10, 21), (12, 19)], K, 3)
    rows(a, 34, [(13, 18), (11, 20)] + [(10, 21)] * 8 + [(11, 20), (13, 18)], lambda s: DARK, 0)
    for x in (12, 18):
        R(a, x - 1, 14, x + 1, 43, O)
        a[15:43, x] = SD(5)
    for y in (19, 25, 31, 37, 42):
        R(a, 12, y - 1, 18, y + 1, O)
        R(a, 13, y, 17, y, SD(6) if y < 36 else SD(3))
    return a


# ---------------------------------------------------------------- trainer-bench 32x48
CLUB = [".OOOO.", "OSSSSO", "OSTTRO", "OSTTRO", "OSTTRO", "OSTTRO", "OSTTRO", ".OTRO.", ".OTRO.", ".OTRO.", ".OTRO.",
        ".OTRO.", ".OTRO.", ".OYYO.", ".OTRO.", ".OTRO.", ".OYWO.", ".OOO.."]
DAGGER = ["..OO..", ".OfeO.", *[".OfdO."] * 7, "OOOOOO", "OZYYXO", "OOOOOO", ".OLKO.", ".OLKO.", ".OYWO.", ".OOOO."]
WOOD = {"S": SD(6), "T": SD(5), "R": SD(4)}


def put(a, x, y, pic):
    hf.hb.hs.sprite(a, x, y, pic, {**hf.KEY, **WOOD})


def bench_front(a):
    """The stone counter below: the forge's own pale slab on squat blocks."""
    OB(a, 0, 34, 31, 39, K, 3)
    a[35, 1:31] = LW(5)
    blocks(a, 40, [(7, 1, 30, (11, 21))], 2)
    a[47, 1:31] = O


def trainer_bench():
    """The three weapons to choose from on a dark board, the box of lost things on the counter under them."""
    a = new(32, 48)
    OB(a, 1, 6, 30, 35, SD, 2)
    R(a, 2, 7, 29, 8, SD(4))
    draw(a, 3, 10, hf.SWORD)
    put(a, 12, 10, CLUB)
    put(a, 22, 10, DAGGER)
    bench_front(a)
    # lost things: a small open crate with a boot and a strap
    OB(a, 17, 31, 28, 38, SD, 4)
    a[34, 18:28] = SD(2)
    draw(a, 18, 26, ["OOOO......", "O76O......", "O65O.OOOO.", "O654OCBBAO", "O654OBOOBO"])
    return a


def trainer_bench_b():
    """Second design: a buckler on the wall, a tub of practice swords standing on the counter."""
    a = new(32, 48)
    egg(a, 9, 18, 8, 8, SD, 4)
    egg(a, 9, 18, 3, 3, GD, 3)
    for x, y in ((18, 9), (22, 6), (26, 10)):
        put(a, x - 1, y, [".OO.", "OZXO", "O54O", "O54O", "OYYO", "OedO"] + ["OedO"] * 12)
    OB(a, 16, 23, 30, 36, SD, 4)
    R(a, 17, 27, 29, 28, SI(2))
    bench_front(a)
    return a


# ---------------------------------------------------------------- ore-cart 16x32
def lumps(a):
    """The load: raw iron and copper lumps, one gold."""
    for x, y, rx, ry, col, mid in ((8, 7, 4, 4, SI, 2), (3, 11, 3, 4, AM, 2), (12, 11, 3, 4, WO, 2), (7, 12, 4, 4, SI, 3),
                                   (11, 14, 3, 3, GD, 2), (4, 15, 3, 3, WO, 2)):
        egg(a, x, y, rx, ry, col, mid)


def cart_wheels(a):
    for x0 in (2, 10):  # two iron wheels end on, down on the rails
        R(a, x0, 26, x0 + 3, 31, O)
        R(a, x0 + 1, 27, x0 + 2, 30, SI(2))
        a[27, x0 + 1:x0 + 3] = SI(4)


def ore_cart():
    """The ore bin: a riveted iron tub of ore, end on, at the head of the rails."""
    a = new(16, 32)
    lumps(a)
    cart_wheels(a)
    body = [(0, 15)] * 3 + [(1, 14)] * 6 + [(2, 13)] * 3
    for j, (x0, x1) in enumerate(body):
        y = 15 + j
        a[y, x0:x1 + 1] = SI(2)
        a[y, x0 + 1:x0 + 3] = SI(3)
        a[y, x1 - 2:x1] = SI(1)
        a[y, x0] = a[y, x1] = O
    a[15] = O
    a[16, 1:15] = SI(5)
    a[17, 1:15] = SI(3)
    a[18, 1:15] = O
    for x in (3, 7, 8, 12):
        a[20, x] = SI(5)
        a[24, x] = SI(4)
    a[27, 2:14] = O
    R(a, 6, 26, 9, 29, O)  # the coupling, plain iron: in brass it read as a nose under two rivets
    R(a, 7, 27, 8, 28, SI(3))
    a[20, 7:9] = SI(2)
    return a


def ore_cart_b():
    """Second design: an oak tub with iron bands."""
    a = new(16, 32)
    lumps(a)
    cart_wheels(a)
    OB(a, 0, 15, 15, 27, SD, 4)
    for x in (5, 10):
        a[17:27, x] = SD(2)
    for y in (16, 23):
        R(a, 1, y, 14, y + 1, SI(3))
        a[y + 1, 1:15] = SI(1)
        for x in (3, 12):
            a[y, x] = SI(5)
    R(a, 6, 26, 9, 29, O)
    R(a, 7, 27, 8, 28, SI(3))
    return a


# ---------------------------------------------------------------- slayer-board 16x32
def slayer_board():
    """Maren's list: a long parchment on an oak board, a creature and its tally per line, her red seal."""
    a = new(16, 32)
    OB(a, 1, 5, 14, 30, SD, 4)
    a[6, 2:14] = SD(6)
    R(a, 2, 8, 13, 27, SD(2))
    R(a, 3, 8, 12, 26, CR(3))
    R(a, 3, 8, 11, 9, CR(4))
    a[26, 3:13] = CR(2)
    a[8, 7:9] = GD(3)
    for y, n in ((11, 4), (16, 3), (21, 2)):
        draw(a, 4, y, [".OO.", "OOOO", "O.O."] if y != 16 else ["O..O", "OOOO", ".OO."])
        for k in range(n):
            a[y:y + 3, 9 + k] = CR(0) if k % 2 == 0 else a[y:y + 3, 9 + k]
    draw(a, 9, 24, [".LL.", "LKJJ", "KJJI", ".II."])
    return a


def slayer_board_b():
    """Second design: a slate in a stone frame, chalk tallies."""
    a = new(16, 32)
    OB(a, 0, 6, 15, 29, K, 3)
    R(a, 2, 8, 13, 27, O)
    R(a, 3, 9, 12, 26, SI(1))
    for y in (11, 16, 21):
        for x in (4, 6, 8, 10):
            a[y:y + 3, x] = LW(5)
        a[y + 1, 3:12] = LW(4)
    return a


# ---------------------------------------------------------------- practice-dummy 16x32
def practice_dummy():
    """A stuffed sack on a post: a tied head, straw out of both arms and under the belt, a red ring to aim at.
    It keeps to columns 2 to 15, clear of the stairs beside it."""
    a = new(16, 32)
    timber(a, 7, 22, 10, 29, 3)
    OB(a, 3, 27, 14, 31, K, 3)
    R(a, 3, 10, 14, 14, O)  # the arms, one sack sleeve over the crossbar
    draw(a, 2, 10, ["OO", "ZY", "YX", "ZY", "OO"])
    draw(a, 14, 10, ["OO", "YZ", "XY", "YX", "OO"])
    OB(a, 4, 9, 13, 22, CR, 2)
    R(a, 5, 11, 5, 20, CR(3))
    R(a, 11, 11, 12, 20, CR(1))
    draw(a, 6, 12, [".KKKK.", "K....K", "K.KK.K", "K.KK.K", "K....K", ".KKKK."])
    R(a, 4, 19, 13, 19, SD(3))  # the belt
    draw(a, 3, 21, ["OZYZZYZYXO", "OYZYXZYXYO", ".OXOZYOXO."])
    rows(a, 1, [(7, 10), (6, 11), (5, 12), (5, 12), (5, 12), (5, 12), (6, 11), (7, 10)], CR, 2)
    R(a, 6, 9, 11, 9, GD(2))  # the cord at the neck
    a[3:7, 9] = CR(1)  # the sack's seam
    return a


def practice_dummy_b():
    """Second design: a bare striking post wound with rope, a shield on its arm."""
    a = new(16, 32)
    OB(a, 2, 27, 13, 31, K, 3)
    timber(a, 5, 1, 10, 28, 4)
    for y in range(6, 20, 2):
        R(a, 5, y, 10, y, CR(3))
        R(a, 5, y + 1, 10, y + 1, CR(1))
    R(a, 0, 9, 15, 12, O)
    R(a, 1, 10, 14, 10, SD(6))
    R(a, 1, 11, 14, 11, SD(3))
    return a


# ---------------------------------------------------------------- pick-peg 16x32
def pick_peg():
    """A miner's pick hung by its head on two iron pegs."""
    a = new(16, 32)
    m = {}
    for y in range(12, 29):
        m[7, y], m[8, y] = SD(6) if y % 7 else SD(4), SD(4)
    for x, y in ((4, 13), (4, 12), (5, 11), (6, 10), (7, 10), (8, 10), (9, 10), (10, 11), (11, 12), (11, 13)):
        m[x, y] = SI(5) if x < 8 else SI(4)
        m[x, y + 1] = SI(3) if x < 10 else SI(2)
    hf.lay(a, m)
    R(a, 6, 9, 9, 13, O)
    R(a, 7, 10, 8, 12, SI(3))
    a[10, 7] = SI(5)
    return a


# ---------------------------------------------------------------- rail-run 32x80
def track(a, centre, y0, y1, ties):
    """Two iron rails either side of a centre line x(y), on worn sleepers laid square to it."""
    def at(v):
        return math.floor(v + .5)

    for y, dx in ties:
        for i in range(-8, 8):
            x, yy = at(centre(y) + i), y + at(dx * i / 7)
            end = i in (-8, 7)
            a[yy - 2, x] = O if end else SD(5)
            a[yy - 1, x] = a[yy, x] = O if end else SD(4)
            a[yy + 1, x] = O
    for y in range(y0, y1 + 1):
        for off in (-5, 3):
            x = at(centre(y) + off)
            a[y, x:x + 3] = SI(5), SI(3), O


def bend(y):
    """The line's middle: up from the door in column 6, over to column 7 before the cart."""
    t = min(1, max(0, (y - 8) / 44))
    return 24 - 16 * (t * t * (3 - 2 * t))


def rail_run():
    a = new(32, 80)
    # rows 64 to 79 are the threshold: no sleepers there, the rails are let into its stone
    track(a, bend, 0, 79, [(3, 0), (11, 1), (19, 2), (27, 3), (35, 3), (43, 2), (51, 1), (59, 0)])
    return a


def side_sill():
    """The worn step in the side doorway to Maren's room: one flat slab the depth of the wall."""
    a = new(16, 16)
    R(a, 0, 0, 15, 15, WO(4))
    a[0] = a[15] = K(1)
    a[1, 0:15] = LW(4)
    a[1:15, 0] = LW(4)
    a[14, 1:16] = a[1:15, 15] = WO(3)
    # trodden along the middle, a chip off the lower corner
    for x, y, n in ((3, 6, 6), (2, 7, 11), (4, 8, 10), (8, 9, 4)):
        a[y, x:x + n] = WO(3)
    a[13, 2:5] = a[12, 2:4] = WO(3)
    return a


def mended(spans):
    """Two slabs of the floor made one: the joint between them, and the lit edge under it, painted over in the
    floor's own tone. It ends on joints the `rough` blocks already have, so nothing new is laid on the floor."""
    a = new(32, 16)
    for y, x0, x1 in spans:
        a[y, x0:x1 + 1] = WO(3)
    return a


def slab_a():
    """At 40, 80: the upper right arm of the crossing the four blocks share."""
    return mended([(5, 7, 7), (6, 5, 7), (7, 3, 7), (8, 4, 7), (9, 5, 6)])


def slab_b():
    """At 120, 80: the lower left arm of the same crossing, two blocks on."""
    return mended([(11, 13, 14), (12, 11, 14), (13, 7, 14), (14, 4, 14), (15, 1, 9)])


# ---------------------------------------------------------------- beam-lantern 16x32
def beam_lantern():
    """A miner's lantern on a short chain, hung from the beam beside the stairs."""
    a = new(16, 32)
    for y in range(0, 7):
        a[y, 8] = SI(4) if y % 3 else SI(1)
        a[y, 7] = a[y, 9] = O
    draw(a, 4, 6, ["...OOO...", "..OXYXO..", ".OXYYXWO.", "OOOOOOOOO", ".OZZZYYO.", ".OZZZZYO.", ".OZZZZYO.", ".OYZZYYO.",
                   "OOOOOOOOO", "OXYYXXXWO", ".OOOOOOO."])
    a[10:14, 8] = LW(5)
    return a


PIECES = {"prop-set": prop_set, "mine-lift": mine_lift, "mine-stairs": mine_stairs, "trainer-bench": trainer_bench,
          "ore-cart": ore_cart, "slayer-board": slayer_board, "practice-dummy": practice_dummy, "pick-peg": pick_peg,
          "rail-run": rail_run, "side-sill": side_sill, "floor-slab-a": slab_a, "floor-slab-b": slab_b,
          "beam-lantern": beam_lantern}
DROPPED = {"mine-lift-b": mine_lift_b, "mine-stairs-b": mine_stairs_b, "trainer-bench-b": trainer_bench_b,
           "ore-cart-b": ore_cart_b, "slayer-board-b": slayer_board_b, "practice-dummy-b": practice_dummy_b}
NAMES = list(PIECES)


def main():
    args = sys.argv[1:]
    if args[:1] == ["--designs"]:
        for n, f in {**PIECES, **DROPPED}.items():
            px.write_indexed(f(), os.path.join(args[1], n + ".png"))
        return
    for n in args or NAMES:
        px.write_indexed(PIECES[n](), os.path.join(HERE, n + ".png"))
        print("wrote", n + ".png")


if __name__ == "__main__":
    main()

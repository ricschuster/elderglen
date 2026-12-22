"""N1a (note 142): the fisher's signature pieces (hut and loft), seed (structure pass).

    python3 art-source/interiors/brimmer/seed_fisher.py            # first seed; refuses once PNGs exist
    python3 art-source/interiors/brimmer/seed_fisher.py --force    # reseed the PNGs not shape passed

The style of the P3a seeds (`seed_signature.py`): oak `H` ramp, the set's `O` outline, lit top and left
edges, light from the top left; iron is the `silver` ramp. A piece stands on its block's lower rows.
The shape pass (N1b, `hand_fisher.py`) redrew all seven, so they are in `SHAPED` and never redrawn here.

    hut   fish-counter 64x32 (the approved counter front with a slab and the scales), rod-rack 32x32,
          fish-tank 32x32, loft-ladder 32x48 (on the top wall, up to a hatch), net-post 16x32,
          creel-stack 16x32
    loft  sea-chest 32x32

`export.py` packs these (`FISHER`).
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


sg = _load("bsig_n1a", "seed_signature.py")
bs, px, I, O, H = sg.bs, sg.px, sg.I, sg.O, sg.H
obox, legs, ell, new, S, ST, CL = sg.obox, sg.legs, sg.ell, sg.new, sg.S, sg.ST, sg.CL


def R(ramp):
    return lambda s: I(ramp, min(s, 7))


W, AZ, LN, TH, LF, GD, FR = (R(n) for n in ("water", "azure", "linen", "thatch", "leaf", "gold", "fruit"))


def fish(a, x, y, ramp=S, mid=3, n=10):
    """A fish lying head left, `n` px long, its middle row at y."""
    ell(a, x + n // 2 - 1, y, n // 2 - 1, 2, ramp, mid)
    a[y - 2:y + 3, x + n - 1] = O  # the tail fin
    a[y - 1:y + 2, x + n - 2] = ramp(mid)
    a[y, x + n - 2] = ramp(mid - 1)
    a[y - 1, x + 2] = O  # the eye


def fish_counter():
    t = bs.load()
    a = np.hstack([t[n] for n in ("counter-left", "counter-mid", "counter-mid", "counter-right")]).copy()
    scales = t["counter-scales"]
    diff = (scales[:14] != t["counter-mid"][:14]) & (scales[:14] != 0)
    a[:14, 46:62][diff] = scales[:14][diff]
    obox(a, 3, 5, 42, 15, 2, ramp=CL)  # the pale stone slab
    for x in (6, 30):  # green leaves under the catch
        a[12:14, x:x + 8] = LF(3)
        a[12, x + 1:x + 6] = LF(4)
    fish(a, 6, 9, ramp=AZ, mid=2, n=14)
    fish(a, 24, 9, ramp=AZ, mid=2, n=14)
    fish(a, 16, 13, ramp=FR, mid=3, n=11)
    return a


def rod_rack():
    a = new(32, 32)
    obox(a, 1, 27, 30, 31, 3)  # the foot plank
    for x in (2, 27):  # uprights
        obox(a, x, 9, x + 2, 28, 3)
    for i, (x, top) in enumerate(((7, 0), (13, 3), (19, 1), (24, 5))):
        a[top:28, x] = O
        a[top + 1:27, x + 1] = H(5 if i % 2 else 4)
        a[top:28, x + 2] = O
        a[20:27, x + 1] = LN(1)  # the cork grip
        ell(a, x + 1, 20, 2, 2, S, 3)  # the reel
        a[top + 1:11, x + 3] = S(2)  # the line
    obox(a, 2, 11, 29, 14, 4)  # the rail that holds them
    for x in (8, 14, 20, 25):
        a[12:14, x] = O
    return a


def fish_tank():
    a = new(32, 32)
    obox(a, 2, 25, 29, 28, 3)  # the stand
    legs(a, (4, 25), 28, 31)
    a[10:25, 2:30] = O
    a[11:24, 3:29] = W(4)
    a[11, 3:29] = AZ(4)  # the surface
    a[12, 3:29] = W(5)
    a[13:23, 4] = AZ(3)  # glint on the glass
    for x, h in ((7, 8), (10, 5), (24, 7)):  # weed
        for y in range(22 - h, 22):
            a[y, x + (y % 3 == 0)] = LF(4)
            a[y, x + 1 + (y % 3 == 0)] = LF(3)
    a[22:24, 3:29] = ST(3)  # gravel
    a[22, 3:29:3] = ST(4)
    fish(a, 11, 16, ramp=GD, mid=3, n=9)
    fish(a, 19, 20, ramp=FR, mid=3, n=7)
    obox(a, 1, 8, 30, 11, 3)  # the wooden rim
    return a


def loft_ladder():
    a = new(32, 48)
    obox(a, 2, 0, 29, 15, 3)  # the hatch frame in the ceiling
    a[3:13, 5:27] = O
    a[3:6, 6:26] = I("soil", 1)  # the dim loft above: a rafter
    a[6, 6:26] = H(1)
    for y in range(5, 48):
        spread = (y - 5) // 20
        for x0 in (8 - spread, 21 + spread):  # the two rails
            a[y, x0 - 1] = O
            a[y, x0] = H(5)
            a[y, x0 + 1] = H(3)
            a[y, x0 + 2] = O
    for y in range(10, 46, 7):  # rungs
        spread = (y - 5) // 20
        x0, x1 = 10 - spread, 20 + spread
        a[y - 1, x0:x1 + 1] = O
        a[y, x0:x1 + 1] = H(6)
        a[y + 1, x0:x1 + 1] = H(3)
        a[y + 2, x0:x1 + 1] = O
    a[47, 4:12] = O
    a[47, 21:29] = O
    return a


def net_post():
    a = new(16, 32)
    obox(a, 1, 28, 14, 31, 3)  # the foot
    obox(a, 6, 1, 9, 29, 3)  # the post
    obox(a, 0, 3, 15, 6, 4)  # the cross arm
    for y in range(7, 28):  # the net, gathered toward the foot
        half = 7 - max(y - 18, 0) // 3
        for x in range(8 - half, 8 + half):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                a[y, x] = LN(3 if x < 8 else 2)
        a[y, 8 - half] = LN(1)
        a[y, 7 + half] = LN(1)
    for x, y, r in ((2, 9, FR), (12, 9, CL), (5, 17, CL), (11, 19, FR), (7, 25, FR)):  # floats
        ell(a, x + 1, y, 2, 2, r, 3)
    return a


def creel(a, cx, y0, y1, half):
    """A round wicker basket: a bellied body, a woven face and a pale rim."""
    for y in range(y0, y1 + 1):
        h = half - (1 if y in (y0, y1) or y > y1 - 3 else 0)
        x0, x1 = cx - h, cx + h - 1
        a[y, x0:x1 + 1] = TH(5)
        a[y, x0 + 1:x0 + 3] = TH(6)
        a[y, x1 - 2:x1] = TH(4)
        if (y - y0) % 3 == 0:
            a[y, x0 + 1:x1] = TH(3)
        else:
            a[y, x0 + 2 + ((y - y0) // 3 % 2) * 2:x1:4] = TH(3)
        a[y, x0] = a[y, x1] = O
    a[y1, cx - half + 2:cx + half - 2] = O
    a[y0 - 1, cx - half + 1:cx + half - 1] = O
    a[y0:y0 + 2, cx - half + 1:cx + half - 1] = TH(7)
    a[y0 + 2, cx - half + 1:cx + half - 1] = O


def creel_stack():
    a = new(16, 32)
    creel(a, 8, 19, 31, 8)
    creel(a, 8, 9, 18, 6)
    tail = ("OO.....OO", "OLO...OMO", ".OLO.OMO.", "..OLOMO..", "...OMO...", "...OMO...", "...OMO...")
    for dy, row in enumerate(tail):  # a forked fish tail sticking out of the top one
        for dx, ch in enumerate(row):
            if ch != ".":
                a[2 + dy, 4 + dx] = {"O": O, "L": AZ(4), "M": AZ(2)}[ch]
    return a


def sea_chest():
    a = new(32, 32)
    obox(a, 2, 11, 29, 20, 4)  # the lid
    a[11, 2:4] = 0
    a[11, 28:30] = 0
    a[12, 3] = O
    a[12, 28] = O
    obox(a, 1, 19, 30, 30, 3)  # the body
    a[24, 3:29] = H(2)
    for x in (6, 23):  # iron bands
        a[12:30, x:x + 3] = S(2)
        a[12:30, x] = S(4)
    obox(a, 13, 18, 18, 23, 2, ramp=GD)  # the lock
    a[21, 15:17] = O
    for x0 in (0, 29):  # rope handles
        a[22:28, x0:x0 + 3] = O
        a[23:27, x0 + 1] = LN(3)
    a[31, 3:7] = O
    a[31, 25:29] = O
    return a


PIECES = {"fish-counter": fish_counter, "rod-rack": rod_rack, "fish-tank": fish_tank,
          "loft-ladder": loft_ladder, "net-post": net_post, "creel-stack": creel_stack, "sea-chest": sea_chest}
NAMES = list(PIECES)
SHAPED = set(NAMES)  # N1b: redrawn by `hand_fisher.py`; the PNGs are the source now


def load():
    """The pieces as drawn: every fisher PNG in this folder, by name."""
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    there = [n for n in NAMES if os.path.exists(os.path.join(HERE, n + ".png"))]
    if "--force" not in sys.argv:
        todo = {n: fn for n, fn in PIECES.items() if n not in there}
        if not todo:
            sys.exit("seed_fisher.py: %d PNGs already exist and are the source now (use --force to reseed)"
                     % len(there))
    else:
        todo = {n: fn for n, fn in PIECES.items() if n not in SHAPED}
    for n, fn in todo.items():
        px.write_indexed(fn(), os.path.join(HERE, n + ".png"))
    print(f"wrote {len(todo)} fisher pictures to {os.path.relpath(HERE, bs.ROOT)}")


if __name__ == "__main__":
    main()

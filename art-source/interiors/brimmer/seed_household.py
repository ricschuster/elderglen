"""H2 (note 136): the Brimmer household built-ins the core furniture set lacks, seed (structure pass).

    python3 art-source/interiors/brimmer/seed_household.py            # first seed; refuses once PNGs exist
    python3 art-source/interiors/brimmer/seed_household.py --force    # reseed the household PNGs

The home (burrow) rooms of the eight Brimmer maps stand these with the approved Brimmer furniture
(`art-source/furniture/brimmer/`, untouched): the same oak `H` ramp, the set's `O` outline, lit top and
left edges, light from the top left, rounded homely shapes. Each is sized to the fixture block it
stands on (`src/content/interior-rooms.json` `builtins`): the block's width (or a run of cells of a
16 px piece), height the block's rows plus up to one cell of overhang. The H3 shape pass follows, so
nothing here is polished.

After the H3 shape pass the household PNGs (`SHAPED`, all 14) are the source: this script never
rewrites them, not even with `--force`.

    pantry-shelf-0/1/2  16x32  jars, sacks, crocks (a run: one per cell, never two alike side by side)
    sun-shelf           16x32  seed trays and a pressed flower frame (retired burrow sunroom)
    bookcase-0/1        16x48  living room bookcase run, books of every colour
    dresser             32x48  kitchen dresser: plates and cups over cupboard doors
    drawers             32x32  chest of drawers with a jug on top
    toy-crate           32x32  a child's crate of toys
    guest-cabinet       32x48  the inn's guest cabinet (a small wardrobe)
    potting-bench-0/1   32x32  potting bench, pots and seedlings (gardener's shed)
    garden-shed         32x48  a small garden shed front (gardener)
    sun-display         32x32  glazed display: pressed flowers, seed trays (retired burrow)

`export.py` packs these (`HOUSEHOLD_SEED`); existing PNGs in this folder are never touched.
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


bt = _load("btrades_h2", "seed_trades.py")
bs = bt.bs
px, I, O, H, K = bs.px, bs.I, bs.O, bs.H, bs.K
fill, obox, legs, disc = bt.fill, bt.obox, bt.legs, bt.disc
PALETTE = [lambda s: I("cloth", min(s, 5)), lambda s: I("azure", min(s, 4)), lambda s: I("sage", min(s, 4)),
           lambda s: I("fruit", min(s, 4)), lambda s: I("wool", min(s, 5)), lambda s: I("gold", min(s, 4))]


def cabinet(a, x0, y0, x1, y1, mid=3):
    """An oak case with a cornice and a plinth."""
    obox(a, x0, y0, x1, y1, mid)
    a[y0 + 1:y0 + 3, x0 + 1:x1] = H(5)
    a[y0 + 3, x0 + 1:x1] = H(2)
    a[y1 - 2:y1, x0 + 1:x1] = H(2)
    a[y1 - 2, x0 + 1:x1] = H(3)


def shelf_line(a, x0, x1, y):
    a[y, x0:x1 + 1] = H(5)
    a[y + 1, x0:x1 + 1] = O


def jars(a, x0, x1, y, rng):
    x = x0
    while x + 3 <= x1:
        h = int(rng.integers(5, 8))
        col = PALETTE[int(rng.integers(0, 6))]
        a[y - h:y, x:x + 4] = O
        a[y - h + 1:y, x + 1:x + 3] = col(3)
        a[y - h + 1:y, x + 1] = I("glass", 3)
        a[y - h, x + 1:x + 3] = I("gold", 3)
        x += 5


def sacks(a, x0, x1, y, rng):
    x = x0
    while x + 5 <= x1:
        h = int(rng.integers(6, 9))
        a[y - h:y, x:x + 6] = O
        a[y - h + 2:y - 1, x + 1:x + 5] = I("thatch", 4)
        a[y - h + 2:y - 1, x + 1] = I("thatch", 5)
        a[y - h + 1, x + 2:x + 4] = I("thatch", 3)
        a[y - h + 2, x + 1:x + 5] = I("cloth", 2)  # the tie
        x += 7


def crocks(a, x0, x1, y, rng):
    x = x0
    while x + 5 <= x1:
        h = int(rng.integers(5, 8))
        a[y - h:y, x:x + 6] = O
        a[y - h + 1:y - 1, x + 1:x + 5] = I("roof", 3)
        a[y - h + 1:y - 1, x + 1] = I("roof", 4)
        a[y - h + 1, x + 1:x + 5] = I("cream", 3)
        x += 7


def pantry_shelf(v):
    rng = np.random.default_rng(100 + v)
    a = np.zeros((32, 16), np.uint8)
    cabinet(a, 0, 1, 15, 31)
    for y in (13, 22):
        shelf_line(a, 1, 14, y)
    for y in (13, 22, 29):
        (jars, sacks, crocks)[(v + y // 9) % 3](a, 2, 13, y, rng)
    return a


def sun_shelf():
    rng = np.random.default_rng(110)
    a = np.zeros((32, 16), np.uint8)
    cabinet(a, 0, 1, 15, 31)
    # a pressed flower frame on top
    obox(a, 3, 4, 12, 11, 3)
    a[6:10, 5:11] = I("cream", 4)
    a[7:9, 7:9] = I("fruit", 3)
    a[9, 8] = I("sage", 3)
    shelf_line(a, 1, 14, 17)
    shelf_line(a, 1, 14, 26)
    for y in (17, 26):  # seed trays: soil with sprouts
        a[y - 4:y, 2:14] = O
        a[y - 3:y - 1, 3:13] = K(1) if False else I("dirt", 3)
        for x in range(4, 13, 3):
            a[y - 4, x] = I("sage", 3)
            a[y - 5, x] = I("sage", 4)
    return a


def bookcase(v):
    rng = np.random.default_rng(120 + v)
    a = np.zeros((48, 16), np.uint8)
    cabinet(a, 0, 1, 15, 47)
    for y in (16, 31):
        shelf_line(a, 1, 14, y)
    for y in (16, 31, 45):
        x = 2
        while x <= 12:
            w = int(rng.integers(2, 4))
            h = int(rng.integers(8, 13))
            col = PALETTE[int(rng.integers(0, 6))]
            a[y - h:y, x:x + w] = O
            a[y - h + 1:y, x + 1:x + w] = col(3)
            a[y - h + 1:y, x + 1] = col(4)
            x += w
    return a


def dresser():
    rng = np.random.default_rng(130)
    a = np.zeros((48, 32), np.uint8)
    cabinet(a, 0, 1, 31, 47)
    a[4:6, 2:30] = H(6)
    # open shelves with plates and cups
    for y in (14, 25):
        shelf_line(a, 1, 30, y)
        a[y - 8:y, 2:30] = H(1)
        for x in range(4, 28, 6):
            a[y - 7:y, x:x + 4] = O
            a[y - 6:y - 1, x + 1:x + 3] = I("cream", 4)
            a[y - 6:y - 1, x + 1] = I("cream", 4)
        for x in (3, 27):
            a[y - 3:y, x:x + 2] = I("azure", 3)
    # cupboard doors below
    for x0 in (2, 17):
        obox(a, x0, 28, x0 + 12, 43, 3)
        a[31:41, x0 + 3:x0 + 10] = H(2)
        a[32:40, x0 + 4:x0 + 9] = H(4)
        a[35:37, x0 + 10] = I("gold", 3)
    return a


def drawers():
    a = np.zeros((32, 32), np.uint8)
    cabinet(a, 0, 11, 31, 31)
    a[12:15, 1:31] = H(6)
    for y in (16, 22):
        obox(a, 3, y, 28, y + 5, 3)
        a[y + 2:y + 4, 14:18] = I("gold", 3)
    # a jug and a folded cloth on top
    a[3:12, 5:11] = O
    a[4:11, 6:10] = I("azure", 3)
    a[4:11, 6] = I("azure", 4)
    a[3:5, 7:9] = I("azure", 2)
    a[7:10, 10:12] = O
    a[7:10, 11] = I("azure", 3)
    a[9:12, 18:28] = O
    a[10:11, 19:27] = I("cream", 4)
    a[11, 19:27] = I("cream", 2)
    return a


def toy_crate():
    rng = np.random.default_rng(140)
    a = np.zeros((32, 32), np.uint8)
    # toys heaped over the rim
    for i, (x, col) in enumerate(((4, 0), (11, 3), (18, 2), (24, 5))):
        c = PALETTE[col]
        a[5:11, x:x + 5] = O
        a[6:10, x + 1:x + 4] = c(3)
        a[6:10, x + 1] = c(5)
    disc(a, 15, 7, 4, lambda s: I("cloth", s), 3)
    a[2:8, 25:27] = H(4)  # a wooden horse's neck and head
    a[2, 25:29] = H(4)
    obox(a, 0, 11, 31, 31, 3)
    a[12:14, 1:31] = H(6)
    a[19, 1:31] = H(2)
    a[25, 1:31] = H(2)
    a[15:18, 14:18] = O  # a rope handle
    a[16, 15:17] = H(5)
    a[28:31, 1:31] = H(2)
    return a


def guest_cabinet():
    a = np.zeros((48, 32), np.uint8)
    cabinet(a, 0, 1, 31, 47)
    a[4:6, 2:30] = H(6)
    for x0 in (3, 17):
        obox(a, x0, 9, x0 + 11, 41, 3)
        a[12:22, x0 + 3:x0 + 9] = H(2)
        a[13:21, x0 + 4:x0 + 8] = H(4)
        a[24:38, x0 + 3:x0 + 9] = H(2)
        a[25:37, x0 + 4:x0 + 8] = H(4)
    a[22:25, 14:18] = O
    a[23, 15:17] = I("gold", 3)
    a[24:27, 14:16] = I("gold", 3)
    return a


def potting_bench(v):
    rng = np.random.default_rng(150 + v)
    a = np.zeros((32, 32), np.uint8)
    obox(a, 0, 14, 31, 19, 4)
    a[19, 1:31] = H(6)
    a[20:23, 1:31] = H(3)
    a[23, 1:31] = O
    legs(a, (2, 27), 23, 30)
    a[26, 5:27] = H(2)
    x = 3
    while x < 28:
        h = int(rng.integers(5, 8))
        a[14 - h:14, x:x + 6] = O
        a[14 - h + 1:14, x + 1:x + 5] = I("roof", 3)
        a[14 - h + 1:14, x + 1] = I("roof", 4)
        a[14 - h + 1, x + 1:x + 5] = I("roof", 5)
        if (x // 8 + v) % 2:
            for dx in (2, 3):
                a[14 - h - 3:14 - h, x + dx] = I("sage", 3)
            a[14 - h - 4, x + 2] = I("sage", 4)
        x += 8
    a[26:30, 9:15] = O  # a bag of compost on the lower shelf
    a[27:30, 10:14] = I("thatch", 3)
    return a


def garden_shed():
    rng = np.random.default_rng(160)
    a = np.zeros((48, 32), np.uint8)
    # a pitched roof of terracotta tiles, then plank walls and a door
    for i in range(10):
        a[i + 1, 8 - i:24 + i] = O if i else O
    for y in range(2, 11):
        a[y, 9 - (y - 1):23 + (y - 1)] = I("roof", 3 if y % 3 else 2)
    a[2:11, 10] = I("roof", 4)
    a[11, 0:32] = O
    a[12, 1:31] = H(5)
    a[13:46, 0:32] = O
    a[13:45, 1:31] = H(3)
    for x in range(5, 30, 5):
        a[13:45, x] = H(2)
    a[13:45, 1] = H(4)
    obox(a, 9, 20, 22, 45, 3)
    a[22:44, 11:21] = H(2)
    a[22:44, 11] = H(3)
    a[32:35, 19] = I("gold", 3)
    a[46:48, 0:32] = O
    for tx, t in ((3, 0), (26, 1)):  # a hanging tool
        a[16:30, tx] = H(5)
        a[28:31, tx - 1:tx + 2] = I("silver", 3) if t else H(5)
    return a


def sun_display():
    rng = np.random.default_rng(170)
    a = np.zeros((32, 32), np.uint8)
    cabinet(a, 0, 1, 31, 31)
    a[4:6, 2:30] = H(6)
    a[7:26, 3:29] = O
    a[8:25, 4:28] = I("glass", 2)
    for x in (5, 12, 19):  # pressed flowers in frames
        obox(a, x, 9, x + 6, 16, 3)
        a[11:15, x + 2:x + 5] = I("cream", 4)
        a[12:14, x + 3] = I("fruit", 3) if x != 12 else I("azure", 3)
    shelf_line(a, 4, 27, 18)
    for x in (6, 17):  # seed trays
        a[18 - 4:18, x:x + 9] = O
        a[18 - 3:18 - 1, x + 1:x + 8] = I("dirt", 3)
        a[18 - 4, x + 2] = I("sage", 3)
        a[18 - 4, x + 5] = I("sage", 3)
    a[20:24, 7:14] = I("cream", 3)  # seed packets
    a[20:24, 15:22] = I("gold", 3)
    return a


PIECES = {
    "pantry-shelf-0": lambda: pantry_shelf(0), "pantry-shelf-1": lambda: pantry_shelf(1),
    "pantry-shelf-2": lambda: pantry_shelf(2), "sun-shelf": sun_shelf,
    "bookcase-0": lambda: bookcase(0), "bookcase-1": lambda: bookcase(1), "dresser": dresser,
    "drawers": drawers, "toy-crate": toy_crate, "guest-cabinet": guest_cabinet,
    "potting-bench-0": lambda: potting_bench(0), "potting-bench-1": lambda: potting_bench(1),
    "garden-shed": garden_shed, "sun-display": sun_display,
}
NAMES = list(PIECES)
# H3 (note 136): shape passed by hand; the PNGs are the source and are never rewritten
SHAPED = set(NAMES)


def load():
    """The pieces as drawn: every household PNG in this folder, by name."""
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    there = [n for n in NAMES if os.path.exists(os.path.join(HERE, n + ".png"))]
    if there and "--force" not in sys.argv:
        sys.exit("%s: %d PNGs already exist and are the source now (use --force to reseed)"
                 % (os.path.basename(__file__), len(there)))
    todo = {n: fn for n, fn in PIECES.items() if n not in SHAPED}
    for n, fn in todo.items():
        px.write_indexed(fn(), os.path.join(HERE, n + ".png"))
    print(f"wrote {len(todo)} household pictures to {os.path.relpath(HERE, bs.ROOT)} "
          f"({len(SHAPED)} shape passed pieces kept)")


if __name__ == "__main__":
    main()

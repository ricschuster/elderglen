"""Seeds the wild areas' bushes and undergrowth (note 147, package A3a).

    python3 art-source/scenery/scenery-plants-seed.py <folder>
"""
import random
import sys

import numpy as np
from scenery_lib import (bare, blade, c, crown, curve, edge_of, foot, frond, grid, h2, new, outline,
                         over, px, remap, ribbon, save, snow, tufts, wrap_outline)

SEED = 1470


def stems(pic, xs, y, top, ramp="bark"):
    """Short dark stems under a bush."""
    for x in xs:
        for k in range(top):
            pic[y - k, x] = c(ramp, 2 if k % 3 else 1)


def bush(w, h, clumps, seed, name, ramp="leaf", feet=(), **kw):
    """A leafy bush and its winter sibling."""
    clumps = [(x, y + 2, rx, ry) for x, y, rx, ry in clumps]
    leaf, m = crown(w, h, clumps, seed, ramp=ramp, floor=h - 2, **kw)
    pic = new(w, h)
    stems(pic, feet, h - 1, 4)
    over(pic, leaf)
    # the skirt: the lowest leaves sink into their own shade
    for x in range(w):
        col = np.nonzero(leaf[:, x])[0]
        if len(col) > 6:
            for k in (1, 2):
                y = col[-1] - k
                if leaf[y, x] and px.STEP_OF[pic[y, x]] > 2:
                    pic[y, x] = c(ramp, 2 if k == 2 else 1)
    outline(pic)
    tufts(pic, [(w // 2 - w // 3, w // 2 + w // 3)], seed, tall=4)
    return pic, m


def dots(pic, m, n, seed, tones, low=0.2, high=0.85, cells=((0, 0),)):
    """Berries or blossom: n small marks spread over the mask."""
    rng = random.Random(seed)
    h, w = pic.shape
    spots, tries = [], 0
    while len(spots) < n and tries < 4000:
        tries += 1
        x, y = rng.randrange(2, w - 2), rng.randrange(int(h * low), int(h * high))
        if m[y, x] and m[y - 1, x] and m[y + 1, x] and m[y, x - 1] and m[y, x + 1] \
                and all(abs(x - a) + abs(y - b) > 5 for a, b in spots):
            spots.append((x, y))
            for k, (dx, dy) in enumerate(cells):
                pic[y + dy, x + dx] = c(*tones[k % len(tones)])


# ---------------------------------------------------------------- 1. bushes
A = [(16, 9, 9, 7), (8, 15, 7.5, 7), (24, 14, 7.5, 7), (16, 18, 9, 7)]
B = [(20, 9, 9, 7.5), (10, 13, 8, 7), (26, 17, 6, 6), (15, 19, 11, 6)]
C = [(16, 7, 7, 6), (10, 13, 8, 7), (22, 13, 8, 7), (16, 18, 12, 7)]
SA = [(10, 8, 7, 6), (6, 12, 5, 4.5), (14, 12, 5.5, 4.5)]
SB = [(8, 7, 6, 5), (8, 11, 7, 4)]
for name, w, h, cl, sd, feet in (("bush-a", 32, 28, A, 11, (11, 16, 17, 22)),
                                 ("bush-b", 32, 26, B, 23, (12, 18, 21)),
                                 ("bush-small-a", 20, 18, SA, 35, (8, 11)),
                                 ("bush-small-b", 16, 16, SB, 46, (7, 9))):
    pic, m = bush(w, h, cl, SEED + sd, name, feet=feet)
    save(name, pic)
    save(name + "-winter", bare(w, h, m, SEED + sd, 7 if w > 20 else 5))
# The third bush is a holly: evergreen, on the needle ramp, red berries in fall and winter.
pic, m = bush(32, 28, C, SEED + 57, "holly", ramp="needle", feet=(14, 17), base=2.7, hi=6)
save("bush-c", pic)
red = pic.copy()
dots(red, m, 9, 5, [("cloth", 3), ("cloth", 4), ("cloth", 2)], cells=((0, 0), (1, 0), (0, 1)))
save("bush-c-fall", red)
save("bush-c-winter", snow(red, 4, 3, keep=("needle",)))

# The thicket: hawthorn and hazel grown together, low twigs showing.
T = [(16, 10, 10, 8), (32, 9, 10, 7.5), (8, 18, 7.5, 7.5), (41, 17, 6.5, 7.5), (24, 17, 11, 8),
     (14, 23, 9, 6), (34, 23, 10, 6)]
pic, m = bush(48, 32, T, SEED + 71, "thicket", feet=(9, 14, 15, 21, 27, 33, 34, 39),
              holes=((24, 28, 3, 2.4), (9, 28, 2, 2)))
base = pic.copy()
dots(pic, m, 13, 8, [("linen", 4), ("linen", 3), ("linen", 4)], low=0.1, cells=((0, 0), (1, 0), (0, 1)))
save("thicket", base)
save("thicket-spring", pic)
haws = base.copy()
dots(haws, m, 13, 8, [("cloth", 4), ("cloth", 3)], low=0.1, cells=((0, 0), (0, 1)))
save("thicket-fall", haws)
save("thicket-winter", bare(48, 32, m, SEED + 72, 10))

# The bramble: a low mound of leaves with arching canes that root again beside it.
BR = [(12, 12, 7, 5.5), (20, 11, 8, 6), (9, 17, 7, 5), (24, 17, 6, 5), (16, 17, 9, 6)]
CANES = [((10, 20), (5, 2), (1, 21)), ((19, 18), (25, -4), (30, 20)), ((14, 16), (11, -3), (4, 12)),
         ((18, 16), (17, -1), (26, 7))]


def canes(pic, ramp, lit, dark, last=4):
    for p in CANES[:last]:
        q, _, t = curve(p)
        for (x, y), k in zip(q, t):
            xi, yi = int(x), int(y)
            if 0 <= xi < pic.shape[1] and 0 <= yi < pic.shape[0]:
                pic[yi, xi] = c(ramp, lit)
                if yi + 1 < pic.shape[0] and pic[yi + 1, xi] == 0:
                    pic[yi + 1, xi] = c(ramp, dark)
        # leaves in pairs along the cane
        if lit == 4:
            for k in range(12, 84, 13):
                x, y = q[k].astype(int)
                for dx, dy, s in ((0, -1, 5), (1, -1, 4), (0, 0, 3), (-1, 0, 3), (1, 0, 2)):
                    if 0 <= x + dx < pic.shape[1] and 0 <= y + dy < pic.shape[0]:
                        pic[y + dy, x + dx] = c("leaf", s)
    return pic


leaf, m = crown(32, 24, BR, SEED + 81, floor=21, kinds="eff")
pic = new(32, 24)
stems(pic, (11, 16, 20), 23, 4)
over(pic, leaf)
outline(pic)
canes(pic, "paint", 4, 1)
tufts(pic, [(5, 10), (18, 25)], 5, tall=4)
save("bramble", foot(pic))
for season, tones, n in (("spring", [("linen", 4), ("linen", 4), ("blossom", 1)], 8),
                         ("summer", [("cloth", 4), ("cloth", 3), ("cloth", 2)], 10),
                         ("fall", [("root", 3), ("root", 1), ("root", 0), ("root", 1)], 12)):
    q = pic.copy()
    dots(q, m, n, 14, tones, low=0.2, cells=((0, 0), (1, 0), (0, 1), (1, 1))[:len(tones)])
    save(f"bramble-{season}", foot(q))
win = bare(32, 24, m, SEED + 83, 8)
low = new(32, 24)
canes(low, "paint", 3, 1, last=2)
for x in range(32):          # snow lies along the canes' backs
    y = np.nonzero(low[:, x])[0]
    if len(y) and 3 < x < 29 and h2(x // 3, 1, 9) > 0.35:
        low[y[0], x] = c("lawn", 7)
over(win, low)
save("bramble-winter", foot(win))


# ---------------------------------------------------------------- 2. undergrowth
def fern(w, h, fronds, up, down):
    """Fronds (tip x, tip y, arch height) from a common crown, the back ones first."""
    pics = {}
    cx, cy = w / 2 - 0.5, h - 2
    half = len(fronds) // 2
    for kind in ("green", "winter"):
        pic = new(w, h)
        for k, (tx, ty, arch) in enumerate(fronds):
            ctl = (cx + (tx - cx) * 0.42, arch)
            if kind == "green":
                frond(pic, ((cx, cy), ctl, (tx, ty)), up, down, (1, 3, 4, 5) if k >= half else (0, 1, 2, 3))
                wrap_outline(pic, c("leaf", 0), "b")
            elif k >= half - 1:  # bracken lies down in winter
                frond(pic, ((cx, cy), (ctl[0], arch * 0.4 + h * 0.5), (tx, min(h - 2, ty * 0.5 + h * 0.5))),
                      up, down * 0.6, (2, 4, 5, 6), "thatch")
        if kind == "winter":
            for x in range(int(w * 0.25), int(w * 0.72)):
                col = np.nonzero(pic[:, x])[0]
                if len(col):
                    for j in range(1 + (h2(x // 3, 2, w) > 0.4)):
                        pic[max(0, col[0] - j), x] = c("lawn", 7)
                    pic[col[0] + 1, x] = c("lawn", 0)
        for x in range(int(cx) - 2, int(cx) + 4):
            pic[h - 2, x] = pic[h - 2, x] or c("leaf", 1)
        tufts(pic, [(int(cx) - w // 6, int(cx) + w // 6)], w, tall=3)
        pics[kind] = foot(pic)
    return pics


for name, w, h, fr, up, down in (
        ("fern-small", 18, 14, [(5, 2, -2), (13, 2, -2), (1, 9, 0), (16, 9, 0)], 1.4, 2.2),
        ("fern-medium", 26, 20, [(12, 1, 6), (5, 4, -5), (20, 4, -5), (1, 13, -2), (24, 13, -2)], 1.8, 3.4),
        ("fern-large", 36, 28, [(17, 1, 8), (9, 3, -4), (26, 3, -4), (2, 11, -7), (33, 11, -7),
                                (4, 23, 4), (31, 23, 4)], 2.2, 4.2)):
    got = fern(w, h, fr, up, down)
    save(name, got["green"])
    save(name + "-winter", got["winter"])


def grass(w, h, clumps, seed, name):
    pic = new(w, h)
    rng = random.Random(seed)
    for cx, half, tall in clumps:
        for k in range(int(half * 3.2)):
            f = rng.uniform(-1, 1)
            hi = int(tall * (1 - 0.35 * abs(f)) * rng.uniform(0.75, 1.0))
            front = k / (half * 3.2)
            tones = [0, 1, 2, 2, 3] if front < 0.4 else [1, 2, 3, 4, 5]
            blade(pic, cx + f * half * 0.55, h - 1 - int((1 - front) * 2), f * half * 1.25, hi,
                  "meadow", tones, width=2)
    save(name, foot(pic))
    dry = remap(pic, {"meadow": ("thatch", [1, 2, 3, 4, 5, 6, 7, 7])})
    dry = snow(dry, 1, seed, least=30)
    tufts(dry, [(int(cx - half), int(cx + half)) for cx, half, _ in clumps], seed, tall=4)
    save(name + "-winter", foot(dry))


grass(32, 20, [(16, 6, 19), (8, 6, 15), (25, 5, 13)], 91, "grass-tuft")

# Foxgloves: bells hang down one side of the spike, pale lips outward.
SPIKE = grid("""
...a...
...a...
..ab...
..apb..
...pa..
..Ppa..
.PpaP..
.pwaPp.
...apPp
.Ppa.wp
PppaP..
pwpaPp.
...apPp
.Ppa.wp
PppaP..
pwpaPpp
...a.wp
...a...
...b...
...b...
...b...
""", {"a": ("leaf", 4), "b": ("leaf", 2), "p": ("root", 3), "P": ("root", 4), "w": ("root", 5)})
LEAVES = grid("""
.......bb........bb.....
..bb..bccb......bccb....
.bccb.bcdb.bb..bcdb..bb.
.bcddbbcddbccb.bcdbbbccb
..bcddbbcdbcdbbcdbbcddb.
...bbcddbcdcdbcdbcddbb..
.bbccbbcddcddcddcdbbccb.
bcddddcbbcdcddcbbcddddcb
.bbbccccccbcbbcccccbbbb.
...bbbbbbbbbbbbbbbbb....
""", {"b": ("leaf", 1), "c": ("leaf", 3), "d": ("leaf", 4)})


def foxglove(kind):
    pic = new(24, 34)
    sp = {"bloom": SPIKE}.get(kind)
    if kind == "bud":
        sp = remap(SPIKE[:, :], {"root": ("root", [1, 2, 2, 2, 3, 4])})[:16]
        sp = np.vstack([sp[:12], SPIKE[-4:]])
    if kind == "seed":
        sp = remap(SPIKE, {"root": ("thatch", [1, 1, 2, 2, 3, 4]), "leaf": ("thatch", 0)})
    for x, y, cut in ((2, 7, 0), (14, 9, 0), (8, 1, 0)):
        s = sp
        over(pic, s, x, y + (21 - s.shape[0]))
        for k in range(y + 21, 32):
            pic[k, x + 3] = c("leaf" if kind != "seed" else "thatch", 2)
    over(pic, LEAVES, 0, 24)
    return tufts(pic, [(5, 18)], 4, tall=3)


save("foxglove-spring", foxglove("bud"))
save("foxglove", foxglove("bloom"))
save("foxglove-fall", foxglove("seed"))

# Bluebells: strap leaves and nodding stems, a patch of them.
BELL = grid("""
.ss..
s..b.
s.bBb
s..b.
s.b..
sbBb.
s.b..
s....
s....
""", {"s": ("leaf", 3), "b": ("azure", 2), "B": ("azure", 3)})
pic = new(32, 18)
rng = random.Random(7)
for k in range(44):
    x = rng.uniform(3, 28)
    lift = int(2.4 * (1 - abs(x - 16) / 14))
    blade(pic, x, 17 - rng.randint(0, 1 + lift), rng.uniform(-3, 3), rng.randint(5, 8), "leaf", [1, 1, 2, 3])
for k, (x, y) in enumerate([(11, 1), (18, 0), (24, 3), (5, 3), (14, 4), (21, 5), (1, 6), (27, 7), (8, 6), (16, 8)]):
    b = BELL if k % 2 == 0 else BELL[:, ::-1]
    if k % 3 == 1:
        b = remap(b, {"azure": ("azure", 1)})
    over(pic, b, x, y)
tufts(pic, [(5, 26)], 8, tall=3)
save("bluebells", foot(pic))

# Dock: broad upright leaves in a fan and rust red seed spikes.
pic = new(26, 26)
RUST = grid("""
..r..
.rR..
.Rrr.
.rRr.
rRrR.
.rRrr
rRrR.
.rRr.
..rR.
.Rr..
""", {"r": ("roof", 2), "R": ("roof", 3)})
for x, y in ((9, 0), (15, 3)):
    over(pic, RUST, x - 2, y)
    for k in range(y + 9, 22):
        pic[k, x] = c("leaf", 1)
for k, (tx, ty, cx, cy, wd) in enumerate(((4, 7, 8, 12, 2.6), (21, 8, 17, 13, 2.6), (12, 8, 13, 16, 2.8),
                                          (1, 15, 6, 14, 2.8), (24, 15, 19, 14, 2.8), (8, 13, 11, 17, 3.0),
                                          (17, 13, 15, 17, 3.0))):
    ribbon(pic, ((13, 24), (cx, cy), (tx, ty)), wd, "leaf", (2, 3, 5) if k < 3 else (2, 4, 5),
           shape=(1.8, 0.5, 0.15), dark=("leaf", 0))
tufts(pic, [(6, 19)], 3, tall=4)
save("dock-leaves", foot(pic))

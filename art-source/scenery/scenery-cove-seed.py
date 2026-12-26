"""Seed for package A4's Lake cove pieces (note 147): willows, lanterns, bench, glint, ivy, lilies,
mooring post and the ferry. Frozen: the PNGs had a hand pass.
`python3 scenery-cove-seed.py <folder>` writes a trial."""
import math
import os
import random

import numpy as np

from scenery_lib import (HERE, blade, c, crown, foot, grid, h2, mossy, new, noise, outline, over, px,
                         save, snow, stone, tufts, wood)
from scenery_shapes import beam, block, dot, line, poly, rect, ripple, rooted

S = {k: c("stone", k) for k in range(5)}
LEAF = {
    "spring": [("leaf", 0), ("leaf", 2), ("leaf", 3), ("leaf", 4), ("leaf", 5), ("leaf", 6), ("leaf", 6)],
    "summer": [("leaf", 0), ("leaf", 1), ("leaf", 2), ("leaf", 3), ("leaf", 4), ("leaf", 5), ("leaf", 6)],
    "fall": [("moss", 0), ("gold", 0), ("gold", 1), ("gold", 1), ("gold", 2), ("thatch", 6), ("gold", 3)],
}


def tress(pic, x0, y0, x1, y1, width, tone, seed, leaf, bare=False):
    """One hanging lock of the willow: threads that leave the crown at (x0, y0), swing out to x1
    and fall to a ragged tip at y1. Lit on its left, dark on its right, one dark rim against what
    is behind it."""
    h, w = pic.shape
    lay = np.zeros((h, w), np.uint8)
    n = max(2, int(width / 2))
    ends = []
    for k in range(n):
        u = (k + 0.5) / n * 2 - 1
        ends.append(y1 - (y1 - y0) * (0.10 * abs(u) + 0.16 * h2(k, 3, seed)))
    for y in range(max(0, int(y0)), min(h, int(y1) + 1)):
        t = (y - y0) / max(1, y1 - y0)
        mid = x0 + (x1 - x0) * (1 - (1 - min(1, t * 1.6)) ** 2)
        half = width / 2 * min(1, 0.45 + 1.5 * t)
        for x in range(int(mid - half), int(mid + half) + 1):
            if not 0 <= x < w:
                continue
            u = (x + 0.5 - mid) / half
            if abs(u) > 1:
                continue
            k = min(n - 1, int((u + 1) / 2 * n))
            left = ends[k] - y
            if left < 0 or (left < 5 and (x + k) % 2):
                continue
            s = tone + 0.8 - 1.4 * (u + 1) / 2 - 0.9 * t + (0.8 if left < 4 else 0)
            q = (y + int(13 * h2(k, 4, seed))) % 13             # long leaves lie along the thread
            s += (0.8, 0.8, 0.8, 0.8, 0.3, 0, 0, 0, 0, -0.4, -0.9, -0.9, -0.3)[q]
            s += 0.5 * (h2(k, 6, seed) - 0.5)
            lay[y, x] = 1 + int(max(0, min(6, round(s))))
    if bare:
        return lay
    m = lay > 0
    rim = np.zeros_like(m)
    rim[:, 1:] |= m[:, :-1]
    rim[:, :-1] |= m[:, 1:]
    rim[1:] |= m[:-1]
    pic[rim & ~m & (pic > 0)] = c(*leaf[1])
    for y, x in zip(*np.nonzero(lay)):
        pic[y, x] = c(*leaf[lay[y, x] - 1])
    return lay


def willow(w, h, parts, dome, back, front, seed, season):
    if season == "winter":                                 # the winter frame has its own boughs
        parts = parts[:2] + parts[4:]
    trunk, part, _ = wood(w, h, parts, seed, fiss=3.2, mid=2.6)
    outline(trunk)
    pic = new(w, h)
    if season == "winter":
        return bare_willow(w, h, trunk, dome, back + front, seed)
    leaf = LEAF[season]
    for k, (x0, y0, x1, y1, wd) in enumerate(back):
        tress(pic, x0, y0, x1, y1, wd, 2.3, seed + 50 + k, leaf)
    over(pic, trunk)
    shade = c("bark", 1)
    top = min(k[1] - k[3] for k in dome)
    hem = max(k[1] + k[3] for k in dome)
    for y in range(int(hem) - 2, int(hem) + 7):            # the crown's shade on the trunk
        for x in range(w):
            if 0 <= y < h and trunk[y, x] and px.STEP_OF[trunk[y, x]] > 1:
                pic[y, x] = shade if y < hem + 3 else c("bark", 2)
    lay, m = crown(w, h, dome, seed, base=2.7 if season == "spring" else 3.1, fall=0.5, kinds="eeff")
    ramp = {c("leaf", k): k for k in range(7)}
    for y, x in zip(*np.nonzero(m)):
        pic[y, x] = c(*leaf[ramp[lay[y, x]]])
    for k, (x0, y0, x1, y1, wd) in enumerate(front):
        tress(pic, x0, y0, x1, y1, wd, 4.4 - 1.0 * (x1 / w) + 0.5 * (h2(k, 1, seed) - 0.5), seed + 90 + k, leaf)
    edge = np.zeros((h, w), bool)
    f = pic > 0
    pad = np.pad(f, 1)
    edge = f & ~(pad[:-2, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:] & pad[2:, 1:-1])
    foliage = {c(*q) for q in leaf}
    for y, x in zip(*np.nonzero(edge)):
        if pic[y, x] in foliage:
            pic[y, x] = c(*leaf[0 if y > top + 3 else 1])
    return tufts(rooted(foot(pic)), [(int(w * 0.24), int(w * 0.4)), (int(w * 0.58), int(w * 0.72))], seed, tall=5)


def bare_willow(w, h, trunk, dome, locks, seed):
    """Winter: the frame, and the whips still hanging, straw gold with rime and beads of snow."""
    pic = new(w, h)
    rng = random.Random(seed)
    cx, cy = dome[0][0], dome[0][1] + dome[0][3]
    whips = []
    for x0, y0, x1, y1, wd in locks:
        for j in range(max(2, int(wd / 3.2))):
            off = (j + 0.5) / max(2, int(wd / 3.2)) - 0.5
            whips.append((x0 + off * wd * 0.6, y0 + 2, x1 + off * wd, y1 - rng.uniform(0, 0.25) * (y1 - y0)))
    whips.sort(key=lambda q: rng.random())
    q = w / 96
    boughs = []
    for tx, ty, r0, bx, by in ((33, 13, 3.4, 47, 46), (64, 11, 3.4, 50, 44), (17, 25, 3.0, 46, 54), (79, 23, 3.0, 51, 52),
                               (48, 7, 2.6, 48, 40)):
        lean = 1 if tx >= 48 else -1
        boughs.append((((bx * q, by * q), ((bx + (tx - bx) * 0.35) * q, (ty + (by - ty) * 0.35) * q),
                        (tx * q, ty * q)), r0 * q ** 0.5, 1.1))
        for out, drop in ((15, 11), (7, 14)):              # and arches over
            boughs.append((((tx * q, (ty + 1) * q), ((tx + lean * out * 0.7) * q, (ty - 3) * q),
                            ((tx + lean * out) * q, (ty + drop) * q)), 1.1, 0.6))
        mx, my = bx + (tx - bx) * 0.45, ty + (by - ty) * 0.36
        boughs.append((((mx * q, my * q), ((mx - lean * 3) * q, (my - 9) * q), ((mx - lean * 7) * q, (my - 14) * q)), 1.5, 0.7))
    limbs, _, _ = wood(w, h, boughs, seed + 3, mid=2.8)
    outline(limbs)
    def hang(sel, tones):
        for k, (x0, y0, x1, y1) in enumerate(whips):
            if k % 2 != sel:
                continue
            n = int(y1 - y0)
            for j in range(n):
                t = j / n
                x = int(x0 + (x1 - x0) * (1 - (1 - min(1, t * 1.6)) ** 2))
                y = int(y0) + j
                tone = tones[0] if t < 0.35 else tones[1] if t < 0.75 else tones[2]
                dot(pic, x, y, c("thatch", tone))
                if (j + 5 * k) % 13 == 0 and t > 0.1:
                    dot(pic, x, y, c("lawn", 7)), dot(pic, x, y + 1, c("lawn", 1))
    hang(0, (3, 4, 4))
    over(pic, trunk)
    over(pic, limbs)
    hang(1, (4, 5, 6))
    out = snow(over(trunk.copy(), limbs), 3, seed, least=3)
    trunk = over(trunk.copy(), limbs)
    for y, x in zip(*np.nonzero(out != trunk)):
        if y < cy + h * 0.35 and pic[y, x] == trunk[y, x] or y > h - 8:
            pic[y, x] = out[y, x]
    return tufts(rooted(foot(pic)), [(int(w * 0.24), int(w * 0.72))], seed, tall=4)


BIG = dict(
    w=96, h=104,
    parts=[(((40, 102), (30, 101), (22, 104)), 3.4, 1.4), (((52, 102), (62, 101), (70, 104)), 3.4, 1.4),
           (((44, 60), (34, 46), (24, 36)), 4.5, 2.4), (((50, 60), (62, 44), (72, 34)), 4.5, 2.4),
           (((46, 102), (40, 80), (50, 62), (48, 34)), 7.5, 4.5, 3.5),
           (((44, 100), (39, 103), (34, 107)), 4, 1.8), (((50, 100), (55, 103), (58, 107)), 4, 1.8)],
    dome=[(48, 20, 29, 17), (25, 28, 17, 13), (71, 28, 17, 13), (36, 15, 16, 11), (60, 14, 17, 11),
          (47, 28, 18, 11)],
    back=[(24, 34, 16, 84, 12), (36, 36, 30, 82, 12), (60, 36, 64, 84, 12), (72, 34, 78, 80, 12)],
    front=[(17, 17, 6, 88, 11), (78, 17, 89, 86, 11), (24, 13, 14, 92, 12), (72, 13, 80, 91, 12),
           (32, 15, 25, 85, 11), (64, 16, 69, 87, 12), (41, 19, 35, 70, 10), (56, 20, 59, 73, 10),
           (48, 24, 47, 56, 9)])
SMALL = dict(
    w=64, h=72,
    parts=[(((30, 70), (24, 70), (18, 72)), 2.4, 1), (((36, 70), (43, 70), (48, 72)), 2.4, 1),
           (((32, 42), (25, 32), (19, 26)), 3, 1.6), (((34, 42), (42, 32), (47, 26)), 3, 1.6),
           (((33, 71), (37, 56), (31, 42), (33, 24)), 4.6, 2.8, 2.4)],
    dome=[(32, 14, 19, 12), (17, 20, 11, 9), (47, 20, 11, 9), (25, 11, 11, 8), (40, 11, 11, 8), (32, 20, 12, 8)],
    back=[(17, 24, 13, 56, 9), (47, 24, 50, 56, 9), (25, 26, 22, 56, 8)],
    front=[(12, 13, 5, 60, 9), (52, 13, 59, 58, 9), (18, 10, 13, 63, 9), (46, 10, 51, 62, 9), (25, 12, 21, 56, 8),
           (40, 13, 43, 58, 9), (32, 16, 31, 42, 8)])
for name, spec, sd in (("willow", BIG, 11), ("willow-small", SMALL, 23)):
    for season in ("summer", "spring", "fall", "winter"):
        save(name + ("" if season == "summer" else "-" + season), willow(**spec, seed=sd, season=season))


# ---------------------------------------------------------------- the cove's lantern post
def cove_lantern(lit):
    """A bent bough on a round stone foot, the lantern a bud of glass under a leaf shaped hood."""
    g = {"b": ("bark", 0), "2": ("bark", 2), "3": ("bark", 3), "4": ("bark", 4), "5": ("bark", 5),
         "k": ("water", 0), "K": ("shoal", 1), "L": ("shoal", 4), "s": ("stone", 0), "S": ("stone", 3),
         "T": ("stone", 4), "u": ("stone", 2), "l": ("leaf", 1), "m": ("leaf", 3)}
    g.update({"a": ("amber", 3), "g": ("gold", 3), "w": ("gold", 4), "o": ("amber", 2)} if lit else
             {"a": ("shoal", 1), "g": ("shoal", 2), "w": ("shoal", 4), "o": ("shoal", 0)})
    return grid("""
...bbbbbb.......
..b455543bb.....
.b45333224bb....
.b43bbbbb243b...
b453b...bb23b...
b442b....b22b...
b432b.....bb....
b433b.....kk....
b443b....kKKk...
b433b...kKLKKk..
.b43b..kKLKKKKk.
.b433b.kkkkkkkk.
.bl33b..kagak...
.bm43b.kagggak..
..bl33bkgwwgok..
..bm43bkgwwgok..
..b433bkagggak..
..b443b.kagak...
..b433b..kkk....
..b4332b..k.....
...b432b..k.....
...b432b........
...b433b........
...b433b........
...b443b........
...b432b........
...b432b........
...b433b........
...b433b........
...b443b........
...b432b........
...b432b........
..b4332b........
..b4432b........
.sssbbsss.......
sTTSSSSuus......
sTSSSSSuus......
sSSSSuuuus......
.suuuuuss.......
..ssssss........
""", g)


for nm, lit in (("cove-lantern", False), ("cove-lantern-lit", True)):
    p = cove_lantern(lit)
    save(nm, p)
    save(nm + "-winter", snow(p, 2, 3, least=3, where=lambda x, y: y < 14 or y > 33))


# ---------------------------------------------------------------- stone bench, glint, mooring post
def stone_bench(kind):
    pic = new(48, 24)
    block(pic, 5, 11, 10, 13, 1, 3, tone=3), block(pic, 33, 11, 10, 13, 1, 4, tone=3)
    rect(pic, 0, 4, 48, 11, S[0])
    rect(pic, 1, 5, 46, 5, S[4])
    rect(pic, 1, 9, 46, 1, S[3])
    rect(pic, 1, 10, 46, 4, S[3])
    rect(pic, 1, 13, 46, 1, S[2]), rect(pic, 43, 10, 4, 4, S[2])
    rect(pic, 15, 15, 18, 2, S[0])
    for x, y in ((0, 4), (47, 4), (0, 14), (47, 14), (47, 5)):
        dot(pic, x, y, 0)
    for x, y in ((12, 6), (13, 6), (27, 8), (28, 8), (36, 6), (7, 8)):
        dot(pic, x, y, S[3])
    line(pic, 30, 5, 28, 9, S[2]), line(pic, 28, 10, 29, 13, S[1])
    for k in range(5):                                     # a worn wave carved along the edge
        x = 6 + 8 * k
        if abs(x - 28) > 3:
            for dx, dy in ((0, 1), (1, 0), (2, 0), (3, 1), (4, 1)):
                dot(pic, x + dx, 11 + dy, S[1])
    for x, ln in ((1, 4), (2, 5), (3, 3), (4, 2), (41, 2), (42, 3), (43, 2)):   # moss hangs over
        for j in range(ln):
            dot(pic, x, 5 + j, mossy(kind, 4 if j == 0 else 3 if j < ln - 1 else 1))
    if kind == "winter":
        pic = snow(pic, 5, 4, where=lambda x, y: y < 8)
    return tufts(pic, [(1, 4), (16, 19), (30, 32), (43, 46)], 8, tall=4)


for k, end in (("green", ""), ("fall", "-fall"), ("winter", "-winter")):
    save("stone-bench" + end, stone_bench(k))


def glint(frame, snowy):
    pic = new(24, 18)
    for k, (x, y, rx, ry) in enumerate(((7, 12, 5.5, 4.5), (17, 12, 5.5, 4.4), (12, 8, 5.5, 4.5), (12, 14.5, 4.5, 3))):
        stone(pic, x, y, rx, ry, 700 + k)
    outline(pic)
    rect(pic, 10, 11, 4, 2, S[0])                          # the gap something lies in
    rect(pic, 11, 11, 2, 1, c("gold", 1 if frame == 0 else 3))
    if snowy:
        pic = snow(pic, 2, 6, least=4)
    if frame:
        for d in range(1, 1 + 2 * frame):
            t = c("gold", 4 if d < 2 * frame - 1 else 3)
            for x, y in ((12 + d, 11), (12 - d, 11), (12, 11 + d), (12, 11 - d)):
                dot(pic, x, y, t if d <= frame + 1 else c("gold", 2))
        dot(pic, 12, 11, c("linen", 4))
    return pic


for f in range(3):
    save(f"glint-stones-{f}", glint(f, False))
    save(f"glint-stones-{f}-winter", glint(f, True))

p = new(16, 24)
beam(p, (7.5, 1), (7.5, 22), (5, 4, 3, 2, 1), ramp="siding", grain=3)
rect(p, 5, 1, 5, 2, c("siding", 6))
for y in (8, 10, 12):
    for x in range(4, 11):
        dot(p, x, y, c("cream", 3 if x < 7 else 2)), dot(p, x, y + 1, c("cream", 1))
for x, y in ((11, 9), (12, 10), (12, 11), (12, 12), (12, 13), (11, 14), (11, 15), (11, 16)):
    dot(p, x, y, c("cream", 3)), dot(p, x + 1, y, c("cream", 0))
rect(p, 4, 20, 8, 2, c("water", 1))
q = p.copy()
ripple(p, 2, 13, 22), rect(p, 4, 23, 7, 1, c("water", 5))
save("mooring-post", p)
q = snow(q, 2, 3, where=lambda x, y: y < 4, least=2)
ripple(q, 2, 13, 22, True), rect(q, 4, 23, 7, 1, c("water", 5))
save("mooring-post-winter", q)


# ---------------------------------------------------------------- ivy for the cliff faces
def ivy(w, h, vines, seed, season):
    """Vines hung over a lip: a full mat at the top, runners below, lobed leaves lit on top."""
    pic = new(w, h)
    rng = random.Random(seed)
    leaves = []
    for x0, ln, sway in vines:
        x = x0
        for y in range(ln):
            x = x0 + sway * math.sin(y / 7 + x0)
            dot(pic, int(x), y, c("bark", 1 if season != "winter" else 2))
            if y % 3 == 0:
                leaves.append((x + (2 if (y // 3) % 2 else -2), y + rng.uniform(-0.5, 0.5), y / h))
    for x in range(1, w - 1, 3):                           # the mat over the lip
        for y in (1, 4, 7 + int(3 * rng.random())):
            leaves.append((x + rng.uniform(-1, 1), y, 0.0 if y < 3 else 0.3))
    if season == "winter":
        for x, y, t in leaves:
            if rng.random() < 0.35:
                dot(pic, int(x), int(y), c("leaf", 2)), dot(pic, int(x) + 1, int(y), c("leaf", 3))
            elif rng.random() < 0.35:
                rect(pic, int(x) - 1, int(y), 3, 1, c("lawn", 7)), rect(pic, int(x), int(y) + 1, 2, 1, c("lawn", 1))
        return pic
    leaves.sort(key=lambda q: -q[1])
    for x, y, t in leaves:
        k = 5 if t < 0.12 else 4 if rng.random() < 0.6 else 3
        for dx, dy, s in ((-1, 1, k - 1), (0, 1, k), (1, 1, k - 1), (2, 1, 1), (0, 0, k), (1, 0, k - 1), (0, 2, k - 2),
                          (1, 2, 1), (-1, 2, 1)):
            dot(pic, int(x) + dx, int(y) + dy, c("leaf", max(1, s)))
    return pic


for nm, w, h, vines, sd in (("ivy-a", 24, 48, [(5, 34, 1.2), (11, 46, 1.5), (17, 26, 1.0), (20, 38, 1.0)], 3),
                            ("ivy-b", 20, 30, [(5, 20, 1.0), (10, 28, 1.2), (15, 16, 0.8)], 4)):
    for season in ("summer", "winter"):
        save(nm + ("-winter" if season == "winter" else ""), ivy(w, h, vines, sd, season))


# ---------------------------------------------------------------- water lilies in flower
PAD = [px.read_indexed(os.path.join(HERE, "..", "objects", f"lily-{k}.png")) for k in "abc"]
G = {"w": ("linen", 4), "v": ("linen", 3), "p": ("blossom", 1), "P": ("blossom", 0), "y": ("gold", 3), "l": ("leaf", 1)}
OPEN = grid("""
...w...
.w.w.w.
wpwwwpw
vwwyywv
.vpyypv
..vvvv.
""", G)
BUD = grid(".w.\nwwp\nvpP\n.l.\n", G)


def lilies(w, h, pads, blooms):
    pic = new(w, h)
    for k, x, y in pads:
        over(pic, PAD[k], x, y)
    for k, x, y in blooms:
        over(pic, OPEN if k else BUD, x, y)
    return pic


for nm, w, h, pads, blooms in (
        ("water-lilies-a", 48, 26, [(0, 4, 3), (0, 25, 1), (1, 16, 8), (0, 32, 9), (1, 2, 14), (0, 18, 16), (2, 40, 19), (2, 14, 0)],
         [(1, 17, 5), (1, 34, 7), (0, 6, 10)]),
        ("water-lilies-b", 30, 18, [(0, 2, 2), (1, 15, 1), (0, 14, 8), (2, 5, 12)], [(1, 9, 3), (0, 19, 7)])):
    save(nm, lilies(w, h, pads, blooms))
    save(nm + "-fall", lilies(w, h, pads, []))


# ---------------------------------------------------------------- the ferry
def ferry(ruined, snowy):
    """A broad river boat lying along the dock, bow to the right: near side in lapped strakes,
    the far gunwale and the thwarts seen from above."""
    w, h = 72, 42
    pic = new(w, h)
    sid = lambda t: c("siding", t)  # noqa: E731
    near = lambda x: 20.99 - 9.5 * abs((x - 35) / 35) ** 3.2 - (1.5 if x > 60 else 0)      # noqa: E731
    far = lambda x: 10.99 - 5 * abs((x - 35) / 35) ** 3.2 - (1 if x > 60 else 0)            # noqa: E731
    keel = lambda x: 34.99 - 15 * abs((x - 35) / 34.5) ** 4.5                               # noqa: E731
    for x in range(1, 70):
        n, f, k = int(near(x)), int(far(x)), int(keel(x))
        for y in range(f, n):                              # inside: far wall, floor boards
            t = 2 if y < f + 4 else 1 if y < f + 5 else 3 if (y - f) % 3 else 2
            pic[y, x] = sid(t)
        for y in range(n, k + 1):                          # the near side, four strakes
            d = (y - n) / max(1, k - n) * 4
            j = (y - n) % 4
            t = (5, 4, 4, 2)[j] - (1 if d > 2.6 else 0) - (1 if x > 58 or x < 6 else 0)
            pic[y, x] = sid(max(1, t))
        pic[f, x], pic[f + 1, x] = sid(6), sid(3)
        pic[n - 1, x], pic[n, x], pic[n + 1, x] = sid(6), sid(5), sid(1)
        dot(pic, x, f - 1, sid(0)), dot(pic, x, n - 2, sid(0)), dot(pic, x, k + 1, sid(0))
    for x in range(8, 64, 9):                              # butt joints and nails
        y = int(near(x)) + 2 + 4 * ((x // 9) % 3)
        if y + 3 < keel(x):
            rect(pic, x, y, 1, 3, sid(1)), dot(pic, x + 2, y + 1, sid(1)), dot(pic, x - 2, y + 1, sid(1))
    for x in (17, 34, 50):                                 # thwarts
        f, n = int(far(x)), int(near(x))
        rect(pic, x - 1, f + 2, 7, n - f - 3, sid(0))
        rect(pic, x, f + 2, 5, n - f - 4, sid(5)), rect(pic, x, f + 2, 1, n - f - 4, sid(6)), rect(pic, x + 4, f + 2, 1, n - f - 4, sid(3))
    beam(pic, (69, 1), (68, 21), (5, 4, 2))                # stem and stern posts
    beam(pic, (1.5, 3), (2.5, 21), (5, 4, 2))
    band = c("azure", 2), c("azure", 1)
    if not ruined:
        for x in range(4, 67):                             # a painted band under the gunwale
            n = int(near(x))
            dot(pic, x, n + 2, band[0] if x < 58 else band[1]), dot(pic, x, n + 3, band[1])
        beam(pic, (8, 8), (58, 14), (6, 4), rim=True)      # the pole and the oar laid inside
        g = {"k": ("water", 0), "K": ("shoal", 3), "a": ("gold", 2), "w": ("gold", 3), "o": ("amber", 2)}
        beam(pic, (62, 1), (62, 11), (5, 3))
        over(pic, grid("..k..\n.kKk.\nkKKKk\nkowak\nkowak\nkKKKk\n.kkk.\n", g), 60, 0)
        rect(pic, 24, 11, 7, 6, c("cream", 0)), rect(pic, 25, 12, 5, 4, c("cream", 2)), rect(pic, 26, 13, 3, 2, c("cream", 1)), rect(pic, 25, 12, 4, 1, c("cream", 3))
    else:
        hole = [(23, 22), (31, 21), (36, 24), (34, 30), (27, 31), (22, 28)]
        poly(pic, hole, sid(0))
        rect(pic, 26, 24, 2, 7, sid(2)), rect(pic, 31, 23, 2, 7, sid(2))      # the ribs show
        for x, y in ((22, 24), (23, 25), (35, 26), (36, 25), (29, 21), (30, 22), (24, 30), (33, 30)):
            dot(pic, x, y, sid(6))
        poly(pic, [(48, 18), (54, 16), (56, 21), (51, 23)], sid(0))
        for x in range(8, 64):                             # water stands in her
            f, n = int(far(x)), int(near(x))
            for y in range(f + 6, n - 2):
                if pic[y, x] != sid(0):
                    pic[y, x] = c("water", 3 if (x + y) % 9 > 1 else 5)
        for x0, ln in ((6, 7), (13, 4), (44, 6), (60, 5)):  # weed on the side
            for x in range(x0, x0 + ln):
                y0 = int(near(x)) + 1
                for j in range(2 + int(5 * h2(x, 1, 6))):
                    dot(pic, x, y0 + j, mossy("winter" if snowy else "green", 4 if j == 0 else 3 if j < 3 else 1))
        beam(pic, (36, 6), (55, 12), (4, 2), rim=True)
        for x in range(44, 52):
            pic[int(near(x)) - 2:int(near(x)) + 2, x] = sid(0) if x % 3 else sid(3)
    if snowy:
        pic = snow(pic, 2, 5, least=2, where=lambda x, y: y < 22)
    out = new(w, h)
    dy = 3 if ruined else 0                                # the ruin has settled by the stern
    for x in range(w):
        s = dy + (int(round((x - 35) * -0.05)) if ruined else 0)
        for y in range(h):
            if pic[y, x] and 0 <= y + s < h:
                out[y + s, x] = pic[y, x]
    for x in range(3, 68):                                 # the water takes her foot
        y = int(keel(x)) - 1 + (2 if ruined else 0)
        y = min(y, 36)
        for yy in range(min(y, 35), h):
            out[yy, x] = 0 if yy > 35 else out[yy, x]
    foot_ = [np.nonzero(out[:, x])[0] for x in range(w)]
    for x in range(w):
        if len(foot_[x]) and foot_[x][-1] > 24:
            y = foot_[x][-1]
            dot(out, x, y, c("water", 1))
            if h2(x // 4, 2, 3) > 0.2:
                dot(out, x, y + 1, c("water", 7 if h2(x // 3, 3, 3) > 0.6 else 6))
            if h2(x // 5, 4, 3) > 0.55:
                dot(out, x, y + 3, c("water", 5))
    return out


for r in (False, True):
    for s_ in (False, True):
        save(("ferry-ruined" if r else "ferry") + ("-winter" if s_ else ""), ferry(r, s_))

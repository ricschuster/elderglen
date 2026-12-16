"""V6d2 (note 136, V6): the hand draw round on the kingdom stone set, edited into the PNGs in place.
Run once (the PNGs are the source afterwards). Flags are redrawn as one warm grey family with
hand placed marks; faces are calmed (seeded specks, streaks and the stray glyph marks removed) and
get a few hand placed chips and cracks; the notice walls are composed by hand; the slate and the
orders board carry no letters; the sacks are undyed sacking; the pale crates differ; the runner's
seeded flecks are gone.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6d1 as d1  # noqa: E402

h, ks, px = d1.h, d1.ks, d1.px
K, Wo, Sd, Au, Cl, Cr, Th, Bk, O1, I = h.K, ks.Wo, h.Sd, h.Au, h.Cl, h.Cr, h.Th, h.Bk, h.O1, h.I
load, save, put = d1.load, d1.save, h.put


def pts(a, v, coords):
    for x, y in coords:
        put(a, y, x, v)


# ------------------------------------------------------------------ flags

LAY = ks.LAYOUTS
# per flag: explicit marks, all tile coordinates (x, y)
CRACKS = {  # (x, y, dy steps going right): 1 px, short, K2 on the K3 body
    "a": [(6, 14, [0, 0, 1, 0, 0, 1]), (36, 30, [0, 1, 0, 0])],
    "b": [(27, 7, [0, 0, 1, 0, 0]), (4, 27, [0, 1, 0, 1, 0])],
    "c": [(3, 10, [0, 0, 1, 0, 1]), (22, 38, [0, 0, 0, 1])],
    "d": [(6, 40, [0, 0, 1, 0, 0, 1]), (38, 6, [0, 1, 0, 0])],
}
CHIPS = {  # a nibbled slab corner: joint tone shows through
    "a": [(30, 0), (32, 46), (0, 31)],
    "b": [(16, 16), (46, 14)],
    "c": [(46, 32), (0, 24), (16, 0)],
    "d": [(28, 0), (46, 46)],
}
LIT = {"a": [(10, 22), (22, 8), (40, 38), (12, 41)], "b": [(8, 28), (30, 10), (36, 38), (6, 8)],
       "c": [(24, 14), (8, 40), (40, 40), (28, 24)], "d": [(14, 8), (12, 30), (40, 26), (38, 44)]}
DARK = {"a": [(18, 20), (44, 30), (26, 42)], "b": [(12, 6), (36, 28), (30, 44)],
        "c": [(10, 18), (26, 34), (44, 20)], "d": [(20, 24), (22, 8), (40, 6)]}
TAN = {  # a faint wear tint, cream 2 on a few pixels in two slabs
    "a": [(12, 18), (13, 18), (12, 19), (14, 19), (13, 20), (38, 10), (39, 10), (40, 11), (38, 12)],
    "b": [(30, 22), (31, 22), (32, 23), (30, 24), (31, 24), (6, 42), (7, 42), (8, 43)],
    "c": [(7, 10), (8, 10), (7, 11), (9, 11), (40, 38), (41, 38), (41, 39), (42, 39)],
    "d": [(14, 36), (15, 36), (14, 37), (16, 37), (38, 22), (39, 22), (39, 23)],
}
DARKER = {"b": 3, "d": 3}  # the one slightly darker slab, by index in its layout


def flag(n, seed_):
    layout = LAY["abcd".index(n)]
    rng = np.random.default_rng(seed_)
    a = np.zeros((48, 48), np.uint8)
    for x0, y0, w, hh in layout:
        a[y0:y0 + hh, x0:x0 + w] = K(3)
    for i, (x0, y0, w, hh) in enumerate(layout):
        for x in range(x0, x0 + w - 1):  # a ragged lit arris on the top and left
            if (x * 5 + y0) % 7 < 5:
                a[y0, x] = K(4)
        for y in range(y0, y0 + hh - 1):
            if (y * 3 + x0) % 7 < 5:
                a[y, x0] = K(4)
        if DARKER.get(n) == i:  # one slightly darker slab: short runs of the next step down
            for y in range(y0 + 2, y0 + hh - 2):
                for x in range(x0 + 2, x0 + w - 3):
                    if rng.random() < 0.055:
                        a[y, x:x + 2] = K(2)
    for x0, y0, w, hh in layout:  # joints right and bottom, a slight wobble
        wob = 0
        for y in range(y0, y0 + hh):
            wob = max(-1, min(1, wob + int(rng.integers(-1, 2)))) if rng.random() < 0.2 else wob
            a[y, x0 + w - 1 + (wob if x0 + w < 48 else 0)] = K(2)
        wob = 0
        for x in range(x0, x0 + w):
            wob = max(-1, min(1, wob + int(rng.integers(-1, 2)))) if rng.random() < 0.2 else wob
            a[y0 + hh - 1 + (wob if y0 + hh < 48 else 0), x] = K(2)
    for cx, cy in CHIPS[n]:  # chipped corners
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            put(a, cy + dy, cx + dx, K(2))
        put(a, cy + 2, cx + 1, K(4))
    for x, y, steps in CRACKS[n]:
        for s in steps:
            y += s
            put(a, y, x, K(2))
            x += 1
    pts(a, K(4), LIT[n])
    pts(a, K(2), DARK[n])
    pts(a, Cr(2), TAN[n])
    return a


def flags():
    for i, n in enumerate("abcd"):
        save("flag-" + n, flag(n, 100 + i))
    a = flag("a", 70)[:16, :16].copy()  # the threshold
    a[0:3] = K(4)
    a[3] = K(2)
    save("doorway", a)
    blk = flag("b", 71)[:16, :16]
    save("passage", np.vectorize(ks.step_down)(blk).astype(np.uint8))
    r = load("rug-runner")  # the seeded flecks in the field go
    for y in range(7, 25):
        for x in range(8, 88):
            if r[y, x] == Bk(3):
                r[y, x] = r[y, x - 8] if x >= 16 and r[y, x - 8] in (133, 134) else r[y, x + 8]
    save("rug-runner", r)


# ------------------------------------------------------------------ faces

JOINT_ROWS = (23, 24, 35, 36, 45, 46, 47)


def calm(a):
    """Remove the seeded dark specks, streaks and pits (every K1 run shorter than 7 rows that is not on a
    bed joint), the source of the stray glyph looking marks; the vertical joints and bed joints stay."""
    out = a.copy()
    m = (a == K(1))
    m[:14] = False
    for r in JOINT_ROWS:
        if r < a.shape[0]:
            m[r] = False
    lab, n = d1.label(m)
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if ys.max() - ys.min() < 7:
            for y, x in zip(ys, xs):
                v = K(3)
                for dx in (-1, 1, -2, 2, -3, 3, -4, 4):
                    if 0 <= x + dx < a.shape[1] and a[y, x + dx] != K(1) and a[y, x + dx] != 0:
                        v = a[y, x + dx]
                        break
                out[y, x] = v
    return out


def chip(a, x, y):
    for dx, dy in ((0, 0), (1, 0), (0, 1)):
        put(a, y + dy, x + dx, K(1))
    put(a, y + 1, x + 1, K(2))
    put(a, y + 2, x + 1, K(4))


def crack_v(a, x, y, dxs):
    for d in dxs:
        put(a, y, x, K(2))
        y += 1
        x += d


def faces():
    for n in ("face-plain-0", "face-plain-1", "face-plain-2", "face-window", "face-arch-l", "face-arch-m",
              "face-arch-r", "door-rooms"):
        save(n, calm(load(n)))
    a = load("face-plain-0")
    chip(a, 11, 15)
    crack_v(a, 4, 26, [0, 1, 0, 0, 1])
    save("face-plain-0", a)
    a = load("face-plain-1")
    chip(a, 2, 38)
    crack_v(a, 10, 27, [0, 0, 1, 0, 0])
    save("face-plain-1", a)
    a = load("face-plain-2")
    chip(a, 9, 26)
    crack_v(a, 5, 38, [0, 1, 0, 0, 1])
    save("face-plain-2", a)
    a = load("face-window")
    chip(a, 13, 38)
    save("face-window", a)
    a = load("face-arch-l")
    chip(a, 2, 15)
    crack_v(a, 5, 29, [0, 0, 1, 0, 0])
    save("face-arch-l", a)
    a = load("face-arch-r")
    chip(a, 10, 27)
    crack_v(a, 13, 16, [0, 1, 0, 0, 1])
    save("face-arch-r", a)
    a = load("face-arch-m")
    crack_v(a, 8, 17, [0, 0, 1, 0])
    save("face-arch-m", a)
    a = load("door-rooms")
    chip(a, 2, 16)
    chip(a, 27, 19)
    save("door-rooms", a)


# ------------------------------------------------------------------ notice walls

# (x, y, w, h, tone, kind): a few large notices and small ones overlapping, drawn in order
WALL = [(3, 4, 12, 15, Cr(4), "text"), (14, 6, 11, 13, I("linen", 3), "head"), (9, 15, 6, 8, Th(4), "text"),
        (28, 4, 6, 7, Cr(3), "text"), (31, 10, 10, 15, Cr(4), "head"), (39, 4, 6, 6, I("linen", 4), "blank"),
        (22, 19, 6, 6, Cr(3), "text"), (6, 22, 5, 5, I("linen", 3), "blank")]
SIDE = [(2, 4, 11, 14, Cr(4), "head"), (7, 16, 7, 8, I("linen", 3), "text"), (2, 21, 5, 6, Cr(3), "text")]


def notice(w, sheets):
    a = d1.stone_base(w, 7 if w == 48 else 8)
    a = calm(np.vstack([np.zeros((14, w), np.uint8), a]))[14:].copy()
    a[:, 0] = K(1)
    a[:, w - 1] = K(1)
    a[31, :] = K(1)
    rng = np.random.default_rng(3)
    for x0, y0, sw, sh, tone, kind in sheets:
        a[y0 + 1:y0 + sh + 1, x0 + 1:x0 + sw + 1] = np.where(a[y0 + 1:y0 + sh + 1, x0 + 1:x0 + sw + 1] != 0, K(1),
                                                              0)
        h.sheet(a, x0, y0, sw, sh, tone, kind, rng)
    return a


# ------------------------------------------------------------------ slate, orders, sacks, crates

MARKS = {  # seven chalk marks, 3 by 5, each its own shape
    0: ["...", ".#.", "##.", ".#.", "..."],  # a dot and a stroke
    1: ["#.#", "#.#", "#.#", "#.#", "..."],  # a tally pair
    2: ["#.#", ".#.", "#.#", "...", "..."],  # a cross
    3: ["###", "#.#", "#.#", "###", "..."],  # a ring (the market day)
    4: ["..#", ".#.", "#..", "...", "..."],  # a slash
    5: [".#.", "#.#", ".#.", "#.#", "..."],  # a wave
    6: [".#.", "###", ".#.", "...", "..."],  # a plus
}


def trader():
    a = load("display-trader")
    a[3:13, 3:29] = K(1)
    a[3, 2:30] = K(2)
    a[3:13, 2] = K(2)
    for i, rows in MARKS.items():
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c == "#":
                    put(a, 4 + y, 4 + i * 4 + x, Cr(4) if i != 3 else Au(4))
    a[10, 3:29] = Cr(1)
    a[10:12, 14:19] = Au(3)  # the market day underlined in gold
    a[11, 14:19] = Au(2)
    save("display-trader", a)


def orders():
    a = load("board-orders")
    a[4:9, 4:20] = Sd(2)
    a[3, 3:21] = Sd(4)
    key = [(10, 8), (11, 7), (12, 6), (13, 5), (14, 4)]
    quill = [(14, 8), (13, 7), (12, 6), (11, 5), (10, 4)]
    pts(a, Au(2), key)
    pts(a, Cr(3), quill)
    pts(a, Au(4), [(14, 4), (15, 4), (15, 5), (10, 8), (9, 8)])  # key bow and teeth
    pts(a, Cr(4), [(10, 4), (9, 4), (9, 5), (11, 4)])  # the feather
    pts(a, Au(2), [(6, 6), (18, 6)])
    pts(a, Au(2), [(10, 9)])
    save("board-orders", a)


def sacks_crates():
    b = load("crates-b")
    sub = b[14:32, 0:22]
    b[14:32, 0:22] = d1.remap(sub, {d1.Sv(2): Wo(2), d1.Sv(3): Wo(3), d1.Sv(4): Wo(4)})
    for x in (6, 16):  # tied necks: a cord
        pass
    save("crates-b", b)
    a = load("crates-a")  # the second pale crate: other joints, a knot, a patched plank
    body = Sd(5)
    a[13:21, 19:28] = np.where(a[13:21, 19:28] == Sd(4), body, a[13:21, 19:28])
    for y, x0, x1 in ((15, 19, 28), (19, 19, 28)):
        a[y, x0:x1] = np.where(a[y, x0:x1] == body, Sd(4), a[y, x0:x1])
    pts(a, Sd(2), [(21, 17), (22, 17), (21, 16)])
    pts(a, Sd(6), [(25, 14), (26, 14), (24, 18), (25, 18)])
    save("crates-a", a)


def dusk_note():
    pass


def main():
    flags()
    faces()
    save("notice-wall", notice(48, WALL))
    save("notice-side", notice(16, SIDE))
    trader()
    orders()
    sacks_crates()
    px.write_indexed(ks.sheet(ks.load()), os.path.join(HERE, "set-sheet.png"))
    print("V6d2 hand edits written")


if __name__ == "__main__":
    main()

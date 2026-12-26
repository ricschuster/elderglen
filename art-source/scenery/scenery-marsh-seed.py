"""Seed for package A5's marsh: tall reed beds, mud banks, the leaning alder, the wattle weir, eel
traps and kingcups (note 147). Frozen: the PNGs had a hand pass.
`python3 scenery-marsh-seed.py <folder>` writes a trial."""
import math
import random

import numpy as np

from scenery_lib import (blade, c, crown, foot, grid, h2, mossy, new, noise, outline, over, remap, save,
                         snow, tufts, wood)
from scenery_shapes import dot, rect

HEAD = grid(".s.\n.s.\n000\n0A1\n0A1\n0B1\n0B1\n0B1\n000\n.s.", {
    "s": ("meadow", 1), "0": ("bark", 0), "A": ("bark", 4), "B": ("bark", 3), "1": ("bark", 2)})
PLUME = grid("...p.\n..pq.\n..qp.\n.pqr.\n.qpr.\npqqr.\n.qrr.\n..r..", {
    "p": ("thatch", 6), "q": ("thatch", 5), "r": ("thatch", 3)})
THIN = grid("..p.\n.pq.\n.qp.\npqr.\n.qr.\n.r..", {"p": ("thatch", 5), "q": ("thatch", 4), "r": ("thatch", 2)})
DRY = {"meadow": ("thatch", [2, 3, 4, 5, 5, 6, 7, 7])}


def water_line(pic, x0, x1, y, win, seed):
    for x in range(x0, x1 + 1):
        if 0 <= x < pic.shape[1] and h2(x // 3, 1, seed) > 0.25:
            dot(pic, x, y, c("water", 7 if win else 6))


# ---------------------------------------------------------------- 1. tall reeds
def bed(name, w, h, seed, stems, head, thin=None, skew=1.0):
    """A stand of reeds taller than the player's shoulder: a dark back row, then two rows in the
    light with their heads at uneven heights, leaves crossing, short leaves and water at the foot.
    The stand is deepest in its middle, so its foot is a curve."""
    rng = random.Random(seed)
    pic, tips = new(w, h), []
    for row, (tone, share, up) in enumerate((([0, 0, 1, 1, 2], 0.9, 6), ([0, 1, 1, 2, 3], 1.0, 3), ([1, 1, 2, 3, 4], 0.7, 0))):
        n = int(stems * share)
        for k in range(n):
            f = (k + rng.uniform(0.1, 0.9)) / n * 2 - 1
            base = h - 2 - up - int(5 * abs(f) ** 2)
            x = w / 2 + f * w * 0.41
            tall = (h - 10) * (0.72 + 0.28 * math.cos(f * 1.4 + 0.5 * math.sin(seed))) * rng.uniform(0.74, 1.0)
            lean = f * w * 0.07 + rng.uniform(-1.5, 2.5) * skew
            blade(pic, x, base, lean, int(tall), "meadow", tone, width=2 if row else 1, bend=1.5)
            for j in range(2):                             # its leaves, bent away from the stem
                at = rng.uniform(0.25, 0.7)
                side = rng.choice((-1, 1))
                bx, by = x + lean * at ** 1.5, base - tall * at
                blade(pic, bx, int(by), side * rng.uniform(3, 6), int(tall * 0.28), "meadow", tone[1:], bend=1.3)
            if row and k % 2 == (row % 2) or row == 0 and k % 3 == 0:
                hd = thin if row == 0 and thin is not None else head
                tips.append((row, int(round(x + lean)), int(base - tall)))
                over(pic, hd[:, ::-1] if lean < 0 and head is PLUME else hd, int(round(x + lean)) - hd.shape[1] // 2, int(base - tall) - 4)
    for k in range(int(stems * 0.8)):                      # short leaves in front
        f = rng.uniform(-1, 1)
        blade(pic, w / 2 + f * w * 0.42, h - 2 - int(4.4 * f * f), f * 2 + rng.uniform(-2, 2), rng.randint(6, 13), "meadow", [1, 2, 3, 5])
    for kind, tail in (("green", ""), ("winter", "-winter")):
        q = pic.copy()
        if kind == "winter":
            q = remap(q, DRY)
            for row, x, y in tips:                         # snow sits on the heads
                if row:
                    for dx in (0, 1):
                        dot(q, x + dx - 1, max(0, y - 4), c("lawn", 7))
                    dot(q, x, max(0, y - 3), c("lawn", 6))
        for x in range(int(w * 0.07), int(w * 0.93)):
            f = (x - w / 2) / (w / 2)
            y = h - 1 - int(4.4 * f * f)
            if h2(x // 3, 2, seed) > 0.35:
                dot(q, x, y, c("water", (7 if kind == "winter" else 6) if h2(x // 2, 3, seed) > 0.4 else 2))
        save(name + tail, foot(q))


bed("reedbed-a", 48, 50, 201, 17, PLUME, THIN)
bed("reedbed-b", 72, 54, 202, 26, PLUME, THIN)
bed("reedbed-c", 32, 40, 203, 11, PLUME, THIN, 1.6)
bed("bulrush-bed", 48, 44, 204, 15, HEAD, None, 0.7)


# ---------------------------------------------------------------- 2. mud
def mud(name, w, h, seed, rills):
    """A low hump of wet mud at the water's edge; flat. Lit on its upper lip, wet and dark at its lower one, cut by
    rills that run out to the water."""
    n = noise(w, h, 6, seed)
    n2 = noise(w, h, 3, seed + 1)
    for kind, tail in (("green", ""), ("winter", "-winter")):
        pic = new(w, h)
        m = np.zeros((h, w), bool)
        for y in range(h - 1):
            for x in range(w):
                u, v = (x + 0.5 - w / 2) / (w / 2 - 1.5), (y + 0.5 - (h - 2) / 2) / ((h - 2) / 2)
                m[y, x] = any(((u - a) / rx) ** 2 + ((v - b) / ry) ** 2 + 0.6 * (n[y, x] - 0.5) < 0.9
                              for a, b, rx, ry in ((-0.42, 0.25, 0.56, 0.66), (0.10, -0.25, 0.60, 0.62), (0.56, 0.30, 0.42, 0.50)))
        for y, x in zip(*np.nonzero(m)):
            s = 2 + (1 if n2[y, x] > 0.80 else 0) - (1 if n2[y, x] < 0.16 else 0)
            if y == 0 or not m[y - 1, x]:
                s = 3
            elif y + 1 >= h or not m[y + 1, x]:
                s = 1
            pic[y, x] = c("post", s)
        for x0, y0, dx in rills:                           # a rill: dark bank, shining water
            x = x0
            for y in range(y0, h - 1):
                x += dx * 0.5 + 0.9 * math.sin(y * 1.1 + seed)
                for i in (-1, 0, 1, 2):
                    if 0 <= int(x) + i < w and m[y, int(x) + i]:
                        pic[y, int(x) + i] = c("post", 1) if i == -1 else c("post", 3) if i == 2 else c("shoal", 2 if (y + i) % 3 else 3)
        for k in range(w // 7):                            # worm casts and glints
            x, y = int(w * (0.12 + 0.76 * h2(k, 1, seed))), int(h * (0.25 + 0.45 * h2(k, 2, seed)))
            if m[y, x] and m[y + 1, min(w - 1, x + 2)]:
                if k % 2:
                    dot(pic, x, y, c("post", 3)), dot(pic, x + 1, y, c("post", 3)), dot(pic, x, y + 1, c("post", 1)), dot(pic, x + 1, y + 1, c("post", 0))
                else:
                    rect(pic, x, y, 3, 1, c("shoal", 3 if kind == "green" else 4))
        if kind == "winter":
            for y, x in zip(*np.nonzero(m)):
                top = int(np.nonzero(m[:, x])[0][0])
                if 1 <= y - top <= 1 + int(4 * n[2, x] - 0.6):
                    pic[y, x] = c("lawn", 7 if y - top < 1 + int(4 * n[2, x] - 0.6) else 1)
        for x in range(w):
            col = np.nonzero(m[:, x])[0]
            if len(col) and h2(x // 3, 4, seed) > 0.3:
                dot(pic, x, col[-1] + 1, c("water", 7 if kind == "winter" else 6))
        save(name + tail, pic)


mud("mud-bank-a", 64, 18, 211, [(16, 4, 0.5), (43, 6, -0.6)])
mud("mud-bank-b", 38, 12, 212, [(20, 3, 0.8)])


# ---------------------------------------------------------------- 3. the alder, leaning over the water
def alder(tail):
    """Three stems from one old stool on a hummock, the biggest leaning out over the water."""
    w, h = 80, 100
    trunk = [(((50, 90), (52, 66), (60, 34)), 3.4, 1.8, 1), (((44, 90), (40, 68), (45, 40)), 3.2, 1.6, 1),
             (((42, 91), (32, 72), (24, 58), (20, 36)), 4.6, 2.2, 1.6)]
    roots = [(((44, 88), (34, 87), (27, 93)), 3.6, 1.6), (((49, 88), (58, 87), (64, 93)), 3.6, 1.6), (((46, 88), (44, 92), (45, 97)), 5.0, 3.0),
             (((40, 89), (37, 92), (35, 96)), 3.0, 1.8), (((52, 89), (54, 92), (56, 96)), 3.0, 1.8)]
    boughs = [(((21, 42), (14, 34), (6, 32)), 1.7, 0.8), (((20, 38), (19, 24), (12, 12)), 2.0, 0.8), (((21, 36), (27, 24), (27, 10)), 1.8, 0.8),
              (((45, 42), (44, 24), (40, 6)), 1.7, 0.8), (((45, 40), (52, 28), (52, 12)), 1.5, 0.8), (((60, 36), (64, 22), (62, 10)), 1.7, 0.8),
              (((59, 40), (68, 32), (74, 24)), 1.4, 0.7), (((25, 58), (14, 54), (8, 48)), 1.4, 0.7), (((54, 56), (64, 50), (70, 44)), 1.3, 0.7)]
    win = tail == "-winter"
    pic, _, _ = wood(w, h, roots[:2] + trunk[:2] + (boughs if win else []) + trunk[2:] + roots[2:], 221, fiss=3, mid=2.4)
    outline(pic)
    if win:
        rng = random.Random(5)
        for k, b in enumerate(boughs):                     # twigs, and the little black cones
            tx, ty = b[0][-1]
            fx, fy = b[0][-2]
            for j in range(4):
                a = math.atan2(ty - fy, tx - fx) + rng.uniform(-0.9, 0.9)
                ln, bx, by = rng.randint(5, 9), tx - (tx - fx) * 0.22 * j, ty - (ty - fy) * 0.22 * j
                for i in range(ln):
                    x, y = int(bx + i * math.cos(a)), int(by + i * math.sin(a))
                    if 0 <= x < w and 0 <= y < h and pic[y, x] == 0:
                        pic[y, x] = c("bark", 2 if i < ln - 2 else 1)
                if j % 2 == 0:
                    x, y = int(bx + ln * math.cos(a)), int(by + ln * math.sin(a))
                    dot(pic, x, y, c("bark", 0)), dot(pic, x, y + 1, c("bark", 0))
        pic = snow(pic, 2, 5, least=3)
    else:
        leaf, m = crown(w, h, [(58, 18, 13, 12), (37, 14, 14, 12), (18, 24, 14, 13), (66, 34, 11, 11), (46, 30, 15, 12), (12, 44, 10, 11), (28, 40, 14, 12),
                               (58, 46, 11, 9)], 222 if tail != "-spring" else 223, holes=[(44, 47, 4, 3)], base=2.4 if tail != "-spring" else 2.9)
        outline(leaf)
        over(pic, leaf)
        if tail != "-fall":
            for k in range(16):                            # catkins in spring, cones in summer
                x, y = int(w * h2(k, 1, 7)), int(54 * h2(k, 2, 7))
                if m[y, x] and y + 3 < h and m[y + 3, x]:
                    for j in range(3 if tail else 2):
                        pic[y + j, x] = c("gold", 2 if j else 3) if tail else c("bark", 1 if j else 3)
    hump = c("post", 1), c("post", 2), c("post", 3)        # the hummock it stands on, wet at its rim
    for x in range(20, 71):
        t = (x - 45) / 26
        top, low = 91 + int(5 * abs(t) ** 2.2), 98 - int(3.4 * abs(t) ** 3)
        for y in range(top, low + 1):
            if pic[y, x] == 0 or y > low - 1 - (h2(x // 3, 1, 5) > 0.6):
                pic[y, x] = hump[2 if y == top else 0 if y == low else 1]
        pic[low + 1:, x] = 0
        dot(pic, x, low + 1, c("water", 7 if win else 6) if h2(x // 3, 3, 5) > 0.2 else 0)
        if h2(x, 4, 5) > 0.42:
            for j in range(2 + int(3 * h2(x, 5, 5))):
                if pic[top - j, x] == 0 or abs(t) > 0.6:
                    dot(pic, x, top - j, c("lawn", min(7, 2 + j)) if not win else c("lawn", 7 if j else 1))
    for x, y in ((41, 84), (42, 82), (40, 86), (43, 80), (50, 84), (51, 82), (39, 85), (41, 81), (42, 85), (50, 86)):
        if pic[y, x] and not win:
            pic[y, x] = mossy("fall" if tail == "-fall" else "green", 4 if x < 45 else 3)
    return foot(pic)


for tail in ("", "-spring", "-fall", "-winter"):
    save("marsh-alder" + tail, alder(tail))


# ---------------------------------------------------------------- 4. the wattle weir and the eel traps
def weir(win):
    """Two wattle fences that lead the fish into the point of a V, a withy trap in the gap."""
    w, h = 88, 44
    pic = new(w, h)

    def fence(x0, y0, x1, y1, seed):
        n = abs(x1 - x0)
        for k in range(n + 1):                             # woven rods, over and under
            t = k / n
            x, y = x0 + (k if x1 > x0 else -k), int(round(y0 + (y1 - y0) * t))
            for j in range(12):
                r, i = divmod(j, 3)
                over_ = ((k + 3 * (r % 2)) // 6 + r) % 2 == 0
                s = (5, 4, 2)[i] - (0 if over_ else 1)
                if j == 0 and h2(k // 4, 1, seed) > 0.7:
                    continue
                dot(pic, x, y - 12 + j, c("thatch", s if k not in (0, n) else 0))
            dot(pic, x, y - 13, c("thatch", 0)), dot(pic, x, y, c("thatch", 0))
            dot(pic, x, y + 1, c("water", 7 if h2(k // 3, 2, seed) > 0.4 else 6))
            if h2(k // 4, 5, seed) > 0.6:
                dot(pic, x, y + 2, c("water", 2))
        for k in range(0, n + 1, 6):                       # stakes
            t = k / n
            x, y = x0 + (k if x1 > x0 else -k), int(round(y0 + (y1 - y0) * t))
            up = 17 + int(3 * h2(k, 3, seed))
            for j in range(up):
                for i, s in enumerate((0, 4, 2, 0)):
                    if j in range(up - 1, up) and i in (0, 3):
                        continue
                    if 13 > j > 1 and ((k // 6) + j // 3) % 2:
                        continue
                    dot(pic, x - 1 + i, y - j, c("bark", s if j < up - 1 else 5))
            if win:
                dot(pic, x, y - up + 1, c("lawn", 7)), dot(pic, x + 1, y - up + 1, c("lawn", 7))
    fence(2, 21, 33, 34, 1)
    fence(85, 21, 54, 34, 2)
    # the trap in the gap: a bottle of withies, its mouth between the fences
    for y in range(28, 41):
        for x in range(34, 54):
            u, v = (x + 0.5 - 44) / (9.4 - 0.34 * (y - 28)), (y + 0.5 - 34) / 6.6
            d = u * u + v * v
            if d < 1:
                s = 0 if d > 0.80 else 5 - int(1.5 * (u + 1)) if (x + y // 4) % 3 == 0 else 2 if y % 4 else 4
                dot(pic, x, y, c("thatch", s))
    for x in range(38, 50):
        for y in range(28, 32):
            d = ((x + 0.5 - 44) / 6) ** 2 + ((y + 0.5 - 30) / 2.2) ** 2
            if d < 1:
                dot(pic, x, y, c("thatch", 0 if d < 0.55 else 6 if y < 30 else 4))
    for x in range(35, 53):
        if h2(x // 3, 9, 1) > 0.2:
            dot(pic, x, 41 - (1 if x in (35, 36, 51, 52) else 0), c("water", 7 if win else 6))
    if win:
        for x in range(w):
            col = np.nonzero(pic[:, x])[0]
            if len(col) and h2(x // 5, 6, 2) > 0.25 and pic[col[0], x] == c("thatch", 0) and col[0] < 24:
                pic[col[0], x] = c("lawn", 7)
                pic[col[0] + 1, x] = c("lawn", 7 if h2(x // 3, 7, 2) > 0.5 else 1)
    return foot(pic)


def withy(pic, x0, y0, x1, y1, r0, r1):
    """One eel trap: a long bottle of split willow from its mouth (x0, y0) to its narrow end."""
    h, w = pic.shape
    ln = math.hypot(x1 - x0, y1 - y0)
    dx, dy = (x1 - x0) / ln, (y1 - y0) / ln
    lay = new(w, h)
    for y in range(h):
        for x in range(w):
            a = (x + 0.5 - x0) * dx + (y + 0.5 - y0) * dy
            b = -(x + 0.5 - x0) * dy + (y + 0.5 - y0) * dx
            if not 0 <= a <= ln:
                continue
            t = a / ln
            r = r0 * (1 - 0.35 * min(1, t * 5)) + 1.6 * math.sin(math.pi * min(1, t * 1.25)) if t < 0.8 else r1 + (r0 * 0.65 - r1) * (1 - t) / 0.2
            u = b / r
            if abs(u) >= 1:
                continue
            lit = (dx * u - 0.0) * (1 if dx > 0 else -1)
            hoop = int(a) % 6 == 0
            s = 6 - int(1.4 * (lit + 1)) + (1 if hoop else 0)
            if not hoop and int((u + 1) * r) % 2 == 0:
                s -= 1
            lay[y, x] = c("thatch", max(1, min(6, s)))
    outline(lay)
    over(pic, lay)
    for y in range(h):                                     # the mouth
        for x in range(w):
            a = (x + 0.5 - x0) * dx + (y + 0.5 - y0) * dy
            b = -(x + 0.5 - x0) * dy + (y + 0.5 - y0) * dx
            d = (a / 2.4) ** 2 + (b / (r0 + 0.6)) ** 2
            if d < 1:
                pic[y, x] = c("thatch", 0 if d < 0.5 or d > 0.86 else 6)


def eel_traps(win):
    pic = new(44, 34)
    # a low rail on two forked stakes, two traps leaning on it
    for x in (8, 35):
        for y in range(9, 32):
            for i, s in enumerate((0, 4, 3, 1, 0)):
                dot(pic, x - 2 + i, y, c("bark", s))
        for k in range(4):
            dot(pic, x - 2 - k // 2, 8 - k, c("bark", 3)), dot(pic, x + 2 + k // 2, 8 - k, c("bark", 2))
            dot(pic, x - 3 - k // 2, 8 - k, c("bark", 0)), dot(pic, x + 3 + k // 2, 8 - k, c("bark", 0))
    for x in range(3, 41):
        for j, s in enumerate((0, 5, 3, 0)):
            dot(pic, x, 7 + j, c("bark", s))
    withy(pic, 16, 29, 19, 2, 5.0, 2.0)
    withy(pic, 28, 30, 25, 4, 4.6, 2.0)
    if win:
        pic = snow(pic, 2, 6, least=3)
        tufts(pic, [(4, 12), (30, 38)], 6, tall=3)
    else:
        tufts(pic, [(4, 10), (33, 39)], 6, tall=5)
    return foot(pic)


for kind, tail in (("green", ""), ("winter", "-winter")):
    save("fish-weir" + tail, weir(kind == "winter"))
    save("eel-traps" + tail, eel_traps(kind == "winter"))


# ---------------------------------------------------------------- 5. kingcups
CUPS = """
.........yY.............
...yY...yYoY....yY......
..yYoY...Yo....yYoY.....
...Yo..2..s.....Yo..yY..
....s.243.s..22..s.yYoY.
.22.s2443bs.2443.s..Yo..
2443.244b.s2444b.s22.s..
244432b3423s244b32443s2.
.2443324443244b2244432b.
b324b3244b22b2324443b22.
.b22b32b3b2bb2b244bb2b..
...bb.bbb.b.bb.bbb.b....
"""
save("kingcups", grid(CUPS, {"y": ("gold", 3), "Y": ("gold", 4), "o": ("bloom", 1), "s": ("grass", 2), "2": ("grass", 1), "3": ("grass", 2),
                             "4": ("grass", 3), "b": ("grass", 0)}))

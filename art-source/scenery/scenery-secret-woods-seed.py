"""Seeds the Secret Woods scenery (note 147, package A3b): an old elven wood.

    python3 art-source/scenery/scenery-secret-woods-seed.py <folder> [piece ...]

Three elder trees, the fallen giant, the root arch, root runs, fern banks, mushrooms, the spirit's
stone, worn carved stones, the pool's edge and ground patches. Same methods and ramps as the other
scenery seeds. Moss is on `leaf` for spring and summer and on `moss` in fall and winter.
"""
import random
import sys

import numpy as np
from scenery_lib import (I, TOP, c, crack, crown, curve, foot, frond, grid, h2, moss_top, mossy, new, noise, outline,
                         over, px, save, snow, tufts, wood, wrap_outline)
from scenery_shapes import dot, ripple, rooted
from bare_tree import Bare, bark_to_paint  # noqa: E402  (scenery_lib sets the path)

SEED = 2480
ONLY = sys.argv[2:]
WOODS = ("bark", "paint", "silver")


def three(name, draw):
    if ONLY and name not in ONLY:
        return
    save(name, draw("green"))
    save(name + "-fall", draw("fall"))
    save(name + "-winter", draw("winter"))


def on(pic, x, y, ramps=WOODS):
    return 0 <= y < pic.shape[0] and 0 <= x < pic.shape[1] and pic[y, x] and px.RAMP_OF[pic[y, x]] in ramps


def blanket(pic, kind, seed, dens, cell=9, ramps=WOODS):
    """Moss in cushions on the face of wood or stone: `dens(x, y)` from 0 to 1 says how much. Each
    cushion is lit on its upper left edge and dark where it ends below."""
    h, w = pic.shape
    n = 0.65 * noise(w, h, cell, seed) + 0.35 * noise(w, h, 4, seed + 1)
    m = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            if on(pic, x, y, ramps) and px.STEP_OF[pic[y, x]] > 0:
                m[y, x] = n[y, x] < dens(x, y)
    src = pic.copy()
    for y, x in zip(*np.nonzero(m)):
        step = px.STEP_OF[src[y, x]]
        up = y > 0 and m[y - 1, x] and m[max(0, y - 2), x]
        left = x > 0 and m[y, x - 1]
        down = y + 1 < h and m[y + 1, x]
        s = 4 if step >= 4 else 3 if step >= 3 else 2
        if not up or not left:
            s += 1
        if not down:
            s = 1
        elif h2(x // 2, y // 2, seed) > 0.84:
            s -= 1
        pic[y, x] = mossy(kind, max(1, min(5, s)))
    return pic


def beard(pic, kind, spots, seed):
    """Moss beards: ragged bunches of strands hanging from (x, y, width, length)."""
    h, w = pic.shape
    for k, (x0, y0, wd, ln) in enumerate(spots):
        for i in range(wd):
            f = 1 - abs(2 * i / max(1, wd - 1) - 1)
            if not 0 <= x0 + i < w:
                continue
            held = [y for y in range(max(1, y0 - 14), min(h - 1, y0 + 12)) if pic[y, x0 + i] and not pic[y + 1, x0 + i]]
            if not held:
                continue
            y0_ = min(held, key=lambda y: abs(y - y0))
            n = int(ln * (0.35 + 0.65 * f) * (0.7 + 0.5 * h2(i, k, seed)))
            for j in range(n):
                x, y = x0 + i, y0_ - 1 + j
                if 0 <= x < w and 0 <= y < h:
                    s = 4 if j < 2 else 3 if j < n * 0.55 else 2
                    if (i + k) % 3 == 2:
                        s -= 1
                    pic[y, x] = mossy(kind, 1 if j == n - 1 else s)
    return pic


def dim(pic, limit, by=1):
    """The crown's shade on the wood above `limit(x)`."""
    for y, x in zip(*np.nonzero(pic)):
        if y < limit(x) and px.STEP_OF[pic[y, x]] > 1:
            pic[y, x] = I[(px.RAMP_OF[pic[y, x]], max(1, px.STEP_OF[pic[y, x]] - by))]
    return pic


def hollow(pic, x0, y0, y1, half, ramp, seed, lean=0.0, inner=True):
    """A split in a trunk that opens downwards: dark inside, a healed pale lip on the lit side."""
    for y in range(y0, y1):
        v = (y - y0) / (y1 - y0)
        mid = x0 + lean * v + 0.9 * np.sin(y / 4.1)
        hw = 0.8 + half * v ** 0.6 + 0.5 * np.sin(y / 2.7 + seed)
        for x in range(int(mid - hw - 5), int(mid + hw + 5)):
            if not on(pic, x, y):
                continue
            d = (x + 0.5 - mid) / hw
            if abs(d) < 1:
                pic[y, x] = c(ramp, 1 if inner and d > 0.55 and v > 0.35 else 0)
            elif d < 0 and (-1 - d) * hw < 2.6:
                pic[y, x] = c(ramp, TOP[ramp] - (0 if (-1 - d) * hw < 1.2 else 1))
            elif d > 0 and (d - 1) * hw < 1.6:
                pic[y, x] = c(ramp, 2)
    return pic


def leafblade(pic, pts, wide, tones, ramp):
    """One fern frond as a solid shape: a lit back, a light rib, leaflets under it that end in a
    saw edge, a dark line below. Solid, so that it stays clear on grass and on snow."""
    h, w = pic.shape
    q, tan, _ = curve(pts, 160)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    n = max(3, int(s[-1]))
    edge, lit, mid, rib = (c(ramp, t) for t in tones)
    lay = np.zeros_like(pic)
    for k in range(n + 1):
        i = int(np.argmin(np.abs(s - k)))
        x, y = int(round(q[i, 0])), int(round(q[i, 1]))
        f = k / n
        ln = wide * min(1, f * 2.6 + 0.15) * (1 - f) ** 0.55
        ln = int(round(ln if k % 3 else ln - 1.6))
        steep = abs(tan[i, 1]) > 1.2 * abs(tan[i, 0])
        for j in range(1, ln + 1):                       # leaflets under the rib, or beside it
            for dx, dy, t in (((-j, 0, lit), (j, 0, mid)) if steep else ((0, j, mid),)):
                if 0 <= x + dx < w and 0 <= y + dy < h:
                    lay[y + dy, x + dx] = t
        if not steep and k % 3 and ln > 1 and 0 <= x < w and 1 <= y < h:
            lay[y - 1, x] = lit
        if 0 <= x < w and 0 <= y < h:
            lay[y, x] = rib if f > 0.2 else mid
    wrap_outline(lay, edge, "lrb")
    return over(pic, lay)


def fern(pic, cx, y, size, kind, n=7, seed=0):
    """A shuttlecock fern: arching fronds from one foot, the far ones first. In winter the
    bracken stands on, brown and bent."""
    ramp = "bark" if kind == "winter" else "leaf"
    n = min(n, 5 if kind == "winter" else 7)
    order = sorted(range(n), key=lambda k: abs(k - (n - 1) / 2))
    for i, k in enumerate(order):
        f = k / (n - 1) * 2 - 1
        a = abs(f)
        tip = (cx + f * size * 1.1, y - size * (0.98 - 0.80 * a ** 1.4) + (size * 0.14 if kind == "winter" else 0))
        ctl = (cx + f * size * 0.50, y - size * (1.12 + 0.10 * a))
        back = i < n // 3
        tones = (0, 3, 2, 4) if back else (0, 4, 3, 5)
        if kind == "winter":
            tones = (1, 4, 3, 4) if back else (1, 5, 4, 5)
        leafblade(pic, ((cx + f * 2, y), ctl, tip), 1.4 + size * 0.13, tones, ramp)
    return pic


def sprays(clumps, seed, share=1.0):
    """Small sprays of leaf over the rims of the big masses, so the crown is not a pile of ovals.
    Each lies just in front of the mass it breaks."""
    rng, out = random.Random(seed), []
    for cx, cy, rx, ry in clumps:
        out.append((cx, cy, rx, ry))
        for _ in range(int(share * (rx + ry) / 6)):
            a = rng.uniform(0, 6.283)
            q = rng.uniform(4.5, 8.5) * min(1, (rx + 8) / 26)
            out.append((cx + rx * 0.78 * np.cos(a), cy + ry * 0.74 * np.sin(a), q * 1.25, q))
    return out


# ---------------------------------------------------------------- 1. the elder trees
def elder(W, H, parts, boughs, clumps, holes, after, base, twigs, seed, ramp="bark", fall_ramp="leaf",
          fiss=4.0, shade=None, bright=2.5):
    """One great tree in the three pictures: wood, crown, then `after(pic, kind)` for its moss."""
    clumps = sprays(clumps, seed)

    def draw(kind):
        n_far = parts["far"]
        limbs = parts["wood"]
        use = limbs[:n_far] + (boughs if kind == "winter" else []) + limbs[n_far:]
        tree, _, _ = wood(W, H, use, seed, ramp=ramp, fiss=fiss, mid=2.6)
        if kind != "winter":
            dim(tree, shade)
        parts["cut"](tree, ramp)
        outline(tree)
        if kind == "winter":
            _, m = crown(W, H, clumps, seed + 1, base=2.5)
            w = bark_to_paint(tree) if ramp == "bark" else tree
            t = Bare(w, m, w > 0, seed + 2)
            for x, y, a, wd, ln in twigs:
                t.branch((x, y), a, wd, 0, ln + 3, 3, spread=(18, 32), lift=0.12, three=0.15, shrink=0.85)
            t.tidy()
            t.snow(3, H * 3 // 4)
            pic = t.pic
            if ramp == "silver":
                for k in range(6):
                    pic[pic == c("paint", k)] = c("silver", max(0, min(5, k)))
        else:
            r = fall_ramp if kind == "fall" else "leaf"
            top = 4 if r == "gold" else 6
            leaf, _ = crown(W, H, clumps, seed + 1, holes=holes, ramp=r, hi=top,
                            base=bright - (1.45 if r == "gold" else 0) + (0.35 if kind == "fall" and r == "leaf" else 0), fall=1.3 if r == "leaf" else 0.4)
            pic = tree.copy()
            over(pic, leaf)
            outline(pic)
        after(pic, kind)
        if kind == "winter":
            pic = snow(pic, 3, seed, least=5, where=lambda x, y: y > H - 50 and abs(x - W / 2) > 22)
        rooted(pic, ramp)
        tufts(pic, base, seed, tall=5)
        return foot(pic)
    return draw


def spreading():
    """The oldest oak: three trunks grown into one, its low bough resting on the ground."""
    W, H = 176, 176

    def cut(t, ramp):
        for x0, a, b in ((82, 86, 132), (101, 90, 140)):      # seams between the trunks
            for y in range(a, b):
                x = int(x0 + 2.2 * np.sin(y / 7 + x0))
                if on(t, x, y):
                    t[y, x], t[y, x + 1] = c(ramp, 0), c(ramp, 1)
                    t[y, x - 1] = c(ramp, 4)
        hollow(t, 93, 128, 166, 7, ramp, 1, lean=-3)
        for y in range(108, 121):                              # a healed burr
            for x in range(66, 80):
                d = np.hypot((x + 0.5 - 73) / 6.2, (y + 0.5 - 114) / 5.6)
                if d < 1:
                    t[y, x] = c(ramp, 1 if d > 0.84 else 0 if d < 0.25 else 5 if x + y < 185 else 4 if x + y < 189 else 2)

    def after(pic, kind):
        def dens(x, y):
            if y < 84:
                return 0
            v = 0.36 + 0.0024 * (y - 84)
            return v - 0.16 * max(0, 1 - abs(x - 93) / 16) + (0.08 if x < 58 or x > 122 else 0)
        blanket(pic, kind, SEED, dens)
        beard(pic, kind, [(40, 101, 7, 13), (54, 103, 5, 9), (128, 95, 7, 15), (141, 90, 5, 10)], 3)
        if kind != "winter":
            fern(pic, 92, 170, 11, kind, 5)

    parts = {"far": 4, "cut": cut, "wood": [
        (((68, 152), (46, 150), (30, 157), (12, 153)), 8, 2), (((116, 152), (136, 149), (150, 157), (166, 152)), 8, 2),
        (((80, 88), (66, 60), (58, 34)), 9, 3), (((102, 88), (114, 58), (122, 34)), 9, 3),
        # the resting bough: out, down to the ground and up again
        (((78, 106), (52, 80), (34, 98), (25, 150)), 9.5, 5.0), (((25, 150), (21, 160), (12, 146), (9, 124)), 5.2, 2.2),
        (((104, 102), (126, 82), (142, 96), (166, 70)), 9.5, 3.2),
        (((108, 170), (107, 130), (102, 78)), 17, 11, 8), (((72, 171), (76, 130), (80, 78)), 18, 11, 8),
        (((90, 170), (91, 130), (91, 74)), 16, 12, 5),
        (((60, 158), (44, 162), (38, 172), (20, 173)), 9, 2.4), (((120, 158), (136, 162), (142, 172), (160, 173)), 9, 2.4),
        (((72, 162), (62, 168), (56, 178)), 8, 3), (((108, 162), (118, 168), (126, 178)), 8, 3),
        (((84, 164), (80, 170), (76, 178)), 6, 3)]}
    boughs = [(((68, 70), (48, 62), (28, 40)), 5.5, 1.8), (((112, 68), (132, 60), (150, 40)), 5.5, 1.8),
              (((62, 48), (46, 34), (42, 18)), 4, 1.6), (((118, 48), (132, 34), (138, 18)), 4, 1.6),
              (((92, 80), (90, 48), (80, 14)), 7, 1.6), (((92, 60), (100, 36), (104, 12)), 5, 1.6)]
    clumps = [(88, 17, 28, 15), (56, 24, 24, 15), (122, 25, 24, 15), (30, 40, 20, 15), (148, 42, 20, 15),
              (88, 38, 28, 17), (60, 46, 22, 15), (118, 48, 22, 15), (15, 58, 14, 12), (162, 59, 13, 12),
              (38, 62, 19, 13), (140, 64, 19, 13), (88, 60, 24, 14), (66, 73, 17, 10), (112, 74, 17, 10),
              (24, 76, 13, 9), (155, 77, 13, 8), (90, 79, 14, 7), (46, 80, 12, 7), (16, 122, 9, 9), (22, 116, 8, 7), (12, 130, 6, 6)]
    twigs = [(58, 34, -105, 3, 9), (122, 34, -75, 3, 9), (28, 40, -140, 3, 8), (150, 40, -40, 3, 8), (42, 18, -110, 2, 6),
             (138, 18, -70, 2, 6), (80, 14, -100, 2, 5), (104, 12, -80, 2, 5), (166, 70, -60, 3, 7), (156, 80, -20, 2, 7),
             (9, 124, -100, 2, 6), (12, 140, -60, 2, 5), (48, 58, -165, 2, 8), (132, 58, -15, 2, 8), (46, 34, -160, 2, 7),
             (132, 34, -20, 2, 7), (90, 40, -110, 2, 7), (96, 48, -70, 2, 7), (72, 58, -140, 2, 7), (112, 56, -40, 2, 7)]
    return elder(W, H, parts, boughs, clumps, [(52, 88, 5, 4), (126, 86, 5, 3)], after,
                 [(16, 34), (50, 66), (80, 100), (116, 134), (146, 162)], twigs, SEED + 10, fiss=4.6,
                 shade=lambda x: 100 + 4 * np.sin(x / 6))


def silver():
    """A silver beech older than the wood round it: a tall pale column on buttress roots. Gold
    in fall."""
    W, H = 128, 192

    def cut(t, ramp):
        for x0, a, b, k in ((55, 96, 176, 1), (72, 104, 178, 2)):   # long flutes down to the roots
            for y in range(a, b):
                x = int(x0 + (y - a) * (-0.10 if k == 1 else 0.10) + 1.5 * np.sin(y / 9))
                if on(t, x, y):
                    t[y, x], t[y, x + 1] = c(ramp, 1), c(ramp, 2)
        for x, y in ((60, 112), (69, 126), (58, 138)):              # eye shaped branch scars
            over(t, grid(""".121.\n12001\n.333.""", {str(k): (ramp, k) for k in range(5)}), x, y)

    def after(pic, kind):
        blanket(pic, kind, SEED + 3, lambda x, y: 0 if y < 128 else 0.20 + 0.0048 * (y - 128) + (0.06 if x > 66 else 0), 8)
        beard(pic, kind, [(36, 98, 5, 10), (88, 97, 6, 12)], 8)

    parts = {"far": 4, "cut": cut, "wood": [
        (((54, 168), (36, 168), (18, 176)), 8, 1.8), (((76, 168), (94, 168), (112, 175)), 8, 1.8),
        (((58, 96), (46, 66), (40, 36)), 7, 2.4), (((70, 96), (84, 62), (90, 34)), 7, 2.4),
        (((58, 112), (42, 96), (28, 100), (14, 78)), 6.4, 2.2), (((70, 108), (88, 94), (102, 98), (114, 74)), 6.4, 2.2),
        (((64, 184), (64, 140), (64, 80)), 16, 10.5, 9),
        # buttresses: high fins that run out into roots
        (((54, 146), (46, 172), (30, 176), (12, 188)), 8.5, 2.2), (((74, 146), (82, 172), (98, 176), (116, 188)), 8.5, 2.2),
        (((58, 156), (50, 178), (42, 182), (36, 194)), 7.5, 2.8), (((70, 156), (78, 178), (86, 182), (92, 194)), 7.5, 2.8),
        (((64, 160), (63, 178), (62, 194)), 7, 3.4)]}
    boughs = [(((48, 70), (32, 60), (18, 44)), 4.4, 1.6), (((80, 70), (98, 58), (110, 42)), 4.4, 1.6),
              (((64, 90), (64, 50), (62, 14)), 6.5, 1.6), (((63, 52), (74, 36), (80, 14)), 3.6, 1.4),
              (((44, 52), (34, 34), (36, 18)), 3.4, 1.4)]
    clumps = [(64, 17, 21, 14), (40, 27, 18, 13), (89, 28, 18, 13), (64, 36, 22, 15), (22, 44, 16, 12), (107, 45, 15, 12),
              (44, 52, 18, 12), (86, 53, 18, 12), (64, 60, 18, 12), (13, 64, 11, 10), (115, 64, 11, 10), (28, 70, 15, 10),
              (100, 70, 15, 10), (50, 76, 14, 9), (80, 77, 14, 9), (14, 80, 11, 8), (114, 80, 11, 7), (34, 86, 10, 6), (94, 86, 10, 6)]
    twigs = [(40, 36, -105, 3, 8), (90, 34, -75, 3, 8), (18, 44, -130, 2, 7), (110, 42, -50, 2, 7), (62, 14, -100, 2, 5),
             (80, 14, -70, 2, 5), (36, 18, -110, 2, 5), (14, 78, -110, 3, 7), (114, 74, -70, 3, 7), (24, 94, -150, 2, 6),
             (104, 92, -30, 2, 6), (34, 60, -170, 2, 7), (96, 58, -10, 2, 7), (64, 60, -140, 2, 7), (66, 66, -40, 2, 7),
             (64, 36, -130, 2, 6)]
    return elder(W, H, parts, boughs, clumps, [(48, 90, 4, 3), (80, 90, 4, 3)], after,
                 [(14, 30), (42, 56), (66, 84), (98, 114)], twigs, SEED + 40, ramp="silver", fall_ramp="gold",
                 fiss=2.4, shade=lambda x: 98 + 4 * np.sin(x / 5), bright=2.9)


def hollow_elder():
    """What is left of the greatest of them: a broken trunk, hollow to the root, one bough alive."""
    W, H = 128, 128
    tops = [34, 30, 25, 27, 21, 16, 19, 12, 8, 13, 17, 14, 24, 19, 31, 25, 38, 30, 42]

    def draw(kind):
        t, _, _ = wood(W, H, [
            (((40, 106), (24, 104), (6, 110)), 8, 1.8), (((84, 106), (100, 104), (116, 109)), 8, 1.8),
            (((82, 62), (98, 46), (104, 58), (116, 34)), 8.5, 2.6), (((78, 48), (88, 34), (92, 20)), 5, 2.0),
            (((36, 66), (24, 60), (15, 44)), 6.5, 3.6),
            (((80, 121), (78, 76), (72, 8)), 18, 13, 8), (((44, 121), (46, 76), (50, 8)), 18, 13, 8),
            (((62, 119), (62, 76), (61, 6)), 17, 15, 4),
            (((34, 108), (22, 114), (16, 122), (3, 125)), 8.5, 2.2), (((90, 108), (102, 113), (110, 122), (124, 125)), 8.5, 2.2),
            (((44, 112), (36, 118), (32, 130)), 7.5, 3), (((82, 112), (90, 118), (96, 130)), 7.5, 3)],
            SEED + 70, fiss=4.6, mid=2.6)
        for x in range(36, 88):                                 # the broken crown, long splinters
            cut = tops[min(18, (x - 36) * 19 // 52)] + int(4 * h2(x // 2, 5, 3))
            for y in range(cut):
                if t[y, x]:
                    t[y, x] = 0
        # the stub on the left ends in a broken face
        for y in range(H):
            for x in range(10, 26):
                if t[y, x] and y < 46 + int(3 * h2(x // 2, 1, 1)):
                    t[y, x] = 0
        lone = [x for x in range(1, W - 1) if (t[:40, x] > 0).sum() and (t[:, x - 1] > 0).argmax() - (t[:, x] > 0).argmax() > 7
                and (t[:, x + 1] > 0).argmax() - (t[:, x] > 0).argmax() > 3]
        for x in lone:                                          # no single hairs
            t[:max((t[:, x - 1] > 0).argmax(), (t[:, x + 1] > 0).argmax()) - 2, x] = 0
        for x in range(38, 86):                                 # torn wood shows pale under the break
            ys = np.nonzero(t[:, x])[0]
            y = ys[0]
            for k in range(1, 4 + int(4 * h2(x // 2, 9, 1))):
                if y + k < H:
                    t[y + k, x] = c("bark", 6 if (x // 2) % 2 and k < 4 else 5 if x < 66 else 4)
        # the doorway: a pointed hollow as high as a person, its floor in the shade
        for y in range(66, 124):
            v = (y - 66) / 58
            hw = 0.8 + 13.5 * min(1, v * 1.55) ** 0.62 + 0.7 * np.sin(y / 3.3)
            mid = 62 + 1.4 * np.sin(y / 9)
            for x in range(40, 86):
                d = x + 0.5 - mid
                if abs(d) < hw:
                    t[y, x] = c("bark", 0) if y < 113 + 2 * np.sin(x / 3) else c("soil", 0 if y < 118 or d < -hw + 4 else 1)
                elif -hw - 3.2 < d < 0:
                    t[y, x] = c("bark", 5 if d < -hw - 1.4 else 6)
                elif 0 < d < hw + 2:
                    t[y, x] = c("bark", 2)
        dim(t, lambda x: 0)
        outline(t)
        clumps = sprays([(100, 15, 16, 10), (84, 13, 11, 8), (111, 25, 10, 9), (96, 27, 14, 9), (109, 37, 11, 7)], 77, 1.3)
        if kind == "winter":
            _, m = crown(W, H, clumps, SEED + 71, base=2.4)
            w = bark_to_paint(t)
            b = Bare(w, m, w > 0, SEED + 72)
            for x, y, a, wd, ln in ((92, 20, -80, 2, 5), (116, 34, -70, 3, 6), (110, 46, -20, 2, 6), (96, 46, -80, 2, 7),
                                    (90, 28, -130, 2, 5), (106, 52, -60, 2, 7)):
                b.branch((x, y), a, wd, 0, ln, 2, spread=(20, 34), lift=0.16, three=0.1, shrink=0.8)
            b.tidy()
            b.snow(3, 60)
            pic = snow(b.pic, 3, 9, where=lambda x, y: x < 88 and y < 60, least=8)
        else:
            leaf, _ = crown(W, H, clumps, SEED + 71, base=2.6)
            pic = over(t, leaf)
            outline(pic)
        blanket(pic, kind, SEED + 6, lambda x, y: 0 if y < 24 else
                0.30 + 0.0014 * (y - 24) + (0.12 if x < 44 else 0), 10)
        beard(pic, kind, [(90, 57, 6, 12), (103, 58, 4, 8), (17, 60, 5, 9), (52, 70, 3, 8), (68, 68, 4, 11)], 5)
        if kind != "winter":
            over(pic, SHELVES, 78, 70)
            over(pic, SHELVES, 81, 80)
        fern(pic, 47, 124, 11, kind, 5)
        fern(pic, 78, 125, 9, kind, 5)
        rooted(pic)
        tufts(pic, [(4, 20), (28, 58), (84, 100), (110, 122)], 7, tall=5)
        return foot(pic)
    return draw


SHELVES = grid("""
..eee..
.effff.
effffgd
.ddddd.
...eee.
..efffg
..dddd.
""", {"e": ("cream", 3), "f": ("cream", 4), "g": ("cream", 2), "d": ("cream", 1)})

three("elder-spreading", spreading())
three("elder-silver", silver())
three("elder-hollow", hollow_elder())


# ---------------------------------------------------------------- 2. the fallen giant and the root arch
def fallen(kind):
    """A great trunk down for a hundred years: the torn root plate at the left, the wood going
    back to earth at the right, a garden on its back."""
    W, H = 144, 72
    pic = new(W, H)
    n = noise(W, H, 7, 5)
    top = np.zeros(W, int)
    for x in range(24, 140):
        t = (x - 24) / 116
        r = 19 - 5 * t + 0.9 * np.sin(x / 9) - max(0, x - 134) * 1.6
        cy = 47 + 5 * t
        a, b = int(round(cy - r)), int(round(cy + r))
        top[x] = a
        for y in range(a, min(H, b + 1)):
            v = (y - a) / (b - a) + 0.10 * (n[y, x] - 0.5)
            pic[y, x] = c("bark", 4 if v < 0.26 else 3 if v < 0.52 else 2 if v < 0.8 else 1)
        for k, f in enumerate((0.36, 0.5, 0.63, 0.78)):          # long bark splits
            y = int(round(a + (b - a) * (f + 0.035 * np.sin(x / 7 + 2 * k))))
            if h2((x + 7 * k) // 11, k, 5) > 0.35 and y < H:
                pic[y, x] = c("bark", 1 if k < 3 else 0)
                if y + 1 < H and k < 2:
                    pic[y + 1, x] = c("bark", 4)
    for y in range(H):                                          # the far end in splinters
        pic[y, 131 + int(8 * h2(y // 3, 2, 8)):] = 0
    stubs, _, _ = wood(W, H, [(((70, 36), (74, 22), (84, 12)), 5.5, 2.6), (((110, 40), (116, 28), (114, 20)), 4, 2)], SEED + 81)
    for x in range(W):
        for y in range(H):
            if stubs[y, x] and (x < 90 and y < 13 + 3 * h2(x // 2, 1, 2) or x > 100 and y < 21 + 3 * h2(x // 2, 2, 2)):
                stubs[y, x] = 0
    pic = over(stubs, pic)
    # a rotted window in the side
    for y in range(44, 62):
        for x in range(84, 112):
            d = np.hypot((x + 0.5 - 98) / 12.5, (y + 0.5 - 53) / 6.6) + 0.35 * (n[y, x] - 0.5)
            if d < 1.18:
                pic[y, x] = c("bark", 0 if d < 0.95 else 5 if y > 53 else 1)
    outline(pic)
    blanket(pic, kind, SEED + 9, lambda x, y: 0.86 - 0.036 * (y - top[x]) if top[x] and y >= top[x] else 0.3, 10)
    beard(pic, kind, [(50, 44, 7, 13), (76, 46, 6, 10), (116, 50, 7, 12)], 9)
    # the root plate, seen from its side: a standing wall of earth, the roots torn out to the left
    back, _, _ = wood(W, H, [
        (((26, 26), (22, 14), (28, 3)), 4, 1.3), (((22, 24), (12, 18), (12, 7)), 3.8, 1.2), (((32, 26), (40, 18), (38, 9)), 3.4, 1.2),
        (((28, 58), (38, 62), (44, 71)), 4, 1.6)], SEED + 82, fiss=1.4)
    outline(back)
    over(pic, back)
    plate = new(W, H)
    n2 = noise(W, H, 5, 21)
    for y in range(H):
        for x in range(50):
            d = np.hypot((x + 0.5 - 27) / 11.5, (y + 0.5 - 42) / 27) + 0.26 * (n2[y, x] - 0.5)
            if d < 1:
                t = 3.4 - 1.2 * (x - 27) / 12 - 1.3 * (y - 42) / 26 + 1.8 * (n2[y, x] - 0.5)
                plate[y, x] = c("soil", max(1, min(4, int(t))))
    outline(plate)
    over(pic, plate)
    front, _, _ = wood(W, H, [
        (((30, 30), (20, 26), (13, 31), (3, 24)), 4.0, 1.2), (((13, 29), (8, 33), (6, 38)), 2.2, 1.0),
        (((31, 40), (20, 38), (12, 45), (1.5, 42)), 4.4, 1.3), (((30, 50), (22, 50), (14, 58), (4, 57)), 4.2, 1.3),
        (((14, 56), (10, 62), (8, 71)), 2.6, 1.2), (((31, 57), (26, 62), (22, 64), (20, 71)), 3.6, 1.6),
        (((29, 24), (31, 34), (36, 40), (33, 52)), 2.6, 1.6)],
        SEED + 83, fiss=1.4, mid=2.9)
    wrap_outline(front, c("bark", 0))
    over(pic, front)
    for x, y in ((24, 33), (26, 46), (25, 20)):
        for dx, dy, q in ((0, 0, 4), (1, 0, 4), (2, 0, 3), (0, 1, 3), (1, 1, 2), (2, 1, 1)):
            if px.RAMP_OF[pic[y + dy, x + dx]] == "soil":
                pic[y + dy, x + dx] = c("stone", q)
    if kind == "winter":
        pic = snow(pic, 5, 5, least=4)
    fern(pic, 58, 35, 11, kind, 5)
    fern(pic, 124, 40, 9, kind, 5)
    fern(pic, 74, 70, 13, kind, 7)
    if kind != "winter":
        over(pic, SHELVES, 62, 48)
        over(pic, SHELVES[:4], 66, 57)
    tufts(pic, [(6, 22), (40, 66), (84, 132)], 5, tall=5)
    return foot(pic)


three("fallen-giant", fallen)


def arch(kind):
    """Two old roots that met over the way and grew together: the player walks under them."""
    W, H = 88, 76
    pic, _, _ = wood(W, H, [(tuple((x + 4, y) for x, y in q[0]), *q[1:]) for q in [
        (((69, 66), (78, 38), (62, 13), (34, 12)), 8.5, 4.5, 4), (((11, 66), (0, 34), (20, 8), (50, 13)), 9, 5.5, 4),
        (((18, 64), (15, 34), (26, 14), (62, 22)), 4.6, 2.8, 2), (((62, 66), (66, 42), (62, 26), (40, 12)), 4.4, 2.8, 2),
        (((8, 60), (14, 40), (4, 28), (16, 14)), 3.4, 2.2), (((74, 60), (68, 44), (76, 32), (62, 16)), 3.2, 2.2),
        (((12, 60), (6, 68), (0, 75)), 5, 1.6), (((15, 62), (17, 70), (14, 78)), 5, 2.4), (((19, 64), (24, 70), (27, 76)), 3.4, 1.2),
        (((70, 60), (75, 68), (80, 75)), 5, 1.6), (((66, 62), (65, 70), (67, 78)), 5, 2.4), (((61, 64), (57, 70), (54, 76)), 3.4, 1.2)]],
        SEED + 90, fiss=1.8, mid=2.8)
    outline(pic)
    if kind == "winter":
        pic = snow(pic, 4, 8, where=lambda x, y: y < 40, least=4)
    blanket(pic, kind, SEED + 12, lambda x, y: 0.66 - 0.006 * y, 8)
    beard(pic, kind, [(28, 24, 5, 9), (38, 20, 6, 12), (50, 21, 4, 7), (58, 26, 4, 9)], 13)
    rooted(pic)
    fern(pic, 13, 75, 9, kind, 5)
    tufts(pic, [(6, 24), (66, 82)], 4, tall=5)
    return foot(pic)


three("root-arch", arch)


# ---------------------------------------------------------------- 3. roots over the ground
def run(W, H, parts, seed, dens):
    """Roots lying half in the ground: no line under them, grass standing against their foot."""
    def draw(kind):
        pic = new(W, H)
        for k, p in enumerate(parts):
            one, _, _ = wood(W, H, [p], seed + k, fiss=1.7, mid=2.9)
            outline(one)
            over(pic, one)
        if kind == "winter":
            pic = snow(pic, 2, seed, least=4, where=lambda x, y: h2(x // 9, 0, seed) > 0.35)
        blanket(pic, kind, seed, lambda x, y: dens, 7)
        for x in range(W):
            for y in range(H - 1, 0, -1):
                if pic[y, x] and (y == H - 1 or not pic[y + 1, x]):
                    g = h2(x // 3, y // 4, seed)
                    if g > 0.45:                             # blades in front of the foot
                        for j in range(1 + int(3 * h2(x, y, seed + 1))):
                            pic[y - j, x] = c("lawn", 2 + j)
                    elif px.STEP_OF[pic[y, x]] == 0:
                        pic[y, x] = 0
        return pic
    return draw


three("root-run-a", run(64, 28, [
    (((30, 13), (40, 4), (50, 9), (62, 4)), 4.2, 1.8), (((22, 13), (34, 23), (46, 19), (60, 24)), 4.6, 1.8),
    (((40, 13), (28, 18), (18, 5), (2, 11)), 5.6, 1.8), (((22, 13), (16, 16), (12, 22), (5, 22)), 3.6, 1.8)], SEED + 100, 0.42))
three("root-run-b", run(48, 32, [
    (((22, 15), (30, 21), (28, 26), (40, 29)), 4.2, 1.8), (((26, 12), (18, 20), (12, 19), (3, 28)), 5.0, 1.8),
    (((20, 16), (30, 13), (34, 5), (46, 3)), 5.2, 1.8)], SEED + 110, 0.44))
three("root-run-c", run(32, 18, [
    (((18, 9), (12, 5), (8, 6), (2, 14)), 4.2, 1.8), (((14, 7), (20, 5), (24, 8), (30, 13)), 4.4, 1.8)], SEED + 120, 0.4))


# ---------------------------------------------------------------- 4. ferns
def fern_piece(W, H, plants, grass, seed):
    def draw(kind):
        pic = new(W, H)
        for x, y, s, n in plants:
            fern(pic, x, y, s, kind, n)
        if kind == "winter":
            outline(pic)
            pic = snow(pic, 2, seed, least=4)
        tufts(pic, grass, seed, tall=4)
        return foot(pic)
    return draw


three("fern-bank", fern_piece(64, 38, [(19, 25, 17, 7), (46, 26, 17, 7), (32, 35, 20, 7), (11, 35, 10, 5), (53, 35, 10, 5)],
                             [(8, 18), (26, 38), (48, 56)], 41))
three("fern-tall", fern_piece(48, 38, [(24, 34, 24, 7), (13, 36, 11, 5), (36, 36, 10, 5)], [(12, 36)], 43))


# ---------------------------------------------------------------- 5. mushrooms
def cap(pic, cx, y, r, hgt, stem, col, spots=False, lean=0):
    """A mushroom standing on (cx, y): cap radius r, cap height hgt, stem height `stem`; `col` is
    (outline, shade, mid, light) and the stem's (shade, light)."""
    o, s, m, l, sd, sl = col
    t = y - stem
    sw = 1 if r < 4 else 2
    for k in range(stem + 1):
        x = cx + lean * k / max(1, stem)
        for i in range(-sw, sw + 1):
            dot(pic, int(round(x)) + i, y - k, sd if i in (-sw, sw) and i > 0 else sl)
        dot(pic, int(round(x)) - sw - 1, y - k, sd) if k == 0 else None
    cx += lean
    for yy in range(t - hgt, t + 2):
        v = (t + 1 - yy) / (hgt + 1)
        hw = r * np.sqrt(max(0, 1 - (max(0, v - 0.12)) ** 2)) if v > 0.12 else r - 0.6
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            u = (x - cx) / max(1, r)
            edge = x in (int(round(cx - hw)), int(round(cx + hw))) or yy == t - hgt or yy == t + 1
            dot(pic, x, yy, o if edge else l if u + (1 - v) * 0.9 < 0.05 else m if u < 0.45 and v > 0.3 else s)
    return pic


def tones(r1, steps, r2, stem):
    return tuple(c(r1, k) for k in steps) + tuple(c(r2, k) for k in stem)


BROWN = tones("roof", (0, 2, 3, 4), "cream", (2, 4))
PALE = tones("limewash", (1, 3, 5, 6), "limewash", (3, 6))
GLOW_DAY = tones("sage", (0, 1, 2, 3), "sage", (2, 4))
GLOW_LIT = tones("crop", (1, 3, 5, 5), "sage", (3, 4))


def group(W, H, caps, col, grass, seed, snowy=True):
    def draw(kind):
        pic = new(W, H)
        for a in caps:
            cap(pic, *a[:5], col, lean=a[5] if len(a) > 5 else 0)
        if kind == "winter" and snowy:
            pic = snow(pic, 2, seed, least=3)
        tufts(pic, grass, seed, tall=3)
        return pic
    return draw


three("mushrooms-brown", group(36, 24, [(24, 17, 5, 4, 5), (10, 19, 7, 6, 7), (19, 21, 3, 2, 3), (29, 21, 4, 3, 4)],
                               BROWN, [(6, 14), (22, 31)], 3))
three("mushrooms-pale", group(28, 28, [(18, 22, 4, 4, 13, 1), (9, 23, 3, 3, 10, -1), (13, 25, 4, 4, 9), (21, 25, 3, 3, 5, 1), (5, 25, 2, 2, 4)],
                              PALE, [(4, 22)], 5))


def glow(lit):
    def draw(kind):
        pic = group(36, 28, [(23, 20, 5, 5, 10, 1), (11, 22, 6, 5, 8, -1), (29, 24, 4, 3, 5, 1), (18, 25, 3, 3, 4), (5, 25, 2, 2, 3)],
                    GLOW_LIT if lit else GLOW_DAY, [(6, 12), (20, 30)], 6, snowy=not lit)(kind)
        if lit:
            for x, y in ((16, 8), (30, 9), (6, 9), (34, 16)):       # spores adrift
                dot(pic, x, y, c("crop", 5))
        return pic
    return draw


three("glowcaps", glow(False))
three("glowcaps-lit", glow(True))


# ---------------------------------------------------------------- 6. the stones
def worn(W, H, rows, x0, planes, seed):
    """A worn standing stone from its outline: `rows` is (left, right) for each row from y0."""
    pic = new(W, H)
    y0 = H - len(rows)
    n = noise(W, H, 5, seed)
    for j, (a, b) in enumerate(rows):
        for x in range(x0 + a, x0 + b + 1):
            u = (x - x0 - a) / max(1, b - a) + 0.12 * (n[y0 + j, x] - 0.5)
            pic[y0 + j, x] = c("stone", planes(u, j / len(rows)))
    return outline(pic)


def carve(pic, text, x, y, lit=None, spare=0.0, seed=0):
    """A worn carving: `#` is cut into the stone (dark, a light lower lip), or glows in `lit`."""
    for j, r in enumerate(text.strip("\n").split("\n")):
        for i, ch in enumerate(r):
            if ch == "#" and on(pic, x + i, y + j, ("stone",)) and h2(i, j, seed) >= spare:
                pic[y + j, x + i] = c(*lit) if lit else c("stone", 1)
                if on(pic, x + i, y + j + 1, ("stone",)) and pic[y + j + 1, x + i] != c("stone", 1) and not lit:
                    pic[y + j + 1, x + i] = c("stone", 4)
    return pic


LEAF = """
...#...
..#.#..
.#.#.#.
.#.#.#.
.#.#.#.
..###..
...#...
...#...
"""
KNOT = """
..###...###..
.#...#.#...#.
#..#..#..#..#
.#...#.#...#.
..###...###..
"""
STAR = """
....#....
....#....
..#.#.#..
...###...
####.####
...###...
..#.#.#..
....#....
....#....
"""


SPIRAL = """
..#####..
.#.....#.
#..###..#
#.#...#.#
#.#.#.#.#
#.#.###.#
#..#...#.
.#...##..
..###....
"""


def spirit(awake):
    """The spirit's stone: a tall stone that leans like someone listening, under a hood of moss, an
    old spiral cut in it, a shallow offering bowl at its foot. The spiral lights once the spirit
    has had its fruit, and flowers open in the moss."""
    def draw(kind):
        W, H = 34, 52
        rows = []
        for j in range(47):
            t = j / 46
            mid = 18.5 - 3.6 * t + 1.6 * np.sin(t * 5.5)
            half = 12.2 * min(1, ((j + 0.7) / 9) ** 0.5) * (0.62 + 0.38 * t) + 0.5 * np.sin(j / 3.7)
            rows.append((int(round(mid - half)), int(round(mid + half))))
        pic = worn(W, H, rows, 0,
                   lambda u, v: 4 if u < 0.30 + 0.12 * np.sin(v * 9) and v < 0.8 else 3 if u < 0.62 else 2 if u < 0.86 else 1, 61)
        carve(pic, SPIRAL, 12, 17, ("bloom", 2) if awake else None)
        carve(pic, "#..#..#\n.##.##.", 12, 30, ("bloom", 1) if awake else None)
        crack(pic, ((25, 12), (23, 19), (26, 27), (24, 33)))
        blanket(pic, kind, 71, lambda x, y: 1.0 - 0.055 * (y - 5) if y < 18 else 0.42 if x < 8 or x > 24 else 0.05 if y < 40 else 0.5,
                6, ("stone",))
        if kind == "winter":
            pic = snow(pic, 4, 4, where=lambda x, y: y < 22, least=8)
        bowl = new(W, H)
        for y in range(39, 51):
            for x in range(6, 28):
                d = np.hypot((x + 0.5 - 17) / 10, (y + 0.5 - 42) / 3.4)
                e = np.hypot((x + 0.5 - 17) / 10, (y + 0.5 - 42) / 8.4)
                if d < 1:
                    bowl[y, x] = c("stone", 4) if d > 0.72 else c("bloom", 0) if awake and y > 41 else c("stone", 1)
                elif e < 1 and y >= 42:
                    bowl[y, x] = c("stone", 3 if x < 14 else 2 if x < 22 else 1)
        outline(bowl)
        if awake:
            for x, q in ((12, 1), (14, 2), (16, 1), (17, 2), (20, 1)):
                bowl[42, x] = c("bloom", q)
        over(pic, bowl)
        if awake and kind != "winter":
            for x, y in ((14, 8), (21, 7), (27, 13), (10, 14), (4, 40), (29, 38), (27, 30)):
                for dx, dy, q in ((0, 0, ("bloom", 2)), (1, 0, ("cream", 4)), (-1, 0, ("cream", 4)), (0, 1, ("cream", 3)), (0, -1, ("cream", 4))):
                    if 0 <= x + dx < W and pic[y + dy, x + dx]:
                        pic[y + dy, x + dx] = c(*q)
        rooted(pic, "stone")
        tufts(pic, [(2, 9), (21, 26)], 5, tall=5)
        return foot(pic)
    return draw


three("spirit-stone", spirit(False))
three("spirit-stone-awake", spirit(True))


def leaning(kind):
    """A carved stone, sunk and leaning, the leaf still clear."""
    W, H = 26, 32
    rows = [(4 - j // 7 - (j == 0) * -3, 17 - j // 9 + (0 if j > 1 else -3 + j)) for j in range(31)]
    pic = worn(W, H, rows, 4, lambda u, v: 4 if v < 0.12 else 3 if u < 0.72 else 2 if u < 0.9 else 1, 5)
    carve(pic, LEAF, 10, 7)
    carve(pic, "#.#.#.#.#.#\n.#.#.#.#.#.", 8, 18, spare=0.25, seed=4)
    crack(pic, ((18, 3), (16, 9), (19, 14)))
    blanket(pic, kind, 81, lambda x, y: 0.8 - 0.09 * y if y < 8 else 0.12 if y < 21 else 0.5, 5, ("stone",))
    if kind == "winter":
        pic = snow(pic, 3, 4, where=lambda x, y: y < 10, least=6)
    rooted(pic, "stone")
    tufts(pic, [(2, 10), (14, 22)], 9, tall=5)
    return foot(pic)


def slab(kind):
    """A fallen carved slab, broken across, the moss closing over it."""
    W, H = 48, 24
    pic = new(W, H)
    for y in range(4, 22):
        for x in range(1, 47):
            a, b = 3 + (20 - y) * 0.35, 44 - (y - 4) * 0.12
            gap = 27 + 2.2 * np.sin(y / 2.1)
            drop = 2 if x > gap else 0
            if a <= x <= b and 4 + drop + h2(x // 4, 1, 4) <= y <= 19 + drop and abs(x - gap) > 1:
                pic[y, x] = c("stone", 4 if y < 14 + drop and x < 25 else 3 if y < 14 + drop else 2 if y < 17 + drop else 1)
    outline(pic)
    carve(pic, KNOT, 10, 7)
    carve(pic, KNOT, 30, 9, spare=0.3, seed=2)
    blanket(pic, kind, 91, lambda x, y: 0.52 if x < 9 or x > 38 else 0.42 if y > 14 else 0.16, 5, ("stone",))
    if kind == "winter":
        pic = snow(pic, 2, 4, least=8, where=lambda x, y: x < 12 or x > 34)
    tufts(pic, [(3, 14), (24, 31), (36, 44)], 9, tall=4)
    return foot(pic)


def kerb(kind):
    """A squat round stone with a star cut in its top, a socket for something long gone."""
    W, H = 30, 26
    pic = new(W, H)
    for y in range(H):
        for x in range(W):
            d = np.hypot((x + 0.5 - 15) / 13, (y + 0.5 - 9) / 7.6)
            if abs(x + 0.5 - 15) < 13 and 9 <= y < 22 and y < 21 + 3 * np.sqrt(max(0, 1 - ((x + 0.5 - 15) / 13) ** 2)) - 1:
                pic[y, x] = c("stone", 3 if x < 10 else 2 if x < 22 else 1)
            if d < 1:
                pic[y, x] = c("stone", 4 if d < 0.86 or x + y < 20 else 3)
    outline(pic)
    for x in range(4, 27):                                      # a worn band round the drum
        if x % 4 and pic[18, x]:
            pic[18, x] = c("stone", 1)
    carve(pic, STAR, 11, 5)
    crack(pic, ((22, 11), (20, 15), (22, 21)))
    blanket(pic, kind, 95, lambda x, y: 0.6 if x < 6 or x > 23 else 0.5 if y > 17 else 0.1, 5, ("stone",))
    if kind == "winter":
        pic = snow(pic, 2, 6, least=6, where=lambda x, y: x < 9 or x > 21)
    tufts(pic, [(3, 11), (18, 26)], 2, tall=4)
    return foot(pic)


three("carved-stone-leaf", leaning)
three("carved-stone-slab", slab)
three("carved-stone-star", kerb)


# ---------------------------------------------------------------- 7. the pool's edge
def pool_root(kind):
    """A root that comes down the bank and drinks from the pool."""
    W, H = 48, 32
    pic, _, _ = wood(W, H, [(((26, 12), (34, 14), (40, 20), (38, 27)), 3.4, 1.8), (((12, 8), (10, 18), (16, 20), (13, 28)), 3.2, 1.8),
                            (((3, 14), (6, 7), (15, 5)), 1.6, 4.4), (((13, 6), (20, 6), (24, 16), (27, 28)), 4.6, 2.6)], SEED + 140, fiss=1.8, mid=2.9)
    outline(pic)
    if kind == "winter":
        pic = snow(pic, 2, 3, least=4, where=lambda x, y: y < 18)
    blanket(pic, kind, 101, lambda x, y: 0.62 - 0.018 * y, 6)
    bank = new(W, H)                                        # the mossy brow of the bank they come out of
    n = noise(W, H, 4, 8)
    for y in range(23):
        for x in range(W):
            d = np.hypot((x + 0.5 - 23) / 22, (y + 0.5 - 11) / 9.5) + 0.4 * (n[y, x] - 0.5)
            if d < 1:
                bank[y, x] = mossy(kind, 4 if y < 6 and x < 30 else 3 if y < 12 else 2 if y < 16 else 1)
    if kind == "winter":
        bank = snow(bank, 4, 6, least=5)
    pic = over(bank, pic)
    fern(pic, 30, 12, 9, kind, 5)
    for a, b, y in ((8, 18, 28), (21, 32, 29), (33, 43, 28), (12, 16, 30), (24, 30, 31)):
        ripple(pic, a, b, y, kind == "winter")
    return pic


def pool_stones(kind):
    """Three round mossy stones and a fern at the water's edge."""
    from scenery_lib import stone
    W, H = 48, 26
    pic = new(W, H)
    stone(pic, 33, 12, 11, 9, 7), stone(pic, 14, 15, 10, 7, 9), stone(pic, 25, 18, 6, 5, 12)
    outline(pic)
    blanket(pic, kind, 111, lambda x, y: 0.95 - 0.075 * (y - 3), 6, ("stone",))
    if kind == "winter":
        pic = snow(pic, 3, 3, least=6)
    fern(pic, 23, 13, 9, kind, 5)
    for a, b, y in ((3, 24, 22), (20, 32, 23), (28, 45, 21), (8, 14, 24), (34, 41, 23)):
        ripple(pic, a, b, y, kind == "winter")
    return pic


three("pool-root", pool_root)
three("pool-stones", pool_stones)


# ---------------------------------------------------------------- 8. the ground
def moss_patch(W, H, seed):
    """Moss over the ground: low round cushions, thick in the middle, loose at the rim."""
    def draw(kind):
        rng = random.Random(seed)
        pic, spots = new(W, H), []
        for _ in range(W * H // 26):
            a, r = rng.uniform(0, 6.283), rng.random() ** 0.6
            rad = rng.uniform(2.2, 5.2) * (1.05 - 0.5 * r)
            spots.append((H / 2 + (H / 2 - rad) * r * np.sin(a), W / 2 + (W / 2 - rad - 1) * r * np.cos(a), rad))
        for cy, cx, rad in sorted(spots):
            for y in range(int(cy - rad), int(cy + rad) + 2):
                for x in range(int(cx - rad * 1.5) - 1, int(cx + rad * 1.5) + 2):
                    u, v = (x + 0.5 - cx) / (rad * 1.45), (y + 0.5 - cy) / (rad * 0.85)
                    d = np.hypot(u, v)
                    if d < 1 and 0 <= y < H and 0 <= x < W:
                        s = 4 if u + 1.4 * v < -0.35 else 3 if v < 0.45 else 2
                        if s == 4 and h2(x, y // 2, seed) > 0.86:
                            s = 5
                        pic[y, x] = mossy(kind, s)
        if kind == "winter":
            for y in range(H):
                for x in range(W):                           # drifts lie over part of it
                    if pic[y, x] and noise_at(x, y, seed) > (0.62 if W > 50 else 0.70):
                        pic[y, x] = 0
        return pic
    return draw


def noise_at(x, y, seed, _c={}):
    if seed not in _c:
        _c[seed] = noise(96, 96, 6, seed + 13)
    return _c[seed][y, x]


three("moss-patch-a", moss_patch(64, 40, 151))
three("moss-patch-b", moss_patch(48, 24, 161))

LEAVES = [grid(t, {"a": ("roof", 0), "b": ("roof", 1), "c": ("roof", 2)}) for t in
          ("bcc.\n.bcb\n..a.", ".cc\nbcb\na..", "ccb\n.ba", "bc.\nccb\n.b.", "cb\nbc\n.a", ".ccb\nbba.")]


def litter(W, H, n, seed):
    """Old leaves on the ground, thick in the middle and thin at the rim."""
    def draw(kind):
        rng = random.Random(seed)
        pic = new(W, H)
        k = n if kind == "green" else int(n * 1.7) if kind == "fall" else int(n * 0.6)
        ramps = {"green": ["bark", "thatch"], "fall": ["amber", "gold", "roof", "bark"], "winter": ["bark", "roof"]}[kind]
        for _ in range(k):
            a, r = rng.uniform(0, 6.283), rng.random() ** 0.62
            x, y = int(W / 2 + (W / 2 - 3) * r * np.cos(a)), int(H / 2 + (H / 2 - 2) * r * np.sin(a))
            one, ramp = rng.choice(LEAVES).copy(), rng.choice(ramps)
            up = {"bark": 2, "thatch": 2, "amber": 1, "gold": 1, "roof": 1}[ramp]
            out = np.zeros_like(one)
            for s in range(3):
                out[one == c("roof", s)] = c(ramp, s + up)
            over(pic, out[:, ::-1] if rng.random() < 0.5 else out, x, y)
        return pic
    return draw


three("leaf-litter-a", litter(48, 32, 58, 5))
three("leaf-litter-b", litter(32, 20, 22, 9))


# ---------------------------------------------------------------- 9. sun shafts
def shafts(W, H, beams, pools, seed):
    """Light falling through the crowns. Not a picture of its own colours: cream 0 to 4 stand for
    five strengths, which the export turns into see through light (LIGHT_ALPHA)."""
    v = np.zeros((H, W))
    yy, xx = np.mgrid[0:H, 0:W]
    for x0, wd, lean, y0, y1, power in beams:            # left edge at the top, width, px right per row
        u0 = ((xx - x0 - lean * yy) // 2).astype(int)        # each two px strand ends at its own height
        t = (yy - y0 + np.vectorize(lambda k: 26 * (h2(int(k), int(x0), seed) - 0.5))(u0)) / (y1 - y0)
        u = (xx - x0 - lean * yy) / (wd * (0.85 + 0.35 * t))
        side = np.clip(np.minimum(u, 1 - u) * wd / 3.0, 0, 1)
        along = np.clip(t * 5, 0, 1) * np.clip((1 - t) * 2.2, 0, 1)
        v += np.where((u > 0) & (u < 1) & (t > 0) & (t < 1), power * (0.45 + 0.55 * np.round(side * 2) / 2) * along, 0)
    for cx, cy, rx, ry, power in pools:
        d = np.hypot((xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry)
        v += np.where(d < 1, power * (0.5 + 0.5 * (d < 0.68)), 0)
    pic = new(W, H)
    for y in range(H):
        for x in range(W):
            if v[y, x] > 0.12:
                pic[y, x] = c("cream", min(3, int(v[y, x] * 4)))
    rng = random.Random(seed)
    for _ in range(W * H // 620):                          # motes, only in the light
        x, y = rng.randrange(W), rng.randrange(H * 7 // 8)
        if v[y, x] > 0.4:
            pic[y, x] = c("cream", 4)
    return pic


for nm, args in {"sun-shafts-a": (128, 160, [(4, 15, 0.36, 0, 150, 0.62), (26, 7, 0.36, 8, 138, 0.42), (40, 22, 0.36, 0, 158, 0.72),
                                             (68, 6, 0.36, 16, 128, 0.4)], [(66, 146, 13, 5, 0.3), (108, 151, 18, 7, 0.36)], 3),
                 "sun-shafts-b": (80, 128, [(4, 17, 0.36, 0, 124, 0.7), (27, 8, 0.36, 10, 106, 0.42)], [(57, 119, 14, 6, 0.36)], 5)}.items():
    if not ONLY or nm in ONLY:
        save(nm, shafts(*args))

#!/usr/bin/env python3
"""conifer-winter-seed: snow caps on the Scots pine and yew pads (note 120 ruling 9, package 7).

Writes objects/pine-winter.png and yew-winter.png, each with -wood and -mass siblings, from
objects/pine.png and yew.png (same sizes and anchors). The needle pads stay as drawn; on
the upper surface of each pad lies a snow cap on the lawn ramp (snow in home-winter; these
pictures are winter only), 1 to 3 px thick, thickest at the pad's middle and tapering to
its tips, following the pad's top contour: the top row lightest (lawn 7), then lawn 5, then
a lilac-blue shade (lawn 3) where the cap meets the needles. A thick cap rises 1 px above the
pad (the snow is the silhouette there). Under the cap's lower edge the needles get a dark
line (needle 1); each cap's end columns keep the drawn outline, so the cap does not
dissolve into snowy ground. Lower pads carry less. Exposed tops of thick limbs (runs of 3 or
more lit roof or bark pixels) get a pixel of snow here and there; the trunk sides none.

A pad top is a needle pixel with sky (or the trunk behind) above it; tops in neighbouring
columns within 3 rows chain into one contour, one cap. The cap follows the contour's upper
envelope, so snow bridges the small notches between a pad's clumps; on a clump's steep
flank it thins to 1 px, and a lone spike keeps its outline. Gust layers: the wood layer is
the original's; the mass map is the original's plus the snow pixels added above the pads
(they bend with their pad).

Deterministic: a fixed seed. Rerun after changing the numbers below, then
`npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

rng = np.random.default_rng(1207)
N = px.INDEX_OF[("needle", 0)]
S = px.INDEX_OF[("lawn", 0)]
CAP = [S + 7, S + 5, S + 3]  # top row lightest, one step darker, the shade step
RAMP = np.array([px.RAMP_OF[i] or "" for i in range(len(px.NAMES))])



def chains(tops):
    """The pad tops as chains: lists of (x, y) left to right, one top per column, each step
    at most 3 rows (over the bumps of a pad's clumps), the nearest top taken."""
    h, w = tops.shape
    open_chains, done = [], []
    for x in range(w):
        ys = list(np.nonzero(tops[:, x])[0])
        nxt = []
        for c in sorted(open_chains, key=lambda c: c[-1][1]):
            near = [y for y in ys if abs(y - c[-1][1]) <= 3]
            if near:
                y = min(near, key=lambda y: abs(y - c[-1][1]))
                ys.remove(y)
                c.append((x, int(y)))
                nxt.append(c)
            else:
                done.append(c)
        nxt += [[(x, int(y))] for y in ys]
        open_chains = nxt
    return done + open_chains


def cap(name, rows_full, rows_less):
    full = px.read_indexed(os.path.join(HERE, name + ".png")).astype(int)
    wood = px.read_indexed(os.path.join(HERE, name + "-wood.png"))
    mass = px.read_indexed(os.path.join(HERE, name + "-mass.png")).astype(int)
    out, mout = full.copy(), mass.copy()
    h, w = full.shape
    needle = RAMP[full] == "needle"
    empty = full == 0
    behind = empty | np.isin(RAMP[full], ["roof", "bark"])  # sky, or the trunk behind
    tops = needle & np.vstack([np.ones((1, w), bool), behind[:-1]])
    caps = 0
    for chain in chains(tops):
        if len(chain) < 4:
            continue
        cols = [x for x, _ in chain]
        top = dict(chain)
        env = dict(top)
        for _ in range(2):  # the envelope bridges the notches between clumps (snow fills them)
            for x in cols[1:-1]:
                env[x] = min(top[x], max(env[x - 1], env[x + 1]))
        most = 1  # lower pads carry less
        if min(top.values()) < rows_full:
            most = 3
        elif min(top.values()) < rows_less:
            most = 2
        if len(cols) < 7:
            most = min(most, 2)
        caps += 1
        dmap = {}
        for i, x in enumerate(cols):
            edge = min(i, len(cols) - 1 - i)
            y = env[x]
            if edge == 0 or y == 0 or not behind[y - 1, x]:
                continue  # the ends keep the outline; a pad above covers; a steep flank
            d = min(most, 1 + (edge >= 2) + (edge >= 3 and len(cols) >= 8))
            steep = [abs(env[x + dx] - y) >= 2 for dx in (-1, 1)]
            if all(steep):
                continue  # a lone spike keeps its outline
            if any(steep):
                d = 1  # a clump's flank: snow slides off, a thin cap
            if d > 1 and rng.random() < 0.12:
                d -= 1
            dmap[x] = d
            steps = [CAP[0], CAP[1], CAP[2]][:d]
            if d == 2 and rng.random() < 0.35:
                steps = [CAP[0], CAP[2]]
            for j, c in enumerate(steps):
                if out[y + j, x] == 0:
                    mout[y + j, x] = mass[top[x], x]  # filled notch: it bends with its pad
                out[y + j, x] = c
            below = y + d
            if needle[below, x]:
                out[below, x] = min(full[below, x], N + 1)  # dark line under the cap
            elif full[below, x] == 0:
                out[below, x] = N  # under a bridged notch, the outline
                mout[below, x] = mass[top[x], x]
        for x, d in dmap.items():  # the thickest middle rises 1 px above the pad
            y = env[x]
            if d == 3 and dmap.get(x - 1) == 3 and dmap.get(x + 1) == 3 and not full[y - 1, x]:
                out[y - 1, x], out[y, x], out[y + 1, x] = CAP[0], CAP[1], CAP[1]
                mout[y - 1, x] = mass[top[x], x]
    limb = np.isin(RAMP[full], ["roof", "bark"]) & ~(mass > 0)
    for y in range(1, h - 1):  # a little snow on exposed thick limbs
        for x in range(1, w - 1):
            run = all(limb[y, xx] and empty[y - 1, xx] for xx in (x - 1, x, x + 1))
            if run and limb[y + 1, x] and rng.random() < 0.6:
                out[y, x] = S + 5
    px.write_indexed(out.astype(np.uint8), os.path.join(HERE, name + "-winter.png"))
    px.write_indexed(wood, os.path.join(HERE, name + "-winter-wood.png"))
    px.write_indexed(mout.astype(np.uint8), os.path.join(HERE, name + "-winter-mass.png"))
    print(name, caps, "caps,", int(((out >= S) & (out <= S + 7)).sum()), "snow px")


cap("pine", 26, 34)
cap("yew", 14, 34)

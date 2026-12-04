#!/usr/bin/env python3
"""young-trees-winter-seed: the young trees in winter (note 120 W1, package 13).

Writes winter siblings for the sapling and bush stages (objects/young-<tree>-<look>-winter.png,
same size and bottom centre anchor as the spring picture, so nothing moves). Seed and sprout
stages stay as they are.

Oak and birch drop their leaves, drawn in the manner of the grown bare trees
(oak-winter-seed.py, birch-winter-seed.py): the drawn trunk below the canopy stays; a leader
and branches grow from its top into the leafy canopy's outline by space colonisation, then a
second, finer growth fills it with one pixel twigs. A twig leaves its branch at 50 degrees at
most. Bark ramp: the leader lit on the left (two pixels on the bush), twigs B3 to B2, tips B1,
and a faint haze of single pixels so the crown has a little mass. The oak keeps two or three
dead leaves; the birch's leader and limbs stay white (limewash) and its twigs droop.

Pine and yew take a little snow on the pad tops, as conifer-winter-seed.py: a lawn ramp cap
(snow in home-winter) following each pad top's upper envelope, a dark needle line under it;
cap ends and lone spikes keep the outline. Thinner than on the grown trees (the pads are
small): lawn 7 in the sky above the pad's outline and a lilac shade on the outline row
(lawn 5 then lawn 3 on a thick middle), so the cap reads on snowy ground, then a dark
needle line.

Deterministic: a fixed seed. Rerun after changing the numbers below, then
`npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

RAMP = np.array([px.RAMP_OF[i] or "" for i in range(len(px.NAMES))])
B = px.INDEX_OF[("bark", 0)]
L = px.INDEX_OF[("leaf", 0)]
WASH = px.INDEX_OF[("limewash", 0)]
N = px.INDEX_OF[("needle", 0)]
S = px.INDEX_OF[("lawn", 0)]
TURN = np.cos(np.radians(50))  # a twig leaves its branch at 50 degrees at most


def trunk_of(full):
    """The drawn trunk: non-leaf pixels joined (4-neighbour) to the bottom row."""
    h, w = full.shape
    wood = (full > 0) & (RAMP[full] != "leaf")
    keep = np.zeros_like(wood)
    keep[-1] = wood[-1]
    while True:
        grown = keep.copy()
        grown[:-1] |= keep[1:]
        grown[1:] |= keep[:-1]
        grown[:, :-1] |= keep[:, 1:]
        grown[:, 1:] |= keep[:, :-1]
        grown &= wood
        if (grown == keep).all():
            return keep
        keep = grown


def bare(name, seed, sag, leaves, white):
    rng = np.random.default_rng(seed)
    full = px.read_indexed(os.path.join(HERE, f"young-{name}.png"))
    h, w = full.shape
    trunk = trunk_of(full)
    crown = (full > 0) & ~trunk
    pic = np.where(trunk, full, 0).astype(np.uint8)
    top = np.nonzero(trunk.any(1))[0][0]
    tx = np.nonzero(trunk[top])[0].mean()
    nodes = [np.array([tx, float(top)])]
    parent = [-1]

    ys, xs = np.nonzero(crown)
    inner = crown.copy()
    inner[1:-1, 1:-1] &= (inner[:-2, 1:-1] & inner[2:, 1:-1] & inner[1:-1, :-2]
                          & inner[1:-1, 2:])
    rys, rxs = np.nonzero(crown & ~inner)
    area = len(xs)

    def scatter(n, yy, xx, j):
        idx = rng.choice(len(xx), min(len(xx), n), replace=False)
        return [np.array([xx[i], yy[i]], float) + rng.uniform(-j, j, 2) for i in idx]

    def grow(points, step, reach, kill, rounds, jitter, droop):
        for _ in range(rounds):
            if not points:
                return
            arr = np.array(nodes)
            pull = {}
            for p in points:
                d = np.hypot(*(arr - p).T)
                k = int(np.argmin(d))
                if d[k] < reach:
                    pull.setdefault(k, []).append((p - arr[k]) / max(d[k], 1e-6))
            if not pull:
                return
            for k, dirs in pull.items():
                v = np.mean(dirs, 0)
                v = v / max(np.hypot(*v), 1e-6) + rng.uniform(-jitter, jitter, 2)
                v = v / np.hypot(*v) + droop
                v = v / np.hypot(*v)
                if parent[k] >= 0:
                    hd = nodes[k] - nodes[parent[k]]
                    hd = hd / np.hypot(*hd)
                    if v @ hd < TURN:
                        side = v - (v @ hd) * hd
                        side = side / max(np.hypot(*side), 1e-6)
                        v = TURN * hd + np.sqrt(1 - TURN * TURN) * side
                nodes.append(nodes[k] + step * v)
                parent.append(k)
            arr = np.array(nodes)
            points[:] = [p for p in points if np.min(np.hypot(*(arr - p).T)) > kill]

    # The branches: few points, so a leader and a handful of limbs.
    pts = scatter(max(6, area // 14), ys, xs, 0.4) + scatter(max(4, len(rxs) // 6), rys, rxs, 0)
    grow(pts, 1.2, 12.0, 2.0, 60, 0.25, np.zeros(2))
    branches = len(nodes)
    fine = scatter(area // 3, ys, xs, 0.4) + scatter(len(rxs) // 2, rys, rxs, 0)
    grow(fine, 1.0, 4.0, 1.3, 40, 0.35, sag)

    weight = [1] * len(nodes)
    for k in range(branches - 1, 0, -1):
        weight[parent[k]] += weight[k]
    child = np.zeros(len(nodes), int)
    for k in range(1, len(nodes)):
        child[parent[k]] += 1
    heavy = max(weight[1:branches] or [1])
    twig = np.zeros_like(crown)

    def put(x, y, idx, outer):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < w and 0 <= y < h and not trunk[y, x]:
            if pic[y, x] == 0 or (RAMP[pic[y, x]] == "bark" and pic[y, x] > idx
                                  and RAMP[idx] == "bark") or RAMP[idx] == "limewash":
                pic[y, x] = idx
            twig[y, x] |= outer

    wide = w >= 26  # the bush: a two pixel leader
    lit, shade, mid = ((WASH + 6, WASH + 1, WASH + 5) if white else (B + 4, B + 2, B + 3))
    for k in range(1, len(nodes)):
        a, b = nodes[parent[k]], nodes[k]
        wk = weight[k]
        n = int(np.ceil(np.hypot(*(b - a)) * 2)) + 1
        for t in np.linspace(0, 1, n):
            x, y = a + (b - a) * t
            if k < branches and wk >= heavy * 0.45:
                if wide:
                    put(x - 0.5, y, lit, False)
                    put(x + 0.5, y, shade, False)
                else:
                    put(x, y, mid, False)
            elif k < branches and wk >= 4:
                put(x, y, (WASH + 5) if white else B + 3, False)
            elif k >= branches:
                put(x, y, B + (1 if child[k] == 0 else 2), True)
            else:
                put(x, y, B + 2, True)

    near = np.zeros_like(crown)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            near |= np.roll(np.roll(twig, dy, 0), dx, 1)
    haze = crown & near & (pic == 0) & (rng.random(crown.shape) < 0.2)
    pic[haze] = B + rng.choice([3, 4, 4, 5], haze.shape)[haze]

    tips = [k for k in range(branches, len(nodes)) if child[k] == 0]
    put_leaves = 0
    for k in rng.choice(tips, min(leaves, len(tips)), replace=False) if leaves else []:
        x, y = (int(round(v)) for v in nodes[k])
        if 0 <= x < w and 0 <= y + 1 < h and crown[y + 1, x] and not trunk[y + 1, x]:
            pic[y + 1, x] = L + int(rng.choice([2, 3, 4]))
            put_leaves += 1
    px.write_indexed(pic, os.path.join(HERE, f"young-{name}-winter.png"))
    print(f"young-{name}-winter: {len(nodes) - 1} nodes, {put_leaves} leaves")


def chains(tops):
    """Pad tops as chains left to right, one top per column, steps of at most 3 rows."""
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


def snow(name, seed, rows_two, limit):
    """Snow caps on the pad tops: 2 px on pads whose top is above `rows_two`, else 1 px,
    never more than `limit`; as conifer-winter-seed.py."""
    rng = np.random.default_rng(seed)
    full = px.read_indexed(os.path.join(HERE, f"young-{name}.png")).astype(int)
    out = full.copy()
    h, w = full.shape
    needle = RAMP[full] == "needle"
    behind = (full == 0) | np.isin(RAMP[full], ["roof", "bark"])
    tops = needle & np.vstack([np.ones((1, w), bool), behind[:-1]])
    caps = 0
    for chain in chains(tops):
        if len(chain) < 3:
            continue
        cols = [x for x, _ in chain]
        top = dict(chain)
        env = dict(top)
        for _ in range(2):
            for x in cols[1:-1]:
                env[x] = min(top[x], max(env[x - 1], env[x + 1]))
        most = min(limit, 2 if min(top.values()) < rows_two else 1)
        caps += 1
        for i, x in enumerate(cols):
            edge = min(i, len(cols) - 1 - i)
            y = env[x]
            if edge == 0 or (y > 0 and not behind[y - 1, x]):
                continue  # the ends keep the outline; a pad above covers
            steep = [abs(env[x + dx] - y) >= 2 for dx in (-1, 1)]
            if all(steep):
                continue  # a lone spike keeps its outline
            d = 1 if any(steep) or edge < 2 else most
            if d > 1 and rng.random() < 0.15:
                d -= 1
            # The cap sits on the pad: lawn 7 in the sky above the outline, the outline row
            # a lilac shade (lawn 4, so the cap reads on snowy ground), on a thick middle
            # lawn 5 then lawn 3; then a dark needle line. At the picture's top row the cap
            # starts on the outline.
            steps = [S + 7, S + 4] if d == 1 else [S + 7, S + 5, S + 3]
            y0 = y - 1 if y > 0 and full[y - 1, x] == 0 else y
            for j, c in enumerate(steps):
                if y0 + j < h and (y0 + j < y or needle[y0 + j, x]):
                    out[y0 + j, x] = c
            line = y0 + len(steps)
            if line < h and needle[line, x]:
                out[line, x] = min(full[line, x], N + 1)
    px.write_indexed(out.astype(np.uint8), os.path.join(HERE, f"young-{name}-winter.png"))
    print(f"young-{name}-winter: {caps} caps, {int(((out >= S) & (out <= S + 7)).sum())} snow px")


bare("oak-sapling", 1301, np.zeros(2), 2, False)
bare("oak-bush", 1302, np.zeros(2), 3, False)
bare("birch-sapling", 1303, np.array([0.0, 0.3]), 0, True)
bare("birch-bush", 1304, np.array([0.0, 0.3]), 0, True)
snow("pine-sapling", 1305, 9, 2)
snow("pine-bush", 1306, 14, 2)
snow("yew-sapling", 1307, 6, 2)
snow("yew-bush", 1308, 6, 2)

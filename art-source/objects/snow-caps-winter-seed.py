#!/usr/bin/env python3
"""snow-caps-winter-seed: snow on the thatch, fence and wall tops (note 120 ruling 9, package 8).

Writes the winter siblings (same sizes and anchors) of objects/cottage.png, fence-post.png,
fence-post-v2.png, fence-rail.png and the six drystone-wall pieces. Snow is on the lawn ramp
(snow in home-winter; these pictures are winter only). Same method as conifer-winter-seed.py:
lawn 7 on top, lawn 5, a lilac-blue lawn 3 shade, the drawn outline kept at cap ends and
below the cap.

Cottage: the main roof (rows 5 to 28) carries a blanket, lawn 7 over the ridge (the ridge
rows are a clean white line, the outline above them kept), lawn 5 and lawn 3 toward the
shadow (right) side and along the blanket's ragged lower edge. The lower tier has a broken
lip of overhanging snow at the eaves with a dark thatch line under it, a few gaps where
thatch shows, and a small cap on the porch roof; the chimney top gets a 2 px cap. Only thatch
pixels (and the chimney top) change, so the walls, door and windows, and with them
cottage-lit.png, are untouched. Fence: a 1 to 2 px cap on each post top, a 1 px snow line on
each rail's top. Wall (W8: patchy): a 0 to 3 px cap along the top stones from seeded smooth noise, with bare
stretches; the edge
columns get a 1 px cap so pieces tile; the side pieces (seen from above) get their lit stone
pixels snowed, per pixel, so they tile too.

Stumps and rocks (package 23): `rock_cap` snows the top envelope of each stump, log, boulder,
rock and standing stone: the topmost row of each column is the drawn outline and stays, the 1 to
3 rows under it become lawn 7, 5, 3 (thickest mid top, 1 px at the ends and on steep
edges, a little ragged, one step darker on the right third). The stump's flat cut face is
covered the same way, so its top rows read as snow with the rings showing lower. The small
pebbles get a 1 px fleck on their top centre. No object here has a lit or gust layer.

Deterministic: a fixed seed. Rerun after changing the numbers, then `npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

rng = np.random.default_rng(1208)
S = px.INDEX_OF[("lawn", 0)]
T0 = px.INDEX_OF[("thatch", 0)]
K0 = px.INDEX_OF[("stone", 0)]
RAMP = np.array([px.RAMP_OF[i] or "" for i in range(len(px.NAMES))])
STEP = np.array([int(px.NAMES[i].split()[-1]) if px.RAMP_OF[i] else 0 for i in range(len(px.NAMES))])


def load(n):
    return px.read_indexed(os.path.join(HERE, n + ".png")).astype(int)


def save(a, n):
    px.write_indexed(a.astype(np.uint8), os.path.join(HERE, n + "-winter.png"))


def cottage():
    a = load("cottage")
    out = a.copy()
    h, w = a.shape
    thatch = (RAMP[a] == "thatch") & (STEP[a] > 0)
    # the ragged lower edge of the blanket on the main roof
    xs = np.arange(w)
    edge = 27 + np.round(1.8 * np.sin(xs / 5.0) + 1.3 * np.sin(xs / 2.3 + 1) + rng.integers(-1, 2, w))
    # the porch roof's small cap: thatch in the porch region down to 3 rows from its top
    for y in range(5, 38):
        for x in range(w):
            if not thatch[y, x]:
                continue
            snow = False
            if y <= edge[x] and not (y > 21 and rng.random() < 0.10 and y >= edge[x] - 3):
                snow = True  # the main roof; a few notches in the lower edge
            if snow:
                s = a[y, x]
                v = S + 7
                right = x >= 78
                low = y >= edge[x] - 1
                if x >= 97 or (right and x >= 86 and (x + y) % 2 == 0):
                    v = S + 5  # the shadow side: a dither, then solid
                if low:
                    v = S + 5 if not right else S + 3
                elif STEP[s] <= 3 and rng.random() < 0.35:
                    v = S + 5  # a thatch course shows faintly
                if y in (5, 6):
                    v = S + 7  # the ridge: a clean white line
                out[y, x] = v
    # the lip of overhanging snow at the eaves of the lower tier, broken, with thatch under it
    x = 0
    while x < w:
        run = int(rng.integers(4, 10))
        if rng.random() < 0.62:
            for xx in range(x, min(w, x + run)):
                tops = [yy for yy in range(34, 40) if thatch[yy, xx]]
                if not tops:
                    continue
                bottom = max(tops)  # the last thatch row above the outline
                d = 2 + (1 if run >= 7 and xx % 3 else 0)
                for j in range(d):
                    yy = bottom - d + j
                    if thatch[yy, xx]:
                        out[yy, xx] = S + 7 if j == 0 else S + 5
                if thatch[bottom - d + d, xx]:
                    out[bottom - d + d, xx] = px.INDEX_OF[("thatch", 1)]  # the shade line
        x += run
    # the porch roof: a small cap along its top rows
    for xx in range(57, 100):
        col = [yy for yy in range(28, 37) if thatch[yy, xx] and RAMP[a[yy - 1, xx]] != "thatch"]
        for y0 in col:
            if y0 < 30:
                continue
            out[y0, xx] = S + 7
            if thatch[y0 + 1, xx] and rng.random() < 0.8:
                out[y0 + 1, xx] = S + 5
    # the chimney top
    for xx in range(79, 85):
        if a[0, xx] and a[2, xx]:
            if xx in (80, 81, 82, 83):
                out[0, xx], out[1, xx] = S + 7, S + 5
    bare_rose(a, out)
    save(out, "cottage")
    print("cottage", int((out != a).sum()), "px")


def bare_rose(a, out):
    """W8: the climbing rose (leaf and cloth pixels in x 38..56, y 43..64) is bare in winter.

    Leaves and flowers take the wall behind them (the nearest non-rose pixel on the row); the
    drawn bark stems stay; a thin bark 3 stem follows the rose's own centre line, a few
    twigs branch from it, and two dark hips (cloth 2) hang at twig ends. Only the rose's own
    pixels change, so cottage-lit.png (a separate 4 by 8 lamp sprite) is unaffected.
    """
    X0, X1, Y0, Y1 = 38, 56, 43, 64
    rose = np.zeros(a.shape, bool)
    for y in range(Y0, Y1 + 1):
        for x in range(X0, X1 + 1):
            if RAMP[a[y, x]] in ("leaf", "cloth"):
                rose[y, x] = True
    for y in range(Y0, Y1 + 1):
        for x in range(X0, X1 + 1):
            if rose[y, x]:
                for d in range(1, 20):
                    for xx in (x - d, x + d):
                        if X0 - 2 <= xx <= X1 + 2 and not rose[y, xx] and RAMP[a[y, xx]] not in ("bark", "leaf", "cloth"):
                            out[y, x] = a[y, xx]
                            break
                    else:
                        continue
                    break
    B3, B2 = px.INDEX_OF[("bark", 3)], px.INDEX_OF[("bark", 2)]
    ys = np.arange(44, 65)
    cx = []
    for y in ys:
        xs = [x for x in range(X0, X1 + 1) if RAMP[a[y, x]] in ("leaf", "cloth", "bark") and a[y, x]]
        cx.append(np.mean(xs) if xs else np.nan)
    cx = np.array(cx)
    ok = ~np.isnan(cx)
    cx = np.interp(ys, ys[ok], cx[ok])
    cx = np.convolve(np.pad(cx, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    for y, c in zip(ys, cx):
        x = int(round(c))
        out[y, x] = B3
    # twigs: short diagonals off the stem, in the old leaf clumps
    twigs = [(46, -1), (47, -2), (45, 1), (51, -1), (52, -2), (50, 1), (51, 2), (57, 1), (58, 2), (56, -1)]
    cmap = dict(zip(ys.tolist(), [int(round(c)) for c in cx]))
    for y, dx in twigs:
        x = cmap[y] + dx
        out[y, x] = B2
    for y, dx in ((44, -3), (52, 3)):
        out[y, cmap[y] + dx] = B3
    for y, dx in ((47, -3), (51, 3)):  # the hips
        out[y, cmap[y] + dx] = px.INDEX_OF[("cloth", 2)]


def post(name):
    a = load(name)
    out = a.copy()
    cols = [x for x in range(a.shape[1]) if a[0, x]]
    mid = cols[len(cols) // 2]
    out[0, mid] = S + 7
    for x in cols:
        out[1, x] = S + 7 if a[1, x] and a[1, x] != a[0, 0] and px.RAMP_OF[a[1, x]] else a[1, x]
    for x in range(mid - 1, mid + 2):
        out[2, x] = S + 5
    save(out, name)
    print(name, int((out != a).sum()), "px")


def rail():
    a = load("fence-rail")
    out = a.copy()
    for y in (5, 14):  # the outline row above each rail's lit top becomes the snow line
        out[y, :] = S + 7
    save(out, "fence-rail")
    print("fence-rail", int((out != a).sum()), "px")


def wall(name):
    a = load(name)
    out = a.copy()
    h, w = a.shape
    if name.startswith("drystone-wall-side"):  # from above: lit stone pixels snowed, per pixel
        for y in range(h):
            for x in range(w):
                v = a[y, x]
                if RAMP[v] == "stone" and STEP[v] >= 2 and (x * 7 + y * 13) % 10 < 8:
                    out[y, x] = S + (7 if STEP[v] >= 3 else 5)
        save(out, name)
        print(name, int((out != a).sum()), "px")
        return
    top = [next((y for y in range(h) if a[y, x]), -1) for x in range(w)]
    # W8: patchy cap. Seeded smooth noise per piece (the same seed per name, so a rerun is
    # identical); the edge columns stay 1 px so neighbouring pieces join.
    r = np.random.default_rng(1208 + sum(map(ord, name)))
    n = np.convolve(np.pad(r.normal(size=w), 2, mode="wrap"), np.ones(5) / 5, mode="valid")
    n = (n - n.mean()) / (n.std() + 1e-9)
    for x in range(w):
        y = top[x]
        if y < 1:
            continue
        nb = [top[xx] for xx in (x - 1, x + 1) if 0 <= xx < w and top[xx] >= 0]
        edge = x in (0, w - 1)
        steep = any(abs(n_ - y) >= 2 for n_ in nb)
        v = n[x] + 0.4 * r.normal()
        d = 0 if v < -0.55 else 1 if v < 0.15 else 2 if v < 0.9 else 3
        if edge:
            d = 1
        elif steep:
            d = min(d, 1)
        rows = [S + 7, S + 5, S + 3][:d]
        for j, c in enumerate(rows):
            out[y - 1 + j, x] = c
        below = y - 1 + d
        if d and RAMP[a[below, x]] == "stone" and STEP[a[below, x]] > 1:
            out[below, x] = px.INDEX_OF[("stone", 1)]  # the dark line under the cap
    save(out, name)
    print(name, int((out != a).sum()), "px")


def rock_cap(name, thick=3, fleck=False):
    a = load(name)
    out = a.copy()
    h, w = a.shape
    top = [next((y for y in range(h) if a[y, x]), -1) for x in range(w)]
    cols = [x for x in range(w) if top[x] >= 0]
    x0, x1 = cols[0], cols[-1]
    r = np.random.default_rng(1208 + sum(map(ord, name)))
    for x in cols:
        y = top[x]
        t = (x - x0 + 0.5) / (x1 - x0 + 1)
        nb = [top[xx] for xx in (x - 1, x + 1) if 0 <= xx < w and top[xx] >= 0]
        steep = any(abs(n_ - y) >= 2 for n_ in nb)
        if fleck:
            d = 1 if abs(t - 0.5) < 0.2 else 0
        else:
            d = 1 + int(round((thick - 1) * np.sin(np.pi * t) + r.normal() * 0.5))
            d = max(1, min(thick, d))
            if steep or x in (x0, x1):
                d = 1
        for j in range(d):
            if y + 1 + j >= h or not a[y + 1 + j, x]:
                break
            v = S + (7, 5, 3)[j]
            if t > 0.66 and j > 0:
                v = S + 3
            elif t > 0.66:
                v = S + 5 if x % 2 else S + 7
            out[y + 1 + j, x] = v
    save(out, name)
    print(name, int((out != a).sum()), "px")


cottage()
for n in ("fence-post", "fence-post-v2"):
    post(n)
rail()
for n in ("drystone-wall", "drystone-wall-v2", "drystone-wall-end-l", "drystone-wall-end-r",
          "drystone-wall-side", "drystone-wall-side-v2"):
    wall(n)
for n, t in (("stump", 3), ("stump-large", 3), ("stump-felled", 3), ("stump-felled-birch", 3),
             ("stump-felled-pine", 3), ("stump-felled-yew", 3), ("log-hollow", 3), ("boulder", 3),
             ("boulder-big-a", 3), ("boulder-big-b", 3), ("rock", 3), ("standing-stone", 2)):
    rock_cap(n, t)
for n in ("stone-a", "stone-b", "stone-c", "stone-d"):
    rock_cap(n, 1, fleck=True)

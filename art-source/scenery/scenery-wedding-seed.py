"""The village wedding on the green, two evening lanterns and the snow on two roofs (note 147, W2b).

- `wedding-arch`, `-garland`, `-runner`: greenery on withies as the fair's arch, in each season's
  flowers; evergreen, red berries and snow in winter. `wedding-candles` stand in winter only.
- `well-lit`, `stall-lit`: a lantern hung on the square's well and stall, over the approved picture.
- `wintered()`: the inn's turf, the hall forecourt's grass and the fisher's reeds had kept their summer greens in winter.
  They take the ramp and the frost of their neighbours, and the forecourt's hard ends are broken up.

Run once: python3 art-source/scenery/scenery-wedding-seed.py. The PNGs are the source.
"""
import math
import os

import numpy as np

from scenery_lib import I, c, h2, new, over, px

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SEASONS = ("spring", "summer", "fall", "winter")
# Petal, middle: tulips and blossom, poppies and roses, dahlias and zinnias, holly berries.
FLOWERS = {
    "spring": [(("blossom", 1), ("gold", 3)), (("linen", 4), ("gold", 3)), (("root", 5), ("cream", 4))],
    "summer": [(("cloth", 4), ("gold", 4)), (("linen", 4), ("gold", 3)), (("bloom", 2), ("amber", 2))],
    "fall": [(("amber", 3), ("gold", 1)), (("root", 4), ("gold", 4)), (("cream", 4), ("amber", 2))],
    "winter": [(("cloth", 3), ("cloth", 5)), (("linen", 4), ("linen", 4)), (("cloth", 3), ("cloth", 5))],
}


def read(rel):
    return px.read_indexed(os.path.join(SRC, rel))


def save(idx, rel):
    px.write_indexed(idx, os.path.join(SRC, rel))


def dot(a, x, y, v):
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = v


def leaves(a, spots, season, salt, r=(4.0, 3.1)):
    """Tufts of leaf along `spots`, lit from the upper left, a dark edge below, snow in winter."""
    ramp = "needle" if season == "winter" else "crop"
    H, W = a.shape
    mark = np.zeros((H, W), bool)
    for k, (x, y) in enumerate(spots):
        rx, ry = r if k % 3 != 1 else (r[0] - 1, r[1] - 0.6)
        x, y = x + 1.4 * (h2(k, 1, salt) - 0.5), y + 1.4 * (h2(k, 2, salt) - 0.5)
        for yy in range(max(0, int(y - 5)), min(H, int(y + 6))):
            for xx in range(max(0, int(x - 6)), min(W, int(x + 7))):
                d = ((xx + 0.5 - x) / rx) ** 2 + ((yy + 0.5 - y) / ry) ** 2 + 0.5 * (h2(xx, yy, k) - 0.5)
                if d < 1:
                    q = xx - x + (yy - y) * 1.4
                    a[yy, xx] = c(ramp, (4 if q < -1.4 else 3 if q < 1.6 else 2) + (h2(xx // 2, yy // 2, k) > 0.86))
                    mark[yy, xx] = True
    p = np.pad(mark, 1)
    for yy, xx in zip(*np.nonzero(mark)):
        if not p[yy + 2, xx + 1] or not p[yy + 1, xx + 2]:
            a[yy, xx] = c(ramp, 1)
        elif season == "winter" and not p[yy, xx + 1] and h2(xx // 2, yy, salt) < 0.75:
            a[yy, xx] = c("cream", 4)


def bloom(a, x, y, kind, small=False):
    petal, middle = kind
    x, y = int(round(x)), int(round(y))
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
        dot(a, x + dx, y + dy, c(*petal))
    if not small:
        dot(a, x + 1, y + 1, c(petal[0], max(0, petal[1] - 1)))
    dot(a, x, y, c(*middle))


def post(a, x, y0, y1, w=3):
    for y in range(y0, y1 + 1):
        for i in range(w):
            a[y, x + i] = c("post", (4, 3, 1)[i] if h2(x + i, y // 3, 4) > 0.15 else 2)


def arch(season):
    a = new(56, 62)
    post(a, 5, 20, 61), post(a, 48, 20, 61)
    hoop = [(28 + 21.5 * math.cos(t), 24 + 17 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 23)]
    sides = [(6.5 + (k % 2) * 1.5, 25 + 4.6 * k) for k in range(6)] + [(49 + (k % 2) * 1.5, 25 + 4.6 * k) for k in range(6)]
    leaves(a, hoop + sides, season, 5)
    kinds = FLOWERS[season]
    for k, (x, y) in enumerate(hoop):
        if k % 2:
            bloom(a, x, y, kinds[(k // 2) % 3])
    for k, (x, y) in enumerate(sides):
        if k % 2:
            bloom(a, x, y, kinds[k % 3], True)
    for x, k in ((25, 0), (28, 1), (31, 2), (28, 0)):      # the posy at the crown
        bloom(a, x, 7 + (x == 28) * (2 if k else -2), kinds[k])
    for side, x in ((-1, 25), (1, 31)):                     # its ribbon
        for j in range(7):
            dot(a, x + side * (j // 3), 11 + j, c("linen", 4 if j % 3 else 3))
    return a


def garland(season):
    """A swag between two posts, the bunting's own width, so that runs of it join."""
    a = new(68, 44)
    post(a, 1, 6, 43), post(a, 64, 6, 43)
    swag = [(2.5 + 63 * k / 17, 10 + 11 * math.sin(math.pi * k / 17)) for k in range(18)]
    leaves(a, swag, season, 9, (3.3, 2.5))
    kinds = FLOWERS[season]
    for k, (x, y) in enumerate(swag):
        if k % 3 == 1:
            bloom(a, x, y, kinds[(k // 3) % 3], k % 2 == 0)
    for x in (2, 65):
        bloom(a, x, 7, kinds[0])
    return a


def runner(season):
    """A linen cloth on the grass from one of the pair to the other, petals or sprigs strewn on it."""
    W, H = 144, 22
    a = new(W, H)
    for x in range(W):
        lift = int(round(0.9 * math.sin(x / 13)))
        for y in range(3 + lift, 18 + lift):
            edge = y in (3 + lift, 17 + lift)
            fold = h2(x // 9, 0, 3) < 0.35 and x % 9 in (0, 1)
            a[y, x] = c("linen", 2 if edge or x in (0, W - 1) else 3 if fold or h2(x // 3, y // 2, 8) < 0.16 else 4)
        for y in (5 + lift, 15 + lift):
            a[y, x] = c("gold", 3) if x % 4 else c("gold", 2)
    kinds = FLOWERS[season]
    for k in range(74):
        x, y = int(h2(k, 1, 21) * (W - 2)), int(h2(k, 2, 22) * (H - 1))
        petal = kinds[k % 3][0]
        if petal == ("linen", 4):
            petal = ("needle", 4) if season == "winter" else kinds[0][0]
        dot(a, x, y, c(*petal))
        if k % 3 == 0:
            dot(a, x + 1, y, c(petal[0], max(0, petal[1] - 1)))
    return a


def candles():
    a = new(16, 34)
    for y in range(12, 32):
        a[y, 7], a[y, 8] = c("gold", 3), c("gold", 1)
    for x in range(4, 12):
        a[32, x], a[33, x] = c("gold", 2), c("gold", 0)
    for x in range(2, 14):
        a[12, x], a[13, x] = c("gold", 4 if x < 8 else 3), c("gold", 1)
    for x, top in ((2, 5), (7, 2), (12, 5)):
        for y in range(top, 12):
            a[y, x], a[y, x + 1] = c("cream", 4), c("cream", 3)
        a[top - 1, x], a[top - 2, x] = c("bloom", 2), c("bloom", 1)
    leaves(a, [(4, 16), (8, 17), (12, 16)], "winter", 14, (2.8, 2.2))
    bloom(a, 8, 16, FLOWERS["winter"][0], True)
    return a


LANTERN = ["-kk-", "kkkk", "kabk", "kbbk", "kabk", "kkkk"]


def hung():
    legend = {"k": c("trim", 0), "a": c("bloom", 2), "b": c("bloom", 1)}
    for name, x, y in (("well", 10, 14), ("stall", 39, 15)):
        pic = read(f"objects/{name}.png")
        out = new(pic.shape[1], pic.shape[0])
        for j, row in enumerate(LANTERN):
            for i, ch in enumerate(row):
                if ch != "-":
                    out[y + j, x + i] = legend[ch]
        save(out, f"objects/{name}-lit.png")


def wintered():
    inn = read("objects/inn-winter.png")
    for y, x in zip(*np.nonzero(inn)):
        ramp, step = px.RAMP_OF[inn[y, x]], px.STEP_OF[inn[y, x]]
        if ramp == "turf":
            inn[y, x] = c("needle", min(4, step + 1))
            if h2(x // 2, y // 2, 31) < 0.3:
                inn[y, x] = c("lawn", 4 + (h2(x, y, 32) < 0.5))
    save(inn, "objects/inn-winter.png")
    hut = read("objects/fisher-hut-winter.png")              # its reeds stand dry
    for y, x in zip(*np.nonzero(hut)):
        if px.RAMP_OF[hut[y, x]] == "grass":
            hut[y, x] = c("thatch", min(6, px.STEP_OF[hut[y, x]] + 2))
    save(hut, "objects/fisher-hut-winter.png")
    for state in ("ruined", "restored"):
        rel = f"objects/long-table-forecourt-{state}-winter.png"
        a = read(rel)
        H, W = a.shape
        for y, x in zip(*np.nonzero(a)):
            ramp = px.RAMP_OF[a[y, x]]
            if ramp in ("grass", "leaf"):                    # dry stalks through the snow
                a[y, x] = c("thatch", 5) if h2(x, y // 3, 33) < 0.4 else c("lawn", 4)
        for y in range(H):
            for x in list(range(17)) + list(range(W - 17, W)):
                if not a[y, x] or px.RAMP_OF[a[y, x]] != "lawn":
                    continue
                far = min(x, W - 1 - x)
                reach = 1 + 6 * (1 + math.sin(y / 5.5 + (x > 50) * 2)) + 3 * h2(y // 2, x > 50, 35)
                if far < reach:
                    a[y, x] = 0
        save(a, rel)


if __name__ == "__main__":
    for s in SEASONS:
        tail = "" if s == "summer" else f"-{s}"
        save(arch(s), f"scenery/wedding-arch{tail}.png")
        save(garland(s), f"scenery/wedding-garland{tail}.png")
        save(runner(s), f"scenery/wedding-runner{tail}.png")
    save(candles(), "scenery/wedding-candles.png")
    hung()
    wintered()

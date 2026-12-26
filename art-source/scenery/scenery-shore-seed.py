"""Seed for package A5's shore: the pier and dock, the tide bridge, driftwood, the old hull, the
fisher's gear, dune plants and sea rocks (note 147). Frozen: the PNGs had a hand pass.
`python3 scenery-shore-seed.py <folder>` writes a trial."""
import math
import random

import numpy as np

from scenery_lib import (c, crack, curve, foot, grid, h2, new, noise, outline, over, px, save,
                         snow, stone, wood)
from scenery_shapes import beam, dot, line, poly, rect

T = {k: c("timber", k) for k in range(5)}
S = {k: c("stone", k) for k in range(5)}
SAND = [c("siding", 6), c("thatch", 7)]
KINDS = (("green", ""), ("winter", "-winter"))


def ramp_of(v):
    return px.RAMP_OF[v] if v else ""


def drift(pic, spans, high=3):
    """Blown sand over the foot of a thing on the beach: low mounds on the bottom rows, a broken
    line of shade where they end."""
    h, w = pic.shape
    for x0, x1, up in spans:
        for x in range(max(0, x0), min(w, x1 + 1)):
            t = (x - x0) / max(1, x1 - x0)
            n = int(round(up * high * math.sin(math.pi * t) ** 0.7))
            for k in range(n):
                pic[h - 1 - k, x] = SAND[0 if k == 0 and h2(x // 4, 1, w) > 0.45 else 1]
            up_ = pic[h - 1 - n, x] if 0 < n < h else 0
            if up_ and up_ not in SAND:                    # its own shade, where wood meets sand
                pic[h - n:h - n + min(2, n), x] = SAND[0]
    return pic


def wetfoot(pic, line_y, band=3, foam=True, weed=True):
    """The tide's mark: a dark band with weed above the water line, then foam round the foot."""
    h, w = pic.shape
    stony = set(S.values())
    for x in range(w):
        y0 = line_y(x)
        col = np.nonzero(pic[:, x])[0]
        if not len(col):
            continue
        for y in range(max(0, y0 - band), h):
            if pic[y, x] in stony and pic[y, x] != S[0]:
                pic[y, x] = S[max(1, px.STEP_OF[pic[y, x]] - 2)]
                if weed and y >= y0 - band + int(2 * h2(x // 2, 5, w)) and h2(x // 2, y // 2, 4) > 0.55:
                    pic[y, x] = c("moss", 1 if h2(x, y, 6) > 0.4 else 2)
        pic[y0 + 1:, x] = 0
    if foam:
        m = np.nonzero(pic.any(axis=0))[0]
        a, b = m[0], m[-1]
        for x in range(a - 2, b + 3):
            if not 0 <= x < w:
                continue
            y0 = line_y(min(b, max(a, x)))
            y = y0 + 1 if a <= x <= b else y0 - 1
            if 0 <= y < h and pic[y, x] == 0:
                pic[y, x] = c("water", 7 if h2(x // 3, 2, w) > 0.18 else 6)
            if y + 1 < h and h2(x // 4, 3, w) > 0.45 and a < x < b:
                pic[y + 1, x] = c("water", 6)
    return pic


# ---------------------------------------------------------------- 1. the pier and the dock
def deck(tiles, rows, seed, mossy=False):
    """Planks across the way, weathered grey, three to a tile, their ends uneven."""
    W, H = tiles * 16 + 8, rows * 16
    pic = new(W, H)
    y, k = 0, 0
    while y < H:
        hh = (5, 6, 5)[k % 3]
        a, b = 4 + int(h2(k, 1, seed) * 2.4) - 1, W - 5 - int(h2(k, 2, seed) * 2.4) + 1
        tone = (3, 3, 2, 3)[int(h2(k, 3, seed) * 4)]
        cut = 14 + int(h2(k, 4, seed) * (W - 28))         # a butt joint
        for x in range(a, b + 1):
            for i in range(hh):
                s = tone + (1 if i == 0 else 0) - (1 if i == hh - 2 else 0)
                if i in (1, 2) and h2((x + 5 * k) // 7, i + 3 * k, seed) > 0.72:
                    s -= 1
                pic[y + i, x] = T[0] if i == hh - 1 or x in (a, b) else T[max(1, min(4, s))]
            if x == cut and tiles > 2:
                pic[y:y + hh, x] = T[1]
        for x in (a + 4, b - 4, W // 2 - 1) + ((cut - 3, cut + 3) if tiles > 2 else ()):
            pic[y + 1, x] = T[1]
        if mossy:
            for x in range(a + 1, b):
                e = min(x - a, b - x)
                if h2(x // 3, y // 5, seed + 7) > 0.55 + e * 0.05:
                    pic[y + hh - 2, x] = c("moss", 1 if h2(x, y, 3) > 0.5 else 2)
        y += hh
        k += 1
    return pic


def post(pic, x, y, ln, winter=False, tall=0):
    """A pile: a lit cut top, a round shaft down to the water, its ring. (x, y) its top left."""
    rect(pic, x, y, 6, 4 + ln, T[0])
    rect(pic, x + 1, y + 1, 4, 2, T[4])
    dot(pic, x + 4, y + 2, T[3])
    for i, s in enumerate((3, 3, 2, 1)):
        rect(pic, x + 1 + i, y + 4, 1, ln - 1, T[s])
    rect(pic, x + 1, y + 1 + ln, 4, 2, c("moss", 0))     # the tide's mark
    dot(pic, x, y, 0), dot(pic, x + 5, y, 0)
    for i in range(-1, 7):
        yy = y + 4 + ln - (1 if i in (-1, 6) else 0)
        if 0 <= yy < pic.shape[0] and 0 <= x + i < pic.shape[1]:
            pic[yy, x + i] = c("water", 6 if i % 4 else 7)
    if winter:
        rect(pic, x + 1, y + 1, 4, 2, c("lawn", 7)), rect(pic, x + 1, y + 3, 4, 1, c("lawn", 1))
    return pic


def snowed_deck(pic, seed):
    """Snow swept to the sides of a deck, the way itself trodden clear."""
    h, w = pic.shape
    n = noise(w, max(h, 16), 5, seed)
    tim = set(T.values())
    for y in range(h):
        for x in range(4, w - 4):
            if pic[y, x] in tim:
                e = min(x - 4, w - 5 - x)
                v = n[y % 16, x] * 11 - e
                if v > 1.4:
                    pic[y, x] = c("lawn", 7 if v > 2.6 else 1)
    return pic


def deck_set(name, tiles, seed, mossy):
    W = tiles * 16 + 8
    for kind, tail in KINDS:
        win = kind == "winter"
        whole = deck(tiles, 4, seed, mossy)
        if win:
            whole = snowed_deck(whole, seed)
        # the shore end lies on the ground: the first plank is the sill, half in sand or mud
        shore = whole[:16].copy()
        if win:
            for x in range(4, W - 4):
                if shore[0, x]:
                    shore[0, x] = T[0]
        save(f"{name}-shore{tail}", shore)
        save(f"{name}-plank{tail}", whole[16:32])
        mid = whole[:32].copy()
        for x in (0, W - 6):
            post(mid, x, 8, 9, win)
        save(f"{name}-middle{tail}", mid)
        end = new(W, 32)
        end[:16] = whole[32:48]
        rect(end, 4, 16, W - 8, 1, T[4] if not win else c("lawn", 7))
        rect(end, 4, 17, W - 8, 2, T[2])
        rect(end, 4, 19, W - 8, 1, T[0])
        rect(end, 5, 20, W - 10, 4, c("water", 1))
        rect(end, 6, 24, W - 12, 1, c("water", 2))
        for x in range(9, W - 8, 13):                      # the beam's bolts
            dot(end, x, 18, T[0])
        for x in range(8, W - 8):                          # light between the piles
            if h2(x // 4, 8, seed) > 0.72:
                dot(end, x, 23, c("water", 4))
        n = tiles // 2 + 1
        for i in range(n):
            x = round(i * (W - 6) / (n - 1))
            edge = i in (0, n - 1)
            post(end, x, 6 if edge else 15, 20 if edge else 11, win)
        save(f"{name}-end{tail}", end)


deck_set("pier", 3, 11, False)
deck_set("dock", 5, 23, True)


# ---------------------------------------------------------------- 2. the tide pool footbridge
def rope(pic, x0, y0, x1, y1, sag, cut=1.0):
    n = abs(x1 - x0)
    for k in range(int(n * cut) + 1):
        t = k / n
        x = x0 + (k if x1 > x0 else -k)
        y = int(round(y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)))
        dot(pic, x, y, c("cream", 3 if k % 3 else 2))
        dot(pic, x, y + 1, c("cream", 0))


def stake(pic, x, y0, y1, lean=0, win=False, wet=False):
    for y in range(y0, y1 + 1):
        d = int(round(lean * (y1 - y) / max(1, y1 - y0)))
        for i, s in enumerate((0, 4, 3, 1, 0)):
            dot(pic, x + d + i, y, T[0] if y == y0 else T[s])
    d = lean
    for i in (1, 2, 3):
        dot(pic, x + d + i, y0 + 1, c("lawn", 7) if win else T[4])
        if win:
            dot(pic, x + d + i, y0, c("lawn", 7))
    if wet:
        for i in range(-1, 6):
            dot(pic, x + i, y1 + 1, c("water", 7 if i % 3 else 6))


def tide_bridge(ruined, win):
    """Fills 6 by 6 tiles, rows 16 to 79 the deck: boards of driftwood grey and new pale ones on
    three bearers, stakes and a rope on both sides. Returns it and its near side."""
    W, H = 96, 96
    pic, near = new(W, H), new(W, H)
    for x in (22, 46, 70):                                 # the piles under the near edge
        for yy in range(82, 91):
            for i, s in enumerate((0, 3, 2, 1, 0)):
                dot(pic, x + i, yy, T[s])
        for i in range(-2, 7):
            dot(pic, x + i, 91, c("water", 7 if i % 3 else 6))
    if not ruined:
        rect(pic, 14, 80, 68, 4, c("water", 1))
        for x in (22, 46, 70):
            for i, s in enumerate((0, 3, 2, 1, 0)):
                rect(pic, x + i, 80, 1, 10, T[s])
    for y in (22, 48, 74):
        if ruined and y == 48:
            beam(pic, (6, y), (40, y + 1), (3, 2, 1), "timber")
            beam(pic, (62, y), (90, y - 1), (3, 2, 1), "timber")
        else:
            beam(pic, (5, y), (91, y), (3, 2, 1), "timber")
    x, k = 3, 0
    # broken: None gone, (top cut, foot cut) in px
    gone = {3: (0, 34), 4: None, 5: None, 6: (40, 0), 7: None, 8: None, 9: (0, 46), 10: None, 12: (22, 0), 1: (0, 9)}
    fresh = {2, 5, 6, 9, 11}
    while x < W - 4:
        w = min((6, 7, 6, 8, 6, 7)[k % 6], W - 3 - x)
        a, b = 16 + int(h2(k, 1, 6) * 2.5), 79 - int(h2(k, 2, 6) * 2.5)
        ramp, t = ("siding", 5) if k in fresh and not ruined else ("timber", 3 if h2(k, 3, 6) > 0.35 else 2)
        cut = gone.get(k, (0, 0)) if ruined else (0, 0)
        if cut is not None:
            ta, tb = a + cut[0], b - cut[1]
            rect(pic, x, ta, w, tb - ta + 1, c(ramp, 0))
            rect(pic, x + 1, ta + 1, w - 2, tb - ta - 1, c(ramp, t))
            rect(pic, x + 1, ta + 1, 1, tb - ta - 1, c(ramp, t + 1))
            rect(pic, x + w - 2, ta + 1, 1, tb - ta - 1, c(ramp, t - 1))
            for j in range(4):
                gy = ta + 3 + int(h2(k, j + 5, 6) * max(1, tb - ta - 16))
                rect(pic, x + 2 + int(h2(k, j, 8) * (w - 4)), gy, 1, 5 + int(6 * h2(k, j, 9)), c(ramp, t - 1))
            for y in (23, 49, 75):
                if ta + 1 < y < tb - 1:
                    dot(pic, x + 2, y, c(ramp, 0)), dot(pic, x + w - 3, y, c(ramp, 0))
            for q, edge, s in ((cut[0], ta, 1), (cut[1], tb, -1)):
                if q:
                    for i in range(w):
                        d = int(h2(k * 7 + i, q, 3) * 6)
                        for r in range(d):
                            dot(pic, x + i, edge + s * r, 0)
                        dot(pic, x + i, edge + s * d, T[4] if 0 < i < w - 1 else T[0])
        x += w - 1
        k += 1
    if not ruined:
        rect(pic, 6, 81, 84, 1, T[2]), rect(pic, 6, 80, 84, 1, T[3]), rect(pic, 6, 82, 84, 1, T[0])
        far, nr = [6, 34, 57, 85], [6, 34, 57, 85]
        for a, b in zip(far, far[1:]):
            rope(pic, a + 4, 7, b, 7, 3)
        for x in far:
            stake(pic, x, 3, 18, win=win)
        for a, b in zip(nr, nr[1:]):
            rope(near, a + 4, 71, b, 71, 3)
        for x in nr:
            stake(near, x, 67, 83, win=win)
        over(pic, near)
    else:
        stake(pic, 6, 4, 18, -2, win), stake(pic, 34, 7, 18, 5, win), stake(pic, 85, 3, 18, 0, win)
        rope(pic, 10, 9, 34, 30, 5, 0.62)
        rope(pic, 85, 8, 60, 34, 4, 0.7)
        stake(pic, 6, 67, 83, 0, win), stake(pic, 57, 74, 88, -4, win, True), stake(pic, 85, 69, 83, 3, win)
        rope(pic, 10, 71, 30, 86, 2, 0.9)
        beam(pic, (38, 68), (52, 90), (4, 3, 3, 2), "timber")      # a board hangs in the water
        for i in range(47, 58):
            dot(pic, i, 91, c("water", 7 if i % 4 else 6))
        beam(pic, (26, 60), (40, 66), (3, 3, 2), "timber")
    if win:
        n = noise(W, H, 6, 8)
        wd = {c(r, s) for r in ("timber", "siding") for s in range(0, 8) if (r, s) in px.INDEX_OF}
        for y in range(17, 79):
            for x in range(4, W - 4):
                e = min(y - 16, 79 - y)
                v = n[y, x] * 11 - e
                if pic[y, x] in wd and v > 1.6:
                    pic[y, x] = c("lawn", 7 if v > 2.8 else 1)
    return pic, near[64:]


for kind, tail in KINDS:
    b, _ = tide_bridge(True, kind == "winter")
    save("tidebridge-ruined" + tail, b)
    b, f = tide_bridge(False, kind == "winter")
    save("tidebridge" + tail, b)
    save("tidebridge-front" + tail, f)


# ---------------------------------------------------------------- 3. driftwood
def drifted(name, w, h, parts, spans, seed, knots=(), split=(), depth=2):
    """Bleached, round, sea worn wood: long soft grain, no bark."""
    for kind, tail in KINDS:
        pic, part, side = wood(w, h, parts, seed, "timber", 2.4, 1, 4, 2.7)
        outline(pic)
        for x, y in knots:
            for dx, dy, s in ((0, 0, 0), (1, 0, 0), (-1, 0, 2), (0, -1, 2), (1, -1, 2), (2, 0, 4), (0, 1, 4), (1, 1, 4)):
                if pic[y + dy, x + dx]:
                    pic[y + dy, x + dx] = T[s]
        for x0, y0, x1, y1 in split:
            line(pic, x0, y0, x1, y1, T[1], set(T.values()))
            line(pic, x0, y0 + 1, x1, y1 + 1, T[4], {T[2], T[3]})
        if kind == "winter":
            pic = snow(pic, depth, seed, least=4)
        drift(pic, spans)
        save(name + tail, foot(pic))


drifted("driftwood-small-a", 30, 14, [(((27, 5), (17, 10), (3, 9)), 1.6, 2.8), (((13, 9), (15, 5), (20, 2)), 1.6, 0.9),
                                      (((8, 9), (6, 6), (2, 4)), 1.4, 0.8)],
        [(1, 12, 0.7), (18, 26, 0.5)], 71)
drifted("driftwood-small-b", 24, 12, [(((2, 4), (11, 8), (21, 8)), 1.2, 2.4), (((14, 8), (17, 4), (22, 2)), 1.3, 0.8)],
        [(8, 21, 0.8)], 72)
drifted("driftwood-log", 64, 30, [(((55, 11), (59, 6), (62, 1)), 2.4, 1.0), (((56, 15), (60, 13), (63, 9)), 2.2, 1.0),
                                  (((56, 18), (61, 19), (63, 22)), 2.2, 1.0),
                                  (((3, 23), (26, 22), (57, 15)), 4.6, 6.6), (((24, 19), (22, 12), (26, 5)), 2.3, 1.1),
                                  (((38, 20), (43, 24), (45, 27)), 2.4, 1.6), (((54, 13), (52, 7), (54, 3)), 2.2, 0.9)],
        [(0, 20, 1.2), (30, 58, 0.9)], 73, [(34, 17), (14, 22)], [(8, 24, 24, 22), (40, 15, 52, 12)], 3)
drifted("driftwood-root", 48, 38, [(((27, 25), (33, 14), (44, 12)), 2.8, 1.0), (((36, 15), (39, 9), (37, 3)), 1.6, 0.8), (((40, 13), (45, 17), (46, 21)), 1.4, 0.8),
                                   (((22, 24), (22, 13), (28, 5)), 2.6, 1.0), (((23, 15), (17, 11), (18, 3)), 1.7, 0.8),
                                   (((20, 25), (12, 20), (6, 9)), 2.8, 0.9), (((12, 19), (6, 19), (1, 16)), 1.5, 0.8), (((9, 14), (13, 11), (12, 6)), 1.3, 0.7),
                                   (((23, 38), (25, 30), (23, 22)), 8.4, 5.6), (((18, 33), (10, 31), (4, 34)), 2.8, 1.2), (((30, 34), (38, 30), (43, 33)), 2.6, 1.2)],
        [(0, 20, 1.5), (12, 47, 1.9)], 74, [(24, 29)], [(18, 26, 19, 34), (28, 25, 29, 33)], 3)


# ---------------------------------------------------------------- 4. the old hull, half in the sand
def hull(win):
    """An old ship, long past her name, down to her ribs: the far ribs, the keel and the stem, the
    near ribs, and outside them the strakes that held. She lies along the shore, stem to the right."""
    w, h = 128, 76
    far = [(((x, 60), (x - 2, top + 14), (x + 5, top)), 2.7, 1.9)
           for x, top in ((32, 36), (47, 26), (62, 20), (77, 19), (91, 23))]
    pic, _, _ = wood(w, h, far, 81, "timber", 1.6, 1, 2, 1.4)
    outline(pic)
    sweep = lambda x, y: y + 5 * max(0, (44 - x) / 44) ** 2 - 17 * max(0, (x - 62) / 50) ** 2.2  # noqa: E731

    def strake(y, x0, x1, tone, k, deep=6):
        for x in range(x0, x1):
            yy = int(round(sweep(x, y)))
            for i in range(deep):
                if x - x0 < 6 * h2(i, k, 84) or x1 - x < 6 * h2(i, k + 4, 84):
                    continue                               # torn ends
                s = 0 if i in (0, deep - 1) else tone + (1 if i == 1 else 0) - (1 if i == deep - 2 else 0)
                if s and h2((x + 7 * k) // 8, i, 83) > 0.76:
                    s -= 1
                dot(pic, x, yy + i, T[max(0, min(4, s))])
            if (x + 5 * k) % 15 in (2, 4) and x0 + 6 < x < x1 - 6:
                dot(pic, x, yy + 2, T[0])                  # the trenails at each rib
    strake(41, 56, 104, 1, 9, 5)                           # inside of the far planking
    strake(47, 38, 108, 1, 8, 5)
    keel, _, _ = wood(w, h, [(((6, 67), (56, 68), (98, 64)), 3.4, 4.4), (((94, 65), (114, 60), (120, 34), (112, 4)), 5.0, 2.8)],
                      82, "timber", 2.2, 1, 4, 2.6)
    outline(keel)
    over(pic, keel)
    near = [(((x, 70), (x - 5, top + 20), (x + lean + 6, top)), 3.0, 2.2)
            for x, top, lean in ((22, 43, -5), (38, 33, -6), (54, 37, -7), (70, 27, -6), (86, 30, -5), (99, 37, -2))]
    front, _, _ = wood(w, h, near, 85, "timber", 1.8, 1, 4, 2.6)
    outline(front)
    over(pic, front)
    strake(49, 64, 113, 3, 1)
    strake(54, 28, 112, 2, 2)
    strake(59, 14, 60, 3, 3)
    strake(59, 74, 109, 3, 4)
    strake(64, 10, 104, 2, 5)
    for x, y in ((112, 42), (112, 48)):                    # iron, rust at the stem
        rect(pic, x, y, 3, 1, c("amber", 1))
    for x0, n in ((30, 9), (58, 7), (88, 8)):              # weed on the lowest planks
        for i in range(n):
            y0 = int(sweep(x0 + i, 65))
            for j in range(1 + int(3 * h2(i, n, 86))):
                if pic[y0 + j, x0 + i]:
                    pic[y0 + j, x0 + i] = c("moss", 2 if j == 0 else 1)
    if win:
        pic = snow(pic, 3, 87, least=4)
    pic[73:] = 0
    drift(pic, [(0, 40, 2.8), (20, 84, 3.6), (60, 118, 3.0), (100, 127, 1.6)])
    return foot(pic)


for kind, tail in KINDS:
    save("old-hull" + tail, hull(kind == "winter"))


# ---------------------------------------------------------------- 5. the rowing boat on the sand
def rowboat(win):
    """A small lapped boat drawn up, bow to the left, heeled a little toward us."""
    w, h = 62, 34
    pic = new(w, h)
    sid = lambda t: c("siding", t)  # noqa: E731
    near = lambda x: 17 - 10 * max(0, (24 - x) / 24) ** 2.2 - 3 * max(0, (x - 40) / 20) ** 2  # noqa: E731
    far = lambda x: 8 - 5 * max(0, (24 - x) / 24) ** 2 - 1.5 * max(0, (x - 40) / 20) ** 2     # noqa: E731
    keel = lambda x: 30 - 21 * max(0, (22 - x) / 21) ** 2.0 - 7 * max(0, (x - 46) / 13) ** 2.4  # noqa: E731
    for x in range(1, 60):
        n, f, k = int(near(x)), int(far(x)), int(keel(x))
        for y in range(f, n):
            pic[y, x] = sid(2 if y < f + 3 else 3 if (y - f) % 3 else 2)
        for y in range(n, k + 1):
            j = (y - n) % 4
            deep = (y - n) / max(1, k - n)
            t = (4, 3, 3, 1)[j] - (1 if deep > 0.72 and j < 3 else 0) - (1 if x > 52 and j < 3 else 0)
            pic[y, x] = c("sage", max(1, t)) if y - n < 12 else c("sage", (2, 1, 1, 0)[j])
        for y, t in ((f - 1, 0), (f, 6), (f + 1, 3), (n - 2, 0), (n - 1, 7), (n, 5), (n + 1, 1), (k + 1, 0)):
            dot(pic, x, y, sid(t))
    for x in (59, 60):
        rect(pic, x, int(far(59)) - 1, 1, int(keel(59)) - int(far(59)) + 3, sid(0 if x == 60 else 3))
    rect(pic, 0, 1, 2, 9, sid(0)), rect(pic, 1, 2, 1, 7, sid(5))
    for x in (17, 31, 45):                                 # thwarts
        f, n = int(far(x)), int(near(x))
        rect(pic, x - 1, f + 2, 7, n - f - 3, sid(0))
        rect(pic, x, f + 2, 5, n - f - 4, sid(5)), rect(pic, x, f + 2, 5, 1, sid(6)), rect(pic, x + 4, f + 2, 1, n - f - 4, sid(3))
    beam(pic, (12, 8), (50, 13), (6, 4), rim=True)          # the oars laid in her
    beam(pic, (46, 11.5), (56, 13), (6, 6, 4), rim=True)
    for x in (24, 38):
        rect(pic, x, int(near(x)) - 3, 3, 3, c("silver", 0)), dot(pic, x + 1, int(near(x)) - 3, c("silver", 4))
    if win:
        pic = snow(pic, 2, 5, least=2, where=lambda x, y: y < 16)
        for x in range(4, 58):                             # snow lies in her
            for y in range(int(far(x)) + 4, int(near(x)) - 2):
                if ramp_of(pic[y, x]) == "siding" and px.STEP_OF[pic[y, x]] in (2, 3):
                    pic[y, x] = c("lawn", 6 if h2(x // 3, y // 2, 4) > 0.3 else 1)
    drift(pic, [(6, 36, 1.5), (24, 60, 2.2)])
    return foot(pic)


for kind, tail in KINDS:
    save("rowboat-beached" + tail, rowboat(kind == "winter"))


# ---------------------------------------------------------------- 6. the fisher's gear
def net_rack(win):
    """Two crossed poles at each end, a bar, and a brown net hung over it to dry, corks on its hem."""
    w, h = 60, 44
    pic = new(w, h)
    beam(pic, (12, 3), (4, 42), (4, 3, 1), "timber"), beam(pic, (48, 3), (56, 42), (4, 3, 1), "timber")
    beam(pic, (5, 3), (13, 40), (4, 3, 2), "timber"), beam(pic, (55, 3), (47, 40), (4, 3, 2), "timber")
    hem = {}
    for x in range(12, 49):                                # caught up at the poles and twice between
        t = (x - 12) / 36
        hem[x] = int(17 + 13 * abs(math.sin(math.pi * (t * 3 + 0.02))) ** 0.55 * (1 if 0.33 < t < 0.68 else 0.8))
        for y in range(9, hem[x]):
            a, b = (x + y) % 4 == 0, (x - y) % 4 == 0
            if a or b:
                pic[y, x] = c("sage", 1 if a and b else 2)
            if hem[x] < 22 and (a or b or x % 2):          # gathered where it is caught up
                pic[y, x] = c("sage", 1 if x % 2 else 0)
    for x in range(12, 49):                                # hem rope and corks
        dot(pic, x, hem[x], c("sage", 0))
        if x % 5 == 2 and hem[x] > 22:
            rect(pic, x - 1, hem[x], 3, 3, c("amber", 0)), rect(pic, x - 1, hem[x], 2, 2, c("amber", 3)), dot(pic, x, hem[x] + 1, c("amber", 2))
    beam(pic, (2, 8), (58, 8), (4, 3, 2), "timber", grain=4)
    for x in range(14, 48):                                # its folds lie over the bar
        if h2(x // 3, 2, 8) > 0.25:
            dot(pic, x, 7, c("sage", 2)), dot(pic, x, 8, c("sage", 1)), dot(pic, x, 9, c("sage", 0))
    for x in (8, 51):                                      # lashings
        rect(pic, x - 1, 6, 3, 5, c("cream", 1)), rect(pic, x, 6, 1, 5, c("cream", 3))
    if win:
        pic = snow(pic, 2, 6, least=3, where=lambda x, y: y < 9)
    drift(pic, [(0, 10, 0.8), (44, 58, 0.8)])
    return foot(pic)


def pot(pic, x, y, w, h):
    """A crab creel: withy hoops bent over a flat slatted foot, net between them, its dark inside."""
    base = y + h - 1
    for i in range(w):
        u = (i + 0.5 - w / 2) / (w / 2)
        top = int(round(h * 0.94 * (1 - abs(u) ** 3) ** 0.5))
        for j in range(top):
            yy = base - 1 - j
            s = 0 if j >= top - 1 or abs(u) > 0.93 else None
            if s is None:
                if j == top - 2:
                    v = c("thatch", 6 if u < 0.3 else 5)
                elif (i + j) % 4 == 0 or (i - j) % 4 == 0:
                    v = c("thatch", 5 if u < 0 else 4)
                else:
                    v = c("bark", 1 if j > 2 else 0)
                for hoop in (-0.34, 0.36):                 # two hoops across
                    if abs(u - hoop - 0.10 * (j / h)) < 1.1 / w:
                        v = c("thatch", 6)
                    elif abs(u - hoop - 0.10 * (j / h) - 2 / w) < 1.1 / w:
                        v = c("thatch", 3)
                dot(pic, x + i, yy, v)
            else:
                dot(pic, x + i, yy, c("thatch", 0))
    rect(pic, x - 1, base - 1, w + 2, 4, c("siding", 0))
    rect(pic, x, base, w, 1, c("siding", 6)), rect(pic, x, base + 1, w, 1, c("siding", 4))
    for i in range(3, w, 5):
        dot(pic, x + i, base, c("siding", 3))


def crab_pots(win):
    pic = new(38, 32)
    pot(pic, 9, 3, 19, 12), pot(pic, 1, 16, 18, 13), pot(pic, 20, 17, 17, 12)
    for x, y in ((5, 25), (6, 26), (7, 27), (8, 28), (10, 29), (12, 29), (14, 28), (15, 26)):   # its line
        dot(pic, x, y, c("cream", 3)), dot(pic, x, y + 1, c("cream", 0))
    rect(pic, 15, 23, 4, 5, c("cloth", 0)), rect(pic, 15, 24, 3, 3, c("cloth", 3)), dot(pic, 15, 24, c("cloth", 5))
    if win:
        pic = snow(pic, 3, 4, least=4)
    drift(pic, [(0, 16, 0.6), (18, 37, 0.8)])
    return foot(pic)


def coil(win):
    pic = new(22, 14)
    for r, s in ((0, 0), (1, 3), (2, 2), (3, 0), (4, 3), (5, 2), (6, 0)):
        rx, ry = 9.5 - r * 1.25, 5.2 - r * 0.78
        for k in range(160):
            a = k / 160 * 2 * math.pi
            y = 6.5 + ry * math.sin(a) + (1 if r == 0 and math.sin(a) > 0 else 0)
            t = s if math.sin(a) < 0.3 or s == 0 else max(1, s - 1)
            if s and int(a * (9 - r)) % 3 == 0:
                t = max(1, t - 1)
            dot(pic, int(10.5 + rx * math.cos(a)), int(y), c("cream", t))
    for x in range(1, 20):                                 # its lower turns
        col = np.nonzero(pic[:, x])[0]
        if len(col) and 2 < x < 19:
            for q, s in ((0, 2 if x % 3 else 1), (1, 0)):
                dot(pic, x, col[-1] + q, c("cream", s))
    for x, y in ((18, 9), (19, 10), (20, 11), (20, 12), (19, 13)):
        dot(pic, x, y, c("cream", 3)), dot(pic, x + 1, y, c("cream", 0))
    if win:
        pic = snow(pic, 1, 4, least=2, where=lambda x, y: y < 5)
    return foot(pic)


def cask(pic, x, y, w, h, fish=False):
    """A standing cask with two hoops, its head a flat ellipse."""
    for j in range(h):
        t = j / (h - 1)
        half = w / 2 - 1.3 * abs(2 * t - 1) ** 2
        for i in range(w):
            u = (i + 0.5 - w / 2) / half
            if abs(u) >= 1:
                continue
            s = 5 if -0.75 < u < -0.25 else 4 if u < 0.25 else 3 if u < 0.7 else 2
            if i % 4 == 3:
                s -= 1
            if abs(u) > 1 - 1.2 / half or j == h - 1:
                s = 0
            v = c("siding", s)
            if j in (h // 3 + 1, h - 5) and s:
                v = c("silver", 2 if u < 0 else 1)
            elif j in (h // 3 + 2, h - 4) and s:
                v = c("silver", 0)
            dot(pic, x + i, y + j, v)
    for i in range(w):
        for j in range(-3, 4):
            d = math.hypot((i + 0.5 - w / 2) / (w / 2 - 0.8), (j + 0.0) / 3.2)
            if d < 1:
                dot(pic, x + i, y + 1 + j, c("siding", 0 if d > 0.80 else 6 if d > 0.62 else 1 if fish else 5))
    if fish:
        tail = grid("..a..\na.b.a\nabcba\n.bcb.\n.cdc.\n.bdc.", {"a": ("shoal", 4), "b": ("shoal", 3), "c": ("glass", 3), "d": ("shoal", 1)})
        over(pic, tail, x + 2, y - 4), over(pic, tail[:, ::-1], x + w - 7, y - 3)


def casks(win):
    pic = new(36, 32)
    cask(pic, 2, 8, 15, 21, True)
    cask(pic, 16, 12, 14, 18)
    # a small tub in front
    rect(pic, 25, 21, 10, 9, c("siding", 0)), rect(pic, 26, 22, 8, 7, c("siding", 4)), rect(pic, 26, 22, 8, 1, c("siding", 6))
    rect(pic, 32, 23, 2, 6, c("siding", 3)), rect(pic, 26, 25, 8, 1, c("silver", 1))
    for x in (28, 31):
        rect(pic, x, 23, 1, 6, c("siding", 2))
    rect(pic, 27, 20, 6, 2, c("cream", 0)), rect(pic, 28, 19, 4, 2, c("cream", 3)), dot(pic, 30, 20, c("cream", 1))
    if win:
        pic = snow(pic, 3, 4, least=4, where=lambda x, y: x > 16 or y > 20)
    drift(pic, [(0, 18, 0.7), (16, 35, 0.6)])
    return foot(pic)


def floats(win):
    """A stake with painted net floats and a loop of line."""
    pic = new(22, 38)
    beam(pic, (10.5, 2), (10.5, 37), (4, 3, 2, 1), "timber")
    rect(pic, 9, 2, 3, 1, T[4])
    beam(pic, (4, 7), (18, 7), (4, 2), "timber")
    for x, y0, ln, ramp in ((4, 9, 9, "cloth"), (15, 9, 6, "azure"), (6, 13, 13, "gold")):
        rect(pic, x + 1, y0 - 1, 1, ln, c("cream", 2))
        fy = y0 + ln - 2
        for j in range(7):
            half = (1, 2, 2, 2, 2, 2, 1)[j]
            for i in range(-half, half + 1):
                edge = abs(i) == half or j in (0, 6)
                band = j in (3,)
                dot(pic, x + 1 + i, fy + j, c("cream", 3 if i < 1 else 2) if band and not edge
                    else c(ramp, 0 if edge else 3 if i < 1 else 2))
        dot(pic, x, fy + 2, c(ramp, 4))
    if win:
        pic = snow(pic, 2, 4, least=3, where=lambda x, y: y < 9)
    drift(pic, [(4, 18, 1.0)])
    return foot(pic)


def dock_lantern(win, lit):
    """A pile that stands higher than the rest, an iron arm and a ship's lantern."""
    pic = new(28, 46)
    beam(pic, (12.5, 4), (12.5, 45), (4, 3, 2, 1), "timber")
    rect(pic, 11, 4, 4, 2, T[4]), rect(pic, 10, 3, 6, 1, T[0])
    for y in (18, 20, 22):                                 # a mooring line round it
        rect(pic, 10, y, 6, 1, c("cream", 3)), rect(pic, 10, y + 1, 6, 1, c("cream", 1))
    rect(pic, 15, 7, 8, 3, c("silver", 0)), rect(pic, 15, 8, 7, 1, c("silver", 2))
    line(pic, 15, 13, 19, 10, c("silver", 0))
    g = {"k": ("silver", 0), "K": ("silver", 2), "h": ("silver", 3), "a": ("gold", 3) if lit else ("glass", 1),
         "w": ("gold", 4) if lit else ("glass", 2), "o": ("amber", 3) if lit else ("glass", 0)}
    over(pic, grid("..k..\n..k..\n.kKk.\nkhKKk\nkwaok\nkwwak\nkwwak\nkaaok\nkhKKk\n.kkk.", g), 19, 10)
    if win:
        pic = snow(pic, 2, 4, least=3, where=lambda x, y: y < 9)
    rect(pic, 11, 40, 3, 3, c("moss", 0)), rect(pic, 9, 44, 8, 2, 0)
    for x in range(8, 18):                                 # it stands in the water
        dot(pic, x, 45 if 9 < x < 16 else 44, c("water", 7 if x % 4 == 0 else 6))
    rect(pic, 10, 44, 6, 1, T[0])
    return pic


for kind, tail in KINDS:
    win = kind == "winter"
    save("net-rack" + tail, net_rack(win))
    save("crab-pots" + tail, crab_pots(win))
    save("rope-coil" + tail, coil(win))
    save("fish-casks" + tail, casks(win))
    save("net-floats" + tail, floats(win))
    save("dock-lantern" + tail, dock_lantern(win, False))
    save("dock-lantern-lit" + tail, dock_lantern(win, True))


# ---------------------------------------------------------------- 7. dune plants
MARRAM = {"": "lawn", "-fall": "lawn", "-winter": "thatch"}


def sweep(pic, x, y, dx, ln, ramp, tones):
    """A blade that leaves its foot upright and bows over to dx, without gaps."""
    q, _, t = curve(((x, y), (x + dx * 0.12, y - ln * 0.72), (x + dx, y - ln)), 80)
    for (a, b), f in zip(q, t):
        if 0 <= int(a) < pic.shape[1] and 0 <= int(b) < pic.shape[0]:
            pic[int(b), int(a)] = c(ramp, tones[min(len(tones) - 1, int(f * len(tones)))])


def marram(name, w, h, clumps, seed, lean):
    """Dune grass: tight feet (x, blades, height), long thin blades all combed over by the wind."""
    for tail, ramp in MARRAM.items():
        rng = random.Random(seed)
        pic = new(w, h)
        for cx, n, hi in clumps:
            for k in range(n):
                z = k / n                                  # from the back to the front
                x = cx + rng.uniform(-1, 1) * (2 + 3.4 * z)
                ln = int(hi * rng.uniform(0.62, 1.0) * (1 - 0.38 * z))
                dx = lean * ln / 24 * rng.uniform(0.55, 1.25) - (6 * z if k % 6 == 0 else 0)
                tones = [0, 1, 1, 2] if z < 0.34 else [1, 2, 3, 4] if z < 0.7 else [2, 3, 4, 5]
                if ramp == "thatch":
                    tones = [t + 1 for t in tones]
                sweep(pic, x, h - 2 - rng.randint(0, 1), dx, ln, ramp, tones)
            if tail != "-winter":
                for k in range(2 if hi > 16 else 1):       # seed heads above the rest
                    sweep(pic, cx + 2 * k - 1, h - 3, lean * (0.5 + 0.35 * k), min(h - 4, hi + 1 - 2 * k), "thatch", [4, 4, 5, 6, 6])
        if tail == "-winter":
            for x in range(w):
                col = np.nonzero(pic[:, x])[0]
                if len(col) and h2(x // 3, 1, seed) > 0.5 and col[0] < h * 0.7:
                    pic[col[0], x] = c("lawn", 7)
        drift(pic, [(int(cx - 6), int(cx + 7), 0.6) for cx, _, _ in clumps])
        save(name + tail, foot(pic))


marram("marram-a", 38, 28, [(11, 26, 25), (18, 14, 15)], 91, 14)
marram("marram-b", 24, 20, [(8, 18, 17)], 92, 13)
marram("marram-c", 54, 24, [(9, 18, 17), (32, 18, 16), (21, 26, 22)], 93, 13)

HOLLY = """
..........z.............
....z....zpz....z.......
...zpz..pqqqp..zpz......
..pqqqp..zrz..pqqqp.....
...zrz..bcCcb..zrz......
.b.bcCb..b2b..bCcb..b...
.bcC2cb.b.2..bc2Ccb.cb..
..bc2b.cCb2.bcC2b..bCcb.
b..b22cCc.2bCc22..b2cb..
cCb..2b2cb2cb2.b.cC2b.b.
.cCcb22.b22b22bCcb22bCc.
b.bc22cCb22Cc22cb.2cCb..
cCcb22b.c22.b22bcC22b.b.
.bcC222bC22cb22Cc222cCb.
..b.22222222222222222b..
....b.22.2222.22.22.b...
"""


def sea_holly():
    leg = {"b": ("sage", 2), "c": ("sage", 3), "C": ("sage", 4), "2": ("sage", 1), "p": ("azure", 2), "q": ("azure", 3),
           "r": ("azure", 1), "z": ("glass", 3)}
    save("sea-holly", drift(grid(HOLLY, leg), [(3, 20, 0.6)]))
    dry = {"b": ("thatch", 4), "c": ("thatch", 5), "C": ("thatch", 6), "2": ("thatch", 3), "p": ("wool", 2), "q": ("wool", 3),
           "r": ("wool", 1), "z": ("wool", 4)}
    save("sea-holly-fall", drift(grid(HOLLY, {**leg, "p": ("glass", 0), "q": ("glass", 1), "r": ("glass", 0), "z": ("glass", 2)}),
                                 [(3, 20, 0.6)]))
    win = grid(HOLLY, {**dry, "b": ("thatch", 3), "c": ("thatch", 4), "C": ("thatch", 5), "z": ("lawn", 7), "p": ("wool", 1), "q": ("wool", 1)})
    save("sea-holly-winter", drift(win, [(3, 20, 0.6)]))


def thrift(tail):
    """Sea pink: tight cushions, round heads on thin stems."""
    w, h = 30, 18
    pic = new(w, h)
    for cx, rx, ry in ((8, 7.4, 5.2), (22, 6.8, 4.6), (15, 8, 5.6)):
        for y in range(h):
            for x in range(w):
                d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - (h - 1)) / ry) ** 2
                if d < 1 and y < h - 1:
                    s = 5 if d > 0.62 and x < cx else 4 if d > 0.4 else 3
                    s -= 1 if (x + 2 * y) % 3 == 0 else 0
                    s = 1 if d > 0.86 and x > cx else s
                    pic[y, x] = c("needle", s)
    heads = [(4, 6), (8, 3), (12, 6), (16, 2), (19, 6), (23, 4), (27, 8), (1, 9), (14, 9)]
    if tail == "-winter":
        pic = snow(pic, 2, 3, least=3)
    for k, (x, y) in enumerate(heads):
        if tail == "-winter" and k % 3:
            continue
        for yy in range(y + 2, min(h - 3, y + 7)):
            dot(pic, x + 1, yy, c("needle", 3) if not tail else c("thatch", 4))
        hd = {"": [("blossom", 2), ("blossom", 1), ("blossom", 0)], "-fall": [("wool", 5), ("wool", 4), ("wool", 2)],
              "-winter": [("wool", 3), ("wool", 2), ("wool", 1)]}[tail]
        for dx, dy, s in ((0, 0, 1), (1, 0, 0), (2, 0, 1), (0, 1, 1), (1, 1, 1), (2, 1, 2), (1, 2, 2), (0, 2, 2)):
            if dy < 2 or dx == 1:
                dot(pic, x + dx, y + dy, c(*hd[s]))
        dot(pic, x + 1, y - 1, c(*hd[1]))
    drift(pic, [(2, 27, 0.4)])
    return pic


sea_holly()
for tail in ("", "-fall", "-winter"):
    save("thrift" + tail, thrift(tail))


# ---------------------------------------------------------------- 8. the tide's line
def tideline(name, w, h, seed):
    """Dried weed in a broken curve, with sticks, a crab's claw and shell grit in it; flat."""
    pic = new(w, h)
    rng = random.Random(seed)
    base = lambda x: h * 0.52 + h * 0.2 * math.sin(x / w * 5.2 + seed)  # noqa: E731
    for k in range(w // 2):
        x = 2 + (w - 5) * k / (w // 2)
        if h2(int(x) // 6, 1, seed) < 0.2:
            continue
        ln, a = rng.uniform(3, 7), rng.uniform(-0.6, 0.6)
        y = base(x) + rng.uniform(-1.6, 1.8)
        s = rng.choice((0, 1, 1, 2, 2))
        for j in range(int(ln)):
            dot(pic, int(x + j), int(round(y + j * math.sin(a) + 0.8 * math.sin(j * 1.3 + k))), c("moss", s))
    for k in range(w // 12):                               # bladders and torn ends that catch the light
        x = rng.randint(4, w - 5)
        dot(pic, x, int(base(x) - 1), c("moss", 3)), dot(pic, x + 1, int(base(x) - 1), c("moss", 2))
    for k in range(w // 22):
        x, y = rng.randint(4, w - 10), int(base(k * 20 + 8)) + rng.choice((-2, 2))
        for j in range(rng.randint(5, 7)):
            dot(pic, x + j, y - (j > 3), T[3]), dot(pic, x + j, y + 1 - (j > 3), T[1])
    save(name, pic)


tideline("seaweed-line-a", 52, 12, 4)
tideline("seaweed-line-b", 34, 10, 9)

pic = new(36, 14)                                          # shell grit: broken, tiny, never a whole shell
for k in range(64):
    a, r = h2(k, 1, 5) * 6.28, h2(k, 2, 5) ** 0.7
    x, y = int(18 + 16 * r * math.cos(a)), int(7 + 5.6 * r * math.sin(a))
    s = h2(k, 3, 5)
    dot(pic, x, y, c("cream", 4) if s > 0.62 else c("limewash", 3) if s > 0.36 else c("linen", 3) if s > 0.2 else c("wool", 3))
    if s > 0.8:
        dot(pic, x + 1, y, c("limewash", 3))
save("shell-grit", pic)


# ---------------------------------------------------------------- 9. rocks in the sea
def rocks(name, w, h, blocks, cracks, water, seed, weed=True, cap=3):
    for kind, tail in KINDS:
        pic = new(w, h)
        for k, b in enumerate(blocks):
            stone(pic, *b[:4], seed + k, **(b[4] if len(b) > 4 else {}))
        for pts in cracks:
            crack(pic, pts)
        outline(pic)
        for k in range(w * h // 90):                       # barnacles low down, lichen on top
            x, y = int(h2(k, 1, seed) * w), int(h2(k, 2, seed) * h)
            if pic[y, x] in (S[2], S[3]) and y > h * 0.55:
                pic[y, x] = S[4]
            elif pic[y, x] in (S[3], S[4]) and y < h * 0.5 and k % 3 == 0:
                pic[y, x] = c("moss", 3)
                if x + 1 < w and pic[y, x + 1] in (S[3], S[4]):
                    pic[y, x + 1] = c("moss", 4)
        if kind == "winter":
            pic = snow(pic, cap, seed, least=6)
        wetfoot(pic, water, weed=weed)
        save(name + tail, foot(pic))


rocks("sea-rock-large", 50, 42, [(17, 15, 12, 12, {"flat": 2.8}), (34, 21, 13, 14, {"flat": 2.6, "tilt": 0.15}), (15, 30, 12, 8), (40, 33, 7, 5)],
      [((18, 4), (15, 10), (19, 17)), ((36, 9), (33, 17), (37, 26)), ((12, 25), (14, 31))],
      lambda x: 37 - int(3 * (abs(x - 25) / 25) ** 2), 101)
rocks("sea-rock-medium", 34, 26, [(20, 12, 11, 10.5, {"flat": 2.6, "tilt": -0.12}), (9, 17, 7, 6)],
      [((21, 3), (18, 9), (22, 16))], lambda x: 22 - int(3 * (abs(x - 17) / 17) ** 2), 111)
rocks("sea-rock-small", 22, 15, [(9, 7, 7, 5.6), (17, 9, 4, 3.4)], [((9, 3), (8, 7))], lambda x: 11 - int(2 * (abs(x - 11) / 11) ** 2), 121, cap=2)
rocks("skerry", 76, 26, [(14, 15, 11, 6), (60, 14, 13, 7.5), (30, 13, 13, 8.5, {"flat": 2.8}), (46, 16, 12, 6), (70, 18, 5, 4)],
      [((30, 6), (27, 12), (32, 18)), ((60, 8), (63, 14)), ((44, 12), (48, 17))],
      lambda x: 21 - int(3 * (abs(x - 38) / 38) ** 3 + 0.9 * math.sin(x / 4)), 131, cap=2)


def stack(name, w, h, blocks, cracks, sods, seed):
    """Rock the sea has cut from the cliff: tall blocks leaning on each other, long cracks and a few
    level beds, a sod on top, a wet foot."""
    for kind, tail in KINDS:
        pic = new(w, h)
        for k, b in enumerate(blocks):
            stone(pic, *b[:4], seed + k, **b[4])
        for pts in cracks:
            crack(pic, pts)
        outline(pic)
        for k in range(w * h // 70):                       # flakes and hollows in the faces
            x, y = 2 + int(h2(k, 1, seed) * (w - 6)), 6 + int(h2(k, 2, seed) * (h - 20))
            v = pic[y, x]
            if v in (S[2], S[3], S[4]) and pic[y, x + 3] == v and pic[y + 2, x] == v:
                d = S[px.STEP_OF[v] - 1]
                rect(pic, x, y, 3 if k % 2 else 2, 1, d), dot(pic, x, y + 1, d)
                if v != S[4]:
                    dot(pic, x + 1, y + 1, S[px.STEP_OF[v] + 1])
        if kind == "winter":
            pic = snow(pic, 5, seed, least=8)
        else:                                              # the sod, thick, hanging over the edge
            for x0, x1, low in sods:
                for x in range(x0, x1 + 1):
                    col = np.nonzero(pic[:, x])[0]
                    if not len(col) or col[0] > low:
                        continue
                    t = (x - x0) / (x1 - x0)
                    d = 3 + int(4 * h2(x // 3, 3, seed) + 3 * math.sin(math.pi * t))
                    for j in range(d):
                        pic[col[0] + j, x] = c("lawn", 5 if j < 2 else 4 if j < d - 3 else 3 if j < d - 2 else 1)
                    if h2(x, 6, seed) > 0.35 and col[0] > 2:
                        dot(pic, x, col[0] - 1, c("lawn", 4))
                        if h2(x, 7, seed) > 0.5:
                            dot(pic, x, col[0] - 2, c("lawn", 5))
        for k in range(5):                                 # white streaks where the birds sit
            x = int(w * (0.24 + 0.09 * k))
            y0 = int(h * (0.20 + 0.3 * h2(k, 9, seed)))
            for j in range(3 + int(4 * h2(k, 8, seed))):
                if pic[y0 + j, x] in (S[2], S[3], S[4]):
                    pic[y0 + j, x] = c("limewash", 5 if j < 2 else 4)
        wetfoot(pic, lambda x: h - 5 - int(5 * (abs(x - w / 2) / (w / 2)) ** 2.4), band=6)
        save(name + tail, foot(pic))


stack("sea-stack", 84, 104, [
    (46, 44, 13, 37, {"flat": 3.0, "tilt": 0.06}), (28, 50, 16, 47, {"flat": 3.2, "tilt": 0.05}), (71, 83, 9, 20, {"flat": 2.8}),
    (51, 78, 14, 26, {"flat": 2.8, "tilt": 0.10}), (15, 82, 12, 24, {"flat": 2.6, "tilt": 0.14}), (34, 92, 15, 15, {"flat": 2.5}), (62, 97, 9, 8, {"flat": 2.4})],
      [((27, 12), (24, 26), (28, 38), (25, 56), (28, 70)), ((15, 33), (22, 35), (27, 34)), ((28, 53), (36, 55), (42, 53)),
       ((48, 14), (46, 26), (50, 40), (47, 52)), ((46, 30), (54, 32)), ((52, 60), (49, 74), (54, 88)), ((14, 64), (11, 76), (15, 90)),
       ((35, 82), (32, 92)), ((71, 70), (69, 80), (72, 90)), ((14, 20), (20, 21))],
      [(10, 60, 14), (62, 80, 70)], 141)
stack("sea-stack-small", 48, 58, [
    (28, 26, 11, 24, {"flat": 2.9, "tilt": -0.08}), (17, 34, 11, 22, {"flat": 2.8, "tilt": 0.10}), (33, 44, 11, 13, {"flat": 2.6}), (13, 50, 8, 7, {"flat": 2.4})],
      [((27, 8), (30, 18), (27, 28)), ((17, 18), (15, 28), (18, 40)), ((33, 36), (31, 46)), ((24, 24), (30, 26))],
      [(16, 42, 8)], 151)

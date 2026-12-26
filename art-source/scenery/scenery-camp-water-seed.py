"""Seeds the toadstool ring, the Wanderer's camp, the signpost and the lake's edge (note 147,
package A3a).

    python3 art-source/scenery/scenery-camp-water-seed.py <folder>
"""
import random

import numpy as np
from scenery_lib import (blade, c, crack, foot, grid, h2, moss_top, mossy, new, noise, outline, over, px,
                         remap, save, snow, stone, tufts, wood)

SEED = 3470
R = {"0": ("cloth", 0), "1": ("cloth", 2), "2": ("cloth", 3), "3": ("cloth", 4), "w": ("linen", 4),
     "n": ("linen", 4), "m": ("linen", 1), "M": ("linen", 3), "o": ("linen", 0)}
CAPS = {
    "a": grid("""
...0000...
.00233w00.
02w3332210
0233ww3210
023332221w
000000000.
..mMMMMm..
...nMMo...
...nMMo...
...nnMo...
..onnMMo..
""", R),
    "b": grid("""
..0000..
.023w10.
0w332210
02332w10
0000000.
..nMMo..
..nMMo..
..nnMo..
""", R),
    "c": grid("""
.000..
023w0.
0w3210
00000.
..nMo.
..nMo.
""", R),
}


def capped(pic):
    """Snow on a toadstool: the cap's top rows."""
    return snow(pic, 1.7, 3, least=4)


# ---------------------------------------------------------------- 5. the ring
RING = [("a", 0.02), ("b", 0.13), ("a", 0.23), ("c", 0.31), ("b", 0.40), ("a", 0.52), ("b", 0.61),
        ("c", 0.69), ("a", 0.77), ("b", 0.88), ("c", 0.95)]


def ring(half, kind):
    """One half of a ring 60 across and 26 deep; back: feet on rows 11 to 23, front: 11 to 25."""
    pic = new(64, 26)
    items = []
    for name, f in RING:
        a = f * 2 * np.pi
        x, y = 32 + 26 * np.cos(a), 13 * np.sin(a)
        back = y < 0
        if back != (half == "back"):
            continue
        items.append((y, x, name))
    for y, x, name in sorted(items):
        t = CAPS[name]
        if kind == "winter":
            t = capped(t)
        fy = 25 + y if half == "back" else 11 + y
        over(pic, t, int(round(x - t.shape[1] / 2)), int(round(fy)) - t.shape[0] + 1)
        tufts_at(pic, int(x), int(round(fy)))
    return pic


def tufts_at(pic, x, y):
    for dx, hi in ((-4, 2), (-3, 3), (3, 2), (4, 3)):
        blade(pic, x + dx, min(pic.shape[0] - 1, y), 1 if dx > 0 else -1, hi, "lawn", [2, 4])


for half in ("back", "front"):
    save(f"toadstools-{half}", ring(half, "green"))
    save(f"toadstools-{half}-winter", ring(half, "winter"))


# The Wanderer's tent: patched canvas over a ridge pole, the near end open.
def tent(kind):
    w, h = 48, 40
    pic = new(w, h)
    ax, ay, bx, by = 15, 4, 38, 2      # the ridge
    n = noise(w, h, 6, 9)

    def edge(p, q, y):
        return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
    for y in range(h):
        for x in range(w):
            # the long side: between the near hem edge, the ridge and the far edge
            if y < 37:
                ridge = ay + (by - ay) * (x - ax) / (bx - ax) + 1.6 * np.sin(np.pi * np.clip((x - ax) / 23, 0, 1))
                near = edge((ax, ay), (29, 38), y) if y > ay else 99
                far = edge((bx, by), (46, 34), y) if y > by else 0
                hem = 38 - 4 * (x - 29) / 17
                if y >= ridge and near <= x <= far and y <= hem:
                    f = (y - ridge) / max(1, hem - ridge)
                    s = 3 if f < 0.32 else 2
                    fold = np.sin((x - y * 0.33) * 0.55 + 2 * n[y, x])
                    if fold > 0.75:
                        s -= 1
                    if f > 0.9:
                        s = 1
                    pic[y, x] = c("cream", s)
            if y >= ay:  # the near end
                lf, rt = edge((ax, ay), (2, 38), y), edge((ax, ay), (29, 38), y)
                if lf <= x <= rt and y <= 38:
                    pic[y, x] = c("cream", 4 if x < edge((ax, ay), (7, 38), y) else 3)
    # the opening, its flaps tied back
    for y in range(9, 39):
        f = (y - 9) / 29
        lf, rt = 15 - 5.0 * f ** 1.4 - 0.5, 15.5 + 8.0 * f ** 1.4
        for x in range(int(round(lf)), int(round(rt)) + 1):
            pic[y, x] = c("void", 0) if y < 30 else c("bark", 0)
        for k, s in ((1, 2), (2, 4)):
            pic[y, int(round(lf)) - k] = c("cream", s)
        for k, s in ((1, 1), (2, 3)):
            pic[y, int(round(rt)) + k] = c("cream", s)
    # a blanket and a lantern inside
    over(pic, grid("""
.ssssssss.
sSSSSSSSss
sSsSsSsSss
""", {"s": ("sage", 1), "S": ("sage", 2)}), 11, 35)
    # patches and their stitches
    over(pic, grid("""
aaaaaa
aAAAAa
aAAAba
aAbAAa
aaaaaa
""", {"a": ("sage", 1), "A": ("sage", 3), "b": ("sage", 2)}), 31, 12)
    over(pic, grid("""
rrrrr
rRRRr
rRRRr
rrrrr
""", {"r": ("cloth", 1), "R": ("cloth", 2)}), 37, 24)
    outline(pic)
    for k in range(3):  # the pole ends
        pic[ay - 1 - k if ay - 1 - k >= 0 else 0, ax - k // 2] = c("bark", 3 if k else 1)
        pic[max(0, by - 1 - k), bx + 1] = c("bark", 3)
    if kind == "winter":
        pic = snow(pic, 4, 6, where=lambda x, y: y < 34)
    # guy ropes and pegs
    for (x0, y0), (x1, y1) in (((14, 5), (0, 33)), ((40, 4), (47, 24))):
        m = max(abs(x1 - x0), abs(y1 - y0))
        for k in range(m + 1):
            x, y = round(x0 + (x1 - x0) * k / m), round(y0 + (y1 - y0) * k / m)
            if pic[y, x] == 0 and k % 6 != 5:
                pic[y, x] = c("thatch", 4)
    for x, y in ((0, 33), (47, 24)):
        pic[y, x] = pic[y + 1, x] = c("bark", 1)
    tufts(pic, [(1, 6), (30, 36)], 4, tall=3)
    return foot(pic)


save("camp-tent", tent("green"))
save("camp-tent-winter", tent("winter"))

# The fire: a ring of stones, charred logs, and four frames of flame.
F = {"r": ("cloth", 3), "o": ("amber", 2), "y": ("bloom", 1), "w": ("bloom", 2), "a": ("amber", 3)}
FLAMES = [grid(t, F) for t in ("""
.....r......
....ro......
....roo...r.
...roor..ro.
.r.royo..ro.
.rorayyo.oor
.rooyywyoyor
royywwyyyyor
roywwwwwyyor
.royywwwyor.
..rooyyoor..
""", """
......r.....
......or....
..r..roor...
..o..royo...
.ro.royyo.r.
.roooyyyoror
rooyyywyyoor
royywwwyyyor
roywwwwwyyor
.royywwwyor.
..rooyyoor..
""", """
...r........
...or....r..
..roo...ro..
..royo..oo..
r.royyo.oor.
ro.oyyyooyor
rooyywyyyyor
royywwwwyyor
roywwwwwwyor
.royywwyyor.
..rooyyoor..
""", """
.....r......
..r..ro.....
..or.oor....
.roo.oyo..r.
.royooyor.or
.royyyyyoooo
rooyywwyyyor
royywwwwyyor
roywwwwwyyor
.royywwwyor.
..rooyyoor..
""")]


def fire(frame, kind="green"):
    w, h = 26, 24
    pic = new(w, h)
    for k, a in enumerate(np.linspace(np.pi, 2 * np.pi, 6)):   # the far stones
        x, y = 13 + 10 * np.cos(a), 18 + 3.4 * np.sin(a)
        stone(pic, x, y, 2.6, 2.2, 5 + k)
    for x in range(5, 21):                                      # ash bed
        for y in range(16, 21):
            if ((x + 0.5 - 13) / 8) ** 2 + ((y - 18) / 2.6) ** 2 < 1:
                pic[y, x] = c("stone", 1 if h2(x, y, 3) > 0.3 else 2) if frame is None else \
                    c("dirt", 0) if False else c("cloth", 1)
    over(pic, grid("""
..bb......bb..
.bBCb....bCBb.
..bBCb..bCBb..
...bBCbbCBb...
....bBCCBb....
..bbbBCBbbbb..
.bCBBbbbbBBCb.
.bbbb....bbbb.
""", {"b": ("bark", 0), "B": ("bark", 2), "C": ("bark", 4)}), 6, 12)
    if frame is not None:
        over(pic, FLAMES[frame], 7, 7)
    for k, a in enumerate(np.linspace(0.08 * np.pi, 0.92 * np.pi, 6)):  # the near stones
        x, y = 13 + 10.4 * np.cos(a), 18 + 3.6 * np.sin(a)
        stone(pic, x, y, 2.8, 2.3, 15 + k)
        if frame is not None and 0 < k < 5:
            pic[int(y) - 2, int(x)] = c("amber", 3)
    pic = wrap_dark(pic)
    if kind == "winter":
        pic = snow(pic, 1.6, 2, where=lambda x, y: x < 5 or x > 20)
    return foot(pic)


def wrap_dark(pic):
    for y, x in zip(*np.nonzero(pic)):
        if px.RAMP_OF[pic[y, x]] == "stone":
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                if not (0 <= y + dy < pic.shape[0] and 0 <= x + dx < pic.shape[1]) or pic[y + dy, x + dx] == 0:
                    pic[y, x] = c("stone", 0)
    return pic


save("camp-fire-out", fire(None))
save("camp-fire-out-winter", fire(None, "winter"))
for k in range(4):
    save(f"camp-fire-{k}", fire(k))


def bench(kind):
    """A split log on two rounds."""
    pic = new(34, 16)
    for x0 in (5, 24):
        for y in range(8, 16):
            for x in range(x0, x0 + 6):
                pic[y, x] = c("bark", 3 if x < x0 + 2 else 2 if x < x0 + 4 else 1)
    for x in range(1, 33):
        for y in range(2, 11):
            s = 6 if y < 4 else 5 if y < 6 else 3 if y < 8 else 2 if y < 10 else 1
            if y in (3, 5) and h2(x // 5, y, 3) > 0.5:
                s -= 1
            pic[y, x] = c("bark", s)
    pic[2, [1, 32]] = pic[10, [1, 32]] = pic[9, [1, 32]] = 0
    for x in range(1, 5):   # the end grain
        for y in range(3, 10):
            pic[y, x] = c("bark", 5 if (x, y) in ((2, 5), (3, 6), (2, 7)) else 4)
    outline(pic)
    if kind == "winter":
        pic = snow(pic, 3, 5)
    tufts(pic, [(3, 11), (22, 30)], 3, tall=3)
    return foot(pic)


save("camp-bench", bench("green"))
save("camp-bench-winter", bench("winter"))

PACK = grid("""
....00000000....
..00SSSSSSss00..
.0SSTTSSSSTssa0.
.0STTTSSSSTssba0
.0SSTTSSSSTssa0.
.00ssTssssTss00.
..0000000000000.
..0BBBBBBBBBAA0.
.0BCCCCCBBBBBAA0
.0BCCCBBBBBBBAA0
.0BBBBBBBBBBAAA0
.0AAAAAggAAAA110
.00BB00gg00BA10.
.0B22B0000B22B10
.0B22BBBBBB22A10
.0BBBBBBBBBBAA10
.0AABBBBBBBAAA10
..01111111111110
...00000000000..
""", {"0": ("siding", 0), "S": ("sage", 3), "s": ("sage", 1), "T": ("siding", 4), "a": ("sage", 2),
      "b": ("sage", 4), "B": ("siding", 3), "C": ("siding", 4), "A": ("siding", 2), "1": ("siding", 1),
      "2": ("siding", 1), "g": ("gold", 3)})
save("camp-pack", PACK)
save("camp-pack-winter", snow(PACK, 2.4, 4))

# The kettle on its tripod: stands a pixel in front of the fire's anchor and straddles it.
pic = new(30, 36)
for (x0, y0), (x1, y1) in (((15, 3), (18, 27)), ((13, 2), (2, 35)), ((16, 2), (27, 35))):
    for k in range(80):
        x, y = int(round(x0 + (x1 - x0) * k / 79)), int(round(y0 + (y1 - y0) * k / 79))
        pic[y, x] = c("bark", 4 if x1 < x0 else 3)
        pic[y, x + 1] = c("bark", 1)
over(pic, grid("""
..b.b.b..
...bCb...
..bCCCb..
...bbb...
""", {"b": ("bark", 1), "C": ("thatch", 5)}), 10, 0)
for y in range(4, 11):
    pic[y, 14] = c("silver", 1 if y % 2 else 3)
KET = grid("""
....000....
..00...00..
.0.......0.
.0..000..0.
.0.01110.0.
00012221000
01233322110
01333222110
.0232221110
.022221110.
..0111110..
...00000...
""", {"0": ("silver", 0), "1": ("silver", 1), "2": ("silver", 2), "3": ("silver", 4)})
over(pic, KET, 9, 10)
save("camp-kettle", pic)
save("camp-kettle-winter", snow(pic, 1.2, 3, where=lambda x, y: y < 20, least=3))


# The signpost.
def sign(kind):
    pic = new(28, 34)
    for y in range(2, 34):
        for x, s in ((12, 0), (13, 3), (14, 2), (15, 1), (16, 0)):
            pic[y, x] = c("timber", s)
    pic[1, 13:16] = c("timber", 0)
    pic[2, 13:15] = c("timber", 4)
    right = grid("""
0000000000000000000..
04444444444444444330.
033223333333223333320
0333333113333333333220
033333333333332333320
02222222222222222220.
0000000000000000000..
""", {str(k): ("timber", k) for k in range(5)})
    left = right[:, ::-1]
    over(pic, right, 6, 4)
    over(pic, left[:, :], 0, 13)
    for x, y in ((14, 6), (14, 15)):  # the nails
        pic[y, x] = c("silver", 0)
    # carved marks: a leaf on one, waves on the other
    for x, y in ((19, 7), (20, 6), (20, 7), (21, 7), (20, 8)):
        pic[y, x] = c("timber", 1)
    for x, y in ((4, 16), (5, 15), (6, 16), (7, 15), (8, 16)):
        pic[y, x] = c("timber", 1)
    if kind == "winter":
        pic = snow(pic, 2.6, 5, least=4, where=lambda x, y: y < 20)
    else:
        for x, y, s in ((13, 31, 3), (13, 32, 3), (14, 32, 2), (13, 30, 2), (12, 32, 1)):
            pic[y, x] = mossy(kind, s)
    tufts(pic, [(9, 19)], 6, tall=5)
    return foot(pic)


for k, n in (("green", ""), ("fall", "-fall"), ("winter", "-winter")):
    save("signpost" + n, sign(k))


# ---------------------------------------------------------------- crossing the water
def footbridge(kind):
    """A deck of round logs between two long side logs, for a path that runs left to right."""
    w, h = 52, 36
    pic = new(w, h)
    n = noise(w, h, 5, 8)
    rng = random.Random(4)

    def lift(x):                 # the span rises a little in the middle
        return int(round(2.4 * (1 - ((x - 25.5) / 26) ** 2)))
    x = 3
    while x < w - 5:             # the deck: short logs, light above, dark seams
        wd = rng.choice((4, 5, 5))
        tone = rng.choice((0, 0, -1))
        for i in range(wd):
            for y in range(6 - lift(x + i), 30 - lift(x + i)):
                s = (3, 5, 4, 3, 2)[i] if i < wd - 1 else 1
                if s > 2:
                    s += tone - (h2(y // 5, x + i, 2) > 0.84)
                if kind == "winter" and s > 2 and n[y, x + i] > 0.5 and not 13 < y < 21:
                    pic[y, x + i] = c("lawn", 7)
                else:
                    pic[y, x + i] = c("bark", s)
        x += wd
    for y0, r in ((3, 5), (28, 6)):     # the side logs, the near one thicker
        for x in range(1, w - 1):
            for k in range(-1, r + 1):
                s = 0 if k in (-1, r) else (6, 5, 4, 3, 2, 1)[k + (r == 5 and k > 2)]
                if s > 1 and h2(x // 6, k, y0) > 0.8:
                    s -= 1
                y = y0 + k - lift(x)
                pic[y, x] = c("bark", s)
                if kind == "winter" and k in (0, 1) and n[5, x] > 0.32 + 0.12 * k:
                    pic[y, x] = c("lawn", 7)
                elif kind != "winter" and 0 <= k < 3 and n[9, x] > 0.6 + 0.08 * k:
                    pic[y, x] = mossy(kind, 4 - k)
        for x in (0, w - 1):
            for k in range(r):
                pic[y0 + k, x] = c("bark", 0)
        for x in (1, 2):                 # cut ends
            for k in range(r):
                pic[y0 + k - lift(x), x] = c("bark", 6 if k < 3 else 5)
    for x in range(4, w - 4):            # the shade under the near log, on the water
        y = 35 - lift(x)
        if y < h and h2(x // 4, 1, 6) > 0.25:
            pic[y, x] = c("water", 1)
    return foot(pic)


for k, n in (("green", ""), ("fall", "-fall"), ("winter", "-winter")):
    save("footbridge" + n, footbridge(k))


def wet(pic, y0, rows=2):
    """The waterline: a dark wet band and a broken ring of light on the water below it."""
    h, w = pic.shape
    for y in range(max(0, y0 - rows), min(h, y0 + 1)):
        for x in range(w):
            if pic[y, x] and px.RAMP_OF[pic[y, x]] in ("stone", "bark"):
                r = px.RAMP_OF[pic[y, x]]
                pic[y, x] = c(r, max(0, min(1, px.STEP_OF[pic[y, x]] - 1)))
    return pic


def ripple(pic, cx, cy, rx, ry, seed):
    """Broken light along the water at the foot of a thing."""
    h, w = pic.shape
    for k in range(200):
        a = k / 200 * 2 * np.pi
        x, y = int(round(cx + rx * np.cos(a))), int(round(cy + ry * np.sin(a)))
        if 0 <= x < w and 0 <= y < h and pic[y, x] == 0 and h2(int(a * 4), 1, seed) > 0.3:
            pic[y, x] = c("water", 6 if h2(int(a * 4), 2, seed) > 0.5 else 5)
    return pic


for k, (name, rx, ry) in enumerate((("a", 6.4, 4.6), ("b", 7, 4.4), ("c", 5.4, 4))):
    pic = new(20, 14)
    stone(pic, 10, 7, rx, ry, 40 + k, flat=2.4)
    outline(pic)
    wet(pic, int(7 + ry), 1)
    body = pic.copy()
    if k != 1:
        for x, y in ((6, 5), (7, 5), (6, 6), (7, 4)):
            body[y, x] = c("leaf", 4 if y < 6 else 3)
    save(f"stepping-stone-{name}", ripple(body, 10, 7.6, rx + 1.6, ry + 1, k))
    dry = pic.copy()
    if k != 1:
        for x, y in ((6, 5), (7, 5), (6, 6), (7, 4)):
            dry[y, x] = c("moss", 3 if y < 6 else 2)
    save(f"stepping-stone-{name}-fall", ripple(dry, 10, 7.6, rx + 1.6, ry + 1, k))
    save(f"stepping-stone-{name}-winter", ripple(snow(pic, 3, k), 10, 7.6, rx + 1.6, ry + 1, k))


# The jetty: shore end, a middle that repeats every 16 px, and the water end with its posts.
def jetty(kind):
    w, h = 32, 58
    pic = new(w, h)
    n = noise(w, h, 5, 3)
    y, k = 0, 0
    heights = [5, 5, 6]          # 16 px: the middle repeats
    while y < 48:
        hh = heights[k % 3]
        l, r = (2, 29) if k % 3 != 1 else (1, 30)
        for i in range(hh):
            for x in range(l, r + 1):
                s = 4 if i == 0 else 3 if i < hh - 2 else 2
                if i == 2 and h2((x + 3 * (k % 3)) // 6, k % 3, 5) > 0.55:
                    s -= 1
                if i == hh - 1:
                    s = 0
                pic[y + i, x] = c("timber", s)
        for x in (5, 26):
            pic[y + 1, x] = c("silver", 0)
        y += hh
        k += 1
    pic[:48][pic[:48] == 0] = 0
    for yy in range(48):
        for x in (1, 2, 29, 30):
            if pic[yy, x] and (pic[yy, x - 1] == 0 or (x < 31 and pic[yy, x + 1] == 0)):
                pic[yy, x] = c("timber", 0)
    # the end beam, the dark under the deck and three posts in the water
    for x in range(2, 30):
        for yy, s in ((48, 2), (49, 1), (50, 0)):
            pic[yy, x] = c("timber", s)
        for yy in range(51, 54):
            pic[yy, x] = c("water", 1 if yy < 53 else 2)
    for x0 in (1, 14, 27):
        for yy in range(46 if x0 != 14 else 50, 57):
            for i, s in enumerate((3, 2, 1, 0)):
                pic[yy, x0 + i] = c("timber", max(0, s - (yy > 53)))
        if x0 != 14:
            for i in range(4):
                pic[44, x0 + i] = c("timber", 0)
                pic[45, x0 + i] = c("timber", 4 if i < 3 else 2)
        for dx, s in ((-1, 5), (0, 6), (1, 6), (2, 5), (3, 6), (4, 5)):
            if 0 <= x0 + dx < w:
                pic[57, x0 + dx] = c("water", s)
    if kind == "winter":
        pic2 = pic.copy()
        for yy in range(48):
            for x in range(2, 30):
                if px.STEP_OF[pic[yy, x]] and px.RAMP_OF[pic[yy, x]] == "timber" and (x < 9 or x > 22):
                    if n[yy % 16, x] + 0.03 * abs(x - 15.5) > 0.72:
                        pic2[yy, x] = c("lawn", 7)
        for x0 in (1, 27):
            pic2[44, x0:x0 + 4] = c("lawn", 7)
            pic2[45, x0:x0 + 4] = c("lawn", 7)
        pic = pic2
    return pic


for kind, tail in (("green", ""), ("winter", "-winter")):
    j = jetty(kind)
    save("jetty-shore" + tail, j[0:16])
    save("jetty-middle" + tail, j[16:32])
    save("jetty-end" + tail, j[32:58])

# ---------------------------------------------------------------- 6. the lake's edge
HEAD = grid("""
.s.
.s.
000
0A1
0A1
0B1
0B1
0B1
000
.s.
""", {"s": ("meadow", 1), "0": ("bark", 0), "A": ("bark", 4), "B": ("bark", 3), "1": ("bark", 2)})
PLUME = grid("""
...p.
..pq.
..qp.
.pqr.
.qpr.
pqqr.
.qrr.
..r..
""", {"p": ("thatch", 6), "q": ("thatch", 5), "r": ("thatch", 3)})


def waterside(name, w, h, stalks, seed, head, blades, low=5):
    """A clump in the shallows: leaves behind, stalks with heads, short leaves in front."""
    pic = new(w, h)
    rng = random.Random(seed)
    cx = w / 2
    for k in range(blades):
        f = rng.uniform(-1, 1)
        blade(pic, cx + f * w * 0.3, h - 2 - rng.randint(0, 2), f * w * 0.24 + rng.uniform(-1.5, 1.5),
              int(h * rng.uniform(0.5, 0.78)), "meadow", [0, 1, 1, 2, 3], width=2)
    for x, top, lean in stalks:
        blade(pic, x, h - 2, lean, h - 2 - top, "meadow", [1, 1, 2], bend=1.2)
        hd = head[:, ::-1] if lean < 0 and head is PLUME else head
        over(pic, hd, x + lean - 1 - (head is PLUME), top - 1)
    for k in range(blades // 2):
        f = rng.uniform(-1, 1)
        blade(pic, cx + f * w * 0.32, h - 1 - rng.randint(0, 1), f * 3, rng.randint(low, low + 4),
              "meadow", [1, 2, 3, 4], width=1)
    save(name, foot(pic))
    dry = remap(pic, {"meadow": ("thatch", [1, 2, 3, 4, 5, 6, 7, 7])})
    for x, top, lean in stalks:     # a little snow on the heads, ice at the foot
        for dx in (0, 1):
            dry[max(0, top - (0 if head is PLUME else -1)), min(w - 1, x + lean + dx - 1)] = c("lawn", 7)
    for x in range(int(cx - w * 0.36), int(cx + w * 0.36)):
        if h2(x // 3, 1, seed) > 0.3:
            dry[h - 1, x] = c("lawn", 7)
            if h2(x, 2, seed) > 0.5:
                dry[h - 2, x] = c("lawn", 7)
    save(name + "-winter", foot(dry))


waterside("reeds-a", 24, 30, [(7, 6, -2), (12, 1, 0), (17, 4, 2)], 5, PLUME, 14)
waterside("reeds-b", 32, 32, [(8, 9, -3), (13, 4, -1), (18, 2, 1), (23, 7, 2), (27, 13, 2)], 6, PLUME, 22)
waterside("reeds-c", 18, 22, [(7, 5, -1), (12, 2, 1)], 7, PLUME, 9)
waterside("bulrushes", 26, 34, [(6, 9, -1), (11, 2, 0), (16, 5, 1), (21, 12, 1)], 8, HEAD, 15)


def sunk_log(kind):
    """A log half under water, its broken root end up on the left."""
    w, h = 52, 24
    pic, _, _ = wood(w, h, [(((12, 9), (16, 4), (17, -2)), 2.4, 1.2), (((48, 21), (28, 15), (6, 11)), 4.2, 6.4),
                            (((31, 14), (34, 9), (39, 5)), 2.0, 1.0)], SEED + 40, fiss=2)
    for y in range(h):
        for x in range(w):
            d = np.hypot((x + 0.5 - 6) / 5, (y + 0.5 - 11) / 6.4)
            if d < 1:
                pic[y, x] = c("bark", 0 if d < 0.55 else 5 if y < 11 else 4)
    line = [int(round(15 + 0.11 * x)) for x in range(w)]
    for x in range(w):
        pic[min(h, line[x] + 1):, x] = 0
    outline(pic)
    if kind == "winter":
        pic = snow(pic, 3, 4)
    else:
        moss_top(pic, 4, 6, where=lambda x, y: 13 < x < 40 and y > 5, kind=kind)
    for x in range(1, w):
        col = np.nonzero(pic[:, x])[0]
        if len(col) and col[-1] > 10:
            y = col[-1]
            pic[y - 1, x] = c("bark", 1)
            pic[y, x] = c("bark", 0)
            if y + 1 < h:
                pic[y + 1, x] = c("water", 6 if h2(x // 3, 3, 1) > 0.35 else 2)
            if y + 2 < h:
                pic[y + 2, x] = c("water", 5 if h2(x // 4, 4, 1) > 0.75 else 2)
    return foot(pic)


for k, n in (("green", ""), ("fall", "-fall"), ("winter", "-winter")):
    save("sunk-log" + n, sunk_log(k))

for name, w, h, blocks, cr in (
        ("shore-stone-a", 28, 20, [(16, 9, 10, 8, {"flat": 2.7}), (7, 13, 5.5, 4.5)], [((17, 2), (15, 7), (18, 13))]),
        ("shore-stone-b", 18, 13, [(9, 6.5, 7, 5.4, {"flat": 2.5, "tilt": 0.1})], [((10, 2), (9, 6), (11, 9))])):
    base = new(w, h)
    for k, b in enumerate(blocks):
        stone(base, *b[:4], 60 + w + k, **(b[4] if len(b) > 4 else {}))
    for pts in cr:
        crack(base, pts)
    outline(base)
    for kind, tail in (("green", ""), ("fall", "-fall"), ("winter", "-winter")):
        q = snow(base, 3, 2) if kind == "winter" else moss_top(
            base.copy(), 4, 3, where=lambda x, y: x < w * 0.55, kind=kind)
        bot = np.nonzero(q.any(axis=1))[0][-1]
        wet(q, bot, 2)
        save(name + tail, foot(ripple(q, w / 2, bot - 2, w / 2 - 1.5, 3.6, 3)))

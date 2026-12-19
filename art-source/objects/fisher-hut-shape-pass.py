#!/usr/bin/env python3
"""fisher-hut-shape-pass: the O3 shape pass on the Brimmer fisher's hut (note 138), one shot.

Reuses the frozen seed's helpers and rebuilds the hut with shape-level changes (canvas 144 by 144,
door tile x 64 to 79, prop cells and the shut door overlay are unchanged):
  - the turf dome: clumped light and dark masses, an irregular lumpy outline, tufts breaking the
    silhouette, flower specks, a lumpier overhang where the turf meets the soil face;
  - the water: a calm band with a few light ripple strokes, posts that stand in the water with a
    ring and short dark reflections, three tall reed clumps;
  - the jetty: a plank deck with board ends and two piles, a domed wicker trap on it (weave);
  - the soil face: stones and roots on the right flank as well;
  - the goods windows a little taller, the net a diamond mesh with a sag, the wicker trap redrawn,
    a readable hat on the peg of the open overlay;
  - winter on the same forms (needle turf, snow), flower specks left out.
Written once; the PNGs are the source now and fisher-hut-seed.py is frozen. Run from art-source/
only to redo the whole pass:  python3 objects/fisher-hut-shape-pass.py
"""
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

# the seed's helpers without running its writes
_src = open(os.path.join(HERE, "fisher-hut-seed.py")).read().split("\na = building()")[0]
_src = re.sub(r"\nFROZEN = (True|False)", "\nFROZEN = False", _src)
S = {"__file__": os.path.join(HERE, "fisher-hut-seed.py"), "__name__": "seed"}
exec(compile(_src, "fisher-hut-seed.py", "exec"), S)
I = px.INDEX_OF
OY, DX, DB, R = S["OY"], S["DX"], S["DB"], S["R"]
SX0, SX1, WALL0, WALL1, WATER0, WALK, SOIL_FACE = S["SX0"], S["SX1"], S["WALL0"], S["WALL1"], S["WATER0"], S["WALK"], S["SOIL_FACE"]
H, W = 128, 144


def smooth_noise(seed, passes=2):
    r = np.random.default_rng(seed)
    n = r.random((H, W))
    for _ in range(passes):
        p = np.pad(n, 1, mode="edge")
        n = sum(p[1 + dy : 1 + dy + H, 1 + dx : 1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    return (n - n.min()) / (n.max() - n.min())


def inside_dist(m, cap=5):
    """Steps in from the edge (1 = edge pixel) and out from it (-1 = just outside), 4 neighbours."""
    d = np.zeros(m.shape, int)
    for sign, start in ((1, m), (-1, ~m)):
        cur = start.copy()
        for k in range(1, cap + 1):
            er = cur.copy()
            er[1:, :] &= cur[:-1, :]
            er[:-1, :] &= cur[1:, :]
            er[:, 1:] &= cur[:, :-1]
            er[:, :-1] &= cur[:, 1:]
            d[cur & ~er] = sign * k
            cur = er
        d[cur] = sign * (cap + 1)
    return d


def dome(c, r):
    """Redraw the turf dome (rows above the soil face) with lumps, clumps and a lumpy lip."""
    a = c.a
    ramp = px.RAMP_OF
    leaf = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if a[y, x] and ramp[a[y, x]] == "leaf":
                leaf[y, x] = True
    oldlip = {}
    for x in range(W):
        ys = [y for y in range(50, 80) if c.ramp_at(x, y) == "soil"]
        oldlip[x] = ys[0] if ys else None
    m0 = leaf.copy()
    for y in range(H):  # fill rows between the extremes
        xs = np.nonzero(leaf[y])[0]
        if len(xs):
            m0[y, xs.min() : xs.max() + 1] = True
    n_edge = smooth_noise(21, 1)
    n_clump = smooth_noise(33, 3)
    n_fine = smooth_noise(47, 1)
    d0 = inside_dist(m0)
    mask = m0.copy()
    for y in range(H):
        wt = 1.0 if y < 46 else max(0.0, (58 - y) / 12.0)
        if wt <= 0:
            continue
        for x in range(W):
            if -4 <= d0[y, x] <= 4:
                v = d0[y, x] - 0.5 + wt * (n_edge[y, x] - 0.5) * 6.0
                if y < 40:
                    v += 0.9 * math.sin(x * 0.55) + 0.7 * math.sin(x * 1.31 + 1.0)
                mask[y, x] = v >= 0
    # the lip: turf hangs lower in lumps, soil shows through in notches
    newlip = {}
    for x in range(W):
        if oldlip[x] is None:
            continue
        lump = 1.7 * math.sin(x * 0.52 + 0.7) + 1.2 * math.sin(x * 0.91 + 2.1)
        newlip[x] = oldlip[x] + max(-2, min(3, int(round(lump))))
    for x, nl in newlip.items():
        ol = oldlip[x]
        for y in range(52, ol + 8):
            mask[y, x] = y < nl and 5 <= x <= 139
    for x, nl in newlip.items():  # soil where the turf now ends
        for y in range(nl, oldlip[x]):
            c.put(x, y, "soil", 2 if (x + y) % 3 else 3)
        c.put(x, nl, "soil", 1)
        if (x * 7) % 3:
            c.put(x, nl + 1, "soil", 1)
    dd = inside_dist(mask)
    for y in range(H):
        for x in range(W):
            if mask[y, x]:
                u = 0.6 * (x - 72) / 67.0 + 0.75 * (y - 8) / 56.0
                s = 4 if u < 0.05 else 3 if u < 0.75 else 2
                n = n_clump[y, x]
                if n > 0.66:
                    s += 1
                elif n < 0.33:
                    s -= 1
                if y > 1 and n_clump[y - 2, x] > 0.6 and n < 0.52:
                    s -= 1  # the shadow under a light mass
                if n > 0.76 and u < 0.1:
                    s = 5
                if dd[y, x] <= 2 and (x > 72 or y > 45):
                    s = min(s, 2)
                if dd[y, x] == 1 and x > 72:
                    s = 1
                s = max(1, min(5, s))
                nl = newlip.get(x)
                if nl is not None and y >= 50:
                    if nl - y == 1:
                        s = 1
                    elif nl - y == 2:
                        s = min(s, 2)
                c.put(x, y, "leaf", s)
            elif a[y, x] and ramp[a[y, x]] == "leaf":
                a[y, x] = 0
    return mask, dd


def flicks(c, mask, r):
    """Tufts breaking the dome silhouette: short blades just outside the outline."""
    top = {}
    for x in range(W):
        ys = np.nonzero(mask[:, x])[0]
        ys = ys[ys < 58]
        if len(ys):
            top[x] = int(ys.min())
    xs = sorted(top)
    x = xs[0] + 4
    while x < xs[-1] - 3:
        y = top[x] - 2  # the outline is at top - 1
        if c.a[y, x] == 0 and y > 4 and not (96 <= x <= 115 and y < 46):
            h = int(r.integers(2, 4))
            lean = int(r.choice([-1, 0, 1]))
            for k in range(h):
                c.put(x + (lean if k == h - 1 else 0), y - k, "leaf", 3 if k < h - 1 else 4)
            c.put(x - 1, y, "leaf", 2)
        x += int(r.integers(7, 12))


def specks(c, mask, dd, r):
    """Wild flower specks on the lit masses of the dome."""
    n = tries = 0
    while n < 22 and tries < 4000:
        tries += 1
        x, y = int(r.integers(10, 135)), int(r.integers(18, 54))
        if not mask[y, x] or dd[y, x] < 3 or c.ramp_at(x, y) != "leaf" or (96 <= x <= 115 and y < 46):
            continue
        col = [("gold", 4), ("cream", 4), ("fruit", 3)][int(r.integers(0, 3))]
        c.put(x, y, *col)
        if r.random() < 0.4 and c.ramp_at(x + 1, y + 1) == "leaf":
            c.put(x + 1, y + 1, *col)
        n += 1


def face_extras(c, r):
    """Stones and roots on the right flank of the soil face, as the approved burrows have."""
    for (sx, sy, k) in ((100, 66, 2.0), (111, 70, 2.5), (121, 66, 1.5), (128, 71, 2.0), (136, 68, 1.5), (92, 71, 1.5)):
        if c.ramp_at(sx, sy) == "soil":
            c.disc(sx, sy, k, "stone", 3)
            c.put(sx - 1, sy - 1, "stone", 4)
            c.rect(int(sx - k), int(sy + k), int(sx + k), int(sy + k), "stone", 1)
    for (rx0, steps) in ((106, ((0, 2), (1, 2), (0, 2), (-1, 2))), (126, ((0, 2), (-1, 2), (0, 3), (1, 2))),
                         (96, ((0, 2), (1, 2), (0, 2)))):
        x = rx0
        y = next((yy for yy in range(55, 72) if c.ramp_at(rx0, yy) == "soil"), None)
        if y is None:
            continue
        for dx, dy in steps:
            for _ in range(dy):
                if c.ramp_at(x, y) == "soil":
                    c.put(x, y, "soil", 1 if (x + y) % 2 else 0)
                y += 1
            x += dx
    for _ in range(40):  # pebbles
        x, y = int(r.integers(94, 138)), int(r.integers(64, 74))
        if c.ramp_at(x, y) == "soil" and c.ramp_at(x + 1, y) == "soil":
            c.put(x, y, "dirt", 1)


def wicker_trap(c, x, yb, w=10, h=9):
    """A domed wicker eel trap: diamond weave, hoops, a dark mouth, a rope loop."""
    cx = x + (w - 1) / 2.0
    for y in range(yb - h + 1, yb + 1):
        for xx in range(x, x + w):
            if y < yb - 3 and ((xx - cx) / (w / 2.0)) ** 2 + ((yb - 3 - y) / float(h - 3)) ** 2 > 1.0:
                continue
            s = 3
            if (xx + y) % 4 == 0:
                s = 5 if xx < cx + 1 else 4
            elif (xx - y) % 4 == 0:
                s = 1
            if xx >= x + w - 2:
                s = 1 if (xx + y) % 2 else 3
            if y in (yb - 3, yb - h + 3):
                s = 1  # the hoops
            c.put(xx, y, "thatch", s)
    c.rect(x, yb, x + w - 1, yb, "thatch", 1)
    c.rect(int(cx) - 1, yb - 2, int(cx), yb - 1, "thatch", 0)  # the mouth
    c.put(int(cx), yb - h, "linen", 3)
    c.put(int(cx) + 1, yb - h, "linen", 3)


def net(c):
    """A drying net between two poles: diamond mesh, a sagging top cord with floats, weights below."""
    for x in range(5, 17):
        t = ((x - 10.5) / 6.0) ** 2
        top = 79 + int(round(4 * (1 - t)))
        bot = 100 + int(round(6 * (1 - t)))
        for y in range(top, bot + 1):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                c.put(x, y, "cream", 4 if (x + y) % 2 else 3)
        c.put(x, top, "cream", 3)
        if x % 3 == 0:
            c.disc(x, top - 1, 1.2, "fruit", 3)  # cork floats
            c.put(x, top - 2, "fruit", 4)
        if x % 3 == 1:
            c.put(x, bot + 1, "stone", 3)         # lead weights
            c.put(x, bot + 2, "stone", 1)
    for sx in (3, 17):
        c.rect(sx, 76, sx + 1, 113, "post", 3)
        c.rect(sx, 76, sx, 113, "post", 4)
        c.rect(sx + 1, 76, sx + 1, 113, "post", 1)


def window(c, wx0, wx1):
    """A goods window two rows taller, bigger fish and floats."""
    y0, y1 = 90, 102
    c.rect(wx0 - 2, 87, wx1 + 2, 88, "post", 4)
    c.rect(wx0 - 2, 89, wx0 - 2, 103, "post", 4)
    c.rect(wx1 + 2, 89, wx1 + 2, 103, "post", 2)
    c.rect(wx0 - 2, 103, wx1 + 2, 105, "post", 4)
    c.rect(wx0 - 2, 105, wx1 + 2, 105, "post", 1)
    c.rect(wx0, y0, wx1, y1, "glass", 1)
    for y in range(y0, y1 + 1, 3):
        for x in range(wx0, wx1 + 1):
            if (x + y) % 5 == 0:
                c.put(x, y, "glass", 2)
    for k, fx in enumerate((wx0 + 2, wx0 + 7, wx0 + 12)):  # hanging fish on strings
        c.rect(fx + 1, y0, fx + 1, y0 + 1, "linen", 3)
        c.rect(fx, y0 + 2, fx + 2, y0 + 8, "azure", 3 if k % 2 == 0 else 2)
        c.rect(fx, y0 + 2, fx, y0 + 7, "azure", 4)
        c.rect(fx + 1, y0 + 8, fx + 1, y0 + 9, "azure", 2)
        c.put(fx + 1, y0 + 4, "cream", 4)
        c.put(fx + 1, y0 + 6, "cream", 3)
        c.put(fx + 2, y0 + 3, "cream", 4)
    for lx in (wx1 - 2, wx1):  # lures
        c.rect(lx, y0, lx, y0 + 1, "linen", 3)
        c.rect(lx, y0 + 2, lx, y0 + 5, "gold", 4)
    c.rect(wx0, y1 - 1, wx1, y1 - 1, "post", 3)
    c.rect(wx0, y1, wx1, y1, "post", 1)
    for fx, col in ((wx0 + 2, "fruit"), (wx0 + 6, "cream"), (wx0 + 10, "fruit")):  # floats
        c.disc(fx, y1 - 3, 2.0, col, 3)
        c.put(fx - 1, y1 - 4, "cream", 4)
    for yy in range(y1 - 7, y1 - 1):  # a coil of line
        for xx in range(wx0 + 13, wx0 + 20):
            if (xx - wx0 - 16) ** 2 + (yy - y1 + 4.5) ** 2 <= 8 and (xx + yy) % 2 == 0:
                c.put(xx, yy, "thatch", 4)


def water(c, r):
    """A calm water band with a few light ripple strokes."""
    for y in range(WATER0, H):
        for x in range(W):
            if WALK[0] - 1 <= x <= WALK[1] + 1:
                continue
            c.put(x, y, "water", 3 if (y == WATER0 or y >= 125) else 4)
    for _ in range(46):  # ripple strokes
        x, y = int(r.integers(1, 140)), int(r.integers(WATER0 + 2, 126))
        ln = int(r.integers(3, 6))
        if y % 2 == 0:
            y += 1
        for k in range(ln):
            if not (WALK[0] - 1 <= x + k <= WALK[1] + 1):
                c.put(x + k, y, "water", 6 if k else 5)
    for _ in range(18):  # a few dark ones
        x, y = int(r.integers(1, 138)), int(r.integers(WATER0 + 3, 127))
        for k in range(3):
            if not (WALK[0] - 1 <= x + k <= WALK[1] + 1):
                c.put(x + k, y, "water", 3)


def pile(c, sx, w, top, base):
    """A post standing in water: the shaft to the water line, a light ring, a dark reflection."""
    c.rect(sx, top, sx + w - 1, base, "post", 2)
    c.rect(sx, top, sx, base, "post", 3)
    c.rect(sx + w - 1, top, sx + w - 1, base, "post", 0)
    c.rect(sx - 1, base + 1, sx + w, base + 1, "water", 6)   # the ring
    c.rect(sx - 2, base + 2, sx + w + 1, base + 2, "water", 5)
    for k, yy in enumerate((base + 3, base + 4, base + 5)):  # the reflection, wavering
        off = (0, 1, 0)[k]
        c.rect(sx + off, yy, sx + w - 1 + off, yy, "water", 0 if k < 2 else 3)


def reed_clump(c, cx, base, heights):
    for k, h in enumerate(heights):
        x = cx - len(heights) + 1 + k * 2
        lean = (-1, 1, 0)[k % 3]
        for j in range(h):
            xx = x + (lean if j > h * 0.6 else 0)
            c.put(xx, base - j, "grass", 3 if j > 2 else 1)
            if j % 3 == 1:
                c.put(xx - 1, base - j, "grass", 4)
        c.rect(x + lean - 1, base - h, x + lean, base - h + 2, "dirt", 2)  # a seed head
        c.put(x + lean, base - h - 1, "dirt", 1)
    c.rect(cx - len(heights), base, cx + len(heights), base, "grass", 1)
    c.rect(cx - len(heights) + 1, base + 1, cx + len(heights) - 1, base + 1, "water", 7)


def building():
    r = np.random.default_rng(3)
    c = mb.C(W, H, 41)
    mb.mound(c, 72, 66, 8, 46, SOIL_FACE, 114)
    turf_to_leaf = {1: 1, 2: 2, 3: 3, 4: 3, 5: 4, 6: 4, 7: 4}
    for y in range(c.h):
        for x in range(c.w):
            rp = c.ramp_at(x, y)
            if rp == "dirt":
                c.put(x, y, "soil", int(px.STEP_OF[c.a[y, x]]))
            elif rp == "turf":
                c.put(x, y, "leaf", turf_to_leaf[int(px.STEP_OF[c.a[y, x]])])
            elif rp == "bloom":
                c.put(x, y, "leaf", 4)
    for _ in range(50):  # stones in the soil face (as the seed)
        x, y = int(r.integers(14, 130)), int(r.integers(SOIL_FACE + 3, 108))
        if c.ramp_at(x, y) == "soil" and c.ramp_at(x + 3, y) == "soil":
            k = float(r.choice([1.5, 2, 2.5]))
            c.disc(x, y, k, "stone", 3)
            c.put(x - 1, y - 1, "stone", 4)
            c.rect(int(x - k), int(y + k), int(x + k), int(y + k), "stone", 1)
    rr = np.random.default_rng(101)
    mask, dd = dome(c, rr)
    face_extras(c, rr)
    mb.chimney(c, 100, 3, 44, w=12, smoke=False)
    mb.window_round(c, 30, 67, r=4)
    water(c, rr)
    c.planks(SX0, WALL0, SX1, WALL1, "post", 3, 4, 2, pitch=5, vertical=True)
    c.rect(SX0 - 2, WALL1 + 1, SX1 + 2, WALL1 + 2, "post", 4)   # the landing edge
    c.rect(SX0 - 2, WALL1 + 3, SX1 + 2, WALL1 + 3, "post", 1)
    mb.shingles(c, 2, 131, 75, 85, "roof", 4, 3, 2)
    c.rect(2, 86, 131, 86, "post", 0)
    for sx in (10, 28, 50, 90, 108, 120):  # stilts standing in the water
        pile(c, sx, 4, WALL1 + 4, 121)
    for k, (sx0, sx1) in enumerate(((59, 85), (60, 84), (61, 83), (62, 82))):  # the stair down
        y0 = 114 + 4 * k
        c.rect(sx0, y0, sx1, y0 + 2, "post", 4 if k % 2 == 0 else 3)
        c.rect(sx0, y0 + 3, sx1, y0 + 3, "post", 1)
    for wx0, wx1 in ((24, 44), (107, 125)):
        window(c, wx0, wx1)
    S["doorway"](c, DX, DB)
    net(c)
    wicker_trap(c, 6, 113)
    for x in range(126, 144):  # the jetty deck: top boards, front face
        for k, s in enumerate((4, 3, 3, 2, 1)):
            c.put(x, 112 + k, "post", s)
    for x in range(128, 144, 4):  # board ends: seams, bonded between the two rows
        c.rect(x, 112, x, 113, "post", 1)
        c.rect(x + 2, 114, x + 2, 115, "post", 1)
    c.rect(143, 112, 143, 116, "post", 0)
    for sx in (130, 138):
        pile(c, sx, 3, 117, 121)
    wicker_trap(c, 131, 111)
    for cx, hs in ((21, (14, 11, 15)), (41, (12, 16, 13)), (99, (15, 12, 14))):  # reed clumps
        reed_clump(c, cx, 124, hs)
    c.outline()
    return c.a.copy(), mask, dd, rr


def overlay_open():
    c = mb.C(W, H, 6)
    S["doorway"](c, DX, DB)
    cy = DB - 14
    x0 = DX - R
    for y in range(cy - R + 2, DB + 1):
        for x in range(x0, x0 + 6):
            if (x - DX) ** 2 + (y - cy) ** 2 <= R * R + R * 0.6 or y >= cy:
                k = x - x0
                c.put(x, y, "cloth", 1 if k == 5 else 4 if k == 0 else 3)
    for yy in (cy - 4, cy + 7):
        c.rect(x0, yy, x0 + 5, yy, "stone", 1)
        c.rect(x0, yy + 1, x0 + 5, yy + 1, "stone", 0)
    c.rect(x0 + 2, cy - 1, x0 + 3, cy, "stone", 4)
    # the hat on the peg: a blue felt hat with a brim and a gold band, readable at 1x
    px0, py = DX + R + 5, DB - 26
    c.rect(px0, py, px0 + 3, py, "post", 1)
    c.put(px0 + 3, py + 1, "post", 3)
    hx, hy = px0 + 1, py + 3   # top-left of the hat
    c.rect(hx + 1, hy, hx + 6, hy + 4, "azure", 3)      # crown
    c.rect(hx + 1, hy, hx + 1, hy + 4, "azure", 4)
    c.rect(hx + 6, hy, hx + 6, hy + 4, "azure", 2)
    c.rect(hx + 2, hy, hx + 5, hy, "azure", 4)
    c.rect(hx + 1, hy + 3, hx + 6, hy + 3, "gold", 4)   # band
    c.rect(hx - 1, hy + 5, hx + 8, hy + 5, "azure", 2)  # brim
    c.rect(hx - 1, hy + 5, hx + 1, hy + 5, "azure", 3)
    c.rect(hx - 1, hy + 6, hx + 8, hy + 6, "azure", 0)
    c.rect(hx + 1, hy - 1, hx + 6, hy - 1, "azure", 0)
    c.rect(hx, hy, hx, hy + 4, "azure", 0)
    c.rect(hx + 7, hy, hx + 7, hy + 4, "azure", 0)
    c.put(hx - 2, hy + 5, "azure", 0)
    c.put(hx + 9, hy + 5, "azure", 0)
    return c.a.copy()


def pad(arr):
    return np.vstack([np.zeros((OY, arr.shape[1]), arr.dtype), arr])


def main():
    a, mask, dd, rr = building()
    c = mb.C(W, H, 1)
    c.a = a.copy()
    flicks(c, mask, rr)
    base = c.a.copy()            # summer without specks: the winter source
    specks(c, mask, dd, rr)
    summer = c.a.copy()
    fa = lambda arr: S["with_smoke"](pad(arr), 106, OY + 1, 5)
    px.write_indexed(fa(summer), os.path.join(HERE, "fisher-hut.png"))
    px.write_indexed(fa(S["snow"](base)), os.path.join(HERE, "fisher-hut-winter.png"))
    px.write_indexed(pad(overlay_open()), os.path.join(HERE, "fisher-hut-door-open.png"))
    print("wrote fisher-hut, -winter, -door-open")


main()

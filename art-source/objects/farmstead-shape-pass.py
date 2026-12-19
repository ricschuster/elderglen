#!/usr/bin/env python3
"""farmstead-shape-pass: the O3 shape pass on the Brimmer forest farmstead (note 138), one shot.

Edits the seed's PNGs in place (canvas 256 by 160, red door x 62 to 82 on the door tile x 64 to 79,
foot row 158, prop cells all unchanged):
  - the turf dome in the hatter's greens (leaf ramp): clumped light and dark masses, a lumpy outline,
    tufts, flower specks, a lumpy overhang onto the soil face; a turf shoulder spills over the
    byre's left roof edge and a soil buttress with stones laps the left gable wall, so burrow and
    byre read as one bank;
  - the byre roof redrawn as the barn's thatch: soft combed layers, a thick rounded eave with a
    dark underside band, a ridge roll with bindings; a little lower and wider;
  - bays: dark back wall with planks, a stall partition, straw floor; a bigger cow head with dark
    patches, ears, horn stubs; the trough with water highlights;
  - the soil face: plain soil, a few big set stones in groups and a stone footing, windows kept;
  - the open overlay: a soft warm fill in three flat bands, a readable hat on the peg;
  - the hay rick moved off the canvas edge, rounded, with a shaded side and rope ties;
  - chimney smoke as three soft puffs.
Winter follows (needle turf from the same steps, snow, no specks).
Written once; the PNGs are the source now and farmstead-seed.py is frozen. Run from art-source/
only to redo the pass (it needs the seed's PNGs):  python3 objects/farmstead-shape-pass.py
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
from PIL import Image  # noqa: E402

FROZEN = True  # the pictures have had their hand pass (farmstead-hand.py); the PNGs are the source

# the seed's helpers without running its writes
_src = open(os.path.join(HERE, "farmstead-seed.py")).read().split("\na = building()")[0]
_src = re.sub(r"\nFROZEN = (True|False)", "\nFROZEN = False", _src)
S = {"__file__": os.path.join(HERE, "farmstead-seed.py"), "__name__": "seed"}
exec(compile(_src, "farmstead-seed.py", "exec"), S)
I = px.INDEX_OF
RAMP = px.RAMP_OF
W, H = 256, 160
DX, DB, R = S["DX"], S["DB"], S["R"]
BCX = S["BCX"]


def load(name):
    return np.array(Image.open(os.path.join(HERE, name)), dtype=np.uint8)


def smooth_noise(seed, passes=2):
    r = np.random.default_rng(seed)
    n = r.random((H, W))
    for _ in range(passes):
        p = np.pad(n, 1, mode="edge")
        n = sum(p[1 + dy : 1 + dy + H, 1 + dx : 1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    return (n - n.min()) / (n.max() - n.min())


def inside_dist(m, cap=5):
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


def hash2(x, y, k=0):
    v = (x * 73856093 ^ y * 19349663 ^ (k + 1) * 83492791) & 0xFFFF
    return (v % 1000) / 1000.0


# ---- roof geometry ------------------------------------------------------------------------
RTOP, REAVE, RH0, RH1 = 68, 111, 26, 70


def roof_x(y):
    """Left edge of the new roof at row y."""
    t = (y - RTOP) / float(REAVE - RTOP)
    return int(BCX - RH0 - (RH1 - RH0) * t)


def thatch_roof(c):
    r = np.random.default_rng(5)
    for y in range(RTOP, REAVE + 1):
        t = (y - RTOP) / float(REAVE - RTOP)
        x0 = int(BCX - RH0 - (RH1 - RH0) * t)
        x1 = int(BCX + RH0 + (RH1 - RH0) * t)
        rows_to_eave = REAVE - y
        if rows_to_eave < 4:   # the eave rolls in at both ends
            x0 += (3, 2, 1, 0)[rows_to_eave] if rows_to_eave < 3 else 0
            x1 -= (3, 2, 1, 0)[rows_to_eave] if rows_to_eave < 3 else 0
        layer = (y - RTOP - 4) // 6
        lrow = (y - RTOP - 4) % 6
        for x in range(x0, x1 + 1):
            if y < RTOP + 4:
                continue  # the ridge roll is drawn separately
            # soft combed layers: a lit top row, a body of step 4 with fine short strokes, a
            # broken darker bottom row (the barn's thatch has no bold dashes)
            s = 4
            if lrow == 0 and hash2(x // 3, layer, 1) > 0.25:
                s = 5
            elif lrow == 5 and hash2(x // 2, layer, 3) > 0.4:
                s = 3
            else:
                g = hash2(x, y // 2 + layer, 7)
                if g > 0.9:
                    s = 5
                elif g < 0.07:
                    s = 3
            if t < 0.3 and lrow == 0:
                s = 6
            # the eave: thick, darker underside band
            if y > REAVE - 9:
                s = 4 if y < REAVE - 6 else 3
                if hash2(x, y, 11) > 0.8:
                    s -= 1
            if y > REAVE - 6:
                s = (3, 2, 2, 2, 1, 1)[y - (REAVE - 5)] if y - (REAVE - 5) < 6 else 1
                if (x + y) % 5 == 0 and y < REAVE - 1:
                    s += 1
            if y == REAVE:
                s = 0
            # lit left edge, shaded right edge
            if x <= x0 + 1:
                s = min(6, s + 1)
            if x >= x1 - 2:
                s = max(1, s - 1)
            if x == x0 or x == x1 or y == REAVE:
                s = 0 if (x == x1 or y == REAVE or lrow in (0, 5)) else min(s, 2)
            c.put(x, y, "thatch", max(0, min(7, s)))
        # ragged layer ends: a few hanging straws along the slopes
    # ridge roll with a binding: rounded cap, light top, bound every 9 px
    rx0, rx1 = BCX - RH0 - 3, BCX + RH0 + 3
    for x in range(rx0, rx1 + 1):
        edge = x in (rx0, rx0 + 1, rx1, rx1 - 1)
        if x in (rx0, rx1):
            c.put(x, RTOP - 2, "thatch", 0)
        else:
            c.put(x, RTOP - 3, "thatch", 0)
        if x in (rx0, rx1):
            continue
        c.put(x, RTOP - 2, "thatch", 5 if not edge else 4)
        c.put(x, RTOP - 1, "thatch", 6 if x < BCX + 8 else 5)
        c.put(x, RTOP, "thatch", 5 if x < BCX + 8 else 4)
        c.put(x, RTOP + 1, "thatch", 4)
        c.put(x, RTOP + 2, "thatch", 3)
        c.put(x, RTOP + 3, "thatch", 2)
    for x in range(rx0 + 5, rx1 - 3, 9):  # the binding: sprung ties
        for k in range(-2, 3):
            c.put(x + (1 if k > 0 else 0), RTOP + k, "post", 3 if k < 2 else 1)
            c.put(x + 2, RTOP + k, "post", 1)


# ---- turf dome, shoulder, soil face ---------------------------------------------------------
def dome_and_bank(c, a_ref):
    a = c.a
    r = np.random.default_rng(101)
    turf = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if a_ref[y, x] and RAMP[a_ref[y, x]] == "turf":
                turf[y, x] = True
    m0 = turf.copy()
    for y in range(H):  # fill rows between the extremes (the chimney stands inside)
        xs = np.nonzero(turf[y])[0]
        if len(xs):
            m0[y, xs.min() : xs.max() + 1] = True
    # the shoulder: turf wraps over the byre's left roof edge
    wedge = np.zeros((H, W), bool)
    for y in range(76, REAVE + 1):
        for x in range(104, 150):
            if x <= roof_x(y) + 4 and y >= 79 + (x - 116) * 0.42:
                wedge[y, x] = True
    m0 |= wedge
    n_edge = smooth_noise(21, 1)
    n_clump = smooth_noise(33, 4)
    n_mid = smooth_noise(35, 2)
    d0 = inside_dist(m0)
    mask = m0.copy()
    for y in range(H):
        wt = 1.0 if y < 86 else max(0.0, (98 - y) / 12.0)
        if wt <= 0:
            continue
        for x in range(W):
            if -4 <= d0[y, x] <= 4:
                v = d0[y, x] - 0.5 + wt * (n_edge[y, x] - 0.5) * 6.0
                if y < 70:
                    v += 0.8 * math.sin(x * 0.55) + 0.6 * math.sin(x * 1.31 + 1.0)
                mask[y, x] = v >= 0
    # the chimney is not turf: keep its pixels
    chim = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if a_ref[y, x] and RAMP[a_ref[y, x]] not in ("turf", "soil", "stone", "thatch", "wool") and x < 60 and y < 70:
                chim[y, x] = True
    mask &= ~chim
    # lumpy lip: the turf hangs lower in lumps, soil shows in notches
    lipx = {}
    for x in range(3, 150):
        lump = 1.7 * math.sin(x * 0.52 + 0.7) + 1.2 * math.sin(x * 0.91 + 2.1)
        base = 99 if x < 116 else int(79 + (x - 116) * 0.42) + 15
        lipx[x] = base + max(-2, min(3, int(round(lump))))
    for x in range(W):
        for y in range(40, 112):
            if mask[y, x] and x in lipx and y >= lipx[x]:
                mask[y, x] = False
    # clear the old dome (turf, its outline) and the old roof's left part before redrawing
    for y in range(H):
        for x in range(W):
            if a[y, x] and RAMP[a[y, x]] == "turf":
                a[y, x] = 0
    dd = inside_dist(mask)
    for y in range(H):
        for x in range(W):
            if not mask[y, x]:
                continue
            u = 0.6 * (x - 62) / 59.0 + 0.75 * (y - 29) / 70.0 + (n_mid[y, x] - 0.5) * 0.9 + (n_clump[y, x] - 0.5) * 0.7
            s = 4 if u < 0.2 else 3 if u < 0.95 else 2
            n = 0.65 * n_clump[y, x] + 0.35 * n_mid[y, x]
            if n > 0.62:
                s += 1
            elif n < 0.38:
                s -= 1
            if y > 1 and n_clump[y - 3, x] > 0.62 and n < 0.5:
                s -= 1
            if n > 0.74 and u < 0.2:
                s = 5
            if dd[y, x] <= 2 and (x > 90 or y > 85):
                s = min(s, 3 if dd[y, x] == 2 else 2)
            if dd[y, x] == 1:
                s = 1 if x > 55 or y > 70 else 2
            lp = lipx.get(x)
            if lp is not None and y >= 60:
                if lp - y == 1:
                    s = 1
                elif lp - y == 2:
                    s = min(s, 2)
            c.put(x, y, "leaf", max(1, min(5, s)))
    # majority filter: merge speckle into clumps
    for _ in range(2):
        b = c.a.copy()
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                if mask[y, x] and dd[y, x] > 1 and RAMP[b[y, x]] == "leaf":
                    cnt = {}
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            v = b[y + dy, x + dx]
                            if RAMP[v] == "leaf":
                                cnt[v] = cnt.get(v, 0) + 1
                    best = max(cnt, key=cnt.get)
                    if cnt[best] >= 5 and best != b[y, x]:
                        c.a[y, x] = best
    return mask, dd, lipx, r


def soil_face(c, lipx, mask):
    """Plain soil face with a few big set stones in groups and a stone footing; windows kept."""
    a = c.a
    n1 = smooth_noise(61, 2)

    def protected(x, y):
        if (x - 28) ** 2 + (y - 122) ** 2 <= 10 ** 2 or (x - 102) ** 2 + (y - 118) ** 2 <= 10 ** 2:
            return True
        return 56 <= x <= 88 and y >= 131

    def xmax(y):
        return roof_x(y) + 4 if y <= REAVE else 121
    for y in range(80, 153):
        for x in range(3, 124):
            lp = lipx.get(x, 99)
            if y < lp or mask[y, x] or protected(x, y):
                continue
            right = 117 if y > REAVE else min(xmax(y), 124)
            if x > right:
                continue
            if y <= 152 and (a[y, x] == 0 or RAMP[a[y, x]] in ("soil", "stone", "thatch", "leaf")):
                if a[y, x] and RAMP[a[y, x]] == "leaf":
                    continue
                if x == 3 and a[y, x] == 0:
                    pass
                n = n1[y, x]
                s = 2 if n > 0.3 else 3
                if n > 0.8:
                    s = 3
                if y == lp:
                    s = 1
                elif y == lp + 1 and hash2(x, y) > 0.4:
                    s = 1
                if x == 3 or x == 4:
                    s = 1 if x == 3 else min(s, 2)
                c.put(x, y, "soil", s)
    # the left outline of the face
    for y in range(100, 153):
        if a[y, 3] and RAMP[a[y, 3]] == "soil":
            c.put(3, y, "soil", 0)

    def blob(cx, cy, rx, ry, k, big=True):
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                dx, dy = (x - cx) / rx, (y - cy) / ry
                e = dx * dx + dy * dy
                if e > 1.0 + 0.45 * (hash2(x, y, k) - 0.5):
                    continue
                if protected(x, y):
                    continue
                if a[y, x] and RAMP[a[y, x]] not in ("soil", "stone"):
                    continue
                s = 3
                if e > 0.66:
                    s = 1 if (dx + dy > 0.1) else 2
                elif dx + dy < -0.35:
                    s = 4
                elif dy > 0.45:
                    s = 2
                if e > 0.66 and dx + dy < -0.2 and dy < 0.3:
                    s = 3
                c.put(x, y, "stone", s)

    groups = [
        (11, 108, 6, 4.5), (20, 105, 3.5, 3), (9, 122, 3.5, 3),
        (46, 109, 6, 4.5), (54, 115, 3.5, 3), (38, 107, 3.5, 2.5),
        (68, 107, 5, 4), (77, 111, 3.5, 3),
        (88, 109, 4, 3.5), (92, 124, 5, 4),
        (111, 106, 5, 4), (113, 134, 5, 5), (107, 143, 3.5, 3),
        (13, 134, 4.5, 4), (40, 133, 6, 4.5), (24, 141, 3.5, 3), (48, 142, 3, 2.5),
        (103, 132, 3, 2.5),
    ]
    for k, (cx, cy, rx, ry) in enumerate(groups):
        blob(cx, cy, rx, ry, k)
    # the footing: a course of set stones along the foot of the face, soil joints between
    for k, (x0, x1) in enumerate(((5, 15), (17, 26), (28, 39), (41, 52), (92, 102), (104, 114))):
        top = 146 + (k % 3)
        blob((x0 + x1) / 2.0, (top + 153) / 2.0, (x1 - x0) / 2.0 + 0.5, (153 - top) / 2.0 + 1.0, 40 + k)
    r = np.random.default_rng(77)
    for _ in range(60):  # pebbles, tiny and few
        x, y = int(r.integers(6, 116)), int(r.integers(104, 148))
        if c.ramp_at(x, y) == "soil" and c.ramp_at(x + 1, y) == "soil" and not protected(x, y):
            c.put(x, y, "stone", 3)
            if hash2(x, y) > 0.5:
                c.put(x + 1, y, "stone", 2)


def buttress(c):
    """A soil and stone bank laps the byre's left gable wall."""
    for y in range(REAVE - 2, 153):
        edge = 121 + int(round(1.4 * math.sin(y * 0.45) + 1.1 * math.sin(y * 0.9 + 1)))
        if y > 146:
            edge -= 1
        for x in range(116, edge + 1):
            if c.ramp_at(x, y) in ("limewash", "post", "soil", "stone", None, "thatch"):
                s = 2 if (x + y * 3) % 7 else 3
                if x >= edge - 1:
                    s = 1
                if x == edge:
                    s = 0
                c.put(x, y, "soil", s)
    for (cx, cy, rx, ry) in ((118, 120, 3.5, 3), (119, 130, 4, 3.5), (118, 141, 3.5, 3)):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx, dy = (x - cx) / rx, (y - cy) / ry
                e = dx * dx + dy * dy
                if e > 1.0 + 0.4 * (hash2(x, y, 90) - 0.5):
                    continue
                s = 3
                if e > 0.62:
                    s = 1 if dx + dy > 0.1 else 2
                elif dx + dy < -0.35:
                    s = 4
                c.put(x, y, "stone", s)


def flicks(c, mask, r):
    top = {}
    for x in range(W):
        ys = np.nonzero(mask[:, x])[0]
        ys = ys[ys < 80]
        if len(ys):
            top[x] = int(ys.min())
    xs = sorted(top)
    x = xs[0] + 4
    while x < xs[-1] - 3:
        y = top[x] - 2
        if c.a[y, x] == 0 and y > 4 and not (24 <= x <= 40 and y < 30):
            h = int(r.integers(2, 4))
            lean = int(r.choice([-1, 0, 1]))
            for k in range(h):
                c.put(x + (lean if k == h - 1 else 0), y - k, "leaf", 3 if k < h - 1 else 4)
            c.put(x - 1, y, "leaf", 2)
        x += int(r.integers(8, 13))


def specks(c, mask, dd, r):
    n = tries = 0
    while n < 22 and tries < 6000:
        tries += 1
        x, y = int(r.integers(8, 135)), int(r.integers(34, 94))
        if not mask[y, x] or dd[y, x] < 3 or c.ramp_at(x, y) != "leaf" or (24 <= x <= 42 and y < 66):
            continue
        col = [("gold", 4), ("cream", 4), ("fruit", 3)][int(r.integers(0, 3))]
        c.put(x, y, *col)
        if r.random() < 0.4 and c.ramp_at(x + 1, y + 1) == "leaf":
            c.put(x + 1, y + 1, *col)
        n += 1


def smoke_puffs(c):
    """Three soft puffs rising from the chimney, drifting right."""
    a = c.a
    for y in range(0, 16):
        for x in range(20, 60):
            if a[y, x] and RAMP[a[y, x]] == "wool":
                a[y, x] = 0
    for (cx, cy, rr) in ((36, 12, 3.0), (41, 6, 3.8), (48, 2, 3.8)):
        for y in range(int(cy - rr - 1), int(cy + rr + 2)):
            for x in range(int(cx - rr - 1), int(cx + rr + 2)):
                d = math.hypot(x - cx, (y - cy) * 1.05)
                if d > rr + 0.2 or y < 0:
                    continue
                s = 4
                if (x - cx) + (y - cy) > rr * 0.6:
                    s = 2
                elif (x - cx) + (y - cy) < -rr * 0.5:
                    s = 5
                if d > rr - 0.9 and (x + y) % 2 == 0:
                    s -= 1
                c.put(x, y, "wool", max(1, s))


# ---- byre ---------------------------------------------------------------------------------
def bays(c):
    a = c.a
    for (x0, x1) in S["BAYS"]:   # erase the old cow head's reach first (bay 0 only has it)
        pass
    # erase the old cow head
    for y in range(127, 140):
        for x in range(141, 159):
            if a[y, x] and (RAMP[a[y, x]] in ("limewash", "bloom") or (y >= 129 and RAMP[a[y, x]] == "post")):
                a[y, x] = I[("void", 0)]
    for (x0, x1) in S["BAYS"]:
        cx = (x0 + x1) // 2
        for y in range(120, 154):
            for x in range(x0 - 1, x1 + 2):
                if a[y, x] and RAMP[a[y, x]] == "void":
                    # darker toward the back: the arch head is deepest dark, the lower back wall is
                    # dim planks, lit a little where the floor straw catches the light
                    if y >= 134:
                        k = (x - x0) % 5
                        s = 0 if k == 4 else 1
                        if y >= 148:
                            s = 2 if k != 4 else 1
                        c.put(x, y, "post", s)
                    elif y >= 131 and (x + y) % 2 == 0:
                        c.put(x, y, "post", 0)
    # straw floors
    for (x0, x1) in S["BAYS"]:
        for x in range(x0, x1 + 1):
            for y in range(150, 154):
                if c.ramp_at(x, y) in ("post", "void", "gold") and not (143 <= y <= 152 and (x0 < x < x1 and False)):
                    base = 2 if y < 152 else 1
                    if hash2(x, y, 5) > 0.55:
                        base += 1
                    if y == 150 and hash2(x, y, 6) > 0.5:
                        continue
                    if c.ramp_at(x, y) != "gold" or y >= 150:
                        if c.ramp_at(x, y) in ("post", "void"):
                            c.put(x, y, "gold", base)
    # bay 1: partition and the cow; bay 2: a partition between the hay and the wall
    lx0, lx1 = S["BAYS"][0]
    rx0, rx1 = S["BAYS"][1]
    for y in range(130, 143):   # the stall partition at the left of the cow
        for x in (lx0 + 7, lx0 + 8):
            c.put(x, y, "post", 3 if x == lx0 + 7 else 2)
    c.rect(lx0 + 6, 129, lx0 + 9, 129, "post", 4)
    c.rect(lx0 + 6, 130, lx0 + 9, 130, "post", 2)
    for y in range(133, 153):    # right bay partition: oak post and rail
        if rx0 + 11 <= rx0 + 12 and c.ramp_at(rx0 + 13, y) in ("void", "post"):
            c.put(rx0 + 13, y, "post", 2)
    cow(c, (lx0 + lx1) // 2 - 6, 128)
    # the ledge: unchanged planks; add a light top edge to read as a half wall
    # trough redone
    trough2(c, BCX - 13, BCX + 13, 143)


def cow(c, x, y):
    """A cow looking out over the half wall: pale face, dark patches, ears, horn stubs, a pink muzzle.
    The head is 12 wide and 10 tall, (x, y) the top left."""
    # neck and shoulder behind the head, in the dark of the bay
    c.rect(x - 1, y + 7, x + 12, y + 12, "post", 2)
    c.rect(x + 2, y + 7, x + 9, y + 12, "post", 3)
    c.rect(x - 1, y + 7, x - 1, y + 12, "post", 1)
    c.rect(x + 12, y + 7, x + 12, y + 12, "post", 1)
    for yy in range(y, y + 10):
        t = (yy - y) / 9.0
        hw = 6 if t < 0.55 else 5 if t < 0.8 else 4   # head: wide brow, narrowing to the muzzle
        for xx in range(x + 6 - hw, x + 6 + hw):
            s = 4
            if xx < x + 6 - hw + 1:
                s = 5 if yy < y + 7 else 4
            if xx >= x + 6 + hw - 1:
                s = 3
            c.put(xx, yy, "limewash", s)
    for xx in range(x + 1, x + 11):   # forehead top edge
        c.put(xx, y, "limewash", 3)
    # dark patches: over the left eye and brow, and the right cheek
    c.rect(x + 1, y + 1, x + 4, y + 3, "post", 2)
    c.rect(x + 1, y + 1, x + 3, y + 1, "post", 3)
    c.rect(x + 8, y + 3, x + 10, y + 6, "post", 2)
    c.put(x + 10, y + 6, "limewash", 3)
    # ears: out to both sides, dark outside, pale inside
    c.rect(x - 3, y + 2, x, y + 4, "post", 2)
    c.rect(x - 3, y + 3, x - 1, y + 3, "bloom", 1)
    c.rect(x + 12, y + 2, x + 15, y + 4, "post", 3)
    c.rect(x + 13, y + 3, x + 15, y + 3, "bloom", 1)
    # horn stubs
    c.rect(x + 2, y - 2, x + 3, y - 1, "limewash", 4)
    c.rect(x + 9, y - 2, x + 10, y - 1, "limewash", 4)
    c.put(x + 2, y - 2, "limewash", 3)
    c.put(x + 10, y - 2, "limewash", 3)
    # eyes
    c.put(x + 3, y + 4, "post", 0)
    c.put(x + 9, y + 4, "post", 0)
    # muzzle
    c.rect(x + 3, y + 7, x + 8, y + 9, "bloom", 1)
    c.rect(x + 3, y + 7, x + 8, y + 7, "bloom", 2)
    c.put(x + 4, y + 8, "post", 0)
    c.put(x + 7, y + 8, "post", 0)
    c.rect(x + 3, y + 10, x + 8, y + 10, "post", 1)


def trough2(c, x0, x1, y):
    """The trough: oak rim, a clearly lit water surface, planked side, two legs."""
    c.rect(x0, y, x1, y + 8, "post", 3)
    c.rect(x0, y, x1, y, "post", 4)
    c.rect(x0, y + 1, x0, y + 8, "post", 4)
    c.rect(x1, y + 1, x1, y + 8, "post", 2)
    c.rect(x0 + 1, y + 1, x1 - 1, y + 4, "water", 3)
    c.rect(x0 + 1, y + 1, x1 - 1, y + 1, "water", 2)
    c.rect(x0 + 2, y + 2, x1 - 2, y + 2, "water", 4)
    for xx in range(x0 + 3, x1 - 2, 6):   # highlight strokes
        c.rect(xx, y + 2, xx + 2, y + 2, "water", 6)
        c.put(xx + 1, y + 3, "water", 5)
    c.put(x0 + 4, y + 1, "water", 7)
    c.put(x1 - 6, y + 3, "water", 7)
    c.rect(x0, y + 5, x1, y + 5, "post", 2)
    for xx in range(x0 + 3, x1, 5):
        c.rect(xx, y + 6, xx, y + 7, "post", 2)
    c.rect(x0, y + 8, x1, y + 8, "post", 1)
    for x in (x0, x1 - 1):
        c.rect(x, y + 9, x + 1, y + 11, "post", 2)
        c.rect(x, y + 9, x, y + 11, "post", 3)
        c.rect(x + 1, y + 11, x + 1, y + 11, "post", 1)


def rick(c, cx, rx, base, top):
    r = np.random.default_rng(14)
    body0 = top + 18
    for y in range(top, base + 1):
        if y < body0:
            t = (body0 - y) / float(body0 - top)
            hw = int(round(rx * math.sqrt(max(0.0, 1 - t * t))))
        else:
            hw = rx - (1 if y > base - 3 else 0) + (1 if y < body0 + 3 else 0)
        if hw <= 0:
            continue
        for x in range(cx - hw, cx + hw + 1):
            nx = (x - cx) / float(hw + 0.5)
            if y < top + 8:   # the thatched cap
                s = 4 if nx < 0.2 else 3
                if hash2(x, y, 2) > 0.8:
                    s += 1
                if x == cx - hw:
                    s = 5
                c.put(x, y, "thatch", s)
                continue
            s = 3 if nx < -0.2 else 2 if nx < 0.45 else 1
            if (x * 2 + y) % 6 == 0 and nx < 0.45:
                s += 1
            if hash2(x, y, 8) > 0.9:
                s = max(1, s - 1)
            if x == cx - hw:
                s = 4
            c.put(x, y, "gold", s)
    # outline
    for y in range(top - 1, base + 1):
        row = [x for x in range(cx - rx - 1, cx + rx + 2) if c.ramp_at(x, y) in ("gold", "thatch")]
        if not row:
            continue
        if y < base:
            c.put(min(row) - 1, y, "gold", 0)
            c.put(max(row) + 1, y, "gold", 0)
    for x in range(cx - rx - 1, cx + rx + 2):
        ys = [y for y in range(top - 1, base + 1) if c.ramp_at(x, y) in ("gold", "thatch")]
        if ys:
            c.put(x, min(ys) - 1, "thatch", 0)
    c.rect(cx - rx, base + 1, cx + rx, base + 1, "gold", 0)
    # rope ties, bulging with the stack
    for ry0 in (top + 12, top + 24):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / float(rx)
            ry = ry0 + int(round(2.2 * nx * nx))
            if c.ramp_at(x, ry) in ("gold", "thatch"):
                c.put(x, ry, "post", 3 if nx < 0.3 else 2)
                if c.ramp_at(x, ry + 1) == "gold":
                    c.put(x, ry + 1, "post", 1)
    # a loose wisp at the foot
    c.rect(cx - rx - 1, base - 1, cx - rx + 1, base, "gold", 3)


# ---- overlay --------------------------------------------------------------------------------
def overlay_open():
    a = load("farmstead-door-open.png")
    c = mb.C(W, H, 3)
    c.a = a.copy()
    for y in range(H):   # clear the old fill and the small hat
        for x in range(W):
            if x >= 86 and a[y, x]:
                c.a[y, x] = 0
            elif a[y, x] and RAMP[a[y, x]] == "amber":
                c.a[y, x] = I[("void", 0)]
    cy = DB - 14
    # a soft warm fill low in the doorway: three flat bands, lit most at the floor
    for y in range(DB - 11, DB + 1):
        if y >= DB - 3:
            s = 3
        elif y >= DB - 7:
            s = 2
        else:
            s = 1
        for x in range(DX - R + 6, DX + R + 1):
            if c.ramp_at(x, y) == "void":
                c.put(x, y, "amber", s)
    # the hat on the peg: a blue felt hat, brim and gold band, readable at 1x
    px0, py = DX + R + 5, DB - 26
    c.rect(px0, py, px0 + 3, py, "post", 1)
    c.put(px0 + 3, py + 1, "post", 3)
    hx, hy = px0 + 1, py + 3
    c.rect(hx + 1, hy, hx + 6, hy + 4, "azure", 3)
    c.rect(hx + 1, hy, hx + 1, hy + 4, "azure", 4)
    c.rect(hx + 6, hy, hx + 6, hy + 4, "azure", 2)
    c.rect(hx + 2, hy, hx + 5, hy, "azure", 4)
    c.rect(hx + 1, hy + 3, hx + 6, hy + 3, "gold", 4)
    c.rect(hx - 1, hy + 5, hx + 8, hy + 5, "azure", 2)
    c.rect(hx - 1, hy + 5, hx + 1, hy + 5, "azure", 3)
    c.rect(hx - 1, hy + 6, hx + 8, hy + 6, "azure", 0)
    c.rect(hx + 1, hy - 1, hx + 6, hy - 1, "azure", 0)
    c.rect(hx, hy, hx, hy + 4, "azure", 0)
    c.rect(hx + 7, hy, hx + 7, hy + 4, "azure", 0)
    c.put(hx - 2, hy + 5, "azure", 0)
    c.put(hx + 9, hy + 5, "azure", 0)
    return c.a.copy()


def main():
    if FROZEN and "--force" not in sys.argv:
        sys.exit("farmstead.png exists; it is the source now (use --force to overwrite it)")
    a0 = load("farmstead.png")
    c = mb.C(W, H, 7)
    c.a = a0.copy()
    # 1. restore the byre's right end without the old rick, from the seed's own helpers
    S2 = dict(S)
    S["hay_rick"] = lambda *args, **kw: None
    ref = S["building"]()
    S["hay_rick"] = S2["hay_rick"]
    c.a[126:, 228:] = ref[126:, 228:]
    # 2. erase the old roof and the old smoke
    for y in range(0, 112):
        for x in range(100, W):
            if c.a[y, x] and RAMP[c.a[y, x]] in ("thatch",):
                c.a[y, x] = 0
    for y in range(55, 68):
        for x in range(140, 230):
            if c.a[y, x] and RAMP[c.a[y, x]] == "post":
                c.a[y, x] = 0
    # roof rows 108 to 111 sat over the wall top: the wall is limewash there already
    thatch_roof(c)
    # 3. dome, shoulder, soil face
    mask, dd, lipx, r = dome_and_bank(c, a0)
    soil_face(c, lipx, mask)
    # re-stamp the two round windows and the chimney
    mb.chimney(c, 32, 16, 64, w=10, smoke=False)
    mb.window_round(c, 28, 122, 6)
    mb.window_round(c, 102, 118, 6)
    buttress(c)
    flicks(c, mask, r)
    smoke_puffs(c)
    bays(c)
    rick(c, 242, 9, 158, 122)
    # outline the new left edge of the soil face and the roof tops against empty pixels
    base = c.a.copy()
    specks(c, mask, dd, r)
    summer = c.a.copy()
    # winter: turf-ramp stand-in for the leaf steps so the seed's snow() maps them to needle
    wsrc = base.copy()
    for y in range(H):
        for x in range(W):
            if wsrc[y, x] and RAMP[wsrc[y, x]] == "leaf" and y < 112:
                wsrc[y, x] = I[("turf", int(px.STEP_OF[wsrc[y, x]]))]
    winter = S["snow"](wsrc)
    px.write_indexed(summer, os.path.join(HERE, "farmstead.png"))
    px.write_indexed(winter, os.path.join(HERE, "farmstead-winter.png"))
    px.write_indexed(overlay_open(), os.path.join(HERE, "farmstead-door-open.png"))
    print("wrote farmstead, -winter, -door-open")


main()

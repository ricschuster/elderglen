"""Seed only (PNG is the source, ADR 0018); paths may point at the git ignored build/r9 scratch. Tree round 9 seed: round 8 silhouette and limbs, clumps refilled with round 7 leaf
stamps per clump, trunk below the split redrawn with taper, curve and bent ridges.
Scratch script (build/ is git ignored). Run from art-source/."""
import math
import random
import sys

import numpy as np

sys.path.insert(0, "tools")
import px  # noqa: E402

SRC = sys.argv[1] if len(sys.argv) > 1 else "build/r9/tree-r8.png"
OUT = sys.argv[2] if len(sys.argv) > 2 else "build/r9/tree-r9.png"
rng = random.Random(9)

r8 = px.read_indexed(SRC)
H, W = r8.shape
ramp = np.array([px.RAMP_OF[i] or "" for i in range(len(px.RAMP_OF))], object)
R = ramp[r8]
crown = (R == "leaf") | (R == "emerald")
wood = R == "bark"
L = lambda s: px.INDEX_OF[("leaf", s)]  # noqa: E731
B = lambda s: px.INDEX_OF[("bark", max(0, min(6, s)))]  # noqa: E731
E = lambda s: px.INDEX_OF[("emerald", s)]  # noqa: E731

# ---- clumps (cx, cy, r); upper clumps sit in front ----------------------------------
CLUMPS = [
    (23, 9, 6), (33, 9, 6), (41, 12, 5),
    (16, 16, 6), (27, 15, 6), (37, 17, 6),
    (46, 23, 5),
    (12, 24, 6), (22, 22, 6), (32, 23, 6), (41, 24, 5),
    (16, 31, 6), (27, 30, 6), (38, 31, 6), (46, 33, 5),
    (11, 38, 6), (21, 37, 6), (32, 38, 6), (43, 40, 6),
    (14, 45, 6), (25, 44, 6), (36, 46, 6), (46, 47, 4),
    (11, 52, 5), (21, 51, 6), (32, 52, 6), (41, 53, 5),
    (17, 57, 5), (28, 57, 5), (37, 57, 5),
]
CLUMPS = [(cx + rng.choice((-1, 0, 0, 1)), cy + rng.choice((0, 0, 1)), r) for cx, cy, r in CLUMPS]
order = sorted(range(len(CLUMPS)), key=lambda k: -CLUMPS[k][1])  # back (low) to front (high)
rank = {k: n for n, k in enumerate(order)}

owner = -np.ones((H, W), int)
for y in range(H):
    for x in range(W):
        if not crown[y, x]:
            continue
        inside = [k for k, (cx, cy, r) in enumerate(CLUMPS)
                  if (x - cx) ** 2 + ((y - cy) * 1.1) ** 2 <= r * r]
        if inside:
            owner[y, x] = max(inside, key=lambda k: rank[k])
        else:
            owner[y, x] = min(range(len(CLUMPS)),
                              key=lambda k: (x - CLUMPS[k][0]) ** 2 + (y - CLUMPS[k][1]) ** 2)

# ---- mass zones: global light top left, clump light top left, seam under front clumps --
ys, xs = np.nonzero(crown)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
zone = np.zeros((H, W), int)
for y, x in zip(ys, xs):
    u, v = (x - x0) / (x1 - x0), (y - y0) / (y1 - y0)
    g = 7.6 - 1.8 * u - 4.6 * v ** 1.5
    cx, cy, r = CLUMPS[owner[y, x]]
    loc = -2.3 * ((x - cx) * 0.55 + (y - cy) * 0.85) / r
    z = g + loc
    for d, cap in ((1, 0.5), (2, 1.6)):
        if y - d >= 0 and crown[y - d, x] and owner[y - d, x] != owner[y, x] \
                and rank[owner[y - d, x]] > rank[owner[y, x]]:
            z = min(z, cap + (g - 3) * 0.4)
    if v > 0.9:
        z = min(z, 2)
    if v > 0.82:
        z = min(z, 3)
    zone[y, x] = max(0, min(6, round(z)))

img = np.zeros((H, W), np.uint8)
img[wood] = r8[wood]
body = np.array([[L(1)]], np.uint8)
for y, x in zip(ys, xs):
    s, f = px.MASS_SHIFT[zone[y, x]][:2]
    img[y, x] = px.shifted(body, s, f)[0, 0]

stamps = {n: px.read_indexed(f"stamps/leaf-{n}.png") for n in "ghkm"}


def cap_set(st):
    out = px.shifted_set(st, 1, 1)
    out[out == L(6)] = E(1)
    out[out == L(5)] = E(0)
    return out


placed = []
taken = np.zeros((H, W), bool)  # leaf pixels already laid in any clump


def try_leaf(k, name, lx, ly, max_overlap):
    st = stamps[name]
    h, w = st.shape
    ccx, ccy = lx + w // 2, ly + h // 2
    if not (0 <= ccy < H and 0 <= ccx < W) or owner[ccy, ccx] != k:
        return False
    cells = [(ly + dy, lx + dx) for dy in range(h) for dx in range(w)
             if st[dy, dx] and 0 <= ly + dy < H and 0 <= lx + dx < W]
    mine = [(ty, tx) for ty, tx in cells if owner[ty, tx] == k]
    if len(mine) < len(cells) * 0.6:
        return False
    if sum(taken[c] for c in mine) > max_overlap:
        return False
    z = zone[ccy, ccx]
    g_cap = (ccx - x0) / (x1 - x0) + 1.6 * (ccy - y0) / (y1 - y0)
    s2 = cap_set(st) if z >= 6 and g_cap < 0.75 else px.zoned(st, 0, px.MASS_SET[z])
    for ty, tx in mine:
        img[ty, tx] = s2[ty - ly, tx - lx]
        taken[ty, tx] = True
    placed.append((name, lx, ly))
    return True


for k in reversed(order):  # front clumps first; the ones behind fill what shows
    cx, cy, r = CLUMPS[k]
    try_leaf(k, "k", cx - 3 + rng.choice((-1, 0)), cy - 4 + rng.choice((-1, 0)), 1)
    for name, lo, hi, tries in (("k", 0.45, 0.6, 10), ("g", 0.4, 0.75, 60),
                                ("h", 0.45, 0.8, 60), ("m", 0.7, 1.05, 80)):
        st = stamps[name]
        for _ in range(tries):
            a = rng.uniform(0, 2 * math.pi)
            d = r * rng.uniform(lo, hi)
            lx = round(cx + d * math.cos(a) - st.shape[1] / 2)
            ly = round(cy + d * math.sin(a) * 0.9 - st.shape[0] / 2)
            try_leaf(k, name, lx, ly, 2)

# ---- trunk below the split (rows 61 to 88), rows 89 to 91 kept ----------------------
TOP, BOT = 61, 88


def centre(y):
    return 26.8 + 0.011 * (y - 76) ** 2 + 0.6 * math.sin((y - TOP) / 9)


def width(y):
    t = (y - TOP) / (BOT - TOP)
    w = 10.0 + 6.0 * max(0, 1 - (y - TOP) / 5) ** 1.5  # split widens into the limbs
    w += 17.0 * max(0, (t - 0.68) / 0.32) ** 2.2  # root flare
    w -= 0.8 * t if t < 0.68 else 0
    return w


RIDGES = [(0.24, 1), (0.42, -1), (0.6, 0), (0.79, 0)]
for y in range(TOP, BOT + 1):
    for x in range(W):
        img[y, x] = 0 if not wood[y, x] or y >= TOP else img[y, x]
    c, w = centre(y), width(y)
    lft, rgt = round(c - w / 2), round(c + w / 2)
    for x in range(lft, rgt + 1):
        u = (x + 0.5 - (c - w / 2)) / (w + 1)
        if x in (lft, rgt):
            img[y, x] = B(0)
            continue
        base = 5 if u < 0.3 else 4 if u < 0.42 else 3 if u < 0.62 else 2 if u < 0.85 else 1
        if u < 0.14:
            base = 3
        for k, (ru, ph) in enumerate(RIDGES):
            wob = ru + 0.035 * math.sin((y + 7 * k) / (3.0 + k)) + 0.02 * ph
            seg = math.sin((y * (0.55 + 0.13 * k)) + k * 2.1) > -0.55
            du = (u - wob) * (w + 1)
            if seg and -0.5 <= du < 0.5:
                base -= 2 if base >= 3 else 1
            elif seg and -1.5 <= du < -0.5 and u < 0.5:
                base += 1
        img[y, x] = B(base)
    # dark band under the crown
    dark = {TOP: 2, TOP + 1: 2, TOP + 2: 1}.get(y, 0)
    if dark:
        for x in range(lft + 1, rgt):
            img[y, x] = B(max(1, px.STEP_OF[img[y, x]] - dark))
# rows 89 to 91 from round 8
img[BOT + 1:] = r8[BOT + 1:]

px.write_indexed(img, OUT)
with open("build/r9/placed.txt", "w") as f:
    for p in placed:
        f.write("leaf-%s.png %d %d\n" % p)
print("wrote", OUT, len(placed), "leaves")

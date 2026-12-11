# Pomegranate tree seed, grown stage (Package FT6, note 115, 2026-12-11): the structure pass of
# the grown pomegranate, the sixth and last of the fruit trees, by the peach's method
# (plants/peach-seed.py) with the owner's lessons from the peach looks applied from the start.
# Writes plants/pomegranate.png (48 by 80, anchor bottom centre of the trunk base (24, 79), a
# one tile base; the spring green on `home`) with its working layers pomegranate-mass.png and
# pomegranate-wood.png; the summer sibling pomegranate-summer.png (yellow green, shown on
# `home-summer`, also the fruit view) and the fall picture pomegranate-fall.png (gold orange),
# each with its own -mass and -wood layers; the small leaf stamps stamps/pomegranate-*.png and
# their placements stamps/pomegranate.list; and the fruit plants/fruit-on-pomegranate.png
# (7 by 7, drawn at FRUIT_SPOTS).
# Run from the repo root: python3 art-source/plants/pomegranate-seed.py
# Frozen after FT6b (the px shape pass, note 115): the PNGs are the source since then. It
# refuses to write over plants/pomegranate.png; --out <path> writes a trial elsewhere (layers
# and fruit beside); --force would undo the shape pass.
#
# The pomegranate is low and shrubby (PT1b): five masses of small lumps (top, right, left, and
# two low masses that make it widest near the foot), about 47 wide, the shortest of the six at
# 62 px (the peach went to 66 in FT5d). The crown is one mound, a union of 24 small clumps with
# small bumps all round their rims, no outline run of four or more (fixed by a bump at the
# middle of any run), sky holes filled, an uneven underside (the left low mass hangs lowest),
# a dark seam on the far side only where a mass meets one in front, cast shade only across
# masses. The wood has its own character: a short knobby base that splits at once into three
# short stems (a shrub, not a trunk), grey brown bark that twists in fine diagonal ribs (a lit
# ridge and a groove), no plates, no bands, no long fissures. The leaves are small, narrow and
# glossy: single pixel wide leaves with a bright tip, scattered at random (no lattice). Light
# from the upper left.
import os
import random
import sys
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
STAMPS = os.path.join(A, "stamps")
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
OUT = (sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv
       else os.path.join(HERE, "pomegranate.png"))
BASE = OUT[:-4]
W, H = 48, 80
AX, AY = 24, 79  # anchor: bottom centre of the trunk base
rng = random.Random(1611)


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def h2(x, y, salt=0):
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def noise(w, h, cell, salt):
    gw, gh = w // cell + 2, h // cell + 2
    g = np.array([[h2(i, j, salt) for i in range(gw)] for j in range(gh)])
    ys, xs = np.mgrid[0:h, 0:w] / cell
    x0, y0 = xs.astype(int), ys.astype(int)
    fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
    b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def q(v, x, y):
    f = np.floor(v)
    return int(f + (1 if v - f > BAYER[y % 4, x % 4] else 0))


yy, xx = np.mgrid[0:H, 0:W]
N1, N2, N3 = noise(W, H, 4, 71), noise(W, H, 3, 72), noise(W, H, 7, 73)
CROWN_TOP = 17  # 62 px tall: the shortest tree (PT1b; the peach is 66 since FT5d)

# ---------------------------------------------------------------- crown clumps
# (cx, cy, rx, ry), back to front: the top mass (four small clumps, a little left), the right
# mass (four), the left mass (three), the low right mass (four, stops higher) and the low left
# mass (four, the widest and lowest, in front). Small clumps so the masses read as many small
# lumps (a shrub), the masses overlapping so it reads as one mound.
CLUMPS = [
    (22, 22.5, 5, 4.5),  # 0 top: the crest
    (28, 24, 4.5, 4),    # 1 top: right
    (17, 27, 4.5, 4),    # 2 top: left shoulder
    (24, 28, 5.5, 4.5),  # 3 top: under the crest
    (33, 29, 5, 4.5),    # 4 right: upper
    (38, 35, 5, 4.5),    # 5 right: outer
    (31, 35, 5, 4.5),    # 6 right: inner
    (41, 42, 4.5, 4.5),  # 7 right: low outer (it reaches down past the left mass)
    (35, 42, 5, 4.5),    # 8 right: low inner
    (12, 33, 5, 4.5),    # 9 left: upper
    (18, 34, 5, 4.5),    # 10 left: inner
    (8, 40, 4.5, 5),     # 11 left: outer
    (14, 40, 5, 4.5),    # 12 left: low
    (38, 52, 5.5, 4.5),  # 13 low right: upper
    (43, 56, 3.5, 4.5),  # 14 low right: the outer lobe
    (31, 54, 5, 4.5),    # 15 low right: inner
    (39, 60, 5, 4),      # 16 low right: front (stops at about y 65)
    (8, 51, 5, 5),       # 17 low left: outer (starts high on the left: no straight tier)
    (14, 49, 5.5, 4.5),  # 18 low left: upper
    (22, 48, 5, 4.5),    # 19 low left: inner, up into the middle
    (6, 60, 3.5, 5),     # 20 low left: the outer lobe (hangs lowest)
    (12, 61, 5.5, 5),    # 21 low left: front
    (20, 57, 5, 4.5),    # 22 low left: front middle
    (27, 59, 4.5, 3.5),  # 23 low left: over the stems (the underside's highest point)
]
MASS_OF = [0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4]
MASSES = 5
bumps = []  # (clump, cx, cy, r): small round bumps on the rims
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    n = max(7, int((rx + ry) * 0.9))
    for j in range(n):
        ang = 2 * np.pi * j / n + rng.uniform(-0.3, 0.3)
        bx, by = cx + rx * 0.95 * np.cos(ang), cy + ry * 0.95 * np.sin(ang)
        if np.sin(ang) > 0.4:
            by += rng.uniform(0.2, 0.9)  # the lower rim hangs a little
        bumps.append((k, bx, by, rng.uniform(1.0, 1.7)))
owner = np.full((H, W), -1)
dmin = np.full((H, W), 1e9)
nearest = np.full((H, W), -1)
mass_in = np.zeros((H, W), bool)
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    d2 = u * u + v * v
    closer = d2 < dmin
    dmin = np.where(closer, d2, dmin)
    nearest = np.where(closer, k, nearest)
    inside = d2 < 1 + 0.25 * (N2 - 0.5)
    for (kb, bx, by, br) in bumps:
        if kb == k:
            inside |= ((xx + 0.5 - bx) / br) ** 2 + ((yy + 0.5 - by) / br) ** 2 < 1
    owner = np.where(inside, k, owner)
    mass_in |= inside
mass_in[:CROWN_TOP, :] = False
mass_in[:, :1] = mass_in[:, W - 1:] = False


def fill_holes(m):
    pad = np.pad(~m, 1, constant_values=True)
    sky = np.zeros_like(pad)
    dq = deque([(0, 0)])
    sky[0, 0] = True
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            v, u = y + dy, x + dx
            if 0 <= v < H + 2 and 0 <= u < W + 2 and pad[v, u] and not sky[v, u]:
                sky[v, u] = True
                dq.append((v, u))
    return m | ~sky[1:-1, 1:-1]


def runs(m):
    """Edge runs of four or more: (kind, fixed coordinate, start, length)."""
    out = []
    sky = np.pad(~m, 1, constant_values=True)
    edges = {"top": m & sky[:-2, 1:-1], "bot": m & sky[2:, 1:-1],
             "left": m & sky[1:-1, :-2], "right": m & sky[1:-1, 2:]}
    for kind, e in edges.items():
        lines_ = e if kind in ("top", "bot") else e.T
        for f, row in enumerate(lines_):
            s = None
            for i, on in enumerate(list(row) + [False]):
                if on and s is None:
                    s = i
                elif not on and s is not None:
                    if i - s >= 4:
                        out.append((kind, f, s, i - s))
                    s = None
    return out


# no straight outline runs: a one pixel bump out at the middle of any run of four or more (on
# the underside a hanging lump), repeated until none is left
for _ in range(12):
    mass_in = fill_holes(mass_in)
    found = runs(mass_in)
    if not found:
        break
    for kind, f, s, n in found:
        m = s + n // 2 - (1 if n % 2 == 0 and rng.random() < 0.5 else 0)
        y, x = {"top": (f - 1, m), "bot": (f + 1, m), "left": (m, f - 1),
                "right": (m, f + 1)}[kind]
        if CROWN_TOP - 1 <= y < H and 1 <= x < W - 1:
            mass_in[y, x] = True
LEFT_RUNS = runs(mass_in)
owner = np.where(mass_in & (owner < 0), nearest, owner)
owner = np.where(mass_in, owner, -1)
mof = np.where(owner >= 0, np.array(MASS_OF)[np.maximum(owner, 0)], -1)
ys_in = np.nonzero(mass_in.any(1))[0]
TOP, BOT = int(ys_in[0]), int(ys_in[-1])

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. A short knobby base
# (y 74 to 79) splits at once into three short stems: the left one leans out to the left low
# mass, the middle one rises a little left, the right one is the thickest and leans right.
PARTS = [
    ("base", (24, 80), (24, 77), (24, 73), 4.6, 3.6),
    ("stem-l", (22, 74), (17, 69), (12, 58), 2.2, 1.3),
    ("stem-m", (24, 73), (23, 66), (22, 54), 2.0, 1.2),
    ("stem-r", (26, 74), (31, 69), (35, 56), 2.5, 1.4),
]
# a knobby root crown: two short toes and a front knob, notched between
ROOTS = [((21, 76), (16, 80), 2.2, 1.0), ((27, 76), (32, 80), 2.2, 1.0),
         ((24, 78), (23, 80), 1.8, 1.1)]


def curve(p0, p1, p2, n=60):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = (np.array(p, float) for p in (p0, p1, p2))
    pts = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2
    tan = 2 * (1 - t) * (p1 - p0) + 2 * t * (p2 - p1)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    return pts, tan, t[:, 0]


wood = np.zeros((H, W), bool)
nx_ = np.zeros((H, W))
ny_ = np.zeros((H, W))
across = np.zeros((H, W))
best = np.full((H, W), 1e9)
partid = np.full((H, W), -1)

segs = [(name, *curve(p0, p1, p2), r0, r2) for name, p0, p1, p2, r0, r2 in PARTS]
segs += [(f"root{k}", *curve(a, ((a[0] + b[0]) / 2, a[1] + 2), b), r0, r2)
         for k, (a, b, r0, r2) in enumerate(ROOTS)]
for k, (name, pts, tan, t, r0, r2) in enumerate(segs):
    r = r0 + (r2 - r0) * t
    if name == "base":  # flares at the foot
        r = r + 1.2 * np.clip(1 - t * 3, 0, 1) ** 2
    for j in range(len(pts)):
        dx, dy = xx + 0.5 - pts[j, 0], yy + 0.5 - pts[j, 1]
        dist = np.hypot(dx, dy)
        rr = r[j] * (1 + 0.1 * (N2 - 0.5))
        inside = (dist < rr) & (dist / rr < best)
        best = np.where(inside, dist / rr, best)
        cross = dx * -tan[j, 1] + dy * tan[j, 0]
        across = np.where(inside, cross / rr, across)
        nx_ = np.where(inside, -tan[j, 1] * np.sign(cross + 1e-6), nx_)
        ny_ = np.where(inside, tan[j, 0] * np.sign(cross + 1e-6), ny_)
        partid = np.where(inside, k, partid)
        wood |= inside
wood[AY + 1:, :] = False
for nx in (19, 28):  # notches between the toes
    wood[78:80, nx] = False

# ---------------------------------------------------------------- bark shading
# A pomegranate's bark: grey brown (higher on the bark ramp than the peach's dark red brown),
# twisting in fine diagonal ribs: every fourth diagonal a groove with a lit ridge beside it,
# rising to the right (a spiral round the stem); the toes darker. Lit on its upper left.
LX, LY = -0.62, -0.78
img = np.zeros((H, W), np.uint8)
names = [s[0] for s in segs]
for y in range(H):
    for x in range(W):
        if not wood[y, x]:
            continue
        a = abs(across[y, x])
        z = np.sqrt(max(0.0, 1 - a * a))
        lam = (nx_[y, x] * LX + ny_[y, x] * LY) * a + 0.55 * z
        v = 2.5 + 2.0 * lam
        name = names[partid[y, x]]
        if name.startswith(("base", "stem")):
            v -= 1.0 * np.clip((66 - y) / 6, 0, 1)  # the crown's shade on top
            if a < 0.85 and y < 78:
                d = (x + y) % 4
                if d == 0:
                    v -= 1.3  # the groove
                elif d == 1:
                    v += 0.6  # the lit ridge beside it
        elif name.startswith("root"):
            v -= 0.8 + 0.6 * np.clip((y - 76) / 3, 0, 1)
        img[y, x] = c("bark", q(min(5.4, max(0.6, v)), x, y))

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Each mass shaded half as one dome and half by its clumps (FT4b), the whole mound shading
# down to the ground (a shrub's foot is in its own shade); undersides soft; a dark seam on the
# far side only where a mass meets one in front of it; cast shade only across masses.
L3 = np.array([-0.5, -0.72, 0.48])
L3 /= np.linalg.norm(L3)


def dome(cx, cy, rx, ry):
    u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    return (np.clip(u, -1, 1) * L3[0] + np.clip(v, -1, 1) * L3[1] + z * L3[2]) / 1.15


MASS_DOME = []
for m in range(MASSES):
    ks = [k for k in range(len(CLUMPS)) if MASS_OF[k] == m]
    x0 = min(CLUMPS[k][0] - CLUMPS[k][2] for k in ks)
    x1 = max(CLUMPS[k][0] + CLUMPS[k][2] for k in ks)
    y0 = min(CLUMPS[k][1] - CLUMPS[k][3] for k in ks)
    y1 = max(CLUMPS[k][1] + CLUMPS[k][3] for k in ks)
    MASS_DOME.append(dome((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 1, (y1 - y0) / 2 + 2))
# the whole mound as one dome as well, so the five masses read as one shrub
MOUND = dome(24, (TOP + BOT) / 2 + 2, 25, (BOT - TOP) / 2 + 4)
MASS_LIFT = [0.2, -0.35, 0.1, -0.2, 0.15]  # the right masses away from the light
zone = np.full((H, W), -9.0)
for k, cl in enumerate(CLUMPS):
    m = MASS_OF[k]
    lam = 0.35 * dome(*cl) + 0.35 * MASS_DOME[m] + 0.3 * MOUND
    lam = np.where(lam < 0, 0.6 * lam, lam)  # undersides shade, not black shelves
    s = 3.1 + 3.6 * lam - 0.9 * (yy - TOP) / (BOT - TOP) + MASS_LIFT[m]
    zone = np.where(owner == k, s, zone)
for m in range(MASSES - 1):  # the far side seam
    front = mass_in & (mof > m)
    near = np.zeros((H, W), bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == dy == 0:
                continue
            near |= np.roll(np.roll(front, dy, 0), dx, 1)
    hit = (mof == m) & near & (N1 > 0.3)  # broken, so no seam runs as one long line
    zone = np.where(hit, np.minimum(zone, 2.1 + 0.7 * N1), zone)
for m in range(1, MASSES):  # cast shade down and right onto the masses behind
    front = mof == m
    for dy in range(1, 3):
        for dx in range(0, 2):
            sh = np.zeros_like(front)
            sh[dy:, dx:] = front[:-dy, :W - dx] if dx else front[:-dy, :]
            hit = sh & (mof >= 0) & (mof < m)
            zone = np.where(hit, np.minimum(zone, 2.2 if dy < 2 else 2.7), zone)
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            v = zone[y, x] + 0.4 * (N2[y, x] - 0.5)
            mass[y, x] = c("leaf", int(round(min(6.0, max(1.0, v)))))

# ---------------------------------------------------------------- small glossy leaf stamps
# A pomegranate leaf is small, narrow and glossy, held up and out in little bunches at the
# twig tips: each stamp a leaf one pixel wide and two or three long with a bright tip (the
# gloss), or a pair in a V (a bunch). Written as `leaf` steps (5 the gloss, 4 the body, 2 the
# dark side; "-" empty) to stamps/pomegranate-*.png, read here as steps relative to the mass
# zone (step - 3). For the hand leaf package (FT6c) these are the pomegranate's library:
# 5 = h, 4 = m, 2 = o.
STAMP_TXT = {
    "pomegranate-u": ["5", "4", "2"],  # upright
    "pomegranate-ul": ["5--", "-4-", "--2"],  # up and out to the left
    "pomegranate-ur": ["--5", "-4-", "2--"],  # up and out to the right
    "pomegranate-v": ["5-5", "-4-", "-2-"],  # a pair in a V: a little bunch
    "pomegranate-ol": ["54-", "-42"],  # out to the left, near level
    "pomegranate-or": ["-45", "24-"],  # out to the right, near level
    "pomegranate-s": ["5", "2"],  # a filler
}
REL = {name: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows_]
       for name, rows_ in STAMP_TXT.items()}
lines = ["# Pomegranate crown (plants/pomegranate-seed.py): small narrow glossy leaves",
         "# (pomegranate-u, -ul, -ur, -v, -ol, -or, -s) scattered at random spacing (no",
         "# lattice), top to bottom so the lower leaves lie over the upper, as steps relative",
         "# to the mass zone (3 = the zone) over ../plants/pomegranate-mass.png.",
         "# Columns: stamp x y [shift]."]
cand = [(rng.uniform(0, W - 1), rng.uniform(TOP - 1, BOT)) for _ in range(2200)]
placed = []
for x, y in cand:  # a dart throw: about 2.6 px apart, so no rows and no lattice
    if any((x - a) ** 2 + (y - b) ** 2 < 2.6 ** 2 for a, b in placed):
        continue
    ix, iy = int(x), int(y)
    if not mass_in[min(H - 1, iy + 1), min(W - 1, ix)]:
        continue
    placed.append((x, y))
placed.sort(key=lambda p: (p[1], p[0]))
for x, y in placed:
    ix, iy = int(x), int(y)
    side = (ix - 24) / 20 + rng.uniform(-0.6, 0.6)  # leaves lean out from the middle, loosely
    pool = (["pomegranate-ul", "pomegranate-ol", "pomegranate-u", "pomegranate-v"] if side < -0.3
            else ["pomegranate-ur", "pomegranate-or", "pomegranate-u", "pomegranate-v"]
            if side > 0.3 else ["pomegranate-u", "pomegranate-v", "pomegranate-ul",
                                "pomegranate-ur", "pomegranate-s"])
    lines.append(f"{rng.choice(pool)}.png {ix - 1} {iy - 1} 0")
off = np.full((H, W), -1)  # between the leaves the zone drops a step: the dark gaps
for p, x, y, _ in px.placement_lines(lines, STAMPS, "pomegranate.list"):
    rel = REL[os.path.basename(p)[:-4]]
    for dy, r in enumerate(rel):
        for dx, o in enumerate(r):
            if o is not None and 0 <= x + dx < W and 0 <= y + dy < H:
                off[y + dy, x + dx] = o
crown = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            base = px.STEP_OF[mass[y, x]]
            o = off[y, x]
            if base <= 2:
                o = min(o, 0)  # in the shade the glossy tips go
            elif base == 3:
                o = min(o, 1)
            crown[y, x] = c("leaf", max(1, min(6, base + o)))

out = wood_layer.copy()
out[crown > 0] = crown[crown > 0]
# the stems show through the lowest crown rows between the low lobes, so they read as holding
# it; below the crown all wood shows
below = np.zeros((H, W), bool)
for d in (1, 2):
    below |= np.roll(~mass_in, -d, 0)
stems = np.isin(partid, [names.index(n) for n in names if n.startswith("stem")])
show = stems & wood & mass_in & below & (N3 > 0.5) & (yy > BOT - 8)
out[show] = wood_layer[show]
out[wood & ~mass_in] = wood_layer[wood & ~mass_in]


def outline(a):
    a = a.copy()
    pad = np.pad(a, 1)
    edge = np.zeros_like(a, bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        edge |= pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] == 0
    for y, x in zip(*np.nonzero(edge & (a > 0))):
        a[y, x] = I[(px.RAMP_OF[a[y, x]], 0)]
    return a


out = outline(out)
mass = outline(mass)

# ---------------------------------------------------------------- the colours
# Spring (`home`): the apple's warm green (FT1f's `WARM`), glossy: the olive gaps and outline.
# Summer (`home-summer`, the sibling): yellow green (PT1b) on the `leaf` ramp's soft yellow
# greens (`leaf` 3 to 6 keep their hue on `home-summer`; `meadow` and `lawn` turn khaki there,
# `turf` 5 and 6 read lime), a step lighter than spring throughout so the two read apart at
# 1x (a first map with `turf` 2 and `leaf` 3 in the shade read too close to spring).
# Fall (`home-fall`): gold orange, `amber` in the shade and `gold` on the lit leaves, the
# brightest on `amber` 3 so it reads orange gold, not the apricot's orange or the apple's gold.
SPRING = {0: ("olive", 0), 1: ("olive", 0), 2: ("turf", 2), 3: ("meadow", 1), 4: ("turf", 3),
          5: ("turf", 4), 6: ("turf", 5)}
SUMMER = {0: ("olive", 0), 1: ("olive", 0), 2: ("leaf", 3), 3: ("leaf", 4), 4: ("leaf", 5),
          5: ("leaf", 5), 6: ("leaf", 6)}
FALL = {0: ("olive", 0), 1: ("olive", 0), 2: ("amber", 1), 3: ("amber", 2), 4: ("gold", 2),
        5: ("amber", 3), 6: ("gold", 3)}


def remap(a, m):
    b = a.copy()
    for s, rs in m.items():
        b[a == c("leaf", s)] = I[rs]
    return b


# ---------------------------------------------------------------- the fruit
# One pomegranate, 7 by 7 (top left at each FRUIT_SPOTS spot, PT1: deep red, a little crown on
# top): the deep crimson `cloth` ramp, outline c0, body c2, lit c3 on the upper left, a c4
# gloss fleck, shade c1 on the lower right; the calyx a little three pointed crown on a lit tube.
FRUIT_KEY = {"O": ("cloth", 0), "x": ("cloth", 1), "a": ("cloth", 2), "m": ("cloth", 3),
             "h": ("cloth", 4)}
FRUIT = [".O.O.O.",
         "..OmO..",
         ".OOOOO.",
         "OmmaaaO",
         "OmhaaxO",
         "OaaaxxO",
         ".OOOOO."]
fruit = np.array([[I[FRUIT_KEY[ch]] if ch != "." else 0 for ch in r] for r in FRUIT], np.uint8)
FRUIT_SPOTS = [(18, 21), (32, 45), (9, 42)]  # on lit lumps of the top, low right, low left

if __name__ == "__main__" and "--check" in sys.argv:
    print("crown rows", TOP, BOT, "height", H - TOP, "cols",
          int(np.nonzero(mass_in.any(0))[0][0]), int(np.nonzero(mass_in.any(0))[0][-1]))
    print("outline runs of 4 or more left:", LEFT_RUNS)
    for x, y in FRUIT_SPOTS:
        print("spot", (x, y), "zone", round(float(zone[y + 3, x + 3]), 1))
    raise SystemExit
if os.path.exists(OUT) and "--force" not in sys.argv and "--out" not in sys.argv:
    raise SystemExit(f"{OUT} exists; frozen after FT6b: the PNG is the source since the "
                     "FT6b shape pass (--force would undo it; --out for a trial)")
for suffix, cmap in (("", SPRING), ("-summer", SUMMER), ("-fall", FALL)):
    px.write_indexed(remap(out, cmap), f"{BASE}{suffix}.png")
    px.write_indexed(remap(mass, cmap), f"{BASE}{suffix}-mass.png")
    px.write_indexed(wood_layer, f"{BASE}{suffix}-wood.png")
px.write_indexed(fruit, os.path.join(os.path.dirname(OUT), "fruit-on-pomegranate.png"))
if "--out" not in sys.argv:
    for name, rows_ in STAMP_TXT.items():
        st = np.array([[c("leaf", int(ch)) if ch != "-" else 0 for ch in r] for r in rows_],
                      np.uint8)
        px.write_indexed(st, os.path.join(STAMPS, f"{name}.png"))
    with open(os.path.join(STAMPS, "pomegranate.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -summer, -fall siblings and layers")

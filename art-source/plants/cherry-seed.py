# Cherry tree seed, grown stage (Package FT3, note 115, 2026-12-11): the structure pass of the
# grown cherry, the third of the six fruit trees finished to the stage of the version 10
# growable oak (objects/oak.png), by the apple's and the apricot's method
# (plants/apple-seed.py, plants/apricot-seed.py). Writes plants/cherry.png (48 by 80, anchor
# bottom centre of the trunk base (24, 79), a one tile base; the summer crown, also the green
# under the spring blossom) with its working layers plants/cherry-mass.png and
# plants/cherry-wood.png; the spring picture plants/cherry-spring.png (pink blossom clusters
# over the green) and the fall picture plants/cherry-fall.png (deep red), each with its own
# -mass and -wood layers; the leaf placements stamps/cherry.list (the apricot's pointed leaf
# stamps, reused); and the fruit plants/fruit-on-cherry.png (7 by 7, drawn at FRUIT_SPOTS).
# Run once from the repo root: python3 art-source/plants/cherry-seed.py
# Frozen after FT3b (note 115, Package FT3b): the shape pass reshaped the crown, trunk and
# colours of cherry.png, cherry-spring.png and cherry-fall.png, which are now the source; do
# not rerun this over them (--out for a trial only).
# It refuses to write over plants/cherry.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere (layers and fruit beside
# it).
#
# The cherry is tall (owner's look on PT1): a crown tapering to a rounded ragged top, four
# masses (top, left, right, low front), dense like the apple's, on a short trunk with a
# central leader. The silhouette is the approved PT1b cherry (plants/shapes_pt1b.py,
# CROWNS["cherry"]), its sky slit closed as the apple's. The trunk has its own character: it
# bows right low down and comes back left to the fork, smooth bark ringed by the cherry's
# horizontal lenticel bands, a wide shallow flare of four short toes. The leaves are the
# apricot's single pointed leaves, written straight in FT1f's warm greens (`turf`, `meadow` 1,
# the near black `olive` for gaps and outline). Light from the upper left.
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
STAMPS = os.path.join(A, "stamps")
sys.path.insert(0, os.path.join(A, "tools"))
sys.path.insert(0, HERE)
import px  # noqa: E402
import shapes_pt1b as pt1b  # noqa: E402

I = px.INDEX_OF
FORCE = "--force" in sys.argv
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(HERE, "cherry.png")
BASE = OUT[:-4]
W, H = 48, 80
AX, AY = 24, 79  # anchor: bottom centre of the trunk base
rng = random.Random(1213)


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
N1, N2, N3 = noise(W, H, 4, 41), noise(W, H, 3, 42), noise(W, H, 7, 43)


# ---------------------------------------------------------------- the PT1b silhouette
rows = pt1b.tree_rows(pt1b.CROWNS["cherry"], pt1b.STEM_ROWS["cherry"])
GRID = ["." * W] * (H - len(rows)) + rows
LEAFCH = set("Llk")
CROWN_BOT = 52  # the lowest crown row of the PT1b grid
pt_leaf = np.array([[ch in LEAFCH for ch in r] for r in GRID]) & (yy <= CROWN_BOT)
pt_line = np.array([[ch == "O" for ch in r] for r in GRID]) & (yy <= CROWN_BOT)
near = np.zeros((H, W), bool)
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    near |= np.roll(np.roll(pt_leaf, dy, 0), dx, 1)
mass_in = pt_leaf | (pt_line & near)
pad = np.pad(mass_in, 1)
open_edge = np.zeros((H, W), bool)
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    open_edge |= ~pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx]
inner_line = pt_line & mass_in & ~open_edge
# PT1b's slits of sky (left of the top mass's foot, low right between the masses) close to
# dark pockets: the crown is dense, as the apple's (an open slit read as a hole at 1x)
pt_gap = np.array([[ch == "." for ch in r] for r in GRID]) & (yy <= CROWN_BOT) & (yy >= 12)
fill = pt_gap & np.array([[r[:x].count("O") > 0 and r[x + 1:].count("O") > 0 for x in range(W)]
                          for r in GRID])
fill &= (xx > 12) & (xx < 34)  # the inner slits only, not the notches on the edge
mass_in |= fill
inner_line |= fill
# the ragged top: PT1b's tufts on the rim stay; a little growth on the flat right side so
# the crown tapers in lumps rather than a straight wall
lump = np.zeros((H, W), bool)
for cx, cy, r in ((37, 10, 2.2), (38, 17, 2.4), (39, 24, 2.0)):
    lump |= np.hypot(xx + 0.5 - cx, yy + 0.5 - cy) < r + 0.6 * (N1 - 0.5)
mass_in |= lump

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. A trunk that bows right
# low down and comes back left to the fork (the apple leans right, the apricot left), a tall
# central leader up into the top mass (the cherry's upright habit), two side limbs to the
# left and right masses, a short low limb to the low right mass.
PARTS = [
    ("trunk", (23, 80), (29, 71), (24, 61), 4.5, 3.3),
    ("leader", (24, 62), (21, 44), (25, 16), 2.3, 1.0),
    ("limb-l", (23, 62), (14, 58), (12, 36), 2.3, 1.0),
    ("limb-r", (25, 62), (34, 59), (35, 40), 2.2, 1.0),
    ("limb-rl", (31, 51), (38, 50), (40, 45), 1.4, 0.8),
    ("limb-lt", (22, 44), (16, 36), (16, 24), 1.3, 0.8),
]
# a wide shallow flare of four short toes, no long one (the apple's is long left, the
# apricot's long right)
ROOTS = [((20, 76), (14, 80), 2.6, 1.0), ((27, 76), (33, 80), 2.6, 1.0),
         ((22, 78), (19, 80), 1.8, 0.9), ((25, 78), (28, 80), 1.8, 0.9)]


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
along = np.zeros((H, W))
best = np.full((H, W), 1e9)
partid = np.full((H, W), -1)

segs = [(name, *curve(p0, p1, p2), r0, r2) for name, p0, p1, p2, r0, r2 in PARTS]
segs += [(f"root{k}", *curve(a, ((a[0] + b[0]) / 2, a[1] + 2), b), r0, r2)
         for k, (a, b, r0, r2) in enumerate(ROOTS)]
for k, (name, pts, tan, t, r0, r2) in enumerate(segs):
    r = r0 + (r2 - r0) * t
    if name == "trunk":  # flares at the foot, a swell at the fork
        r = r + 1.6 * np.clip(1 - t * 5, 0, 1) ** 2 + 0.9 * np.clip(t * 6 - 5, 0, 1)
    for j in range(len(pts)):
        dx, dy = xx + 0.5 - pts[j, 0], yy + 0.5 - pts[j, 1]
        dist = np.hypot(dx, dy)
        rr = r[j] * (1 + 0.08 * (N2 - 0.5))
        inside = (dist < rr) & (dist / rr < best)
        best = np.where(inside, dist / rr, best)
        cross = dx * -tan[j, 1] + dy * tan[j, 0]
        across = np.where(inside, cross / rr, across)
        along = np.where(inside, j / len(pts) * np.hypot(*(pts[-1] - pts[0])), along)
        nx_ = np.where(inside, -tan[j, 1] * np.sign(cross + 1e-6), nx_)
        ny_ = np.where(inside, tan[j, 0] * np.sign(cross + 1e-6), ny_)
        partid = np.where(inside, k, partid)
        wood |= inside
wood[AY + 1:, :] = False

# ---------------------------------------------------------------- bark shading
# A cherry's bark: smooth and a little glossy, ringed across by short horizontal lenticel
# bands (dark dashes running round the trunk), no long fissures; lit on its upper left.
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
        v = 2.3 + 2.2 * lam
        name = names[partid[y, x]]
        if name == "trunk":
            v -= 1.0 * np.clip((64 - y) / 8, 0, 1)  # the dense crown's shade on top
            # lenticel bands: every 3 or 4 rows a short dash across the trunk's middle
            band = (y + int(2 * N1[y, x])) % 4 == 0
            if band and a < 0.8 and h2(x, y, 5) > 0.3:
                v -= 1.8
        elif name.startswith("root"):
            v += 0.4
        elif a > 0.7:
            v -= 0.4
        img[y, x] = c("bark", q(min(5.0, max(1.0, v)), x, y))

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Clumps (cx, cy, rx, ry), back to front, two or so to each of the four masses: the top, the
# right (its upper lobe behind the left), the left, the low front. Each a lit dome with a
# darker underside, shade going down the tall crown; cast shade under the clumps in front;
# PT1b's inner outlines as dark pockets.
CLUMPS = [
    (24, 8, 8, 6),      # top mass, the crown
    (27, 15, 9, 5),     # top mass, its underside
    (31, 24, 7, 6),     # right mass, upper
    (14, 23, 7, 5.5),   # left mass, upper
    (37, 36, 7, 7),     # right mass, lower
    (14, 34, 8, 7),     # left mass, lower
    (25, 33, 6, 5),     # the low front mass, upper lobe
    (19, 45, 9, 5),     # the low front mass, left
    (31, 46, 8, 5),     # the low front mass, right
]
L3 = np.array([-0.5, -0.72, 0.48])
L3 /= np.linalg.norm(L3)
owner = np.full((H, W), -1)
dmin = np.full((H, W), 1e9)
nearest = np.full((H, W), -1)
bumps = []
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    n = max(4, int((rx + ry) / 2.5))
    for j in range(n):
        ang = np.pi * (1.0 + 1.0 * j / (n - 1)) + rng.uniform(-0.15, 0.15)
        bumps.append((k, cx + rx * 0.9 * np.cos(ang), cy + ry * 0.9 * np.sin(ang),
                      rng.uniform(1.6, 2.6)))
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    d2 = u * u + v * v
    closer = d2 < dmin
    dmin = np.where(closer, d2, dmin)
    nearest = np.where(closer, k, nearest)
    inside = d2 < 1 + 0.25 * (N2 - 0.5)
    for (kb, bx, by, br) in bumps:
        if kb == k:
            inside |= np.hypot(xx + 0.5 - bx, yy + 0.5 - by) < br
    owner = np.where(inside, k, owner)
owner = np.where(owner < 0, nearest, owner)
zone = np.full((H, W), -9.0)
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    d2 = u * u + v * v
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    lam = (np.clip(u, -1, 1) * L3[0] + np.clip(v, -1, 1) * L3[1] + z * L3[2]) / 1.15
    s = 2.1 + 3.7 * lam - 0.9 * (yy - 2) / (CROWN_BOT - 2)
    if k == 1:
        s = s - 0.5  # the top mass's underside
    if k >= 6:
        s = s + 0.3  # the low front mass catches the light over the dark core
    zone = np.where(owner == k, s, zone)
for k in range(len(CLUMPS)):
    front = owner == k
    for dy in range(1, 4):
        for dx in range(0, 3):
            sh = np.zeros_like(front)
            sh[dy:, dx:] = front[:-dy, :W - dx] if dx else front[:-dy, :]
            hit = sh & (owner < k) & mass_in
            zone = np.where(hit, np.minimum(zone, 1.2 if dy < 3 else 2.0), zone)
zone = np.where(inner_line, np.minimum(zone, 1.3 + 0.8 * N1), zone)
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            v = zone[y, x] + 0.4 * (N2[y, x] - 0.5)
            mass[y, x] = c("leaf", int(round(min(6.0, max(1.0, v)))))

# ---------------------------------------------------------------- pointed leaf stamps
# The apricot's stamps (stamps/apricot-d.png and the rest, plants/apricot-seed.py), reused:
# a cherry's leaves are pointed and hang the same way. Read as steps relative to the mass
# zone: 4 lifts it one step, 5 two, 1 drops it two; the mass between leaves a step down.
STAMP_TXT = {
    "apricot-d": ["-5-", "541", "541", "-41", "-4-"],
    "apricot-dr": ["54--", "145-", "-145", "--14", "---4"],
    "apricot-dl": ["--45", "-541", "541-", "41--", "4---"],
    "apricot-r": ["455--", "44445", "-11--"],
    "apricot-l": ["--554", "54444", "--11-"],
    "apricot-ur": ["---5", "-554", "5441", "41--"],
    "apricot-ul": ["4---", "545-", "1455", "--14"],
}
ANGLE = {"apricot-d": 90, "apricot-dr": 50, "apricot-dl": 130, "apricot-r": 15,
         "apricot-l": 165, "apricot-ur": -40, "apricot-ul": -140}
REL = {name: [[{"5": 2, "4": 1, "1": -2}[ch] if ch != "-" else None for ch in r] for r in rows_]
       for name, rows_ in STAMP_TXT.items()}


def pick(dx, dy):
    """The stamp whose leaf points nearest the direction (dx, dy) (y down)."""
    a = np.degrees(np.arctan2(dy, dx))
    return min(ANGLE, key=lambda n: abs((a - ANGLE[n] + 180) % 360 - 180))


lines = ["# Cherry crown (plants/cherry-seed.py): the apricot's pointed leaves (apricot-d, -dr,",
         "# -dl, -r, -l, -ur, -ul) on a jittered 4 by 3 px lattice over the crown, each pointing",
         "# out and down from its clump's centre, top to bottom (lower leaves in front), as",
         "# steps relative to the mass zone over ../plants/cherry-mass.png. Columns: stamp x y",
         "# [shift]."]
for row, y in enumerate(range(0, CROWN_BOT + 2, 3)):
    for x in range((row % 2) * 2, W, 4):
        jx, jy = rng.randint(-1, 1), rng.randint(-1, 1)
        lx, ly = x + jx, y + jy
        if not (0 <= lx < W and 0 <= ly < H and mass_in[ly, lx]):
            continue
        cx, cy, rx, ry = CLUMPS[owner[ly, lx]]
        ux, uy = (lx + 0.5 - cx) / rx, (ly + 0.5 - cy) / ry + 0.55
        name = pick(ux, uy)
        hh, ww = len(STAMP_TXT[name]), len(STAMP_TXT[name][0])
        a = np.radians(ANGLE[name])
        sx = int(round(lx + 1.5 * np.cos(a) - ww / 2))
        sy = int(round(ly + 1.5 * np.sin(a) - hh / 2))
        lines.append(f"{name}.png {sx} {sy} 0")

reach = np.zeros((H, W), bool)
for dy in range(-2, 3):
    for dx in range(-2, 3):
        if dx * dx + dy * dy <= 5:
            reach |= np.roll(np.roll(mass_in, dy, 0), dx, 1)
off = np.full((H, W), -1)
leafpix = np.zeros((H, W), bool)
for p, x, y, _ in px.placement_lines(lines, STAMPS, "cherry.list"):
    rel = REL[os.path.basename(p)[:-4]]
    for dy, r in enumerate(rel):
        for dx, o in enumerate(r):
            u, v = x + dx, y + dy
            if o is not None and 0 <= u < W and 0 <= v <= CROWN_BOT + 1 and reach[v, u]:
                off[v, u] = o
                leafpix[v, u] = True
zone_px = np.zeros((H, W))
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            zone_px[y, x] = px.STEP_OF[mass[y, x]]
for y, x in zip(*np.nonzero(leafpix & ~mass_in)):
    best_d, best_v = 99, 3
    for v in range(max(0, y - 3), min(H, y + 4)):
        for u in range(max(0, x - 3), min(W, x + 4)):
            if mass_in[v, u] and (u - x) ** 2 + (v - y) ** 2 < best_d:
                best_d, best_v = (u - x) ** 2 + (v - y) ** 2, zone_px[v, u]
    zone_px[y, x] = best_v
crown_in = mass_in | leafpix
for _ in range(2):
    pad = np.pad(crown_in, 1)
    nb = sum(pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx].astype(int)
             for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)))
    crown_in &= mass_in | (nb >= 2)
crown = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if crown_in[y, x]:
            base = zone_px[y, x]
            o = off[y, x]
            if base <= 1:
                o = min(o, 1)
            crown[y, x] = c("leaf", int(max(1, min(6, base + o))))

out = wood_layer.copy()
out[crown > 0] = crown[crown > 0]
out[(yy > CROWN_BOT) & wood] = wood_layer[(yy > CROWN_BOT) & wood]  # trunk in front
# the limbs over the crown's lowest rows, so they read as holding it (the glimpse of a limb
# through the crown is left to the shape pass)
below = np.zeros((H, W), bool)
for d in (1, 2):
    below |= np.roll(~mass_in, -d, 0)
limbs = np.isin(partid, [names.index(n) for n in names if n.startswith("limb")])
show = limbs & wood & crown_in & below & (N3 > 0.3)
out[show] = wood_layer[show]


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
LEAF_STEP = np.full(256, -1)
for s_ in range(7):
    LEAF_STEP[c("leaf", s_)] = s_
leafstep = LEAF_STEP[out]  # the crown's leaf steps, -1 off the crown

# ---------------------------------------------------------------- the colours
# The warm greens of FT1f from the start (owner ruling 2026-12-11; as WARM in leaves_hand.py):
# the outline and gaps on the near black olive, the leaves on turf and meadow 1. The summer
# picture (home-summer) is the cherry's mid green; the deep red fall on core ramps the
# variants never touch.
WARM = {0: ("olive", 0), 1: ("olive", 0), 2: ("turf", 2), 3: ("meadow", 1), 4: ("turf", 3),
        5: ("turf", 4), 6: ("turf", 5)}
FALL = {0: ("olive", 0), 1: ("olive", 0), 2: ("cloth", 0), 3: ("cloth", 1), 4: ("cloth", 2),
        5: ("cloth", 3), 6: ("fruit", 3)}


def remap(a, m):
    b = a.copy()
    for s, rs in m.items():
        b[a == c("leaf", s)] = I[rs]
    return b


green = remap(out, WARM)
fall = remap(out, FALL)

# ---------------------------------------------------------------- spring: pink blossom
# The cherry flowers pink in spring (owner's look on PT1). Small five petal clusters (a plus
# of petals round a darker heart) on a jittered lattice over the crown, so the blossom reads
# as many flowers over some green, not a flat pink blob: the deep pockets keep their green
# and gaps, and the lit side flowers paler. Petals on `root` 4 and 5 (the PT1b pink), the lit
# ones on `linen` 3 and 4, the hearts `root` 3. The olive outline stays.
PETAL = {1: ("root", 3), 2: ("root", 4), 3: ("root", 4), 4: ("root", 5), 5: ("root", 5),
         6: ("linen", 3)}
HEART = {1: ("root", 2), 2: ("root", 3), 3: ("root", 3), 4: ("root", 4), 5: ("root", 4),
         6: ("root", 5)}
spring = green.copy()
flower = np.zeros((H, W), bool)
srng = random.Random(1214)
for row, y in enumerate(range(1, CROWN_BOT + 2, 3)):
    for x in range((row % 2) * 2, W, 3):
        fx, fy = x + srng.randint(-1, 1), y + srng.randint(-1, 1)
        if not (0 <= fx < W and 0 <= fy < H) or leafstep[fy, fx] < 2:
            continue
        s = zone_px[fy, fx]
        if s <= 1.5 and srng.random() < 0.45:
            continue  # the deep pockets stay green
        if srng.random() < 0.05:
            continue  # a few gaps so green shows through
        lit = int(min(6, max(1, round(s + (1 if off[fy, fx] > 0 else 0)))))
        petals = [(0, -1), (-1, 0), (1, 0), (0, 1)]
        for d in ((1, -1), (-1, 1), (1, 1), (-1, -1)):
            if srng.random() < 0.4:
                petals.append(d)  # a fuller cluster, petals overlapping
        for dx, dy in petals:
            u, v = fx + dx, fy + dy
            if 0 <= u < W and 0 <= v < H and leafstep[v, u] >= 1:
                tone = lit if (dx, dy) in ((0, -1), (-1, 0), (-1, 1)) else max(1, lit - 1)
                spring[v, u] = I[PETAL[tone]]
                flower[v, u] = True
        spring[fy, fx] = I[HEART[lit]]
        flower[fy, fx] = True


# ---------------------------------------------------------------- the fruit
# A pair of dark red cherries, 7 by 7 (top left at each FRUIT_SPOTS spot), on a forked bark
# stem with a leaf: each cherry 4 by 4 on `fruit` (outline r0, body r2, shade r1, a lit r4
# fleck), the right one in front.
FRUIT_KEY = {"O": ("fruit", 0), "d": ("fruit", 1), "m": ("fruit", 2), "h": ("fruit", 4),
             "q": ("bark", 1), "e": ("olive", 0), "g": ("turf", 4)}
FRUIT = ["...qge.",
         "..q.q..",
         "..q..q.",
         ".OO.OO.",
         "OhmOhmO",
         "OmdOmdO",
         ".OO.OO."]
fruit = np.array([[I[FRUIT_KEY[ch]] if ch != "." else 0 for ch in r] for r in FRUIT], np.uint8)
FRUIT_SPOTS = [(30, 26), (19, 8), (19, 39)]  # on lit lumps of the right, top and front masses

if os.path.exists(OUT) and not FORCE and "--out" not in sys.argv:
    raise SystemExit(f"{OUT} exists; frozen after FT3b: the PNG is the source since the "
                     "FT3b shape pass (--force would undo it; --out for a trial)")
px.write_indexed(green, OUT)
px.write_indexed(remap(mass, WARM), BASE + "-mass.png")
px.write_indexed(wood_layer, BASE + "-wood.png")
px.write_indexed(spring, BASE + "-spring.png")
px.write_indexed(remap(mass, WARM), BASE + "-spring-mass.png")
px.write_indexed(wood_layer, BASE + "-spring-wood.png")
px.write_indexed(fall, BASE + "-fall.png")
px.write_indexed(remap(mass, FALL), BASE + "-fall-mass.png")
px.write_indexed(wood_layer, BASE + "-fall-wood.png")
px.write_indexed(fruit, os.path.join(os.path.dirname(OUT), "fruit-on-cherry.png"))
if "--out" not in sys.argv:
    with open(os.path.join(STAMPS, "cherry.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood, -spring, -fall layers")

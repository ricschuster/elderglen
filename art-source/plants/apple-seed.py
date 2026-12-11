# Apple tree seed, grown stage (Package FT1, note 115, 2026-12-11): the structure pass of the
# grown apple, the first of the six fruit trees finished to the stage of the version 10
# growable oak (objects/oak.png). Writes plants/apple.png (48 by 80, anchor bottom centre of
# the trunk base (24, 79), a one tile base) with its working layers plants/apple-mass.png
# (the crown's mass map, its outline the crown's silhouette) and plants/apple-wood.png
# (trunk, root flare, fork limbs); the fall picture plants/apple-fall.png with its own
# layers (the apple yellows, the home-fall variant turns `leaf` russet like the oak's); the
# small leaf stamps stamps/apple-a.png, apple-b.png, apple-c.png and the placements in
# stamps/apple.list; and the fruit plants/fruit-on-apple.png (6 by 7, drawn at FRUIT_SPOTS).
# Run once from the repo root: python3 art-source/plants/apple-seed.py
# It refuses to write over plants/apple.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere (layers beside it).
# Frozen after FT1b (note 115, 2026-12-11): the px shape pass edited plants/apple.png and
# apple-fall.png, which are the source now; do not rerun this over them (--out for trials).
# FT1c (2026-12-11) rebuilt the crown's leaves in those PNGs the Stardew way (pointed leaves,
# the apricot's method); the fruit spots moved to (31, 18), (7, 20), (19, 35) (review_ft1.py).
# FT1d (2026-12-11) redrew the crown with hand drawn leaves over the FT1b picture
# (stamps/apple-leaves.list by plants/leaves_hand.py, then a px cleanup); the spots stay.
#
# Method as the growable oak (objects/legacy/oak-grown-seed.py, whose helpers are copied
# here): the wood layer, then the crown from the mass map with the stamp list read as steps
# relative to the mass zone, then the outline. The differences: the silhouette is the
# approved PT1b apple (plants/shapes_pt1b.py, CROWNS["apple"]: round and dense, 43 wide,
# 78 tall), read as the mass map's outline, its inner outlines turned into dark pockets
# between the masses; the trunk is shorter and thinner than the oak's with a stronger root
# flare of three toes and a two limb fork into the crown; the leaf stamps are smaller (a
# fruit tree's dense small leaves) on a tighter lattice. Light from the upper left.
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
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(HERE, "apple.png")
BASE = OUT[:-4]
W, H = 48, 80
AX, AY = 24, 79  # anchor: bottom centre of the trunk base
rng = random.Random(1211)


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
N1, N2, N3 = noise(W, H, 4, 21), noise(W, H, 3, 22), noise(W, H, 7, 23)

# ---------------------------------------------------------------- the PT1b silhouette
rows = pt1b.tree_rows(pt1b.CROWNS["apple"], pt1b.STEM_ROWS["apple"])
GRID = ["." * W] * (H - len(rows)) + rows
LEAFCH = set("Llk")
CROWN_BOT = 46  # the lowest crown row of the PT1b grid (between the fork limbs)
pt_leaf = np.array([[ch in LEAFCH for ch in r] for r in GRID]) & (yy <= CROWN_BOT + 2)
pt_line = np.array([[ch == "O" for ch in r] for r in GRID]) & (yy <= CROWN_BOT + 1)
near = np.zeros((H, W), bool)
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    near |= np.roll(np.roll(pt_leaf, dy, 0), dx, 1)
# the crown: PT1b's leaf pixels and the outline pixels touching them, so the finished outline
# lands where PT1b drew it; PT1b's inner outlines (between the masses) become dark pockets
mass_in = pt_leaf | (pt_line & near)
pad = np.pad(mass_in, 1)
open_edge = np.zeros((H, W), bool)
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    open_edge |= ~pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx]
inner_line = pt_line & mass_in & ~open_edge
# PT1b's slit of sky between the left and right masses closes to a dark pocket (a gap left
# open mid crown read as a hole through a ring at 1x, so the crown is closed: round, dense)
pt_gap = np.array([[ch == "." for ch in r] for r in GRID]) & (yy <= CROWN_BOT)
pad = np.pad(mass_in | pt_gap, 1)
fill = pt_gap & (xx > 0) & (xx < W - 1)
for dy, dx in ((0, 1), (0, -1)):
    fill &= pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx]
fill &= np.array([[r[:x].count("O") > 0 and r[x + 1:].count("O") > 0 for x in range(W)]
                  for r in GRID])
mass_in |= fill
inner_line |= fill

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. A short trunk leaning a
# little right going up (PT1b's), a fork of two limbs at the crown's foot running up and out
# into the left and right masses, a centre leader into the top mass.
PARTS = [
    ("trunk", (24, 80), (21, 65), (26, 53), 4.9, 3.7),
    ("limb-l", (25, 55), (19, 51), (14, 41), 2.4, 1.1),
    ("limb-r", (27, 55), (33, 51), (36, 41), 2.3, 1.1),
    ("limb-u", (26, 53), (27, 44), (24, 32), 1.9, 1.0),
]
# three root toes: left, right and a short front one, lit on their tops
ROOTS = [((21, 75), (12, 80), 3.0, 1.0), ((28, 75), (37, 80), 2.8, 1.0),
         ((22, 77), (17, 80), 2.0, 0.9)]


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
    if name == "trunk":  # flares at the foot, a little swell at the fork
        r = r + 2.0 * np.clip(1 - t * 5, 0, 1) ** 2 + 0.7 * np.clip(t * 6 - 5, 0, 1)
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
# An apple's bark: grey brown and scaly, so short plates (fissures broken across by the along
# noise) rather than the oak's long running ridges.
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
        v = 2.6 + 2.2 * lam
        name = names[partid[y, x]]
        if name == "trunk":
            v -= 1.4 * np.clip((60 - y) / 8, 0, 1)  # the crown's shade on the upper trunk
        if name.startswith("root"):
            v += 0.4
        fiss = np.sin(across[y, x] * (4.2 if name == "trunk" else 2.2) * np.pi / 2
                      + 1.6 * N3[y, x] + 0.9 * N1[y, x] * along[y, x] / 4)
        plate = np.sin(along[y, x] * 1.3 + 3.0 * N2[y, x])  # breaks the ridges into plates
        if fiss > 0.74 and plate > -0.55:
            v -= 1.5
        elif fiss > 0.4:
            v -= 0.6
        img[y, x] = c("bark", q(min(5.0, max(1.0, v)), x, y))

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Eight clumps (cx, cy, rx, ry), back to front, two to each of PT1b's four masses (top,
# left, right, the low front one), each a lit dome; a pixel of the silhouette outside every
# clump takes its nearest. The dome shading, a darker underside going down, cast shade under
# the clumps in front, PT1b's inner outlines as dark pockets.
CLUMPS = [
    (20, 9, 9, 6.5),    # top, left half
    (31, 10, 9, 6.5),   # top, right half
    (12, 22, 9, 7),     # left mass, upper
    (17, 30, 9, 6),     # left mass, lower
    (36, 23, 8, 7),     # right mass, upper, in front of the top's underside
    (37, 36, 8, 7),     # right mass, lower
    (14, 40, 8, 5.5),   # low front, left
    (25, 40, 8, 5.5),   # low front, right
]
L3 = np.array([-0.5, -0.72, 0.48])
L3 /= np.linalg.norm(L3)
crown_top, crown_bot = 2, CROWN_BOT
zone = np.full((H, W), -9.0)
owner = np.full((H, W), -1)
dmin = np.full((H, W), 1e9)
nearest = np.full((H, W), -1)
# lumps on each clump's upper rim (the oak's bumps), so where a clump in front meets the
# underside of the one behind the edge is a row of leaf lumps, not a straight band
bumps = []
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    n = max(4, int((rx + ry) / 2.5))
    for j in range(n):
        ang = np.pi * (1.0 + 1.0 * j / (n - 1)) + rng.uniform(-0.15, 0.15)
        bumps.append((k, cx + rx * 0.9 * np.cos(ang), cy + ry * 0.9 * np.sin(ang),
                      rng.uniform(1.8, 2.8)))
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
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    d2 = u * u + v * v
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    lam = (np.clip(u, -1, 1) * L3[0] + np.clip(v, -1, 1) * L3[1] + z * L3[2]) / 1.15
    s = 2.6 + 3.4 * lam - 1.0 * (yy - crown_top) / (crown_bot - crown_top)
    if k >= 6:
        s = s + 0.4  # the low front clumps catch the light over the dark core
    zone = np.where(owner == k, s, zone)
# cast shade pockets under the clumps in front
for k in range(len(CLUMPS)):
    front = owner == k
    for dy in range(1, 4):
        for dx in range(0, 3):
            sh = np.zeros_like(front)
            sh[dy:, dx:] = front[:-dy, :W - dx] if dx else front[:-dy, :]
            hit = sh & (owner < k) & mass_in
            zone = np.where(hit, np.minimum(zone, 1.2 if dy < 3 else 2.0), zone)
zone = np.where(inner_line, np.minimum(zone, 1.2 + 0.8 * N1), zone)  # PT1b's lines between the masses: dark pockets
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            v = zone[y, x] + 0.7 * (N2[y, x] - 0.5)  # an organic zone edge, no checker
            mass[y, x] = c("leaf", int(round(min(6.0, max(1.0, v)))))

# ---------------------------------------------------------------- small leaf stamps
# An apple's leaves are smaller and denser than an oak's lobes: small pointed tufts of two or
# three leaves, a lit upper left edge and tip, a dark lower right lip, on a tighter lattice.
# Read as steps relative to the mass zone, as the growable oak's: 3 keeps the zone, 4 and 5
# lift it one and two steps, 2 and 1 drop it. Digit = step, "-" = empty.
STAMP_TXT = {
    "apple-a": ["-45--",     # a pointed tuft leaning left, its tip lit
                "4553-",
                "45432",
                "-3322",
                "--22-"],
    "apple-b": ["-4--4--",   # two small leaves split by a notch
                "4552453",
                "4431432",
                "-332322",
                "--2--2-"],
    "apple-c": ["-4-",       # one leaf, for the rims and gaps
                "453",
                "322",
                "-2-"],
}
REL = {name: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows_]
       for name, rows_ in STAMP_TXT.items()}
stamps = {name: np.array([[c("leaf", int(ch)) if ch != "-" else 0 for ch in r] for r in rows_],
                         np.uint8) for name, rows_ in STAMP_TXT.items()}

lines = ["# Apple crown (plants/apple-seed.py): small leaf tufts (apple-a, apple-b, apple-c)",
         "# on a jittered 5 by 3 px lattice, bottom to top, as steps relative to the mass zone",
         "# (3 = the zone) over ../plants/apple-mass.png. Columns: stamp x y [shift]."]
for row, y in enumerate(range(CROWN_BOT - 1, -3, -3)):
    for x in range(-2 + (row % 2) * 2, W, 5):
        jx, jy = rng.randint(-1, 1), rng.randint(-1, 1)
        name = rng.choice(["apple-a", "apple-a", "apple-b", "apple-b", "apple-c"])
        lines.append(f"{name}.png {x + jx} {y + jy} 0")

off = np.zeros((H, W), int)
for p, x, y, _ in px.placement_lines(lines, STAMPS, "apple.list"):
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
            if base <= 1:
                o = min(o, 0)  # in the deep pockets the lit rims go
            crown[y, x] = c("leaf", max(1, min(6, base + o)))

out = wood_layer.copy()
out[crown > 0] = crown[crown > 0]
out[(yy > CROWN_BOT + 1) & wood] = wood_layer[(yy > CROWN_BOT + 1) & wood]  # trunk in front
# the fork limbs over the crown's lower edge, so they read as holding it
for name in ("limb-l", "limb-r"):
    k = names.index(name)
    show = (partid == k) & wood & (yy > 41) & (N3 > 0.4)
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

# ---------------------------------------------------------------- fall: yellowing
# The home-fall variant turns `leaf` russet and brown (the oak's fall), but the apple yellows
# (owner's look on PT1). So fall is its own picture on core ramps the variants never touch:
# the lit leaves gold and pale yellow, the pockets gold's browns, the outline bark's darkest
# (a green core on `crop` was tried and read as holes; see note 115, Package FT1).
FALL = {0: ("bark", 0), 1: ("gold", 0), 2: ("gold", 1), 3: ("gold", 2), 4: ("bloom", 1),
        5: ("gold", 3), 6: ("gold", 4)}


def to_fall(a):
    b = a.copy()
    for s, (ramp, st) in FALL.items():
        b[a == c("leaf", s)] = I[(ramp, st)]
    return b


# ---------------------------------------------------------------- the fruit
# One apple, 6 by 7 (top left at each FRUIT_SPOTS spot): a round red fruit on the `fruit` ramp
# lit upper left with a highlight fleck, its outline r0, a bark stem, a two pixel leaf.
FRUIT_KEY = {"O": ("fruit", 0), "d": ("fruit", 1), "m": ("fruit", 2), "l": ("fruit", 3),
             "h": ("fruit", 4), "q": ("bark", 0), "b": ("bark", 3), "e": ("leaf", 0),
             "g": ("leaf", 5)}
FRUIT = ["..q.ee",
         ".qbqge",
         ".ObOO.",
         "OhlmmO",
         "OlmmdO",
         "OmmddO",
         ".OOOO."]
fruit = np.array([[I[FRUIT_KEY[ch]] if ch != "." else 0 for ch in r] for r in FRUIT], np.uint8)
FRUIT_SPOTS = [(33, 22), (7, 24), (19, 37)]  # on lit lumps of the right, left and front masses

if os.path.exists(OUT) and not FORCE and "--out" not in sys.argv:
    raise SystemExit(f"{OUT} exists; the seed is frozen after FT1b, the PNG is the source "
                     "(--out for a trial)")
px.write_indexed(out, OUT)
px.write_indexed(mass, BASE + "-mass.png")
px.write_indexed(wood_layer, BASE + "-wood.png")
px.write_indexed(to_fall(out), BASE + "-fall.png")
px.write_indexed(to_fall(mass), BASE + "-fall-mass.png")
px.write_indexed(wood_layer, BASE + "-fall-wood.png")
if "--out" not in sys.argv:
    px.write_indexed(fruit, os.path.join(HERE, "fruit-on-apple.png"))
    for name, st in stamps.items():
        px.write_indexed(st, os.path.join(STAMPS, name + ".png"))
    with open(os.path.join(STAMPS, "apple.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood, -fall layers")

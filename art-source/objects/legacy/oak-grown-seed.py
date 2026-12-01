# Growable oak seed, grown stage (style target v10, note 117 "Next" item 3 and the owner
# answers for version 10): the structure pass of the home valley's growable oak, a normal
# map tree, the same species as the landmark oak (objects/oak-landmark.png) but young.
# Writes objects/oak.png (48 by 72, anchor bottom centre of the trunk base (24, 71), a one
# tile base) with its working layers objects/oak-mass.png (the crown's mass map, its outline
# the crown's silhouette) and objects/oak-wood.png (trunk, root flare, limbs), the lobed clump
# stamps stamps/oak-d.png, oak-e.png, oak-f.png and the placements in stamps/oak.list.
# Run once from the repo root: python3 art-source/objects/legacy/oak-grown-seed.py
# It refuses to write over objects/oak.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere (layers beside it).
#
# Method as the landmark oak (objects/legacy/oak-seed.py, whose helpers are copied here):
# the wood layer, then the crown from the mass map with the stamp list, then the outline.
# The difference from the landmark oak: a younger tree, so a straight-ish stout trunk with a
# slight lean, no hollow, burr or stag head, three visible limbs, a rounded broad crown of
# six clumps (wider than tall, wider than an ash or birch would be). The difference from the
# landmark oak's stamps: the clump stamps here are lobed, two or three round lobes split by a
# deep notch with a dark pocket, in mixed sizes on a looser jittered lattice, so the crown's
# texture reads as clumps, not the common tree's even scales. Light from the upper left.
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.dirname(HERE)
A = os.path.dirname(OBJ)
STAMPS = os.path.join(A, "stamps")
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
FORCE = "--force" in sys.argv
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(OBJ, "oak.png")
BASE = OUT[:-4]
W, H = 48, 72
AX, AY = 24, 71  # anchor: bottom centre of the trunk base
rng = random.Random(1172)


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
N1, N2, N3 = noise(W, H, 4, 11), noise(W, H, 3, 12), noise(W, H, 7, 13)

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. The trunk is stout and
# leans a little left; the limbs fork low under the crown and run out and up, the left one
# lower and longer (an open grown oak's spread), so a few show through the crown's gaps.
PARTS = [
    ("trunk", (25, 72), (24, 61), (22, 49), 5.4, 4.2),
    ("limb-l", (20, 53), (13, 50), (7, 40), 2.6, 1.2),
    ("limb-r", (25, 52), (33, 49), (39, 39), 2.4, 1.2),
    ("limb-u", (22, 50), (23, 40), (27, 26), 2.6, 1.2),
    ("twig-l", (11, 47), (9, 42), (11, 34), 1.4, 0.8),
]
# a short root flare each side, lit on its top
ROOTS = [((21, 67), (14, 72), 3.0, 1.0), ((28, 67), (35, 72), 2.8, 1.0)]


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
    if name == "trunk":  # flares at the foot
        r = r + 1.2 * np.clip(1 - t * 5, 0, 1) ** 2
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
        v = 2.5 + 2.2 * lam
        name = names[partid[y, x]]
        if name == "trunk":
            v -= 1.3 * np.clip((58 - y) / 8, 0, 1)  # the crown's shade on the upper trunk
        if name.startswith("root"):
            v += 0.4
        # shallower fissures than the landmark oak's (a younger bark), still running along
        fiss = np.sin(across[y, x] * (5.0 if name == "trunk" else 2.4) * np.pi / 2
                      + 1.8 * N3[y, x] + 0.5 * N1[y, x] * along[y, x] / 7)
        if fiss > 0.72:
            v -= 1.5
        elif fiss > 0.35:
            v -= 0.6
        img[y, x] = c("bark", q(min(5.0, max(1.0, v)), x, y))

# a little moss on the shaded right side of the trunk's foot
for y in range(H):
    for x in range(W):
        if wood[y, x] and names[partid[y, x]] in ("trunk", "root1") and across[y, x] > 0.4 \
                and y > 62 and N1[y, x] * 0.7 + N2[y, x] * 0.5 > 0.66:
            img[y, x] = c("leaf", 2)

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Six clumps (cx, cy, rx, ry), back to front: a broad rounded crown about 46 wide and 46
# tall, each clump a lit dome with a lumpy rim; the low side clumps hang a little below the
# limbs. Holes are small sky gaps where the limbs show.
CLUMPS = [
    (24, 15, 13, 8),   # top, broad and low
    (12, 23, 10, 8),   # upper left
    (36, 22, 10, 8),   # upper right
    (8, 36, 7, 7),     # left end, hanging, the widest point
    (40, 35, 7, 7),    # right end
    (23, 32, 12, 8),   # middle, in front
    (15, 45, 7, 4.5),  # front left, low, over the left limb
    (32, 45, 7, 4.5),  # front right, low, over the right limb
]
HOLES = [(23, 49, 3.6, 2.8), (36, 43, 2.4, 2.0), (9, 46, 2.6, 2.2)]
bumps = []
for (cx, cy, rx, ry) in CLUMPS:
    n = max(4, int((rx + ry) / 3))
    for k in range(n):
        ang = np.pi * (1.05 + 0.9 * k / (n - 1)) + rng.uniform(-0.18, 0.18)
        bumps.append((cx + rx * 0.85 * np.cos(ang), cy + ry * 0.85 * np.sin(ang),
                      rng.uniform(2.4, 3.6)))

L3 = np.array([-0.5, -0.72, 0.48])
L3 /= np.linalg.norm(L3)
crown_top, crown_bot = 6, 51
zone = np.full((H, W), -9.0)
owner = np.full((H, W), -1)
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    d2 = u * u + v * v
    inside = d2 < 1 + 0.18 * (N2 - 0.5)
    for (bx, by, br) in bumps:
        if np.hypot(bx - cx, by - cy) < max(rx, ry) * 1.2:
            inside |= np.hypot(xx + 0.5 - bx, yy + 0.5 - by) < br
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    lam = (u * L3[0] + v * L3[1] + z * L3[2]) / 1.15
    s = 2.4 + 3.6 * lam - 1.3 * (yy - crown_top) / (crown_bot - crown_top)
    zone = np.where(inside, s, zone)
    owner = np.where(inside, k, owner)
mass_in = (owner >= 0) & (xx >= 0) & (xx < W)
for (hx, hy, rx, ry) in HOLES:
    mass_in &= ((xx + 0.5 - hx) / rx) ** 2 + ((yy + 0.5 - hy) / ry) ** 2 > 1 + 0.3 * (N1 - 0.5)
# cast shade pockets under the clumps in front
for k in range(len(CLUMPS)):
    front = owner == k
    for dy in range(1, 4):
        for dx in range(0, 3):
            sh = np.zeros_like(front)
            sh[dy:, dx:] = front[:-dy, :W - dx] if dx else front[:-dy, :]
            hit = sh & (owner < k) & mass_in
            zone = np.where(hit, np.minimum(zone, 1.2 if dy < 3 else 2.0), zone)
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            v = zone[y, x] + 0.7 * (N2[y, x] - 0.5)  # an organic zone edge, no checker
            mass[y, x] = c("leaf", int(round(min(6.0, max(1.0, v)))))

# ---------------------------------------------------------------- lobed oak stamps
# Two or three round lobes split by a notch running down into a dark pocket, a lit upper left
# rim on each lobe, a dark lower right lip. Unlike the landmark oak's stamps (and px stamp),
# these are relative: step 3 means "the mass zone as it is", 4 and 5 one and two steps
# lighter, 2 and 1 one and two steps darker, so the stamps carve lobes into the clump domes
# instead of covering them with an even texture (the landmark oak's weak spot). The PNGs are
# written on the leaf ramp with those steps. Digit = step, "-" = empty.
STAMP_TXT = {
    "oak-d": ["-445-445-",   # two lobes, a deep notch between them
              "455324543",
              "453313432",
              "343323322",
              "-3332322-",
              "--2222---"],
    "oak-e": ["--44---",     # three lobes, the top one offset
              "-4543--",
              "4532445",
              "4421332",
              "-33322-",
              "--222--"],
    "oak-f": ["-44-",        # one small lobe, for the rims and gaps
              "4532",
              "3322",
              "-22-"],
}
REL = {name: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows]
       for name, rows in STAMP_TXT.items()}
stamps = {name: np.array([[c("leaf", int(ch)) if ch != "-" else 0 for ch in r] for r in rows],
                         np.uint8) for name, rows in STAMP_TXT.items()}

lines = ["# Growable oak crown (oak-grown-seed.py): lobed clumps (oak-d, oak-e, oak-f) on a",
         "# jittered 6 px lattice, bottom to top, as steps relative to the mass zone",
         "# (3 = the zone) over ../objects/oak-mass.png. Columns: stamp x y [shift]."]
for row, y in enumerate(range(48, -5, -4)):
    for x in range(-3 + (row % 2) * 3, W, 6):
        jx, jy = rng.randint(-2, 2), rng.randint(-1, 1)
        name = rng.choice(["oak-d", "oak-d", "oak-e", "oak-e", "oak-f"])
        lines.append(f"{name}.png {x + jx} {y + jy} 0")

# the offset layer: later (upper) stamps replace earlier ones where they overlap
off = np.zeros((H, W), int)
for p, x, y, _ in px.placement_lines(lines, STAMPS, "oak.list"):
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
grow = mass_in.copy()
grow[1:] |= mass_in[:-1]
grow[:-1] |= mass_in[1:]
grow[:, 1:] |= mass_in[:, :-1]
grow[:, :-1] |= mass_in[:, 1:]
crown[~grow] = 0

out = wood_layer.copy()
out[crown > 0] = crown[crown > 0]
out[(yy > 49) & wood] = wood_layer[(yy > 49) & wood]  # the trunk stays in front of low leaves
# a few limb pieces over the crown's lower edge, so the limbs read as holding it
for name in ("limb-l", "limb-r"):
    k = names.index(name)
    show = (partid == k) & wood & (yy > 39) & (N3 > 0.45)
    out[show] = wood_layer[show]

# outline: every edge pixel touching transparency to its ramp's step 0
pad = np.pad(out, 1)
edge = np.zeros_like(out, bool)
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    edge |= pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] == 0
for y, x in zip(*np.nonzero(edge & (out > 0))):
    out[y, x] = I[(px.RAMP_OF[out[y, x]], 0)]
pad = np.pad(mass, 1)
edge = np.zeros_like(mass, bool)
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    edge |= pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] == 0
mass[edge & (mass > 0)] = c("leaf", 0)

if os.path.exists(OUT) and not FORCE and "--out" not in sys.argv:
    raise SystemExit(f"{OUT} exists; the PNG is the source now (use --force or --out)")
px.write_indexed(out, OUT)
px.write_indexed(mass, BASE + "-mass.png")
px.write_indexed(wood_layer, BASE + "-wood.png")
if "--out" not in sys.argv:
    for name, st in stamps.items():
        px.write_indexed(st, os.path.join(STAMPS, name + ".png"))
    with open(os.path.join(STAMPS, "oak.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood layers")

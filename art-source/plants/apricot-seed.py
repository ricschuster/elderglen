# Apricot tree seed, grown stage (Package FT2, note 115, 2026-12-11): the structure pass of the
# grown apricot, the second of the six fruit trees finished to the stage of the version 10
# growable oak (objects/oak.png), by the apple's method (plants/apple-seed.py). Writes
# plants/apricot.png (48 by 80, anchor bottom centre of the trunk base (24, 79), a one tile
# base) with its working layers plants/apricot-mass.png (the crown's mass map) and
# plants/apricot-wood.png (trunk, root flare, limbs); the fall picture plants/apricot-fall.png
# with its own layers (the apricot turns orange; the home-fall variant turns `leaf` russet like
# the oak's); the pointed leaf stamps stamps/apricot-d.png, -dr, -dl, -r, -l, -ur, -ul and
# the placements in stamps/apricot.list; and the fruit plants/fruit-on-apricot.png (5 by 6,
# drawn at FRUIT_SPOTS).
# Run once from the repo root: python3 art-source/plants/apricot-seed.py
# It refuses to write over plants/apricot.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere (layers beside it).
# Frozen after FT2b (2026-12-11): the px shape pass redrew the trunk, limbs and root toes and
# edited the masses in plants/apricot.png and apricot-fall.png, which are now the source (the
# working layers stay as FT2 made them); the fruit spots moved to (32, 26), (4, 26), (14, 7)
# (review_ft1.py).
#
# The apricot is the airy, open crown (owner's look on PT1): separate leaf masses at the limb
# ends with sky between them and the limbs showing, nearer the ash's loose masses than the
# apple's dense dome. So the wood layer carries the crown: a stout trunk (the apple's) forks
# low into three limbs that branch to each mass, and the limbs show in the sky gaps. The
# silhouette is the approved PT1b apricot (plants/shapes_pt1b.py, CROWNS["apricot"]): its
# leaf pixels and the outline touching them are the masses, its sky gaps stay open, its own
# thin trunk and limbs are dropped for the drawn wood. The leaves are the Stardew way (owner,
# 2026-12-11): single pointed leaves in seven orientations, each pointing out and down from
# its clump's centre, strong leaf to leaf contrast, tips poking past the outline so the
# silhouette is saw toothed. Light from the upper left.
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
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(HERE, "apricot.png")
BASE = OUT[:-4]
W, H = 48, 80
AX, AY = 24, 79  # anchor: bottom centre of the trunk base
rng = random.Random(1212)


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
N1, N2, N3 = noise(W, H, 4, 31), noise(W, H, 3, 32), noise(W, H, 7, 33)

# ---------------------------------------------------------------- the PT1b silhouette
rows = pt1b.tree_rows(pt1b.CROWNS["apricot"], pt1b.STEM_ROWS["apricot"])
GRID = ["." * W] * (H - len(rows)) + rows
LEAFCH = set("Llk")
CROWN_BOT = 43  # the lowest crown row of the PT1b grid (the left low mass)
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
# PT1b drew its limbs into the top mass (rows 10 to 12, x 13 to 19, and the right limb's
# end at (32, 19)); those pixels join the mass, the drawn wood shows through them instead
for x, y in ((14, 12), (32, 19)):
    mass_in[y, x] = True
mass_in[17:20, 31:34] = True

# the finished masses are fuller than PT1b's balls: each grows out by one or two pixels (an
# organic, noise driven edge) but never into a neighbour, so a sky gap of three pixels or
# more stays between the masses; a small mass sits on the centre leader, so the crown is
# open but not a candelabra of pompoms
comp = np.zeros((H, W), int)
ncomp = 0
for y0, x0 in zip(*np.nonzero(mass_in)):
    if comp[y0, x0]:
        continue
    ncomp += 1
    comp[y0, x0] = ncomp
    stack = [(y0, x0)]
    while stack:
        y, x = stack.pop()
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            v, u = y + dy, x + dx
            if 0 <= v < H and 0 <= u < W and mass_in[v, u] and not comp[v, u]:
                comp[v, u] = ncomp
                stack.append((v, u))
dists = np.full((ncomp + 1, H, W), 99.0)
for k in range(1, ncomp + 1):
    for y, x in zip(*np.nonzero(comp == k)):
        dists[k] = np.minimum(dists[k], np.hypot(xx - x, yy - y))
order = np.sort(dists[1:], axis=0)
grow = (order[0] < 0.8 + 1.6 * N1) & (order[1] > order[0] + 3.5)
mass_in |= grow & (yy >= 1) & (xx >= 1) & (xx < W - 1)
mid = ((xx + 0.5 - 21) / 4.5) ** 2 + ((yy + 0.5 - 28) / 3) ** 2 < 1 + 0.4 * (N2 - 0.5)
mass_in |= mid & (order[0] > 2.5)

base_mass = mass_in.copy()

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. A stout trunk (the
# apple's) leaning a little left going up, forking low (y 53) into three limbs that branch to
# the masses: left to the left mass with a low branch to the small left low mass, a centre
# leader into the top mass with a branch to its left lump, right to the right low mass with
# a branch up to the right mass and one to the top mass's right lump.
PARTS = [
    ("trunk", (24, 80), (25, 66), (23, 53), 4.9, 3.5),
    ("limb-l", (22, 55), (11, 51), (11, 31), 2.5, 1.0),
    ("limb-ll", (14, 47), (9, 46), (6, 40), 1.4, 0.8),
    ("limb-c", (24, 54), (18, 38), (23, 12), 2.3, 1.0),
    ("limb-cl", (21, 33), (15, 27), (14, 17), 1.4, 0.8),
    ("limb-ct", (22, 30), (30, 26), (35, 15), 1.5, 0.8),
    ("limb-r", (25, 55), (33, 49), (33, 33), 2.4, 1.0),
    ("limb-rr", (32, 43), (39, 38), (40, 27), 1.5, 0.8),
]
# three root toes: left, right and a short front one, lit on their tops (the apple's,
# varied: the long toe to the right here)
ROOTS = [((21, 75), (14, 80), 2.6, 1.0), ((28, 75), (38, 80), 3.0, 1.0),
         ((26, 77), (30, 80), 2.0, 0.9)]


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
        r = r + 2.0 * np.clip(1 - t * 5, 0, 1) ** 2 + 0.8 * np.clip(t * 6 - 5, 0, 1)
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
# An apricot's bark: red brown and fairly smooth with fine horizontal lenticel breaks, so
# the apple's scaly plates longer and softer; the limbs lit on their upper left.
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
        v = 2.7 + 2.2 * lam
        name = names[partid[y, x]]
        if name == "trunk":
            v -= 1.0 * np.clip((60 - y) / 8, 0, 1)  # the crown is open: less shade on top
        if name.startswith("root"):
            v += 0.4
        fiss = np.sin(across[y, x] * (4.0 if name == "trunk" else 2.0) * np.pi / 2
                      + 1.6 * N3[y, x] + 0.9 * N1[y, x] * along[y, x] / 4)
        plate = np.sin(along[y, x] * 0.9 + 3.0 * N2[y, x])
        if fiss > 0.78 and plate > -0.3:
            v -= 1.4
        elif fiss > 0.45:
            v -= 0.5
        img[y, x] = c("bark", q(min(5.0, max(1.0, v)), x, y))

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Clumps (cx, cy, rx, ry), back to front, one or more to each of PT1b's separate masses:
# the top mass (its crown, the left lump and the right lump), the right, the left, the right
# low and the left low masses. Each a lit dome with a darker underside; a pixel of the
# silhouette outside every clump takes its nearest; cast shade under the clumps in front;
# PT1b's inner outlines as dark pockets.
CLUMPS = [
    (23, 8, 10, 5.5),   # top mass, the crown
    (28, 15, 6, 5),     # top mass, the dark middle under the crown
    (15, 16, 8, 5),     # top mass, the left lump
    (36, 15, 6, 4.5),   # top mass, the right lump
    (39, 27, 6, 5),     # the right mass
    (11, 29, 9, 5.5),   # the left mass
    (33, 33, 7, 6),     # the right low mass
    (6, 39, 5, 3.5),    # the left low mass
    (21, 28, 4.5, 3),   # the small mass on the centre leader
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
                      rng.uniform(1.6, 2.4)))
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
    # each mass stands in the light on its own, so only a little shade going down the crown
    s = 2.7 + 3.4 * lam - 0.5 * (yy - 2) / (CROWN_BOT - 2)
    if k == 1:
        s = s - 0.6  # the top mass's middle sits under its crown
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
            v = zone[y, x] + 0.4 * (N2[y, x] - 0.5)  # the leaves carry the texture
            mass[y, x] = c("leaf", int(round(min(6.0, max(1.0, v)))))

# ---------------------------------------------------------------- pointed leaf stamps
# The Stardew way (owner, 2026-12-11, after the FT1 apple): each leaf reads on its own, a
# pointed leaf 4 to 5 px long and 1 to 2 px wide with a lit upper edge and a dark lower side,
# strong contrast from leaf to leaf, the leaves pointing outward and down from their mass's
# centre, and tips poking past the outline all round so the silhouette is saw toothed. So
# the stamps are one pointed leaf in seven orientations (none straight up), each placed by
# its direction from the centre of the clump it sits in. Read as steps relative to the mass
# zone: 4 lifts it one step (the leaf body), 5 two (the lit edge), 1 drops it two (the dark
# lower side); the mass between leaves drops one step, the dark gaps. Digit = step, "-" =
# empty. The stamp's middle sits a little out from its lattice point along its direction.
STAMP_TXT = {
    "apricot-d": ["-5-",     # hanging straight down, lit on the left
                  "541",
                  "541",
                  "-41",
                  "-4-"],
    "apricot-dr": ["54--",   # down and out to the right, lit on its upper edge
                   "145-",
                   "-145",
                   "--14",
                   "---4"],
    "apricot-dl": ["--45",   # down and out to the left
                   "-541",
                   "541-",
                   "41--",
                   "4---"],
    "apricot-r": ["455--",   # out to the right, a little down
                  "44445",
                  "-11--"],
    "apricot-l": ["--554",   # out to the left, a little down
                  "54444",
                  "--11-"],
    "apricot-ur": ["---5",   # up and out to the right, for the top rim
                   "-554",
                   "5441",
                   "41--"],
    "apricot-ul": ["4---",   # up and out to the left, for the top rim
                   "545-",
                   "1455",
                   "--14"],
}
ANGLE = {"apricot-d": 90, "apricot-dr": 50, "apricot-dl": 130, "apricot-r": 15,
         "apricot-l": 165, "apricot-ur": -40, "apricot-ul": -140}
REL = {name: [[{"5": 2, "4": 1, "1": -2}[ch] if ch != "-" else None for ch in r] for r in rows_]
       for name, rows_ in STAMP_TXT.items()}
stamps = {name: np.array([[c("leaf", 3 + {"5": 2, "4": 1, "1": -2}[ch]) if ch != "-" else 0
                           for ch in r] for r in rows_], np.uint8)
          for name, rows_ in STAMP_TXT.items()}


def pick(dx, dy):
    """The stamp whose leaf points nearest the direction (dx, dy) (y down)."""
    a = np.degrees(np.arctan2(dy, dx))
    return min(ANGLE, key=lambda n: abs((a - ANGLE[n] + 180) % 360 - 180))


lines = ["# Apricot crown (plants/apricot-seed.py): pointed leaves (apricot-d, -dr, -dl, -r, -l,",
         "# -ur, -ul) on a jittered 4 by 3 px lattice over each mass, each pointing out and down",
         "# from its clump's centre, top to bottom (lower leaves in front), as steps relative to",
         "# the mass zone over ../plants/apricot-mass.png. Columns: stamp x y [shift]."]
for row, y in enumerate(range(0, CROWN_BOT + 2, 3)):
    for x in range((row % 2) * 2, W, 4):
        jx, jy = rng.randint(-1, 1), rng.randint(-1, 1)
        lx, ly = x + jx, y + jy
        if not (0 <= lx < W and 0 <= ly < H and mass_in[ly, lx]):
            continue
        cx, cy, rx, ry = CLUMPS[owner[ly, lx]]
        ux, uy = (lx + 0.5 - cx) / rx, (ly + 0.5 - cy) / ry + 0.55  # out, and a lean down
        name = pick(ux, uy)
        hh, ww = len(STAMP_TXT[name]), len(STAMP_TXT[name][0])
        a = np.radians(ANGLE[name])
        sx = int(round(lx + 1.5 * np.cos(a) - ww / 2))
        sy = int(round(ly + 1.5 * np.sin(a) - hh / 2))
        lines.append(f"{name}.png {sx} {sy} 0")

# tips may poke up to two pixels past the mass, so the silhouette is saw toothed
reach = np.zeros((H, W), bool)
for dy in range(-2, 3):
    for dx in range(-2, 3):
        if dx * dx + dy * dy <= 5:
            reach |= np.roll(np.roll(mass_in, dy, 0), dx, 1)
off = np.full((H, W), -1)  # the mass between the leaves: a step down, the dark gaps
leafpix = np.zeros((H, W), bool)
for p, x, y, _ in px.placement_lines(lines, STAMPS, "apricot.list"):
    rel = REL[os.path.basename(p)[:-4]]
    for dy, r in enumerate(rel):
        for dx, o in enumerate(r):
            u, v = x + dx, y + dy
            if o is not None and 0 <= u < W and 0 <= v <= CROWN_BOT + 3 and reach[v, u]:
                off[v, u] = o
                leafpix[v, u] = True
# a tip outside the mass takes the zone of the mass pixel nearest it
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
# a tip pixel outside the mass touching fewer than two crown pixels would float as speckle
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
                o = min(o, 1)  # in the deep pockets the lit edges go
            crown[y, x] = c("leaf", int(max(1, min(6, base + o))))

out = wood_layer.copy()
out[crown > 0] = crown[crown > 0]
# the limbs over each mass's lowest rows, so they read as carrying it, and one glimpse of
# the centre leader through the top mass's dark middle
below = np.zeros((H, W), bool)
for d in (1, 2):
    below |= np.roll(~mass_in, -d, 0)
limbs = np.isin(partid, [names.index(n) for n in names if n.startswith("limb")])
show = limbs & wood & crown_in & below & (N3 > 0.3)
show |= (partid == names.index("limb-c")) & wood & (yy >= 14) & (yy <= 18)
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

# ---------------------------------------------------------------- fall: orange
# The home-fall variant turns `leaf` russet and brown (the oak's fall); the apricot turns
# orange (owner's look on PT1). So fall is its own picture on core ramps the variants never
# touch, as the apple's: the pockets amber's browns, the body amber, the lit leaves bloom's
# golden orange and amber's pale top, the outline bark's darkest.
FALL = {0: ("bark", 0), 1: ("amber", 0), 2: ("amber", 1), 3: ("amber", 2), 4: ("amber", 3),
        5: ("bloom", 1), 6: ("amber", 4)}


def to_fall(a):
    b = a.copy()
    for s, (ramp, st) in FALL.items():
        b[a == c("leaf", s)] = I[(ramp, st)]
    return b


# ---------------------------------------------------------------- the fruit
# One apricot, 5 by 6 (top left at each FRUIT_SPOTS spot): a small round pale yellow orange
# fruit on `amber` (outline a1, body a4, lit upper left gold g3 with a g4 fleck, the blush and
# shade a3), a bark stem and one leaf pixel.
FRUIT_KEY = {"O": ("amber", 1), "d": ("amber", 3), "m": ("amber", 4), "l": ("gold", 3),
             "h": ("gold", 4), "q": ("bark", 0), "b": ("bark", 3), "e": ("leaf", 0),
             "g": ("leaf", 5)}
FRUIT = [".qge.",
         ".Ob..",
         "OhlmO",
         "OlmdO",
         "OmddO",
         ".OOO."]
fruit = np.array([[I[FRUIT_KEY[ch]] if ch != "." else 0 for ch in r] for r in FRUIT], np.uint8)
FRUIT_SPOTS = [(34, 29), (8, 25), (19, 9)]  # on lit lumps of the right low, left and top masses

if os.path.exists(OUT) and not FORCE and "--out" not in sys.argv:
    raise SystemExit(f"{OUT} exists; the seed is frozen after FT2b, the PNG is the source "
                     "(--force to rewrite, --out for a trial)")
px.write_indexed(out, OUT)
px.write_indexed(mass, BASE + "-mass.png")
px.write_indexed(wood_layer, BASE + "-wood.png")
px.write_indexed(to_fall(out), BASE + "-fall.png")
px.write_indexed(to_fall(mass), BASE + "-fall-mass.png")
px.write_indexed(wood_layer, BASE + "-fall-wood.png")
if "--out" not in sys.argv:
    px.write_indexed(fruit, os.path.join(HERE, "fruit-on-apricot.png"))
    for name, st in stamps.items():
        px.write_indexed(st, os.path.join(STAMPS, name + ".png"))
    with open(os.path.join(STAMPS, "apricot.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood, -fall layers")

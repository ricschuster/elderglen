# Growable beech seed, grown stage (style target v10, note 117 "Next" item 3): the structure
# pass of the home valley's growable beech, a normal map tree. Writes objects/beech.png (48
# by 80, anchor bottom centre of the trunk base (24, 79), a one tile base) with its working
# layers objects/beech-mass.png (the crown's mass map, its outline the crown's silhouette)
# and objects/beech-wood.png (trunk, root flare, limbs), the spray stamps
# stamps/beech-a.png, beech-b.png, beech-c.png and the placements in stamps/beech.list.
# Run once from the repo root: python3 art-source/objects/legacy/beech-seed.py
# It refuses to write over objects/beech.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere (layers beside it).
#
# Method as the growable oak (objects/legacy/oak-grown-seed.py, whose helpers are copied
# here): the wood layer, then the crown from the mass map with relative stamps, then the
# outline. What makes it a beech and not an oak:
# - silhouette: taller than broad, a high dome with a smooth rounded top; the limbs sweep up
#   and then out, the lower ones droop at the tips, so the crown's skirt hangs;
# - trunk: smooth pale silver grey bark on the new `silver` ramp (no fissures), a few
#   elephant skin wrinkles under the limb joints, a tall clear bole and a little root flare;
# - leaves: flat layered sprays in horizontal tiers, each lit along its top edge with a dark
#   underside, instead of the oak's lobed round clumps; stamps are flat spray strips.
# Light from the upper left.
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
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(OBJ, "beech.png")
BASE = OUT[:-4]
W, H = 48, 80
AX, AY = 24, 79  # anchor: bottom centre of the trunk base
rng = random.Random(1173)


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
N1, N2, N3 = noise(W, H, 4, 21), noise(W, H, 3, 22), noise(W, H, 9, 23)

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. A tall straight bole;
# three limbs fork high and sweep up then out (the control point straight above the fork);
# two lower limbs run out and droop at their tips under the crown's skirt.
PARTS = [
    ("trunk", (24, 80), (24, 64), (24, 48), 3.9, 3.0),
    ("limb-l", (23, 52), (20, 40), (10, 31), 2.0, 0.9),
    ("limb-r", (25, 51), (28, 39), (37, 30), 1.9, 0.9),
    ("limb-u", (24, 49), (23, 34), (25, 16), 2.1, 0.9),
    ("low-l", (22, 58), (11, 50), (5, 56), 1.5, 0.7),
    ("low-r", (26, 57), (37, 49), (43, 55), 1.4, 0.7),
]
# a little root flare, three smooth toes
ROOTS = [((22, 75), (16, 80), 2.4, 0.9), ((26, 75), (32, 80), 2.2, 0.9),
         ((24, 77), (25, 80), 2.0, 1.4)]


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
    if name == "trunk":  # a smooth flare at the foot
        r = r + 1.6 * np.clip(1 - t * 4, 0, 1) ** 2
    for j in range(len(pts)):
        dx, dy = xx + 0.5 - pts[j, 0], yy + 0.5 - pts[j, 1]
        dist = np.hypot(dx, dy)
        rr = r[j]
        inside = (dist < rr) & (dist / rr < best)
        best = np.where(inside, dist / rr, best)
        cross = dx * -tan[j, 1] + dy * tan[j, 0]
        across = np.where(inside, cross / rr, across)
        nx_ = np.where(inside, -tan[j, 1] * np.sign(cross + 1e-6), nx_)
        ny_ = np.where(inside, tan[j, 0] * np.sign(cross + 1e-6), ny_)
        partid = np.where(inside, k, partid)
        wood |= inside
wood[AY + 1:, :] = False

# ---------------------------------------------------------------- bark shading
# Smooth: a clean cylinder ramp, lit left, no fissures; a faint low frequency mottle (lichen
# and the bark's green cast) and a few short wrinkles (elephant skin) under the limb joints.
LX, LY = -0.62, -0.78
img = np.zeros((H, W), np.uint8)
names = [s[0] for s in segs]
WRINKLES = [(52, 23, 26), (55, 22, 25), (60, 24, 27), (66, 22, 24), (71, 23, 26)]
for y in range(H):
    for x in range(W):
        if not wood[y, x]:
            continue
        a = across[y, x]
        z = np.sqrt(max(0.0, 1 - a * a))
        lam = (nx_[y, x] * LX + ny_[y, x] * LY) * abs(a) + 0.55 * z
        v = 1.9 + 2.5 * lam
        name = names[partid[y, x]]
        if name == "trunk":
            v -= 1.4 * np.clip((60 - y) / 8, 0, 1)  # the crown's shade on the upper bole
        if name.startswith("low") or name.startswith("limb"):
            v -= 0.4
        v += 0.5 * (N3[y, x] - 0.5)  # a soft mottle, not a texture
        for (wy, w0, w1) in WRINKLES:
            if name == "trunk" and y == wy and w0 <= x <= w1:
                v -= 1.0
        img[y, x] = c("silver", int(round(min(5.0, max(1.0, v)))))  # no dither: smooth bark

# a touch of moss in the root flare's shaded right side
for y in range(H):
    for x in range(W):
        if wood[y, x] and y > 74 and across[y, x] > 0.3 and N1[y, x] + 0.4 * N2[y, x] > 0.85:
            img[y, x] = c("leaf", 2)

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Flat sprays in horizontal tiers (cx, cy, rx, ry, droop), top to bottom; each later (lower)
# spray is in front, so its lit top edge shows against the dark underside of the spray above.
# droop bends the spray's ends down (y offset droop * u^2), most in the low tiers, so the
# crown's skirt hangs. A dark core fills behind the tiers (the inner crown).
SPRAYS = [
    (24, 8, 12, 6, 0.6),                                                  # the dome's cap
    (16, 14, 9, 4.5, 1.2), (32, 13, 10, 4.5, 0.9),
    (11, 21, 8, 4.5, 2.0), (25, 19, 10, 4.5, 1.2), (37, 22, 8.5, 4.5, 2.2),
    (7, 30, 8, 4.5, 2.6), (20, 27, 9, 4, 1.6), (34, 29, 10.5, 4.5, 2.4),
    (6, 38, 7.5, 4, 3.2), (26, 35, 11, 4.5, 1.8), (41, 37, 6.5, 4, 2.8),
    (15, 42, 9, 4, 2.4), (35, 44, 9.5, 4, 3.0),
    (5, 47, 6.5, 3.5, 3.8), (24, 47, 10, 4, 2.2), (42, 49, 6, 3.5, 3.6),
    (13, 53, 8.5, 3.2, 3.6), (34, 52, 7.5, 3.2, 2.8),
]
CORE = (24, 31, 19, 24)
# sky gaps: low at the sides and under the middle, and two between the tiers where the
# up sweeping limbs show (fix round: the first try's crown was closed, the sweep hidden)
HOLES = [(9, 53, 2.6, 1.8), (39, 53, 2.6, 1.8), (24, 55, 3.2, 2.2), (18, 44, 2.4, 2.4),
         (30, 40, 2.2, 2.4)]
crown_top, crown_bot = 2, 57

zone = np.full((H, W), -9.0)
owner = np.full((H, W), -1)
ccx, ccy, crx, cry = CORE
u, v = (xx + 0.5 - ccx) / crx, (yy + 0.5 - ccy) / cry
core = u * u + v * v < 1 + 0.15 * (N2 - 0.5)
zone = np.where(core, 1.6 + 0.8 * (-u) * 0.5, zone)
for k, (cx, cy, rx, ry, droop) in enumerate(SPRAYS):
    u = (xx + 0.5 - cx) / rx
    yc = cy + droop * u * u
    v = (yy + 0.5 - yc) / ry
    rim = 1 + 0.22 * (N1 - 0.5)
    inside = (np.abs(u) ** 3 + v * v < rim) & (np.abs(u) < 1.05)  # flat topped sprays
    # a lit top edge, a mid body and a dark underside; the dome's light falls from the
    # upper left and the lower tiers sit in the crown's own shade
    s = (3.9 - 2.1 * v - 0.7 * (xx + 0.5 - 18) / 26
         - 1.2 * (yy - crown_top) / (crown_bot - crown_top))
    zone = np.where(inside, s, zone)
    owner = np.where(inside, k, owner)
mass_in = ((owner >= 0) | core)
for (hx, hy, rx, ry) in HOLES:
    mass_in &= ((xx + 0.5 - hx) / rx) ** 2 + ((yy + 0.5 - hy) / ry) ** 2 > 1 + 0.3 * (N1 - 0.5)
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            vv = zone[y, x] + 0.5 * (N2[y, x] - 0.5)
            mass[y, x] = c("leaf", int(round(min(6.0, max(1.0, vv)))))

# ---------------------------------------------------------------- flat spray stamps
# Relative steps as the growable oak's stamps: 3 keeps the zone, 4 and 5 lift it one and two
# steps, 2 and 1 drop it. Each stamp is a flat spray: a lit top edge, a body, a broken dark
# underside; wide and low (the oak's are round lobes). Digit = step, "-" = empty.
STAMP_TXT = {
    "beech-a": ["-45554-",     # a flat spray, lit along the top
                "4433343",
                "-22-222"],
    "beech-b": ["--4554---",   # a longer spray dipping at its right tip
                "-43333454",
                "43322-233",
                "-2----22-"],
    "beech-c": ["-454",        # a small spray tip, for the rims
                "4332",
                "-22-"],
}
REL = {name: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows]
       for name, rows in STAMP_TXT.items()}
stamps = {name: np.array([[c("leaf", int(ch)) if ch != "-" else 0 for ch in r] for r in rows],
                         np.uint8) for name, rows in STAMP_TXT.items()}

lines = ["# Growable beech crown (beech-seed.py): flat sprays (beech-a, beech-b, beech-c) on a",
         "# jittered 7 by 3 px lattice, bottom to top, as steps relative to the mass zone",
         "# (3 = the zone) over ../objects/beech-mass.png. Columns: stamp x y [shift]."]
for row, y in enumerate(range(56, -3, -3)):
    for x in range(-4 + (row % 3) * 2, W, 7):
        jx, jy = rng.randint(-2, 2), rng.randint(0, 1)
        name = rng.choice(["beech-a", "beech-a", "beech-b", "beech-b", "beech-c"])
        lines.append(f"{name}.png {x + jx} {y + jy} 0")

off = np.zeros((H, W), int)
for p, x, y, _ in px.placement_lines(lines, STAMPS, "beech.list"):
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
                o = min(o, 0)  # in the dark undersides the lit edges go
            crown[y, x] = c("leaf", max(1, min(6, base + o)))
grow = mass_in.copy()
grow[1:] |= mass_in[:-1]
grow[:-1] |= mass_in[1:]
grow[:, 1:] |= mass_in[:, :-1]
grow[:, :-1] |= mass_in[:, 1:]
crown[~grow] = 0

out = wood_layer.copy()
out[crown > 0] = crown[crown > 0]
out[(yy > 56) & wood] = wood_layer[(yy > 56) & wood]  # the bole stays in front of the skirt
# the drooping lower limbs show under the skirt and in its gaps
for name in ("low-l", "low-r", "limb-l", "limb-r", "limb-u"):
    k = names.index(name)
    show = (partid == k) & wood & (crown == 0)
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
    with open(os.path.join(STAMPS, "beech.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood layers")

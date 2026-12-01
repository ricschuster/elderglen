# Scots pine seed, grown stage (style target v10, note 118): the structure pass of the home
# valley's growable Scots pine (pine tar; it takes the game's pine's place). Writes
# objects/pine.png (48 by 80, anchor bottom centre of the trunk base (24, 79), a one tile
# base) with its working layers objects/pine-mass.png (the crown's mass map, its outline the
# crown's silhouette) and objects/pine-wood.png (bole, limbs), the needle tuft stamps
# stamps/pine-a.png, pine-b.png, pine-c.png and the placements in stamps/pine.list.
# Run once from the repo root: python3 art-source/objects/legacy/pine-seed.py
# It refuses to write over objects/pine.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere (layers beside it).
#
# Method as the growable oak, beech, ash and birch (objects/legacy/birch-seed.py, whose
# helpers are copied here): the wood layer, then the crown from the mass map with relative
# stamps, then the outline. What makes it an old Scots pine and not a broadleaf or a cone:
# - silhouette: a long clear bole with a kink, the crown only in the top half, a few flat
#   uneven pads (plates of needles) at the ends of near level limbs, with sky between them,
#   the top flattened and pushed a little to the right (windswept with age, note 118);
# - trunk: grey brown deeply plated bark on the foot (`bark`), turning to thin flaky orange
#   red bark up the stem and on the limbs (`roof`, the fox red), dead branch stubs on the
#   bole;
# - needles: blue green on the new `needle` ramp, in brush like tufts; each pad a lit flat
#   top over a dark underside, the upper pads casting shade on the ones below. Light from
#   the upper left.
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
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(OBJ, "pine.png")
BASE = OUT[:-4]
W, H = 48, 80
AX, AY = 24, 79  # anchor: bottom centre of the trunk base
rng = random.Random(1181)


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


yy, xx = np.mgrid[0:H, 0:W]
N1, N2, N3 = noise(W, H, 4, 51), noise(W, H, 2, 52), noise(W, H, 6, 53)

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. A long bole with a kink
# a little under the crown, the leader bending back right to the flat top; near level limbs
# that dip a little and turn up at the tips under each pad; two short dead stubs on the bole.
PARTS = [
    ("trunk", (24, 80), (25.5, 58), (22, 36), 3.6, 2.4),
    ("leader", (22, 37), (19.5, 24), (25, 9), 2.4, 1.0),
    ("limb-l1", (22.5, 41), (13, 42), (8, 35), 1.9, 1.0),
    ("limb-r1", (23, 36), (32, 38), (39, 30), 1.9, 1.0),
    ("limb-l2", (20.5, 29), (15, 27), (12, 21), 1.6, 0.9),
    ("limb-r2", (21.5, 24), (28, 23), (32, 16), 1.6, 0.9),
    ("limb-t", (24, 13), (28, 12), (33, 8), 1.3, 0.8),
    ("stub-1", (25, 50), (27, 48.5), (28.5, 48), 0.8, 0.5),
    ("stub-2", (23, 56), (21, 54.5), (19.5, 54), 0.7, 0.5),
]
STUBS = ("stub-1", "stub-2")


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
for k, (name, pts, tan, t, r0, r2) in enumerate(segs):
    r = r0 + (r2 - r0) * t
    if name == "trunk":  # a short root flare at the foot
        r = r + 1.6 * np.clip(1 - t * 7, 0, 1) ** 2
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
# The foot (below about y 54) is grey brown `bark`, deeply plated: long vertical fissures on
# B0 and B1 that wander a pixel, between plates lit on the left (B3, B4) and shaded on the
# right (B1, B2). Up the stem the plates break up into a dither and the bark turns to the
# thin orange red of `roof` (R4 the lit side, R3 the body, R1 and R2 the shade), with short
# pale flake ticks (R5) and dark ones (R1) across it. The limbs are orange red too; the dead
# stubs are grey (`bark` 2 and 3).
LX, LY = -0.62, -0.78
img = np.zeros((H, W), np.uint8)
names = [s[0] for s in segs]
TURN = 52  # where the plated foot gives way to the orange red stem
for y in range(H):
    for x in range(W):
        if not wood[y, x]:
            continue
        a = across[y, x]
        z = np.sqrt(max(0.0, 1 - a * a))
        lam = (nx_[y, x] * LX + ny_[y, x] * LY) * abs(a) + 0.55 * z
        name = names[partid[y, x]]
        if name in STUBS:
            img[y, x] = c("bark", 3 if lam > 0.4 else 2)
            continue
        # the foot: plated bark, more of it on the shaded side and broken by noise
        foot = TURN + 4 * (N1[y, x] - 0.5) - 2 * (a > 0.3)
        # fix round: a wider blend (the first try changed in one hard line), the plates a
        # little lighter (grey brown, not near black)
        blend = np.clip((y - (foot - 6)) / 12, 0, 1)
        plated = name == "trunk" and N2[y, x] * 0.6 + h2(x, y, 16) * 0.4 < blend
        if plated:
            v = 2.7 + 1.6 * lam
            # vertical fissures: a column hash, shifted a pixel every few rows
            col = x + (1 if h2(x, y // 4, 11) > 0.7 else 0)
            if h2(col, 0, 12) > 0.55 and abs(a) < 0.85:
                v = min(v, 0.6 if h2(x, y, 13) > 0.4 else 1.3)
            # horizontal plate breaks: a short dark gap now and then
            if h2(x // 2, y, 14) > 0.9:
                v = min(v, 1.0)
            img[y, x] = c("bark", int(round(min(4.0, max(0.0, v)))))
            continue
        v = 3.0 + 1.9 * lam
        if name == "trunk" or name == "leader":
            v -= 0.8 * np.clip((40 - y) / 10, 0, 1)  # the crown's shade on the upper stem
            if h2(x, y, 15) > 0.88:
                v = 5.0 if lam > 0.5 else 1.4  # flake ticks
        else:
            v -= 0.3
        img[y, x] = c("roof", int(round(min(5.0, max(1.0, v)))))

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Pads: (cx, cy, rx, ry, depth). Each is a flat lens, its top a low dome bristling with
# tufts, its underside flatter and dark; the ends are ragged. Depth 1 sits behind (a step
# darker). They are painted bottom up, so an upper pad's dark underside lies over the lit
# top of the one below it, and the lower pad takes a cast shade just under it.
# fix round: the first try's pads were thin lenses with a comb of bristles and read as a
# bonsai; each pad is now two or three overlapping lobes (a lumpy cushion) and taller, so
# the crown is fuller, and the bristles are rare single tufts.
PADS = [
    (9.5, 34.0, 8.5, 5.0, 0),    # low left, at the end of limb-l1
    (4.5, 33.0, 4.0, 3.6, 0),
    (38.0, 29.0, 9.0, 5.2, 0),   # low right
    (43.0, 28.0, 4.5, 3.6, 0),
    (22.0, 26.0, 7.0, 4.4, 1),   # behind the leader, in the middle
    (14.0, 20.0, 8.5, 5.0, 0),   # middle left
    (8.0, 19.0, 4.0, 3.4, 0),
    (31.5, 15.5, 9.0, 5.2, 0),   # middle right
    (38.0, 14.0, 4.5, 3.8, 0),
    (19.0, 11.0, 6.0, 4.0, 1),   # behind, under the top
    (26.0, 7.5, 9.5, 5.2, 0),    # the flat top, pushed right (windswept)
    (35.0, 6.5, 5.5, 4.2, 0),
]


def pad_mask(cx, cy, rx, ry):
    dx = (xx + 0.5 - cx) / rx
    ragged = 1 + 0.18 * (N2 - 0.5) + 0.12 * (N1 - 0.5)
    s = np.clip(1 - (np.abs(dx) / ragged) ** 2, 0, 1)
    top = cy - ry * s ** 0.55
    bot = cy + ry * 0.75 * s ** 0.35
    inside = (np.abs(dx) < ragged) & (yy + 0.5 >= top) & (yy + 0.5 <= bot)
    # bristles: tufts poking up a pixel or two along the top rim
    tuft = (np.abs(dx) < 0.9 * ragged) & (yy + 0.5 < top) & (yy + 0.5 >= top - 1.6) & \
           (np.array([[h2(x, int(cy), 21) for x in range(W)]] * H) > 0.82) & \
           (yy + 0.5 >= top - 1.0)
    inside |= tuft
    t = np.clip((yy + 0.5 - (top - 1.6)) / np.maximum(bot - top + 1.6, 1), 0, 1)
    return inside, t, dx, bot


mass_in = np.zeros((H, W), bool)
zone = np.zeros((H, W))
order = sorted(range(len(PADS)), key=lambda i: -PADS[i][1])  # bottom up
for i in order:
    cx, cy, rx, ry, depth = PADS[i]
    inside, t, dx, bot = pad_mask(cx, cy, rx, ry)
    z = 5.8 - 3.6 * t - 0.5 * dx - 0.9 * depth
    # cast shade: the pads already painted, just under this one's underside
    under = mass_in & ~inside & (yy + 0.5 > bot) & (yy + 0.5 < bot + 2.2) & \
        (np.abs(dx) < 0.95)
    zone = np.where(under, zone - 1.4, zone)
    zone = np.where(inside, z, zone)
    mass_in |= inside
mass_in &= yy < 42
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            vv = zone[y, x] + 0.6 * (N3[y, x] - 0.5)
            mass[y, x] = c("needle", int(round(min(6.0, max(1.0, vv)))))

# ---------------------------------------------------------------- needle tuft stamps
# Relative steps as the other growable trees: 3 keeps the zone, 4 and 5 lift it one and two
# steps, 2 and 1 drop it. Scots pine needles grow in dense brushes at the twig ends: each
# stamp is a small brush, lit on its top with a dark tick under it. Digit = step, "-" = none.
STAMP_TXT = {
    "pine-a": ["-54-",      # a level brush
               "4332",
               "-21-"],
    "pine-b": ["4-5",       # an upturned tuft, two prongs
               "343",
               "-2-"],
    "pine-c": ["54",        # a short drooping bunch
               "32",
               "-1"],
}
REL = {name: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows]
       for name, rows in STAMP_TXT.items()}
stamps = {name: np.array([[c("needle", int(ch)) if ch != "-" else 0 for ch in r] for r in rows],
                         np.uint8) for name, rows in STAMP_TXT.items()}

lines = ["# Scots pine crown (pine-seed.py): needle brushes (pine-a, pine-b, pine-c) on a",
         "# jittered 4 by 3 px lattice, bottom to top, as steps relative to the mass zone",
         "# (3 = the zone) over ../objects/pine-mass.png. Columns: stamp x y [shift]."]
for row, y in enumerate(range(42, -3, -3)):
    for x in range(-2 + (row % 2) * 2, W, 4):
        jx, jy = rng.randint(-1, 1), rng.randint(-1, 1)
        name = rng.choice(["pine-a", "pine-a", "pine-b", "pine-c"])
        lines.append(f"{name}.png {x + jx} {y + jy} 0")

off = np.zeros((H, W), int)
for p, x, y, _ in px.placement_lines(lines, STAMPS, "pine.list"):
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
                o = min(o, 0)
            crown[y, x] = c("needle", max(1, min(6, base + o)))

out = wood_layer.copy()
out[crown > 0] = crown[crown > 0]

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
mass[edge & (mass > 0)] = c("needle", 0)

if os.path.exists(OUT) and not FORCE and "--out" not in sys.argv:
    raise SystemExit(f"{OUT} exists; the PNG is the source now (use --force or --out)")
px.write_indexed(out, OUT)
px.write_indexed(mass, BASE + "-mass.png")
px.write_indexed(wood_layer, BASE + "-wood.png")
if "--out" not in sys.argv:
    for name, st in stamps.items():
        px.write_indexed(st, os.path.join(STAMPS, name + ".png"))
    with open(os.path.join(STAMPS, "pine.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood layers")

# Yew seed, grown stage (style target v10, note 118): the structure pass of the home valley's
# yew (it takes mahogany's place and rules: planted only, daily sap, Hardwood). Writes
# objects/yew.png (48 by 64, anchor bottom centre of the trunk base (24, 63), a one tile
# base) with its working layers objects/yew-mass.png (the crown's mass map, its outline the
# crown's silhouette) and objects/yew-wood.png (the fluted bole and its stems), the spray
# stamps stamps/yew-a.png, yew-b.png, yew-c.png and the placements in stamps/yew.list.
# Run once from the repo root: python3 art-source/objects/legacy/yew-seed.py
# It refuses to write over objects/yew.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere (layers beside it).
#
# Method as the other growable trees (objects/legacy/pine-seed.py, whose helpers are copied
# here): the wood layer, then the crown from the mass map with relative stamps, then the
# outline. What makes it a yew and not an oak or a pine:
# - silhouette: short and broad, the squattest of the set (64 tall against 72 to 80): a
#   dense dome of lobes as wide as the sprite whose skirt sweeps down low at the sides, with
#   a dark arch under it where the short bole shows;
# - trunk: thick and fluted, several stems grown into one, dark brown `bark` in vertical
#   ridges with wine red flakes (`roof` 1 and 2) where the outer bark has peeled;
# - needles: the darkest crown of the set, on the dark steps of `needle` (e1 to e3, lit
#   spray tips on e4, a few e5), in flat hanging sprays; a few red arils (`cloth`, the life
#   accent, P1) on the lit side. Light from the upper left.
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
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(OBJ, "yew.png")
BASE = OUT[:-4]
W, H = 48, 64
AX, AY = 24, 63  # anchor: bottom centre of the trunk base
rng = random.Random(1187)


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
N1, N2, N3 = noise(W, H, 4, 61), noise(W, H, 2, 62), noise(W, H, 6, 63)

# ---------------------------------------------------------------- wood geometry
# A short thick bole that splits under the crown into three stems leaning out; the foot
# spreads in buttress like flutes. Quadratic curves (p0, p1 control, p2), radius r0 to r2.
PARTS = [
    ("bole", (24, 64), (24, 54), (23.5, 45), 5.2, 4.2),
    ("stem-l", (22, 47), (17, 40), (13, 31), 2.6, 1.4),
    ("stem-m", (24, 47), (25, 38), (23, 27), 2.6, 1.3),
    ("stem-r", (26, 47), (31, 41), (35, 33), 2.4, 1.3),
    ("flute-l", (21, 64), (20, 59), (21.5, 54), 2.6, 1.2),
    ("flute-r", (27.5, 64), (28.5, 60), (27, 55), 2.4, 1.1),
]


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
    if name == "bole":
        r = r + 1.4 * np.clip(1 - t * 5, 0, 1) ** 2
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
# Fluted: the bole's shading follows the curve across it, plus vertical ridges every two or
# three columns (lit ridge B3 or B4, dark groove B0 or B1) that wander a pixel with height.
# Where the thin outer bark has flaked away the wood shows wine red (`roof` 1 and 2), in
# vertical patches by noise, more on the lit side.
LX, LY = -0.62, -0.78
img = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if not wood[y, x]:
            continue
        a = across[y, x]
        z = np.sqrt(max(0.0, 1 - a * a))
        lam = (nx_[y, x] * LX + ny_[y, x] * LY) * abs(a) + 0.55 * z
        v = 2.2 + 1.8 * lam
        xs = x + 0.6 * np.sin(y / 3.0) + (1 if h2(x, y // 5, 31) > 0.75 else 0)
        groove = (int(xs) % 3 == 0)
        if groove:
            v -= 1.3
        elif int(xs) % 3 == 1:
            v += 0.5
        v -= 0.9 * np.clip((50 - y) / 6, 0, 1)  # the crown's shade on the upper stems
        flake = N2[y, x] * 0.7 + N1[y, x] * 0.3 > 0.68 - 0.12 * lam and not groove
        if flake and y > 44:
            img[y, x] = c("roof", 2 if lam > 0.45 else 1)
        else:
            img[y, x] = c("bark", int(round(min(4.0, max(0.0, v)))))
wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Lobes (cx, cy, r, depth): a broad dome built of overlapping rounded lobes, each lit on its
# upper left and dark on its lower right, painted back to front (depth 2 first) and bottom
# up within a depth, so the front lobes lie over the ones behind with a dark rim between.
# The skirt lobes at the sides hang low; the middle bottom stays open, a dark arch over the
# bole.
LOBES = [
    (24.0, 22.0, 15.0, 2),                     # the dark core behind everything
    (14.0, 12.0, 8.0, 1), (24.0, 8.0, 8.5, 1), (34.0, 12.0, 8.0, 1),
    (9.0, 24.0, 7.5, 1), (39.0, 24.0, 7.5, 1),
    (6.5, 39.0, 6.5, 0), (41.5, 39.0, 6.5, 0),  # the low sweeping skirt
    (12.0, 45.0, 5.5, 0), (36.0, 45.0, 5.5, 0),
    (4.5, 46.0, 4.0, 0), (43.5, 46.0, 4.0, 0),
    (15.0, 29.0, 7.0, 0), (33.0, 29.0, 7.0, 0),
    (24.0, 30.0, 6.0, 1),
    (10.0, 17.0, 6.5, 0), (38.0, 17.0, 6.5, 0),
    (18.0, 7.0, 6.5, 0), (30.0, 7.0, 6.5, 0), (24.0, 3.5 + 2.5, 5.0, 0),
    (24.0, 17.0, 7.0, 0),
    # fix round: lobes that join the skirt to the crown (the first try's skirt hung loose
    # under a sky line) and fill the middle bottom down to the arch
    (5.0, 31.0, 5.0, 1), (43.0, 31.0, 5.0, 1),
    (17.5, 38.0, 6.0, 0), (30.5, 38.0, 6.0, 0), (24.0, 37.0, 5.5, 1),
]
mass_in = np.zeros((H, W), bool)
zone = np.zeros((H, W))
order = sorted(range(len(LOBES)), key=lambda i: (-LOBES[i][3], LOBES[i][1]))
for i in order:
    cx, cy, r, depth = LOBES[i]
    dx, dy = (xx + 0.5 - cx) / r, (yy + 0.5 - cy) / (r * 0.85)
    d = np.hypot(dx, dy) / (1 + 0.16 * (N2 - 0.5) + 0.1 * (N1 - 0.5))
    inside = d < 1
    # shade under the lobe's lower rim on what lies behind (a dark ring)
    rim = mass_in & ~inside & (d < 1.22) & (dy > -0.2)
    zone = np.where(rim, np.minimum(zone, 1.4), zone)
    lit = -(dx * 0.6 + dy * 0.8)
    # fix round: a step darker than the first try (it read teal, like a broadleaf)
    z = 2.4 + 1.4 * lit - 0.8 * depth - 0.6 * d ** 2
    zone = np.where(inside, z, zone)
    mass_in |= inside
# the arch under the crown: open in the middle bottom, so the bole shows
# fix round: the skirt hangs lower (to y 52) and the arch is narrower, so only the short
# fluted bole shows (the first try showed an oak's length of trunk)
arch = (np.abs(xx + 0.5 - 24) < 3.0 + 0.55 * np.clip(yy - 40, 0, None)) & (yy > 40)
mass_in &= ~arch
mass_in &= yy < 53
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            vv = zone[y, x] + 0.6 * (N3[y, x] - 0.5)
            mass[y, x] = c("needle", int(round(min(5.0, max(1.0, vv)))))

# ---------------------------------------------------------------- spray stamps
# Relative steps (3 keeps the zone, 4 and 5 lift it, 2 and 1 drop it). Yew needles lie flat
# in two ranks along the twig, the sprays hanging a little: each stamp is a short spray, lit
# along its top edge with the dark under it. Digit = step, "-" = none.
STAMP_TXT = {
    "yew-a": ["-445",       # a level spray, lit tip to the right
              "4332",
              "-2--"],
    "yew-b": ["544-",       # a spray drooping to the left
              "-233",
              "--2-"],
    "yew-c": ["45",         # a short hanging tip
              "32",
              "2-"],
}
REL = {name: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows]
       for name, rows in STAMP_TXT.items()}
stamps = {name: np.array([[c("needle", int(ch)) if ch != "-" else 0 for ch in r] for r in rows],
                         np.uint8) for name, rows in STAMP_TXT.items()}
lines = ["# Yew crown (yew-seed.py): flat sprays (yew-a, yew-b, yew-c) on a jittered 4 by 3 px",
         "# lattice, bottom to top, as steps relative to the mass zone (3 = the zone) over",
         "# ../objects/yew-mass.png. Columns: stamp x y [shift]."]
for row, y in enumerate(range(54, -3, -3)):
    for x in range(-2 + (row % 2) * 2, W, 4):
        jx, jy = rng.randint(-1, 1), rng.randint(-1, 1)
        name = rng.choice(["yew-a", "yew-b", "yew-c"])
        lines.append(f"{name}.png {x + jx} {y + jy} 0")

off = np.zeros((H, W), int)
for p, x, y, _ in px.placement_lines(lines, STAMPS, "yew.list"):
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
                o = min(o, 1)
            crown[y, x] = c("needle", max(1, min(5, base + o)))

# arils: a few single red seeds (cloth c4, a c2 shade pixel under) on lit spray tips
spots = [(x, y) for y in range(6, 44) for x in range(3, W - 3)
         if crown[y, x] and px.STEP_OF[crown[y, x]] >= 3 and h2(x, y, 41) > 0.975]
for x, y in spots[:7]:  # fix round: single pixels (the first try's pairs read as dashes)
    crown[y, x] = c("cloth", 4)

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
    with open(os.path.join(STAMPS, "yew.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood layers")

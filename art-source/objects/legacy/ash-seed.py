# Growable ash seed, grown stage (style target v10, note 117 "Next" item 3): the structure
# pass of the home valley's growable ash, a normal map tree. Writes objects/ash.png (48 by
# 80, anchor bottom centre of the trunk base (24, 79), a one tile base) with its working
# layers objects/ash-mass.png (the crown's mass map, its outline the crown's silhouette) and
# objects/ash-wood.png (trunk, root flare, limbs), the frond stamps stamps/ash-a.png,
# ash-b.png, ash-c.png and the placements in stamps/ash.list.
# Run once from the repo root: python3 art-source/objects/legacy/ash-seed.py
# It refuses to write over objects/ash.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere (layers beside it).
#
# Method as the growable oak and beech (objects/legacy/oak-grown-seed.py, beech-seed.py,
# whose helpers are copied here): the wood layer, then the crown from the mass map with
# relative stamps, then the outline. What makes it an ash and not an oak or a beech:
# - silhouette: tall, open and airy; an irregular loose crown with sky through it. The limbs
#   rise steeply, then curve up at the tips (upturned, a candelabra), and the leaves sit in
#   separate loose masses at the limb ends, not one dome; the limbs show between them;
# - trunk: straight and tall, a long clear bole, pale grey brown on `stone` (no new ramp),
#   a fine diamond net of fissures on the older lower bole (a few crossing lines, no
#   speckle), a small root flare;
# - leaves: long pinnate leaves, so each mass is a bunch of thin drooping fronds with gaps
#   between them, not a lobed clump or a flat spray; the zones sit a step lighter than the
#   beech's (fewer dark steps, the lit fronds on `L5` and `L6`). Light from the upper left.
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
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(OBJ, "ash.png")
BASE = OUT[:-4]
W, H = 48, 80
AX, AY = 24, 79  # anchor: bottom centre of the trunk base
rng = random.Random(1174)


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
N1, N2, N3 = noise(W, H, 4, 31), noise(W, H, 3, 32), noise(W, H, 9, 33)

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. A tall straight bole
# to a fork high up; each limb leaves at a steep angle, runs out a little, then turns up at
# its tip (the control point out to the side, the end point above it): the candelabra.
PARTS = [
    ("trunk", (24, 80), (24, 62), (24, 44), 3.4, 2.4),
    ("limb-u", (24, 46), (24, 30), (22, 9), 1.9, 0.7),       # the leader, nearly straight
    ("limb-l", (23, 47), (13, 42), (11, 24), 1.7, 0.7),      # out, then up
    ("limb-r", (25, 45), (35, 40), (35, 19), 1.6, 0.7),
    ("low-l", (23, 54), (8, 52), (6, 38), 1.4, 0.6),         # the lowest pair, upturned
    ("low-r", (25, 52), (40, 51), (42, 36), 1.3, 0.6),
    ("twig-r", (35, 30), (40, 27), (41, 22), 0.9, 0.5),      # a side shoot off limb-r
]
ROOTS = [((22, 76), (17, 80), 2.0, 0.8), ((26, 76), (31, 80), 1.9, 0.8)]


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
    if name == "trunk":  # a small flare at the foot
        r = r + 1.2 * np.clip(1 - t * 5, 0, 1) ** 2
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
# Pale grey brown on `stone` (steps 1 to 4, 0 the outline): a cylinder ramp lit left. On the
# older lower bole a fine diamond net: two families of steep crossing lines, one step down,
# broken by low frequency noise so only some diamonds close (structure, not speckle).
LX, LY = -0.62, -0.78
img = np.zeros((H, W), np.uint8)
names = [s[0] for s in segs]
for y in range(H):
    for x in range(W):
        if not wood[y, x]:
            continue
        a = across[y, x]
        z = np.sqrt(max(0.0, 1 - a * a))
        lam = (nx_[y, x] * LX + ny_[y, x] * LY) * abs(a) + 0.55 * z
        v = 1.45 + 2.2 * lam  # fix round: a step darker, grey brown, apart from the beech
        name = names[partid[y, x]]
        if name == "trunk":
            v -= 1.2 * np.clip((52 - y) / 6, 0, 1)  # the crown's shade on the upper bole
            dx = x - 24
            ph = np.cos(2 * np.pi * (y - 55) / 9)
            net = dx in (round(1.6 * ph), -round(1.6 * ph))  # two lines crossing: diamonds
            net |= dx == -3 and y % 9 in (1, 2, 3)  # short outer fissures on the shaded
            net |= dx == 3 and y % 9 in (5, 6, 7)  # and lit sides
            if net and y > 54 and N1[y, x] > 0.2:
                v -= 1.3
        if name.startswith("limb") or name.startswith("low") or name.startswith("twig"):
            v -= 0.3
        img[y, x] = c("stone", int(round(min(4.0, max(1.0, v)))))

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Loose leaf masses at the limb ends (cx, cy, r, salt): each is a bunch of thin fronds, the
# ash's pinnate leaves, radiating from the mass's middle and drooping at their tips, over a
# small core. The masses touch only here and there, so sky shows between them and the
# upturned limbs show in the gaps.
MASSES = [
    (22, 9, 10.5, 1),   # the leader's top
    (9, 23, 10.5, 2),   # limb-l's upturned tip
    (36, 18, 10.5, 3),  # limb-r's tip
    (14, 11, 6.5, 8),   # fix round: two loose top masses, so the crown is fuller and taller
    (31, 8, 6.5, 9),    # but its lower half stays open
    (6, 38, 8.0, 4),    # low-l's tip
    (42, 36, 7.5, 5),   # low-r's tip
    (24, 28, 6.5, 6),   # a small inner mass on the leader
    (42, 24, 5.5, 7),   # the side shoot
]
zone = np.full((H, W), -9.0)
mass_in = np.zeros((H, W), bool)
for (cx, cy, r, salt) in MASSES:
    mr = random.Random(500 + salt)
    d = np.hypot(xx + 0.5 - cx, (yy + 0.5 - cy) * 1.15)
    core = d < r * 0.4 + 0.9 * (N2 - 0.5)
    fr = np.zeros((H, W), bool)
    n = int(r * 2.2)
    for i in range(n):
        ang = 2 * np.pi * (i + mr.random() * 0.6) / n
        ox, oy = cx + np.cos(ang) * r * 0.25, cy + np.sin(ang) * r * 0.25
        L = r * (0.8 + 0.35 * mr.random())
        ex, ey = cx + np.cos(ang) * L, cy + np.sin(ang) * L * 0.8 + 2.6  # drooping tips
        mx, my = (ox + ex) / 2, (oy + ey) / 2 - 0.6                       # a slight arch
        pts, _, t = curve((ox, oy), (mx, my), (ex, ey), 16)
        th = 1.3 - 0.6 * t  # thin toward the tip
        for j in range(len(pts)):
            fr |= np.hypot(xx + 0.5 - pts[j, 0], yy + 0.5 - pts[j, 1]) < th[j]
    inside = core | fr
    # a lit upper left in each mass, the lower right in its own shade; the low masses a
    # little darker (the crown's own shade), all a step lighter than the beech's
    u, v = (xx + 0.5 - cx) / r, (yy + 0.5 - cy) / r
    s = 4.2 - 1.3 * v - 0.6 * u - 0.6 * (cy - 10) / 30
    new = inside & ~mass_in
    zone = np.where(new, s, zone)
    mass_in |= inside
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            vv = zone[y, x] + 0.6 * (N2[y, x] - 0.5)
            mass[y, x] = c("leaf", int(round(min(6.0, max(2.0, vv)))))

# ---------------------------------------------------------------- frond stamps
# Relative steps as the growable oak's and beech's: 3 keeps the zone, 4 and 5 lift it one
# and two steps, 2 and 1 drop it. Each stamp is a small pinnate frond: a midrib with
# leaflets in pairs, lit on their upper side, a dark notch between pairs; thin and
# diagonal (the oak's are round lobes, the beech's flat sprays). Digit = step, "-" = none.
STAMP_TXT = {
    "ash-a": ["4----",      # a frond drooping to the right
              "-45--",
              "-2-44",
              "--2-3"],
    "ash-b": ["----4",      # a frond drooping to the left
              "--54-",
              "44-2-",
              "3-2--"],
    "ash-c": ["-4-",        # a frond tip, hanging
              "424",
              "-3-"],
}
REL = {name: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows]
       for name, rows in STAMP_TXT.items()}
stamps = {name: np.array([[c("leaf", int(ch)) if ch != "-" else 0 for ch in r] for r in rows],
                         np.uint8) for name, rows in STAMP_TXT.items()}

lines = ["# Growable ash crown (ash-seed.py): pinnate fronds (ash-a, ash-b, ash-c) on a",
         "# jittered 5 by 4 px lattice, bottom to top, as steps relative to the mass zone",
         "# (3 = the zone) over ../objects/ash-mass.png. Columns: stamp x y [shift]."]
for row, y in enumerate(range(46, -3, -4)):
    for x in range(-3 + (row % 2) * 2, W, 5):
        jx, jy = rng.randint(-1, 1), rng.randint(-1, 1)
        name = "ash-a" if x + 2 < 24 else "ash-b"  # fronds droop away from the middle
        name = rng.choice([name, name, "ash-c"])
        lines.append(f"{name}.png {x + jx} {y + jy} 0")

off = np.zeros((H, W), int)
for p, x, y, _ in px.placement_lines(lines, STAMPS, "ash.list"):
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
            crown[y, x] = c("leaf", max(1, min(6, base + o)))

out = wood_layer.copy()
out[crown > 0] = crown[crown > 0]
# the limbs show in the gaps between the masses (the candelabra)
for name in ("limb-u", "limb-l", "limb-r", "low-l", "low-r", "twig-r"):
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
    with open(os.path.join(STAMPS, "ash.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood layers")

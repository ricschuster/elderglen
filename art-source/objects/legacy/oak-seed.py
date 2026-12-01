# Landmark oak seed (style target v10, note 117 "Next" item 3 and the owner answers for
# version 10): the structure pass of a very old oak, map scenery, not plantable (P7).
# Writes objects/oak-landmark.png (96 by 88, anchor bottom centre of the trunk base (48, 87))
# with its working layers objects/oak-landmark-mass.png (the crown's mass map, its outline
# the crown's silhouette) and objects/oak-landmark-wood.png (trunk, buttress roots, limbs,
# the dead stag head limb), the oak crown stamps stamps/oak-a.png, oak-b.png, oak-c.png and
# the placements it used in stamps/oak-landmark.list.
# Run once from the repo root: python3 art-source/objects/legacy/oak-seed.py
# It refuses to write over objects/oak-landmark.png (the PNG is the source once a later pass
# edits it) unless --force; with --out <path> it writes a trial elsewhere (layers beside it).
#
# Method as the common tree (art-source/README.md, "Form first"): the wood layer first, then
# the crown from the mass map with the stamp list (px placements, mass_shift, zoned, paste),
# then the outline. The crown is a set of clumps along the heavy limbs, each its own lit
# dome, with cast shade pockets under the clumps in front and sky gaps between the limb
# masses, where the limbs show. Ramps: bark (fissured, the crown's shade on the upper trunk),
# leaf (crown; moss on the bark's shaded side and on the limbs' tops). Light from the upper
# left. Structure pass only: no single leaves or bark detail by hand.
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
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(OBJ, "oak-landmark.png")
BASE = OUT[:-4]
W, H = 96, 88
AX, AY = 48, 87  # anchor: bottom centre of the trunk base
rng = random.Random(1171)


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
N1, N2, N3 = noise(W, H, 5, 1), noise(W, H, 3, 2), noise(W, H, 9, 3)

# ---------------------------------------------------------------- wood geometry
# Each wood part is a quadratic curve (p0, p1 control, p2) with a radius from r0 to r2.
# The trunk is short and thick and leans a little left; the main limbs leave it low and run
# out nearly level (an open grown oak's heavy horizontal limbs), dipping, then lifting at
# the tips. "dead" parts are the stag head: bare, weathered paler, no leaves on them.
PARTS = [
    # name, p0, p1, p2, r0, r2, dead
    ("trunk", (47, 88), (46, 72), (45, 54), 10.5, 8.6, False),
    ("limb-l", (41, 59), (24, 63), (5, 52), 6.0, 2.2, False),
    ("limb-r", (51, 57), (66, 59), (90, 44), 5.6, 2.2, False),
    ("limb-ul", (42, 54), (32, 42), (22, 28), 4.6, 2.0, False),
    ("limb-u", (46, 52), (46, 34), (40, 14), 4.8, 2.0, False),
    ("limb-ur", (50, 53), (60, 42), (68, 22), 4.4, 2.0, False),
    ("twig-l", (22, 55), (18, 44), (14, 38), 2.4, 1.2, False),
    ("twig-r", (72, 55), (78, 46), (82, 34), 2.4, 1.2, False),
    ("stag", (62, 34), (66, 18), (64, 2), 3.0, 1.1, True),
    ("stag-b", (65, 16), (70, 12), (74, 7), 1.6, 0.8, True),
]
# Buttress roots: wedges from the trunk's foot out along the ground, lit on their tops.
ROOTS = [((40, 79), (19, 87), 6.0, 1.3), ((55, 78), (79, 86), 6.0, 1.3),
         ((44, 83), (34, 88), 3.6, 1.2), ((53, 83), (62, 88), 3.4, 1.2)]


def curve(p0, p1, p2, n=80):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = (np.array(p, float) for p in (p0, p1, p2))
    pts = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2
    tan = 2 * (1 - t) * (p1 - p0) + 2 * t * (p2 - p1)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    return pts, tan, t[:, 0]


wood = np.zeros((H, W), bool)
dead = np.zeros((H, W), bool)
nx_ = np.zeros((H, W))  # the surface normal across the part (unit), for the light
ny_ = np.zeros((H, W))
across = np.zeros((H, W))  # signed offset across the part, -1 to 1 (fissures run along)
along = np.zeros((H, W))   # distance along the part (fissures wobble with it)
best = np.full((H, W), 1e9)
partid = np.full((H, W), -1)

segs = [(name, *curve(p0, p1, p2), r0, r2, d) for name, p0, p1, p2, r0, r2, d in PARTS]
segs += [(f"root{k}", *curve(a, ((a[0] + b[0]) / 2, a[1] + 2), b), r0, r2, False)
         for k, (a, b, r0, r2) in enumerate(ROOTS)]
for k, (name, pts, tan, t, r0, r2, d) in enumerate(segs):
    r = r0 + (r2 - r0) * t
    if name == "trunk":  # flares at the foot, a waist under the crown
        r = r + 1.5 * np.clip(1 - t * 4, 0, 1) ** 2
    for j in range(len(pts)):
        dx, dy = xx + 0.5 - pts[j, 0], yy + 0.5 - pts[j, 1]
        dist = np.hypot(dx, dy)
        rr = r[j] * (1 + 0.12 * (N2 - 0.5))  # knobbly, not a smooth tube
        inside = (dist < rr) & (dist / rr < best)
        best = np.where(inside, dist / rr, best)
        cross = dx * -tan[j, 1] + dy * tan[j, 0]  # signed across, normal = (-ty, tx)
        across = np.where(inside, cross / rr, across)
        along = np.where(inside, j / len(pts) * np.hypot(*(pts[-1] - pts[0])), along)
        nx_ = np.where(inside, -tan[j, 1] * np.sign(cross + 1e-6), nx_)
        ny_ = np.where(inside, tan[j, 0] * np.sign(cross + 1e-6), ny_)
        partid = np.where(inside, k, partid)
        wood |= inside
        if d:
            dead |= inside
# roots: the bottom row is the ground line
wood[AY + 1:, :] = False

# ---------------------------------------------------------------- bark shading
LX, LY = -0.62, -0.78
wl = np.zeros((H, W))
img = np.zeros((H, W), np.uint8)
names = [s[0] for s in segs]
for y in range(H):
    for x in range(W):
        if not wood[y, x]:
            continue
        a = abs(across[y, x])
        z = np.sqrt(max(0.0, 1 - a * a))
        lam = (nx_[y, x] * LX + ny_[y, x] * LY) * a + 0.55 * z  # a lit round section
        v = 2.4 + 2.2 * lam
        name = names[partid[y, x]]
        if name == "trunk":
            v -= 1.2 * np.clip((66 - y) / 12, 0, 1)  # the crown's shade on the upper trunk
        if name.startswith("root"):
            v += 0.4
        if dead[y, x]:
            v += 1.0  # weathered silver grey wood, paler
        # deep fissures along the part: dark furrows between rounded ridges
        fiss = np.sin(across[y, x] * (7.5 if name == "trunk" else 3.2) * np.pi / 2
                      + 2.2 * N3[y, x] + 0.6 * N1[y, x] * along[y, x] / 9)
        if not dead[y, x] and fiss > 0.62:
            v -= 2.0
        elif not dead[y, x] and fiss > 0.2:
            v -= 0.8
        img[y, x] = c("bark", q(min(5.0, max(1.0, v)), x, y))

# the hollow: a dark oval on the trunk, its lower lip lit, the upper rim in shade
HX, HY = 43, 70
for y in range(H):
    for x in range(W):
        e = ((x + 0.5 - HX) / 3.2) ** 2 + ((y + 0.5 - HY) / 4.6) ** 2
        if e < 1:
            img[y, x] = c("bark", 0)
        elif e < 1.9 and wood[y, x]:
            if y > HY + 1 or x < HX - 2:
                img[y, x] = c("bark", 4 if y > HY else 3)
            else:
                img[y, x] = c("bark", 1)
# a burr: a round knob low on the right flank, lit on its upper left
BX, BY, BR = 54.5, 77.5, 3.3
for y in range(H):
    for x in range(W):
        d = np.hypot(x + 0.5 - BX, y + 0.5 - BY)
        if d < BR:
            lam = ((x + 0.5 - BX) * LX + (y + 0.5 - BY) * LY) / BR
            img[y, x] = c("bark", q(2.6 + 1.8 * lam, x, y))
            wood[y, x] = True
        elif d < BR + 0.9 and wood[y, x]:
            img[y, x] = c("bark", 1)

# moss: the shaded (north) side of the trunk and roots, and the tops of the level limbs
moss = np.zeros((H, W), bool)
for y in range(H):
    for x in range(W):
        if not wood[y, x] or dead[y, x]:
            continue
        name = names[partid[y, x]] if partid[y, x] >= 0 else ""
        m = N1[y, x] * 0.7 + N2[y, x] * 0.5
        if name in ("trunk",) and across[y, x] > 0.35 and y > 60 and m > 0.62:
            moss[y, x] = True
        if name in ("limb-l", "limb-r") and ny_[y, x] < -0.6 and abs(across[y, x]) > 0.45 and m > 0.55:
            moss[y, x] = True
        if name.startswith("root") and ny_[y, x] < -0.3 and m > 0.66:
            moss[y, x] = True
for y, x in zip(*np.nonzero(moss)):
    img[y, x] = c("leaf", 3 if ny_[y, x] < 0 and N2[y, x] > 0.5 else 2)

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Clumps (cx, cy, rx, ry) along the limbs, back to front. Each is a lit dome with a lumpy
# cauliflower rim (small bumps on its upper half); a clump in front casts a shade pocket
# down and right onto the clumps behind it. Holes are the sky gaps where limbs show.
CLUMPS = [
    (44, 14, 18, 9),    # the crown's top, over limb-u, broad and low
    (68, 24, 12, 9),    # upper right, over limb-ur (the stag head pokes out above it)
    (22, 28, 13, 8),    # upper left, over limb-ul
    (13, 37, 7, 5),     # a bridge down to the left end, so it is not a ball on a stick
    (11, 47, 11, 8),    # the left limb's end, low and hanging below the limb
    (86, 42, 10, 8),    # the right limb's end, hanging
    (40, 35, 12, 8),    # middle, in front
    (61, 39, 11, 7),    # right middle, in front
]
HOLES = [(25, 46, 6, 4.5), (73, 47, 6, 4.5), (49, 46, 4, 3), (31, 37, 3.2, 2.4),
         (78, 32, 3.5, 2.6), (55, 29, 2.6, 2.2)]
bumps = []
for (cx, cy, rx, ry) in CLUMPS:
    n = max(5, int((rx + ry) / 3))
    for k in range(n):
        ang = np.pi * (1.1 + 0.8 * k / (n - 1)) + rng.uniform(-0.15, 0.15)  # upper half
        bumps.append((cx + rx * 0.85 * np.cos(ang), cy + ry * 0.85 * np.sin(ang),
                      rng.uniform(3.0, 4.6)))

L3 = np.array([-0.5, -0.72, 0.48])
L3 /= np.linalg.norm(L3)
crown_top, crown_bot = 4, 56
zone = np.full((H, W), -9.0)
owner = np.full((H, W), -1)
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    d2 = u * u + v * v
    rim = 1 + 0.16 * (N2 - 0.5)
    inside = d2 < rim
    for (bx, by, br) in bumps:
        if np.hypot(bx - cx, by - cy) < max(rx, ry) * 1.2:
            inside |= np.hypot(xx + 0.5 - bx, yy + 0.5 - by) < br
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    lam = (u * L3[0] + v * L3[1] + z * L3[2]) / 1.15
    s = 3.0 + 3.2 * lam - 1.2 * (yy - crown_top) / (crown_bot - crown_top)
    zone = np.where(inside, s, zone)
    owner = np.where(inside, k, owner)
mass_in = owner >= 0
for (hx, hy, rx, ry) in HOLES:
    mass_in &= ((xx + 0.5 - hx) / rx) ** 2 + ((yy + 0.5 - hy) / ry) ** 2 > 1 + 0.3 * (N1 - 0.5)
# stag head: no leaves on the dead limb above the crown
mass_in &= ~(dead & (yy < 22))
# cast shade pockets: a pixel just below and right of a clump that sits in front of its own
# clump drops two steps (the pockets between the clumps)
for k in range(len(CLUMPS)):
    front = owner == k
    for dy in range(1, 4):
        for dx in range(0, 3):
            sh = np.zeros_like(front)
            sh[dy:, dx:] = front[:-dy, :W - dx] if dx else front[:-dy, :]
            hit = sh & (owner < k) & mass_in
            zone = np.where(hit, np.minimum(zone, 1.4 if dy < 3 else 2.2), zone)
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            mass[y, x] = c("leaf", q(min(6.0, max(0.0, zone[y, x])), x, y))

# ---------------------------------------------------------------- oak stamps
# Clumpy lobed masses, bigger than the common tree's single leaves: a notched lobed top, a
# lit upper left, the body, a dark lower right lip. Steps are moved as a set by the zone.
L = lambda s: c("leaf", s) if s >= 0 else 0  # noqa: E731
STAMP_TXT = {
    "oak-a": ["-55-5-",
              "554542",
              "544442",
              "244322",
              "-22-2-"],
    "oak-b": ["5-55-",
              "55442",
              "54432",
              "-4322",
              "--2--"],
    "oak-c": ["-5-55--",
              "5545542",
              "5444442",
              "2443432",
              "-243322",
              "--2-22-"],
}
stamps = {}
for name, rows in STAMP_TXT.items():
    st = np.array([[L(int(ch)) if ch != "-" else 0 for ch in r] for r in rows], np.uint8)
    stamps[name] = st

# placements: body fill first, then clumps on a jittered staggered lattice, drawn bottom to
# top as the common tree's leaves, so upper clumps hang over lower ones.
lines = ["# Landmark oak crown (oak-seed.py): body fill, then lobed clumps on a jittered 6 px",
         "# lattice, bottom to top. Use with --mass ../objects/oak-landmark-mass.png.",
         "# Columns: stamp x y [shift] (px stamp --list)."]
for y in range(0, 60, 4):
    for x in range(-2 + (y // 4 % 2) * 3, W, 5):
        lines.append(f"body.png {x} {y}")
for row, y in enumerate(range(56, -4, -4)):
    for x in range(-3 + (row % 2) * 3, W, 6):
        jx, jy = rng.randint(-1, 1), rng.randint(-1, 1)
        name = rng.choice(["oak-a", "oak-a", "oak-b", "oak-c"])
        sh = rng.choice([0, 0, 0, -1, 1])
        lines.append(f"{name}.png {x + jx} {y + jy} {sh}")

crown = np.zeros((H, W), np.uint8)
cache = {}
for p, x, y, shift in px.placement_lines(lines, STAMPS, "oak-landmark.list"):
    nm = os.path.basename(p)[:-4]
    st = stamps[nm] if nm in stamps else cache.setdefault(p, px.read_indexed(p))
    m = px.mass_shift(mass, st, x, y)
    if m is None:
        continue
    px.paste(crown, px.zoned(st, shift, m), x, y)
# keep the crown to the mass grown by a pixel (lobes may spill one pixel, not more)
grow = mass_in.copy()
grow[1:] |= mass_in[:-1]
grow[:-1] |= mass_in[1:]
grow[:, 1:] |= mass_in[:, :-1]
grow[:, :-1] |= mass_in[:, 1:]
crown[~grow] = 0

out = wood_layer.copy()
out[crown > 0] = crown[crown > 0]
# the trunk's base and the roots stay in front of any low leaves
out[(yy > 60) & wood] = wood_layer[(yy > 60) & wood]
# a few limb pieces over the crown's lower edge, so the limbs read as holding it
for name in ("limb-l", "limb-r"):
    k = names.index(name)
    sel = (partid == k) & wood & (yy > 0)
    pts = segs[k][1]
    x_tip = pts[-1, 0]
    span = (np.abs(xx + 0.5 - x_tip) > 10) & (np.abs(xx - 46) > 6)
    show = sel & span & (N3 > 0.55)
    out[show] = wood_layer[show]

# outline: every edge pixel touching transparency to its ramp's step 0
pad = np.pad(out, 1)
edge = np.zeros_like(out, bool)
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    edge |= pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] == 0
for y, x in zip(*np.nonzero(edge & (out > 0))):
    out[y, x] = I[(px.RAMP_OF[out[y, x]], 0)]
# the outline of the mass map is the crown's silhouette too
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
    with open(os.path.join(STAMPS, "oak-landmark.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood layers")

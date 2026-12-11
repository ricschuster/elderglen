# Orange tree seed, grown stage (Package FT4, note 115, 2026-12-11): the structure pass of the
# grown orange, the fourth of the six fruit trees finished to the stage of the version 10
# growable oak (objects/oak.png), by the apple's, apricot's and cherry's method
# (plants/apple-seed.py, plants/cherry-seed.py). Writes plants/orange.png (48 by 80, anchor
# bottom centre of the trunk base (24, 79), a one tile base; the dark green crown, spring on
# `home`, also the fruit view) with its working layers plants/orange-mass.png and
# plants/orange-wood.png; the summer picture plants/orange-summer.png (the same crown with
# white star blossom, the orange flowers in its fruit season) and the fall picture
# plants/orange-fall.png (pale yellowing), each with its own -mass and -wood layers; the leaf
# placements stamps/orange.list (the apple's small leaf tufts, reused); and the fruit
# plants/fruit-on-orange.png (6 by 7, drawn at FRUIT_SPOTS).
# Run once from the repo root: python3 art-source/plants/orange-seed.py
# Frozen after FT4b (note 115, Package FT4b): the shape pass reshaped the crown, limbs, bark
# and outline of orange.png, orange-summer.png and orange-fall.png, which are now the source;
# do not rerun this over them (--out for a trial only).
# It refuses to write over plants/orange.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere (layers and fruit beside
# it).
#
# The orange is round and dark (PT1b): three masses in a ball (top, left, right) and a low
# front lobe, on a long trunk forking into three limbs. FT3's lesson: the crown starts round
# and lobed, the union of clumps with bumps all round their rims, so no straight runs, and an
# uneven underside (the left hangs lowest, a notch where the limbs enter). It is not read off
# the PT1b grid (whose right side runs straight); the PT1b ball is the guide for its size.
# The trunk has its own character: it bows left low down and comes back right, smooth grey
# brown bark with a few short fissures and a knot, an asymmetric fork (the right limb parts
# low, the centre and left limbs higher), three dark notched toes with a long one right
# behind. The leaves are the apple's small tufts (an orange's leaves are glossy and dense),
# written on the darker end of FT1f's warm greens so the crown reads darker than the apple.
# Light from the upper left.
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
STAMPS = os.path.join(A, "stamps")
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
FORCE = "--force" in sys.argv
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(HERE, "orange.png")
BASE = OUT[:-4]
W, H = 48, 80
AX, AY = 24, 79  # anchor: bottom centre of the trunk base
rng = random.Random(1311)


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
N1, N2, N3 = noise(W, H, 4, 51), noise(W, H, 3, 52), noise(W, H, 7, 53)
CROWN_BOT = 46  # the lowest crown row (the left mass's hanging lobe)

# ---------------------------------------------------------------- crown clumps
# (cx, cy, rx, ry), back to front: the top mass (three clumps), the right mass (three), the
# left mass (three), the low front lobe (two). A ball about 40 wide from y 2 to 42.
CLUMPS = [
    (20, 9, 8, 6.5),     # 0 top mass, left dome (the highest)
    (29, 9, 7, 6),       # 1 top mass, right dome
    (24, 15, 10, 5),     # 2 top mass, underside
    (35, 20, 7, 6),      # 3 right mass, upper
    (38, 28, 6.5, 6.5),  # 4 right mass, outer
    (33, 31, 6.5, 4.5),  # 5 right mass, low (stops higher than the left)
    (12, 21, 7.5, 6),    # 6 left mass, upper
    (9, 29, 6.5, 7),     # 7 left mass, outer
    (13, 37, 7, 5.5),    # 8 left mass, low (hangs lowest)
    (24, 27, 7, 6),      # 9 low front lobe, upper
    (22, 35, 6, 4.5),    # 10 low front lobe, under (the limbs enter beside it)
]
MASS_OF = [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3]  # top, right, left, front
bumps = []
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    n = max(6, int((rx + ry) / 1.6))
    for j in range(n):
        ang = 2 * np.pi * j / n + rng.uniform(-0.25, 0.25)
        bumps.append((k, cx + rx * 0.92 * np.cos(ang), cy + ry * 0.92 * np.sin(ang),
                      rng.uniform(1.5, 2.6)))
# PT1b's ball scaled to the apple's crown size (the first draft read as a lollipop on a stick)
CLUMPS = [(24 + (cx - 24) * 1.08, 2 + (cy - 2) * 1.12 + 1, rx * 1.08, ry * 1.1)
          for cx, cy, rx, ry in CLUMPS]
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
            inside |= np.hypot(xx + 0.5 - bx, yy + 0.5 - by) < br
    owner = np.where(inside, k, owner)
    mass_in |= inside
# no holes of sky inside the ball (a hole read as a hole at 1x on the cherry)
pad = np.pad(~mass_in, 1, constant_values=True)
from collections import deque  # noqa: E402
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
mass_in |= ~sky[1:-1, 1:-1]
owner = np.where(mass_in & (owner < 0), nearest, owner)

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. A long trunk that bows
# left low down and comes back right (the apple leans right, the apricot left, the cherry
# bows right); an asymmetric fork: the right limb parts low (y 58), the centre leader and the
# left limb higher (y 53); a twig off the left limb into the left mass.
PARTS = [
    ("trunk", (24, 80), (19, 67), (24, 52), 4.4, 3.4),
    ("limb-r", (25, 58), (34, 53), (36, 34), 2.3, 1.0),
    ("leader", (24, 53), (26, 42), (23, 22), 2.4, 1.0),
    ("limb-l", (23, 53), (15, 51), (12, 34), 2.2, 1.0),
    ("limb-lt", (14, 46), (9, 43), (8, 36), 1.3, 0.8),
]
# three toes: a long one to the right behind, a short left, a front stub, notched between
ROOTS = [((27, 75), (35, 80), 2.6, 1.0), ((20, 76), (15, 80), 2.3, 1.0),
         ((24, 78), (23, 80), 1.9, 1.1)]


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
    if name == "trunk":  # flares at the foot, a swell at the fork
        r = r + 1.5 * np.clip(1 - t * 5, 0, 1) ** 2 + 0.8 * np.clip(t * 6 - 5, 0, 1)
    for j in range(len(pts)):
        dx, dy = xx + 0.5 - pts[j, 0], yy + 0.5 - pts[j, 1]
        dist = np.hypot(dx, dy)
        rr = r[j] * (1 + 0.08 * (N2 - 0.5))
        inside = (dist < rr) & (dist / rr < best)
        best = np.where(inside, dist / rr, best)
        cross = dx * -tan[j, 1] + dy * tan[j, 0]
        across = np.where(inside, cross / rr, across)
        nx_ = np.where(inside, -tan[j, 1] * np.sign(cross + 1e-6), nx_)
        ny_ = np.where(inside, tan[j, 0] * np.sign(cross + 1e-6), ny_)
        partid = np.where(inside, k, partid)
        wood |= inside
wood[AY + 1:, :] = False
# notches between the toes: a pixel of ground cut into the flare's foot
for nx in (19, 29):
    wood[78:80, nx] = False

# ---------------------------------------------------------------- bark shading
# An orange's bark: smooth grey brown, a few short vertical fissures, a knot on the left of
# the bow; lit on its upper left; the toes darker than the trunk.
LX, LY = -0.62, -0.78
KNOT = (21, 64)
img = np.zeros((H, W), np.uint8)
names = [s[0] for s in segs]
for y in range(H):
    for x in range(W):
        if not wood[y, x]:
            continue
        a = abs(across[y, x])
        z = np.sqrt(max(0.0, 1 - a * a))
        lam = (nx_[y, x] * LX + ny_[y, x] * LY) * a + 0.55 * z
        v = 2.2 + 2.2 * lam
        name = names[partid[y, x]]
        if name == "trunk":
            v -= 1.1 * np.clip((56 - y) / 8, 0, 1)  # the crown's shade on top
            # short fissures: a dark stroke two to four rows long, here and there
            if 0.15 < a < 0.7 and h2(x, y // 4, 7) > 0.8 and (y % 4) != 3:
                v -= 1.6
            d = np.hypot(x + 0.5 - KNOT[0], y + 0.5 - KNOT[1])
            if d < 1.2:
                v = 0.6
            elif d < 2.0:
                v += 0.9
        elif name.startswith("root"):
            v -= 0.6 + 0.6 * np.clip((y - 76) / 3, 0, 1)
        elif a > 0.7:
            v -= 0.4
        img[y, x] = c("bark", q(min(5.0, max(0.6, v)), x, y))

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Each clump a lit dome with a darker underside, the whole ball shading down; cast shade
# under the clumps in front; the masses' seams as dark pockets so the three masses part.
L3 = np.array([-0.5, -0.72, 0.48])
L3 /= np.linalg.norm(L3)
zone = np.full((H, W), -9.0)
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    d2 = u * u + v * v
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    lam = (np.clip(u, -1, 1) * L3[0] + np.clip(v, -1, 1) * L3[1] + z * L3[2]) / 1.15
    s = 2.0 + 3.8 * lam - 1.0 * (yy - 2) / (CROWN_BOT - 2)
    if k == 2:
        s = s - 0.4  # the top mass's underside
    if MASS_OF[k] == 1:
        s = s - 0.3  # the right mass, away from the light
    if MASS_OF[k] == 3:
        s = s + 0.3  # the front lobe catches the light over the dark core
    zone = np.where(owner == k, s, zone)
for k in range(len(CLUMPS)):
    front = owner == k
    for dy in range(1, 5):
        for dx in range(0, 3):
            sh = np.zeros_like(front)
            sh[dy:, dx:] = front[:-dy, :W - dx] if dx else front[:-dy, :]
            hit = sh & (owner >= 0) & (owner < k) & mass_in
            dark = (1.0 if dy < 3 else 1.8) + 0.6 * (N1 - 0.5)
            zone = np.where(hit, np.minimum(zone, dark), zone)
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            v = zone[y, x] + 0.4 * (N2[y, x] - 0.5)
            mass[y, x] = c("leaf", int(round(min(6.0, max(1.0, v)))))

# ---------------------------------------------------------------- the apple's leaf tufts
# The apple's stamps (stamps/apple-a.png, -b, -c, plants/apple-seed.py), reused: an orange's
# leaves are small, glossy and dense. Steps relative to the mass zone (3 keeps it).
STAMP_TXT = {
    "apple-a": ["-45--", "4553-", "45432", "-3322", "--22-"],
    "apple-b": ["-4--4--", "4552453", "4431432", "-332322", "--2--2-"],
    "apple-c": ["-4-", "453", "322", "-2-"],
}
REL = {name: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows_]
       for name, rows_ in STAMP_TXT.items()}
lines = ["# Orange crown (plants/orange-seed.py): the apple's small leaf tufts (apple-a, apple-b,",
         "# apple-c) on a jittered 5 by 3 px lattice, bottom to top, as steps relative to the",
         "# mass zone (3 = the zone) over ../plants/orange-mass.png. Columns: stamp x y [shift]."]
for row, y in enumerate(range(CROWN_BOT - 1, -3, -3)):
    for x in range(-2 + (row % 2) * 2, W, 5):
        jx, jy = rng.randint(-1, 1), rng.randint(-1, 1)
        name = rng.choice(["apple-a", "apple-a", "apple-b", "apple-b", "apple-c"])
        lines.append(f"{name}.png {x + jx} {y + jy} 0")
off = np.zeros((H, W), int)
for p, x, y, _ in px.placement_lines(lines, STAMPS, "orange.list"):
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
# the limbs over the crown's lowest rows, so they read as holding it
below = np.zeros((H, W), bool)
for d in (1, 2, 3):
    below |= np.roll(~mass_in, -d, 0)
limbs = np.isin(partid, [names.index(n) for n in names if n.startswith(("limb", "leader"))])
show = limbs & wood & mass_in & below & (N3 > 0.25)
out[show] = wood_layer[show]
out[(yy > CROWN_BOT) & wood & ~mass_in] = wood_layer[(yy > CROWN_BOT) & wood & ~mass_in]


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
# FT1f's warm greens moved a step darker (the orange is round and dark, PT1b): the outline and
# gaps on the near black olive, the leaves on the dark end of turf with meadow 1 in the middle,
# the lit tips `turf` 4 at most. Spring is this picture on `home`; the fruit view uses it too.
DARK = {0: ("olive", 0), 1: ("olive", 0), 2: ("turf", 1), 3: ("turf", 2), 4: ("meadow", 1),
        5: ("turf", 3), 6: ("turf", 4)}
# the fall: pale yellowing, the shade still dark green, the lit leaves pale gold
FALL = {0: ("olive", 0), 1: ("olive", 0), 2: ("turf", 2), 3: ("turf", 3), 4: ("gold", 2),
        5: ("gold", 3), 6: ("gold", 4)}


def remap(a, m):
    b = a.copy()
    for s, rs in m.items():
        b[a == c("leaf", s)] = I[rs]
    return b


green = remap(out, DARK)
fall = remap(out, FALL)

# ---------------------------------------------------------------- summer: white blossom
# The orange flowers in its fruit season (PT1b): small white star flowers (a plus of petals
# round a yellow eye) in clumps, several to a mass, denser and brighter on the lit upper left;
# the green and olive show between the clumps. Petals `linen` 4 lit, `linen` 3 shaded, the
# eye `bloom` 2 (lit) or `gold` 2 (shade). Never on the outline, so the dark edge stays.
BLOOM_CLUMPS = [  # (cx, cy, radius, flowers)
    (17, 7, 3.5, 5), (28, 6, 3.0, 3), (10, 19, 3.5, 4), (23, 13, 2.5, 2), (34, 17, 3.0, 3),
    (7, 28, 3.0, 3), (20, 25, 3.0, 4), (38, 26, 2.5, 2), (13, 34, 3.0, 3), (30, 31, 2.5, 2),
]
BLOOM_CLUMPS = [(24 + (cx - 24) * 1.08, 2 + (cy - 2) * 1.12 + 1, r, n)  # as CLUMPS
                for cx, cy, r, n in BLOOM_CLUMPS]
summer = green.copy()
brng = random.Random(1312)
used = np.zeros((H, W), bool)
for cx, cy, rad, n in BLOOM_CLUMPS:
    placed, tries = 0, 0
    while placed < n and tries < 60:
        tries += 1
        a_ = brng.uniform(0, 2 * np.pi)
        r_ = rad * np.sqrt(brng.random())
        fx, fy = int(round(cx + r_ * np.cos(a_))), int(round(cy + r_ * np.sin(a_)))
        cells = [(fx, fy), (fx, fy - 1), (fx - 1, fy), (fx + 1, fy), (fx, fy + 1)]
        if not all(0 <= u < W and 0 <= v < H and leafstep[v, u] >= 1 for u, v in cells):
            continue
        if any(used[v, u] for u, v in cells):
            continue
        s = zone[fy, fx]
        lit = s >= 3.0
        for (u, v), petal in zip(cells[1:], ("lit", "lit", "shade", "shade")):
            tone = ("linen", 4) if (lit and petal == "lit") else ("linen", 3)
            summer[v, u] = I[tone]
        summer[fy, fx] = I[("bloom", 2) if lit else ("gold", 2)]
        for u, v in cells:
            used[v, u] = True
        # a dark pixel under the right petal, so neighbouring flowers part
        if leafstep[fy + 1, fx + 1] >= 1 and not used[fy + 1, fx + 1]:
            summer[fy + 1, fx + 1] = I[("olive", 0)]
        placed += 1

# ---------------------------------------------------------------- the fruit
# One orange, 6 by 7 (top left at each FRUIT_SPOTS spot): a round fruit on the `amber` ramp,
# outline a0, body a3, shade a2, a lit a4 fleck, a bark stem and a two pixel dark leaf.
FRUIT_KEY = {"O": ("amber", 0), "d": ("amber", 2), "m": ("amber", 3), "h": ("amber", 4),
             "q": ("bark", 0), "e": ("olive", 0), "g": ("turf", 3)}
FRUIT = ["..q.ee",
         "..qge.",
         ".OqOO.",
         "OhmmmO",
         "OmmmdO",
         "OmmddO",
         ".OOOO."]
fruit = np.array([[I[FRUIT_KEY[ch]] if ch != "." else 0 for ch in r] for r in FRUIT], np.uint8)
FRUIT_SPOTS = [(16, 9), (33, 22), (10, 26)]  # on lit lumps of the top, right and left masses

if os.path.exists(OUT) and not FORCE and "--out" not in sys.argv:
    raise SystemExit(f"{OUT} exists; frozen after FT4b: the PNG is the source since the "
                     "FT4b shape pass (--force would undo it; --out for a trial)")
px.write_indexed(green, OUT)
px.write_indexed(remap(mass, DARK), BASE + "-mass.png")
px.write_indexed(wood_layer, BASE + "-wood.png")
px.write_indexed(summer, BASE + "-summer.png")
px.write_indexed(remap(mass, DARK), BASE + "-summer-mass.png")
px.write_indexed(wood_layer, BASE + "-summer-wood.png")
px.write_indexed(fall, BASE + "-fall.png")
px.write_indexed(remap(mass, FALL), BASE + "-fall-mass.png")
px.write_indexed(wood_layer, BASE + "-fall-wood.png")
px.write_indexed(fruit, os.path.join(os.path.dirname(OUT), "fruit-on-orange.png"))
if "--out" not in sys.argv:
    with open(os.path.join(STAMPS, "orange.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood, -summer, -fall layers")

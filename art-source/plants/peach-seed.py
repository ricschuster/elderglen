# Peach tree seed, grown stage (Package FT5, note 115, 2026-12-11): the structure pass of the
# grown peach, the fifth of the six fruit trees finished to the stage of the version 10
# growable oak (objects/oak.png), by the orange's method (plants/orange-seed.py) with FT3's and
# FT4's lessons applied from the start. Writes plants/peach.png (48 by 80, anchor bottom
# centre of the trunk base (24, 79), a one tile base; the light green crown, spring on `home`
# and summer on `home-summer`, also the fruit view) with its working layers
# plants/peach-mass.png and plants/peach-wood.png; the fall picture plants/peach-fall.png (red)
# with its own -mass and -wood layers; the drooping leaf stamps stamps/peach-d.png, -dl, -dr
# and -s and their placements stamps/peach.list; and the fruit plants/fruit-on-peach.png
# (6 by 6, drawn at FRUIT_SPOTS).
# Run once from the repo root: python3 art-source/plants/peach-seed.py
# Frozen after FT5b (note 115, Package FT5b): the shape pass recut the crown (new clumps
# leaning in diagonal masses), the outline, the colour maps, the strands and the gum knob of
# peach.png and peach-fall.png, which are now the source; do not rerun this over them (--out
# for a trial only).
# FT5d (note 115, 2026-12-11): peach.png and peach-fall.png (and their -mass, -wood layers)
# are now FT5d's low, wide, spreading crown on a short vase trunk, at mass level; this seed's
# tall narrow crown and its stamps/peach.list no longer match them.
# It refuses to write over plants/peach.png (the PNG is the source once a later pass edits it)
# unless --force; with --out <path> it writes a trial elsewhere (layers and fruit beside it).
#
# The peach is tall and narrow (PT1b, about 34 wide), leaning right, with hanging strands:
# four masses (top, right, left and a low front mass), each the union of clumps with bumps all
# round their rims (no straight runs), narrow strands hanging from the lower rims so the
# underside is a fringe, sky holes filled, the masses parted by a dark seam on the far side
# only (FT4b). The crown comes low over short limbs (no lollipop). The trunk has its own
# character: it rises straight from the foot and turns right at an elbow (y 68), so the crown
# leans right (apple leans right all along, apricot left, cherry bows right, orange bows left
# low); a low asymmetric fork into a thick right limb, a thinner left limb and a short leader;
# dark red brown bark in small scaly plates, a gum knob at the elbow; three dark toes notched
# between, the long one to the left front. The leaves are long, narrow and drooping (a peach
# leaf hangs), on the light end of FT1f's warm greens. Light from the upper left.
import os
import random
import sys
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
STAMPS = os.path.join(A, "stamps")
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
FORCE = "--force" in sys.argv
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(HERE, "peach.png")
BASE = OUT[:-4]
W, H = 48, 80
AX, AY = 24, 79  # anchor: bottom centre of the trunk base
rng = random.Random(1511)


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
N1, N2, N3 = noise(W, H, 4, 61), noise(W, H, 3, 62), noise(W, H, 7, 63)
CROWN_BOT = 56  # the lowest crown row (a strand of the low mass's left lobe)

# ---------------------------------------------------------------- crown clumps
# (cx, cy, rx, ry), back to front: the top mass (three clumps, set right: the lean), the right
# mass (three), the left mass (three), the low front mass (three, over the limbs). About 35
# wide from y 2 to 50, the strands below.
CLUMPS = [
    (28, 9.5, 7.5, 6),   # 0 top mass, left dome (the highest)
    (35, 11, 6, 5.5),    # 1 top mass, right dome
    (24, 15, 6.5, 5),    # 2 top mass, underside left
    (35, 21, 6.5, 6),    # 3 right mass, upper
    (38, 29, 5.5, 6.5),  # 4 right mass, outer
    (31, 33, 6, 5),      # 5 right mass, low
    (26, 26, 5.5, 6),    # 6 right mass, inner (fills the core between the masses)
    (17, 22, 6.5, 6),    # 7 left mass, upper
    (12, 31, 5, 6.5),    # 8 left mass, outer
    (18, 36, 6.5, 5),    # 9 left mass, low
    (24, 45, 7.5, 6.5),  # 10 low mass, middle (its top lumps up into the masses)
    (34, 44, 6.5, 5),    # 11 low mass, right lobe (stops higher)
    (15, 48, 5.5, 4.5),  # 12 low mass, left lobe (hangs lowest)
]
MASS_OF = [0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 3, 3, 3]  # top, right, left, low front
bumps = []  # (clump, cx, cy, rx, ry): round bumps on the rims, hanging strands underneath
for k, (cx, cy, rx, ry) in enumerate(CLUMPS):
    n = max(7, int((rx + ry) / 1.5))
    for j in range(n):
        ang = 2 * np.pi * j / n + rng.uniform(-0.25, 0.25)
        bx, by = cx + rx * 0.92 * np.cos(ang), cy + ry * 0.92 * np.sin(ang)
        if np.sin(ang) > 0.35:  # the lower rim: a narrow strand hanging down
            bumps.append((k, bx + rng.uniform(-0.5, 0.5), by + rng.uniform(1.0, 2.2),
                          rng.uniform(0.9, 1.3), rng.uniform(2.0, 3.2)))
        else:
            r = rng.uniform(1.5, 2.5)
            bumps.append((k, bx, by, r, r))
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
    for (kb, bx, by, brx, bry) in bumps:
        if kb == k:
            inside |= ((xx + 0.5 - bx) / brx) ** 2 + ((yy + 0.5 - by) / bry) ** 2 < 1
    owner = np.where(inside, k, owner)
    mass_in |= inside
# no holes of sky inside the crown (a hole read as a hole at 1x on the cherry)
pad = np.pad(~mass_in, 1, constant_values=True)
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
mof = np.where(owner >= 0, np.array(MASS_OF)[np.maximum(owner, 0)], -1)

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. The trunk rises straight
# and turns right at an elbow (y 68): the lean. A low asymmetric fork: the thick right limb
# parts at y 61, the left limb and a short leader at y 59.
PARTS = [
    ("trunk", (24, 80), (23, 72), (25, 68), 4.4, 3.8),
    ("trunk-up", (25, 68), (28, 65), (28, 59), 3.8, 3.3),
    ("limb-r", (29, 61), (34, 57), (35, 45), 2.8, 1.5),
    ("leader", (28, 59), (28, 53), (27, 46), 2.2, 1.2),
    ("limb-l", (27, 59), (21, 56), (17, 46), 2.5, 1.4),
]
# three toes: a long one to the left front, a short right, a front stub, notched between
ROOTS = [((21, 75), (14, 80), 2.6, 1.0), ((27, 76), (32, 80), 2.3, 1.0),
         ((24, 78), (25, 80), 1.9, 1.1)]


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
    if name == "trunk":  # flares at the foot
        r = r + 1.5 * np.clip(1 - t * 4, 0, 1) ** 2
    if name == "trunk-up":  # a swell at the fork
        r = r + 0.8 * np.clip(t * 5 - 4, 0, 1)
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
for nx in (20, 28):
    wood[78:80, nx] = False

# ---------------------------------------------------------------- bark shading
# A peach's bark: dark red brown, in small scaly plates (short horizontal cracks in a brick
# pattern, each with a lit lip above), a round gum knob on the right of the elbow; lit on its
# upper left; the toes darker than the trunk.
LX, LY = -0.62, -0.78
KNOB = (28, 67)
img = np.zeros((H, W), np.uint8)
names = [s[0] for s in segs]
for y in range(H):
    for x in range(W):
        if not wood[y, x]:
            continue
        a = abs(across[y, x])
        z = np.sqrt(max(0.0, 1 - a * a))
        lam = (nx_[y, x] * LX + ny_[y, x] * LY) * a + 0.55 * z
        v = 1.9 + 2.1 * lam
        name = names[partid[y, x]]
        if name.startswith("trunk"):
            v -= 1.1 * np.clip((60 - y) / 6, 0, 1)  # the crown's shade on top
            # scaly plates: a crack every four rows, three pixels long, offset by row
            if y < 77 and y % 4 == 0 and (x + 2 * (y // 4)) % 5 < 3 and a < 0.8:
                v -= 1.5
            elif y < 77 and (y + 1) % 4 == 0 and (x + 2 * ((y + 1) // 4)) % 5 < 3 and a < 0.8:
                v += 0.6  # the plate's lit lip above the crack
            d = np.hypot(x + 0.5 - KNOB[0] - 0.5, y + 0.5 - KNOB[1])
            if d < 1.6:
                v = 3.6 if (x < KNOB[0] + 1 and y < KNOB[1]) else 2.0
        elif name.startswith("root"):
            v -= 0.7 + 0.6 * np.clip((y - 76) / 3, 0, 1)
        elif a > 0.7:
            v -= 0.4
        img[y, x] = c("bark", q(min(5.0, max(0.6, v)), x, y))

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# Each mass shaded as one dome and by its clumps (half and half, FT4b), the whole crown
# shading down a little (a light tree); a dark seam on the far side only where a mass meets
# one in front of it; cast shade only across masses.
L3 = np.array([-0.5, -0.72, 0.48])
L3 /= np.linalg.norm(L3)


def dome(cx, cy, rx, ry):
    u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    return (np.clip(u, -1, 1) * L3[0] + np.clip(v, -1, 1) * L3[1] + z * L3[2]) / 1.15


MASS_DOME = []
for m in range(4):
    ks = [k for k in range(len(CLUMPS)) if MASS_OF[k] == m]
    x0 = min(CLUMPS[k][0] - CLUMPS[k][2] for k in ks)
    x1 = max(CLUMPS[k][0] + CLUMPS[k][2] for k in ks)
    y0 = min(CLUMPS[k][1] - CLUMPS[k][3] for k in ks)
    y1 = max(CLUMPS[k][1] + CLUMPS[k][3] for k in ks)
    MASS_DOME.append(dome((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 1, (y1 - y0) / 2 + 2))
zone = np.full((H, W), -9.0)
for k, cl in enumerate(CLUMPS):
    lam = 0.5 * dome(*cl) + 0.5 * MASS_DOME[MASS_OF[k]]
    lam = np.where(lam < 0, 0.65 * lam, lam)  # undersides shade, not black shelves
    s = 3.0 + 3.6 * lam - 0.8 * (yy - 2) / (CROWN_BOT - 2)
    if MASS_OF[k] == 1:
        s = s - 0.3  # the right mass, away from the light
    if MASS_OF[k] == 3:
        s = s + 0.3  # the low mass catches the light over the dark core
    zone = np.where(owner == k, s, zone)
# the far side seam: pixels of a mass within 1.5 px of a mass in front of it
for m in range(3):
    front = mass_in & (mof > m)
    near = np.zeros((H, W), bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == dy == 0:
                continue
            near |= np.roll(np.roll(front, dy, 0), dx, 1)
    hit = (mof == m) & near
    zone = np.where(hit, np.minimum(zone, 1.8 + 0.6 * N1), zone)
# cast shade down and right from a mass onto the masses behind
for m in range(1, 4):
    front = mof == m
    for dy in range(1, 4):
        for dx in range(0, 3):
            sh = np.zeros_like(front)
            sh[dy:, dx:] = front[:-dy, :W - dx] if dx else front[:-dy, :]
            hit = sh & (mof >= 0) & (mof < m)
            zone = np.where(hit, np.minimum(zone, 2.0 if dy < 3 else 2.6), zone)
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            v = zone[y, x] + 0.4 * (N2[y, x] - 0.5)
            mass[y, x] = c("leaf", int(round(min(6.0, max(1.0, v)))))

# ---------------------------------------------------------------- drooping leaf stamps
# A peach leaf is long, narrow and hangs: each stamp one strand leaf 2 px wide and 5 to 6
# long, lit on its upper or left edge, a dark lower side. Written as `leaf` steps (5 the lit
# edge, 4 the body, 2 the dark side; "-" empty) to stamps/peach-*.png, read here as steps
# relative to the mass zone (step - 3). For the hand leaf package (FT5c) the same shapes are
# the peach's library: 5 = h, 4 = m, 2 = o.
STAMP_TXT = {
    "peach-d": ["5-", "54", "42", "42", "42", "-2"],  # hanging straight down
    "peach-dr": ["55--", "-44-", "-42-", "--42", "--42", "---2"],  # out right, then down
    "peach-dl": ["--55", "-44-", "-24-", "24--", "24--", "2---"],  # out left, then down
    "peach-s": ["5-", "44", "42", "-2"],  # a short one, a filler
}
REL = {name: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows_]
       for name, rows_ in STAMP_TXT.items()}
lines = ["# Peach crown (plants/peach-seed.py): long drooping strand leaves (peach-d, peach-dl,",
         "# peach-dr, peach-s) on a jittered 4 by 3 px lattice, top to bottom so the lower leaves",
         "# hang over the upper, as steps relative to the mass zone (3 = the zone) over",
         "# ../plants/peach-mass.png. Columns: stamp x y [shift]."]
for row, y in enumerate(range(-1, CROWN_BOT, 3)):
    for x in range(-1 + (row % 2) * 2, W, 4):
        jx, jy = rng.randint(-1, 1), rng.randint(-1, 1)
        if not mass_in[min(H - 1, max(0, y + 2)), min(W - 1, max(0, x + 1))]:
            continue
        mid = 26 - 0.12 * (y - 25)  # the crown's middle at this height (it leans right)
        if x + 1 < mid - 5:
            name = rng.choice(["peach-dl", "peach-dl", "peach-d", "peach-s"])
        elif x + 1 > mid + 5:
            name = rng.choice(["peach-dr", "peach-dr", "peach-d", "peach-s"])
        else:
            name = rng.choice(["peach-d", "peach-d", "peach-dl", "peach-dr", "peach-s"])
        lines.append(f"{name}.png {x + jx} {y + jy} 0")
off = np.full((H, W), -1)  # between the strands the zone drops a step: the dark gaps
for p, x, y, _ in px.placement_lines(lines, STAMPS, "peach.list"):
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
for d in (1, 2):
    below |= np.roll(~mass_in, -d, 0)
limbs = np.isin(partid, [names.index(n) for n in names if n.startswith(("limb", "leader"))])
show = limbs & wood & mass_in & below & (N3 > 0.45) & (yy > 44)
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

# ---------------------------------------------------------------- the colours
# FT1f's warm set as it is (WARM in leaves_hand.py), lighter than the apple by its zones
# (PT1b: the peach is the light green one): the mass zones sit about half a step higher and
# the pockets are shallower, so more leaves land on `turf` 4 and 5 (a first draft one ramp
# step up read lime). Spring is this picture on `home`, summer on
# `home-summer` (no blossom: the rulings give blossom to the cherry and the orange only).
LIGHT = {0: ("olive", 0), 1: ("olive", 0), 2: ("turf", 2), 3: ("meadow", 1), 4: ("turf", 3),
         5: ("turf", 4), 6: ("turf", 5)}
# the fall: red (PT1b), brighter and warmer than the cherry's deep red
FALL = {0: ("olive", 0), 1: ("olive", 0), 2: ("cloth", 1), 3: ("cloth", 2), 4: ("cloth", 3),
        5: ("fruit", 3), 6: ("cloth", 4)}


def remap(a, m):
    b = a.copy()
    for s, rs in m.items():
        b[a == c("leaf", s)] = I[rs]
    return b


green = remap(out, LIGHT)
fall = remap(out, FALL)

# ---------------------------------------------------------------- the fruit
# One peach, 6 by 6 (top left at each FRUIT_SPOTS spot, PT1: rosy, a crease and a leaf):
# the `fruit` ramp, outline f1, body f4 on the lit upper left, the rosy blush f3 on the lower
# right, the crease f2 down from the stem, a bark stem and a two pixel leaf.
FRUIT_KEY = {"O": ("fruit", 1), "c": ("fruit", 2), "d": ("fruit", 3), "m": ("fruit", 4),
             "q": ("bark", 1), "e": ("olive", 0), "g": ("turf", 4)}
FRUIT = ["...qge",
         ".OOqO.",
         "OmmcmO",
         "OmmcdO",
         "OmddcO",
         ".OOOO."]
fruit = np.array([[I[FRUIT_KEY[ch]] if ch != "." else 0 for ch in r] for r in FRUIT], np.uint8)
FRUIT_SPOTS = [(24, 7), (11, 25), (30, 38)]  # on lit lumps of the top, left and low masses

if __name__ == "__main__" and "--check" in sys.argv:
    for x, y in FRUIT_SPOTS:
        print("spot", (x, y), "zone", round(float(zone[y + 3, x + 3]), 1))
    raise SystemExit
if os.path.exists(OUT) and not FORCE and "--out" not in sys.argv:
    raise SystemExit(f"{OUT} exists; frozen after FT5b: the PNG is the source since the "
                     "FT5b shape pass (--force would undo it; --out for a trial)")
px.write_indexed(green, OUT)
px.write_indexed(remap(mass, LIGHT), BASE + "-mass.png")
px.write_indexed(wood_layer, BASE + "-wood.png")
px.write_indexed(fall, BASE + "-fall.png")
px.write_indexed(remap(mass, FALL), BASE + "-fall-mass.png")
px.write_indexed(wood_layer, BASE + "-fall-wood.png")
px.write_indexed(fruit, os.path.join(os.path.dirname(OUT), "fruit-on-peach.png"))
if "--out" not in sys.argv:
    for name, rows_ in STAMP_TXT.items():
        st = np.array([[c("leaf", int(ch)) if ch != "-" else 0 for ch in r] for r in rows_],
                      np.uint8)
        px.write_indexed(st, os.path.join(STAMPS, f"{name}.png"))
    with open(os.path.join(STAMPS, "peach.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood, -fall layers")

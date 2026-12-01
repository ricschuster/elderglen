# Growable birch seed, grown stage (style target v10, note 117 "Next" item 3): the structure
# pass of the home valley's growable birch, a normal map tree. Writes objects/birch.png (36
# by 80, anchor bottom centre of the trunk base (18, 79), a one tile base) with its working
# layers objects/birch-mass.png (the crown's mass map, its outline the crown's silhouette)
# and objects/birch-wood.png (stems, limbs), the leaf dab stamps stamps/birch-a.png,
# birch-b.png, birch-c.png and the placements in stamps/birch.list.
# Run once from the repo root: python3 art-source/objects/legacy/birch-seed.py
# It refuses to write over objects/birch.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere (layers beside it).
#
# Method as the growable oak, beech and ash (objects/legacy/ash-seed.py, whose helpers are
# copied here): the wood layer, then the crown from the mass map with relative stamps, then
# the outline. What makes it a birch and not an ash or a beech:
# - silhouette: slender and narrow, the narrowest crown of the set; a light teardrop crown
#   (a pointed top, widest low down) whose edge is a fringe of fine hanging branchlets
#   (weeping), with small sky gaps but a softer, fuller body than the ash's separate masses;
# - trunk: white bark on `limewash` (cream lit side, cool lilac grey shade; no new ramp),
#   short dark horizontal dashes (lenticels) and dark rough patches near the foot, a slight
#   lean and a slim second stem from the foot;
# - leaves: small and fine, in small loose dabs, the lightest and yellowest canopy of the set
#   (the zones sit half a step over the ash's, the lit dabs on `L6`). Light from the upper
#   left.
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
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(OBJ, "birch.png")
BASE = OUT[:-4]
W, H = 36, 80
AX, AY = 18, 79  # anchor: bottom centre of the trunk base
rng = random.Random(1175)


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
N1, N2, N3 = noise(W, H, 4, 41), noise(W, H, 2, 42), noise(W, H, 6, 43)

# ---------------------------------------------------------------- wood geometry
# Quadratic curves (p0, p1 control, p2) with a radius from r0 to r2. A slim main stem
# leaning a little left, its leader running up into the crown's point; a slimmer second stem
# out of the foot to the right; short limbs that leave steeply and arch over, so their
# branchlets hang (the crown's weeping fringe hangs from them).
PARTS = [
    ("trunk", (18, 80), (18.5, 62), (16.5, 40), 2.7, 1.9),
    ("leader", (16.5, 41), (16, 24), (17, 4), 1.8, 0.6),
    ("stem2", (19.5, 77), (23.5, 62), (23, 36), 1.5, 0.8),
    ("limb-l", (16.5, 44), (9, 36), (5, 40), 1.1, 0.5),     # up and out, then over
    ("limb-r", (23, 42), (30, 35), (32, 40), 1.0, 0.5),
    ("limb-l2", (16.5, 30), (10, 22), (8, 26), 0.9, 0.5),
    ("limb-r2", (16.5, 26), (24, 18), (27, 23), 0.9, 0.5),
]
DARK_TWIGS = ("limb-l", "limb-r", "limb-l2", "limb-r2")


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
    if name == "trunk":  # a small flare at the foot
        r = r + 1.0 * np.clip(1 - t * 6, 0, 1) ** 2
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
# White bark on `limewash` (w4 the body, w5 the lit side, a step under the objects' w6 top,
# P5; w2 and w3 the cool lilac shade). Lenticels: short dark horizontal dashes (w1, a few
# w0), two or three px wide, scattered by hash so they do not line up. Near the foot the bark
# goes dark and rough: patches of w1 and w0 broken by noise, rising higher on the shaded
# side. The thin limbs are dark twigs (birch twigs are dark), the stems white.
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
        v = 3.3 + 2.0 * lam
        name = names[partid[y, x]]
        if name in DARK_TWIGS:
            img[y, x] = c("limewash", 1 if lam < 0.4 else 2)
            continue
        if name in ("trunk", "stem2"):
            v -= 1.0 * np.clip((50 - y) / 8, 0, 1)  # the crown's shade on the upper stems
            # lenticels: a dash starts where the hash fires and runs right 1 or 2 px
            for k in range(2 + (h2(x, y, 9) > 0.5)):
                if h2(x - k, y // 2, 7) > 0.93 and y % 2 == 0 and (k == 0 or wood[y, x - k]):
                    v = min(v, 1.4 if h2(x - k, y, 8) > 0.3 else 0.6)
                    break
            # rough dark foot, higher on the shaded right
            foot = 71 - 3 * (a > 0.2) + 4 * (N1[y, x] - 0.5)
            if name == "trunk" and y > foot and N2[y, x] > 0.4:
                v = min(v, 0.6 + 1.2 * N2[y, x] - 0.4)
        img[y, x] = c("limewash", int(round(min(5.0, max(0.0, v)))))

# fix round: the first try's hashed lenticels were too rare to read, so each stem row gets
# a dash by a row hash: every other row or so, 2 or 3 px long at a hashed offset, w1 or w0;
# and the dark rough foot is a few solid patches across the stem's lower rows.
for name in ("trunk", "stem2"):
    k = names.index(name)
    for y in range(0, AY + 1):
        xs_ = np.nonzero((partid[y] == k) & wood[y])[0]
        if len(xs_) < 3 or y < 30 or h2(k, y, 7) < 0.45 or (y % 3 == 1):
            continue
        ln = 2 + (h2(k, y, 8) > 0.6)
        x0 = xs_[0] + int(h2(k, y, 9) * max(1, len(xs_) - ln + 1))
        tone = 0 if h2(k, y, 10) > 0.7 else 1
        for x in range(x0, min(x0 + ln, xs_[-1] + 1)):
            img[y, x] = c("limewash", tone)
k = names.index("trunk")
for y in range(70, AY + 1):
    for x in range(W):
        if partid[y, x] == k and wood[y, x] and N2[y, x] + 0.06 * (y - 70) > 0.62:
            img[y, x] = c("limewash", 0 if N1[y, x] > 0.55 else 1)

wood_layer = img.copy()

# ---------------------------------------------------------------- crown mass map
# A teardrop envelope (pointed top at y 3, widest near y 40, the skirt ending near y 58),
# its body a soft core at about 70 percent of the envelope with small sky holes, and round it
# a fringe of hanging branchlets: from arcs across the crown, strands fall 3 to 9 px,
# slanting a little outward, each carrying small leaf dabs. The fringe is denser on the
# skirt, so the edge reads weeping.
CX, TOP, BOT = 17.5, 2.0, 56.0


def half_width(y):
    t = np.clip((y - TOP) / (BOT - TOP), 0, 1)
    f = np.sin(np.pi * t ** 1.25) ** 0.6  # a soft oval, widest a little below the middle
    return 13.0 * f


hw = half_width(yy + 0.5)
u = (xx + 0.5 - CX) / np.maximum(hw, 0.5)
core = (np.abs(u) < 0.8 + 0.3 * (N1 - 0.5)) & (yy + 0.5 > TOP + 1) & (yy + 0.5 < BOT - 7)
# fix round: the first try's many one px holes took the outline and read as dark specks, so
# the sky gaps are now a few larger ones beside the limbs (cx, cy, rx, ry), and the noise
# holes became dark pockets inside the body instead (see `pocket` below)
GAPS = [(9.5, 39.5, 2.2, 1.6), (27.5, 37.5, 2.0, 1.6), (20.5, 47.5, 1.8, 1.3)]
holes = np.zeros((H, W), bool)
for gx, gy, rx, ry in GAPS:
    holes |= ((xx + 0.5 - gx) / rx) ** 2 + ((yy + 0.5 - gy) / ry) ** 2 < 1
pocket = (N2 > 0.82) & (np.abs(u) > 0.15) & (yy > 10)
body = core & ~holes

strands = np.zeros((H, W), bool)
tipness = np.zeros((H, W))  # 0 at a strand's root, 1 at its tip
for i in range(52):
    # a root point on the envelope's rim, more on the lower half
    y0 = TOP + 4 + (BOT - TOP - 6) * (rng.random() ** 0.8)
    side = -1 if i % 2 else 1
    x0 = CX + side * half_width(y0) * (0.75 + 0.35 * rng.random())
    L = 3 + 9 * rng.random() * (0.3 + 0.7 * (y0 - TOP) / (BOT - TOP))
    x1 = x0 + side * (0.5 + 1.5 * rng.random())
    # fix round: the branchlets arch out past the rim, then hang (the first try's fell
    # straight down inside the body and did not show)
    x1 += side * 1.5
    pts, _, t = curve((x0, y0), (x0 + side * 2.6, y0 - 0.6), (x1, y0 + L), 16)
    for j in range(len(pts)):
        d = np.hypot(xx + 0.5 - pts[j, 0], yy + 0.5 - pts[j, 1])
        hit = d < 1.05 - 0.35 * t[j]
        if j in (9, 15):  # small leaf dabs low on the branchlet
            hit |= np.hypot(xx + 0.5 - pts[j, 0], yy + 0.5 - pts[j, 1]) < 1.3
        strands |= hit
        tipness = np.where(hit, np.maximum(tipness, t[j]), tipness)

mass_in = body | strands
mass_in[int(BOT) + 8:, :] = False
mass_in &= ~wood | (yy < 50)  # the crown's skirt stops above the clear bole
# zones: lit upper left, shade lower right and in the skirt's underside; the strand tips a
# little lighter (the fresh leaves at the branchlet ends catch the light)
v_ = (yy + 0.5 - (TOP + BOT) / 2) / ((BOT - TOP) / 2)
zone = 4.7 - 1.0 * v_ - 0.8 * u + 0.6 * tipness * strands
zone = np.where(body & (np.abs(u) < 0.35) & (v_ > 0.1), zone - 0.6, zone)  # inner shade
zone = np.where(pocket & ~strands, 2.0, zone)  # dark pockets, not sky
mass = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if mass_in[y, x]:
            vv = zone[y, x] + 0.7 * (N3[y, x] - 0.5)
            mass[y, x] = c("leaf", int(round(min(6.0, max(2.0, vv)))))

# ---------------------------------------------------------------- leaf dab stamps
# Relative steps as the other growable trees: 3 keeps the zone, 4 and 5 lift it one and two
# steps, 2 and 1 drop it. Birch leaves are small: each stamp is a loose dab of two to four
# leaves, lit on top with a dark tick under it (the oak's are lobes, the beech's sprays, the
# ash's fronds). Digit = step, "-" = none.
STAMP_TXT = {
    "birch-a": ["-5-",      # a small round dab
                "432",
                "-2-"],
    "birch-b": ["54",       # two leaves side by side
                "-2"],
    "birch-c": ["4",        # a hanging pair
                "3",
                "5",
                "2"],
}
REL = {name: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows]
       for name, rows in STAMP_TXT.items()}
stamps = {name: np.array([[c("leaf", int(ch)) if ch != "-" else 0 for ch in r] for r in rows],
                         np.uint8) for name, rows in STAMP_TXT.items()}

lines = ["# Growable birch crown (birch-seed.py): small leaf dabs (birch-a, birch-b, birch-c)",
         "# on a jittered 4 by 3 px lattice, bottom to top, as steps relative to the mass zone",
         "# (3 = the zone) over ../objects/birch-mass.png. Columns: stamp x y [shift]."]
for row, y in enumerate(range(64, -3, -3)):
    for x in range(-2 + (row % 2) * 2, W, 4):
        jx, jy = rng.randint(-1, 1), rng.randint(-1, 1)
        name = rng.choice(["birch-a", "birch-b", "birch-b", "birch-c"])
        lines.append(f"{name}.png {x + jx} {y + jy} 0")

off = np.zeros((H, W), int)
for p, x, y, _ in px.placement_lines(lines, STAMPS, "birch.list"):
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
# the stems and limbs show in the crown's sky gaps
for name in PARTS:
    k = names.index(name[0])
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
    with open(os.path.join(STAMPS, "birch.list"), "w") as f:
        f.write("\n".join(lines) + "\n")
print(f"wrote {OUT} ({W} by {H}, anchor {AX},{AY}) and its -mass, -wood layers")

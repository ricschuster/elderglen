# Arch shape pass (note 117, step 12.7): a one-off copy of arch-seed.py with the weak spots
# fixed (wider opening, clearer joints, broken join, trailing ivy, bigger spiral, dressed block).
# Run with --force from the repo root: python3 art-source/objects/legacy/arch-shape-pass.py --force
# Arch seed (style target v10, note 117 "Next" item 3): the structure pass of the mossy
# gateway arch, a ruin older than the village (P7), and the block fallen from it.
# Writes, on the shared palette (existing ramps only: stone, leaf, meadow):
#   arch.png        40 by 48, anchor bottom centre (20, 47): one sprite, sorted by its feet
#   arch-block.png  12 by 8, anchor bottom centre (6, 7): the fallen voussoir, a flat prop
# Run once from the repo root: python3 art-source/objects/legacy/arch-seed.py
# It refuses to write over existing PNGs (they are the source once drawn) unless --force;
# --out DIR writes a trial there instead.
#
# The arch: dressed masonry, not drystone: two piers of big squared blocks in courses, a
# round arch ring of seven wedge voussoirs and a taller keystone with a worn cup mark, lit
# from the upper left (stone 4 the lit edges and top surfaces, 3 the face, 2 the shaded
# edges, 1 the joints, 0 the outline). The left pier runs on above the ring as a broken wall
# stub; the right side broke off at the haunch, a jagged slope down to the right pier, with
# the fallen block lying in the grass. Worn: rounded corners, chipped edges, a crack. A worn
# spiral (our own, P8) on the left pier's big block. Ivy (leaf) climbs the left pier and
# trails over the ring, two strands hang under the arch; moss on the top surfaces and in the
# foot's joints; grass tufts (meadow) at both feet.
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.dirname(HERE)
A = os.path.dirname(OBJ)
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
FORCE = "--force" in sys.argv
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else OBJ
rng = random.Random(117)


def K(s):
    return I[("stone", s)]


def L(s):
    return I[("leaf", s)]


def G(s):
    return I[("meadow", s)]


def save(idx, name):
    path = os.path.join(OUT, name + ".png")
    if os.path.exists(path) and not FORCE and OUT == OBJ:
        sys.exit(f"{path} exists; it is the source now (use --force to reseed)")
    px.write_indexed(idx, path)
    print("wrote", path)


def outline(img):
    """Edge pixels (touching transparency or the canvas edge) to their ramp's step 0."""
    h, w = img.shape
    pad = np.pad(img, 1)
    edge = np.zeros_like(img, bool)
    for dy, dx in ((0, 1), (2, 1), (1, 0), (1, 2)):
        edge |= pad[dy:dy + h, dx:dx + w] == 0
    out = img.copy()
    for y, x in zip(*np.nonzero(edge & (img > 0))):
        out[y, x] = I[(px.RAMP_OF[img[y, x]], 0)]
    return out


# ---------------------------------------------------------------- the arch
W, H = 40, 48
CX, SPRING = 19.5, 22  # the opening's centre column and the spring line
RI, RO = 10.5, 17.5  # the ring's inner and outer radius (opening 21 wide)
PL = (0, 9)  # left pier columns (inclusive)
PR = (30, 39)  # right pier columns
img = np.zeros((H, W), np.uint8)
part = np.zeros((H, W), np.int16)  # block id per pixel, for the joints

yy, xx = np.mgrid[0:H, 0:W]
r = np.hypot(xx + 0.5 - CX - 0.5, yy + 0.5 - SPRING)
ang = np.degrees(np.arctan2(SPRING - (yy + 0.5), xx + 0.5 - CX - 0.5))  # 0 right, 90 up

# The ring: above the spring line, between the radii.
ring = (r >= RI) & (r < RO) & (yy < SPRING)
# Piers: full height below the spring, outside the opening.
pier_l = (xx >= PL[0]) & (xx <= PL[1]) & (yy >= SPRING)
pier_r = (xx >= PR[0]) & (xx <= PR[1]) & (yy >= SPRING)
# Spandrels: the masonry between the ring's back and the piers' outer faces, up to the
# ring's top on the right, the left pier running on as a wall stub to the top.
stub_l = (xx >= PL[0]) & (xx <= PL[1]) & (yy < SPRING) & (r >= RI) & ((xx <= 8) | (r < RO))
span_r = (xx >= PR[0]) & (xx <= PR[1]) & (yy < SPRING) & (r >= RI)
solid = ring | pier_l | pier_r | stub_l | span_r

# The left stub's broken top: jagged, highest at its outer side.
top_l = [2, 1, 1, 0, 0, 3, 3, 5, 7, 0]  # steps down to the ring (a broken join)
for x in range(PL[0], PL[1] + 1):
    solid[:top_l[x], x] = False
# The right side broke off: a jagged slope from the keystone's right down to the right
# pier's outer edge (above it the masonry is gone).
for x in range(26, W):
    t = 5.5 + (x - 26) * 1.2 + rng.choice((0, 0, 1, -1, 2))
    solid[:int(t), x] = False
# The keystone stands proud of the ring by a row.
key = (ang > 81) & (ang < 99) & (r >= RI) & (r < RO + 1.2) & (yy < SPRING)
solid |= key
img[solid] = K(3)

# Blocks: voussoirs by angle (the keystone 18 degrees, the rest about 22), pier courses.
vb = np.floor((ang - 99) / 23).astype(int)
vb[key] = 100
part[ring | key] = (vb[ring | key] + 50)
COURSES_L = [(SPRING, 28), (28, 37), (37, 42), (42, 48)]
COURSES_R = [(SPRING, 28), (28, 35), (35, 41), (41, 48)]
for courses, (x0, x1), base in ((COURSES_L, PL, 200), (COURSES_R, PR, 300)):
    for i, (y0, y1) in enumerate(courses):
        split = x0 + (6 if i % 2 == 0 else 4) if i != 1 else None  # course 2 one long block
        for y in range(y0, y1):
            for x in range(x0, x1 + 1):
                part[y, x] = base + i * 2 + (1 if split and x >= split else 0)
# The stubs above the spring: two courses, outside the ring.
for y in range(0, SPRING):
    for x in range(PL[0], PL[1] + 1):
        if solid[y, x] and not (ring | key)[y, x]:
            part[y, x] = 400 + (0 if y < 12 else 1)
    for x in range(PR[0], PR[1] + 1):
        if solid[y, x] and not (ring | key)[y, x]:
            part[y, x] = 500

# Shade each block: lit top and left edges, shaded bottom and right edges, joints between.
out = img.copy()
for y in range(H):
    for x in range(W):
        if not solid[y, x]:
            continue
        p = part[y, x]

        def same(dx, dy):
            yy_, xx_ = y + dy, x + dx
            return 0 <= yy_ < H and 0 <= xx_ < W and solid[yy_, xx_] and part[yy_, xx_] == p

        if (ring | key)[y, x]:
            continue  # the ring is shaded below, by its radial joints
        if not same(0, 1) or not same(1, 0):
            out[y, x] = K(1)  # the joint (bottom and right of each block)
        elif not same(0, -1) or not same(-1, 0):
            out[y, x] = K(4)  # lit top and left edge
        elif not same(0, 2) or not same(2, 0):
            out[y, x] = K(2)  # the shaded rim inside the joint
img = out

# The ring: radial joints between the voussoirs (drawn over the grid shading), the
# extrados row lit, the face plain.
ringk = (ring | key) & solid
for jb in (12, 35, 58, 81, 99, 122, 145, 168):
    d = np.radians(ang - jb) * r
    img[ringk & (d < 0.8) & (d >= -0.8)] = K(1)
    lit = ringk & (d >= 0.8) & (d < 1.8) & (r > RI + 1.2) & (r < RO - 1.3)
    img[lit & (img != K(1))] = K(4)  # each voussoir's lit edge beside the joint
    sh = ringk & (d < -0.8) & (d >= -1.8) & (r > RI + 1.2)
    img[sh & (img != K(1))] = K(2)  # the shadow step on the other side
img[ringk & (img != K(1)) & (r >= RO - 1.8) & (ang > 35)] = K(4)  # the lit back of the ring
img[ringk & (img != K(1)) & (r >= RO - 1.3) & (ang <= 35)] = K(2)  # the right haunch, shaded
# The intrados in shade: the ring's inner row darker, the soffit seen as a thin band.
inner = solid & (r < RI + 1.2) & (yy < SPRING)
img[inner & (img != K(1))] = K(2)
# Piers' inner faces: the left pier's right column and the right pier's left column take
# the opening's shade (the light comes from the upper left).
for y in range(SPRING, H):
    if img[y, PL[1]] not in (K(1),):
        img[y, PL[1]] = K(2)
# The face of the right half sits a little in shade, the left half in light (a broad form).
shade_r = solid & (xx >= 31) & (img == K(3)) & ((xx + yy) % 3 == 0)
img[shade_r] = K(2)

# Wear: rounded corners at block ends (lit corners chipped to the face tone), chips, crack.
for y, x in [(23, 0), (29, 10), (35, 0), (41, 6), (22, 29), (28, 39), (35, 33), (41, 39),
             (14, 1), (6, 5), (12, 31), (8, 26)]:
    if solid[y, x]:
        img[y, x] = K(2)
for y, x in [(38, 3), (39, 3), (40, 4), (25, 36), (26, 35), (27, 35)]:
    img[y, x] = K(1)  # cracks
# A deeper square spiral (our own, P8) on the left pier's long block, rows 30 to 34.
SPIRAL = ["1111111", "1.....1", "1.111.1", "1...1.1", "1.11111"]
for dy, row in enumerate(SPIRAL):
    for dx, ch in enumerate(row):
        if ch == "1":
            img[30 + dy, 1 + dx] = K(1)
# A cup mark on the keystone: a dark pit with a lit lip under it.
img[8, 19] = img[8, 20] = img[9, 19] = img[9, 20] = K(1)
img[10, 19] = img[10, 20] = K(4)

# Top surfaces (the masonry's thickness, P7 moss on them): the left stub's broken top and
# the right side's broken slope get a lit row; moss lies on the stub top and the slope.
for x in range(W):
    col = np.nonzero(solid[:, x])[0]
    if not len(col):
        continue
    t = col[0]
    if img[t, x] != 0:
        img[t, x] = K(4)
        if t + 1 < H and img[t + 1, x] == K(3):
            img[t + 1, x] = K(4) if x < 20 else K(3)
for x in list(range(0, 6)) + list(range(30, 37)):
    col = np.nonzero(solid[:, x])[0]
    t = col[0]
    img[t, x] = L(4) if (x * 7) % 3 else L(5)
    if x in (1, 2, 3, 31, 32, 34):
        img[t + 1, x] = L(3)
    if x in (2, 33):
        if t > 0:
            img[t - 1, x] = L(4)

# Ivy: a stem climbs the left pier's inner edge and runs along the ring's back, leaf
# clusters on alternate sides; strands hang into the opening.
def cluster(y, x, flip=False, free=False):
    for dy, dx, st in ((0, 0, 5), (0, 1, 4), (1, 0, 4), (1, 1, 3), (-1, 1, 4), (1, -1, 3)):
        if flip:
            dx = -dx
        yy_, xx_ = y + dy, x + dx
        if 0 <= yy_ < H and 0 <= xx_ < W and (solid[yy_, xx_] or (free and img[yy_, xx_] == 0)):
            img[yy_, xx_] = L(st)


stem = [(46 - 2 * k, 9 - (k % 3 == 1)) for k in range(12)]  # up the pier, wobbling
for k in range(1, 12):
    a_ = 180 - k * 6
    stem.append((int(round(22 - 14.5 * np.sin(np.radians(a_)))), int(round(19.5 + 14.5 * np.cos(np.radians(a_))))))
for y, x in stem:
    if solid[y, x]:
        img[y, x] = L(2)
for i, (y, x) in enumerate(stem):
    if i % 3 == 1:
        if y >= SPRING:
            cluster(y, 8)
        else:
            cluster(y, x - (2 if i % 2 else 0), flip=bool(i % 2))
def strands():
    for x0, y0, length in ((13, 14, 9), (24, 12, 5)):
        for k in range(length):
            if img[y0 + k, x0] == 0 or k < 2:
                img[y0 + k, x0] = L(3) if k % 2 else L(4)
        for k in range(2, length, 3):
            cluster(y0 + k, x0 - 1, flip=bool(k % 2), free=True)
        cluster(y0 + length - 1, x0, free=True)


# Moss in the foot's joints and lower block edges.
for y, x in [(41, 1), (41, 2), (41, 30), (41, 31), (42, 37), (35, 37), (35, 38), (29, 0)]:
    img[y, x] = L(3)
# A few lichen spots, pale and sparse (not a speckle).
for y, x in [(24, 3), (25, 4), (37, 32), (17, 33)]:
    if solid[y, x]:
        img[y, x] = K(4)

img = outline(img)
strands()  # after the outline: hanging growth keeps its leaf tones

# Grass tufts at the feet (meadow, drawn after the outline so they overlap the foot).
TUFT = ["..1.1..", ".12.21.", "1232321"]  # meadow steps; '.' empty


def tuft(x0, y0):
    for dy, row in enumerate(TUFT):
        for dx, ch in enumerate(row):
            if ch != "." and 0 <= x0 + dx < W:
                img[y0 + dy, x0 + dx] = G(int(ch) + 1)


for x0 in (-1, 4, 26, 33):
    tuft(x0, H - 3)
for x0, y0 in ((8, 44), (36, 44)):
    for dy, row in enumerate(["1.1", "232"]):
        for dx, ch in enumerate(row):
            if ch != ".":
                img[y0 + dy + 1, x0 + dx] = G(int(ch) + 1)
save(img, "arch")

# ---------------------------------------------------------------- the fallen block
B = np.zeros((8, 12), np.uint8)
# The fallen voussoir: dressed faces (a lit margin on the left, a chiselled joint line
# on the right, a shaded flank), a moss top; the arch's own tones, not rock.
rows = ["..4444444...",
        ".444333332K.",
        ".4333333321.",
        ".4333332221.",
        ".4333222211.",
        ".2222222111.",
        ".1111111111.",
        "............"]
for y, row in enumerate(rows):
    for x, ch in enumerate(row):
        if ch not in ".K":
            B[y, x] = K(int(ch))
B[1, 10] = K(2)
for x, st in ((2, 4), (3, 5), (4, 4), (5, 3), (6, 4)):
    B[0, x] = L(st)
for x, st in ((2, 3), (3, 4)):
    B[1, x] = L(st)
B[2, 9] = K(1)  # the chiselled joint
B[3, 9] = K(1)
B = outline(B)
for x0 in (-1, 6):
    for dy, row in enumerate([".1.1.", "12321"]):
        for dx, ch in enumerate(row):
            if ch != "." and 0 <= x0 + dx < 12:
                B[5 + dy + 1, x0 + dx] = G(int(ch) + 1)
save(B, "arch-block")

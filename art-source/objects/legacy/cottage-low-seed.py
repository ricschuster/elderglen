# Cottage low seed (note 125 step 6, package L1): the tier 0 cottage, ground floor only. The
# house before it grows its roof storey (note 125 "Step 6 look and the cottage ladder"): the
# same shaped walls, door, ground windows, rose, mud splash foot and doorstep as the two storey
# picture (objects/cottage.png and cottage-winter.png, the tier 2 picture, read and never
# written), under a new low rounded hip thatch with no dormers and one fieldstone chimney
# right of the ridge. The thatch follows objects/legacy/cottage2-seed.py (frozen; its code is
# copied, not imported, because it writes files when run) and the C2 shape pass's eave: an
# outline, two dark rows, then the lip's lit edge, and a deep wall shadow under it.
#
# Writes objects/cottage-low.png and cottage-low-winter.png (160 by 145, anchor (80, 144),
# door column 80, the wall's foot on row 140; the rows above the low roof transparent) and the
# thatch placements in stamps/cottage-low-thatch.list. The game's numbers are the `low` block
# of objects/cottage2-spec.json, written by hand from the constants below.
# Run once from the repo root: python3 art-source/objects/legacy/cottage-low-seed.py
# It refuses to write over objects/cottage-low.png (the PNG is the source once the shape pass
# edits it) unless --force; with --out <path> it writes a trial (and <path>-winter.png).
#
# Clean spots for the tier 1 overlays: a second chimney left of the ridge (x 46 to 56), the
# window box under the right ground window (the walls are the tall picture's). Light from the
# upper left. Structure pass only: silhouette, mass shading, courses, eave, ridge, chimney.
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
TRIAL = "--out" in sys.argv
OUT = sys.argv[sys.argv.index("--out") + 1] if TRIAL else os.path.join(OBJ, "cottage-low.png")
W, H = 160, 145
rng = random.Random(1257)


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def h2(x, y, salt=0):
    """A stable hash in [0, 1)."""
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def noise(w, h, cell, salt):
    """Smooth value noise in [0, 1], cell px per lattice step."""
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


# ---------------------------------------------------------------- geometry
RIDGE_TOP, EAVE = 56, 104         # ridge's top row; the eave's underside row (above the windows)
ROOF_L, ROOF_R = 1, 158           # eave corners' outer columns, as the tall roof
HIP_IN = 30                       # how far the rounded hips come in at the top
DOOR_C = 80
CX0, CX1, CY0, CY1 = 100, 112, 42, 72   # the chimney, the tall one's columns
SECOND_CHIMNEY = (46, 44, 56, 72)       # kept clean for tier 1's chimney (x0, y0, x1, y1)
SHADOW = (1, 1, 1, 2, 2, 2)       # the wall rows under the eave (C2: three dark, three mid)


def roof_side(y):
    """(left, right) edge of the roof at row y: rounded hips, a circle quadrant."""
    t = min(1.0, max(0.0, (y - RIDGE_TOP) / (EAVE - 3 - RIDGE_TOP)))
    inset = HIP_IN * (1 - np.sqrt(max(0.0, 1 - (1 - t) ** 2.2)))
    return ROOF_L + inset, ROOF_R - inset


roof = np.zeros((H, W), bool)
for y in range(RIDGE_TOP, EAVE + 1):
    lo, hi = roof_side(y)
    roof[y, int(np.ceil(lo)):int(np.floor(hi)) + 1] = True
for (cx, sx) in ((ROOF_L + 3, -1), (ROOF_R - 3, 1)):   # round the eave's bottom corners
    for y in range(EAVE - 3, EAVE + 1):
        for x in range(W):
            if (x - cx) * sx > 0 and (x - cx) ** 2 + (y - (EAVE - 3)) ** 2 > 3.4 ** 2:
                roof[y, x] = False


def walls(tall):
    """The tall picture's ground floor below the low eave, its eave shadow redone."""
    img = np.zeros((H, W), np.uint8)
    img[EAVE + 1:] = tall[EAVE + 1:]
    for x in range(W):
        col = np.nonzero(roof[:, x])[0]
        if not len(col):
            continue
        b = col.max()
        for d in range(1, len(SHADOW) + 2):
            y = b + d
            v = img[y, x]
            if not v or px.RAMP_OF[v] != "limewash":
                continue
            s = SHADOW[d - 1] if d <= len(SHADOW) else (3 if (x + y) % 2 == 0 else 9)
            img[y, x] = c("limewash", min(px.STEP_OF[v], s))
    return img


def thatch():
    """The low roof and its chimney on a clear canvas, and the stamp placements."""
    img = np.zeros((H, W), np.uint8)
    places = []
    roof_n = noise(W, H, 11, 11) - 0.5
    for y in range(H):
        for x in range(W):
            if not roof[y, x]:
                continue
            lo, hi = roof_side(y)
            u = (x - (lo + hi) / 2) / ((hi - lo) / 2)
            v = 3.7 - 0.7 * u
            if abs(u) > 0.8:
                v -= 2.2 * (abs(u) - 0.8) / 0.2 * (0.5 if u < 0 else 1)
            top = (y - RIDGE_TOP) / (EAVE - RIDGE_TOP)
            v += 0.5 * (1 - top) - 0.2 * top
            v += 0.7 * roof_n[y, x]
            img[y, x] = c("thatch", q(v, x, y))

    # courses: irregular spacing up from the eave lip, wavy, broken into runs (as C2 left them)
    cy0 = EAVE - 6
    for k in range(1, 8):
        cy0 -= 6 + int(3 * h2(k, 0, 19))
        if cy0 < RIDGE_TOP + 9:
            break
        cn = noise(W, 1, 9, 20 + k)[0]
        x = 0
        while x < W:
            run = 6 + int(14 * h2(x, k, 23))
            gap = h2(x, k, 24) < 0.25
            for xx in range(x, min(W, x + run)):
                cy = int(round(cy0 + 2.0 * (cn[xx] - 0.5)))
                if gap or not roof[cy, xx]:
                    continue
                img[cy, xx] = c("thatch", px.STEP_OF[img[cy, xx]] - 1)
                if roof[cy + 1, xx] and h2(xx, k, 22) < 0.3:
                    img[cy + 1, xx] = c("thatch", px.STEP_OF[img[cy + 1, xx]] - 1)
                for d in (2, 3):
                    if roof[cy - d, xx]:
                        img[cy - d, xx] = c("thatch", px.STEP_OF[img[cy - d, xx]] + (1 if d == 3 or xx % 2 else 0))
            x += run

    # straw stamps fanning out on the hips (the first cottage's stamps)
    straw_a = px.read_indexed(os.path.join(STAMPS, "straw-a.png"))
    straw_b = px.read_indexed(os.path.join(STAMPS, "straw-b.png"))
    straw_c = straw_b[:, ::-1].copy()
    for y in range(RIDGE_TOP + 9, EAVE - 8, 3):
        for x in range(0, W, 3):
            jx, jy = x + int(3 * h2(x, y, 31)), y + int(3 * h2(x, y, 32))
            if not (0 <= jy < H - 5 and 0 <= jx < W) or not roof[jy, jx] or h2(x, y, 33) < 0.75:
                continue
            lo, hi = roof_side(jy)
            u = (jx - (lo + hi) / 2) / ((hi - lo) / 2)
            name, st = ("straw-a", straw_a) if abs(u) < 0.45 else \
                (("straw-b", straw_b) if u > 0 else ("straw-c", straw_c))
            base = px.STEP_OF[img[min(H - 1, jy + 2), jx]]
            shift = base - 4 + (1 if h2(x, y, 34) > 0.7 else 0)
            px.paste(img, px.shifted_set(st, shift), jx, jy, np.where(roof, img, 0))
            places.append(f"{name}.png {jx} {jy} {shift}")

    # moss: soft clumps low on the shaded right side and at the hips (none on the spots)
    for mx, my, r in ((142, 92, 2.4), (18, 95, 1.8), (132, 78, 1.6), (66, 97, 1.4)):
        for y in range(int(my - r), int(my + r) + 1):
            for x in range(int(mx - r * 1.6), int(mx + r * 1.6) + 1):
                if roof[y, x]:
                    e = ((x - mx) / (r * 1.6)) ** 2 + ((y - my) / r) ** 2
                    if e < 1 and (e < 0.55 or h2(x, y, 41) > 0.5):
                        img[y, x] = c("leaf", 3 if y < my - r / 3 and x < mx else 2)

    # the eave lip: from the bottom an outline, two dark rows, the lit edge with butt ends on
    # its face, then back into the slope (the C2 eave of the tall picture)
    butt = px.read_indexed(os.path.join(STAMPS, "thatch-butt.png"))
    for x in range(W):
        col = np.nonzero(roof[:, x])[0]
        if not len(col):
            continue
        bottom = col.max()
        lo, hi = roof_side(bottom - 2)
        u = (x - (lo + hi) / 2) / ((hi - lo) / 2)
        sh = -1 if u > 0.6 else 0
        for d, s in ((0, 0), (1, 1), (2, 1), (3, 2), (4, 5), (5, 5 + (x % 2)), (6, 4), (7, 3)):
            y = bottom - d
            if roof[y, x]:
                img[y, x] = c("thatch", s + (sh if 3 < d else 0))
        if h2(x, 0, 51) < 0.45 and roof[bottom - 7, x]:
            px.paste(img, px.shifted_set(butt, sh), x, bottom - 7)
            places.append(f"thatch-butt.png {x} {bottom - 7} {sh}")

    # the ridge: newer straw, a scalloped lower edge, hazel liggers held by spar pegs
    RL, RR = int(np.ceil(roof_side(RIDGE_TOP)[0])) + 1, int(np.floor(roof_side(RIDGE_TOP)[1])) - 1
    for x in range(RL, RR + 1):
        t = min(x - RL, RR - x)
        top = RIDGE_TOP - 1 + (2 if t < 2 else 1 if t < 4 else 0)
        k = (x - RL) % 8
        scal = int(round(2.2 * np.sin(np.pi * k / 8)))
        bot = RIDGE_TOP + 7 + scal - (2 if t < 3 else 0)
        for y in range(top, bot + 1):
            s = 6 - (1 if x > DOOR_C else 0) - (1 if y >= bot - 1 else 0) - (2 if y == bot else 0)
            if y == top:
                s = 0
            img[y, x] = c("thatch", s)
        img[RIDGE_TOP + 1, x] = c("thatch", 7 if x < DOOR_C - 10 else 6)
        for ly in (RIDGE_TOP + 2, RIDGE_TOP + 5):
            img[ly, x] = c("bark", 3 if x % 3 else 2)
        if k == 4:
            img[RIDGE_TOP + 3:RIDGE_TOP + 5, x] = c("bark", 4)
        if roof[bot + 1, x]:
            img[bot + 1, x] = c("thatch", 2)

    # the chimney: fieldstone on the front slope by the ridge, a cap slab, a dark flue
    stones = np.zeros((CY1 + 3, CX1 + 2), int)
    sid, y0 = 1, CY0 + 3
    while y0 <= CY1:
        x = CX0 + 1 - rng.randint(0, 2)
        hgt = rng.choice((2, 3, 3, 4))
        while x <= CX1:
            n = rng.randint(2, 5)
            hh = max(2, hgt + rng.choice((-1, 0, 0, 1)))
            for yy_ in range(y0, min(CY1 + 1, y0 + hh)):
                for xx_ in range(max(CX0, x), min(CX1, x + n) + 1):
                    stones[yy_, xx_] = sid
            for yy_, xx_ in ((y0, x), (y0, x + n), (y0 + hh - 1, x), (y0 + hh - 1, x + n)):
                if CX0 <= xx_ <= CX1 and yy_ <= CY1 and stones[yy_, xx_] == sid and n > 2:
                    stones[yy_, xx_] = 0
            sid += 1
            x += n + 1
        y0 += hgt + 1
    for y in range(CY0 + 2, CY1 + 1):
        for x in range(CX0, CX1 + 1):
            sv = stones[y, x]
            if sv == 0:
                s_ = 1
            else:
                s_ = 3
                if stones[y - 1, x] != sv:
                    s_ = 4
                elif stones[y + 1, x] != sv or (x < CX1 and stones[y, x + 1] != sv):
                    s_ = 2
                if x >= CX1 - 2:
                    s_ -= 1
                if x <= CX0 + 1 and s_ < 4:
                    s_ += 1
            img[y, x] = c("stone", s_)
        img[y, CX0] = c("stone", 0)
        img[y, CX1] = c("stone", 0)
    img[CY0:CY0 + 2, CX0 - 1:CX1 + 2] = c("stone", 3)
    img[CY0, CX0 - 1:CX1 + 2] = c("stone", 0)
    img[CY0 + 1, CX0:CX1 + 1] = c("stone", 4)
    img[CY0 + 2, CX0 - 1:CX1 + 2] = c("stone", 1)
    img[CY0:CY0 + 3, CX0 - 1] = c("stone", 0)
    img[CY0:CY0 + 3, CX1 + 1] = c("stone", 0)
    img[CY0, CX0 + 3:CX0 + 10] = c("stone", 0)
    for y in range(CY0 + 4, CY1 + 1):          # its shadow cast to the right on the thatch
        for x in range(CX1 + 1, CX1 + 6):
            if roof[y, x] and px.RAMP_OF[img[y, x]] == "thatch" and x - CX1 < 2 + (y - CY0) // 4:
                img[y, x] = c("thatch", min(px.STEP_OF[img[y, x]], 4) - 2)
    for x in range(CX0 - 2, CX1 + 3):          # the flashing roll of straw round its foot
        t = min(x - (CX0 - 2), CX1 + 2 - x)
        y = CY1 - (1 if t >= 2 else 0)
        img[y, x] = c("thatch", 6 if x < CX1 - 2 else 4)
        img[y + 1, x] = c("thatch", 4 if x < CX1 - 2 else 3)
        img[y + 2, x] = c("thatch", 1)

    op = img > 0
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    edge[EAVE - 1:] = False                    # the lip's bottom rows are set above
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    return img, places


def snow(a):
    """Snow as cottage2-seed.py puts it on the tall roof: a blanket on the upper roof (lawn 7,
    5 and 3 toward the shadow side and the ragged lower edge, the ridge a clean white line), a
    broken lip of overhanging snow along the eave with a dark thatch line under it, a cap on
    the chimney. Only thatch pixels and the chimney top change."""
    srng = np.random.default_rng(1209)
    out = a.copy()
    ramp = np.array([[px.RAMP_OF[v] or "" for v in row] for row in a])
    step = np.array([[px.STEP_OF[v] if v else 0 for v in row] for row in a])
    th = (ramp == "thatch") & (step > 0)
    xs = np.arange(W)
    edge = 82 + np.round(2.0 * np.sin(xs / 6.0) + 1.4 * np.sin(xs / 2.6 + 1) + srng.integers(-1, 2, W))
    for y in range(RIDGE_TOP - 1, EAVE):
        for x in range(W):
            if not th[y, x] or y > edge[x]:
                continue
            if y >= edge[x] - 3 and srng.random() < 0.10:
                continue
            v = 7
            right = x >= 108
            if x >= 136 or (right and x >= 120 and (x + y) % 2 == 0):
                v = 5
            if y >= edge[x] - 1:
                v = 3 if right else 5
            elif step[y, x] <= 3 and srng.random() < 0.35:
                v = 5
            if y in (RIDGE_TOP, RIDGE_TOP + 1):
                v = 7
            out[y, x] = c("lawn", v)
    x = 0
    while x < W:
        run = int(srng.integers(4, 10))
        if srng.random() < 0.62:
            for xx in range(x, min(W, x + run)):
                tops = np.nonzero(th[:EAVE + 1, xx])[0]
                tops = tops[tops > edge[xx] + 2]
                if not len(tops):
                    continue
                bottom = tops.max()
                d = 2 + (1 if run >= 7 and xx % 3 else 0)
                for j in range(d):
                    yy = bottom - d + j
                    if th[yy, xx]:
                        out[yy, xx] = c("lawn", 7 if j == 0 else 5)
                out[bottom, xx] = c("thatch", 1)
        x += run
    for xx in range(CX0, CX1 + 1):
        out[CY0, xx], out[CY0 + 1, xx] = c("lawn", 7), c("lawn", 5)
    return out


def compose(bottom, top):
    out = bottom.copy()
    out[top > 0] = top[top > 0]
    return out


if os.path.exists(OUT) and not FORCE and not TRIAL:
    sys.exit(f"{OUT} exists; it is the source now (use --force to reseed)")
roof_img, places = thatch()
spring = compose(walls(px.read_indexed(os.path.join(OBJ, "cottage.png"))), roof_img)
winter = snow(compose(walls(px.read_indexed(os.path.join(OBJ, "cottage-winter.png"))), roof_img))
win_out = OUT[:-4] + "-winter.png"
px.write_indexed(spring, OUT)
px.write_indexed(winter, win_out)
ys, xs = np.nonzero(spring)
print("wrote", OUT, "and", win_out, "drawn", xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1)
if not TRIAL:
    with open(os.path.join(STAMPS, "cottage-low-thatch.list"), "w") as f:
        f.write("# The low cottage's thatch (note 125 step 6, tier 0): straw strokes (straw-b mirrored\n"
                "# is straw-c, placed by the seed only) and the eave's butt ends, as\n"
                "# objects/legacy/cottage-low-seed.py placed them. A record; the seed is the source.\n")
        f.write("\n".join(p for p in places if not p.startswith("straw-c")) + "\n")
    print("wrote stamps/cottage-low-thatch.list")

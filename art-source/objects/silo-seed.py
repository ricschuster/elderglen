"""silo-seed: the silo (note 137, F3sa, ruling 6), a round fieldstone tower in the cottage family.

Writes objects/silo.png and objects/silo-winter.png (48 by 124). A round fieldstone tower on the
farm buildings' fieldstone plinth (a wider stone drum), under a conical oak shingle cap in the
big barn's shingle colours (oak in bark, silver in timber, a few newer in siding). The Brimmer
carpenter's hand shows in the carved oak finial on the cap's tip and in the hay hatch high on the
tower: ledged oak planks, strap hinges, an oak lintel, a limewashed reveal and a stone sill. No
door: the silo is filled through the hatch (note 137 scope, one state). A hay fork leans on the
plinth's shaded side. Round reads by shading: light from the upper left, lit left, shade right;
the stone courses and the shingle courses curve down at the front (ellipses), and the stones and
shingles narrow towards the edges (joints spaced by angle round the drum).
Winter sibling: snow as shape on the cap (lit side lawn 7, shade side lawn 5, the eave band
bare), the finial's top, the plinth's ledge and the hatch sill; the shingle colour is unchanged
(ruling 3).

Footprint 3 by 3 tiles: the bottom 48 rows (76 to 123) are 48 wide, the tower and cap rise above
them to row 0 (the finial's tip), 124 px above the ground, 4 more than the base barn's ridge
(120). Anchor bottom centre (24, 123). No overhang past 48 px. Numbers in objects/silo-spec.json.

The seed of the shape pass (F3sb). Run from art-source/:
    python3 objects/silo-seed.py
Structure pass only: masses, ramps, materials, silhouette. Once F3sb has run, set FROZEN = True:
the PNGs are then the source and this script refuses to write over them unless --force.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = False
NAMES = ("silo",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 48, 124


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def h2(x, y, salt=0):
    """A stable hash in [0, 1) (the barn's)."""
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


# ---------------------------------------------------------------- geometry
CX = 24.0                   # the drum's axis (between columns 23 and 24)
K = 0.32                    # an ellipse's height over its width (the 3/4 view)
R, RP, RC = 17.0, 20.0, 21.5   # tower, plinth and cap eave radii (x 7 to 40, 4 to 43, 2 to 45)
TOP_C = 47                  # the centre row of the tower's top circle (under the cap)
PL_TOP, PL_BOT = 105, 116   # the centre rows of the plinth's top and bottom circles
TIP = 12                    # the cone's tip row (the finial sits on it, up to row 0)
HATCH = (19, 60, 28, 71)    # the hay hatch opening x0, y0, x1, y1 (10 by 12)
COURSE = 4                  # a stone course's height in rows (3 stone, 1 joint)
FOOT = 123


def e(dx, r):
    """The front half of a circle of radius r seen in 3/4: the row offset below its centre."""
    q = 1 - (dx / r) ** 2
    return K * r * math.sqrt(q) if q > 0 else 0.0


def lambert(n):
    """Light on a vertical drum from the upper left: n = dx / r in [-1, 1], result in [0, 1]."""
    n = max(-1.0, min(1.0, n))
    return max(0.0, -0.55 * n + 0.83 * math.sqrt(1 - n * n))


def build():
    img = np.zeros((H, W), np.uint8)

    # ------------------------------------------------------------ the plinth: a wider drum
    for x in range(W):
        dx = x + 0.5 - CX
        if abs(dx) > RP:
            continue
        ep = e(dx, RP)
        n = dx / RP
        theta = math.asin(max(-1.0, min(1.0, n)))
        lit = lambert(n)
        top, bot = PL_TOP + ep, PL_BOT + ep
        for y in range(int(math.floor(PL_TOP - ep)), int(round(bot)) + 1):
            if y < top - 0.5:          # the ledge: the plinth's top surface round the tower
                img[y, x] = c("stone", 4 if lit > 0.45 else 3)
                continue
            # the front face: two or three courses of big stones, curved with the drum
            d = y - top
            k = int(d // 4)
            in_k = d - 4 * k
            span = 0.42 + 0.18 * h2(k, 3, 5)
            j = math.floor((theta + 2) / span + 0.5 * k)
            j_left = math.floor((math.asin(max(-1.0, min(1.0, (dx - 1) / RP))) + 2) / span + 0.5 * k)
            s = int(round(0.8 + 2.4 * lit))
            if in_k >= 3:
                s -= 2                     # the joint under each course
            elif j != j_left:
                s -= 2                     # the joint between stones
            elif in_k < 1:
                s += 1                     # each stone's lit top
            img[y, x] = c("stone", s)
    # the ledge's front lip catches the light
    for x in range(W):
        dx = x + 0.5 - CX
        if abs(dx) <= RP:
            y = int(round(PL_TOP + e(dx, RP)))
            img[y, x] = c("stone", 4 if dx < RP * 0.5 else 3)

    # ------------------------------------------------------------ the tower: a fieldstone drum
    for x in range(W):
        dx = x + 0.5 - CX
        if abs(dx) > R:
            continue
        et = e(dx, R)
        n = dx / R
        theta = math.asin(max(-1.0, min(1.0, n)))
        theta_l = math.asin(max(-1.0, min(1.0, (dx - 1) / R)))
        lit = lambert(n)
        for y in range(int(TOP_C + et) - 1, int(round(PL_TOP + et)) + 1):
            d = y - (TOP_C + et)       # rows down the wall along the curved courses
            k = int(d // COURSE)
            in_k = d - COURSE * k
            span = 0.30 + 0.22 * h2(k, 1, 9)            # stone widths vary course by course
            off = h2(k, 2, 9)
            j = math.floor((theta + 2) / span + off)
            jl = math.floor((theta_l + 2) / span + off)
            s = int(round(0.9 + 2.3 * lit))
            if h2(k, j, 4) < 0.18:
                s -= 1                                   # a darker field stone here and there
            if in_k >= COURSE - 1:
                s = min(s, 2) - 1                        # the bed joint
            elif j != jl:
                s = min(s, 2) - 1                        # the head joint
            elif in_k < 1:
                s += 1
            img[y, x] = c("stone", s)
        # the tower's foot sits on the ledge: a dark seam
        y = int(round(PL_TOP + et))
        img[y, x] = c("stone", 1 if lit > 0.3 else 0)

    # ------------------------------------------------------------ the hay hatch
    x0, y0, x1, y1 = HATCH
    for y in range(y0 - 2, y1 + 1):                   # a limewashed reveal round the opening
        for x in range(x0 - 1, x1 + 2):
            img[y, x] = c("limewash", 5 if x < x0 + 3 else 4 if x < x1 else 3)
    for y in range(y0, y1 + 1):                       # ledged oak planks, vertical, shut
        for x in range(x0, x1 + 1):
            k = (x - x0) % 3
            s = 4 if k == 0 else 3 if k == 1 else 2
            if x > (x0 + x1) // 2 + 2:
                s -= 1
            img[y, x] = c("siding", s)
        img[y, x0] = c("siding", 1)
        img[y, x1] = c("siding", 1)
    for ly in (y0 + 2, y1 - 2):                       # two ledges and the strap hinges on them
        img[ly, x0 + 1:x1] = c("siding", 5)
        img[ly + 1, x0 + 1:x1] = c("siding", 2)
        for x in range(x0, x0 + 7):
            img[ly, x] = c("stone", 3 if x < x0 + 6 else 2)
            img[ly + 1, x] = c("stone", 1)
        img[ly, x0 - 1] = c("stone", 0)               # the pintle in the reveal
    img[(y0 + y1) // 2, x1 - 2:x1] = c("siding", 6)   # a wooden turn button latch
    img[(y0 + y1) // 2 + 1, x1 - 2:x1] = c("siding", 1)
    for x in range(x0 - 3, x1 + 4):                   # the oak lintel, proud
        img[y0 - 4, x] = c("siding", 5 if x < x1 else 4)
        img[y0 - 3, x] = c("siding", 3)
        img[y0 - 2, x] = c("siding", 1)
    for x in (x0 - 2, x1 + 2):
        img[y0 - 3, x] = c("siding", 6)                # peg heads
    for x in range(x0 - 2, x1 + 3):                   # the stone sill
        img[y1 + 1, x] = c("stone", 4 if x < x1 else 3)
        img[y1 + 2, x] = c("stone", 1)
    for (hx, hy) in ((x0 + 3, y1 + 3), (x0 + 6, y1 + 3), (x0 + 4, y1 + 4)):
        img[hy, hx] = c("thatch", 5)                  # a few hay wisps under the sill

    # ------------------------------------------------------------ the cap: a cone of oak shingle
    depth = np.full((H, W), -9.0)
    cone_s = np.zeros((H, W))
    cone_t = np.zeros((H, W))
    NS, NT = 600, 720
    for i in range(NS + 1):
        s = i / NS                                    # 0 at the tip, 1 at the eave
        for jj in range(NT):
            th = (jj / NT) * 2 * math.pi - math.pi    # 0 faces the viewer
            x = CX + s * RC * math.sin(th)
            y = TIP + s * (TOP_C - TIP) + s * K * RC * math.cos(th)
            xi, yi = int(math.floor(x)), int(math.floor(y))
            if 0 <= xi < W and 0 <= yi < H and math.cos(th) > depth[yi, xi]:
                depth[yi, xi] = math.cos(th)
                cone_s[yi, xi] = s
                cone_t[yi, xi] = th
    cap = depth > -9
    NC = 10                                           # shingle courses tip to eave
    for y in range(H):
        for x in range(W):
            if not cap[y, x]:
                continue
            s, th = cone_s[y, x], cone_t[y, x]
            n = math.sin(th)
            lit = lambert(n) - 0.08 * (1 - s)
            lev = 2 if lit > 0.82 else 1 if lit > 0.5 else 0
            k = min(NC - 1, int(s * NC))
            within = s * NC - k
            count = max(5, int(round(2 * math.pi * RC * (k + 1) / NC / 4.5)))
            a = (th + math.pi) / (2 * math.pi) * count + 0.5 * k
            j = int(math.floor(a))
            r = h2(k, j % count, 13)
            tone = "silver" if r < 0.28 else "newer" if r > 0.9 else "oak"
            ramp, base = {"oak": ("bark", 4), "silver": ("timber", 2), "newer": ("siding", 3)}[tone]
            v = base + lev - (1 if n > 0.72 else 0)       # the far shade turns darker still
            if within > 0.78:
                v = None                              # the butt shadow under the course
            elif a - j < count / 360 * 6 and lev < 2 and k > 1:
                v = base + lev - 1                    # a joint, faint on the lit side
            img[y, x] = c("timber", 2 if lev == 2 else 1) if v is None else c(ramp, v)
    # the eave: the last course's lit butts, a dark drip edge under them
    for x in range(W):
        col = np.nonzero(cap[:, x])[0]
        if not len(col):
            continue
        b = col.max()
        dx = x + 0.5 - CX
        lit = lambert(dx / RC)
        img[b, x] = c("timber", 0)
        img[b - 1, x] = c("bark", 6 if lit > 0.8 else 5 if lit > 0.45 else 4)
        for d in (1, 2):                              # the cap's shadow on the tower's top
            y = b + d
            if y < H and img[y, x] and px.RAMP_OF[img[y, x]] == "stone":
                img[y, x] = c("stone", 1 if d == 1 or lit < 0.5 else 2)

    # ------------------------------------------------------------ the carved Brimmer finial
    # a collar on the tip, a turned neck, a carved ball with a band, a small acorn point
    rows = {
        TIP - 1: (-3, 3), TIP - 2: (-2, 2), TIP - 3: (-1, 1), TIP - 4: (-1, 1),
        TIP - 5: (-2, 2), TIP - 6: (-3, 3), TIP - 7: (-3, 3), TIP - 8: (-3, 3), TIP - 9: (-2, 2),
        TIP - 10: (-1, 1), TIP - 11: (-1, 1), TIP - 12: (0, 0),
    }
    for y, (l, r) in rows.items():
        for x in range(int(CX) + l - 1, int(CX) + r):
            k = x - (int(CX) + l - 1)
            wdt = r - l
            s = 6 if k == 0 and wdt > 0 else 5 if k < wdt / 2 else 3 if k < wdt else 2
            if y == TIP - 7:
                s = 2 if k else 4                     # the carved band round the ball
            img[y, x] = c("siding", s)
    img[TIP, int(CX) - 4:int(CX) + 3] = c("siding", 2)    # the collar's shadow on the cone

    # ------------------------------------------------------------ a hay fork against the plinth
    fx0, fy0, fx1, fy1 = 44, FOOT, 40, 92                 # the handle, foot to top
    n = fy0 - fy1
    for kk in range(n + 1):
        y = fy0 - kk
        x = int(round(fx0 + (fx1 - fx0) * kk / n))
        if 0 <= x < W:
            img[y, x] = c("siding", 4 if kk % 7 else 3)
            if x + 1 < W:
                img[y, x + 1] = c("siding", 2)
    for tx in (38, 40, 42):                               # the head and three tines, upward
        for y in range(fy1 - 6, fy1 - 1):
            img[y, tx + (1 if y < fy1 - 4 and tx == 42 else 0) - (1 if y < fy1 - 4 and tx == 38 else 0)] = \
                c("stone", 3 if tx == 38 else 2)
    img[fy1 - 1, 38:44] = c("stone", 1)
    img[fy1, 38:44] = c("stone", 2)

    # ------------------------------------------------------------ outline
    op = img > 0
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    return img, cap, cone_s, cone_t


def snow(a, cap, cone_s, cone_t):
    """Snow as shape: the cap covered above a bare band at the eave (lawn 7 on the lit side, 6 in
    the middle, 5 on the shade side, a jagged lower edge), a cap on the finial, the plinth's
    ledge and the hatch sill. Lawn is white in home-winter; the shingles keep their colour."""
    out = a.copy()
    for y in range(H):
        for x in range(W):
            if not cap[y, x] or not a[y, x] or px.STEP_OF[a[y, x]] == 0:
                continue
            s, th = cone_s[y, x], cone_t[y, x]
            edge = 0.78 - (0.06 if (x // 3) % 3 == 0 else 0) + 0.04 * h2(x // 2, 0, 21)
            if s > edge:
                continue
            n = math.sin(th)
            if abs(n) > 0.96:
                continue                              # the silhouette keeps a shingle rim
            out[y, x] = c("lawn", 7 if n < -0.15 else 6 if n < 0.35 else 5)
    # a shade ring under the snow's lower edge so the eave band reads
    for x in range(W):
        col = [y for y in range(H) if out[y, x] and px.RAMP_OF[out[y, x]] == "lawn"]
        if col:
            b = max(col)
            out[b, x] = c("lawn", 4)
    # the finial's top
    for x in range(int(CX) - 1, int(CX) + 1):
        out[TIP - 12, x] = c("lawn", 7)
    out[TIP - 8, int(CX) - 3:int(CX) + 1] = c("lawn", 7)
    # the plinth's ledge (rows above its lit lip, outside the tower) and the hatch sill
    for x in range(W):
        dx = x + 0.5 - CX
        if abs(dx) > RP - 0.5:
            continue
        lip = int(round(PL_TOP + e(dx, RP)))
        for y in range(int(math.floor(PL_TOP - e(dx, RP))), lip + 1):
            if abs(dx) < R and y < PL_TOP + e(dx, R) + 1:
                continue                              # the tower's own stones
            if a[y, x] and px.RAMP_OF[a[y, x]] == "stone" and px.STEP_OF[a[y, x]] >= 3:
                out[y, x] = c("lawn", 7 if dx < R * 0.4 else 5)
    x0, y0, x1, y1 = HATCH
    out[y1 + 1, x0 - 2:x1 + 3] = c("lawn", 7)
    out[y0 - 5, x0 - 3:x1 + 4] = c("lawn", 7)          # a thin cap on the lintel
    return out


a, cap, cs, ct = build()
px.write_indexed(a, os.path.join(HERE, "silo.png"))
px.write_indexed(snow(a, cap, cs, ct), os.path.join(HERE, "silo-winter.png"))
x0, y0, x1, y1 = HATCH
spec = {
    "comment": "Silo (note 137, F3sa, ruling 6), objects/silo.png and silo-winter.png. A round "
    "fieldstone tower on the fieldstone plinth under a conical oak shingle cap with a carved "
    "Brimmer finial; one state, no door: it is filled through the hay hatch high on the tower. "
    "All numbers in the picture's pixels. The bottom 48 rows (76 to 123) are the 3 by 3 tile "
    "footprint, 48 wide, all solid; the tower and cap rise above it to row 0 (the finial's tip, "
    "124 px above the ground, the base barn's ridge is 120). Anchor bottom centre. No overhang "
    "past the footprint's width. The seed (silo-seed.py) is the source until the F3sb shape pass.",
    "width": W,
    "height": H,
    "anchor": {"x": 24, "y": 123},
    "solid": {"x": 0, "y": 76, "w": 48, "h": 48},
    "footprint": {"w": 3, "h": 3},
    "hatch": {"x": x0, "y": y0, "w": x1 - x0 + 1, "h": y1 - y0 + 1},
    "capEave": {"y": TOP_C, "r": RC},
    "finialTip": {"x": 23, "y": 0},
}
with open(os.path.join(HERE, "silo-spec.json"), "w") as f:
    json.dump(spec, f, indent=2)
    f.write("\n")
print("wrote silo and silo-winter", a.shape)

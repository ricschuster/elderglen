"""Seed only (the PNG is the source, ADR 0018): run once, then refine by hand with px.
Spring pond (style target v8 water round, note 116 "Water"): the swatch, the mask sheet
with the bank and shelf drawn in, the stamps and the compose stamp list.

    python3 terrain/legacy/water-seed.py [swatch|masks]     (from art-source/)

Swatch (terrain/water-spring-swatch.png, 64 by 64, seamless on 16): open surface on X3,
short shallow diagonal ripple marks (X5 tail, X6 head) and X4 sheen lenses, all kept
inside the 16 px windows so any window tiles with any other and a piece never shows half
a mark.

Masks (terrain/water-spring-mask.png): one layer. The water piece holds the whole pond
edge inside the water cells' own half: from the land in, a raised bank of rounded earth
lumps (dirt and earth ramps, lit top left), an X0 ink line, a dotted X7 foam line, a
stone shelf in the shallows (X5 over stone shapes, X4 crevices, X6 glints), then open
water (U4: the swatch, as in every ground mask). Mask pixels on the water, stone, dirt
and earth ramps are literal (px compose --literal). Every band is a level of one
distance field t, so they join across every piece seam: t = min(distance to land,
R - distance to the water core E), E the water at least R from land; the second term
rounds the water's outer corners, the first its inner ones. The lumps and stones are
Voronoi cells of point sets periodic on 16 px (a piece's own pixel = map pixel mod 16),
so they match across seams too. Edge variants differ by stamps (lumps, reeds). The bands fit in the 8 px half of
the water cell (a full piece has none), so bank, ink and shelf share those 8 px, and
the grass fringe covers 1 to 3 px of the bank."""
import json
import os
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import px  # noqa: E402

OUT = os.path.abspath(os.path.join(HERE, ".."))
STAMPS = os.path.abspath(os.path.join(HERE, "..", "..", "stamps"))
C = 16
PAD = 8
RULES = px.load_rules()
BITS = RULES["corner_bits"]
PLAIN = {v: k for k, v in RULES["pieces"].items()}
DIAG = [d["name"] for d in RULES["diagonal"]["pieces"].values()]
EDGES = ["edge-top", "edge-bottom", "edge-left", "edge-right"]
R = 8.0     # corner rounding: the water core is the water at least R px from land; a core
#             under 16 px (a one tile 45 degree inlet, whose core is a few dots) is dropped
BANK = 3.0  # bank width (distance from land), before the lumps
BULGE = 0.9  # a lump pushes the bank edge out by up to this, the gaps pull it in
SHELF = 3.2  # the shelf after the ink line (the foam row included)


def tok(t):
    return px.TOKEN_INDEX[t]


def h01(*k):
    return zlib.crc32(repr(k).encode()) / 2 ** 32


# ---- swatch ------------------------------------------------------------------------------
def torus_noise(n, cells, seed):
    """Smooth value noise on an n by n torus, `cells` lattice cells across."""
    lat = np.array([[h01(seed, i, j) for i in range(cells)] for j in range(cells)])
    yy, xx = np.mgrid[0:n, 0:n] / (n / cells)
    ix, iy = np.floor(xx).astype(int), np.floor(yy).astype(int)
    tx, ty = xx - ix, yy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a = lat[iy % cells, ix % cells]
    b = lat[iy % cells, (ix + 1) % cells]
    c = lat[(iy + 1) % cells, ix % cells]
    d = lat[(iy + 1) % cells, (ix + 1) % cells]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def swatch():
    """X3 surface with X4 sheen lenses (stacked horizontal dashes) and ripple marks, all
    kept off the 16 px window lines: the window edges stay X3, so any window pairs with
    any other (px wrap), and the marks are sparse enough that the quiet lines do not read
    as a lattice. Smooth X3/X4 zones failed the any-window seam test."""
    n = 64
    img = np.full((n, n), tok("X3"), np.uint8)
    lens = [[(1, 4)], [(0, 5), (2, 3)], [(1, 3), (0, 6), (2, 3)], [(0, 4), (3, 5)],
            [(2, 2), (0, 7), (1, 4)], [(0, 3)]]
    k = 0
    for wy in range(4):
        for wx in range(4):
            busy = np.zeros((16, 16), bool)
            for tries in range(40):
                k += 1
                shape = lens[int(h01("lens", k) * len(lens))]
                w = max(o + ln for o, ln in shape)
                hgt = len(shape)
                x0 = 1 + int(h01("lx", k) * (15 - w))
                y0 = 1 + int(h01("ly", k) * (15 - hgt))
                box = busy[max(0, y0 - 1):y0 + hgt + 1, max(0, x0 - 1):x0 + w + 1]
                if box.any():
                    continue
                for r, (o, ln) in enumerate(shape):
                    img[wy * 16 + y0 + r, wx * 16 + x0 + o:wx * 16 + x0 + o + ln] = tok("X4")
                busy[y0:y0 + hgt, x0:x0 + w] = True
                if busy.mean() > 0.16 + 0.26 * h01("dens", wx, wy):
                    break
    # ripple marks: a shallow diagonal rising to the right, X5 tail, X6 head
    shapes = [
        [(0, 0, "X5"), (1, 0, "X5"), (2, -1, "X6"), (3, -1, "X6")],
        [(0, 0, "X5"), (1, 0, "X5"), (2, 0, "X5"), (3, -1, "X6"), (4, -1, "X6")],
        [(0, 0, "X5"), (1, -1, "X6"), (2, -1, "X6")],
        [(0, 0, "X5"), (1, 0, "X5"), (2, -1, "X5"), (3, -1, "X6"), (4, -2, "X6")],
    ]
    k = 0
    for wy in range(4):
        for wx in range(4):
            for m in range(1 + (h01("two", wx, wy) > 0.55)):
                k += 1
                sh = shapes[int(h01("shape", k) * len(shapes))]
                w = max(p[0] for p in sh)
                x0 = wx * 16 + 1 + int(h01("x", k) * (14 - w))
                y0 = wy * 16 + 3 + int(h01("y", k) * 11)
                if m and abs(x0 - (wx * 16 + 8)) < 3:
                    continue
                for dx, dy, c in sh:
                    img[y0 + dy, x0 + dx] = tok(c)
    return img


# ---- masks -------------------------------------------------------------------------------
def core(name, ground="water"):
    n = C + 2 * PAD
    v, u = np.mgrid[-PAD:C + PAD, -PAD:C + PAD]
    base = name.split("-v")[0] if "-v" in name else name
    if base.startswith("diag-"):
        return px.diagonal_shape(base, RULES["diagonal"]["offset"].get(ground, 0), u, v)
    b = PLAIN[base]
    cu, cv = np.clip(u, 0, C - 1), np.clip(v, 0, C - 1)
    right, low = cu >= C // 2, cv >= C // 2
    g = np.zeros((n, n), bool)
    for bit, (r, lo) in (("tl", (False, False)), ("tr", (True, False)),
                         ("bl", (False, True)), ("br", (True, True))):
        if b & BITS[bit]:
            g |= (right == r) & (low == lo)
    return g


def dist_to(g):
    """Euclidean distance from every canvas pixel to the nearest True pixel (inf if none)."""
    pts = np.argwhere(g)
    if not len(pts):
        return np.full(g.shape, np.inf)
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    d2 = (yy[..., None] - pts[:, 0]) ** 2 + (xx[..., None] - pts[:, 1]) ** 2
    return np.sqrt(d2.min(-1))


def periodic_points(seed, k, jitter):
    """A jittered k by k grid of points on the 16 px torus: (x, y, hash) tuples."""
    out = []
    spacing = C / k
    for j in range(k):
        for i in range(k):
            off = (spacing / 2) * (j % 2)  # rows offset half a step: a looser hex grid
            x = (i * spacing + off + (h01(seed, "x", i, j) - 0.5) * jitter) % C
            y = (j * spacing + (h01(seed, "y", i, j) - 0.5) * jitter) % C
            out.append((x, y, h01(seed, "h", i, j)))
    return out


def voronoi(points, u, v):
    """Per pixel (canvas coords u, v in piece pixels): nearest point on the torus, as
    (dx, dy from it, distance, second distance, point hash)."""
    best = None
    for x, y, hh in points:
        for ox in (-C, 0, C, 2 * C):
            for oy in (-C, 0, C, 2 * C):
                dx, dy = u - (x + ox), v - (y + oy)
                d = np.hypot(dx, dy)
                if best is None:
                    best = [dx, dy, d, np.full(d.shape, np.inf), np.full(d.shape, hh)]
                    continue
                closer = d < best[2]
                second = np.where(closer, best[2], np.minimum(best[3], d))
                best = [np.where(closer, dx, best[0]), np.where(closer, dy, best[1]),
                        np.where(closer, d, best[2]), second, np.where(closer, hh, best[4])]
    return best


LUMPS = periodic_points("lump", 3, 2.6)
STONES = periodic_points("stone", 3, 2.2)


def water_mask(name):
    g = core(name)
    n = g.shape[0]
    if g.all():
        return np.full((C, C), tok("U4"), np.uint8)
    v, u = np.mgrid[-PAD:C + PAD, -PAD:C + PAD].astype(float)
    dl = dist_to(~g)
    e = g & (dl >= R)
    t = np.minimum(dl, R - dist_to(e)) if e.sum() >= 16 else dl
    # lumps: each bank pixel belongs to its nearest lump centre; near the centre the
    # bank reaches further into the water, between lumps it notches in
    ldx, ldy, ld, ld2, lh = voronoi(LUMPS, u, v)
    rad = 2.6 + 1.0 * lh
    bulge = BULGE * (1 - np.clip(ld / rad, 0, 1.4) ** 2)
    edge = BANK + bulge
    bank = g & (t < edge)
    ink = g & ~bank & (t < edge + 1.0)
    # the ink must close the bank off: any water pixel 4-touching bank is ink
    near_bank = np.zeros_like(bank)
    near_bank[1:] |= bank[:-1]
    near_bank[:-1] |= bank[1:]
    near_bank[:, 1:] |= bank[:, :-1]
    near_bank[:, :-1] |= bank[:, 1:]
    ink |= g & ~bank & near_bank
    shelf = g & ~bank & ~ink & (t < edge + 1.0 + SHELF)
    out = np.full((n, n), 0, np.uint8)
    out[g] = tok("U4")
    # shelf: stones as Voronoi cells, X5 body, X4 in the crevices, X6 glint top left
    sdx, sdy, sd, sd2, sh = voronoi(STONES, u, v)
    out[shelf] = tok("X5")
    crev = shelf & (sd2 - sd < 0.7) & (sdy > -0.5)  # crevices on the lower sides only
    out[crev] = tok("X4")
    glint = shelf & ~crev & (sdx < -0.3) & (sdy < -0.3) & (sd < 1.9) & (sd > 0.9)
    out[glint] = tok("X6")
    # foam: the water pixels touching the ink, dotted in 2 by 2 blocks
    near_ink = np.zeros_like(ink)
    near_ink[1:] |= ink[:-1]
    near_ink[:-1] |= ink[1:]
    near_ink[:, 1:] |= ink[:, :-1]
    near_ink[:, :-1] |= ink[:, 1:]
    iu, iv = (u.astype(int) % C), (v.astype(int) % C)
    foam = shelf & near_ink & (((iu // 2) + (iv // 2)) % 2 == 0)
    out[foam] = tok("X7")
    out[ink] = tok("X0")
    # bank: lumps lit top left, shaded bottom right; a darker face just over the ink
    s = -(ldx * 0.6 + ldy * 0.7) / rad
    lit = bank & (s > 0.45)
    shade = bank & (s < -0.35)
    body = bank & ~lit & ~shade
    out[body] = np.where(lh[body] > 0.5, tok("Y1"), tok("D2"))
    out[lit] = tok("D3")
    out[shade] = tok("D1")
    below_ink = np.zeros_like(ink)
    below_ink[:-1] = ink[1:]
    out[bank & below_ink] = tok("D1")
    seam = bank & (ld2 - ld < 0.7) & ~lit  # the gap between two lumps
    out[seam] = tok("D1")
    return out[PAD:PAD + C, PAD:PAD + C]


def names():
    base = list(RULES["pieces"].values()) + DIAG
    out = list(base)
    out += [e + "-v2" for e in EDGES] + [e + "-v3" for e in EDGES]
    out += [d + "-v2" for d in DIAG]
    out += [f"full-v{k}" for k in range(2, 7)]
    return out


# ---- stamps ------------------------------------------------------------------------------
STAMP_ART = {
    # a lily pad: leaf ramp, notch on the right, lit top left, a pale flower bud
    "water-lily": ["..L4L4L3....", "L4L5L4L3L3..", "L4L4L3L3....", "..L3L2L2L2..",
                   "....L2L2...."],
    "water-lily-bud": ["..A5..", "A4A5A4", "..A3.."],
    # reed base: three dark stems rising from the bank edge
    "water-reed": ["..C3....", "..C3..C4", "C2C3..C3", "C2C2C2C2", "L1L1L1.."],
    "water-ripple": ["....X6X6", "X5X5X6..", ],
    "bank-lump": ["..D3D3..", "D3D3Y1D2", "Y1D2D2D1", "..D1D1.."],
}


def write_stamps():
    for k, rows in STAMP_ART.items():
        w = len(rows[0]) // 2
        a = np.zeros((len(rows), w), np.uint8)
        for y, r in enumerate(rows):
            for x in range(w):
                t = r[2 * x:2 * x + 2]
                if t != "..":
                    a[y, x] = tok(t)
        px.write_indexed(a, os.path.join(STAMPS, k + ".png"))


def stamp_lines(cells):
    """Edge variants: a bank lump stamp on -v2, a reed clump on -v3; full variants get a
    lily pad or a ripple (left in the list for hand moves)."""
    lines = ["# Water stamps (seeded by legacy/water-seed.py; edit by hand from now on).",
             "# cell: stamp.png x y [shift], coordinates in the cell"]
    for name, m in cells.items():
        base, k = px.split_variant(name)
        if base in EDGES and k:
            bank = np.isin(m, [tok(t) for t in ("D1", "D2", "D3", "Y1")])
            ys, xs = np.nonzero(bank)
            if not len(ys):
                continue
            cx = int(np.clip(xs.mean(), 3, 10)) if base in ("edge-left", "edge-right") else 4 + int(h01(name) * 6)
            cy = int(np.clip(ys.mean(), 3, 10)) if base in ("edge-top", "edge-bottom") else 4 + int(h01(name, 1) * 6)
            if k == 1:
                lines.append(f"{name}: ../stamps/bank-lump.png {cx - 2} {cy - 2}")
            else:
                lines.append(f"{name}: ../stamps/water-reed.png {cx - 2} {cy - 3}")
    lines.append("full-v3: ../stamps/water-lily.png 2 5")
    lines.append("full-v3: ../stamps/water-lily-bud.png 4 5")
    lines.append("full-v4: ../stamps/water-ripple.png 6 9")
    lines.append("full-v5: ../stamps/water-ripple.png 3 4")
    lines.append("full-v6: ../stamps/water-ripple.png 8 3")
    return lines


def main():
    what = sys.argv[1:] or ["swatch", "masks"]
    if "swatch" in what:
        px.write_indexed(swatch(), os.path.join(OUT, "water-spring-swatch.png"))
        print("wrote water-spring-swatch.png")
    if "masks" in what:
        ns = names()
        cells = {n: water_mask(n) for n in ns}
        per = 16
        rows = -(-len(ns) // per)
        sheet = np.zeros((rows * C, per * C), np.uint8)
        for k, n in enumerate(ns):
            sheet[(k // per) * C:(k // per + 1) * C, (k % per) * C:(k % per + 1) * C] = cells[n]
        px.write_indexed(sheet, os.path.join(OUT, "water-spring-mask.png"))
        with open(os.path.join(OUT, "water-spring-mask.json"), "w") as f:
            json.dump({"cell": [C, C], "names": ns}, f, indent=2)
            f.write("\n")
        write_stamps()
        with open(os.path.join(OUT, "water-spring-stamps.list"), "w") as f:
            f.write("\n".join(stamp_lines(cells)) + "\n")
        print(f"wrote water-spring-mask.png ({len(ns)} cells), stamps and list")


if __name__ == "__main__":
    main()

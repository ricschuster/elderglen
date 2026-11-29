"""Seed only (the PNG is the source, ADR 0018): run once, then refine by hand with px.
Spring edge masks and compose stamp lists for note 116 step 4 (how the pieces are made,
items 2 and 3).

    python3 terrain/legacy/mask-seed.py      (from art-source/)

Writes, in terrain/: <ground>-spring-mask.png plus its name file for grass, path, tilled,
earth (full only, the base) and zone (the 15 plain shapes, tone zones), and
<ground>-spring-stamps.list for grass, path and tilled; the stamps go in stamps/.

Geometry (look A, note 115): a piece is 16 by 16 on a cell corner, each 8 by 8 quadrant
one cell. Diagonal cells cut at 45 degrees through pixel centres so a diagonal run is an
exact pixel staircase: with d = v - u and s = u + v (pixel indices), diag-corner-bl is
d >= 8, diag-corner-tr d <= -8, diag-corner-tl s <= 7, diag-corner-br s >= 23, every
inner corner the complement of the outer corner of the same name and each join the
complement of its across pair, so two ground types meeting at a spot always fit.

grass:  the core plus a fringe of blade tips: tips grow from edge pixels whose hash is
        a local maximum (so they stand apart), 1 to 3 px long, 1 px wide, straight
        out, upright where they can (so diagonals get vertical tips); the
        dirt within 2 px of the core (and beside a tip) is the shade mask (U0, rule 5).
path:   the core with a ragged worn edge: about 1 in 6 edge pixels bitten off, 1 in 7
        added just outside.
tilled: the core; the outer ring U6 (two steps up the soil ramp at compose), the next U5:
        rule 13's soft two step edge into the dirt.
zone:   the core with a graded 4 px ordered dither along its inner edge (v7 rule 3).
Edge variants: -v2 and -v3 of the four straight edges (another fringe or wear seed and
other stamps); grass full-v2 to full-v4, path and earth full-v2 and -v3."""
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
RULES = px.load_rules()
BITS = RULES["corner_bits"]
PLAIN = {v: k for k, v in RULES["pieces"].items()}  # name to corner mask
DIAG = [d["name"] for d in RULES["diagonal"]["pieces"].values()]
EDGES = ["edge-top", "edge-bottom", "edge-left", "edge-right"]


def tok(t):
    return px.TOKEN_INDEX[t]


def h01(*k):
    """Stable hash of ints and strings to [0, 1)."""
    return zlib.crc32(repr(k).encode()) / 2 ** 32


def core(name, pad=8):
    """Ground of a piece on a (16 + 2 pad) square canvas: the piece and the cells (or the
    diagonal line) continued past its edges, so distances near a seam come out right."""
    n = C + 2 * pad
    v, u = np.mgrid[-pad:C + pad, -pad:C + pad]
    base = name.split("-v")[0] if "-v" in name else name
    if base.startswith("diag-"):
        d, s = v - u, u + v
        corner = {"corner-bl": d >= 8, "corner-tr": d <= -8,
                  "corner-tl": s <= 7, "corner-br": s >= 23}
        kind = base[5:]
        if kind.startswith("corner-"):
            return corner[kind]
        if kind.startswith("inner-"):
            return ~corner["corner-" + kind[6:]]
        if kind == "join-tlbr":
            return ~(corner["corner-tr"] | corner["corner-bl"])
        return ~(corner["corner-tl"] | corner["corner-br"])
    b = PLAIN[base]
    cu, cv = np.clip(u, 0, C - 1), np.clip(v, 0, C - 1)
    right, low = cu >= C // 2, cv >= C // 2
    g = np.zeros((n, n), bool)
    for bit, (r, lo) in (("tl", (False, False)), ("tr", (True, False)),
                         ("bl", (False, True)), ("br", (True, True))):
        if b & BITS[bit]:
            g |= (right == r) & (low == lo)
    return g


def nearest(g):
    """Per canvas pixel: Euclidean distance to the nearest True pixel and its index."""
    pts = np.argwhere(g)
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    d2 = (yy[..., None] - pts[:, 0]) ** 2 + (xx[..., None] - pts[:, 1]) ** 2
    k = d2.argmin(-1)
    return np.sqrt(d2.min(-1)), pts[k]


def crop(a, pad=8):
    return a[pad:pad + C, pad:pad + C]


def tip_length(r):
    return 0 if r < 0.3 else 1 if r < 0.6 else 2 if r < 0.88 else 3


def grass_mask(name, seed):
    g = core(name)
    if g.all():
        return np.full((C, C), tok("U4"), np.uint8), []
    dist, _ = nearest(g)
    n = g.shape[0]
    out4 = {}
    for y, x in zip(*np.nonzero(g)):
        dirs = [(dy, dx) for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if 0 <= y + dy < n and 0 <= x + dx < n and not g[y + dy, x + dx]]
        if dirs:
            out4[(y, x)] = dirs
    r = {q: h01("tip", seed, int(q[0]), int(q[1])) for q in out4}
    # a tip grows from an edge pixel whose hash beats its edge neighbours (8 around), so
    # tips stand apart (about one edge pixel in three) instead of merging into a band;
    # it grows straight out, up or down where it can (blades stand upright, so a
    # diagonal edge gets vertical tips too), else sideways
    tip = np.zeros_like(g)
    ends = []
    for (y, x), dirs in out4.items():
        if any(r.get((y + dy, x + dx), -1) > r[(y, x)]
               for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx):
            continue
        vert = [d for d in dirs if d[1] == 0]
        pick = vert or dirs
        dy, dx = pick[int(h01("dir", seed, int(y), int(x)) * len(pick))]
        length = tip_length(0.3 + 0.7 * h01("len", seed, int(y), int(x)))
        if vert and len(dirs) > len(vert):  # on a 45 degree step the first pixel only
            length += 1                     # fills the notch, so the tip grows one more
        k = 0
        for k in range(1, length + 1):
            ty, tx = y + dy * k, x + dx * k
            if not (0 <= ty < n and 0 <= tx < n) or g[ty, tx]:
                k -= 1
                break
            tip[ty, tx] = True
        if k >= 2:
            ends.append((x + dx * k - 8, y + dy * k - 8))
    beside = np.zeros_like(tip)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        beside |= np.roll(np.roll(tip, dy, 0), dx, 1)
    lip = ~g & ~tip & ((dist <= 2.01) | (beside & (dist <= 3.5)))
    m = np.zeros(g.shape, np.uint8)
    m[lip] = tok("U0")
    m[g | tip] = tok("U4")
    # some tip ends take a lit stamp (compose stamps clip to the cell)
    ends = [(x, y) for x, y in ends if 0 <= x < C and 0 <= y < C
            and h01("lit", seed, x, y) < 0.55]
    return crop(m), ends


def path_mask(name, seed):
    g = core(name)
    m = np.zeros(g.shape, np.uint8)
    if g.all():
        return np.full((C, C), tok("U4"), np.uint8), []
    dist_out, _ = nearest(~g)  # inside: distance to the outside
    dist_in, _ = nearest(g)
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    bite = g & (dist_out <= 1.01)
    bump = ~g & (dist_in <= 1.01)
    keep = g.copy()
    for y, x in zip(*np.nonzero(bite)):
        if h01("bite", seed, int(y), int(x)) < 0.17:
            keep[y, x] = False
    for y, x in zip(*np.nonzero(bump)):
        if h01("bump", seed, int(y), int(x)) < 0.14:
            keep[y, x] = True
    m[keep] = tok("U4")
    edge = crop(bite)
    spots = [(x, y) for y in range(C) for x in range(C)
             if edge[y, x] and h01("peb", seed, x, y) < 0.06]
    return crop(m), spots


def tilled_mask(name, seed):
    g = core(name)
    if g.all():
        return np.full((C, C), tok("U4"), np.uint8), []
    dist_out, _ = nearest(~g)
    m = np.zeros(g.shape, np.uint8)
    m[g] = tok("U4")
    m[g & (dist_out <= 2.01)] = tok("U5")
    m[g & (dist_out <= 1.01)] = tok("U6")
    dist_in, _ = nearest(g)
    out = crop(~g & (dist_in > 1.01) & (dist_in <= 3.01))
    spots = [(x, y) for y in range(C) for x in range(C)
             if out[y, x] and h01("crumb", seed, x, y) < 0.05]
    return crop(m), spots


def zone_mask(name, _seed):
    g = core(name)
    if g.all():
        return np.full((C, C), tok("U4"), np.uint8), []
    dist_out, _ = nearest(~g)
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    # a 4 by 4 ordered dither, graded over 4 px: a quarter, then half, then three quarters
    # of the pixels. Pieces sit at spot * 16 - 8, so the pattern lines up across the map.
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
    level = bayer[yy % 4, xx % 4]
    need = np.where(dist_out <= 1.01, 4, np.where(dist_out <= 2.01, 8,
                    np.where(dist_out <= 4.01, 12, 16)))
    keep = g & (level < need)
    m = np.zeros(g.shape, np.uint8)
    m[keep] = tok("U4")
    return crop(m), []


def write_sheet(stem, cells):
    names = list(cells)
    rows = -(-len(names) // 16)
    sheet = np.zeros((rows * C, 16 * C), np.uint8)
    for k, n in enumerate(names):
        y, x = (k // 16) * C, (k % 16) * C
        sheet[y:y + C, x:x + C] = cells[n]
    png = os.path.join(OUT, f"{stem}-mask.png")
    px.write_indexed(sheet, png)
    with open(px.names_path(png), "w") as f:
        json.dump({"cell": [C, C], "names": names}, f, indent=2)
        f.write("\n")
    print(f"wrote {png} ({len(names)} cells)")


def stamp(name, rows):
    img = np.array([[tok(t) if t != ".." else 0 for t in r.split()] for r in rows], np.uint8)
    px.write_indexed(img, os.path.join(STAMPS, name))


def build(stem, maker, names, stamp_for):
    cells, lines = {}, []
    for n in names:
        m, spots = maker(n, n)
        cells[n] = m
        for (x, y) in spots:
            lines.append(f"{n}: {stamp_for(n, x, y)}")
    write_sheet(stem, cells)
    if lines:
        with open(os.path.join(OUT, f"{stem}-stamps.list"), "w") as f:
            f.write(f"# Compose stamps for {stem} (seeded by legacy/mask-seed.py; edit by "
                    "hand from now on).\n# cell: stamp x y shift (cell relative)\n")
            f.write("\n".join(lines) + "\n")


def main():
    stamp("tip-a.png", ["U5"])
    stamp("pebble-a.png", ["D4 N1", "N1 D1"])
    stamp("pebble-b.png", ["D4", "D1"])
    stamp("crumb-a.png", ["S1"])
    stamp("crumb-b.png", ["S2 S0"])
    plain = list(RULES["pieces"].values())
    shaped = plain + DIAG + [e + v for v in ("-v2", "-v3") for e in EDGES]
    build("grass-spring", grass_mask, shaped + ["full-v2", "full-v3", "full-v4"],
          lambda n, x, y: f"../stamps/tip-a.png {x} {y} {0 if h01('s', n, x, y) < .6 else -1}")
    build("path-spring", path_mask, shaped + ["full-v2", "full-v3"],
          lambda n, x, y: "../stamps/" + ("pebble-a.png" if h01("p", n, x, y) < .5
                                         else "pebble-b.png") + f" {x} {y} 0")
    build("tilled-spring", tilled_mask, shaped,
          lambda n, x, y: "../stamps/" + ("crumb-a.png" if h01("c", n, x, y) < .6
                                         else "crumb-b.png") + f" {x} {y} 0")
    build("earth-spring", grass_mask, ["full", "full-v2", "full-v3"], None)
    build("zone-spring", zone_mask, plain, None)


if __name__ == "__main__":
    main()

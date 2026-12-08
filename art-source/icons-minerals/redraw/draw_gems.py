"""IR9b: the other half of the `items-minerals` icons redrawn by the icon drawing rules (note 115):
cut gems, cabochons, tumbled stones, banded slabs, opals and the winter pearl, on the mineral
kit (`mineralkit.py`). `draw_minerals.py` imports `GEMS` from here, so one script builds all 69.

- Cut gems (16): each its own outline (round brilliant, oval, marquise, emerald cut, baguette,
  cushion, pear, princess, heart, trillion, kite, hexagon, long hexagon, octagon, Asscher, a two
  toned emerald cut), seen a little from above: a lit table, a ring of crown facets shaded by
  the way they face, the pavilion showing as a dark band under the bottom edge, a white glint.
  Brilliant cuts fan their crown in sectors; step cuts mitre it into rings along the edges.
- Cabochons (4): smooth lit domes with a curved shine and a dark rim; jade a thick pierced disc.
- Tumbled stones (7): lumpy lit pebbles, each its own outline and one mark.
- Banded slabs (5): a thick cut slice, a lit top face of tilted wavy bands over a dark edge face.
- Opals (2) and the winter pearl: smooth domes with colour flecks, a sphere with a warm bounce.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mineralkit as K  # noqa: E402
from mineralkit import I, dots, ell, lit, piece, poly, render, sparkle  # noqa: E402

dg = K.dg
N, SS = K.N, K.SS
XX, YY = dg.XX, dg.YY
LX, LY = -0.6, -0.8  # the light, from the top left


def mask(shape):
    return dg._shape(shape)[0]


def raster(col, outline, part=None, thr=0.45, seam=True):
    """Down sample a supersampled colour index array (-1 empty) to the icon by the most common
    colour per pixel, then outline the silhouette (and, with part ids, where a later part meets
    an earlier one) in the outline colour."""
    part = np.zeros(col.shape, int) if part is None else part
    cov = dg._down((col >= 0).astype(float))
    blk = col.reshape(N, SS, N, SS).transpose(0, 2, 1, 3).reshape(N, N, SS * SS)
    pblk = part.reshape(N, SS, N, SS).transpose(0, 2, 1, 3).reshape(N, N, SS * SS)
    a = np.zeros((N, N), np.uint8)
    own = np.full((N, N), -1)
    for y, x in zip(*np.nonzero(cov >= thr)):
        v = blk[y, x]
        ok = v >= 0
        a[y, x] = np.bincount(v[ok]).argmax()
        own[y, x] = np.bincount(pblk[y, x][ok]).argmax()
    out = a.copy()
    for y, x in zip(*np.nonzero(own >= 0)):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if not (0 <= xx < N and 0 <= yy < N) or own[yy, xx] < 0 or (seam and own[yy, xx] < own[y, x]):
                out[y, x] = I(*outline)
                break
    return out


def step_of(v, ramp):
    """A facing value to one of the four bands of ramp (name, o, d, m, l, s)."""
    name, o, d, m, l, s = ramp
    return I(name, s if v > 0.6 else l if v > 0.1 else m if v > -0.45 else d)


def lut(ramp):
    name, o, d, m, l, s = ramp
    return {k: I(name, st) for k, st in zip("odmls", (o, d, m, l, s))}


# ---- outlines ----

def ngon(cx, cy, rx, ry, n, rot=0.0):
    return [(cx + rx * math.cos(rot + 2 * math.pi * k / n), cy + ry * math.sin(rot + 2 * math.pi * k / n))
            for k in range(n)]


def turn(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def cut_rect(x0, y0, x1, y1, c):
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c),
            (x0, y0 + c)]


def superell(cx, cy, rx, ry, p=4.0, n=32):
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n
        c, s = math.cos(t), math.sin(t)
        out.append((cx + rx * math.copysign(abs(c) ** (2 / p), c), cy + ry * math.copysign(abs(s) ** (2 / p), s)))
    return out


def marquise(cx, cy, hl, hw, deg):
    pts = []
    for t in np.linspace(0, 2 * math.pi, 33)[:-1]:
        x = hl * math.cos(t)
        pts.append((cx + x, cy + hw * math.sin(t) * (1 - (x / hl) ** 2) ** 0.35))  # pointed at both ends
    return turn(pts, cx, cy, deg)


def pear(cx, cy, rx, ry, deg):
    pts = [(cx + rx * math.sin(t) * math.sin(t / 2) ** 1.3, cy - ry * math.cos(t)) for t in
           np.linspace(0, 2 * math.pi, 41)[:-1]]
    return turn(pts, cx, cy, deg)


def heart(cx, cy, sc):
    return [(cx + sc * 16 * math.sin(t) ** 3,
             cy - sc * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
            for t in np.linspace(0, 2 * math.pi, 49)[:-1]]


def centre(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def scaled(pts, k, dx, dy):
    cx, cy = centre(pts)
    return [(cx + (x - cx) * k + dx, cy + (y - cy) * k + dy) for x, y in pts]


# ---- cut gems ----

def gem(pts, ramp, cut="brill", sectors=8, rot=None, table=0.5, tshift=(-0.3, -0.4), pav=1.5, rings=2,
        glint=None, glint_size=1, table_shine=False, rim=True):
    """A cut gem with girdle outline pts, seen a little from above (see the module doc)."""
    c = lut(ramp)
    cx, cy = centre(pts)
    G = mask(("poly", pts))
    P = mask(("poly", [(x + 0.2, y + pav) for x, y in pts]))
    tpts = scaled(pts, table, *tshift)
    T = mask(("poly", tpts))
    col = np.full(XX.shape, -1, int)
    # the pavilion: the dark underside showing below the girdle, a little lighter at the left
    col[P] = np.where(XX[P] < cx - 2, c["m"], c["d"])
    # the crown facets
    if cut == "brill":
        w = 2 * math.pi / sectors
        r0 = rot if rot is not None else -math.pi / 2 - w / 2
        ang = np.arctan2(YY - cy, XX - cx)
        f = (ang - r0) / w
        k = np.floor(f)
        am = r0 + (k + 0.5) * w
        # neighbouring facets alternate a little so the ring reads as cut, not a smooth bevel
        v = np.cos(am) * LX + np.sin(am) * LY + np.where(k % 2 == 0, 0.4, -0.4)
    else:
        n = len(pts)
        best = np.full(XX.shape, 1e9)
        v = np.zeros(XX.shape)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            ex, ey = x1 - x0, y1 - y0
            ln = math.hypot(ex, ey)
            nx, ny = ey / ln, -ex / ln
            if (cx - x0) * nx + (cy - y0) * ny > 0:
                nx, ny = -nx, -ny
            d = -((XX - x0) * nx + (YY - y0) * ny)  # inside distance to this edge's line
            take = d < best
            best = np.where(take, d, best)
            v = np.where(take, nx * LX + ny * LY, v)
        # step rings: alternate a little lighter and darker inward
        inner = mask(("poly", scaled(pts, 0.5 + 0.5 * table, *[t * 0.5 for t in tshift])))
        v = v + np.where(inner, 0.25, -0.15) if rings >= 2 else v
    crown = np.where(v > 0.45, c["s"], np.where(v > -0.05, c["l"], np.where(v > -0.7, c["m"], c["d"])))
    col[G] = crown[G]
    # the table: flat and lit (optionally a shine stripe across it)
    tc = np.full(XX.shape, c["l"])
    col[T] = tc[T]
    if table_shine:
        stripe = T & (np.abs((XX - cx) + (YY - cy) + 1.6) < 0.9)
        col[stripe] = c["s"]
    a = raster(col, (ramp[0], ramp[1]))
    if rim:  # the table edge: a mid crease on its near side, a lit ridge on its far side
        tp = dg._down(T.astype(float)) > 0.5
        for y, x in zip(*np.nonzero(tp)):
            if any(not tp[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                if a[y, x] != c["o"]:
                    a[y, x] = c["m"] if (x + 0.5 - cx) + (y + 0.5 - cy) < 0 else c["s"]
    if glint:
        sparkle(a, glint[0], glint[1], ("limewash", 6), ("cream", 4), size=glint_size)
    return a


def recolour(a, frm, to, where):
    """Swap ramp frm for ramp to (same steps) on the pixels where(x, y) is true."""
    swap = {I(frm, st): I(to, st) for st in range(8) if (frm, st) in K.px.INDEX_OF and (to, st) in K.px.INDEX_OF}
    for y, x in zip(*np.nonzero(a)):
        if where(x, y) and a[y, x] in swap:
            a[y, x] = swap[a[y, x]]
    return a


def cinder_ruby():
    return gem(ngon(8, 7.2, 7.0, 6.2, 24), ("fruit", 0, 1, 2, 3, 4), sectors=8, glint=(5, 4))


def hoar_sapphire():
    return gem(turn(ngon(8, 7.4, 7.4, 5.4, 28), 8, 7.4, -30), ("azure", 0, 1, 2, 3, 4), sectors=8, glint=(6, 4))


def clover_peridot():
    return gem(marquise(8, 7.6, 7.6, 4.4, -28), ("lawn", 1, 3, 4, 5, 6), sectors=6, glint=(6, 6), table=0.45)


def gem_mid_a():
    # blue: an octagon step cut
    return gem(ngon(8, 7.2, 7.4, 6.6, 8, math.pi / 8), ("water", 1, 3, 4, 5, 6), cut="step", table=0.45,
               glint=(5, 4))

def crucible_alexandrite():
    a = gem(cut_rect(0.8, 2.4, 15.2, 12.6, 2.2), ("crop", 0, 1, 2, 3, 4), cut="step", table=0.42, glint=(5, 5))
    return recolour(a, "crop", "root", lambda x, y: x - y * 1.4 > 1)


def ember_topaz():
    # a standing emerald cut (a tall octagon), golden orange: amber shadows under gold lights
    a = gem(cut_rect(2.2, 0.4, 13.8, 14.0, 3.0), ("amber", 0, 1, 2, 3, 4), cut="step", table=0.4, glint=(6, 3))
    return recolour(a, "amber", "gold", lambda x, y: x + y < 15)


def gem_low_a():
    # rose red (gems.json colour): a cushion
    return gem(superell(8, 7.2, 7.0, 6.2, 7.0), ("cloth", 1, 2, 3, 4, 5), sectors=8, glint=(5, 4))

def drift_kunzite():
    return gem(pear(8.0, 8.0, 9.4, 7.0, 20), ("root", 1, 3, 4, 5, 5), sectors=8, table=0.48, glint=(7, 5),
               tshift=(-0.2, 0.0))


def gem_mid_b():
    return gem([(1.8, 1.4), (14.2, 1.4), (14.2, 13.4), (1.8, 13.4)], ("root", 0, 1, 2, 3, 4), cut="step",
               rings=1, table=0.36, glint=(5, 4))


def heartfire_diamond():
    return gem(heart(8, 7.0, 0.44), ("cloth", 1, 2, 3, 4, 5), sectors=8, table=0.42, tshift=(-0.2, 0.2),
               glint=(5, 4))


def northlight_spinel():
    return gem([(8, 0.4), (15.4, 13.4), (0.6, 13.4)], ("crop", 0, 2, 3, 4, 5), cut="step", rings=1, table=0.36,
               tshift=(0, 0.6), pav=1.4, glint=(7, 6))


def gem_high_a():
    # yellow gold, the deepest gem: a hexagon with pointed side corners and a six point star crown
    pts = [(0.4, 7.2), (4.2, 1.0), (11.8, 1.0), (15.6, 7.2), (11.8, 13.4), (4.2, 13.4)]
    a = gem(pts, ("gold", 0, 1, 2, 3, 4), sectors=6, rot=-math.pi / 3, table=0.42, glint=(6, 4), glint_size=2)
    # the star: crisp facet lines from each table corner out to its girdle corner
    for (gx, gy), (tx, ty) in zip(pts, scaled(pts, 0.42, -0.3, -0.4)):
        for k in range(1, 4):
            x, y = int(tx + (gx - tx) * k / 4), int(ty + (gy - ty) * k / 4)
            if a[y, x] not in (0, I("gold", 0)):
                a[y, x] = I("gold", 1 if gx + gy > 15 else 2)
    return a

def glacier_topaz():
    pts = [(8, 0.4), (13.2, 3.6), (13.2, 10.4), (8, 13.6), (2.8, 10.4), (2.8, 3.6)]
    return gem(pts, ("water", 3, 4, 5, 6, 7), cut="step", table=0.4, glint=(6, 4))


def gem_low_b():
    # green: an emerald cut, a tall step cut rectangle with cut corners
    return gem(cut_rect(2.6, 0.8, 13.4, 13.6, 2.6), ("leaf", 0, 2, 3, 4, 5), cut="step", table=0.42, glint=(6, 4))

def deepwater_aquamarine():
    return gem(cut_rect(1.6, 1.0, 14.4, 13.2, 1.2), ("sage", 0, 1, 2, 3, 4), cut="step", table=0.3, glint=(6, 5))


def diamond():
    """The kite: a brilliant seen side on, a crown of facets over a long pavilion to a point."""
    g, l = "glass", "limewash"
    A, B, C, D = (4.0, 1.4), (12.0, 1.4), (15.4, 5.6), (0.6, 5.6)
    tip = (8.0, 15.2)
    fs = [
        (poly(A, B, (10.2, 5.6), (5.8, 5.6)), (l, 6)),          # table
        (poly(D, A, (5.8, 5.6)), (g, 3)),                       # crown left
        (poly(B, C, (10.2, 5.6)), (g, 2)),                      # crown right
        (poly(D, (5.8, 5.6), tip), (g, 2)),                     # pavilion facets, left to right
        (poly((5.8, 5.6), (10.2, 5.6), tip), (g, 3)),
        (poly((10.2, 5.6), C, tip), (g, 1)),
    ]
    a = render([piece(fs, (g, 0), thr=0.4)])
    dots(a, [(x, 6) for x in range(2, 15)], ("glass", 1))  # the girdle line
    dots(a, [(6, 9), (7, 11), (5, 8)], (g, 3))
    dots(a, [(11, 8), (10, 10)], (g, 0))
    return sparkle(a, 5, 3, ("limewash", 6), ("cream", 4))


# ---- cabochons, opals and the pearl: smooth domes ----

def dome(cx, cy, rx, ry, ramp, base=1.2, ang=0.0):
    """A smooth dome on a flat base: the lit cap over a dark rim band shown below it."""
    name, o, d, m, l, s = ramp
    return render([piece([(ell(cx + 0.2, cy + base, rx, ry, ang), (name, d)),
                          (ell(cx, cy, rx, ry, ang), lit(name, d, m, l, s))], (name, o))])


def arc(a, cx, cy, r, t0, t1, c, sx=1.0):
    pts = {(int(round(cx + r * sx * math.cos(t))), int(round(cy + r * math.sin(t)))) for t in
           np.linspace(math.radians(t0), math.radians(t1), 24)}
    return dots(a, list(pts), c)


def keep_outline(a, colour):
    for y, x in zip(*np.nonzero(a)):
        if any(not (0 <= x + dx < N and 0 <= y + dy < N) or a[y + dy, x + dx] == 0
               for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            a[y, x] = I(*colour)
    return a


def bellows_sunstone():
    a = dome(8, 7.4, 7.0, 6.0, ("amber", 0, 1, 2, 3, 4))
    dots(a, [(9, 6), (6, 9), (11, 9), (8, 11), (12, 6), (5, 7), (10, 12)], ("gold", 4))  # glitter
    dots(a, [(10, 8), (7, 10)], ("cream", 4))
    arc(a, 8, 7.4, 4.6, 195, 255, ("cream", 4))
    return keep_outline(a, ("amber", 0))


def pale_moonstone():
    a = dome(8, 7.6, 7.4, 5.4, ("limewash", 1, 3, 4, 5, 6))
    for r, c in ((4.4, ("azure", 3)), (3.6, ("azure", 4)), (2.8, ("azure", 4))):  # the blue sheen inside
        arc(a, 8.6, 7.2, r, 100, 230, c, sx=1.3)
    arc(a, 8, 7.4, 4.8, 200, 255, ("cream", 4))
    return keep_outline(a, ("limewash", 1))


def river_garnet():
    a = dome(8, 7.4, 7.2, 5.6, ("cloth", 0, 0, 1, 2, 3), ang=25)
    arc(a, 8, 7.4, 4.6, 195, 255, ("cloth", 4))
    dots(a, [(5, 5), (6, 4)], ("cream", 4))
    return keep_outline(a, ("cloth", 0))


def dune_jade():
    """A thick bi disc seen a little from above: the lit top ring, its edge below, a hole."""
    j = "needle"
    a = render([piece([(ell(8.2, 9.0, 7.4, 5.6), (j, 2)), (ell(8, 7.4, 7.4, 5.6), lit(j, 2, 3, 4, 5))], (j, 0))])
    hole = mask(ell(8.4, 7.6, 2.4, 1.8))
    inner = dg._down(hole.astype(float)) > 0.4
    rim = dg._down(mask(ell(8.4, 8.8, 2.4, 1.8)).astype(float)) > 0.4
    for y, x in zip(*np.nonzero(inner)):
        a[y, x] = I(j, 3) if rim[y, x] and y > 7 else 0  # the far inner wall shows lit at the bottom
    a = keep_outline(a, (j, 0))
    arc(a, 8, 7.4, 5.4, 200, 250, (j, 6), sx=1.25)
    return a


def frost_opal():
    a = dome(8, 7.4, 7.2, 5.8, ("glass", 0, 1, 2, 3, 3), ang=-10)
    dots(a, [(7, 7), (8, 7), (11, 9), (11, 8), (5, 9), (9, 11)], ("water", 6))
    dots(a, [(9, 8), (6, 10), (12, 7)], ("lawn", 6))
    dots(a, [(10, 10), (7, 9), (4, 8)], ("root", 5))
    dots(a, [(9, 5), (10, 5)], ("leaf", 5))
    sparkle(a, 5, 4, ("limewash", 6), ("cream", 4))
    return keep_outline(a, ("glass", 0))


def pyre_opal():
    a = dome(8, 7.6, 6.2, 6.8, ("fruit", 0, 2, 3, 4, 4), ang=30)
    dots(a, [(8, 8), (9, 8), (10, 10), (6, 11)], ("amber", 4))
    dots(a, [(9, 6), (7, 10), (11, 9)], ("gold", 4))
    dots(a, [(8, 11), (10, 7), (6, 8)], ("lawn", 5))
    dots(a, [(9, 12)], ("water", 5))
    sparkle(a, 6, 4, ("limewash", 6), ("cream", 4))
    return keep_outline(a, ("fruit", 0))


def winter_pearl():
    a = render([piece([(ell(8, 8, 6.9, 6.9), lit("limewash", 3, 4, 5, 6))], ("limewash", 1))])
    for y, x in zip(*np.nonzero(a)):  # the warm bounce light inside the bottom right rim
        d = math.hypot(x + 0.5 - 8, y + 0.5 - 8)
        if 4.4 < d < 6.2 and (x - 8) + (y - 8) > 4:
            a[y, x] = I("linen", 2)
    for y, x in zip(*np.nonzero(a)):
        d = math.hypot(x + 0.5 - 8, y + 0.5 - 8)
        if 3.2 < d < 4.6 and (x - 8) + (y - 8) > 3 and a[y, x] == I("limewash", 3):
            a[y, x] = I("limewash", 4)
    dots(a, [(5, 5), (6, 5), (5, 6), (6, 4), (4, 6)], ("cream", 4))
    dots(a, [(5, 4), (4, 5)], ("limewash", 6))
    return keep_outline(a, ("limewash", 1))


# ---- tumbled stones ----

def pebble(blobs, ramp):
    name, o, d, m, l, s = ramp
    return render([piece([(ell(*b), lit(name, d, m, l, s)) for b in blobs], (name, o))])


def creek_carnelian():
    a = pebble([(7.4, 8.4, 6.4, 5.4, -15), (9.6, 7.4, 5.0, 4.6, 10)], ("amber", 0, 1, 2, 3, 4))
    dots(a, [(9, 9), (10, 9), (9, 10), (10, 10), (11, 10)], ("fruit", 3))  # the deep red spot
    dots(a, [(5, 5), (6, 5), (4, 6)], ("cream", 4))
    return a


def hearth_rhodonite():
    a = pebble([(8, 8.4, 7.0, 5.4, 20), (6.4, 9.6, 4.6, 4.0, 0)], ("root", 1, 2, 3, 4, 5))
    for p in [(3, 9), (4, 9), (5, 10), (6, 10), (7, 9), (8, 9), (9, 10), (10, 11), (11, 11)]:
        dots(a, [p], ("wool", 0))  # the black vein
    dots(a, [(5, 5), (6, 4), (4, 6)], ("linen", 4))
    return a


def lichen_serpentine():
    a = pebble([(8, 7.8, 7.2, 4.8, -30), (7.0, 9.4, 4.0, 3.6, 0)], ("needle", 0, 2, 3, 4, 5))
    for x, y in [(4, 11), (5, 10), (6, 9), (7, 8), (8, 7), (9, 6), (10, 5), (11, 4)]:
        dots(a, [(x, y)], ("needle", 6))  # the snakeskin sheen streak
    dots(a, [(6, 11), (8, 10), (10, 8), (12, 6)], ("needle", 1))
    return a


def rime_labradorite():
    a = pebble([(8, 8, 7.2, 6.0, 0), (9.6, 9.4, 5.0, 4.4, 0)], ("shoal", 0, 1, 2, 3, 4))
    flash = [(7, 7), (8, 7), (9, 7), (8, 8), (9, 8), (10, 8), (9, 9), (10, 9), (11, 9), (10, 10)]
    dots(a, flash, ("water", 5))
    dots(a, [(8, 6), (9, 6), (7, 8)], ("needle", 5))
    dots(a, [(10, 11), (11, 10), (12, 9)], ("water", 3))
    dots(a, [(4, 5), (5, 4), (6, 4)], ("glass", 3))
    return a


def basalt_onyx():
    a = pebble([(8, 8.2, 7.4, 5.8, -10)], ("wool", 0, 0, 1, 2, 3))
    for x in range(1, 16):  # a white band across the black
        y = int(round(9.6 - 0.35 * (x - 8) + 0.6 * math.sin(x * 0.7)))
        dots(a, [(x, y), (x, y + 1)], ("limewash", 5 if x < 9 else 4))
    a = keep_outline(a, ("wool", 0))
    dots(a, [(4, 5), (5, 4), (6, 4)], ("wool", 4))
    return a


def tallow_chalcedony():
    a = pebble([(8, 8.6, 7.0, 5.6, 15), (7.2, 7.0, 4.6, 4.6, 0)], ("cream", 1, 2, 3, 3, 4))
    arc(a, 8, 8.2, 4.0, 190, 260, ("linen", 4))  # the waxy sheen
    dots(a, [(10, 10), (11, 11), (9, 11)], ("linen", 2))
    return a


def amber_drop():
    """A rounded lump of resin, honey gold, the light through it glowing at the lower right."""
    a = render([piece([(ell(7.6, 8.4, 6.6, 5.8, -20), lit("amber", 2, 3, 4, 4)),
                       (ell(9.4, 7.0, 4.6, 4.4), lit("amber", 2, 3, 4, 4))], ("amber", 0))])
    for y, x in zip(*np.nonzero(a)):
        d = math.hypot((x + 0.5 - 9.6) / 3.6, (y + 0.5 - 10.0) / 2.8)
        if d < 1 and a[y, x] != I("amber", 0):
            a[y, x] = I("gold", 4) if d < 0.55 else I("gold", 3)
    dots(a, [(7, 9), (8, 9)], ("bark", 0))  # the insect speck caught inside
    dots(a, [(8, 10)], ("bark", 1))
    dots(a, [(3, 8), (3, 9), (4, 6)], ("gold", 4))
    return sparkle(a, 6, 5, ("limewash", 6), ("cream", 4))


# ---- banded slabs ----

def slab(top, depth, bands, ramp_edge, edge_steps, tilt, period, wave, out_c, phase=0.0, curve=None):
    """A thick cut slice: top face pts filled with wavy bands (list of colours in order), the same
    outline dropped by depth as the edge face (lighter at the left). Bands run straight at tilt,
    or with curve=(cx, cy) they ring round that point, wavy, following the rounded outline."""
    en, ed, em = ramp_edge, edge_steps[0], edge_steps[1]
    E = mask(("poly", [(x + (0.6 if curve else 0), y + depth) for x, y in top]))
    T = mask(("poly", top))
    cx, cy = centre(top)
    col = np.full(XX.shape, -1, int)
    part = np.zeros(XX.shape, int)
    col[E] = np.where(XX[E] < cx - 1, I(en, em), I(en, ed))
    if curve:
        ux, uy = curve
        ang = np.arctan2(YY - uy, XX - ux)
        t = (np.hypot((XX - ux) * 0.8, YY - uy) + wave * np.sin(ang * 3 + phase)) / period
    else:
        a_ = math.radians(tilt)
        u = (XX - cx) * math.cos(a_) + (YY - cy) * math.sin(a_)
        w = -(XX - cx) * math.sin(a_) + (YY - cy) * math.cos(a_)
        t = (w + wave * np.sin(u * 0.9 + phase)) / period
    idx = np.floor(t).astype(int) % len(bands)
    bc = np.vectorize(lambda k: I(*bands[k]))(idx)
    col[T] = bc[T]
    part[T] = 1
    return raster(col, out_c, part, thr=0.45, seam=True)


def lump(cx, cy, rx, ry, seed, n=28):
    """A pebble outline: an ellipse with a few soft lumps."""
    def r(t):
        return 1 + 0.07 * math.sin(3 * t + seed) + 0.04 * math.sin(5 * t + 2 * seed)
    return [(cx + rx * math.cos(t) * r(t), cy + ry * math.sin(t) * r(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]


def shine_edge(a, pts, c):
    return dots(a, pts, c)


def moss_agate():
    top = [(1.0, 6.0), (4.0, 2.0), (10.0, 1.0), (14.8, 3.6), (14.4, 8.6), (9.6, 11.0), (3.4, 10.6)]
    a = slab(top, 3.0, [("limewash", 5), ("limewash", 4), ("glass", 3), ("limewash", 5)], "needle", (1, 3), 25, 1.6,
             0.8, ("needle", 0))
    moss = [(4, 5), (5, 5), (5, 6), (6, 6), (9, 4), (10, 4), (10, 5), (11, 6), (7, 8), (8, 8), (8, 9), (12, 7)]
    dots(a, moss, ("leaf", 3))
    dots(a, [(5, 4), (10, 3), (12, 6)], ("leaf", 4))
    return shine_edge(a, [(3, 4), (4, 3), (6, 2), (7, 2)], ("cream", 4))


def forge_jasper():
    top = turn(lump(7.8, 6.2, 7.2, 5.0, 0.4), 7.8, 6.2, -12)
    return slab(top, 2.6, [("fruit", 2), ("fruit", 3), ("amber", 3), ("fruit", 3), ("cream", 3)], "fruit", (0, 1),
                0, 1.5, 0.6, ("fruit", 0), curve=(5.4, 4.6))


def rust_jasper():
    top = turn(lump(8.0, 6.4, 7.2, 5.2, 2.2), 8.0, 6.4, 18)
    return slab(top, 2.6, [("bark", 3), ("bark", 4), ("bark", 2), ("amber", 3), ("bark", 4)], "bark", (1, 2), 0,
                1.6, 0.8, ("bark", 1), phase=1.0, curve=(10.6, 4.4))


def scorch_agate():
    top = [(1.0, 5.0), (5.4, 1.2), (12.0, 1.6), (15.0, 5.4), (13.0, 10.0), (6.0, 11.4), (1.6, 9.2)]
    return slab(top, 3.0, [("wool", 1), ("amber", 3), ("fruit", 2), ("wool", 1), ("gold", 4), ("amber", 2)], "wool",
                (0, 1), -35, 1.3, 1.1, ("wool", 0), phase=2.0)


def kiln_sardonyx():
    top = lump(8.0, 6.4, 7.4, 5.0, 4.0)
    return slab(top, 2.6, [("roof", 2), ("roof", 3), ("limewash", 5), ("roof", 4), ("limewash", 6)], "roof", (1, 2),
                0, 1.4, 0.5, ("roof", 1), phase=0.5, curve=(13.4, 10.4))


GEMS = {
    "cinder-ruby": cinder_ruby,
    "hoar-sapphire": hoar_sapphire,
    "clover-peridot": clover_peridot,
    "gem-mid-a": gem_mid_a,
    "crucible-alexandrite": crucible_alexandrite,
    "ember-topaz": ember_topaz,
    "gem-low-a": gem_low_a,
    "drift-kunzite": drift_kunzite,
    "gem-mid-b": gem_mid_b,
    "heartfire-diamond": heartfire_diamond,
    "northlight-spinel": northlight_spinel,
    "gem-high-a": gem_high_a,
    "glacier-topaz": glacier_topaz,
    "gem-low-b": gem_low_b,
    "deepwater-aquamarine": deepwater_aquamarine,
    "diamond": diamond,
    "bellows-sunstone": bellows_sunstone,
    "pale-moonstone": pale_moonstone,
    "river-garnet": river_garnet,
    "dune-jade": dune_jade,
    "frost-opal": frost_opal,
    "pyre-opal": pyre_opal,
    "winter-pearl": winter_pearl,
    "creek-carnelian": creek_carnelian,
    "hearth-rhodonite": hearth_rhodonite,
    "lichen-serpentine": lichen_serpentine,
    "rime-labradorite": rime_labradorite,
    "basalt-onyx": basalt_onyx,
    "tallow-chalcedony": tallow_chalcedony,
    "amber-drop": amber_drop,
    "moss-agate": moss_agate,
    "forge-jasper": forge_jasper,
    "rust-jasper": rust_jasper,
    "scorch-agate": scorch_agate,
    "kiln-sardonyx": kiln_sardonyx,
}

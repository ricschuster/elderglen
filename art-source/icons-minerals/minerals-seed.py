"""minerals-seed: the minerals item icons (package I8, note 115 Built), 16 by 16, one PNG per
key in art-source/icons-minerals/<key>.png (the key is the texture key, `icon-coal`), on the
shared palette. Structure only: silhouette, palette, light from the top left, a dark outline
per part; FROZEN since the shape pass (I8b, 2026-12-07): the PNGs are the source, edited with px;
this script refuses to run.

Families share forms: ores (a grey stone chunk with flecks in the metal's ramp), bars (one
ingot), geodes (a round rough stone with a cut window), cut gems (one faceted engine over
different outlines: round, square, emerald, pear, oval, hexagon, triangle, heart, kite),
crystal points (a single point, a cluster on a rock, blades, a long prism), octahedra,
a rhombohedron, cabochons, tumbled stones, banded slabs, opals, a pearl. Colour comes from the
name: warm reds and oranges for cinder, ember, pyre; icy blues and whites for frost, rime,
sleet, glacier; greens for moss, fern, clover.

    python3 art-source/icons-minerals/minerals-seed.py [--force] [--only icon-coal,icon-diamond]
"""
import argparse
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

S = 16


def I(ramp, step):
    return px.INDEX_OF[(ramp, step)]


def sch(ramp, o, d, m, l, h):
    """A colour scheme: outline, dark, mid, light, bright as palette indices."""
    return dict(o=I(ramp, o), d=I(ramp, d), m=I(ramp, m), l=I(ramp, l), h=I(ramp, h))


SC = {
    "red": sch("fruit", 0, 1, 2, 3, 4),
    "ruby": sch("cloth", 0, 1, 2, 3, 4),
    "garnet": sch("fruit", 0, 0, 1, 2, 3),
    "orange": sch("amber", 0, 1, 2, 3, 4),
    "yellow": sch("gold", 0, 1, 2, 3, 4),
    "green": sch("crop", 0, 1, 3, 4, 5),
    "lime": sch("leaf", 0, 2, 3, 5, 6),
    "meadow": sch("meadow", 0, 1, 3, 5, 7),
    "teal": sch("sage", 0, 1, 2, 3, 4),
    "blue": sch("azure", 0, 1, 2, 3, 4),
    "ice": sch("water", 0, 2, 4, 6, 7),
    "purple": sch("root", 0, 1, 2, 3, 4),
    "pink": sch("root", 0, 2, 3, 4, 5),
    "white": sch("limewash", 0, 2, 3, 5, 6),
    "cream": sch("cream", 0, 1, 2, 3, 4),
    "stone": sch("stone", 0, 1, 2, 3, 4),
    "wool": sch("wool", 0, 1, 2, 3, 4),
    "steel": sch("silver", 0, 2, 3, 4, 5),
    "shoal": sch("shoal", 0, 1, 2, 3, 4),
    "brown": sch("dirt", 0, 1, 2, 3, 4),
    "clay": sch("roof", 0, 2, 3, 4, 5),
    "bark": sch("bark", 0, 2, 3, 4, 5),
    "black": dict(o=I("stone", 0), d=I("wool", 0), m=I("wool", 1), l=I("wool", 2), h=I("wool", 5)),
    "ember": dict(o=I("wool", 0), d=I("fruit", 1), m=I("fruit", 2), l=I("amber", 3), h=I("gold", 4)),
}
WHITE = I("limewash", 6)
SC["crys"] = dict(o=I("azure", 0), d=I("azure", 3), m=I("azure", 4), l=I("limewash", 6), h=WHITE)


def C(ramp, step):
    return I(ramp, step)


class Pic:
    def __init__(self):
        self.idx = np.zeros((S, S), np.uint8)

    def ring(self, mask, o):
        d = mask.copy()
        d[1:] |= mask[:-1]
        d[:-1] |= mask[1:]
        d[:, 1:] |= mask[:, :-1]
        d[:, :-1] |= mask[:, 1:]
        self.idx[d & ~mask] = o

    def dot(self, x, y, c):
        if 0 <= x < S and 0 <= y < S:
            self.idx[int(y), int(x)] = c

    def fill(self, mask, c):
        self.idx[mask] = c


def poly(pts, scale=1.0, c=None):
    """Mask of a polygon (float pixel coordinates), 8x supersampled, scaled about c."""
    if c is None:
        c = (8, 8)
    q = [(c[0] + (x - c[0]) * scale, c[1] + (y - c[1]) * scale) for x, y in pts]
    im = Image.new("L", (S * 8, S * 8), 0)
    ImageDraw.Draw(im).polygon([(x * 8, y * 8) for x, y in q], fill=255)
    a = np.array(im.resize((S, S), Image.BOX))
    return a >= 128


def blob(cx, cy, rx, ry, n=2.0):
    ys, xs = np.mgrid[0:S, 0:S] + 0.5
    return (np.abs((xs - cx) / rx) ** n + np.abs((ys - cy) / ry) ** n) <= 1.0


def rect(x0, y0, x1, y1):
    m = np.zeros((S, S), bool)
    m[y0:y1 + 1, x0:x1 + 1] = True
    return m


def ellipse_pts(cx, cy, rx, ry, n=16, rot=0.0):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return out


def volume(p, mask, sc, glint=True, outline=True):
    """Shade a rounded lump: light at the top left, dark at the bottom right."""
    if outline:
        p.ring(mask, sc["o"])
    ys, xs = np.nonzero(mask)
    if not len(ys):
        return
    lx, ly = xs.min() + (xs.max() - xs.min()) * 0.3, ys.min() + (ys.max() - ys.min()) * 0.3
    dist = np.hypot(xs - lx, ys - ly)
    t = dist / max(dist.max(), 1)
    for x, y, tv in zip(xs, ys, t):
        p.idx[y, x] = sc["l"] if tv < 0.38 else sc["m"] if tv < 0.72 else sc["d"]
    if glint:
        k = int(np.argmin(dist))
        p.idx[ys[k], xs[k]] = sc["h"]


def cut(p, pts, sc, c=(8, 8), table=0.5, sc2=None, bump=True, glint=True):
    """A faceted gem: eight crown facets round a lit table, light from the top left."""
    mask = poly(pts)
    tmask = poly(pts, table, c)
    p.ring(mask, sc["o"])
    ys, xs = np.nonzero(mask)
    for x, y in zip(xs, ys):
        dx, dy = x + 0.5 - c[0], y + 0.5 - c[1]
        s = sc2 if (sc2 is not None and dx >= 0) else sc
        if tmask[y, x]:
            p.idx[y, x] = s["l"] if dx + dy > -1.2 else s["h"]
            continue
        k = int(((math.atan2(dy, dx) + math.pi) / (2 * math.pi)) * 8) % 8
        a = (k + 0.5) * 2 * math.pi / 8 - math.pi
        lit = -(math.cos(a) + math.sin(a)) * 0.7071
        tone = "l" if lit > 0.55 else "m" if lit > -0.4 else "d"
        if bump and k % 2 == 1:
            tone = {"d": "m", "m": "l", "l": "l"}[tone]
        p.idx[y, x] = s[tone]
    if glint:
        gx, gy = int(c[0] + (min(xs) - c[0]) * 0.45), int(c[1] + (min(ys) - c[1]) * 0.45)
        if mask[gy, gx]:
            p.idx[gy, gx] = WHITE
    return mask


def point(p, cx, ybase, ytip, w, sc, tip=3, tipsc=None, flip=False, stripes=False):
    """One hexagonal crystal point: three vertical faces and a pointed cap."""
    m = np.zeros((S, S), bool)
    rows = []
    for y in range(ytip, ybase + 1):
        r = y - ytip
        width = 2 + (r * (w - 2)) // tip if r < tip else w
        x0 = cx - width // 2
        rows.append((y, x0, width))
        yy = (ytip + ybase - y) if flip else y
        m[yy, x0:x0 + width] = True
    p.ring(m, sc["o"])
    for y, x0, width in rows:
        yy = (ytip + ybase - y) if flip else y
        s = tipsc if (tipsc is not None and y - ytip < tip) else sc
        for x in range(x0, x0 + width):
            f = (x - x0) / max(width - 1, 1)
            p.idx[yy, x] = s["l"] if f < 0.34 else (s["d"] if f > 0.7 else s["m"])
            if stripes and f in (0.5,):
                pass
    gy = ytip + tip
    p.dot(cx - w // 2 + 1, (ytip + ybase - gy) if flip else gy, sc["h"])
    if stripes:
        for y in range(ytip + tip, ybase):
            yy = (ytip + ybase - y) if flip else y
            p.idx[yy, cx] = sc["d"] if (y % 2) else sc["m"]
    return m


def rockbase(p, sc, y=13):
    m = blob(8, y, 6.5, 2.2)
    volume(p, m, sc, glint=False)


# ---- ores, coal, plain stones -------------------------------------------------------------

CHUNK_A = [(3, 12), (2, 8), (4, 4), (8, 3), (12, 4), (14, 8), (13, 12), (9, 13.5)]
CHUNK_B = [(2.5, 11), (3, 6), (7, 3), (12, 4), (14, 8), (13, 12), (7, 13.5)]


def chunk(mask_pts, sc, flecks=(), vein=None):
    p = Pic()
    m = poly(mask_pts)
    volume(p, m, sc, glint=False)
    # a facet crease and a lit top edge, so it reads as rough rock
    for (x, y) in [(5, 5), (6, 4), (7, 4)]:
        if m[y, x]:
            p.dot(x, y, sc["h"])
    if vein:
        col, pts = vein
        for (x, y) in pts:
            if m[y, x]:
                p.dot(x, y, col)
    for x, y, col in flecks:
        if m[y, x]:
            p.dot(x, y, col)
    return p


def ore(ramp, kind):
    r = lambda s: C(ramp, s)  # noqa: E731
    if kind == "copper":
        fl = [(5, 7, r(4)), (6, 7, r(3)), (6, 8, r(2)), (10, 6, r(3)), (10, 7, r(2)), (9, 10, r(4)),
              (10, 10, r(3)), (5, 10, r(2))]
        return chunk(CHUNK_A, SC["stone"], fl)
    if kind == "iron":
        v = (r(2), [(4, 6), (5, 7), (6, 8), (7, 9), (8, 10), (9, 11), (10, 5), (11, 6)])
        fl = [(6, 6, r(4)), (7, 7, r(4)), (9, 9, r(3)), (10, 8, r(3)), (5, 10, r(4))]
        return chunk(CHUNK_B, SC["stone"], fl, v)
    if kind == "gold":
        fl = [(5, 8, r(4)), (6, 8, r(3)), (6, 9, r(3)), (8, 5, r(4)), (10, 7, r(3)), (10, 8, r(2)),
              (9, 11, r(4)), (10, 11, r(3))]
        v = (r(3), [(7, 6), (8, 6), (9, 7), (4, 10), (3, 11)])
        return chunk(CHUNK_A, SC["stone"], fl, v)
    v = (r(3), [(4, 6), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 10), (11, 6), (11, 7)])
    fl = [(6, 9, C("silver", 5)), (9, 7, C("silver", 5)), (5, 10, r(4)), (10, 11, r(4))]
    return chunk(CHUNK_B, SC["stone"], fl, v)


def coal():
    p = Pic()
    pts = [(3, 11), (2, 7), (5, 3), (9, 2.5), (13, 5), (14, 10), (11, 13.5), (6, 13.5)]
    cut(p, pts, SC["black"], c=(8, 8), table=0.4, glint=False)
    for x, y in [(6, 5), (7, 5), (6, 6)]:
        p.dot(x, y, C("wool", 4))
    p.dot(5, 6, C("wool", 3))
    p.dot(11, 9, C("wool", 3))
    return p


def stone():
    p = Pic()
    volume(p, poly([(2.5, 12), (3, 7), (6, 4), (11, 4), (14, 8), (13, 12), (8, 13.5)]), SC["stone"])
    p.dot(10, 8, SC["stone"]["d"])
    p.dot(9, 9, SC["stone"]["d"])
    p.dot(5, 9, SC["stone"]["m"])
    return p


def clay():
    p = Pic()
    volume(p, poly([(2, 11), (3, 6), (7, 4), (12, 5), (14, 9), (12, 13), (5, 13)]), SC["clay"])
    for x, y in [(6, 8), (7, 8), (9, 10), (10, 10), (10, 7)]:
        p.dot(x, y, SC["clay"]["d"])
    return p


def hazel_stone():
    p = Pic()
    volume(p, blob(8, 8.5, 5.5, 5.3), SC["bark"])
    base = blob(8, 12, 3.2, 1.5) & blob(8, 8.5, 5.5, 5.3)
    p.fill(base, C("cream", 3))
    for x, y in [(6, 5), (10, 6), (5, 8), (11, 9), (8, 7), (7, 10), (9, 10)]:
        p.dot(x, y, C("bark", 2))
    p.dot(6, 4, C("bark", 6))
    return p


# ---- bars -----------------------------------------------------------------------------------


def bar(sc):
    p = Pic()
    front = poly([(2, 8), (14, 8), (15, 13), (1, 13)])
    top = poly([(4, 4), (12, 4), (14, 8), (2, 8)])
    p.ring(front | top, sc["o"])
    p.fill(front, sc["m"])
    p.fill(front & rect(0, 8, 15, 8), sc["l"])  # the lit front edge
    p.fill(front & rect(0, 12, 15, 13), sc["d"])
    p.fill(front & rect(12, 9, 15, 13), sc["d"])
    p.fill(top, sc["l"])
    p.fill(top & rect(2, 7, 15, 7), sc["m"])
    p.fill(top & rect(11, 5, 15, 7), sc["m"])
    for x, y in [(5, 5), (6, 5), (5, 6)]:
        p.dot(x, y, sc["h"])
    p.dot(3, 9, sc["h"])
    return p


# ---- geodes ---------------------------------------------------------------------------------


def geode(rock, ring_sc, core, speckle=None, cracks=None):
    p = Pic()
    shape = blob(8, 8.5, 6.3, 6, 2.4)
    volume(p, shape, rock, glint=False)
    win = blob(9, 9, 3.6, 3.0)
    p.ring(win, ring_sc["o"])
    p.fill(win, ring_sc["m"])
    p.fill(win & blob(9, 9, 2.4, 1.8), core)
    for x, y in [(7, 7), (8, 6), (11, 7), (6, 9)]:
        if win[y, x]:
            p.dot(x, y, ring_sc["l"])
    p.dot(8, 8, WHITE)
    p.dot(10, 10, ring_sc["h"])
    if speckle:
        for x, y, c in speckle:
            p.dot(x, y, c)
    if cracks:
        for x, y in cracks:
            p.dot(x, y, cracks_col[0])
    return p


cracks_col = [0]


def geode_plain():
    return geode(SC["stone"], SC["purple"], C("root", 1), speckle=[(4, 6, SC["stone"]["h"]), (5, 5, SC["stone"]["l"])])


def frozen_geode():
    r = sch("shoal", 0, 1, 2, 3, 4)
    p = geode(r, SC["ice"], C("water", 5), speckle=[(4, 6, WHITE), (5, 5, WHITE), (11, 4, WHITE), (3, 9, C("limewash", 5))])
    return p


def magma_geode():
    r = SC["black"]
    cracks_col[0] = C("amber", 3)
    p = geode(r, SC["ember"], C("amber", 4), cracks=[(4, 7), (5, 8), (11, 4), (12, 5), (6, 12), (7, 12)])
    return p


def omni_geode():
    p = geode(SC["stone"], SC["white"], C("limewash", 5))
    for x, y, c in [(8, 8, C("fruit", 3)), (9, 9, C("gold", 3)), (10, 8, C("crop", 4)), (10, 10, C("azure", 3)),
                    (8, 10, C("root", 4)), (11, 9, C("amber", 3))]:
        p.dot(x, y, c)
    return p


# ---- cut gems -------------------------------------------------------------------------------

ROUND = ellipse_pts(8, 8, 6.3, 6.3, 16)
OVAL = ellipse_pts(8, 8.5, 6.5, 5, 16, rot=-0.5)
SQUARE = [(3.5, 4), (12.5, 4), (14.5, 6), (14.5, 10), (12.5, 12), (3.5, 12), (1.5, 10), (1.5, 6)]
CUSHION = [(4, 3), (12, 3), (14, 5), (14, 11), (12, 13), (4, 13), (2, 11), (2, 5)]
EMERALD = [(5, 2), (11, 2), (13, 4), (13, 12), (11, 14), (5, 14), (3, 12), (3, 4)]
PEAR = [(8, 1.5), (10.5, 5), (12.5, 8.5), (12, 11.5), (10, 13.5), (6, 13.5), (4, 11.5), (3.5, 8.5), (5.5, 5)]
HEXP = [(8, 1.5), (13.5, 5), (13.5, 11), (8, 14.5), (2.5, 11), (2.5, 5)]
HEX = [(5, 2.5), (11, 2.5), (14.5, 8), (11, 13.5), (5, 13.5), (1.5, 8)]
TRI = [(8, 2), (14.5, 12.5), (1.5, 12.5)]
KITE = [(2, 5.5), (4.5, 2.5), (11.5, 2.5), (14, 5.5), (8, 14)]
HEART = [(8, 5), (6.5, 2.8), (4, 2.5), (2, 4.5), (2, 7.5), (5, 11), (8, 14), (11, 11), (14, 7.5), (14, 4.5), (12, 2.5), (9.5, 2.8)]


def gem(pts, sc, c=(8, 8), **kw):
    def f():
        p = Pic()
        cut(p, pts, sc, c=c, **kw)
        return p
    return f


def octa(top_sc, bot_sc):
    p = Pic()
    m = poly([(8, 1.5), (14.5, 8), (8, 14.5), (1.5, 8)])
    p.ring(m, top_sc["o"])
    for y, x in zip(*np.nonzero(m)):
        up = y + 0.5 < 8
        s = top_sc if up else bot_sc
        left = x + 0.5 < 8
        p.idx[y, x] = s["l"] if (up and left) else s["m"] if (up or left) else s["d"]
    for k in range(0, 14):  # the girdle cross
        pass
    p.idx[7:9, 3:13][m[7:9, 3:13]] = top_sc["d"]
    p.dot(6, 5, WHITE)
    p.dot(5, 6, top_sc["h"])
    return p


def rhomb(sc):
    p = Pic()
    front = poly([(2, 6), (11, 6), (11, 14), (2, 14)])
    side = poly([(11, 6), (14, 3), (14, 11), (11, 14)])
    top = poly([(2, 6), (5, 3), (14, 3), (11, 6)])
    p.ring(front | side | top, sc["o"])
    p.fill(front, sc["m"])
    p.fill(side, sc["d"])
    p.fill(top, sc["l"])
    p.fill(front & rect(2, 6, 3, 13), sc["l"])
    p.dot(6, 4, sc["h"])
    p.dot(7, 4, sc["h"])
    p.dot(3, 8, sc["h"])
    return p


def cabochon(sc, spark=(), disc=False, crescent=False):
    p = Pic()
    m = blob(8, 8.5, 6.2, 5.2)
    volume(p, m, sc, glint=False)
    if disc:
        h = blob(8, 8.5, 1.8, 1.8)
        p.ring(h, sc["o"])
        p.idx[h] = 0
    else:
        p.fill(blob(6, 6.2, 2.2, 1.4) & m, sc["h"])
    for x, y, c in spark:
        p.dot(x, y, c)
    return p


def slab(sc, bands, rim=None):
    p = Pic()
    m = blob(8, 8.5, 6.7, 5.2, 3.0)
    p.ring(m, sc["o"])
    ys, xs = np.nonzero(m)
    for x, y in zip(xs, ys):
        d = math.hypot((x + 0.5 - 6.5) / 6.5, (y + 0.5 - 7) / 5.0)
        p.idx[y, x] = bands[int(d * len(bands) * 0.85) % len(bands)] if d < 1.2 else bands[-1]
    edge = m & ~np.roll(np.roll(m, -1, 0), -1, 1)
    p.fill(m & ~np.roll(m, -1, 0) | edge, sc["d"])
    p.dot(4, 5, sc["h"])
    p.dot(5, 4, sc["h"])
    return p


def opal(base, flecks, hi):
    p = Pic()
    m = blob(8, 8.5, 6.2, 5.4)
    volume(p, m, base, glint=False)
    p.fill(blob(6, 6.2, 2.0, 1.3) & m, hi)
    for x, y, c in flecks:
        p.dot(x, y, c)
    return p


def pearl(sc):
    p = Pic()
    m = blob(8, 8.5, 4.9, 4.9)
    volume(p, m, sc, glint=False)
    p.fill(blob(6.4, 6.4, 1.3, 1.1) & m, WHITE)
    p.dot(10, 10, sc["l"])
    return p


def shard(sc, pts, glint):
    p = Pic()
    cut(p, pts, sc, c=(8, 8), table=0.0001, bump=False, glint=False)
    for x, y in glint:
        p.dot(x, y, sc["h"])
    return p


def tumble(blobs, sc, marks=(), n=2.0):
    p = Pic()
    m = np.zeros((S, S), bool)
    for b in blobs:
        m |= blob(*b)
    volume(p, m, sc)
    for x, y, c in marks:
        if m[y, x]:
            p.dot(x, y, c)
    return p


def cluster(sc, base=None, sc_b=None, extra_tip=None):
    p = Pic()
    rockbase(p, base or SC["stone"], 13)
    point(p, 5, 12, 6, 4, sc_b or sc, tip=2)
    point(p, 11, 12, 5, 4, sc_b or sc, tip=2)
    point(p, 8, 12, 2, 5, sc, tip=3)
    return p


def blades(sc, tipsc=None):
    p = Pic()
    rockbase(p, SC["stone"], 13)
    point(p, 4, 12, 6, 3, sc, tip=2, tipsc=tipsc)
    point(p, 12, 12, 5, 3, sc, tip=2, tipsc=tipsc)
    point(p, 8, 12, 2, 4, sc, tip=2, tipsc=tipsc)
    return p


def single(sc, w=8, ytip=2, ybase=14, tip=4, **kw):
    p = Pic()
    point(p, 8, ybase, ytip, w, sc, tip=tip, **kw)
    return p


def glimmer():
    p = Pic()
    cut(p, [(3, 11), (3, 6), (7, 3), (12, 4), (14, 9), (11, 13.5), (6, 13.5)], SC["teal"], table=0.45, glint=False)
    for x, y in [(8, 6), (8, 7), (8, 8), (8, 9), (8, 10), (5, 8), (6, 8), (7, 8), (9, 8), (10, 8), (11, 8)]:
        p.dot(x, y, C("water", 7) if (x, y) != (8, 8) else WHITE)
    p.dot(8, 8, WHITE)
    return p


def build():
    ic = {}
    ic["icon-copper-ore"] = ore("amber", "copper")
    ic["icon-iron-ore"] = ore("silver", "iron")
    ic["icon-gold-ore"] = ore("gold", "gold")
    ic["icon-hearthsilver-ore"] = ore("sage", "hearth")
    ic["icon-copper-bar"] = bar(SC["orange"])
    ic["icon-iron-bar"] = bar(SC["steel"])
    ic["icon-gold-bar"] = bar(SC["yellow"])
    ic["icon-hearthsilver-bar"] = bar(SC["teal"])
    ic["icon-coal"] = coal()
    ic["icon-stone"] = stone()
    ic["icon-clay"] = clay()
    ic["icon-hazel-stone"] = hazel_stone()
    ic["icon-basalt-onyx"] = tumble([(8, 8.5, 5.8, 5.2), (7, 9, 5.5, 5)], SC["black"],
                                    [(x, y, WHITE if (x + y) % 2 == 0 else C("limewash", 4)) for x, y in
                                     [(5, 11), (6, 10), (7, 9), (8, 8), (9, 7), (10, 6), (11, 5)]])
    ic["icon-slag-obsidian"] = shard(SC["black"], [(3, 13), (4, 5), (7, 2), (10, 6), (13, 4), (13, 12), (8, 14)],
                                     [(6, 4), (6, 5), (5, 7), (11, 6)])
    ic["icon-lava-glass"] = shard(SC["ember"], [(2, 12), (5, 6), (8, 3), (11, 8), (14, 5), (13, 13), (7, 14)],
                                  [(6, 5), (7, 5), (5, 8), (12, 8)])
    ic["icon-geode"] = geode_plain()
    ic["icon-frozen-geode"] = frozen_geode()
    ic["icon-magma-geode"] = magma_geode()
    ic["icon-omni-geode"] = omni_geode()
    # cut gems
    ic["icon-gem-low-a"] = gem(CUSHION, SC["red"])()
    ic["icon-gem-low-b"] = gem(EMERALD, SC["green"], table=0.55)()
    ic["icon-gem-mid-a"] = gem(OVAL, SC["blue"])()
    ic["icon-gem-mid-b"] = gem(PEAR, SC["purple"], c=(8, 8.5))()
    ic["icon-gem-high-a"] = gem(HEX, SC["orange"])()
    ic["icon-cinder-ruby"] = gem(ROUND, SC["ruby"])()
    ic["icon-clover-peridot"] = gem(ROUND, SC["lime"])()
    ic["icon-ember-topaz"] = gem(SQUARE, SC["orange"], table=0.6)()
    ic["icon-deepwater-aquamarine"] = gem(EMERALD, SC["ice"], table=0.55)()
    ic["icon-crucible-alexandrite"] = gem(EMERALD, SC["teal"], sc2=SC["purple"], table=0.55)()
    ic["icon-drift-kunzite"] = gem(PEAR, SC["pink"], c=(8, 8.5))()
    ic["icon-glacier-topaz"] = gem(HEXP, SC["ice"])()
    ic["icon-northlight-spinel"] = gem(TRI, SC["green"], c=(8, 9.5), table=0.45)()
    ic["icon-hoar-sapphire"] = gem(ellipse_pts(8, 8.5, 6.5, 5, 16, rot=0.5), SC["blue"])()
    ic["icon-river-garnet"] = cabochon(SC["garnet"], [(10, 11, C("fruit", 3))])
    ic["icon-diamond"] = gem(KITE, SC["crys"], c=(8, 7), table=0.55)()
    ic["icon-heartfire-diamond"] = gem(HEART, SC["red"], c=(8, 8), table=0.5)()
    ic["icon-glimmerstone"] = glimmer()
    # crystals
    ic["icon-quartz-crystal"] = single(SC["crys"], w=8, ytip=2, ybase=14, tip=4)
    ic["icon-snow-beryl"] = single(sch("sage", 0, 1, 3, 4, 4), w=6, ytip=1, ybase=14, tip=3)
    ic["icon-sleet-zircon"] = single(SC["shoal"], w=9, ytip=4, ybase=13, tip=4)
    ic["icon-brook-tourmaline"] = single(SC["green"], w=6, ytip=1, ybase=14, tip=2, tipsc=SC["black"], stripes=True)
    ic["icon-icicle-selenite"] = single(SC["white"], w=5, ytip=1, ybase=14, tip=6, flip=True)
    ic["icon-furnace-citrine"] = cluster(SC["yellow"])
    ic["icon-heather-amethyst"] = cluster(SC["purple"])
    ic["icon-rime-crystal"] = cluster(SC["ice"])
    ic["icon-loam-crystal"] = cluster(SC["brown"])
    ic["icon-cinder-crystal"] = cluster(SC["ember"], base=SC["black"])
    ic["icon-smoulder-kyanite"] = blades(SC["blue"], tipsc=sch("amber", 0, 1, 2, 3, 4))
    ic["icon-tundra-celestine"] = blades(sch("water", 0, 3, 5, 6, 7))
    ic["icon-aurora-fluorite"] = octa(SC["green"], SC["purple"])
    ic["icon-fern-fluorite"] = octa(SC["lime"], SC["green"])
    ic["icon-barley-calcite"] = rhomb(SC["yellow"])
    # cabochons, tumbled, slabs, opals, pearl
    ic["icon-bellows-sunstone"] = cabochon(SC["orange"], [(9, 9, C("gold", 4)), (10, 8, C("gold", 4)), (7, 10, C("gold", 3)),
                                                       (11, 10, C("gold", 3))])
    ic["icon-pale-moonstone"] = cabochon(SC["white"], [(10, 10, C("azure", 3)), (11, 9, C("azure", 4)), (9, 11, C("azure", 3))])
    ic["icon-dune-jade"] = cabochon(SC["meadow"], disc=True)
    ic["icon-creek-carnelian"] = tumble([(8, 8.5, 5.8, 5.0), (9, 9, 5.5, 4.6)], SC["orange"],
                                        [(6, 8, C("amber", 4)), (7, 8, C("amber", 4)), (10, 10, C("wall", 2))])
    ic["icon-hearth-rhodonite"] = tumble([(8, 8.5, 5.8, 5.3)], SC["pink"],
                                         [(x, y, C("stone", 0)) for x, y in [(5, 9), (6, 8), (7, 8), (8, 9), (9, 10), (10, 10), (8, 5), (9, 6)]])
    ic["icon-lichen-serpentine"] = tumble([(8, 8.5, 5.9, 5.0), (7, 8, 5.2, 4.7)], sch("sage", 0, 1, 2, 3, 4),
                                          [(x, y, C("crop", 3)) for x, y in [(5, 8), (8, 6), (10, 9), (7, 11), (11, 7)]] +
                                          [(x, y, C("leaf", 5)) for x, y in [(6, 8), (9, 7), (9, 10)]])
    ic["icon-rime-labradorite"] = tumble([(8, 8.5, 6.0, 5.0)], SC["shoal"],
                                         [(x, y, C("water", 5)) for x, y in [(5, 9), (6, 8), (7, 8)]] +
                                         [(x, y, C("crop", 4)) for x, y in [(8, 9), (9, 9)]] +
                                         [(x, y, C("azure", 3)) for x, y in [(10, 10), (11, 9), (7, 9)]])
    ic["icon-tallow-chalcedony"] = tumble([(6, 9, 3.4, 3.4), (10, 9, 3.4, 3.4), (8, 6.5, 3.5, 3.2)], SC["cream"],
                                          [(5, 9, C("cream", 4)), (7, 5, C("cream", 4)), (10, 8, C("cream", 1))])
    ic["icon-moss-agate"] = slab(SC["green"], [C("limewash", 4), C("crop", 4), C("limewash", 3), C("crop", 3), C("leaf", 4)])
    ic["icon-forge-jasper"] = slab(sch("wall", 0, 1, 2, 3, 4), [C("fruit", 3), C("wall", 2), C("fruit", 2), C("amber", 2), C("fruit", 1)])
    ic["icon-rust-jasper"] = slab(sch("amber", 0, 1, 2, 3, 4), [C("amber", 3), C("amber", 2), C("dirt", 2), C("amber", 1), C("dirt", 1)])
    ic["icon-scorch-agate"] = slab(SC["black"], [C("amber", 3), C("wool", 1), C("fruit", 2), C("wool", 0), C("amber", 2)])
    ic["icon-kiln-sardonyx"] = slab(sch("bark", 0, 2, 3, 4, 5), [C("cream", 4), C("cloth", 2), C("cream", 3), C("bark", 3), C("cloth", 1)])
    ic["icon-frost-opal"] = opal(SC["white"], [(9, 9, C("azure", 3)), (10, 8, C("water", 5)), (7, 10, C("crop", 4)), (11, 10, C("root", 4)),
                                             (9, 11, C("azure", 4)), (6, 8, C("water", 6))], WHITE)
    ic["icon-pyre-opal"] = opal(sch("amber", 0, 1, 2, 3, 4), [(9, 9, C("fruit", 3)), (10, 8, C("gold", 4)), (7, 10, C("crop", 4)),
                                                              (11, 10, C("azure", 3)), (9, 11, C("fruit", 2)), (6, 8, C("gold", 3))], C("gold", 4))
    ic["icon-winter-pearl"] = pearl(sch("limewash", 0, 2, 3, 5, 6))
    ic["icon-amber-drop"] = tumble([(8, 10, 4.6, 4.2), (8, 6, 2.2, 3.2)], SC["orange"],
                                   [(7, 8, C("amber", 4)), (6, 9, C("amber", 4)), (9, 11, C("amber", 1)), (8, 5, C("gold", 4))])
    ic["icon-loam-crystal"] = cluster(SC["brown"])
    return ic


def main():
    # FROZEN since the shape pass (I8b, 2026-12-07): the icon PNGs carry it; no --force.
    sys.exit("minerals-seed is FROZEN: the icon PNGs carry the shape pass (I8b) and are edited with px")
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    only = set(filter(None, a.only.split(",")))
    for key, p in build().items():
        if only and key not in only:
            continue
        path = os.path.join(HERE, key + ".png")
        if os.path.exists(path) and not a.force:
            print("exists, skipped", key)
            continue
        px.write_indexed(p.idx, path)
        print("wrote", key)


if __name__ == "__main__":
    main()

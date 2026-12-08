"""IR9a: the first half of the `items-minerals` icons redrawn by the icon drawing rules (note 115):
ores, bars, geodes, plain stones, shards and crystals, on the mineral kit (`mineralkit.py`).

- Ores (4): one chunky faceted rock seen a little from above (lit top facet, two front facets,
  chipped silhouette) with three big lit metal nuggets in the tier ramp.
- Bars (4): one ingot on the diagonal, a lit top face with a stamped panel, an end face and a
  long front face in shadow; tier ramps copper `amber`, iron `silver`, gold `gold`,
  Hearthsilver `azure`.
- Geodes (4): one round rough stone cracked open, the cut face toward you, a pale rim and a
  crystal lined hollow (purple, icy, glowing magma, omni colour flecks).
- Plain stones and shards (7): each its own silhouette (coal faceted heap, stone boulder, clay
  pinched lump, hazel stone banded egg, obsidian shard, lava glass drop, glimmerstone).
- Crystals (15): single points on the diagonal, clusters of three to five points leaning out
  of a small rock, blades, two octahedra and a rhomb; each told by hue and one mark.

Writes art-source/icons-minerals/icon-<key>.png only with --write; the old `minerals-seed.py`
stays frozen and is never run. IR9b adds the other half from `draw_gems.py`.

    python3 art-source/icons-minerals/redraw/draw_minerals.py [--write] [--only=a,b]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import mineralkit as K  # noqa: E402
from mineralkit import box, cols6, dots, ell, lit, nugget, piece, poly, prism, render, sparkle  # noqa: E402

ST = ("stone", 0)

# ---- ores: one faceted rock, big nuggets ----

ROCK_TOP = poly((2.5, 6.5), (4, 4), (7, 2.6), (11, 2.8), (13.6, 5), (12, 7.6), (7.5, 8.6), (3.5, 8))
ROCK_L = poly((1.2, 8), (2.5, 6.2), (3.5, 8), (7.5, 8.6), (8.2, 14.6), (4.5, 14.2), (1.2, 12))
ROCK_R = poly((7.5, 8.6), (12, 7.6), (13.6, 5), (14.8, 6.5), (15.2, 10), (13.2, 13.6), (9, 14.8), (8.2, 14.6))


def rock(name="stone", steps=(0, 1, 2, 3, 4)):
    o, sh, mid, li, shine = steps
    a = render([piece([(ROCK_TOP, (name, li)), (ROCK_L, (name, mid)), (ROCK_R, (name, sh)),
                       (poly((9, 9), (12.5, 8), (12, 12), (9.5, 13)), (name, mid))], (name, o))])
    return dots(a, [(4, 4), (5, 4), (6, 3), (3, 5), (8, 3)], (name, shine))


def ore(ramp):
    a = rock()
    dots(a, [(9, 8), (10, 9), (5, 9), (6, 8)], ("stone", 1))  # cracks between the facets
    nugget(a, 5, 5, ramp, 0)
    nugget(a, 10, 4, ramp, 1)
    nugget(a, 3, 10, ramp, 2)
    nugget(a, 10, 10, ramp, 3)
    return a


# ---- bars: one ingot on the diagonal ----

def bar(name, o, sh, mid, li, shine):
    top = [(1.6, 8.2), (9.4, 3.6), (14.6, 6.6), (6.8, 11.2)]
    end = [(1.6, 8.2), (6.8, 11.2), (6.8, 15.0), (0.8, 11.8)]
    front = [(6.8, 11.2), (14.6, 6.6), (15.4, 10.2), (6.8, 15.0)]
    a = render([piece(box(top, end, front, ((name, li), (name, mid), (name, sh))), (name, o))])
    # the stamped panel: a sunk parallelogram, shaded on its top left lip, lit on the bottom right
    dots(a, [(5, 8), (6, 7), (7, 7), (8, 6), (9, 6), (10, 6)], (name, mid))
    dots(a, [(6, 9), (7, 9), (8, 8), (9, 8), (10, 7), (11, 7)], (name, shine))
    # the shine along the top face's far edge
    dots(a, [(3, 7), (4, 6), (5, 6), (6, 5), (7, 5), (8, 4), (9, 4)], (name, shine))
    return a


# ---- geodes: a round rough stone cut open ----

GEO = poly((1.2, 7), (2.6, 3.6), (5.6, 1.6), (9.6, 1.4), (12.8, 3), (14.8, 6.4), (15, 10.4), (13, 13.6),
           (9.4, 15), (5, 14.8), (2, 12.4))


CUT = poly((2.2, 8.8), (4.4, 6.8), (5.8, 7.8), (7.4, 5.4), (9.2, 6.6), (10.8, 4.4), (12.6, 6.0), (15.0, 6.8),
           (15.2, 10.6), (13.2, 13.8), (9.4, 15.4), (5.0, 15.0), (1.8, 12.6))
HOLLOW = poly((3.6, 10.4), (5.2, 8.8), (6.8, 9.4), (8.2, 7.4), (10.0, 8.4), (11.4, 7.2), (13.6, 8.6), (14.0, 11.0),
              (12.6, 12.6), (10.6, 14.0), (8.4, 13.4), (6.2, 14.2), (4.0, 12.6))


def _inside(pts, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def geode(rock_ramp, rim, lining, centre, flecks=()):
    """Split in half: the back half whole rough stone at the top left, the cut half in front
    tilted toward the viewer behind a jagged crack, a lumpy hollow filling most of the cut face,
    lined with crystal points (lit triangles pointing inward) round a lighter centre.
    lining: dark, mid, lit; centre: fill, glint."""
    name, o, sh, mid, li, shine = rock_ramp
    a = render([piece([(GEO, lit(name, sh, mid, li, shine))], (name, o)),
                piece([(CUT, rim)], (name, o))])
    pts = HOLLOW[1]
    hol = {(x, y) for y in range(16) for x in range(16) if _inside(pts, x + 0.5, y + 0.5)}
    nb = ((1, 0), (-1, 0), (0, 1), (0, -1))
    ring1 = {p for p in hol if any((p[0] + dx, p[1] + dy) not in hol for dx, dy in nb)}
    ring2 = {p for p in hol - ring1 if any((p[0] + dx, p[1] + dy) in ring1 for dx, dy in nb)}
    for x, y in hol:
        dots(a, [(x, y, centre[0])])
    for k, (x, y) in enumerate(sorted(ring1, key=lambda p: np.arctan2(p[1] - 10.6, p[0] - 8.8))):
        tooth = k % 3 == 0
        dots(a, [(x, y, lining[2] if tooth else lining[0])])
    for x, y in ring2:
        dots(a, [(x, y, lining[1])])
    # the tooth tips: one lit pixel stepping inward from each tooth
    for x, y in ring1:
        if a[y, x] == K.I(*lining[2]):
            cx, cy = 8.8 - x, 10.6 - y
            tx, ty = x + int(np.sign(cx)) * (abs(cx) >= abs(cy)), y + int(np.sign(cy)) * (abs(cy) > abs(cx))
            if (tx, ty) in ring2:
                dots(a, [(tx, ty, lining[2])])
    dots(a, [(8, 10), (9, 11)], centre[1])
    dots(a, [(4, 4), (5, 3), (6, 3), (3, 5)], (name, shine))
    return dots(a, flecks)


# ---- plain stones and shards ----

def coal():
    w = "wool"
    body = poly((1.0, 12.6), (2.6, 7.4), (5.6, 4.6), (8.2, 1.2), (11.4, 4.0), (14.4, 6.8), (15.2, 12.2),
                (12.0, 14.8), (4.4, 15.0))
    a = render([piece([
        (body, (w, 1)),
        (poly((2.6, 7.4), (5.6, 4.6), (8.2, 1.2), (8.6, 6.6), (5.2, 9.6)), (w, 3)),
        (poly((8.2, 1.2), (11.4, 4.0), (14.4, 6.8), (11.8, 9.0), (8.6, 6.6)), (w, 2)),
        (poly((1.0, 12.6), (2.6, 7.4), (5.2, 9.6), (6.4, 15.0), (4.4, 15.0)), (w, 2)),
        (poly((11.8, 9.0), (14.4, 6.8), (15.2, 12.2), (12.0, 14.8)), (w, 0)),
    ], ("needle", 0))])
    return dots(a, [(6, 4), (7, 3), (4, 7), (5, 6), (12, 6), (3, 10)], ("wool", 5))


def stone():
    s = "stone"
    body = poly((1.2, 10), (2.4, 6.4), (5.4, 4), (9.4, 3.6), (13, 5), (15, 8.4), (14.6, 12.4), (11, 14.4),
                (5, 14.4), (1.8, 13))
    a = render([piece([(body, lit(s, 1, 2, 3, 4)),
                       (poly((3, 7), (5.6, 4.6), (9.4, 4.2), (12.4, 5.6), (10, 8), (5, 8.6)), (s, 3))], (s, 0))])
    dots(a, [(4, 6), (5, 5), (6, 5), (7, 4)], (s, 4))
    return dots(a, [(9, 9), (10, 10), (10, 11), (11, 12)], (s, 1))  # one crack


def clay():
    r = "roof"
    a = render([piece([(ell(6.4, 9.6, 5.2, 4.6), lit(r, 1, 2, 3, 4)),
                       (ell(10.2, 8.6, 4.6, 5.4, 20), lit(r, 1, 2, 3, 4))], (r, 0))])
    # a thumb dent: dark on its top left lip, lit on the far wall
    dots(a, [(8, 7), (9, 6), (10, 6)], (r, 1))
    dots(a, [(9, 7), (10, 7), (8, 8)], (r, 2))
    dots(a, [(10, 8), (11, 7), (9, 8)], (r, 4))
    return dots(a, [(4, 7), (5, 6), (12, 4)], ("skin", 5))  # the wet sheen


def hazel_stone():
    b = "bark"
    a = render([piece([(ell(8, 8.6, 5.6, 7.0, -35), lit(b, 2, 3, 4, 5))], (b, 1))])
    yy, xx = np.mgrid[0:16, 0:16] + 0.5
    band = np.abs((xx - 8) * 0.6 + (yy - 8.6) * 0.8 - 0.6) < 0.9
    for y, x in zip(*np.nonzero(band & (a > 0))):
        if a[y, x] != K.I(b, 1):
            dots(a, [(x, y, ("cream", 3 if x + y < 17 else 2))])
    return dots(a, [(5, 4), (6, 3), (4, 5)], ("cream", 4))


def slag_obsidian():
    w = "wool"
    body = poly((1.2, 14.8), (1.8, 8.6), (5.4, 4.4), (10, 2.2), (14.8, 1.0), (13.6, 6.4), (11.4, 10.8),
                (6.8, 14.2))
    a = render([piece([
        (body, (w, 1)),
        (poly((1.2, 14.8), (1.8, 8.6), (5.4, 4.4), (10, 2.2), (14.8, 1.0), (8.4, 7.8), (4.4, 11.6)), (w, 3)),
        (poly((4.4, 11.6), (8.4, 7.8), (14.8, 1.0), (12.4, 7.0), (8.2, 10.0)), (w, 2)),
    ], (w, 0))])
    dots(a, [(3, 9), (4, 8), (5, 7), (6, 6), (7, 5), (9, 4), (10, 3), (12, 2)], ("azure", 4))
    dots(a, [(9, 7), (10, 6), (11, 5)], ("wool", 4))
    return dots(a, [(13, 2), (6, 6)], ("limewash", 6))


def lava_glass():
    # a chunk of volcanic glass: glossy glowing facets on the lit side, a dark cooled crust below
    body = poly((1.4, 9.6), (3.4, 4.6), (7.6, 1.8), (12, 2.6), (14.8, 6.4), (14.2, 11.6), (10.4, 14.6), (4.4, 14.2))
    a = render([piece([
        (body, ("wool", 1)),
        (poly((1.4, 9.6), (3.4, 4.6), (7.6, 1.8), (12, 2.6), (10.6, 7.4), (5.4, 10.4)), ("amber", 3)),
        (poly((10.6, 7.4), (12, 2.6), (14.8, 6.4), (13.6, 9.6)), ("amber", 2)),
        (poly((1.4, 9.6), (5.4, 10.4), (8.2, 13.6), (4.4, 14.2)), ("fruit", 2)),
        (poly((5.4, 10.4), (10.6, 7.4), (13.6, 9.6), (11.6, 12.4), (8.2, 13.6)), ("fruit", 3)),
    ], ("fruit", 0))])
    dots(a, [(6, 6), (7, 6), (6, 7), (7, 5)], ("gold", 4))  # the glow inside the glass
    dots(a, [(4, 5), (5, 4), (6, 3), (3, 7)], ("linen", 4))
    return dots(a, [(10, 13), (12, 11), (13, 10), (7, 14)], ("wool", 2))


def glimmerstone():
    g = "sage"
    body = poly((1.4, 10.6), (3, 6.2), (7, 4), (11.6, 4.4), (14.6, 7.6), (14.4, 12), (10.6, 14.6), (4.6, 14.6))
    a = render([piece([(body, (g, 2)),
                       (poly((3, 6.2), (7, 4), (11.6, 4.4), (10.4, 8), (5, 9)), (g, 3)),
                       (poly((10.4, 8), (11.6, 4.4), (14.6, 7.6), (14.4, 12), (11.4, 12.4)), (g, 1))], (g, 0))])
    dots(a, [(5, 11), (8, 12), (12, 9), (9, 7)], ("water", 7))
    dots(a, [(4, 6), (5, 5), (6, 5)], (g, 4))
    return sparkle(a, 10, 3, ("limewash", 6), ("cream", 4), size=2)


# ---- crystals ----

def C(o, l, m, d, S, L, M, c=None):
    return dict(o=o, l=l, m=m, d=d, S=S, L=L, M=M, c=c or S)


def point(base, tip, w, tl, cols, o, **kw):
    return render([piece(prism(base, tip, w, tl, cols, **kw), o, thr=0.3)])


def quartz():
    g = "glass"
    a = point((4.6, 14.8), (11.4, 0.6), 3.8, 7.0,
              (("limewash", 5), (g, 3), (g, 2), ("cream", 4), ("limewash", 6), (g, 3)), (g, 0), apex=0.3)
    return sparkle(a, 13, 3, ("limewash", 6), ("cream", 4))


def snow_beryl():
    # a long hexagonal prism leaning like the other points: three pale aqua faces, a flat lit
    # hexagonal top face, a snow fleck on a small rock at its foot
    s = "sage"
    L, P = K._frame((4.6, 14.2), (10.4, 3.2))
    w, a_, b_ = 4.0, 1.2, -1.6
    faces = [(poly(P(0, w), P(L, w), P(L, a_), P(0, a_)), (s, 4)),
             (poly(P(0, a_), P(L, a_), P(L, b_), P(0, b_)), (s, 3)),
             (poly(P(0, b_), P(L, b_), P(L, -w), P(0, -w)), (s, 2))]
    cap = poly(P(L, w), P(L + 1.8, w * 0.5), P(L + 1.8, -w * 0.5), P(L, -w), P(L - 1.8, -w * 0.5), P(L - 1.8, w * 0.5))
    stone_ = piece([(poly((1.4, 15.6), (2.4, 12.8), (5.4, 12.2), (8.4, 13.6), (8.6, 15.6)), lit("stone", 1, 2, 3, 4))],
                   ("stone", 0))
    a = render([piece(faces, (s, 0), thr=0.35), piece([(cap, ("linen", 3))], (s, 0), seam=False, thr=0.35), stone_])
    dots(a, [(9, 1), (8, 2), (7, 3)], ("cream", 4))
    return dots(a, [(2, 13), (3, 12), (2, 14)], ("linen", 4))  # snow on the rock


def sleet_zircon():
    s = "shoal"
    return point((5.2, 15.4), (10.8, 0.6), 4.4, 5.4, cols6(s, 0, 1, 2, 3, 4, ("linen", 4)), (s, 0), back=5.4,
                 apex=0.2)


def brook_tourmaline():
    c = "crop"
    cols = ((c, 4), (c, 3), (c, 2), ("wool", 4), ("wool", 2), ("wool", 1))
    a = point((5.4, 15.2), (11.0, 0.6), 3.4, 5.4, cols, (c, 0), apex=0.2)
    return dots(a, [(6, 13), (7, 11), (7, 9), (8, 12), (9, 10)], (c, 5))  # striations


def icicle_selenite():
    l = "limewash"
    cols = ((l, 6), (l, 4), (l, 3), ("cream", 4), (l, 5), (l, 3))
    a = point((11.4, 0.6), (4.6, 15.0), 3.8, 7.6, cols, (l, 1), apex=0.3)
    dots(a, [(9, 3), (9, 4), (8, 6), (8, 7)], ("cream", 4))  # the satin sheen
    return a


ROCKLET = poly((2.6, 13.4), (4.4, 11.6), (7.6, 11.0), (11.2, 11.4), (13.8, 12.8), (12.6, 15.2), (4, 15.4))


def rocklet(name="stone", steps=(0, 1, 2, 3, 4)):
    o, sh, mid, li, shine = steps
    return piece([(ROCKLET, (name, mid)),
                  (poly((2.6, 13.4), (4.4, 11.6), (7.6, 11.0), (11.2, 11.4), (9.4, 13.0), (5.4, 13.4)), (name, li)),
                  (poly((10.4, 13.0), (11.2, 11.4), (13.8, 12.8), (12.6, 15.2), (10.6, 15.4)), (name, sh))], (name, o))


CLUSTER = [  # base, tip, half width, tip length: back to front
    ((8.2, 12.6), (9.0, 0.6), 2.1, 3.8),
    ((6.2, 12.6), (1.6, 3.6), 1.8, 3.2),
    ((10.6, 12.6), (14.6, 4.4), 1.7, 3.0),
    ((5.6, 13.2), (4.4, 8.4), 1.3, 2.2),
]


def cluster(ramp, rock=("stone", (0, 1, 2, 3, 4)), points=CLUSTER, tipshine=None):
    name, o, sh, mid, li, shine = ramp
    ps = [piece(prism(b, t, w, tl, cols6(*ramp, tipshine=tipshine)), (name, o)) for b, t, w, tl in points]
    return render(ps + [rocklet(*rock)])


def furnace_citrine():
    a = cluster(("gold", 0, 1, 2, 3, 4), tipshine=("cream", 4))
    return dots(a, [(9, 3), (3, 5)], ("cream", 4))


def heather_amethyst():
    pts = CLUSTER[:3] + [((10.2, 13.2), (11.8, 8.6), 1.3, 2.0), ((5.6, 13.2), (4.2, 9.4), 1.2, 1.8)]
    return cluster(("root", 0, 2, 3, 4, 5), points=pts)


def rime_crystal():
    a = cluster(("water", 1, 5, 6, 7, 7), tipshine=("linen", 4))
    return dots(a, [(8, 2), (9, 2), (2, 4), (3, 4), (13, 5), (14, 5)], ("linen", 4))  # frost on the tips


def loam_crystal():
    pts = [((7.6, 12.6), (6.0, 1.4), 2.3, 3.6), ((10.4, 12.6), (14.0, 5.0), 2.0, 3.0),
           ((5.4, 13.2), (2.4, 7.6), 1.5, 2.2)]
    a = cluster(("dirt", 0, 1, 2, 3, 4), rock=("soil", (0, 1, 2, 3, 4)), points=pts)
    return dots(a, [(7, 7), (12, 8), (6, 10)], ("bark", 1))  # earthy inclusions


def cinder_crystal():
    a = cluster(("fruit", 0, 1, 2, 3, 4), rock=("wool", (0, 1, 1, 2, 3)), tipshine=("gold", 4))
    return dots(a, [(4, 13), (7, 14), (10, 13), (12, 14)], ("amber", 3))  # embers in the rock


def blade(base, tip, w, colsb, slope=1.2):
    """A flat bladed crystal: a broad lit face, a thin dark edge, a slanted squared tip."""
    L, P = K._frame(base, tip)
    return [
        (poly(P(0, w), P(L - slope, w), P(L, -0.2 * w), P(0, -0.2 * w)), colsb[0]),
        (poly(P(0, -0.2 * w), P(L, -0.2 * w), P(L - 0.4, -w), P(0, -w)), colsb[1]),
        (poly(P(L - slope - 0.8, w), P(L - slope, w), P(L, -0.2 * w), P(L - 1.2, -0.2 * w)), colsb[2]),
    ]


def smoulder_kyanite():
    z = "azure"
    bl = [((7.4, 12), (9.6, 1.0), 1.9), ((5.6, 12), (1.8, 3.6), 1.7), ((10.6, 12), (14.4, 4.4), 1.7)]
    ps = [piece(blade(b, t, w, ((z, 3), (z, 1), ("amber", 3))), (z, 0)) for b, t, w in bl]
    a = render(ps + [rocklet("wool", (0, 1, 1, 2, 3))])
    dots(a, [(8, 5), (8, 7), (3, 6), (13, 7)], (z, 4))
    return dots(a, [(9, 1), (2, 4), (14, 5)], ("gold", 4))  # the ember tips


def tundra_celestine():
    w_ = "water"
    pts = [((8, 11.6), (8.6, 2.0), 2.6, 3.0), ((5.4, 11.6), (2.4, 5.2), 2.2, 2.4),
           ((11, 11.6), (14, 5.8), 2.2, 2.4), ((9.6, 12.4), (11.2, 8.6), 1.4, 1.4),
           ((4.6, 12.6), (3.6, 9.8), 1.2, 1.2)]
    a = cluster(("glass", 0, 1, 2, 3, 3), rock=("stone", (0, 1, 2, 3, 4)), points=pts, tipshine=("limewash", 6))
    return dots(a, [(8, 4), (7, 6), (3, 7), (13, 7)], ("limewash", 6))  # the sky blue sheen


def octa(upper, lower, band=None):
    T, Lf, F, R, B = (8.4, 0.8), (1.0, 7.6), (9.2, 9.0), (15.0, 8.4), (7.4, 15.4)
    (un, uo, ush, umid, uli, ushine) = upper
    (ln, lo, lsh, lmid, lli, lshine) = lower
    a = render([piece([
        (poly(T, Lf, F), (un, uli)), (poly(T, F, R), (un, umid)),
        (poly(Lf, F, B), (ln, lmid)), (poly(F, R, B), (ln, lsh)),
    ], (un, uo))])
    dots(a, [(7, 2), (6, 3), (5, 4), (4, 5), (8, 2)], (un, ushine))
    if band:
        dots(a, band)
    return a


def aurora_fluorite():
    return octa(("crop", 0, 2, 3, 4, 5), ("root", 0, 1, 2, 3, 4))


def fern_fluorite():
    a = octa(("leaf", 0, 3, 4, 5, 6), ("leaf", 0, 1, 2, 3, 4))
    # a dark green growth band round the girdle
    return dots(a, [(3, 7), (4, 7), (5, 8), (6, 8), (7, 8), (10, 8), (11, 8), (12, 8), (13, 8)], ("crop", 1))


def seg(a, p0, p1, c):
    (x0, y0), (x1, y1) = p0, p1
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    return dots(a, [(int(x0 + (x1 - x0) * i / n), int(y0 + (y1 - y0) * i / n)) for i in range(n + 1)], c)


def barley_calcite():
    # a translucent rhombohedron in pale straw: three flat parallelogram faces with straight edges
    # (a value step from the top to the left to the right face), a lit front ridge and one
    # straight cleavage line across each side face; a dark outline and a cool grey brown shaded
    # face so it stands off the sand slot
    t = "thatch"
    A, B, C, D = (0.8, 5.4), (5.2, 0.8), (12.4, 2.4), (8.0, 7.0)
    h = (3.0, 8.0)
    A2, C2, D2 = (A[0] + h[0], A[1] + h[1]), (C[0] + h[0], C[1] + h[1]), (D[0] + h[0], D[1] + h[1])
    a = render([piece(box([A, B, C, D], [A, D, D2, A2], [D, C, C2, D2], ((t, 7), (t, 6), ("cream", 2))), (t, 1))])
    seg(a, (D[0] + 0.5, D[1] + 0.5), (D2[0] - 0.3, D2[1] - 0.8), ("limewash", 6))  # the front ridge
    seg(a, (A[0] + 1.4, A[1] + 4.0), (D[0] - 0.6, D[1] + 3.4), (t, 7))  # cleavage, left face
    seg(a, (D[0] + 1.6, D[1] + 3.4), (C[0] - 0.4, C[1] + 3.8), ("cream", 3))  # cleavage, right face
    dots(a, [(3, 5), (4, 4), (5, 3)], ("limewash", 6))  # the shine along the near top edge
    for y, x in zip(*np.nonzero(a)):  # keep the outline whole under the lines and shine
        if any(not (0 <= x + dx < 16 and 0 <= y + dy < 16) or a[y + dy, x + dx] == 0
               for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            a[y, x] = K.I(t, 1)
    return a


DRAW = {
    "copper-ore": lambda: ore(("amber", 1, 2, 3, 4)),
    "iron-ore": lambda: ore(("silver", 2, 3, 4, 5)),
    "gold-ore": lambda: ore(("gold", 1, 2, 3, 4)),
    "hearthsilver-ore": lambda: ore(("azure", 1, 2, 3, 4)),
    "copper-bar": lambda: bar("amber", 0, 1, 2, 3, 4),
    "iron-bar": lambda: bar("silver", 0, 2, 3, 4, 5),
    "gold-bar": lambda: bar("gold", 0, 1, 2, 3, 4),
    "hearthsilver-bar": lambda: bar("azure", 0, 1, 2, 3, 4),
    "geode": lambda: geode(("stone", 0, 1, 2, 2, 3), ("limewash", 5), (("root", 1), ("root", 3), ("root", 5)),
                           (("root", 4), ("linen", 4))),
    "frozen-geode": lambda: geode(("shoal", 0, 1, 1, 2, 3), ("limewash", 6), (("water", 3), ("water", 5), ("linen", 4)),
                                  (("water", 6), ("linen", 4))),
    "magma-geode": lambda: geode(("wool", 0, 1, 2, 2, 3), ("wool", 4), (("fruit", 1), ("fruit", 3), ("amber", 4)),
                                 (("amber", 3), ("gold", 4))),
    "omni-geode": lambda: geode(("stone", 0, 1, 2, 2, 3), ("stone", 4),
                                (("limewash", 2), ("limewash", 4), ("limewash", 6)), (("limewash", 5), ("cream", 4)),
                                flecks=[(6, 11, ("fruit", 3)), (11, 10, ("gold", 4)), (12, 11, ("lawn", 5)),
                                        (7, 12, ("azure", 3)), (10, 12, ("root", 4)), (9, 9, ("crop", 5))]),
    "coal": coal,
    "stone": stone,
    "clay": clay,
    "hazel-stone": hazel_stone,
    "slag-obsidian": slag_obsidian,
    "lava-glass": lava_glass,
    "glimmerstone": glimmerstone,
    "quartz-crystal": quartz,
    "snow-beryl": snow_beryl,
    "sleet-zircon": sleet_zircon,
    "brook-tourmaline": brook_tourmaline,
    "icicle-selenite": icicle_selenite,
    "furnace-citrine": furnace_citrine,
    "heather-amethyst": heather_amethyst,
    "rime-crystal": rime_crystal,
    "loam-crystal": loam_crystal,
    "cinder-crystal": cinder_crystal,
    "smoulder-kyanite": smoulder_kyanite,
    "tundra-celestine": tundra_celestine,
    "aurora-fluorite": aurora_fluorite,
    "fern-fluorite": fern_fluorite,
    "barley-calcite": barley_calcite,
}


from draw_gems import GEMS  # noqa: E402  (IR9b: the other half)

DRAW.update(GEMS)


def build(names=None):
    return {n: np.asarray(f(), np.uint8) for n, f in DRAW.items() if not names or n in names}


if __name__ == "__main__":
    only = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")), "")
    built = build(set(filter(None, only.split(","))))
    if "--write" in sys.argv:
        K.write(built, OUT)
        print("wrote", len(built))
    else:
        print("built", len(built), "(no --write)")

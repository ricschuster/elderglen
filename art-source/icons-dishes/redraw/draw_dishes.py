"""IR8: the 30 dish icons redrawn by the icon drawing rules (note 115).

- Soups and stews (5): one deep `azure` bowl seen a little from above (rim, lit outer wall, a
  foot), the broth surface with raised chunks; each told by one bold detail standing out of it.
- Plated dishes (7): one `cream` plate with a lit rim and a front edge, the food piled high.
- Baked goods (4): solid blocks or rounds with a lit top face and a side face.
- Fruit, eggs, frost berry, tea leaf (10): whole and lit, 12 to 15 px, sizes varied.
- Herb tea, life elixir, oil of garlic, miners treat (4): a cup on a saucer, a round flask, a
  square shouldered bottle, a wrapped sweet.

Everything is drawn on the IR5 shape kit (`draw_goods.draw_shapes`) plus a few hand touches.
Writes art-source/icons-dishes/icon-*.png only with --write; the old `dishes-seed.py` stays
frozen and is never run.

    python3 art-source/icons-dishes/redraw/draw_dishes.py [--write]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-fish-goods", "redraw"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-artisan", "redraw"))
import draw_goods as dg  # noqa: E402
from draw_artisan import dots, ell, stamp  # noqa: E402
from draw_goods import px  # noqa: E402


def R(name, *steps):
    """A ramp for the shape kit: name, then outline, shadow, mid, light, shine steps."""
    return (name,) + (tuple(steps) if steps else (0, 1, 2, 3, 4))


def P(shape, ramp, **kw):
    return dict(shape=shape, ramp=ramp, **kw)


def poly(*pts):
    return ("poly", list(pts))


def tube(*pts):
    return ("tube", list(pts))


def shapes(*parts, touches=()):
    a = dg.draw_shapes(dict(parts=list(parts)))
    return dots(a, touches)


def put(a, pts, c):
    for x, y in pts:
        a[y, x] = dg.I(*c)
    return a


STEAM = [(10, 0), (11, 1), (11, 2), (10, 3)]

def leaf(tip, base, w, ramp=R("lawn", 0, 2, 3, 5, 6)):
    """A pointed leaf from base to tip: a lens polygon, width w at its middle."""
    (x0, y0), (x1, y1) = base, tip
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    n = (dx * dx + dy * dy) ** 0.5
    ox, oy = -dy / n * w, dx / n * w
    return P(poly(base, (mx + ox, my + oy), tip, (mx - ox, my - oy)), ramp)


# ---- soups and stews: one deep bowl ----

AZ = R("azure")
WALLB = (0.6, 0.15, -0.35)  # the bowl wall leans light: a glazed bowl, not a dark pit


def bowl(broth, chunks=(), steam=True):
    """The shared bowl: foot, lit outer wall, rim, broth surface; `chunks` are parts raised out
    of the broth (drawn after it)."""
    parts = [
        P(poly((5.0, 13.0), (11.0, 13.0), (10.4, 15.4), (5.6, 15.4)), R("azure", 0, 1, 1, 2, 2)),
        P(ell(8.0, 7.4, 7.6, 7.2), AZ, clip=(0, 7.4, 16, 16), bands=WALLB),
        P(ell(8.0, 7.4, 7.6, 3.6), R("azure", 0, 2, 3, 4, 4), bands=WALLB),
        P(ell(8.0, 7.7, 6.3, 2.8), (broth[0], broth[2]) + broth[2:], bands=(0.9, 0.1, -0.6)),
    ] + list(chunks)
    a = dg.draw_shapes(dict(parts=parts))
    put(a, [(2, 11), (3, 12)], ("azure", 4))  # the glaze shine down the lit wall
    if steam:
        put(a, STEAM, ("linen", 4))
    return a


def wisp(a, x):
    return put(a, [(x, 0), (x - 1, 1), (x - 1, 2), (x, 3)], ("linen", 4))


def algae_soup():
    # a green broth with two broad weed fronds rising out of it
    fr = R("lawn", 0, 3, 4, 5, 6)
    a = bowl(R("leaf", 0, 2, 3, 4, 5), [
        P(ell(4.4, 8.0, 1.6, 1.2), R("leaf", 0, 2, 3, 4, 5)),
        leaf((5.4, 1.4), (8.2, 8.4), 1.6, fr),
        leaf((12.4, 0.4), (9.0, 8.6), 2.0, fr),
    ], steam=False)
    return put(a, [(11, 2), (10, 3), (10, 4), (9, 5), (9, 6)], ("lawn", 2))


def fisher_stew():
    # a creamy chowder with a fish tail standing up out of it, a potato chunk
    tail = R("shoal", 0, 2, 3, 4, 4)
    a = bowl(R("thatch", 2, 4, 5, 6, 7), [
        P(ell(4.6, 8.0, 1.8, 1.4), R("gold", 0, 2, 3, 4, 4)),
        P(tube((9.8, 8.8, 1.9), (10.2, 4.8, 1.3)), tail),
        P(poly((10.2, 6.0), (5.8, 0.0), (8.6, 0.8), (10.3, 2.6), (12.0, 0.6), (15.0, 0.0)), tail),
    ], steam=False)
    put(a, [(8, 1), (9, 2), (13, 1), (12, 2)], ("shoal", 2))
    return wisp(a, 4)


def mushroom_stew():
    # an earthy brown stew with one big tan mushroom cap and a smaller one floating mid bowl,
    # each a lit dome over a pale rim underside
    cap = R("thatch", 0, 5, 6, 6, 7)
    under = R("cream", 0, 4, 4, 4, 4)
    a = bowl(R("bark", 0, 1, 2, 3, 3), [
        P(ell(5.0, 7.6, 2.4, 2.2), cap, clip=(0, 0, 16, 7.8)),
        P(ell(5.0, 7.8, 2.2, 0.8), under, clip=(0, 7.8, 16, 16)),
        P(ell(9.6, 6.8, 3.6, 3.2), cap, clip=(0, 0, 16, 7.4)),
        P(ell(9.6, 7.4, 3.4, 1.1), under, clip=(0, 7.4, 16, 16)),
    ], steam=False)
    put(a, [(8, 4), (4, 6)], ("cream", 4))
    return wisp(a, 13)


def pumpkin_soup():
    # a thick amber soup with a big cream swirl and two pumpkin seeds, steam
    a = bowl(R("amber", 0, 2, 3, 4, 4), [], steam=False)
    put(a, [(5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (10, 7), (10, 8), (9, 9), (8, 9), (7, 9), (6, 8),
            (7, 7), (8, 7)], ("cream", 4))
    put(a, [(6, 7), (9, 8), (5, 9), (6, 9)], ("cream", 3))
    put(a, [(11, 9), (12, 9), (4, 7)], ("lawn", 3))
    put(a, [(8, 0), (9, 1), (9, 2), (8, 3), (8, 4)], ("linen", 4))
    return put(a, [(4, 1), (5, 2), (5, 3)], ("linen", 4))


def harvest_hotpot():
    # a red stew with a big carrot and a pea standing out of it
    a = bowl(R("fruit", 0, 1, 2, 3, 4), [
        P(ell(4.6, 8.4, 1.8, 1.4), R("cream", 0, 2, 3, 4, 4)),
        P(tube((11.4, 9.0, 1.9), (9.6, 4.0, 1.4), (8.6, 1.8, 0.7)), R("wall", 0, 2, 3, 4, 5)),
        P(ell(5.2, 5.4, 2.2, 2.2), R("lawn", 0, 3, 4, 5, 6)),
    ], steam=False)
    put(a, [(9, 0), (8, 1), (10, 0), (7, 0)], ("lawn", 4))
    put(a, [(10, 6), (11, 8), (9, 4)], ("wall", 2))
    return put(a, [(4, 4)], ("cream", 4))


# ---- plated dishes: one plate, the food piled high ----

def plate(food, touches=()):
    parts = [
        P(ell(8.0, 12.6, 7.6, 3.0), R("cream", 0, 1, 1, 2, 2)),
        P(ell(8.0, 12.0, 7.6, 3.0), R("cream", 0, 2, 3, 4, 4)),
        P(ell(8.0, 12.2, 5.4, 1.8), R("cream", 0, 3, 3, 3, 3), outline=False, flat=3),
    ] + list(food)
    a = dg.draw_shapes(dict(parts=parts))
    put(a, [(1, 11), (2, 10)], ("linen", 4))
    return dots(a, touches)


def fried_egg():
    # a fried egg with a wobbly white and a round domed yolk with a shine
    a = plate([
        P(ell(7.6, 8.8, 6.6, 4.4, -8), R("cream", 1, 2, 3, 4, 4)),
        P(ell(4.0, 9.8, 2.6, 2.0), R("cream", 1, 2, 3, 4, 4), seam=False),
        P(ell(11.6, 7.6, 2.4, 2.0), R("cream", 1, 2, 3, 4, 4), seam=False),
    ], [(12, 6, ("cream", 4)), (3, 9, ("linen", 4))])
    stamp(a, 5, 5, [".ooo.", "oslmo", "olmdo", "omddo", ".ooo."],
          {"o": ("amber", 0), "s": ("cream", 4), "l": ("gold", 4), "m": ("gold", 3), "d": ("gold", 2)})
    return dots(a, [(1, 8, None), (14, 9, None), (7, 4, None)])


def hearty_omelette():
    # a fat folded omelette, its round fold toward us, a herb sprinkle on top
    return plate([
        P(ell(8.0, 9.2, 6.6, 4.8), R("gold", 0, 1, 2, 3, 4), clip=(0, 0, 16, 10.6)),
        P(ell(8.0, 10.4, 6.6, 1.6), R("gold", 0, 1, 2, 2, 2), clip=(0, 10.4, 16, 16)),
    ], [(6, 6, ("lawn", 3)), (9, 5, ("lawn", 3)), (11, 7, ("lawn", 2)), (5, 8, ("lawn", 2)),
        (8, 7, ("fruit", 3)), (4, 6, ("cream", 4)), (5, 5, ("cream", 4))])


def innkeepers_roast():
    # a roast joint: a glossy brown oval with crackling lines, a pale bone with a knob to the top
    # right, a green sprig
    a = plate([
        P(tube((10.4, 6.6, 1.1), (13.0, 3.4, 1.0)), R("cream", 0, 2, 3, 4, 4)),
        P(ell(13.0, 2.4, 1.2, 1.2), R("cream", 0, 2, 3, 4, 4)),
        P(ell(14.2, 3.6, 1.2, 1.2), R("cream", 0, 2, 3, 4, 4)),
        P(ell(7.0, 8.4, 6.6, 4.8, -18), R("bark", 0, 2, 3, 4, 5)),
    ])
    for x0, y0 in ((3, 9), (5, 11), (6, 6)):
        put(a, [(x0, y0), (x0 + 1, y0 - 1), (x0 + 2, y0 - 2)], ("bark", 2))
    put(a, [(9, 11), (10, 10), (11, 9)], ("bark", 2))
    put(a, [(4, 6), (5, 5), (6, 4)], ("cream", 4))
    return put(a, [(2, 12), (3, 12), (3, 13), (1, 11)], ("lawn", 4))


def cheese_melt():
    # a thick slice of toast seen from above, its crust round the top lobes, a slab of cheese
    # melting over it and running down the front
    crust = R("amber", 0, 1, 2, 3, 3)
    a = plate([
        P(poly((2.2, 6.0), (13.8, 6.0), (13.8, 12.2), (2.2, 12.2)), crust),
        P(ell(5.0, 5.4, 3.2, 2.8), crust, seam=False),
        P(ell(11.0, 5.4, 3.2, 2.8), crust, seam=False),
        P(poly((3.4, 5.6), (12.6, 5.6), (12.6, 11.0), (3.4, 11.0)), R("thatch", 3, 4, 5, 6, 6), outline=False),
        P(poly((3.6, 4.4), (11.8, 4.4), (12.8, 8.6), (11.2, 10.6), (10.0, 9.0), (8.0, 12.6), (6.8, 9.6),
               (4.6, 11.2), (3.2, 8.6)), R("gold", 1, 2, 3, 4, 4)),
    ], [(4, 5, ("cream", 4)), (5, 5, ("cream", 4)), (8, 12, ("gold", 2))])
    return a


def baked_potato():
    # a jacket potato on the diagonal, matte brown skin with eye specks, split along its length,
    # the cream inside bulging out and a butter square on top
    skin = R("bark", 0, 2, 3, 3, 4)
    a = plate([
        P(ell(8.0, 8.4, 7.4, 4.4, -28), skin, bands=(0.9, 0.3, -0.2)),
        P(ell(8.0, 7.6, 5.8, 2.5, -28), R("cream", 1, 3, 4, 4, 4), bands=(0.9, -0.2, -0.6)),
        P(poly((6.2, 5.2), (9.2, 4.4), (10.0, 7.4), (7.0, 8.2)), R("gold", 1, 3, 4, 4, 4), flat=4),
    ])
    put(a, [(7, 6)], ("cream", 4))
    put(a, [(3, 11), (12, 5), (11, 10), (5, 12)], ("bark", 1))
    return put(a, [(4, 8), (11, 6)], ("cream", 4))


def mayo_slaw():
    # a heaped mound of slaw: cream dressing, green and orange shreds
    a = plate([
        P(ell(8.0, 8.4, 6.2, 4.8), R("cream", 0, 2, 3, 4, 4)),
    ])
    put(a, [(5, 6), (6, 7), (9, 5), (10, 6), (11, 9), (12, 8), (7, 10)], ("lawn", 4))
    put(a, [(6, 9), (7, 5), (8, 6), (10, 9), (11, 7), (4, 8)], ("amber", 3))
    put(a, [(8, 8), (5, 10), (12, 10), (9, 11)], ("lawn", 2))
    return put(a, [(5, 5), (6, 4)], ("linen", 4))


def garden_salad():
    # a heap of shaped leaves with two red tomatoes on top
    lf = R("lawn", 0, 2, 3, 5, 6)
    return plate([
        P(ell(4.8, 9.0, 3.6, 2.6, -25), lf),
        P(ell(11.2, 9.0, 3.6, 2.6, 25), lf),
        P(ell(8.0, 7.2, 4.4, 3.2), R("lawn", 0, 2, 4, 5, 6)),
        P(ell(6.0, 7.6, 2.2, 2.0), R("fruit", 0, 1, 2, 3, 4)),
        P(ell(10.2, 6.4, 2.2, 2.0), R("fruit", 0, 1, 2, 3, 4)),
        P(ell(8.4, 10.2, 1.8, 1.4), R("cream", 0, 2, 3, 4, 4)),
    ], [(5, 6, ("cream", 4)), (9, 5, ("cream", 4)), (8, 4, ("lawn", 6))])


# ---- baked goods: blocks and rounds, a top face and a side face ----

def bread():
    # a tall oval loaf: a lit domed crust with three scores, the darker side below
    a = shapes(
        P(ell(8.0, 10.2, 7.4, 4.6), R("amber", 0, 1, 1, 2, 2)),
        P(ell(8.0, 8.0, 7.4, 5.2, -6), R("amber", 0, 1, 2, 3, 4), clip=(0, 0, 16, 12.2)),
    )
    for x0, y0 in ((4, 7), (7, 6), (10, 5)):
        put(a, [(x0, y0 + 2), (x0 + 1, y0 + 1), (x0 + 2, y0)], ("amber", 1))
        put(a, [(x0, y0 + 1), (x0 + 1, y0)], ("gold", 4))
    return a


def honey_cake():
    # a square slab: cream top with honey pooling, two cake layers and a filling on the front face
    a = shapes(
        P(poly((1.2, 7.0), (11.0, 7.0), (11.0, 14.4), (1.2, 14.4)), R("amber", 0, 2, 3, 3, 3), flat=3),
        P(poly((11.0, 7.0), (14.8, 3.6), (14.8, 11.0), (11.0, 14.4)), R("amber", 0, 1, 1, 1, 1), flat=1),
        P(poly((1.2, 7.0), (5.0, 3.6), (14.8, 3.6), (11.0, 7.0)), R("cream", 0, 3, 3, 4, 4), flat=4),
    )
    put(a, [(x, 10) for x in range(2, 11)], ("cream", 4))
    put(a, [(x, 11) for x in range(2, 11)], ("cream", 3))
    put(a, [(12, y) for y in (9, 10)] + [(13, 8), (14, 7)], ("cream", 2))
    # honey on top and a drip down the front
    put(a, [(6, 5), (7, 5), (8, 5), (9, 5), (10, 4), (7, 6), (8, 6), (9, 6), (5, 6)], ("gold", 3))
    put(a, [(7, 7), (7, 8), (8, 7)], ("gold", 2))
    put(a, [(7, 9)], ("gold", 3))
    put(a, [(8, 4), (6, 4)], ("gold", 4))
    return put(a, [(2, 7), (3, 6)], ("linen", 4))


def market_pie():
    # a deep round pie: crimped amber crust round a lattice over red fruit, the side face below
    a = shapes(
        P(ell(8.0, 9.4, 7.6, 5.4), R("amber", 0, 1, 2, 2, 2)),
        P(ell(8.0, 7.6, 7.6, 5.4), R("gold", 0, 2, 3, 4, 4)),
        P(ell(8.0, 7.6, 5.6, 3.8), R("fruit", 0, 1, 2, 3, 4)),
    )
    lat = ("gold", 3)
    for x in (5, 8, 11):
        put(a, [(x, y) for y in range(4, 12) if a[y, x] in {dg.I("fruit", s) for s in range(5)}], lat)
    for y in (6, 9):
        put(a, [(x, y) for x in range(2, 15) if a[y, x] in {dg.I("fruit", s) for s in range(5)}], lat)
    put(a, [(5, 4), (4, 5), (5, 6), (8, 6), (5, 9), (8, 9)], ("gold", 4))
    put(a, [(3, 13), (6, 14), (9, 14), (12, 13)], ("amber", 3))
    return a


def inn_custard():
    # a round cream ramekin seen from above: a wide lit rim round a glossy caramel disc with a
    # shine arc, a short fluted side band below
    a = shapes(
        P(ell(8.0, 7.0, 7.2, 7.4), R("cream", 0, 2, 3, 4, 4), clip=(0, 7.0, 16, 16)),
        P(ell(8.0, 7.0, 7.2, 4.6), R("cream", 0, 3, 4, 4, 4)),
        P(ell(8.0, 7.2, 5.6, 3.2), R("amber", 1, 2, 3, 4, 4), bands=(0.85, 0.2, -0.5)),
    )
    for x in (3, 5, 8, 11, 13):
        put(a, [(x, y) for y in range(12, 14) if a[y, x] == dg.I("cream", 3) or a[y, x] == dg.I("cream", 4)
                or a[y, x] == dg.I("cream", 2)], ("cream", 1))
    put(a, [(4, 6), (5, 5), (6, 5), (7, 4)], ("gold", 4))
    return put(a, [(1, 6), (2, 5)], ("linen", 4))


# ---- fruit, eggs, frost berry, tea leaf ----

STEM = R("bark", 0, 1, 2, 3, 3)


def apple():
    # a big round apple with a clear cleft, stem and one leaf
    a = shapes(
        P(ell(5.6, 9.4, 4.8, 5.4), R("fruit")),
        P(ell(10.4, 9.4, 4.8, 5.4), R("fruit"), seam=False),
        P(tube((8.0, 5.0, 0.9), (9.2, 1.6, 0.8)), STEM),
        leaf((14.4, 1.2), (9.6, 3.4), 1.7),
    )
    put(a, [(7, 5), (8, 5), (8, 6)], ("fruit", 1))
    return put(a, [(3, 6), (4, 6), (3, 7)], ("cream", 4))


def apricot():
    # a small amber stone fruit with a seam and a blush, a leaf
    a = shapes(
        P(ell(7.8, 9.8, 5.5, 5.0), R("amber", 0, 1, 2, 3, 4)),
        P(tube((8.2, 5.4, 0.8), (8.6, 3.6, 0.7)), STEM),
        leaf((13.0, 2.6), (9.0, 4.6), 1.5),
    )
    put(a, [(8, 6), (9, 7), (9, 8), (9, 9), (8, 10)], ("amber", 2))
    put(a, [(10, 11), (11, 10), (10, 12)], ("fruit", 3))
    return put(a, [(5, 7), (6, 6)], ("cream", 4))


def cherry():
    # a pair of small cherries on forked stems from one leafy top
    stem = R("lawn", 0, 1, 2, 3, 3)
    a = shapes(
        P(tube((5.0, 10.0, 0.7), (7.0, 4.0, 0.7), (9.0, 1.4, 0.6)), stem),
        P(tube((11.2, 9.0, 0.7), (9.0, 1.4, 0.6)), stem),
        leaf((14.4, 1.6), (9.4, 2.2), 1.4),
        P(ell(4.6, 11.6, 3.4, 3.2), R("fruit")),
        P(ell(11.2, 10.8, 3.4, 3.2), R("fruit")),
    )
    put(a, [(3, 10), (10, 9)], ("cream", 4))
    return a


def orange():
    # a big dimpled sphere with a navel leaf
    a = shapes(
        P(ell(8.0, 9.0, 6.4, 6.0), R("wall", 0, 2, 3, 4, 5)),
        leaf((13.0, 1.6), (8.4, 3.6), 1.5),
    )
    put(a, [(5, 9), (8, 11), (11, 8), (10, 12), (6, 12)], ("wall", 3))
    put(a, [(8, 4)], ("lawn", 2))
    return put(a, [(4, 6), (5, 5)], ("cream", 4))


def peach():
    # a soft round peach, a cleft down the side, a red blush, a leaf
    a = shapes(
        P(ell(8.0, 9.4, 6.0, 5.6), R("skin", 1, 2, 3, 4, 5)),
        P(tube((7.8, 4.6, 0.8), (7.6, 2.6, 0.7)), STEM),
        leaf((12.6, 1.6), (8.4, 3.8), 1.5),
    )
    put(a, [(8, 5), (9, 6), (9, 7), (9, 8), (8, 9)], ("skin", 2))
    put(a, [(10, 10), (11, 11), (12, 10), (11, 9), (10, 12)], ("fruit", 3))
    return put(a, [(4, 7), (5, 6)], ("cream", 4))


def pomegranate():
    # a dark red round with a spiky crown on top and a split on the front showing seeds
    a = shapes(
        P(ell(8.0, 9.8, 6.8, 5.8), R("cloth", 0, 1, 2, 3, 4)),
        P(poly((5.8, 5.2), (5.0, 0.6), (6.8, 2.4), (8.0, 0.0), (9.2, 2.4), (11.0, 0.6), (10.2, 5.2)),
          R("cloth", 0, 1, 2, 3, 3)),
        P(poly((7.8, 9.2), (14.6, 7.0), (13.0, 14.6)), R("linen", 1, 2, 3, 4, 4)),
        P(poly((9.2, 9.6), (13.6, 8.4), (12.6, 13.2)), R("cloth", 0, 0, 0, 0, 0), flat=0, outline=False),
    )
    put(a, [(10, 9), (12, 9), (11, 10), (12, 11)], ("cloth", 4))
    put(a, [(11, 9), (10, 10), (12, 10), (11, 11)], ("cloth", 3))
    put(a, [(12, 12)], ("cloth", 5))
    return put(a, [(4, 6), (3, 7)], ("cream", 4))


def egg():
    a = shapes(P(ell(8.0, 8.6, 5.4, 7.0), R("cream", 0, 2, 3, 4, 4), bands=(0.9, 0.3, -0.25)))
    return put(a, [(5, 5), (6, 4)], ("linen", 4))


def duck_egg():
    a = shapes(P(ell(8.0, 8.6, 5.8, 7.0), R("sage", 0, 1, 2, 3, 4)))
    put(a, [(9, 7), (11, 10), (7, 12), (10, 13)], ("sage", 2))
    return put(a, [(5, 4), (4, 5)], ("cream", 4))


def frost_berry():
    # a cluster of three icy blue berries on a twig, frost sparks
    berry = R("azure", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((8.0, 5.6, 0.7), (9.6, 1.6, 0.6)), STEM),
        leaf((14.0, 1.4), (9.6, 2.6), 1.3, R("sage", 0, 1, 2, 3, 4)),
        P(ell(5.0, 8.2, 3.4, 3.4), berry),
        P(ell(11.0, 8.4, 3.4, 3.4), berry),
        P(ell(8.0, 12.0, 3.4, 3.4), berry),
    )
    put(a, [(4, 7), (10, 7), (7, 11)], ("cream", 4))
    dg.fishkit.sparkles(a, [(1, 3), (14, 12)], ("azure", 4))
    return a


def tea_leaf():
    # a two leaf tip: a big pointed leaf with a midrib and notched edge, a small bud leaf
    lf = R("lawn", 0, 2, 3, 4, 5)
    a = shapes(
        P(tube((2.0, 14.4, 0.7), (5.0, 11.0, 0.8)), R("lawn", 0, 1, 2, 3, 3)),
        leaf((9.0, 2.0), (5.4, 10.8), 2.0, R("lawn", 0, 1, 2, 3, 4)),
        leaf((15.2, 0.4), (4.2, 12.0), 5.2, lf),
    )
    put(a, [(6, 10), (7, 9), (8, 8), (9, 7), (10, 6), (11, 5), (12, 4), (13, 3)], ("lawn", 5))
    put(a, [(9, 10), (13, 6)], ("lawn", 0))
    return a


# ---- drinks and the forge goods ----

def herb_tea():
    # a deep azure cup of green tea on a saucer, a loop handle, steam
    a = shapes(
        P(ell(8.0, 12.8, 7.6, 2.8), R("azure", 0, 1, 2, 3, 4), bands=WALLB),
        P(tube((11.6, 6.6, 1.1), (14.4, 7.4, 1.1), (14.0, 10.0, 1.1), (11.6, 10.8, 1.0)), AZ, bands=WALLB),
        P(ell(7.2, 6.2, 5.4, 6.6), AZ, clip=(0, 6.2, 16, 16), bands=WALLB),
        P(ell(7.2, 6.2, 5.4, 2.4), R("azure", 0, 2, 3, 4, 4), bands=WALLB),
        P(ell(7.2, 6.4, 4.2, 1.6), R("leaf", 2, 3, 4, 5, 5), bands=(0.9, 0.1, -0.6)),
    )
    put(a, [(13, 8), (13, 9)], ("azure", 0))
    put(a, [(3, 8), (3, 9), (4, 10)], ("azure", 4))
    put(a, [(5, 6)], ("leaf", 6))
    return put(a, [(6, 0), (7, 1), (7, 2), (6, 3), (9, 0), (10, 1)], ("linen", 4))


def life_elixir():
    # a round glass flask of red, a neck and a cork, a glint and two sparks
    a = shapes(
        P(ell(8.0, 10.2, 6.2, 5.4), R("cloth", 0, 1, 2, 3, 4)),
        P(tube((8.0, 5.6, 1.6), (8.0, 2.8, 1.4)), R("glass", 0, 1, 2, 3, 3)),
        P(poly((6.2, 0.2), (9.8, 0.2), (9.6, 2.4), (6.4, 2.4)), R("bark", 0, 2, 3, 4, 5)),
    )
    put(a, [(4, 8), (4, 9), (5, 7)], ("cream", 4))
    put(a, [(3, 11), (4, 12)], ("cloth", 5))
    dg.fishkit.sparkles(a, [(1, 2), (14, 4)], ("cloth", 5))
    return a


def oil_of_garlic():
    # a square shouldered bottle of gold oil: front face, a dark side face, a cork, a garlic label
    a = shapes(
        P(poly((3.0, 6.0), (11.0, 6.0), (11.0, 15.0), (3.0, 15.0)), R("gold", 0, 2, 3, 3, 3), flat=3),
        P(poly((11.0, 6.0), (13.6, 4.4), (13.6, 13.4), (11.0, 15.0)), R("gold", 0, 1, 1, 1, 1), flat=1),
        P(poly((3.0, 6.0), (5.6, 4.0), (13.6, 4.4), (11.0, 6.0)), R("gold", 0, 3, 3, 4, 4), flat=4),
        P(poly((6.6, 1.4), (10.0, 1.4), (10.0, 4.8), (6.6, 4.8)), R("glass", 0, 1, 2, 3, 3)),
        P(poly((6.6, 0.0), (10.0, 0.0), (10.0, 1.8), (6.6, 1.8)), R("bark", 0, 2, 3, 4, 5)),
        P(poly((4.0, 8.8), (10.0, 8.8), (10.0, 13.2), (4.0, 13.2)), R("cream", 2, 3, 4, 4, 4), flat=4),
        P(ell(7.0, 11.0, 1.9, 1.7), R("linen", 1, 2, 3, 4, 4)),
    )
    put(a, [(7, 9)], ("lawn", 3))
    return put(a, [(4, 7), (4, 8)], ("cream", 4))


def miners_treat():
    # a wrapped sweet lying flat: a fat round middle with a stone band, paper twists flaring
    # symmetric on both ends (a bow tie)
    paper = R("cream", 0, 2, 3, 4, 4)
    a = shapes(
        P(poly((0.4, 3.8), (5.2, 6.6), (5.2, 9.4), (0.4, 12.2)), paper),
        P(poly((15.6, 3.8), (10.8, 6.6), (10.8, 9.4), (15.6, 12.2)), paper),
        P(ell(8.0, 8.0, 4.6, 4.2), R("amber", 0, 1, 2, 3, 4)),
    )
    put(a, [(7, y) for y in range(4, 13)], ("stone", 3))
    put(a, [(8, y) for y in range(4, 13)], ("stone", 2))
    put(a, [(2, 7), (3, 8), (2, 9), (13, 7), (12, 8), (13, 9)], ("cream", 2))
    return put(a, [(5, 6), (6, 5)], ("cream", 4))


DRAW = {
    "icon-apple": apple,
    "icon-apricot": apricot,
    "icon-cherry": cherry,
    "icon-forge-life-elixir": life_elixir,
    "icon-forge-miners-treat": miners_treat,
    "icon-forge-oil-of-garlic": oil_of_garlic,
    "icon-good-algae-soup": algae_soup,
    "icon-good-baked-potato": baked_potato,
    "icon-good-bread": bread,
    "icon-good-cheese-melt": cheese_melt,
    "icon-good-duck-egg": duck_egg,
    "icon-good-egg": egg,
    "icon-good-fisher-stew": fisher_stew,
    "icon-good-fried-egg": fried_egg,
    "icon-good-frost-berry": frost_berry,
    "icon-good-garden-salad": garden_salad,
    "icon-good-harvest-hotpot": harvest_hotpot,
    "icon-good-hearty-omelette": hearty_omelette,
    "icon-good-herb-tea": herb_tea,
    "icon-good-honey-cake": honey_cake,
    "icon-good-inn-custard": inn_custard,
    "icon-good-innkeepers-roast": innkeepers_roast,
    "icon-good-market-pie": market_pie,
    "icon-good-mayo-slaw": mayo_slaw,
    "icon-good-mushroom-stew": mushroom_stew,
    "icon-good-pumpkin-soup": pumpkin_soup,
    "icon-good-tea-leaf": tea_leaf,
    "icon-orange": orange,
    "icon-peach": peach,
    "icon-pomegranate": pomegranate,
}


def build():
    return {n: np.asarray(f(), np.uint8) for n, f in DRAW.items()}


if __name__ == "__main__":
    built = build()
    assert len(built) == 30, len(built)
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        print("wrote", len(built))
    else:
        print("built", len(built), "(no --write)")

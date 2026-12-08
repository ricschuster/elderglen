"""IR12: the artifacts sheet (`art/items/items-artifacts.png`, 42 icons) redrawn by the icon drawing
rules (note 115): a solid object seen a little from above, lit from the top left in four bands of
its own ramp, outlined in the darkest step of its own hue, filling 13 to 16 px, one bold shape and
one telling detail.

Artifacts are old, worn finds from the mines, the coast and the valley (`src/content/artifacts.json`
gives only names): age shows through colour (patina, rust, faded dye, a chip), never through noise.

Two batches in sheet order: `a` (IR12a, the first 21, amber-fly to ice-bell) and `b` (IR12b, the
second 21, lamp-wick-tin onward; another package adds its functions to DRAW_B).

Built on the IR5 shape kit (`art-source/icons-fish-goods/redraw/draw_goods.py`) and the helpers of
the misc redraw (`art-source/icons-misc/redraw/draw_misc.py`: `box()`, `lines_on()`, `steps_of()`;
imported only, that script is frozen).

--write writes art-source/icons-artifacts/icon-<key>.png for the chosen batch and pastes those
cells into art/items/items-artifacts.png in place (other cells and items-artifacts.json unchanged).
FROZEN since the shape pass on batch b (IR12b2, 2026-12-08): all 42 PNGs (the `icon-<key>.png` and
their cells in items-artifacts.png) are the source, edited with px; --write refuses for every batch.
The script stays as the record of how they were built (it holds the IR12a2 and IR12b2 redraws).

    python3 art-source/icons-artifacts/redraw/draw_artifacts.py [--batch=a|b|all] [--write]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-misc", "redraw"))
from draw_misc import (  # noqa: E402
    I, P, R, box, ell, lines_on, poly, put, px, shapes, steps_of, tube,
)

SHEET = os.path.join(ROOT, "art", "items", "items-artifacts.png")
SHEET_JSON = os.path.join(ROOT, "art", "items", "items-artifacts.json")


def over(a, b):
    """Lay icon b over icon a where b is drawn (a part drawn after another, outlined on its own)."""
    a[b > 0] = b[b > 0]
    return a


def grid(rows, legend):
    """A hand placed pixel map: one string per row, each character a (ramp, step) in `legend`."""
    a = np.zeros((16, 16), np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in legend:
                a[y, x] = I(*legend[ch])
    return a


def along(a, bx, by, ramp, rule):
    """Recolour the inside of a diagonal item (outline kept) by `rule(u, v)` -> step, where u runs
    from (bx, by) up and right along the item and v across it (negative on the lit top left)."""
    s = steps_of(a, ramp)
    for y in range(16):
        for x in range(16):
            if s.get(a[y, x], 0) > 0:
                dx, dy = x + 0.5 - bx, y + 0.5 - by
                a[y, x] = I(ramp, rule((dx - dy) * 0.7071, (dx + dy) * 0.7071))
    return a


# ---- batch a (IR12a): the first 21 in sheet order ----

def amber_fly():
    """A lopsided nodule of warm orange amber, glossy, a dark rim and a lighter glow window in its
    heart, a big fly caught inside: red eyes, a dark body, legs, pale wings folded back in a V."""
    a = shapes(P(poly((4.4, 2.2), (9.6, 1.2), (13.6, 3.4), (15.0, 8.4), (12.8, 13.4), (7.6, 15.0),
                      (2.8, 13.4), (1.0, 8.6), (1.8, 4.6)), R("amber", 0, 1, 2, 3, 4),
                 bands=(0.9, 0.45, -0.55)))
    put(a, [(x, y) for x in range(3, 14) for y in range(3, 14)
            if ((x - 7.5) / 1.0) ** 2 + ((y - 7.6) / 1.25) ** 2 < 13 and a[y, x]], ("amber", 3))  # the glow window
    put(a, [(7, 4), (8, 4)], ("bark", 1))  # the fly from above: its head with red eyes
    put(a, [(6, 4), (9, 4)], ("cloth", 3))
    put(a, [(7, 5), (8, 5), (7, 6), (8, 6), (7, 7), (8, 7), (7, 8), (8, 8), (7, 9), (8, 9), (7, 10),
            (8, 10)], ("bark", 0))  # its body
    put(a, [(7, 6), (7, 8)], ("bark", 3))
    put(a, [(6, 6), (5, 7), (6, 7), (5, 8), (4, 9), (9, 6), (9, 7), (10, 7), (10, 8), (11, 9)],
        ("linen", 4))  # its wings, folded back in a V
    put(a, [(6, 8), (5, 9), (9, 8), (10, 9)], ("linen", 3))
    put(a, [(6, 5), (5, 5), (9, 5), (10, 5), (11, 6), (4, 6), (6, 11), (9, 11)], ("amber", 0))  # legs
    return put(a, [(5, 2), (6, 2), (3, 6), (2, 7)], ("cream", 4))


def bent_key():
    """An old brass key gone brown, its shaft bent halfway: a ring bow at the bottom left with the
    slot showing through, the bit at the top."""
    brass = R("post", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((5.6, 10.4, 1.2), (8.8, 7.2, 1.2), (9.6, 2.4, 1.2)), brass),
        P(poly((10.4, 2.4), (13.4, 2.4), (13.4, 3.6), (12.2, 3.6), (12.2, 5.2), (10.4, 5.2)), brass),
        P(ell(4.0, 12.0, 3.6, 3.4), brass),
        P(ell(4.0, 12.0, 1.4, 1.2), brass, cut=True),
    )
    put(a, [(8, 7), (9, 6)], ("post", 1))  # the crease of the bend
    put(a, [(5, 14), (12, 3)], ("sage", 3))  # green tarnish in the hollows
    return put(a, [(2, 10), (3, 9), (9, 3), (6, 9)], ("post", 4))


def bronze_buckle():
    """An open bronze buckle seen a little from above: a rounded rectangle frame round an empty
    middle where the slot shows, an iron prong across it from its hinge round the near bar, its
    point over the far bar, green patina in the corners."""
    return grid([
        "................",
        "................",
        "...oooooooooo...",
        "..osslllllllgo..",
        ".osllmmmmmmmmGo.",
        ".olmoooooooomdo.",
        ".olo........odo.",
        "oddLLLLLLLLLLLLO",
        "oddDDDDDDDDDDDO.",
        ".olo........odo.",
        ".olo........odo.",
        ".olmoooooooomdo.",
        ".ogmmmmmmmmmmGo.",
        "..oGdddddddGgo..",
        "...oooooooooo...",
    ], {"o": ("gold", 0), "d": ("gold", 1), "m": ("gold", 2), "l": ("gold", 3), "s": ("gold", 4),
        "g": ("sage", 3), "G": ("sage", 2), "L": ("silver", 4), "D": ("silver", 2), "O": ("silver", 0)})


def carved_bead():
    """A big round jade bead seen a little from above, its dark string hole on top, carved grooves
    curving down its sides like a melon."""
    cx, cy, rx, ry = 8.0, 9.0, 6.6, 6.2
    a = shapes(
        P(ell(cx, cy, rx, ry), R("sage", 0, 1, 2, 3, 4), bands=(0.8, 0.3, -0.25)))
    for y in range(7, 15):  # the carved grooves, a lit lip on the left of each
        w = rx * max(0.0, 1 - ((y + 0.5 - cy) / ry) ** 2) ** 0.5
        for f in (-0.6, 0.05, 0.65):
            x = int(cx + f * w)
            if a[y, x] != I("sage", 0) and a[y, x - 1] != I("sage", 0):
                a[y, x] = I("sage", 1)
                a[y, x - 1] = I("sage", 3 if f < 0.5 else 2)
    put(a, [(7, 5), (8, 5), (7, 6), (8, 6)], ("bark", 0))  # the string hole
    put(a, [(6, 5), (9, 5), (6, 6), (9, 6), (7, 4), (8, 4)], ("sage", 1))  # its bored rim
    put(a, [(7, 7), (8, 7)], ("sage", 4))  # the lit near lip
    return put(a, [(3, 6), (4, 5), (2, 8)], ("sage", 4))


def cinder_die():
    """A charred black die seen from above, a chipped corner, its pips glowing ember orange."""
    a = shapes(*box(1, 4, 10, 10, 4, ("stone", 0), top=2, front=1, side=0))
    put(a, [(1, y) for y in range(9, 18) if y < 16], ("stone", 2))
    put(a, [(5, 4), (6, 4), (6, 5)], ("stone", 3))  # the top face's lit edge
    # top face: one pip; front: three on the diagonal; side: two
    put(a, [(7, 6), (8, 6)], ("amber", 4))
    put(a, [(3, 10), (6, 12), (9, 14)], ("amber", 3))
    put(a, [(4, 10), (7, 12)], ("amber", 2))
    put(a, [(12, 7), (13, 10)], ("amber", 2))
    # the chipped top right corner
    for x, y in [(14, 4), (15, 4), (15, 5)]:
        a[y, x] = 0
    put(a, [(14, 5), (13, 4)], ("stone", 0))
    put(a, [(13, 5)], ("stone", 3))
    return put(a, [(2, 8), (3, 7)], ("stone", 4))


def clay_bottle():
    """An old earthen bottle of unglazed terracotta: a cylindrical body with round shoulders, a
    narrow neck and a thick lip, its mouth open and chipped, matt with no shine."""
    clay = R("hair", 0, 2, 3, 4, 4)
    a = shapes(
        P(tube((8.0, 9.0, 4.2), (8.0, 18.0, 4.2)), clay, bands=(0.9, 0.3, -0.35), clip=(0, 0, 16, 15.2)),
        P(tube((8.0, 6.6, 1.5), (8.0, 3.0, 1.4)), clay),
        P(ell(8.0, 2.4, 2.8, 1.3), R("hair", 0, 2, 3, 4, 5), bands=(0.6, 0.1, -0.4)),
    )
    put(a, [(7, 2), (8, 2)], ("hair", 0))  # the open mouth
    put(a, [(x, 10) for x in range(4, 12) if a[10, x] != I("hair", 0)], ("hair", 2))  # an incised line
    a[1, 10] = 0  # the chip out of the lip
    put(a, [(10, 2), (9, 1)], ("dirt", 3))  # bare clay in the break
    put(a, [(6, 13), (10, 12)], ("hair", 2))  # wear
    return a


def climbers_pick():
    """An old climber's pick on the diagonal: a wooden haft, a rusty one sided curved pick at the
    top right with a short flat adze behind it, a leather wrist loop at the foot."""
    iron = R("hair", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((1.8, 14.2, 1.3), (11.0, 5.0, 1.3)), R("timber", 0, 1, 2, 3, 4)),
        P(tube((8.0, 1.0, 1.5), (11.2, 4.4, 1.7), (13.8, 8.4, 1.2), (14.6, 12.6, 0.5)), iron),
        P(tube((10.2, 3.6, 1.3), (13.6, 1.0, 1.3)), iron),
    )
    loop = shapes(P(ell(3.4, 11.4, 2.6, 1.6, -45), R("paint", 0, 2, 3, 4, 5)),
                  P(ell(3.4, 11.4, 1.3, 0.5, -45), R("paint", 0, 2, 3, 4, 5), cut=True))
    a = over(a, loop)
    put(a, [(13, 8), (14, 10)], ("hair", 1))
    return put(a, [(9, 1), (10, 2), (12, 1), (5, 10)], ("hair", 4))


def cold_iron_ring():
    """A thick plain ring of dark cold iron, lying tilted so its hole shows, frost on its top."""
    iron = R("shoal", 0, 1, 2, 3, 4)
    a = shapes(
        P(ell(8.0, 9.0, 7.0, 5.6), iron, bands=(0.7, 0.25, -0.2)),
        P(ell(8.2, 8.2, 3.6, 2.4), iron, cut=True),
    )
    # the inner wall seen through the hole: the far side shaded, the near side lit
    put(a, [(6, 6), (7, 6), (8, 6), (9, 6), (10, 6)], ("shoal", 1))
    # frost on the top of the band
    put(a, [(5, 4), (6, 4), (7, 3), (9, 3), (11, 4)], ("azure", 4))
    put(a, [(8, 3), (10, 4)], ("cream", 4))
    return put(a, [(2, 7), (2, 8), (3, 6)], ("shoal", 4))


def drowned_locket():
    """A round gold locket turned green by the sea: the lid's seam and a hinge, a ring bail with a
    broken chain dangling, barnacles grown on its lower edge."""
    cx, cy = 8.6, 9.8
    a = shapes(P(ell(cx, cy, 6.0, 5.6), R("gold", 0, 1, 2, 3, 4), bands=(0.8, 0.45, -0.3)))
    g = steps_of(a, "gold")
    for y in range(16):
        for x in range(16):
            s = g.get(a[y, x])
            if not s:
                continue
            r = ((x + 0.5 - cx) / 6.0) ** 2 + ((y + 0.5 - cy) / 5.6) ** 2
            if 0.5 <= r < 0.72:
                a[y, x] = I("gold", 1)  # the lid seam
            elif (x - cx) + (y - cy) > 2.6:
                a[y, x] = I("sage", min(s + 1, 3))  # verdigris over the lower right
    bail = shapes(P(ell(8.6, 3.0, 1.8, 1.6), R("gold", 0, 1, 2, 3, 4)),
                  P(ell(8.6, 3.0, 0.7, 0.5), R("gold", 0, 1, 2, 3, 4), cut=True))
    a = over(a, bail)
    for k, (x, y) in enumerate([(6, 2), (5, 1), (4, 1), (3, 2), (2, 3), (2, 4), (1, 5), (1, 6)]):
        a[y, x] = I("gold", 3 if k % 2 == 0 else 1)  # the broken chain dangling
    put(a, [(2, 9), (2, 10)], ("gold", 3))  # the hinge
    put(a, [(11, 14), (13, 12), (9, 15)], ("cream", 3))  # barnacles
    put(a, [(12, 14), (14, 11)], ("cream", 4))
    put(a, [(12, 13)], ("cream", 1))
    return put(a, [(5, 6), (6, 5), (7, 5)], ("gold", 4))


def dwarf_cup():
    """A squat pewter tankard seen a little from above, its rim showing the dark inside, a thick
    handle, a gold band round its waist."""
    pew = R("silver", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((12.0, 6.0, 1.0), (14.6, 7.4, 1.0), (14.2, 11.4, 1.0), (12.0, 12.2, 1.0)), pew),
        P(tube((6.8, 6.2, 5.4), (6.8, 12.2, 5.4)), pew, bands=(0.85, 0.35, -0.25)),
        P(ell(6.8, 4.6, 5.2, 1.8), R("silver", 0, 3, 3, 4, 5), seam=False),
        P(ell(6.8, 4.6, 3.8, 1.0), R("silver", 0, 0, 0, 1, 1), seam=False, outline=False),
    )
    put(a, [(x, 10) for x in range(2, 12)], ("gold", 2))
    put(a, [(2, 10), (3, 10)], ("gold", 3))
    put(a, [(9, 10), (10, 10), (11, 10)], ("gold", 1))
    put(a, [(9, 8)], ("silver", 1))  # a dent
    return put(a, [(2, 7), (2, 8), (3, 3)], ("silver", 5))


def ember_lantern():
    """A small iron cage lantern, a peaked cap and a ring on top, four glass panes glowing with an
    ember inside."""
    iron = R("stone", 0, 1, 2, 3, 4)
    a = shapes(
        P(poly((3.6, 5.6), (12.4, 5.6), (12.4, 14.0), (3.6, 14.0)), R("amber", 0, 2, 3, 4, 4),
          bands=(0.3, -0.1, -0.5)),
        P(poly((3.0, 6.0), (8.0, 2.6), (13.0, 6.0)), iron),
        P(poly((2.6, 13.4), (13.4, 13.4), (13.4, 15.4), (2.6, 15.4)), iron),
    )
    ring = shapes(P(ell(8.0, 1.6, 1.8, 1.4), iron), P(ell(8.0, 1.6, 0.7, 0.4), iron, cut=True))
    a = over(a, ring)
    for x in (3, 8, 12):  # the cage bars
        put(a, [(x, y) for y in range(7, 13)], ("stone", 1))
    put(a, [(4, y) for y in range(7, 13)], ("stone", 2))
    put(a, [(6, 10), (6, 11), (10, 10)], ("gold", 4))  # the ember's bright heart
    put(a, [(5, 11), (10, 11)], ("cloth", 4))
    return put(a, [(4, 5), (5, 4), (3, 13)], ("stone", 4))


def ember_signet():
    """A gold signet ring seen from the front: the band below, a wide flat bezel set with a
    glowing ember red seal stone."""
    gold = R("gold", 0, 1, 2, 3, 4)
    a = shapes(
        P(ell(8.0, 10.6, 6.0, 4.6), gold, bands=(0.75, 0.3, -0.2)),
        P(ell(8.0, 11.4, 3.4, 2.4), gold, cut=True),
        P(ell(8.0, 5.8, 5.6, 4.2), gold, bands=(0.6, 0.1, -0.4)),
        P(ell(8.0, 5.4, 3.6, 2.6), R("cloth", 0, 2, 3, 4, 5), bands=(0.6, 0.1, -0.5)),
    )
    put(a, [(7, 5), (8, 5), (8, 6)], ("amber", 4))  # the ember glow in the stone
    put(a, [(6, 4)], ("cream", 4))
    put(a, [(12, 12), (13, 11)], ("gold", 1))  # wear
    return put(a, [(3, 5), (4, 4), (3, 6)], ("gold", 4))


def faded_ribbon():
    """A faded rose ribbon tied in a bow, two loops and a knot, its tails trailing down, one
    tail end frayed."""
    rib = R("linen", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((7.0, 8.4, 1.2), (4.6, 12.0, 1.3), (3.0, 15.0, 1.2)), R("linen", 0, 1, 1, 2, 3)),
        P(tube((9.0, 8.4, 1.2), (11.0, 12.2, 1.3), (13.2, 14.8, 1.2)), R("linen", 0, 1, 1, 2, 3)),
        P(ell(4.4, 5.6, 4.0, 2.8, 20), rib),
        P(ell(11.6, 5.6, 4.0, 2.8, -20), rib),
        P(ell(8.0, 7.0, 1.8, 1.8), R("linen", 0, 1, 2, 3, 3)),
    )
    # the loops' open hollows
    put(a, [(4, 5), (5, 6), (11, 6), (12, 5)], ("linen", 1))
    # the frayed end of the right tail
    for x, y in [(14, 15), (12, 15)]:
        a[y, x] = 0
    put(a, [(13, 15)], ("linen", 0))
    return put(a, [(2, 4), (3, 3), (10, 3)], ("linen", 4))


def first_hall_nail():
    """A long square hand forged nail on the diagonal: a small flat head at the top right, the
    square shank tapering to its point at the bottom left with a lit side and a shaded side, rust."""
    bx, by = 0.8, 15.2
    du, dv = (0.7071, -0.7071), (0.7071, 0.7071)

    def at(u, v):
        return (bx + u * du[0] + v * dv[0], by + u * du[1] + v * dv[1])
    a = shapes(
        P(poly(at(0, 0), at(5.0, -1.7), at(15.0, -1.9), at(15.0, 1.9), at(5.0, 1.7)), R("stone", 0, 1, 2, 3, 4)),
        P(poly(at(14.4, -3.0), at(16.8, -3.0), at(16.8, 3.0), at(14.4, 3.0)), R("stone", 0, 1, 2, 3, 4)),
    )
    along(a, bx, by, "stone", lambda u, v: (4 if u > 15.6 and v < -0.6 else 3 if u > 15.6 else 2 if u > 14.4
                                            else 3 if v < 0.0 else 2))
    put(a, [(8, 8), (5, 11)], ("hair", 3))  # rust patches on the shaded side
    put(a, [(9, 7), (3, 12)], ("hair", 2))
    return a


def flint_arrowhead():
    """A knapped flint arrowhead, a straight edged point at the top right, two barbs and a notched
    stem at its base, grey brown with a few pale flake scars and a glossy lit edge."""
    bx, by = 1.2, 14.8
    du, dv = (0.7071, -0.7071), (0.7071, 0.7071)
    uv = [(18.4, 0), (5.0, 4.8), (2.6, 5.0), (4.2, 1.5), (0.6, 1.5), (0.6, -1.5), (4.2, -1.5),
          (2.6, -5.0), (5.0, -4.8)]
    a = shapes(P(poly(*[(bx + u * du[0] + v * dv[0], by + u * du[1] + v * dv[1]) for u, v in uv]),
                 R("wool", 0, 1, 2, 3, 4)))
    along(a, bx, by, "wool", lambda u, v: 4 if v < -1.8 else 3 if v < 0.2 else 2)
    put(a, [(7, 7), (5, 9), (10, 5)], ("wool", 5))  # pale flake scars
    put(a, [(9, 8), (7, 10)], ("wool", 1))
    return put(a, [(5, 7), (7, 5), (9, 3), (11, 2)], ("wool", 5))  # the glossy edge


def fox_tooth_whistle():
    """A curved fox fang bored into a whistle, lying on the diagonal: cream bone with a darker root at
    the bottom left, a drilled hole near the root, a thin leather cord loop through it, the point at
    the top right."""
    a = shapes(P(tube((4.4, 11.6, 2.6), (8.2, 10.6, 2.3), (11.6, 7.8, 1.7), (13.8, 4.4, 1.0),
                      (14.2, 1.0, 0.3)), R("cream", 0, 1, 2, 3, 4), bands=(0.7, 0.15, -0.3)))
    c = steps_of(a, "cream")
    for y in range(16):
        for x in range(16):
            s = c.get(a[y, x])
            if s and x < 6:
                a[y, x] = I("cream", max(s - 1, 1))  # the darker root
    put(a, [(4, 11), (4, 12)], ("bark", 0))  # the drilled hole
    put(a, [(3, 13), (2, 14), (1, 14), (0, 13), (0, 12), (1, 11), (2, 11)], ("paint", 3))  # the cord loop
    put(a, [(1, 14), (0, 12)], ("paint", 1))
    return put(a, [(7, 9), (8, 9), (10, 8), (11, 7), (12, 5)], ("cream", 4))


def frozen_thimble():
    """A silver thimble seen a little from above: a short rounded dome dimpled all over, a rolled rim
    at its base, frost along its top in pale blue and ice drips off the rim."""
    a = shapes(
        P(ell(8.0, 9.6, 5.4, 7.0), R("silver", 0, 1, 2, 3, 4), bands=(0.75, 0.3, -0.25),
          clip=(0, 0, 16, 12.6)),
        P(ell(8.0, 12.6, 6.2, 1.9), R("silver", 0, 1, 2, 3, 4), bands=(0.6, 0.0, -0.4)),
    )
    for y in (5, 7, 9, 11):
        for x in range(3, 14):
            if (x + y // 2) % 2 == 0 and a[y, x] not in (0, I("silver", 0)) \
                    and a[y, x - 1] and a[y, x + 1] and a[y - 1, x]:
                a[y, x] = I("silver", 1)  # the dimples
    put(a, [(6, 3), (7, 3), (8, 3), (9, 3), (5, 4), (4, 5), (10, 3)], ("azure", 4))  # frost on top
    put(a, [(11, 4), (12, 5), (3, 6)], ("azure", 3))
    put(a, [(4, 14), (4, 15), (11, 15)], ("azure", 4))  # ice drips off the rim
    put(a, [(5, 15), (11, 14)], ("azure", 3))
    return put(a, [(5, 5), (4, 7)], ("silver", 5))


def hermits_ledger():
    """A thick closed ledger seen a little from above, worn brown leather, its page block showing
    cream on the front, a brass clasp across it."""
    a = shapes(*box(1, 4, 11, 9, 3, ("paint", 1), top=4, front=3, side=2))
    put(a, [(x, y) for x in range(2, 12) for y in (9, 10, 11)], ("cream", 3))  # the page block
    put(a, [(x, 10) for x in range(2, 12) if x % 3 == 0], ("cream", 2))
    put(a, [(1, y) for y in range(8, 15)], ("paint", 4))  # the spine edge
    put(a, [(x, 7) for x in range(2, 12)], ("paint", 2))
    put(a, [(x, 12) for x in range(2, 12)], ("paint", 2))
    # the brass clasp strap from the top over the front
    put(a, [(9, 4), (10, 4), (8, 5), (9, 5), (7, 6), (8, 6), (7, 7), (8, 7)], ("gold", 2))
    put(a, [(7, 8), (8, 8), (7, 9), (8, 9), (7, 10), (8, 10)], ("gold", 3))
    put(a, [(7, 11), (8, 11)], ("gold", 1))
    put(a, [(7, 9)], ("gold", 4))
    put(a, [(4, 6), (11, 5)], ("paint", 3))  # scuffs on the cover
    return put(a, [(2, 6), (3, 5), (4, 4)], ("paint", 5))


def heron_quill_pen():
    """A long grey heron feather on the diagonal, the broad vane at the top right with a dark tip, the
    bare quill at the bottom left cut to an ink black nib."""
    a = shapes(
        P(poly((15.4, 0.4), (14.8, 5.6), (10.2, 10.4), (6.4, 11.4), (8.0, 5.6), (12.0, 1.6)),
          R("silver", 0, 1, 2, 3, 4), bands=(0.7, 0.2, -0.3)),
        P(tube((1.2, 14.8, 0.7), (6.2, 9.8, 1.0)), R("cream", 0, 2, 3, 4, 4)),
    )
    lines_on(a, [([(6, 10), (14, 2)], ("cream", 3))])  # the shaft through the vane
    put(a, [(10, 6), (12, 6), (9, 9), (12, 9), (10, 3)], ("silver", 1))  # splits in the vane
    put(a, [(14, 1), (15, 1), (15, 2), (14, 2), (13, 1)], ("silver", 0))  # the dark tip
    put(a, [(1, 14), (1, 15), (2, 14), (0, 15), (2, 13)], ("azure", 0))  # the inked nib
    return put(a, [(9, 4), (8, 6), (11, 2)], ("silver", 5))


def hollow_acorn_charm():
    """A big acorn charm, a scaly cap over a glossy brown nut bored through, on a cord loop."""
    a = shapes(
        P(ell(8.0, 10.2, 4.8, 5.2), R("hair", 0, 2, 3, 4, 5), bands=(0.75, 0.3, -0.2)),
        P(ell(8.0, 5.6, 6.2, 3.0), R("bark", 1, 2, 3, 4, 5)),
        P(tube((8.0, 2.6, 0.8), (8.0, 1.0, 0.8)), R("bark", 1, 2, 3, 4, 5)),
    )
    for x, y in [(4, 5), (6, 5), (8, 5), (10, 5), (12, 5), (5, 6), (7, 6), (9, 6), (11, 6), (3, 6), (13, 6)]:
        a[y, x] = I("bark", 2)  # the cap's scales
    put(a, [(4, 4), (6, 4), (8, 4)], ("bark", 5))
    put(a, [(7, 11), (8, 11)], ("hair", 0))  # the bored hole
    put(a, [(7, 12)], ("hair", 1))
    put(a, [(12, 15)], ("hair", 0))
    put(a, [(5, 0), (6, 0), (10, 0), (11, 0), (4, 1), (12, 1)], ("cloth", 2))  # the cord loop
    return put(a, [(5, 9), (5, 10), (6, 8)], ("hair", 5))


def ice_bell():
    """A small bell of clear blue ice, a flared lip, a loop on top, a clapper hanging below and an
    icicle off the rim."""
    ice = R("azure", 0, 2, 3, 4, 4)
    a = shapes(
        P(poly((5.4, 3.6), (10.6, 3.6), (11.6, 9.0), (14.4, 12.6), (1.6, 12.6), (4.4, 9.0)), ice,
          bands=(0.6, 0.0, -0.45)),
        P(ell(8.0, 12.6, 6.6, 1.6), R("azure", 0, 1, 2, 3, 4), seam=False),
        P(ell(8.0, 12.8, 4.6, 0.8), R("azure", 0, 0, 0, 1, 1), seam=False, outline=False),
        P(ell(8.0, 14.6, 1.4, 1.2), R("silver", 0, 1, 2, 3, 4)),
    )
    ring = shapes(P(ell(8.0, 2.0, 2.0, 1.8), ice), P(ell(8.0, 2.0, 0.8, 0.6), ice, cut=True))
    a = over(a, ring)
    put(a, [(4, 6), (4, 7), (3, 10), (6, 4)], ("cream", 4))
    put(a, [(12, 14), (12, 15)], ("azure", 3))  # the icicle
    return put(a, [(5, 5), (5, 6)], ("azure", 4))


DRAW_A = {
    "icon-amber-fly": amber_fly,
    "icon-bent-key": bent_key,
    "icon-bronze-buckle": bronze_buckle,
    "icon-carved-bead": carved_bead,
    "icon-cinder-die": cinder_die,
    "icon-clay-bottle": clay_bottle,
    "icon-climbers-pick": climbers_pick,
    "icon-cold-iron-ring": cold_iron_ring,
    "icon-drowned-locket": drowned_locket,
    "icon-dwarf-cup": dwarf_cup,
    "icon-ember-lantern": ember_lantern,
    "icon-ember-signet": ember_signet,
    "icon-faded-ribbon": faded_ribbon,
    "icon-first-hall-nail": first_hall_nail,
    "icon-flint-arrowhead": flint_arrowhead,
    "icon-fox-tooth-whistle": fox_tooth_whistle,
    "icon-frozen-thimble": frozen_thimble,
    "icon-hermits-ledger": hermits_ledger,
    "icon-heron-quill-pen": heron_quill_pen,
    "icon-hollow-acorn-charm": hollow_acorn_charm,
    "icon-ice-bell": ice_bell,
}

# ---- batch b (IR12b): the second 21, lamp-wick-tin onward; added by IR12b ----

def diag(bx, by):
    """Map (u, v) on a diagonal item (u up and right along it from (bx, by), v across, negative on
    the lit top left) to screen x, y."""
    return lambda u, v: (bx + (u + v) * 0.7071, by + (v - u) * 0.7071)


def lamp_wick_tin():
    """IR12b2: a short round tin painted a faded red, a cylinder seen a little from above: an
    elliptical lid with a lit rim, a curved body shaded in upright bands, the paint chipped to bare
    tin in places, a coiled wick end poking out of a slot in the lid, its tip burnt."""
    cx, rx, ry, top, bot = 8.0, 6.6, 2.6, 6.4, 12.4
    a = np.zeros((16, 16), np.uint8)
    lid = np.zeros((16, 16), bool)
    for y in range(16):
        for x in range(16):
            dx, yc = x + 0.5 - cx, y + 0.5
            on_lid = (dx / rx) ** 2 + ((yc - top) / ry) ** 2 <= 1
            body = abs(dx) <= rx and top <= yc <= bot or (dx / rx) ** 2 + ((yc - bot) / ry) ** 2 <= 1
            if on_lid:
                lid[y, x] = True
                inner = (dx / (rx - 1.6)) ** 2 + ((yc - top) / (ry - 1.0)) ** 2 <= 1
                a[y, x] = I("roof", 4 if inner else 5 if dx < 1 and yc < top + 0.6 else 3)
            elif body:
                n = dx / rx
                a[y, x] = I("roof", 3 if n < -0.72 else 4 if n < -0.3 else 3 if n < 0.3 else 2 if n < 0.72 else 1)
    for x in range(16):  # the lid's lower edge: a dark seam under it
        ys = [y for y in range(16) if lid[y, x]]
        if ys and ys[-1] + 1 < 16 and a[ys[-1] + 1, x]:
            a[ys[-1] + 1, x] = I("roof", 1)
    m = a > 0
    for y in range(16):
        for x in range(16):
            if m[y, x] and any(not (0 <= y + j < 16 and 0 <= x + i < 16 and m[y + j, x + i])
                               for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                a[y, x] = I("roof", 0)
    put(a, [(7, 6), (8, 6), (9, 6)], ("roof", 0))  # the slot in the lid
    put(a, [(8, 5), (7, 4), (7, 3), (8, 2), (9, 2), (10, 3)], ("cream", 4))  # the coiled wick
    put(a, [(9, 5), (8, 4), (10, 4), (9, 4)], ("cream", 3))
    put(a, [(8, 3), (9, 3)], ("cream", 2))
    put(a, [(10, 5), (11, 4)], ("stone", 1))  # its burnt tip
    put(a, [(3, 13), (4, 13), (12, 12)], ("glass", 2))  # chips to bare tin
    put(a, [(4, 12), (11, 13)], ("glass", 3))
    return put(a, [(3, 5), (4, 4), (5, 4)], ("cream", 4))


def miners_button():
    """A thick copper button seen a little from above: its edge below the face, a raised rim round
    a dished middle with four thread holes, green patina creeping in at the lower right."""
    a = shapes(
        P(ell(8.0, 9.4, 6.6, 5.6), R("hair", 0, 1, 1, 2, 2)),
        P(ell(8.0, 8.2, 6.6, 5.6), R("hair", 0, 2, 3, 4, 5), bands=(0.7, 0.3, -0.25), seam=False),
        P(ell(8.0, 8.4, 3.8, 3.0), R("hair", 0, 4, 3, 2, 2), bands=(0.6, 0.1, -0.4), outline=False),
    )
    put(a, [(6, 7), (9, 7), (6, 9), (9, 9)], ("hair", 0))  # the thread holes
    put(a, [(7, 7), (10, 7), (7, 9), (10, 9)], ("hair", 1))
    put(a, [(12, 11), (13, 10), (11, 12), (10, 13), (13, 9)], ("sage", 3))  # patina
    put(a, [(12, 12), (11, 13)], ("sage", 2))
    return put(a, [(3, 5), (4, 4), (5, 4), (2, 7)], ("hair", 5))


def mossy_compass():
    """A round brass pocket compass seen from above, a bow ring on top, a cream face with a red
    needle, a clump of green moss grown over its lower left rim."""
    brass = R("post", 0, 1, 2, 3, 4)
    a = shapes(
        P(ell(8.0, 9.2, 6.8, 6.4), brass, bands=(0.7, 0.3, -0.2)),
        P(ell(8.0, 9.2, 4.6, 4.3), R("cream", 1, 2, 3, 4, 4), bands=(0.6, -0.2, -0.7)),
    )
    ring = shapes(P(ell(8.0, 2.2, 1.9, 1.6), brass), P(ell(8.0, 2.2, 0.7, 0.5), brass, cut=True))
    a = over(ring, a)
    put(a, [(8, 5)], ("post", 1))  # the north mark
    put(a, [(9, 8), (10, 7), (11, 6)], ("cloth", 3))  # the needle: red to the north east
    put(a, [(10, 6)], ("cloth", 4))
    put(a, [(7, 10), (6, 11), (5, 12)], ("stone", 1))
    put(a, [(8, 9)], ("gold", 4))  # its pin
    put(a, [(1, 10), (1, 11), (2, 12), (2, 13), (3, 14), (4, 15), (5, 15), (2, 9)], ("leaf", 3))  # the moss
    put(a, [(2, 10), (2, 11), (3, 12), (3, 13), (4, 14), (1, 9)], ("leaf", 4))
    put(a, [(3, 11), (4, 13), (5, 14), (2, 8)], ("leaf", 5))
    return put(a, [(3, 5), (4, 4), (5, 3)], ("post", 4))


def mudlark_trinket():
    """A small gold heart charm dug out of river mud: a puffy heart, a bail ring at its top, a few
    dark smears of mud left on its right side only (IR12b2: the point kept clear)."""
    gold = R("gold", 0, 1, 2, 3, 4)
    a = shapes(
        P(ell(5.4, 6.6, 3.6, 3.4), gold, bands=(0.85, 0.5, 0.0)),
        P(ell(10.6, 6.6, 3.6, 3.4), gold, bands=(0.85, 0.5, 0.0), seam=False),
        P(poly((1.9, 7.6), (14.1, 7.6), (8.0, 15.0)), gold, bands=(0.85, 0.5, 0.0), seam=False),
    )
    ring = shapes(P(ell(8.0, 2.4, 1.7, 1.5), gold), P(ell(8.0, 2.4, 0.6, 0.5), gold, cut=True))
    a = over(ring, a)
    g = steps_of(a, "gold")
    for (x, y), s in {(12, 5): 1, (13, 6): 2, (12, 6): 2, (13, 8): 1, (12, 9): 2, (12, 8): 2}.items():
        if g.get(a[y, x], 0) > 0:
            a[y, x] = I("soil", s)  # the mud smears
    return put(a, [(3, 4), (4, 4), (2, 6), (9, 4)], ("gold", 4))


def net_sinker():
    """A pear shaped lead net weight, dull grey with pale lead bloom, a waist groove near its top
    with a frayed twine tied round it and a loose end trailing (kept inside the cell, IR12b2)."""
    lead = R("shoal", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((8.4, 10.4, 5.0), (7.8, 4.0, 2.2)), lead, bands=(0.8, 0.35, -0.2)),
    )
    put(a, [(6, 4), (7, 4), (8, 4), (9, 4)], ("thatch", 5))  # the twine round the waist
    put(a, [(6, 5), (7, 5), (8, 5), (9, 5)], ("thatch", 3))
    put(a, [(5, 4), (10, 4), (10, 5)], ("thatch", 2))
    put(a, [(10, 3), (11, 2), (12, 2), (13, 3), (13, 4)], ("thatch", 5))  # the loose end
    put(a, [(11, 3), (12, 3), (14, 5)], ("thatch", 3))
    put(a, [(10, 11), (11, 9), (6, 13), (12, 12)], ("linen", 3))  # pale lead bloom
    put(a, [(11, 10), (7, 13)], ("wool", 5))
    return put(a, [(5, 7), (4, 8), (6, 2)], ("shoal", 4))


def old_seed_packet():
    """An old paper seed packet gone tan and foxed, lying a little askew: a folded top flap, a
    faded green sprout printed on its front, a torn bottom right corner."""
    paper = R("dirt", 0, 2, 3, 4, 4)
    a = shapes(P(poly((2.6, 3.0), (12.4, 1.8), (13.8, 14.4), (3.8, 15.4)), paper, bands=(0.6, -0.3, -0.75)))
    put(a, [(3, 5), (4, 5), (5, 5), (6, 5), (7, 5), (8, 4), (9, 4), (10, 4), (11, 4), (12, 4)],
        ("dirt", 1))  # the fold under the flap
    put(a, [(8, 8), (8, 9), (8, 10), (8, 11), (8, 12)], ("sage", 2))  # the faded sprout
    put(a, [(6, 8), (7, 9), (10, 7), (9, 8)], ("sage", 3))
    put(a, [(7, 8), (9, 7)], ("sage", 2))
    put(a, [(5, 12), (11, 10), (4, 9)], ("dirt", 2))  # foxing
    for x, y in [(13, 14), (13, 13), (12, 14), (13, 12)]:  # the torn corner
        a[y, x] = 0
    put(a, [(12, 13), (11, 14), (12, 12), (12, 11)], ("dirt", 0))
    return put(a, [(3, 3), (4, 3), (3, 6)], ("cream", 4))


def old_ward_stone():
    """IR12b2: a small upright standing stone of grey `wool`, its rounded top lit, a single thin rune
    carved into its face (a stave with two arms raised, a dark groove with a lit lower lip), pale
    lichen on its right shoulder."""
    rock = R("wool", 0, 1, 2, 3, 4)
    a = shapes(P(poly((4.2, 15.4), (3.0, 9.0), (3.4, 4.4), (5.8, 1.6), (9.4, 0.8), (12.0, 2.6),
                      (13.0, 7.4), (12.6, 15.4)), rock, bands=(0.7, 0.25, -0.3)))
    w = steps_of(a, "wool")
    for y in range(1, 4):  # the lit top
        for x in range(16):
            if w.get(a[y, x], 0) > 0:
                a[y, x] = I("wool", 5 if x < 9 else 4)
    groove = [(8, y) for y in range(6, 13)] + [(7, 7), (6, 6), (6, 5), (9, 7), (10, 6), (10, 5)]
    put(a, groove, ("wool", 0))  # the rune
    put(a, [(9, y) for y in range(8, 13)] + [(7, 8), (11, 6), (11, 5), (8, 13)], ("wool", 4))  # its lit lip
    put(a, [(12, 4), (12, 5), (11, 3), (12, 8)], ("emerald", 0))  # lichen
    return put(a, [(11, 4)], ("emerald", 1))


def pressed_flower():
    """A flower pressed flat on a scrap of old card: a faded violet five petal bloom, a stem and
    two leaves gone brown at the tips."""
    a = shapes(P(poly((1.6, 3.2), (13.2, 1.4), (14.6, 13.2), (3.0, 15.0)), R("cream", 1, 2, 3, 3, 4),
                 bands=(0.6, -0.4, -0.8)))
    put(a, [(4, 13), (5, 12), (6, 11), (6, 10), (7, 9)], ("sage", 2))  # the stem
    put(a, [(3, 10), (4, 10), (4, 11), (5, 10), (8, 12), (9, 12), (8, 11), (7, 12)], ("sage", 3))  # leaves
    put(a, [(2, 10), (10, 12)], ("thatch", 4))  # their browned tips
    petals = [(8, 4), (9, 4), (8, 5), (11, 4), (12, 4), (12, 5), (12, 7), (12, 8), (11, 8), (9, 8),
              (8, 8), (8, 7), (7, 6), (10, 3), (13, 6)]
    put(a, petals, ("root", 4))
    put(a, [(9, 5), (11, 5), (11, 7), (9, 7), (10, 4), (12, 6), (8, 6)], ("root", 3))
    put(a, [(10, 5), (10, 6), (10, 7), (9, 6), (11, 6)], ("root", 5))
    put(a, [(10, 6)], ("amber", 3))  # the heart
    put(a, [(13, 6), (7, 6)], ("thatch", 4))  # browned petal edges
    return a


def reed_flute():
    """Pan pipes of cut reed: five straw coloured pipes side by side, their open mouths level at the
    top and their closed ends stepping shorter to the right, a cord bound across them."""
    reed = R("thatch", 2, 3, 4, 5, 6)
    parts = []
    for i in range(5):
        x = 3.0 + i * 2.5
        parts.append(P(tube((x, 2.8, 1.35), (x, 15.0 - i * 1.9, 1.35)), reed, bands=(0.7, 0.2, -0.3)))
    a = shapes(*parts)
    for i in range(5):
        x = int(3.0 + i * 2.5)
        put(a, [(x, 2)], ("thatch", 1))  # the open mouths
    put(a, [(x, 6) for x in range(1, 15) if a[6, x]], ("cloth", 2))  # the binding cord
    put(a, [(x, 7) for x in range(1, 15) if a[7, x] and a[7, x] != I("thatch", 2)], ("cloth", 1))
    put(a, [(2, 6), (4, 6)], ("cloth", 3))
    return put(a, [(2, 3), (2, 4), (2, 8), (2, 9)], ("thatch", 7))


def rimed_chisel():
    """A cold chisel on the diagonal: a worn wooden handle at the bottom left, an iron ferrule, a
    flat steel blade bevelled to its edge at the top right, white rime along its top."""
    at = diag(0.8, 15.2)
    steel = R("silver", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((*at(0.8, 0), 1.7), (*at(8.4, 0), 1.7)), R("timber", 0, 1, 2, 3, 4)),
        P(poly(at(8.6, -1.9), at(10.0, -1.9), at(10.0, 1.9), at(8.6, 1.9)), R("stone", 0, 1, 2, 3, 4)),
        P(poly(at(10.0, -1.4), at(19.4, -1.9), at(19.4, 1.9), at(10.0, 1.4)), steel),
    )
    s = steps_of(a, "silver")
    for y in range(16):
        for x in range(16):
            if s.get(a[y, x], 0) > 0:
                dx, dy = x + 0.5 - 0.8, y + 0.5 - 15.2
                u, v = (dx - dy) * 0.7071, (dx + dy) * 0.7071
                a[y, x] = I("silver", 4 if u > 17.8 and v < 0.6 else 3 if v < -0.2 else 2)
    put(a, [(9, 5), (10, 4), (11, 3), (8, 6), (12, 2)], ("azure", 4))  # rime on its top
    put(a, [(9, 4), (11, 2)], ("cream", 4))
    return put(a, [(2, 11), (3, 10), (4, 9)], ("timber", 4))


def rusted_hoe_head():
    """IR12b2: a loose hoe blade with no handle, lying on the diagonal: the socket collar ring at the
    top left, empty with the slot showing through, a short neck, a broad flat plate across the cell
    with its edge at the bottom right, rust orange brown with darker pits, bare iron at the edge."""
    return grid([
        ".oooo...........",
        "oHllmo..........",
        "ol..mdo.........",
        "om..ddo.........",
        ".odddmlo........",
        "..oooSlmo...oo..",
        ".....oSlmo.oSlo.",
        "....ooSllmolllmo",
        "...oSllllllmmmKo",
        "..oHllpllmmpmko.",
        ".oSllllmmmmmko..",
        ".ollpmmmmpmmko..",
        "..ommmmmmmmko...",
        "...oommpmmko....",
        ".....oommko.....",
        ".......oooo.....",
    ], {"o": ("hair", 0), "d": ("hair", 1), "p": ("hair", 1), "m": ("hair", 2), "l": ("hair", 3),
        "S": ("hair", 4), "H": ("hair", 5), "k": ("stone", 3), "K": ("stone", 4)})


def scrimshaw_tooth():
    """A big curved whale tooth of yellowed ivory, its broad root at the bottom left and its point at
    the top right, a bold inked ship across its face (IR12b2: a hull, a mast and a sail)."""
    a = shapes(P(tube((4.6, 12.6, 3.6), (7.6, 8.8, 3.3), (10.6, 5.2, 2.4), (12.8, 2.8, 1.3), (13.8, 1.0, 0.4)),
                 R("cream", 0, 1, 2, 3, 4), bands=(0.7, 0.15, -0.3)))
    c = steps_of(a, "cream")
    for y in range(16):
        for x in range(16):
            s = c.get(a[y, x])
            if s and x + (15 - y) < 6:
                a[y, x] = I("cream", max(s - 1, 1))  # the darker root
    put(a, [(4, 11), (5, 11), (6, 11), (7, 11), (8, 11), (5, 12), (6, 12), (7, 12)], ("bark", 0))  # the hull
    put(a, [(6, y) for y in range(6, 11)], ("bark", 0))  # the mast
    put(a, [(7, 7), (7, 8), (8, 8), (7, 9), (8, 9), (9, 9)], ("bark", 1))  # the sail
    return put(a, [(3, 10), (4, 9), (5, 8), (7, 6), (9, 4), (11, 2)], ("cream", 4))


def sea_glass_lantern():
    """A round bellied lantern glazed with frosted sea glass in pale green, a brass cap and foot
    gone green with verdigris, a wire bail arched over the top."""
    brass = R("post", 0, 1, 2, 3, 4)
    a = shapes(
        P(ell(8.0, 9.6, 5.8, 4.6), R("water", 3, 4, 5, 6, 7), bands=(0.6, 0.1, -0.4)),
        P(poly((4.6, 3.6), (11.4, 3.6), (12.4, 5.8), (3.6, 5.8)), brass),
        P(poly((3.8, 13.2), (12.2, 13.2), (12.8, 15.4), (3.2, 15.4)), brass),
    )
    bail = shapes(P(ell(8.0, 3.6, 3.8, 3.2), R("stone", 0, 1, 2, 3, 4), clip=(0, 0, 16, 3.4)),
                  P(ell(8.0, 3.8, 2.8, 2.4), R("stone", 0, 1, 2, 3, 4), cut=True))
    a = over(bail, a)
    put(a, [(8, y) for y in range(6, 13)], ("post", 1))  # the frame bar
    put(a, [(9, y) for y in range(7, 12)], ("post", 3))
    put(a, [(4, 8), (5, 7), (4, 9)], ("linen", 4))  # frosted glints
    put(a, [(11, 4), (12, 5), (11, 14), (5, 14)], ("sage", 3))  # verdigris
    return put(a, [(5, 4), (4, 5), (4, 13)], ("post", 4))


def shell_comb():
    """IR12b2: a wide comb cut from a shell, on its side: a solid lit back carved as a scallop shell
    (ribs fanning up from the spine) above a straight spine bar, a row of stiff straight teeth below
    with dark gaps, one tooth broken off and one chipped, a pink and blue sheen on the shell."""
    return grid([
        "................",
        ".....oooooo.....",
        "...oodSSldloo...",
        "..oSSdSlldmmmo..",
        ".odSSdSlldmbdmo.",
        "oSSdSpdldlmdmmmo",
        "oSSSdpdldldmmmdo",
        "oSSldldldmdmmddo",
        "oSSSSSllllllmmmo",
        "ommmmmmmmmmmdddo",
        "oldldldldmdmdmdo",
        ".ldldldl...mdmd.",
        ".ldldldl...mdmd.",
        ".ldldldl...mdmd.",
        ".l.l.l.l...m.o..",
        ".o.o.o.o...o....",
    ], {"o": ("cream", 0), "d": ("cream", 1), "m": ("cream", 2), "l": ("cream", 3), "S": ("cream", 4),
        "p": ("linen", 2), "b": ("azure", 4)})


def ship_bell():
    """A ship's bell of old bronze gone green: a thick crown with a ring on top, straight shoulders
    flaring to a heavy lip, two raised bands, a braided rope pull hanging from its mouth."""
    bronze = R("post", 0, 1, 2, 3, 4)
    a = shapes(
        P(poly((3.8, 3.6), (12.2, 3.6), (12.8, 9.0), (14.6, 11.8), (1.4, 11.8), (3.2, 9.0)), bronze,
          bands=(0.6, 0.2, -0.3)),
        P(ell(8.0, 11.8, 6.6, 1.8), bronze, seam=False, bands=(0.6, 0.0, -0.5)),
        P(ell(8.0, 12.0, 4.6, 0.9), R("post", 0, 0, 0, 0, 0), seam=False, outline=False),
        P(poly((5.4, 1.6), (10.6, 1.6), (10.6, 3.8), (5.4, 3.8)), bronze),
    )
    put(a, [(x, 5) for x in range(4, 12)], ("post", 1))  # the raised bands
    put(a, [(x, 9) for x in range(4, 12)], ("post", 1))
    put(a, [(4, 5), (5, 5), (4, 9), (5, 9)], ("gold", 3))
    put(a, [(10, 7), (11, 8), (11, 10), (12, 10), (9, 10)], ("sage", 3))  # verdigris
    put(a, [(11, 7), (12, 11)], ("sage", 2))
    put(a, [(8, 13), (9, 13), (9, 14), (10, 14), (10, 15), (11, 15)], ("thatch", 5))  # the rope pull
    put(a, [(8, 14), (9, 15)], ("thatch", 3))
    return put(a, [(4, 4), (4, 6), (3, 8), (6, 2)], ("gold", 3))


def slag_figurine():
    """A little idol cast in furnace slag: a round head and a stout cloaked body on a base, glassy
    near black with an oily blue and violet sheen and gas pits in its surface."""
    slag = R("shingle", 0, 1, 2, 3, 4)
    a = shapes(
        P(ell(8.0, 13.6, 5.8, 1.9), slag, bands=(0.6, 0.0, -0.4)),
        P(poly((5.4, 5.8), (10.6, 5.8), (12.6, 13.4), (3.4, 13.4)), slag, bands=(0.65, 0.15, -0.35)),
        P(ell(8.0, 3.6, 2.7, 2.6), slag, bands=(0.6, 0.15, -0.3)),
    )
    put(a, [(4, 9), (4, 10), (5, 8)], ("azure", 3))  # the oily sheen
    put(a, [(5, 10), (5, 11), (6, 7)], ("root", 3))
    put(a, [(6, 2), (6, 3)], ("azure", 4))
    put(a, [(7, 4), (9, 4)], ("shingle", 0))  # pit eyes
    put(a, [(9, 9), (7, 12), (10, 11)], ("shingle", 0))  # gas pits
    put(a, [(9, 10), (10, 12)], ("shingle", 3))
    put(a, [(5, 13), (6, 14)], ("hair", 2))  # rust from the furnace
    return a


def slate_tablet():
    """A standing tablet of blue grey slate seen a little from above, rows of old runes scratched
    pale into its face, a corner broken off at the top right."""
    a = shapes(*box(1, 2, 11, 11, 3, ("shingle", 0), top=5, front=3, side=2))
    put(a, [(1, y) for y in range(5, 16) if a[y, 1]], ("shingle", 4))  # the lit left edge
    for gx, gy in ((3, 7), (7, 7), (3, 11), (7, 11)):  # the scratched runes: a stave with a twig
        put(a, [(gx, gy), (gx, gy + 1), (gx, gy + 2)], ("shingle", 6))
        put(a, [(gx + 1, gy + (1 if (gx + gy) % 2 else 0)), (gx + 2, gy + (0 if (gx + gy) % 2 else 1))],
            ("shingle", 5))
    for x, y in [(15, 2), (14, 2), (15, 3), (13, 2), (15, 4)]:  # the broken corner
        a[y, x] = 0
    put(a, [(13, 3), (14, 3), (14, 4), (15, 5), (12, 2)], ("shingle", 0))
    put(a, [(13, 4)], ("shingle", 4))
    return put(a, [(2, 4), (3, 3), (4, 2)], ("shingle", 6))


def smelters_tongs():
    """Long smith's tongs of black iron on the diagonal: two handles spread at the bottom left,
    crossing at a riveted pivot, the jaws closing to the top right, blued and straw tinted from the
    fire at their tips."""
    iron = R("stone", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((0.8, 11.0, 1.0), (7.4, 8.6, 1.0), (11.8, 3.0, 1.0), (14.2, 1.4, 0.9)), iron),
        P(tube((5.0, 15.2, 1.0), (7.4, 8.6, 1.0), (13.0, 4.8, 1.0), (14.8, 2.6, 0.9)), iron),
    )
    rivet = shapes(P(ell(7.6, 8.6, 1.6, 1.6), R("stone", 0, 2, 3, 4, 4)))
    a = over(a, rivet)
    put(a, [(13, 1), (14, 2)], ("amber", 3))  # temper colours at the tips
    put(a, [(12, 2), (13, 3)], ("root", 3))
    put(a, [(11, 4), (12, 4)], ("azure", 2))
    put(a, [(3, 10), (5, 12)], ("hair", 2))  # rust on the handles
    return put(a, [(7, 7), (2, 9), (4, 12)], ("stone", 4))


def tide_worn_coin():
    """IR12b2: a thick flat silver coin rubbed by the tide, seen a little from above: a flat
    elliptical face inside a raised rim lit at its top left, a thick edge band showing below, a
    faint worn head on the face, dull silver with green sea wear."""
    cx, cy, rx, ry, th = 8.0, 7.0, 7.0, 4.6, 2.6
    a = np.zeros((16, 16), np.uint8)
    for y in range(16):
        for x in range(16):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            face = (dx / rx) ** 2 + (dy / ry) ** 2 <= 1
            edge = abs(dx) <= rx and 0 <= dy <= th or (dx / rx) ** 2 + ((dy - th) / ry) ** 2 <= 1
            if face:
                inner = (dx / (rx - 1.5)) ** 2 + (dy / (ry - 1.1)) ** 2 <= 1
                if inner:
                    a[y, x] = I("silver", 3)
                else:
                    a[y, x] = I("silver", 5 if dx + dy * 1.4 < -1 else 4 if dx + dy * 1.4 < 3 else 3)
            elif edge:
                a[y, x] = I("silver", 3 if dx < -3.5 else 2 if dx < 3 else 1)
    m = a > 0
    for y in range(16):
        for x in range(16):
            if m[y, x] and any(not (0 <= y + j < 16 and 0 <= x + i < 16 and m[y + j, x + i])
                               for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                a[y, x] = I("silver", 1 if x + y < 9 else 0)
    put(a, [(7, 5), (8, 5), (9, 5), (6, 6), (9, 6), (6, 7), (8, 7), (7, 8), (8, 8), (7, 9), (9, 9)],
        ("silver", 2))  # the worn head in profile
    put(a, [(10, 4), (10, 6), (11, 8), (5, 10)], ("silver", 4))  # its faint lit edge
    put(a, [(11, 10), (12, 10), (12, 9), (3, 9), (10, 12), (11, 12)], ("sage", 3))  # green sea wear
    put(a, [(12, 11), (4, 11)], ("sage", 2))
    return put(a, [(3, 4), (4, 3), (5, 3)], ("cream", 4))


def tin_spoon():
    """IR12b2: a short dull tin spoon on the diagonal: a solid oval scoop at the top right seen a
    little from above, its hollow dark near the handle and lit at the far end, a lit rim on its top
    left; a flat handle with a hanging hole in its foot."""
    a = grid([
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".....olo........",
        "....olmo........",
        "...olmo.........",
        "..ollmo.........",
        ".ol.mdo.........",
        ".olmddo.........",
        "..oooo..........",
    ], {"o": ("glass", 0), "d": ("glass", 1), "m": ("glass", 2), "l": ("glass", 3)})
    cx, cy = 10.3, 5.2
    for y in range(11):
        for x in range(5, 16):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u, v = (dx - dy) * 0.7071, (dx + dy) * 0.7071  # u up and right along it, v across
            if (u / 5.0) ** 2 + (v / 3.5) ** 2 > 1:
                continue
            if (u / 3.7) ** 2 + (v / 2.3) ** 2 <= 1:  # the hollow
                s = 1 if v < -0.9 or u < -1.4 else 2 if u < 1.2 else 3
            else:  # the rim
                s = 3 if v < 0.3 else 2
            a[y, x] = I("glass", s)
    m = a > 0
    for y in range(16):
        for x in range(16):
            if m[y, x] and y < 10 and any(not (0 <= y + j < 16 and 0 <= x + i < 16 and m[y + j, x + i])
                                          for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                a[y, x] = I("glass", 0)
    return put(a, [(12, 3), (8, 3), (7, 4)], ("cream", 4))


def wooden_spindle():
    """A wooden drop spindle on the diagonal: a slim shaft, a round whorl near its foot at the bottom
    left, a cop of old cream wool wound round its middle, a notch at its tip."""
    wood = R("timber", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((1.6, 14.4, 0.95), (14.2, 1.8, 0.85)), wood),
        P(ell(4.6, 11.4, 3.4, 1.7, 45), R("post", 0, 1, 2, 3, 4), bands=(0.6, 0.1, -0.4)),
        P(ell(9.4, 6.6, 3.6, 2.8, -45), R("cream", 1, 2, 3, 4, 4), bands=(0.7, 0.2, -0.3)),
    )
    for k in range(-2, 3):  # the wound yarn, a groove across the cop
        x, y = 9 + k, 7 - k
        for dx, dy in ((1, 1),):
            if a[y + dy, x + dx] not in (0, I("cream", 1)):
                a[y + dy, x + dx] = I("cream", 2)
    put(a, [(13, 6), (14, 6), (15, 7)], ("cream", 3))  # a strand trailing
    put(a, [(14, 1)], ("timber", 0))  # the notch
    return put(a, [(7, 5), (8, 4), (3, 10)], ("cream", 4))


DRAW_B = {
    "icon-lamp-wick-tin": lamp_wick_tin,
    "icon-miners-button": miners_button,
    "icon-mossy-compass": mossy_compass,
    "icon-mudlark-trinket": mudlark_trinket,
    "icon-net-sinker": net_sinker,
    "icon-old-seed-packet": old_seed_packet,
    "icon-old-ward-stone": old_ward_stone,
    "icon-pressed-flower": pressed_flower,
    "icon-reed-flute": reed_flute,
    "icon-rimed-chisel": rimed_chisel,
    "icon-rusted-hoe-head": rusted_hoe_head,
    "icon-scrimshaw-tooth": scrimshaw_tooth,
    "icon-sea-glass-lantern": sea_glass_lantern,
    "icon-shell-comb": shell_comb,
    "icon-ship-bell": ship_bell,
    "icon-slag-figurine": slag_figurine,
    "icon-slate-tablet": slate_tablet,
    "icon-smelters-tongs": smelters_tongs,
    "icon-tide-worn-coin": tide_worn_coin,
    "icon-tin-spoon": tin_spoon,
    "icon-wooden-spindle": wooden_spindle,
}


def build(batch="all"):
    draw = {"a": DRAW_A, "b": DRAW_B, "all": {**DRAW_A, **DRAW_B}}[batch]
    return {n: np.asarray(f(), np.uint8) for n, f in draw.items()}


def paste(built):
    """Write the built cells into art/items/items-artifacts.png in place on the `home` palette."""
    with open(SHEET_JSON) as f:
        names = json.load(f)["names"]
    pal = px.variant_palette("home")
    sheet = np.array(Image.open(SHEET).convert("RGBA"))
    cols = sheet.shape[1] // 16
    for n, a in built.items():
        k = names.index(n)
        x, y = (k % cols) * 16, (k // cols) * 16
        sheet[y:y + 16, x:x + 16] = px.to_rgba(a, pal)
    Image.fromarray(sheet, "RGBA").save(SHEET, optimize=False)


if __name__ == "__main__":
    batch = next((a[8:] for a in sys.argv if a.startswith("--batch=")), "all")
    if "--write" in sys.argv:
        sys.exit("FROZEN since the shape pass (IR12b2, 2026-12-08): all 42 PNGs and their cells in "
                 "items-artifacts.png are the source, edited with px; --write refuses for every batch")
    built = build(batch)
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        paste(built)
        print("wrote", len(built), "icons; pasted into items-artifacts.png")
    else:
        print("built", len(built), "(no --write)")

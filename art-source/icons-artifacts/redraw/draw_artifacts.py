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

    python3 art-source/icons-artifacts/redraw/draw_artifacts.py [--batch=a|b|all] [--write]
"""
import json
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


# ---- batch a (IR12a): the first 21 in sheet order ----

def amber_fly():
    """A drop of honey amber, rounded and tilted, a dark fly with pale wings caught inside."""
    a = shapes(P(ell(8.0, 8.4, 5.4, 6.8, -35), R("amber", 0, 2, 3, 4, 4), bands=(0.78, 0.3, -0.35)))
    put(a, [(8, 6), (8, 7), (9, 7), (8, 8), (9, 8), (8, 9), (9, 9), (9, 10), (7, 10), (10, 11), (7, 8)],
        ("bark", 0))  # the fly
    put(a, [(7, 7), (6, 7), (5, 8), (6, 8), (10, 7), (11, 7), (11, 8), (12, 8)], ("cream", 4))  # its wings
    return put(a, [(5, 4), (4, 5), (5, 5)], ("cream", 4))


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
    """A heavy bronze D buckle seen a little from above, a thick frame round an open middle, a
    silver prong across it, green patina on the curve."""
    bronze = R("gold", 0, 1, 2, 3, 4)
    d = [(1.6, 1.8), (8.0, 1.8), (12.4, 3.0), (14.6, 7.6), (12.4, 12.2), (8.0, 13.4), (1.6, 13.4)]
    h = [(4.4, 4.6), (8.0, 4.6), (10.6, 5.6), (11.8, 7.6), (10.6, 9.6), (8.0, 10.6), (4.4, 10.6)]
    a = shapes(
        P(poly(*[(x, y + 1.6) for x, y in d]), R("gold", 0, 0, 1, 1, 1), flat=1),
        P(poly(*d), bronze, bands=(0.6, 0.15, -0.3)),
        P(poly(*h), bronze, cut=True),
    )
    put(a, [(x, 5) for x in range(5, 11)], ("gold", 1))  # the inner wall at the far side
    put(a, [(x, 7) for x in range(2, 13)], ("silver", 4))  # the prong
    put(a, [(x, 8) for x in range(2, 13)], ("silver", 1))
    put(a, [(13, 7), (13, 8)], ("silver", 0))
    put(a, [(12, 11), (13, 10), (11, 12), (13, 6), (12, 4)], ("sage", 3))  # verdigris
    put(a, [(12, 13), (11, 14), (14, 9)], ("sage", 2))
    return put(a, [(2, 3), (3, 2), (4, 2), (2, 4)], ("gold", 4))


def carved_bead():
    """A big barrel shaped jade green stone bead threaded on a red cord, its bored hole and flat top
    seen from above, a carved zigzag ringing its waist."""
    cord = R("cloth", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((7.4, 0.4, 0.8), (8.0, 4.0, 0.8)), cord),
        P(tube((8.0, 13.0, 0.8), (9.0, 15.6, 0.8)), cord),
        P(ell(8.0, 9.0, 7.0, 4.8), R("sage", 0, 1, 2, 3, 4), bands=(0.75, 0.3, -0.25)),
        P(ell(8.0, 5.6, 4.4, 1.6), R("sage", 0, 3, 3, 3, 4), seam=False),
        P(ell(8.0, 5.6, 1.6, 0.7), R("sage", 0, 0, 0, 0, 0), seam=False, outline=False),
    )
    put(a, [(7, 5), (8, 5)], ("cloth", 2))  # the cord going in
    for x in range(2, 15):
        y = 9 if x % 2 == 0 else 10
        a[y, x] = I("sage", 0)  # the carved zigzag
        if a[y + 1, x] and x not in (2, 14):
            a[y + 1, x] = I("sage", 3 if x < 8 else 2)  # its lit lower lip
    return put(a, [(3, 7), (4, 6), (3, 8)], ("sage", 4))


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
    """A round red clay bottle with a narrow neck and a lip, a cork in it, a chip off the lip."""
    clay = R("roof", 0, 2, 3, 4, 5)
    a = shapes(
        P(ell(8.0, 10.6, 6.0, 5.0), clay),
        P(tube((8.0, 6.0, 1.8), (8.0, 3.4, 1.6)), clay),
        P(ell(8.0, 3.0, 2.8, 1.2), R("roof", 0, 2, 3, 4, 5), bands=(0.6, 0.1, -0.4)),
        P(tube((8.0, 2.4, 1.2), (8.0, 0.8, 1.2)), R("post", 0, 2, 3, 4, 4)),
    )
    # a darker glaze band round the shoulder
    put(a, [(x, 8) for x in range(4, 13)], ("roof", 1))
    put(a, [(3, 9), (13, 9)], ("roof", 1))
    put(a, [(10, 3)], ("roof", 1))  # the chip off the lip
    return put(a, [(4, 10), (4, 11), (5, 9), (6, 5)], ("roof", 5))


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
    """A big hand forged iron nail on the diagonal: a wide hammered head at the bottom left, the
    square shaft tapering to its point at the top right, rust along it."""
    iron = R("stone", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((4.6, 11.4, 1.5), (14.8, 1.2, 0.4)), iron, bands=(0.6, 0.2, -0.2)),
        P(ell(3.6, 12.4, 3.8, 1.8, 45), R("stone", 0, 1, 2, 3, 4), bands=(0.3, -0.2, -0.6)),
    )
    put(a, [(9, 6), (10, 5), (12, 3), (7, 8)], ("hair", 2))  # rust
    put(a, [(8, 7), (11, 4)], ("hair", 3))
    return put(a, [(1, 13), (2, 12), (3, 11), (6, 9), (7, 7), (12, 2)], ("stone", 4))


def flint_arrowhead():
    """A knapped flint arrowhead pointing to the top right, two barbs and a notched stem at its base,
    scallop scars along its edges."""
    bx, by = 3.4, 12.6
    du, dv = (0.707, -0.707), (0.707, 0.707)
    uv = [(15.0, 0), (4.4, 5.4), (0.6, 4.8), (2.6, 1.6), (0.0, 1.4), (0.0, -1.4), (2.6, -1.6), (0.6, -4.8),
          (4.4, -5.4)]
    pts = [(bx + u * du[0] + v * dv[0], by + u * du[1] + v * dv[1]) for u, v in uv]
    a = shapes(P(poly(*pts), R("wool", 0, 1, 2, 3, 4), bands=(0.7, 0.25, -0.2)))
    lines_on(a, [([(5, 10), (9, 6), (13, 2)], ("wool", 3))])  # the ridge
    for x, y in [(5, 6), (8, 4), (11, 2), (9, 12), (12, 8), (7, 13)]:
        a[y, x] = I("wool", 0)  # scallop scars nicked into the edges
    put(a, [(6, 8), (8, 9), (10, 7)], ("wool", 2))
    return put(a, [(6, 5), (7, 4), (9, 3)], ("wool", 4))


def fox_tooth_whistle():
    """A long curved fox fang bored into a whistle: a broad root on a red cord loop at the top left,
    a dark mouth hole, the yellowed point curving down to the bottom right."""
    bone = R("cream", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((4.2, 4.4, 2.9), (8.2, 5.8, 2.6), (11.4, 8.8, 2.0), (12.8, 12.0, 1.2), (12.6, 15.0, 0.4)), bone,
          bands=(0.7, 0.2, -0.3)),
    )
    cord = shapes(P(ell(2.2, 2.2, 2.2, 2.0), R("cloth", 0, 1, 2, 3, 4)),
                  P(ell(2.2, 2.2, 1.0, 0.8), R("cloth", 0, 1, 2, 3, 4), cut=True))
    a = over(cord, a)
    put(a, [(7, 5), (8, 5), (7, 6), (8, 6)], ("cream", 0))  # the whistle's mouth hole
    put(a, [(9, 6)], ("cream", 4))
    put(a, [(12, 12), (12, 13), (12, 14)], ("amber", 3))  # the old stained point
    put(a, [(13, 12)], ("amber", 2))
    return put(a, [(3, 3), (4, 2), (5, 2), (2, 5)], ("cream", 4))


def frozen_thimble():
    """A silver thimble seen a little from above, its sides dimpled in rows, frost white on its dome,
    icicles hanging off its rim."""
    a = shapes(
        P(tube((8.0, 5.4, 3.4), (8.0, 11.8, 5.0)), R("silver", 0, 1, 2, 3, 4), bands=(0.8, 0.3, -0.25)),
        P(ell(8.0, 5.0, 3.4, 2.6), R("silver", 0, 2, 3, 4, 5), bands=(0.6, 0.1, -0.4)),
        P(ell(8.0, 12.6, 5.4, 1.4), R("silver", 0, 1, 1, 2, 3), seam=False),
    )
    for y, xs in ((6, (6, 8, 10)), (8, (5, 7, 9, 11)), (10, (4, 6, 8, 10, 12))):
        for x in xs:
            a[y, x] = I("silver", 1)  # the dimples
    put(a, [(5, 3), (6, 3), (7, 3), (8, 3), (6, 4), (5, 4), (9, 3)], ("cream", 4))  # frost on the dome
    put(a, [(7, 4), (10, 3), (4, 5)], ("azure", 4))
    put(a, [(5, 14), (5, 15), (10, 14), (10, 15)], ("azure", 4))  # icicles
    put(a, [(11, 14)], ("azure", 3))
    return put(a, [(4, 7), (4, 8)], ("silver", 5))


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

DRAW_B = {}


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
    built = build(batch)
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        paste(built)
        print("wrote", len(built), "icons; pasted into items-artifacts.png")
    else:
        print("built", len(built), "(no --write)")

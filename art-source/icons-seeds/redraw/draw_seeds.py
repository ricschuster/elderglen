"""IR10: the seeds sheet (`art/items/items-seeds.png`) redrawn by the icon drawing rules (note 115).

- The seed packet: a solid paper packet seen a little from above (a crimped top strip, a lit
  front face, a shaded right side face, a foot), lit from the top left in four `cream` bands and
  outlined in `cream` 0. Written to art-source/crops/packet-ir10.png; `seed_packets()` in
  scripts/art/export_glimpse.py paints the band and pastes each crop's 7 by 7 mini on it
  (the frozen C6 `packet.png` and `packet-seed.py` are left alone).
- The 12 other seeds: pine cone, maple samaras, mahogany pod, acorn (tree seed), mixed seed
  pouch, six fruit saplings on one shared form (a whip on a burlap root ball, one fruit in that
  fruit's colour) and the good tea sapling (the same root ball under a bushy glossy sprig).
  Drawn on the IR5 shape kit (`draw_goods.draw_shapes`) plus a few hand touches.

With --write it writes the packet, art-source/icons-seeds/icon-<key>.png for the 12, and pastes
the 12 cells into art/items/items-seeds.png in place (every other cell, and items-seeds.json,
left alone). Run `npm run art:export` after a packet change to rebuild the 27 packet cells.

    python3 art-source/icons-seeds/redraw/draw_seeds.py [--write]
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-fish-goods", "redraw"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-artisan", "redraw"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-dishes", "redraw"))
import draw_goods as dg  # noqa: E402
from draw_artisan import dots, ell  # noqa: E402
from draw_dishes import P, R, leaf, poly, put, tube  # noqa: E402
from draw_goods import px  # noqa: E402

PACKET = os.path.join(ROOT, "art-source", "crops", "packet-ir10.png")
SHEET = os.path.join(ROOT, "art", "items", "items-seeds.png")

# ---- the packet: a role map, `cream` ramp. O outline, D 1, M 2, L 3, S 4; b and B are the band
# rows on the front face (painted by the export), c and C on the side face; w is the mini window.
PACKET_MAP = [
    ".OOOOOOOOOOOOO..",
    "OSLSLSLSLSLSLMO.",
    "OLMLMLMLMLMLMDO.",
    "OMMMMMMMMMMMDDO.",
    "OSbbbbbbbbbbcCO.",
    "OSBBBBBBBBBBCCO.",
    "OSSSSSSSSSSLMDO.",
    "OSSwwwwwwwSLMDO.",
    "OSSwwwwwwwSLMDO.",
    "OSSwwwwwwwSLMDO.",
    "OSSwwwwwwwSLMDO.",
    "OSSwwwwwwwLLMDO.",
    "OSSwwwwwwwLLMDO.",
    "OSSwwwwwwwLLMDO.",
    "OLLLLLLLLLLMMDO.",
    ".OOOOOOOOOOOOOO.",
]


def packet():
    step = {"O": 0, "D": 1, "M": 2, "L": 3, "S": 4, "b": 4, "B": 4, "c": 2, "C": 1, "w": 4}
    a = np.zeros((16, 16), np.uint8)
    for y, row in enumerate(PACKET_MAP):
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = px.INDEX_OF[("cream", step[ch])]
    return a


# ---- shared helpers ----

TWINE = ("bark", 2)


def root_ball(parts_above=(), touches=()):
    """A burlap wrapped root ball seen a little from above: the lit burlap body, a soil top face,
    a twine tie round the waist; `parts_above` are drawn after it (the plant)."""
    parts = [
        P(ell(8.0, 12.0, 6.4, 3.8), R("thatch", 2, 3, 4, 5, 6)),
        P(ell(8.0, 9.8, 4.9, 1.6), R("bark", 2, 3, 3, 4, 4), bands=(0.95, 0.6, 0.2)),
    ] + list(parts_above)
    a = dg.draw_shapes(dict(parts=parts, lines=[([(3, 12), (6, 13), (10, 13), (13, 12)], TWINE)]))
    put(a, [(4, 11), (3, 12)], ("thatch", 7))  # the burlap shine on the lit shoulder
    return dots(a, touches)


GREEN = R("lawn", 1, 3, 4, 5, 6)
WHIP = R("bark", 3, 4, 4, 5, 6)


FRUIT_BANDS = (0.75, 0.25, -0.35)


def sapling(fruit, fruit_at=(4.0, 7.0), r=2.9, touches=()):
    """The shared fruit sapling: a two pixel whip up from the root ball, a side twig, four leaves,
    one fruit in that fruit's colour hanging at the left."""
    fx, fy = fruit_at
    plant = [
        P(tube((8.0, 10.2, 1.5), (8.3, 5.0, 1.2), (8.8, 2.4, 1.0)), WHIP),
        P(tube((8.0, 5.6, 0.7), (fx + 1.0, fy - 2.6, 0.7)), WHIP),
        leaf((14.4, 0.8), (9.0, 3.6), 2.2, GREEN),
        leaf((3.2, 0.6), (8.4, 2.6), 2.0, GREEN),
        leaf((14.6, 7.4), (9.0, 6.4), 2.0, GREEN),
        P(ell(fx, fy, r, r), fruit, bands=FRUIT_BANDS),
    ]
    return root_ball(plant, touches)


# ---- the 12 ----

def pine_cone():
    """A solid cone, leaning, lit scales: each scale a lit top left and a dark lower lip."""
    a = dg.draw_shapes(dict(parts=[
        P(tube((8.6, 2.6, 0.5), (9.4, 0.6, 0.5)), R("bark", 1, 2, 3, 4, 4)),
        P(ell(7.6, 8.6, 4.6, 7.0, 12), R("bark", 1, 2, 3, 4, 5)),
    ]))
    on = (a > 0)
    sh = {px.INDEX_OF[("bark", s)]: s for s in range(7)}
    # scale lattice: rows of scales offset each row, a dark lip under each scale, a lit tip
    for y in range(3, 16):
        for x in range(16):
            i = a[y, x]
            if i not in sh or sh[i] <= 1:
                continue
            row = (y - 3) // 3
            u = (x + (2 if row % 2 else 0)) % 4
            v = (y - 3) % 3
            if v == 2 and u != 3 and sh[i] > 2:
                a[y, x] = px.INDEX_OF[("bark", 2)]  # the lip shadow under a scale
            elif v == 0 and u == 1 and sh[i] >= 3:
                a[y, x] = px.INDEX_OF[("bark", min(sh[i] + 1, 6))]  # the lit scale tip
    del on
    return a


def maple_seed():
    """A pair of winged samaras joined at the nuts, wings spread up in a V, veins on each wing."""
    wing = R("amber", 0, 2, 3, 3, 4)
    nut = R("bark", 2, 3, 4, 5, 6)
    a = dg.draw_shapes(dict(parts=[
        leaf((1.2, 2.0), (6.0, 11.4), 2.6, wing),
        leaf((14.8, 2.0), (10.0, 11.4), 2.6, wing),
        P(ell(6.7, 12.2, 2.6, 2.4), nut),
        P(ell(9.3, 12.2, 2.6, 2.4), nut),
    ], lines=[([(5, 10), (3, 6), (2, 4)], ("amber", 1)), ([(11, 10), (13, 6), (14, 4)], ("amber", 1))]))
    return a


def mahogany_seed():
    """A woody pear shaped pod split open at the top, a pale winged seed rising out of the split."""
    a = dg.draw_shapes(dict(parts=[
        P(ell(6.6, 10.4, 4.8, 5.2, -10), R("bark", 1, 2, 3, 4, 5)),
        P(poly((6.8, 6.4), (8.6, 5.6), (8.0, 9.2), (6.2, 9.4)), R("bark", 0, 1, 1, 1, 1), outline=False),
        leaf((14.6, 0.8), (8.2, 6.6), 2.2, R("thatch", 3, 4, 5, 6, 7)),
        P(ell(8.0, 7.4, 1.7, 1.5), R("amber", 0, 1, 2, 3, 4)),
    ], lines=[([(6, 10), (5, 13)], ("bark", 2)), ([(9, 4), (13, 1)], ("thatch", 4))]))
    return put(a, [(3, 8), (4, 7)], ("bark", 6))


def tree_seed():
    """An acorn: a glossy nut, a rough cap seen a little from above with its rim, a stalk."""
    a = dg.draw_shapes(dict(parts=[
        P(ell(8.0, 10.4, 4.3, 5.0), R("amber", 0, 1, 2, 3, 4)),
        P(ell(8.0, 5.8, 5.6, 3.2), R("bark", 1, 2, 3, 4, 5), clip=(0, 0, 16, 7.6)),
        P(ell(8.0, 7.0, 5.4, 1.5), R("bark", 1, 2, 3, 4, 4)),
        P(tube((8.4, 3.2, 0.7), (9.6, 0.6, 0.7)), R("bark", 1, 2, 3, 4, 4)),
    ]))
    # the cap's scaly texture: a few dark specks
    put(a, [(5, 5), (8, 4), (11, 5), (7, 6), (10, 6)], ("bark", 2))
    return put(a, [(5, 10), (5, 11), (6, 9)], ("amber", 4))


def mixed_seed():
    """A small cloth pouch tied at the neck with twine, the mouth flared open, varied seeds
    spilling at the front."""
    wool = R("sage", 0, 1, 2, 3, 4)
    a = dg.draw_shapes(dict(parts=[
        P(ell(7.4, 10.6, 6.2, 4.8), wool),
        P(poly((5.4, 7.0), (9.4, 7.0), (12.2, 2.8), (10.4, 1.6), (8.8, 2.6), (7.4, 1.2),
               (6.0, 2.6), (4.4, 1.6), (2.6, 2.8)), wool),
    ], lines=[([(4, 6), (10, 6)], ("amber", 1)), ([(7, 3), (7, 5)], ("sage", 1))]))
    put(a, [(11, 6), (12, 7), (12, 8)], ("amber", 2))  # the twine end
    # four plump seeds spilled at the front: a lit pixel over a shadow, an outline under
    seeds = [((9, 13), "gold"), ((12, 12), "crop"), ((12, 14), "fruit"), ((14, 13), "bark")]
    for (x, y), r in seeds:
        lo = 2 if r == "bark" else 0
        put(a, [(x, y)], (r, lo + 4 if r != "fruit" else 4))
        put(a, [(x + 1, y), (x, y + 1)], (r, lo + 2))
        put(a, [(x + 1, y + 1)], (r, lo + 1))
    return put(a, [(4, 8), (3, 9)], ("sage", 4))


def sapling_apple():
    return sapling(R("fruit", 0, 1, 2, 3, 4), r=2.9, touches=[(3, 6, ("fruit", 4))])


def sapling_apricot():
    return sapling(R("gold", 0, 1, 2, 3, 4), r=2.5, touches=[(3, 6, ("gold", 4))])


def sapling_cherry():
    """Two cherries on one stalk pair."""
    a = sapling(R("cloth", 0, 1, 2, 3, 4), fruit_at=(2.8, 7.4), r=2.0, touches=[(2, 6, ("cloth", 5))])
    b = dg.draw_shapes(dict(parts=[P(ell(5.6, 8.6, 2.0, 2.0), R("cloth", 0, 1, 2, 3, 4), bands=FRUIT_BANDS)]))
    a[b > 0] = b[b > 0]
    return put(a, [(5, 7)], ("cloth", 5))


def sapling_orange():
    return sapling(R("amber", 0, 1, 2, 3, 4), r=2.9, touches=[(3, 6, ("amber", 4))])


def sapling_peach():
    a = sapling(R("linen", 0, 1, 2, 3, 4), r=2.9, touches=[(3, 6, ("linen", 4))])
    return put(a, [(4, 7), (5, 7), (3, 8), (4, 8), (5, 8)], ("cloth", 4))  # the red blush


def sapling_pomegranate():
    a = sapling(R("cloth", 0, 1, 2, 3, 4), r=2.9, touches=[(3, 6, ("cloth", 5))])
    return put(a, [(3, 10), (5, 10), (4, 9)], ("cloth", 1))  # the crown at the blossom end


def good_tea_sapling():
    """The same root ball under a bushy sprig of glossy dark leaves, no bare whip."""
    tea = R("crop", 0, 2, 3, 4, 5)
    plant = [
        P(tube((8.0, 10.0, 0.8), (8.0, 6.0, 0.7)), R("bark", 1, 2, 3, 4, 4)),
        leaf((2.4, 6.2), (7.6, 8.6), 1.7, tea),
        leaf((13.8, 5.6), (8.4, 8.6), 1.7, tea),
        leaf((4.2, 1.6), (7.6, 7.0), 1.8, tea),
        leaf((12.4, 1.2), (8.4, 7.0), 1.8, tea),
        leaf((8.4, 0.2), (8.0, 6.6), 1.9, tea),
    ]
    a = root_ball(plant)
    return put(a, [(4, 3), (11, 3), (8, 2), (4, 7), (12, 6)], ("crop", 5))


DRAW = {
    "icon-good-tea-sapling": good_tea_sapling,
    "icon-mahogany-seed": mahogany_seed,
    "icon-maple-seed": maple_seed,
    "icon-mixed-seed": mixed_seed,
    "icon-pine-cone": pine_cone,
    "icon-sapling-apple": sapling_apple,
    "icon-sapling-apricot": sapling_apricot,
    "icon-sapling-cherry": sapling_cherry,
    "icon-sapling-orange": sapling_orange,
    "icon-sapling-peach": sapling_peach,
    "icon-sapling-pomegranate": sapling_pomegranate,
    "icon-tree-seed": tree_seed,
}


def build():
    return {n: np.asarray(f(), np.uint8) for n, f in DRAW.items()}


def paste(built):
    """Write the built cells into art/items/items-seeds.png in place on the `home` palette."""
    with open(os.path.join(ROOT, "art", "items", "items-seeds.json")) as f:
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
    built = build()
    assert len(built) == 12, len(built)
    if "--write" in sys.argv:
        px.write_indexed(packet(), PACKET)
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        paste(built)
        print("wrote the packet and", len(built), "icons; pasted into items-seeds.png")
    else:
        print("built", len(built), "(no --write)")

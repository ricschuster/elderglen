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

FROZEN since the shape pass (IR10b, 2026-12-08): the PNGs (`packet-ir10.png`, the 12
`icon-<key>.png` and their cells in `items-seeds.png`) are the source, edited with px; --write
refuses. The script stays as the record of how they were built. Before the freeze, --write wrote
the packet, art-source/icons-seeds/icon-<key>.png for the 12, and pasted the 12 cells into
art/items/items-seeds.png in place (every other cell, and items-seeds.json, left alone). Run
`npm run art:export` after a packet PNG edit to rebuild the 27 packet cells.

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
# IR10b: a toothed crimp edge (row 0), lit ridges (G, the `linen` 4 glint) over a dark fold line,
# a two row band (3 and 4), a lit left edge (G), the 9 by 9 mini window at x 2, y 5, a darker
# side face and a darker foot.
PACKET_MAP = [
    ".O.O.O.O.O.O.O..",
    "OGMGMGMGMGMGMDO.",
    "ODDDDDDDDDDDDOO.",
    "OGbbbbbbbbbbcCO.",
    "OGBBBBBBBBBBCCO.",
    "OGwwwwwwwwwLMDO.",
    "OGwwwwwwwwwLMDO.",
    "OGwwwwwwwwwLMDO.",
    "OGwwwwwwwwwLMDO.",
    "OSwwwwwwwwwLMDO.",
    "OSwwwwwwwwwLMDO.",
    "OSwwwwwwwwwLMDO.",
    "OSwwwwwwwwwLMDO.",
    "OSwwwwwwwwwLMDO.",
    "OMMMMMMMMMMMDDO.",
    ".OOOOOOOOOOOOO..",
]


def packet():
    step = {"O": 0, "D": 1, "M": 2, "L": 3, "S": 4, "b": 4, "B": 4, "c": 2, "C": 1, "w": 4}
    a = np.zeros((16, 16), np.uint8)
    for y, row in enumerate(PACKET_MAP):
        for x, ch in enumerate(row):
            if ch == "G":
                a[y, x] = px.INDEX_OF[("linen", 4)]
            elif ch != ".":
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
    ]
    if fruit is not None:
        plant.append(P(ell(fx, fy, r, r), fruit, bands=FRUIT_BANDS))
    return root_ball(plant, touches)


# ---- the 12 ----

def pine_cone():
    """A solid cone, leaning, lit scales: each scale a lit top left and a dark lower lip."""
    a = dg.draw_shapes(dict(parts=[
        P(tube((8.6, 2.6, 0.5), (9.4, 0.6, 0.5)), R("bark", 1, 2, 3, 4, 4)),
        P(ell(7.6, 8.6, 4.6, 7.0, 12), R("bark", 1, 2, 3, 4, 5)),
    ]))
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
    return a


MAPLE_KEY = {
    "o": ("thatch", 3), "v": ("thatch", 4), "m": ("thatch", 5), "l": ("thatch", 6),
    "s": ("thatch", 7), "r": ("amber", 3), "N": ("thatch", 2), "k": ("bark", 2),
}
MAPLE_MAP = [
    ".ooo........ooo.",
    "osslo......osllo",
    "olrmo......olrvo",
    "ovlmmo....olmmvo",
    ".ovlmo....olmvo.",
    ".ovlmo....olmvo.",
    "..ovlo....olvo..",
    "..ovlmo..olmvo..",
    "...ovmo..omvo...",
    "....NNN..NNN....",
    "...NsmvNNsmvN...",
    "...NmvvNNmvvN...",
    "...NvvvNNvvvN...",
    "....NNNkkNNN....",
    ".......kk.......",
    "........k.......",
]


def grid(rows, key):
    a = np.zeros((16, 16), np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = px.INDEX_OF[key[ch]]
    return a


def maple_seed():
    """IR10b, drawn by hand: a samara pair, two long slim tan wings with rounded tips in a narrow V,
    a darker vein along each wing's outer edge and a touch of warm tint near the tip, joined at two
    plump seed nuts over a short shared stalk."""
    return grid(MAPLE_MAP, MAPLE_KEY)


MAHOGANY_KEY = {
    "o": ("thatch", 2), "d": ("thatch", 3), "m": ("thatch", 4), "l": ("thatch", 5),
    "s": ("thatch", 6), "h": ("thatch", 0), "W": ("cream", 1), "v": ("cream", 2), "x": ("cream", 3),
    "y": ("cream", 3), "z": ("cream", 4), "A": ("amber", 1), "B": ("amber", 2), "C": ("amber", 3),
}
MAHOGANY_MAP = [
    "...........WWW..",
    "..........WzzyW.",
    ".........WzyyvW.",
    "........WzyvvW..",
    ".oo....WyyvW.o..",
    "oslo..WyvW..omo.",
    "oslshAyvWhhsmdo.",
    "olsshACBAhhlmdo.",
    "olmshABBAhsmmdo.",
    "olmlshAAhsmmddo.",
    "olmmlshhsmmmddo.",
    "olmmmlhsmmmddo..",
    ".olmmmlmmmddo...",
    ".odmmmmmmdddo...",
    "..oddmmddddo....",
    "...oooooooo.....",
]


def mahogany_seed():
    """IR10b, drawn by hand: a woody pod split open at the top, its two valves parted round a dark
    hollow with lit inner lips, and a pale winged seed rising out of the split."""
    return grid(MAHOGANY_MAP, MAHOGANY_KEY)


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
    """IR10b: a round red apple with a dimple at the stalk, corners rounded off."""
    key = {"o": ("fruit", 0), "d": ("fruit", 1), "M": ("fruit", 2), "L": ("fruit", 3), "S": ("fruit", 4)}
    rows = [".odoo.", "oSLLMo", "oSLLMo", "oLLMdo", "oMMddo", ".oooo."]
    return fruit_sprite(sapling(None), rows, key, (0, 5))


def fruit_sprite(a, rows, key, at):
    """IR10b: paste a small hand drawn fruit (rounded corners, a gap from the whip) at `at`."""
    x0, y0 = at
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                a[y0 + y, x0 + x] = px.INDEX_OF[key[ch]]
    return a


def sapling_apricot():
    """IR10b: smaller and paler than the orange, a slight warm blush low on the right."""
    key = {"o": ("gold", 1), "M": ("gold", 2), "L": ("gold", 3), "S": ("gold", 4), "r": ("amber", 3)}
    rows = [".ooo.", "oSLLo", "oLLMo", "oLMro", ".ooo."]
    return fruit_sprite(sapling(None), rows, key, (1, 5))


def sapling_cherry():
    """Two cherries on one stalk pair."""
    a = sapling(R("cloth", 0, 1, 2, 3, 4), fruit_at=(2.8, 7.4), r=2.0, touches=[(2, 6, ("cloth", 5))])
    b = dg.draw_shapes(dict(parts=[P(ell(5.6, 8.6, 2.0, 2.0), R("cloth", 0, 1, 2, 3, 4), bands=FRUIT_BANDS)]))
    a[b > 0] = b[b > 0]
    return put(a, [(5, 7)], ("cloth", 5))


def sapling_orange():
    """IR10b: a glossy round orange, a near white glint and a green leaf dimple at the stalk."""
    key = {"o": ("amber", 0), "D": ("amber", 1), "M": ("amber", 2), "L": ("amber", 3),
           "S": ("amber", 4), "g": ("cream", 4), "G": ("lawn", 4)}
    rows = [".ooGo.", "ogSLMo", "oSLLMo", "oLLMDo", "oMMDDo", ".oooo."]
    return fruit_sprite(sapling(None), rows, key, (0, 5))


def sapling_peach():
    """IR10b: a pale peach with a cleft line down it and a soft rose blush on the right side."""
    key = {"o": ("fruit", 1), "c": ("linen", 2), "L": ("linen", 3), "S": ("linen", 4),
           "r": ("fruit", 4), "R": ("fruit", 3)}
    rows = [".oooo.", "oScLLo", "oSLcro", "oLLcro", "oLLrRo", ".oooo."]
    return fruit_sprite(sapling(None), rows, key, (0, 5))


def sapling_pomegranate():
    """IR10b: a deep red pomegranate, corners rounded, its pointed crown at the blossom end."""
    key = {"o": ("cloth", 0), "d": ("cloth", 1), "M": ("cloth", 2), "L": ("cloth", 3),
           "S": ("cloth", 5)}
    rows = [".oooo.", "oSLLMo", "oLLLMo", "oLLMdo", "oMMddo", ".oddo.", ".o..o."]
    return fruit_sprite(sapling(None), rows, key, (0, 5))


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
        # FROZEN since the shape pass (IR10b, 2026-12-08): the PNGs carry it; no --force.
        sys.exit("draw_seeds is FROZEN: the seeds PNGs carry the shape pass (IR10b) and are edited with px")
        px.write_indexed(packet(), PACKET)
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        paste(built)
        print("wrote the packet and", len(built), "icons; pasted into items-seeds.png")
    else:
        print("built", len(built), "(no --write)")

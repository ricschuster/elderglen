"""IR16b1 (note 115): tall machines batch 1, the wood barrels and tubs, finished to the c14 key.

The owner approved the IR16a blockouts (shapes, ideas, heights). This pass finishes four of them
by hand to the IR15c7 finish and the c14 keg lessons: cask (28 px), dye vat (25), worm bin (24)
and bee house (31), feet on row 31. Same method as hand_keg_c14.py: one character per pixel in
each GRID, each machine's KEY maps a character to a (ramp, step) of the home palette, '.' is
index 0. Writes `art-source/placed-machines/tall/machine-<id>.png` for the four and pastes only
their cells into `art/placed/placed-machines-tall.png`.

    python3 art-source/placed-machines/redraw/hand_ir16b1.py [--review]

`--review` also renders `art-source/build/review/ir16b1-batch1.png`: the four at 8x beside the
c14 keg, then the keg, the player and the four at 3x and 1x on grass and on a wood floor.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_machines_tall as dt  # noqa: E402
import hand_keg_c14 as hk  # noqa: E402
import review_shadow as rs  # noqa: E402

px = dt.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16b1-batch1.png")

# The keg's honey wood and neutral iron, shared by the dye vat, the bee house box and the hoops.
HONEY = {
    "O": ("timber", 0),  # outline, the darkest value
    "2": ("amber", 1),   # form shadow, inner leg faces
    "3": ("amber", 2),   # shade, reflected light
    "m": ("amber", 3),   # mid shade
    "4": ("hair", 5),    # base honey
    "H": ("amber", 4),   # highlight clusters
    "k": ("stone", 1),   # darkest iron
    "a": ("stone", 2),   # iron, the hoop line
    "c": ("stone", 3),   # iron, the lit part of a hoop
}

# Cask: a dark, red wood, two steps below the keg (IR16b1 fixes).
CASK_KEY = {
    "O": ("timber", 0),
    "1": ("hair", 1),    # the darkest wood, the underside
    "2": ("amber", 0),   # form shadow, the recessed lid
    "3": ("hair", 2),    # shade, reflected light, seams in the mid zone
    "m": ("amber", 1),   # mid shade, seams in the lit zone
    "4": ("hair", 3),    # base
    "h": ("amber", 2),   # the smaller highlight pixel
    "H": ("hair", 4),    # highlight clusters, the lit chime
    "a": ("stone", 2),
    "c": ("stone", 3),
}

CASK = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    "...OOOOOOOOOO...",  # 4  the lid seen from above: 10, 12, then 14 wide
    "..O4HH44444m3O..",  # 5  the back chime, lit; highlight cluster one
    ".O422232232223O.",  # 6  the recessed lid, a dark disc, board seams at 6 and 9
    ".O4433233233m3O.",  # 7  the lid's front; the chime curves in at the corners
    ".O4444444m3223O.",  # 8  the front chime, lit
    "O444ccccaaaa223O",  # 9  hoop one: a flat 8 px middle, lit stone 3 on the left
    "O4ccm4443mm3aa3O",  # 10 steps 8, 2, 1 down to the outline; seams at 4, 8, 11
    "OcHHm4443mm322aO",  # 11 highlight cluster two on the upper left of the body
    "O4h4m4443mm3223O",  # 12 2 px form shadow and 1 px reflected light down the right
    "O444m4443mm3223O",  # 13
    "O444m4443mm3223O",  # 14
    "O444m4443mm3223O",  # 15
    "O444ccccaaaa223O",  # 16 hoop two
    "O4ccm4443mm3aa3O",  # 17
    "Oc44m4443mm322aO",  # 18
    "O444m4443mm3223O",  # 19
    "O444m4443mm3223O",  # 20
    "O444m4443mm3223O",  # 21
    "O444m4443mm3223O",  # 22
    "O444ccccaaaa223O",  # 23 hoop three
    "O4ccm4443mm3aa3O",  # 24
    "Oc44m4443mm322aO",  # 25
    "O444m4443mm3223O",  # 26
    "O4m4m44m3mm3223O",  # 27 the lower body a little darker
    "O4mmmmm3mm32223O",  # 28
    ".Omm3mm3m33223O.",  # 29 the bottom chime curving in
    ".O332322222211O.",  # 30 the underside, the darkest wood
    "..OOOOOOOOOOOO..",  # 31
]

DYE_KEY = dict(HONEY, **{
    "Z": ("root", 1),
    "X": ("root", 2),    # dye in shade, a drip on the shaded side
    "Q": ("root", 3),    # the dye, the stains
    "P": ("root", 4),    # the dye lit, ripples
    "L": ("root", 5),    # the glint
})

DYE_VAT = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    "................",  # 4
    "................",  # 5
    "................",  # 6
    "............OOO.",  # 7  the paddle's grip end
    "...........O4mO.",  # 8  the handle, lit on the left
    "..........O4mO..",  # 9
    ".........O4mO...",  # 10
    "..OOOOOOO4mOOO..",  # 11 the back rim's edge, the handle in front of it
    ".O444444O4Om33O.",  # 12 the back rim seen from above
    ".O4XXXXXmXXXXmO.",  # 13 the dye in shade under the back rim, the handle dipping in
    ".O4PLPQXQQQQQmO.",  # 14 the dye with a glint on the left
    ".O4HH44444mQ23O.",  # 15 the front rim, lit, a highlight cluster, one dye stain
    ".O44m4mm3m3X23O.",  # 16 the stain runs down; the form shadow carried down the right
    ".O44mccaaaa223O.",  # 17 hoop one: 6, 2, 1 down to the outline
    ".O4cc4mm3m3aa3O.",  # 18
    ".Oc4m4mm3m322aO.",  # 19
    "..Om3mm3m3223O..",  # 20 the tub narrows, in shade under the wider top
    "..O4m4mm3m223O..",  # 21 2 px form shadow and 1 px reflected light down the right
    "..O4m4mm3m223O..",  # 22
    "..O4m4mm3m223O..",  # 23
    "..O4mccaaaa23O..",  # 24 hoop two: 6, then 2 down at the sides
    "..Occ4mm3m2aaO..",  # 25
    "..O4m4mm3m223O..",  # 26
    "..Om4mm3m3223O..",  # 27
    "..O33m3233222O..",  # 28 the underside, darker
    "..OO42OOOO23OO..",  # 29 the bottom edge between two short legs
    "...O42O..O23O...",  # 30 lit outer faces, darker inner faces, open between
    "...OOOO..OOOO...",  # 31
]

WORM_KEY = {
    "O": ("timber", 0),
    "K": ("crop", 1),    # form shadow
    "N": ("crop", 2),    # shade, reflected light, seams in the mid zone
    "M": ("crop", 3),    # base green paint
    "E": ("crop", 4),    # lit paint, seams step to M
    "Y": ("crop", 5),    # highlight clusters
    "a": ("stone", 2),
    "c": ("stone", 3),
}

WORM_BIN = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    "................",  # 4
    "................",  # 5
    "................",  # 6
    "................",  # 7
    "......OOOO......",  # 8  an iron grip on the lid
    "......OcaO......",  # 9
    "...OOOOOOOOOO...",  # 10 the domed lid: 10, 12, then 14 wide
    "..OEYYEEEMMNNO..",  # 11 highlight cluster one
    ".OEEYEEMMMMNNMO.",  # 12
    ".OEEEEEEMMMNNMO.",  # 13 the lid's lip catching the light
    ".OMMNMMNNNNKKNO.",  # 14 the shadow under the lip
    "OOEEMEEMNMMKKNOO",  # 15 the side grips, cleats standing out 1 px
    "OEMEMEEMNMMKKNMO",  # 16 one seam in the lit half (col 4), one in the mid zone (col 8)
    "OMYYMEEMNMMKKNNO",  # 17 highlight cluster two, 2 by 2
    ".OYYMEEMNMMKKNO.",  # 18 2 px form shadow and 1 px reflected light down the right
    ".OEEMEEMNMMKKNO.",
    ".OEEMEEMNMMKKNO.",  # 20
    ".OEYEEEEEEEMMNO.",  # 21 the green rib: a lit row
    ".OYNNNNNNNNNNMO.",  # 22 over a shade line, the ends a row lower
    ".ONEMEEMNMMKKKO.",  # 23
    ".OEEMEEMNMMKKNO.",  # 24
    ".OEEMEEMNMMKKNO.",
    ".OEEMEEMNMMKKNO.",  # 26
    ".OEEMEEMNMMKKNO.",  # 27
    ".OEEMEEMNMMKKNO.",  # 28
    ".ONMNNNNNKKKKNO.",  # 29 the underside, darker
    ".OOENOOOOOOKNOO.",  # 30 two low feet, lit outer and darker inner faces
    "..OOOO....OOOO..",  # 31
]

BEE_KEY = dict(HONEY, **{
    "Y": ("thatch", 7),  # highlight cluster on the thatch
    "T": ("thatch", 6),  # lit slope
    "t": ("thatch", 5),  # shaded slope, strands on the lit slope
    "u": ("thatch", 4),  # strands on the shaded slope, the eave fringe
    "v": ("thatch", 3),  # the deepest straw
})

BEE_HOUSE = [
    "................",  # 0
    ".......OO.......",  # 1  the thatched peak
    "......OTtO......",  # 2
    ".....OTYtuO.....",  # 3  lit slope left, shaded slope right; highlight cluster one
    "....OTYYtvuO....",  # 4  strands as single darker pixels running down each slope
    "...OTTtTttvuO...",  # 5
    "..OTTtTTtttvuO..",  # 6
    ".OTTtTTttuttvuO.",  # 7
    "OTtTTtTTttuttvuO",  # 8  the eave, 16 wide
    "OutuututuvuuvuvO",  # 9  the ragged straw ends, lit left, shaded right
    ".Omummmummmu32O.",  # 10 the box in the eave's shadow, a few straws hanging
    ".O4HH44444mmm3O.",  # 11 highlight cluster two
    ".O4H4mmm44mmm3O.",  # 12 the upper box handhold, a dash over a lit row
    ".O444HHH44mmm3O.",  # 13
    ".O44444444mmm3O.",  # 14
    ".Ommmmmmmm3332O.",  # 15 the seam between two boxes, a faint shade step
    ".OHHHHHHH4mmm3O.",  # 16 the lower box's lit top edge
    ".O444mmm44mmm3O.",  # 17
    ".O444HHH44mmm3O.",  # 18 the lower box handhold
    ".O4444OOOO4mm3O.",  # 19 the entrance slot
    ".O44HHHHHHHmm3O.",  # 20 the landing board
    ".O44mmmmmmmmm3O.",  # 21 its shadow
    ".Om33333333222O.",  # 22 the underside, darker
    ".OO42OOOOOO23OO.",  # 23 the bottom edge between the legs
    "..O42O....O23O..",  # 24 two legs, lit outer and darker inner faces
    "..O42O....O23O..",  # 25
    "..O42O....O23O..",  # 26
    "..O42O....O23O..",  # 27
    "..O42O....O23O..",  # 28
    "..O42O....O23O..",  # 29
    "..O42O....O23O..",  # 30
    "..OOOO....OOOO..",  # 31
]

MACHINES = {
    "machine-cask": (CASK, CASK_KEY),
    "machine-dye-vat": (DYE_VAT, DYE_KEY),
    "machine-worm-bin": (WORM_BIN, WORM_KEY),
    "machine-bee-house": (BEE_HOUSE, BEE_KEY),
}


def build(grid, key):
    a = np.zeros((dt.H, dt.W), np.uint8)
    assert len(grid) == dt.H, len(grid)
    for y, row in enumerate(grid):
        assert len(row) == dt.W, (y, len(row), row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = dt.I(*key[ch])
    return a


def scene(items, pal, k, bg, tint):
    """The keg, the player, then the four at scale k, all feet on one ground row, each on the
    game's ground shadow (`tint` grass or dirt, review_shadow.py)."""
    ims = [hk.big(items[0], k, pal), hk.player().resize((16 * k, 36 * k), Image.NEAREST)]
    ims += [hk.big(a, k, pal) for a in items[1:]]
    gap = 4 * k
    out = Image.new("RGBA", (16 * k * len(ims) + gap * (len(ims) + 1), 40 * k), bg)
    ground = out.height - 2 * k
    x = gap
    for i, im in enumerate(ims):
        size = rs.figure_size() if i == 1 else rs.prop_size(16)
        rs.under(out, x + 8 * k, ground, size, tint, k)
        out.alpha_composite(im, (x, ground - im.height))
        x += 16 * k + gap
    return out


def review(built):
    pal = px.variant_palette("home")
    keg = np.array(Image.open(hk.PNG))
    items = [keg] + list(built.values())
    grass, floor, light = (120, 140, 70, 255), (110, 80, 55, 255), (224, 218, 200, 255)
    pad = 16
    strip = Image.new("RGBA", (len(items) * (16 * 8 + pad) + pad, 32 * 8 + 2 * pad), light)
    for i, a in enumerate(items):
        strip.alpha_composite(hk.big(a, 8, pal), (pad + i * (16 * 8 + pad), pad))
    rows = [[strip],
            [scene(items, pal, 3, grass, "grass"), scene(items, pal, 3, floor, "dirt")],
            [scene(items, pal, 1, grass, "grass"), scene(items, pal, 1, floor, "dirt")]]
    w = max(sum(p.width + pad for p in r) + pad for r in rows)
    h = sum(max(p.height for p in r) + pad for r in rows) + pad
    out = Image.new("RGBA", (w, h), (60, 60, 60, 255))
    y = pad
    for r in rows:
        x = pad
        for p in r:
            out.alpha_composite(p, (x, y))
            x += p.width + pad
        y += max(p.height for p in r) + pad
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)


def main():
    built = {n: build(g, k) for n, (g, k) in MACHINES.items()}
    for n, a in built.items():
        px.write_indexed(a, os.path.join(dt.OUT, n + ".png"))
    dt.paste(built)
    print("wrote and pasted", ", ".join(built))
    if "--review" in sys.argv:
        review(built)
        print("review", REVIEW)
        for n, a in built.items():
            print(n, hk.bbox_bands(a))


if __name__ == "__main__":
    main()

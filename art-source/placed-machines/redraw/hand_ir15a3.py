"""IR15a3 hand fix (note 115): the bee house and the oil maker cleared and redrawn whole, pixel by
pixel, as named (ramp, step) values at named (x, y) cells. It writes
art-source/placed-machines/<name>.png in place, pastes all 25 cells into
art/placed/placed-machines.png (index 0 transparent) and renders a review (the two cells at 6x,
then all 25 in one row at 3x on the farm green) to art-source/build/review/ir15a3-machines.png.
Run once: the PNGs stay the source (draw_machines.py is FROZEN).

    python3 art-source/placed-machines/redraw/hand_ir15a3.py
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_machines as dm  # noqa: E402

px, I = dm.px, dm.I
REVIEW = os.path.join(dm.ROOT, "art-source", "build", "review", "ir15a3-machines.png")
GRASS = (120, 140, 70, 255)


def row(y, x0, x1):
    return [(x, y) for x in range(x0, x1 + 1)]


def col(x, y0, y1):
    return [(x, y) for y in range(y0, y1 + 1)]


def bee_house():
    """A wide low red gable roof (14 by 5, lit left slope) over a pale hive box (12 by 7) with one
    board line, one dark entry slit over a light landing board, two short legs, a bee to the right."""
    return [
        # roof, rows 2 to 6; eave row 6 spans x 1 to 14, one px past the body each side
        (("fruit", 0), [(6, 2), (9, 2), (4, 3), (11, 3), (3, 4), (12, 4), (2, 5), (13, 5),
                        (1, 6), (14, 6)]),
        (("fruit", 4), [(7, 2), (5, 3), (4, 4), (3, 5)]),
        (("fruit", 3), row(3, 6, 7) + row(4, 5, 7) + row(5, 4, 7)),
        (("fruit", 2), [(8, 2)] + row(3, 8, 10) + row(4, 8, 11) + row(5, 8, 12)),
        (("fruit", 1), row(6, 2, 13)),
        # hive body x 2 to 13, rows 7 to 13
        (("siding", 2), col(2, 7, 13) + col(13, 7, 13) + row(13, 3, 12)),
        (("siding", 3), row(7, 3, 12) + row(9, 3, 11)),
        (("siding", 5), row(8, 3, 11) + row(10, 3, 11) + row(11, 3, 5) + row(11, 10, 11) +
         row(12, 3, 4) + row(12, 11, 11)),
        (("siding", 4), col(12, 8, 12)),
        # the one entry slit, 4 by 1, low on the front, a light landing board under it
        (("siding", 0), row(11, 6, 9)),
        (("siding", 6), row(12, 5, 10)),
        # two short legs
        (("post", 2), [(4, 14), (4, 15), (10, 14), (10, 15)]),
        (("post", 1), [(5, 14), (5, 15), (11, 14), (11, 15)]),
        # one bee off to the right of the roof
        (("gold", 4), [(14, 3)]), (("silver", 0), [(15, 3)]),
    ]


def oil_maker():
    """A squat round millstone seen from above (lit top left, dark centre hole) on a low wooden
    base, one bright gold drip from the base's front edge into a small cream cup at bottom right."""
    a = np.zeros((16, 16), np.uint8)
    cx, cy, rx, ry, depth = 5.5, 6.0, 5.6, 3.6, 2
    top = {(x, y) for x in range(16) for y in range(16)
           if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1}
    side = {(x, y) for x in range(16) for y in range(16)
            if ((x - cx) / rx) ** 2 + ((y - cy - depth) / ry) ** 2 <= 1} - top
    stone = top | side
    for x, y in top:
        d = (x - cx) + (y - cy) * 1.4  # lit from the top left
        a[y, x] = I("stone", 4 if d < -3 else 3 if d < 2 else 2)
    for x, y in side:
        a[y, x] = I("stone", 2 if x < cx - 1 else 1)
    for x, y in stone:  # outline where the stone meets empty
        if any((x + dx, y + dy) not in stone for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            a[y, x] = I("stone", 0)
    fixes = [
        # the dark centre hole with a lit lower lip
        (("stone", 0), [(5, 6), (6, 6)]),
        (("stone", 4), [(5, 7), (6, 7)]),
        # low wooden base x 0 to 11, rows 12 to 15
        (("siding", 1), col(0, 12, 15) + col(11, 12, 15) + row(15, 1, 10)),
        (("siding", 5), row(12, 1, 10)),
        (("siding", 4), row(13, 1, 10)),
        (("siding", 3), row(14, 1, 10)),
        # the gold drip from the base's front right corner down into the cup
        (("gold", 4), [(12, 11), (13, 11), (13, 12)]),
        (("gold", 2), [(11, 11)]),
        # the small cream cup at the bottom right, oil showing at its rim
        (("cream", 0), [(12, 13), (15, 13), (12, 14), (15, 14), (13, 15), (14, 15)]),
        (("gold", 3), [(13, 13), (14, 13)]),
        (("cream", 4), [(13, 14)]), (("cream", 3), [(14, 14)]),
    ]
    return a, fixes


def apply(a, fixes):
    for c, pts in fixes:
        for x, y in pts:
            a[y, x] = I(*c)
    return a


def review(names):
    import json
    with open(dm.SHEET_JSON) as f:
        order = json.load(f)["names"]
    sheet = Image.open(dm.SHEET).convert("RGBA")
    cols = sheet.size[0] // 16
    cell = {n: sheet.crop(((k % cols) * 16, (k // cols) * 16, (k % cols) * 16 + 16,
                           (k // cols) * 16 + 16)) for k, n in enumerate(order)}
    n = len(order)
    im = Image.new("RGBA", (max(6 + n * 52, 6 + 2 * 102), 6 + 102 + 52 + 6), GRASS)
    for i, name in enumerate(names):
        im.alpha_composite(cell[name].resize((96, 96), Image.NEAREST), (6 + i * 102, 6))
    for k, name in enumerate(order):
        im.alpha_composite(cell[name].resize((48, 48), Image.NEAREST), (6 + k * 52, 6 + 102))
    im.save(REVIEW)
    print("review", REVIEW)


def main():
    out = {}
    out["machine-bee-house"] = apply(np.zeros((16, 16), np.uint8), bee_house())
    out["machine-oil-maker"] = apply(*oil_maker())
    for name, a in out.items():
        px.write_indexed(a, os.path.join(dm.OUT, name + ".png"))
    built = {n: np.array(px.read_indexed(os.path.join(dm.OUT, n + ".png")), np.uint8) for n in dm.DRAW}
    dm.paste(built)
    print("redrew", len(out), "machines; pasted all", len(built), "into placed-machines.png")
    review(list(out))


if __name__ == "__main__":
    sys.exit("record only: since IR15b1 the 17 machines live in placed-machines-tall.png and "
             "placed-machines.png holds 8 cells; this script would break both")
    main()

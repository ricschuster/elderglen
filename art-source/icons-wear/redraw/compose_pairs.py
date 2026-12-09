"""IR13b: compose the 91 forged ring pair cells of `art/items/items-wear.png` from the passed single
ring PNGs (note 115). Safe to rerun; only the 91 pair cells (names with a `+`) are rewritten.

For a pair `icon-forge-A+B`: the pair band (`PAIR_BAND`) in A's metal left of the seam and B's right
of it; A's identity in box A, B's identity in box B. An identity is read from the single PNG
`art-source/icons-wear/icon-forge-<id>.png`: crop the setting box (x 4 to 10, y 1 to 7) and keep only
the pixels that differ from `ring_band(metal)` at the same place. Nothing is redrawn, and each
identity is clipped to its own 7 by 7 box.

Also writes the review image `art-source/build/review/ir13b-pairs-3x.png` (all 91 at 3x in 13
columns on the slot colour, a 1x strip of all 91 under it).

    python3 art-source/icons-wear/redraw/compose_pairs.py [--no-sheet]
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw_wear as dw  # noqa: E402

px = dw.px
SLOT = (232, 200, 150, 255)
BX, BY, BW = dw.BOX[0], dw.BOX[1], 7
REVIEW = os.path.join(dw.ROOT, "art-source", "build", "review")


def identities(pal):
    """id -> (metal, 7x7 RGBA identity, 7x7 bool mask of identity pixels)."""
    out = {}
    for n, (m, _rows, _legend) in dw.GEMS.items():
        single = np.array(Image.open(os.path.join(dw.OUT, n + ".png")).convert("RGBA"))
        band = px.to_rgba(dw.ring_band(m), pal)
        s = single[BY:BY + BW, BX:BX + BW]
        mask = (s != band[BY:BY + BW, BX:BX + BW]).any(axis=2)
        out[n] = (m, s, mask)
    return out


def compose(a, b, ids, pal):
    ma, sa, ka = ids[a]
    mb, sb, kb = ids[b]
    cell = px.to_rgba(dw.ring_band(ma, dw.PAIR_BAND, right=mb), pal)
    for (bx, by), s, k in ((dw.PAIR_BOXES[0], sa, ka), (dw.PAIR_BOXES[1], sb, kb)):
        region = cell[by:by + BW, bx:bx + BW]
        region[k] = s[k]
    return cell


def main():
    pal = px.variant_palette("home")
    with open(dw.SHEET_JSON) as f:
        names = json.load(f)["names"]
    ids = identities(pal)
    sheet = np.array(Image.open(dw.SHEET).convert("RGBA"))
    cols = sheet.shape[1] // 16
    cells = []
    for k, n in enumerate(names):
        if "+" not in n:
            continue
        a, b = n.split("+")
        cell = compose(a, "icon-forge-" + b if not b.startswith("icon-") else b, ids, pal)
        cells.append(cell)
        x, y = (k % cols) * 16, (k // cols) * 16
        sheet[y:y + 16, x:x + 16] = cell
    if "--no-sheet" not in sys.argv:
        Image.fromarray(sheet, "RGBA").save(dw.SHEET, optimize=False)
    # review image
    m, per = len(cells), 13
    rows = (m + per - 1) // per
    W = per * 52 + 6
    top = rows * 52 + 8
    im = Image.new("RGBA", (W, top + 2 * 20 + 6), SLOT)
    for k, c in enumerate(cells):
        img = Image.fromarray(c, "RGBA")
        im.alpha_composite(img.resize((48, 48), Image.NEAREST), (6 + (k % per) * 52, 6 + (k // per) * 52))
        im.alpha_composite(img, (6 + (k % 40) * 17, top + 2 + (k // 40) * 20))
    os.makedirs(REVIEW, exist_ok=True)
    path = os.path.join(REVIEW, "ir13b-pairs-3x.png")
    im.save(path)
    print("composed", m, "pairs; review", path)


if __name__ == "__main__":
    main()

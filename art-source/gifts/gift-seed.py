"""gift-seed: the heart gifts' pictures (note 143, "Art still wanted by the story build").

Writes art-source/gifts/furniture-<person>-token.png (the keepsakes, both the placed piece and
the item icon) and icon-<person>-ribbon.png (the ribbons' icons), indexed on the shared palette,
and puts them into the game's sheets: the token cells of art/placed/placed-furniture.png and the
sheet art/items/items-ribbons. All on the `home` palette.
Run from the repo root:
    python3 art-source/gifts/gift-seed.py          # write the first drafts, then the sheets
    python3 art-source/gifts/gift-hand.py          # the hand pass (always after the seed)
    python3 art-source/gifts/gift-seed.py --sheets # only the sheets, from the source PNGs
"""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gift_common import picture, px  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FURNITURE = os.path.join(ROOT, "art", "placed", "placed-furniture")
RIBBONS = os.path.join(ROOT, "art", "items", "items-ribbons")


def seeds():
    from keepsakes_a import PICS as a
    from keepsakes_b import PICS as b
    from ribbons import PICS as r
    for who, (mats, rows) in {**a, **b}.items():
        yield f"furniture-{who}-token", picture(mats, rows)
    for who, (mats, rows) in r.items():
        yield f"icon-{who}-ribbon", picture(mats, rows)


def sheets():
    pal = px.variant_palette("home")

    def rgba(path):
        return px.to_rgba(px.read_indexed(path), pal)

    with open(FURNITURE + ".json") as f:
        names = json.load(f)["names"]
    sheet = np.array(Image.open(FURNITURE + ".png").convert("RGBA"))
    cols = sheet.shape[1] // 16
    for path in sorted(glob.glob(os.path.join(HERE, "furniture-*.png"))):
        n = names.index(os.path.basename(path)[:-4])
        x, y = (n % cols) * 16, (n // cols) * 16
        sheet[y:y + 16, x:x + 16] = rgba(path)
    Image.fromarray(sheet, "RGBA").save(FURNITURE + ".png")

    paths = sorted(glob.glob(os.path.join(HERE, "icon-*.png")))
    keys = [os.path.basename(p)[:-4] for p in paths]
    if not paths:
        return
    out = np.zeros((((len(keys) + 15) // 16) * 16, 16 * 16, 4), np.uint8)
    for n, p in enumerate(paths):
        x, y = (n % 16) * 16, (n // 16) * 16
        out[y:y + 16, x:x + 16] = rgba(p)
    Image.fromarray(out, "RGBA").save(RIBBONS + ".png")
    with open(RIBBONS + ".json", "w") as f:
        # As Prettier formats it, so a rerun leaves the file unchanged.
        text = json.dumps({"names": keys}, indent=2)
        f.write('{\n  "cell": [16, 16],' + text[1:] + "\n")


if __name__ == "__main__":
    if "--sheets" not in sys.argv:
        for name, a in seeds():
            px.write_indexed(a, os.path.join(HERE, name + ".png"))
    sheets()

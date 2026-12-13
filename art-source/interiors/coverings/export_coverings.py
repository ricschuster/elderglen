"""I2d1: pack the coverings into game sheets on the `home` palette (RGBA).

    art/interiors/interior-wallpaper-16x48.png/.json   ten face strips, keys `int-<decor id>`
    art/interiors/interior-floor-48x48.png/.json       ten floor blocks, keys `int-<decor id>`

    python3 art-source/interiors/coverings/export_coverings.py
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import seed_coverings as seed  # noqa: E402
from seed_coverings import px  # noqa: E402

OUT = os.path.join(ROOT, "art", "interiors")


def write(name, pics, cw, ch, pal):
    sheet = np.zeros((ch, cw * len(pics)), np.uint8)
    for i, a in enumerate(pics.values()):
        sheet[:, i * cw:(i + 1) * cw] = a
    Image.fromarray(px.to_rgba(sheet, pal), "RGBA").save(os.path.join(OUT, name + ".png"))
    names = ",\n".join("    " + json.dumps("int-" + k) for k in pics)
    with open(os.path.join(OUT, name + ".json"), "w") as f:
        f.write('{\n  "cell": [%d, %d],\n  "names": [\n%s\n  ]\n}\n' % (cw, ch, names))
    print(f"wrote art/interiors/{name}.png: {len(pics)} cells")


def main():
    pal = px.variant_palette("home")
    tiles = seed.load()
    # a wallpaper is drawn 48 rows by 16 columns: the strip's own shape
    write("interior-wallpaper-16x48", {n: a for n, a in tiles.items() if n.startswith("wallpaper-")}, 16, 48, pal)
    write("interior-floor-48x48", {n: a for n, a in tiles.items() if n.startswith("floor-")}, 48, 48, pal)


if __name__ == "__main__":
    main()

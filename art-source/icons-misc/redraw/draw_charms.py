"""The three charm icons (note 156): Beach, Mountain and Home charm, each a small pendant (a
cockleshell, a snow tipped peak, a red roofed house) on the same loop of cord.

The PNGs art-source/icons-misc/icon-good-<id>.png are the source (drafted as role maps, then a
hand pass on shapes with px). This script draws nothing: it pastes the three into their cells of
art/items/items-misc.png, so run it after editing one.

    python3 art-source/icons-misc/redraw/draw_charms.py
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

SHEET = os.path.join(ROOT, "art", "items", "items-misc.png")
NAMES = ["icon-good-warp-totem-beach", "icon-good-mountain-charm", "icon-good-home-charm"]

if __name__ == "__main__":
    with open(SHEET[:-4] + ".json") as f:
        names = json.load(f)["names"]
    sheet = np.array(Image.open(SHEET).convert("RGBA"))
    cols = sheet.shape[1] // 16
    for n in NAMES:
        k = names.index(n)
        x, y = (k % cols) * 16, (k // cols) * 16
        src = Image.open(os.path.join(os.path.dirname(HERE), f"{n}.png")).convert("RGBA")
        sheet[y:y + 16, x:x + 16] = np.array(src)
    Image.fromarray(sheet, "RGBA").save(SHEET, optimize=False)
    print("pasted", ", ".join(NAMES))

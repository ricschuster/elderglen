"""I1e (note 133): pack the human cottage set into game sheets.

Reads the hand drawn PNGs of `art-source/interiors/human/` (`seed.load()`) and writes, on the
`home` palette variant as RGBA, 16 cells to a row:

    art/interiors/interior-human-16x16.png/.json   the shell pieces, cut to 16 by 16 cells
    art/interiors/interior-human-16x32.png/.json   the fixtures (counter, sink, larder, weather-glass, stove, fridge, divorce-chest)
    art/interiors/interior-human-32x32.png/.json   the 2 by 2 nursery pieces (crib, child-bed)

Keys are `int-human-<piece>`; the cellar's stone set (`stone/seed_stone.py`) is `interior-stone-16x16`, keys
`int-stone-<piece>`. A face strip (16 by 48) gives `int-human-face-<kind>-<row>` for
rows 0 (top) to 2; a flag block (48 by 48) gives `int-human-flag-<block>-<i>`, i = row * 3 +
column. `int-human-rim` is a swatch: column c (0 to 5) is the colour of rim class c (the lip,
the inner bevel, the bevel, the lit edge, the outline, void), for cells the rule draws that no
named piece covers (`src/core/interior-shell.ts`).

    python3 art-source/interiors/export.py
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "human"))
import seed  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "stone"))
import seed_stone  # noqa: E402
from seed import px, TS  # noqa: E402

OUT = os.path.join(ROOT, "art", "interiors")
COLS = 16
PREFIX = "int-human-"
TALL = ["counter", "sink", "larder", "weather-glass", "stove", "fridge", "divorce-chest"]
WIDE = ["crib", "child-bed"]  # 32 by 32: the 2 by 2 nursery pieces (I2c)


def cells(tiles, rows=None, rim_ids=None):
    """Name to 16 by 16 index array, every piece of the set cut to cells."""
    out = {}
    for row in rows or seed.SHEET_ROWS:
        for n in row:
            if n in TALL or n in WIDE:
                continue
            a = tiles[n]
            if n.startswith("face-"):
                for r in range(3):
                    out[f"{n}-{r}"] = a[r * TS:(r + 1) * TS]
            elif n.startswith("flag-"):
                for i in range(9):
                    r, c = divmod(i, 3)
                    out[f"{n}-{i}"] = a[r * TS:(r + 1) * TS, c * TS:(c + 1) * TS]
            else:
                out[n] = a
    rim = np.zeros((TS, TS), np.uint8)
    for c, i in enumerate(rim_ids or [seed.C(0), seed.C(1), seed.C(2), seed.C(3), seed.O, seed.VOID]):
        rim[:, c] = i
    out["rim"] = rim
    return out


def write(name, pics, cw, ch, pal, prefix=PREFIX):
    n = len(pics)
    cols = min(COLS, n)
    rows = (n + cols - 1) // cols
    sheet = np.zeros((rows * ch, cols * cw), np.uint8)
    for i, a in enumerate(pics.values()):
        r, c = divmod(i, cols)
        sheet[r * ch:r * ch + a.shape[0], c * cw:c * cw + a.shape[1]] = a
    Image.fromarray(px.to_rgba(sheet, pal), "RGBA").save(os.path.join(OUT, name + ".png"))
    names = ",\n".join("    " + json.dumps(prefix + k) for k in pics)
    with open(os.path.join(OUT, name + ".json"), "w") as f:
        f.write('{\n  "cell": [%d, %d],\n  "names": [\n%s\n  ]\n}\n' % (cw, ch, names))
    print(f"wrote art/interiors/{name}.png: {n} cells")


def main():
    os.makedirs(OUT, exist_ok=True)
    pal = px.variant_palette("home")
    tiles = seed.load()
    write("interior-human-16x16", cells(tiles), TS, TS, pal)
    write("interior-human-16x32", {n: tiles[n] for n in TALL}, TS, 2 * TS, pal)
    write("interior-human-32x32", {n: tiles[n] for n in WIDE}, 2 * TS, 2 * TS, pal)
    # the cellar's stone set (I2e): the same pieces in its own frozen PNGs
    stone = seed_stone.load()
    write("interior-stone-16x16", cells(stone, seed_stone.ROWS, seed_stone.RIM), TS, TS, pal,
          "int-stone-")


if __name__ == "__main__":
    main()

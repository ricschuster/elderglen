"""I2a review: the farm house at tier 2 with every renovation and the spouse on, cropped to the
stair areas, at 3x. Writes `art-source/build/review/i2a-house-t2-stairs.png`.

    python3 art-source/interiors/review_house_t2.py

The picks come from the game's own picker (`src/core/interior-shell.ts`, dumped by
`dump-shell.ts` through rolldown), the pictures from `art/interiors/interior-human-16x16`.
Furniture, wallpaper and flooring are not drawn: this shows the shell and the stairs.
"""
import json
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "art-source", "build", "review", "i2a-house-t2-stairs.png")
TS, Z = 16, 3
# Crops in tiles (x0, y0, x1, y1 exclusive): stairs A, B and C with the rooms around them,
# the attic stair, the southern stair, the corner stair.
CROPS = [(29, 21, 56, 32), (24, 9, 33, 18), (44, 35, 53, 45), (56, 22, 66, 31)]
VOID_CLASS = 5


def dump():
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "dump.cjs")
        subprocess.run(["npx", "rolldown", os.path.join(HERE, "dump-shell.ts"), "-f", "cjs",
                        "-o", js], cwd=ROOT, check=True, capture_output=True)
        out = subprocess.run(["node", js], cwd=ROOT, check=True, capture_output=True, text=True)
    return json.loads(out.stdout)


def main():
    data = dump()
    sheet = Image.open(os.path.join(ROOT, "art", "interiors", "interior-human-16x16.png")).convert("RGBA")
    names = json.load(open(os.path.join(ROOT, "art", "interiors", "interior-human-16x16.json")))
    cols = sheet.width // TS
    pos = {n: divmod(i, cols) for i, n in enumerate(names["names"])}

    def tile(name):
        r, c = pos["int-human-" + name]
        return sheet.crop((c * TS, r * TS, (c + 1) * TS, (r + 1) * TS))

    r0, c0 = pos["int-human-rim"]
    rimpx = [sheet.getpixel((c0 * TS + i, r0 * TS)) for i in range(6)]
    panels = []
    for x0, y0, x1, y1 in CROPS:
        img = Image.new("RGBA", ((x1 - x0) * TS, (y1 - y0) * TS), rimpx[VOID_CLASS])
        for y in range(y0, y1):
            for x in range(x0, x1):
                a = data["cells"].get(f"{x},{y}")
                if not a:
                    continue
                cell = tile(a["base"]).copy()
                px = cell.load()
                if a["rule"]:
                    for i, v in enumerate(a["rule"]):
                        if v != 255:
                            px[i % TS, i // TS] = rimpx[v]
                for o in a["overlays"]:
                    if "int-human-" + o not in pos:
                        continue  # the game skips an overlay the sheet lacks
                    cell.alpha_composite(tile(o))
                if a["shade"]:
                    sh = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
                    sp = sh.load()
                    c = rimpx[VOID_CLASS]
                    for i, v in enumerate(a["shade"]):
                        if v:
                            sp[i % TS, i // TS] = (c[0], c[1], c[2], 77)
                    cell.alpha_composite(sh)
                img.alpha_composite(cell, ((x - x0) * TS, (y - y0) * TS))
        panels.append(img.resize((img.width * Z, img.height * Z), Image.NEAREST))
    gap = 12
    w = max(p.width for p in panels)
    h = sum(p.height for p in panels) + gap * (len(panels) - 1)
    out = Image.new("RGBA", (w, h), (24, 20, 18, 255))
    y = 0
    for p in panels:
        out.alpha_composite(p, (0, y))
        y += p.height + gap
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print("wrote", OUT, out.size)


if __name__ == "__main__":
    main()

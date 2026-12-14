"""H1 (note 136): the eight Brimmer maps' home rooms with the household furniture, as the game composes them.

    python3 art-source/interiors/brimmer/review_h1.py

Uses review_v2's drawing of the rooms picker's picks (`dump-rooms.ts`, once per map) at 2x, cropped to the
home rooms (shop, workshop and tap rooms cut away); fixture cells with no art stay grey. A human and a Brimmer
stand on the ground shadow in the general store's living room. Writes `art-source/build/review/h1-household.png`.
"""
import importlib.util
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402
import review_shadow as rs  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "review", "h1-household.png")
MAPS = ["general-store", "smithy", "hatter", "inn", "sawmill", "burrow-gardener", "burrow-retired", "burrow-young"]
SHOPLIKE = {"shop", "shop bay", "smithy shop", "forge", "hat shop", "tap room", "workshop"}
TS, Z = 16, 2


def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    v3a = mod("rv3a", os.path.join(HERE, "review_v3a.py"))
    v2 = v3a.load_v2()
    v3a.MAPS = MAPS
    pics = v2.pictures()
    plans = json.load(open(os.path.join(ROOT, "src", "content", "interior-rooms.json")))["maps"]
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-curls-short-front"])
    tiles = []
    for m, data in v3a.dumps().items():
        im = v2.game(data, pics)
        homes = [r["rect"] for r in plans[m]["rooms"] if r["name"] not in SHOPLIKE]
        x0 = max(0, min(r[0] for r in homes) - 1)
        y0 = max(0, min(r[1] for r in homes) - 3)
        x1 = min(data["width"], max(r[2] for r in homes) + 2)
        y1 = min(data["height"], max(r[3] for r in homes) + 2)
        if m == "general-store":  # a human and a Brimmer on the ground shadow, living room floor
            for who, tx in ((human, 16), (brim, 17)):
                ground = 13 * TS - 2
                rs.under(im, tx * TS + TS / 2, ground, rs.figure_size(), "dirt", 1)
                im.alpha_composite(who, (int(tx * TS + TS / 2 - who.width / 2), ground - who.height))
        tiles.append((m, im.crop((x0 * TS, y0 * TS, x1 * TS, y1 * TS))))
    pad, lab, maxw = 14, 14, 2300
    x, y, rowh, put = pad, pad, 0, []
    for m, im in tiles:
        w, h = im.width * Z, im.height * Z
        if x + w + pad > maxw:
            x, y, rowh = pad, y + rowh + lab + pad, 0
        put.append((m, im, x, y))
        x += w + pad
        rowh = max(rowh, h)
    out = Image.new("RGBA", (maxw, y + rowh + lab + pad), (50, 46, 44, 255))
    d = ImageDraw.Draw(out)
    for m, im, px, py in put:
        d.text((px, py), m + " (grey: pieces the core set lacks)", fill=(235, 225, 205, 255))
        out.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (px, py + lab))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")


if __name__ == "__main__":
    main()

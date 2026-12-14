"""H2 (note 136): the eight Brimmer maps' home rooms with the household seed pieces, as the game composes them.

    python3 art-source/interiors/brimmer/review_h2.py

Uses review_v2's drawing of the rooms picker's picks (`dump-rooms.ts`, once per map) at 2x, cropped to the
home rooms (shop, workshop and tap rooms cut away); fixture cells with no art would stay grey (none should). Below: every new piece at 4x on the floor
with the game ground shadow, a human and a Brimmer beside for size. Writes `art-source/build/review/h2-seed.png`.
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

OUT = os.path.join(ROOT, "art-source", "build", "review", "h2-seed.png")
MAPS = ["general-store", "smithy", "hatter", "inn", "sawmill", "burrow-gardener", "burrow-retired", "burrow-young"]
SHOPLIKE = {"shop", "shop bay", "smithy shop", "forge", "hat shop", "tap room", "workshop"}
TS, Z = 16, 2


def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def strip(top, human, brim):
    """Every new piece at 4x on the room floor (earth tile colour) with ground shadows, a person each end."""
    hh = mod("hh", os.path.join(HERE, "seed_household.py"))
    from PIL import Image as I2
    pieces = [(n, I2.open(os.path.join(HERE, n + ".png")).convert("RGBA")) for n in hh.NAMES]
    Zs = 4
    w = top.width
    floor = (176, 118, 98, 255)
    rh = 48 * Zs + 30
    items = [(None, who) for who in (human, brim)] + pieces
    rows, cur, cw = [], [], 20
    for it in items:
        iw = it[1].width * Zs + 16
        if cw + iw > w - 20:
            rows.append(cur)
            cur, cw = [], 20
        cur.append(it)
        cw += iw
    rows.append(cur)
    h = rh * len(rows)
    band = Image.new("RGBA", (w, h), floor)
    for r, row in enumerate(rows):
        x, gy = 20, r * rh + 48 * Zs + 14
        for n, im in row:
            size = rs.figure_size() if n is None else rs.prop_size(im.width)
            rs.under(band, x + im.width * Zs / 2, gy, tuple(v * Zs for v in size), "dirt", 1)
            band.alpha_composite(im.resize((im.width * Zs, im.height * Zs), Image.NEAREST),
                                 (x, gy - im.height * Zs))
            x += im.width * Zs + 16
    out = Image.new("RGBA", (w, top.height + h), (50, 46, 44, 255))
    out.alpha_composite(top, (0, 0))
    out.alpha_composite(band, (0, top.height))
    return out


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
        d.text((px, py), m + " ", fill=(235, 225, 205, 255))
        out.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (px, py + lab))
    out = strip(out, human, brim)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")


if __name__ == "__main__":
    main()

"""N1a (note 142): the fisher's hut and loft as the game composes them, beside the young adults' burrow.

    python3 art-source/interiors/brimmer/review_n1a.py

Row 1: hut, loft and the approved burrow at 3x, a human and a Brimmer standing in each on the game's ground
shadow (built-ins are painted into the map in game and cast none). Row 2: each new piece at 6x with its name.
Writes `art-source/build/review/n1a-fisher.png` and prints any fixture cell left with no art.
"""
import importlib.util
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "art-source", "build", "review", "n1a-fisher.png")


def mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402

rs = mod("rs", os.path.join(ROOT, "art-source", "placed-machines", "redraw", "review_shadow.py"))
w2 = mod("rw2", os.path.join(HERE, "review_w2.py"))
fisher = mod("sf", os.path.join(HERE, "seed_fisher.py"))
TS, Z, PZ = 16, 3, 6
# (map, label, crop in tiles or None, where the human and the Brimmer stand as (tile x, foot row))
ROOMS = [("fisher-hut", "fisher's hut", None, ((6, 6), (8, 5))),
         ("fisher-loft", "fisher's loft", None, ((3, 7), (6, 6))),
         ("burrow-young", "approved: young adults' burrow", (0, 0, 18, 11), ((10, 7), (13, 8)))]


def main():
    v3a = mod("rv3a", os.path.join(HERE, "review_v3a.py"))
    v2 = v3a.load_v2()
    pics = v2.pictures()
    v3a.MAPS = [r[0] for r in ROOMS]
    data = v3a.dumps()
    people = [kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-short-front"]),
              kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                       "hair-curls-short-front"])]
    rooms = []
    for m, label, crop, spots in ROOMS:
        print(m, "uncovered fixture cells:", w2.uncovered(data[m], pics) or "none")
        im = v2.game(data[m], pics)
        for who, (tx, row) in zip(people, spots):
            cx, ground = tx * TS + TS // 2, (row + 1) * TS - 2
            rs.under(im, cx, ground, rs.figure_size(), "dirt", 1)
            im.alpha_composite(who, (cx - who.width // 2, ground - who.height))
        if crop:
            im = im.crop(tuple(v * TS for v in crop))
        rooms.append((label, im.resize((im.width * Z, im.height * Z), Image.NEAREST)))
    new = [(n, pics["int-brimmer-" + n]) for n in fisher.NAMES]
    pad, lab = 16, 16
    top = max(i.height for _, i in rooms)
    pw = [max(p.width * PZ, len(n) * 7) for n, p in new]
    W = max(sum(i.width + pad for _, i in rooms), sum(w + pad for w in pw)) + pad
    H = pad + lab + top + pad + lab + max(p.height for _, p in new) * PZ + pad
    out = Image.new("RGBA", (W, H), (50, 46, 44, 255))
    d = ImageDraw.Draw(out)
    x = pad
    for label, im in rooms:
        d.text((x, pad), label, fill=(235, 225, 205, 255))
        out.alpha_composite(im, (x, pad + lab))
        x += im.width + pad
    x, y = pad, pad + lab + top + pad
    tall = max(p.height for _, p in new) * PZ
    for (n, p), w in zip(new, pw):
        d.text((x, y), n, fill=(235, 225, 205, 255))
        ground = Image.new("RGBA", (p.width * PZ, p.height * PZ), (150, 120, 90, 255))
        ground.alpha_composite(p.resize(ground.size, Image.NEAREST))
        out.alpha_composite(ground, (x, y + lab + tall - ground.height))
        x += w + pad
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")


if __name__ == "__main__":
    main()

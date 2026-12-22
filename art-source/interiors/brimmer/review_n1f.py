"""N1f (note 142): the forest farmstead's inside as the game composes it, and its new pieces.

    python3 art-source/interiors/brimmer/review_n1f.py

The whole map at 3x (the rooms picker's cells through `dump-rooms.ts`, the packed sheets), a human and a
Brimmer in the shop, the home and the pen, two approved animals in the pen, all on the game's ground shadow;
beside it an approved burrow and the approved outside; below, each new piece at 6x with its name. Writes
`art-source/build/review/n1f-farmstead.png`.
"""
import importlib.util
import json
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "art-source", "build", "review", "n1f-farmstead.png")


def mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


n1a = mod("rn1a", os.path.join(HERE, "review_n1a.py"))
hand = mod("hfarmstead", os.path.join(HERE, "hand_farmstead.py"))
kf, rs, TS, Z, PZ = n1a.kf, n1a.rs, n1a.TS, n1a.Z, n1a.PZ
HUMAN, BRIMMER = 0, 1
# who stands where in the farmstead: (person, tile x, foot row)
FOLK = [(BRIMMER, 10, 14), (HUMAN, 11, 16), (HUMAN, 15, 6), (BRIMMER, 13, 8), (HUMAN, 22, 14), (BRIMMER, 20, 16),
        (HUMAN, 4, 5)]
ANIMALS = [("cow", 24, 14), ("goat-young", 24, 18)]
WALL = (50, 46, 44, 255)
INK = (235, 225, 205, 255)


def stand(im, who, tx, row, size):
    cx, ground = tx * TS + TS // 2, (row + 1) * TS - 2
    rs.under(im, cx, ground, size, "dirt", 1)
    im.alpha_composite(who, (cx - who.width // 2, ground - who.height))


def animal(name):
    base = os.path.join(ROOT, "art", "animals", name, f"animal-{name}")
    w, h = json.load(open(base + ".json"))["cell"]
    pic = Image.open(base + ".png").convert("RGBA").crop((0, 0, w, h))
    return pic.crop(pic.getchannel("A").getbbox())


def zoom(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def main():
    v3a = mod("rv3a", os.path.join(HERE, "review_v3a.py"))
    v2 = v3a.load_v2()
    pics = v2.pictures()
    v3a.MAPS = ["forest-farmstead", "burrow-young"]
    data = v3a.dumps()
    people = [kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-short-front"]),
              kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                       "hair-curls-short-front"])]
    farm = v2.game(data["forest-farmstead"], pics)
    for who, tx, row in sorted(FOLK, key=lambda f: f[2]):
        stand(farm, people[who], tx, row, rs.figure_size())
    for name, tx, row in ANIMALS:
        pic = animal(name)
        stand(farm, pic, tx, row, (pic.width, rs.figure_size()[1]))
    young = v2.game(data["burrow-young"], pics)
    for who, tx, row in ((HUMAN, 10, 7), (BRIMMER, 13, 8)):
        stand(young, people[who], tx, row, rs.figure_size())
    young = young.crop((0, 0, 18 * TS, 11 * TS))
    px = hand.px
    outside = px.read_indexed(os.path.join(ROOT, "art-source", "objects", "farmstead.png"))
    outside = Image.fromarray(px.to_rgba(outside, px.variant_palette("home")), "RGBA")
    big, side = zoom(farm, Z), [("approved: young adults' burrow", zoom(young, Z)), ("approved outside", zoom(outside, Z))]
    new = [(n, zoom(pics["int-brimmer-" + n], PZ)) for n in hand.NAMES]
    pad, lab = 16, 16
    W = pad * 3 + big.width + max(i.width for _, i in side)
    lines, x, line = [], pad, []
    for n, p in new:
        w = max(p.width, len(n) * 7)
        if x + w + pad > W:
            lines.append(line)
            x, line = pad, []
        line.append((x, n, p))
        x += w + pad
    lines.append(line)
    heights = [lab + max(p.height for _, _, p in r) + pad for r in lines]
    out = Image.new("RGBA", (W, pad * 2 + lab + big.height + sum(heights)), WALL)
    d = ImageDraw.Draw(out)
    d.text((pad, pad), "the farmstead (3x)", fill=INK)
    out.alpha_composite(big, (pad, pad + lab))
    y = pad
    for label, im in side:
        d.text((pad * 2 + big.width, y), label, fill=INK)
        out.alpha_composite(im, (pad * 2 + big.width, y + lab))
        y += lab + im.height + pad
    y = pad * 2 + lab + big.height
    for r, h in zip(lines, heights):
        for x, n, p in r:
            d.text((x, y), n, fill=INK)
            ground = Image.new("RGBA", p.size, (150, 120, 90, 255))
            ground.alpha_composite(p)
            out.alpha_composite(ground, (x, y + h - pad - p.height))
        y += h
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")
    return farm


if __name__ == "__main__":
    main()

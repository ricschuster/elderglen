"""N3d (note 142): the mine's entrance hall as the game composes it, and its new pieces.

    python3 art-source/interiors/dwarf/review_n3d.py

Uses `review_n3b.py`'s drawing of the picker's cells. The whole map at 3x with a human, a Brimmer and Korvi (the
dwarf), the forge and the approved outside beside it, a night stand in, each new piece at 5x with its 1x, then
both designs of the main pieces on the room's own wall and floor. Writes `art-source/build/review/n3d-mine-hall.png`.
"""
import importlib.util
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))


def mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


b = mod("rn3b", os.path.join(HERE, "review_n3b.py"))
hand = mod("hmine", os.path.join(HERE, "hand_mine.py"))
TS, PRE, INK, WALL, px = b.TS, b.PRE, b.INK, b.WALL, hand.px
FLOOR = (138, 120, 112, 255)


def pic(a):
    return Image.fromarray(px.to_rgba(a, px.variant_palette("home")), "RGBA")


def on_floor(p):
    g = Image.new("RGBA", p.size, FLOOR)
    g.alpha_composite(p)
    return g


def designs(data, pics, human):
    """Each main piece in its place in the room, the kept design then the dropped one, at 1x and 3x."""
    out = []
    for old in hand.DROPPED:
        n = old[:-2]
        _, x, foot, *rest = next(r for r in data["builtins"] if r[0] == n)
        for m, f in ((n, hand.PIECES[n]), (old, hand.DROPPED[old])):
            im = b.game(data, {**pics, PRE + n: pic(f())})
            w = pics[PRE + n].width
            im = im.crop((max(0, int(x * TS) - 12), 0, int(x * TS) + w + 12, 5 * TS))
            out.append((m + (" (dropped)" if m == old else ""), im))
    return out


def main():
    v3a = b.mod("rv3a", os.path.join(b.BR, "review_v3a.py"))
    pics = v3a.load_v2().pictures()
    v3a.MAPS = ["mine", "forge"]
    data = v3a.dumps()
    hair = ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots", "hair-short-front"]
    people = {"human": b.kf.person("human-m", hair), "dwarf": b.korvi(),
              "brimmer": b.kf.person("halfling-m", [h.replace("hair-", "hair-curls-") for h in hair])}
    empty = b.game(data["mine"], pics)
    hall = empty.copy()
    for who, x, row in (("human", 9, 4), ("brimmer", 4, 5), ("dwarf", 2, 5)):
        b.stand(hall, people[who], x, row)
    forge = b.game(data["forge"], pics)
    b.stand(forge, people["human"], 14, 9)
    lights = [(int((x + .5) * TS), (f + 1) * TS - 22, 34) for n, x, f, *_ in data["mine"]["builtins"] if "lamp" in n]
    big, nobody = b.zoom(hall, 3), b.zoom(empty, 3)
    dark = b.zoom(b.night(empty, lights), 3)
    outside = b.zoom(b.indexed(os.path.join(b.ROOT, "art-source", "objects", "mine-mouth.png")), 3)
    blocks = [("the mine's entrance hall (3x)", big), ("the same, empty", nobody), ("the forge (3x)", b.zoom(forge, 3)),
              ("approved outside (3x)", on_floor(outside)), ("night, a stand in for the light map (3x)", dark),
              ("1x", hall)]
    cells = [(n, [on_floor(pics[PRE + n]), on_floor(b.zoom(pics[PRE + n], 5))]) for n in hand.NAMES]
    cells += [(n, [im, b.zoom(im, 3)]) for n, im in designs(data["mine"], pics, people["human"])]
    pad, lab, wide = 16, 16, 1800
    items = [(n, ps if isinstance(ps, list) else [ps]) for n, ps in blocks] + cells
    lines, ln, x = [], [], pad
    for n, ps in items:
        w = max(sum(p.width + 6 for p in ps), len(n) * 7)
        if x + w + pad > wide or n == hand.NAMES[0] or n == "mine-lift" and len(ps) and ps[0].height == 80:
            lines.append(ln)
            ln, x = [], pad
        ln.append((x, n, ps))
        x += w + pad
    lines.append(ln)
    hs = [lab + max(p.height for _, _, ps in r for p in ps) + pad for r in lines]
    out = Image.new("RGBA", (wide, pad + sum(hs)), WALL)
    d = ImageDraw.Draw(out)
    y = pad
    for r, h in zip(lines, hs):
        for x, n, ps in r:
            d.text((x, y), n, fill=INK)
            for p in ps:
                out.alpha_composite(p, (x, y + lab))
                x += p.width + 6
        y += h
    os.makedirs(b.OUT, exist_ok=True)
    out.save(os.path.join(b.OUT, "n3d-mine-hall.png"))
    b.zoom(empty, 6).save(os.path.join(b.OUT, "..", "n3d-6x.png"))
    print("wrote art-source/build/review/n3d-mine-hall.png", out.size)


if __name__ == "__main__":
    main()

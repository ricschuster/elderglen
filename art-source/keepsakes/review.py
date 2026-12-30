"""Review pictures of the hall keepsakes, built from the game's own sheets and sources.

    python3 art-source/keepsakes/review.py [out folder]

Writes `keepsakes-sheet.png` (all eleven at 6x, then at 3x beside approved decor),
`keepsakes-farm.png` (the outdoor pieces on the farm's ground with the game's shadows, a human
and a Brimmer; the wall pieces on a farm house wall with approved furniture) and one
`keepsakes-<name>.gif` per animated piece at 4x. The default folder is
`art-source/build/review/`.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

from kit import HERE, ROOT, px

sys.path.insert(0, os.path.join(ROOT, "art-source", "placed-machines", "redraw"))
import review_shadow as rs  # noqa: E402

SEASONS = ("spring", "summer", "fall", "winter")
NAMES = {
    "snowdrop-pot": "Snowdrop pot", "carved-owl": "Carved owl", "finders-shelf": "Finder's shelf",
    "scarecrow": "Scarecrow in Sunday best", "prize-ribbon": "Prize ribbon",
    "weathercock": "Weathercock", "barrel-fountain": "Barrel fountain",
    "valley-tapestry": "Valley tapestry", "bunting": "Colored bunting",
    "bird-table": "Bird table", "feast-table": "Long feast table",
}
WALL = ("finders-shelf", "prize-ribbon", "valley-tapestry")
SEASONAL = ("valley-tapestry", "feast-table")
STILL = {"bird-table": 2, "scarecrow": 1}  # the frame that shows the piece best
DARK = (50, 46, 44, 255)
PAPER = (225, 219, 200, 255)
INK = (235, 225, 205, 255)


def keep(name, frame=None):
    if frame is None:
        frame = "fall" if name in SEASONAL else STILL.get(name, 0)
    idx = px.read_indexed(os.path.join(HERE, f"{name}-{frame}.png"))
    pal = None if name in WALL else px.variant_palette("home")
    return Image.fromarray(px.to_rgba(idx, pal), "RGBA")


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def cell(family, sheet, name):
    """The picture `name` of the game sheet `art/<family>/<sheet>`."""
    base = os.path.join(ROOT, "art", family, sheet)
    j = json.load(open(base + ".json"))
    im = Image.open(base + ".png").convert("RGBA")
    w, h = j["cell"]
    i = j["names"].index(name)
    cols = im.width // w
    x, y = i % cols * w, i // cols * h
    return im.crop((x, y, x + w, y + h))


def source(path, pal=None):
    idx = px.read_indexed(os.path.join(ROOT, "art-source", path))
    return Image.fromarray(px.to_rgba(idx, pal), "RGBA")


def person(kind, hair):
    out = Image.new("RGBA", (16, 36))
    for layer in [f"{hair}-back", "body", "eyes", "trousers", "shirt", "boots", f"{hair}-front"]:
        base = os.path.join(ROOT, "art", "people", kind, f"people-{kind}-{layer}.png")
        out.alpha_composite(Image.open(base).convert("RGBA").crop((0, 0, 16, 36)))
    return out


def human():
    return person("human-m", "hair-short")


def brimmer():
    return person("halfling-m", "hair-curls-short")


def stand(canvas, im, x, ground, name=None, tint="grass"):
    """`im` with its bottom edge on `ground`, on the game's shadow."""
    if name == "bunting":  # it stands on two poles
        for foot in (x + 3, x + 44):
            rs.under(canvas, foot, ground, (8, 4), tint, 1)
    elif name == "feast-table":  # a wide oval under the whole table
        rs.under(canvas, x + im.width / 2, ground - 1, (44, 5), tint, 1)
    else:
        size = rs.figure_size() if name == "person" else rs.prop_size(im.width)
        rs.under(canvas, x + im.width / 2, ground, size, tint, 1)
    canvas.alpha_composite(im, (x, ground - im.height))


def approved():
    d = os.path.join("decor", "tall")
    home = px.variant_palette("home")
    out = [source(os.path.join(d, n + ".png"), home) for n in
           ("light-wood-lamp-post", "farmdecor-bird-house", "farmdecor-gravestone",
            "farmdecor-ornamental-hay-bale", "farmdecor-doghouse")]
    wall = [source(os.path.join("furniture", "human", n + "-0.png")) for n in
            ("country-painting", "oak-shelf", "cottage-window")]
    return out, wall


def sheet(out):
    z, pad = 6, 14
    rows, row, width = [], [], 0
    for name in NAMES:
        frames = [keep(name, s) for s in SEASONS] if name in SEASONAL else [keep(name)]
        for k, im in enumerate(frames):
            label = NAMES[name] + (f" ({SEASONS[k]})" if name in SEASONAL else "")
            w = max(im.width * z, len(label) * 6 + 8)
            if width + w + pad > 1500:
                rows.append(row)
                row, width = [], 0
            row.append((label, name, im, w))
            width += w + pad
    rows.append(row)

    # the game size row: every keepsake, then approved decor and wall pieces
    outdoor, wall = approved()
    lower = Image.new("RGBA", (500, 140), (108, 140, 70, 255))
    wallrow = Image.new("RGBA", (500, 52), PAPER)
    x = 6
    for n in [n for n in NAMES if n not in WALL]:
        im = keep(n)
        if x + im.width > 494:
            break
        stand(lower, im, x, 62, n)
        x += im.width + 6
    x = 6
    d = ImageDraw.Draw(lower)
    for im in outdoor:
        stand(lower, im, x, 128)
        x += im.width + 8
    for im in (human(), brimmer()):
        stand(lower, im, x, 128, "person")
        x += 20
    d.text((x + 6, 112), "approved", fill=(20, 20, 20, 255))
    x = 6
    for n in WALL:
        im = keep(n)
        wallrow.alpha_composite(im, (x, 8))
        x += im.width + 8
    x += 30
    for im in wall:
        wallrow.alpha_composite(im, (x, 8))
        x += im.width + 8
    ImageDraw.Draw(wallrow).text((x + 4, 30), "approved", fill=(20, 20, 20, 255))

    H = sum(max(c[2].height for c in r) * z + 30 for r in rows) + 140 * 3 + 52 * 3 + 40
    s = Image.new("RGBA", (1524, H), DARK)
    d = ImageDraw.Draw(s)
    y = 6
    for r in rows:
        x = 12
        h = max(c[2].height for c in r) * z
        for label, name, im, w in r:
            d.text((x, y), label, fill=INK)
            bg = Image.new("RGBA", im.size, PAPER if name in WALL else (108, 140, 70, 255))
            bg.alpha_composite(im)
            s.alpha_composite(big(bg, z), (x, y + 14 + h - im.height * z))
            x += w + pad
        y += h + 30
    d.text((12, y), "game size (3x)", fill=INK)
    s.alpha_composite(big(lower, 3), (12, y + 14))
    s.alpha_composite(big(wallrow, 3), (12, y + 14 + 420 + 8))
    s.crop((0, 0, 1524, y + 14 + 420 + 8 + 156 + 10)).save(os.path.join(out, "keepsakes-sheet.png"))


def yard():
    """A piece of the farmstead from the game's ground, fence, cottage and tree sheets."""
    W, H = 400, 256
    im = Image.new("RGBA", (W, H))
    grass = "ground-grass-spring"
    full = cell("ground", grass, grass + "-full")
    names = json.load(open(os.path.join(ROOT, "art", "ground", grass + ".json")))["names"]
    var = [cell("ground", grass, n) for n in names if n.startswith(grass + "-full-v")] or [full]
    path = cell("ground", "ground-path-spring", "ground-path-spring-full")
    for ty in range(H // 16):
        for tx in range(W // 16):
            h = (tx * 7 + ty * 13 + tx * ty) % 11
            tile = var[h % len(var)] if h < 3 else full
            if ty in (7, 8) or (tx in (5, 6) and 5 <= ty < 7):
                tile = path
            im.alpha_composite(tile, (tx * 16, ty * 16))
    return im


def farm_outdoor():
    im = yard()
    house = cell("buildings", "buildings-spring", "building-cottage-spring")
    im.alpha_composite(house, (96 - 144, 96 - 224))
    for n, x in (("fence-sq-left", 176), ("fence-sq-mid", 192), ("fence-sq-mid", 208),
                 ("fence-sq-mid", 224), ("fence-sq-right", 240)):
        f = cell("buildings", "buildings-spring", n + "-spring")
        im.alpha_composite(f, (x + 8 - 144, 48 - 224))
    tree = cell("trees", "trees-spring", "tree-oak-grown-spring")
    im.alpha_composite(tree, (356, 16))
    home = px.variant_palette("home")
    # (picture, left, ground)
    things = [
        (keep("weathercock"), 176, 96, "weathercock"),
        (keep("bunting"), 200, 100, "bunting"),
        (keep("snowdrop-pot"), 64, 112, "snowdrop-pot"),
        (keep("carved-owl"), 118, 112, "carved-owl"),
        (keep("bird-table"), 262, 104, "bird-table"),
        (keep("barrel-fountain"), 308, 110, "barrel-fountain"),
        (keep("scarecrow"), 20, 186, "scarecrow"),
        (keep("feast-table"), 208, 188, "feast-table"),
        (human(), 150, 152, "person"),
        (brimmer(), 180, 152, "person"),
        (human(), 66, 188, "person"),
        (brimmer(), 270, 190, "person"),
        (source("decor/tall/farmdecor-bird-house.png", home), 304, 188, None),
        (source("decor/tall/light-wood-lamp-post.png", home), 336, 188, None),
    ]
    bale = source("decor/tall/farmdecor-ornamental-hay-bale.png", home)
    things.append((bale, 110, 188, None))
    for pic, x, ground, name in sorted(things, key=lambda t: t[2]):
        stand(im, pic, x, ground, name)
    return im.crop((0, 0, 400, 208))


def farm_wall():
    """The farm house: linen wallpaper and plank flooring, approved furniture for company."""
    W, H = 400, 112
    im = Image.new("RGBA", (W, H))
    paper = cell("interiors", "interior-wallpaper-16x48", "int-wallpaper-linen")
    floor = cell("interiors", "interior-floor-48x48", "int-floor-planks")
    for x in range(0, W, 16):
        im.alpha_composite(paper, (x, 0))
    for y in range(48, H, 48):
        for x in range(0, W, 48):
            im.alpha_composite(floor, (x, y))

    def f(n):
        return source(os.path.join("furniture", "human", n + ".png"))

    for pic, x, y in ((f("cottage-window-0"), 16, 8), (keep("prize-ribbon"), 72, 10),
                      (keep("valley-tapestry"), 104, 6), (keep("finders-shelf"), 192, 8),
                      (f("country-painting-0"), 248, 10), (f("cottage-window-0"), 376, 8)):
        im.alpha_composite(pic, (x, y))
    for pic, x, ground, name in ((f("bookshelf-0"), 36, 62, None),
                                 (f("cottage-hearth-0"), 280, 62, None),
                                 (f("oak-shelf-0"), 320, 62, None),
                                 (keep("snowdrop-pot"), 8, 66, "snowdrop-pot"),
                                 (keep("feast-table"), 110, 96, "feast-table"),
                                 (human(), 184, 90, "person"), (brimmer(), 212, 90, "person"),
                                 (f("farmhouse-table-0"), 330, 108, None)):
        stand(im, pic, x, ground, name, "dirt")
    return im


def farm(out):
    a, b = big(farm_outdoor(), 4), big(farm_wall(), 4)
    s = Image.new("RGBA", (1600, a.height + b.height + 36), DARK)
    s.alpha_composite(a, (0, 0))
    s.alpha_composite(b, (0, a.height + 36))
    ImageDraw.Draw(s).text((12, a.height + 12), "the wall pieces, farm house (the snowdrop pot "
                           "and the feast table also go indoors)", fill=INK)
    s.save(os.path.join(out, "keepsakes-farm.png"))


def gifs(out):
    loops = json.load(open(os.path.join(HERE, "keepsake-loops.json")))
    for name, loop in loops.items():
        piece = name.replace("-storm", "")
        frames = []
        for k in loop["order"]:
            pic = keep(piece, k)
            bg = yard().crop((0, 0, pic.width + 16, pic.height + 8))
            stand(bg, pic, 8, pic.height + 3, piece)
            frames.append(big(bg, 4).convert("RGB"))
        frames[0].save(os.path.join(out, f"keepsakes-{name}.gif"), save_all=True,
                       append_images=frames[1:], duration=loop["durs"], loop=0, disposal=1)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "art-source", "build", "review")
    os.makedirs(out, exist_ok=True)
    sheet(out)
    farm(out)
    gifs(out)


if __name__ == "__main__":
    main()

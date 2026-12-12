"""FT1 (note 115): review image for the apple tree finish, structure pass.

Reads plants/apple.png, apple-fall.png, fruit-on-apple.png and objects/oak.png (the sources,
never a sheet) and writes art-source/build/review/ft1-apple.png:

- at 4x on a light floor: the player, our grown oak (summer), the apple in spring (`home`),
  summer (`home-summer`), fall (its own picture on `home-fall`) and summer with three fruit
  at FRUIT_SPOTS, feet on one line, the game's ground shadow under each (16 px foot);
- an 8x crop of the apple crown beside an 8x crop of the oak crown (summer), and the fruit;
- everything at 1x on grass.

    python3 art-source/plants/review_ft1.py [--species apricot] [--src dir] [out.png]

An optional path writes the review elsewhere (FT1b: build/review/ft1b-apple.png).
`--species` reviews another finished fruit tree the same way (FT2: apricot, written to
build/review/ft2-apricot.png by default; FT3: cherry, ft3-cherry.png, its spring from the
sibling cherry-spring.png; FT4: orange, ft4-orange.png, its summer from orange-summer.png;
FT5: peach, ft5-peach.png, its summer from peach-summer.png since FT5e; FT6: pomegranate,
ft6-pomegranate.png, its summer from pomegranate-summer.png, shown beside the approved orange
and peach as well);
`--src` reads the species' pictures from a trial
folder instead of plants/.

`--winter` (FT7) reviews the species' own bare winter tree (<species>-winter.png) instead:
at 4x on a light floor the player, our winter oak (objects/oak-winter.png on `home-winter`),
the species in summer (`home-summer`), fall (`home-fall`) and winter (`home-winter`), feet on
one line with the ground shadow; an 8x crop of the winter crown; everything at 1x on winter
ground. Written to build/review/ft7-<species>-winter.png by default.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shapes_pt1 as p1  # noqa: E402

dt, rs, k14, px = p1.dt, p1.rs, p1.k14, p1.px
SRC = os.path.join(dt.ROOT, "art-source")
REVIEW = os.path.join(SRC, "build", "review", "ft1-apple.png")
FRUIT_SPOTS = {  # as each species' seed
    "apple": [(31, 18), (7, 20), (19, 35)],  # moved onto lit leaves in FT1c
    "apricot": [(32, 26), (4, 26), (14, 7)],  # moved onto lit leaves in FT2b
    "cherry": [(30, 26), (19, 8), (19, 39)],  # FT3
    "orange": [(16, 9), (33, 22), (10, 26)],  # FT4
    "peach": [(24, 15), (5, 27), (36, 36)],  # FT5d
    "pomegranate": [(18, 21), (32, 45), (9, 42)],  # FT6
}
# FT5e: the 8x crop window per species (x0, y0, x1, y1); the peach's low crown sits lower
CROP = {"peach": (0, 8, 48, 58), "pomegranate": (0, 14, 48, 72)}  # FT6: the low shrub
DEFAULT_OUT = {"apricot": os.path.join(SRC, "build", "review", "ft2-apricot.png"),
               "cherry": os.path.join(SRC, "build", "review", "ft3-cherry.png"),
               "orange": os.path.join(SRC, "build", "review", "ft4-orange.png"),
               "peach": os.path.join(SRC, "build", "review", "ft5-peach.png"),
               "pomegranate": os.path.join(SRC, "build", "review", "ft6-pomegranate.png")}


def pic(rel, variant):
    pal = px.variant_palette(variant)
    return Image.fromarray(px.to_rgba(px.read_indexed(os.path.join(SRC, rel)), pal), "RGBA")


def arg(name, default):
    if name in sys.argv:
        k = sys.argv.index(name)
        v = sys.argv[k + 1]
        del sys.argv[k:k + 2]
        return v
    return default


def zoom(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def board(rows, path):
    pad = 16
    w = max(r.width for r in rows) + 2 * pad
    h = sum(r.height + pad for r in rows) + pad
    out = Image.new("RGBA", (w, h), (60, 60, 60, 255))
    y = pad
    for r in rows:
        out.alpha_composite(r, (pad, y))
        y += r.height + pad
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    out.save(path)
    print("review", path, out.size)


def winter(sp, src):
    """FT7: the species' own bare winter tree beside its summer and fall and our winter oak."""
    light = (226, 218, 198, 255)
    bare = pic(os.path.join(src, f"{sp}-winter.png"), "home-winter")
    # the species' summer is its own sibling where it has one (peach-summer.png)
    sib = os.path.join(src, f"{sp}-summer.png")
    summer = sib if os.path.exists(sib) else os.path.join(src, f"{sp}.png")
    items = [(k14.player(), None, "player"),
             (pic("objects/oak-winter.png", "home-winter"), 16, "oak (winter)"),
             (pic(summer, "home-summer"), 16, f"{sp} summer"),
             (pic(os.path.join(src, f"{sp}-fall.png"), "home-fall"), 16, f"{sp} fall"),
             (bare, 16, f"{sp} winter")]
    crop = zoom(bare.crop(CROP.get(sp, (0, 0, 48, 56))), 8)
    row = Image.new("RGBA", (crop.width + 32, crop.height + 32), light)
    row.alpha_composite(crop, (16, 16))
    snow = px.variant_palette("home-winter")[px.NAMES.index("lawn 4")]
    rows = [p1.strip(items, 4, light, 8, True), row, p1.strip(items, 1, (*snow, 255), 6)]
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        SRC, "build", "review", f"ft7-{sp}-winter.png")
    board(rows, out)


def main():
    sp = arg("--species", "apple")
    src = arg("--src", os.path.join(SRC, "plants"))
    if "--winter" in sys.argv:
        sys.argv.remove("--winter")
        return winter(sp, src)
    oak = pic("objects/oak.png", "home-summer")
    # a species whose spring differs from the variant's recolour has a sibling (FT3: the
    # cherry's pink blossom, <species>-spring.png)
    sib = os.path.join(src, f"{sp}-spring.png")
    spring = pic(sib if os.path.exists(sib) else os.path.join(src, f"{sp}.png"), "home")
    summer = pic(os.path.join(src, f"{sp}.png"), "home-summer")
    # FT4: the orange's summer blossom is a sibling <species>-summer.png; the fruit view keeps
    # the plain crown (PT1b)
    sib = os.path.join(src, f"{sp}-summer.png")
    bloom = pic(sib, "home-summer") if os.path.exists(sib) else summer
    fall = pic(os.path.join(src, f"{sp}-fall.png"), "home-fall")
    fr = os.path.join(src, f"fruit-on-{sp}.png")
    fruit = pic(fr if os.path.exists(fr) else f"plants/fruit-on-{sp}.png", "home-summer")
    # FT5e: a summer sibling that is only a recolour (the peach) also carries the fruit
    bearing = (summer if sp == "orange" else bloom).copy()
    for x, y in FRUIT_SPOTS[sp]:
        bearing.alpha_composite(fruit, (x, y))
    light = (226, 218, 198, 255)
    items = [(k14.player(), None, "player"), (oak, 16, "oak (summer)")]
    if sp != "apple":  # the finished apple beside the new species
        items.append((pic("plants/apple.png", "home-summer"), 16, "apple summer"))
    if sp == "pomegranate":  # FT6: the last tree beside all the approved ones
        items.append((pic("plants/orange.png", "home-summer"), 16, "orange"))
        items.append((pic("plants/peach-summer.png", "home-summer"), 16, "peach summer"))
    if sp == "apple":  # FT1c: the apricot's leaves beside the apple's
        items.append((pic("plants/apricot.png", "home-summer"), 16, "apricot summer"))
    items += [(spring, 16, f"{sp} spring"), (bloom, 16, f"{sp} summer"),
              (fall, 16, f"{sp} fall"), (bearing, 16, f"{sp} 3 fruit")]
    rows = [p1.strip(items, 4, light, 8, True)]
    crops = [zoom(bloom.crop(CROP.get(sp, (0, 0, 48, 50))), 8), zoom(oak.crop((0, 0, 48, 52)), 8),
             zoom(fruit, 8)]
    if sp == "apple":
        crops.insert(2, zoom(pic("plants/apricot.png", "home-summer").crop((0, 0, 48, 50)), 8))
    gap = 16
    cw = sum(c.width for c in crops) + gap * (len(crops) + 1)
    ch = max(c.height for c in crops) + 2 * gap
    row = Image.new("RGBA", (cw, ch), light)
    x = gap
    for c in crops:
        row.alpha_composite(c, (x, gap))
        x += c.width + gap
    rows.append(row)
    rows.append(p1.strip(items, 1, (120, 140, 70, 255), 6))
    pad = 16
    w = max(r.width for r in rows) + 2 * pad
    h = sum(r.height + pad for r in rows) + pad
    out = Image.new("RGBA", (w, h), (60, 60, 60, 255))
    y = pad
    for r in rows:
        out.alpha_composite(r, (pad, y))
        y += r.height + pad
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT.get(sp, REVIEW)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    out.save(path)
    print("review", path, out.size)


if __name__ == "__main__":
    main()

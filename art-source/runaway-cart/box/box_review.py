"""The review sheet `art-source/build/review/cart-box.png`: cabinet, icons and name board at 1x and 4x.

    python3 art-source/runaway-cart/box/box_review.py
"""
import os
import sys

from box_kit import ROOT, path, px
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(ROOT, "art-source", "placed-machines", "redraw"))
import review_shadow as rs  # noqa: E402

FLOOR, BAR = (128, 98, 62, 255), (11, 15, 31, 255)
HOME = px.variant_palette("home")
BOX = [f"cart-box-{n}" for n in range(6)]


def pic(file, pal=None):
    return Image.fromarray(px.to_rgba(px.read_indexed(file), pal), "RGBA")


def person(kind, hair):
    out = Image.new("RGBA", (16, 36))
    for part in [f"{hair}-back", "body", "eyes", "trousers", "shirt", "boots", f"{hair}-front"]:
        file = os.path.join(ROOT, "art", "people", kind, f"people-{kind}-{part}.png")
        out.alpha_composite(Image.open(file).convert("RGBA").crop((0, 0, 16, 36)))
    return out


def room(pal):
    """Both boxes and two people on the inn's floor tone, with the game's ground shadow."""
    im = Image.new("RGBA", (330, 60), FLOOR)

    def stand(s, x, size):
        rs.under(im, x + s.width / 2, 54, size, "dirt", 1)
        im.alpha_composite(s, (x, 54 - s.height))

    stand(pic(os.path.join(ROOT, "art-source", "lantern-box", "lantern-box-0.png"), pal), 4, rs.prop_size(30))
    stand(person("human-m", "hair-short"), 40, rs.figure_size())
    stand(pic(path(BOX[0]), pal), 60, rs.prop_size(30))
    stand(person("halfling-m", "hair-curls-short"), 96, rs.figure_size())
    for n, name in enumerate(BOX):
        stand(pic(path(name), pal), 120 + n * 34, rs.prop_size(30))
    return im


def icons():
    """The top bar as the prototype lays it out, over a bright and a dark picture."""
    im = Image.new("RGBA", (384, 46), (150, 90, 120, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 383, 17), fill=BAR)

    def put(name, x, y):
        im.alpha_composite(pic(path(name)), (x, y))

    put("icon-life", 4, 2)
    d.text((20, 3), "3", fill="white")
    put("icon-carrot", 40, 2)
    d.text((53, 3), "12/200", fill="white")
    put("icon-pie", 104, 5)
    put("icon-pie-empty", 122, 5)
    d.rectangle((210, 13, 365, 14), fill=(58, 66, 112, 255))
    d.rectangle((210, 13, 300, 14), fill=(233, 238, 255, 255))
    put("mark-post-lit", 256, 2)
    put("mark-post", 330, 2)
    put("mark-finish", 365, 2)
    put("mark-cart", 295, 2)
    for n, name in enumerate(["icon-life", "icon-carrot", "icon-pie", "icon-pie-empty", "mark-cart", "mark-post",
                              "mark-post-lit", "mark-finish", "icon-cart-box"]):
        put(name, 6 + n * 20, 25)
    first = os.path.join(ROOT, "art-source", "lantern-box", "icon-lantern-box.png")
    im.alpha_composite(pic(first), (186, 25))
    return im


def sign():
    im = Image.new("RGBA", (384, 62), (66, 60, 120, 255))
    im.alpha_composite(pic(path("sign")), (92, 4))
    return im


def main():
    parts = [room(None), room(HOME), icons(), sign()]
    big = [p.resize((p.width * 4, p.height * 4), Image.NEAREST) for p in parts]
    out = Image.new("RGBA", (1552, sum(p.height * 5 + 16 for p in parts)), (50, 46, 44, 255))
    y = 4
    for p, b in zip(parts, big):
        out.paste(p, (8, y))
        out.paste(b, (8, y + p.height + 4))
        y += p.height * 5 + 16
    folder = os.path.join(ROOT, "art-source", "build", "review")
    os.makedirs(folder, exist_ok=True)
    out.save(os.path.join(folder, "cart-box.png"))


if __name__ == "__main__":
    main()

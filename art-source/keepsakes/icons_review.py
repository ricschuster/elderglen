"""`keepsakes-icons.png`: each pack icon at 1x and 4x on the pack's slot colour, the old shrunk
picture beside it, and approved item icons for comparison.

    python3 art-source/keepsakes/icons_review.py [out folder]
"""
import os
import sys

from PIL import Image, ImageDraw

from icons import ICONS
from kit import HERE, ROOT, px
from review import NAMES, keep

SLOT = (216, 200, 168, 255)
INK = (40, 24, 20, 255)
APPROVED = ("icons-misc/icon-good-home-charm", "icons-misc/icon-good-candle",
            "icons-misc/icon-good-bouquet", "icons-misc/icon-good-hush-lantern",
            "icons-misc/icon-blue-ribbon-melon", "icons-artifacts/icon-dwarf-cup",
            "icons-forage/forage-bramble-berry", "icons-forage/forage-daffodil",
            "crops/icon-cauliflower", "crops/icon-corn", "icons-misc/icon-good-elf-letter")


def rgba(path):
    return Image.fromarray(px.to_rgba(px.read_indexed(path), px.variant_palette("home")), "RGBA")


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def shrunk(name):
    """What the pack showed before: the standing picture fitted into 16 by 16."""
    im = keep(name)
    im = im.crop(im.getbbox())
    s = min(1, 16 / im.width, 16 / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.NEAREST)
    out = Image.new("RGBA", (16, 16))
    out.alpha_composite(im, ((16 - im.width) // 2, 16 - im.height))
    return out


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "art-source", "build", "review")
    cw = 200
    s = Image.new("RGBA", (6 * cw, 2 * 104 + 250), SLOT)
    d = ImageDraw.Draw(s)
    for i, name in enumerate(ICONS):
        x, y = i % 6 * cw + 8, i // 6 * 104 + 6
        new = rgba(os.path.join(HERE, f"icon-{name}.png"))
        d.text((x, y), NAMES[name], fill=INK)
        d.text((x, y + 82), "old", fill=INK)
        d.text((x + 72, y + 82), "new 4x, 1x", fill=INK)
        s.alpha_composite(big(shrunk(name), 4), (x, y + 16))
        s.alpha_composite(big(new, 4), (x + 72, y + 16))
        s.alpha_composite(new, (x + 144, y + 40))
    y = 2 * 104 + 16
    d.text((8, y), "approved icons, 4x and 1x", fill=INK)
    refs = [rgba(os.path.join(ROOT, "art-source", p + ".png")) for p in APPROVED]
    for i, im in enumerate(refs):
        s.alpha_composite(big(im, 4), (8 + i * 72, y + 16))
        s.alpha_composite(im, (8 + i * 20, y + 90))
    d.text((8, y + 116), "a row as the pack shows it, 2x: keepsakes among approved", fill=INK)
    row = Image.new("RGBA", (22 * 20, 20), SLOT)
    mixed = [rgba(os.path.join(HERE, f"icon-{n}.png")) for n in ICONS]
    mixed = [p for pair in zip(mixed, refs) for p in pair]
    for i, im in enumerate(mixed):
        row.alpha_composite(im, (i * 20 + 2, 2))
    s.alpha_composite(big(row, 2), (8, y + 134))
    s.save(os.path.join(out, "keepsakes-icons.png"))


if __name__ == "__main__":
    main()

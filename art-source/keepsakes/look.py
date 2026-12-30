"""Working view: every frame of the named keepsakes at 8x on grass or a wall tone.

    python3 art-source/keepsakes/look.py out.png name [name ...]
"""
import glob
import os
import sys

from PIL import Image, ImageDraw

from kit import HERE, px

WALL = ("finders-shelf", "prize-ribbon", "valley-tapestry")
SEASONS = ("spring", "summer", "fall", "winter")


def frames(name):
    paths = [p for p in glob.glob(os.path.join(HERE, name + "-*.png"))]
    return sorted(paths, key=lambda p: (SEASONS.index(s) if (s := p[:-4].rsplit("-", 1)[1])
                                        in SEASONS else int(s)))


def image(path, name):
    pal = None if name in WALL else px.variant_palette("home")
    return Image.fromarray(px.to_rgba(px.read_indexed(path), pal), "RGBA")


def main(out, names, z=8):
    rows = []
    for n in names:
        rows.append([image(p, n) for p in frames(n)])
    W = max(sum(i.width * z + 12 for i in r) for r in rows) + 12
    H = sum(r[0].height * z + 24 for r in rows) + 12
    s = Image.new("RGBA", (W, H), (70, 66, 62, 255))
    d = ImageDraw.Draw(s)
    y = 12
    for n, r in zip(names, rows):
        x = 12
        d.text((x, y - 11), n, fill=(255, 255, 255, 255))
        for im in r:
            bg = Image.new("RGBA", im.size, (225, 212, 180, 255) if n in WALL else
                           (108, 140, 70, 255))
            bg.alpha_composite(im)
            s.paste(bg.resize((im.width * z, im.height * z), Image.NEAREST), (x, y))
            x += im.width * z + 12
        y += r[0].height * z + 24
    s.save(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])

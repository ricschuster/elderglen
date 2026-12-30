"""Working view: the named pictures at a zoom, on wood or amber.

    python3 art-source/lantern-box/look.py out.png zoom prefix [prefix ...]
"""
import glob
import os
import sys

from PIL import Image, ImageDraw

from kit import HERE, PLAY, px

AMBER = (224, 160, 84, 255)
WOOD = (128, 98, 62, 255)


def main(out, zoom, prefixes):
    z = int(zoom)
    paths = []
    for p in prefixes:
        paths += sorted(q for d in (HERE, PLAY) for q in glob.glob(os.path.join(d, p + "*.png")))
    W = 1500
    s = Image.new("RGBA", (W, 3000), (60, 56, 52, 255))
    d = ImageDraw.Draw(s)
    x, y, mh = 8, 14, 0
    for q in paths:
        im = Image.fromarray(px.to_rgba(px.read_indexed(q)), "RGBA")
        w, h = im.width * z, im.height * z
        if x + w > W - 8:
            x, y, mh = 8, y + mh + 22, 0
        bg = Image.new("RGBA", im.size, AMBER if os.path.dirname(q) == PLAY else WOOD)
        bg.alpha_composite(im)
        s.paste(bg.resize((w, h), Image.NEAREST), (x, y))
        d.text((x, y - 11), os.path.basename(q)[:-4], fill=(255, 255, 255, 255))
        x += max(w, 70) + 10
        mh = max(mh, h)
    s.crop((0, 0, W, y + mh + 8)).save(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])

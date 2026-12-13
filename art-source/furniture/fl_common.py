"""Shared helpers for the FL leftovers scripts (note 130): read a picture as committed at HEAD,
write the edited indexed PNG, and build a before-above-after review sheet at 4x."""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

REVIEW_DIR = os.path.join(ROOT, "art-source", "build", "review")
BG = (122, 108, 94, 255)


def I(ramp, step):
    return px.INDEX_OF[(ramp, step)]


def path_of(style, name):
    return os.path.join(HERE, style, name + ".png")


def committed(style, name, rev="HEAD"):
    """The picture `name` as committed at `rev`, as palette indices."""
    rel = os.path.relpath(path_of(style, name), ROOT)
    data = subprocess.run(["git", "show", f"{rev}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)))


def save(style, name, a):
    p = path_of(style, name)
    old = px.read_indexed(p)
    px.write_indexed(a.astype(old.dtype), p)


def rgba(style, name, a):
    """`a` (palette indices) in the colours of the on-disk picture's embedded palette."""
    p = Image.open(path_of(style, name)).getpalette()
    out = np.zeros(a.shape + (4,), np.uint8)
    for i in map(int, np.unique(a)):
        if i:
            out[a == i] = (p[3 * i], p[3 * i + 1], p[3 * i + 2], 255)
    return Image.fromarray(out, "RGBA")


def review(items, out_name, z=4, pad=10):
    """items: list of (style, name, before_array, after_array); before above after, labelled."""
    cols = []
    for style, name, b, a in items:
        cols.append((name, rgba(style, name, b), rgba(style, name, a)))
    w = sum(c[1].width * z + pad for c in cols) + pad
    h = 2 * max(c[1].height for c in cols) * z + 4 * pad + 24
    sheet = Image.new("RGBA", (w, h), (50, 46, 44, 255))
    d = ImageDraw.Draw(sheet)
    x = pad
    for name, b, a in cols:
        for row, im in enumerate((b, a)):
            y = pad + row * (max(c[1].height for c in cols) * z + pad + 12)
            d.text((x, y), f"{name} {'before' if row == 0 else 'after'}", fill=(235, 225, 205, 255))
            tile = Image.new("RGBA", im.size, BG)
            tile.alpha_composite(im)
            sheet.alpha_composite(tile.resize((im.width * z, im.height * z), Image.NEAREST),
                                  (x, y + 12))
        x += b.width * z + pad
    os.makedirs(REVIEW_DIR, exist_ok=True)
    sheet.save(os.path.join(REVIEW_DIR, out_name))


def view(items, tag, z=8):
    d = os.path.join(REVIEW_DIR, tag)
    os.makedirs(d, exist_ok=True)
    for style, name, _b, a in items:
        im = rgba(style, name, a)
        tile = Image.new("RGBA", im.size, BG)
        tile.alpha_composite(im)
        tile.resize((im.width * z, im.height * z), Image.NEAREST).save(os.path.join(d, name + ".png"))

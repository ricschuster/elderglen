"""IR15 review: the 25 placed machines before (git HEAD, or --ref=<commit>) and after (the working
tree sheet) at 3x on the farm green, a row after at 3x on a shed floor brown, then the use row at
3x (three machines with `machine-ready` over them, the tappers over a plain trunk strip, the
shellfish pots on water blue), then the 25 after at 1x on the grass, into
art-source/build/review/ir15a-machines-3x.png (or --out=<name.png>).

    python3 art-source/placed-machines/redraw/review_ir15.py [--ref=<commit>] [--out=<name.png>]
"""
import io
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
REVIEW = os.path.join(ROOT, "art-source", "build", "review")
FARM = (120, 140, 70, 255)
SHED = (110, 80, 55, 255)
WATER = (61, 102, 112, 255)
TRUNK = ((87, 24, 19, 255), (115, 63, 43, 255), (61, 6, 17, 255))
REF = next((a[6:] for a in sys.argv if a.startswith("--ref=")), "HEAD")
SHEET = "art/placed/placed-machines.png"
READY_ON = ("machine-keg", "machine-furnace", "machine-crystalarium")


def cells(im, n):
    cols = im.size[0] // 16
    return [im.crop(((k % cols) * 16, (k // cols) * 16, (k % cols) * 16 + 16, (k // cols) * 16 + 16))
            for k in range(n)]


def z(im, k=3):
    return im.resize((im.size[0] * k, im.size[1] * k), Image.NEAREST)


def trunk():
    """A plain 16 px bark strip: a 6 px trunk, lit left, shadow right."""
    t = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(5, 11):
            t.putpixel((x, y), TRUNK[1] if x < 7 else TRUNK[0] if x < 10 else TRUNK[2])
    return t


def main():
    with open(os.path.join(ROOT, "art", "placed", "placed-machines.json")) as f:
        names = json.load(f)["names"]
    n = len(names)
    raw = subprocess.check_output(["git", "-C", ROOT, "show", f"{REF}:{SHEET}"])
    old = cells(Image.open(io.BytesIO(raw)).convert("RGBA"), n)
    new = cells(Image.open(os.path.join(ROOT, SHEET)).convert("RGBA"), n)
    by = dict(zip(names, new))
    step = 52
    W = 6 + n * step
    im = Image.new("RGBA", (W, 6 + 4 * step + 30), FARM)
    for k in range(n):
        im.alpha_composite(z(old[k]), (6 + k * step, 6))
        im.alpha_composite(z(new[k]), (6 + k * step, 6 + step))
    shed = Image.new("RGBA", (W, step), SHED)
    for k in range(n):
        shed.alpha_composite(z(new[k]), (6 + k * step, 2))
    im.alpha_composite(shed, (0, 6 + 2 * step))
    y = 6 + 3 * step
    x = 6
    for key in READY_ON:
        c = by[key].copy()
        c.alpha_composite(by["machine-ready"])
        im.alpha_composite(z(c), (x, y))
        x += step
    for key in ("tapper-on-tree", "tapper-on-tree-heavy"):
        c = trunk()
        c.alpha_composite(by[key])
        im.alpha_composite(z(c), (x, y))
        x += step
    for key in ("shellfish-pot", "shellfish-pot-ready"):
        c = Image.new("RGBA", (16, 16), WATER)
        c.alpha_composite(by[key])
        im.alpha_composite(z(c), (x, y))
        x += step
    for k in range(n):
        im.alpha_composite(new[k], (6 + k * 20, 6 + 4 * step + 7))
    os.makedirs(REVIEW, exist_ok=True)
    out = next((a[6:] for a in sys.argv if a.startswith("--out=")), "ir15a-machines-3x.png")
    path = os.path.join(REVIEW, out)
    im.save(path)
    print("review", path)


if __name__ == "__main__":
    main()

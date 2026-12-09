"""IR14 review: the 11 mine rock nodes before (git HEAD, or --ref=<commit>) and after (the working
tree sheet) at 3x on a dark cave floor, then a row after at 3x on the farm green beside one farm
stone and one farm boulder for scale, then the 11 after at 1x on the cave floor, into
art-source/build/review/ir14a-rocks-3x.png (or --out=<name.png>).

    python3 art-source/nature-rocks/redraw/review_ir14.py [--ref=<commit>] [--out=<name.png>]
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
CAVE = (74, 62, 54, 255)
FARM = (120, 140, 70, 255)
REF = next((a[6:] for a in sys.argv if a.startswith("--ref=")), "HEAD")
SHEET = "art/nature/nature-rocks.png"
OBJ = os.path.join(ROOT, "art-source", "objects")


def cells(im, n):
    return [im.crop((k * 16, 0, k * 16 + 16, 16)) for k in range(n)]


def z(im, k=3):
    return im.resize((im.size[0] * k, im.size[1] * k), Image.NEAREST)


def main():
    with open(os.path.join(ROOT, "art", "nature", "nature-rocks.json")) as f:
        n = len(json.load(f)["names"])
    raw = subprocess.check_output(["git", "-C", ROOT, "show", f"{REF}:{SHEET}"])
    old = cells(Image.open(io.BytesIO(raw)).convert("RGBA"), n)
    new = cells(Image.open(os.path.join(ROOT, SHEET)).convert("RGBA"), n)
    stone = Image.open(os.path.join(OBJ, "stone-a.png")).convert("RGBA")
    boulder = Image.open(os.path.join(OBJ, "boulder-big-a.png")).convert("RGBA")
    step = 52
    W = 6 + n * step + 6
    farm_w = 6 + n * step + 4 * 3 + stone.size[0] * 3 + boulder.size[0] * 3 + 12
    W = max(W, farm_w)
    h_rows = 6 + 2 * step + 6
    farm_h = max(48, boulder.size[1] * 3) + 12
    im = Image.new("RGBA", (W, h_rows + farm_h + 30), CAVE)
    for k in range(n):
        im.alpha_composite(z(old[k]), (6 + k * step, 6))
        im.alpha_composite(z(new[k]), (6 + k * step, 6 + step))
    fy = h_rows
    farm = Image.new("RGBA", (W, farm_h), FARM)
    base = farm_h - 6
    for k in range(n):
        farm.alpha_composite(z(new[k]), (6 + k * step, base - 48))
    x = 6 + n * step + 6
    farm.alpha_composite(z(stone), (x, base - stone.size[1] * 3))
    x += stone.size[0] * 3 + 6
    farm.alpha_composite(z(boulder), (x, base - boulder.size[1] * 3))
    im.alpha_composite(farm, (0, fy))
    for k in range(n):
        im.alpha_composite(new[k], (6 + k * 20, fy + farm_h + 7))
    os.makedirs(REVIEW, exist_ok=True)
    out = next((a[6:] for a in sys.argv if a.startswith("--out=")), "ir14a-rocks-3x.png")
    path = os.path.join(REVIEW, out)
    im.save(path)
    print("review", path)


if __name__ == "__main__":
    main()

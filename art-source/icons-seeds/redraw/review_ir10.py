"""IR10 review: every cell of art/items/items-seeds.png before (origin/main, or --ref=<commit>)
and after (the working tree sheet) at 3x on the slot colour, then all 39 after at 1x, into
art-source/build/review/ir10-seeds-3x.png (or --out=<name.png>).

    python3 art-source/icons-seeds/redraw/review_ir10.py [--ref=<commit>] [--out=<name.png>]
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
SLOT = (232, 200, 150, 255)
REF = next((a[6:] for a in sys.argv if a.startswith("--ref=")), "origin/main")
SHEET = "art/items/items-seeds.png"


def cells(im, n):
    cols = im.size[0] // 16
    return [im.crop(((k % cols) * 16, (k // cols) * 16, (k % cols) * 16 + 16, (k // cols) * 16 + 16)) for k in range(n)]


def main():
    with open(os.path.join(ROOT, "art", "items", "items-seeds.json")) as f:
        n = len(json.load(f)["names"])
    raw = subprocess.check_output(["git", "-C", ROOT, "show", f"{REF}:{SHEET}"])
    old = cells(Image.open(io.BytesIO(raw)).convert("RGBA"), n)
    new = cells(Image.open(os.path.join(ROOT, SHEET)).convert("RGBA"), n)
    per, cw = 8, 2 * 48 + 12
    rows = (n + per - 1) // per
    top = rows * 54 + 8
    W = per * cw + 6
    im = Image.new("RGBA", (W, top + 2 * 20 + 6), SLOT)
    for k in range(n):
        x, y = 6 + (k % per) * cw, 6 + (k // per) * 54
        im.alpha_composite(old[k].resize((48, 48), Image.NEAREST), (x, y))
        im.alpha_composite(new[k].resize((48, 48), Image.NEAREST), (x + 50, y))
    for k in range(n):
        im.alpha_composite(new[k], (6 + (k % 20) * 20, top + 2 + (k // 20) * 20))
    os.makedirs(REVIEW, exist_ok=True)
    out = next((a[6:] for a in sys.argv if a.startswith("--out=")), "ir10-seeds-3x.png")
    path = os.path.join(REVIEW, out)
    im.save(path)
    print("review", path)


if __name__ == "__main__":
    main()

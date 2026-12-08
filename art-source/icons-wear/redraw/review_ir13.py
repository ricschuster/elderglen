"""IR13 review: the 21 single wear cells of `art/items/items-wear.png` before (git HEAD, or
--ref=<commit>) and after (the working tree sheet) at 3x on the slot colour, then the 21 after at
1x, then `art-source/icons-wear/pair-preview.png` (4 sample forged pairs) at 3x below, into
art-source/build/review/ir13a-wear-3x.png (or --out=<name.png>).

    python3 art-source/icons-wear/redraw/review_ir13.py [--ref=<commit>] [--out=<name.png>]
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
REF = next((a[6:] for a in sys.argv if a.startswith("--ref=")), "HEAD")
SHEET = "art/items/items-wear.png"
PREVIEW = os.path.join(ROOT, "art-source", "icons-wear", "pair-preview.png")


def cells(im, keep):
    cols = im.size[0] // 16
    return [im.crop(((k % cols) * 16, (k // cols) * 16, (k % cols) * 16 + 16, (k // cols) * 16 + 16)) for k in keep]


def main():
    with open(os.path.join(ROOT, "art", "items", "items-wear.json")) as f:
        names = json.load(f)["names"]
    keep = [k for k, n in enumerate(names) if "+" not in n]  # the 21 singles
    raw = subprocess.check_output(["git", "-C", ROOT, "show", f"{REF}:{SHEET}"])
    old = cells(Image.open(io.BytesIO(raw)).convert("RGBA"), keep)
    new = cells(Image.open(os.path.join(ROOT, SHEET)).convert("RGBA"), keep)
    m = len(new)
    per, cw = 6, 2 * 48 + 12
    rows = (m + per - 1) // per
    top = rows * 54 + 8
    W = per * cw + 6
    pv = Image.open(PREVIEW).convert("RGBA") if os.path.exists(PREVIEW) else None
    ph = pv.size[1] * 3 + 12 if pv else 0
    im = Image.new("RGBA", (W, top + 2 * 20 + 6 + ph), SLOT)
    for k in range(m):
        x, y = 6 + (k % per) * cw, 6 + (k // per) * 54
        im.alpha_composite(old[k].resize((48, 48), Image.NEAREST), (x, y))
        im.alpha_composite(new[k].resize((48, 48), Image.NEAREST), (x + 50, y))
    for k in range(m):
        im.alpha_composite(new[k], (6 + (k % 16) * 20, top + 2 + (k // 16) * 20))
    if pv:
        im.alpha_composite(pv.resize((pv.size[0] * 3, pv.size[1] * 3), Image.NEAREST), (6, top + 46))
    os.makedirs(REVIEW, exist_ok=True)
    out = next((a[6:] for a in sys.argv if a.startswith("--out=")), "ir13a-wear-3x.png")
    path = os.path.join(REVIEW, out)
    im.save(path)
    print("review", path)


if __name__ == "__main__":
    main()

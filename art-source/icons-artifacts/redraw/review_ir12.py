"""IR12 review: the artifacts sheet cells of one batch before (git HEAD, or --ref=<commit>) and after
(the working tree sheet) at 3x on the slot colour, then the batch after at 1x, into
art-source/build/review/ir12a-artifacts-3x.png (or --out=<name.png>). --batch=a is the first 21
cells, b the second 21, all every cell; --cells=0,21-41 picks cells by sheet index.

    python3 art-source/icons-artifacts/redraw/review_ir12.py [--batch=a|b|all] [--ref=<commit>] [--cells=<list>] [--out=<name.png>]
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
BATCH = next((a[8:] for a in sys.argv if a.startswith("--batch=")), "a")
SHEET = "art/items/items-artifacts.png"


def cells(im, n):
    cols = im.size[0] // 16
    return [im.crop(((k % cols) * 16, (k // cols) * 16, (k % cols) * 16 + 16, (k // cols) * 16 + 16)) for k in range(n)]


def main():
    with open(os.path.join(ROOT, "art", "items", "items-artifacts.json")) as f:
        n = len(json.load(f)["names"])
    keep = {"a": range(0, 21), "b": range(21, n), "all": range(n)}[BATCH]
    spec = next((a[8:] for a in sys.argv if a.startswith("--cells=")), None)
    if spec:
        keep = [k for part in spec.split(",") for k in (
            range(int(part.split("-")[0]), int(part.split("-")[-1]) + 1))]
    raw = subprocess.check_output(["git", "-C", ROOT, "show", f"{REF}:{SHEET}"])
    old = cells(Image.open(io.BytesIO(raw)).convert("RGBA"), n)
    new = cells(Image.open(os.path.join(ROOT, SHEET)).convert("RGBA"), n)
    old, new = [old[k] for k in keep], [new[k] for k in keep]
    m = len(new)
    per, cw = 6, 2 * 48 + 12
    rows = (m + per - 1) // per
    top = rows * 54 + 8
    W = per * cw + 6
    im = Image.new("RGBA", (W, top + 2 * 20 + 6), SLOT)
    for k in range(m):
        x, y = 6 + (k % per) * cw, 6 + (k // per) * 54
        im.alpha_composite(old[k].resize((48, 48), Image.NEAREST), (x, y))
        im.alpha_composite(new[k].resize((48, 48), Image.NEAREST), (x + 50, y))
    for k in range(m):
        im.alpha_composite(new[k], (6 + (k % 16) * 20, top + 2 + (k // 16) * 20))
    os.makedirs(REVIEW, exist_ok=True)
    out = next((a[6:] for a in sys.argv if a.startswith("--out=")), f"ir12{BATCH}-artifacts-3x.png")
    path = os.path.join(REVIEW, out)
    im.save(path)
    print("review", path)


if __name__ == "__main__":
    main()

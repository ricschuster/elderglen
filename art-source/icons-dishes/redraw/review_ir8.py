"""IR8 review: every dish icon before (origin/main, or --ref=<commit>) and after at 3x, then all
30 after at 1x and 2x on the slot colour, into art-source/build/review/ir8-dishes-3x.png
(or --out=<name.png>).

    python3 art-source/icons-dishes/redraw/review_ir8.py [--ref=<commit>] [--out=<name.png>]
"""
import io
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_dishes as dd  # noqa: E402
from iconmap import REVIEW, SLOT, px, rgba  # noqa: E402

ROOT = dd.ROOT
REF = next((a[6:] for a in sys.argv if a.startswith("--ref=")), "origin/main")


def before(name):
    try:
        raw = subprocess.check_output(["git", "-C", ROOT, "show", f"{REF}:art-source/icons-dishes/{name}.png"],
                                      stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return None
    return px.read_indexed(io.BytesIO(raw))


def main():
    built = dd.build()
    names = list(built)
    per, cw = 6, 2 * 48 + 14  # a pair (before, after) per cell
    rows = (len(names) + per - 1) // per
    top = rows * 54 + 8
    W = per * cw + 6
    im = Image.new("RGBA", (W, top + 24 + 2 * 34 + 4), SLOT)
    for k, n in enumerate(names):
        x, y = 6 + (k % per) * cw, 6 + (k // per) * 54
        b = before(n)
        if b is not None:
            im.alpha_composite(rgba(b).resize((48, 48), Image.NEAREST), (x, y))
        im.alpha_composite(rgba(built[n]).resize((48, 48), Image.NEAREST), (x + 50, y))
    for k, n in enumerate(names):
        g = rgba(built[n])
        im.alpha_composite(g, (6 + (k % 30) * 18, top + 4))
        im.alpha_composite(g.resize((32, 32), Image.NEAREST), (6 + (k % 15) * 36, top + 24 + (k // 15) * 34))
    im = im.crop((0, 0, max(W, 6 + 30 * 18), top + 24 + 2 * 34 + 4))
    os.makedirs(REVIEW, exist_ok=True)
    out = next((a[6:] for a in sys.argv if a.startswith("--out=")), "ir8-dishes-3x.png")
    path = os.path.join(REVIEW, out)
    im.save(path)
    print("review", path)


if __name__ == "__main__":
    main()

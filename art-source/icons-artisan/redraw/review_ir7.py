"""IR7 review: every artisan icon before (origin/main) and after at 3x, then all 43 after at 1x
and 2x on the slot colour, into art-source/build/review/ir7-artisan-3x.png.

    python3 art-source/icons-artisan/redraw/review_ir7.py
"""
import io
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_artisan as da  # noqa: E402
from iconmap import REVIEW, SLOT, px, rgba  # noqa: E402

ROOT = da.ROOT


def before(name):
    try:
        raw = subprocess.check_output(["git", "-C", ROOT, "show", f"origin/main:art-source/icons-artisan/{name}.png"],
                                      stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return None
    return px.read_indexed(io.BytesIO(raw))


def main():
    built = da.build()
    names = list(built)
    per, cw = 8, 2 * 48 + 14  # a pair (before, after) per cell
    rows = (len(names) + per - 1) // per
    top = rows * 54 + 8
    W = per * cw + 6
    im = Image.new("RGBA", (W, top + 2 * 44 + 10), SLOT)
    for k, n in enumerate(names):
        x, y = 6 + (k % per) * cw, 6 + (k // per) * 54
        b = before(n)
        if b is not None:
            im.alpha_composite(rgba(b).resize((48, 48), Image.NEAREST), (x, y))
        im.alpha_composite(rgba(built[n]).resize((48, 48), Image.NEAREST), (x + 50, y))
    # all 43 after at 1x, then at 2x
    for k, n in enumerate(names):
        g = rgba(built[n])
        im.alpha_composite(g, (6 + k * 18, top + 4))
        im.alpha_composite(g.resize((32, 32), Image.NEAREST), (6 + (k % 22) * 36, top + 24 + (k // 22) * 34))
    im = im.crop((0, 0, max(W, 6 + 43 * 18), top + 24 + 2 * 34 + 4))
    os.makedirs(REVIEW, exist_ok=True)
    path = os.path.join(REVIEW, "ir7-artisan-3x.png")
    im.save(path)
    print("review", path)


if __name__ == "__main__":
    main()

"""IR9 review: every redrawn mineral icon before (origin/main, or --ref=<commit>) and after at 3x,
then all 69 icons of the sheet at 1x and 2x on the slot colour (the redrawn and the old half
together), into art-source/build/review/ir9a-minerals-3x.png (or --out=<name.png>).

    python3 art-source/icons-minerals/redraw/review_ir9.py [--ref=<commit>] [--out=<name.png>] [--gems]

`--gems` keeps the before and after rows to the IR9b half (`draw_gems.py`).
"""
import io
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_minerals as dm  # noqa: E402

ROOT = dm.K.ROOT
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-materials", "redraw"))
from iconmap import REVIEW, SLOT, px, rgba  # noqa: E402

REF = next((a[6:] for a in sys.argv if a.startswith("--ref=")), "origin/main")


def before(name):
    try:
        raw = subprocess.check_output(["git", "-C", ROOT, "show", f"{REF}:art-source/icons-minerals/icon-{name}.png"],
                                      stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return None
    return px.read_indexed(io.BytesIO(raw))


def main():
    built = dm.build()
    names = list(built)
    if "--gems" in sys.argv:  # IR9b: only the second half in the before and after rows
        from draw_gems import GEMS
        names = [n for n in names if n in GEMS]
    keys = sorted(f[5:-4] for f in os.listdir(dm.OUT) if f.startswith("icon-") and f.endswith(".png"))
    sheet = {k: built.get(k, px.read_indexed(os.path.join(dm.OUT, f"icon-{k}.png"))) for k in keys}
    per, cw = 6, 2 * 48 + 14  # a pair (before, after) per cell
    rows = (len(names) + per - 1) // per
    top = rows * 54 + 8
    per1 = 35
    r1 = (len(keys) + per1 - 1) // per1
    W = max(per * cw + 6, 6 + per1 * 36)
    H = top + r1 * 18 + 6 + r1 * 34 + 6
    im = Image.new("RGBA", (W, H), SLOT)
    for k, n in enumerate(names):
        x, y = 6 + (k % per) * cw, 6 + (k // per) * 54
        b = before(n)
        if b is not None:
            im.alpha_composite(rgba(b).resize((48, 48), Image.NEAREST), (x, y))
        im.alpha_composite(rgba(built[n]).resize((48, 48), Image.NEAREST), (x + 50, y))
    for k, n in enumerate(keys):
        g = rgba(sheet[n])
        im.alpha_composite(g, (6 + (k % per1) * 18, top + (k // per1) * 18))
        im.alpha_composite(g.resize((32, 32), Image.NEAREST), (6 + (k % per1) * 36, top + r1 * 18 + 6 + (k // per1) * 34))
    os.makedirs(REVIEW, exist_ok=True)
    out = next((a[6:] for a in sys.argv if a.startswith("--out=")), "ir9a-minerals-3x.png")
    path = os.path.join(REVIEW, out)
    im.save(path)
    print("review", path)


if __name__ == "__main__":
    main()

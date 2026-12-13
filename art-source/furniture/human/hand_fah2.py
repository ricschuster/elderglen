"""FAh2 (note 130): soften the quilt patch band on the human oak bed.

FAh put four loud patches across the foot of the quilt (a near white pink, a darkest red fill,
solid dark seams). Here the band is laid again from the pictures as committed at `FAH` (read
with `git show`): the quilt's own madder steps only, 2 and 3 (one step apart, no lighter and no
darker fills), seams a single broken step 1 stitch line staggered from seam to seam, a few
hand placed stitch dots, the hem a step 1 shadow. Nothing outside the band changes.

    python3 art-source/furniture/human/hand_fah2.py [--view] [--review]

`--view` writes 8x crops to `FAH2_VIEW`; `--review` writes `fah2-beds.png` (4x, FAh above FAh2).
"""
import os
import subprocess
import sys
from io import BytesIO

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fah as fah  # noqa: E402
import hand_far as far  # noqa: E402
from hand_fa2 import px  # noqa: E402

FAH = "7d56fc08"  # the commit holding the FAh pictures
VIEW = os.environ.get("FAH2_VIEW", os.path.join(far.REVIEW_DIR, "fah2-crops"))
NAMES = ("oak-bed-0", "oak-bed-1")


def fah_pic(name):
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), far.ROOT)
    data = subprocess.run(["git", "show", f"{FAH}:{rel}"], cwd=far.ROOT, check=True,
                          capture_output=True).stdout
    return np.array(Image.open(BytesIO(data)))


# patches 6, 6, 5 and 4 wide, a seam column between; rows from the quilt's lit fold down to
# the hem. Steps: 2 is the quilt's own red, 3 one lit step, 1 the stitch and hem shade.
HEM = [
    "222222" "2" "333333" "2" "22222" "2" "3333",
    "222222" "1" "333333" "1" "22222" "1" "3333",
    "222122" "2" "333233" "2" "22212" "2" "3323",
    "222222" "1" "333333" "1" "22222" "1" "3333",
    "222222" "2" "333333" "2" "22222" "2" "3333",
    "122122" "1" "223322" "1" "12212" "1" "2232",
    "111111" "1" "111111" "1" "11111" "1" "1111",
]
DOTS = [(7, 2), (14, 3), (20, 1), (24, 4), (9, 4)]  # stitch dots: column in the band, row


def bed(name):
    a = fah_pic(name).copy()
    if name == "oak-bed-0":
        x0, y0, rows = 4, 38, HEM
    else:
        rows = HEM[:4] + HEM[5:]
        x0, y0 = 1, 36
    pic = fah.Pic(a)
    pic.run("on fruit\n")
    for i, r in enumerate(rows):
        r = r if name == "oak-bed-0" else r[0] * 3 + r
        for dx, ch in enumerate(r):
            pic.put(x0 + dx, y0 + i, "fruit", ch)
    off = 0 if name == "oak-bed-0" else 3
    for dx, dy in DOTS:
        if name == "oak-bed-1" and dy >= 4:
            dy -= 1
        pic.put(x0 + off + dx, y0 + dy, "fruit", "1")
    return pic.a


def main():
    built = {n: bed(n) for n in NAMES}
    for n, a in built.items():
        path = os.path.join(HERE, n + ".png")
        old = px.read_indexed(path)
        px.write_indexed(a.astype(old.dtype), path)
    print("wrote", len(built))
    if "--view" in sys.argv:
        far.VIEW = VIEW
        far.view(built)
    if "--review" in sys.argv:
        before = {n: fah_pic(n) for n in NAMES}
        out = Image.new("RGBA", (4 * 200 + 24, 2 * (76 * 4 + 12) + 12), (50, 46, 44, 255))
        y = 12
        for src in (before, built):
            out.alpha_composite(far.big(far.floor_strip(src, list(NAMES), 200), 4), (12, y))
            y += 76 * 4 + 12
        out.save(os.path.join(far.REVIEW_DIR, "fah2-beds.png"))
        print("review fah2-beds.png")


if __name__ == "__main__":
    main()

"""gift-hand: the hand pass over the keepsakes and ribbons, judged enlarged and at game size.

Each entry patches the seeded picture: (x, y, rows); a space leaves the pixel, '.' clears it,
the other characters are the picture's own material inks (gift_common.SETS). Some pictures
that did not read at all were redrawn whole (REDRAWN), which replaces the seed.
Run from the repo root, after the seed; after it the PNGs are the source:
    python3 art-source/gifts/gift-seed.py && python3 art-source/gifts/gift-hand.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gift_common import SETS, ink, picture, px  # noqa: E402
from keepsakes_a import PICS as A  # noqa: E402
from keepsakes_b import PICS as B  # noqa: E402
from ribbons import PICS as R  # noqa: E402
from hand_marks import EDITS, REDRAWN  # noqa: E402


def main():
    pictures = [(f"furniture-{who}-token", f"{who}-token", v) for who, v in {**A, **B}.items()]
    pictures += [(f"icon-{who}-ribbon", f"{who}-ribbon", v) for who, v in R.items()]
    for name, gift, mats_rows in pictures:
        mats, rows = REDRAWN.get(gift, mats_rows)
        a = picture(mats, rows)
        keys = {c: ink(m, s) for chars, m in zip(SETS, mats.split()) for s, c in enumerate(chars)}
        for x, y, patch in EDITS.get(gift, []):
            for dy, row in enumerate(patch):
                for dx, c in enumerate(row):
                    if c != " ":
                        a[y + dy, x + dx] = 0 if c == "." else keys[c]
        px.write_indexed(a, os.path.join(HERE, name + ".png"))
    subprocess.check_call([sys.executable, os.path.join(HERE, "gift-seed.py"), "--sheets"])


if __name__ == "__main__":
    main()

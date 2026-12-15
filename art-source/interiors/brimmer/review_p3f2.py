"""P3f2 (note 136): the six new seeded pieces at 4x on mid plaster, and each table beside a 16x32 chair and a
human for scale. Writes `art-source/build/review/p3f2-seed.png`.

    python3 art-source/interiors/brimmer/review_p3f2.py
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "review", "p3f2-seed.png")
NAMES = ["settle-2", "kitchen-bench-5", "smithy-table", "hatter-table", "young-table", "rag-runner"]
TABLES = ["smithy-table", "hatter-table", "young-table"]
BG, Z = (176, 150, 120, 255), 4


def g(n):
    return Image.open(os.path.join(HERE, n + ".png")).convert("RGBA")


def big(im):
    return im.resize((im.width * Z, im.height * Z), Image.NEAREST)


def main():
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    chair = g("turned-chair")
    out = Image.new("RGBA", (1000, 1000), BG)
    x, y = 16, 16
    for n in NAMES:  # row 1 and 2: every piece alone
        im = big(g(n))
        if x + im.width > 990:
            x, y = 16, y + 140
        out.alpha_composite(im, (x, y))
        x += im.width + 24
    y = 16 + 140 * 2 + 40
    x = 16
    for n in TABLES:  # each table with a chair and a human
        for im, dx, dy in ((human, 0, -4 * 4), (chair, 20, 0), (g(n), 40, 0)):
            out.alpha_composite(big(im), (x + dx * Z, y + dy + 4 * 0))
        x += (40 + 48 + 6) * Z
        if x > 700:
            x, y = 16, y + 160
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.crop((0, 0, 1000, y + 160)).save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()

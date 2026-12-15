"""P3f3 (note 136): before (the P3f2 seed, read from git HEAD of the seed commit) and after for the six shape
passed pieces at 4x on mid plaster; each table beside the turned chair and a human for scale.
Writes `art-source/build/review/p3f3-before-after.png`.

    python3 art-source/interiors/brimmer/review_p3f3.py
"""
import io
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "review", "p3f3-before-after.png")
SEED = "e65692ed"  # P3f2 seed commit
NAMES = ["settle-2", "kitchen-bench-5", "smithy-table", "hatter-table", "young-table", "rag-runner"]
TABLES = ["smithy-table", "hatter-table", "young-table"]
BG, Z = (176, 150, 120, 255), 4


def after(n):
    return Image.open(os.path.join(HERE, n + ".png")).convert("RGBA")


def before(n):
    rel = os.path.relpath(os.path.join(HERE, n + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{SEED}:{rel}"], cwd=ROOT, check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(data)).convert("RGBA")


def big(im):
    return im.resize((im.width * Z, im.height * Z), Image.NEAREST)


def main():
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    chair = after("turned-chair")
    out = Image.new("RGBA", (1200, 1200), BG)
    y = 16
    for pick in (before, after):  # rows 1 to 4: every piece alone, before then after
        x, ry = 16, y
        for n in NAMES:
            im = big(pick(n))
            if x + im.width > 1190:
                x, ry = 16, ry + 140
            out.alpha_composite(im, (x, ry))
            x += im.width + 24
        y = ry + 150
    for pick in (before, after):  # each table with a chair and a human
        x = 16
        for n in TABLES:
            for im, dx, dy in ((human, 0, -4 * 4), (chair, 20, 0), (pick(n), 40, 0)):
                out.alpha_composite(big(im), (x + dx * Z, y + dy))
            x += (40 + 48 + 6) * Z
        y += 160
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.crop((0, 0, 1200, y)).save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()

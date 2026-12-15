"""P3a (note 136): the new Brimmer signature pieces at 4x on warm plaster with the game ground shadow,
a human and a Brimmer beside for size. Writes `art-source/build/review/p3a-seed.png`.

    python3 art-source/interiors/brimmer/review_p3a.py
"""
import importlib.util
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402
import review_shadow as rs  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "review", "p3a-seed.png")
Z, W = 4, 1500


def main():
    s = importlib.util.spec_from_file_location("sig", os.path.join(HERE, "seed_signature.py"))
    sig = importlib.util.module_from_spec(s)
    s.loader.exec_module(sig)
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-curls-short-front"])
    pieces = [(n, Image.open(os.path.join(HERE, n + ".png")).convert("RGBA")) for n in sig.NAMES]
    items = [(None, human), (None, brim)] + pieces
    rows, cur, cw = [], [], 20
    for it in items:
        iw = it[1].width * Z + 16
        if cw + iw > W - 20:
            rows.append(cur)
            cur, cw = [], 20
        cur.append(it)
        cw += iw
    rows.append(cur)
    rh = 48 * Z + 30
    out = Image.new("RGBA", (W, rh * len(rows)), (214, 190, 156, 255))  # warm plaster
    for r, row in enumerate(rows):
        x, gy = 20, r * rh + 48 * Z + 14
        for n, im in row:
            size = rs.figure_size() if n is None else rs.prop_size(im.width)
            rs.under(out, x + im.width * Z / 2, gy, tuple(v * Z for v in size), "dirt", 1)
            out.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (x, gy - im.height * Z))
            x += im.width * Z + 16
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}: {len(pieces)} pieces + human + Brimmer")


if __name__ == "__main__":
    main()

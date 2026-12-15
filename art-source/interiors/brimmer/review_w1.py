"""W1 (note 136, "W: Brimmer windows"): the three Brimmer windows, day and night, at 4x hung on a top wall
strip (plaster for the round ones, timber for the timber one), a run of four `timber-window` side by side, a
human and a Brimmer on the game ground shadow, and the hatter's outside window beside for comparison.
Writes `art-source/build/review/w1-windows.png`.

    python3 art-source/interiors/brimmer/review_w1.py
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "placed-machines", "redraw"))
import keyframe_farmhouse as kf  # noqa: E402
import px  # noqa: E402
import review_shadow as rs  # noqa: E402

REV = os.path.join(ROOT, "art-source", "build", "review")
OUT = os.path.join(REV, "w1-windows.png")
FUR = os.path.join(ROOT, "art-source", "furniture", "brimmer")
Z, TILES, TOP = 4, 12, 10   # zoom, strip width in tiles, window cell top on the 48 px wall (as the keyframes)
PAL = px.variant_palette("home")


def pic(n):
    return Image.fromarray(px.to_rgba(px.read_indexed(os.path.join(FUR, n + ".png")), PAL), "RGBA")


def wall(face, hangs):
    """A 12 tile top wall strip (48 high) plus 24 px of floor; `hangs` is {tile: picture}."""
    f = Image.fromarray(px.to_rgba(px.read_indexed(os.path.join(HERE, face + ".png")), PAL), "RGBA")
    im = Image.new("RGBA", (TILES * 16, 48 + 24), (0, 0, 0, 255))
    for c in range(TILES):
        im.paste(f, (c * 16, 0))
    im.paste(Image.new("RGBA", (TILES * 16, 24), (176, 138, 98, 255)), (0, 48))
    for c, p in hangs.items():
        im.alpha_composite(p, (c * 16, TOP))
    return im


def main():
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-curls-short-front"])
    r, p, t, t1 = pic("round-window-0"), pic("round-window-painted-0"), pic("timber-window-0"), pic("timber-window-1")
    rn, pn, tn, tn1 = (pic("round-window-0-night"), pic("round-window-painted-0-night"),
                       pic("timber-window-0-night"), pic("timber-window-1-night"))
    plaster = wall("bface-plain-0", {1: r, 3: p, 5: rn, 7: pn})
    timber = wall("tface-plain-0", {0: t, 1: tn, 3: t, 4: t1, 5: t, 6: t1, 8: tn, 9: tn1, 10: tn, 11: tn1})
    gap = 8
    strips = []
    for i, s in enumerate((plaster, timber)):
        fig = [(human, 9), (brim, 10)] if i == 0 else [(human, 2), (brim, 7)]
        big = s.resize((s.width * Z, s.height * Z), Image.NEAREST)
        for im, c in fig:
            cx = c * 16 + 8
            rs.under(big, cx * Z, 70 * Z, tuple(v * Z for v in rs.figure_size()), "dirt", 1)
            big.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST),
                                (cx * Z - im.width * Z // 2, 70 * Z - im.height * Z))
        strips.append(big)
    # the hatter's outside window from the 3x variety review, taken to 1x and again to 4x
    src = Image.open(os.path.join(REV, "mb3-brimmer-variety-3x.png")).convert("RGBA")
    crop = src.crop((2340, 489, 2440, 561)).resize((100 // 3, 72 // 3), Image.NEAREST)
    crop = crop.resize((crop.width * Z, crop.height * Z), Image.NEAREST)
    W = strips[0].width + crop.width + 3 * gap
    H = strips[0].height + strips[1].height + 3 * gap
    out = Image.new("RGBA", (W, H), (60, 50, 44, 255))
    out.paste(strips[0], (gap, gap))
    out.paste(strips[1], (gap, 2 * gap + strips[0].height))
    out.paste(crop, (strips[0].width + 2 * gap, gap))
    os.makedirs(REV, exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")


if __name__ == "__main__":
    main()

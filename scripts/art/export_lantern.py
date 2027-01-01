#!/usr/bin/env python3
"""export_lantern: the inn's game boxes (notes 157 and 171) from art-source/ into art/.

For each box a sheet of the cabinet's six frames and one of its item icon, which load with the
farm's art; for the lantern box also every picture of the shadow play (mixed sizes in one sheet,
each cut to its size by the name file's "sizes"). The play's keys carry `lb-` so they never meet
another family's. One look all year, on the home palette. The Runaway Cart's own pictures are
`export_cart.py`'s.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_glimpse as glimpse  # noqa: E402

px = glimpse.px
PLAY = os.path.join(glimpse.SRC, "lantern-box", "play")


def rgba(path, pal):
    return px.to_rgba(px.read_indexed(path), pal)


def cabinet(pal, src, piece, family, name):
    """A box's cabinet and item icon: `<piece>-0` to `-5` and `icon-<piece>` in `src`."""
    frames = [rgba(os.path.join(src, f"{piece}-{n}.png"), pal) for n in range(6)]
    names = [f"{piece}-{n}" for n in range(6)]
    glimpse.write(family, f"{name}-cabinet", np.concatenate(frames, axis=1), (32, 48), names,
                  anchors={n: [16, 47] for n in names})

    icon = rgba(os.path.join(src, f"icon-{piece}.png"), pal)
    glimpse.write(family, f"{name}-icon", icon, (16, 16), [f"furniture-icon-{piece}"])


def main():
    pal = px.variant_palette("home")
    src = os.path.join(glimpse.SRC, "lantern-box")
    cabinet(pal, src, "lantern-box", "lantern", "lantern")
    # Not under art/cart/: those sheets load only when that box is opened.
    cabinet(pal, os.path.join(glimpse.SRC, "runaway-cart", "box"), "cart-box", "cartbox", "cart-box")

    files = sorted(f for f in os.listdir(PLAY) if f.endswith(".png"))
    pics = [rgba(os.path.join(PLAY, f), pal) for f in files]
    keys = ["lb-" + f[:-4] for f in files]
    cw = max(p.shape[1] for p in pics)
    ch = max(p.shape[0] for p in pics)
    cols = min(16, len(pics))
    rows = (len(pics) + cols - 1) // cols
    sheet = np.zeros((rows * ch, cols * cw, 4), dtype=np.uint8)
    for n, p in enumerate(pics):
        x, y = (n % cols) * cw, (n // cols) * ch
        sheet[y:y + p.shape[0], x:x + p.shape[1]] = p
    glimpse.write("lantern", "lantern-play", sheet, (cw, ch), keys,
                  sizes={k: [p.shape[1], p.shape[0]] for k, p in zip(keys, pics)})


if __name__ == "__main__":
    main()

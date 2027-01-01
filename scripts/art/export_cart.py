#!/usr/bin/env python3
"""export_cart: The Runaway Cart's sheets (note 171) from art-source/runaway-cart/ into art/cart/.

The sheets hold the pictures of play/, things/ and scenery/, and the top bar icons of box/.
And the name board of box/. They are grouped by size, so a grid wastes little; each picture is cut to its own size by the
name file's "sizes". Every key carries `rc-`. They are on the shared palette, as the sources
are, and are loaded only when the box is opened (`src/scenes/cart-art.ts`).
Run again after a source picture changes: `python3 scripts/art/export_cart.py`.
"""
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_glimpse as glimpse  # noqa: E402

px = glimpse.px
SRC = os.path.join(glimpse.SRC, "runaway-cart")
# Of box/, the top bar and the title's name board: the cabinet and its icon are the inn's.
BAR = ("icon-life", "icon-carrot", "icon-pie", "mark-", "sign")


def sources():
    out = {}
    for folder in ("play", "things", "scenery", "box"):
        for f in sorted(glob.glob(os.path.join(SRC, folder, "*.png"))):
            name = os.path.basename(f)[:-4]
            if folder == "box" and not name.startswith(BAR):
                continue
            out[name] = px.to_rgba(px.read_indexed(f))
    return out


def group(name, w, h):
    if name == "sign":
        return "sign"
    if w >= 384 and h > 140:
        return "screens"
    if w >= 256:
        return "strips"
    if name.startswith("wheel-rim"):
        return "wheels"
    if w > 32 or h > 32:
        return "pieces"
    return "small"


def main():
    groups = {}
    for name, a in sources().items():
        groups.setdefault(group(name, a.shape[1], a.shape[0]), []).append((name, a))
    for g, items in sorted(groups.items()):
        cw = max(a.shape[1] for _, a in items)
        ch = max(a.shape[0] for _, a in items)
        cols = min(len(items), max(1, 2048 // cw))
        rows = (len(items) + cols - 1) // cols
        sheet = np.zeros((rows * ch, cols * cw, 4), dtype=np.uint8)
        for n, (_, a) in enumerate(items):
            x, y = (n % cols) * cw, (n // cols) * ch
            sheet[y:y + a.shape[0], x:x + a.shape[1]] = a
        keys = ["rc-" + name for name, _ in items]
        glimpse.write("cart", "cart-" + g, sheet, (cw, ch), keys,
                      sizes={k: [a.shape[1], a.shape[0]] for k, (_, a) in zip(keys, items)})


if __name__ == "__main__":
    main()

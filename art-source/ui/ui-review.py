#!/usr/bin/env python3
"""ui-review: review images of the UI pieces (note 124), `home` palette.

  build/review/ui-<tag>-pieces-8x.png  every piece at 8x with its key
  build/review/ui-<tag>-mock-4x.png    a 240 by 135 mock screen at 4x: a panel with tabs,
                                       slots holding item icons, buttons, an inset, a
                                       tooltip, the dialogue box with its initial, portrait
                                       well and name plate, and the HUD clock and energy bar
                                       over the farm; text in Jersey 10 at the kit's sizes

The nine slices are drawn as U3 should: corners as they are, edges and middle tiled.

    python3 art-source/ui/ui-review.py [--tag u2]
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
ROOT = os.path.join(SRC, "..")
sys.path.insert(0, os.path.join(SRC, "tools"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "art"))
import px  # noqa: E402
from export_glimpse import UI  # noqa: E402  (key, nine slice [left, right, top, bottom])

PAL = px.variant_palette("home")
FONT = os.path.join(ROOT, "public", "fonts", "Jersey10-Regular.ttf")
INK = (41, 20, 24)


def piece(key):
    return px.to_rgba(px.read_indexed(os.path.join(HERE, key + ".png")), PAL)


def sheet_cell(sheet, key):
    png = os.path.join(ROOT, "art", sheet + ".png")
    meta = json.load(open(png[:-4] + ".json"))
    cw, ch = meta["cell"]
    img = np.array(Image.open(png).convert("RGBA"))
    k = meta["names"].index(key)
    cols = img.shape[1] // cw
    return img[(k // cols) * ch:(k // cols + 1) * ch, (k % cols) * cw:(k % cols + 1) * cw]


def paste(canvas, rgba, x, y):
    h, w = min(rgba.shape[0], canvas.shape[0] - y), min(rgba.shape[1], canvas.shape[1] - x)
    rgba = rgba[:h, :w]
    m = rgba[:, :, 3] > 0
    canvas[y:y + h, x:x + w][m] = rgba[:, :, :3][m]


def tile(src, w, h):
    sh, sw = src.shape[:2]
    return np.tile(src, (-(-h // sh), -(-w // sw), 1))[:h, :w]


def nine(key, w, h):
    """A nine slice of `key` at w by h: corners kept, edges and middle tiled."""
    s = piece(key)
    l, r, t, bm = dict(UI)[key]
    H, W = s.shape[:2]
    out = np.zeros((h, w, 4), np.uint8)
    xs = [(0, l, 0, l), (l, W - r, l, w - r), (W - r, W, w - r, w)]
    ys = [(0, t, 0, t), (t, H - bm, t, h - bm), (H - bm, H, h - bm, h)]
    for sy0, sy1, dy0, dy1 in ys:
        for sx0, sx1, dx0, dx1 in xs:
            out[dy0:dy1, dx0:dx1] = tile(s[sy0:sy1, sx0:sx1], dx1 - dx0, dy1 - dy0)
    return out


def pieces(tag, out):
    keys = [k for k, _ in UI]
    z, cw, ch = 8, 300, 290  # pitch in screen pixels: a 32 pixel piece at 8x and its key
    cols = 6
    rows = -(-len(keys) // cols)
    img = Image.new("RGB", (cols * cw, rows * ch), (60, 70, 60))
    a = np.array(img)
    for i, k in enumerate(keys):
        s = piece(k)
        x, y = (i % cols) * cw + 8, (i // cols) * ch + 8
        big = s.repeat(z, 0).repeat(z, 1)
        paste(a, big, x, y)
    img = Image.fromarray(a)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 20)
    for i, k in enumerate(keys):
        x, y = (i % cols) * cw + 8, (i // cols) * ch + 8
        h = piece(k).shape[0] * z
        d.text((x, y + h + 2), k, font=f, fill=(240, 236, 220))
    img.save(os.path.join(out, f"ui-{tag}-pieces-8x.png"))


def mock(tag, out):
    W, H = 240, 135
    a = np.zeros((H, W, 3), np.uint8)
    meta = json.load(open(os.path.join(ROOT, "art", "ground", "ground-grass-spring.json")))
    full = next((n for n in meta["names"] if n.endswith(("-full", "-fill", "-inner", "-centre"))),
                meta["names"][-1])
    a[:] = tile(sheet_cell("ground/ground-grass-spring", full)[:, :, :3], W, H)
    paste(a, sheet_cell("trees/trees-spring", "tree-oak-grown-spring"), 0, 2)
    paste(a, sheet_cell("trees/trees-spring", "tree-birch-grown-spring"), 196, 40)
    T = []  # text: (x, y, text, size, colour) in art pixels, size in screen px

    # HUD: the clock top right, the energy bar right.
    paste(a, nine("ui-clock", 52, 30), 186, 2)
    paste(a, piece("ui-dial"), 192, 8)
    T += [(210, 6, "Spr 12", 20, INK), (210, 16, "9:40", 20, INK)]
    paste(a, nine("ui-energy-frame", 10, 52), 226, 36)
    fill = tile(piece("ui-energy-fill"), 4, 30)
    paste(a, fill, 229, 36 + 52 - 4 - 30)
    paste(a, nine("ui-energy-frame", 10, 52), 214, 36)
    paste(a, tile(piece("ui-energy-low"), 4, 8), 217, 36 + 52 - 4 - 8)

    # The menu: tabs (off behind, on in front), the panel, the close.
    px0, py0, pw, ph = 30, 14, 160, 74
    for i in (1, 2, 3):
        paste(a, nine("ui-tab-off", 20, 16), px0 + 14 + i * 22, py0 - 10)
    paste(a, nine("ui-panel", pw, ph), px0, py0)
    paste(a, nine("ui-tab-on", 20, 22), px0 + 14, py0 - 12)  # bottom 3 rows on panel rows 7 to 9
    paste(a, piece("ui-close"), px0 + pw - 14, py0 + 2)
    # Slots: three icons, the second selected, the fifth hovered.
    icons = [("items/items-crops", "icon-parsnip"), ("items/items-crops", "icon-tomato"),
             ("items/items-crops", "icon-pumpkin")]
    for i in range(7):
        k = "ui-slot-selected" if i == 1 else "ui-slot-hover" if i == 4 else "ui-slot"
        x, y = px0 + 12 + i * 17, py0 + 12
        paste(a, piece(k), x, y)
        if i < 3:
            paste(a, sheet_cell(*icons[i]), x, y)
    T.append((px0 + 12 + 17 + 10, py0 + 22, "5", 20, (250, 246, 232)))
    # The tooltip under the hovered slot.
    paste(a, nine("ui-tooltip", 46, 13), px0 + 12 + 4 * 17 + 6, py0 + 30)
    T.append((px0 + 12 + 4 * 17 + 9, py0 + 32, "An empty slot", 20, INK))
    # Buttons.
    for i, (k, label) in enumerate((("ui-button", "Sort"), ("ui-button-pressed", "Craft"),
                                    ("ui-button-danger", "Trash"),
                                    ("ui-button-disabled", "Gift"))):
        x, y = px0 + 12 + i * 26, py0 + 50
        paste(a, nine(k, 24, 14), x, y)
        T.append((x + 4, y + 3 + (k == "ui-button-pressed"), label, 20,
                  (120, 112, 120) if k == "ui-button-disabled" else INK))
    # An inset list with hearts and boxes, and a disabled button.
    ix = px0 + 118
    paste(a, nine("ui-inset", 32, 36), ix, py0 + 30)
    T += [(ix + 3, py0 + 32, "Willa", 20, INK), (ix + 3, py0 + 49, "Oren", 20, (100, 92, 86))]
    for k in range(4):
        h = "ui-heart-full" if k < 2 else "ui-heart-empty"
        paste(a, piece(h), ix + 3 + k * 7, py0 + 40)
        paste(a, piece("ui-heart-grey"), ix + 3 + k * 7, py0 + 57)
    paste(a, piece("ui-box-ticked"), ix + 23, py0 + 32)
    paste(a, piece("ui-box-open"), ix + 23, py0 + 49)
    T.append((px0 + 12, py0 + 34, "Pack 3 / 24", 20, INK))

    # The dialogue box across the bottom, the portrait well and name plate on the right.
    dx, dy, dw, dh = 4, 92, 180, 41
    paste(a, nine("ui-dialogue", dw, dh), dx, dy)
    paste(a, piece("ui-initial"), dx + 11, dy + 11)
    # The first letter: bright vellum with a dark ink stroke, centred on the initial.
    T += [(dx + 18, dy + 18, "W", 40, (247, 242, 225), "mm", 2),
          (dx + 28, dy + 11, "ell met, neighbour. The spring", 20, INK),
          (dx + 28, dy + 18, "rain has the parsnips up early;", 20, INK),
          (dx + 11, dy + 26, "bring me one when they swell.", 20, INK)]
    paste(a, nine("ui-portrait-well", 34, 28), 192, 90)
    paste(a, nine("ui-nameplate", 44, 14), 187, 120)
    T.append((187 + 22, 120 + 7, "Willa", 20, INK, "mm"))  # centred on the plate

    img = Image.fromarray(a.repeat(4, 0).repeat(4, 1))
    d = ImageDraw.Draw(img)
    for x, y, s, size, col, *opt in T:  # opt: anchor, ink stroke width
        anchor, stroke = (opt + [None, 0])[:2] if opt else (None, 0)
        d.text((x * 4, y * 4), s, font=ImageFont.truetype(FONT, size), fill=col,
               anchor=anchor, stroke_width=stroke, stroke_fill=INK)
    img.save(os.path.join(out, f"ui-{tag}-mock-4x.png"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="u2")
    a = ap.parse_args()
    out = os.path.join(SRC, "build", "review")
    os.makedirs(out, exist_ok=True)
    pieces(a.tag, out)
    mock(a.tag, out)
    print(f"wrote build/review/ui-{a.tag}-pieces-8x.png and ui-{a.tag}-mock-4x.png")


if __name__ == "__main__":
    main()

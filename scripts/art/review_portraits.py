#!/usr/bin/env python3
"""review_portraits: portraits side by side for the owner's look.

  python3 scripts/art/review_portraits.py [--sizes | --all] <out.png> <id> [<id> ...]

Each on the panels' vellum at 8x, then at twice and once size, then all of them as flat grey shapes at 4x.
With --sizes, four to a row: 4x, 2x and once size, and the Social list's 48 pixel crop.
With --all, six to a row: twice size, with that crop beside it.
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_glimpse as glimpse  # noqa: E402

VELLUM, FRAME, GREY = (217, 202, 173), (120, 90, 60), (96, 96, 96, 255)
LIST = 48  # what a row of the Social list shows (src/core/portrait.ts)
px = glimpse.px


def boxes(ids):
    """Each person's picture and the part of it the Social list shows."""
    home = px.variant_palette("home")
    with open(os.path.join(HERE, "..", "..", "src", "content", "portraits.json"), encoding="utf8") as f:
        faces = json.load(f)
    for who in ids:
        idx = px.read_indexed(os.path.join(glimpse.SRC, "portraits", who + ".png"))
        img = Image.fromarray(px.to_rgba(idx, home))
        cx, cy = faces["face"].get(who, faces["default"])
        left, top = (max(0, min(c - LIST // 2, 64 - LIST)) for c in (cx, cy))
        yield img, img.crop((left, top, left + LIST, top + LIST))


def put(page, img, scale, x, y):
    big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    page.paste(big, (x, y), big)


def sizes(out, ids):
    page = Image.new("RGB", (4 * 424 + 24, (len(ids) + 3) // 4 * 280 + 24), VELLUM)
    for n, (img, crop) in enumerate(boxes(ids)):
        x, y = 24 + n % 4 * 424, 24 + n // 4 * 280
        for part, scale, dx, dy in ((img, 4, 0, 0), (img, 2, 264, 0), (img, 1, 264, 136), (crop, 1, 340, 208)):
            put(page, part, scale, x + dx, y + dy)
    page.save(out)
    print(out)


def everyone(out, ids):
    page = Image.new("RGB", (6 * 208 + 16, (len(ids) + 5) // 6 * 144 + 16), VELLUM)
    for n, (img, crop) in enumerate(boxes(ids)):
        x, y = 16 + n % 6 * 208, 16 + n // 6 * 144
        put(page, img, 2, x, y)
        page.paste(FRAME, (x + 135, y + 39, x + 135 + LIST + 2, y + 39 + LIST + 2))
        page.paste(VELLUM, (x + 136, y + 40, x + 136 + LIST, y + 40 + LIST))
        put(page, crop, 1, x + 136, y + 40)
    page.save(out)
    print(out)


def main():
    if sys.argv[1] == "--sizes":
        return sizes(sys.argv[2], sys.argv[3:])
    if sys.argv[1] == "--all":
        return everyone(sys.argv[2], sys.argv[3:])
    out, ids = sys.argv[1], sys.argv[2:]
    home = px.variant_palette("home")
    page = Image.new("RGB", (len(ids) * 536 + 24, 24 + 512 + 24 + 128 + 24 + 256 + 24), VELLUM)

    for n, who in enumerate(ids):
        idx = px.read_indexed(os.path.join(glimpse.SRC, "portraits", who + ".png"))
        img = Image.fromarray(px.to_rgba(idx, home))
        shape = Image.new("RGBA", img.size, GREY)
        shape.putalpha(img.getchannel("A"))
        x = 24 + n * 536
        put(page, img, 8, x, 24)
        put(page, img, 2, x, 560)
        put(page, img, 1, x + 160, 592)
        put(page, shape, 4, x, 712)
    page.save(out)
    print(out)


if __name__ == "__main__":
    main()

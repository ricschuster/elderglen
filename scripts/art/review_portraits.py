#!/usr/bin/env python3
"""review_portraits: portraits side by side for the owner's look.

  python3 scripts/art/review_portraits.py [--sizes] <out.png> <id> [<id> ...]

Each on the panels' vellum at 8x, then at twice and once size, then all of them as flat grey shapes at 4x.
With --sizes, four to a row: 4x, 2x and once size, and the Social list's 24 pixel crop at once and twice size.
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_glimpse as glimpse  # noqa: E402

VELLUM, GREY = (217, 202, 173), (96, 96, 96, 255)
px = glimpse.px


def sizes(out, ids):
    home = px.variant_palette("home")
    with open(os.path.join(HERE, "..", "..", "src", "content", "portraits.json"), encoding="utf8") as f:
        faces = json.load(f)
    page = Image.new("RGB", (4 * 424 + 24, (len(ids) + 3) // 4 * 280 + 24), VELLUM)
    for n, who in enumerate(ids):
        idx = px.read_indexed(os.path.join(glimpse.SRC, "portraits", who + ".png"))
        img = Image.fromarray(px.to_rgba(idx, home))
        cx, cy = faces["face"].get(who, faces["default"])
        left, top = (max(0, min(c - 12, 40)) for c in (cx, cy))
        crop = img.crop((left, top, left + 24, top + 24))
        x, y = 24 + n % 4 * 424, 24 + n // 4 * 280
        for part, scale, dx, dy in ((img, 4, 0, 0), (img, 2, 264, 0), (img, 1, 264, 136), (crop, 1, 340, 136), (crop, 2, 340, 168)):
            big = part.resize((part.width * scale, part.height * scale), Image.NEAREST)
            page.paste(big, (x + dx, y + dy), big)
    page.save(out)
    print(out)


def main():
    if sys.argv[1] == "--sizes":
        return sizes(sys.argv[2], sys.argv[3:])
    out, ids = sys.argv[1], sys.argv[2:]
    home = px.variant_palette("home")
    page = Image.new("RGB", (len(ids) * 536 + 24, 24 + 512 + 24 + 128 + 24 + 256 + 24), VELLUM)

    def put(img, scale, x, y):
        big = img.resize((64 * scale, 64 * scale), Image.NEAREST)
        page.paste(big, (x, y), big)

    for n, who in enumerate(ids):
        idx = px.read_indexed(os.path.join(glimpse.SRC, "portraits", who + ".png"))
        img = Image.fromarray(px.to_rgba(idx, home))
        shape = Image.new("RGBA", img.size, GREY)
        shape.putalpha(img.getchannel("A"))
        x = 24 + n * 536
        put(img, 8, x, 24)
        put(img, 2, x, 560)
        put(img, 1, x + 160, 592)
        put(shape, 4, x, 712)
    page.save(out)
    print(out)


if __name__ == "__main__":
    main()

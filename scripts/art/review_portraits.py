#!/usr/bin/env python3
"""review_portraits: portraits side by side for the owner's look.

  python3 scripts/art/review_portraits.py <out.png> <id> [<id> ...]

Each on the panels' vellum at 8x, then at twice and once size, then all of them as flat grey shapes at 4x.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_glimpse as glimpse  # noqa: E402

VELLUM, GREY = (217, 202, 173), (96, 96, 96, 255)
px = glimpse.px


def main():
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

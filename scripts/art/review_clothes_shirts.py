#!/usr/bin/env python3
"""Review sheet of the eleven later shirts (note 170): clothes-shirts.png, clothes-shirts-walk.png.

Usage: review_clothes_shirts.py [out folder]
"""
import functools
import json
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import review_clothes_first as rv  # noqa: E402

rv.px.read_indexed = functools.lru_cache(None)(rv.px.read_indexed)
BODIES = [f"{race}-{sex}" for race in ("human", "dwarf", "halfling", "elf", "wizard") for sex in "mf"]
PIECES = [p for p in json.load(open(os.path.join(rv.ROOT, "src", "content", "tailoring.json")))["shirts"]
          if p["id"] not in ("stripe-shirt", "rose-vest")]
rv.CLOTHES.update({p["id"]: ("shirt", p["color"]) for p in PIECES})
DYE = "#5a7a9a"


def fig(name, body, d=0, f=0, colour=None):
    legs = "base-trousers" if body.endswith("-f") else None
    return rv.figure(body, d, f, shirt=name, trousers=legs,
                     colours={"trousers": rv.LOOK["trousers"], **({"shirt": colour} if colour else {})})


def main():
    os.makedirs(rv.OUT, exist_ok=True)
    left, step, row = 140, 3 * 50 + 10, 162
    im = Image.new("RGBA", (left + len(BODIES) * step + 10, 24 + len(PIECES) * row), rv.GRASS)
    dr = ImageDraw.Draw(im)
    for j, b in enumerate(BODIES):
        dr.text((left + 4 + j * step, 6), b, fill="white")
    for i, p in enumerate(PIECES):
        y = 24 + i * row
        dr.text((6, y + 4), p["name"], fill="white")
        dr.rectangle((6, y + 24, 57, y + 75), fill=(226, 204, 160), outline=(90, 60, 40))
        im.alpha_composite(rv.zoom(rv.icon(p["id"]), 3), (8, y + 26))
        im.alpha_composite(rv.icon(p["id"]), (70, y + 42))
        dr.text((6, y + 82), "one dye:", fill="white")
        for d in range(3):
            im.alpha_composite(rv.grounded(fig(p["id"], "human-m", d, 0, DYE)), (54 + d * 24, y + 82))
        for j, b in enumerate(BODIES):
            for d in range(3):
                g = rv.grounded(fig(p["id"], b, d))
                im.alpha_composite(rv.zoom(g, 3).crop((12, 0, 60, 120)), (left + j * step + d * 50, y))
                im.alpha_composite(g, (left + 8 + j * step + d * 24, y + 120))
    im.convert("RGB").save(os.path.join(rv.OUT, "clothes-shirts.png"))
    bodies = ["human-m", "human-f", "dwarf-m", "halfling-f"]
    walk = Image.new("RGBA", (len(bodies) * 6 * 50, len(PIECES) * 100), rv.GRASS)
    for i, p in enumerate(PIECES):
        for j, b in enumerate(bodies):
            for d in range(3):
                for n, f in enumerate((1, 3)):
                    g = rv.zoom(rv.grounded(fig(p["id"], b, d, f)), 3).crop((12, 24, 60, 120))
                    walk.alpha_composite(g, ((j * 6 + d * 2 + n) * 50, i * 100))
    walk.convert("RGB").save(os.path.join(rv.OUT, "clothes-shirts-walk.png"))


if __name__ == "__main__":
    main()

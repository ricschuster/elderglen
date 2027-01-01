#!/usr/bin/env python3
"""Two review sheets of note 170: hat-sizes.png (each hat in four sizes, for the owner's choice)
and clothes-ten-bodies.png (the seven first pieces on all ten bodies, long hair under each hat).

Usage: review_hat_sizes.py [out folder]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import review_clothes_first as r  # noqa: E402

NAMES = {"wide-leather-hat": "Wide Leather Hat", "tailored-tricorn": "Tricorn", "jesters-cap": "Jester's Cap",
         "lantern-hood": "Lantern Hood", "stripe-shirt": "Stripe Shirt", "rose-vest": "Rose Vest",
         "cream-breeches": "Cream Breeches"}
SIZES = [("a", "A, smallest"), ("b", "B, a little smaller"), ("c", "C, as now"), ("d", "D, biggest")]
HOOD = {"c": "C, as now (made smaller today)", "d": "D, biggest (as you saw it last)"}
PEOPLE = [("human-m", "short", "#8a4a26", "#f0c8a0", "#3f7f6a"), ("dwarf-m", "messy", "#b0602a", "#e0a880", "#8a4a3a"),
          ("elf-f", "long", "#d8b860", "#f4d8b8", "#5a5a98")]
LONG = ["long", "long-wavy", "braids-two", "pigtails", "ponytail", "bun", "curls-mop", "shoulder", "wild", "buns"]
BODIES = [f"{p}-{g}" for p in ("human", "elf", "dwarf", "halfling", "wizard") for g in "mf"]
GRASS = Image.open(os.path.join(r.SRC, "terrain", "grass-spring-swatch.png")).convert("RGBA")
DIRT = (70, 92, 58, 255)


def font(size):
    return ImageFont.load_default(size)


def grass(w, h):
    im = Image.new("RGBA", (w, h))
    for y in range(0, h, GRASS.height):
        for x in range(0, w, GRASS.width):
            im.paste(GRASS, (x, y))
    return im


def strip(name):
    """The three people in the four sizes, front and side, at game size."""
    im = grass(4 * 3 * 2 * 29 + 24, 48)
    x = 2
    for size, _ in SIZES:
        for body, style, hair, skin, shirt in PEOPLE:
            for d in range(2):
                fig = r.figure(body, d, hat=name, size=size, style=style,
                               colours={"body": skin, "shirt": shirt, f"hair-{style}-back": hair, f"hair-{style}-front": hair})
                im.alpha_composite(r.grounded(fig), (x, 2))
                x += 29
        x += 6
    return im


def hat_sizes():
    w, block = 2200, 560
    im = Image.new("RGBA", (w, 50 + 4 * block), DIRT)
    dr = ImageDraw.Draw(im)
    dr.text((12, 10), "Hat sizes: pick one letter for each hat (or one for all). Left: the farmer, 6 times game size. "
            "Below: three people at 3 times, and at true game size.", fill="white", font=font(22))
    for i, name in enumerate(r.HATS):
        y = 50 + i * block
        dr.line((0, y, w, y), fill="white")
        dr.text((12, y + 6), NAMES[name], fill="white", font=font(22))
        for j, (size, label) in enumerate(SIZES):
            x = 12 + j * 545
            if name == "lantern-hood":
                label = HOOD.get(size, label)
            dr.text((x + 6, y + 34), label, fill="#ffe08a" if size == "c" else "white", font=font(20))
            bg = grass(88, 45)
            for d in range(3):
                bg.alpha_composite(r.grounded(r.figure("human-m", d, hat=name, size=size)), (1 + d * 29, 1))
            im.alpha_composite(r.zoom(bg, 6), (x, y + 62))
        s = strip(name)
        im.alpha_composite(r.zoom(s, 3), (12, y + 350)) if s.width * 3 < w - 20 else None
        im.alpha_composite(s, (12, y + 503))
        for j, (size, _) in enumerate(SIZES):
            dr.text((20 + j * 180 * 3, y + 350), size.upper(), fill="white", font=font(20))
            dr.text((16 + j * 180, y + 503), size.upper(), fill="white", font=font(10))
    return im


def piece(name, body, d):
    """One piece with the plain other half: the skirted bodies' own sheets have no waist or legs of their own."""
    worn = {"shirt": "base-shirt", "trousers": "base-trousers"} if body.endswith("-f") else {}
    worn[r.CLOTHES[name][0]] = name
    return r.figure(body, d, colours={k: r.LOOK[k] for k in ("shirt", "trousers") if worn.get(k) != name}, **worn)


def ten_bodies():
    w, top, row = 16 + 10 * 232, 60, 136
    pieces = [*r.HATS, *r.CLOTHES]
    lines = [(n, "short") for n in pieces] + [(n, "long") for n in r.HATS] + [(n, None) for n in r.HATS]
    im = Image.new("RGBA", (w, top + len(lines) * row), r.GRASS)
    dr = ImageDraw.Draw(im)
    for j, b in enumerate(BODIES):
        dr.text((16 + j * 232, 8), b.replace("-m", ", man").replace("-f", ", woman"), fill="white", font=font(20))
    for i, (n, style) in enumerate(lines):
        y = top + i * row
        for j, b in enumerate(BODIES):
            s = style or LONG[j]
            for d in range(3):
                fig = r.figure(b, d, hat=n, style=s) if n in r.HATS else piece(n, b, d)
                im.alpha_composite(r.zoom(r.grounded(fig), 3), (8 + j * 232 + d * 74, y + 14))
            if style is None:
                dr.text((180 + j * 232, y), s.replace("-", " "), fill="white", font=font(13))
        dr.text((8, y), NAMES[n] + {"short": "", "long": ", long hair", None: ", other hair"}[style], fill="#ffe08a", font=font(14))
    return im


def main():
    os.makedirs(r.OUT, exist_ok=True)
    hat_sizes().convert("RGB").save(os.path.join(r.OUT, "hat-sizes.png"))
    ten_bodies().convert("RGB").save(os.path.join(r.OUT, "clothes-ten-bodies.png"))


if __name__ == "__main__":
    main()

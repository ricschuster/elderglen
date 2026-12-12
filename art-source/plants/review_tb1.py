"""TB1 (note 115): review image for the tea bush finish.

Reads plants/tea-bush-0.png, -1, -2, -bearing (the sources) and plants/apple.png, and writes
art-source/build/review/tb1-tea-bush.png:

- at 4x on a light floor: the player, the grown apple tree (summer) for scale and the four
  stages (`home-summer`), feet on one line, the game's ground shadow under each;
- at 4x: the grown bush and the bearing bush in spring (`home`), summer, fall and winter
  variants, as the game recolours plants (no season pictures);
- an 8x crop of the four stages (summer);
- everything at 1x on grass, and the grown bush at 1x on winter ground.

    python3 art-source/plants/review_tb1.py [--src dir] [out.png]
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import review_ft1 as ft  # noqa: E402

p1, rs, px, k14 = ft.p1, ft.rs, ft.px, ft.k14
OUT = os.path.join(ft.SRC, "build", "review", "tb1-tea-bush.png")
NAMES = ("tea-bush-0", "tea-bush-1", "tea-bush-2", "tea-bush-bearing")
VARIANTS = (("home", "spring"), ("home-summer", "summer"), ("home-fall", "fall"),
            ("home-winter", "winter"))


def foot(name):  # as PT1b: a small foot for the cutting, the tile's prop foot for the rest
    return 8 if name == "tea-bush-0" else rs.prop_size(16)[0] - 2


def main():
    src = ft.arg("--src", os.path.join(ft.SRC, "plants"))
    light = (226, 218, 198, 255)
    bush = {n: ft.pic(os.path.join(src, f"{n}.png"), "home-summer") for n in NAMES}
    scale = [(k14.player(), None, "player"),
             (ft.pic("plants/apple.png", "home-summer"), 16, "apple (grown)")]
    stages = [(bush[n], foot(n), n) for n in NAMES]
    seasons = [(ft.pic(os.path.join(src, f"{n}.png"), v), foot(n), f"{n[9:]} {s}")
               for n in ("tea-bush-2", "tea-bush-bearing") for v, s in VARIANTS]
    rows = [p1.strip(scale + stages, 4, light, 8, True),
            p1.strip([scale[0]] + seasons, 4, light, 8, True)]
    crops = [ft.zoom(bush[n].crop((0, 8, 16, 32)), 8) for n in NAMES]
    gap = 16
    row = Image.new("RGBA", (sum(c.width for c in crops) + gap * 5,
                             max(c.height for c in crops) + 2 * gap), light)
    x = gap
    for c in crops:
        row.alpha_composite(c, (x, gap))
        x += c.width + gap
    rows.append(row)
    rows.append(p1.strip(scale + stages + seasons, 1, (120, 140, 70, 255), 6))
    snow = px.variant_palette("home-winter")[px.NAMES.index("lawn 4")]
    winter = [(ft.pic(os.path.join(src, f"{n}.png"), "home-winter"), foot(n), n) for n in NAMES]
    rows.append(p1.strip([scale[0]] + winter, 1, (*snow, 255), 6))
    ft.board(rows, sys.argv[1] if len(sys.argv) > 1 else OUT)


if __name__ == "__main__":
    main()

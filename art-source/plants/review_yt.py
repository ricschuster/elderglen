"""YT2 to YT7 (note 115): review image for one species' finished young stages.

Reads plants/<species>-young-0.png to -3.png (the sources), the YT1 blockouts of the same
stages (`shapes_yt1.py`) and plants/<species>.png (the grown summer tree), and writes
art-source/build/review/yt<n>-<species>.png (YT2 the apple, then YT3 to YT7 in the finish order):

- at 4x on a light floor: the player, the four finished stages, the YT1 blockouts of the same
  stages and the grown tree, feet on one line;
- an 8x crop of the four finished stages;
- everything at 1x on grass.

The game's ground shadow under every standing sprite (feet as YT1: 8 for stage 0, 10 for the
others, 16 for the grown tree). One look all year: drawn in `home-summer`.

    python3 art-source/plants/review_yt.py <species> [--src dir] [out.png]
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import review_ft1 as ft  # noqa: E402
import shapes_yt1 as yt  # noqa: E402

p1, px, k14 = ft.p1, ft.px, ft.k14
ORDER = ("apple", "apricot", "cherry", "orange", "peach", "pomegranate")
VARIANT = "home-summer"


def main():
    src = ft.arg("--src", os.path.join(ft.SRC, "plants"))
    sp = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        ft.SRC, "build", "review", f"yt{ORDER.index(sp) + 2}-{sp}.png")
    light = (226, 218, 198, 255)
    pal = px.variant_palette(VARIANT)
    player = (k14.player(), None, "player")
    young = [ft.pic(os.path.join(src, f"{sp}-young-{s}.png"), VARIANT) for s in range(4)]
    fin = [(young[s], yt.FOOT[s], f"{sp}-young-{s}") for s in range(4)]
    blk = [(p1.rgba(yt.picture(sp, s), pal), yt.FOOT[s], f"YT1 {s}") for s in range(4)]
    # the grown summer picture: <species>-summer.png where the summer is its own recolour
    gname = f"{sp}-summer.png" if os.path.exists(
        os.path.join(ft.SRC, "plants", f"{sp}-summer.png")) else f"{sp}.png"
    grown = (ft.pic(os.path.join("plants", gname), VARIANT), 16, f"{sp} (grown)")
    rows = [p1.strip([player] + fin + blk + [grown], 4, light, 8, True)]
    crops = [ft.zoom(im, 8) for im in young]
    gap = 16
    row = Image.new("RGBA", (sum(c.width for c in crops) + gap * 5,
                             max(c.height for c in crops) + 2 * gap), light)
    x = gap
    for c in crops:
        row.alpha_composite(c, (x, gap + row.height - 2 * gap - c.height))
        x += c.width + gap
    rows.append(row)
    rows.append(p1.strip([player] + fin + blk + [grown], 1, (120, 140, 70, 255), 6))
    ft.board(rows, out)


if __name__ == "__main__":
    main()

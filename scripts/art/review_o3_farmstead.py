#!/usr/bin/env python3
"""Review sheets for the note 138 O3 seed: the forest farmstead (shut, open with props, winter)
beside the approved burrow-gardener, hatter and barn, each with a human and a Brimmer on the game
ground shadow. Writes art-source/build/review/o3-farmstead-seed-1x.png and -3x.png, and the
8x detail sheet o3-farmstead-hand-8x.png (none committed)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mock_buildings as mb  # noqa: E402
from mock_buildings import px  # noqa: E402
from mock_other_buildings import figure, with_people  # noqa: E402
from PIL import Image  # noqa: E402

OBJ = os.path.join(mb.ROOT, "art-source", "objects")
# Winter pictures are drawn on the home-winter palette variant (snow entries are white there; on
# the spring home palette they show lime).
WINTER = px.variant_palette("home-winter")
DOOR_X = (64, 79)  # the map door tile (90, 22): 5th tile from the left (the red round door)


def load(n, winter=False):
    a = px.read_indexed(os.path.join(OBJ, n + ".png"))
    return Image.fromarray(px.to_rgba(a, WINTER), "RGBA") if winter else mb.rgba(a)


def farmstead(state, winter=False, props=False):
    sfx = "-winter" if winter else ""
    b = load("farmstead" + sfx, winter)
    out = Image.new("RGBA", (b.width, b.height + 6), (0, 0, 0, 0))  # 6 px apron for the props' feet
    out.alpha_composite(b, (0, 0))
    out.alpha_composite(load("farmstead-door-" + state, winter), (0, 0))
    if props:
        p = load("farmstead-props", winter)
        # on the landing beside the red door (frame x 59 to 85), clear of both windows and the bays:
        # sign left of the door, bale and churn right of it; feet on the apron (y 160 to 165)
        for (x, w, at) in ((0, 24, 4), (24, 24, 88), (48, 16, 112)):
            out.alpha_composite(p.crop((x, 0, x + w, 32)), (at, out.height - 32))
    for x in range(DOOR_X[0], DOOR_X[1] + 1):  # review only: the map door tile
        out.putpixel((x, out.height - 1), (255, 0, 255, 255))
    for x in DOOR_X:
        for y in range(out.height - 5, out.height):
            out.putpixel((x, y), (255, 0, 255, 255))
    return out


def widen(img, label, f):
    need = int(f.getlength(label)) + 10
    if img.width >= need:
        return img
    out = Image.new("RGBA", (need, img.height), (0, 0, 0, 0))
    out.alpha_composite(img, (0, 0))
    return out


def _h(fig):
    ys = [y for y in range(fig.height) if any(fig.getpixel((x, y))[3] for x in range(fig.width))]
    return fig.height - ys[0]


def detail():
    """8x crops of the hand pass, each row a farmstead part beside the matching approved part."""
    from PIL import ImageDraw

    def crop(n, box, door=None):
        winter = n.endswith("-winter")
        im = load(n, winter)
        out = Image.new("RGBA", im.size, (190, 200, 215, 255) if winter else (112, 140, 70, 255))
        out.alpha_composite(im)
        if door:
            out.alpha_composite(load("farmstead-door-" + door, winter))
        return out.crop(box)

    f, g, b = "farmstead", "burrow-gardener", "barn"
    rows = [
        ("home: turf, earth, door / gardener", crop(f, (0, 44, 128, 160), "shut"), crop(g, (0, 36, 128, 128))),
        ("byre: thatch, gable / barn", crop(f, (124, 60, 252, 112)), crop(b, (0, 4, 112, 84))),
        ("byre: empty stall, trough, hay / barn", crop(f, (124, 104, 252, 160)), crop("barn-open", (0, 72, 112, 128))),
        ("winter home / gardener", crop(f + "-winter", (0, 36, 128, 160), "shut"), crop(g + "-winter", (0, 36, 128, 128))),
        ("winter byre / barn", crop(f + "-winter", (124, 56, 256, 160)), crop(b + "-winter", (0, 4, 112, 128))),
        ("props", load("farmstead-props"), None),
    ]
    k, gap = 8, 24
    wide = max(a.width + (c.width if c else 0) for _, a, c in rows) * k + gap
    out = Image.new("RGB", (wide, sum(max(a.height, c.height if c else 0) * k + gap for _, a, c in rows)), (60, 60, 60))
    draw, y = ImageDraw.Draw(out), 0
    for label, a, c in rows:
        draw.text((4, y + 2), label, fill=(255, 255, 255), font=mb.font(16))
        x = 0
        for im in (a, c):
            if im:
                big = im.resize((im.width * k, im.height * k), Image.NEAREST)
                out.paste(big, (x, y + gap), big)
                x += big.width + gap
        y += max(a.height, c.height if c else 0) * k + gap
    out.save(os.path.join(mb.REVIEW, "o3-farmstead-hand-8x.png"))


def main():
    os.makedirs(mb.REVIEW, exist_ok=True)
    human, brimmer = figure("human-m", "hair-short"), figure("halfling-f", "hair-short")
    wp = lambda i: with_people(i, human, brimmer)
    layout = [
        [("approved: burrow-gardener", wp(load("burrow-gardener"))), ("approved: hatter", wp(load("hatter"))),
         ("approved: barn", wp(load("barn")))],
        [("farmstead shut", wp(farmstead("shut"))), ("farmstead open + props", wp(farmstead("open", props=True)))],
        [("farmstead winter, shut", wp(farmstead("shut", winter=True))),
         ("farmstead winter, open", wp(farmstead("open", winter=True, props=True)))],
    ]
    for scale, fs in ((1, 8), (3, 5)):
        f = mb.font(fs * (1 if scale == 1 else 2))
        padded = [[(lab, widen(img, lab, f)) for lab, img in row] for row in layout]
        mb.sheet_set(scale, f"o3-farmstead-seed-{scale}x.png", padded, fs=fs)
    detail()
    print(f"O3 review: farmstead shut/open/winter, Brimmer {_h(brimmer)} px vs human {_h(human)} px; "
          f"sheets o3-farmstead-seed-1x/3x.png in {mb.REVIEW}")


if __name__ == "__main__":
    main()

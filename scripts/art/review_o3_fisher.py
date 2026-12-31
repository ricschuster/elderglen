#!/usr/bin/env python3
"""Review sheets for the note 138 O3 seed: the fisher's hut (shut, open with props, winter), beside
the approved burrow-gardener, hatter and store, each with a human and a Brimmer on the game ground
shadow. Writes art-source/build/review/o3-fisher-seed-1x.png and o3-fisher-seed-3x.png (not
committed). Winter rows are drawn on the home-winter palette variant."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mock_buildings as mb  # noqa: E402
from mock_buildings import px  # noqa: E402
from mock_other_buildings import figure, with_people  # noqa: E402
from PIL import Image  # noqa: E402

OBJ = os.path.join(mb.ROOT, "art-source", "objects")
WINTER = px.variant_palette("home-winter")
# Prop cells (x, y, w, h) of fisher-hut-props.png and the x where each stands; feet on the landing,
# picture row 129 (the door's foot), so none covers a window or the door.
PROPS = ((0, 0, 16, 32, 92), (16, 0, 16, 32, 45), (32, 16, 24, 16, 26))
FEET = 129
DOOR_X0, DOOR_X1 = 64, 79  # the map door tile (5th of 9)


def load(n, winter=False):
    a = px.read_indexed(os.path.join(OBJ, n + ".png"))
    return Image.fromarray(px.to_rgba(a, WINTER), "RGBA") if winter else mb.rgba(a)


def fisher(state, winter=False, props=False):
    b = load("fisher-hut-winter" if winter else "fisher-hut", winter)
    out = b.crop((16, 0, 160, 144))  # without the islet shoulders, which the props do not touch
    out.alpha_composite(load("fisher-hut-door-" + state, winter))
    if props:
        p = load("fisher-hut-props", winter)
        for (x, y, w, h, at) in PROPS:
            out.alpha_composite(p.crop((x, y, x + w, y + h)), (at, FEET - h + 1))
    mag = (255, 0, 255, 255)
    for x in range(DOOR_X0, DOOR_X1 + 1):  # review only: the map door tile
        out.putpixel((x, out.height - 1), mag)
    for x in (DOOR_X0, DOOR_X1):
        for y in range(out.height - 5, out.height):
            out.putpixel((x, y), mag)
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


def main():
    os.makedirs(mb.REVIEW, exist_ok=True)
    human, brimmer = figure("human-m", "hair-short"), figure("halfling-f", "hair-short")
    wp = lambda i: with_people(i, human, brimmer)
    layout = [
        [("approved: burrow-gardener", wp(load("burrow-gardener"))), ("approved: hatter", wp(load("hatter"))),
         ("approved: store", wp(load("store")))],
        [("fisher's hut shut", wp(fisher("shut"))), ("fisher's hut open + props", wp(fisher("open", props=True)))],
        [("fisher's hut winter, shut", wp(fisher("shut", winter=True))),
         ("fisher's hut winter, open + props", wp(fisher("open", winter=True, props=True)))],
    ]
    for scale, fs in ((1, 8), (3, 5)):
        f = mb.font(fs * (1 if scale == 1 else 2))
        padded = [[(lab, widen(img, lab, f)) for lab, img in row] for row in layout]
        mb.sheet_set(scale, f"o3-fisher-seed-{scale}x.png", padded, fs=fs)
    print(f"O3 review: fisher's hut shut/open/winter, Brimmer {_h(brimmer)} px vs human {_h(human)} px; "
          f"sheets o3-fisher-seed-1x/3x.png in {mb.REVIEW}")


if __name__ == "__main__":
    main()

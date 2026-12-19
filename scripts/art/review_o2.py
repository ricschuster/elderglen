#!/usr/bin/env python3
"""Review sheets for the note 138 O2 seed: forge hut (open with props, shut, winter) and the mine
mouth, beside the approved library and smithy, each with a human and a Brimmer on the game ground
shadow. Writes art-source/build/review/o2-seed-1x.png and o2-seed-3x.png (not committed)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mock_buildings as mb  # noqa: E402
from mock_buildings import px  # noqa: E402
from mock_other_buildings import figure, with_people  # noqa: E402
from PIL import Image  # noqa: E402

PAD_L = 20
OBJ = os.path.join(mb.ROOT, "art-source", "objects")
# Winter pictures are drawn in the game on the home-winter palette variant, where the snow entries
# (204, 205) are white; on the spring home palette they show lime, so winter rows use this one.
WINTER = px.variant_palette("home-winter")


def load(n, winter=False):
    a = px.read_indexed(os.path.join(OBJ, n + ".png"))
    return Image.fromarray(px.to_rgba(a, WINTER), "RGBA") if winter else mb.rgba(a)


def forge(state, winter=False, props=False):
    b = load("forge-hut-winter" if winter else "forge-hut", winter)
    ox = PAD_L  # review margin on the left so the ore crate can stand clear of the open leaf
    out = Image.new("RGBA", (b.width + ox, b.height + 6), (0, 0, 0, 0))
    out.alpha_composite(b, (ox, 0))
    out.alpha_composite(load("forge-hut-door-" + state, winter), (ox, 0))
    if props:
        p = load("forge-hut-props", winter)
        # Sign and bench stand in front of the right wall. The crate stands left of the left leaf
        # (leaf x 6 to 20), so it hides neither the ring pull nor the hinge band. All feet sit on the
        # apron, the 6 rows below the wall base (y 150 to 155).
        for (x, w, at) in ((0, 24, 104), (24, 32, 128), (56, 24, -19)):
            out.alpha_composite(p.crop((x, 0, x + w, 32)), (at + ox, out.height - 32))
    for x in range(48 + ox, 64 + ox):  # review only: the map door tile
        out.putpixel((x, out.height - 1), (255, 0, 255, 255))
    for x in (48 + ox, 63 + ox):
        for y in range(out.height - 5, out.height):
            out.putpixel((x, y), (255, 0, 255, 255))
    return out


def widen(img, label, f):
    """Pad the picture on the right so its centred label cannot run into the next one."""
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
    # Same hair on both so the height difference is the body: the Brimmer (halfling-f, row 0 frame 0)
    # stands about 3 px shorter than the human (human-m).
    human, brimmer = figure("human-m", "hair-short"), figure("halfling-f", "hair-short")
    wp = lambda i: with_people(i, human, brimmer)
    appr = [("approved: library", wp(load("library"))), ("approved: smithy", wp(load("smithy")))]
    layout = [
        appr,
        [("forge hut open + props", wp(forge("open", props=True))),
         ("forge hut shut", wp(forge("shut")))],
        [("mine mouth", wp(load("mine-mouth")))],
        [("approved: library winter", wp(load("library-winter", True))),
         ("approved: smithy winter", wp(load("smithy-winter", True)))],
        [("forge hut winter, open", wp(forge("open", winter=True, props=True))),
         ("forge hut winter, shut", wp(forge("shut", winter=True)))],
        [("mine mouth winter", wp(load("mine-mouth-winter", True)))],
    ]
    for scale, fs in ((1, 8), (3, 5)):  # sheet_set draws labels at fs (1x) or 2 * fs (3x), then scales
        f = mb.font(fs * (1 if scale == 1 else 2))
        padded = [[(lab, widen(img, lab, f)) for lab, img in row] for row in layout]
        mb.sheet_set(scale, f"o2-seed-{scale}x.png", padded, fs=fs)
    print(f"O2 review: forge open/shut/winter + mine mouth, winter rows on home-winter, Brimmer {_h(brimmer)} px vs human {_h(human)} px, "
          f"ground shadow on all; sheets o2-seed-1x/3x.png in {mb.REVIEW}")


if __name__ == "__main__":
    main()

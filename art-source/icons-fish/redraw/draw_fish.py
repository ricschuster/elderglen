"""IR4: fish icons redrawn by the icon drawing rules (note 115) from the specs in `maps_fish.py`
through the shared kit `fishkit.py`. Writes art-source/icons-fish/icon-fish-<name>.png only with
--write; always renders a 3x and 1x review of the new icons into art-source/build/review/.

    python3 art-source/icons-fish/redraw/draw_fish.py [--write] [--only a,b]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fishkit  # noqa: E402
from iconmap import REVIEW, SLOT, px, rgba  # noqa: E402
from maps_fish import FISH  # noqa: E402
from maps_fish_b import FISH_B  # noqa: E402

FISH = dict(sorted({**FISH, **FISH_B}.items()))  # IR4b specs replace cold-quill and great-hearthfin
from PIL import Image  # noqa: E402

OUT = os.path.dirname(HERE)


def build(names=None):
    built = {}
    for n, spec in FISH.items():
        if names and n not in names:
            continue
        a = fishkit.draw(spec)
        if spec.get("glints"):
            fishkit.sparkles(a, spec["glints"], spec.get("glintcol", ("gold", 4)))
        built[n] = a
    return built


if __name__ == "__main__":
    only = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")), "")
    built = build(set(filter(None, only.split(","))))
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, f"icon-fish-{n}.png"))
        print("wrote", len(built))
    os.makedirs(REVIEW, exist_ok=True)
    per, W = 9, 54
    names = list(built)
    rows = (len(names) + per - 1) // per
    im = Image.new("RGBA", (per * W + 6, rows * (W + 22) + 6), SLOT)
    for k, n in enumerate(names):
        x, y = 6 + (k % per) * W, 6 + (k // per) * (W + 22)
        g = rgba(built[n])
        im.alpha_composite(g.resize((48, 48), Image.NEAREST), (x, y))
        im.alpha_composite(g, (x + 16, y + W))
    im.save(os.path.join(REVIEW, "ir4a-fish-new-3x.png"))

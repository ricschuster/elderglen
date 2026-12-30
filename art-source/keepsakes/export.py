"""Packs the keepsake pictures into the game's sheets, `art/placed/keepsakes-<w>x<h>.png` and `.json`.

    python3 art-source/keepsakes/export.py

One sheet per cell size. Keys are `keepsake-<name>-<frame>`, and `keepsake-icon-<id>` for the
drawn 16 by 16 pack icons (`icons.py`). Outdoor pieces are baked on the home
palette, wall pieces on the base palette, as in `review.py`.
"""
import json
import os

from PIL import Image

from icons_review import rgba
from kit import HERE, ROOT
from review import NAMES, SEASONS, SEASONAL, keep

FRAMES = {"carved-owl": 3, "scarecrow": 3, "weathercock": 6, "barrel-fountain": 4,
          "bunting": 4, "bird-table": 5}
COLUMNS = 16
# the pack icons are keyed by item id, which differs from the picture name here
IDS = {"scarecrow": "sunday-scarecrow"}


def main():
    sheets = {}
    for name in NAMES:
        for frame in SEASONS if name in SEASONAL else range(FRAMES.get(name, 1)):
            im = keep(name, frame)
            sheets.setdefault(im.size, []).append((f"keepsake-{name}-{frame}", im))
        icon = rgba(os.path.join(HERE, f"icon-{name}.png"))
        sheets.setdefault(icon.size, []).append((f"keepsake-icon-{IDS.get(name, name)}", icon))
    for (w, h), cells in sorted(sheets.items()):
        rows = (len(cells) + COLUMNS - 1) // COLUMNS
        sheet = Image.new("RGBA", (w * min(len(cells), COLUMNS), h * rows))
        for k, (_, im) in enumerate(cells):
            sheet.paste(im, (k % COLUMNS * w, k // COLUMNS * h))
        base = os.path.join(ROOT, "art", "placed", f"keepsakes-{w}x{h}")
        sheet.save(base + ".png")
        with open(base + ".json", "w") as f:
            json.dump({"cell": [w, h], "names": [n for n, _ in cells]}, f, indent=2)
            f.write("\n")
        print(f"wrote {os.path.relpath(base, ROOT)} ({len(cells)} keys)")


if __name__ == "__main__":
    main()

"""I2b review: the start room's back wall at tier 1, 3x, with the weather glass and the start
hearth piece (human set). Writes `art-source/build/review/i2b-weather-glass.png`.

    python3 art-source/interiors/review_i2b.py

Reuses the key frame's composer (`keyframe_farmhouse.py`), so the rest of the room shows too.
"""
import os

from PIL import Image

import keyframe_farmhouse as kf

OUT = os.path.join(kf.ROOT, "art-source", "build", "review", "i2b-weather-glass.png")
# Crop in tiles, relative to the key frame's CROP origin: the back wall rows and the room below.
X0, Y0, X1, Y1 = 28, 26, 44, 34


def main():
    pal = kf.px.variant_palette("home")
    ground, fixtures, exits = kf.load_map()
    base = kf.shell(ground, exits)
    panel = kf.compose("human", base, fixtures, pal, kf.defs())
    ox, oy = kf.CROP[0], kf.CROP[1]
    box = ((X0 - ox) * kf.TS, (Y0 - oy) * kf.TS, (X1 - ox) * kf.TS, (Y1 - oy) * kf.TS)
    pic = panel.crop(box).resize(((X1 - X0) * kf.TS * kf.Z, (Y1 - Y0) * kf.TS * kf.Z), Image.NEAREST)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    pic.save(OUT)
    print("wrote", os.path.relpath(OUT, kf.ROOT), pic.size)


if __name__ == "__main__":
    main()

"""Key frame 2, the village square (note 125): the review pictures and the stats.

Reads the frames of scripts/playtest/keyframe-village.mjs from <dir> (today.png, the
village as the game draws it today, and full.png, the target made in the page) and writes
to art-source/build/review/:

- keyframe-village.png, the target;
- keyframe-village-values.png, its grey copy (value only, rule S1);
- keyframe-village-before-after.png, today's frame left, the target right, at half size.

Then prints the stats (value spread, over value 0.8, saturation over 0.7) of both frames
beside key frame 1's approved numbers. Nothing is regraded here: the target's colour is
the game's own version 3 grade, since the farm passes painted it.

    python3 scripts/art/keyframe_village.py <dir>

A target picture, not art that ships.
"""

import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import mock_grade  # noqa: E402

REVIEW = os.path.join(os.path.dirname(__file__), "../../art-source/build/review")


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(float) / 255


def main():
    d = sys.argv[1]
    today = load(f"{d}/today.png")
    full = load(f"{d}/full.png")
    os.makedirs(REVIEW, exist_ok=True)
    img = Image.fromarray((full * 255).astype(np.uint8))
    img.save(f"{REVIEW}/keyframe-village.png")
    img.convert("L").save(f"{REVIEW}/keyframe-village-values.png")
    t = Image.fromarray((today * 255).astype(np.uint8))
    hw = (t.width // 2, t.height // 2)
    ba = Image.new("RGB", (hw[0] * 2, hw[1]))
    ba.paste(t.resize(hw, Image.LANCZOS), (0, 0))
    ba.paste(img.resize(hw, Image.LANCZOS), (hw[0], 0))
    ba.save(f"{REVIEW}/keyframe-village-before-after.png")
    print("village today:", mock_grade.stats(today))
    print("key frame 2:  ", mock_grade.stats(full))
    print("key frame 1:   approved 0.21, over 0.8 17%, saturation over 0.7 26%;")
    print("               step 6 game frame 0.21, 10%, 20%")


if __name__ == "__main__":
    main()

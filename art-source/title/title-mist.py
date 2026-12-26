"""Draw art/title/title-mist.png: a band of valley mist that tiles sideways (note 148).

Frozen since the shape pass (note 148): the PNG is the source and is edited by hand;
running this refuses to overwrite it.
Long flat lenses of mist in three alpha steps with torn, not dotted, edges.
"""

import numpy as np
from PIL import Image

from title_common import OUT, noise2, rgb

W, H = 640, 48
STEPS = ((rgb("dcb8b0"), 58), (rgb("ecd0bd"), 100), (rgb("f8e4c8"), 140))


def main():
    y = np.arange(H)[:, None]
    body = 1.25 * np.exp(-(((y - 27) / 11) ** 2)) - 0.42
    v = body + 0.42 * noise2(H, W, 9, 80, 5, True) + 0.24 * noise2(H, W, 4, 32, 6, True)
    v += 0.1 * noise2(H, W, 2, 10, 7, True)
    v *= np.clip(np.minimum(y, H - 1 - y) / 7, 0, 1)
    img = np.zeros((H, W, 4), np.uint8)
    for (colour, alpha), level in zip(STEPS, (0.22, 0.5, 0.8)):
        img[v > level] = (*colour, alpha)
    Image.fromarray(img).save(OUT / "title-mist.png", optimize=True)
    (OUT / "title-mist.json").write_text(
        '{ "cell": [640, 48], "names": ["title-mist"] }\n'
    )
    print("seam", int(np.abs(img[:, 0].astype(int) - img[:, -1]).sum()))


if __name__ == "__main__":
    raise SystemExit(
        "title-mist.py: frozen since the shape pass of note 148. The PNG is the source;"
        " it refuses to overwrite."
    )
    main()

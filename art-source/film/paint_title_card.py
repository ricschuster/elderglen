"""Letter the last card of the story film (note 151): art-source/film/pictures/title-card.png, 640x360, clear round the words.

The words are gilded like the game's own title (art-source/title/title-name.py): hard pixels, light from
above, a dark oak outline. Refuses to overwrite without --force.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
from title_common import noise2, rgb  # noqa: E402

FONT = "/usr/share/fonts/truetype/ebgaramond/EBGaramondSC12-Regular.ttf"
SPARE = "/usr/share/fonts/truetype/ebgaramond/EBGaramond12-Regular.ttf"
OUT = ROOT / "art-source" / "film" / "pictures" / "title-card.png"
W, H, S = 640, 360, 6
GOLD = np.array([rgb(c) for c in "8a5426 b87a32 dca04a f2c76a fbe49a fff6d0".split()])
DARK = rgb("1a0f1c")


def letters(words, x, y, size):
    """The words as whole pixels, drawn large and counted down; strokes are thickened a little."""
    big = Image.new("L", (W * S, H * S))
    font = ImageFont.truetype(FONT if Path(FONT).exists() else SPARE, size * S)
    ImageDraw.Draw(big).text((x * S, y * S), words, font=font, fill=255, anchor="mm", stroke_width=round(S * 0.32), stroke_fill=255)
    return np.asarray(big.resize((W, H), Image.BOX)) > 122


def main():
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit("art-source/film/pictures/title-card.png exists; pass --force to letter it again")
    out = np.zeros((H, W, 4), np.uint8)
    for words, x, y, size in (("The Twelfth", 165, 58, 45), ("Lamp", 165, 104, 58)):
        m = letters(words, x, y, size)
        rows = np.where(m.any(1))[0]
        k = (np.arange(H) - rows[0]) / (rows[-1] - rows[0])
        idx = np.round(4.1 - 2.6 * k[:, None] + 0.45 * noise2(H, W, 3, 9, 7)).astype(int)
        idx = np.where(m & ~np.roll(m, 1, 0), idx + 1, idx)  # light catches every upper edge
        idx = np.where(m & ~np.roll(m, -1, 0), idx - 1, idx)
        rim = np.zeros_like(m)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1, 2):
                rim |= np.roll(np.roll(m, dx, 1), dy, 0)
        out[rim & ~m] = (*DARK, 255)
        out[m] = np.dstack([GOLD[np.clip(idx, 0, 5)], np.full((H, W), 255)])[m]
    Image.fromarray(out).save(OUT)


if __name__ == "__main__":
    main()

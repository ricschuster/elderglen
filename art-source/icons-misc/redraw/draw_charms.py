"""The Mountain charm and the Home charm icons (note 156): the Beach charm's carved post with a
slate peak or a little house in place of the sea stone, shell and wave.

Writes art-source/icons-misc/icon-good-<id>.png and pastes the two cells into
art/items/items-misc.png after the last named cell (adding the names to items-misc.json).

    python3 art-source/icons-misc/redraw/draw_charms.py
"""
import json

import numpy as np
from PIL import Image

import draw_misc as dm
from draw_misc import I, px, put


def base():
    """The Beach charm's post as it is today, with its sea blue and shell carving smoothed back to
    plain wood."""
    a = dm.warp_totem_beach().copy()
    for y in range(2, 5):
        put(a, [(x, y) for x in (6, 7, 8)], ("timber", 2))
    for y in range(6, 10):
        put(a, [(x, y) for x in range(5, 10)], ("timber", 2))
    put(a, [(x, y) for x, y in [(5, 13), (7, 13), (9, 13)]], ("timber", 2))
    put(a, [(6, 12), (8, 12)], ("timber", 2))
    return a


def mountain_charm():
    a = base()
    put(a, [(7, 2), (6, 3), (7, 3), (8, 3)], ("silver", 2))  # the slate stone, a peak
    put(a, [(7, 2)], ("silver", 4))
    put(a, [(6, 4), (7, 4), (8, 4)], ("silver", 0))
    put(a, [(7, 6), (6, 7), (7, 7), (8, 7)], ("silver", 4))  # the carved mountain
    put(a, [(5, 8), (6, 8), (7, 8), (8, 8), (9, 8)], ("silver", 3))
    put(a, [(5, 9), (6, 9), (7, 9), (8, 9), (9, 9)], ("silver", 2))
    put(a, [(7, 6)], ("cream", 4))
    return put(a, [(5, 13), (6, 12), (7, 13), (8, 12), (9, 13)], ("silver", 3))


def home_charm():
    a = base()
    put(a, [(6, 2), (7, 2), (8, 2), (6, 3), (7, 3), (8, 3)], ("cloth", 3))  # the red stone
    put(a, [(6, 2), (7, 2)], ("cloth", 4))
    put(a, [(6, 2)], ("cream", 4))
    put(a, [(6, 4), (7, 4), (8, 4)], ("cloth", 1))
    put(a, [(7, 6), (6, 7), (7, 7), (8, 7)], ("cloth", 3))  # the carved roof
    put(a, [(5, 8), (9, 8)], ("cloth", 2))
    put(a, [(6, 8), (7, 8), (8, 8), (6, 9), (8, 9)], ("cream", 3))  # the walls and door
    put(a, [(7, 9)], ("timber", 0))
    return put(a, [(5, 13), (6, 12), (7, 13), (8, 12), (9, 13)], ("gold", 3))


if __name__ == "__main__":
    built = {
        "icon-good-mountain-charm": np.asarray(mountain_charm(), np.uint8),
        "icon-good-home-charm": np.asarray(home_charm(), np.uint8),
    }
    with open(dm.SHEET_JSON) as f:
        text = f.read()
    names = json.loads(text)["names"]
    pal = px.variant_palette("home")
    sheet = np.array(Image.open(dm.SHEET).convert("RGBA"))
    cols = sheet.shape[1] // 16
    for n, a in built.items():
        if n not in names:
            last = f'"{names[-1]}"'
            text = text.replace(last, f'{last},\n    "{n}"', 1)
            names.append(n)
        k = names.index(n)
        x, y = (k % cols) * 16, (k // cols) * 16
        sheet[y:y + 16, x:x + 16] = px.to_rgba(a, pal)
        px.write_indexed(a, f"{dm.OUT}/{n}.png")
    Image.fromarray(sheet, "RGBA").save(dm.SHEET, optimize=False)
    with open(dm.SHEET_JSON, "w") as f:
        f.write(text)
    print("wrote", ", ".join(built))

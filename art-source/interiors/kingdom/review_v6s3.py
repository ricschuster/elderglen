"""V6s3 (note 136): the hall as the game draws it with the room wash and the plaque marks.

    python3 art-source/interiors/kingdom/review_v6s3.py

As `review_v6s1.py` (baked region pictures, seams, fronts) plus what `drawRooms` and `drawPlaqueMarks` add: no wash
for done and ready rooms, 0x606870 at 0.35 over the region of a room not ready, and the plaque's six marks lit by
finished room in the hall's order (`src/content/rooms.json`). Foragers' Shelf is done, the Larder ready, the rest
not ready. Writes `art-source/build/review/v6s3-hall-wash.png` (2x) and `v6s3-plaque-6x.png`, not committed.
"""
import json
import os

from PIL import Image

import review_v6s1 as r1

kh, DATA, ROOT = r1.kh, r1.DATA, r1.ROOT
ORDER = [r["id"] for r in json.load(open(os.path.join(ROOT, "src", "content", "rooms.json")))]


def wash(img, region, colour, alpha):
    x0, y0, x1, y1 = DATA["regions"][region]["rect"]
    over = Image.new("RGBA", (x1 - x0, y1 - y0), colour + (round(alpha * 255),))
    img.alpha_composite(over, (x0, y0))


def main():
    pal, *_ = r1.bh.setup()
    done, ready = {"foragers-shelf"}, {"larder"}
    out = r1.game(done, None, pal)
    for n, r in DATA["regions"].items():
        if "room" in r and r["room"] not in done | ready:
            wash(out, n, (0x60, 0x68, 0x70), 0.35)
    pl = DATA["plaque"]
    for i, room in enumerate(ORDER[:6]):
        key = pl["lit"][i] if room in done else pl["unlit"]
        out.alpha_composite(r1.key_pic(key).crop((0, 0, 9, 9)), tuple(pl["spots"][i]))
    os.makedirs(kh.REVIEW, exist_ok=True)
    x0, y0, x1, y1 = pl["rect"]
    out.crop((x0 - 4, y0 - 4, x1 + 4, y1 + 4)).resize(((x1 - x0 + 8) * 6, (y1 - y0 + 8) * 6), 0).save(
        os.path.join(kh.REVIEW, "v6s3-plaque-6x.png"))
    kh.kw.framed(out.resize((out.width * 2, out.height * 2), 0),
                 "Hall in game: Foragers' Shelf done, Larder ready, the rest not ready (grey), 2x").save(
        os.path.join(kh.REVIEW, "v6s3-hall-wash.png"))


if __name__ == "__main__":
    main()

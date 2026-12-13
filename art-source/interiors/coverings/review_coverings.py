"""I2d1 review: every covering as a 3 by 3 floor patch and a 3 wide face, labelled, then the farm
house's kitchen and hall in two of them. Writes `art-source/build/review/i2d-coverings.png`.

    python3 art-source/interiors/coverings/review_coverings.py

Pictures come from `art/interiors/interior-wallpaper-16x48` and `interior-floor-48x48`, the shell
picks from the game's picker through `art-source/interiors/review_house_t2.py`'s dump.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import review_house_t2 as base  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "review", "i2d-coverings.png")
TS, Z = 16, 3
ART = os.path.join(ROOT, "art", "interiors")


def sheet(name):
    img = Image.open(os.path.join(ART, name + ".png")).convert("RGBA")
    names = json.load(open(os.path.join(ART, name + ".json")))
    cw, ch = names["cell"]
    return {n[4:]: img.crop((i * cw, 0, (i + 1) * cw, ch)) for i, n in enumerate(names["names"])}


WALLS = sheet("interior-wallpaper-16x48")
FLOORS = sheet("interior-floor-48x48")
PEOPLE = ["human", "elf", "wizard", "halfling", "dwarf"]
IDS = {
    "human": ("wallpaper-linen", "wallpaper-sprig", "floor-planks", "floor-checker"),
    "elf": ("wallpaper-moss", "wallpaper-fern", "floor-birch", "floor-leaf"),
    "wizard": ("wallpaper-stars", "wallpaper-runes", "floor-starlit", "floor-rune"),
    "halfling": ("wallpaper-burrow", "wallpaper-daisy", "floor-earth", "floor-rush"),
    "dwarf": ("wallpaper-ashlar", "wallpaper-ironband", "floor-slate", "floor-ironplate"),
}


def gallery():
    pw = 192  # a face 3 cells wide at 4x; a floor of 2 by 2 blocks (6 by 6 cells) at 2x, to show the seams
    cols = 4  # per people row: wall, wall, floor, floor
    w = cols * (pw + 16) + 120
    h = len(PEOPLE) * (pw + 28) + 20
    out = Image.new("RGBA", (w, h), (24, 20, 18, 255))
    d = ImageDraw.Draw(out)
    for r, p in enumerate(PEOPLE):
        y = 14 + r * (pw + 28)
        d.text((6, y + pw // 2), p, fill=(230, 220, 200, 255))
        for c, id_ in enumerate(IDS[p]):
            x = 120 + c * (pw + 16)
            if id_.startswith("wallpaper"):
                strip = WALLS[id_]
                face = Image.new("RGBA", (48, 48))
                for i in range(3):
                    face.paste(strip.crop((0, 0, 16, 48)), (i * 16, 0))
                out.alpha_composite(face.resize((pw, pw), Image.NEAREST), (x, y))
            else:
                blk = FLOORS[id_]
                patch = Image.new("RGBA", (96, 96))
                for i in range(2):
                    for j in range(2):
                        patch.paste(blk, (i * 48, j * 48))
                out.alpha_composite(patch.resize((pw, pw), Image.NEAREST), (x, y))
            d.text((x, y + pw + 4), id_, fill=(230, 220, 200, 255))
    return out


def room(data, crop, wall_id, floor_id):
    x0, y0, x1, y1 = crop
    sh = Image.open(os.path.join(ART, "interior-human-16x16.png")).convert("RGBA")
    names = json.load(open(os.path.join(ART, "interior-human-16x16.json")))["names"]
    cols = sh.width // TS
    pos = {n: divmod(i, cols) for i, n in enumerate(names)}

    def tile(n):
        r, c = pos["int-human-" + n]
        return sh.crop((c * TS, r * TS, (c + 1) * TS, (r + 1) * TS))

    r0, c0 = pos["int-human-rim"]
    rim = [sh.getpixel((c0 * TS + i, r0 * TS)) for i in range(6)]
    img = Image.new("RGBA", ((x1 - x0) * TS, (y1 - y0) * TS), rim[5])
    for y in range(y0, y1):
        for x in range(x0, x1):
            a = data["cells"].get(f"{x},{y}")
            if not a:
                continue
            cell = tile(a["base"]).copy()
            b = a["base"]
            if b.startswith("flag-"):
                nx, ny = (x % 3) * TS, (y % 3) * TS
                cell = FLOORS[floor_id].crop((nx, ny, nx + TS, ny + TS)).copy()
            elif b.startswith("face-"):
                row = int(b.rsplit("-", 1)[1])
                top = 7 if row == 0 else 0
                strip = WALLS[wall_id].crop((0, row * TS, TS, (row + 1) * TS))
                cell.paste(strip.crop((0, top, TS, TS)), (0, top))
            img.alpha_composite(cell, ((x - x0) * TS, (y - y0) * TS))
    return img.resize((img.width * Z, img.height * Z), Image.NEAREST)


def main():
    data = base.dump()
    g = gallery()
    crop = (29, 21, 56, 32)
    rooms = [room(data, crop, "wallpaper-sprig", "floor-checker"), room(data, crop, "wallpaper-stars", "floor-starlit")]
    h = g.height + sum(r.height for r in rooms) + 30
    w = max(g.width, rooms[0].width)
    out = Image.new("RGBA", (w, h), (24, 20, 18, 255))
    out.alpha_composite(g, (0, 0))
    y = g.height + 10
    for r in rooms:
        out.alpha_composite(r, (0, y))
        y += r.height + 10
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print("wrote", OUT, out.size)


if __name__ == "__main__":
    main()

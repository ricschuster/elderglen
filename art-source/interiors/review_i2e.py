"""I2e review: the farm house cellar in the stone set at 3x, with a human figure for size, and
the house kitchen's doorway down beside it. Writes `art-source/build/review/i2e-cellar.png`.

    python3 art-source/interiors/review_i2e.py

The picks come from the game's own picker (`dump-shell.ts`, MAP=cellar or the house); the
pictures from `art/interiors/interior-stone-16x16` and `interior-human-16x16`. The ground
shadow and the figure are the key frame's (`keyframe_farmhouse.py`).
"""
import json
import os
import subprocess
import tempfile

from PIL import Image

import keyframe_farmhouse as kf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = kf.ROOT
OUT = os.path.join(ROOT, "art-source", "build", "review", "i2e-cellar.png")
TS, Z = 16, 3
VOID_CLASS = 5


def dump(env_map):
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "dump.cjs")
        subprocess.run(["npx", "rolldown", os.path.join(HERE, "dump-shell.ts"), "-f", "cjs",
                        "-o", js], cwd=ROOT, check=True, capture_output=True)
        env = dict(os.environ, MAP=env_map)
        out = subprocess.run(["node", js], cwd=ROOT, check=True, capture_output=True, text=True,
                             env=env)
    return json.loads(out.stdout)


def draw(data, setname, crop, figure_at=None):
    sheet = Image.open(os.path.join(ROOT, "art", "interiors", f"interior-{setname}-16x16.png")).convert("RGBA")
    names = json.load(open(os.path.join(ROOT, "art", "interiors", f"interior-{setname}-16x16.json")))
    cols = sheet.width // TS
    pos = {n: divmod(i, cols) for i, n in enumerate(names["names"])}
    pre = f"int-{setname}-"

    def tile(name):
        r, c = pos[pre + name]
        return sheet.crop((c * TS, r * TS, (c + 1) * TS, (r + 1) * TS))

    r0, c0 = pos[pre + "rim"]
    rimpx = [sheet.getpixel((c0 * TS + i, r0 * TS)) for i in range(6)]
    x0, y0, x1, y1 = crop
    img = Image.new("RGBA", ((x1 - x0) * TS, (y1 - y0) * TS), rimpx[VOID_CLASS])
    for y in range(y0, y1):
        for x in range(x0, x1):
            a = data["cells"].get(f"{x},{y}")
            if not a:
                continue
            cell = tile(a["base"]).copy()
            p = cell.load()
            if a["rule"]:
                for i, v in enumerate(a["rule"]):
                    if v != 255:
                        p[i % TS, i // TS] = rimpx[v]
            for o in a["overlays"]:
                if pre + o in pos:
                    cell.alpha_composite(tile(o))
            if a["shade"]:
                sh = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
                sp = sh.load()
                c = rimpx[VOID_CLASS]
                for i, v in enumerate(a["shade"]):
                    if v:
                        sp[i % TS, i // TS] = (c[0], c[1], c[2], 77)
                cell.alpha_composite(sh)
            img.alpha_composite(cell, ((x - x0) * TS, (y - y0) * TS))
    if figure_at:
        human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt",
                                      "boots", "hair-short-front"])
        fx, fy = figure_at  # the foot of the figure, in tiles
        gx, gy = (fx - x0) * TS, (fy - y0) * TS
        kf.rs.under(img, gx + human.width / 2, gy, kf.rs.figure_size(), "dirt", 1)
        img.alpha_composite(human, (gx, gy - human.height))
    return img.resize((img.width * Z, img.height * Z), Image.NEAREST)


def main():
    cellar = draw(dump("cellar"), "stone", (0, 0, 19, 17), (2, 4))
    house = draw(dump("house"), "human", (29, 34, 38, 42), (33, 37))
    gap, lab = 16, 18
    canvas = Image.new("RGBA", (gap + cellar.width + gap + house.width + gap,
                                gap + lab + max(cellar.height, house.height) + gap),
                       (50, 46, 44, 255))
    kf.label(canvas, "Cellar, stone set, stairs up (3x)", gap, gap)
    canvas.alpha_composite(cellar, (gap, gap + lab))
    kf.label(canvas, "House kitchen, doorway down (3x)", gap + cellar.width + gap, gap)
    canvas.alpha_composite(house, (gap + cellar.width + gap, gap + lab))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    canvas.save(OUT)
    print("wrote", os.path.relpath(OUT, ROOT), canvas.size)


if __name__ == "__main__":
    main()

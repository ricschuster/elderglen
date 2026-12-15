"""P2b (note 136): smithy, hatter and sawmill as the game composes them, plus old and new shop parts.

    python3 art-source/interiors/brimmer/review_p2b.py

Row one: the three new maps at 2x (rooms, built-ins; grey blocks are the drafts' placeholder
fixtures, furniture comes in P3). Row two: for each map the shop part before (the commit before
P2b, exported with `git archive` into a temp tree) and after, side by side at 2x, cropped to
the shop rooms with their top walls and shifted by the offset between the old and the new map;
the pixel difference of the two crops is printed. Writes `art-source/build/review/p2b-shops.png`.
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "art-source", "build", "review", "p2b-shops.png")
MAPS = ["smithy", "hatter", "sawmill"]
# New tile = old tile + offset; the old shop rects (tiles) to crop around.
OFF = {"smithy": (1, -3), "hatter": (-1, 10), "sawmill": (-1, 2)}
SHOP = {"smithy": [4, 14, 19, 28], "hatter": [1, 15, 19, 29], "sawmill": [3, 15, 29, 30]}  # x0 y0 x1 y1 old
TS, Z = 16, 2
BASE = os.environ.get("OLD_REV", "HEAD~1")


def load_v2():
    spec = importlib.util.spec_from_file_location("rv2", os.path.join(HERE, "review_v2.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def dumps(root, tmp):
    out = {}
    js = os.path.join(tmp, "dump.cjs")
    subprocess.run(["npx", "rolldown", os.path.join(root, "art-source", "interiors", "dump-rooms.ts"), "-f", "cjs",
                    "-o", js], cwd=root, check=True, capture_output=True)
    for m in MAPS:
        r = subprocess.run(["node", js], cwd=root, check=True, capture_output=True, text=True,
                           env={**os.environ, "MAP": m})
        out[m] = json.loads(r.stdout)
    return out


def main():
    v2 = load_v2()
    pics = v2.pictures()
    with tempfile.TemporaryDirectory() as tmp:
        old_root = os.path.join(tmp, "old")
        os.makedirs(old_root)
        subprocess.run(f"git archive {BASE} src art-source/interiors/dump-rooms.ts | tar -x -C {old_root}",
                       shell=True, cwd=ROOT, check=True)
        os.symlink(os.path.join(ROOT, "node_modules"), os.path.join(old_root, "node_modules"))
        for f in ("package.json", "tsconfig.json"):
            subprocess.run(["cp", os.path.join(ROOT, f), old_root], check=True)
        new = {m: v2.game(d, pics) for m, d in dumps(ROOT, tmp).items()}
        # the old tree's dump-rooms.ts is the one archived there
        old = {m: v2.game(d, pics) for m, d in dumps(old_root, tmp).items()}
    import pickle
    pickle.dump((old, new), open(os.environ.get('P2B_CACHE', os.devnull), 'wb'))
    pad, lab = 12, 14
    # row 1
    row1_w = sum(new[m].width * Z + pad for m in MAPS) + pad
    row1_h = max(new[m].height * Z for m in MAPS) + lab + pad
    crops = {}
    for m in MAPS:
        dx, dy = OFF[m]
        x0, y0, x1, y1 = SHOP[m]
        o = old[m].crop((x0 * TS, y0 * TS, (x1 + 1) * TS, (y1 + 1) * TS))
        n = new[m].crop(((x0 + dx) * TS, (y0 + dy) * TS, (x1 + 1 + dx) * TS, (y1 + 1 + dy) * TS))
        diff = ImageChops.difference(o.convert("RGB"), n.convert("RGB")).getbbox()
        cnt = sum(1 for p in ImageChops.difference(o.convert("RGB"), n.convert("RGB")).get_flattened_data() if p != (0, 0, 0))
        print(f"{m}: crop {o.size}, differing pixels {cnt}, bbox {diff}")
        crops[m] = (o, n, cnt)
    row2_w = sum(2 * crops[m][0].width * Z + 3 * pad for m in MAPS) + pad
    row2_h = max(crops[m][0].height * Z for m in MAPS) + lab + pad
    W = max(row1_w, row2_w)
    out = Image.new("RGBA", (W, row1_h + row2_h + pad), (50, 46, 44, 255))
    d = ImageDraw.Draw(out)
    x = pad
    for m in MAPS:
        d.text((x, pad // 2), f"{m} (new; grey = placeholder fixtures)", fill=(235, 225, 205, 255))
        im = new[m]
        out.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (x, lab + pad // 2))
        x += im.width * Z + pad
    y0 = row1_h
    x = pad
    for m in MAPS:
        o, n, cnt = crops[m]
        d.text((x, y0), f"{m} shop part: old | new ({cnt} px differ)", fill=(235, 225, 205, 255))
        for k, im in enumerate((o, n)):
            out.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (x + k * (im.width * Z + pad), y0 + lab))
        x += 2 * o.width * Z + 3 * pad
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")


if __name__ == "__main__":
    main()

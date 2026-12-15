"""P2d (note 136): the new general store as the game composes it, plus the old and new approved parts.

    python3 art-source/interiors/brimmer/review_p2c.py

Row one: the three new maps at 2x (rooms, built-ins; grey blocks are the drafts' placeholder
fixtures, furniture comes in P3). Row two: for each map the shop part before (commit 849584ec, the one before
P2d, exported with `git archive` into a temp tree) and after, side by side at 2x, cropped to
the shop rooms with their top walls and shifted by the offset between the old and the new map;
the pixel difference of the two crops is printed. Writes `art-source/build/review/p2d-store.png`.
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
OUT = os.path.join(ROOT, "art-source", "build", "review", "p2d-store.png")
MAPS = ["general-store"]
# New tile = old tile + offset; the old shop rects (tiles) to crop around.
OFF = (-2, 7)  # new tile = old tile + offset (shop part of the store)
# Approved part (old tiles): the shop with its top wall, bay and door passage.
PARTS = [(2, 16, 23, 33)]
TS, Z = 16, 2
BASE = os.environ.get("OLD_REV", "849584ec")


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
        new = v2.game(dumps(ROOT, tmp)["general-store"], pics)
        old = v2.game(dumps(old_root, tmp)["general-store"], pics)
    pad, lab = 12, 14
    dx, dy = OFF
    pairs = []
    for x0, y0, x1, y1 in PARTS:
        o = old.crop((x0 * TS, y0 * TS, (x1 + 1) * TS, (y1 + 1) * TS))
        n = new.crop(((x0 + dx) * TS, (y0 + dy) * TS, (x1 + 1 + dx) * TS, (y1 + 1 + dy) * TS))
        d = ImageChops.difference(o.convert("RGB"), n.convert("RGB"))
        cnt = sum(1 for p in d.get_flattened_data() if p != (0, 0, 0))
        print(f"part {(x0, y0, x1, y1)}: differing pixels {cnt}, bbox {d.getbbox()}")
        pairs.append((o, n, cnt))
    row1_h = new.height * Z + lab + pad
    row2_w = sum(2 * o.width * Z + 3 * pad for o, _, _ in pairs) + pad
    row2_h = max(o.height * Z for o, _, _ in pairs) + lab + pad
    out = Image.new("RGBA", (max(new.width * Z + 2 * pad, row2_w), row1_h + row2_h + pad), (50, 46, 44, 255))
    d = ImageDraw.Draw(out)
    d.text((pad, pad // 2), "general store (new; grey = placeholder fixtures)", fill=(235, 225, 205, 255))
    out.alpha_composite(new.resize((new.width * Z, new.height * Z), Image.NEAREST), (pad, lab + pad // 2))
    x = pad
    for o, n, cnt in pairs:
        d.text((x, row1_h), f"approved part: old | new ({cnt} px differ)", fill=(235, 225, 205, 255))
        for k, im in enumerate((o, n)):
            out.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (x + k * (im.width * Z + pad), row1_h + lab))
        x += 2 * o.width * Z + 3 * pad
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")


if __name__ == "__main__":
    main()

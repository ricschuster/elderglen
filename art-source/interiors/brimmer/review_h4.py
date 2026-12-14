"""H4 (note 136): the independent review's changed rooms, before (H3 commit) and after, 2x in game.

    python3 art-source/interiors/brimmer/review_h4.py

Draws each changed room twice the way review_h2 does (the rooms picker's picks, packed sheets): once with
the built-ins of commit d6fe0c9a (H3, before the review) and once with the working tree's. For the before
dump the old `src/content/interior-rooms.json` is put in place for the bundle and restored right after.
A human and a Brimmer stand in each crop on the game ground shadow. Writes
`art-source/build/review/h4-review.png`.
"""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402
import review_shadow as rs  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "review", "h4-review.png")
BEFORE = "d6fe0c9a"
ROOMS = os.path.join(ROOT, "src", "content", "interior-rooms.json")
TS, Z = 16, 2
# map, label, crop rect in tiles (x0, y0, x1, y1 inclusive), human and Brimmer foot cells
CROPS = [
    ("burrow-gardener", "potting shed: one shed, benches at the potting spot, seed shelves", (20, 9, 29, 18), (24, 16), (22, 16)),
    ("burrow-retired", "sunroom: plants between the seed shelves", (23, 10, 31, 20), (24, 16), (25, 17)),
    ("burrow-retired", "kitchen: pantry order", (2, 0, 10, 8), (5, 5), (4, 6)),
    ("burrow-young", "living room display case, drawers in Thistle's room", (15, 8, 27, 18), (20, 15), (21, 15)),
    ("burrow-young", "kitchen: pantry order", (15, 0, 22, 8), (17, 6), (18, 6)),
    ("general-store", "child's room: toy crate for the storage crates", (12, 0, 20, 8), (15, 6), (16, 6)),
    ("inn", "pantry: order", (30, 5, 38, 13), (33, 11), (34, 11)),
    ("hatter", "kitchen: pantry order", (16, 0, 24, 7), (19, 5), (20, 5)),
    ("smithy", "kitchen: pantry order", (0, 0, 10, 7), (8, 5), (9, 5)),
    ("sawmill", "pantry: order", (24, 7, 30, 15), (27, 12), (28, 12)),
]


def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def dumps(v3a, maps):
    v3a.MAPS = maps
    return v3a.dumps()


def before_dumps(v3a, maps):
    old = subprocess.run(["git", "show", f"{BEFORE}:src/content/interior-rooms.json"], cwd=ROOT, check=True,
                         capture_output=True).stdout
    with tempfile.TemporaryDirectory() as d:
        keep = os.path.join(d, "rooms.json")
        shutil.copy(ROOMS, keep)
        try:
            open(ROOMS, "wb").write(old)
            return dumps(v3a, maps)
        finally:
            shutil.copy(keep, ROOMS)


def crop(im, rect, feet, human, brim):
    x0, y0, x1, y1 = rect
    c = im.crop((x0 * TS, y0 * TS, (x1 + 1) * TS, (y1 + 1) * TS))
    for who, (fx, fy) in sorted(zip((human, brim), feet), key=lambda p: p[1][1]):
        cx, gy = (fx - x0) * TS + TS / 2, (fy - y0 + 1) * TS - 1
        rs.under(c, cx, gy, rs.figure_size(), "dirt", 1)
        c.alpha_composite(who, (int(cx - who.width / 2), int(gy - who.height + 1)))
    return c.resize((c.width * Z, c.height * Z), Image.NEAREST)


def main():
    v3a = mod("rv3a", os.path.join(HERE, "review_v3a.py"))
    v2 = v3a.load_v2()
    pics = v2.pictures()
    maps = sorted({c[0] for c in CROPS})
    after, before = dumps(v3a, maps), before_dumps(v3a, maps)
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-curls-short-front"])
    games = {m: (v2.game(before[m], pics), v2.game(after[m], pics)) for m in maps}
    rows = []
    for m, label, rect, f1, f2 in CROPS:
        b, a = (crop(g, rect, (f1, f2), human, brim) for g in games[m])
        rows.append((f"{m}: {label}", b, a))
    pad, lab = 14, 16
    rw = max(b.width + a.width for _, b, a in rows) + 3 * pad
    cols = 2
    cw = rw
    heights = [max(b.height, a.height) + lab + pad for _, b, a in rows]
    colh = [sum(heights[i::cols]) for i in range(cols)]
    out = Image.new("RGBA", (cw * cols + pad, max(colh) + pad + 20), (50, 46, 44, 255))
    d = ImageDraw.Draw(out)
    d.text((pad, 4), "H4 review: before (H3) left, after right, 2x in game", fill=(235, 225, 205, 255))
    ys = [24] * cols
    for i, (t, b, a) in enumerate(rows):
        col = i % cols
        x, y = pad + col * cw, ys[col]
        d.text((x, y), t, fill=(235, 225, 205, 255))
        out.alpha_composite(b, (x, y + lab))
        out.alpha_composite(a, (x + b.width + pad, y + lab))
        ys[col] += heights[i]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")


if __name__ == "__main__":
    main()

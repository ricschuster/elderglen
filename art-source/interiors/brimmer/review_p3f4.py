"""P3f4 (note 136): placement of the P3f pieces and flipped seats, each family part before and after.

    python3 art-source/interiors/brimmer/review_p3f4.py [map ...]

Before is the P3f3 state (commit 6be88ab9: its sheets and its `interior-rooms.json` built-ins), after is the
working tree, both composed as the game does at 2x (review_v2's drawing). Prints any fixture cell left with
no art (none should be). A human and a Brimmer stand on the ground shadow in the retired parlour.
Writes `art-source/build/review/p3f4-review.png` (all maps) and, with map names given, only those rows.
"""
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402
import review_shadow as rs  # noqa: E402

BASE = "6be88ab9"
OUT = os.path.join(ROOT, "art-source", "build", "review", "p3f4-review.png")
MAPS = ["general-store", "smithy", "hatter", "sawmill", "inn", "burrow-gardener", "burrow-retired", "burrow-young"]
SHOPLIKE = {"tap room", "guest rooms", "courier's room", "shop", "shop bay", "smithy shop", "forge", "hat shop",
            "workroom", "workshop"}
TS, Z = 16, 2


def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def git(path):
    return subprocess.run(["git", "show", f"{BASE}:{path}"], cwd=ROOT, check=True, capture_output=True).stdout


def old_pictures():
    pics = {}
    names = subprocess.run(["git", "ls-tree", "--name-only", BASE, "art/interiors/"], cwd=ROOT, check=True,
                           capture_output=True, text=True).stdout.split()
    for f in names:
        if not f.endswith(".json"):
            continue
        meta = json.loads(git(f))
        sheet = Image.open(io.BytesIO(git(f[:-5] + ".png"))).convert("RGBA")
        cw, ch = meta["cell"]
        cols = sheet.width // cw
        for i, n in enumerate(meta["names"]):
            r, c = divmod(i, cols)
            pics[n] = sheet.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
    return pics


def uncovered(data, pics):
    w = data["width"]
    drawn = set()
    for name, bx, foot, *_ in data["builtins"]:
        p = pics["int-brimmer-" + name]
        for yy in range(foot - p.height // TS + 1, foot + 1):
            for xx in range(bx, bx + p.width // TS):
                drawn.add((xx, yy))
    return [(i % w, i // w) for i, v in enumerate(data["fixtures"]) if v and (i % w, i // w) not in drawn]


def main():
    v3a = mod("rv3a", os.path.join(HERE, "review_v3a.py"))
    v2 = v3a.load_v2()
    v3a.MAPS = sys.argv[1:] or MAPS
    new_pics, old_pics = v2.pictures(), old_pictures()
    now = json.load(open(os.path.join(ROOT, "src", "content", "interior-rooms.json")))["maps"]
    was = json.loads(git("src/content/interior-rooms.json"))["maps"]
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-curls-short-front"])
    rows = []
    for m, data in v3a.dumps().items():
        bad = uncovered(data, new_pics)
        print(m, "uncovered fixture cells:", bad or "none")
        old = dict(data, builtins=was[m]["builtins"])
        homes = [r["rect"] for r in now[m]["rooms"] if r["name"] not in SHOPLIKE]
        x0 = max(0, min(r[0] for r in homes) - 1)
        y0 = max(0, min(r[1] for r in homes) - 3)
        x1 = min(data["width"], max(r[2] for r in homes) + 2)
        y1 = min(data["height"], max(r[3] for r in homes) + 2)
        pair = []
        for d, pics in ((old, old_pics), (data, new_pics)):
            im = v2.game(d, pics)
            if m == "burrow-retired":
                for who, tx in ((human, 10), (brim, 11)):
                    ground = 20 * TS - 2
                    rs.under(im, tx * TS + TS / 2, ground, rs.figure_size(), "dirt", 1)
                    im.alpha_composite(who, (int(tx * TS + TS / 2 - who.width / 2), ground - who.height))
            pair.append(im.crop((x0 * TS, y0 * TS, x1 * TS, y1 * TS)))
        rows.append((m, pair))
    pad, lab = 14, 14
    W = max(sum(i.width * Z + pad for i in pair) + pad for _, pair in rows)
    H = pad + sum(max(i.height for i in pair) * Z + lab + pad for _, pair in rows)
    out = Image.new("RGBA", (W, H), (50, 46, 44, 255))
    dr = ImageDraw.Draw(out)
    y = pad
    for m, pair in rows:
        x = pad
        for tag, im in zip(("before (P3f3)", "after (P3f4)"), pair):
            dr.text((x, y), f"{m} {tag}", fill=(235, 225, 205, 255))
            out.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (x, y + lab))
            x += im.width * Z + pad
        y += max(i.height for i in pair) * Z + lab + pad
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")


if __name__ == "__main__":
    main()

"""W2 (note 136): the Brimmer windows placed in the eight houses, before (HEAD) and after (working tree) at 2x.

    python3 art-source/interiors/brimmer/review_w2.py

Writes `art-source/build/review/w2-houses.png` (all eight, before and after side by side) and
`w2-houses-crops.png` (the top wall of every room with a hung piece at 4x, a column either side, a human and a Brimmer standing in
the retired parlour crop), and the same crops one house a sheet as `w2-crops-<map>.png`. Prints any fixture cell left with no art.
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

BASE = "HEAD"
OUT = os.path.join(ROOT, "art-source", "build", "review", "w2-houses.png")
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
    chk = mod("chk", os.path.join(HERE, "check_hung.py"))
    v2 = v3a.load_v2()
    v3a.MAPS = MAPS
    new_pics, old_pics = v2.pictures(), old_pictures()
    now = json.load(open(os.path.join(ROOT, "src", "content", "interior-rooms.json")))["maps"]
    was = json.loads(git("src/content/interior-rooms.json"))["maps"]
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                    "hair-curls-short-front"])
    rows, crops = [], []
    for m, data in v3a.dumps().items():
        bad = uncovered(data, new_pics)
        print(m, "uncovered fixture cells:", bad or "none")
        old = dict(data, builtins=was[m]["builtins"])
        homes = [r["rect"] for r in now[m]["rooms"] if r["name"] not in SHOPLIKE]
        x0 = max(0, min(r[0] for r in homes) - 1)
        y0 = max(0, min(r[1] for r in homes) - 3)
        x1 = min(data["width"], max(r[2] for r in homes) + 2)
        y1 = min(data["height"], max(r[3] for r in homes) + 2)
        pair = [v2.game(d, pics).crop((x0 * TS, y0 * TS, x1 * TS, y1 * TS)) for d, pics in ((old, old_pics), (data, new_pics))]
        rows.append((m, pair))
        full = v2.game(data, new_pics)
        seen = set()
        hung, *_ = chk.hung_pieces(data, now[m], new_pics)
        for _i, name, bx, foot, *_r in hung:
            room = next((r for r in now[m]["rooms"] if r["rect"][0] <= bx <= r["rect"][2] and r["rect"][1] - 1 == foot),
                        None)
            if room is None:
                print(m, name, bx, foot, "hangs over no room's top wall")
                continue
            if room["name"] in seen:
                continue
            seen.add(room["name"])
            rx0, ry0, rx1, _ = room["rect"]
            im = full.crop((rx0 * TS - TS, (ry0 - 3) * TS, (rx1 + 2) * TS, (ry0 + 3) * TS))
            if m == "burrow-retired" and room["name"] == "round parlour":
                ground = (ry0 + 1) * TS - 2
                for who, tx in ((human, rx0 + 3), (brim, rx0 + 5)):
                    rs.under(im, (tx - rx0 + 1) * TS + TS / 2, 4 * TS + 14, rs.figure_size(), "dirt", 1)
                    im.alpha_composite(who, (int((tx - rx0 + 1) * TS + TS / 2 - who.width / 2), 4 * TS + 14 - who.height))
            crops.append((m, f"{m}: {room['name']}", im))
    sheet(rows, OUT, Z, True)
    beds = [(t, [im]) for _m, t, im in crops if any(n in t for n in BEDROOMS)]  # W4: the five bedrooms
    sheet(beds, OUT.replace("w2-houses.png", "w4-bedrooms.png"), 4, False)
    lamp_sheet(OUT.replace("w2-houses.png", "w4-table-lamp.png"), next(im for _m, t, im in crops if "Cordelia" in t))
    sheet([(t, [im]) for _m, t, im in crops], OUT.replace("w2-houses.png", "w2-houses-crops.png"), 4, False)
    for m in MAPS:  # one sheet per house too, small enough to look at
        sheet([(t, [im]) for mm, t, im in crops if mm == m], OUT.replace("w2-houses.png", f"w2-crops-{m}.png"), 4, False)


BEDROOMS = ("Cordelia", "Tilda", "Wren", "Linnet", "Hattie")


def lamp_sheet(out_path, crop):
    """W4: the table lamp unlit and lit at 8x on a plain ground, and one bedroom crop at 4x."""
    fur = os.path.join(ROOT, "art-source", "furniture", "brimmer")
    lamps = [Image.open(os.path.join(fur, n)).convert("RGBA") for n in ("brimmer-table-lamp-0.png", "brimmer-table-lamp-0-lit.png")]
    big = crop.resize((crop.width * 4, crop.height * 4), Image.NEAREST)
    out = Image.new("RGBA", (max(big.width, 2 * 16 * 8 + 3 * 14), 16 * 8 + big.height + 3 * 14), (50, 46, 44, 255))
    for i, im in enumerate(lamps):
        ground = Image.new("RGBA", (16, 16), (150, 120, 90, 255))
        ground.alpha_composite(im)
        out.alpha_composite(ground.resize((128, 128), Image.NEAREST), (14 + i * (128 + 14), 14))
    out.alpha_composite(big, (0, 128 + 2 * 14))
    out.save(out_path)
    print(f"wrote {os.path.relpath(out_path, ROOT)} {out.size}")


def sheet(rows, out_path, z, tags):
    pad, lab = 14, 14
    W = max(sum(i.width * z + pad for i in pair) + pad for _, pair in rows)
    H = pad + sum(max(i.height for i in pair) * z + lab + pad for _, pair in rows)
    out = Image.new("RGBA", (W, H), (50, 46, 44, 255))
    dr = ImageDraw.Draw(out)
    y = pad
    for m, pair in rows:
        x = pad
        for tag, im in zip(("before", "after"), pair):
            dr.text((x, y), f"{m} {tag}" if tags else m, fill=(235, 225, 205, 255))
            out.alpha_composite(im.resize((im.width * z, im.height * z), Image.NEAREST), (x, y + lab))
            x += im.width * z + pad
        y += max(i.height for i in pair) * z + lab + pad
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    out.save(out_path)
    print(f"wrote {os.path.relpath(out_path, ROOT)} {out.size}")


if __name__ == "__main__":
    main()

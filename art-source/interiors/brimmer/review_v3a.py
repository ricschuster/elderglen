"""V3a (note 136): the seven other Brimmer maps as the game composes them, in one sheet.

    python3 art-source/interiors/brimmer/review_v3a.py

Uses review_v2's drawing of the rooms picker's picks (`dump-rooms.ts`, once per map through
rolldown and node) at 2x; fixture cells with no art are grey placeholder blocks. Writes
`art-source/build/review/v3a-maps.png`.
"""
import importlib.util
import json
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "art-source", "build", "review", "v3a-maps.png")
MAPS = ["smithy", "hatter", "inn", "sawmill", "burrow-gardener", "burrow-retired", "burrow-young"]
Z = 2


def load_v2():
    spec = importlib.util.spec_from_file_location("rv2", os.path.join(HERE, "review_v2.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def dumps():
    out = {}
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "dump.cjs")
        subprocess.run(["npx", "rolldown", os.path.join(HERE, "..", "dump-rooms.ts"), "-f", "cjs", "-o", js],
                       cwd=ROOT, check=True, capture_output=True)
        for m in MAPS:
            r = subprocess.run(["node", js], cwd=ROOT, check=True, capture_output=True, text=True,
                               env={**os.environ, "MAP": m})
            out[m] = json.loads(r.stdout)
    return out


def main():
    v2 = load_v2()
    pics = v2.pictures()
    imgs = {m: v2.game(d, pics) for m, d in dumps().items()}
    pad, lab = 16, 16
    # three columns, shelf packed by height
    order = [["inn", "smithy"], ["hatter", "sawmill"], ["burrow-gardener", "burrow-retired", "burrow-young"]]
    cols = []
    for col in order:
        w = max(imgs[m].width for m in col) * Z
        h = sum(imgs[m].height * Z + lab + pad for m in col)
        cols.append((col, w, h))
    W = pad + sum(w + pad for _, w, _ in cols)
    H = pad + max(h for _, _, h in cols)
    out = Image.new("RGBA", (W, H), (50, 46, 44, 255))
    d = ImageDraw.Draw(out)
    x = pad
    for col, w, _ in cols:
        y = pad
        for m in col:
            d.text((x, y), f"{m} (grey: placeholder fixtures)", fill=(235, 225, 205, 255))
            im = imgs[m]
            out.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (x, y + lab))
            y += im.height * Z + lab + pad
        x += w + pad
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {W}x{H}, {len(imgs)} maps at {Z}x")


if __name__ == "__main__":
    main()

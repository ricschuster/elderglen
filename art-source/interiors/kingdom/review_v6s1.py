"""V6s1 (note 136): the hall as the game draws it from the packed sheets, beside the key frames.

    python3 art-source/interiors/kingdom/review_v6s1.py

Puts together, as `drawHall` in `src/scenes/farm-draw.ts` does, the region pictures of
`art/interiors/interior-hall-*.png` by state (`src/content/hall-art.json`), the seams, then a human and a
Brimmer on the game's ground shadow behind the entry hall crates, sorted with the fronts by foot. Writes
`art-source/build/review/v6s1-hall-game.png` (all ruined), `-mixed.png` (Foragers' Shelf and Larder done) and
`-restored.png` (3x, not committed), and prints the share of pixels equal to the key frames.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bake_hall as bh  # noqa: E402

kh, kr = bh.kh, bh.kr
ROOT = kh.ROOT
ART = os.path.join(ROOT, "art", "interiors")
DATA = json.load(open(os.path.join(ROOT, "src", "content", "hall-art.json")))
SHEETS = {}


def key_pic(key):
    """A texture by key from the packed sheets (the cell, trimmed to nothing)."""
    if not SHEETS:
        for f in os.listdir(ART):
            if f.startswith("interior-hall-") and f.endswith(".json"):
                meta = json.load(open(os.path.join(ART, f)))
                im = Image.open(os.path.join(ART, f[:-5] + ".png")).convert("RGBA")
                cw, ch = meta["cell"]
                cols = im.width // cw
                for i, n in enumerate(meta["names"]):
                    r, c = divmod(i, cols)
                    SHEETS[n] = im.crop((c * cw, r * ch, c * cw + cw, r * ch + ch))
    return SHEETS[key]


def states(done):
    rooms = [r["room"] for r in DATA["regions"].values() if "room" in r]
    return {n: ("restored" if (r.get("room") in done if "room" in r else all(x in done for x in rooms)) else "ruined")
            for n, r in DATA["regions"].items()}


def game(done, figures, pal):
    st = states(done)
    w, h = DATA["size"]
    out = Image.new("RGBA", (w, h))
    for n in ["shared"] + [n for n in DATA["regions"] if n != "shared"]:
        x0, y0 = DATA["regions"][n]["rect"][:2]
        out.alpha_composite(key_pic(f"int-hall-{n}-{st[n]}"), (x0, y0))
    if st["shared"] == "ruined":
        for s in DATA["seams"]:
            if st[s["region"]] == "restored":
                out.alpha_composite(key_pic(s["key"]), (s["x"], s["y"]))
    stand = [(f["foot"] - 4, key_pic(f["key"]), f["x"], f["y"], False) for f in DATA["fronts"] if st[f["region"]] == f["state"]]
    if figures:
        for im, x, ground in figures:
            stand.append((ground, im, x, ground - im.height, True))
    for _, im, x, y, fig in sorted(stand, key=lambda s: s[0]):
        if fig:
            kh.rs.under(out, x + im.width / 2, y + im.height, kh.rs.figure_size(), "dirt", 1)
        out.alpha_composite(im, (x, y))
    return out


def same(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return 100.0 * (a == b).all(-1).mean()


def people(pal):
    human = Image.new("RGBA", (16, 36))
    for layer in ("hair-side-part-back", "body", "eyes", "trousers", "shirt", "boots", "hair-side-part-front"):
        im = kh.kf.person("human-m", [layer])
        if layer.startswith("hair"):
            arr = np.asarray(im).copy()
            for src, dst in kh.HAIR.items():
                arr[(arr[..., :3] == src).all(-1) & (arr[..., 3] > 0), :3] = dst
            im = Image.fromarray(arr, "RGBA")
        human.alpha_composite(im)
    # behind the entry hall crates (480, foot row 22): their feet on row 21, the crate tops in front of their legs
    return [(human, 482, 21 * kh.TS + 14), (kh.ko.sage_coat(pal), 498, 21 * kh.TS + 14)]


def main():
    pal, g, w, h, t = bh.setup()
    bh.PAL[0] = pal
    rest_k, ruin_k = bh.frames(pal, g, w, h, t, figures=True)
    rest_0, ruin_0 = bh.frames(pal, g, w, h, t)
    _, mix_k = bh.mixed(pal, g, w, h, t, rest_k, ["foragers", "larder"], figures=True)
    _, mix_0 = bh.mixed(pal, g, w, h, t, rest_0, ["foragers", "larder"])
    figs = people(pal)
    two = {"foragers-shelf", "larder"}
    allr = {r["room"] for r in DATA["regions"].values() if "room" in r}
    for label, done, key, bare, name, title in (
        ("ruined", set(), ruin_k, ruin_0, "v6s1-hall-game.png", "Hall in game, all ruined (baked regions), 3x"),
        ("mixed", two, mix_k, mix_0, "v6s1-hall-game-mixed.png", "Hall in game, Foragers' Shelf and Larder done, 3x"),
        ("restored", allr, rest_k, rest_0, "v6s1-hall-game-restored.png", "Hall in game, all restored, 3x"),
    ):
        plain = game(done, None, pal)
        print(f"{label}: {same(plain, key):.2f} percent equal to the key frame, "
              f"{same(plain, bare):.2f} to it without the review figures")
        kh.kw.framed(game(done, figs, pal), title).save(os.path.join(kh.REVIEW, name))


if __name__ == "__main__":
    main()

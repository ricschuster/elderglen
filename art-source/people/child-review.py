#!/usr/bin/env python3
"""child-review: the halfling child bodies beside the adults (note 121 ruling 19, package V2).

Writes art-source/build/review/child-bodies-4x.png: one block per figure, the down, right
and up idle frames and walk frame 1 of each, layers stacked and recoloured, 4x on the grass,
labelled. Top line: adult halfling f and m in the player's look, then child f and m in the
same look. Bottom line: the four children (Fitch, Pim, Wren, Toby) in their looks from
src/content/villager-looks.json, on the child body with their hairstyle.

Also writes child-walk.gif: the two child bodies (player look, hair-short) and the four
children walking down, right and up side by side, 4x, 100 ms a frame (four frames a
direction).
"""
import importlib.util
import json
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "art-source", "build", "review")
_spec = importlib.util.spec_from_file_location("bodies_review",
                                               os.path.join(HERE, "bodies-review.py"))
br = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(br)
px = br.px
W, H, Z = 16, 36, 4
FRAMES = [(0, 0), (1, 0), (2, 0), (0, 1)]  # (row, frame): down, right, up idle; down walk 1


def load(body, style):
    d = os.path.join(HERE, "walk", body)
    lay = {k: px.read_indexed(os.path.join(d, f"{k}.png"))
           for k in ("body", "boots", "trousers", "shirt")}
    for side in ("back", "front"):
        lay[f"hair-short-{side}"] = px.read_indexed(os.path.join(d, f"hair-{style}-{side}.png"))
    return lay


def figure(lay, r, f, look):
    return br.stack({k: v[r * H:(r + 1) * H, f * W:(f + 1) * W] for k, v in lay.items()}, look)


def main():
    looks = json.load(open(os.path.join(ROOT, "src", "content", "villager-looks.json")))["looks"]
    tones = json.load(open(os.path.join(ROOT, "src", "content", "skin-tones.json")))
    top = [(f"halfling {s}", f"halfling-{s}", "short", br.LOOK) for s in "fm"]
    top += [(f"child {s}", f"halfling-child-{s}", "short", br.LOOK) for s in "fm"]
    kids = []
    for vid, l in looks.items():
        if not l.get("child"):
            continue
        look = {"body": tones[l["body"].split("-")[0]][l["skin"]],
                "hair-short-front": l["hairColour"], "hair-short-back": l["hairColour"],
                "shirt": l["shirt"], "trousers": l["pants"], "boots": l["boots"]}
        kids.append((f"{vid} ({l['hair']})", l["body"].replace("-", "-child-"), l["hair"], look))
    gap, label = 12, 16
    bw = len(FRAMES) * (W * Z + 2)
    cols = max(len(top), len(kids))
    bh = H * Z + label
    img = br.flat(2 * (bh + gap) + gap, cols * (bw + gap) + gap, br.grass())
    labels = []
    for j, line in enumerate((top, kids)):
        for i, (name, body, style, look) in enumerate(line):
            lay = load(body, style)
            x0, y0 = gap + i * (bw + gap), gap + j * (bh + gap)
            for n, (r, f) in enumerate(FRAMES):
                br.paste(img, br.zoom(figure(lay, r, f, look), Z), x0 + n * (W * Z + 2), y0)
            labels.append((x0, y0 + H * Z, f"{name}: down, right, up, walk"))
    im = Image.fromarray(img, "RGBA")
    d = ImageDraw.Draw(im)
    for x, y, t in labels:
        d.text((x + 2, y + 2), t, fill=(250, 246, 230, 255))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "child-bodies-4x.png")
    im.save(path)
    print(f"wrote {os.path.relpath(path, ROOT)} ({im.width} by {im.height})")
    walk_gif(top[2:] + kids)


def walk_gif(figs):
    """The figures walking, a row of them, down then right then up, four frames each."""
    lays = [(load(body, style), look) for _, body, style, look in figs]
    frames = []
    for r in range(3):
        for f in range(4):
            img = br.flat(H * Z + 8, len(lays) * (W * Z + 4) + 4, br.grass())
            for i, (lay, look) in enumerate(lays):
                br.paste(img, br.zoom(figure(lay, r, f, look), Z), 4 + i * (W * Z + 4), 4)
            frames.append(Image.fromarray(img, "RGBA").convert("RGB"))
    path = os.path.join(OUT, "child-walk.gif")
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=100, loop=0)
    print(f"wrote {os.path.relpath(path, ROOT)} ({len(frames)} frames)")


if __name__ == "__main__":
    main()

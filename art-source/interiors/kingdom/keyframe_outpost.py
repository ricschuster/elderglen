"""V6a, V6b1, V6b2 (note 136, V6): the Outpost post room key frame in the kingdom stone set.

    python3 art-source/interiors/kingdom/keyframe_outpost.py

Draws the whole `src/content/maps/outpost.json` (18 by 24, 3 row top walls) at 3x with the set's
PNGs (`seed.py`, the dwarf `render` for the rims, no pilasters), the built-ins on the `fixtures`
layer's blocks (note 86 plan), arches on the north faces, windows on the side faces above the
notice walls, wall lamps, a human at the counter and a Brimmer in the lobby on the game's ground
shadow. Writes `art-source/build/review/v6b2-outpost-3x.png`, `v6b2-outpost-dusk-3x.png` and `v6b2-set-8x.png` (not committed).
"""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import keyframe_farmhouse as kf  # noqa: E402
import review_shadow as rs  # noqa: E402

_spec = importlib.util.spec_from_file_location("kseed", os.path.join(HERE, "seed.py"))
ks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ks)
px, TS = ks.px, ks.TS

MAP = os.path.join(ROOT, "src", "content", "maps", "outpost.json")
REVIEW = os.path.join(ROOT, "art-source", "build", "review")
Z = 3
WALL, DOOR_GID = 7, 9
ARCHES = {4: "l", 5: "m", 6: "r", 11: "l", 12: "m", 13: "r"}  # north faces: a tall 48 px arched recess each side of the door

# built-ins: picture, pixel x, foot row (the cell row the foot stands on)
BUILT = [("pigeonholes", 4 * TS, 4), ("pigeonholes-r", 10 * TS, 4),
         ("crates-a", 4 * TS, 7), ("crates-b", 12 * TS, 7),
         ("counter-outpost", 5 * TS, 8),
         ("notice-wall", 1 * TS, 13), ("board-news", 14 * TS, 13), ("board-orders", 14 * TS + 24, 13),
         ("notice-side", 1 * TS, 15), ("notice-side", 1 * TS, 16), ("notice-side", 1 * TS, 17),
         ("bench", 4 * TS, 15), ("bench", 10 * TS, 15),
         ("crates-b", 15 * TS, 15), ("display-trader", 15 * TS, 18)]
RUGS = [("rug-runner", 6 * TS, 10 * TS), ("mat-rush", 4 * TS, 15 * TS + 8), ("mat-rush", 10 * TS, 15 * TS + 8)]
# wall pieces: picture, tile x, face bottom row, lift px
WALLP = [("window", 2, 12, 16), ("window", 15, 12, 16)]
LAMPS = [(7, 1), (10, 1), (3, 10), (14, 10)]  # tile x, face top row: hung 14 px below the oak plate


def load():
    m = json.load(open(MAP))
    w, h = m["width"], m["height"]
    lay = {la["name"]: la for la in m["layers"]}
    return np.array(lay["ground"]["data"]).reshape(h, w), w, h


def shell(g, w, h, tiles):
    grid = ["".join("." if g[y, x] == 0 else "W" if g[y, x] == WALL else "F" for x in range(w)) for y in range(h)]
    door = {(x, y) for y in range(h) for x in range(w) if g[y, x] == DOOR_GID}

    def face_at(x, y):
        if y <= 3 and x in ARCHES:
            return "face-arch-" + ARCHES[x]
        if x in (2, 15) and 10 <= y <= 12:
            return "face-window"
        return "face-plain-%d" % ((x * 5 + y // 4) % 3)

    def floor_at(x, y):
        by = y // 3
        x = x + by % 3  # a running bond: each band of tiles shifts one cell, so no 48 px grid shows
        bx = x // 3
        hh = (bx * 73856093 ^ by * 19349663 ^ (bx * by * 83492791)) & 0xFFFF
        b = tiles["flag-" + "abcd"[hh % 4]]
        return b[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS]

    return ks.render(grid, face_at, floor_at, tiles, door)


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


SAGE = {(71, 10, 39): "k0", (107, 15, 43): "k1", (148, 27, 47): "k1", (189, 45, 50): "k2", (224, 96, 76): "k3"}


def sage_coat(pal):
    """The Brimmer in a sage coat, hair-short (not the curls, which add a head's worth of height):
    shorter than the human by the body and the hair, step for step as V5c item 8."""
    sh = np.asarray(kf.person("halfling-m", ["shirt"])).copy()
    for rgb, tok in SAGE.items():
        m = (sh[..., :3] == rgb).all(-1) & (sh[..., 3] > 0)
        sh[m, :3] = pal[px.TOKEN_INDEX[tok]][:3]
    out = kf.person("halfling-m", ["hair-short-back", "body", "eyes", "trousers"])
    out.alpha_composite(Image.fromarray(sh, "RGBA"))
    for layer in ("boots", "hair-short-front"):
        out.alpha_composite(kf.person("halfling-m", [layer]))
    return out


def compose(base, tiles, pal, fdefs, dusk=False):
    def dim(a):  # at dusk everything but the lit pictures and the people steps one ramp step down
        return np.vectorize(ks.step_down)(a).astype(np.uint8) if dusk else a

    out = rgba(dim(base), pal)
    out.alpha_composite(rgba(dim(tiles["door-rooms"]), pal), (8 * TS, 0))
    for name, x, y in RUGS:
        out.alpha_composite(rgba(dim(tiles[name]), pal), (x, y))
    for name, tx, row, lift in WALLP:
        im = rgba(tiles[name + ("-night" if dusk else "")], pal)
        out.alpha_composite(im, (tx * TS, (row + 1) * TS - im.height - lift))
    stand = [(rgba(dim(tiles[n]), pal), x, (row + 1) * TS, True) for n, x, row in BUILT]
    human = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = sage_coat(pal)
    stand.append((human, 7 * TS, 10 * TS - 2, False))  # a caller at the counter
    stand.append((brim, 8 * TS + 4, 17 * TS - 2, False))  # a Brimmer in the lobby, for the scale
    for im, x, ground, prop in sorted(stand, key=lambda t: t[2]):
        size = rs.prop_size(im.width) if prop else rs.figure_size()
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    for tx, top in LAMPS:
        lim = rgba(tiles["lamp-lit" if dusk else "lamp"], pal)
        if tx >= 9:
            lim = lim.transpose(Image.FLIP_LEFT_RIGHT)  # the arm points away from the door either side
        out.alpha_composite(lim, (tx * TS, top * TS + 14))
    return out


def framed(pic, title):
    pw, ph = pic.width * Z, pic.height * Z
    pad, lab = 16, 18
    canvas = Image.new("RGBA", (pad + pw + pad, pad + lab + ph + pad), (50, 46, 44, 255))
    ImageDraw.Draw(canvas).text((pad, pad), title, fill=(235, 225, 205, 255))
    canvas.alpha_composite(pic.resize((pw, ph), Image.NEAREST), (pad, pad + lab))
    return canvas


def median_grey(pic, pal):
    a = np.asarray(pic).astype(float)
    void = np.array(pal[ks.VOID][:3], float)
    lit_ = (a[..., 3] > 0) & (np.abs(a[..., :3] - void).sum(-1) > 0)
    g = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    return float(np.median(g[lit_])), float(np.percentile(g[lit_], 25)), float(np.percentile(g[lit_], 75))


def main():
    pal = px.variant_palette("home")
    g, w, h = load()
    tiles = ks.load()
    base, _ = shell(g, w, h, tiles)
    day = compose(base, tiles, pal, kf.defs())
    os.makedirs(REVIEW, exist_ok=True)
    out = os.path.join(REVIEW, "v6b2-outpost-3x.png")
    framed(day, "Outpost post room in the kingdom stone set, V6b2 (3x)").save(out)
    dusk = compose(base, tiles, pal, kf.defs(), dusk=True)
    framed(dusk, "Outpost at dusk: lamps lit, night glass, V6b2 (3x)").save(
        os.path.join(REVIEW, "v6b2-outpost-dusk-3x.png"))
    sh = rgba(ks.sheet(tiles), pal)
    bg = Image.new("RGBA", sh.size, (122, 108, 94, 255))
    bg.alpha_composite(sh)
    bg.resize((sh.width * 8, sh.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v6b2-set-8x.png"))
    med, q1, q3 = median_grey(day, pal)
    print(f"keyframe {os.path.relpath(out, ROOT)}: {len(BUILT)} built-ins, {len(WALLP)} windows, "
          f"{len(LAMPS)} lamps; median grey {med:.0f} (quartiles {q1:.0f} to {q3:.0f})")


if __name__ == "__main__":
    main()

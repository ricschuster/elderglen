"""V6f (note 136, V6 ruling 4): the Outpost steward's rooms key frame, a Brimmer home in stone.

    python3 art-source/interiors/kingdom/keyframe_steward.py

Draws the whole `src/content/maps/outpost-rooms.json` (19 by 21, 3 row top walls) at 3x: the kingdom
stone outer walls and worn flags (`seed.py` PNGs), Brimmer timber (sitting room) and plaster (bedroom)
faces on the inner partitions with a plaster pier where one meets the stone (`seed_steward.py`),
Brimmer plank and rush floors in the sitting room and bedroom, built-ins on the `fixtures` blocks
(Brimmer kitchen, pantry, hearth, the ledger desk), Brimmer core furniture, windows with night glass,
built-in lamps that light up at dusk (round dithered glow), and a human and a Brimmer on the game's
ground shadow. Writes `art-source/build/review/v6f-steward-3x.png`, `v6f-steward-dusk-3x.png` and
`v6f-set-8x.png` (not committed).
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
import keyframe_outpost as ko  # noqa: E402
import review_shadow as rs  # noqa: E402


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ks = ko.ks
bs = _load("bseed", os.path.join("..", "brimmer", "seed.py"))
st = _load("sseed", "seed_steward.py")
px, TS = ks.px, ks.TS

MAP = os.path.join(ROOT, "src", "content", "maps", "outpost-rooms.json")
COV = os.path.join(ROOT, "art-source", "interiors", "coverings")
REVIEW = os.path.join(ROOT, "art-source", "build", "review")
Z = 3
WALL, DOOR_GID = 7, 9

# rooms (floor rects, inclusive tile cells) and what each takes
SIT = (1, 11, 10, 16)  # the sitting room: Brimmer timber panelling, plank floor
BED = (12, 11, 17, 16)  # Cuthbert's bedroom: Brimmer plaster, a rush mat floor (neat, plain, a reeve's)
WINDOWS = [3, 8, 14]  # north face columns with a window (kitchen, kitchen, pantry)
ARCH_X = {}  # the north wall keeps plain stone and windows; the arches stay on the post room


def inr(r, x, y):
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]


# built-ins: picture, tile x, foot row (the cell row the foot stands on)
BUILT = [("klarder", 1, 3), ("kcounter", 2, 3), ("ksink", 3, 3), ("kcounter", 4, 3), ("krange", 5, 3),
         ("kcounter", 6, 3), ("kcounter", 7, 3), ("kcounter", 8, 3), ("kcounter", 9, 3), ("klarder", 10, 3),
         ("crock-shelf-a", 12, 3), ("pantry-shelf-0", 13, 3), ("bin-0", 14, 3), ("crock-shelf-b", 15, 3),
         ("pantry-shelf-1", 16, 3),
         ("sack-stack", 15, 6),
         ("bookcase-0", 1, 11), ("bookcase-1", 2, 11), ("bookcase-0", 3, 11),
         ("inglenook", 7, 11),
         ("ledger-desk", 2, 14),
         ("shelf-0", 13, 11), ("shelf-1", 14, 11)]
# furniture: style, id, tile x, top row of the footprint
FURN = [("brimmer", "round-table", 2, 5), ("brimmer", "burrow-chair", 1, 5), ("brimmer", "burrow-chair", 4, 5),
        ("brimmer", "burrow-chair", 3, 7), ("brimmer", "burrow-plant", 10, 4),
        ("brimmer", "burrow-chair", 2, 15), ("brimmer", "burrow-rug", 4, 15),
        ("brimmer", "armchair", 7, 14), ("brimmer", "hat-peg-lamp", 8, 14), ("brimmer", "armchair", 9, 14),
        ("brimmer", "burrow-plant", 1, 16),
        ("brimmer", "quilt-bed", 15, 11), ("brimmer", "burrow-rug", 13, 14), ("brimmer", "favour-shelf", 13, 14),
        ("brimmer", "burrow-plant", 12, 16)]
FURN = [f for f in FURN if not (f[1] == "favour-shelf")]
# wall pieces: style, id, tile x, face bottom row, lift px
WALLP = [("kingdom", "window", 3, 2, 16), ("kingdom", "window", 8, 2, 16), ("kingdom", "window", 14, 2, 16),
         ("brimmer", "ledger-painting", 4, 10, 14), ("brimmer", "timber-window-0", 15, 10, 14),
         ("brimmer", "brimmer-wall-lamp", 6, 2, 14), ("brimmer", "brimmer-wall-lamp", 12, 2, 14),
         ("brimmer", "brimmer-wall-lamp", 9, 10, 14), ("brimmer", "brimmer-wall-lamp", 12, 10, 14)]


def load():
    m = json.load(open(MAP))
    w, h = m["width"], m["height"]
    lay = {la["name"]: la for la in m["layers"]}
    return np.array(lay["ground"]["data"]).reshape(h, w), w, h


def tiles_all():
    t = dict(bs.load())
    t.update(ks.load())
    t.update(st.load())
    for n, _, _ in BUILT:  # Brimmer built-ins the set sheet does not list: read their PNGs as they are
        if n not in t:
            t[n] = px.read_indexed(os.path.join(ROOT, "art-source", "interiors", "brimmer", n + ".png"))
    return t


def shell(g, w, h, tiles):
    grid = ["".join("." if g[y, x] == 0 else "W" if g[y, x] == WALL else "F" for x in range(w)) for y in range(h)]
    cov = px.read_indexed(os.path.join(COV, "floor-rush.png"))

    def face_at(x, y):
        fy = y + 1
        while grid[fy][x] == "W":
            fy += 1
        if fy == 3:  # the stone north wall of the kitchen and pantry
            if x in WINDOWS:
                return "face-window"
            return "face-plain-%d" % ((x * 5) % 3)
        if x == 11:  # where the plaster pier meets the north wall
            return "face-pier"
        if fy == 11 and inr(SIT, x, 11):
            return "tface-post" if x in (4, 7, 10) else "tface-plain-%d" % (x % 2)
        if fy == 11 and inr(BED, x, 11):
            return "bface-patch" if x == 16 else "bface-plain-%d" % (x % 2)
        return "face-plain-%d" % ((x * 5 + y // 4) % 3)

    def floor_at(x, y):
        if inr(SIT, x, y):
            hh = (x // 3 * 73856093 ^ y // 3 * 19349663) & 0xFFFF
            b = tiles["plank-" + "abcd"[hh % 4]]
        elif inr(BED, x, y):
            b = cov
        else:
            by = y // 3
            xx = x + by % 3
            b = tiles["flag-" + "abcd"[ko.pick(xx // 3, by)]]
            x = xx
        return b[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS]

    door = {(5, 19)}
    out, pils = ks.render(grid, face_at, floor_at, tiles, door)
    # a one cell partition between two rooms: the stone render leaves a rim and a void slot; it is drawn
    # as the top of a Brimmer timber partition (oak cap, dark outline), so it reads as a wall not a slit
    for y in range(h):
        for x in range(1, w - 1):
            if grid[y][x] == "W" and ((grid[y][x - 1] == "F" and grid[y][x + 1] == "F") or (x == 11 and 8 <= y <= 10)):
                cell = out[y * TS:(y + 1) * TS, x * TS:(x + 1) * TS]
                cell[:] = ks.Sd(3)
                cell[:, 0:2] = ks.Sd(2)
                cell[:, TS - 2:] = ks.Sd(2)
                cell[:, 2] = ks.Sd(4)
                cell[:, 7:9] = ks.Sd(4)
                cell[:, 0] = ks.O
                cell[:, TS - 1] = ks.O
    return out, pils


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


def fpic(style, stem, pal, dim=None):
    """A furniture picture by file stem, from the Brimmer core set (or the human set for keepsakes)."""
    p = os.path.join(kf.FURN, style, stem + ".png")
    a = px.read_indexed(p)
    return rgba(dim(a) if dim else a, pal)


def wash(out, pal, centres):
    a = np.asarray(out).copy()
    colours = np.array([c[:3] for c in pal], float)
    void = np.array(pal[ks.VOID][:3], float)
    warm = np.array((238, 196, 104), float)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    thr = ko.BAYER[yy % 8, xx % 8]
    for cx, cy in centres:
        d = np.hypot(xx - cx, (yy - cy - 4) * 1.1)
        f = np.clip(1 - d / 26.0, 0, 1) ** 1.4
        m = (f * 1.15 > thr) & (f > 0) & (a[..., 3] > 0)
        m &= np.abs(a[..., :3].astype(float) - void).sum(-1) > 0
        t = np.where(f > 0.55, 0.5, 0.34)[m][:, None]
        mix = a[..., :3][m].astype(float) * (1 - t) + warm * t
        idx = np.abs(mix[:, None, :] - colours[None]).sum(-1).argmin(1)
        a[..., :3][m] = colours[idx].astype(np.uint8)
    out.paste(Image.fromarray(a, "RGBA"))


def compose(base, tiles, pal, fdefs, dusk=False):
    def dim(a):  # at dusk everything but the lit pictures and the people steps one ramp step down
        return np.vectorize(ks.step_down)(a).astype(np.uint8) if dusk else a

    out = rgba(dim(base), pal)
    out.alpha_composite(rgba(dim(tiles["doorway"]), pal), (5 * TS, 19 * TS))
    stand, glow = [], []
    for name, tx, row in BUILT:
        stand.append((rgba(dim(tiles[name]), pal), tx * TS, (row + 1) * TS, True))
    for style, fid, tx, ty in FURN:
        f = fdefs[fid]
        fw, fh = f.get("size", [1, 1])
        on = dusk and f.get("light")
        im = fpic(style, fid + ("-0-lit" if on else "-0"), pal, None if on else dim)
        if f.get("rug"):
            out.alpha_composite(im, (int(tx * TS), int(ty * TS)))
        else:
            x = round((tx + fw / 2) * TS - im.width / 2)
            stand.append((im, x, int((ty + fh) * TS), True))
            if on:
                glow.append((x + im.width / 2, (ty + fh) * TS - im.height + 10))
    for style, fid, tx, row, lift in WALLP:
        if style == "kingdom":
            im = rgba(tiles[fid + ("-night" if dusk else "")], pal)
        elif "window" in fid:
            im = fpic(style, fid + ("-0-night" if dusk else "-0") if not fid.endswith("-0") else
                      fid + ("-night" if dusk else ""), pal)
        else:
            on = dusk and fid == "brimmer-wall-lamp"
            im = fpic(style, fid + ("-0-lit" if on else "-0"), pal, None if on else dim)
            if on:
                glow.append((tx * TS + 8, (row + 1) * TS - im.height - lift + 12))
        out.alpha_composite(im, (tx * TS, (row + 1) * TS - im.height - lift))
    human = kf.person("human-m", ["hair-side-part-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-side-part-front"])
    brim = ko.sage_coat(pal)
    stand.append((human, 5 * TS + 8, 13 * TS - 2, False))  # a caller in the sitting room
    stand.append((brim, 5 * TS + 8, 6 * TS - 2, False))  # Cuthbert in the kitchen
    for im, x, ground, prop in sorted(stand, key=lambda t: t[2]):
        size = rs.prop_size(im.width) if prop else rs.figure_size()
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    if dusk:
        wash(out, pal, glow)
        for style, fid, tx, row, lift in WALLP:
            if fid == "brimmer-wall-lamp":  # the lit lamps on top of the glow
                im = fpic(style, fid + "-0-lit", pal)
                out.alpha_composite(im, (tx * TS, (row + 1) * TS - im.height - lift))
    return out


def framed(pic, title):
    pw, ph = pic.width * Z, pic.height * Z
    pad, lab = 16, 18
    canvas = Image.new("RGBA", (pad + pw + pad, pad + lab + ph + pad), (50, 46, 44, 255))
    ImageDraw.Draw(canvas).text((pad, pad), title, fill=(235, 225, 205, 255))
    canvas.alpha_composite(pic.resize((pw, ph), Image.NEAREST), (pad, pad + lab))
    return canvas


def main():
    pal = px.variant_palette("home")
    g, w, h = load()
    tiles = tiles_all()
    base, _ = shell(g, w, h, tiles)
    day = compose(base.copy(), tiles, pal, kf.defs())
    os.makedirs(REVIEW, exist_ok=True)
    framed(day, "Outpost steward's rooms: a Brimmer home in kingdom stone, V6f (3x)").save(
        os.path.join(REVIEW, "v6f-steward-3x.png"))
    dusk = compose(base.copy(), tiles, pal, kf.defs(), dusk=True)
    framed(dusk, "Steward's rooms at dusk: lamps lit, night glass, V6f (3x)").save(
        os.path.join(REVIEW, "v6f-steward-dusk-3x.png"))
    sheet = [[tiles[n] for n in ("face-pier", "ledger-desk", "crock-shelf-a", "crock-shelf-b", "sack-stack")]]
    wd = sum(t.shape[1] + 2 for t in sheet[0]) + 2
    sh = np.zeros((52, wd), np.uint8)
    x = 2
    for t in sheet[0]:
        sh[2:2 + t.shape[0], x:x + t.shape[1]] = t
        x += t.shape[1] + 2
    im = rgba(sh, pal)
    bg = Image.new("RGBA", im.size, (122, 108, 94, 255))
    bg.alpha_composite(im)
    bg.resize((im.width * 8, im.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v6f-set-8x.png"))
    print("v6f key frames written to art-source/build/review")


if __name__ == "__main__":
    main()

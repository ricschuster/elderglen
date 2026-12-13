"""I1 (note 133): the farm house key frame, the ground floor at tier 1 in the human cottage set.

    python3 art-source/interiors/keyframe_farmhouse.py

Composes `src/content/maps/house.json` as the game shows it at tier 1: the `ground` layer with
`ground-t1` over it (a tier layer's non empty cell wins), the built-in fixtures of `fixtures`
and `fixtures-t1` (`markers-fixtures*`), the start furniture on its start tiles
(`giveStartFurniture` in `src/core/furniture.ts`, checked with a new game: the same tiles for
every people, the pieces from the player's people's core set, note 133 ruling 4), a human and
a Brimmer standing, each standing sprite on the game's ground shadow. Writes
`art-source/build/review/keyframe-farmhouse.png`: the human start set (top) and the Brimmer
start set (below) at 3x, cropped to the rooms, and the raw set sheet at 4x on the right.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "human"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "placed-machines", "redraw"))
import seed  # noqa: E402
import review_shadow as rs  # noqa: E402
from seed import px, TS  # noqa: E402

MAP = os.path.join(ROOT, "src", "content", "maps", "house.json")
FURN = os.path.join(ROOT, "art-source", "furniture")
PEOPLE = os.path.join(ROOT, "art", "people")
OUT = os.path.join(ROOT, "art-source", "build", "review", "keyframe-farmhouse.png")
WALL, DOOR = 7, 9
CROP = (21, 24, 54, 42)  # tiles x0, y0, x1, y1 (exclusive): the tier 1 rooms and a void margin
Z = 3

# The start set (a new game, layout 6): id, tile x, y. The same tiles for every people.
START = {
    "human": [("oak-bed", 38, 30), ("cottage-hearth", 36, 30), ("farmhouse-table", 34, 33),
              ("rush-chair", 36, 33), ("wool-rug", 34, 34), ("cottage-window", 34, 29),
              ("pottery-plant", 40, 32), ("oriel-keepsake", 40, 35)],
    "brimmer": [("quilt-bed", 38, 30), ("burrow-hearth", 36, 30), ("round-table", 34, 33),
                ("armchair", 36, 33), ("braided-rug", 34, 34), ("round-window", 34, 29),
                ("burrow-plant", 40, 32), ("oriel-keepsake", 40, 35)],
}
# Which face strip each top wall column takes (the rest plain, alternating by column).
STRIPS = {26: "post", 33: "post", 34: "window", 38: "post", 42: "post", 47: "post",
          29: "patch", 50: "patch"}
FIXTURE_ART = {"counter-1": "counter", "counter-2": "counter", "sink": "sink",
               "fridge": "fridge", "stove": "stove", "crib": "crib", "child-bed-1": "child-bed",
               "child-bed-2": "child-bed", "chest-divorce": "divorce-chest",
               "weather-glass": "weather-glass"}
FIXTURE_ROWS = {"crib": 2, "child-bed-1": 2, "child-bed-2": 2}  # footprint rows (I2c)
# Pixels a fixture picture is lifted off the cell's foot (mirrors art-interiors.ts, I2b2).
HUNG_LIFT = {"weather-glass": 8}


def load_map(extra=(), tier=None):
    m = json.load(open(MAP))
    w, h = m["width"], m["height"]
    lay = {l["name"]: l for l in m["layers"]}
    ground = np.array(lay["ground"]["data"]).reshape(h, w)
    t1 = np.array(lay["ground-t1"]["data"]).reshape(h, w)
    ground = np.where(t1 > 0, t1, ground)
    if tier:  # a tier layer's non empty cell wins (the I2c review: nursery and chest)
        for n in tier:
            t = np.array(lay[n]["data"]).reshape(h, w)
            ground = np.where(t > 0, t, ground)
    fixtures = []
    for n in ("markers-fixtures", "markers-fixtures-t1") + tuple(extra):
        for o in lay[n]["objects"]:
            fixtures.append((o["name"], int(o["x"] // TS), int(o["y"] // TS),
                             int(o["width"] // TS)))
    exits = [(int(o["x"] // TS), int(o["y"] // TS)) for o in lay["markers"]["objects"]
             if o.get("type") == "exit"]
    return ground, fixtures, exits


def grid_of(ground):
    x0, y0, x1, y1 = CROP
    rows = []
    for y in range(y0, y1):
        rows.append("".join("." if ground[y, x] == 0 else "W" if ground[y, x] == WALL else "F"
                            for x in range(x0, x1)))
    return rows


# flag-d carries the one grey flag: it comes up once in seven groups, so the grey stays rare
FLAG_BLOCKS = ("flag-a", "flag-b", "flag-c", "flag-a", "flag-b", "flag-c", "flag-d")


def flag_at(tiles, x, y):
    """The floor cell at map tile x, y: a 48x48 flag block picked per 3 by 3 tile group (any
    block joins any other), then the cell's third of it."""
    bx, by = x // 3, y // 3
    h = (bx * 73856093 ^ by * 19349663 ^ (bx * by * 83492791)) & 0xFFFF
    b = tiles[FLAG_BLOCKS[h % len(FLAG_BLOCKS)]]
    cx, cy = (x % 3) * TS, (y % 3) * TS
    return b[cy:cy + TS, cx:cx + TS]


def shell(ground, exits):
    x0, y0, _, _ = CROP
    grid = grid_of(ground)
    doors = {(x - x0, y - y0) for x, y in exits}

    def face_at(x, y):
        gx = x + x0
        return STRIPS.get(gx, "plain-0" if gx % 2 else "plain-1")

    tiles = seed.load()

    def floor_at(x, y):
        # a floor cell between two walls is the door passage through the thick wall (I1c)
        if 0 < x < len(grid[0]) - 1 and grid[y][x - 1] == "W" and grid[y][x + 1] == "W":
            return tiles["passage"]
        return flag_at(tiles, x + x0, y + y0)

    out = seed.render(grid, face_at=face_at, floor_at=floor_at,
                      door_at=lambda x, y: (x, y) in doors, tiles=tiles)
    wear(out, tiles["wear"])
    return hand_caps(out, tiles)


# Worn hollows (I1c hand round): map tile x, y and a pixel nudge. Inside the door, and in
# front of the start hearth (2 tiles wide, so the hollow sits under its middle).
WEAR = [(33, 37, 0, 0), (32, 31, 8, -2)]


def wear(out, w):
    """Lay the `wear` overlay on plain flag pixels only: joints and shade stay."""
    x0, y0, _, _ = CROP
    flat = {seed.I("bark", 5), seed.I("thatch", 5), seed.I("cream", 2)}
    for tx, ty, dx, dy in WEAR:
        ox, oy = (tx - x0) * TS + dx, (ty - y0) * TS + dy
        for yy, xx in zip(*np.nonzero(w)):
            if out[oy + yy, ox + xx] in flat:
                out[oy + yy, ox + xx] = w[yy, xx]


def hand_caps(out, tiles):
    """Swap in the hand drawn wall tops: a cell the rim rule drew exactly as the seed drew a
    named piece takes that piece's PNG (overlays compare and paste their opaque pixels only).
    Cells no named piece covers (thick walls) keep the rule."""
    ref = seed.build()
    names = list(seed.CAPS) + ["cap-top", "face-end-left", "face-end-right"]
    for cy in range(out.shape[0] // TS):
        for cx in range(out.shape[1] // TS):
            cell = out[cy * TS:(cy + 1) * TS, cx * TS:(cx + 1) * TS]
            for n in names:
                m = ref[n] != 0
                if np.array_equal(cell[m], ref[n][m]):
                    hand = tiles[n]
                    cell[m] = hand[m]
                    if n in seed.CAPS:
                        break
    return out


def defs():
    d = json.load(open(os.path.join(ROOT, "src", "content", "furniture.json")))
    d = d if isinstance(d, list) else d.get("furniture", d)
    return {f["id"]: f for f in d}


def pic(style, fid, pal):
    p = os.path.join(FURN, style, fid + "-0.png")
    if not os.path.exists(p):
        p = os.path.join(FURN, "human", fid + "-0.png")  # the keepsake is the same for all
    return Image.fromarray(px.to_rgba(px.read_indexed(p), pal), "RGBA")


def person(kind, layers):
    out = Image.new("RGBA", (16, 36))
    for name in layers:
        im = Image.open(os.path.join(PEOPLE, kind, f"people-{kind}-{name}.png")).convert("RGBA")
        out.alpha_composite(im.crop((0, 0, 16, 36)))
    return out


def window_light(idx, tx, ty):
    """The window's day patch on the floor below it, one step lighter (note 131 ruling 4)."""
    x0, y0, _, _ = CROP
    ox, oy = (tx - x0) * TS, (ty + 1 - y0) * TS
    for yy in range(oy, oy + 2 * TS):
        fade = (yy - oy) / (2 * TS)
        for xx in range(ox - 2, ox + TS + 2):
            if fade > 0.6 and (xx + yy) % 2:
                continue
            i = idx[yy, xx]
            if i and px.RAMP_OF[i] in ("bark", "thatch", "timber", "cream"):
                idx[yy, xx] = seed.step_up(i)


def compose(style, base, fixtures, pal, fdefs):
    x0, y0, _, _ = CROP
    idx = base.copy()
    for fid, tx, ty in START[style]:
        if fdefs[fid].get("kind") == "window":
            window_light(idx, tx, ty)
    out = Image.fromarray(px.to_rgba(idx, pal), "RGBA")
    d = ImageDraw.Draw(out)
    stand = []
    for name, tx, ty, tw in fixtures:
        art = FIXTURE_ART.get(name)
        if art:
            im = Image.fromarray(px.to_rgba(seed.load()[art], pal), "RGBA")
            lift = HUNG_LIFT.get(name, 0)  # a wall piece hangs clear of the worn foot
            rows = FIXTURE_ROWS.get(name, 1)
            stand.append((im, (tx - x0) * TS, (ty + rows - y0) * TS - lift, True))
        else:  # no art yet (none left in the start room since I2b): a dotted box
            bx, by = (tx - x0) * TS, (ty - y0) * TS
            for i in range(0, tw * TS, 2):
                d.point([(bx + i, by), (bx + i, by + TS - 1)], fill=(120, 100, 80, 255))
            for i in range(0, TS, 2):
                d.point([(bx, by + i), (bx + tw * TS - 1, by + i)], fill=(120, 100, 80, 255))
    for fid, tx, ty in START[style]:
        f = fdefs[fid]
        im = pic(style, fid, pal)
        fw, fh = f.get("size", [1, 1])
        if f.get("rug"):
            out.alpha_composite(im, ((tx - x0) * TS, (ty - y0) * TS))
        elif f.get("wall"):
            out.alpha_composite(im, ((tx - x0) * TS, (ty + 1 - y0) * TS - im.height))
        else:
            cx = (tx - x0 + fw / 2) * TS
            stand.append((im, round(cx - im.width / 2), (ty + fh - y0) * TS, True))
    human = person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                               "hair-short-front"])
    brim = person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                 "boots", "hair-curls-short-front"])
    stand.append((human, (31 - x0) * TS, (31 - y0) * TS, False))
    stand.append((brim, (41 - x0) * TS, (32 - y0) * TS, False))
    for im, x, ground, prop in sorted(stand, key=lambda t: t[2]):
        size = rs.prop_size(im.width) if prop else rs.figure_size()
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    return out


def label(canvas, text, x, y):
    ImageDraw.Draw(canvas).text((x, y), text, fill=(235, 225, 205, 255))


def main():
    pal = px.variant_palette("home")
    ground, fixtures, exits = load_map()
    base = shell(ground, exits)
    fdefs = defs()
    panels = [compose(s, base, fixtures, pal, fdefs) for s in ("human", "brimmer")]
    tiles = seed.load()
    sh = Image.fromarray(px.to_rgba(seed.sheet(tiles), pal), "RGBA")
    sh = sh.resize((sh.width * 4, sh.height * 4), Image.NEAREST)
    pw, ph = panels[0].width * Z, panels[0].height * Z
    pad, lab = 16, 18
    W = pad + pw + pad + sh.width + pad
    H = max(pad + 2 * (lab + ph + pad), pad + lab + sh.height + pad + lab + 3 * TS * 4 + pad)
    canvas = Image.new("RGBA", (W, H), (50, 46, 44, 255))
    for i, (p, name) in enumerate(zip(panels, ("human start set", "Brimmer start set"))):
        y = pad + i * (lab + ph + pad)
        label(canvas, f"Farm house, tier 1 ground floor, {name} (3x)", pad, y)
        canvas.alpha_composite(p.resize((pw, ph), Image.NEAREST), (pad, y + lab))
    sx = pad + pw + pad
    label(canvas, "Human cottage set, raw (4x)", sx, pad)
    bg = Image.new("RGBA", sh.size, (122, 108, 94, 255))
    bg.alpha_composite(sh)
    canvas.alpha_composite(bg, (sx, pad + lab))
    # a stair sample (the map has no stairs): left stringer, treads, right stringer, 3 tiles
    st = np.zeros((3 * TS, 3 * TS), np.uint8)
    for r in range(3):
        for c, n in enumerate(("stair-left", "stair-tread", "stair-right")):
            st[r * TS:(r + 1) * TS, c * TS:(c + 1) * TS] = tiles[n]
    st = Image.fromarray(px.to_rgba(st, pal), "RGBA")
    st = st.resize((3 * TS * 4, 3 * TS * 4), Image.NEAREST)
    sy = pad + lab + sh.height + pad
    label(canvas, "Stair sample (4x)", sx, sy)
    canvas.alpha_composite(st, (sx, sy + lab))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    canvas.save(OUT)
    print(f"keyframe {os.path.relpath(OUT, ROOT)} {W}x{H}: {len(tiles)} tiles, "
          f"{sum(1 for v in ground[CROP[1]:CROP[3], CROP[0]:CROP[2]].ravel() if v)} built cells, "
          f"{len(START['human'])} start pieces a people, {len(fixtures)} fixtures")


if __name__ == "__main__":
    main()

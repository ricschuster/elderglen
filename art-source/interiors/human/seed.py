"""I1 (note 133): the human cottage interior set, the farm house's own walls and floor.

Oriel's cottage inside: whitewashed cob walls with an oak wall plate and oak posts, flagstone
floor, and a warm near black (`void` 0) outside the walls (note 133 rulings 1 to 3). This is
the structure pass from a seed: shapes, values and materials; a shape pass follows as its own
package, after which the PNGs are the source and this seed is frozen.

    python3 art-source/interiors/human/seed.py --sheet

Frozen since the I1b shape pass (2026-12-13): the PNGs are the source. `--sheet` rebuilds
`set-sheet.png` (the raw set, 1x) from them; `--force` reseeds every PNG and loses the hand
pass. The functions stay importable: the key frame uses `render` for the rim rule.

What the tiles are:

- `face-*` (16x48): the top wall face, one repeatable strip a column of the 3 row top wall
  (ruling 1); wallpaper later replaces the whole strip (ruling 2). Every strip carries the oak
  wall plate under the cap. Variants: `plain-0`, `plain-1` (two cob mottlings, so the repeat
  does not show), `post` (an oak post into the plate), `window` (an oak lintel over the place
  the `cottage-window` furniture hangs when it stands on the face's bottom row), `patch` (a
  hairline crack and a flaked patch showing the ochre cob under the limewash).
- `cap-*`, `corner-*`, `notch-*`, `stub-top`, `face-end-*` (16x16): the wall tops seen from
  above. The rim is the limewashed top of a 1 tile wall: 7 px wide on the side next to the
  room, the outer part of the tile is the void. They are rendered by one rule, `rim`, from a
  cell's 3x3 neighbourhood (floor, face, wall, void), so the game can use the named tiles or
  the rule. `cap-top` is an overlay for the top row of a face (its top 7 px are the cap line,
  the rest is transparent), so wallpaper never covers the cap.
- `flag-a`, `flag-b`, `flag-c`, `flag-d` (48x48, I1c): the flagstone floor as 3 by 3 tile
  blocks, big warm sandstone flags of mixed sizes, hand placed joints. Any block joins any
  other on every edge: joints cross the top and bottom edges at x 8 and 29, the left and right
  edges at y 14 and 35, square to the edge for 2 px, then wander; flags straddle the block
  edges. `flag-d` holds the one grey flag and the renderer picks it less often. The renderer
  picks a block per 3 by 3 cell group and the cell's third of it. (The seed's own 16x16
  `flag(v)` below is the I1 structure pass.)
- `passage` (16x16, I1c): the floor of the door channel through the thick wall, flags in shade.
- `wear` (16x16, an overlay, I1c): a worn hollow in the flags, laid by hand where feet
  wear the floor (inside the door, before the hearth); only plain flag pixels take it.
- `doorway` (16x16): the exit cell: the passage flags, an oak sill, then the step into the dark.
- `stair-tread`, `stair-left`, `stair-right` (16x16): two oak treads a tile (nosing, the
  shadow under it, the riser); the side cells are cob dwarf walls with an oak stringer.
- `counter`, `sink`, `larder` (16x32): the kitchen's built-in fixtures (Proposed item 2).
- `weather-glass` (16x32, I2b): the start room's wall piece; seeded once by `seed_weather_glass.py`
  (not by `--force`, which would fail without its PNG: the build skips it).
- `stove`, `fridge`, `divorce-chest` (16x32), `crib`, `child-bed` (32x32) (I2c): the other farm house
  fixtures, seeded once by `seed_fixtures.py` (like the weather glass, not by `--force` here).
- `void` (16x16): the void colour, `void` 0.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402


def I(ramp, step):
    return px.INDEX_OF[(ramp, step)]


def L(s):
    return I("limewash", s)


def H(s):
    return I("siding", s)  # oak, as the human furniture


def K(s):
    return I("stone", s)


def C(s):
    return I("cream", s)


def D(s):
    return I("dirt", s)


O = I("timber", 0)  # the warm dark outline of the furniture
O1 = I("timber", 1)
VOID = I("void", 0)
R = 7  # rim width in px: the cap line and the side and bottom caps
TS = 16


def step_down(i):
    """The same ramp one step darker (the floor's contact shade)."""
    if not i:
        return i
    r, s = px.RAMP_OF[i], px.STEP_OF[i]
    return px.INDEX_OF[(r, s - 1)] if s > 0 else i


def step_up(i):
    if not i:
        return i
    r, s = px.RAMP_OF[i], px.STEP_OF[i]
    return px.INDEX_OF.get((r, s + 1), i)


# ---------------------------------------------------------------- the top wall face strips


def _lumps(a, rng, n, y0, y1):
    """Cob lumps on the limewash body: a shaded lower right, a lit upper left; wraps in x."""
    for _ in range(n):
        cx, cy = int(rng.integers(0, 16)), int(rng.integers(y0, y1))
        w = int(rng.integers(2, 4))
        for dx in range(w):
            a[cy, (cx + dx) % 16] = L(4)
        a[cy + 1, (cx + 1) % 16] = L(4)
        a[cy - 1, cx % 16] = L(6)


def face(kind):
    seeds = {"plain-0": 3, "plain-1": 11, "post": 5, "window": 7, "patch": 13}
    rng = np.random.default_rng(seeds[kind])
    a = np.full((48, 16), L(5), np.uint8)
    a[0:7] = L(4)  # under the cap line
    # the oak wall plate
    a[7] = H(5)
    a[8:10] = H(4)
    a[10] = H(3)
    a[11] = O
    for x in rng.choice(16, 4, replace=False):
        a[9, x] = H(3)
    a[8, int(rng.integers(0, 16))] = H(6)
    a[12] = L(2)  # cast shadow under the plate
    a[13] = L(3)
    a[14] = L(4)
    a[40] = L(4)
    _lumps(a, rng, 4, 17, 38)
    # the worn ochre foot and the contact line
    for x in range(16):
        a[41, x] = D(3) if rng.random() < 0.3 else L(4)
        a[42, x] = D(3) if rng.random() < 0.6 else L(4)
        a[43:46, x] = D(3)
        if rng.random() < 0.35:
            a[int(rng.integers(43, 46)), x] = D(2)
    a[46] = D(2)
    a[47] = O1
    if kind == "post":
        a[11:47, 5] = O
        a[11:47, 6] = H(5)
        a[11:47, 7] = H(4)
        a[11:47, 8] = H(3)
        a[11:47, 9] = O
        a[11, 6:9] = H(3)  # the joint into the plate
        for y in (19, 20, 31, 32, 38):
            a[y, 7] = H(3)
        a[24, 8] = H(2)
        a[12:41, 10] = L(3)  # the post's shadow on the cob
        a[46, 5:10] = O1
    elif kind == "window":
        a[14, 1:15] = O
        a[17, 1:15] = O
        a[15:17, 1] = O
        a[15:17, 14] = O
        a[15, 2:14] = H(5)
        a[16, 2:14] = H(3)
        a[16, 4] = H(4)
        a[16, 10] = H(4)
        a[18, 1:15] = L(3)  # the lintel's shadow
        a[19, 1:15] = L(4)
        a[38, 1:15] = L(3)  # under the furniture's sill
    elif kind == "patch":
        # a hairline crack down from the plate, and low down a flake of limewash gone,
        # showing the ochre cob (hand map: '#' the flake's edge, 'd' cob, 'D' its shade, 's' straw)
        for x, y in ((11, 15), (11, 16), (10, 17), (10, 18), (10, 19), (11, 20), (11, 21),
                     (10, 22), (10, 23), (9, 24), (9, 25)):
            a[y, x] = L(3)
        flake = ["..####...",
                 ".#DDDD##.",
                 "#DdddsdD#",
                 "#ddsddd#.",
                 ".##dd##..",
                 "...##...."]
        for dy, row in enumerate(flake):
            for dx, ch in enumerate(row):
                if ch != ".":
                    a[32 + dy, 2 + dx] = {"#": L(3), "D": D(1), "d": D(2),
                                          "s": I("thatch", 5)}[ch]
    return a


FACES = ["plain-0", "plain-1", "post", "window", "patch"]


# ---------------------------------------------------------------- the floor


def _flags(rects, mats, seed):
    """A 16x16 flagstone tile: mortar row 0 and column 0, flags as rectangles. Calm on
    purpose: a soft mortar, one lit top edge, a little wear, so the furniture reads on it."""
    rng = np.random.default_rng(seed)
    a = np.full((16, 16), K(2), np.uint8)
    for (x0, y0, x1, y1), m in zip(rects, mats):
        body = {"g": K(3), "s": C(2)}[m]
        lit = {"g": K(4), "s": C(3)}[m]
        dark = {"g": K(2), "s": C(1)}[m]
        a[y0:y1 + 1, x0:x1 + 1] = body
        a[y0, x0 + 1:x1 - 1] = lit
        for _ in range(max(1, (x1 - x0) * (y1 - y0) // 40)):
            sx, sy = int(rng.integers(x0 + 2, x1)), int(rng.integers(y0 + 2, y1))
            a[sy, sx] = dark
    return a


FLAGS = [
    ([(1, 1, 15, 15)], "g"),
    ([(1, 1, 8, 15), (10, 1, 15, 15)], "gg"),
    ([(1, 1, 15, 6), (1, 8, 15, 15)], "gg"),
    ([(1, 1, 15, 15)], "s"),
    ([(1, 1, 9, 15), (11, 1, 15, 15)], "gs"),
]


def flag(v):
    rects, mats = FLAGS[v]
    return _flags(rects, mats, 40 + v)


def doorway():
    a = flag(0).copy()
    a[6] = O
    a[7] = H(5)
    a[8] = H(4)
    a[9] = O
    a[10] = K(1)
    a[11] = K(1)
    for x in range(16):
        a[12, x] = K(1) if x % 2 else VOID
        a[13, x] = K(1) if x % 4 == 1 else VOID
    a[14:] = VOID
    return a


def stairs():
    t = np.zeros((16, 16), np.uint8)
    for y0 in (0, 8):
        t[y0] = O
        t[y0 + 1] = H(6)
        t[y0 + 2:y0 + 5] = H(5)
        t[y0 + 4, 3:13:4] = H(4)
        t[y0 + 5] = H(3)
        t[y0 + 6:y0 + 8] = H(2)
    left = np.full((16, 16), L(4), np.uint8)
    left[:, 0] = O
    left[:, 1:4] = H(4)  # the oak handrail on top of the stringer
    left[:, 1] = H(5)
    left[:, 4] = O
    left[:, 13] = L(3)
    left[:, 14] = L(2)
    left[:, 15] = O1
    for y in (3, 11):
        left[y, 6:9] = L(5)
    right = left[:, ::-1].copy()
    return t, left, right


# ---------------------------------------------------------------- kitchen fixtures


def _cupboard(h, top=5):
    a = np.zeros((32, 16), np.uint8)
    y0 = 32 - h
    a[y0:, :] = H(3)
    a[y0:, 0] = O
    a[y0:, 15] = O
    a[31] = O
    a[y0] = O
    a[y0 + 1:y0 + top] = H(5)
    a[y0 + top - 1] = H(4)
    a[y0 + top] = O
    for y in range(y0 + top + 2, 30):
        a[y, 3] = H(2)
        a[y, 12] = H(4)
    a[y0 + top + 2, 3:13] = H(2)
    a[29, 3:13] = H(4)
    a[y0 + top + 8, 10] = I("silver", 1)
    return a


def counter():
    return _cupboard(20)


def sink():
    a = _cupboard(20)
    a[13, 3:13] = O
    a[14:17, 3] = O
    a[14:17, 12] = O
    a[14, 4:12] = K(1)
    a[15:17, 4:12] = K(2)
    a[15, 5] = K(3)
    a[17, 3:13] = K(3)
    return a


def larder():
    a = _cupboard(30, top=3)
    a[17, 1:15] = O  # two doors
    a[12, 10] = I("silver", 1)
    a[4:8, 7] = H(2)
    return a


# ---------------------------------------------------------------- walls from above: the rim

# Cell kinds in a grid: 'F' floor or door (inside), 'W' wall, '.' void.


def faces_of(grid):
    """Face row per wall cell (0 top, 2 bottom) where a floor is 1 to 3 cells below with walls
    between; -1 elsewhere."""
    h, w = len(grid), len(grid[0])
    k = np.full((h, w), -1, int)
    for y in range(h):
        for x in range(w):
            if grid[y][x] != "W":
                continue
            for d in (1, 2, 3):
                if y + d >= h:
                    break
                c = grid[y + d][x]
                if c == "F":
                    k[y, x] = 3 - d
                    break
                if c != "W":
                    break
    return k


def masks(grid):
    """Pixel masks: inside (floor and face that is not a band), rimable (cap cells and bands)."""
    h, w = len(grid), len(grid[0])
    k = faces_of(grid)
    inside = np.zeros((h * TS, w * TS), bool)
    rimable = np.zeros_like(inside)
    floorpx = np.zeros_like(inside)
    for y in range(h):
        for x in range(w):
            sl = (slice(y * TS, y * TS + TS), slice(x * TS, x * TS + TS))
            c = grid[y][x]
            if c == "F":
                inside[sl] = True
                floorpx[sl] = True
            elif c == "W" and k[y, x] >= 0:
                cell = np.ones((TS, TS), bool)
                band = np.zeros((TS, TS), bool)
                if k[y, x] == 0 and not (y > 0 and k[y - 1, x] >= 0):
                    band[:R, :] = True  # the cap line along the top of the face
                if x > 0 and grid[y][x - 1] == "F":
                    band[:, :R] = True  # a wall end seen beside a floor
                if x < w - 1 and grid[y][x + 1] == "F":
                    band[:, TS - R:] = True
                inside[sl] = cell & ~band
                rimable[sl] = band
            elif c == "W":
                rimable[sl] = True
    return k, inside, rimable, floorpx


def distance(inside, reach):
    """Euclid distance from each pixel to the nearest inside pixel, capped at reach + 1."""
    hgt, wid = inside.shape
    best = np.full(inside.shape, float(reach + 1))
    pad = np.pad(inside, reach, constant_values=False)
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            dd = (dx * dx + dy * dy) ** 0.5
            if dd > reach:
                continue
            hit = pad[reach + dy:reach + dy + hgt, reach + dx:reach + dx + wid]
            best = np.where(hit & (dd < best), dd, best)
    return best


def rim_colour(d):
    # I1b: a bevel in warm browns, under the furniture in value (no violet limewash steps)
    if d <= 1.0:
        return C(0)  # the lip where the wall top drops to the room, in shade
    if d <= 2.0:
        return C(1)  # the inner bevel
    if d <= R - 1.5:
        return C(2)
    if d <= R - 0.6:
        return C(3)  # the outer edge catches the light
    return O


def render(grid, face_at=None, floor_at=None, door_at=None, tiles=None):
    """The shell of a grid as palette indices: floors, faces, rims, void, contact shade.
    `tiles` (name to array, the hand drawn PNGs) replaces the seed's faces, flags and door."""
    h, w = len(grid), len(grid[0])
    k, inside, rimable, floorpx = masks(grid)
    out = np.full((h * TS, w * TS), VOID, np.uint8)
    if tiles:
        strips = {f: tiles["face-" + f] for f in FACES}
        flags = [flag(v) for v in range(len(FLAGS))]  # floor_at hands in the hand drawn cells
        door = tiles["doorway"]
    else:
        strips = {f: face(f) for f in FACES}
        flags = [flag(v) for v in range(len(FLAGS))]
        door = doorway()
    for y in range(h):
        for x in range(w):
            sl = (slice(y * TS, y * TS + TS), slice(x * TS, x * TS + TS))
            if grid[y][x] == "F":
                if door_at and door_at(x, y):
                    out[sl] = door
                else:
                    v = floor_at(x, y) if floor_at else 0
                    out[sl] = v if isinstance(v, np.ndarray) else flags[v]
            elif k[y, x] >= 0:
                s = strips[face_at(x, y) if face_at else "plain-0"]
                out[sl] = s[k[y, x] * TS:(k[y, x] + 1) * TS]
    d = distance(inside, R + 1)
    for (py, pxx) in zip(*np.nonzero(rimable)):
        dd = d[py, pxx]
        out[py, pxx] = rim_colour(dd) if dd <= R + 0.4 else VOID
    # contact shade: floor pixels next to anything that is not floor go one step darker
    near = distance(~floorpx, 2)
    shade = floorpx & (near <= 2)
    if door_at:
        for y in range(h):
            for x in range(w):
                if grid[y][x] == "F" and door_at(x, y):
                    shade[y * TS:(y + 1) * TS, x * TS:(x + 1) * TS] = False
    for (py, pxx) in zip(*np.nonzero(shade)):
        out[py, pxx] = step_down(out[py, pxx])
    return out


def cut(grid, cx, cy):
    return render(grid)[cy * TS:(cy + 1) * TS, cx * TS:(cx + 1) * TS]


CAPS = {
    # name: (grid, target cell)
    "cap-left": (["WWF", "WWF", "WWF"], (1, 1)),
    "cap-right": (["FWW", "FWW", "FWW"], (1, 1)),
    "cap-bottom": (["FFF", "WWW", "WWW"], (1, 1)),
    "corner-out-tl": (["....", "WWWW", "WWWW", "WWWW", "WFFF", "WFFF"], (0, 1)),
    "corner-out-tr": (["....", "WWWW", "WWWW", "WWWW", "FFFW", "FFFW"], (3, 1)),
    "corner-out-bl": (["WFF", "WFF", "WWW"], (0, 2)),
    "corner-out-br": (["FFW", "FFW", "WWW"], (2, 2)),
    "notch-left": (["FFF", "WFW", "WFW"], (0, 1)),
    "notch-right": (["FFF", "WFW", "WFW"], (2, 1)),
    "stub-top": (["FFF", "FWF", "FWF"], (1, 1)),
}


def cap_top():
    g = ["...", "WWW", "WWW", "WWW", "FFF"]
    a = cut(g, 1, 1).copy()
    a[R:] = 0  # an overlay: below the cap line the face shows
    return a


def face_end(side):
    # a face with floor beside it: the base room's wall end seen from the kitchen
    g = ["....", "FWWW", "FWWW", "FFFF"] if side == "left" else ["....", "WWWF", "WWWF", "FFFF"]
    cx = 1 if side == "left" else 2
    a = cut(g, cx, 2).copy()
    keep = np.zeros((16, 16), bool)
    if side == "left":
        keep[:, :R] = True
    else:
        keep[:, TS - R:] = True
    a[~keep] = 0  # an overlay on the face
    return a


def build():
    tiles = {}
    for f in FACES:
        tiles["face-" + f] = face(f)
    tiles["cap-top"] = cap_top()
    for n, (g, (cx, cy)) in CAPS.items():
        tiles[n] = cut(g, cx, cy)
    tiles["face-end-left"] = face_end("left")
    tiles["face-end-right"] = face_end("right")
    for v in range(len(FLAGS)):
        tiles[f"flag-{v}"] = flag(v)
    tiles["doorway"] = doorway()
    t, sl, sr = stairs()
    tiles["stair-tread"], tiles["stair-left"], tiles["stair-right"] = t, sl, sr
    tiles["counter"], tiles["sink"], tiles["larder"] = counter(), sink(), larder()
    tiles["void"] = np.full((16, 16), VOID, np.uint8)
    return tiles


SHEET_ROWS = [
    ["face-" + f for f in FACES],
    ["cap-top", "cap-left", "cap-right", "cap-bottom", "corner-out-tl", "corner-out-tr",
     "corner-out-bl", "corner-out-br"],
    ["notch-left", "notch-right", "stub-top", "face-end-left", "face-end-right", "void"],
    ["flag-a", "flag-b", "flag-c", "flag-d", "passage", "doorway", "wear"],
    ["stair-tread", "stair-left", "stair-right", "counter", "sink", "larder", "weather-glass"],
    ["stove", "fridge", "divorce-chest", "crib", "child-bed"],
]


def sheet(tiles, gap=2):
    """The raw set, rows as SHEET_ROWS, each picture top left in its slot, 1x."""
    rows = [[tiles[n] for n in r if n in tiles] for r in SHEET_ROWS]
    wd = max(sum(t.shape[1] + gap for t in r) for r in rows) + gap
    ht = sum(max(t.shape[0] for t in r) + gap for r in rows) + gap
    out = np.zeros((ht, wd), np.uint8)
    y = gap
    for r in rows:
        x = gap
        for t in r:
            out[y:y + t.shape[0], x:x + t.shape[1]] = t
            x += t.shape[1] + gap
        y += max(t.shape[0] for t in r) + gap
    return out


FROZEN = True  # I1b: the PNGs are the source now (the shape pass); --force reseeds


def load():
    """The hand drawn set: every tile PNG in this folder, by name."""
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for r in SHEET_ROWS for n in r}


def main():
    if "--sheet" in sys.argv:  # the set sheet from the PNGs, not from the seed
        px.write_indexed(sheet(load()), os.path.join(HERE, "set-sheet.png"))
        print("wrote set-sheet.png from the PNGs")
        return
    if FROZEN and "--force" not in sys.argv:
        sys.exit("%s is frozen; the shape pass owns the pictures (use --force to reseed, "
                 "--sheet to rebuild set-sheet.png from them)" % os.path.basename(__file__))
    tiles = build()
    for n, a in tiles.items():
        px.write_indexed(a, os.path.join(HERE, n + ".png"))
    px.write_indexed(sheet(tiles), os.path.join(HERE, "set-sheet.png"))
    print(f"wrote {len(tiles)} tiles and set-sheet.png to {os.path.relpath(HERE, ROOT)}")


if __name__ == "__main__":
    main()

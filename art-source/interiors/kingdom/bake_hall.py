"""V6s1 (note 136, owner ruling V6s): the hall's approved key frames baked into region pictures for the game.

Imported by `art-source/interiors/export.py` (`hall()`); not run on its own. Composes the restored day frame
(`keyframe_hall.py`) and the ruined day frame (`keyframe_hall_ruined.py`) at 1x with the review figures left out
(no human, no Brimmer, no figure shadows), and cuts them by the seven regions (`REGIONS` of the ruined composer,
walls included; "shared" is everything outside the six room rects). No art is changed.

- **Seams:** the mixed frame's sill and spill (the ruined composer's `seams`) are cut as one picture per seam room
  (the pixels where the mixed frame with all four seam rooms restored differs from the plain region paste). The game
  draws a room's seam when the room is restored and "shared" is still ruined.
- **Fronts:** the pixels of a standing piece that rise over walkable cells north of its foot row, taken from
  the baked frame of the piece's region and state, so a person can stand behind it. The game sorts each by its foot.
- **Lamps and windows:** the restored built-in lamps (lit at night in restored regions only) and the windows.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import keyframe_hall as kh  # noqa: E402
import keyframe_hall_ruined as kr  # noqa: E402

TS = kh.TS
ROOMS = {"foragers": "foragers-shelf", "larder": "larder", "hearth": "hearth", "last-seat": "last-seat",
         "water": "water-room", "guests": "guests-board"}
SEAM_ROOMS = list(kr.SEAMS)
FIG_GROUND = 16 * TS - 2  # the key frames' review figures stand on this line


class _NoFigures:
    """Leave the key frames' review figures and their ground shadows out while baking."""

    def __enter__(self):
        self.saved = (kh.kf.person, kh.ko.sage_coat, kh.rs.under, kr.figures)
        person, under = kh.kf.person, kh.rs.under
        fig = kh.rs.figure_size()

        def no_person(*a, **k):
            return Image.new("RGBA", person(*a, **k).size)

        def no_under(out, cx, ground, size, *a):
            if ground == FIG_GROUND and size == fig:
                return
            under(out, cx, ground, size, *a)

        kh.kf.person = no_person
        kh.ko.sage_coat = lambda pal: Image.new("RGBA", (16, 32))
        kh.rs.under = no_under
        kr.figures = lambda *a: None
        return self

    def __exit__(self, *exc):
        kh.kf.person, kh.ko.sage_coat, kh.rs.under, kr.figures = self.saved


def setup():
    pal = kh.px.variant_palette("home")
    g, w, h = kh.load()
    kh.G, kh.H = g, h
    t = kh.tiles_all()
    t.update(kr.ruin_pieces())
    t["chimney-breast"] = kh.apply_marks(kh.pic("chimney-breast", t).copy(), kh.json.load(open(kh.MARKS)), kh.BX - 48, 0)
    return pal, g, w, h, t


def frames(pal, g, w, h, t, figures=False):
    """The restored and ruined day frames (RGBA arrays), with or without the review figures."""
    base = kh.shell(g, w, h, t)
    if figures:
        return np.asarray(kh.compose(base.copy(), t, pal)), np.asarray(kr.ruined(base, t, pal, kr.ALL))
    with _NoFigures():
        return np.asarray(kh.compose(base.copy(), t, pal)), np.asarray(kr.ruined(base, t, pal, kr.ALL))


def mixed(pal, g, w, h, t, rest, restored, figures=False):
    """The key frame's mixed frame for a set of restored rooms, and the plain paste it starts from (no seams)."""
    base = kh.shell(g, w, h, t)

    def run():
        plain = kr.ruined(base, t, pal, kr.ALL - set(restored))
        a = np.asarray(plain).copy()
        rm = kr.rect_mask(a.shape, restored)
        a[rm] = rest[rm]
        plain = Image.fromarray(a, "RGBA")
        m = plain.copy()
        sw = kh.rgba(kr.floor_ruin(base, kr.ALL - set(restored), pal), pal)
        kr.tint(sw, pal, kr.ALL - set(restored), False)
        kr.seams(m, pal, t, restored, sw)
        return np.asarray(plain), np.asarray(m)

    if figures:
        return run()
    with _NoFigures():
        return run()


def region_mask(shape, name):
    if name == "shared":
        return ~kr.rect_mask(shape, list(kr.REGIONS))
    return kr.rect_mask(shape, [name])


def walkable(g):
    import json
    m = json.load(open(kh.MAP))
    lay = {la["name"]: la for la in m["layers"]}
    col = np.array(lay["collision"]["data"]).reshape(g.shape)
    return (np.isin(g, (3, 9)) & (col == 0)), col


def pieces(t):
    """Standing pieces per state: (image array RGBA, x, foot px, anchor x, anchor y)."""
    rest = [(kh.rgba(kh.pic(n, t), PAL[0]), x, (row + 1) * TS, x + 8, (row + 1) * TS - 4)
            for n, x, row in kh.BUILT]
    ruin = []
    for n, x, row in kh.BUILT:
        if n in kr.KEEP:
            v = kr.KEEP[n]
            a = t["ruin/" + v] if v else kh.pic(n, t)
            ruin.append((kh.rgba(a, PAL[0]), x, (row + 1) * TS, x + 8, (row + 1) * TS - 4))
    for n, x, foot in kr.STAND:
        ruin.append((kh.rgba(t["ruin/" + kr.RUB7.get((x, foot), n)], PAL[0]), x, foot, x + 6, foot - 3))
    return {"restored": rest, "ruined": ruin}


PAL = [None]


def fronts(frame, plist, g, state):
    """The cut out fronts of the standing pieces: (region, state, x, y, foot, RGBA crop). `hall.json` blocks only the
    walls, so every standing piece is walk through; each one's pixels over walkable cells north of its foot row go in
    front of a person standing there."""
    walk, _ = walkable(g)
    H, W = g.shape
    out = []
    for im, x, foot, ax, ay in plist:
        a = np.asarray(im)[..., 3] > 0
        h, w = a.shape
        top = foot - h
        frow = (foot - 1) // TS
        region = kr.region_of(ax, ay)
        m = np.zeros((H * TS, W * TS), bool)
        ys, xs = np.nonzero(a)
        ys, xs = ys + top, xs + x
        ok = (ys >= 0) & (xs >= 0) & (ys < H * TS) & (xs < W * TS)
        ys, xs = ys[ok], xs[ok]
        cy, cx = ys // TS, xs // TS
        keep = walk[cy, cx] & (cy < frow)
        m[ys[keep], xs[keep]] = True
        m &= region_mask(m.shape, region)
        if not m.any():
            continue
        yy, xx = np.nonzero(m)
        y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
        crop = frame[y0:y1, x0:x1].copy()
        crop[~m[y0:y1, x0:x1]] = 0
        out.append({"region": region, "state": state, "x": int(x0), "y": int(y0), "foot": int(foot), "pic": crop})
    return out


# V6s2 (ruling 4): which pieces block, by state. A restored room blocks its standing furniture (every built-in but the
# Long Table benches and stools, which are the feast seats and the map already blocks the table); a ruined room blocks
# big wreckage (rubble heaps, fallen beams, trestles, barrel staves, standing planks, the reward stands) and the whole
# furniture left standing in the ruin (`kr.KEEP`: cupboard, shelves, sacks, casks, crates, cold hearths, high seat;
# owner, 2026-12-17). A tile
# blocks when the piece has at least BLOCK_PX opaque pixels in its foot row band (the base, not the overhang that
# `fronts` draws). Pieces named here are walkable on purpose so a guarantee holds (see the built note).
BLOCK_PX = 40
# (tx, ty) tiles freed to keep a guarantee: a scroll or the feast start reachable, or no new one tile dead end beside a
# piece (the lectern at 29,16 holds a feast start; the Hearth room's log rack, the Larder's counters and crates, and the
# ruined rubble by the Hearth, Larder and Last Seat scrolls (3,7 and 50,7: the cold hearth and the high seat block the
# other side) and in room corners each leave one end tile free).
UNBLOCK = {
    "restored": set(),  # owner, 2026-12-17: every restored piece blocks; `fill_nooks` closes the nooks
    "ruined": {(3, 7), (50, 7), (2, 16), (11, 28), (12, 21), (23, 29), (36, 21), (38, 21), (39, 21), (49, 7), (52, 7)},
}
WRECK_PX = 150  # opaque pixels of 256 for a wreck tile to block
LONG_TABLE = (14, 11, 26, 2)  # x, y, w, h in tiles (note 40 decision 9)
RUIN_BLOCKS = ("rubble", "beam", "trestle", "barrel-staves", "plank", "pl-", "reward")


def block_tiles(frame_pieces, g, state):
    """Blocked tiles per region for one state: {region: [[tx, ty], ...]} from the pieces' foot row bands."""
    walk, _ = walkable(g)
    out = {}
    for im, x, foot, ax, ay, name in frame_pieces:
        if state == "ruined" and name not in kr.KEEP and not name.startswith(RUIN_BLOCKS):
            continue
        a = np.asarray(im)[..., 3] > 0
        h, w = a.shape
        top = foot - h
        frow = (foot - 1) // TS
        y0 = max(top, frow * TS)
        band = a[y0 - top:foot - top]
        region = kr.region_of(ax, ay)
        for tx in range(x // TS, (x + w - 1) // TS + 1):
            c0, c1 = max(tx * TS, x) - x, min((tx + 1) * TS, x + w) - x
            if band[:, c0:c1].sum() < BLOCK_PX:
                continue
            if not (0 <= frow < walk.shape[0] and 0 <= tx < walk.shape[1]) or not walk[frow, tx]:
                continue
            if (tx, frow) in UNBLOCK[state]:
                continue
            out.setdefault(region, set()).add((tx, frow))
    return {r: sorted([int(a), int(b)] for a, b in v) for r, v in out.items()}


def fill_nooks(blocks, g):
    """Owner, 2026-12-17: block every one tile dead end the restored pieces leave (behind the tall shelves on the back
    wall, gaps between pieces), repeated until none is left. Dead ends of the bare map stay open; so does a tile the
    player needs (a marker). Each added tile goes to the region it lies in."""
    import json
    walk, col = walkable(g)
    m = json.load(open(kh.MAP))
    keep = set()
    for la in m["layers"]:
        for o in la.get("objects", []):
            if o.get("type") == "region":  # a room's rect, not a spot the player stands on
                continue
            x0, y0 = int(o["x"]) // TS, int(o["y"]) // TS
            x1 = (int(o["x"]) + max(int(o.get("width", 0)) - 1, 0)) // TS
            y1 = (int(o["y"]) + max(int(o.get("height", 0)) - 1, 0)) // TS
            # a service or the plaque is used from a tile beside it: keep those too
            r = 1 if o.get("type") == "service" or o.get("name") == "plaque" else 0
            keep |= {(x, y) for x in range(x0 - r, x1 + r + 1) for y in range(y0 - r, y1 + r + 1)}
    floor = col == 0
    H, W = floor.shape

    def dead(ok):
        out = set()
        for y in range(H):
            for x in range(W):
                if ok[y, x] and sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                                    if 0 <= x + dx < W and 0 <= y + dy < H and ok[y + dy, x + dx]) <= 1:
                    out.add((x, y))
        return out

    base = dead(floor)
    ok = floor.copy()
    for tiles in blocks.values():
        for x, y in tiles:
            ok[y, x] = False
    added = []
    while True:
        new = [p for p in dead(ok) - base if p not in keep]
        if not new:
            break
        for x, y in new:
            ok[y, x] = False
            r = kr.region_of(x * TS + 8, y * TS + 8)
            blocks.setdefault(r, []).append([int(x), int(y)])
            added.append((x, y))
    for r in blocks:
        blocks[r] = sorted(blocks[r])
    return sorted(added)


def block_pieces(t):
    """Standing pieces with names, per state, as `pieces` but with the name last (for the block rules)."""
    ps = pieces(t)
    rest_names = [n for n, x, row in kh.BUILT]
    ruin_names = [n for n, x, row in kh.BUILT if n in kr.KEEP]
    ruin_names += [kr.RUB7.get((x, foot), n) for n, x, foot in kr.STAND]
    return {"restored": [p + (n,) for p, n in zip(ps["restored"], rest_names)],
            "ruined": [p + (n,) for p, n in zip(ps["ruined"], ruin_names)]}


def seam_pictures(plain, mixed_):
    """Per seam room: the pixels the seams change, cropped (x, y, RGBA)."""
    diff = (plain != mixed_).any(-1)
    yy, xx = np.nonzero(diff)
    near = np.array([np.abs(xx - kr.SEAMS[n][1]) + np.abs(yy - (kr.SEAMS[n][2] + kr.SEAMS[n][3]) // 2)
                     for n in SEAM_ROOMS]).argmin(0)
    out = {}
    for i, n in enumerate(SEAM_ROOMS):
        sel = near == i
        ys, xs = yy[sel], xx[sel]
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        crop[ys - y0, xs - x0] = mixed_[ys, xs]
        out[n] = (int(x0), int(y0), crop)
    return out


PLAQUE = (kh.BX - 44, 7, 88, 14)  # x, y, w, h: the plaque over the hearth's hood (`plaque`, 88x14)
MARK = 9  # a mark's box; mark i is centred (9 + 14 i, 7) in the plaque


def marks(rest, ruin):
    """V6s3: the plaque's six marks. The lit pictures are the six gems cut from the restored frame (cut by the pixels
    that differ from the plaque's brown, so the dark rim goes with them); the one unlit picture is a socket cut from the
    ruined frame's plaque (the ruined hand art, not darkened) by the round mask the socket was drawn with."""
    px, py, _, _ = PLAQUE
    spots = [(px + 9 + 14 * i - 4, py + 7 - 4) for i in range(6)]
    lit = []
    for x, y in spots:
        a = rest[y:y + MARK, x:x + MARK].copy()
        bg = a[0, 0].copy()
        a[(a == bg).all(-1)] = 0
        lit.append(a)
    x, y = spots[2]
    un = ruin[y:y + MARK, x:x + MARK].copy()
    yy, xx = np.mgrid[-4:5, -4:5]
    un[np.hypot(xx, yy) > 4.3] = 0
    return {"plaque": [px, py, px + PLAQUE[2], py + PLAQUE[3]], "spots": [list(s) for s in spots], "unlit": un, "lit": lit}


def bake():
    """Everything the export writes: region pictures, seams, fronts, lamps, windows."""
    pal, g, w, h, t = setup()
    PAL[0] = pal
    rest, ruin = frames(pal, g, w, h, t)
    plain, mix = mixed(pal, g, w, h, t, rest, SEAM_ROOMS)
    regions = {}
    for n in [*kr.REGIONS, "shared"]:
        if n == "shared":
            m = region_mask(rest.shape, n)
            pics = {}
            for st, f in (("restored", rest), ("ruined", ruin)):
                a = f.copy()
                a[~m] = 0
                pics[st] = a
            rect = (0, 0, w * TS, h * TS)
        else:
            x0, y0, x1, y1 = kr.REGIONS[n]
            pics = {"restored": rest[y0:y1, x0:x1].copy(), "ruined": ruin[y0:y1, x0:x1].copy()}
            rect = (x0, y0, x1, y1)
        regions[n] = {"rect": rect, "room": ROOMS.get(n), "pics": pics}
    ps = pieces(t)
    fr = fronts(rest, ps["restored"], g, "restored") + fronts(ruin, ps["ruined"], g, "ruined")
    bp = block_pieces(t)
    blocks = {st: block_tiles(bp[st], g, st) for st in ("restored", "ruined")}
    # The Long Table stands only when "shared" is restored: its footprint blocks there; the ruined hall blocks only the
    # wreckage on it (owner, 2026-12-17). The feast layer blocks it again while the feast is held.
    tx0, ty0, tw, th = LONG_TABLE
    shared = {tuple(p) for p in blocks["restored"].get("shared", [])}
    shared |= {(x, y) for x in range(tx0, tx0 + tw) for y in range(ty0, ty0 + th)}
    blocks["restored"]["shared"] = sorted([int(a), int(b)] for a, b in shared)
    # The ruined Long Table is one hand drawn wreck picture (`kr.TABLE`), not a piece: block rows 11 and 12 where it covers
    # at least WRECK_PX of a tile, and fill one tile gaps between blocks (no dead end nooks); rows 10 and 13 hold the feast
    # seats and the cross corridor, and the gap at the aisle stays open.
    ruined = {tuple(p) for p in blocks["ruined"].get("shared", [])}
    for n, x, y in kr.TABLE:
        a = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ruin", n + ".png")).convert("RGBA"))[..., 3] > 0
        for ty in (11, 12):
            for tx in range(x // TS, (x + a.shape[1]) // TS + 1):
                ys = slice(max(0, ty * TS - y), max(0, (ty + 1) * TS - y))
                xs = slice(max(0, tx * TS - x), max(0, (tx + 1) * TS - x))
                if a[ys, xs].sum() >= WRECK_PX:
                    ruined.add((tx, ty))
    for ty in (11, 12):
        for tx in range(LONG_TABLE[0], LONG_TABLE[0] + LONG_TABLE[2]):
            if (tx - 1, ty) in ruined and (tx + 1, ty) in ruined:
                ruined.add((tx, ty))
    blocks["ruined"]["shared"] = sorted([int(a), int(b)] for a, b in ruined)
    print("restored nooks filled:", fill_nooks(blocks["restored"], g))
    print("ruined nooks filled:", fill_nooks(blocks["ruined"], g))
    lamps = [{"x": l[0], "y": l[1], "flip": l[0] > 384, "region": kr.region_of(l[0] + 4, l[1] + 4)} for l in kh.LAMPS]
    windows = [{"x": x, "y": y, "region": kr.region_of(x + 8, y + 16)} for x, y in kh.WINP]
    return {"regions": regions, "seams": seam_pictures(plain, mix), "fronts": fr, "lamps": lamps, "windows": windows, "blocks": blocks,
            "marks": marks(rest, ruin), "size": (w * TS, h * TS)}

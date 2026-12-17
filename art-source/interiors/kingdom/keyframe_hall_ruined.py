"""V6r1 (note 136, ruined hall key frame on the T plan): the village hall RUINED, seed.

    python3 art-source/interiors/kingdom/keyframe_hall_ruined.py

Reuses `keyframe_hall.py` (map, shell, tiles, pic, wash, figures) by import and draws the ruined state from the
frozen ruin pieces (`seed_ruin.py`, `ruin/`). The ruin is split into regions: the six rooms (Foragers' Shelf, Larder,
Hearth room, The Last Seat, Water bay, Guests' Board bay) and "shared" (the great hall, the hearth bay, the entry hall and
the room passages). A set of ruined regions chooses what is ruined; the rest is the restored frame, pasted by region, so a
mixed frame shows the seams. Ruin is art on the floor only; `hall.json` collision is unchanged. Scrolls stay lit.
Writes `art-source/build/review/v6r1-hall-ruined-3x.png`, `v6r1-hall-ruined-dusk-3x.png`, `v6r1-hall-mixed-3x.png`
and `v6r1-ruin-set-8x.png` (not committed). The map is not changed.
"""
import importlib.util
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import keyframe_hall as kh  # noqa: E402

_spec = importlib.util.spec_from_file_location("hseed_ruin", os.path.join(HERE, "seed_ruin.py"))
sr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sr)
ko, kw, kf, rs, px, TS = kh.ko, kh.kw, kh.kf, kh.rs, kh.px, kh.TS
REVIEW = kh.REVIEW

# regions: pixel rects (x0, y0, x1, y1), walls included; everything else is "shared"
REGIONS = {
    "foragers": (144, 288, 304, 480), "larder": (560, 288, 720, 480), "hearth": (0, 64, 128, 288),
    "last-seat": (736, 64, 864, 288), "water": (304, 288, 368, 384), "guests": (496, 288, 560, 384),
}
ALL = set(REGIONS) | {"shared"}
FACTOR = {False: 0.64, True: 0.46}  # day, dusk
COLD = np.array([1.0, 0.99, 1.02])


def region_of(x, y):
    for n, (x0, y0, x1, y1) in REGIONS.items():
        if x0 <= x < x1 and y0 <= y < y1:
            return n
    return "shared"


def rect_mask(shape, names):
    m = np.zeros(shape[:2], bool)
    for n in names:
        x0, y0, x1, y1 = REGIONS[n]
        m[y0:y1, x0:x1] = True
    return m


def snap_unique(out, mask, mult, pal, void_rgb):
    """Multiply the masked pixels by `mult` (3 values, or an array per pixel) and snap to the palette (palette steps only)."""
    cols = np.array([c[:3] for c in pal if c is not None], float)
    a = np.asarray(out).copy()
    rgb = a[..., :3]
    mask = mask & (a[..., 3] > 0) & (np.abs(rgb.astype(int) - void_rgb).sum(-1) > 0)
    sel = rgb[mask].astype(float)
    m = mult if np.ndim(mult) == 1 else mult[mask]
    new = sel * m
    uniq, inv = np.unique(new.round(1), axis=0, return_inverse=True)
    idx = np.abs(uniq[:, None, :] - cols[None]).sum(-1).argmin(1)
    rgb[mask] = cols[idx][inv.reshape(-1)].astype(np.uint8)
    out.paste(Image.fromarray(a, "RGBA"))


def tint(out, pal, regions, dusk):
    void = np.array(pal[kh.ks.VOID][:3])
    m = np.ones(np.asarray(out).shape[:2], bool) & ~rect_mask(np.asarray(out).shape, ALL - set(regions))
    snap_unique(out, m, COLD * FACTOR[dusk], pal, void)


# the Long Table's wreckage: name, x, y (the footprint is x 224..640, y 160..224)
TABLE = [("trestle-a", 232, 186), ("plank-a", 262, 172), ("trestle-b", 336, 190), ("plank-b", 400, 214), ("beam-a", 436, 178),
         ("trestle-b", 520, 192), ("trestle-a", 580, 184), ("plank-c", 560, 168), ("stool-broken", 204, 180),
         ("stool-broken", 632, 198), ("plank-b", 300, 160), ("plank-a", 470, 206)]
# flat things on the floor (drawn before the standing pieces)
FLAT = [
    # shared: great hall, bay, entry hall (the centre aisle x 400 to 464 stays clear below y 280)
    ("dust-b", 170, 100), ("dust-b", 640, 100), ("dust-a", 168, 262), ("dust-a", 664, 262), ("dust-b", 236, 160), ("dust-b", 460, 220),
    ("dust-a", 366, 300), ("dust-a", 486, 452), ("dust-a", 360, 462), ("dust-b", 372, 104), ("dust-a", 440, 60),
    ("hole-big", 176, 232), ("hole-big", 604, 236), ("hole-long", 462, 112), ("hole-a", 668, 128), ("hole-big", 362, 336), ("hole-a", 474, 396),
    ("hole-a", 436, 78), ("crack-a", 198, 176), ("crack-a", 596, 168), ("crack-a", 320, 112), ("crack-a", 540, 262), ("crack-b", 250, 246),
    ("crack-b", 504, 140), ("crack-b", 380, 396), ("crack-a", 360, 360), ("crack-b", 489, 330), ("crack-a", 664, 214),
    ("crack-b", 328, 236), ("crack-a", 176, 120), ("crack-a", 400, 484), ("crack-a", 460, 300),
    ("plank-b", 370, 372), ("plank-a", 472, 432), ("plank-c", 180, 210), ("plank-b", 640, 262), ("plank-c", 366, 276),
    # hearth room
    ("hole-big", 34, 146), ("hole-plank", 90, 214), ("hole-plank", 50, 252), ("plank-a", 28, 188), ("plank-b", 60, 236),
    ("plank-c", 96, 176), ("dust-a", 44, 224), ("dust-b", 20, 112), ("crack-a", 24, 130), ("crack-b", 70, 178), ("crack-a", 56, 276),
    # the Last Seat
    ("hole-big", 770, 188), ("hole-a", 808, 232), ("hole-a", 752, 250), ("crack-a", 756, 228), ("crack-a", 800, 150), ("crack-b", 790, 200),
    ("dust-b", 740, 104), ("dust-a", 820, 268), ("crack-b", 836, 190), ("crack-a", 744, 160),
    # Foragers' Shelf
    ("hole-plank", 176, 380), ("hole-big", 240, 424), ("hole-plank", 220, 348), ("plank-a", 238, 408), ("plank-b", 176, 410),
    ("plank-c", 270, 372), ("dust-a", 200, 440), ("dust-b", 164, 340), ("crack-a", 196, 420), ("crack-b", 282, 400), ("crack-a", 166, 458),
    # Larder
    ("hole-big", 628, 366), ("hole-a", 584, 436), ("hole-a", 690, 420), ("crack-a", 600, 400), ("crack-b", 670, 380), ("crack-a", 620, 452),
    ("dust-b", 570, 340), ("dust-a", 650, 458), ("crack-b", 575, 380),
    # the bays
    ("hole-a", 338, 360), ("crack-b", 342, 330), ("dust-a", 332, 322), ("crack-b", 520, 338), ("dust-a", 500, 372), ("hole-a", 508, 360),
]
# standing pieces: name, x, foot y (rubble, wreckage), drawn with a ground shadow, sorted by foot
STAND = [
    ("rubble-c", 266, 240), ("rubble-b", 556, 244), ("beam-b", 238, 132), ("beam-b", 574, 140), ("rubble-a", 164, 278),
    ("rubble-b", 660, 160), ("rubble-a", 356, 456), ("rubble-b", 484, 318), ("rubble-a", 480, 440), ("rubble-a", 192, 108),
    ("rubble-a", 372, 330), ("rubble-b", 366, 468), ("barrel-staves", 600, 222), ("rubble-a", 330, 280),
    ("rubble-a", 20, 244), ("trestle-b", 24, 130), ("rubble-a", 104, 150), ("beam-b", 30, 262),
    ("rubble-a", 744, 150), ("rubble-b", 826, 262), ("beam-b", 776, 200),
    ("trestle-a", 196, 410), ("rubble-a", 172, 460), ("rubble-a", 284, 366), ("barrel-staves", 168, 360),
    ("trestle-b", 596, 400), ("rubble-b", 670, 460), ("rubble-a", 570, 368), ("rubble-a", 330, 366), ("rubble-a", 502, 366),
]
# wall feet and wall faces: weeds, vines, cobwebs, wall cracks (drawn over the wall and the floor edge)
FOLIAGE = [
    ("weed-b", 168, 94), ("weed-a", 214, 96), ("weed-tall", 250, 90), ("weed-b", 290, 94), ("weed-a", 350, 96), ("weed-b", 380, 96),
    ("weed-a", 440, 66), ("weed-tall", 530, 90), ("weed-b", 580, 94), ("weed-a", 618, 96), ("weed-b", 664, 94), ("weed-a", 684, 96),
    ("vine-wall", 186, 66), ("vine-wall", 232, 66), ("vine-wall", 336, 66), ("vine-wall", 504, 66), ("vine-wall", 612, 66),
    ("vine-wall", 690, 66), ("vine-wall", 418, 62), ("vine-corner", 164, 68), ("vine-corner", 408, 262), ("weed-b", 404, 284),
    ("vine-corner", 676, 70), ("weed-a", 360, 285), ("weed-a", 486, 286), ("weed-b", 168, 280), ("weed-a", 678, 282),
    ("cobweb-l", 160, 58), ("cobweb-r", 693, 58), ("cobweb-l", 368, 22), ("cobweb-r", 485, 22), ("cobweb-l", 352, 292),
    ("cobweb-r", 501, 292), ("wall-gap", 270, 70), ("wall-gap", 520, 74), ("wall-gap", 186, 312), ("wall-gap", 620, 316), ("wall-gap", 44, 82), ("wall-gap", 790, 80), ("crack-wall", 260, 68), ("crack-wall", 562, 72), ("crack-wall", 398, 14), ("crack-wall", 468, 20),
    # hearth room
    ("weed-b", 20, 108), ("weed-a", 104, 110), ("vine-wall", 28, 76), ("vine-wall", 62, 76), ("cobweb-l", 16, 66), ("cobweb-r", 120, 66),
    ("weed-b", 20, 266), ("crack-wall", 92, 74),
    # the Last Seat
    ("weed-b", 740, 108), ("weed-a", 824, 110), ("vine-wall", 752, 76), ("vine-wall", 808, 76), ("cobweb-l", 736, 66),
    ("cobweb-r", 840, 66), ("weed-b", 826, 266), ("crack-wall", 780, 74),
    # Foragers' Shelf
    ("weed-b", 164, 330), ("weed-a", 214, 332), ("vine-wall", 178, 306), ("vine-wall", 238, 306), ("cobweb-l", 160, 304), ("cobweb-r", 296, 304),
    ("weed-b", 168, 458), ("weed-a", 290, 458), ("crack-wall", 200, 310),
    # Larder
    ("weed-b", 566, 330), ("weed-a", 618, 332), ("vine-wall", 586, 306), ("vine-wall", 660, 306), ("cobweb-l", 560, 304), ("cobweb-r", 696, 304),
    ("weed-b", 566, 458), ("weed-a", 684, 458), ("crack-wall", 640, 310),
    # the bays
    ("vine-corner", 312, 298), ("weed-a", 340, 378), ("cobweb-l", 336, 306), ("vine-corner", 536, 298), ("weed-a", 518, 378),
    ("cobweb-r", 520, 306),
]
HANG = {"hang-hearth": "hang-hearth-ruin", "banner-seat": "banner-seat-ruin", "hang-forager": "hang-forager-ruin",
        "hang-larder": "hang-larder-ruin", "banner-hall": "banner-hall-ruin", "hang-stitch": "hang-stitch-ruin",
        "tank": "tank-ruin", "guests-board": "board-ruin"}
# restored built-ins that stay in the ruin (as dim wreckage); name -> ruin variant or None for the same piece
KEEP = {"kingdom/crates-c": None, "kingdom/crates-a": None, "brimmer/klarder": None, "kingdom/crock-shelf-a": None,
        "kingdom/crock-shelf-b": None, "brimmer/cask-stack": None, "kingdom/sack-stack": None,
        "reward-forager": "reward-forager-ruin", "reward-hearth": "reward-hearth-ruin", "reward-larder": "reward-larder-ruin",
        "reward-seat": "reward-seat-ruin", "reward-water": "reward-water-ruin", "reward-guests": "reward-guests-ruin",
        "dwarf/hearth-wide-lit": "hearth-wide-cold", "dwarf/hearth-lit": "hearth-cold", "high-seat": "high-seat-ruin"}
SHAFTS = [(252, 98, 252 + 40, 250, 24), (574, 98, 574 - 38, 250, 22)]  # top x, top y, x at the bottom, bottom y, half width
REMNANT = [(336, 424), (448, 520)]  # runner remnants: from y, to y
LAMP_BRACKETS = []


def ruin_pieces():
    t = {}
    for n, a in sr.load_all().items():
        t["ruin/" + n] = a
    return t


def runner_remnant(t, pal, out):
    r96 = t["runner-v"]
    for k, (y0, y1) in enumerate(REMNANT):
        seg = sr.shift(r96[8:96], -2)
        h = seg.shape[0]
        seg = seg.copy()
        top = [3, 9, 1, 12, 5, 0, 8, 14, 2, 10, 6, 1, 11, 4, 13, 7]
        low = [10, 2, 13, 6, 15, 4, 9, 1, 12, 7, 3, 14, 5, 11, 0, 8]
        for x in range(seg.shape[1]):  # a frayed, uneven end at both ends, 2 px steps
            seg[:top[(x // 2 + 5 * k) % 16] * 2] = 0
            seg[h - low[(x // 2 + 3 * k) % 16] * 2:] = 0
        seg[(h // 2 - 9) + k * 3:(h // 2 - 1) + k * 3, 4:22] = 0  # a rotted bite
        seg[(h // 2 + 8):(h // 2 + 12), 14:30] = 0
        for yy in range(h):  # frayed side edges, 1 to 5 px
            seg[yy, :(yy * 3 + k) % 5 + 1] = 0
            seg[yy, seg.shape[1] - ((yy * 7 + 2 * k) % 5 + 1):] = 0
        out.alpha_composite(kh.rgba(seg, pal), (kh.RUNNER[0], y0))


def draw_shaft(out, pal, dusk):
    a = np.asarray(out).copy()
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    thr = ko.BAYER[yy % 8, xx % 8]
    f = np.zeros((h, w))
    for x0, y0, x1, y1, hw in SHAFTS:
        t = np.clip((yy - y0) / (y1 - y0), 0, 1)
        xc = x0 + (x1 - x0) * t
        s = np.clip(1.25 - np.abs(xx - xc) / hw, 0, 1)
        s *= (yy >= y0) & (yy <= y1 + 14)
        s *= np.clip(1.15 - (yy - y0) / (y1 - y0 + 30) * 0.6, 0, 1)
        f = np.maximum(f, s)
    band = (f > 0.45) | ((f > 0.15) & (f / 0.45 > thr))
    band &= (yy >= 98)
    m = np.zeros((h, w, 3))
    m[...] = 1.0
    strength = np.where(f > 0.75, 0.55, np.where(f > 0.45, 0.4, 0.22)) * (0.55 if dusk else 1.0)
    warm = np.array([1.0, 1.0, 0.94]) if not dusk else np.array([0.9, 0.95, 1.05])
    mult = 1 + strength[..., None] * 1.0 * warm
    snap_unique(out, band, mult, pal, np.array(pal[kh.ks.VOID][:3]))


def figures(out, pal, t):
    human = Image.new("RGBA", (16, 36))
    for layer in ("hair-side-part-back", "body", "eyes", "trousers", "shirt", "boots", "hair-side-part-front"):
        im = kf.person("human-m", [layer])
        if layer.startswith("hair"):
            arr = np.asarray(im).copy()
            for src, dst in kh.HAIR.items():
                arr[(arr[..., :3] == src).all(-1) & (arr[..., 3] > 0), :3] = dst
            im = Image.fromarray(arr, "RGBA")
        human.alpha_composite(im)
    for im, x, ground in ((human, 23 * TS + 4, 16 * TS - 2), (ko.sage_coat(pal), 21 * TS + 12, 16 * TS - 2)):
        rs.under(out, x + im.width / 2, ground, rs.figure_size(), "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))


def ruined(base, t, pal, regions, dusk=False):
    """The ruined frame for the given set of ruined regions (names of REGIONS plus 'shared')."""
    on = lambda x, y: region_of(x, y) in regions  # noqa: E731
    out = kh.rgba(base, pal)
    pc = lambda n: kh.rgba(t["ruin/" + n], pal)  # noqa: E731
    sh = "shared" in regions
    for n, x, y in FLAT:
        if on(x + 6, y + 4):
            out.alpha_composite(pc(n), (x, y))
    for n, x, y in TABLE:
        if sh:
            out.alpha_composite(pc(n), (x, y))
    for x, y in kh.WINP:
        if on(x + 8, y + 16):
            out.alpha_composite(kh.rgba(t["window-night" if dusk else "window"], pal), (x, y))
    late, scrolls = [], []
    for name, x, y in kh.WALLP:
        if not on(x + 8, y + 16):
            continue
        if name.startswith("scroll"):
            scrolls.append((name, x, y))
            continue
        if name == "chimney-breast":
            out.alpha_composite(kh.rgba(kh.pic(name, t), pal), (x, y))
            continue
        im = pc(HANG[name])
        if name.startswith(("hang", "banner")):
            s = Image.new("RGBA", im.size, (20, 12, 10, 0))
            s.putalpha(im.getchannel("A").point(lambda v: 90 if v else 0))
            out.alpha_composite(s, (x + 1, y + 2))
        out.alpha_composite(im, (x, y))
    stand = []
    for name, x, row in kh.BUILT:
        if name not in KEEP or not on(x + 8, (row + 1) * TS - 4):
            continue
        v = KEEP[name]
        a = t["ruin/" + v] if v else kh.pic(name, t)
        stand.append((kh.rgba(a, pal), x, (row + 1) * TS, True))
    for n, x, foot in STAND:
        if on(x + 6, foot - 3):
            stand.append((pc(n), x, foot, True))
    for im, x, ground, prop in sorted(stand, key=lambda s: s[2]):
        if "hearth" in str(im) and False:
            pass
        rs.under(out, x + im.width / 2, ground, rs.prop_size(im.width), "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    if sh:
        out.alpha_composite(pc("plaque-ruin"), (kh.BX - 44, 7))
    for n, x, y in FOLIAGE:
        if on(x + 4, y + 4):
            out.alpha_composite(pc(n), (x, y))
    tint(out, pal, regions, dusk)
    if sh:
        draw_shaft(out, pal, dusk)
        for lx, ly, *_ in kh.LAMPS:  # the bracket stubs where the lamps were
            if on(lx + 4, ly + 4):
                out.alpha_composite(pc("bracket-broken"), (lx + 4, ly + 8))
    for name, x, y in scrolls:  # the scrolls stay bright and readable
        out.alpha_composite(kh.rgba(kh.pic(name, t), pal), (x, y))
    figures(out, pal, t)
    return out


def set_sheet(t, pal):
    names = [n[5:] for n in sorted(t) if n.startswith("ruin/")]
    rows, cur, wd = [], [], 2
    for n in names:
        a = t["ruin/" + n]
        if wd + a.shape[1] + 2 > 200:
            rows.append(cur)
            cur, wd = [], 2
        cur.append(a)
        wd += a.shape[1] + 2
    rows.append(cur)
    H = sum(max(a.shape[0] for a in r) + 2 for r in rows) + 2
    out = np.zeros((H, 200), np.uint8)
    y = 2
    for r in rows:
        x = 2
        for a in r:
            out[y:y + a.shape[0], x:x + a.shape[1]] = a
            x += a.shape[1] + 2
        y += max(a.shape[0] for a in r) + 2
    im = kh.rgba(out, pal)
    bg = Image.new("RGBA", (im.width, im.height + 10), (122, 108, 94, 255))
    bg.alpha_composite(im, (0, 10))
    big = bg.resize((bg.width * 8, bg.height * 8), Image.NEAREST)
    ImageDraw.Draw(big).text((8, 6), "V6r1: the ruin pieces (8x)", fill=(235, 225, 205, 255))
    return big


def main():
    pal = px.variant_palette("home")
    g, w, h = kh.load()
    kh.G, kh.H = g, h
    t = kh.tiles_all()
    t.update(ruin_pieces())
    t["chimney-breast"] = kh.apply_marks(kh.pic("chimney-breast", t).copy(), kh.json.load(open(kh.MARKS)), kh.BX - 48, 0)
    base = kh.shell(g, w, h, t)
    day = ruined(base, t, pal, ALL)
    dusk = ruined(base, t, pal, ALL, dusk=True)
    rest_day = kh.compose(base.copy(), t, pal)
    mixed = ruined(base, t, pal, ALL - {"foragers", "larder"})
    rm = rect_mask(np.asarray(mixed).shape, ["foragers", "larder"])
    a = np.asarray(mixed).copy()
    a[rm] = np.asarray(rest_day)[rm]
    mixed = Image.fromarray(a, "RGBA")
    os.makedirs(REVIEW, exist_ok=True)
    kw.framed(day, "Village hall RUINED, all regions, V6r1 seed (3x)").save(os.path.join(REVIEW, "v6r1-hall-ruined-3x.png"))
    kw.framed(dusk, "Village hall RUINED at dusk, V6r1 seed (3x)").save(os.path.join(REVIEW, "v6r1-hall-ruined-dusk-3x.png"))
    kw.framed(mixed, "Village hall MIXED: Foragers' Shelf and Larder restored, the rest ruined, V6r1 (3x)").save(
        os.path.join(REVIEW, "v6r1-hall-mixed-3x.png"))
    set_sheet(t, pal).save(os.path.join(REVIEW, "v6r1-ruin-set-8x.png"))
    for label, im in (("restored day", rest_day), ("ruined day", day), ("ruined dusk", dusk), ("mixed", mixed)):
        d = kw.grey(im, pal)
        print(f"{label}: median grey {d[2]:.0f} (quartiles {d[1]:.0f} to {d[3]:.0f})")


if __name__ == "__main__":
    main()

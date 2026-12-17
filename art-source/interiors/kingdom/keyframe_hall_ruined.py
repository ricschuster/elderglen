"""V6r7 (note 136, ruined hall key frame on the T plan): the village hall RUINED (V6r1 seed, V6r2 shape pass `hand_v6r2.py`, V6r4 review fixes `hand_v6r4.py`, V6r7 fixes and floor marks `hand_v6r7.py`, `marks-v6r7.json`, V6r11 slate Larder `hand_v6r11.py`, `marks-v6r11.json`).

    python3 art-source/interiors/kingdom/keyframe_hall_ruined.py

Reuses `keyframe_hall.py` (map, shell, tiles, pic, wash, figures) by import and draws the ruined state from the
frozen ruin pieces (`seed_ruin.py`, `ruin/`). The ruin is split into regions: the six rooms (Foragers' Shelf, Larder,
Hearth room, The Last Seat, Water bay, Guests' Board bay) and "shared" (the great hall, the hearth bay, the entry hall and
the room passages). A set of ruined regions chooses what is ruined; the rest is the restored frame, pasted by region, so a
mixed frame shows the seams. Ruin is art on the floor only; `hall.json` collision is unchanged. Scrolls stay lit.
Writes `art-source/build/review/v6r11-hall-ruined-3x.png`, `v6r11-hall-ruined-dusk-3x.png`, `v6r11-hall-mixed-3x.png`
and `v6r11-ruin-set-8x.png` (not committed). The map is not changed.
"""
import importlib.util
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import keyframe_hall as kh  # noqa: E402
import hand_v6r6 as hv6  # noqa: E402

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


# the dim snaps to palette steps only. Candidate sets: the full palette minus the teal, blue and purple ramps; for brown and grey
# sources only the neutral ramps (so no hue drift); for the Hearth room and Shelf floors a small silvered wood set (V6r4)
_SKIP_R = {"shoal", "silver", "glass", "azure", "water", "shingle", "sage", "root", "needle", "crop"}
_SKIP_S = {("limewash", 0), ("limewash", 1), ("limewash", 2), ("wool", 0), ("wool", 1), ("linen", 0), ("linen", 1), ("cloth", 0)}
_NEUTRAL = {("stone", i) for i in range(1, 5)} | {("timber", i) for i in range(5)} | {("wool", i) for i in range(2, 6)} | \
    {("post", i) for i in range(4)} | {("cream", i) for i in range(5)} | {("void", 0)}
_WOOD = {("timber", 0), ("timber", 1), ("timber", 2), ("timber", 3), ("wool", 2), ("stone", 1), ("post", 0), ("void", 0)}


def _cands(pal, keep):
    ks = [(i, c) for (r, s), i in px.INDEX_OF.items() if (keep(r, s)) for c in [pal[i]] if c is not None]
    return np.array([c[:3] for i, c in ks], float)


def snap_unique(out, mask, mult, pal, void_rgb, wood=None):
    """Multiply the masked pixels by `mult` (3 values, or an array per pixel) and snap to the palette (palette steps only)."""
    sets = [_cands(pal, lambda r, s: r not in _SKIP_R and (r, s) not in _SKIP_S), _cands(pal, lambda r, s: (r, s) in _NEUTRAL),
            _cands(pal, lambda r, s: (r, s) in _WOOD)]
    a = np.asarray(out).copy()
    rgb = a[..., :3]
    mask = mask & (a[..., 3] > 0) & (np.abs(rgb.astype(int) - void_rgb).sum(-1) > 0)
    sel = rgb[mask].astype(float)
    m = mult if np.ndim(mult) == 1 else mult[mask]
    nb = (sel[:, 1] <= sel[:, 0] + 8) & (sel[:, 2] <= sel[:, 1] + 12) & (sel[:, 0] - sel[:, 2] <= 90)
    cls = np.where(nb, 1, 0)
    if wood is not None:
        cls = np.where(nb & wood[mask], 2, cls)
    key = np.concatenate([(sel * m).round(1), cls[:, None].astype(float)], axis=1)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    res = np.zeros((len(uniq), 3))
    for c in range(3):
        u = uniq[:, 3] == c
        if u.any():
            cs = sets[c]
            res[u] = cs[np.abs(uniq[u][:, None, :3] - cs[None]).sum(-1).argmin(1)]
    rgb[mask] = res[inv.reshape(-1)].astype(np.uint8)
    out.paste(Image.fromarray(a, "RGBA"))


DUSK = np.array([0.70, 0.69, 0.67])  # V6r4: a neutral grey brown multiply, no palette snap (the palette has no mid neutral between stone 1 and wool 2)


def dusk_wash(out, regions):
    """The dusk light: one neutral multiply over the ruined regions (no purple step; a game side wash does the same at run time)."""
    a = np.asarray(out).copy()
    m = (a[..., 3] > 0) & ~rect_mask(a.shape, ALL - set(regions)) & (np.abs(a[..., :3].astype(int) - np.array([23, 15, 11])).sum(-1) > 0)
    a[..., :3][m] = (a[..., :3][m] * DUSK).astype(np.uint8)
    out.paste(Image.fromarray(a, "RGBA"))


def tint(out, pal, regions, dusk):
    void = np.array(pal[kh.ks.VOID][:3])
    shp = np.asarray(out).shape
    m = np.ones(shp[:2], bool) & ~rect_mask(shp, ALL - set(regions))
    wood = np.zeros(shp[:2], bool)
    for n in ("hearth", "foragers"):
        if n in regions:
            x0, y0, x1, y1 = FLOOR_BOUNDS[n]
            wood[y0:y1, x0:x1] = True
    snap_unique(out, m, COLD * FACTOR[False], pal, void, wood)  # V6r4: dusk is a neutral wash over the day dim (see `dusk_wash`)


# the Long Table's wreckage: name, x, y (the footprint is x 224..640, y 160..224)
TABLE = [("table-wreck-r7", 212, 164)]  # one hand drawn picture of the collapsed Long Table (footprint x 224..640, y 176..208)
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
    ("cobweb-r", 501, 292), ("wall-gap", 520, 74), ("wall-gap", 186, 312), ("wall-gap", 620, 316), ("wall-gap", 44, 82), ("wall-gap", 790, 80), ("crack-wall", 398, 14), ("crack-wall", 468, 20),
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
    ("vine-corner", 312, 298), ("weed-a", 340, 378), ("vine-corner", 536, 298), ("weed-a", 518, 378),
]
HANG = {"hang-hearth": "hang-hearth-ruin", "banner-seat": "banner-seat-ruin", "hang-forager": "hang-forager-ruin",
        "hang-larder": "hang-larder-ruin", "banner-hall": "banner-hall-ruin", "hang-stitch": "hang-stitch-ruin",
        "tank": "tank-ruin", "guests-board": "board-ruin"}
# restored built-ins that stay in the ruin (as dim wreckage); name -> ruin variant or None for the same piece
KEEP = {"kingdom/crates-c": "crates-c-ruin", "herb-stall": "herb-stall-ruin", "ledger-stand": "ledger-stand-ruin", "kingdom/crates-a": None, "brimmer/klarder": None, "kingdom/crock-shelf-a": None,
        "kingdom/crock-shelf-b": None, "brimmer/cask-stack": None, "kingdom/sack-stack": None,
        "reward-forager": "reward-forager-ruin", "reward-hearth": "reward-hearth-ruin", "reward-larder": "reward-larder-ruin",
        "reward-seat": "reward-seat-ruin", "reward-water": "reward-water-ruin", "reward-guests": "reward-guests-ruin",
        "dwarf/hearth-wide-lit": "hearth-wide-cold-r9", "dwarf/hearth-lit": "hearth-cold-r9", "high-seat": "high-seat-ruin"}
# V6r2: floor damage by room, missing flags, debris clusters (flat, drawn with the flat pieces)
FLAT += [
    # Hearth room (wood): missing boards
    ("board-gap-a", 24, 128), ("board-gap-b", 70, 160), ("board-gap-c", 36, 196), ("board-gap-a", 74, 230), ("board-gap-b", 28, 262),
    ("board-gap-c", 92, 126), ("board-gap-c", 64, 264), ("board-gap-b", 24, 222),
    # Foragers' Shelf (parquet): missing boards
    ("board-gap-b", 164, 356), ("board-gap-c", 230, 372), ("board-gap-a", 246, 440), ("board-gap-b", 184, 456), ("board-gap-c", 160, 396),
    ("board-gap-c", 214, 420), ("board-gap-c", 266, 340), ("board-gap-a", 170, 424),
    # the Last Seat (chequer): tiles gone and lifted
    ("tile-gone", 792, 144), ("tile-gone", 760, 224), ("tile-gone", 824, 208), ("tile-lift", 808, 132), ("tile-lift", 752, 164),
    ("tile-lift", 832, 248), ("tile-lift", 776, 248), ("tile-lift", 840, 160), ("tile-gone", 744, 120),
    # missing flags: raw earth
    ("flag-gap", 190, 118), ("flag-gap", 560, 246), ("flag-gap", 300, 246), ("flag-gap", 624, 120), ("flag-gap", 590, 350), ("flag-gap", 672, 440),
    # debris clusters
    ("debris-beam", 330, 238), ("debris-beam", 618, 108), ("debris-beam", 176, 160), ("pole-banner-red", 316, 126), ("pole-banner", 560, 252),
    ("pole-banner", 186, 262), ("debris-beam", 600, 440), ("debris-beam", 190, 380), ("pole-banner", 36, 100), ("pole-banner", 752, 276),
    ("debris-beam", 64, 120), ("debris-beam", 800, 258),
]
STAND += [("rubble-a", 519, 102), ("rubble-a", 186, 344), ("rubble-b", 616, 346), ("rubble-a", 42, 122), ("rubble-b", 786, 122),  # V6r4: under the wall gaps
          ("rubble-a", 286, 252), ("plank-b", 276, 250), ("rubble-a", 544, 252), ("plank-c", 520, 248), ("rubble-b", 152, 300),
          ("rubble-a", 700, 276), ("rubble-b", 104, 120), ("rubble-a", 60, 276), ("rubble-a", 780, 276), ("rubble-b", 748, 122),
          ("rubble-a", 840, 122), ("rubble-a", 160, 346), ("rubble-a", 292, 346), ("rubble-a", 580, 346), ("rubble-b", 700, 346),
          ("rubble-a", 290, 470), ("rubble-a", 706, 470), ("rubble-b", 20, 122)]
# V6r7: the procedural floor texture is gone (wall foot drift band, the repeated crack stroke, the round craters, the dust blobs);
# the floors carry the hand placed marks in `marks-v6r7.json` instead
FLAT = [f for f in FLAT if f[0] not in ("crack-a", "crack-b", "hole-a", "hole-big", "dust-a", "dust-b")]
# grime drifts: name, side (t b l r, tr bl br: the wall is on that side), x, y (the wall foot line for t b, l r)
DRIFTS = []
_SEQ = [("drift-a", 40, 6), ("drift-b", 24, 14), ("drift-c", 15, 10), ("drift-a", 40, 22), ("drift-c", 15, 8), ("drift-b", 24, 18)]


def _run(side, line, a0, a1, skip=(), k=0):
    """Drifts one after the other along a wall foot (`line`) from a0 to a1, broken by gaps, skipping `skip` (a, b)."""
    p, i = a0 + 4 * k, k
    while True:
        name, ln, gap = _SEQ[i % len(_SEQ)]
        i += 1
        if p + ln > a1:
            break
        if skip and p < skip[1] and p + ln > skip[0]:
            p = skip[1]
            continue
        DRIFTS.append((name, side, p, line) if side in ("t", "b") else (name, side, line, p))
        p += ln + gap


# the great hall (floor x 160..704, y 96..288), the entry hall corners, and the four rooms (the map's floor tiles)
for _sd, _ln, _a, _b, _sk in (("t", 96, 160, 704, (384, 480)), ("b", 288, 160, 352, ()), ("b", 288, 544, 704, ()), ("l", 160, 96, 288, (170, 230)),
                              ("r", 704, 96, 288, (170, 230)),
                              ("t", 112, 16, 128, ()), ("b", 272, 16, 128, ()), ("l", 16, 112, 272, (170, 230)), ("r", 128, 112, 272, (170, 230)),
                              ("t", 112, 736, 848, ()), ("b", 272, 736, 848, ()), ("l", 736, 112, 272, (170, 230)), ("r", 848, 112, 272, ()),
                              ("t", 336, 160, 304, ()), ("b", 464, 160, 304, ()), ("l", 160, 336, 464, ()), ("r", 304, 336, 464, (380, 420)),
                              ("t", 336, 560, 704, ()), ("b", 464, 560, 704, ()), ("l", 560, 336, 464, (380, 420)), ("r", 704, 336, 464, ())):
    _run(_sd, _ln, _a, _b, _sk, k=len(DRIFTS) % 5)
DRIFTS += [("drift-corner", "t", 160, 96), ("drift-corner", "tr", 688, 96), ("drift-corner", "bl", 160, 288), ("drift-corner", "br", 688, 288),
           ("drift-corner", "t", 16, 112), ("drift-corner", "bl", 16, 272), ("drift-corner", "tr", 832, 112), ("drift-corner", "br", 832, 272),
           ("drift-corner", "t", 160, 336), ("drift-corner", "bl", 160, 464), ("drift-corner", "tr", 688, 336), ("drift-corner", "br", 688, 464)]
DRIFTS = []  # V6r7: not drawn (hand placed drifts in the marks file)
FLOOR_BOUNDS = {"hearth": (16, 112, 128, 272), "last-seat": (736, 112, 848, 272), "foragers": (160, 336, 304, 464), "larder": (560, 336, 704, 464)}
# floor ramps dimmed and desaturated per room: (ramp, step) -> (ramp, step)
FLOORMAP = {}
_WOODSTEP = {7: 4, 6: 4, 5: 3, 4: 4, 3: 1, 2: 1, 1: 1, 0: 1}  # V6r4: a silvered grey brown, old weathered oak (timber ramp, then the wood snap)
for _s in range(8):
    for _rm in ("siding", "bark", "thatch"):
        FLOORMAP["hearth", (_rm, _s)] = (("wool", 3) if (_rm == "bark" and _s == 5) else ("wool", 4)) if _s >= 4 else ("timber", _WOODSTEP[_s])  # V6r7: greyer, one step darker (the hall stone value)
        FLOORMAP["foragers", (_rm, _s)] = ("timber", {5: 4, 4: 3}.get(_s, _WOODSTEP[_s]))
# V6r11: the Larder keeps the restored slate pattern (irregular flags on pale joints), dimmed and greyed, one grey step cooler than the hall in
# places. Pre-dim index -> final colour after the dim: silver 5 lit wool 3, silver 4 wool 2 (hall stone), silver 3 stone 2 (the cooler grey),
# silver 2 stone 1 (dark joint), wool 3 timber 2 (dirty brown joint), wool 4 wool 2.
for _k, _v in {("shoal", 4): ("silver", 5), ("shoal", 3): ("silver", 4), ("shoal", 2): ("silver", 2), ("shoal", 1): ("silver", 2), ("shoal", 0): ("silver", 2),
               ("silver", 5): ("wool", 4), ("silver", 4): ("wool", 4), ("silver", 3): ("wool", 3), ("silver", 2): ("silver", 2)}.items():
    FLOORMAP["larder", _k] = _v
# each big flag gets its own grey: seed pixel in the Larder floor (x, y from its top left) -> m (hall stone wool 2), l (lit, wool 3), c (cooler stone 2, unused)
SLATE_LEVEL = {(8, 8): "l", (60, 8): "m", (110, 8): "m", (16, 22): "l", (110, 22): "m", (55, 24): "l", (72, 24): "m", (44, 48): "l", (82, 48): "m",
               (136, 48): "m", (16, 72): "l", (110, 72): "m", (55, 72): "m", (72, 72): "l", (50, 90): "m", (8, 95): "m", (100, 95): "l",
               (16, 118): "m", (110, 118): "m", (55, 120): "m", (72, 120): "l"}
for _s in range(5):  # V6r4: the chequer pulled one step toward the hall stone
    FLOORMAP["last-seat", ("stone", _s)] = ("cream", 3) if _s == 4 else ("thatch", 5) if _s == 3 else ("stone", max(1, _s - 1))
    FLOORMAP["last-seat", ("gold", _s)] = ("stone", min(3, max(1, _s - 1)))
SHAFTS = [(252, 98, 252, 146, 22), (574, 98, 574, 146, 22)]  # V6r4: straight down from each roof hole, short; top x, top y, x at the bottom, bottom y, half width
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


JIT = [0, 1, 0, 0, -1, 0, 1, 1, 0, -1, -1, 0, 1, 0, -1, 0, 0, 1, -1, 0]  # hand stepped edge offsets, one per 3 rows
MOTES = [[(246, 108), (258, 118), (262, 126), (248, 133), (256, 140), (264, 144), (244, 124)],
         [(568, 110), (580, 120), (562, 128), (576, 136), (570, 142), (584, 146), (566, 120)]]


def shaft_strength(h, w, dusk):
    """The shaft light as a strength map: three stepped zones (core, mid, soft), a ragged top, a lit floor patch at the foot."""
    f = np.zeros((h, w))
    yy, xx = np.mgrid[0:h, 0:w]
    for k, (x0, y0, x1, y1, hw) in enumerate(SHAFTS):
        for y in range(y0, y1 + 1):
            t = (y - y0) / (y1 - y0)
            xc = x0 + (x1 - x0) * t
            wd = hw * (0.55 + 0.45 * t)
            j = JIT[((y - y0) // 3 + 7 * k) % len(JIT)]
            j2 = JIT[((y - y0) // 3 + 7 * k + 5) % len(JIT)]
            for zone, st in ((1.12, 0.2), (0.82, 0.26), (0.46, 0.34)):
                a, b = int(round(xc - wd * zone)) + (j if zone > 1 else 0), int(round(xc + wd * zone)) + (j2 if zone > 1 else -j)
                if zone < 1 and (y - y0) < 6 + 4 * (zone < 0.6):  # a ragged top: the zones start lower
                    continue
                f[y, a:b + 1] = np.maximum(f[y, a:b + 1], st)
        cx, cy = x1, y1 + 3  # the lit patch at the foot
        rx, ry = hw + 10, 9
        for y in range(cy - ry, cy + ry + 1):
            half = rx * np.sqrt(max(0.0, 1 - ((y - cy) / ry) ** 2))
            j = JIT[(y + 3 * k) % len(JIT)]
            a, b = int(cx - half) + j, int(cx + half) - j
            f[y, a:b + 1] = np.maximum(f[y, a:b + 1], 0.24)
            half2 = half * 0.62
            f[y, int(cx - half2):int(cx + half2) + 1] = np.maximum(f[y, int(cx - half2):int(cx + half2) + 1], 0.32)
    return f * (0.8 if dusk else 1.0)


def draw_shaft(out, pal, dusk, t):
    h, w = np.asarray(out).shape[:2]
    f = shaft_strength(h, w, dusk)
    band = f > 0
    warm = np.array([1.0, 1.0, 0.94]) if not dusk else np.array([1.0, 0.97, 0.9])
    snap_unique(out, band, 1 + f[..., None] * warm, pal, np.array(pal[kh.ks.VOID][:3]))
    # V6r7: a faint dithered column from each roof hole down to its floor patch (every other pixel, a narrow core, a sparser edge)
    col = np.zeros((h, w), bool)
    for k, (x0, y0, x1, y1, hw) in enumerate(SHAFTS):
        for y in range(y0 + 2, y1 + 8):
            tt = min(1.0, (y - y0) / (y1 - y0))
            xc = x0 + (x1 - x0) * tt
            half = int(hw * (0.55 + 0.45 * tt) * (0.42 if y < y1 else 0.62))
            for x in range(int(round(xc)) - half, int(round(xc)) + half + 1):
                if (x + y) % 2 == 0 or (abs(x - xc) < half * 0.45 and y % 3 == 0):
                    col[y, x] = True
    snap_unique(out, col, 1 + 0.24 * warm, pal, np.array(pal[kh.ks.VOID][:3]))
    a = np.asarray(out).copy()
    hi = np.array(pal[px.INDEX_OF[("stone", 4)]][:3], np.uint8)
    for k, lst in enumerate(MOTES):  # dust motes: single lit pixels, a few pairs
        for i, (x, y) in enumerate(lst):
            a[y, x, :3] = hi
            if i % 3 == 0:
                a[y + 1, x, :3] = (hi * 0.8).astype(np.uint8)
    out.paste(Image.fromarray(a, "RGBA"))
    for x, y, rh in ROOF_HOLES:  # the ragged roof hole at the top of the wall, daylight through it
        tmp = Image.new("RGBA", out.size, (0, 0, 0, 0))
        tmp.alpha_composite(kh.rgba(t["ruin/" + rh], pal), (x, y))
        if dusk:
            snap_unique(tmp, np.ones((h, w), bool), np.array([0.8, 0.78, 0.76]), pal, np.array(pal[kh.ks.VOID][:3]))
        out.alpha_composite(tmp)


ROOF_HOLES = [(235, 68, "roof-hole"), (561, 74, "roof-hole-b")]  # V6r9: the right one smaller, lopsided, the beam on the left only


def flip(a, side):
    return {"t": a, "tr": a[:, ::-1], "b": a[::-1], "bl": a[::-1], "br": a[::-1, ::-1], "l": a.T, "r": a.T[:, ::-1]}[side]


def floor_mask():
    g = np.asarray(kh.G)
    return np.kron((g == 3) | (g == 9), np.ones((TS, TS), bool))


def clip_paste(out, im, x, y):
    """Paste a flat piece only where the map has floor (so grime never lands on a wall or the void)."""
    fm = floor_mask()
    lay = Image.new("RGBA", out.size, (0, 0, 0, 0))
    lay.alpha_composite(im, (x, y))
    a = np.asarray(lay).copy()
    a[~fm] = 0
    out.alpha_composite(Image.fromarray(a, "RGBA"))


def draw_drifts(out, pal, t, on):
    for name, side, x, y in DRIFTS:
        a = flip(t["ruin/" + name], side)
        h, w = a.shape
        px0, py0 = x, y
        if side in ("b", "bl", "br"):
            py0 = y - h
        if side == "r":
            px0 = x - w
        if side == "br":
            px0 = x
        if on(px0 + w // 2, py0 + h // 2):
            clip_paste(out, kh.rgba(np.ascontiguousarray(a), pal), px0, py0)


def floor_ruin(base, regions, pal):
    """Dim and desaturate each room's floor: its ramps map to greyer ramps (the cold tint follows in `tint`)."""
    b = np.asarray(base).copy()
    for n, (x0, y0, x1, y1) in FLOOR_BOUNDS.items():
        if n not in regions:
            continue
        sub = b[y0:y1, x0:x1]
        orig = sub.copy()
        for (rn, key), (tr_, ts) in list(FLOORMAP.items()):
            if rn != n or key not in px.INDEX_OF:
                continue
            sub[orig == px.INDEX_OF[key]] = px.INDEX_OF[(tr_, ts)]
        if n == "larder":
            for (sx, sy), lv in SLATE_LEVEL.items():
                flag = (orig == px.INDEX_OF["shoal", 3])
                assert flag[sy, sx]
                seen, todo = {(sx, sy)}, [(sx, sy)]
                while todo:
                    cx, cy = todo.pop()
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if 0 <= nx < flag.shape[1] and 0 <= ny < flag.shape[0] and flag[ny, nx] and (nx, ny) not in seen:
                            seen.add((nx, ny))
                            todo.append((nx, ny))
                for cx, cy in seen:
                    sub[cy, cx] = px.INDEX_OF["silver", {"c": 3, "m": 4, "l": 5}[lv]]
    return b


# V6r2 mixed seams: the restored room's passage ends in a stone sill, a little of the ruin spills one tile into the passage mouth
SEAMS = {"foragers": ("e", 304, 384, 416), "larder": ("w", 560, 384, 416), "hearth": ("e", 128, 176, 224), "last-seat": ("w", 736, 176, 224)}


def seams(out, pal, t, restored, swept=None):
    """Draw the threshold on every restored region's seam with a ruined neighbour, and the spill from the ruined side."""
    # V6r4: a 1 tile value gradient on the restored side (the restored floor dims toward the sill), and one swept floor tile on the shared side
    grad = np.ones(np.asarray(out).shape[:2] + (3,))
    gmask = np.zeros(np.asarray(out).shape[:2], bool)
    for n in restored:
        if n not in SEAMS:
            continue
        side, e, y0, y1 = SEAMS[n]
        for d in range(16):
            x = (e - 6 - d) if side == "e" else (e + 5 + d)
            grad[y0:y1, x] = 0.76 if d < 4 else 0.84 if d < 8 else 0.92 if d < 12 else 0.96
            gmask[y0:y1, x] = True
    a = np.asarray(out).copy()
    a[..., :3][gmask] = (a[..., :3][gmask] * grad[gmask]).astype(np.uint8)  # a plain multiply (hue kept), not a palette snap
    if swept is not None:
        sw = np.asarray(swept)
        for n in restored:
            if n in SEAMS:
                side, e, y0, y1 = SEAMS[n]
                xs = slice(e, e + 17) if side == "e" else slice(e - 17, e)
                a[y0:y1, xs] = sw[y0:y1, xs]
    cols = {k: np.array(pal[px.INDEX_OF[("stone", k)]][:3], np.uint8) for k in range(5)}
    spill = Image.new("RGBA", out.size, (0, 0, 0, 0))
    for n in restored:
        if n not in SEAMS:
            continue
        side, e, y0, y1 = SEAMS[n]
        east = side == "e"
        # sill, from the room side: dark gap, lit step edge, step top, worn lip (1 px notches every 5th row)
        order = [1, 4, 3, 3, 2] if True else []
        for k, st in enumerate(order):
            for y in range(y0, y1):
                x = (e - 1 - k) if east else (e + k)
                if (y * 7 + k * 3) % 11 == 0:
                    st2 = max(1, st - 1)
                else:
                    st2 = st
                a[y, x, :3] = cols[st2]
        # the passage mouth: the step's far edge, then ruin from the shared side
        sx = e if east else e - 1
        a[y0:y1, sx, :3] = cols[1]
        for y in range(y0, y1, 5):
            a[y, sx, :3] = cols[2]
        pcs = [("drift-a", 1 if east else 0), ("drift-b", 0)]
        tr = flip(t["ruin/drift-a"], "l" if east else "r")
        spill.alpha_composite(kh.rgba(np.ascontiguousarray(tr), pal), (e + 17 if east else e - 17 - tr.shape[1], y0 + 3))
        tr2 = flip(t["ruin/drift-b"], "l" if east else "r")
        spill.alpha_composite(kh.rgba(np.ascontiguousarray(tr2), pal), (e + 17 if east else e - 17 - tr2.shape[1], y1 - 3 - tr2.shape[0]))
        for nm, dx, yy in (("rubble-e", 5, (y0 + y1) // 2 - 4), ("dust-a", 9, y0 + 9), ("rubble-i", 11, y1 - 12), ("crack-b", 6, y0 + 4)):
            im = kh.rgba(t["ruin/" + nm], pal)
            spill.alpha_composite(im, (e + dx + 14 if east else e - dx - 14 - im.width, yy))
    out.paste(Image.fromarray(a, "RGBA"))
    dimmed = spill
    snap_unique(dimmed, np.ones(np.asarray(dimmed).shape[:2], bool), COLD * FACTOR[False], pal, np.array(pal[kh.ks.VOID][:3]))
    out.alpha_composite(dimmed)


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


# V6r7: the wall vines, a darker green, dry brown or half dry per placement (hand picked): (piece, x, y) -> suffix
VINE_VAR = {("vine-wall", 186, 66): "-d", ("vine-wall", 232, 66): "-dry", ("vine-wall", 336, 66): "-half", ("vine-wall", 504, 66): "-d-m",
            ("vine-wall", 612, 66): "-dry-m", ("vine-wall", 690, 66): "-half-m", ("vine-wall", 418, 62): "-dry", ("vine-wall", 28, 76): "-d",
            ("vine-wall", 62, 76): "-dry-m", ("vine-wall", 752, 76): "-half", ("vine-wall", 808, 76): "-d-m", ("vine-wall", 178, 306): "-dry",
            ("vine-wall", 238, 306): "-half-m", ("vine-wall", 586, 306): "-d", ("vine-wall", 660, 306): "-dry",
            ("vine-corner", 164, 68): "-d", ("vine-corner", 408, 262): "-dry", ("vine-corner", 676, 70): "-half", ("vine-corner", 312, 298): "-d",
            ("vine-corner", 536, 298): "-dry"}
# V6r7: the hand drawn pieces, assigned by hand per placement (no neighbours repeat). (name, x, y) -> new piece
_BH = ["bh-a2", "bh-s", "bh-g-t", "bh-c2", "bh-k", "bh-t", "bh-l", "bh-f2", "bh-h2", "bh-d", "bh-j2", "bh-q", "bh-r", "bh-o", "bh-e2", "bh-p"]  # V6r9: plank gaps and pale rims; V6r11: bh-s long and bh-t slanted (Hearth room), bh-g turned, bh-q and bh-r plank gaps (Shelf)
_BG = [("board-gap-a", 24, 128), ("board-gap-b", 70, 160), ("board-gap-c", 36, 196), ("board-gap-a", 74, 230), ("board-gap-b", 28, 262),
       ("board-gap-c", 92, 126), ("board-gap-c", 64, 264), ("board-gap-b", 24, 222), ("board-gap-b", 164, 356), ("board-gap-c", 230, 372),
       ("board-gap-a", 246, 440), ("board-gap-b", 184, 456), ("board-gap-c", 160, 396), ("board-gap-c", 214, 420), ("board-gap-c", 266, 340),
       ("board-gap-a", 170, 424)]
F7 = dict(zip(_BG, _BH))
F7.update({("debris-beam", 330, 238): "db-b", ("debris-beam", 618, 108): "debris-beam-m", ("debris-beam", 176, 160): "db-a",
           ("debris-beam", 600, 440): "db-c", ("debris-beam", 190, 380): "db-d", ("debris-beam", 64, 120): "db-b-m", ("debris-beam", 800, 258): "db-c-m",
           ("plank-b", 370, 372): "pl-d", ("plank-a", 472, 432): "plank-a-m", ("plank-c", 180, 210): "pl-f", ("plank-b", 640, 262): "plank-b-m",
           ("plank-c", 366, 276): "plank-c-m", ("plank-a", 28, 188): "pl-e", ("plank-b", 60, 236): "pl-d", ("plank-c", 96, 176): "plank-c",
           ("plank-a", 238, 408): "pl-e-m", ("plank-b", 176, 410): "plank-b-m", ("plank-c", 270, 372): "pl-f",
           ("flag-gap", 560, 246): "flag-gap-t", ("flag-gap", 672, 440): "flag-gap-t", ("tile-lift", 752, 164): "tile-lift-t",
           ("tile-lift", 776, 248): "tile-lift-t",
("hole-plank", 90, 214): "hp-a2", ("hole-plank", 50, 252): "hp-d", ("hole-plank", 176, 380): "hp-e", ("hole-plank", 220, 348): "hp-c2",
           ("hole-long", 462, 112): "hl-b", ("tile-gone", 792, 144): "tg-a", ("tile-gone", 760, 224): "tg-b", ("tile-gone", 824, 208): "tg-c",
           ("tile-gone", 744, 120): "tg-d"})
_RUB = {(266, 240): "c", (556, 244): "f", (164, 278): "j", (660, 160): "e", (356, 456): "d", (484, 318): "g", (480, 440): "i", (192, 108): "e",
        (372, 330): "f", (366, 468): "j", (330, 280): "d", (20, 244): "g", (104, 150): "i", (744, 150): "j", (826, 262): "e", (172, 460): "f",
        (284, 366): "i", (670, 460): "h", (570, 368): "d", (330, 366): "e", (502, 366): "j", (519, 102): "h", (186, 344): "g", (616, 346): "f",
        (42, 122): "h", (786, 122): "g", (286, 252): "e", (544, 252): "i", (152, 300): "d", (700, 276): "j", (104, 120): "f", (60, 276): "e",
        (780, 276): "d", (748, 122): "i", (840, 122): "f", (160, 346): "j", (292, 346): "d", (580, 346): "e", (700, 346): "i", (290, 470): "g",
        (706, 470): "f", (20, 122): "d"}
RUB7 = {k: "rubble-" + v for k, v in _RUB.items()}
STAND.append(("rubble-a", 802, 238))  # V6r11: fallen stone on one more Last Seat check
RUB7[(802, 238)] = "rubble-j"
RUB7.update({(276, 250): "plank-b-m", (520, 248): "pl-f"})  # V6r9: the standing planks
_VW = {(186, 66): "vw-a", (232, 66): "vw-b", (336, 66): "vw-c", (504, 66): "vw-d", (612, 66): "vw-e", (690, 66): "vw-f", (418, 62): "vw-c",
       (28, 76): "vw-f", (62, 76): "vw-d", (752, 76): "vw-e", (808, 76): "vw-b", (178, 306): "vw-c", (238, 306): "vw-a", (586, 306): "vw-e",
       (660, 306): "vw-d", (164, 68): "vc-a", (408, 262): "vc-c", (676, 70): "vc-b", (312, 298): "vc-d", (536, 298): "vc-b"}
_WEEDS = ["weed-c", "weed-g", "weed-tall", "weed-d", "weed-e", "weed-f", "weed-a", "weed-tall", "weed-g", "weed-c", "weed-d", "weed-b", "weed-e",
          "weed-f", "weed-g", "weed-a", "weed-d", "weed-c", "weed-e", "weed-f", "weed-g", "weed-d", "weed-b", "weed-c", "weed-e", "weed-a",
          "weed-g", "weed-f", "weed-d", "weed-b", "weed-c", "weed-e", "weed-d", "weed-f"]
_WEBS = [("cw-a", 0), ("cw-b", 1), ("cw-c", 0), ("cw-d", 1), ("cw-b", 0), ("cw-a", 1), ("cw-d", 0), ("cw-c", 1), ("cw-b", 0), ("cw-a", 1),
         ("cw-c", 0), ("cw-d", 1), ("cw-a", 0), ("cw-b", 1)]  # (web, mirrored to the right wall)
_GAPS = {(520, 74): "wg-a", (186, 312): "wg-b", (620, 316): "wg-c", (44, 82): "wg-d", (790, 80): "wg-e"}


def foliage7(t, pal, n, x, y, wi, wb):
    """The hand drawn foliage piece for one FOLIAGE entry: (image, x). wi and wb are the running weed and web counters (lists)."""
    if n.startswith("weed"):
        n = _WEEDS[wi[0]]
        wi[0] += 1
        return kh.rgba(t["ruin/" + n], pal), x
    if n.startswith("cobweb"):
        w, mir = _WEBS[wb[0]]
        wb[0] += 1
        a = t["ruin/" + w]
        a = a[:, ::-1] if mir else a
        return kh.rgba(a, pal), (x + 18 - a.shape[1] if mir else x)
    if n == "wall-gap":
        return kh.rgba(t["ruin/" + _GAPS[(x, y)]], pal), x
    if n.startswith("vine"):
        a = t["ruin/" + _VW[(x, y)]]
        suf = VINE_VAR.get((n, x, y), "")
        kind = suf.replace("-m", "").lstrip("-")
        if kind:
            a = hv6.vine_variant(a, kind)
        if suf.endswith("-m"):
            a = a[:, ::-1]
        return kh.rgba(a, pal), x
    if n == "crack-wall" and (x, y) in ((92, 74), (200, 310), (640, 310)):
        return kh.rgba(t["ruin/crack-wall-m"], pal), x
    return kh.rgba(t["ruin/" + n], pal), x

MARKS6 = os.path.join(HERE, "marks-v6r6.json")
MARKS7 = os.path.join(HERE, "marks-v6r7.json")
MARKS11 = os.path.join(HERE, "marks-v6r11.json")  # V6r11: the Larder slate marks (the V6r9 chequer marks are no longer read)


def floor_marks(b, regions):
    """V6r7: the hand placed floor marks (explicit [x, y, op]) on the room-mapped indexed floor: d, s, u steps, k crack, l and m dry leaves.
    Floor tiles only, and only in the ruined regions."""
    fm = floor_mask()
    first = {}
    for x, y, op in kh.json.load(open(MARKS6)) + kh.json.load(open(MARKS7)) + kh.json.load(open(MARKS11)):  # one mark per pixel (the strongest darkening wins), so a stain core is not stacked on its rim
        k = (x, y)
        if k not in first or (op in "sk" and first[k] in "du") or (op == "k" and first[k] == "s"):
            first[k] = op
    for (x, y), op in first.items():
        if not (0 <= y < b.shape[0] and 0 <= x < b.shape[1]) or not fm[y, x] or region_of(x, y) not in regions:
            continue
        i = int(b[y, x])
        if not i or px.RAMP_OF[i] in ("void", "gold", "cloth"):
            continue
        r, s = px.RAMP_OF[i], px.STEP_OF[i]
        if op == "l":
            b[y, x] = px.INDEX_OF[("timber", 3)]
        elif op == "m":
            b[y, x] = px.INDEX_OF[("timber", 2)]
        elif op == "k":
            b[y, x] = px.INDEX_OF.get((r, 1), i) if r == "stone" else px.INDEX_OF.get((r, s - 2), i)
        else:
            b[y, x] = px.INDEX_OF.get((r, s + {"u": 1, "d": -1, "s": -2}[op]), i)
    return b


def ruined(base, t, pal, regions, dusk=False):
    """The ruined frame for the given set of ruined regions (names of REGIONS plus 'shared')."""
    on = lambda x, y: region_of(x, y) in regions  # noqa: E731
    out = kh.rgba(floor_marks(floor_ruin(base, regions, pal), regions), pal)
    pc = lambda n: kh.rgba(t["ruin/" + n], pal)  # noqa: E731
    sh = "shared" in regions
    draw_drifts(out, pal, t, on)
    for n, x, y in FLAT:
        if on(x + 6, y + 4):
            n = F7.get((n, x, y), n)
            clip_paste(out, pc(n), x, y) if n.startswith(("debris", "pole", "flag", "board", "tile", "bh", "tg")) else out.alpha_composite(pc(n), (x, y))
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
            stand.append((pc(RUB7.get((x, foot), n)), x, foot, True))
    for im, x, ground, prop in sorted(stand, key=lambda s: s[2]):
        if "hearth" in str(im) and False:
            pass
        rs.under(out, x + im.width / 2, ground, rs.prop_size(im.width), "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    if sh:
        out.alpha_composite(pc("plaque-ruin"), (kh.BX - 44, 7))
    wi, wb = [0], [0]
    for n, x, y in FOLIAGE:
        im, fx = foliage7(t, pal, n, x, y, wi, wb)
        if on(x + 4, y + 4):
            out.alpha_composite(im, (fx, y))
    tint(out, pal, regions, dusk)
    if sh:
        draw_shaft(out, pal, dusk, t)
        for lx, ly, *_ in kh.LAMPS:  # the bracket stubs where the lamps were
            if on(lx + 4, ly + 4):
                out.alpha_composite(pc("bracket-broken"), (lx + 4, ly + 8))
    if dusk:
        dusk_wash(out, regions)
    sc = Image.new("RGBA", out.size, (0, 0, 0, 0))
    for name, x, y in scrolls:  # the scrolls stay bright and readable (one step dimmer at dusk only, V6r4)
        sc.alpha_composite(kh.rgba(kh.pic(name, t), pal), (x, y))
    if dusk:
        snap_unique(sc, np.ones(np.asarray(sc).shape[:2], bool), np.array([0.88, 0.88, 0.88]), pal, np.array(pal[kh.ks.VOID][:3]))
    out.alpha_composite(sc)
    figures(out, pal, t)
    return out


def mixed_frame(base, t, pal, rest_day, restored):
    """Some regions restored, the rest ruined: the restored regions are pasted whole, then the seams are dressed."""
    mixed = ruined(base, t, pal, ALL - set(restored))
    rm = rect_mask(np.asarray(mixed).shape, restored)
    a = np.asarray(mixed).copy()
    a[rm] = np.asarray(rest_day)[rm]
    mixed = Image.fromarray(a, "RGBA")
    sw = kh.rgba(floor_ruin(base, ALL - set(restored), pal), pal)
    tint(sw, pal, ALL - set(restored), False)
    seams(mixed, pal, t, restored, sw)
    return mixed


def set_sheet(t, pal):
    names = [n[5:] for n in sorted(t) if n.startswith("ruin/")]
    rows, cur, wd = [], [], 2
    for n in names:
        a = t["ruin/" + n]
        if wd + a.shape[1] + 2 > 450:
            rows.append(cur)
            cur, wd = [], 2
        cur.append(a)
        wd += a.shape[1] + 2
    rows.append(cur)
    H = sum(max(a.shape[0] for a in r) + 2 for r in rows) + 2
    out = np.zeros((H, 450), np.uint8)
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
    ImageDraw.Draw(big).text((8, 6), "V6r11: the ruin pieces (8x)", fill=(235, 225, 205, 255))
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
    mixed = mixed_frame(base, t, pal, rest_day, ["foragers", "larder"])
    os.makedirs(REVIEW, exist_ok=True)
    kw.framed(day, "Village hall RUINED, all regions, V6r11 (3x)").save(os.path.join(REVIEW, "v6r11-hall-ruined-3x.png"))
    kw.framed(dusk, "Village hall RUINED at dusk, V6r11 (3x)").save(os.path.join(REVIEW, "v6r11-hall-ruined-dusk-3x.png"))
    kw.framed(mixed, "Village hall MIXED: Foragers' Shelf and Larder restored, the rest ruined, V6r11 (3x)").save(
        os.path.join(REVIEW, "v6r11-hall-mixed-3x.png"))
    set_sheet(t, pal).save(os.path.join(REVIEW, "v6r11-ruin-set-8x.png"))
    for label, im in (("restored day", rest_day), ("ruined day", day), ("ruined dusk", dusk), ("mixed", mixed)):
        d = kw.grey(im, pal)
        print(f"{label}: median grey {d[2]:.0f} (quartiles {d[1]:.0f} to {d[3]:.0f})")


if __name__ == "__main__":
    main()

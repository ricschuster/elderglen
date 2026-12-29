"""Paint the farm through its year (note 151): shot farm-year, on the view of paint_arrival.py.

Four pictures that lie on each other exactly, the farmer at a job in each, and small moving parts.
Writes art-source/film/pictures/farm-year*.png and farm-year.json. Refuses to overwrite them without --force.
"""

import json
import math
import sys

import numpy as np
from PIL import Image

import paint_arrival as farm
import paint_bridge_people as pbp

OUT = farm.OUT
CELL = (108, 114)
FEET = (52, 104)
WINTER = pbp.Light("winter", (38, 34, 62), (248, 246, 244), (-0.72, -0.7), (0.12, 0.42, 0.72, 1.0), (0.2, 0.42, 0.66), (150, 166, 200), 0.1, 0.08, cast=(82, 104, 154), dark=130)
AUTUMN = pbp.Light("spring", (44, 24, 40), (255, 236, 178), (-0.72, -0.7), (0.12, 0.42, 0.72, 1.0), (0.2, 0.42, 0.66), cast=(52, 44, 44), dark=120)
LOOK = dict(skin="fair", hair="chestnut", top="blue", low="umber", shoes="leather", belt="leather", gear="round", gear_dye="straw", band="umber", r=11.6)


def fig(light=pbp.SPRING):
    return pbp.Fig(*CELL, *FEET, light)


def tool(f, a, b, dye="wood", r=0.9):
    f.limb([(*a, r), (*b, r)], dye, 0.4, soft=0.8, contact=0.6)


def fist(f, x, y, tone=0.4):
    f.oval(x, y, 2.3, 2.1, "fair", tone)


def hide_face(f, x, y):
    """Shade and hair under the brim, so that no face is seen."""
    f.oval(x + 1.4, y + 1.6, 4.2, 4.6, "chestnut", -0.5, contact=0)


STRANDS = (-1.3, -0.2, 0.9, 0.2, -1.0, 0.7, 1.1, -0.6, 0.4, -1.2, 0.3, -0.9)
RAGGED = (-2, 0, 1, -1, 1, 0, 2, 0, 1, -1, 0, -2)


def nape(f, x, y, ears=(1,), down=5.2, half=5.0, hat_dye="straw", hair="chestnut", skin="fair", strands=STRANDS, taper=0.34):
    """The back of a head whose middle is at x, y, drawn pixel by pixel under a hat that is already
    there: strands that run together to the nape, a ragged hairline, a strip of neck, the edge of an ear."""
    cx, cy = f.to(x, y)
    half, low = half * f.size, cy + down * f.size
    for d in (hair, skin):
        if d not in f.dyes:
            f.dyes.append(d)
    hat_, hair_, skin_ = (f.dyes.index(d) for d in (hat_dye, hair, skin))
    soft = {hair_, skin_, hat_, -1}
    lo, hi = math.ceil(cx - half - 0.5), math.floor(cx + half - 0.5)
    brims = {}
    for c in range(lo - 2, hi + 3):
        rows = [r for r in range(int(cy - 14 * f.size), int(low)) if f.dye[r, c] == hat_]
        brims[c] = min(max(rows), round(cy - 0.7)) if rows else int(cy) - 1
    for c in range(lo, hi + 1):
        u = (c + 0.5 - cx) / half
        end = low - 2.6 * f.size * u * u + 0.55 * RAGGED[(c - lo) % len(RAGGED)]
        f.lev[brims[c], c] = min(f.lev[brims[c], c], 1.0)  # the brim's own under edge
        for r in range(brims[c] + 1, int(low + 5 * f.size)):
            if int(f.dye[r, c]) not in soft:
                break
            f.fix.pop((c, r), None)
            t = np.clip((r - cy) / (low - cy), 0, 1)
            if r < end and abs(u) <= 1.06 - taper * t * t:
                q = int(np.clip((u / (1 - 0.3 * t) + 1) / 2, 0, 0.999) * len(strands))
                f.dye[r, c] = hair_
                f.lev[r, c] = 3.0 + strands[q] - 0.5 * u - (1.3 if r == brims[c] + 1 else 0) - (0.5 if r + 1 >= end else 0)
            elif abs(u) < 0.56:
                f.dye[r, c] = skin_
                f.lev[r, c] = 2.5 - 0.9 * u - (1.0 if r < end + 1 else 0)
            elif r <= low:  # lower down the neck may lean
                f.dye[r, c] = -1
    for side in {-1, 1} - set(ears):  # the ear on the far side does not show
        for c in (lo - 1, lo - 2) if side < 0 else (hi + 1, hi + 2):
            for r in range(brims[c] + 1, int(low)):
                if int(f.dye[r, c]) in (hair_, skin_):
                    f.dye[r, c] = -1
    for side in ears:
        c = hi + 1 if side > 0 else lo - 1
        for j in range(max(2, round(3 * f.size))):
            r = brims[c] + 1 + j
            if int(f.dye[r, c]) in soft:
                f.dye[r, c], f.lev[r, c] = skin_, 3.2 - 0.9 * (j == 0) - 0.3 * j
                f.fix.pop((c, r), None)


def hoeing(i):
    """Up, down, the pull, and (last) the way down. Seen from the side and a little from behind."""
    f = fig()
    near, far, head_ = (((15, -58), (20, -74), (30, -97)), ((21, -44), (28, -35), (41, -14)), ((15, -42), (21, -33), (34, -12)), ((18, -51), (27, -55), (49, -65)))[i]
    lean = (1.0, 6.0, 4.0, 3.4)[i]
    ax, ay = near
    bx, by = head_
    d = math.hypot(bx - ax, by - ay)
    back = (ax - (bx - ax) / d * 15, ay - (by - ay) / d * 15)
    tool(f, back, head_)
    if i == 3:
        f.poly([(bx - 2, by - 1), (bx + 1.4, by - 1), (bx + 3, by + 7), (bx - 1.6, by + 7.4)], "slate", 0.4, smooth=False, soft=1)
    elif i:
        f.poly([(bx - 1, by - 2), (bx + 2, by - 1), (bx - 1.6, by + 4), (bx - 6, by + 3)], "slate", 0.2, smooth=False, soft=1)
        for q, c in enumerate(("6a3e30", "8c5a40", "a87450", "8c5a40", "6a3e30", "4a2a2c", "8c5a40", "6a3e30")):  # the blade is in the ground
            f.dot(bx - 7 + q, by + 3 - (q in (2, 3, 4)), c)
            f.dot(bx - 7 + q, by + 4 - (q in (2, 3, 4)), "4a2a2c" if q % 3 else "6a3e30")
    else:
        f.poly([(bx - 1, by - 1), (bx + 2, by + 1), (bx + 7, by + 6), (bx + 3, by + 8)], "slate", 0.4, smooth=False, soft=1)
    look = {**LOOK, "tilt": (-6, 14, 10, 6)[i]}
    pbp.person(f, "human", view="r", near=near, far=far, far_front=False, lean=lean, bow=(0, 3.4, 2.4, 1.6)[i], look=lean * 0.35 + 1.5, step=(-6, 8), bend=(1, 1), toe=0.9, **look)
    nape(f, lean * 1.35 + 1.5, -69 + (0, 3.4, 2.4, 1.6)[i])
    tool(f, near, (ax + (bx - ax) / d * 14, ay + (by - ay) / d * 14))
    fist(f, *near)
    if i == 1:
        for x, y in ((33, -15), (36, -19), (45, -17), (48, -13), (30, -13)):
            f.dot(x, y, "6a3e30")
    return f


def watering(i):
    """A can that never quite reaches. The water runs in three beats."""
    f = fig()
    hand = (17, -45 + (i == 1))
    pbp.person(f, "human", view="r", near=hand, far=(-10, -45), lean=1.6, bow=0.8, look=1.8, step=(4, -4), bend=(1, 1), toe=0.7, **{**LOOK, "tilt": 8})
    nape(f, 3.4, -68.2)
    x, y = hand
    can = f.poly([(x - 6, y + 3), (x + 5, y + 5), (x + 4, y + 17), (x - 8, y + 15)], "teal", 0.4, smooth=False, soft=2)
    f.line([(x - 6, y + 8), (x + 4, y + 10)], -0.9, can)
    f.limb([(x - 6, y + 4, 0.8), (x - 1, y - 1, 0.8), (x + 5, y + 5, 0.8)], "teal", 0.9, soft=0.7)
    f.limb([(x + 4, y + 13, 1.4), (x + 14, y + 7, 1.1)], "teal", 0.3, soft=0.9)
    f.oval(x + 15, y + 6.6, 1.6, 2.8, "teal", 0.9, tilt=-30, soft=0.8)
    fist(f, x - 1, y)
    for k in range(4):
        for q in range(9):
            t = (q + (i + k * 0.4) / 3 * 1.5) / 9
            if t < 1:
                px, py = x + 16 + (5 + 3.2 * k) * t, y + 7 - 3 * t + 40 * t * t
                f.dot(px, py, "cfe8f0" if q % 2 else "8cc0dc")
    return f


def carrying(i):
    """The largest pumpkin, both arms round it, leaning back; walks to the left."""
    f = fig(AUTUMN).at(0, 0, -1)
    step, lift = ((7, -7), (0.5, -0.5), (-7, 7))[i], ((0, 0), (0, 2.4), (0, 0))[i]
    y = -39 - (i == 1)
    look = {**LOOK, "tilt": 12, "r": 12.4}
    pbp.person(f, "human", view="side", near=(11, y + 9), far=(16, y + 7), lean=-4.0, bow=1.2, look=-2.0, step=step, lift=lift, drop=-(i == 1) * 1.0, **look)
    hide_face(f, -4.4, -68 - (i == 1))
    pbp.hat(f, -3.6, -70.6 - (i == 1), "round", "straw", "umber", 14, 12.6)
    # The pumpkin, ribbed.
    cx, cy = 15, y - 6
    p = f.oval(cx, cy, 14, 11.5, "ginger", 0.6, soft=4.2)
    for q in (-0.72, -0.34, 0.08, 0.5, 0.82):
        f.line([(cx + q * 7, cy - 10.6), (cx + q * 13, cy - 4), (cx + q * 14, cy + 2), (cx + q * 8, cy + 10.4)], -1.0, p)
        f.line([(cx + q * 7 - 1, cy - 9.6), (cx + q * 13 - 1, cy - 4), (cx + q * 14 - 1, cy + 1)], 0.5, p)
    f.limb([(cx, cy - 10.6, 1.6), (cx - 2.6, cy - 15, 1.2)], "pine", 0.4, soft=0.9)
    # The near arm goes round under it.
    f.limb([(-6, -57 - (i == 1), 3.4), (-2, -44, 3.0), (7, cy + 9, 2.6)], "blue", 0.3, soft=1.8)
    f.limb([(8, cy + 9.4, 2), (13, cy + 10.6, 1.9)], "fair", 0.5, soft=1)
    return f


def stamping(i):
    """Home up the lane with wood on the shoulder, seen from behind."""
    f = fig(WINTER).at(0, 0, 1, 0.84)
    lift = ((0, 0), (0, 7), (7, 0))[i]
    sway = (0, -0.8, 0.8)[i]
    pbp.person(f, "human", view="back", near=(12, -66), far=(-10, -35 + (i == 2) * 2), lean=sway, look=sway * 0.6, step=(3, -3), lift=lift, coat=True, hem=-26,
               **{**LOOK, "tilt": -3, "top": "blue", "belt": None})
    hx = sway * 1.6
    nape(f, hx, -69, down=5.4, strands=(-0.2, 0.8, 0.1, 1.0, 0.2, 0.9, 0.0, 0.5, -0.4), taper=0.2)
    # The back of the coat: a yoke, one seam down the middle, and the slit below it.
    blue = f.dye == f.dyes.index("blue")
    f.line([(sway - 7.4, -53.6), (sway, -52.4), (sway + 5.6, -53.2)], -1.0, blue)
    f.line([(sway - 7, -52.4), (sway, -51.2), (sway + 5.6, -52)], 0.6, blue)
    f.line([(sway, -51), (sway * 0.6, -38), (0, -27)], -1.5, blue)
    f.line([(sway + 1.2, -51), (sway * 0.6 + 1.2, -38), (1.2, -33)], 0.7, blue)
    f.line([(1.2, -33), (1.6, -26.6)], -1.2, blue)
    # The scarf goes plainly round the neck; one short end is thrown back over the left shoulder.
    m = f.limb([(hx - 5, -60.8, 1.8), (hx - 1.6, -59.6, 2.1), (hx + 1.8, -59.6, 2.1), (hx + 5, -60.8, 1.8)], "wine", 0.3, soft=1.1)
    f.line([(hx - 4.6, -60), (hx - 1, -58.8), (hx + 4.4, -60)], -0.9, m)
    e = f.poly([(hx - 7.2, -60.6), (hx - 3.6, -60.4), (hx - 4.2 - sway, -52.6), (hx - 8.2 - sway, -53.2)], "wine", 0.5, smooth=False, soft=1.1)
    f.line([(hx - 7.8 - sway, -54.4), (hx - 4.4 - sway, -53.8)], -1.1, e)
    # Snow knocked up by the boots.
    if i:
        s = -1 if i == 1 else 1
        for x, y in ((s * 9, -1), (s * 11, -4), (s * 13, -2), (s * 8, -6), (s * 6, 0)):
            f.dot(x, y, "fcfaf4")
    # Three logs over the right shoulder, ends toward us.
    for x, y, r in ((13, -62, 3.6), (19, -60, 3.4), (16, -67, 3.4)):
        f.oval(x + sway, y, r, r, "umber", -0.6, soft=1.4)
        f.oval(x + sway - 0.3, y - 0.3, r - 1.2, r - 1.2, "ochre", 0.8, contact=0, soft=1)
        f.dot(x + sway, y, "8a5a34")
    f.oval(17 + sway, -56, 2.4, 2.1, "wine", 0.3)
    return f


def smoke_cells(cold):
    """Four beats of smoke from the chimney, drifting to the right; two tones of cover."""
    out = []
    w, h = 96, 84
    yy, xx = np.mgrid[0:h, 0:w]
    tone = ((214, 218, 230), (240, 240, 244)) if not cold else ((196, 206, 224), (250, 244, 238))
    for i in range(4):
        a = np.zeros((h, w, 4), np.uint8)
        rag = farm.noise2(h, w + 60, 4, 6, 77)[:, 20 - i * 3 : 20 - i * 3 + w]
        for k in range(7):
            t = (k + i / 4) / 7
            cx = 12 + 62 * t**1.6 + 3 * math.sin(t * 9)
            cy = h - 5 - 70 * t**0.86
            r = 3.6 + 9.5 * t
            d = ((xx - cx) / (r * 1.25)) ** 2 + ((yy - cy) / r) ** 2 + 0.45 * rag
            m = d < 1
            cover = int(200 * (1 - t) ** 0.8)
            if cover < 26:
                continue
            lit = -0.6 * (xx - cx) / r - 0.8 * (yy - cy) / r + 0.4 * rag
            for q, c in enumerate(tone):
                mm = m & ((lit > 0.1) == bool(q))
                new = mm & (a[..., 3] <= cover)
                a[new] = (*c, cover)
        out.append(Image.fromarray(a))
    return out


HEN = (
    "......rr....",
    ".....rww....",
    ".....wwwy...",
    "w....wwwr...",
    "ww..wwww....",
    "wwwwwwww....",
    ".wwwwwws....",
    ".swwwwss....",
    "..sssss.....",
    "...y.y......",
    "...y.y......",
    "..yy.yy.....",
)
PECK = (
    "............",
    "............",
    "ww..........",
    "www.........",
    "wwwwww......",
    ".wwwwwww....",
    ".swwwwwww...",
    "..ssswwwww..",
    "...y.y.wwwr.",
    "...y.y.rww..",
    "..yy.yy.yr..",
    "............",
)


def hens():
    """Three beats: a white hen, a brown one and a speckled one, never pecking together."""
    out = []
    coats = (dict(w="f4ead2", s="c0ab98"), dict(w="b5683a", s="7a3f2c"), dict(w="8d8794", s="5c5466"))
    for i in range(3):
        im = Image.new("RGBA", (58, 24))
        for n, (x, y, turn) in enumerate(((2, 8, 1), (24, 11, -1), (42, 5, 1))):
            art = PECK if (i + n) % 3 == 0 else HEN
            for dx in range(1, 9):
                im.putpixel((x + dx + 1, y + 12), (30, 60, 40, 130))
            for j, row in enumerate(art):
                for k, ch in enumerate(row if turn > 0 else row[::-1]):
                    if ch != ".":
                        c = dict(coats[n], r="c8323c", y="d8a040")[ch]
                        if ch == "w" and n == 2 and (j * 3 + k * 5) % 4 == 0:
                            c = "d8d4dc"
                        im.putpixel((x + k, y + j), (*farm.rgb(c), 255))
        out.append(im)
    return out


FENCE = (282, 196, 432, 300)  # the winter farmer's path and everything of the fence that crosses it


def with_fence():
    """The winter picture, and the part of the fence that stands between us and the farmer's way."""
    paint, seen = farm.fence_left, {}

    def watched(s, state):
        was = s.img.copy()
        paint(s, state)
        seen["m"], seen["img"] = (s.img != was).any(-1), s.img.copy()

    farm.fence_left = watched
    try:
        im = farm.view("winter", "winter").img
    finally:
        farm.fence_left = paint
    m = seen["m"] & (seen["img"] == im).all(-1)
    a, b, c, d = FENCE
    return im, np.dstack([im, np.uint8(m) * 255])[b:d, a:c]


ROWS = [
    dict(season="spring", job="hoeing", at=[374, 326], order=[0, 0, 3, 1, 1, 2], fps=5, frames=4, make=hoeing),
    dict(season="summer", job="watering", at=[372, 334], order=[0, 1, 2], fps=6, make=watering),
    dict(season="fall", job="carrying a pumpkin", at=[376, 341], order=[0, 1, 2, 1], fps=4, path=[[376, 341], [312, 341]], step=5, make=carrying),
    dict(season="winter", job="stamping home", at=[340, 268], order=[0, 1, 0, 2], fps=3, path=[[340, 268], [366, 254]], step=2, make=stamping),
]


def main():
    names = [f"farm-year-{r['season']}.png" for r in ROWS] + ["farm-year-farmer.png", "farm-year-fence.png", "farm-year-bits.png", "farm-year.json"]
    if "--force" not in sys.argv and any((OUT / n).exists() for n in names):
        sys.exit("The files exist. Use --force to paint them again.")
    sheet = Image.new("RGBA", (CELL[0] * 4, CELL[1] * 4))
    rows = []
    for j, r in enumerate(ROWS):
        if r["season"] == "winter":
            im, fence = with_fence()
            Image.fromarray(fence).save(OUT / "farm-year-fence.png")
        else:
            im = farm.view(r["season"], r["season"]).img
        Image.fromarray(im).save(OUT / names[j])
        for i in range(r.get("frames", 3)):
            sheet.paste(r["make"](i).picture(), (i * CELL[0], j * CELL[1]))
        e = {k: v for k, v in r.items() if k != "make"}
        e.update(row=j, paste=[r["at"][0] - FEET[0], r["at"][1] - FEET[1]])
        rows.append(e)
    sheet.save(OUT / "farm-year-farmer.png")
    bits = Image.new("RGBA", (96 * 4, 84 * 2 + 24))
    for j, cold in enumerate((False, True)):
        for i, im in enumerate(smoke_cells(cold)):
            bits.paste(im, (i * 96, j * 84))
    for i, im in enumerate(hens()):
        bits.paste(im, (i * 58, 168))
    bits.save(OUT / "farm-year-bits.png")
    book = dict(
        size=[farm.W, farm.H],
        pictures=names[:4],
        note="the four lie on each other exactly and may be cross-faded; arrival.png is the step before them",
        farmer=dict(file="farm-year-farmer.png", cell=list(CELL), frames=3, feet=list(FEET), rows=rows,
                    note="one row a season, frames cells in it (3 where not given); paste is the top left corner at the first place; on a path move the paste by whole pixels"),
        fence=dict(file="farm-year-fence.png", season="winter", at=list(FENCE[:2]), size=[FENCE[2] - FENCE[0], FENCE[3] - FENCE[1]],
                   note="lay over the winter farmer, with the same fade as the picture; it equals the picture under it"),
        bits=dict(file="farm-year-bits.png", list=[
            dict(name="smoke", season="fall", box=[0, 0, 96, 84], frames=4, at=[518, 7], fps=4),
            dict(name="smoke", season="winter", box=[0, 84, 96, 84], frames=4, at=[518, 4], fps=4),
            dict(name="hens", season="summer", box=[0, 168, 58, 24], frames=3, at=[252, 268], fps=2),
            dict(name="hens", season="fall", box=[0, 168, 58, 24], frames=3, at=[316, 226], fps=2),
        ]),
    )
    (OUT / "farm-year.json").write_text(json.dumps(book, indent=1) + "\n")


if __name__ == "__main__":
    main()
